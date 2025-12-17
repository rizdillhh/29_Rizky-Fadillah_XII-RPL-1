# 📦 Cara Install Dependencies & Menjalankan Aplikasi

## ❌ Masalah yang Terjadi

Error: **"Library ReportLab tidak ditemukan"** saat export PDF

## ✅ Solusi

Masalahnya adalah aplikasi **tidak berjalan dengan virtual environment yang benar**. ReportLab sebenarnya sudah ter-install, tapi di virtual environment `venv_new`, bukan di Python global.

---

## 🚀 Cara Menjalankan Aplikasi (BENAR)

### Opsi 1: Menggunakan Script (MUDAH) ⭐ RECOMMENDED

Double-click file ini:
```
run_app.bat
```

Script ini akan:
1. ✅ Aktivasi virtual environment otomatis
2. ✅ Install dependencies yang kurang
3. ✅ Jalankan aplikasi dengan benar

### Opsi 2: Manual via Terminal

Buka PowerShell/CMD di folder project, lalu jalankan:

```bash
# 1. Aktivasi virtual environment
venv_new\Scripts\activate

# 2. Install dependencies (jika perlu)
pip install -r requirements.txt

# 3. Jalankan aplikasi
python manage.py
```

---

## 🔍 Cara Cek Virtual Environment Aktif

Jika virtual environment aktif, di terminal akan muncul `(venv_new)` di depan prompt:

```
✅ BENAR:
(venv_new) C:\laragon\www\cuaca_jurnal\cuaca_jurnal> python manage.py

❌ SALAH (tidak ada venv):
C:\laragon\www\cuaca_jurnal\cuaca_jurnal> python manage.py
```

---

## 📋 Daftar Dependencies yang Harus Ter-Install

File `requirements.txt`:
```
Flask==3.0.3
Flask-SQLAlchemy==3.1.1
Flask-Login==0.6.3
Flask-WTF==1.2.1
requests==2.32.3
Werkzeug==3.0.3
reportlab==4.0.7          ← Library untuk export PDF
```

---

## 🧪 Testing Export PDF

Setelah menjalankan aplikasi dengan cara yang benar:

1. Buka browser: `http://localhost:5000`
2. Login sebagai admin
3. Pergi ke menu **"Laporan"**
4. Klik tombol **"Export PDF"**
5. ✅ **File PDF harus ter-download tanpa error!**

---

## 🔧 Troubleshooting

### Error: "Library ReportLab tidak ditemukan"

**Penyebab:** Virtual environment tidak aktif

**Solusi:** 
1. Stop aplikasi (Ctrl+C)
2. Jalankan ulang menggunakan `run_app.bat`

### Error: "pip tidak dikenali"

**Penyebab:** Virtual environment tidak aktif

**Solusi:**
```bash
# Aktivasi dulu
venv_new\Scripts\activate

# Baru jalankan pip
pip install -r requirements.txt
```

### Error: "ModuleNotFoundError: No module named 'reportlab'"

**Penyebab:** ReportLab belum ter-install di virtual environment yang sedang digunakan

**Solusi:**
```bash
# Pastikan venv aktif
venv_new\Scripts\activate

# Install reportlab
pip install reportlab==4.0.7
```

### Error: "venv_new not found"

**Penyebab:** Virtual environment belum dibuat

**Solusi:**
```bash
# Buat virtual environment baru
python -m venv venv_new

# Aktivasi
venv_new\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

---

## 📁 Struktur Virtual Environment

```
cuaca_jurnal/
├── venv_new/                  ← Virtual environment YANG BENAR
│   ├── Scripts/
│   │   ├── activate.bat       ← Script aktivasi
│   │   ├── python.exe         ← Python yang harus digunakan
│   │   └── pip.exe            ← Pip yang harus digunakan
│   └── Lib/
│       └── site-packages/
│           └── reportlab/     ← ReportLab ter-install di sini
├── venv/                      ← Virtual environment LAMA (jangan dipakai)
├── app/
├── manage.py
├── requirements.txt
└── run_app.bat               ← Script helper (BARU)
```

---

## ⚠️ PENTING!

### Selalu Jalankan Aplikasi dengan Virtual Environment!

**❌ JANGAN:**
```bash
# Langsung jalankan tanpa aktivasi venv
python manage.py
```

**✅ HARUS:**
```bash
# Double-click
run_app.bat

# ATAU manual
venv_new\Scripts\activate
python manage.py
```

---

## 🎯 Quick Fix (1 Menit)

Jika aplikasi sedang berjalan dan ada error ReportLab:

1. **Stop aplikasi** (Ctrl+C di terminal)
2. **Close terminal**
3. **Double-click** `run_app.bat`
4. **Test export PDF** lagi

✅ **Problem Solved!**

---

## 📞 Verifikasi Instalasi

Cek apakah reportlab ter-install:

```bash
# Aktivasi venv
venv_new\Scripts\activate

# Cek reportlab
python -c "import reportlab; print('ReportLab version:', reportlab.Version)"
```

**Output yang diharapkan:**
```
ReportLab version: 4.0.7
```

---

## 🎉 Status

- ✅ Virtual environment: `venv_new`
- ✅ ReportLab: `4.0.7` (ter-install)
- ✅ Script helper: `run_app.bat` (BARU)
- ✅ Dependencies: Lengkap

**READY TO USE!** 🚀

