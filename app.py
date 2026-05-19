#!/usr/bin/env python3
import os
import json
import hashlib
import hmac
import base64
import secrets
import datetime
import re
from functools import wraps
from pathlib import Path

from flask import Flask, request, jsonify, g, send_from_directory, make_response, redirect
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash as _wz_check_hash

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

try:
    from google_auth_oauthlib.flow import Flow
    from google.oauth2.credentials import Credentials
    from google.auth.transport.requests import Request as GoogleRequest
    from googleapiclient.discovery import build as gmail_build
    GMAIL_AVAILABLE = True
except ImportError:
    GMAIL_AVAILABLE = False

from db import Database

# -----------------------------------------------------------------------------
# GMAIL CONFIG
# -----------------------------------------------------------------------------

GOOGLE_CLIENT_ID     = os.environ.get('GOOGLE_CLIENT_ID', '')
GOOGLE_CLIENT_SECRET = os.environ.get('GOOGLE_CLIENT_SECRET', '')
GOOGLE_REDIRECT_URI  = os.environ.get('GOOGLE_REDIRECT_URI', 'http://localhost:5000/api/gmail/callback')
GMAIL_SCOPES         = ['https://www.googleapis.com/auth/gmail.readonly']

KNOWN_SERVICES = {
    'netflix.com':    {'name': 'Netflix',         'category': 'entertainment', 'color': '#e50914', 'icon': 'movie'},
    'spotify.com':    {'name': 'Spotify',          'category': 'music',        'color': '#1db954', 'icon': 'music_note'},
    'apple.com':      {'name': 'Apple',            'category': 'cloud',        'color': '#007aff', 'icon': 'cloud'},
    'amazon.com':     {'name': 'Amazon Prime',     'category': 'entertainment','color': '#ff9900', 'icon': 'local_shipping'},
    'youtube.com':    {'name': 'YouTube Premium',  'category': 'entertainment','color': '#ff0000', 'icon': 'play_circle'},
    'google.com':     {'name': 'Google One',       'category': 'cloud',        'color': '#4285f4', 'icon': 'cloud'},
    'microsoft.com':  {'name': 'Microsoft 365',    'category': 'software',     'color': '#0078d4', 'icon': 'apps'},
    'adobe.com':      {'name': 'Adobe CC',         'category': 'software',     'color': '#ff0000', 'icon': 'design_services'},
    'notion.so':      {'name': 'Notion',           'category': 'software',     'color': '#000000', 'icon': 'notes'},
    'dropbox.com':    {'name': 'Dropbox',          'category': 'cloud',        'color': '#0061ff', 'icon': 'cloud'},
    'slack.com':      {'name': 'Slack',            'category': 'software',     'color': '#4a154b', 'icon': 'chat'},
    'discord.com':    {'name': 'Discord Nitro',    'category': 'entertainment','color': '#5865f2', 'icon': 'games'},
    'twitch.tv':      {'name': 'Twitch',           'category': 'entertainment','color': '#9146ff', 'icon': 'live_tv'},
    'hulu.com':       {'name': 'Hulu',             'category': 'entertainment','color': '#3dbb61', 'icon': 'movie'},
    'disneyplus.com': {'name': 'Disney+',          'category': 'entertainment','color': '#113ccf', 'icon': 'movie'},
    'linkedin.com':   {'name': 'LinkedIn Premium', 'category': 'software',     'color': '#0077b5', 'icon': 'work'},
    'canva.com':      {'name': 'Canva Pro',        'category': 'software',     'color': '#00c4cc', 'icon': 'design_services'},
    'figma.com':      {'name': 'Figma',            'category': 'software',     'color': '#f24e1e', 'icon': 'design_services'},
    'github.com':     {'name': 'GitHub',           'category': 'software',     'color': '#24292e', 'icon': 'code'},
    'openai.com':     {'name': 'ChatGPT Plus',     'category': 'software',     'color': '#74aa9c', 'icon': 'chat'},
    'chatgpt.com':    {'name': 'ChatGPT Plus',     'category': 'software',     'color': '#74aa9c', 'icon': 'chat'},
    'claude.ai':      {'name': 'Claude Pro',       'category': 'software',     'color': '#d97757', 'icon': 'chat'},
    'duolingo.com':   {'name': 'Duolingo Plus',    'category': 'fitness',      'color': '#58cc02', 'icon': 'school'},
    'zoom.us':        {'name': 'Zoom',             'category': 'software',     'color': '#2d8cff', 'icon': 'video_call'},
    'blutv.com':      {'name': 'BluTV',            'category': 'entertainment','color': '#1e40af', 'icon': 'movie'},
    'exxen.com':      {'name': 'Exxen',            'category': 'entertainment','color': '#e60026', 'icon': 'movie'},
    'gain.tv':        {'name': 'Gain',             'category': 'entertainment','color': '#f59e0b', 'icon': 'movie'},
    'tod.tv':         {'name': 'TOD',              'category': 'entertainment','color': '#00a859', 'icon': 'movie'},
    'tabii.com':      {'name': 'Tabii',            'category': 'entertainment','color': '#c41e3a', 'icon': 'movie'},
    'mubi.com':       {'name': 'MUBI',             'category': 'entertainment','color': '#0a0a0a', 'icon': 'movie'},
    '1password.com':  {'name': '1Password',        'category': 'software',     'color': '#1a8cff', 'icon': 'lock'},
    'lastpass.com':   {'name': 'LastPass',         'category': 'software',     'color': '#d0021b', 'icon': 'lock'},
    'nordvpn.com':    {'name': 'NordVPN',          'category': 'software',     'color': '#4687ff', 'icon': 'vpn_lock'},
    'grammarly.com':  {'name': 'Grammarly',        'category': 'software',     'color': '#15c39a', 'icon': 'spellcheck'},
}

