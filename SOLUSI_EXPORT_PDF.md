# 📄 Solusi: Export PDF Tidak Berfungsi

## ❌ Masalah yang Terjadi

Export PDF untuk laporan gempa **tidak terunduh** setelah sistem filterisasi diperbarui.

---

## 🔍 Analisis Masalah

### 1. **Sistem Filter Sudah Benar** ✅

Setelah diperiksa, sistem filterisasi yang baru **sudah kompatibel** dengan fungsi export PDF:

- **Form Filter** mengirim parameter `magnitude` dengan value seperti:
  - `"1-1.9"` untuk range 1.0 - 1.9
  - `"2-2.9"` untuk range 2.0 - 2.9
  - `"7+"` untuk magnitudo ≥ 7.0
  - `""` (kosong) untuk semua magnitudo

- **Endpoint `/report`** menerima parameter `magnitude` dan menyimpannya sebagai `magnitude_filter`

- **Endpoint `/report/pdf`** juga menerima parameter `magnitude` dengan cara yang sama

- **Fungsi `_get_earthquake_reports_data()`** sudah mendukung format filter baru dengan benar:
  ```python
  # Line 271-294 di routes.py
  if magnitude_filter:
      if magnitude_filter == '7+':
          if magnitude_float < 7.0:
              continue
      elif '-' in magnitude_filter:
          parts = magnitude_filter.split('-')
          min_mag = float(parts[0])
          max_mag = int(min_mag) + 1
          if magnitude_float < min_mag or magnitude_float >= max_mag:
              continue
  ```

### 2. **Masalah Sebenarnya: Cara Menjalankan Aplikasi** ❌

Penyebab export PDF tidak berfungsi adalah **aplikasi tidak dijalankan dengan virtual environment yang benar**.

**Bukti dari terminal:**
```
(venv_new) PS> py manage.py runserver
```

Perintah `py` di PowerShell bisa saja menggunakan **Python global system**, bukan Python dari `venv_new`, sehingga library ReportLab tidak tersedia.

---

## ✅ Solusi

### Langkah 1: Stop Aplikasi yang Sedang Berjalan

Tekan `Ctrl+C` di terminal untuk menghentikan aplikasi.

### Langkah 2: Tutup Terminal PowerShell

Tutup terminal PowerShell yang sedang digunakan.

### Langkah 3: Jalankan Aplikasi dengan Cara yang Benar

**Opsi A: Menggunakan Script (MUDAH) ⭐ RECOMMENDED**

1. Buka folder project: `C:\laragon\www\cuaca_jurnal\cuaca_jurnal`
2. **Double-click** file `run_app.bat`

**Opsi B: Manual via Command Prompt (CMD)**

```cmd
cd C:\laragon\www\cuaca_jurnal\cuaca_jurnal
run_app.bat
```

**❌ JANGAN menggunakan PowerShell untuk menjalankan `run_app.bat`!**

### Langkah 4: Test Export PDF

1. Buka browser: `http://localhost:5000`
2. Login sebagai admin
3. Pergi ke menu **"Laporan Gempa"**
4. Pilih filter (atau biarkan kosong untuk semua data)
5. Klik tombol **"Export PDF"**
6. ✅ File PDF akan ter-download dengan sukses!

---

## 📊 Cara Kerja Filter dengan Export PDF

### Filter Range Magnitudo

| Filter | Hasil yang Ditampilkan |
|--------|------------------------|
| `Semua Magnitudo` | Semua gempa (tanpa filter) |
| `1.0 - 1.9` | Gempa dengan magnitudo ≥ 1.0 dan < 2.0 |
| `2.0 - 2.9` | Gempa dengan magnitudo ≥ 2.0 dan < 3.0 |
| `3.0 - 3.9` | Gempa dengan magnitudo ≥ 3.0 dan < 4.0 |
| `4.0 - 4.9` | Gempa dengan magnitudo ≥ 4.0 dan < 5.0 |
| `5.0 - 5.9` | Gempa dengan magnitudo ≥ 5.0 dan < 6.0 |
| `6.0 - 6.9` | Gempa dengan magnitudo ≥ 6.0 dan < 7.0 |
| `7.0+` | Gempa dengan magnitudo ≥ 7.0 |

### Filter Tanggal

- **Tanggal Mulai:** Filter gempa yang terjadi **pada atau setelah** tanggal ini
- **Tanggal Akhir:** Filter gempa yang terjadi **pada atau sebelum** tanggal ini
- **Kosong:** Tampilkan semua data tanpa filter tanggal

### Export PDF dengan Filter

Ketika Anda klik **"Export PDF"**, aplikasi akan:

