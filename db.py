import sqlite3
import datetime
import calendar
from pathlib import Path

DB_PATH = Path(__file__).parent / "subscriptions.db"


class Database:
    def __init__(self, db_path: Path = None):
        self.db_path = str(db_path or DB_PATH)
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                name TEXT DEFAULT '',
                surname TEXT DEFAULT '',
                gender TEXT DEFAULT '',
                age INTEGER DEFAULT 0,
                avatar_url TEXT DEFAULT '',
                language TEXT DEFAULT 'tr',
                theme TEXT DEFAULT 'dark',
                currency TEXT DEFAULT 'TRY',
                budget_limit REAL DEFAULT 0,
                gmail_connected BOOLEAN DEFAULT 0,
                gmail_email TEXT DEFAULT '',
                onboarding_done BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        existing_cols = [row[1] for row in cursor.execute("PRAGMA table_info(users)").fetchall()]
        for col, definition in [
            ('surname', 'TEXT DEFAULT ""'),
            ('gender', 'TEXT DEFAULT ""'),
            ('age', 'INTEGER DEFAULT 0'),
            ('gmail_connected', 'BOOLEAN DEFAULT 0'),
            ('gmail_email', 'TEXT DEFAULT ""'),
            ('onboarding_done', 'BOOLEAN DEFAULT 0'),
        ]:
            if col not in existing_cols:
                cursor.execute(f'ALTER TABLE users ADD COLUMN {col} {definition}')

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

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS gmail_tokens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER UNIQUE NOT NULL,
                access_token TEXT NOT NULL,
                refresh_token TEXT DEFAULT '',
                token_expiry TEXT DEFAULT '',
                gmail_email TEXT DEFAULT '',
                last_scan_at TEXT DEFAULT '',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS gmail_detected (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                name TEXT NOT NULL,
                email_subject TEXT DEFAULT '',
                sender TEXT DEFAULT '',
                amount REAL DEFAULT 0,
                currency TEXT DEFAULT 'TRY',
                category TEXT DEFAULT 'other',
                color TEXT DEFAULT '#515e7a',
                icon TEXT DEFAULT 'subscriptions',
                detected_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'pending',
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS payment_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                subscription_id INTEGER NOT NULL,
                amount REAL NOT NULL,
                currency TEXT DEFAULT 'TRY',
                paid_at DATE NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (subscription_id) REFERENCES subscriptions(id) ON DELETE CASCADE
            )
        ''')

        conn.commit()
        conn.close()

    # -------------------------------------------------------------------------
    # USER
    # -------------------------------------------------------------------------

    def create_user(self, email, password_hash, name="", language="tr", theme="dark", currency="TRY"):
        conn = self._connect()
        cursor = conn.cursor()
        try:
            cursor.execute('''
                INSERT INTO users (email, password_hash, name, language, theme, currency)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (email, password_hash, name, language, theme, currency))
            user_id = cursor.lastrowid
            cursor.execute('INSERT INTO settings (user_id) VALUES (?)', (user_id,))
            conn.commit()
            return self.get_user_by_id(user_id)
        except sqlite3.IntegrityError:
            return None
        finally:
            conn.close()

    def get_user_by_id(self, user_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_user_by_email(self, email):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def update_user(self, user_id, **kwargs):
        allowed = {'name', 'surname', 'gender', 'age', 'avatar_url', 'language',
                   'theme', 'currency', 'budget_limit', 'gmail_connected', 'gmail_email', 'onboarding_done'}
        updates = {k: v for k, v in kwargs.items() if k in allowed}
        if not updates:
            return self.get_user_by_id(user_id)

        set_clause = ', '.join(f'{k} = ?' for k in updates)
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            f'UPDATE users SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
            [*updates.values(), user_id]
        )
        conn.commit()
        conn.close()
        return self.get_user_by_id(user_id)

    # -------------------------------------------------------------------------
    # SUBSCRIPTIONS
    # -------------------------------------------------------------------------

    def create_subscription(self, user_id, **kwargs):
        allowed = {'name', 'description', 'amount', 'currency', 'frequency',
                   'category', 'status', 'payment_method', 'renewal_date',
                   'trial_end_date', 'icon', 'color', 'notes'}
        data = {k: v for k, v in kwargs.items() if k in allowed}
        data['user_id'] = user_id

        columns = ', '.join(data.keys())
        placeholders = ', '.join('?' for _ in data)

        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            f'INSERT INTO subscriptions ({columns}) VALUES ({placeholders})',
            list(data.values())
        )
        sub_id = cursor.lastrowid
        cursor.execute(
            'INSERT INTO price_history (subscription_id, new_amount) VALUES (?, ?)',
            (sub_id, data.get('amount', 0))
        )
        conn.commit()
        conn.close()
        return self.get_subscription_by_id(sub_id)

    def get_subscription_by_id(self, sub_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM subscriptions WHERE id = ?', (sub_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_user_subscriptions(self, user_id, status=None):
        current_month = datetime.date.today().strftime('%Y-%m')
        conn = self._connect()
        cursor = conn.cursor()
        paid_subquery = '''
            (SELECT DISTINCT subscription_id FROM payment_history
             WHERE strftime('%Y-%m', paid_at) = ?)
        '''
        if status:
            cursor.execute(f'''
                SELECT s.*,
                       CASE WHEN ph.subscription_id IS NOT NULL THEN 1 ELSE 0 END AS paid_this_month
                FROM subscriptions s
                LEFT JOIN {paid_subquery} ph ON ph.subscription_id = s.id
                WHERE s.user_id = ? AND s.status = ?
                ORDER BY s.renewal_date ASC
            ''', (current_month, user_id, status))
        else:
            cursor.execute(f'''
                SELECT s.*,
                       CASE WHEN ph.subscription_id IS NOT NULL THEN 1 ELSE 0 END AS paid_this_month
                FROM subscriptions s
                LEFT JOIN {paid_subquery} ph ON ph.subscription_id = s.id
                WHERE s.user_id = ?
                ORDER BY s.renewal_date ASC
            ''', (current_month, user_id))
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    def get_recently_paid_this_month(self, user_id: int, limit: int = 3) -> list:
        """Return up to `limit` subscriptions paid this month, newest first, each with paid_at."""
        today = datetime.date.today()
        current_month = today.strftime('%Y-%m')
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*, ph.paid_at
            FROM subscriptions s
            JOIN (
                SELECT subscription_id, MAX(paid_at) AS paid_at
                FROM payment_history
                WHERE user_id = ?
                  AND strftime('%Y-%m', paid_at) = ?
                  AND paid_at <= ?
                GROUP BY subscription_id
            ) ph ON ph.subscription_id = s.id
            WHERE s.user_id = ?
            ORDER BY ph.paid_at DESC
            LIMIT ?
        ''', (user_id, current_month, today.isoformat(), user_id, limit))
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    def get_paid_this_month_count(self, user_id: int) -> int:
        """Count distinct subscriptions with a payment recorded this calendar month."""
        current_month = datetime.date.today().strftime('%Y-%m')
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT COUNT(DISTINCT subscription_id)
            FROM payment_history
            WHERE user_id = ? AND strftime('%Y-%m', paid_at) = ?
        ''', (user_id, current_month))
        result = cursor.fetchone()
        conn.close()
        return result[0] or 0

    def get_upcoming_unpaid_this_month_count(self, user_id: int) -> int:
        """Count active subs whose renewal_date is still in the current month and unpaid."""
        today = datetime.date.today()
        current_month = today.strftime('%Y-%m')
        _, last_day = calendar.monthrange(today.year, today.month)
        month_end = today.replace(day=last_day).isoformat()
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT COUNT(s.id)
            FROM subscriptions s
            WHERE s.user_id = ? AND s.status = 'active'
              AND s.renewal_date > ? AND s.renewal_date <= ?
              AND NOT EXISTS (
                  SELECT 1 FROM payment_history ph
                  WHERE ph.subscription_id = s.id
                    AND strftime('%Y-%m', ph.paid_at) = ?
              )
        ''', (user_id, today.isoformat(), month_end, current_month))
        result = cursor.fetchone()
        conn.close()
        return result[0] or 0

    def update_subscription(self, sub_id, **kwargs):
        allowed = {'name', 'description', 'amount', 'currency', 'frequency',
                   'category', 'status', 'payment_method', 'renewal_date',
                   'trial_end_date', 'icon', 'color', 'notes'}
        updates = {k: v for k, v in kwargs.items() if k in allowed}
        if not updates:
            return self.get_subscription_by_id(sub_id)

        old_sub = self.get_subscription_by_id(sub_id)
        if old_sub and 'amount' in updates and updates['amount'] != old_sub['amount']:
            conn = self._connect()
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO price_history (subscription_id, old_amount, new_amount) VALUES (?, ?, ?)',
                (sub_id, old_sub['amount'], updates['amount'])
            )
            conn.commit()
            conn.close()

        set_clause = ', '.join(f'{k} = ?' for k in updates)
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            f'UPDATE subscriptions SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
            [*updates.values(), sub_id]
        )
        conn.commit()
        conn.close()
        return self.get_subscription_by_id(sub_id)

    def delete_subscription(self, sub_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM subscriptions WHERE id = ?', (sub_id,))
        conn.commit()
        affected = cursor.rowcount > 0
        conn.close()
        return affected

    def get_upcoming_renewals(self, user_id, days=7):
        conn = self._connect()
        cursor = conn.cursor()
        # days is always int, used inside date() — not injectable via ?
        cursor.execute(f'''
            SELECT * FROM subscriptions
            WHERE user_id = ?
              AND status = 'active'
              AND renewal_date >= date('now')
              AND renewal_date <= date('now', '+{int(days)} days')
            ORDER BY renewal_date ASC
        ''', (user_id,))
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    def get_monthly_total(self, user_id: int) -> float:
        """Returns total payments actually made in the current calendar month."""
        return self.get_current_month_paid(user_id)

    def get_theoretical_monthly(self, user_id: int) -> float:
        """Returns sum of all active subscriptions normalized to monthly (for reference)."""
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT SUM(
                CASE frequency
                    WHEN 'monthly' THEN amount
                    WHEN 'annual'  THEN amount / 12
                    WHEN 'weekly'  THEN amount * 4.33
                    WHEN 'daily'   THEN amount * 30
                    ELSE amount
                END
            ) as total
            FROM subscriptions
            WHERE user_id = ? AND status = 'active'
        ''', (user_id,))
        result = cursor.fetchone()
        conn.close()
        return (result[0] if result else 0) or 0

    def get_current_month_paid(self, user_id: int) -> float:
        """Sum of payments recorded in payment_history for the current calendar month."""
        current_month = datetime.date.today().strftime('%Y-%m')
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT COALESCE(SUM(amount), 0)
            FROM payment_history
            WHERE user_id = ? AND strftime('%Y-%m', paid_at) = ?
        ''', (user_id, current_month))
        result = cursor.fetchone()
        conn.close()
        return result[0] or 0.0

    def _has_payment_this_month(self, subscription_id: int, month_str: str) -> bool:
        """True if a payment record exists for this subscription in the given YYYY-MM month."""
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id FROM payment_history
            WHERE subscription_id = ? AND strftime('%Y-%m', paid_at) = ?
        ''', (subscription_id, month_str))
        row = cursor.fetchone()
        conn.close()
        return row is not None

    def _record_payment(self, user_id: int, subscription_id: int,
                        amount: float, currency: str, paid_at: datetime.date):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO payment_history (user_id, subscription_id, amount, currency, paid_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, subscription_id, amount, currency, paid_at.isoformat()))
        conn.commit()
        conn.close()

    @staticmethod
    def _advance_renewal_date(renewal_date: datetime.date, frequency: str) -> datetime.date:
        """Return the next renewal date after the given date."""
        if frequency == 'monthly':
            if renewal_date.month == 12:
                year, month = renewal_date.year + 1, 1
            else:
                year, month = renewal_date.year, renewal_date.month + 1
            max_day = calendar.monthrange(year, month)[1]
            return renewal_date.replace(year=year, month=month, day=min(renewal_date.day, max_day))
        elif frequency == 'annual':
            try:
                return renewal_date.replace(year=renewal_date.year + 1)
            except ValueError:
                return renewal_date.replace(year=renewal_date.year + 1, day=28)
        elif frequency == 'weekly':
            return renewal_date + datetime.timedelta(days=7)
        elif frequency == 'daily':
            return renewal_date + datetime.timedelta(days=1)
        else:
            return renewal_date + datetime.timedelta(days=30)

    def process_due_renewals(self, user_id: int) -> list:
        """Advance overdue renewal dates and record payments for current-month renewals.

        Returns list of subscription dicts for which a new payment was recorded.
        Idempotent: calling multiple times in the same month records the payment only once.
        """
        today = datetime.date.today()
        current_month = today.strftime('%Y-%m')

        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM subscriptions
            WHERE user_id = ? AND status = 'active' AND renewal_date <= ?
        ''', (user_id, today.isoformat()))
        due_subs = [dict(row) for row in cursor.fetchall()]
        conn.close()

        newly_paid = []

        for sub in due_subs:
            try:
                renewal_date = datetime.date.fromisoformat(sub['renewal_date'])
            except (ValueError, TypeError):
                continue

            new_renewal_date = renewal_date
            payment_recorded = False

            # Walk through every missed cycle until the renewal date is in the future
            while new_renewal_date <= today:
                renewal_month = new_renewal_date.strftime('%Y-%m')
                if renewal_month == current_month and not payment_recorded:
                    if not self._has_payment_this_month(sub['id'], current_month):
                        self._record_payment(user_id, sub['id'],
                                             sub['amount'], sub['currency'], new_renewal_date)
                        newly_paid.append(sub)
                    payment_recorded = True
                new_renewal_date = self._advance_renewal_date(new_renewal_date, sub['frequency'])

            # Persist the updated renewal date
            conn = self._connect()
            conn.cursor().execute(
                'UPDATE subscriptions SET renewal_date = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
                (new_renewal_date.isoformat(), sub['id'])
            )
            conn.commit()
            conn.close()

        # Create in-app notifications for newly processed payments
        for sub in newly_paid:
            self.create_notification(
                user_id,
                'payment_processed',
                f"{sub['name']} Ödendi",
                f"{sub['name']} için {sub['amount']} {sub['currency']} ödeme bu ay gerçekleşti.",
                sub['id'],
            )

        return newly_paid

    def get_category_breakdown(self, user_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT
                category,
                COUNT(*) as count,
                SUM(
                    CASE frequency
                        WHEN 'monthly' THEN amount
                        WHEN 'annual'  THEN amount / 12
                        WHEN 'weekly'  THEN amount * 4.33
                        ELSE amount
                    END
                ) as monthly_total
            FROM subscriptions
            WHERE user_id = ? AND status = 'active'
            GROUP BY category
            ORDER BY monthly_total DESC
        ''', (user_id,))
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    def get_price_history(self, subscription_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            'SELECT * FROM price_history WHERE subscription_id = ? ORDER BY changed_at ASC',
            (subscription_id,)
        )
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    # -------------------------------------------------------------------------
    # NOTIFICATIONS
    # -------------------------------------------------------------------------

    def create_notification(self, user_id, type_, title, message, subscription_id=None):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO notifications (user_id, type, title, message, subscription_id) VALUES (?, ?, ?, ?, ?)',
            (user_id, type_, title, message, subscription_id)
        )
        conn.commit()
        conn.close()

    def get_user_notifications(self, user_id, unread_only=False):
        conn = self._connect()
        cursor = conn.cursor()
        if unread_only:
            cursor.execute(
                'SELECT * FROM notifications WHERE user_id = ? AND is_read = 0 ORDER BY created_at DESC',
                (user_id,)
            )
        else:
            cursor.execute(
                'SELECT * FROM notifications WHERE user_id = ? ORDER BY created_at DESC LIMIT 50',
                (user_id,)
            )
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    def mark_notification_read(self, notif_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('UPDATE notifications SET is_read = 1 WHERE id = ?', (notif_id,))
        conn.commit()
        affected = cursor.rowcount > 0
        conn.close()
        return affected

    def mark_all_notifications_read(self, user_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE notifications SET is_read = 1 WHERE user_id = ? AND is_read = 0',
            (user_id,)
        )
        conn.commit()
        affected = cursor.rowcount
        conn.close()
        return affected

    def get_unread_count(self, user_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            'SELECT COUNT(*) FROM notifications WHERE user_id = ? AND is_read = 0',
            (user_id,)
        )
        result = cursor.fetchone()
        conn.close()
        return result[0]

    # -------------------------------------------------------------------------
    # SETTINGS
    # -------------------------------------------------------------------------

    def get_settings(self, user_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM settings WHERE user_id = ?', (user_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else {}

    def update_settings(self, user_id, **kwargs):
        allowed = {'email_notifications', 'push_notifications', 'price_alerts',
                   'renewal_reminders', 'budget_alerts', 'auto_detect'}
        updates = {k: v for k, v in kwargs.items() if k in allowed}
        if not updates:
            return False
        set_clause = ', '.join(f'{k} = ?' for k in updates)
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            f'UPDATE settings SET {set_clause} WHERE user_id = ?',
            [*updates.values(), user_id]
        )
        conn.commit()
        conn.close()
        return True

    # -------------------------------------------------------------------------
    # SEED
    # -------------------------------------------------------------------------

    def seed_demo_data(self, user_id):
        # Renewal dates: 3 are set in early May so process_due_renewals records them
        # immediately on first dashboard load, showing a non-zero monthly spend.
        # 3 are set to future dates this month / coming months (not yet paid).
        demo_subs = [
            {'name': 'Netflix Premium', 'description': '4K Ultra HD streaming', 'amount': 149.90,
             'currency': 'TRY', 'frequency': 'monthly', 'category': 'entertainment', 'status': 'active',
             'payment_method': 'card', 'renewal_date': '2026-05-03', 'icon': 'movie', 'color': '#e50914',
             'notes': 'Family plan shared with 3 people'},
            {'name': 'Spotify Family', 'description': 'Music streaming for family', 'amount': 59.99,
             'currency': 'TRY', 'frequency': 'monthly', 'category': 'music', 'status': 'active',
             'payment_method': 'card', 'renewal_date': '2026-05-07', 'icon': 'music_note', 'color': '#1db954',
             'notes': '6 accounts included'},
            {'name': 'Adobe Creative Cloud', 'description': 'All apps plan', 'amount': 899.99,
             'currency': 'TRY', 'frequency': 'annual', 'category': 'software', 'status': 'active',
             'payment_method': 'card', 'renewal_date': '2026-08-20', 'icon': 'design_services', 'color': '#ff0000',
             'notes': 'Photography + Design apps'},
            {'name': 'iCloud+', 'description': '2TB storage plan', 'amount': 64.99,
             'currency': 'TRY', 'frequency': 'monthly', 'category': 'cloud', 'status': 'active',
             'payment_method': 'apple', 'renewal_date': '2026-05-10', 'icon': 'cloud', 'color': '#007aff',
             'notes': 'Shared with family'},
            {'name': 'YouTube Premium', 'description': 'Ad-free videos', 'amount': 79.99,
             'currency': 'TRY', 'frequency': 'monthly', 'category': 'entertainment', 'status': 'active',
             'payment_method': 'card', 'renewal_date': '2026-05-25', 'icon': 'play_circle', 'color': '#ff0000',
             'notes': 'Includes YouTube Music'},
            {'name': 'Notion Pro', 'description': 'Workspace tool', 'amount': 96.00,
             'currency': 'USD', 'frequency': 'annual', 'category': 'software', 'status': 'active',
             'payment_method': 'card', 'renewal_date': '2026-11-10', 'icon': 'notes', 'color': '#000000',
             'notes': 'Personal productivity'},
        ]
        for sub in demo_subs:
            self.create_subscription(user_id, **sub)

        for type_, title, message, sub_id in [
            ('renewal', 'Netflix', '149 TL will be charged tomorrow', 1),
            ('price_change', 'YouTube Premium', 'Price increased from 59.99 to 79.99', 5),
            ('trial_ending', 'Scribd', 'Trial ends in 2 days. 99 TL will be charged if not cancelled.', None),
        ]:
            self.create_notification(user_id, type_, title, message, sub_id)

    # -------------------------------------------------------------------------
    # GMAIL TOKENS
    # -------------------------------------------------------------------------

    def save_gmail_tokens(self, user_id, access_token, refresh_token, token_expiry, gmail_email):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO gmail_tokens (user_id, access_token, refresh_token, token_expiry, gmail_email)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                access_token = excluded.access_token,
                refresh_token = excluded.refresh_token,
                token_expiry = excluded.token_expiry,
                gmail_email = excluded.gmail_email
        ''', (user_id, access_token, refresh_token or '', token_expiry or '', gmail_email or ''))
        conn.commit()
        conn.close()
        conn2 = self._connect()
        conn2.cursor().execute(
            'UPDATE users SET gmail_connected = 1, gmail_email = ? WHERE id = ?',
            (gmail_email or '', user_id)
        )
        conn2.commit()
        conn2.close()

    def get_gmail_tokens(self, user_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM gmail_tokens WHERE user_id = ?', (user_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def update_gmail_last_scan(self, user_id, scan_time):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE gmail_tokens SET last_scan_at = ? WHERE user_id = ?',
            (scan_time, user_id)
        )
        conn.commit()
        conn.close()

    def update_gmail_access_token(self, user_id, access_token, token_expiry):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE gmail_tokens SET access_token = ?, token_expiry = ? WHERE user_id = ?',
            (access_token, token_expiry, user_id)
        )
        conn.commit()
        conn.close()

    def delete_gmail_tokens(self, user_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM gmail_tokens WHERE user_id = ?', (user_id,))
        cursor.execute(
            'UPDATE users SET gmail_connected = 0, gmail_email = "" WHERE id = ?',
            (user_id,)
        )
        conn.commit()
        conn.close()

    # -------------------------------------------------------------------------
    # GMAIL DETECTED SUBSCRIPTIONS
    # -------------------------------------------------------------------------

    def add_gmail_detected(self, user_id, name, email_subject, sender,
                           amount, currency, category, color, icon):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO gmail_detected
                (user_id, name, email_subject, sender, amount, currency, category, color, icon)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (user_id, name, email_subject, sender, amount, currency, category, color, icon))
        detected_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return detected_id

    def get_pending_gmail_detected(self, user_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM gmail_detected WHERE user_id = ? AND status = 'pending' ORDER BY detected_at DESC",
            (user_id,)
        )
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    def update_gmail_detected_status(self, detected_id, status):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE gmail_detected SET status = ? WHERE id = ?',
            (status, detected_id)
        )
        conn.commit()
        conn.close()

    def is_gmail_name_dismissed(self, user_id, name):
        """Returns True if this service name was previously dismissed by the user."""
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM gmail_detected WHERE user_id = ? AND name = ? AND status = 'dismissed'",
            (user_id, name)
        )
        row = cursor.fetchone()
        conn.close()
        return row is not None

    def is_gmail_name_already_pending(self, user_id, name):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM gmail_detected WHERE user_id = ? AND name = ? AND status = 'pending'",
            (user_id, name)
        )
        row = cursor.fetchone()
        conn.close()
        return row is not None
