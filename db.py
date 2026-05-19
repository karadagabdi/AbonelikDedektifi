import sqlite3
import datetime
import calendar
import secrets
from pathlib import Path

DB_PATH = Path(__file__).parent / "subscriptions.db"


class Database:
    def __init__(self, db_path: Path = None):
        self.db_path = str(db_path or DB_PATH)
        self._init_db()

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute('PRAGMA foreign_keys=ON')
        return conn

    def _init_db(self):
        conn = self._connect()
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

        # subscriptions must be created BEFORE its ALTER checks so a fresh DB never fails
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
                next_amount REAL DEFAULT NULL,
                next_amount_effective_date DATE DEFAULT NULL,
                deleted_at DATE DEFAULT NULL,
                cancel_reminder INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')

        # ALTER checks for existing DBs that predate the new columns
        existing_sub_cols = [row[1] for row in cursor.execute("PRAGMA table_info(subscriptions)").fetchall()]
        for col, definition in [
            ('next_amount', 'REAL DEFAULT NULL'),
            ('next_amount_effective_date', 'DATE DEFAULT NULL'),
            ('deleted_at', 'DATE DEFAULT NULL'),
            ('cancel_reminder', 'INTEGER DEFAULT 0'),
            ('trial_amount', 'REAL DEFAULT NULL'),
        ]:
            if col not in existing_sub_cols:
                cursor.execute(f'ALTER TABLE subscriptions ADD COLUMN {col} {definition}')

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

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS oauth_states (
                state TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL,
                expires_at TIMESTAMP NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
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
                   'trial_end_date', 'trial_amount', 'icon', 'color', 'notes'}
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
                WHERE s.user_id = ? AND s.status = ? AND s.deleted_at IS NULL
                ORDER BY s.renewal_date ASC
            ''', (current_month, user_id, status))
        else:
            cursor.execute(f'''
                SELECT s.*,
                       CASE WHEN ph.subscription_id IS NOT NULL THEN 1 ELSE 0 END AS paid_this_month
                FROM subscriptions s
                LEFT JOIN {paid_subquery} ph ON ph.subscription_id = s.id
                WHERE s.user_id = ? AND s.deleted_at IS NULL
                ORDER BY s.renewal_date ASC
            ''', (current_month, user_id))
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    def get_recently_paid_this_month(self, user_id: int, limit: int = 3) -> list:
        """Return up to `limit` subscriptions paid this month, newest first, with is_deleted flag."""
        today = datetime.date.today()
        current_month = today.strftime('%Y-%m')
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT s.*,
                   ph.paid_at,
                   CASE WHEN s.deleted_at IS NOT NULL THEN 1 ELSE 0 END AS is_deleted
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

    def get_paid_this_month_all(self, user_id: int) -> list:
        """All payments made this month, with subscription snapshot. Includes soft-deleted subs."""
        current_month = datetime.date.today().strftime('%Y-%m')
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT
                ph.id                                       AS payment_id,
                ph.amount                                   AS paid_amount,
                ph.currency                                 AS paid_currency,
                ph.paid_at,
                ph.subscription_id                          AS subscription_id,
                s.id                                        AS sub_id,
                COALESCE(s.name, '[Silindi]')               AS name,
                COALESCE(s.icon, 'subscriptions')           AS icon,
                COALESCE(s.color, '#6b7280')                AS color,
                COALESCE(s.category, 'other')               AS category,
                COALESCE(s.frequency, 'monthly')            AS frequency,
                CASE WHEN s.deleted_at IS NOT NULL THEN 1 ELSE 0 END AS is_deleted
            FROM payment_history ph
            LEFT JOIN subscriptions s ON s.id = ph.subscription_id
            WHERE ph.user_id = ? AND strftime('%Y-%m', ph.paid_at) = ?
            ORDER BY ph.paid_at DESC
        ''', (user_id, current_month))
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return self._unique_payments_by_period(result, 'subscription_id')

    def get_paid_this_month_count(self, user_id: int) -> int:
        """Count distinct subscriptions with a payment recorded this calendar month."""
        current_month = datetime.date.today().strftime('%Y-%m')
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT COUNT(DISTINCT ph.subscription_id)
            FROM payment_history ph
            JOIN subscriptions s ON s.id = ph.subscription_id
            WHERE ph.user_id = ? AND strftime('%Y-%m', ph.paid_at) = ?
              AND s.status = 'active' AND s.deleted_at IS NULL
        ''', (user_id, current_month))
        result = cursor.fetchone()
        conn.close()
        return result[0] or 0

    def get_upcoming_unpaid_this_month_count(self, user_id: int) -> int:
        """Count active, non-deleted subs whose renewal_date (or trial_end_date) is this month and unpaid."""
        today = datetime.date.today()
        current_month = today.strftime('%Y-%m')
        _, last_day = calendar.monthrange(today.year, today.month)
        month_end = today.replace(day=last_day).isoformat()
        today_iso = today.isoformat()
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT COUNT(s.id)
            FROM subscriptions s
            WHERE s.user_id = ? AND s.status = 'active' AND s.deleted_at IS NULL
              AND (
                ((s.trial_end_date IS NULL OR s.trial_end_date <= ?) AND s.renewal_date > ? AND s.renewal_date <= ?)
                OR (s.trial_end_date IS NOT NULL AND s.trial_end_date > ? AND s.trial_end_date <= ?)
              )
              AND NOT EXISTS (
                  SELECT 1 FROM payment_history ph
                  WHERE ph.subscription_id = s.id
                    AND strftime('%Y-%m', ph.paid_at) = ?
              )
        ''', (user_id, today_iso, today_iso, month_end, today_iso, month_end, current_month))
        result = cursor.fetchone()
        conn.close()
        return result[0] or 0

    def update_subscription(self, sub_id, **kwargs):
        allowed = {'name', 'description', 'amount', 'currency', 'frequency',
                   'category', 'status', 'payment_method', 'renewal_date',
                   'trial_end_date', 'trial_amount', 'icon', 'color', 'notes',
                   'next_amount', 'next_amount_effective_date', 'cancel_reminder'}
        updates = {k: v for k, v in kwargs.items() if k in allowed}
        if not updates:
            return self.get_subscription_by_id(sub_id)

        old_sub = self.get_subscription_by_id(sub_id)
        if old_sub and 'amount' in updates and updates['amount'] != old_sub['amount']:
            new_amount = updates['amount']
            old_amount = old_sub['amount']
            if new_amount > old_amount:
                updates['next_amount'] = new_amount
                if not updates.get('next_amount_effective_date'):
                    updates['next_amount_effective_date'] = old_sub.get('renewal_date')
                updates.pop('amount', None)
            else:
                updates['next_amount'] = None
                updates['next_amount_effective_date'] = None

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
        today = datetime.date.today().isoformat()
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE subscriptions SET deleted_at = ?, updated_at = CURRENT_TIMESTAMP '
            'WHERE id = ? AND deleted_at IS NULL',
            (today, sub_id)
        )
        conn.commit()
        affected = cursor.rowcount > 0
        conn.close()
        return affected

    def get_upcoming_renewals(self, user_id, days=7):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(f'''
            SELECT *,
                CASE WHEN trial_end_date IS NOT NULL AND trial_end_date > date('now') THEN 1 ELSE 0 END AS is_trial_ending
            FROM subscriptions
            WHERE user_id = ?
              AND status = 'active'
              AND deleted_at IS NULL
              AND (
                ((trial_end_date IS NULL OR trial_end_date <= date('now'))
                 AND renewal_date >= date('now')
                 AND renewal_date <= date('now', '+{int(days)} days'))
                OR (trial_end_date IS NOT NULL AND trial_end_date > date('now')
                    AND trial_end_date <= date('now', '+{int(days)} days'))
              )
            ORDER BY
                CASE WHEN trial_end_date IS NOT NULL AND trial_end_date > date('now')
                     THEN trial_end_date ELSE renewal_date END ASC
        ''', (user_id,))
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return result

    def get_monthly_total(self, user_id: int) -> float:
        """Returns total payments actually made in the current calendar month."""
        return self.get_current_month_paid(user_id)

    def get_theoretical_monthly(self, user_id: int) -> float:
        """Returns sum of all active subscriptions normalized to monthly.
        Uses trial_amount during active trial period."""
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT SUM(
                CASE
                    WHEN trial_end_date IS NOT NULL AND trial_end_date > date('now') THEN
                        CASE frequency
                            WHEN 'monthly' THEN COALESCE(trial_amount, 0)
                            WHEN 'annual'  THEN COALESCE(trial_amount, 0) / 12
                            WHEN 'weekly'  THEN COALESCE(trial_amount, 0) * 4.33
                            WHEN 'daily'   THEN COALESCE(trial_amount, 0) * 30
                            ELSE COALESCE(trial_amount, 0)
                        END
                    ELSE
                        CASE frequency
                            WHEN 'monthly' THEN amount
                            WHEN 'annual'  THEN amount / 12
                            WHEN 'weekly'  THEN amount * 4.33
                            WHEN 'daily'   THEN amount * 30
                            ELSE amount
                        END
                END
            ) as total
            FROM subscriptions
            WHERE user_id = ? AND status = 'active' AND deleted_at IS NULL
        ''', (user_id,))
        result = cursor.fetchone()
        conn.close()
        return (result[0] if result else 0) or 0

    def get_current_month_paid(self, user_id: int) -> float:
        """Sum of payments recorded in payment_history for the current calendar month."""
        payments = self.get_paid_this_month_all(user_id)
        return sum((p.get('paid_amount') or 0) for p in payments)

    @staticmethod
    def _period_bounds(target_date: datetime.date, frequency: str) -> tuple[datetime.date, datetime.date]:
        if frequency == 'daily':
            return target_date, target_date
        if frequency == 'weekly':
            week_start = target_date - datetime.timedelta(days=target_date.weekday())
            return week_start, week_start + datetime.timedelta(days=6)
        if frequency == 'annual':
            year_start = target_date.replace(month=1, day=1)
            year_end = target_date.replace(month=12, day=31)
            return year_start, year_end
        month_start = target_date.replace(day=1)
        last_day = calendar.monthrange(target_date.year, target_date.month)[1]
        month_end = target_date.replace(day=last_day)
        return month_start, month_end

    def _has_payment_in_period(self, subscription_id: int, frequency: str,
                               target_date: datetime.date, exclude_payment_id: int | None = None) -> bool:
        period_start, period_end = self._period_bounds(target_date, frequency)
        conn = self._connect()
        cursor = conn.cursor()
        query = '''
            SELECT id FROM payment_history
            WHERE subscription_id = ? AND paid_at >= ? AND paid_at <= ?
        '''
        params = [subscription_id, period_start.isoformat(), period_end.isoformat()]
        if exclude_payment_id is not None:
            query += ' AND id != ?'
            params.append(exclude_payment_id)
        cursor.execute(query, params)
        row = cursor.fetchone()
        conn.close()
        return row is not None

    def has_payment_in_period(self, subscription_id: int, frequency: str,
                              target_date: datetime.date, exclude_payment_id: int | None = None) -> bool:
        return self._has_payment_in_period(subscription_id, frequency, target_date, exclude_payment_id)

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

    def _unique_payments_by_period(self, payments: list, sub_id_key: str = 'subscription_id') -> list:
        unique = []
        seen = set()
        for row in payments:
            try:
                paid_date = datetime.date.fromisoformat(row['paid_at'])
            except (ValueError, TypeError):
                unique.append(row)
                continue
            frequency = row.get('frequency') or 'monthly'
            period_start, period_end = self._period_bounds(paid_date, frequency)
            key = (row.get(sub_id_key), period_start.isoformat(), period_end.isoformat())
            if key in seen:
                continue
            seen.add(key)
            unique.append(row)
        return unique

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

    def _apply_scheduled_price(self, sub_id: int, old_amount: float, new_amount: float):
        """Activate a scheduled price: update amount, clear next_amount fields, log price history."""
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE subscriptions SET amount=?, next_amount=NULL, next_amount_effective_date=NULL '
            'WHERE id=?',
            (new_amount, sub_id)
        )
        cursor.execute(
            'INSERT INTO price_history (subscription_id, old_amount, new_amount) VALUES (?,?,?)',
            (sub_id, old_amount, new_amount)
        )
        conn.commit()
        conn.close()

    def backfill_payment_history(self, user_id: int, sub_id: int) -> None:
        """Yenilenme tarihinden bugüne kadar tüm dönemler için ödeme geçmişi oluşturur
        ve yenilenme tarihini bir sonraki geleceğe taşır."""
        sub = self.get_subscription_by_id(sub_id)
        if not sub or not sub.get('renewal_date'):
            return
        try:
            start_date = datetime.date.fromisoformat(sub['renewal_date'])
        except (ValueError, TypeError):
            return
        today = datetime.date.today()
        if start_date > today:
            return
        # Deneme bitiş tarihi ve ücretini belirle
        trial_end = None
        trial_amount = sub.get('trial_amount')
        trial_end_str = sub.get('trial_end_date')
        if trial_end_str:
            try:
                trial_end = datetime.date.fromisoformat(trial_end_str)
            except (ValueError, TypeError):
                pass
        # Deneme süresi hâlâ devam ediyorsa geçmiş ödeme oluşturma
        if trial_end and trial_end > today:
            return
        current = start_date
        while current <= today:
            if not self._has_payment_in_period(sub_id, sub['frequency'], current):
                # Deneme dönemindeyse trial_amount, sonrasında normal amount kullan
                if trial_end and trial_amount is not None and current < trial_end:
                    payment_amount = float(trial_amount)
                else:
                    payment_amount = float(sub['amount'])
                self._record_payment(user_id, sub_id, payment_amount, sub.get('currency', 'TRY'), current)
            current = self._advance_renewal_date(current, sub['frequency'])
        # Yenilenme tarihini bir sonraki geleceğe taşı
        conn = self._connect()
        conn.cursor().execute(
            'UPDATE subscriptions SET renewal_date = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
            (current.isoformat(), sub_id)
        )
        conn.commit()
        conn.close()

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
            WHERE user_id = ? AND status = 'active' AND deleted_at IS NULL
              AND renewal_date <= ?
              AND (trial_end_date IS NULL OR trial_end_date <= ?)
        ''', (user_id, today.isoformat(), today.isoformat()))
        due_subs = [dict(row) for row in cursor.fetchall()]
        conn.close()

        newly_paid = []

        for sub in due_subs:
            try:
                renewal_date = datetime.date.fromisoformat(sub['renewal_date'])
            except (ValueError, TypeError):
                continue

            new_renewal_date = renewal_date
            scheduled_notified = False
            # Walk through every missed cycle until the renewal date is in the future
            while new_renewal_date <= today:
                renewal_month = new_renewal_date.strftime('%Y-%m')
                if renewal_month == current_month:
                    if not self._has_payment_in_period(sub['id'], sub['frequency'], new_renewal_date):
                        payment_amount = sub['amount']
                        next_amount = sub.get('next_amount')
                        next_date_str = sub.get('next_amount_effective_date')
                        if next_amount and next_date_str:
                            try:
                                next_effective = datetime.date.fromisoformat(next_date_str)
                                if new_renewal_date >= next_effective:
                                    self._apply_scheduled_price(
                                        sub['id'], sub['amount'], next_amount)
                                    if not scheduled_notified:
                                        symbol = '$' if sub.get('currency') == 'USD' else '₺'
                                        self.create_notification(
                                            user_id,
                                            'price_change',
                                            f"{sub['name']} Fiyat Güncellemesi",
                                            f"Fiyat güncellendi: {symbol}{float(sub['amount']):.2f} → {symbol}{float(next_amount):.2f}",
                                            sub['id'],
                                        )
                                        scheduled_notified = True
                                    payment_amount = next_amount
                            except (ValueError, TypeError):
                                pass
                        self._record_payment(user_id, sub['id'],
                                             payment_amount, sub['currency'], new_renewal_date)
                        newly_paid.append(sub)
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
        payments = self.get_paid_this_month_all(user_id)
        breakdown = {}
        for p in payments:
            category = p.get('category') or 'other'
            entry = breakdown.setdefault(category, {'category': category, 'count': 0, 'monthly_total': 0})
            entry['count'] += 1
            entry['monthly_total'] += p.get('paid_amount') or 0
        result = list(breakdown.values())
        result.sort(key=lambda r: r['monthly_total'], reverse=True)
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

    def update_payment(self, payment_id: int, user_id: int,
                       amount: float = None, paid_at: str = None) -> bool:
        updates = {}
        if amount is not None:
            updates['amount'] = amount
        if paid_at is not None:
            updates['paid_at'] = paid_at
        if not updates:
            return False
        set_clause = ', '.join(f'{k} = ?' for k in updates)
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            f'UPDATE payment_history SET {set_clause} WHERE id = ? AND user_id = ?',
            [*updates.values(), payment_id, user_id]
        )
        conn.commit()
        affected = cursor.rowcount > 0
        conn.close()
        return affected

    def get_payment_with_subscription(self, payment_id: int, user_id: int) -> dict | None:
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT ph.id, ph.subscription_id, ph.paid_at, s.frequency
            FROM payment_history ph
            JOIN subscriptions s ON s.id = ph.subscription_id
            WHERE ph.id = ? AND ph.user_id = ?
        ''', (payment_id, user_id))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_subscription_payments(self, subscription_id: int, user_id: int,
                                  frequency: str | None = None, limit: int = 12) -> list:
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, paid_at, amount, currency
            FROM payment_history
            WHERE subscription_id = ? AND user_id = ?
            ORDER BY paid_at DESC
            LIMIT ?
        ''', (subscription_id, user_id, limit))
        result = [dict(row) for row in cursor.fetchall()]
        conn.close()
        if not frequency:
            return result
        unique = []
        seen = set()
        for row in result:
            try:
                paid_date = datetime.date.fromisoformat(row['paid_at'])
            except (ValueError, TypeError):
                unique.append(row)
                continue
            period_start, period_end = self._period_bounds(paid_date, frequency)
            key = f"{period_start.isoformat()}:{period_end.isoformat()}"
            if key in seen:
                continue
            seen.add(key)
            unique.append(row)
        return unique

    def get_previous_month_paid(self, user_id: int) -> float:
        today = datetime.date.today()
        prev_month = f"{today.year - 1}-12" if today.month == 1 else f"{today.year}-{today.month - 1:02d}"
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT COALESCE(SUM(amount), 0)
            FROM payment_history
            WHERE user_id = ? AND strftime('%Y-%m', paid_at) = ?
        ''', (user_id, prev_month))
        result = cursor.fetchone()
        conn.close()
        return result[0] or 0.0

    # -------------------------------------------------------------------------
    # NOTIFICATIONS
    # -------------------------------------------------------------------------

    def create_notification(self, user_id, type_, title, message, subscription_id=None):
        # Prevent duplicate payment notifications within the same calendar month
        if type_ == 'payment_processed' and subscription_id is not None:
            conn = self._connect()
            cursor = conn.cursor()
            cursor.execute(
                '''SELECT 1 FROM notifications
                   WHERE user_id = ? AND type = 'payment_processed' AND subscription_id = ?
                     AND strftime('%Y-%m', created_at) = strftime('%Y-%m', 'now')
                   LIMIT 1''',
                (user_id, subscription_id)
            )
            if cursor.fetchone():
                conn.close()
                return
            conn.close()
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

    def delete_notification(self, notif_id: int, user_id: int) -> bool:
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM notifications WHERE id = ? AND user_id = ?', (notif_id, user_id))
        conn.commit()
        affected = cursor.rowcount > 0
        conn.close()
        return affected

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

    def delete_read_notifications(self, user_id):
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM notifications WHERE user_id = ? AND is_read = 1', (user_id,))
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
        demo_subs = [
            {'name': 'Netflix Premium', 'description': '4K Ultra HD streaming', 'amount': 149.90,
             'currency': 'TRY', 'frequency': 'monthly', 'category': 'entertainment', 'status': 'active',
             'payment_method': 'card', 'renewal_date': '2026-05-03', 'icon': 'movie', 'color': '#e50914',
             'notes': 'Aile planı, 3 kişiyle paylaşılıyor'},
            {'name': 'Spotify Family', 'description': 'Music streaming for family', 'amount': 59.99,
             'currency': 'TRY', 'frequency': 'monthly', 'category': 'music', 'status': 'active',
             'payment_method': 'card', 'renewal_date': '2026-05-07', 'icon': 'music_note', 'color': '#1db954',
             'notes': '6 hesap dahil'},
            {'name': 'Adobe Creative Cloud', 'description': 'All apps plan', 'amount': 899.99,
             'currency': 'TRY', 'frequency': 'annual', 'category': 'software', 'status': 'active',
             'payment_method': 'card', 'renewal_date': '2026-08-20', 'icon': 'design_services', 'color': '#ff0000',
             'notes': 'Photography + Design uygulamaları'},
            {'name': 'iCloud+', 'description': '2TB storage plan', 'amount': 64.99,
             'currency': 'TRY', 'frequency': 'monthly', 'category': 'cloud', 'status': 'active',
             'payment_method': 'apple', 'renewal_date': '2026-05-10', 'icon': 'cloud', 'color': '#007aff',
             'notes': 'Aileyle paylaşılıyor'},
            {'name': 'YouTube Premium', 'description': 'Ad-free videos & YouTube Music', 'amount': 79.99,
             'currency': 'TRY', 'frequency': 'monthly', 'category': 'entertainment', 'status': 'active',
             'payment_method': 'card', 'renewal_date': '2026-05-25', 'icon': 'play_circle', 'color': '#ff0000',
             'notes': 'YouTube Music dahil'},
            {'name': 'Notion Pro', 'description': 'Kişisel çalışma alanı', 'amount': 96.00,
             'currency': 'USD', 'frequency': 'annual', 'category': 'software', 'status': 'active',
             'payment_method': 'card', 'renewal_date': '2026-11-10', 'icon': 'notes', 'color': '#000000',
             'notes': 'Kişisel verimlilik'},
            # İptal edilmiş abonelik — durum filtresi örneği için
            {'name': 'Hulu', 'description': 'US streaming platformu', 'amount': 39.99,
             'currency': 'TRY', 'frequency': 'monthly', 'category': 'entertainment', 'status': 'cancelled',
             'payment_method': 'card', 'renewal_date': '2026-04-15', 'icon': 'movie', 'color': '#3dbb61',
             'notes': 'Türkiye\'de kullanılamıyor, iptal edildi'},
            # Deneme aboneliği — durum filtresi örneği için
            {'name': 'Scribd', 'description': 'eKitap & sesli kitap platformu', 'amount': 99.99,
             'currency': 'TRY', 'frequency': 'monthly', 'category': 'other', 'status': 'trial',
             'payment_method': 'card', 'renewal_date': '2026-05-20', 'trial_end_date': '2026-05-20',
             'icon': 'book', 'color': '#ff6b35', 'notes': 'Ücretsiz deneme — 20 Mayıs\'ta bitiyor'},
        ]

        sub_ids = []
        for sub in demo_subs:
            created = self.create_subscription(user_id, **sub)
            sub_ids.append(created['id'])

        netflix_id, spotify_id, adobe_id, icloud_id, youtube_id, notion_id, hulu_id, scribd_id = sub_ids

        conn = self._connect()
        cursor = conn.cursor()

        # ── Geçmiş ödeme kayıtları ──────────────────────────────────────────

        payments_by_sub = {
            netflix_id: [
                ('2025-09-03', 109.90, 'TRY'), ('2025-10-03', 109.90, 'TRY'),
                ('2025-11-03', 109.90, 'TRY'), ('2025-12-03', 129.90, 'TRY'),
                ('2026-01-03', 129.90, 'TRY'), ('2026-02-03', 129.90, 'TRY'),
                ('2026-03-03', 149.90, 'TRY'), ('2026-04-03', 149.90, 'TRY'),
            ],
            spotify_id: [
                ('2025-11-07', 49.99, 'TRY'), ('2025-12-07', 49.99, 'TRY'),
                ('2026-01-07', 59.99, 'TRY'), ('2026-02-07', 59.99, 'TRY'),
                ('2026-03-07', 59.99, 'TRY'), ('2026-04-07', 59.99, 'TRY'),
            ],
            adobe_id: [
                ('2025-08-20', 699.99, 'TRY'),
            ],
            icloud_id: [
                ('2026-01-10', 54.99, 'TRY'), ('2026-02-10', 54.99, 'TRY'),
                ('2026-03-10', 64.99, 'TRY'), ('2026-04-10', 64.99, 'TRY'),
            ],
            youtube_id: [
                ('2025-12-25', 59.99, 'TRY'), ('2026-01-25', 59.99, 'TRY'),
                ('2026-02-25', 59.99, 'TRY'), ('2026-03-25', 79.99, 'TRY'),
                ('2026-04-25', 79.99, 'TRY'),
            ],
            notion_id: [
                ('2025-11-10', 84.00, 'USD'),
            ],
            hulu_id: [
                ('2026-01-15', 39.99, 'TRY'), ('2026-02-15', 39.99, 'TRY'),
                ('2026-03-15', 39.99, 'TRY'),
            ],
        }

        for sub_id, records in payments_by_sub.items():
            for paid_at, amount, currency in records:
                cursor.execute(
                    'INSERT INTO payment_history (user_id, subscription_id, amount, currency, paid_at) '
                    'VALUES (?,?,?,?,?)',
                    (user_id, sub_id, amount, currency, paid_at)
                )

        # ── Fiyat geçmişi ───────────────────────────────────────────────────
        # create_subscription her abonelik için bir başlangıç kaydı ekler.
        # Burada o kaydı günceller, ardından gerçek fiyat değişimlerini ekleriz.

        price_changes = {
            netflix_id: {
                'initial': (109.90, '2025-09-01 00:00:00'),
                'changes': [
                    (109.90, 129.90, '2025-12-01 00:00:00'),
                    (129.90, 149.90, '2026-03-01 00:00:00'),
                ],
            },
            spotify_id: {
                'initial': (49.99, '2025-11-01 00:00:00'),
                'changes': [(49.99, 59.99, '2026-01-01 00:00:00')],
            },
            adobe_id: {
                'initial': (699.99, '2025-08-20 00:00:00'),
                'changes': [(699.99, 899.99, '2026-08-01 00:00:00')],
            },
            icloud_id: {
                'initial': (54.99, '2026-01-10 00:00:00'),
                'changes': [(54.99, 64.99, '2026-03-01 00:00:00')],
            },
            youtube_id: {
                'initial': (59.99, '2025-12-25 00:00:00'),
                'changes': [(59.99, 79.99, '2026-03-01 00:00:00')],
            },
            notion_id: {
                'initial': (84.00, '2025-11-10 00:00:00'),
                'changes': [(84.00, 96.00, '2026-11-01 00:00:00')],
            },
        }

        for sub_id, data in price_changes.items():
            init_amount, init_date = data['initial']
            cursor.execute(
                'UPDATE price_history SET new_amount=?, changed_at=? '
                'WHERE subscription_id=? AND old_amount IS NULL',
                (init_amount, init_date, sub_id)
            )
            for old_amt, new_amt, changed_at in data['changes']:
                cursor.execute(
                    'INSERT INTO price_history (subscription_id, old_amount, new_amount, changed_at) '
                    'VALUES (?,?,?,?)',
                    (sub_id, old_amt, new_amt, changed_at)
                )

        conn.commit()
        conn.close()

        # ── Bildirimler ─────────────────────────────────────────────────────
        for type_, title, message, sub_id in [
            ('renewal',      'Netflix',          'Netflix bu ay yenilendi: ₺149.90', netflix_id),
            ('price_change', 'YouTube Premium',  'Fiyat artışı: ₺59.99 → ₺79.99',  youtube_id),
            ('trial_ending', 'Scribd',           'Deneme 20 Mayıs\'ta bitiyor. İptal etmezseniz ₺99.99 tahsil edilecek.', scribd_id),
        ]:
            self.create_notification(user_id, type_, title, message, sub_id)

        demo_types = ['renewal', 'price_change', 'trial_ending', 'payment_success', 'payment_failed']
        demo_titles = ['Netflix', 'Spotify', 'Adobe', 'iCloud', 'YouTube Premium', 'Notion', 'Hulu', 'Scribd']
        for i in range(27):
            type_ = demo_types[i % len(demo_types)]
            title = demo_titles[i % len(demo_titles)]
            message = f"Ornek bildirim {i + 1}: {title} guncellemesi."
            self.create_notification(user_id, type_, title, message, None)

    def update_password_hash(self, user_id: int, password_hash: str) -> None:
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            'UPDATE users SET password_hash = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
            (password_hash, user_id)
        )
        conn.commit()
        conn.close()

    # -------------------------------------------------------------------------
    # OAUTH STATES (Gmail CSRF protection — single-use, 10-minute TTL)
    # -------------------------------------------------------------------------

    def create_oauth_state(self, user_id: int) -> str:
        nonce = secrets.token_urlsafe(32)
        expires_at = (datetime.datetime.now() + datetime.timedelta(minutes=10)).isoformat()
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM oauth_states WHERE expires_at < ?',
                       (datetime.datetime.now().isoformat(),))
        cursor.execute(
            'INSERT INTO oauth_states (state, user_id, expires_at) VALUES (?, ?, ?)',
            (nonce, user_id, expires_at)
        )
        conn.commit()
        conn.close()
        return nonce

    def consume_oauth_state(self, state: str) -> int | None:
        """Validate and consume a one-time OAuth nonce. Returns user_id or None."""
        if not state:
            return None
        conn = self._connect()
        cursor = conn.cursor()
        cursor.execute(
            'SELECT user_id, expires_at FROM oauth_states WHERE state = ?', (state,)
        )
        row = cursor.fetchone()
        if not row:
            conn.close()
            return None
        user_id, expires_at_str = row['user_id'], row['expires_at']
        cursor.execute('DELETE FROM oauth_states WHERE state = ?', (state,))
        conn.commit()
        conn.close()
        try:
            if datetime.datetime.now() > datetime.datetime.fromisoformat(expires_at_str):
                return None
        except (ValueError, TypeError):
            return None
        return user_id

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
