# PROJECT CONTEXT: MOMENTFLOW

## 🎯 Overview
MomentFlow adalah alat bantu kurasi media (foto/video) untuk memisahkan file yang layak simpan ("moments") dan yang tidak ("sampah"). 

## 🏗️ Technical Architecture
- **Language:** Python 3.10+
- **GUI:** CustomTkinter (Modern Dark Theme)
- **Folder Structure:**
    - `src/`: Folder source code utama.
        - `src/main.py`: Menangani UI, state management, dan preview media.
        - `src/file_manager.py`: Core utility untuk metadata extraction dan file operations.
    - `assets/`: Folder menyimpan aset ikon dan gambar placeholder.
    - `tests/`: Folder untuk unit test/logic testing.
        - `tests/test_logic.py`: Script pengujian logika core.
    - `build_exe.py`: Script untuk packaging menggunakan PyInstaller.

## 🛠️ Key Logic: Metadata Extraction
- **Photos (.jpg, .png, .heic):** Menggunakan `exifread` dan fallback ke `Pillow` EXIF tags.
- **Videos (.mp4, .mov, etc):** Menggunakan `hachoir` untuk membaca `creation_date`.
- **PDFs (.pdf):** Menggunakan `PyMuPDF` (fitz) untuk pratinjau halaman pertama.
- **Fallback:** Menggunakan `os.path.getmtime` jika metadata tidak ditemukan.

## 📂 File Organization Strategy
- **Moments:** `[Target]/moments/[YYYY-MM-DD]/[filename]`
- **Sampah:** `[Target]/sampah/[filename]`
- **Conflict Resolution:** Menggunakan suffix `(n)` jika file dengan nama yang sama sudah ada di folder tujuan.

## 🚀 Known Constraints & Plans
- 8GB RAM limit di mesin Hans: Processing media dilakukan secara sequential, preview di-thumbnail untuk hemat memory.
- Mendukung HEIF untuk iPhone workflow.
- Preview video hanya menampilkan frame pertama (menggunakan OpenCV).
