#!/usr/bin/env python3
import os
import json
import hashlib
import base64
import secrets
import datetime
from functools import wraps
from pathlib import Path

from flask import Flask, request, jsonify, g, send_from_directory, make_response
from flask_cors import CORS

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from db import Database

# -----------------------------------------------------------------------------
# SETUP
# -----------------------------------------------------------------------------

BASE_DIR = Path(__file__).parent
STATIC_DIR = BASE_DIR / "static"

app = Flask(__name__, static_folder=str(STATIC_DIR))
CORS(app)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY') or secrets.token_hex(32)
app.config['JWT_EXPIRATION_HOURS'] = 168  # 7 days

db = Database()

# -----------------------------------------------------------------------------
# AUTH HELPERS
# -----------------------------------------------------------------------------

def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def generate_token(user_id: int) -> str:
    payload = {
        'user_id': user_id,
        'exp': (datetime.datetime.now() + datetime.timedelta(hours=app.config['JWT_EXPIRATION_HOURS'])).isoformat()
    }
    payload_b64 = base64.b64encode(json.dumps(payload).encode()).decode()
    signature = hashlib.sha256((payload_b64 + app.config['SECRET_KEY']).encode()).hexdigest()
    return f"{payload_b64}.{signature}"

def verify_token(token: str) -> dict | None:
    if not token:
        return None
    try:
        payload_b64, signature = token.split('.')
        expected = hashlib.sha256((payload_b64 + app.config['SECRET_KEY']).encode()).hexdigest()
        if signature != expected:
            return None
        payload = json.loads(base64.b64decode(payload_b64).decode())
        if datetime.datetime.now() > datetime.datetime.fromisoformat(payload['exp']):
            return None
        return payload
    except Exception:
        return None

def get_current_user():
    auth = request.headers.get('Authorization', '')
    token = auth[7:] if auth.startswith('Bearer ') else request.cookies.get('auth_token', '')
    payload = verify_token(token)
    return db.get_user_by_id(payload['user_id']) if payload else None

def _user_response(user: dict) -> dict:
    return {k: v for k, v in user.items() if k != 'password_hash'}

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        g.current_user = user
        return f(*args, **kwargs)
    return wrapper

def _auth_response(user: dict) -> object:
    token = generate_token(user['id'])
    resp = make_response(jsonify({'success': True, 'user': _user_response(user), 'token': token}))
    resp.set_cookie('auth_token', token, httponly=True, samesite='Lax', max_age=60 * 60 * 24 * 7)
    return resp

# -----------------------------------------------------------------------------
# AUTH ROUTES
# -----------------------------------------------------------------------------

@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400
    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400

    user = db.create_user(email, _hash_password(password), data.get('name', ''),
                          data.get('language', 'tr'), data.get('theme', 'dark'))
    if not user:
        return jsonify({'error': 'Email already exists'}), 409

    db.seed_demo_data(user['id'])
    return _auth_response(user)

@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email', '').strip().lower()
    user = db.get_user_by_email(email)

    if not user or user['password_hash'] != _hash_password(data.get('password', '')):
        return jsonify({'error': 'Invalid email or password'}), 401

    return _auth_response(user)

@app.route('/api/auth/me', methods=['GET'])
@login_required
def get_me():
    return jsonify({'user': _user_response(g.current_user)})

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    resp = make_response(jsonify({'success': True}))
    resp.delete_cookie('auth_token')
    return resp

# -----------------------------------------------------------------------------
# SUBSCRIPTION ROUTES
# -----------------------------------------------------------------------------

@app.route('/api/subscriptions', methods=['GET'])
@login_required
def get_subscriptions():
    subs = db.get_user_subscriptions(g.current_user['id'], request.args.get('status'))
    return jsonify({'subscriptions': subs})

@app.route('/api/subscriptions', methods=['POST'])
@login_required
def create_subscription():
    data = request.get_json(force=True, silent=True) or {}
    data.pop('user_id', None)
    if not data.get('name') or data.get('amount') is None:
        return jsonify({'error': 'name ve amount zorunlu'}), 400

    sub = db.create_subscription(g.current_user['id'], **data)
    db.create_notification(g.current_user['id'], 'subscription_added',
                           'New Subscription', f"{sub['name']} has been added.", sub['id'])
    return jsonify({'subscription': sub}), 201

@app.route('/api/subscriptions/stats', methods=['GET'])
@login_required
def get_stats():
    uid = g.current_user['id']
    return jsonify({
        'monthly_total': db.get_monthly_total(uid),
        'category_breakdown': db.get_category_breakdown(uid),
        'upcoming_renewals': len(db.get_upcoming_renewals(uid, 7)),
        'active_count': len(db.get_user_subscriptions(uid, 'active')),
    })

