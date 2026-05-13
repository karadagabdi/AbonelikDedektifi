# Abonelik Dedektifi — Full Stack Uygulama

## Kurulum

### 1. Gereksinimleri Yükle
```bash
pip install -r requirements.txt
```

### 2. Sunucuyu Başlat
```bash
python app.py
```

### 3. Uygulamayı Aç
Tarayıcıda: `http://localhost:5000`

---

## Özellikler

### Backend (Flask + SQLite)
- RESTful API (tam CRUD operasyonları)
- JWT tabanlı kimlik doğrulama (7 günlük oturum)
- SQLite veritabanı (5 tablo)
- Demo veri otomatik yükleme (kayıt sonrası)
- Veri dışa/içe aktar (JSON)
- Kategori bazlı harcama analizleri
- Yaklaşan yenilemeler takibi
- Genişletilmiş kullanıcı profili (isim, soyisim, cinsiyet, yaş)

### Frontend (Tek Sayfa Uygulama — HTML/CSS/JS)
- 10 ekran: Onboarding, Login, Register, Dashboard, Abonelikler, Detay, Ekle/Düzenle, E-posta Tara, Bildirimler, Ayarlar
- Türkçe / İngilizce dil desteği (120+ çeviri anahtarı)
- Koyu / Açık tema desteği
- Mobil öncelikli, tam dokunmatik optimize tasarım
- Animasyonlar, toast bildirimleri ve modal pencereler

---

## Son Güncelleme — v2.1.0

### Giriş / Kayıt Sayfaları
- Giriş ve Kayıt sayfalarının sağ üst köşesine küçük **tema** (koyu/açık) ve **dil** (TR/EN) geçiş butonları eklendi
- Kayıt formundaki tema/dil seçimleri artık AppState ile otomatik senkronize oluyor
- Kayıt sırasında seçilen tema ve dil, hesaba kayıt edilip anında uygulanıyor

### Onboarding (Tanıtım Ekranı)
- **3 slaytlı** tanıtım akışı eklendi:
  1. Abonelik takibi genel tanıtımı
  2. Aylık harcama analizi ve özet ekran tanıtımı
  3. Gmail bağlantısı ve otomatik tespit tanıtımı
- Slaytlar arasında **ileri / geri** navigasyon ve dots göstergesi
- **Atla** butonu her slayttan erişilebilir, doğrudan giriş ekranına yönlendirir
- Varsayılan tema koyu (dark) olarak ayarlı

### Ana Sayfa (Dashboard)
- **İlk girişte uygulama turu:** Aylık harcama, aktif abonelik sayısı ve son abonelikler bölgeleri sırasıyla ok ile işaretlenerek kısaca açıklanır; kullanıcı "Atla" veya "Sonraki" ile ilerleyebilir
- **Potansiyel Tasarruf** bloğu artık seçili tema rengiyle tam uyumlu; koyu / açık temada doğal görünür
- **Abonelik Ekleme butonu (FAB)** yalnızca Abonelikler sayfasında görünür; ana sayfada artık gösterilmez

### Abonelikler Sayfası
- **Filtre paneli** gerçek seçeneklerle dolduruldu:
  - **Durum:** Aktif / İptal / Deneme
  - **Sıklık:** Aylık / Yıllık / Haftalık
  - **Sıralama:** Yenileme tarihi, En yüksek tutar, En düşük tutar, İsme göre (A-Z)
  - **Maksimum tutar** sürgüsü (₺0 – ₺2000+)
  - Sıfırla ve Uygula butonları

### Profil / Ayarlar Sayfası
- **Profil bilgileri düzenlenebilir:** İsim (zorunlu), Soyisim, Cinsiyet, Yaş; modal panel üzerinden güncellenir
- **Bildirim ayarlarındaki toggle switch'ler checkbox'a dönüştürüldü** — daha sade ve tutarlı kullanım
- **Veri İçe Aktar** yalnızca `.json` uzantılı dosyaları kabul eder; farklı format seçilirse uyarı gösterilir
- Görünüm bölümündeki tema ve dil seçimleri artık karışmadan bağımsız çalışır

### Koyu Tema İyileştirmesi
- Arka plan: `#13151a` (daha koyu)
- Kart yüzeyi: `#1e2128`
- Kart içi varyant: `#272c36`
- Bloklar artık arka plandan net biçimde ayrışır; tamamen siyah değil, koyu gri tonlarda

### Bug Düzeltmeleri
- **Abonelik ekleme JSON hatası** giderildi (`JSON.parse: Unexpected character` hatası): `request.get_json(force=True, silent=True)` kullanımına geçildi ve `user_id` çift geçiş sorunu düzeltildi
- `get_monthly_total` SQLite Row erişim hatası düzeltildi
- Veri içe/dışa aktarma ve profil güncelleme endpoint'lerine null-body koruma eklendi

---

## API Endpoint'leri

| Method | Endpoint | Açıklama |
|--------|----------|----------|
| POST | /api/auth/register | Kayıt ol |
| POST | /api/auth/login | Giriş yap |
| GET | /api/auth/me | Kullanıcı bilgisi |
| POST | /api/auth/logout | Çıkış yap |
| GET | /api/subscriptions | Abonelikleri listele |
| POST | /api/subscriptions | Yeni abonelik ekle |
| GET | /api/subscriptions/\<id\> | Abonelik detayı |
| PUT | /api/subscriptions/\<id\> | Abonelik güncelle |
| DELETE | /api/subscriptions/\<id\> | Abonelik sil |
| GET | /api/subscriptions/stats | İstatistikler |
| GET | /api/notifications | Bildirimleri listele |
| POST | /api/notifications/read-all | Tümünü okundu işaretle |
| PUT | /api/user | Kullanıcı güncelle |
| GET | /api/user/settings | Ayarları getir |
| PUT | /api/user/settings | Ayarları güncelle |
| GET | /api/data/export | Veri dışa aktar |
| POST | /api/data/import | Veri içe aktar |

---

## Veritabanı Şeması

```
users
  id, email, password_hash, name, surname, gender, age,
  avatar_url, language, theme, currency, budget_limit,
  gmail_connected, gmail_email, onboarding_done,
  created_at, updated_at

subscriptions
  id, user_id, name, description, amount, currency,
  frequency, category, status, payment_method,
  renewal_date, trial_end_date, icon, color, notes,
  created_at, updated_at

price_history
  id, subscription_id, old_amount, new_amount, changed_at

notifications
  id, user_id, type, title, message, subscription_id,
  is_read, created_at

settings
  id, user_id, email_notifications, push_notifications,
  price_alerts, renewal_reminders, budget_alerts, auto_detect
```
