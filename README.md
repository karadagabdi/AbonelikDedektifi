# Subscription Detector - Full Stack Application

## Kurulum / Setup

### 1. Gereksinimleri Yükle / Install Requirements
```bash
pip install -r requirements.txt
```

### 2. Sunucuyu Başlat / Start Server
```bash
python app.py
```

### 3. Uygulamayı Aç / Open App
Tarayıcıda / In browser: `http://localhost:5000`

## Özellikler / Features

### Backend (Flask + SQLite)
- ✅ RESTful API (CRUD operasyonları)
- ✅ JWT tabanlı kimlik doğrulama
- ✅ SQLite veritabanı (5 tablo)
- ✅ Demo veri otomatik yükleme
- ✅ Veri dışa/içe aktar (JSON)
- ✅ Kategori bazlı analizler
- ✅ Yaklaşan yenilemeler takibi

### Frontend (HTML/CSS/JS)
- ✅ 8 ekran (Onboarding, Login, Register, Dashboard, Subscriptions, Details, Add/Edit, Scan, Alerts, Settings)
- ✅ Türkçe/English dil desteği (120+ çeviri)
- ✅ Koyu/Açık tema desteği
- ✅ Mobil-öncelikli responsive tasarım
- ✅ Touch-optimize edilmiş etkileşimler
- ✅ Animasyonlar ve geçişler
- ✅ Toast bildirimler
- ✅ Modal onay pencereleri

## API Endpoints

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| POST | /api/auth/register | Kayıt ol |
| POST | /api/auth/login | Giriş yap |
| GET | /api/auth/me | Kullanıcı bilgisi |
| POST | /api/auth/logout | Çıkış yap |
| GET | /api/subscriptions | Abonelikleri listele |
| POST | /api/subscriptions | Yeni abonelik ekle |
| GET | /api/subscriptions/<id> | Abonelik detayı |
| PUT | /api/subscriptions/<id> | Abonelik güncelle |
| DELETE | /api/subscriptions/<id> | Abonelik sil |
| GET | /api/subscriptions/stats | İstatistikler |
| GET | /api/notifications | Bildirimleri listele |
| POST | /api/notifications/read-all | Tümünü okundu işaretle |
| PUT | /api/user | Kullanıcı güncelle |
| GET | /api/user/settings | Ayarları getir |
| PUT | /api/user/settings | Ayarları güncelle |
| GET | /api/data/export | Veri dışa aktar |
| POST | /api/data/import | Veri içe aktar |

## Veritabanı Şeması

```
users (id, email, password_hash, name, avatar_url, language, theme, currency, budget_limit, created_at, updated_at)
subscriptions (id, user_id, name, description, amount, currency, frequency, category, status, payment_method, renewal_date, icon, color, notes, created_at, updated_at)
price_history (id, subscription_id, old_amount, new_amount, changed_at)
notifications (id, user_id, type, title, message, subscription_id, is_read, created_at)
settings (id, user_id, email_notifications, push_notifications, price_alerts, renewal_reminders, budget_alerts, auto_detect)
```