@app.route('/api/subscriptions/<int:sub_id>', methods=['GET'])
@login_required
def get_subscription(sub_id):
    sub = db.get_subscription_by_id(sub_id)
    if not sub or sub['user_id'] != g.current_user['id']:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'subscription': sub})

@app.route('/api/subscriptions/<int:sub_id>', methods=['PUT'])
@login_required
def update_subscription(sub_id):
    sub = db.get_subscription_by_id(sub_id)
    if not sub or sub['user_id'] != g.current_user['id']:
        return jsonify({'error': 'Not found'}), 404
    updated = db.update_subscription(sub_id, **(request.get_json(force=True, silent=True) or {}))
    return jsonify({'subscription': updated})

@app.route('/api/subscriptions/<int:sub_id>', methods=['DELETE'])
@login_required
def delete_subscription(sub_id):
    sub = db.get_subscription_by_id(sub_id)
    if not sub or sub['user_id'] != g.current_user['id']:
        return jsonify({'error': 'Not found'}), 404
    db.delete_subscription(sub_id)
    return jsonify({'success': True})

# -----------------------------------------------------------------------------
# NOTIFICATION ROUTES
# -----------------------------------------------------------------------------

@app.route('/api/notifications', methods=['GET'])
@login_required
def get_notifications():
    unread_only = request.args.get('unread', 'false').lower() == 'true'
    return jsonify({'notifications': db.get_user_notifications(g.current_user['id'], unread_only)})

@app.route('/api/notifications/<int:notif_id>/read', methods=['POST'])
@login_required
def mark_read(notif_id):
    db.mark_notification_read(notif_id)
    return jsonify({'success': True})

@app.route('/api/notifications/read-all', methods=['POST'])
@login_required
def mark_all_read():
    count = db.mark_all_notifications_read(g.current_user['id'])
    return jsonify({'marked_read': count})

@app.route('/api/notifications/unread-count', methods=['GET'])
@login_required
def unread_count():
    return jsonify({'count': db.get_unread_count(g.current_user['id'])})

# -----------------------------------------------------------------------------
# USER / SETTINGS ROUTES
# -----------------------------------------------------------------------------

@app.route('/api/user', methods=['PUT'])
@login_required
def update_user():
    data = request.get_json(force=True, silent=True) or {}
    user = db.update_user(g.current_user['id'], **data)
    return jsonify({'user': _user_response(user)})

@app.route('/api/user/settings', methods=['GET'])
@login_required
def get_settings():
    return jsonify({'settings': db.get_settings(g.current_user['id'])})

@app.route('/api/user/settings', methods=['PUT'])
@login_required
def update_settings():
    data = request.get_json(force=True, silent=True) or {}
    db.update_settings(g.current_user['id'], **data)
    return jsonify({'success': True})

# -----------------------------------------------------------------------------
# DATA EXPORT / IMPORT
# -----------------------------------------------------------------------------

@app.route('/api/data/export', methods=['GET'])
@login_required
def export_data():
    uid = g.current_user['id']
    return jsonify({
        'user': _user_response(g.current_user),
        'subscriptions': db.get_user_subscriptions(uid),
        'notifications': db.get_user_notifications(uid),
        'export_date': datetime.datetime.now().isoformat(),
    })

@app.route('/api/data/import', methods=['POST'])
@login_required
def import_data():
    data = request.get_json(force=True, silent=True)
    if not data:
        return jsonify({'error': 'Geçersiz JSON formatı'}), 400
    for sub in data.get('subscriptions', []):
        sub.pop('user_id', None)
        db.create_subscription(g.current_user['id'], **sub)
    return jsonify({'success': True, 'imported': len(data.get('subscriptions', []))})

# -----------------------------------------------------------------------------
# STATIC FILES
# -----------------------------------------------------------------------------

@app.route('/')
def index():
    return send_from_directory(str(STATIC_DIR), 'index.html')

@app.route('/<path:path>')
def static_files(path):
    # Block database and hidden files
    if path.endswith('.db') or path.endswith('.sqlite3') or path.startswith('.'):
        return jsonify({'error': 'Not found'}), 404
    return send_from_directory(str(STATIC_DIR), path)

# -----------------------------------------------------------------------------
# ERROR HANDLERS
# -----------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def server_error(e):
    return jsonify({'error': 'Internal server error'}), 500

# -----------------------------------------------------------------------------
# ENTRY POINT
# -----------------------------------------------------------------------------

if __name__ == '__main__':
    STATIC_DIR.mkdir(exist_ok=True)

    port = int(os.environ.get('PORT') or os.environ.get('FLASK_RUN_PORT') or 5000)
    host = '0.0.0.0'

    for attempt in range(10):
        try:
            print(f"Starting at http://localhost:{port}")
            app.run(debug=True, host=host, port=port)
            break
        except OSError as e:
            if 'Address already in use' in str(e):
                port += 1
            else:
                raise
