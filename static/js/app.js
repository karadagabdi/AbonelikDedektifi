// ==================== API CLIENT ====================
const API = {
    baseUrl: window.location.origin,
    token: localStorage.getItem('auth_token') || '',

    async request(method, endpoint, data = null) {
        const url = `${this.baseUrl}/api${endpoint}`;
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${this.token}`
            }
        };
        if (data) options.body = JSON.stringify(data);

        try {
            const response = await fetch(url, options);
            const result = await response.json();
            if (!response.ok) throw new Error(result.error || 'Request failed');
            return result;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    },

    get(endpoint) { return this.request('GET', endpoint); },
    post(endpoint, data) { return this.request('POST', endpoint, data); },
    put(endpoint, data) { return this.request('PUT', endpoint, data); },
    del(endpoint) { return this.request('DELETE', endpoint); }
};

// ==================== I18N ====================
const TRANSLATIONS = {
    tr: {
        app_name: "Abonelik Dedektifi", welcome: "Hoş geldin", monthly_spending: "Aylık Harcama",
        active_subs: "Aktif Abonelik", upcoming: "Yaklaşan", recent_subs: "Son Abonelikler",
        view_all: "Tümünü Gör", potential_savings: "Potansiyel Tasarruf", review_now: "Şimdi İncele",
        home: "Ana Sayfa", subs: "Abonelikler", alerts: "Bildirimler", profile: "Profil",
        settings: "Ayarlar", add_sub: "Abonelik Ekle", cancel_reminder: "İptal Hatırlatıcısı",
        price_history: "Fiyat Geçmişi", total_spent: "Toplam Harcama", next_payment: "Sonraki Ödeme",
        monthly: "Aylık", annual: "Yıllık", weekly: "Haftalık", daily: "Günlük", trial: "Deneme", cancelled: "İptal Edildi",
        scan_email: "E-posta Tara", upload_statement: "Banka Ekstresi Yükle", connect_gmail: "Gmail'e Bağlan",
        notifications: "Bildirimler", pending: "Bekleyen", this_month: "Bu Ay", history: "Geçmiş",
        language: "Dil", theme: "Tema", dark: "Koyu", light: "Açık", turkish: "Türkçe", english: "English",
        save: "Kaydet", cancel: "İptal", delete: "Sil", edit: "Düzenle", name: "İsim", amount: "Tutar",
        currency: "Para Birimi", category: "Kategori", renewal_date: "Yenileme Tarihi", frequency: "Sıklık",
        notes: "Notlar", search: "Ara", no_subs: "Henüz abonelik eklenmemiş", days_left: "gün kaldı",
        price_increased: "Zamlandı", trial_ending: "Deneme bitiyor", payment_success: "Ödeme başarılı",
        days_ago: "gün önce", just_now: "az önce", spending_trend: "Harcama Trendi",
        vs_last_month: "geçen aya göre", logout: "Çıkış Yap", account: "Hesap",
        notifications_settings: "Bildirim Ayarları", data_export: "Veri Dışa Aktar",
        data_import: "Veri İçe Aktar", about: "Hakkında", version: "Versiyon",
        privacy_policy: "Gizlilik Politikası", terms: "Kullanım Koşulları", backup: "Yedekle",
        auto_detect: "Otomatik Tespit", scanning: "Taranıyor...", found: "bulundu",
        scan_complete: "Tarama tamamlandı", no_results: "Sonuç bulunamadı", drop_file: "Dosyayı buraya bırak",
        supported_formats: "Desteklenen formatlar: PDF, CSV", analyzing: "Analiz ediliyor...",
        subscriptions_found: "abonelik bulundu", confirm_delete: "Silmek istediğine emin misin?",
        subscription_added: "Abonelik eklendi", subscription_updated: "Abonelik güncellendi",
        subscription_deleted: "Abonelik silindi", error_occurred: "Bir hata oluştu",
        reminder_set: "Hatırlatıcı ayarlandı", reminder_cancelled: "İptal hatırlatıcısı geri alındı", price_alert: "Fiyat Alarmı",
        budget_limit: "Bütçe Limiti", spending_insights: "Harcama Analizi",
        category_entertainment: "Eğlence", category_software: "Yazılım", category_music: "Müzik",
        category_cloud: "Bulut", category_fitness: "Fitness", category_news: "Haber",
        category_gaming: "Oyun", category_other: "Diğer", status_active: "Aktif",
        pay_monthly: "Aylık Öde", pay_yearly: "Yıllık Öde", free_trial: "Ücretsiz Deneme",
        renews_on: "tarihinde yenileniyor", payment_method: "Ödeme Yöntemi",
        get_started: "Hemen Başla", skip: "Atla",
        onboarding_title: "Unuttuğun abonelikler cebinde kalsın",
        onboarding_desc: "Gereksiz harcamaları anında tespit edin ve bütçenizi kontrol altına alın.",
        secure: "GÜVENLİ", quick_scan: "HIZLI TARAMA",
        upload_desc: "PDF formatındaki banka dökümlerini analiz etmemiz için buraya yükle.",
        email_desc: "Gelen kutunuzdaki fatura ve onay e-postalarını otomatik olarak tarayalım.",
        scan_desc: "Son 12 aylık veriler inceleniyor.", details: "Detaylar", appearance: "Görünüm",
        data: "Veri", renewal_reminders: "Yenileme Hatırlatıcıları", price_alerts: "Fiyat Uyarıları",
        budget_alerts: "Bütçe Uyarıları", mark_read: "Okundu İşaretle",
        delete_desc: "Bu işlem geri alınamaz.", since_start: "Başlangıçtan beri",
        no_account: "Hesabınız yok mu?", have_account: "Zaten hesabınız var mı?",
        register: "Kayıt Ol", login: "Giriş Yap",
        savings_desc: "Kullanmadığınız abonelikler tespit edildi.",
        filter_paid: "Ödenen", filter_unpaid: "Ödenmeyen", filter_all: "Tümü",
        no_recent_paid: "Henüz bu ay ödeme yapılmış aboneliğiniz bulunmamaktadır.",
        no_recent_paid_desc: "İlk yenileme gerçekleştiğinde burada görünecektir.",
        paid_on: "ödendi",
        create_account: "Hesap Oluştur",
        password: "Şifre",
        email_label: "E-posta",
        credit_card: "Kredi Kartı",
        bank_account: "Banka Hesabı",
        crypto_label: "Kripto",
        gmail_scan_title: "Gmail ile Abonelik Tara",
        gmail_scan_subtitle: "Gelen kutunuzu otomatik tara",
        connect: "Bağlan",
        scan_btn: "Tara",
        not_scanned_yet: "Henüz taranmadı",
        last_scan: "Son tarama",
        status_filter: "Durum",
        status_cancelled_label: "İptal",
        payment_freq_label: "Ödeme Sıklığı",
        sort_by: "Sıralama",
        sort_renewal: "Yenileme Tarihine Göre",
        sort_amount_desc: "En Yüksek Tutar",
        sort_amount_asc: "En Düşük Tutar",
        sort_name_az: "İsme Göre (A-Z)",
        max_amount_label: "Maksimum Tutar (₺)",
        all_amounts: "Tümü",
        reset: "Sıfırla",
        apply: "Uygula",
        filter_title: "Filtrele",
        edit_payment: "Ödemeyi Düzenle",
        payment_date_label: "Ödeme Tarihi",
        profile_info: "Profil Bilgileri",
        first_name_label: "İsim *",
        last_name_label: "Soyisim",
        gender_label: "Cinsiyet",
        gender_unspecified: "Belirtme",
        gender_male: "Erkek",
        gender_female: "Kadın",
        gender_other: "Diğer",
        age_label: "Yaş",
        email_change_note: "E-posta (değiştirmek için şifre gerekir)",
        scheduled_price_title: "Gelecek Fiyat Değişikliği",
        scheduled_price_desc: "Ödeme günü geldiğinde sistem bu yeni fiyatı otomatik olarak uygular.",
        new_amount_label: "Yeni Tutar",
        effective_date_label: "Geçerlilik Tarihi",
        clear_scheduled: "Zamanlanmış değişikliği temizle",
        gmail_detected_label: "Gmail ile Tespit Edildi",
        gmail_detected_suffix: " isimde bir abonelik tespit edildi.",
        gmail_add_question: "Kayıtlı aboneliklere eklensin mi?",
        no_btn: "Hayır",
        yes_add: "Evet, Ekle",
        login_success: "Giriş başarılı",
        account_created: "Hesap oluşturuldu!",
        mark_read_success: "Tüm bildirimler okundu işaretlendi",
        mark_read_failed: "Okunanlar işaretlenemedi",
        gmail_connected_label: "Gmail Bağlı",
        gmail_disconnected: "Gmail bağlantısı kesildi",
        gmail_disconnect_failed: "Bağlantı kesilemedi",
        name_required: "İsim zorunludur",
        profile_updated: "Profil güncellendi",
        profile_update_failed: "Güncelleme başarısız",
        payment_updated: "Ödeme güncellendi",
        enter_valid: "Lütfen geçerli tutar ve tarih girin",
        already_scanned: "Bu gün için tarama zaten yapıldı",
        no_new_subs: "Yeni abonelik tespit edilmedi",
        scan_failed: "Tarama başarısız",
        update_filter_label: "Tümü",
        first_month: "İlk ay",
        gmail_disconnect_confirm_title: "Gmail Bağlantısını Kes",
        gmail_disconnect_confirm_desc: "Gmail bağlantısı kesilecektir."
    },
    en: {
        app_name: "Subscription Detector", welcome: "Welcome", monthly_spending: "Monthly Spending",
        active_subs: "Active Subs", upcoming: "Upcoming", recent_subs: "Recent Subs",
        view_all: "View All", potential_savings: "Potential Savings", review_now: "Review Now",
        home: "Home", subs: "Subs", alerts: "Alerts", profile: "Profile", settings: "Settings",
        add_sub: "Add Subscription", cancel_reminder: "Cancel Reminder", price_history: "Price History",
        total_spent: "Total Spent", next_payment: "Next Payment", monthly: "Monthly", annual: "Annual",
        weekly: "Weekly", daily: "Daily", trial: "Trial", cancelled: "Cancelled", scan_email: "Scan Email",
        upload_statement: "Upload Statement", connect_gmail: "Connect Gmail",
        notifications: "Notifications", pending: "Pending", this_month: "This Month", history: "History",
        language: "Language", theme: "Theme", dark: "Dark", light: "Light", turkish: "Turkish",
        english: "English", save: "Save", cancel: "Cancel", delete: "Delete", edit: "Edit",
        name: "Name", amount: "Amount", currency: "Currency", category: "Category",
        renewal_date: "Renewal Date", frequency: "Frequency", notes: "Notes", search: "Search",
        no_subs: "No subscriptions yet", days_left: "days left", price_increased: "Price Increased",
        trial_ending: "Trial Ending", payment_success: "Payment Successful", days_ago: "days ago",
        just_now: "just now", spending_trend: "Spending Trend", vs_last_month: "vs last month",
        logout: "Logout", account: "Account", notifications_settings: "Notification Settings",
        data_export: "Export Data", data_import: "Import Data", about: "About", version: "Version",
        privacy_policy: "Privacy Policy", terms: "Terms of Service", backup: "Backup",
        auto_detect: "Auto Detect", scanning: "Scanning...", found: "found",
        scan_complete: "Scan Complete", no_results: "No results found", drop_file: "Drop file here",
        supported_formats: "Supported formats: PDF, CSV", analyzing: "Analyzing...",
        subscriptions_found: "subscriptions found", confirm_delete: "Are you sure you want to delete?",
        subscription_added: "Subscription added", subscription_updated: "Subscription updated",
        subscription_deleted: "Subscription deleted", error_occurred: "An error occurred",
        reminder_set: "Reminder set", reminder_cancelled: "Cancel reminder reverted", price_alert: "Price Alert", budget_limit: "Budget Limit",
        spending_insights: "Spending Insights", category_entertainment: "Entertainment",
        category_software: "Software", category_music: "Music", category_cloud: "Cloud",
        category_fitness: "Fitness", category_news: "News", category_gaming: "Gaming",
        category_other: "Other", status_active: "Active", pay_monthly: "Pay Monthly",
        pay_yearly: "Pay Yearly", free_trial: "Free Trial", renews_on: "renews on",
        payment_method: "Payment Method", get_started: "Get Started", skip: "Skip",
        onboarding_title: "Track Every Subscription",
        onboarding_desc: "Never miss a payment or overpay again. Smart tracking for all your recurring expenses.",
        secure: "SECURE", quick_scan: "QUICK SCAN",
        upload_desc: "Upload your bank statement in PDF format for analysis.",
        email_desc: "Automatically scan your inbox for subscription emails.",
        scan_desc: "Analyzing last 12 months of data.", details: "Details", appearance: "Appearance",
        data: "Data", renewal_reminders: "Renewal Reminders", price_alerts: "Price Alerts",
        budget_alerts: "Budget Alerts", mark_read: "Mark Read",
        delete_desc: "This action cannot be undone.", since_start: "Since start",
        no_account: "Don't have an account?", have_account: "Already have an account?",
        register: "Register", login: "Login",
        savings_desc: "We noticed subscriptions you haven't used.",
        filter_paid: "Paid", filter_unpaid: "Unpaid", filter_all: "All",
        no_recent_paid: "No payments recorded this month yet.",
        no_recent_paid_desc: "Your first renewal will appear here.",
        paid_on: "paid on",
        create_account: "Create Account",
        password: "Password",
        email_label: "Email",
        credit_card: "Credit Card",
        bank_account: "Bank Account",
        crypto_label: "Crypto",
        gmail_scan_title: "Scan with Gmail",
        gmail_scan_subtitle: "Auto-scan your inbox",
        connect: "Connect",
        scan_btn: "Scan",
        not_scanned_yet: "Not scanned yet",
        last_scan: "Last scan",
        status_filter: "Status",
        status_cancelled_label: "Cancelled",
        payment_freq_label: "Payment Frequency",
        sort_by: "Sort",
        sort_renewal: "By Renewal Date",
        sort_amount_desc: "Highest Amount",
        sort_amount_asc: "Lowest Amount",
        sort_name_az: "By Name (A-Z)",
        max_amount_label: "Max Amount (₺)",
        all_amounts: "All",
        reset: "Reset",
        apply: "Apply",
        filter_title: "Filter",
        edit_payment: "Edit Payment",
        payment_date_label: "Payment Date",
        profile_info: "Profile Info",
        first_name_label: "Name *",
        last_name_label: "Last Name",
        gender_label: "Gender",
        gender_unspecified: "Not specified",
        gender_male: "Male",
        gender_female: "Female",
        gender_other: "Other",
        age_label: "Age",
        email_change_note: "Email (password required to change)",
        scheduled_price_title: "Upcoming Price Change",
        scheduled_price_desc: "The system will apply this price automatically when payment is due.",
        new_amount_label: "New Amount",
        effective_date_label: "Effective Date",
        clear_scheduled: "Clear scheduled change",
        gmail_detected_label: "Detected via Gmail",
        gmail_detected_suffix: " subscription detected.",
        gmail_add_question: "Add to your subscriptions?",
        no_btn: "No",
        yes_add: "Yes, Add",
        login_success: "Login successful",
        account_created: "Account created!",
        mark_read_success: "All notifications marked as read",
        mark_read_failed: "Failed to mark as read",
        gmail_connected_label: "Gmail Connected",
        gmail_disconnected: "Gmail disconnected",
        gmail_disconnect_failed: "Failed to disconnect",
        name_required: "Name is required",
        profile_updated: "Profile updated",
        profile_update_failed: "Update failed",
        payment_updated: "Payment updated",
        enter_valid: "Please enter a valid amount and date",
        already_scanned: "Already scanned for today",
        no_new_subs: "No new subscriptions detected",
        scan_failed: "Scan failed",
        update_filter_label: "All",
        first_month: "First month",
        gmail_disconnect_confirm_title: "Disconnect Gmail",
        gmail_disconnect_confirm_desc: "Gmail connection will be disconnected."
    }
};

// ==================== DATE UTILITIES ====================
const DateUtils = {
    currentYearMonth(d = new Date()) {
        return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}`;
    },
    toDisplay(isoStr) {
        if (!isoStr) return '';
        const s = String(isoStr).slice(0, 10);
        const [y, m, d] = s.split('-');
        if (!y || !m || !d) return s;
        return `${d}/${m}/${y}`;
    },
    toIso(displayStr) {
        if (!displayStr) return '';
        const s = String(displayStr).trim();
        const [d, m, y] = s.split('/');
        if (!y || !m || !d) return s;
        return `${y}-${m}-${d}`;
    },
    autoFormat(input) {
        let v = input.value.replace(/\D/g, '');
        if (v.length > 8) v = v.slice(0, 8);
        if (v.length > 4) v = v.slice(0, 2) + '/' + v.slice(2, 4) + '/' + v.slice(4);
        else if (v.length > 2) v = v.slice(0, 2) + '/' + v.slice(2);
        input.value = v;
    },
    formatRelative(dateStr, lang) {
        const date = new Date(dateStr);
        const now = new Date();
        const diff = Math.floor((now - date) / (1000 * 60 * 60 * 24));
        const t = TRANSLATIONS[lang];
        if (diff === 0) return t.just_now;
        if (diff === 1) return `1 ${t.days_ago}`;
        if (diff < 7) return `${diff} ${t.days_ago}`;
        const dd = String(date.getDate()).padStart(2, '0');
        const mm = String(date.getMonth() + 1).padStart(2, '0');
        return `${dd}/${mm}/${date.getFullYear()}`;
    },
};