SUBSCRIPTION_SUBJECT_KEYWORDS = [
    'subscription', 'abonelik', 'abone', 'invoice', 'fatura', 'receipt', 'makbuz',
    'payment confirmation', 'ödeme onayı', 'renewal', 'yenileme', 'billing',
    'membership', 'üyelik', 'plan activated', 'plan renewed', 'your order',
    'siparişiniz', 'purchase confirmation', 'satın alma', 'premium',
    'aylık ücret', 'monthly charge', 'annual charge', 'yıllık ücret',
]


def _can_scan_now(last_scan_str: str) -> bool:
    """True if no scan has happened in the current 23:55-to-23:55 day window."""
    if not last_scan_str:
        return True
    try:
        last = datetime.datetime.fromisoformat(last_scan_str)
    except Exception:
        return True
    now = datetime.datetime.now()
    today_boundary = now.replace(hour=23, minute=55, second=0, microsecond=0)
    window_start = today_boundary if now >= today_boundary else today_boundary - datetime.timedelta(days=1)
    return last < window_start


def _build_gmail_credentials(token_row: dict):
    """Build a google Credentials object from stored token row, refreshing if needed."""
    if not GMAIL_AVAILABLE:
        return None
    creds = Credentials(
        token=token_row['access_token'],
        refresh_token=token_row.get('refresh_token') or None,
        token_uri='https://oauth2.googleapis.com/token',
        client_id=GOOGLE_CLIENT_ID,
        client_secret=GOOGLE_CLIENT_SECRET,
        scopes=GMAIL_SCOPES,
    )
    if token_row.get('token_expiry'):
        try:
            creds.expiry = datetime.datetime.fromisoformat(token_row['token_expiry'])
        except Exception:
            pass
    return creds


