# Flowchart Visual Navigasi Admin

## Diagram Mermaid (dapat di-render di GitHub/Markdown viewers yang support Mermaid)

```mermaid
flowchart TD
    Start([MULAI]) --> Login[Halaman Login<br/>Username & Password]
    Login --> ValidAdmin{Valid Sebagai<br/>Admin?}
    ValidAdmin -->|Tidak| ErrorMsg[Tampilkan Error] --> Login
    ValidAdmin -->|Ya| AdminDashboard[DASHBOARD ADMIN]
    
    AdminDashboard --> Sidebar{SIDEBAR MENU<br/>Persistent}
    
    Sidebar -->|Pilih| Menu1[1. Dashboard]
    Sidebar -->|Pilih| Menu2[2. Kelola Pengguna]
    Sidebar -->|Pilih| Menu3[3. Statistik Gempa]
    Sidebar -->|Pilih| Menu4[4. Laporan Gempa]
    Sidebar -->|Klik| Logout[Keluar/Logout]
    
    %% Dashboard
    Menu1 --> Dashboard["📊 DASHBOARD<br/>─────────────<br/>• Jumlah User<br/>• Distribusi Role<br/>• Statistik Gempa<br/>• Chart Harian/Bulanan"]
    Dashboard --> BackToSidebar1[Kembali ke Menu]
    BackToSidebar1 --> Sidebar
    
    %% Kelola Pengguna
    Menu2 --> KelolaUser["👥 KELOLA PENGGUNA<br/>─────────────<br/>• Lihat Daftar User<br/>• Tambah Petugas<br/>• Ubah Role<br/>• Hapus User"]
    KelolaUser --> CRUD{Pilih Aksi CRUD}
    
    CRUD -->|Create| CreateUser["➕ Tambah Petugas<br/>─────────────<br/>Input:<br/>• Username<br/>• Password<br/>• Nama Lengkap<br/>─────────────<br/>Validasi: username unik"]
    CRUD -->|Update| UpdateRole["✏️ Ubah Role User<br/>─────────────<br/>Pilih user & role baru"]
    CRUD -->|Delete| DeleteUser["🗑️ Hapus User<br/>─────────────<br/>Konfirmasi<br/>Validasi:<br/>• Tidak hapus diri sendiri<br/>• Tidak hapus admin terakhir"]
    
    CreateUser --> AfterCRUD[Proses & Refresh]
    UpdateRole --> AfterCRUD
    DeleteUser --> AfterCRUD
    AfterCRUD --> KelolaUser
    
    KelolaUser --> BackToSidebar2[Kembali ke Menu]
    BackToSidebar2 --> Sidebar
    
    %% Statistik Gempa
    Menu3 --> StatistikGempa["📈 STATISTIK GEMPA<br/>─────────────<br/>• Total Gempa Terkini<br/>• Gempa Besar M5.0+<br/>• Gempa Dirasakan<br/>• Grafik Magnitudo<br/>• Grafik Bulanan<br/>• Grafik Kedalaman<br/>• Daftar Gempa Approved"]
    StatistikGempa --> BackToSidebar3[Kembali ke Menu]
    BackToSidebar3 --> Sidebar
    
    %% Laporan Gempa
    Menu4 --> LaporanGempa["📄 LAPORAN GEMPA<br/>─────────────<br/>FILTER:<br/>• Tanggal Mulai<br/>• Tanggal Akhir<br/>• Magnitudo Min<br/>─────────────<br/>TAMPILAN:<br/>• Tabel Data Lengkap<br/>• Statistik Ringkasan"]
    
    LaporanGempa --> ActionLaporan{Pilih Aksi}
    ActionLaporan -->|Filter| ApplyFilter[Terapkan Filter<br/>& Refresh Data] --> LaporanGempa
    ActionLaporan -->|Reset| ResetFilter[Reset Filter<br/>ke Default] --> LaporanGempa
    ActionLaporan -->|Export| ExportPDF["📥 EXPORT PDF<br/>─────────────<br/>Generate laporan PDF:<br/>• Header & Info<br/>• Statistik<br/>• Tabel Data<br/>• Tanda Tangan<br/>• Footer<br/>─────────────<br/>Download otomatis"]
    
    ExportPDF --> LaporanGempa
    
    LaporanGempa --> BackToSidebar4[Kembali ke Menu]
    BackToSidebar4 --> Sidebar
    
    %% Logout
    Logout --> LogoutProcess["🚪 PROSES LOGOUT<br/>─────────────<br/>• Clear Session<br/>• Log Activity<br/>• Redirect ke Login"]
    LogoutProcess --> End([SELESAI])
    
    style Start fill:#8B5CF6,stroke:#7C3AED,stroke-width:3px,color:#fff
    style End fill:#EF4444,stroke:#DC2626,stroke-width:3px,color:#fff
    style Sidebar fill:#10B981,stroke:#059669,stroke-width:2px,color:#fff
    style Menu1 fill:#3B82F6,stroke:#2563EB,stroke-width:2px,color:#fff
    style Menu2 fill:#3B82F6,stroke:#2563EB,stroke-width:2px,color:#fff
    style Menu3 fill:#3B82F6,stroke:#2563EB,stroke-width:2px,color:#fff
    style Menu4 fill:#3B82F6,stroke:#2563EB,stroke-width:2px,color:#fff
    style Logout fill:#F59E0B,stroke:#D97706,stroke-width:2px,color:#fff
    style ExportPDF fill:#EC4899,stroke:#DB2777,stroke-width:2px,color:#fff
```

