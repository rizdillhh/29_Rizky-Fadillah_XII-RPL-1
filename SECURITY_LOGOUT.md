# 🔐 Dokumentasi Sistem Keamanan Logout

## 📌 Status: ✅ IMPLEMENTASI SELESAI

Sistem yang **mencegah admin/petugas kembali ke halaman sebelumnya** setelah logout menggunakan tombol back browser.

## 🎯 Fitur Utama

1. **Tidak bisa back setelah logout** ✅
2. **Session otomatis dibersihkan** ✅  
3. **Browser tidak menyimpan cache halaman** ✅
4. **Session timeout otomatis (2 jam)** ✅
5. **Proteksi dari session hijacking** ✅

---

## 🚀 Quick Start - Cara Testing (5 Menit)

1. **Jalankan aplikasi:**
   ```bash
   python manage.py
   ```
   Atau double-click: `run_app.bat`

2. **Buka browser:**
   ```
   http://localhost:5000
   ```

3. **Test logout:**
   - Login sebagai admin (username: `admin`, password: `admin123`)
   - Klik menu/halaman apapun
   - Klik "Logout"
   - **Tekan tombol BACK di browser**
   - ✅ **Harusnya tetap di halaman login, tidak bisa kembali**

4. **Hasil yang Diharapkan:**
   - ❌ Tombol back tidak berfungsi untuk halaman yang butuh login
   - ✅ Selalu diarahkan ke halaman login
   - ✅ Muncul pesan: "Silakan login terlebih dahulu"

---

## 📝 Deskripsi Teknis

Sistem ini mencegah petugas dan admin untuk kembali ke halaman sebelumnya setelah logout menggunakan tombol back browser. User harus login kembali untuk mengakses halaman yang memerlukan autentikasi.

## 📁 File yang Dimodifikasi

```
✅ app/__init__.py          - Cache control headers
✅ app/auth/routes.py       - Logout & login yang aman
✅ app/extensions.py        - Session protection
✅ app/config.py            - Konfigurasi session
✅ app/utils/decorators.py  - Decorator keamanan
```

## Implementasi

### 1. Cache Control Headers (`app/__init__.py`)

**Fungsi**: Menambahkan HTTP headers pada setiap response untuk mencegah browser menyimpan cache halaman.

```python
@app.after_request
def add_cache_control_headers(response):
    """Tambahkan headers untuk mencegah caching halaman yang memerlukan autentikasi"""
    if request.path.startswith('/petugas') or request.path.startswith('/admin'):
        response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, private, max-age=0'
        response.headers['Pragma'] = 'no-cache'
        response.headers['Expires'] = '0'
    return response
```

**Penjelasan Headers**:
- `Cache-Control: no-cache, no-store, must-revalidate`: Mencegah browser menyimpan cache
- `Pragma: no-cache`: Kompatibilitas dengan HTTP/1.0
- `Expires: 0`: Menandai halaman sudah kedaluwarsa

### 2. Session Clearing (`app/auth/routes.py`)

**Fungsi Logout yang Ditingkatkan**:

```python
@auth_bp.route("/logout")
@login_required
def logout():
    log_activity("logout", user_id=current_user.id)
    
    # Logout user dari Flask-Login
    logout_user()
    
    # Bersihkan semua data session
    session.clear()
    
    # Tambahkan flash message
    flash("Berhasil keluar", "info")
    
    # Buat response dengan headers untuk mencegah caching
    response = redirect(url_for("auth.login"))
    response.headers['Cache-Control'] = 'no-cache, no-store, must-revalidate, private, max-age=0'
    response.headers['Pragma'] = 'no-cache'
    response.headers['Expires'] = '0'
    
    return response
```

**Fitur**:
- Logout dari Flask-Login
- Membersihkan semua data session
- Menambahkan cache control headers pada response redirect

### 3. Session Protection (`app/extensions.py`)

**Konfigurasi Login Manager**:

```python
login_manager.session_protection = "strong"
```

**Penjelasan**:
- Mode `"strong"` akan menandai session sebagai non-fresh jika:
  - IP address berubah
  - User-agent berubah
- Ini mencegah session hijacking

### 4. Session Configuration (`app/config.py`)

**Konfigurasi Keamanan Session**:

```python
# Session Configuration untuk keamanan
PERMANENT_SESSION_LIFETIME = timedelta(hours=2)  # Session berakhir setelah 2 jam
SESSION_COOKIE_HTTPONLY = True  # Cookie tidak bisa diakses via JavaScript
SESSION_COOKIE_SAMESITE = 'Lax'  # Mencegah CSRF attacks
# SESSION_COOKIE_SECURE = True  # Uncomment jika menggunakan HTTPS
SESSION_REFRESH_EACH_REQUEST = False  # Session tidak auto-refresh, lebih aman
```

**Penjelasan**:
- `PERMANENT_SESSION_LIFETIME`: Session otomatis berakhir setelah 2 jam
- `SESSION_COOKIE_HTTPONLY`: Mencegah JavaScript mengakses cookie session
- `SESSION_COOKIE_SAMESITE`: Mencegah CSRF attacks
- `SESSION_COOKIE_SECURE`: Harus diaktifkan saat menggunakan HTTPS
- `SESSION_REFRESH_EACH_REQUEST`: Session tidak diperpanjang otomatis