def _scan_gmail_for_subscriptions(user_id: int, token_row: dict) -> list:
    """Scan Gmail and return list of detected subscription dicts."""
    if not GMAIL_AVAILABLE:
        return []
    creds = _build_gmail_credentials(token_row)
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(GoogleRequest())
            db.update_gmail_access_token(user_id, creds.token,
                                         creds.expiry.isoformat() if creds.expiry else '')
        except Exception:
            return []

    try:
        service = gmail_build('gmail', 'v1', credentials=creds)
    except Exception:
        return []

    keyword_query = ' OR '.join(f'subject:"{kw}"' for kw in SUBSCRIPTION_SUBJECT_KEYWORDS[:8])
    query = f'({keyword_query}) newer_than:1d'
    try:
        resp = service.users().messages().list(userId='me', q=query, maxResults=50).execute()
    except Exception:
        return []

    messages = resp.get('messages', [])
    detected = []

    for msg in messages:
        try:
            full = service.users().messages().get(
                userId='me', id=msg['id'], format='metadata',
                metadataHeaders=['From', 'Subject']
            ).execute()
        except Exception:
            continue

        headers = full.get('payload', {}).get('headers', [])
        sender = ''
        subject = ''
        for h in headers:
            if h['name'] == 'From':
                sender = h['value'].lower()
            elif h['name'] == 'Subject':
                subject = h['value']

        service_info = None
        service_name = None
        for domain, info in KNOWN_SERVICES.items():
            if domain in sender:
                service_info = info
                service_name = info['name']
                break

        if not service_name:
            subj_lower = subject.lower()
            has_kw = any(kw in subj_lower for kw in SUBSCRIPTION_SUBJECT_KEYWORDS)
            if not has_kw:
                continue
            match = re.search(
                r'(netflix|spotify|amazon|youtube|google|microsoft|adobe|apple|'
                r'notion|dropbox|slack|discord|twitch|hulu|disney|linkedin|canva|'
                r'figma|github|openai|blutv|exxen|tabii|mubi|zoom|duolingo|'
                r'nordvpn|grammarly|1password)',
                subj_lower
            )
            if match:
                raw = match.group(1)
                for domain, info in KNOWN_SERVICES.items():
                    if raw in domain or raw in info['name'].lower():
                        service_info = info
                        service_name = info['name']
                        break
            if not service_name:
                continue

        amount_match = re.search(r'[₺$€£]\s*([\d,.]+)', subject)
        amount = 0.0
        currency = 'TRY'
        if amount_match:
            try:
                amount = float(amount_match.group(1).replace(',', '.'))
                if '$' in subject:
                    currency = 'USD'
                elif '€' in subject:
                    currency = 'EUR'
                elif '£' in subject:
                    currency = 'GBP'
            except ValueError:
                pass

        detected.append({
            'name': service_name,
            'email_subject': subject[:200],
            'sender': sender[:200],
            'amount': amount,
            'currency': currency,
            'category': service_info.get('category', 'other') if service_info else 'other',
            'color':    service_info.get('color', '#515e7a') if service_info else '#515e7a',
            'icon':     service_info.get('icon', 'subscriptions') if service_info else 'subscriptions',
        })

    seen = set()
    unique = []
    for d in detected:
        if d['name'] not in seen:
            seen.add(d['name'])
            unique.append(d)
    return unique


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
    return generate_password_hash(password)

def _is_legacy_hash(hash_str: str) -> bool:
    """SHA-256 hex hashes have no colons; werkzeug hashes do."""
    return ':' not in hash_str

def _check_password(password: str, stored_hash: str) -> bool:
    if not _is_legacy_hash(stored_hash):
        return _wz_check_hash(stored_hash, password)
    return hmac.compare_digest(
        stored_hash, hashlib.sha256(password.encode()).hexdigest()
    )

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
        if not hmac.compare_digest(signature, expected):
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
    password = data.get('password', '')
    user = db.get_user_by_email(email)

    if not user or not _check_password(password, user['password_hash']):
        return jsonify({'error': 'Invalid email or password'}), 401

    if _is_legacy_hash(user['password_hash']):
        db.update_password_hash(user['id'], _hash_password(password))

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
    uid = g.current_user['id']
    db.process_due_renewals(uid)
    subs = db.get_user_subscriptions(uid, request.args.get('status'))
    return jsonify({'subscriptions': subs})