// ==================== COMPUTE ====================
const Compute = {
    dashboardStats(stats) {
        return {
            monthly:      stats.monthly_total || 0,
            prevMonth:    stats.previous_month_total || 0,
            paidCount:    stats.paid_this_month_count ?? 0,
            upcomingCount: stats.upcoming_unpaid_count ?? 0,
        };
    },

    trend(current, prev) {
        if (!prev) return null;
        const raw = ((current - prev) / prev * 100);
        return { raw, pct: Math.abs(raw).toFixed(1), sign: raw >= 0 ? '+' : '-' };
    },

    filteredSubs(subs, state) {
        const { filterPayment, filterCategory, filterStatuses, filterFreqs,
                filterMaxAmount, filterSort, searchQuery } = state;
        const today = new Date().toISOString().slice(0, 10);
        const month = DateUtils.currentYearMonth();

        let list = [...subs];

        if (filterPayment === 'paid') {
            list = list.filter(s => s.paid_this_month);
        } else if (filterPayment === 'unpaid') {
            list = list.filter(s =>
                s.status === 'active' &&
                !s.paid_this_month &&
                s.renewal_date?.startsWith(month) &&
                s.renewal_date > today
            );
        } else {
            if (filterStatuses?.length) {
                list = list.filter(s => filterStatuses.includes(s.status));
            }
            if (filterFreqs?.length) {
                list = list.filter(s => filterFreqs.includes(s.frequency));
            }
        }

        if (filterCategory && filterCategory !== 'all') {
            list = list.filter(s => s.category === filterCategory);
        }
        if (filterMaxAmount < Infinity) {
            list = list.filter(s => s.amount <= filterMaxAmount);
        }
        if (searchQuery) {
            const q = searchQuery.toLowerCase();
            list = list.filter(s =>
                s.name.toLowerCase().includes(q) ||
                (s.description || '').toLowerCase().includes(q)
            );
        }

        if (filterSort === 'amount_desc') list.sort((a, b) => b.amount - a.amount);
        else if (filterSort === 'amount_asc') list.sort((a, b) => a.amount - b.amount);
        else if (filterSort === 'name_asc') list.sort((a, b) => a.name.localeCompare(b.name));
        else list.sort((a, b) => (a.renewal_date || '').localeCompare(b.renewal_date || ''));

        return list;
    },

    visibleTotal(subs, language) {
        let total = 0;
        subs.forEach(s => {
            const amt = parseFloat(s.amount) || 0;
            total += (s.currency === 'USD' && language === 'tr') ? amt * 32 : amt;
        });
        return { count: subs.length, total };
    },
};

// ==================== STORE ====================
const Store = {
    _inflightPromise: null,
    _lastRefreshAt: 0,
    _activeMonth: '',
    STALE_MS: 8000,

    isFresh() {
        return (Date.now() - this._lastRefreshAt) < this.STALE_MS;
    },

    refresh() {
        if (!AppState.user) return Promise.resolve();
        if (this._inflightPromise) return this._inflightPromise;

        const month = DateUtils.currentYearMonth();
        if (this._activeMonth && this._activeMonth !== month) {
            AppState.subscriptions = [];
            AppState.stats = {};
            AppState.recentPaid = [];
        }
        this._activeMonth = month;

        this._inflightPromise = Promise.all([
            API.get('/subscriptions'),
            API.get('/subscriptions/stats'),
            API.get('/subscriptions/recent-paid'),
        ]).then(([subsRes, statsRes, recentRes]) => {
            AppState.subscriptions = subsRes.subscriptions || [];
            AppState.stats = statsRes;
            AppState.recentPaid = recentRes.subscriptions || [];
            this._lastRefreshAt = Date.now();
        }).catch(e => {
            console.error('Store.refresh error:', e);
        }).finally(() => {
            this._inflightPromise = null;
        });

        return this._inflightPromise;
    },

    async refreshNotificationBadge() {
        try {
            const { count } = await API.get('/notifications/unread-count');
            const badge = document.getElementById('nav-badge');
            if (badge) {
                badge.textContent = count;
                badge.classList.toggle('hidden', count === 0);
            }
        } catch (e) {}
    },
};

// ==================== APP STATE ====================
const AppState = {
    currentPage: 'onboarding',
    pageHistory: [],
    language: localStorage.getItem('lang') || 'tr',
    theme: localStorage.getItem('theme') || 'dark',
    user: null,
    subscriptions: [],
    notifications: [],
    stats: {},
    recentPaid: [],
    settings: {},
    currentSubscription: null,
    deleteTarget: null,
    editingPaymentId: null,
    filterCategory: 'all',
    filterPayment: null,
    filterStatuses: ['active'],
    filterFreqs: ['monthly', 'annual'],
    filterSort: 'renewal_date',
    filterMaxAmount: Infinity,
    searchQuery: '',
    isLoading: false,
    onbSlide: 0,
    tourStep: 0,
    gmailPending: [],
    gmailCurrentDetection: null,
    cancelReminder: {},
};