### 5. Login Enhancement (`app/auth/routes.py`)

**Fungsi Login yang Ditingkatkan**:

```python
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    # Jika user sudah login, redirect ke dashboard sesuai role
    if current_user.is_authenticated:
        # ... redirect logic
    
    if request.method == "POST":
        # ... validation logic
        if user and user.check_password(password):
            # Bersihkan session lama dan regenerate session ID
            session.clear()
            
            # Login user
            login_user(user, remember=True)
            
            # Regenerate session untuk keamanan
            session.permanent = True
            session.modified = True
            
            # ... rest of the code
```

**Fitur**:
- Mencegah user yang sudah login mengakses halaman login
- Session regeneration saat login untuk mencegah session fixation
- Clear session lama sebelum login

### 6. Utility Decorators (`app/utils/decorators.py`)

**Decorator untuk Keamanan Tambahan**:

```python
def no_cache(func):
    """Decorator untuk menambahkan headers no-cache ke response"""
    # ...

def admin_required(func):
    """Decorator untuk memastikan hanya admin yang bisa mengakses route"""
    # ...

def petugas_required(func):
    """Decorator untuk memastikan hanya petugas yang bisa mengakses route"""
    # ...
```

**Penggunaan**:

```python
from app.utils.decorators import no_cache, admin_required

@app.route('/admin/sensitive-page')
@login_required
@admin_required
@no_cache
def sensitive_page():
    return render_template('sensitive.html')
```

## Cara Kerja Sistem

### Saat User Logout:

1. **Logging Activity**: Mencatat aktivitas logout ke database
2. **Logout Flask-Login**: Menghapus session user dari Flask-Login
3. **Clear Session**: Membersihkan semua data session
4. **Cache Headers**: Menambahkan headers untuk mencegah browser menyimpan cache
5. **Redirect**: Mengarahkan ke halaman login

### Saat User Mencoba Kembali (Back Button):

1. **Browser Check**: Browser memeriksa cache
2. **No Cache**: Karena headers no-cache, browser tidak akan menggunakan cache
3. **Request ke Server**: Browser membuat request baru ke server
4. **Session Check**: Flask-Login memeriksa session
5. **Session Invalid**: Karena session sudah dibersihkan, user tidak terautentikasi
6. **Redirect to Login**: User diarahkan ke halaman login

## Testing

### Test Case 1: Logout dan Back Button
1. Login sebagai admin/petugas
2. Navigasi ke beberapa halaman
3. Logout
4. Tekan tombol back browser
5. **Expected**: Diarahkan ke halaman login, tidak bisa melihat halaman sebelumnya

### Test Case 2: Session Expiry
1. Login sebagai admin/petugas
2. Tunggu lebih dari 2 jam (atau ubah PERMANENT_SESSION_LIFETIME untuk testing)
3. Refresh halaman
4. **Expected**: Session kedaluwarsa, diarahkan ke halaman login

### Test Case 3: Multiple Tabs
1. Login di tab 1
2. Buka halaman yang sama di tab 2
3. Logout di tab 1
4. Refresh tab 2
5. **Expected**: Tab 2 juga logout dan diarahkan ke halaman login

## Keamanan Tambahan

### Rekomendasi untuk Production:

1. **Enable HTTPS**: Uncomment `SESSION_COOKIE_SECURE = True` di `config.py`
2. **Strong SECRET_KEY**: Ganti SECRET_KEY dengan key yang kuat dan random
3. **Database Session**: Pertimbangkan menggunakan Flask-Session dengan Redis/Database untuk session storage
4. **Rate Limiting**: Tambahkan rate limiting untuk login endpoint
5. **Two-Factor Authentication**: Pertimbangkan 2FA untuk admin

## Troubleshooting

### Issue: User tetap bisa kembali ke halaman sebelumnya

**Solusi**:
1. Clear browser cache
2. Pastikan browser tidak dalam mode development
3. Periksa apakah headers dikirim dengan benar (gunakan Developer Tools > Network)

### Issue: Flash message tidak muncul setelah logout

**Solusi**:
1. Pastikan `session.clear()` dipanggil setelah `flash()`
2. Atau simpan flash message sebelum clear session

## Maintenance

### Mengubah Session Lifetime:

Edit `app/config.py`:
```python
PERMANENT_SESSION_LIFETIME = timedelta(hours=X)  # Ubah X sesuai kebutuhan
```

### Mengubah Session Protection Level:

Edit `app/extensions.py`:
```python
login_manager.session_protection = "basic"  # atau "strong" atau None
```

## Referensi

- [Flask-Login Documentation](https://flask-login.readthedocs.io/)
- [Flask Session Documentation](https://flask.palletsprojects.com/en/2.3.x/api/#sessions)
- [HTTP Cache Control](https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Cache-Control)
- [Session Security Best Practices](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html)