@app.route('/api/subscriptions', methods=['POST'])
@login_required
def create_subscription():
    data = request.get_json(force=True, silent=True) or {}
    data.pop('user_id', None)
    if not data.get('name') or data.get('amount') is None:
        return jsonify({'error': 'name ve amount zorunlu'}), 400
    # If trial_end_date is provided as renewal_date fallback
    if not data.get('renewal_date') and data.get('trial_end_date'):
        data['renewal_date'] = data['trial_end_date']
    # Normalize empty strings to None for date fields
    for date_field in ('renewal_date', 'trial_end_date'):
        if data.get(date_field) == '':
            data[date_field] = None
    next_date = data.get('next_amount_effective_date')
    if next_date:
        try:
            effective_date = datetime.date.fromisoformat(next_date)
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid next_amount_effective_date'}), 400
        if effective_date < datetime.date.today():
            return jsonify({'error': 'Planlanmış zam tarihi geçmiş olamaz.'}), 400

    sub = db.create_subscription(g.current_user['id'], **data)
    db.backfill_payment_history(g.current_user['id'], sub['id'])
    sub = db.get_subscription_by_id(sub['id'])
    db.create_notification(g.current_user['id'], 'subscription_added',
                           'New Subscription', f"{sub['name']} has been added.", sub['id'])
    return jsonify({'subscription': sub}), 201

@app.route('/api/subscriptions/recent-paid', methods=['GET'])
@login_required
def get_recent_paid():
    uid = g.current_user['id']
    db.process_due_renewals(uid)
    return jsonify({'subscriptions': db.get_recently_paid_this_month(uid)})

@app.route('/api/subscriptions/stats', methods=['GET'])
@login_required
def get_stats():
    uid = g.current_user['id']
    db.process_due_renewals(uid)
    return jsonify({
        'monthly_total': db.get_monthly_total(uid),
        'previous_month_total': db.get_previous_month_paid(uid),
        'theoretical_monthly': db.get_theoretical_monthly(uid),
        'category_breakdown': db.get_category_breakdown(uid),
        'upcoming_renewals': len(db.get_upcoming_renewals(uid, 7)),
        'active_count': len(db.get_user_subscriptions(uid, 'active')),
        'paid_this_month_count': db.get_paid_this_month_count(uid),
        'upcoming_unpaid_count': db.get_upcoming_unpaid_this_month_count(uid),
    })

@app.route('/api/subscriptions/monthly-detail', methods=['GET'])
@login_required
def get_monthly_detail():
    uid = g.current_user['id']
    db.process_due_renewals(uid)
    return jsonify({'payments': db.get_paid_this_month_all(uid)})

@app.route('/api/subscriptions/<int:sub_id>', methods=['GET'])
@login_required
def get_subscription(sub_id):
    sub = db.get_subscription_by_id(sub_id)
    if not sub or sub['user_id'] != g.current_user['id'] or sub.get('deleted_at'):
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'subscription': sub})

@app.route('/api/payments/<int:payment_id>', methods=['PUT'])
@login_required
def update_payment(payment_id):
    data = request.get_json(force=True, silent=True) or {}
    amount = data.get('amount')
    paid_at = data.get('paid_at')
    if amount is not None:
        try:
            amount = float(amount)
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid amount'}), 400
    payment_row = db.get_payment_with_subscription(payment_id, g.current_user['id'])
    if not payment_row:
        return jsonify({'error': 'Not found'}), 404
    if paid_at is not None:
        try:
            paid_date = datetime.date.fromisoformat(paid_at)
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid paid_at date'}), 400
        if db.has_payment_in_period(payment_row['subscription_id'], payment_row['frequency'],
                                    paid_date, exclude_payment_id=payment_id):
            return jsonify({'error': 'Bu dönem için zaten bir ödeme kaydı var.'}), 409
    updated = db.update_payment(payment_id, g.current_user['id'], amount=amount, paid_at=paid_at)
    if not updated:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'success': True})