// ==================== APP CONTROLLER ====================
const app = {
    // --- Initialization ---
    async init() {
        this.applyTheme();
        this.applyLanguage();
        this._updateQuickIcons();
        this.setupEventListeners();

        // Check authentication
        const token = localStorage.getItem('auth_token');
        if (token) {
            API.token = token;
            try {
                const result = await API.get('/auth/me');
                AppState.user = result.user;
                this.updateUserUI();

                const params = new URLSearchParams(window.location.search);
                if (params.get('gmail_connected') === '1') {
                    history.replaceState({}, '', '/');
                    this.goToPage('subscriptions', true);
                    this.showToast('Gmail başarıyla bağlandı!');
                    setTimeout(() => this.gmailInit(), 500);
                } else if (params.get('gmail_error')) {
                    history.replaceState({}, '', '/');
                    this.showToast('Gmail bağlantısı başarısız: ' + params.get('gmail_error'));
                    this.goToPage('dashboard', true);
                } else {
                    this.goToPage('dashboard', true);
                }

                setTimeout(() => this.gmailInit(), 1000);
            } catch (error) {
                localStorage.removeItem('auth_token');
                this.goToPage('login', true);
            }
        } else {
            if (localStorage.getItem('onboarding_complete')) {
                this.goToPage('login', true);
            }
        }
    },

    setupEventListeners() {
        const searchInput = document.getElementById('sub-search');
        if (searchInput) {
            searchInput.addEventListener('input', (e) => {
                AppState.searchQuery = e.target.value.toLowerCase();
                this.renderSubscriptionsList(true); // state already loaded — no re-fetch
            });
        }

        document.querySelectorAll('#category-filters button').forEach(btn => {
            btn.addEventListener('click', () => {
                document.querySelectorAll('#category-filters button').forEach(b => {
                    b.classList.remove('bg-secondary', 'text-on-secondary');
                    b.classList.add('bg-surface-variant', 'text-primary');
                });
                btn.classList.remove('bg-surface-variant', 'text-primary');
                btn.classList.add('bg-secondary', 'text-on-secondary');
                AppState.filterCategory = btn.dataset.category;
                this.renderSubscriptionsList(true); // state already loaded — no re-fetch
            });
        });
    },

    // --- Authentication ---
    async login(event) {
        event.preventDefault();
        const email = document.getElementById('login-email').value;
        const password = document.getElementById('login-password').value;

        try {
            const result = await API.post('/auth/login', { email, password });
            localStorage.setItem('auth_token', result.token);
            API.token = result.token;
            AppState.user = result.user;
            this.updateUserUI();
            this.showToast(TRANSLATIONS[AppState.language].login_success);
            this.goToPage('dashboard', true);
        } catch (error) {
            this.showToast(error.message || TRANSLATIONS[AppState.language].error_occurred);
        }
    },

    async register(event) {
        event.preventDefault();
        const data = {
            name: document.getElementById('reg-name').value,
            email: document.getElementById('reg-email').value,
            password: document.getElementById('reg-password').value,
            language: document.getElementById('reg-language').value,
            theme: document.getElementById('reg-theme').value
        };

        try {
            const result = await API.post('/auth/register', data);
            localStorage.setItem('auth_token', result.token);
            API.token = result.token;
            AppState.user = result.user;
            this.changeLanguage(result.user.language);
            this.changeTheme(result.user.theme);
            this.updateUserUI();
            this.showToast(TRANSLATIONS[AppState.language].account_created);
            this.goToPage('dashboard', true);
        } catch (error) {
            this.showToast(error.message || 'Registration failed');
        }
    },

    async logout() {
        try {
            await API.post('/auth/logout');
        } catch (e) {}
        localStorage.removeItem('auth_token');
        localStorage.removeItem('onboarding_complete');
        AppState.user = null;
        AppState.subscriptions = [];
        AppState.notifications = [];
        location.reload();
    },

    updateUserUI() {
        if (!AppState.user) return;
        const name = AppState.user.name || 'User';
        const email = AppState.user.email || '';
        const avatar = `https://ui-avatars.com/api/?name=${encodeURIComponent(name)}&background=515e7a&color=fff`;

        const avatarImg = document.getElementById('user-avatar');
        if (avatarImg) avatarImg.src = avatar;

        const alertsAvatar = document.getElementById('alerts-avatar');
        if (alertsAvatar) alertsAvatar.src = avatar;

        const userName = document.getElementById('user-name');
        if (userName) userName.textContent = name;

        const settingsAvatar = document.getElementById('settings-avatar');
        if (settingsAvatar) settingsAvatar.src = avatar;

        const settingsName = document.getElementById('settings-name');
        if (settingsName) settingsName.textContent = name;

        const settingsEmail = document.getElementById('settings-email');
        if (settingsEmail) settingsEmail.textContent = email;
    },

    // --- Navigation ---
    goToPage(page, replace = false) {
        if (!replace) AppState.pageHistory.push(AppState.currentPage);

        document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
        const targetPage = document.getElementById(`page-${page}`);
        if (targetPage) {
            targetPage.classList.add('active');
            AppState.currentPage = page;
        }

        this.updateNavVisibility();
        this.updateNavActiveState(page);

        if (page === 'dashboard') {
            this.renderDashboard();
            if (!localStorage.getItem('tour_done')) {
                setTimeout(() => this.startTour(), 800);
            }
        }
        if (page === 'subscriptions') { this.renderSubscriptionsList(); this.gmailInit(); }
        if (page === 'alerts') this.renderNotifications();
        if (page === 'details' && AppState.currentSubscription) this.renderDetails();
        if (page === 'settings') this.loadSettings();
        if (page === 'login' || page === 'register') this._updateQuickIcons();

        window.scrollTo(0, 0);
    },

    goBack() {
        const prev = AppState.pageHistory.pop();
        this.goToPage(prev || 'dashboard', true);
    },

    completeOnboarding() {
        localStorage.setItem('onboarding_complete', 'true');
        this.goToPage('login', true);
    },

    skipOnboarding() { this.completeOnboarding(); },

    onbNext() {
        const total = 3;
        if (AppState.onbSlide < total - 1) {
            this._onbGoTo(AppState.onbSlide + 1);
        } else {
            this.completeOnboarding();
        }
    },

    onbPrev() {
        if (AppState.onbSlide > 0) this._onbGoTo(AppState.onbSlide - 1);
    },

    _onbGoTo(idx) {
        const slides = document.querySelectorAll('.onb-slide');
        const dots = document.querySelectorAll('.onb-dot');
        slides.forEach((s, i) => {
            if (i === idx) {
                s.classList.remove('translate-x-full', 'opacity-0', '-translate-x-full');
            } else if (i < idx) {
                s.classList.remove('translate-x-full', 'opacity-0');
                s.classList.add('-translate-x-full', 'opacity-0');
            } else {
                s.classList.remove('-translate-x-full', 'opacity-0');
                s.classList.add('translate-x-full', 'opacity-0');
            }
        });
        dots.forEach((d, i) => {
            d.className = i === idx
                ? 'w-6 h-2 rounded-full bg-secondary onb-dot'
                : 'w-2 h-2 rounded-full bg-outline-variant onb-dot';
        });
        const prevBtn = document.getElementById('onb-prev');
        const nextBtn = document.getElementById('onb-next');
        if (prevBtn) {
            prevBtn.classList.toggle('opacity-0', idx === 0);
            prevBtn.classList.toggle('pointer-events-none', idx === 0);
        }
        if (nextBtn) {
            const isLast = idx === 2;
            nextBtn.textContent = isLast
                ? (AppState.language === 'tr' ? 'Hemen Başla' : 'Get Started')
                : (AppState.language === 'tr' ? 'Sonraki' : 'Next');
        }
        AppState.onbSlide = idx;
    },

    updateNavVisibility() {
        const nav = document.getElementById('bottom-nav');
        const fab = document.getElementById('fab');
        const hideNavOn = ['onboarding', 'login', 'register', 'add', 'details', 'scan'];
        const showFabOn = ['subscriptions'];

        if (hideNavOn.includes(AppState.currentPage)) {
            nav.classList.add('hidden');
            fab.classList.add('hidden');
        } else {
            nav.classList.remove('hidden');
            if (showFabOn.includes(AppState.currentPage)) {
                fab.classList.remove('hidden');
            } else {
                fab.classList.add('hidden');
            }
        }
    },

    updateNavActiveState(page) {
        document.querySelectorAll('.nav-btn').forEach(btn => {
            const icon = btn.querySelector('.material-symbols-outlined');
            const text = btn.querySelector('.text-micro');

            if (btn.dataset.page === page) {
                icon.classList.add('text-secondary');
                icon.classList.remove('text-on-surface-variant');
                icon.style.fontVariationSettings = "'FILL' 1, 'wght' 400, 'GRAD' 0, 'opsz' 24";
                text.classList.add('text-secondary');
                text.classList.remove('text-on-surface-variant');
            } else {
                icon.classList.remove('text-secondary');
                icon.classList.add('text-on-surface-variant');
                icon.style.fontVariationSettings = "'FILL' 0, 'wght' 400, 'GRAD' 0, 'opsz' 24";
                text.classList.remove('text-secondary');
                text.classList.add('text-on-surface-variant');
            }
        });
    },

    // --- Theme & Language ---
    applyTheme() {
        const html = document.documentElement;
        if (AppState.theme === 'dark') {
            html.classList.add('dark');
            html.classList.remove('light');
        } else {
            html.classList.remove('dark');
            html.classList.add('light');
        }

        const metaTheme = document.querySelector('meta[name="theme-color"]');
        if (metaTheme) metaTheme.content = AppState.theme === 'dark' ? '#1A1D23' : '#fbf8fb';

        const themeSelect = document.getElementById('settings-theme');
        if (themeSelect) themeSelect.value = AppState.theme;
        const regTheme = document.getElementById('reg-theme');
        if (regTheme) regTheme.value = AppState.theme;
        this._updateQuickIcons();
    },

    async changeTheme(theme) {
        AppState.theme = theme;
        localStorage.setItem('theme', theme);
        this.applyTheme();

        if (AppState.user) {
            try {
                await API.put('/user', { theme });
            } catch (e) {}
        }

        this.showToast(TRANSLATIONS[AppState.language].theme + ': ' + TRANSLATIONS[AppState.language][theme]);
    },

    applyLanguage() {
        const html = document.documentElement;
        html.lang = AppState.language;

        document.querySelectorAll('[data-i18n]').forEach(el => {
            const key = el.dataset.i18n;
            if (TRANSLATIONS[AppState.language][key]) {
                el.textContent = TRANSLATIONS[AppState.language][key];
            }
        });

        document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
            const key = el.dataset.i18nPlaceholder;
            if (TRANSLATIONS[AppState.language][key]) {
                el.placeholder = TRANSLATIONS[AppState.language][key];
            }
        });

        const langSelect = document.getElementById('settings-language');
        if (langSelect) langSelect.value = AppState.language;
        const regLang = document.getElementById('reg-language');
        if (regLang) regLang.value = AppState.language;

        const slider = document.getElementById('filter-max-amount');
        const amountLabel = document.getElementById('filter-amount-val');
        if (slider && amountLabel) {
            amountLabel.textContent = parseInt(slider.value) >= 2000
                ? TRANSLATIONS[AppState.language].all_amounts
                : '₺' + slider.value;
        }
    },

    async changeLanguage(lang) {
        AppState.language = lang;
        localStorage.setItem('lang', lang);
        this.applyLanguage();

        if (AppState.user) {
            try {
                await API.put('/user', { language: lang });
            } catch (e) {}
        }

        this.showToast(TRANSLATIONS[lang].language + ': ' + TRANSLATIONS[lang][lang === 'tr' ? 'turkish' : 'english']);
    },

    // --- Dashboard ---
    async renderDashboard() {
        try {
            await Store.refresh();
            Store.refreshNotificationBadge();

            const s = Compute.dashboardStats(AppState.stats);
            const t = TRANSLATIONS[AppState.language];

            const totalEl = document.getElementById('dashboard-total');
            if (totalEl) totalEl.textContent = `₺${s.monthly.toFixed(2)}`;

            const trendEl = document.getElementById('dashboard-trend');
            const trendIconEl = document.getElementById('dashboard-trend-icon');
            if (trendEl) {
                const trend = Compute.trend(s.monthly, s.prevMonth);
                if (!trend) {
                    trendEl.textContent = t.first_month;
                    trendEl.className = 'text-title text-on-surface-variant';
                    if (trendIconEl) { trendIconEl.textContent = 'trending_flat'; trendIconEl.className = 'material-symbols-outlined text-on-surface-variant'; }
                } else {
                    const isUp = trend.raw >= 0;
                    trendEl.textContent = `${trend.sign}${trend.pct}% ${t.vs_last_month}`;
                    trendEl.className = `text-title ${isUp ? 'text-error' : 'text-success'}`;
                    if (trendIconEl) {
                        trendIconEl.textContent = isUp ? 'trending_up' : 'trending_down';
                        trendIconEl.className = `material-symbols-outlined ${isUp ? 'text-error' : 'text-success'}`;
                    }
                }
            }

            const activeEl = document.getElementById('dashboard-active-count');
            if (activeEl) activeEl.textContent = s.paidCount;

            const upcomingEl = document.getElementById('dashboard-upcoming-count');
            if (upcomingEl) upcomingEl.textContent = s.upcomingCount;

            const recentList = document.getElementById('dashboard-recent-list');
            if (recentList) {
                const recentPaid = AppState.recentPaid || [];
                if (recentPaid.length === 0) {
                    recentList.innerHTML = `
                        <div class="flex flex-col items-center justify-center py-8 gap-3 text-center">
                            <span class="material-symbols-outlined text-5xl text-on-surface-variant/30" style="font-variation-settings:'FILL' 0">receipt_long</span>
                            <p class="text-body text-on-surface-variant/60">${t.no_recent_paid}</p>
                            <p class="text-small text-on-surface-variant/40">${t.no_recent_paid_desc}</p>
                        </div>`;
                } else {
                    recentList.innerHTML = recentPaid.map((sub, i) => this.createRecentPaidCard(sub, i)).join('');
                }
            }

            this._renderCategoryInsights(AppState.stats.category_breakdown || []);
        } catch (error) {
            console.error('Dashboard error:', error);
        }
    },

    _renderCategoryInsights(breakdown) {
        const section = document.getElementById('dashboard-insights');
        if (!section) return;
        if (!breakdown || breakdown.length === 0) { section.classList.add('hidden'); return; }

        const isTr = AppState.language === 'tr';
        const t = TRANSLATIONS[AppState.language];
        const catLabels = {
            entertainment: t.category_entertainment, software: t.category_software,
            music: t.category_music, cloud: t.category_cloud, fitness: t.category_fitness,
            news: t.category_news, gaming: t.category_gaming, other: t.category_other,
        };
        const catColors = {
            entertainment: '#e50914', software: '#6366f1', music: '#1db954',
            cloud: '#007aff', fitness: '#f97316', news: '#eab308',
            gaming: '#8b5cf6', other: '#6b7280',
        };
        const total = breakdown.reduce((s, c) => s + (c.monthly_total || 0), 0);
        if (total === 0) { section.classList.add('hidden'); return; }

        const bars = breakdown.slice(0, 5).map(cat => {
            const pct = (cat.monthly_total / total * 100).toFixed(1);
            const color = catColors[cat.category] || '#6b7280';
            const label = catLabels[cat.category] || cat.category;
            return `
                <div class="space-y-1.5">
                    <div class="flex justify-between items-center">
                        <div class="flex items-center gap-2">
                            <span class="w-2 h-2 rounded-full shrink-0" style="background:${color}"></span>
                            <span class="text-small text-on-surface-variant">${label}</span>
                        </div>
                        <span class="text-small font-semibold text-primary">₺${cat.monthly_total.toFixed(0)}</span>
                    </div>
                    <div class="h-1.5 bg-outline-variant/30 rounded-full overflow-hidden">
                        <div class="h-full rounded-full" style="width:${pct}%; background:${color}; transition:width 0.5s ease-out"></div>
                    </div>
                </div>`;
        }).join('');

        section.classList.remove('hidden');
        section.innerHTML = `
            <div class="flex justify-between items-center">
                <h3 class="text-headline text-primary">${isTr ? 'Harcama Dağılımı' : 'Spending Breakdown'}</h3>
            </div>
            <div class="bg-surface-variant p-4 rounded-card space-y-4">${bars}</div>`;
    },

    goToSubscriptionsWithPaymentFilter(paymentFilter) {
        AppState.filterPayment = paymentFilter;
        AppState.filterCategory = 'all';
        AppState.filterSort = 'renewal_date';
        AppState.searchQuery = '';
        const searchEl = document.getElementById('sub-search');
        if (searchEl) searchEl.value = '';
        this.goToPage('subscriptions');
    },

    createRecentPaidCard(sub, index = 0) {
        const t = TRANSLATIONS[AppState.language];
        const isTr = AppState.language === 'tr';
        const freqLabel = t[sub.frequency] || sub.frequency;
        const amount = sub.currency === 'USD' && isTr ? sub.amount * 32 : sub.amount;
        const symbol = sub.currency === 'USD' ? '$' : '₺';
        const paidLabel = sub.paid_at
            ? `${t.paid_on} ${this.isoToDisplay(sub.paid_at)}`
            : t.renews_on + ' ' + this.isoToDisplay(sub.renewal_date);
        const isDeleted = sub.is_deleted === 1;
        const deletedBadge = isDeleted
            ? `<span class="inline-block px-2 py-0.5 rounded-chip bg-error/10 text-error text-micro uppercase ml-1">${isTr ? 'Silindi' : 'Deleted'}</span>`
            : '';
        const clickHandler = isDeleted ? '' : `onclick="app.viewSubscription(${sub.id})"`;
        return `
            <div class="bg-surface-variant p-4 rounded-card flex items-center gap-4 touch-feedback animate-fade-in ${isDeleted ? 'opacity-70' : ''}"
                 style="animation-delay: ${index * 0.05}s" ${clickHandler}>
                <div class="w-12 h-12 rounded-xl flex items-center justify-center shrink-0" style="background: ${sub.color}20">
                    <span class="material-symbols-outlined" style="color: ${sub.color}; font-variation-settings: 'FILL' 1;">${sub.icon}</span>
                </div>
                <div class="flex-1 min-w-0">
                    <div class="flex items-center flex-wrap gap-1">
                        <h4 class="text-title text-primary truncate">${sub.name}</h4>
                        ${deletedBadge}
                    </div>
                    <p class="text-small text-on-surface-variant/60">${paidLabel}</p>
                </div>
                <div class="text-right shrink-0">
                    <p class="text-title text-primary">${symbol}${amount.toFixed(2)}</p>
                    <span class="inline-block px-2 py-0.5 rounded-chip bg-secondary/10 text-secondary text-micro uppercase">
                        ${freqLabel}
                    </span>
                </div>
            </div>
        `;
    },

    async openMonthlyDetail() {
        const modal = document.getElementById('monthly-detail-modal');
        const list = document.getElementById('monthly-detail-list');
        const totalEl = document.getElementById('monthly-detail-total');
        const titleEl = document.getElementById('monthly-detail-title');
        if (!modal || !list) return;

        const isTr = AppState.language === 'tr';
        if (titleEl) titleEl.textContent = isTr ? 'Bu Ay Ödendi' : 'Paid This Month';
        list.innerHTML = `<div class="flex justify-center py-8">
            <span class="material-symbols-outlined animate-spin text-secondary" style="font-size:32px">progress_activity</span>
        </div>`;
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';

        try {
            const result = await API.get('/subscriptions/monthly-detail');
            const payments = result.payments || [];
            const total = payments.reduce((s, p) => s + (p.paid_amount || 0), 0);
            if (totalEl) totalEl.textContent = `₺${total.toFixed(2)}`;

            if (payments.length === 0) {
                list.innerHTML = `
                    <div class="flex flex-col items-center justify-center py-12 gap-3 text-center">
                        <span class="material-symbols-outlined text-5xl text-on-surface-variant/30" style="font-variation-settings:'FILL' 0">receipt_long</span>
                        <p class="text-body text-on-surface-variant/60">${isTr ? 'Bu ay henüz ödeme yapılmadı.' : 'No payments this month yet.'}</p>
                        <p class="text-small text-on-surface-variant/40">${isTr ? 'İlk yenileme gerçekleştiğinde burada görünecektir.' : 'Your first renewal will appear here.'}</p>
                    </div>`;
            } else {
                list.innerHTML = payments.map((p, i) => this._createMonthlyDetailCard(p, i)).join('');
            }
        } catch (e) {
            list.innerHTML = `<p class="text-body text-error text-center py-8">${TRANSLATIONS[AppState.language].error_occurred}</p>`;
        }
    },

    closeMonthlyDetail(event) {
        if (event && event.target !== event.currentTarget) return;
        document.getElementById('monthly-detail-modal').classList.remove('active');
        document.body.style.overflow = '';
    },

    _createMonthlyDetailCard(item, index = 0) {
        const isTr = AppState.language === 'tr';
        const symbol = item.paid_currency === 'USD' ? '$' : '₺';
        const dateStr = this.isoToDisplay(item.paid_at);
        const isDeleted = item.is_deleted === 1;
        const deletedBadge = isDeleted
            ? `<span class="inline-block px-2 py-0.5 rounded-chip bg-error/10 text-error text-micro uppercase">${isTr ? 'Silindi' : 'Deleted'}</span>`
            : '';
        return `
            <div class="flex items-center gap-4 p-3.5 rounded-xl bg-surface-variant/60 animate-fade-in ${isDeleted ? 'opacity-60' : ''}"
                 style="animation-delay:${index * 0.04}s">
                <div class="w-11 h-11 rounded-xl flex items-center justify-center shrink-0" style="background:${item.color}20">
                    <span class="material-symbols-outlined" style="color:${item.color};font-size:20px;font-variation-settings:'FILL' 1">${item.icon}</span>
                </div>
                <div class="flex-1 min-w-0">
                    <div class="flex items-center gap-2 flex-wrap">
                        <p class="text-body font-semibold text-primary truncate">${item.name}</p>
                        ${deletedBadge}
                    </div>
                    <p class="text-small text-on-surface-variant/60">${isTr ? 'ödendi' : 'paid on'} ${dateStr}</p>
                </div>
                <p class="text-title font-bold text-primary shrink-0">${symbol}${(item.paid_amount || 0).toFixed(2)}</p>
            </div>`;
    },

    createSubscriptionCard(sub, index = 0) {
        const freqLabel = TRANSLATIONS[AppState.language][sub.frequency] || sub.frequency;
        const today = new Date().toISOString().slice(0, 10);
        const inTrial = sub.trial_end_date && sub.trial_end_date > today;
        const displayAmount = inTrial ? (sub.trial_amount ?? 0) : sub.amount;
        const amount = sub.currency === 'USD' && AppState.language === 'tr' ? displayAmount * 32 : displayAmount;
        const symbol = sub.currency === 'USD' ? '$' : '₺';

        const paidBadge = sub.paid_this_month
            ? `<span class="absolute -bottom-1 -right-1 w-5 h-5 bg-success rounded-full border-2 border-surface flex items-center justify-center">
                   <span class="material-symbols-outlined text-white" style="font-size:10px;font-variation-settings:'FILL' 1">check</span>
               </span>`
            : '';

        const trialBadge = inTrial
            ? `<span class="inline-block px-2 py-0.5 rounded-chip text-micro uppercase font-bold" style="background:rgba(234,179,8,0.12);color:#ca8a04">Deneme</span>`
            : '';

        const dateLabel = inTrial
            ? `Deneme bitiş: ${this.isoToDisplay(sub.trial_end_date)}`
            : `${TRANSLATIONS[AppState.language].renews_on} ${this.isoToDisplay(sub.renewal_date)}`;

        return `
            <div class="bg-surface-variant p-4 rounded-card flex items-center gap-4 touch-feedback animate-fade-in"
                 style="animation-delay: ${index * 0.05}s"
                 onclick="app.viewSubscription(${sub.id})">
                <div class="relative shrink-0">
                    <div class="w-12 h-12 rounded-xl flex items-center justify-center" style="background: ${sub.color}20">
                        <span class="material-symbols-outlined" style="color: ${sub.color}; font-variation-settings: 'FILL' 1;">${sub.icon}</span>
                    </div>
                    ${paidBadge}
                </div>
                <div class="flex-1 min-w-0">
                    <h4 class="text-title text-primary truncate">${sub.name}</h4>
                    <p class="text-small text-on-surface-variant/60">${dateLabel}</p>
                </div>
                <div class="text-right shrink-0">
                    <p class="text-title text-primary">${symbol}${amount.toFixed(2)}</p>
                    ${trialBadge || `<span class="inline-block px-2 py-0.5 rounded-chip bg-secondary/10 text-secondary text-micro uppercase">${freqLabel}</span>`}
                </div>
            </div>
        `;
    },

    // --- Subscriptions List ---
    async renderSubscriptionsList(skipFetch = false) {
        const list = document.getElementById('subscriptions-list');
        if (!list) return;

        if (!skipFetch && !Store.isFresh()) {
            try {
                await Store.refresh();
            } catch (e) {
                console.error('Failed to load subscriptions:', e);
            }
        }

        this._syncPaymentFilterChips();

        const filtered = Compute.filteredSubs(AppState.subscriptions, AppState);

        if (filtered.length === 0) {
            list.innerHTML = `
                <div class="text-center py-12">
                    <span class="material-symbols-outlined text-6xl text-outline-variant mb-4">inbox</span>
                    <p class="text-body text-on-surface-variant">${TRANSLATIONS[AppState.language].no_subs}</p>
                </div>
            `;
            this._renderVisibleTotal([]);
            return;
        }

        list.innerHTML = filtered.map((sub, i) => this.createSubscriptionCard(sub, i)).join('');
        this._renderVisibleTotal(filtered);
    },

    _renderVisibleTotal(subs) {
        const bar = document.getElementById('visible-total-bar');
        const totalLabel = document.getElementById('visible-total-label');
        const countLabel = document.getElementById('visible-count-label');
        if (!bar || !totalLabel || !countLabel) return;

        if (subs.length === 0) {
            bar.classList.add('hidden');
            return;
        }

        const { count, total } = Compute.visibleTotal(subs, AppState.language);
        const isTr = AppState.language === 'tr';
        countLabel.textContent = isTr ? `${count} abonelik` : `${count} subscriptions`;
        totalLabel.textContent = (isTr ? 'Listelenen Toplam: ' : 'Listed Total: ') + '₺' + total.toFixed(2);
        bar.classList.remove('hidden');
    },

    setPaymentFilter(filter) {
        AppState.filterPayment = filter === AppState.filterPayment ? null : filter;
        this._syncPaymentFilterChips();
        this.renderSubscriptionsList(true);
    },

    _syncPaymentFilterChips() {
        document.querySelectorAll('.payment-filter-btn').forEach(btn => {
            const isActive = btn.dataset.payment === (AppState.filterPayment || 'all');
            btn.classList.toggle('bg-secondary', isActive);
            btn.classList.toggle('text-on-secondary', isActive);
            btn.classList.toggle('bg-surface-variant', !isActive);
            btn.classList.toggle('text-primary', !isActive);
            btn.classList.toggle('border', !isActive);
            btn.classList.toggle('border-outline-variant', !isActive);
        });
    },

    // --- Subscription Details ---
    viewSubscription(id) {
        const sub = AppState.subscriptions.find(s => s.id === id);
        if (!sub) return;

        AppState.currentSubscription = sub;
        this.goToPage('details');
    },

    async renderDetails() {
        const sub = AppState.currentSubscription;
        if (!sub) return;

        const container = document.getElementById('details-content');
        if (!container) return;

        if (sub.cancel_reminder !== undefined) {
            AppState.cancelReminder[sub.id] = !!sub.cancel_reminder;
        }

        const symbol = sub.currency === 'USD' ? '$' : '₺';
        const amount = sub.currency === 'USD' && AppState.language === 'tr' ? sub.amount * 32 : sub.amount;
        const t = TRANSLATIONS[AppState.language];

        let payments = [];
        let priceChangeCount = 0;
        try {
            const result = await API.get(`/subscriptions/${sub.id}/payments`);
            payments = result.payments || [];
            priceChangeCount = result.price_change_count || 0;
        } catch (e) {}

        const totalSpent = payments.reduce((sum, p) => sum + p.amount, 0);

        const paymentRows = payments.length === 0
            ? `<p class="text-body text-on-surface-variant text-center py-4 opacity-60">${AppState.language === 'tr' ? 'Henüz ödeme kaydı yok' : 'No payment records yet'}</p>`
            : payments.map(p => `
                <div class="flex justify-between items-center py-2.5 border-b border-outline-variant/20 last:border-0">
                    <div class="flex items-center gap-2">
                        <span class="material-symbols-outlined text-success" style="font-size:16px; font-variation-settings:'FILL' 1;">check_circle</span>
                        <span class="text-body text-on-surface-variant">${this.isoToDisplay(p.paid_at)}</span>
                    </div>
                    <div class="flex items-center gap-1.5">
                        <span class="text-title text-primary">${p.currency === 'USD' ? '$' : '₺'}${p.amount.toFixed(2)}</span>
                        <button onclick="app.editPayment(${p.id}, ${p.amount}, '${p.paid_at}', '${p.currency}')" class="w-7 h-7 rounded-full flex items-center justify-center hover:bg-surface transition-colors touch-feedback opacity-50 hover:opacity-100" title="${AppState.language === 'tr' ? 'Düzenle' : 'Edit'}">
                            <span class="material-symbols-outlined text-on-surface-variant" style="font-size:14px">edit</span>
                        </button>
                    </div>
                </div>
            `).join('');

        const cancelActive = !!AppState.cancelReminder?.[sub.id];
        const cancelBtnClass = cancelActive
            ? 'border-2 border-success bg-success text-on-success'
            : 'border-2 border-secondary text-secondary hover:bg-secondary hover:text-on-secondary';
        const cancelBtnText = cancelActive
            ? (AppState.language === 'tr' ? 'İptal edilecektir' : 'Will be cancelled')
            : t.cancel_reminder;

        container.innerHTML = `
            <section class="flex flex-col items-center text-center">
                <div class="w-20 h-20 rounded-full flex items-center justify-center mb-4" style="background: ${sub.color}20">
                    <span class="material-symbols-outlined text-4xl" style="color: ${sub.color}; font-variation-settings: 'FILL' 1;">${sub.icon}</span>
                </div>
                <h2 class="text-display text-primary mb-1">${sub.name}</h2>
                <div class="flex items-baseline gap-2">
                    <span class="text-[28px] leading-none font-bold text-primary">${symbol}${amount.toFixed(2)}</span>
                    <span class="text-label text-on-surface-variant">/ ${t[sub.frequency] || sub.frequency}</span>
                </div>
                <p class="text-body text-on-surface-variant mt-2">
                    ${t.next_payment}: <span class="text-title text-primary">${this.isoToDisplay(sub.renewal_date)}</span>
                </p>
                ${sub.next_amount ? `
                <div class="mt-2 inline-flex items-center gap-1.5 bg-secondary/10 text-secondary px-3 py-1.5 rounded-chip text-small font-semibold">
                    <span class="material-symbols-outlined" style="font-size:13px">schedule</span>
                    ${AppState.language === 'tr' ? 'Planlanmış zam' : 'Scheduled price'}: ${sub.currency === 'USD' ? '$' : '₺'}${Number(sub.next_amount).toFixed(2)}
                    ${sub.next_amount_effective_date ? `<span class="opacity-70">— ${this.isoToDisplay(sub.next_amount_effective_date)}</span>` : ''}
                </div>` : ''}
                ${sub.notes ? `<p class="text-small text-on-surface-variant/60 mt-2 italic">${sub.notes}</p>` : ''}
            </section>

            <div class="grid grid-cols-2 gap-4">
                <div class="bg-surface-variant rounded-card p-4 shadow-card">
                    <div class="flex items-center gap-2 mb-2">
                        <span class="material-symbols-outlined text-secondary" style="font-size:18px">trending_up</span>
                        <span class="text-label text-on-surface-variant">${t.price_history}</span>
                    </div>
                    <div>
                        <span class="text-headline text-primary">${priceChangeCount}x</span>
                        <span class="text-small text-on-surface-variant block">${t.price_increased}</span>
                    </div>
                </div>
                <div class="bg-surface-variant rounded-card p-4 shadow-card">
                    <div class="flex items-center gap-2 mb-2">
                        <span class="material-symbols-outlined text-primary" style="font-size:18px">payments</span>
                        <span class="text-label text-on-surface-variant">${t.total_spent}</span>
                    </div>
                    <div>
                        <span class="text-headline text-primary">${symbol}${totalSpent.toFixed(0)}</span>
                        <span class="text-small text-on-surface-variant block">${t.since_start}</span>
                    </div>
                </div>
            </div>

            <section class="bg-surface-variant rounded-card p-5">
                <div class="flex justify-between items-center mb-3">
                    <h3 class="text-title text-primary">${AppState.language === 'tr' ? 'Ödeme Geçmişi' : 'Payment History'}</h3>
                    <span class="text-label text-secondary bg-secondary/10 px-2 py-1 rounded-chip">${payments.length} ${AppState.language === 'tr' ? 'ödeme' : 'payments'}</span>
                </div>
                <div>${paymentRows}</div>
            </section>

            <div class="space-y-3 pb-4">
                <button id="cancel-reminder-btn" onclick="app.setCancelReminder(${sub.id})" class="w-full py-4 rounded-button font-headline transition-all touch-feedback ${cancelBtnClass}">
                    ${cancelBtnText}
                </button>
                <button onclick="app.showDeleteModal(${sub.id})" class="w-full py-3 rounded-button border border-error text-error font-title hover:bg-error hover:text-on-error transition-all touch-feedback">
                    ${t.delete}
                </button>
            </div>
        `;
    },

    editCurrentSubscription() {
        if (!AppState.currentSubscription) return;
        const sub = AppState.currentSubscription;

        document.getElementById('sub-id').value = sub.id;
        document.getElementById('sub-name').value = sub.name;
        document.getElementById('sub-amount').value = sub.amount;
        document.getElementById('sub-category').value = sub.category;
        document.getElementById('sub-renewal-date').value = this.isoToDisplay(sub.renewal_date);
        document.getElementById('sub-payment').value = sub.payment_method;
        document.getElementById('sub-notes').value = sub.notes || '';

        document.querySelectorAll('.freq-btn').forEach(btn => {
            if (btn.dataset.freq === sub.frequency) {
                btn.classList.add('bg-secondary', 'text-on-secondary', 'border-secondary');
                btn.classList.remove('border-outline-variant', 'text-primary');
            } else {
                btn.classList.remove('bg-secondary', 'text-on-secondary', 'border-secondary');
                btn.classList.add('border-outline-variant', 'text-primary');
            }
        });
        document.getElementById('sub-frequency').value = sub.frequency;

        const scheduledSection = document.getElementById('scheduled-price-section');
        if (scheduledSection) scheduledSection.classList.remove('hidden');
        document.getElementById('sub-next-amount').value = sub.next_amount != null ? sub.next_amount : '';
        document.getElementById('sub-next-amount-date').value = sub.next_amount_effective_date ? this.isoToDisplay(sub.next_amount_effective_date) : '';

        // Trial fields
        const trialInput = document.getElementById('sub-trial');
        if (sub.trial_end_date) {
            if (trialInput) trialInput.value = '1';
            document.getElementById('trial-fields')?.classList.remove('hidden');
            const btn = document.getElementById('trial-toggle-btn');
            const label = document.getElementById('trial-toggle-label');
            const icon = document.getElementById('trial-toggle-icon');
            if (btn) { btn.classList.add('border-secondary/40', 'bg-secondary/5'); btn.classList.remove('border-outline-variant'); }
            if (label) label.textContent = 'Aktif';
            if (icon) icon.style.color = 'var(--md-sys-color-secondary)';
            document.getElementById('sub-trial-end-date').value = this.isoToDisplay(sub.trial_end_date);
            document.getElementById('sub-trial-amount').value = sub.trial_amount ?? 0;
        } else {
            if (trialInput) trialInput.value = '0';
        }

        document.getElementById('add-page-title').textContent = TRANSLATIONS[AppState.language].edit;
        this.goToPage('add');
    },

    // --- Trial Section ---
    toggleTrialSection() {
        const isActive = document.getElementById('sub-trial').value === '1';
        const newVal = isActive ? '0' : '1';
        document.getElementById('sub-trial').value = newVal;
        const fields = document.getElementById('trial-fields');
        const btn = document.getElementById('trial-toggle-btn');
        const label = document.getElementById('trial-toggle-label');
        const icon = document.getElementById('trial-toggle-icon');
        if (newVal === '1') {
            fields.classList.remove('hidden');
            btn.classList.add('border-secondary/40', 'bg-secondary/5');
            btn.classList.remove('border-outline-variant');
            if (label) label.textContent = 'Aktif';
            if (icon) { icon.style.color = 'var(--md-sys-color-secondary)'; }
        } else {
            fields.classList.add('hidden');
            btn.classList.remove('border-secondary/40', 'bg-secondary/5');
            btn.classList.add('border-outline-variant');
            if (label) { label.textContent = 'Ekle'; label.style.color = ''; }
            if (icon) { icon.style.color = ''; }
            document.getElementById('sub-trial-end-date').value = '';
            document.getElementById('sub-trial-amount').value = '0';
        }
    },

    // --- Add/Edit ---
    selectFrequency(btn) {
        document.querySelectorAll('.freq-btn').forEach(b => {
            b.classList.remove('bg-secondary', 'text-on-secondary', 'border-secondary');
            b.classList.add('border-outline-variant', 'text-primary');
        });
        btn.classList.add('bg-secondary', 'text-on-secondary', 'border-secondary');
        btn.classList.remove('border-outline-variant', 'text-primary');
        document.getElementById('sub-frequency').value = btn.dataset.freq;
    },

    async saveSubscription(event) {
        event.preventDefault();

        const id = document.getElementById('sub-id').value;
        const isTrial = document.getElementById('sub-trial')?.value === '1';

        if (isTrial) {
            const trialEndVal = document.getElementById('sub-trial-end-date').value.trim();
            if (!trialEndVal || trialEndVal.length < 10) {
                this.showToast(AppState.language === 'tr'
                    ? 'Lütfen deneme bitiş tarihini girin.'
                    : 'Please enter the trial end date.');
                return;
            }
            // Auto-fill renewal_date from trial end date if empty
            const renewalEl = document.getElementById('sub-renewal-date');
            if (!renewalEl.value.trim()) {
                renewalEl.value = trialEndVal;
            }
        }

        const sub = {
            name: document.getElementById('sub-name').value,
            amount: parseFloat(document.getElementById('sub-amount').value),
            currency: 'TRY',
            category: document.getElementById('sub-category').value,
            frequency: document.getElementById('sub-frequency').value,
            renewal_date: this.displayToIso(document.getElementById('sub-renewal-date').value),
            payment_method: document.getElementById('sub-payment').value,
            notes: document.getElementById('sub-notes').value,
            icon: this.getIconForCategory(document.getElementById('sub-category').value),
            color: this.getColorForCategory(document.getElementById('sub-category').value),
            trial_end_date: isTrial ? (this.displayToIso(document.getElementById('sub-trial-end-date').value) || null) : null,
            trial_amount: isTrial ? (parseFloat(document.getElementById('sub-trial-amount').value) || 0) : null,
        };

        if (id) {
            const nextAmountVal = document.getElementById('sub-next-amount')?.value.trim();
            const nextDateVal = document.getElementById('sub-next-amount-date')?.value.trim();
            if (nextDateVal) {
                const nextIso = this.displayToIso(nextDateVal);
                const todayIso = new Date().toISOString().slice(0, 10);
                if (nextIso && nextIso < todayIso) {
                    this.showToast(AppState.language === 'tr'
                        ? 'Planlanmış zam tarihi geçmiş olamaz.'
                        : 'Scheduled price date cannot be in the past.');
                    return;
                }
            }
            sub.next_amount = nextAmountVal ? parseFloat(nextAmountVal) : null;
            sub.next_amount_effective_date = nextDateVal ? this.displayToIso(nextDateVal) : null;
        }

        try {
            if (id) {
                await API.put(`/subscriptions/${id}`, sub);
                this.showToast(TRANSLATIONS[AppState.language].subscription_updated);
            } else {
                await API.post('/subscriptions', sub);
                this.showToast(TRANSLATIONS[AppState.language].subscription_added);
            }

            this.resetForm();
            await Store.refresh(); // sync all state before navigation
            this.goToPage('subscriptions');
        } catch (error) {
            this.showToast(error.message || TRANSLATIONS[AppState.language].error_occurred);
        }
    },

    resetForm() {
        document.getElementById('subscription-form').reset();
        document.getElementById('sub-id').value = '';
        document.getElementById('add-page-title').textContent = TRANSLATIONS[AppState.language].add_sub;
        document.querySelectorAll('.freq-btn').forEach(b => {
            b.classList.remove('bg-secondary', 'text-on-secondary', 'border-secondary');
            b.classList.add('border-outline-variant', 'text-primary');
        });
        const monthlyBtn = document.querySelector('[data-freq="monthly"]');
        if (monthlyBtn) monthlyBtn.classList.add('bg-secondary', 'text-on-secondary', 'border-secondary');
        document.getElementById('sub-frequency').value = 'monthly';
        const scheduledSection = document.getElementById('scheduled-price-section');
        if (scheduledSection) scheduledSection.classList.add('hidden');
        const nextAmountEl = document.getElementById('sub-next-amount');
        const nextDateEl = document.getElementById('sub-next-amount-date');
        if (nextAmountEl) nextAmountEl.value = '';
        if (nextDateEl) nextDateEl.value = '';
        // Reset trial fields
        const trialInput = document.getElementById('sub-trial');
        if (trialInput) trialInput.value = '0';
        document.getElementById('trial-fields')?.classList.add('hidden');
        const trialBtn = document.getElementById('trial-toggle-btn');
        if (trialBtn) { trialBtn.classList.remove('border-secondary/40', 'bg-secondary/5'); trialBtn.classList.add('border-outline-variant'); }
        const trialLabel = document.getElementById('trial-toggle-label');
        if (trialLabel) { trialLabel.textContent = 'Ekle'; trialLabel.style.color = ''; }
        const trialIcon = document.getElementById('trial-toggle-icon');
        if (trialIcon) trialIcon.style.color = '';
        const trialEndDate = document.getElementById('sub-trial-end-date');
        if (trialEndDate) trialEndDate.value = '';
        const trialAmountEl = document.getElementById('sub-trial-amount');
        if (trialAmountEl) trialAmountEl.value = '0';
    },

    getIconForCategory(cat) {
        const icons = { entertainment: 'movie', software: 'code', music: 'music_note', cloud: 'cloud', fitness: 'fitness_center', news: 'newspaper', gaming: 'sports_esports', other: 'subscriptions' };
        return icons[cat] || 'subscriptions';
    },

    getColorForCategory(cat) {
        const colors = { entertainment: '#e50914', software: '#6366f1', music: '#1db954', cloud: '#007aff', fitness: '#f97316', news: '#eab308', gaming: '#8b5cf6', other: '#6b7280' };
        return colors[cat] || '#6b7280';
    },

    // --- Delete ---
    showDeleteModal(id) {
        AppState.deleteTarget = id;
        document.getElementById('delete-modal').classList.add('active');
        document.body.style.overflow = 'hidden';
    },

    closeDeleteModal(event) {
        if (event && event.target !== event.currentTarget) return;
        document.getElementById('delete-modal').classList.remove('active');
        document.body.style.overflow = '';
        AppState.deleteTarget = null;
    },

    async confirmDelete() {
        if (!AppState.deleteTarget) return;

        try {
            await API.del(`/subscriptions/${AppState.deleteTarget}`);
            this.showToast(TRANSLATIONS[AppState.language].subscription_deleted);
        } catch (error) {
            this.showToast(error.message || 'Delete failed');
        }

        this.closeDeleteModal();
        await Store.refresh(); // sync all state (dashboard stats + list) before navigation
        this.goToPage('subscriptions');
    },

    // --- Payment Edit ---
    editPayment(id, amount, paidAt, currency) {
        AppState.editingPaymentId = id;
        document.getElementById('edit-payment-id').value = id;
        document.getElementById('edit-payment-amount').value = amount;
        document.getElementById('edit-payment-date').value = this.isoToDisplay(paidAt);
        document.getElementById('payment-edit-modal').classList.add('active');
        document.body.style.overflow = 'hidden';
    },

    closePaymentModal(event) {
        if (event && event.target !== event.currentTarget) return;
        document.getElementById('payment-edit-modal').classList.remove('active');
        document.body.style.overflow = '';
        AppState.editingPaymentId = null;
    },

    async savePaymentEdit() {
        const id = document.getElementById('edit-payment-id').value;
        const amountStr = document.getElementById('edit-payment-amount').value.trim();
        const paidAtDisplay = document.getElementById('edit-payment-date').value.trim();
        const paidAt = this.displayToIso(paidAtDisplay);
        const amount = parseFloat(amountStr);

        if (!id || isNaN(amount) || amount <= 0 || !paidAtDisplay) {
            this.showToast(TRANSLATIONS[AppState.language].enter_valid);
            return;
        }

        try {
            await API.put(`/payments/${id}`, { amount, paid_at: paidAt });
            this.showToast(TRANSLATIONS[AppState.language].payment_updated);
            this.closePaymentModal();
            await Store.refresh();
            const freshSub = AppState.subscriptions.find(s => s.id === AppState.currentSubscription?.id);
            if (freshSub) AppState.currentSubscription = freshSub;
            await this.renderDetails();
        } catch (error) {
            this.showToast(error.message || TRANSLATIONS[AppState.language].error_occurred);
        }
    },

    clearScheduledPrice() {
        const nextAmountEl = document.getElementById('sub-next-amount');
        const nextDateEl = document.getElementById('sub-next-amount-date');
        if (nextAmountEl) nextAmountEl.value = '';
        if (nextDateEl) nextDateEl.value = '';
    },

    // --- Notifications ---
    async renderNotifications() {
        const list = document.getElementById('notifications-list');
        const history = document.getElementById('notifications-history');
        if (!list || !history) return;

        let monthlyTotal = 0;
        try {
            const [notifResult] = await Promise.all([
                API.get('/notifications'),
                Store.isFresh() ? Promise.resolve() : Store.refresh()
            ]);
            AppState.notifications = notifResult.notifications || [];
            monthlyTotal = AppState.stats.monthly_total || 0;
        } catch (error) {
            console.error('Failed to load notifications:', error);
        }

        const unread = AppState.notifications.filter(n => !n.is_read);
        const read = AppState.notifications.filter(n => n.is_read);

        const pendingEl = document.getElementById('alerts-pending');
        if (pendingEl) pendingEl.textContent = unread.length;

        const badge = document.getElementById('nav-badge');
        if (badge) {
            if (unread.length > 0) {
                badge.textContent = unread.length;
                badge.classList.remove('hidden');
            } else {
                badge.classList.add('hidden');
            }
        }

        const monthTotalEl = document.getElementById('alerts-month-total');
        if (monthTotalEl) {
            monthTotalEl.textContent = AppState.language === 'tr' ? `₺${monthlyTotal.toFixed(2)}` : `$${monthlyTotal.toFixed(2)}`;
        }

        if (unread.length === 0) {
            list.innerHTML = `
                <div class="text-center py-8">
                    <span class="material-symbols-outlined text-4xl text-outline-variant mb-2">notifications_off</span>
                    <p class="text-body text-on-surface-variant">${TRANSLATIONS[AppState.language].no_results}</p>
                </div>
            `;
        } else {
            list.innerHTML = unread.map((n, i) => this.createNotificationCard(n, i)).join('');
        }

        if (read.length === 0) {
            history.innerHTML = '';
        } else {
            history.innerHTML = read.map((n, i) => this.createNotificationCard(n, i, true)).join('');
        }

        setTimeout(() => this._initSwipeCards(), 50);
    },

    createNotificationCard(notif, index = 0, isHistory = false) {
        const icons = { renewal: 'notifications', price_change: 'trending_up', trial_ending: 'schedule', payment_success: 'check_circle', payment_failed: 'error', subscription_added: 'add_circle', payment_processed: 'check_circle', cancel_reminder: 'cancel', subscription_deleted: 'delete' };
        const colors = { renewal: 'secondary', price_change: 'secondary', trial_ending: 'error', payment_success: 'success', payment_failed: 'error', subscription_added: 'primary', payment_processed: 'success', cancel_reminder: 'error', subscription_deleted: 'error' };

        const icon = icons[notif.type] || 'notifications';
        const color = colors[notif.type] || 'primary';
        const dateStr = this.formatDate(notif.created_at);

        if (isHistory) {
            return `
                <div class="flex items-start gap-3 p-3.5 bg-surface-variant/40 rounded-xl border border-outline-variant/20 opacity-65" data-id="${notif.id}">
                    <div class="w-9 h-9 rounded-lg bg-surface/60 flex items-center justify-center shrink-0">
                        <span class="material-symbols-outlined text-${color}" style="font-variation-settings:'FILL' 1; font-size:18px; opacity:0.6">${icon}</span>
                    </div>
                    <div class="flex-1 min-w-0">
                        <div class="flex justify-between items-start gap-2">
                            <p class="text-sm font-medium text-on-surface-variant leading-snug">${notif.title}</p>
                            <button onclick="event.stopPropagation(); app.deleteNotification(${notif.id})"
                                    class="w-7 h-7 flex items-center justify-center rounded-full hover:bg-error/15 transition-colors shrink-0 touch-feedback"
                                    title="${AppState.language === 'tr' ? 'Sil' : 'Delete'}">
                                <span class="material-symbols-outlined text-on-surface-variant/40 hover:text-error" style="font-size:16px; font-variation-settings:'FILL' 1">delete</span>
                            </button>
                        </div>
                        <p class="text-xs text-on-surface-variant/60 mt-0.5 leading-snug">${notif.message}</p>
                        <p class="text-xs text-on-surface-variant/40 mt-1">${dateStr}</p>
                    </div>
                </div>
            `;
        }

        return `
            <div class="swipe-card" data-id="${notif.id}">
                <div class="swipe-content rounded-xl p-3.5 flex items-start gap-3 border border-outline-variant/30" style="background-color: var(--error-container);">
                    <div class="w-10 h-10 rounded-xl bg-surface flex items-center justify-center shrink-0">
                        <span class="material-symbols-outlined text-${color}" style="font-variation-settings:'FILL' 1; font-size:20px">${icon}</span>
                    </div>
                    <div class="flex-1 min-w-0">
                        <div class="flex justify-between items-start gap-2 mb-0.5">
                            <p class="text-sm font-semibold text-primary leading-snug flex-1">${notif.title}</p>
                            <button onclick="event.stopPropagation(); app.markNotificationRead(${notif.id})"
                                    class="w-7 h-7 flex items-center justify-center rounded-full hover:bg-success/15 transition-colors touch-feedback shrink-0"
                                    title="${AppState.language === 'tr' ? 'Okundu İşaretle' : 'Mark as Read'}">
                                <span class="material-symbols-outlined text-on-surface-variant/50 hover:text-success" style="font-size:16px; font-variation-settings:'FILL' 1">done</span>
                            </button>
                        </div>
                        <p class="text-sm text-on-surface leading-snug">${notif.message}</p>
                        <p class="text-xs text-on-surface-variant/50 mt-1">${dateStr}</p>
                    </div>
                </div>
            </div>
        `;
    },

    _animateCardOut(card) {
        card.style.transition = 'opacity 0.2s ease';
        card.style.opacity = '0';
        const h = card.offsetHeight;
        card.style.overflow = 'hidden';
        setTimeout(() => {
            card.style.transition = 'max-height 0.25s ease, margin 0.25s ease, padding 0.25s ease';
            card.style.maxHeight = h + 'px';
            requestAnimationFrame(() => {
                card.style.maxHeight = '0';
                card.style.marginBottom = '0';
            });
        }, 150);
        setTimeout(() => card.remove(), 400);
    },

    async markNotificationRead(id) {
        const card = document.querySelector(`.swipe-card[data-id="${id}"]`);
        if (card) this._animateCardOut(card);
        try {
            await API.post(`/notifications/${id}/read`);
            const result = await API.get('/notifications/unread-count');
            const count = result.count || 0;
            const badge = document.getElementById('nav-badge');
            if (badge) {
                badge.textContent = count;
                badge.classList.toggle('hidden', count === 0);
            }
            const pendingEl = document.getElementById('alerts-pending');
            if (pendingEl) {
                const cur = parseInt(pendingEl.textContent) || 0;
                if (cur > 0) pendingEl.textContent = cur - 1;
            }
            // Re-render history section to show newly read notification
            setTimeout(async () => {
                try {
                    const res = await API.get('/notifications');
                    AppState.notifications = res.notifications || [];
                    const read = AppState.notifications.filter(n => n.is_read);
                    const historyEl = document.getElementById('notifications-history');
                    if (historyEl) {
                        historyEl.innerHTML = read.map((n, i) => this.createNotificationCard(n, i, true)).join('');
                    }
                } catch (_) {}
            }, 450);
        } catch (e) {
            this.showToast(AppState.language === 'tr' ? 'İşaretlenemedi' : 'Could not mark as read');
        }
    },

    async deleteNotification(id) {
        const card = document.querySelector(`[data-id="${id}"]`);
        if (card) this._animateCardOut(card);
        try {
            await API.del(`/notifications/${id}`);
            const result = await API.get('/notifications/unread-count');
            const count = result.count || 0;
            const badge = document.getElementById('nav-badge');
            if (badge) {
                badge.textContent = count;
                badge.classList.toggle('hidden', count === 0);
            }
            const pendingEl = document.getElementById('alerts-pending');
            if (pendingEl) {
                const cur = parseInt(pendingEl.textContent) || 0;
                if (cur > 0) pendingEl.textContent = cur - 1;
            }
        } catch (e) {
            this.showToast(AppState.language === 'tr' ? 'Bildirim silinemedi' : 'Could not delete');
        }
    },

    _initSwipeCards() {
        document.querySelectorAll('.swipe-card').forEach(card => {
            const content = card.querySelector('.swipe-content');
            if (!content || card._swipeInit) return;
            card._swipeInit = true;

            let startX = 0;
            let dx = 0;
            let dragging = false;

            content.addEventListener('touchstart', e => {
                startX = e.touches[0].clientX;
                dragging = true;
                content.style.transition = 'none';
            }, { passive: true });

            content.addEventListener('touchmove', e => {
                if (!dragging) return;
                dx = e.touches[0].clientX - startX;
                if (dx < 0) content.style.transform = `translateX(${Math.max(dx, -card.offsetWidth)}px)`;
            }, { passive: true });

            content.addEventListener('touchend', () => {
                if (!dragging) return;
                dragging = false;
                content.style.transition = 'transform 0.25s ease';
                if (dx < -(card.offsetWidth * 0.35)) {
                    content.style.transform = 'translateX(-100%)';
                    setTimeout(() => this.deleteNotification(parseInt(card.dataset.id)), 100);
                } else {
                    content.style.transform = 'translateX(0)';
                }
                dx = 0;
            });
        });
    },

    async markAllRead() {
        try {
            await API.post('/notifications/read-all');
            this.renderNotifications();
            this.showToast(TRANSLATIONS[AppState.language].mark_read_success);
        } catch (error) {
            this.showToast(TRANSLATIONS[AppState.language].mark_read_failed);
        }
    },

    openMarkAllReadModal() {
        const modal = document.getElementById('mark-read-modal');
        if (!modal) return;
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';
    },

    closeMarkAllReadModal(event) {
        if (event && event.target !== event.currentTarget) return;
        const modal = document.getElementById('mark-read-modal');
        if (modal) modal.classList.remove('active');
        document.body.style.overflow = '';
    },

    async confirmMarkAllRead() {
        this.closeMarkAllReadModal();
        await this.markAllRead();
    },

    openClearHistoryModal() {
        const modal = document.getElementById('clear-history-modal');
        if (!modal) return;
        modal.classList.add('active');
        document.body.style.overflow = 'hidden';
    },

    closeClearHistoryModal(event) {
        if (event && event.target !== event.currentTarget) return;
        const modal = document.getElementById('clear-history-modal');
        if (modal) modal.classList.remove('active');
        document.body.style.overflow = '';
    },

    async confirmClearHistory() {
        this.closeClearHistoryModal();
        try {
            await API.post('/notifications/clear-read');
            await this.renderNotifications();
            this.showToast(AppState.language === 'tr'
                ? 'Geçmiş bildirimler silindi'
                : 'History cleared');
        } catch (e) {
            this.showToast(AppState.language === 'tr'
                ? 'Geçmiş silinemedi'
                : 'Could not clear history');
        }
    },

    // --- Scan ---
    handleDragOver(event) {
        event.preventDefault();
        event.currentTarget.classList.add('border-secondary', 'bg-secondary/5');
    },

    handleDragLeave(event) {
        event.currentTarget.classList.remove('border-secondary', 'bg-secondary/5');
    },

    handleDrop(event) {
        event.preventDefault();
        event.currentTarget.classList.remove('border-secondary', 'bg-secondary/5');
        this.simulateScan();
    },

    handleFileSelect(event) {
        if (event.target.files.length > 0) this.simulateScan();
    },

    connectEmail() {
        this.simulateScan();
    },

    simulateScan() {
        const progress = document.getElementById('scan-progress');
        if (progress) progress.classList.remove('hidden');

        setTimeout(() => {
            if (progress) progress.classList.add('hidden');
            this.showToast('5 subscriptions found!');
            this.goToPage('subscriptions');
        }, 3000);
    },

    // --- Settings ---
    async loadSettings() {
        if (!AppState.user) return;

        try {
            const result = await API.get('/user/settings');
            AppState.settings = result.settings || {};

            const s = AppState.settings;
            const renewalCb = document.getElementById('notif-renewal');
            if (renewalCb) renewalCb.checked = !!s.renewal_reminders;
            const priceCb = document.getElementById('notif-price');
            if (priceCb) priceCb.checked = !!s.price_alerts;
            const budgetCb = document.getElementById('notif-budget');
            if (budgetCb) budgetCb.checked = !!s.budget_alerts;
        } catch (error) {
            console.error('Failed to load settings:', error);
        }
    },

    toggleSetting(key, value) {
        AppState.settings[key] = value;
        API.put('/user/settings', { [key]: value }).catch(() => {});
    },

    async exportData() {
        try {
            const data = await API.get('/data/export');
            const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `subscription-detector-backup-${new Date().toISOString().split('T')[0]}.json`;
            a.click();
            URL.revokeObjectURL(url);
            this.showToast(TRANSLATIONS[AppState.language].data_export + ' successful');
        } catch (error) {
            this.showToast('Export failed');
        }
    },

    importData() {
        const input = document.createElement('input');
        input.type = 'file';
        input.accept = '.json,application/json';
        input.onchange = async (e) => {
            const file = e.target.files[0];
            if (!file) return;
            if (!file.name.endsWith('.json') && file.type !== 'application/json') {
                this.showToast(AppState.language === 'tr' ? 'Yalnızca JSON dosyası kabul edilir' : 'Only JSON files are accepted');
                return;
            }
            const reader = new FileReader();
            reader.onload = async (event) => {
                try {
                    const data = JSON.parse(event.target.result);
                    await API.post('/data/import', data);
                    this.showToast(AppState.language === 'tr' ? 'Veri başarıyla içe aktarıldı' : 'Data imported successfully');
                    Store._lastRefreshAt = 0;
                    this.renderDashboard();
                } catch (err) {
                    this.showToast(AppState.language === 'tr' ? 'Geçersiz JSON formatı' : 'Invalid JSON format');
                }
            };
            reader.readAsText(file);
        };
        input.click();
    },

    backupData() {
        this.exportData();
    },

    showPrivacyPolicy() {
        this.showToast(TRANSLATIONS[AppState.language].privacy_policy + ' - Coming Soon');
    },

    showTerms() {
        this.showToast(TRANSLATIONS[AppState.language].terms + ' - Coming Soon');
    },

    updateFilterAmountLabel(input) {
        const val = input.value;
        document.getElementById('filter-amount-val').textContent =
            val == 2000 ? TRANSLATIONS[AppState.language].all_amounts : '₺' + val;
    },

    // --- Utilities ---
    // DateUtils delegations (backwards-compat for all callers in this file)
    isoToDisplay(s) { return DateUtils.toDisplay(s); },
    displayToIso(s) { return DateUtils.toIso(s); },
    autoFormatDate(input) { DateUtils.autoFormat(input); },
    formatDate(dateStr) { return DateUtils.formatRelative(dateStr, AppState.language); },

    showToast(message, duration = 3000) {
        const container = document.getElementById('toast-container');
        if (!container) return;

        const toast = document.createElement('div');
        toast.className = 'toast';
        toast.textContent = message;
        container.appendChild(toast);

        setTimeout(() => {
            toast.style.opacity = '0';
            toast.style.transform = 'translateY(-20px)';
            setTimeout(() => toast.remove(), 300);
        }, duration);
    },


    async setCancelReminder(id) {
        const newActive = !AppState.cancelReminder[id];
        const btn = document.getElementById('cancel-reminder-btn');
        if (btn) btn.disabled = true;
        try {
            await API.post(`/subscriptions/${id}/cancel-reminder`, { active: newActive });
            AppState.cancelReminder[id] = newActive;
            if (btn) {
                btn.disabled = false;
                btn.classList.toggle('border-success', newActive);
                btn.classList.toggle('bg-success', newActive);
                btn.classList.toggle('text-on-success', newActive);
                btn.classList.toggle('border-secondary', !newActive);
                btn.classList.toggle('text-secondary', !newActive);
                btn.classList.toggle('hover:bg-secondary', !newActive);
                btn.classList.toggle('hover:text-on-secondary', !newActive);
                btn.textContent = newActive
                    ? (AppState.language === 'tr' ? 'İptal edilecektir' : 'Will be cancelled')
                    : TRANSLATIONS[AppState.language].cancel_reminder;
            }
            this.showToast(newActive
                ? TRANSLATIONS[AppState.language].reminder_set
                : TRANSLATIONS[AppState.language].reminder_cancelled);
            if (newActive) Store.refreshNotificationBadge();
        } catch (error) {
            if (btn) btn.disabled = false;
            this.showToast(TRANSLATIONS[AppState.language].error_occurred);
        }
    },

    toggleFilterSheet() {
        document.getElementById('filter-modal').classList.add('active');
        document.body.style.overflow = 'hidden';
    },

    closeFilterModal(event) {
        if (event && event.target !== event.currentTarget) return;
        document.getElementById('filter-modal').classList.remove('active');
        document.body.style.overflow = '';
    },

    resetFilters() {
        AppState.filterStatuses = ['active'];
        AppState.filterFreqs = ['monthly', 'annual'];
        AppState.filterSort = 'renewal_date';
        AppState.filterMaxAmount = Infinity;
        AppState.filterPayment = null;
        document.querySelectorAll('.filter-status').forEach(cb => { cb.checked = cb.value === 'active'; });
        document.querySelectorAll('.filter-freq').forEach(cb => { cb.checked = cb.value === 'monthly' || cb.value === 'annual'; });
        document.getElementById('filter-sort').value = 'renewal_date';
        document.getElementById('filter-max-amount').value = 2000;
        document.getElementById('filter-amount-val').textContent = TRANSLATIONS[AppState.language].all_amounts;
        this._syncPaymentFilterChips();
    },

    applyFilters() {
        AppState.filterPayment = null;
        AppState.filterStatuses = [...document.querySelectorAll('.filter-status:checked')].map(cb => cb.value);
        AppState.filterFreqs = [...document.querySelectorAll('.filter-freq:checked')].map(cb => cb.value);
        AppState.filterSort = document.getElementById('filter-sort').value;
        const maxVal = parseInt(document.getElementById('filter-max-amount').value);
        AppState.filterMaxAmount = maxVal >= 2000 ? Infinity : maxVal;
        document.getElementById('filter-modal').classList.remove('active');
        document.body.style.overflow = '';
        this._syncPaymentFilterChips();
        this.renderSubscriptionsList(true); // filters operate on already-loaded state
    },

    // --- Profile Edit ---
    openProfileEdit() {
        if (!AppState.user) return;
        document.getElementById('profile-name').value = AppState.user.name || '';
        document.getElementById('profile-surname').value = AppState.user.surname || '';
        document.getElementById('profile-gender').value = AppState.user.gender || '';
        document.getElementById('profile-age').value = AppState.user.age || '';
        document.getElementById('profile-email').value = AppState.user.email || '';
        document.getElementById('profile-modal').classList.add('active');
        document.body.style.overflow = 'hidden';
    },

    closeProfileEdit(event) {
        if (event && event.target !== event.currentTarget) return;
        document.getElementById('profile-modal').classList.remove('active');
        document.body.style.overflow = '';
    },

    async saveProfileEdit() {
        const name = document.getElementById('profile-name').value.trim();
        if (!name) { this.showToast(TRANSLATIONS[AppState.language].name_required); return; }

        const ageRaw = document.getElementById('profile-age').value.trim();
        if (ageRaw !== '') {
            const isTr = AppState.language === 'tr';
            if (!/^\d+$/.test(ageRaw)) {
                this.showToast(isTr ? 'Yaş tam sayı olmalıdır' : 'Age must be a whole number');
                return;
            }
            const ageNum = parseInt(ageRaw, 10);
            if (ageNum < 0 || ageNum > 150) {
                this.showToast(isTr ? 'Yaş 0 ile 150 arasında olmalıdır' : 'Age must be between 0 and 150');
                return;
            }
        }

        const updates = {
            name,
            surname: document.getElementById('profile-surname').value.trim(),
            gender: document.getElementById('profile-gender').value,
            age: ageRaw !== '' ? parseInt(ageRaw, 10) : null,
        };
        try {
            const result = await API.put('/user', updates);
            AppState.user = { ...AppState.user, ...result.user };
            this.updateUserUI();
            this.closeProfileEdit();
            this.showToast(TRANSLATIONS[AppState.language].profile_updated);
        } catch (e) {
            this.showToast(TRANSLATIONS[AppState.language].profile_update_failed);
        }
    },

    // --- Quick Theme & Language (login/register) ---
    toggleThemeQuick() {
        const newTheme = AppState.theme === 'dark' ? 'light' : 'dark';
        this.changeTheme(newTheme);
        this._updateQuickIcons();
    },

    toggleLangQuick() {
        const newLang = AppState.language === 'tr' ? 'en' : 'tr';
        this.changeLanguage(newLang);
        this._updateQuickIcons();
    },

    _updateQuickIcons() {
        const themeIcon = AppState.theme === 'dark' ? 'dark_mode' : 'light_mode';
        const langLabel = AppState.language.toUpperCase();
        ['login-theme-icon', 'reg-theme-icon'].forEach(id => {
            const el = document.getElementById(id);
            if (el) el.textContent = themeIcon;
        });
        ['login-lang-label', 'reg-lang-label'].forEach(id => {
            const el = document.getElementById(id);
            if (el) el.textContent = langLabel;
        });
    },

    // --- App Tour ---
    startTour() {
        const steps = [
            { title: AppState.language === 'tr' ? 'Ana Sayfa' : 'Dashboard', desc: AppState.language === 'tr' ? 'Aylık harcamanızı ve tüm aboneliklerinizi buradan takip edin.' : 'Track your monthly spending and all subscriptions here.', target: 'dashboard-total' },
            { title: AppState.language === 'tr' ? 'Aktif Abonelikler' : 'Active Subscriptions', desc: AppState.language === 'tr' ? 'Aktif abonelik sayınız ve yaklaşan ödemeleriniz.' : 'Your active subscriptions and upcoming payments.', target: 'dashboard-active-count' },
            { title: AppState.language === 'tr' ? 'Son Abonelikler' : 'Recent Subscriptions', desc: AppState.language === 'tr' ? 'En son eklenen abonelikleriniz burada listelenir.' : 'Your most recently added subscriptions appear here.', target: 'dashboard-recent-list' },
            { title: AppState.language === 'tr' ? 'Abonelikler' : 'Subscriptions', desc: AppState.language === 'tr' ? 'Tüm aboneliklerinizi görüntülemek için bu sekmeye tıklayın.' : 'Tap here to view all your subscriptions.', target: null },
            { title: AppState.language === 'tr' ? 'Bildirimler' : 'Notifications', desc: AppState.language === 'tr' ? 'Yenileme hatırlatıcıları ve fiyat değişikliklerini buradan takip edin.' : 'Track renewal reminders and price changes here.', target: null },
        ];
        AppState.tourSteps = steps;
        AppState.tourStep = 0;
        document.getElementById('tour-overlay').classList.remove('hidden');
        document.getElementById('tour-overlay').style.pointerEvents = 'auto';
        this._showTourStep(0);
    },

    _showTourStep(idx) {
        const steps = AppState.tourSteps || [];
        if (idx >= steps.length) { this.endTour(); return; }
        const step = steps[idx];
        document.getElementById('tour-step-label').textContent = `${idx + 1} / ${steps.length}`;
        document.getElementById('tour-title').textContent = step.title;
        document.getElementById('tour-desc').textContent = step.desc;
        document.getElementById('tour-btn').textContent = idx < steps.length - 1
            ? (AppState.language === 'tr' ? 'Sonraki' : 'Next')
            : (AppState.language === 'tr' ? 'Tamam' : 'Done');

        const tooltip = document.getElementById('tour-tooltip');
        if (step.target) {
            const el = document.getElementById(step.target);
            if (el) {
                const rect = el.getBoundingClientRect();
                tooltip.style.top = (rect.bottom + 12) + 'px';
                tooltip.style.left = Math.min(rect.left, window.innerWidth - 280) + 'px';
                tooltip.style.bottom = 'auto';
                return;
            }
        }
        tooltip.style.top = 'auto';
        tooltip.style.bottom = '120px';
        tooltip.style.left = '24px';
        tooltip.style.right = '24px';
        tooltip.style.maxWidth = 'none';
    },

    nextTour() {
        AppState.tourStep++;
        if (AppState.tourStep >= (AppState.tourSteps || []).length) {
            this.endTour();
        } else {
            this._showTourStep(AppState.tourStep);
        }
    },

    endTour() {
        document.getElementById('tour-overlay').classList.add('hidden');
        document.getElementById('tour-overlay').style.pointerEvents = 'none';
        localStorage.setItem('tour_done', '1');
    },

    // --- Gmail Integration ---

    async gmailInit() {
        if (!AppState.user) return;
        try {
            const status = await API.get('/gmail/status');
            this._applyGmailStatus(status);
            if (status.connected && status.can_scan_now) {
                await this.gmailScan(true);
            } else if (status.connected) {
                const { pending } = await API.get('/gmail/pending');
                if (pending && pending.length > 0) {
                    AppState.gmailPending = pending;
                    this._showNextGmailDetection();
                }
            }
        } catch (e) {}
    },

    _applyGmailStatus(status) {
        const notConn = document.getElementById('gmail-not-connected');
        const conn    = document.getElementById('gmail-connected');
        if (!notConn || !conn) return;

        if (status.connected) {
            notConn.classList.add('hidden');
            conn.classList.remove('hidden');

            const emailLabel = document.getElementById('gmail-email-label');
            if (emailLabel) emailLabel.textContent = status.gmail_email || TRANSLATIONS[AppState.language].gmail_connected_label;

            const lastScanLabel = document.getElementById('gmail-last-scan-label');
            if (lastScanLabel) {
                if (status.last_scan_at) {
                    const d = new Date(status.last_scan_at);
                    const day = String(d.getDate()).padStart(2, '0');
                    const mon = String(d.getMonth() + 1).padStart(2, '0');
                    const locale = AppState.language === 'tr' ? 'tr-TR' : 'en-US';
                    lastScanLabel.textContent = `${TRANSLATIONS[AppState.language].last_scan}: ${day}/${mon}/${d.getFullYear()} ${d.toLocaleTimeString(locale, { hour: '2-digit', minute: '2-digit' })}`;
                } else {
                    lastScanLabel.textContent = TRANSLATIONS[AppState.language].not_scanned_yet;
                }
            }

            const scanBtn = document.getElementById('gmail-scan-btn');
            if (scanBtn) {
                scanBtn.disabled = !status.can_scan_now;
                scanBtn.classList.toggle('opacity-40', !status.can_scan_now);
                scanBtn.classList.toggle('pointer-events-none', !status.can_scan_now);
            }
        } else {
            notConn.classList.remove('hidden');
            conn.classList.add('hidden');
        }
    },

    async gmailConnect() {
        try {
            const { auth_url, error } = await API.get('/gmail/auth');
            if (error) { this.showToast(error); return; }
            window.location.href = auth_url;
        } catch (e) {
            this.showToast(e.message || TRANSLATIONS[AppState.language].scan_failed);
        }
    },

    async gmailScan(silent = false) {
        const bar = document.getElementById('gmail-scanning-bar');
        const scanBtn = document.getElementById('gmail-scan-btn');
        if (bar) bar.classList.remove('hidden');
        if (scanBtn) { scanBtn.disabled = true; scanBtn.classList.add('opacity-40', 'pointer-events-none'); }

        try {
            const result = await API.post('/gmail/scan', {});
            if (bar) bar.classList.add('hidden');

            if (result.already_scanned) {
                if (!silent) this.showToast(TRANSLATIONS[AppState.language].already_scanned);
                const { pending } = await API.get('/gmail/pending');
                if (pending && pending.length > 0) {
                    AppState.gmailPending = pending;
                    this._showNextGmailDetection();
                }
                return;
            }

            const lastScanLabel = document.getElementById('gmail-last-scan-label');
            if (lastScanLabel) {
                const now = new Date();
                const nd = String(now.getDate()).padStart(2, '0');
                const nm = String(now.getMonth() + 1).padStart(2, '0');
                const locale = AppState.language === 'tr' ? 'tr-TR' : 'en-US';
                lastScanLabel.textContent = `${TRANSLATIONS[AppState.language].last_scan}: ${nd}/${nm}/${now.getFullYear()} ${now.toLocaleTimeString(locale, { hour: '2-digit', minute: '2-digit' })}`;
            }

            if (result.new_detections > 0) {
                const { pending } = await API.get('/gmail/pending');
                AppState.gmailPending = pending || [];
                this._updateGmailBadge(AppState.gmailPending.length);
                this._showNextGmailDetection();
            } else if (!silent) {
                this.showToast(TRANSLATIONS[AppState.language].no_new_subs);
            }
        } catch (e) {
            if (bar) bar.classList.add('hidden');
            if (!silent) this.showToast(e.message || TRANSLATIONS[AppState.language].scan_failed);
        } finally {
            if (scanBtn) {
                scanBtn.disabled = false;
                scanBtn.classList.remove('opacity-40', 'pointer-events-none');
            }
        }
    },

    _updateGmailBadge(count) {
        const badge = document.getElementById('gmail-pending-badge');
        if (!badge) return;
        if (count > 0) {
            badge.textContent = count;
            badge.classList.remove('hidden');
        } else {
            badge.classList.add('hidden');
        }
    },

    _showNextGmailDetection() {
        const pending = AppState.gmailPending || [];
        if (pending.length === 0) {
            this._updateGmailBadge(0);
            return;
        }
        const item = pending[0];
        AppState.gmailCurrentDetection = item;

        const nameEl  = document.getElementById('gmail-detect-name');
        const name2El = document.getElementById('gmail-detect-name2');
        const subjEl  = document.getElementById('gmail-detect-subject');
        const iconEl  = document.getElementById('gmail-detect-icon');
        const wrapEl  = document.getElementById('gmail-detect-icon-wrap');

        if (nameEl)  nameEl.textContent  = item.name;
        if (name2El) name2El.textContent = item.name;
        if (subjEl)  subjEl.textContent  = item.email_subject ? `"${item.email_subject}"` : '';
        if (iconEl)  iconEl.textContent  = item.icon || 'subscriptions';
        if (iconEl)  iconEl.style.color  = item.color || '#515e7a';
        if (wrapEl)  wrapEl.style.background = (item.color || '#515e7a') + '20';

        document.getElementById('gmail-detect-modal').classList.add('active');
        document.body.style.overflow = 'hidden';
        this._updateGmailBadge(pending.length);
    },

    async gmailDetectYes() {
        const item = AppState.gmailCurrentDetection;
        if (!item) return;
        try {
            await API.post(`/gmail/confirm/${item.id}`, {});
            this.showToast(`${item.name} aboneliğe eklendi`);
        } catch (e) {
            this.showToast(e.message || 'Eklenemedi');
        }
        this._closeGmailDetectModal();
        AppState.gmailPending = (AppState.gmailPending || []).slice(1);
        if (AppState.gmailPending.length > 0) {
            setTimeout(() => this._showNextGmailDetection(), 400);
        } else {
            this._updateGmailBadge(0);
            Store._lastRefreshAt = 0;
            this.renderSubscriptionsList();
        }
    },

    async gmailDetectNo() {
        const item = AppState.gmailCurrentDetection;
        if (!item) return;
        try {
            await API.post(`/gmail/dismiss/${item.id}`, {});
        } catch (e) {}
        this._closeGmailDetectModal();
        AppState.gmailPending = (AppState.gmailPending || []).slice(1);
        if (AppState.gmailPending.length > 0) {
            setTimeout(() => this._showNextGmailDetection(), 400);
        } else {
            this._updateGmailBadge(0);
        }
    },

    gmailDetectSkip(event) {
        if (event && event.target !== event.currentTarget) return;
        this._closeGmailDetectModal();
    },

    _closeGmailDetectModal() {
        document.getElementById('gmail-detect-modal').classList.remove('active');
        document.body.style.overflow = '';
        AppState.gmailCurrentDetection = null;
    },

    gmailDisconnect() {
        document.getElementById('gmail-disconnect-modal').classList.add('active');
        document.body.style.overflow = 'hidden';
    },

    closeGmailDisconnectModal(event) {
        if (event && event.target !== event.currentTarget) return;
        document.getElementById('gmail-disconnect-modal').classList.remove('active');
        document.body.style.overflow = '';
    },

    async confirmGmailDisconnect() {
        document.getElementById('gmail-disconnect-modal').classList.remove('active');
        document.body.style.overflow = '';
        try {
            await API.post('/gmail/disconnect', {});
            this.showToast(TRANSLATIONS[AppState.language].gmail_disconnected);
            this._applyGmailStatus({ connected: false });
        } catch (e) {
            this.showToast(TRANSLATIONS[AppState.language].gmail_disconnect_failed);
        }
    },
};

// ==================== INITIALIZE ====================
document.addEventListener('DOMContentLoaded', () => {
    app.init();
    if ('serviceWorker' in navigator) {
        window.addEventListener('load', () => {
            navigator.serviceWorker.register('/sw.js').catch(() => {});
        });
    }
});
