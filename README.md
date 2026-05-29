<div align="center">

<img src="assets/icon.png" alt="MomentFlow Logo" width="120" height="120" style="border-radius: 24px; margin-bottom: 10px; box-shadow: 0 4px 20px rgba(0,0,0,0.15);">

# MomentFlow — Media Sorter
### *Curation Tool for Discarding Media Clutter & Organizing Memories*

[![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue.svg?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows-0078d7.svg?style=for-the-badge&logo=windows&logoColor=white)](https://www.microsoft.com/windows)
[![GUI Framework](https://img.shields.io/badge/GUI-CustomTkinter-2e7d32.svg?style=for-the-badge)](https://github.com/TomSchimansky/CustomTkinter)
[![Builder](https://img.shields.io/badge/Build-PyInstaller-e65100.svg?style=for-the-badge)](https://pyinstaller.org/)

---

**MomentFlow** adalah aplikasi desktop modern berbasis Python yang dirancang khusus untuk membantu proses kurasi media (foto dan video) dalam volume besar secara instan. Dirancang untuk mempermudah alur kerja pemilahan aset media dengan memisahkan file layak simpan (**"Moments"**) dari file yang tidak berguna (**"Sampah"**).

[✨ Fitur Utama](#-fitur-utama) • [📂 Struktur Project](#-struktur-project) • [⚙️ Instalasi & Persiapan](#%EF%B8%8F-instalasi--persiapan) • [🚀 Alur Kerja](#-alur-kerja-workflow) • [⌨️ Keyboard Shortcuts](#%EF%B8%8F-keyboard-shortcuts) • [📦 Build EXE](#-build-ke-executable-exe)

</div>

---

## ✨ Fitur Utama

- **📅 Ekstraksi Tanggal Pintar (Smart Metadata Extraction)**
  Otomatis membaca tanggal pengambilan media asli dari **EXIF tag** (Foto) atau **creation_date** (Video). Jika tidak tersedia, sistem akan menggunakan tanggal modifikasi file (`mtime`) sebagai fallback cerdas.
- **📱 Dukungan Penuh Format Apple HEIC/HEIF**
  Mendukung format gambar kompresi tinggi (`.heic`) langsung dari alur kerja iPhone tanpa memerlukan konversi manual.
- **🎬 Pratinjau Video Instan (Video Preview)**
  Menampilkan frame pertama video menggunakan *OpenCV engine* secara sequential untuk pratinjau super cepat tanpa membebani memori RAM.
- **📁 Organisasi Folder Otomatis**
  Memindahkan file terpilih ke direktori tujuan dengan struktur hierarkis tanggal yang rapi:
  `[Tujuan]/moments/YYYY-MM-DD/[nama_file]`
- **🛡️ Penanganan Duplikasi Nama File (Conflict Resolution)**
  Menghindari hilangnya data akibat nama file yang sama dengan memberikan suffix penomoran otomatis `(n)` (contoh: `image (1).png`).
- **🎛️ Sistem Riwayat & Pembatalan (Instant Undo)**
  Salah memindahkan file? Cukup tekan tombol `Undo` atau `Ctrl+Z` untuk mengembalikan file ke posisi asalnya seketika.

---

## 🏗️ Alur Kerja Aplikasi (Workflow)

Aplikasi bekerja dengan memproses media secara sekuensial untuk menjamin kinerja yang ringan dan hemat memori pada perangkat dengan kapasitas RAM terbatas (seperti batas RAM 8GB).

```mermaid
graph TD
    A[📂 Folder Sumber] --> B(🚀 Engine MomentFlow)
    B -->|Ekstraksi EXIF/Metadata| C{Pratinjau Media}
    C -->|Keputusan Pengguna| D{Pilih Kategori}
    D -->|✅ Keep / Simpan| E[📁 moments/YYYY-MM-DD/filename]
    D -->|❌ Trash / Buang| F[📁 sampah/filename]
    D -->|⏭️ Skip / Lewati| G[🔍 File Berikutnya]
    
    style E fill:#c8e6c9,stroke:#388e3c,stroke-width:2px
    style F fill:#ffcdd2,stroke:#d32f2f,stroke-width:2px
    style G fill:#bbdefb,stroke:#1976d2,stroke-width:2px
```

---

## 📂 Struktur Project

Project ini terorganisasi dengan struktur folder yang modular, bersih, dan mengikuti standar Python modern:

```
MomentFlow/
├── assets/                    # Aset ikon dan pratinjau UI
│   ├── icon.ico               # Ikon window aplikasi (.ico)
│   ├── icon.png               # Ikon logo beresolusi tinggi (.png)
│   ├── placeholder.ico        # Ikon placeholder pratinjau (.ico)
│   └── placeholder.png        # Gambar placeholder saat awal/selesai (.png)
├── src/                       # Folder Source Code Utama
│   ├── main.py                # Implementasi UI CustomTkinter & State Management
│   └── file_manager.py        # Core Logic: Ekstraksi metadata EXIF & file operations
├── tests/                     # Folder Pengujian Unit (Unit Testing)
│   └── test_logic.py          # Script pengujian logika core file_manager
├── build_exe.py               # Script otomatisasi build compiler PyInstaller
├── gemini.md                  # Dokumentasi internal & context LLM
├── README.md                  # Dokumentasi utama aplikasi
└── requirements.txt           # File dependencies Python
```

---

## ⌨️ Keyboard Shortcuts

Untuk meningkatkan kecepatan kurasi media, gunakan tombol pintas keyboard di bawah ini tanpa perlu mengeklik mouse:

| Key Shortcut | Fungsi / Aksi | Deskripsi |
| :--- | :--- | :--- |
| <kbd>W</kbd> atau <kbd>↑</kbd> | **✅ Keep (Moments)** | Simpan ke folder `moments/YYYY-MM-DD/` |
| <kbd>S</kbd> atau <kbd>↓</kbd> | **❌ Trash (Sampah)** | Pindahkan ke folder `sampah/` |
| <kbd>A</kbd> atau <kbd>←</kbd> | **⬅️ Prev** | Kembali ke pratinjau media sebelumnya |
| <kbd>D</kbd> atau <kbd>→</kbd> | **Next ➡️** | Lewati & pratinjau media selanjutnya |
| <kbd>Spacebar</kbd> | **📂 Open File** | Membuka file secara eksternal (Play video / Zoom foto) |
| <kbd>Ctrl</kbd> + <kbd>Z</kbd> atau <kbd>Backspace</kbd> | **↩️ Undo** | Membatalkan aksi pemindahan terakhir secara instan |

---

## ⚙️ Instalasi & Persiapan

### Prasyarat
- Sistem Operasi: **Windows 10/11**
- Python: **Python 3.10 atau versi di atasnya**

### Langkah Setup
1. **Clone repository ini** atau ekstrak source code ke komputer Anda.
2. Buka terminal (PowerShell / Command Prompt) di direktori project.
3. Buat dan aktifkan virtual environment (sangat disarankan):
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```
4. Install seluruh dependencies yang dibutuhkan:
   ```bash
   pip install -r requirements.txt
   ```
5. Jalankan aplikasi:
   ```bash
   python src/main.py
   ```

---

## 📦 Build ke Executable (.exe)

Anda dapat mengompilasi aplikasi ini menjadi satu file executable mandiri (`.exe`) agar bisa dijalankan di komputer Windows tanpa memerlukan instalasi Python:

1. Pastikan seluruh dependensi telah terinstall di virtual environment Anda.
2. Jalankan script builder otomatis:
   ```bash
   python build_exe.py
   ```
3. Proses kompilasi akan berjalan menggunakan **PyInstaller**. Setelah selesai, silakan cek folder `dist/` di root directory.
4. Anda akan menemukan file **`MomentFlow.exe`** yang siap dijalankan dan dibagikan secara mandiri!

---

## 👤 Author
- **Hans** — *Creator & Developer*

---

<div align="center">
  <p><i>Crafted with ❤️ for seamless workflow optimization.</i></p>
</div>