@app.route('/api/subscriptions/<int:sub_id>/payments', methods=['GET'])
@login_required
def get_subscription_payments(sub_id):
    sub = db.get_subscription_by_id(sub_id)
    if not sub or sub['user_id'] != g.current_user['id']:
        return jsonify({'error': 'Not found'}), 404
    payments = db.get_subscription_payments(sub_id, g.current_user['id'], sub.get('frequency'))
    # Count price increases based on payment history so edits are reflected.
    ordered = sorted(
        [p for p in payments if p.get('paid_at')],
        key=lambda p: p['paid_at']
    )
    price_change_count = 0
    last_amount = None
    for row in ordered:
        try:
            amount = float(row.get('amount'))
        except (TypeError, ValueError):
            continue
        if last_amount is not None and amount > last_amount:
            price_change_count += 1
        last_amount = amount
    return jsonify({'payments': payments, 'price_change_count': price_change_count})

@app.route('/api/subscriptions/<int:sub_id>', methods=['PUT'])
@login_required
def update_subscription(sub_id):
    sub = db.get_subscription_by_id(sub_id)
    if not sub or sub['user_id'] != g.current_user['id'] or sub.get('deleted_at'):
        return jsonify({'error': 'Not found'}), 404
    old_sub = sub
    payload = request.get_json(force=True, silent=True) or {}
    next_date = payload.get('next_amount_effective_date')
    if next_date:
        try:
            effective_date = datetime.date.fromisoformat(next_date)
        except (ValueError, TypeError):
            return jsonify({'error': 'Invalid next_amount_effective_date'}), 400
        if effective_date < datetime.date.today():
            return jsonify({'error': 'Planlanmış zam tarihi geçmiş olamaz.'}), 400
    updated = db.update_subscription(sub_id, **payload)
    if updated:
        old_amount = old_sub.get('amount')
        new_amount = None
        if 'amount' in payload and updated.get('amount') != old_amount:
            new_amount = updated.get('amount')
        elif updated.get('next_amount') and updated.get('next_amount') != old_sub.get('next_amount'):
            new_amount = updated.get('next_amount')

        if old_amount is not None and new_amount is not None:
            symbol = '$' if updated.get('currency') == 'USD' else '₺'
            db.create_notification(
                g.current_user['id'],
                'price_change',
                f"{updated['name']} Fiyat Güncellemesi",
                f"Fiyat güncellendi: {symbol}{float(old_amount):.2f} → {symbol}{float(new_amount):.2f}",
                sub_id,
            )

    return jsonify({'subscription': updated})

@app.route('/api/subscriptions/<int:sub_id>', methods=['DELETE'])
@login_required
def delete_subscription(sub_id):
    sub = db.get_subscription_by_id(sub_id)
    if not sub or sub['user_id'] != g.current_user['id'] or sub.get('deleted_at'):
        return jsonify({'error': 'Not found'}), 404
    db.delete_subscription(sub_id)
    db.create_notification(
        g.current_user['id'], 'subscription_deleted',
        f"{sub['name']} Silindi",
        f"{sub['name']} aboneliği silindi.",
        sub_id
    )
    return jsonify({'success': True})

@app.route('/api/subscriptions/<int:sub_id>/cancel-reminder', methods=['POST'])
@login_required
def set_cancel_reminder(sub_id):
    uid = g.current_user['id']
    sub = db.get_subscription_by_id(sub_id)
    if not sub or sub['user_id'] != uid or sub.get('deleted_at'):
        return jsonify({'error': 'Not found'}), 404
    active = bool(request.json.get('active', True))
    db.update_subscription(sub_id, cancel_reminder=1 if active else 0)
    if active:
        db.create_notification(
            uid, 'cancel_reminder',
            f"{sub['name']} İptal Hatırlatıcısı",
            f"{sub['name']} için iptal hatırlatıcısı ayarlandı. Yenileme tarihi: {sub['renewal_date']}",
            sub_id
        )
    else:
        db.create_notification(
            uid, 'cancel_reminder',
            f"{sub['name']} Hatırlatıcısı Kaldırıldı",
            f"{sub['name']} için iptal hatırlatıcısı geri alındı.",
            sub_id
        )
    return jsonify({'success': True, 'active': active})

