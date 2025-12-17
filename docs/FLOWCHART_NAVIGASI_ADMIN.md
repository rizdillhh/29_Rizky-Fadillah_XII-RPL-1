# Flowchart Navigasi Admin - Sistem Informasi Gempa BMKG

## Diagram Alur Navigasi Admin

```
┌─────────────────────────────────────────────────────────────────┐
│                           MULAI                                  │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Halaman Login   │
                    │ Masukkan        │
                    │ username &      │
                    │ password        │
                    └────────┬────────┘
                             │
                             ▼
                    ┌─────────────────┐
                    │ Valid Sebagai   │◄─── Jika Tidak: Tampilkan
                    │ Admin?          │     pesan error & kembali
                    └────────┬────────┘     ke halaman login
                             │
                             │ Ya
                             ▼
┌────────────────────────────────────────────────────────────────────┐
│                    DASHBOARD ADMIN                                  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    SIDEBAR (Persistent)                       │  │
│  │  ┌────────────────────────────────────────────────────────┐  │  │
│  │  │ BMKG Dashboard - Admin Panel                           │  │  │
│  │  ├────────────────────────────────────────────────────────┤  │  │
│  │  │ MAIN MENU:                                             │  │  │
│  │  │  ► Dashboard                                           │  │  │
│  │  │  ► Kelola Pengguna                                     │  │  │
│  │  │  ► Statistik Gempa                                     │  │  │
│  │  │  ► Laporan Gempa                                       │  │  │
│  │  ├────────────────────────────────────────────────────────┤  │  │
│  │  │ [Tombol Keluar] ← Logout                               │  │  │
│  │  └────────────────────────────────────────────────────────┘  │  │
│  └──────────────────────────────────────────────────────────────┘  │
└────────────────────────────────────────────────────────────────────┘
                             │
         ┌───────────────────┼───────────────────┬───────────────┐
         │                   │                   │               │
         ▼                   ▼                   ▼               ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│  1. DASHBOARD   │ │ 2. KELOLA       │ │ 3. STATISTIK    │ │ 4. LAPORAN      │
│                 │ │    PENGGUNA     │ │    GEMPA        │ │    GEMPA        │
└─────────────────┘ └─────────────────┘ └─────────────────┘ └─────────────────┘
         │                   │                   │               │
         │                   │                   │               │
         ▼                   ▼                   ▼               ▼
┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐
│ MENAMPILKAN:    │ │ FITUR:          │ │ MENAMPILKAN:    │ │ FITUR:          │
│                 │ │                 │ │                 │ │                 │
│ • Jumlah User   │ │ • Lihat Daftar  │ │ • Total Gempa   │ │ • Filter:       │
│ • Distribusi    │ │   Pengguna      │ │   Terkini       │ │   - Tgl Mulai   │
│   Role User     │ │ • Tambah        │ │ • Gempa Besar   │ │   - Tgl Akhir   │
│ • Statistik     │ │   Petugas Baru  │ │   (M 5.0+)      │ │   - Magnitudo   │
│   Gempa:        │ │   (Username,    │ │ • Gempa         │ │                 │
│   - Harian      │ │    Password,    │ │   Dirasakan     │ │ • Tabel Data    │
│   - Bulanan     │ │    Nama Lengkap)│ │ • Grafik        │ │   Gempa Lengkap │
│ • Chart:        │ │ • Ubah Role     │ │   Distribusi    │ │                 │
│   - Distribusi  │ │   User          │ │   Magnitudo     │ │ • Export PDF    │
│     Role        │ │ • Hapus User    │ │ • Grafik        │ │   (Download)    │
│   - Gempa       │ │   (dengan       │ │   Statistik     │ │                 │
│     Harian      │ │    konfirmasi)  │ │   Bulanan       │ │ • Info:         │
│   - Gempa       │ │                 │ │ • Chart         │ │   - Tanggal     │
│     Bulanan     │ │ VALIDASI:       │ │   Kedalaman     │ │   - Jam         │
│                 │ │ • Username unik │ │ • Daftar Gempa  │ │   - Magnitudo   │
│                 │ │ • Tidak bisa    │ │   Terbaru       │ │   - Wilayah     │
│                 │ │   hapus diri    │ │   (Approved)    │ │   - Kedalaman   │
│                 │ │   sendiri       │ │                 │ │   - Koordinat   │
│                 │ │ • Tidak bisa    │ │                 │ │   - Dirasakan   │
│                 │ │   hapus admin   │ │                 │ │   - Potensi     │
│                 │ │   terakhir      │ │                 │ │   - Tgl Disetujui│
│                 │ │                 │ │                 │ │   - Disetujui   │
│                 │ │                 │ │                 │ │     Oleh        │
│                 │ │                 │ │                 │ │   - Petugas     │
│                 │ │                 │ │                 │ │     Input       │
└─────────────────┘ └─────────────────┘ └─────────────────┘ └─────────────────┘
         │                   │                   │               │
         │                   │                   │               │
         │                   ▼                   │               ▼
         │          ┌─────────────────┐          │      ┌─────────────────┐
         │          │ CRUD Petugas    │          │      │ Generate PDF    │
         │          │                 │          │      │                 │
         │          │ CREATE:         │          │      │ Konten:         │
         │          │ • Input form    │          │      │ • Header        │
         │          │ • Validasi      │          │      │ • Periode       │
         │          │ • Simpan ke DB  │          │      │ • Statistik     │
         │          │                 │          │      │ • Tabel Data    │
         │          │ UPDATE:         │          │      │ • Tanda Tangan  │
         │          │ • Pilih user    │          │      │ • Footer        │
         │          │ • Ubah role     │          │      │                 │
         │          │ • Simpan        │          │      │ Format: PDF     │
         │          │                 │          │      │ Filename:       │
         │          │ DELETE:         │          │      │ laporan_gempa_  │
         │          │ • Konfirmasi    │          │      │ [timestamp].pdf │
         │          │ • Hapus dari DB │          │      └─────────────────┘
         │          └─────────────────┘          │
         │                   │                   │
         └───────────────────┴───────────────────┴───────────────┐
                                                                  │
                                                                  ▼
                                                         ┌─────────────────┐
                                                         │ Klik "Keluar"?  │
                                                         └────────┬────────┘
                                                                  │ Ya
                                                                  ▼
                                                         ┌─────────────────┐
                                                         │    LOGOUT       │
                                                         │                 │
                                                         │ • Clear session │
                                                         │ • Log activity  │
                                                         │ • Redirect to   │
                                                         │   Login         │
                                                         └────────┬────────┘
                                                                  │
                                                                  ▼
                                                         ┌─────────────────┐
                                                         │    SELESAI      │
                                                         └─────────────────┘
```

