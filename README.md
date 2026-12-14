# Markdown Folder Tree Generator

Aplikasi desktop modern berbasis Python (`CustomTkinter`) untuk memindai struktur direktori proyek secara interaktif, memilih folder/file menggunakan checkbox, menyimpan preset pengecualian (JSON), serta mengekspor hierarki direktori ke dalam format Markdown (`.md`).

## Fitur Utama
- **Antarmuka Modern Dua Panel:** Panel kiri berisi pohon direktori interaktif dan panel kanan menampilkan *Live Markdown Preview* secara real-time (mendukung mode **System**, **Dark**, dan **Light**).
- **Interactive Tree View:** Semua item tercentang (*checked*) secara default saat dimuat, dilengkapi sinkronisasi otomatis *Parent-Child*.
- **Pencarian Real-Time & Statistik:** Filter pencarian cepat (*case-insensitive*) tanpa mereset status centang item, disertai penghitung statistik folder dan file terpilih.
- **Tombol Bantu Cepat:** Mendukung *Select All*, *Deselect All*, dan *Uncheck Folder Sistem* (`.git`, `__pycache__`, `node_modules`, `.venv`, `.DS_Store`).
- **Preset JSON Portabel:** Simpan dan muat ulang konfigurasi item yang dikecualikan menggunakan path relatif.
- **Ekspor & Salin Instan:** Salin hasil struktur ASCII ke clipboard atau simpan langsung ke file `.md`.

## Struktur Proyek

```text
folder-tree-generator/
├── main.py              # Entry point aplikasi
├── README.md            # Dokumentasi dan panduan penggunaan
├── requirements.txt     # Daftar dependensi library
├── models/
│   ├── __init__.py
│   └── tree_node.py     # Struktur data node dan manajemen state checkbox
├── core/
│   ├── __init__.py
│   ├── scanner.py       # Pemindaian direktori & filter pencarian
│   ├── exporter.py      # Pembentukan string ASCII tree & format Markdown
│   └── preset.py        # Simpan & muat konfigurasi preset JSON
└── ui/
    ├── __init__.py
    └── app_window.py    # Antarmuka grafis modern menggunakan CustomTkinter
```

## Panduan Instalasi & Menjalankan Aplikasi (Menggunakan Virtual Environment / `venv`)

Disarankan untuk menggunakan virtual environment (`venv`) agar dependensi proyek terisolasi dengan bersih.

### 1. Buat Virtual Environment
Buka terminal di dalam folder `folder-tree-generator/`, lalu jalankan:

**Windows:**
```bash
python -m venv venv
```

**macOS / Linux:**
```bash
python3 -m venv venv
```

### 2. Aktifkan Virtual Environment
**Windows (Command Prompt / CMD):**
```cmd
venv\Scripts\activate
```

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
source venv/bin/activate
```

*(Setelah aktif, nama `(venv)` akan muncul di awal baris terminal Anda).*

### 3. Instal Dependensi
```bash
pip install -r requirements.txt
```

### 4. Jalankan Aplikasi
```bash
python main.py
```

### 5. Menonaktifkan Virtual Environment (Opsional)
Setelah selesai menggunakan aplikasi, Anda dapat keluar dari virtual environment dengan perintah:
```bash
deactivate
```