# -----------------------------------------------------------------------------
# NOTIFICATION ROUTES
# -----------------------------------------------------------------------------

@app.route('/api/notifications', methods=['GET'])
@login_required
def get_notifications():
    unread_only = request.args.get('unread', 'false').lower() == 'true'
    return jsonify({'notifications': db.get_user_notifications(g.current_user['id'], unread_only)})

@app.route('/api/notifications/<int:notif_id>', methods=['DELETE'])
@login_required
def delete_notification(notif_id):
    deleted = db.delete_notification(notif_id, g.current_user['id'])
    if not deleted:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'success': True})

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

@app.route('/api/notifications/clear-read', methods=['POST'])
@login_required
def clear_read_notifications():
    count = db.delete_read_notifications(g.current_user['id'])
    return jsonify({'deleted': count})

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
    age = data.get('age')
    if age is not None:
        if not isinstance(age, int) or isinstance(age, bool):
            return jsonify({'error': 'Yaş tam sayı olmalıdır.'}), 400
        if age < 0 or age > 150:
            return jsonify({'error': 'Yaş 0 ile 150 arasında olmalıdır.'}), 400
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
# GMAIL ROUTES
# -----------------------------------------------------------------------------

@app.route('/api/gmail/auth')
@login_required
def gmail_auth():
    if not GMAIL_AVAILABLE:
        return jsonify({'error': 'Gmail kütüphaneleri yüklü değil. pip install -r requirements.txt çalıştırın.'}), 503
    if not GOOGLE_CLIENT_ID or not GOOGLE_CLIENT_SECRET:
        return jsonify({'error': 'Google OAuth kimlik bilgileri .env dosyasında eksik.'}), 503

    flow = Flow.from_client_config(
        {
            'web': {
                'client_id': GOOGLE_CLIENT_ID,
                'client_secret': GOOGLE_CLIENT_SECRET,
                'auth_uri': 'https://accounts.google.com/o/oauth2/auth',
                'token_uri': 'https://oauth2.googleapis.com/token',
                'redirect_uris': [GOOGLE_REDIRECT_URI],
            }
        },
        scopes=GMAIL_SCOPES,
        redirect_uri=GOOGLE_REDIRECT_URI,
    )
    state = db.create_oauth_state(g.current_user['id'])
    auth_url, _ = flow.authorization_url(
        access_type='offline',
        include_granted_scopes='true',
        prompt='consent',
        state=state,
    )
    return jsonify({'auth_url': auth_url})


@app.route('/api/gmail/callback')
def gmail_callback():
    if not GMAIL_AVAILABLE:
        return redirect('/?gmail_error=unavailable')

    state = request.args.get('state', '')
    code  = request.args.get('code', '')
    error = request.args.get('error', '')

    if error or not code:
        return redirect(f'/?gmail_error={error or "cancelled"}')

    if not state:
        return redirect('/?gmail_error=invalid_state')

    user_id = db.consume_oauth_state(state)
    if user_id is None:
        return redirect('/?gmail_error=invalid_state')

    user = db.get_user_by_id(user_id)
    if not user:
        return redirect('/?gmail_error=invalid_user')

    flow = Flow.from_client_config(
        {
            'web': {
                'client_id': GOOGLE_CLIENT_ID,
                'client_secret': GOOGLE_CLIENT_SECRET,
                'auth_uri': 'https://accounts.google.com/o/oauth2/auth',
                'token_uri': 'https://oauth2.googleapis.com/token',
                'redirect_uris': [GOOGLE_REDIRECT_URI],
            }
        },
        scopes=GMAIL_SCOPES,
        redirect_uri=GOOGLE_REDIRECT_URI,
        state=state,
    )
    try:
        flow.fetch_token(code=code)
    except Exception as exc:
        return redirect(f'/?gmail_error=token_fetch_failed')

    creds = flow.credentials
    expiry_str = creds.expiry.isoformat() if creds.expiry else ''

    gmail_email = ''
    try:
        svc = gmail_build('gmail', 'v1', credentials=creds)
        profile = svc.users().getProfile(userId='me').execute()
        gmail_email = profile.get('emailAddress', '')
    except Exception:
        pass

    db.save_gmail_tokens(
        user_id,
        creds.token,
        creds.refresh_token or '',
        expiry_str,
        gmail_email,
    )
    return redirect('/?gmail_connected=1')