## Diagram Sederhana - Struktur Menu

```mermaid
graph LR
    A[Login Admin] --> B{SIDEBAR<br/>MENU}
    
    B --> C[🏠 Dashboard]
    B --> D[👥 Kelola<br/>Pengguna]
    B --> E[📊 Statistik<br/>Gempa]
    B --> F[📄 Laporan<br/>Gempa]
    B --> G[🚪 Keluar]
    
    D --> D1[Tambah<br/>Petugas]
    D --> D2[Ubah<br/>Role]
    D --> D3[Hapus<br/>User]
    
    F --> F1[Filter<br/>Data]
    F --> F2[Export<br/>PDF]
    
    G --> H[Logout]
    
    style A fill:#8B5CF6,color:#fff
    style B fill:#10B981,color:#fff
    style C fill:#3B82F6,color:#fff
    style D fill:#3B82F6,color:#fff
    style E fill:#3B82F6,color:#fff
    style F fill:#3B82F6,color:#fff
    style G fill:#F59E0B,color:#fff
    style H fill:#EF4444,color:#fff
    style F2 fill:#EC4899,color:#fff
```

## Diagram Alur CRUD Pengguna Detail

```mermaid
flowchart TD
    Start[Kelola Pengguna] --> ViewList[Tampilkan Daftar<br/>Semua User]
    
    ViewList --> Action{Pilih Aksi}
    
    Action -->|Create| Create[Klik Tombol<br/>Tambah Petugas]
    Create --> Form[Form Input:<br/>• Username<br/>• Password<br/>• Nama Lengkap]
    Form --> Submit1[Submit Form]
    Submit1 --> Validate1{Validasi}
    Validate1 -->|Username<br/>Sudah Ada| Error1[Tampilkan Error] --> Form
    Validate1 -->|Valid| Save1[Simpan ke Database]
    Save1 --> Success1[Tampilkan Sukses] --> ViewList
    
    Action -->|Update| Update[Pilih User<br/>& Role Baru]
    Update --> Submit2[Submit Update]
    Submit2 --> Save2[Update Database]
    Save2 --> Success2[Tampilkan Sukses] --> ViewList
    
    Action -->|Delete| Delete[Klik Hapus<br/>pada User]
    Delete --> Validate2{Validasi<br/>Hapus}
    Validate2 -->|Hapus Diri<br/>Sendiri| Error2[Error:<br/>Tidak Bisa Hapus<br/>Diri Sendiri] --> ViewList
    Validate2 -->|Admin<br/>Terakhir| Error3[Error:<br/>Tidak Bisa Hapus<br/>Admin Terakhir] --> ViewList
    Validate2 -->|Valid| Confirm[Konfirmasi<br/>Hapus?]
    Confirm -->|Ya| DoDelete[Hapus dari<br/>Database]
    Confirm -->|Tidak| ViewList
    DoDelete --> Success3[Tampilkan Sukses] --> ViewList
    
    ViewList --> Back[Kembali ke Menu]
    
    style Start fill:#8B5CF6,color:#fff
    style Save1 fill:#10B981,color:#fff
    style Save2 fill:#10B981,color:#fff
    style Success1 fill:#10B981,color:#fff
    style Success2 fill:#10B981,color:#fff
    style Success3 fill:#10B981,color:#fff
    style Error1 fill:#EF4444,color:#fff
    style Error2 fill:#EF4444,color:#fff
    style Error3 fill:#EF4444,color:#fff
```

## Cara Melihat Diagram:

1. **GitHub**: Upload file ini ke GitHub, diagram akan ter-render otomatis
2. **VS Code**: Install extension "Markdown Preview Mermaid Support"
3. **Online**: Copy code mermaid ke [mermaid.live](https://mermaid.live)
4. **Cursor IDE**: Biasanya bisa preview markdown dengan mermaid

---

**Update**: Flowchart ini sudah disesuaikan dengan implementasi kode aktual aplikasi.




