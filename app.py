#!/usr/bin/env python3
"""
Subscription Detector - Full Stack Application
===============================================
Backend: Flask + SQLite
Frontend: Single Page Application (HTML/CSS/JS)

Features:
- RESTful API with full CRUD operations
- JWT authentication
- SQLite database with proper schema
- Turkish/English i18n
- Light/Dark theme support
- Data export/import (JSON)
- Demo data seeding

Run: python app.py
"""

import os
import json
import sqlite3
import hashlib
import secrets
import datetime
from functools import wraps
from pathlib import Path
from flask import Flask, request, jsonify, g, send_from_directory, make_response
from flask_cors import CORS

# =============================================================================
# CONFIGURATION
# =============================================================================

BASE_DIR = Path(__file__).parent
DB_PATH = BASE_DIR / "subscriptions.db"
STATIC_DIR = BASE_DIR / "static"

app = Flask(__name__, static_folder=str(STATIC_DIR))
CORS(app)
app.config['SECRET_KEY'] = secrets.token_hex(32)
app.config['JWT_EXPIRATION_HOURS'] = 168  # 7 days

# =============================================================================
# DATABASE LAYER
# =============================================================================

class Database:
    """SQLite database manager with full CRUD operations."""

    def __init__(self, db_path: str = None):
        self.db_path = str(db_path or DB_PATH)
        self.init_db()

    def get_connection(self):
        """Get database connection with row factory."""
        if 'db' not in g:
            g.db = sqlite3.connect(self.db_path)
            g.db.row_factory = sqlite3.Row
        return g.db

    def close_connection(self):
        """Close database connection."""
        db = g.pop('db', None)
        if db is not None:
            db.close()

    def init_db(self):
        """Initialize database tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                name TEXT DEFAULT '',
                avatar_url TEXT DEFAULT '',
                language TEXT DEFAULT 'tr',
                theme TEXT DEFAULT 'dark',
                currency TEXT DEFAULT 'TRY',
                budget_limit REAL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Subscriptions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS subscriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                description TEXT DEFAULT '',
                amount REAL NOT NULL,
                currency TEXT DEFAULT 'TRY',
                frequency TEXT DEFAULT 'monthly',
                category TEXT DEFAULT 'other',
                status TEXT DEFAULT 'active',
                payment_method TEXT DEFAULT 'card',
                renewal_date DATE,
                trial_end_date DATE,
                icon TEXT DEFAULT 'subscriptions',
                color TEXT DEFAULT '#515e7a',
                notes TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        # Price history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                subscription_id INTEGER NOT NULL,
                old_amount REAL,
                new_amount REAL NOT NULL,
                changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (subscription_id) REFERENCES subscriptions(id) ON DELETE CASCADE
            )
        ''')

        # Notifications table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                type TEXT NOT NULL,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                subscription_id INTEGER,
                is_read BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (subscription_id) REFERENCES subscriptions(id) ON DELETE SET NULL
            )
        ''')

        # Settings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE NOT NULL,
                email_notifications BOOLEAN DEFAULT 1,
                push_notifications BOOLEAN DEFAULT 1,
                price_alerts BOOLEAN DEFAULT 1,
                renewal_reminders BOOLEAN DEFAULT 1,
                budget_alerts BOOLEAN DEFAULT 1,
                auto_detect BOOLEAN DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        conn.commit()
        conn.close()

    # --- USER OPERATIONS ---

    def create_user(self, email: str, password: str, name: str = "", 
                   language: str = "tr", theme: str = "dark", currency: str = "TRY") -> dict:
        """Create a new user."""
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        try:
            cursor.execute('''
                INSERT INTO users (email, password_hash, name, language, theme, currency)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (email, password_hash, name, language, theme, currency))
            user_id = cursor.lastrowid

            # Create default settings
            cursor.execute('''
                INSERT INTO settings (user_id) VALUES (?)
            ''', (user_id,))

            conn.commit()
            return self.get_user_by_id(user_id)
        except sqlite3.IntegrityError:
            return None
        finally:
            conn.close()

    def get_user_by_id(self, user_id: int) -> dict:
        """Get user by ID."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_user_by_email(self, email: str) -> dict:
        """Get user by email."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def verify_password(self, email: str, password: str) -> dict:
        """Verify user password."""
        user = self.get_user_by_email(email)
        if not user:
            return None

        password_hash = hashlib.sha256(password.encode()).hexdigest()
        if user['password_hash'] == password_hash:
            return user
        return None

    def update_user(self, user_id: int, **kwargs) -> dict:
        """Update user fields."""
        allowed = {'name', 'avatar_url', 'language', 'theme', 'currency', 'budget_limit'}
        updates = {k: v for k, v in kwargs.items() if k in allowed}
        if not updates:
            return self.get_user_by_id(user_id)

        set_clause = ', '.join(f'{k} = ?' for k in updates)
        values = list(updates.values()) + [user_id]

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(f'''
            UPDATE users SET {set_clause}, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', values)
        conn.commit()
        conn.close()
        return self.get_user_by_id(user_id)

    # --- SUBSCRIPTION OPERATIONS ---

    def create_subscription(self, user_id: int, **kwargs) -> dict:
        """Create a new subscription."""
        allowed = {'name', 'description', 'amount', 'currency', 'frequency', 
                   'category', 'status', 'payment_method', 'renewal_date', 
                   'trial_end_date', 'icon', 'color', 'notes'}
        data = {k: v for k, v in kwargs.items() if k in allowed}
        data['user_id'] = user_id

        columns = ', '.join(data.keys())
        placeholders = ', '.join('?' for _ in data)

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        cursor.execute(f'''
            INSERT INTO subscriptions ({columns})
            VALUES ({placeholders})
        ''', list(data.values()))
        sub_id = cursor.lastrowid

        # Add price history entry
        cursor.execute('''
            INSERT INTO price_history (subscription_id, new_amount)
            VALUES (?, ?)
        ''', (sub_id, data.get('amount', 0)))

        conn.commit()
        result = self.get_subscription_by_id(sub_id)
        conn.close()
        return result

    def get_subscription_by_id(self, sub_id: int) -> dict:
        """Get subscription by ID."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM subscriptions WHERE id = ?', (sub_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_user_subscriptions(self, user_id: int, status: str = None) -> list:
        """Get all subscriptions for a user."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if status:
            cursor.execute('''
                SELECT * FROM subscriptions 
                WHERE user_id = ? AND status = ?
                ORDER BY renewal_date ASC
            ''', (user_id, status))
        else:
            cursor.execute('''
                SELECT * FROM subscriptions 
                WHERE user_id = ?
                ORDER BY renewal_date ASC
            ''', (user_id,))

        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    def update_subscription(self, sub_id: int, **kwargs) -> dict:
        """Update subscription fields."""
        allowed = {'name', 'description', 'amount', 'currency', 'frequency',
                   'category', 'status', 'payment_method', 'renewal_date',
                   'trial_end_date', 'icon', 'color', 'notes'}
        updates = {k: v for k, v in kwargs.items() if k in allowed}
        if not updates:
            return self.get_subscription_by_id(sub_id)

        # Check if amount changed
        old_sub = self.get_subscription_by_id(sub_id)
        if old_sub and 'amount' in updates and updates['amount'] != old_sub['amount']:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO price_history (subscription_id, old_amount, new_amount)
                VALUES (?, ?, ?)
            ''', (sub_id, old_sub['amount'], updates['amount']))
            conn.commit()
            conn.close()

        set_clause = ', '.join(f'{k} = ?' for k in updates)
        values = list(updates.values()) + [sub_id]

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute(f'''
            UPDATE subscriptions SET {set_clause}, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', values)
        conn.commit()
        conn.close()
        return self.get_subscription_by_id(sub_id)

    def delete_subscription(self, sub_id: int) -> bool:
        """Delete a subscription."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM subscriptions WHERE id = ?', (sub_id,))
        conn.commit()
        affected = cursor.rowcount > 0
        conn.close()
        return affected

    def get_upcoming_renewals(self, user_id: int, days: int = 7) -> list:
        """Get subscriptions renewing in the next N days."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM subscriptions 
            WHERE user_id = ? 
            AND status = 'active'
            AND renewal_date <= date('now', '+{} days')
            AND renewal_date >= date('now')
            ORDER BY renewal_date ASC
        '''.format(days), (user_id,))
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    def get_monthly_total(self, user_id: int) -> float:
        """Calculate total monthly spending."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                SUM(CASE 
                    WHEN frequency = 'monthly' THEN amount
                    WHEN frequency = 'annual' THEN amount / 12
                    WHEN frequency = 'weekly' THEN amount * 4.33
                    WHEN frequency = 'daily' THEN amount * 30
                    ELSE amount
                END) as total
            FROM subscriptions 
            WHERE user_id = ? AND status = 'active'
        ''', (user_id,))
        result = cursor.fetchone()
        conn.close()
        return result['total'] or 0

    def get_category_breakdown(self, user_id: int) -> list:
        """Get spending breakdown by category."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                category,
                COUNT(*) as count,
                SUM(CASE 
                    WHEN frequency = 'monthly' THEN amount
                    WHEN frequency = 'annual' THEN amount / 12
                    WHEN frequency = 'weekly' THEN amount * 4.33
                    ELSE amount
                END) as monthly_total
            FROM subscriptions 
            WHERE user_id = ? AND status = 'active'
            GROUP BY category
            ORDER BY monthly_total DESC
        ''', (user_id,))
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    # --- NOTIFICATION OPERATIONS ---

    def create_notification(self, user_id: int, type_: str, title: str, 
                            message: str, subscription_id: int = None):
        """Create a notification."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO notifications (user_id, type, title, message, subscription_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, type_, title, message, subscription_id))
        conn.commit()
        conn.close()

    def get_user_notifications(self, user_id: int, unread_only: bool = False) -> list:
        """Get user notifications."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()

        if unread_only:
            cursor.execute('''
                SELECT * FROM notifications 
                WHERE user_id = ? AND is_read = 0
                ORDER BY created_at DESC
            ''', (user_id,))
        else:
            cursor.execute('''
                SELECT * FROM notifications 
                WHERE user_id = ?
                ORDER BY created_at DESC
                LIMIT 50
            ''', (user_id,))

        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    def mark_notification_read(self, notif_id: int) -> bool:
        """Mark notification as read."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE notifications SET is_read = 1 WHERE id = ?
        ''', (notif_id,))
        conn.commit()
        affected = cursor.rowcount > 0
        conn.close()
        return affected

    def mark_all_notifications_read(self, user_id: int) -> int:
        """Mark all notifications as read."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE notifications SET is_read = 1 WHERE user_id = ? AND is_read = 0
        ''', (user_id,))
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected

    def get_unread_count(self, user_id: int) -> int:
        """Get unread notification count."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT COUNT(*) as count FROM notifications 
            WHERE user_id = ? AND is_read = 0
        ''', (user_id,))
        result = cursor.fetchone()
        conn.close()
        return result[0]

    # --- ANALYTICS ---

    def get_spending_trend(self, user_id: int, months: int = 6) -> list:
        """Get monthly spending trend."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT 
                strftime('%Y-%m', created_at) as month,
                SUM(CASE 
                    WHEN frequency = 'monthly' THEN amount
                    WHEN frequency = 'annual' THEN amount / 12
                    WHEN frequency = 'weekly' THEN amount * 4.33
                    ELSE amount
                END) as total
            FROM subscriptions 
            WHERE user_id = ? AND status = 'active'
            AND created_at >= date('now', '-{} months')
            GROUP BY month
            ORDER BY month
        '''.format(months), (user_id,))
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    def get_price_history(self, subscription_id: int) -> list:
        """Get price history for a subscription."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM price_history 
            WHERE subscription_id = ?
            ORDER BY changed_at ASC
        ''', (subscription_id,))
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    # --- SEED DATA ---

    def seed_demo_data(self, user_id: int):
        """Seed demo subscriptions for a user."""
        demo_subs = [
            {
                'name': 'Netflix Premium',
                'description': '4K Ultra HD streaming',
                'amount': 149.90,
                'currency': 'TRY',
                'frequency': 'monthly',
                'category': 'entertainment',
                'status': 'active',
                'payment_method': 'card',
                'renewal_date': '2026-05-23',
                'icon': 'movie',
                'color': '#e50914',
                'notes': 'Family plan shared with 3 people'
            },
            {
                'name': 'Spotify Family',
                'description': 'Music streaming for family',
                'amount': 59.99,
                'currency': 'TRY',
                'frequency': 'monthly',
                'category': 'music',
                'status': 'active',
                'payment_method': 'card',
                'renewal_date': '2026-05-15',
                'icon': 'music_note',
                'color': '#1db954',
                'notes': '6 accounts included'
            },
            {
                'name': 'Adobe Creative Cloud',
                'description': 'All apps plan',
                'amount': 899.99,
                'currency': 'TRY',
                'frequency': 'annual',
                'category': 'software',
                'status': 'active',
                'payment_method': 'card',
                'renewal_date': '2026-08-20',
                'icon': 'design_services',
                'color': '#ff0000',
                'notes': 'Photography + Design apps'
            },
            {
                'name': 'iCloud+',
                'description': '2TB storage plan',
                'amount': 64.99,
                'currency': 'TRY',
                'frequency': 'monthly',
                'category': 'cloud',
                'status': 'active',
                'payment_method': 'apple',
                'renewal_date': '2026-05-18',
                'icon': 'cloud',
                'color': '#007aff',
                'notes': 'Shared with family'
            },
            {
                'name': 'YouTube Premium',
                'description': 'Ad-free videos',
                'amount': 79.99,
                'currency': 'TRY',
                'frequency': 'monthly',
                'category': 'entertainment',
                'status': 'active',
                'payment_method': 'card',
                'renewal_date': '2026-05-25',
                'icon': 'play_circle',
                'color': '#ff0000',
                'notes': 'Includes YouTube Music'
            },
            {
                'name': 'Notion Pro',
                'description': 'Workspace tool',
                'amount': 96.00,
                'currency': 'USD',
                'frequency': 'annual',
                'category': 'software',
                'status': 'active',
                'payment_method': 'card',
                'renewal_date': '2026-11-10',
                'icon': 'notes',
                'color': '#000000',
                'notes': 'Personal productivity'
            }
        ]

        for sub_data in demo_subs:
            self.create_subscription(user_id, **sub_data)

        # Seed notifications
        demo_notifications = [
            ('renewal', 'Netflix', '149 TL will be charged tomorrow', 1),
            ('price_change', 'YouTube Premium', 'Price increased from 59.99 to 79.99', 5),
            ('trial_ending', 'Scribd', 'Trial ends in 2 days. 99 TL will be charged if not cancelled.', None),
        ]

        for type_, title, message, sub_id in demo_notifications:
            self.create_notification(user_id, type_, title, message, sub_id)


# Initialize database
db = Database()

# =============================================================================
# AUTHENTICATION HELPERS
# =============================================================================

def generate_token(user_id: int) -> str:
    """Generate JWT-like token."""
    import base64
    payload = {
        'user_id': user_id,
        'exp': (datetime.datetime.now() + datetime.timedelta(hours=app.config['JWT_EXPIRATION_HOURS'])).isoformat()
    }
    payload_json = json.dumps(payload)
    payload_b64 = base64.b64encode(payload_json.encode()).decode()
    signature = hashlib.sha256((payload_b64 + app.config['SECRET_KEY']).encode()).hexdigest()
    return f"{payload_b64}.{signature}"

def verify_token(token: str) -> dict:
    """Verify token and return payload."""
    if not token:
        return None
    try:
        parts = token.split('.')
        if len(parts) != 2:
            return None
        payload_b64, signature = parts
        expected_sig = hashlib.sha256((payload_b64 + app.config['SECRET_KEY']).encode()).hexdigest()
        if signature != expected_sig:
            return None
        payload_json = base64.b64decode(payload_b64).decode()
        payload = json.loads(payload_json)
        exp = datetime.datetime.fromisoformat(payload['exp'])
        if datetime.datetime.now() > exp:
            return None
        return payload
    except Exception:
        return None

def get_current_user():
    """Get current user from request."""
    auth_header = request.headers.get('Authorization', '')
    if auth_header.startswith('Bearer '):
        token = auth_header[7:]
    else:
        token = request.cookies.get('auth_token', '')

    payload = verify_token(token)
    if not payload:
        return None

    return db.get_user_by_id(payload['user_id'])

def login_required(f):
    """Decorator to require login."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user = get_current_user()
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        g.current_user = user
        return f(*args, **kwargs)
    return decorated_function

# =============================================================================
# API ROUTES - AUTHENTICATION
# =============================================================================

@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register a new user."""
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')
    name = data.get('name', '')
    language = data.get('language', 'tr')
    theme = data.get('theme', 'dark')

    if not email or not password:
        return jsonify({'error': 'Email and password required'}), 400

    if len(password) < 6:
        return jsonify({'error': 'Password must be at least 6 characters'}), 400

    user = db.create_user(email, password, name, language, theme)
    if not user:
        return jsonify({'error': 'Email already exists'}), 409

    # Seed demo data
    db.seed_demo_data(user['id'])

    token = generate_token(user['id'])

    response = make_response(jsonify({
        'success': True,
        'user': {k: v for k, v in user.items() if k != 'password_hash'},
        'token': token
    }))
    response.set_cookie('auth_token', token, httponly=True, samesite='Lax', max_age=60*60*24*7)
    return response

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user."""
    data = request.get_json()
    email = data.get('email', '').strip().lower()
    password = data.get('password', '')

    user = db.verify_password(email, password)
    if not user:
        return jsonify({'error': 'Invalid email or password'}), 401

    token = generate_token(user['id'])

    response = make_response(jsonify({
        'success': True,
        'user': {k: v for k, v in user.items() if k != 'password_hash'},
        'token': token
    }))
    response.set_cookie('auth_token', token, httponly=True, samesite='Lax', max_age=60*60*24*7)
    return response

@app.route('/api/auth/me', methods=['GET'])
@login_required
def get_me():
    """Get current user info."""
    user = g.current_user
    return jsonify({
        'user': {k: v for k, v in user.items() if k != 'password_hash'}
    })

@app.route('/api/auth/logout', methods=['POST'])
def logout():
    """Logout user."""
    response = make_response(jsonify({'success': True}))
    response.delete_cookie('auth_token')
    return response

# =============================================================================
# API ROUTES - SUBSCRIPTIONS
# =============================================================================

@app.route('/api/subscriptions', methods=['GET'])
@login_required
def get_subscriptions():
    """Get all subscriptions for current user."""
    status = request.args.get('status')
    subs = db.get_user_subscriptions(g.current_user['id'], status)
    return jsonify({'subscriptions': subs})

@app.route('/api/subscriptions', methods=['POST'])
@login_required
def create_subscription_api():
    """Create a new subscription."""
    data = request.get_json()
    data['user_id'] = g.current_user['id']

    required = ['name', 'amount']
    for field in required:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400

    sub = db.create_subscription(g.current_user['id'], **data)

    # Create notification
    db.create_notification(
        g.current_user['id'],
        'subscription_added',
        'New Subscription',
        f"{sub['name']} has been added to your tracker.",
        sub['id']
    )

    return jsonify({'subscription': sub}), 201

@app.route('/api/subscriptions/<int:sub_id>', methods=['GET'])
@login_required
def get_subscription(sub_id):
    """Get a specific subscription."""
    sub = db.get_subscription_by_id(sub_id)
    if not sub or sub['user_id'] != g.current_user['id']:
        return jsonify({'error': 'Not found'}), 404
    return jsonify({'subscription': sub})

@app.route('/api/subscriptions/<int:sub_id>', methods=['PUT'])
@login_required
def update_subscription_api(sub_id):
    """Update a subscription."""
    sub = db.get_subscription_by_id(sub_id)
    if not sub or sub['user_id'] != g.current_user['id']:
        return jsonify({'error': 'Not found'}), 404

    data = request.get_json()
    updated = db.update_subscription(sub_id, **data)
    return jsonify({'subscription': updated})

@app.route('/api/subscriptions/<int:sub_id>', methods=['DELETE'])
@login_required
def delete_subscription_api(sub_id):
    """Delete a subscription."""
    sub = db.get_subscription_by_id(sub_id)
    if not sub or sub['user_id'] != g.current_user['id']:
        return jsonify({'error': 'Not found'}), 404

    db.delete_subscription(sub_id)
    return jsonify({'success': True})

@app.route('/api/subscriptions/stats', methods=['GET'])
@login_required
def get_subscription_stats():
    """Get subscription statistics."""
    user_id = g.current_user['id']
    monthly_total = db.get_monthly_total(user_id)
    category_breakdown = db.get_category_breakdown(user_id)
    upcoming = db.get_upcoming_renewals(user_id, 7)

    return jsonify({
        'monthly_total': monthly_total,
        'category_breakdown': category_breakdown,
        'upcoming_renewals': len(upcoming),
        'active_count': len(db.get_user_subscriptions(user_id, 'active'))
    })

# =============================================================================
# API ROUTES - NOTIFICATIONS
# =============================================================================

@app.route('/api/notifications', methods=['GET'])
@login_required
def get_notifications():
    """Get notifications for current user."""
    unread_only = request.args.get('unread', 'false').lower() == 'true'
    notifs = db.get_user_notifications(g.current_user['id'], unread_only)
    return jsonify({'notifications': notifs})

@app.route('/api/notifications/<int:notif_id>/read', methods=['POST'])
@login_required
def mark_notification_read_api(notif_id):
    """Mark a notification as read."""
    db.mark_notification_read(notif_id)
    return jsonify({'success': True})

@app.route('/api/notifications/read-all', methods=['POST'])
@login_required
def mark_all_read_api():
    """Mark all notifications as read."""
    count = db.mark_all_notifications_read(g.current_user['id'])
    return jsonify({'marked_read': count})

@app.route('/api/notifications/unread-count', methods=['GET'])
@login_required
def get_unread_count_api():
    """Get unread notification count."""
    count = db.get_unread_count(g.current_user['id'])
    return jsonify({'count': count})

# =============================================================================
# API ROUTES - USER SETTINGS
# =============================================================================

@app.route('/api/user', methods=['PUT'])
@login_required
def update_user_api():
    """Update user profile."""
    data = request.get_json()
    allowed = {'name', 'avatar_url', 'language', 'theme', 'currency', 'budget_limit'}
    updates = {k: v for k, v in data.items() if k in allowed}

    if not updates:
        return jsonify({'error': 'No valid fields to update'}), 400

    user = db.update_user(g.current_user['id'], **updates)
    return jsonify({
        'user': {k: v for k, v in user.items() if k != 'password_hash'}
    })

@app.route('/api/user/settings', methods=['GET'])
@login_required
def get_user_settings():
    """Get user settings."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM settings WHERE user_id = ?', (g.current_user['id'],))
    row = cursor.fetchone()
    conn.close()

    if row:
        return jsonify({'settings': dict(row)})
    return jsonify({'settings': {}})

@app.route('/api/user/settings', methods=['PUT'])
@login_required
def update_user_settings():
    """Update user settings."""
    data = request.get_json()
    allowed = {'email_notifications', 'push_notifications', 'price_alerts', 
               'renewal_reminders', 'budget_alerts', 'auto_detect'}
    updates = {k: v for k, v in data.items() if k in allowed}

    if not updates:
        return jsonify({'error': 'No valid fields to update'}), 400

    set_clause = ', '.join(f'{k} = ?' for k in updates)
    values = list(updates.values()) + [g.current_user['id']]

    conn = sqlite3.connect(str(DB_PATH))
    cursor = conn.cursor()
    cursor.execute(f'''
        UPDATE settings SET {set_clause}
        WHERE user_id = ?
    ''', values)
    conn.commit()
    conn.close()

    return jsonify({'success': True})

# =============================================================================
# API ROUTES - DATA EXPORT/IMPORT
# =============================================================================

@app.route('/api/data/export', methods=['GET'])
@login_required
def export_data_api():
    """Export all user data."""
    user_id = g.current_user['id']

    data = {
        'user': {k: v for k, v in g.current_user.items() if k != 'password_hash'},
        'subscriptions': db.get_user_subscriptions(user_id),
        'notifications': db.get_user_notifications(user_id),
        'export_date': datetime.datetime.now().isoformat()
    }

    return jsonify(data)

@app.route('/api/data/import', methods=['POST'])
@login_required
def import_data_api():
    """Import user data."""
    data = request.get_json()
    user_id = g.current_user['id']

    if 'subscriptions' in data:
        for sub in data['subscriptions']:
            sub['user_id'] = user_id
            db.create_subscription(user_id, **sub)

    return jsonify({'success': True, 'imported': len(data.get('subscriptions', []))})

# =============================================================================
# STATIC FILES & FRONTEND
# =============================================================================

@app.route('/')
def index():
    """Serve the main application."""
    return send_from_directory(str(STATIC_DIR), 'index.html')

@app.route('/<path:path>')
def static_files(path):
    """Serve static files."""
    return send_from_directory(str(STATIC_DIR), path)

# =============================================================================
# ERROR HANDLERS
# =============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

# =============================================================================
# MAIN
# =============================================================================

if __name__ == '__main__':
    # Ensure static directory exists
    STATIC_DIR.mkdir(exist_ok=True)

    print("=" * 60)
    print("Subscription Detector - Backend Server")
    print("=" * 60)
    print(f"Database: {DB_PATH}")
    print(f"Static: {STATIC_DIR}")
    print("API Endpoints:")
    print("  POST /api/auth/register    - Register new user")
    print("  POST /api/auth/login       - Login")
    print("  GET  /api/auth/me          - Get current user")
    print("  POST /api/auth/logout      - Logout")
    print("  GET  /api/subscriptions    - List subscriptions")
    print("  POST /api/subscriptions    - Create subscription")
    print("  GET  /api/subscriptions/<id> - Get subscription")
    print("  PUT  /api/subscriptions/<id>   - Update subscription")
    print("  DEL  /api/subscriptions/<id>   - Delete subscription")
    print("  GET  /api/notifications    - List notifications")
    print("  GET  /api/data/export      - Export data")
    print("=" * 60)
    print("Server running at http://localhost:5000")
    print("=" * 60)

    app.run(debug=True, host='0.0.0.0', port=5000)