## Penjelasan Alur:

### 1. **Login**
- Admin masuk dengan username dan password
- Sistem validasi role sebagai admin
- Jika valid → ke Dashboard Admin
- Jika tidak valid → tampilkan error dan kembali ke login

### 2. **Sidebar Menu (Persistent)**
- Selalu muncul di semua halaman admin
- Dapat diakses kapan saja tanpa urutan tertentu
- Terdapat 4 menu utama + tombol logout

### 3. **4 Menu Utama:**

#### A. **Dashboard**
- Menampilkan overview sistem
- Statistik pengguna dan gempa
- Grafik visual (distribusi role, gempa harian/bulanan)

#### B. **Kelola Pengguna**
- **CREATE**: Tambah petugas baru
  - Form: username, password, nama lengkap
  - Role otomatis: "petugas"
  - Validasi: username harus unik
- **READ**: Lihat daftar semua pengguna
- **UPDATE**: Ubah role pengguna
- **DELETE**: Hapus pengguna
  - Tidak bisa hapus diri sendiri
  - Tidak bisa hapus admin terakhir

#### C. **Statistik Gempa**
- Menampilkan data gempa yang sudah di-approve
- Total gempa terkini, besar, dirasakan
- Grafik distribusi magnitudo, statistik bulanan, kedalaman
- Daftar gempa terbaru dengan detail

#### D. **Laporan Gempa**
- **Filter**:
  - Tanggal mulai & akhir
  - Magnitudo minimum
  - Tombol Filter & Reset
- **Tabel Laporan**:
  - Semua data gempa yang di-approve
  - Info lengkap: tanggal, jam, koordinat, magnitudo, dll
  - Info approval: disetujui oleh siapa & kapan
  - Info input: petugas input & waktu
- **Export PDF**:
  - Generate laporan dalam format PDF
  - Include statistik & tabel data
  - Download otomatis dengan timestamp

### 4. **Logout**
- Tombol "Keluar" di bagian bawah sidebar
- Clear session dan redirect ke halaman login

## Karakteristik Navigasi:

✅ **Non-Sequential**: Dapat berpindah menu kapan saja tanpa urutan tertentu  
✅ **Persistent Sidebar**: Menu selalu tersedia di semua halaman  
✅ **Role-Based Access**: Hanya admin yang dapat mengakses  
✅ **Responsive**: Support mobile dengan hamburger menu  

## Route Mapping:

| Menu | Route | Function |
|------|-------|----------|
| Dashboard | `/admin/` | `admin.dashboard()` |
| Kelola Pengguna | `/admin/users` | `admin.users()` |
| - Create User | `/admin/users/create` | `admin.create_user()` (POST) |
| - Update Role | `/admin/users/<id>/role` | `admin.set_user_role()` (POST) |
| - Delete User | `/admin/users/<id>/delete` | `admin.delete_user()` (POST) |
| Statistik Gempa | `/admin/earthquake-stats` | `admin.earthquake_stats()` |
| Laporan Gempa | `/admin/report` | `admin.report()` |
| - Export PDF | `/admin/report/pdf` | `admin.report_pdf()` |
| Logout | `/logout` | `auth.logout()` |

---

**Catatan**: Flowchart ini mencerminkan implementasi aktual dari kode aplikasi Anda.