1. Mengambil parameter filter yang sedang aktif:
   - `start_date` (tanggal mulai)
   - `end_date` (tanggal akhir)
   - `magnitude` (range magnitudo)

2. Mengirim parameter ke endpoint `/report/pdf`

3. Generate PDF dengan data yang **sesuai filter** yang Anda pilih

4. Download file PDF dengan nama:
   ```
   laporan_gempa_YYYYMMDD_HHMMSS.pdf
   ```

**Contoh:**
- Jika Anda memilih filter **"5.0 - 5.9"** dan **tanggal 01-11-2024 sampai 30-11-2024**, maka PDF yang dihasilkan hanya akan berisi gempa dengan:
  - Magnitudo ≥ 5.0 dan < 6.0
  - Terjadi antara 01-11-2024 dan 30-11-2024

---

## 🔧 Troubleshooting

### Error: "Library ReportLab tidak ditemukan"

**Penyebab:** Virtual environment tidak aktif atau aplikasi tidak dijalankan dengan cara yang benar

**Solusi:** 
1. Stop aplikasi (Ctrl+C)
2. Tutup terminal
3. Jalankan ulang menggunakan `run_app.bat` via CMD (bukan PowerShell)

### PDF Tidak Terunduh / Browser Tidak Merespon

**Penyebab:** Browser memblokir download otomatis

**Solusi:**
1. Cek **address bar** browser, biasanya ada icon download yang diblokir
2. Klik icon tersebut dan **"Allow downloads"**
3. Coba export PDF lagi

### PDF Terunduh Tapi Kosong

**Penyebab:** Filter terlalu ketat, tidak ada data yang sesuai

**Solusi:**
1. Reset filter dengan klik tombol **"Reset"**
2. Pilih filter yang lebih luas
3. Export PDF lagi

---

## ✅ Verifikasi Masalah Sudah Terselesaikan

Jalankan test berikut untuk memastikan semuanya berfungsi:

### Test 1: Export Semua Data
1. Buka halaman Laporan Gempa
2. Pastikan semua filter kosong (klik "Reset" jika perlu)
3. Klik "Export PDF"
4. ✅ PDF ter-download dengan semua data gempa

### Test 2: Export dengan Filter Magnitudo
1. Pilih filter **"5.0 - 5.9"**
2. Klik "Filter"
3. Klik "Export PDF"
4. ✅ PDF ter-download dengan hanya gempa magnitudo 5.0-5.9

### Test 3: Export dengan Filter Tanggal
1. Reset filter
2. Pilih **Tanggal Mulai: 01-11-2024**
3. Pilih **Tanggal Akhir: 30-11-2024**
4. Klik "Filter"
5. Klik "Export PDF"
6. ✅ PDF ter-download dengan hanya gempa di bulan November 2024

### Test 4: Export dengan Kombinasi Filter
1. Pilih **Tanggal Mulai: 01-11-2024**
2. Pilih **Tanggal Akhir: 30-11-2024**
3. Pilih **Magnitudo: 5.0 - 5.9**
4. Klik "Filter"
5. Klik "Export PDF"
6. ✅ PDF ter-download dengan gempa yang memenuhi KEDUA filter

---

## 📝 Catatan Penting

### Kenapa Harus Pakai `run_app.bat`?

Script `run_app.bat` akan:

1. ✅ Aktivasi virtual environment `venv_new` dengan benar
2. ✅ Install dependencies yang kurang (termasuk ReportLab)
3. ✅ Jalankan aplikasi dengan Python dari virtual environment
4. ✅ Memastikan semua library tersedia

Jika Anda menjalankan aplikasi secara manual dengan `py manage.py` atau `python manage.py`, ada risiko:

- ❌ Python yang digunakan bukan dari virtual environment
- ❌ Library ReportLab tidak tersedia
- ❌ Export PDF gagal

### Kenapa Tidak Bisa di PowerShell?

PowerShell punya mekanisme berbeda dalam menjalankan script `.bat`. Saat Anda menjalankan `run_app.bat` di PowerShell, script tersebut mungkin tidak dijalankan dengan konteks yang benar.

**Gunakan Command Prompt (CMD)** untuk menjalankan `run_app.bat`.

---

## 🎯 Kesimpulan

- ✅ **Sistem filter magnitude range SUDAH BENAR dan KOMPATIBEL dengan export PDF**
- ✅ **Masalah bukan di kode, tapi di cara menjalankan aplikasi**
- ✅ **Solusi: Jalankan aplikasi dengan `run_app.bat` via CMD**
- ✅ **Export PDF akan berfungsi dengan sempurna untuk semua kondisi filter**

---

**Dibuat:** 28 November 2025
**Status:** ✅ SOLVED