@app.route('/api/gmail/status')
@login_required
def gmail_status():
    token_row = db.get_gmail_tokens(g.current_user['id'])
    if not token_row:
        return jsonify({'connected': False})
    return jsonify({
        'connected':    True,
        'gmail_email':  token_row.get('gmail_email', ''),
        'last_scan_at': token_row.get('last_scan_at', ''),
        'can_scan_now': _can_scan_now(token_row.get('last_scan_at', '')),
    })


@app.route('/api/gmail/scan', methods=['POST'])
@login_required
def gmail_scan():
    uid = g.current_user['id']
    token_row = db.get_gmail_tokens(uid)
    if not token_row:
        return jsonify({'error': 'Gmail bağlı değil'}), 400

    if not _can_scan_now(token_row.get('last_scan_at', '')):
        pending = db.get_pending_gmail_detected(uid)
        return jsonify({
            'message': 'Bu pencere için tarama zaten yapıldı',
            'already_scanned': True,
            'pending_count': len(pending),
        })

    detected_list = _scan_gmail_for_subscriptions(uid, token_row)

    added_count = 0
    for det in detected_list:
        if db.is_gmail_name_dismissed(uid, det['name']):
            continue
        if db.is_gmail_name_already_pending(uid, det['name']):
            continue
        db.add_gmail_detected(uid, det['name'], det['email_subject'], det['sender'],
                              det['amount'], det['currency'], det['category'],
                              det['color'], det['icon'])
        added_count += 1

    db.update_gmail_last_scan(uid, datetime.datetime.now().isoformat())
    pending = db.get_pending_gmail_detected(uid)
    return jsonify({
        'scanned': True,
        'new_detections': added_count,
        'pending_count': len(pending),
    })


@app.route('/api/gmail/pending')
@login_required
def gmail_pending():
    pending = db.get_pending_gmail_detected(g.current_user['id'])
    return jsonify({'pending': pending})


@app.route('/api/gmail/confirm/<int:detected_id>', methods=['POST'])
@login_required
def gmail_confirm(detected_id):
    uid = g.current_user['id']
    pending = db.get_pending_gmail_detected(uid)
    item = next((p for p in pending if p['id'] == detected_id), None)
    if not item:
        return jsonify({'error': 'Bulunamadı'}), 404

    today = datetime.date.today()
    renewal_date = (today + datetime.timedelta(days=30)).isoformat()

    sub = db.create_subscription(
        uid,
        name=item['name'],
        description=f"Gmail ile tespit edildi: {item['email_subject'][:80]}",
        amount=item['amount'] or 0,
        currency=item['currency'],
        frequency='monthly',
        category=item['category'],
        status='active',
        payment_method='card',
        renewal_date=renewal_date,
        icon=item['icon'],
        color=item['color'],
        notes=f"Gönderen: {item['sender'][:100]}",
    )
    db.create_notification(uid, 'subscription_added',
                           'Gmail ile Tespit Edildi',
                           f"{item['name']} aboneliği eklendi.", sub['id'])
    db.update_gmail_detected_status(detected_id, 'added')
    return jsonify({'subscription': sub})


@app.route('/api/gmail/dismiss/<int:detected_id>', methods=['POST'])
@login_required
def gmail_dismiss(detected_id):
    uid = g.current_user['id']
    pending = db.get_pending_gmail_detected(uid)
    item = next((p for p in pending if p['id'] == detected_id), None)
    if not item:
        return jsonify({'error': 'Bulunamadı'}), 404
    db.update_gmail_detected_status(detected_id, 'dismissed')
    return jsonify({'success': True})


@app.route('/api/gmail/disconnect', methods=['POST'])
@login_required
def gmail_disconnect():
    db.delete_gmail_tokens(g.current_user['id'])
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
            