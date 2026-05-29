import os
import sys
import json
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image, ImageTk
import pillow_heif
import cv2
import file_manager
import ctypes

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

# Import for PDF Preview
try:
    import fitz  # PyMuPDF
    HAS_PYMUPDF = True
except ImportError:
    HAS_PYMUPDF = False

# Register HEIF opener
pillow_heif.register_heif_opener()

class MomentFlowApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Fix Taskbar Icon on Windows
        try:
            myappid = 'hans.momentflow.media.1.0'
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        except:
            pass

        self.title("MomentFlow - Media Sorter")
        self.geometry("1200x850")
        
        # Set Window Icon
        try:
            icon_file = resource_path("assets/icon.ico")
            if os.path.exists(icon_file):
                self.iconbitmap(icon_file)
        except:
            pass
        
        self.source_dir = ""
        self.target_dir = ""
        self.media_files = []
        self.current_index = -1
        self.start_x = 0
        self.history_stack = []
        self.config_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "config.json")
        
        self.setup_ui()
        self.bind_events()
        self.load_config()
        if self.source_dir:
            self.load_media_files()
        else:
            self.show_initial_state()

    def setup_ui(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Grid Layout: Sidebar (col 0) and Content (col 1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, rowspan=4, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(7, weight=1)
        
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="MomentFlow", font=ctk.CTkFont(size=22, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))
        
        self.filter_label = ctk.CTkLabel(self.sidebar_frame, text="Filter Mood:", font=ctk.CTkFont(size=14, weight="bold"))
        self.filter_label.grid(row=1, column=0, padx=20, pady=(20, 5), sticky="w")
        
        self.check_photo = ctk.CTkCheckBox(self.sidebar_frame, text="📷 Photos", command=self.load_media_files)
        self.check_photo.grid(row=2, column=0, padx=20, pady=10, sticky="w")
        self.check_photo.select()
        
        self.check_video = ctk.CTkCheckBox(self.sidebar_frame, text="🎬 Videos", command=self.load_media_files)
        self.check_video.grid(row=3, column=0, padx=20, pady=10, sticky="w")
        self.check_video.select()

        self.check_pdf = ctk.CTkCheckBox(self.sidebar_frame, text="📕 PDFs", command=self.load_media_files)
        self.check_pdf.grid(row=4, column=0, padx=20, pady=10, sticky="w")
        self.check_pdf.select()

        self.check_doc = ctk.CTkCheckBox(self.sidebar_frame, text="📄 Documents", command=self.load_media_files)
        self.check_doc.grid(row=5, column=0, padx=20, pady=10, sticky="w")
        self.check_doc.select()

        self.check_other = ctk.CTkCheckBox(self.sidebar_frame, text="📦 Others", command=self.load_media_files)
        self.check_other.grid(row=6, column=0, padx=20, pady=10, sticky="w")

        # Header
        self.header_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.header_frame.grid(row=0, column=1, padx=20, pady=10, sticky="ew")
        
        ctk.CTkButton(self.header_frame, text="1. Pilih Sumber", command=self.select_source_dir, width=140).pack(side="left", padx=5)
        ctk.CTkButton(self.header_frame, text="2. Pilih Tujuan", command=self.select_target_dir, fg_color="#607D8B", width=140).pack(side="left", padx=5)
        self.lbl_status = ctk.CTkLabel(self.header_frame, text="Silakan pilih folder sumber.")
        self.lbl_status.pack(side="left", padx=15)
        
        # Gearbox Button (Info)
        self.btn_info = ctk.CTkButton(self.header_frame, text="⚙️", width=40, fg_color="transparent", text_color="gray", hover_color="#333333", command=self.show_info)
        self.btn_info.pack(side="right", padx=5)

        # Preview Area
        self.preview_frame = ctk.CTkFrame(self, border_width=0, border_color="transparent")
        self.preview_frame.grid(row=1, column=1, padx=20, pady=10, sticky="nsew")
        
        self.lbl_media = ctk.CTkLabel(self.preview_frame, text="")
        self.lbl_media.pack(expand=True, fill="both")

        # Info
        self.info_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.info_frame.grid(row=2, column=1, padx=20, pady=0, sticky="ew")
        self.lbl_filename = ctk.CTkLabel(self.info_frame, text="File: -", font=("Arial", 14, "bold"))
        self.lbl_filename.pack(side="left", padx=20)
        self.lbl_counter = ctk.CTkLabel(self.info_frame, text="0 / 0", font=("Arial", 12))
        self.lbl_counter.pack(side="right", padx=20)

        # Actions
        self.action_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.action_frame.grid(row=3, column=1, padx=20, pady=20, sticky="ew")
        
        ctk.CTkButton(self.action_frame, text="⬅️ Prev", width=100, fg_color="gray", command=self.prev_media).pack(side="left", padx=5)
        self.btn_trash = ctk.CTkButton(self.action_frame, text="❌ Trash", fg_color="#d32f2f", height=50, font=("Arial", 16, "bold"), command=lambda: self.process_media("sampah"))
        self.btn_trash.pack(side="left", expand=True, padx=5)
        
        self.btn_play = ctk.CTkButton(self.action_frame, text="📂 Open File", fg_color="#1976D2", height=50, command=self.play_video)
        self.btn_play.pack(side="left", expand=True, padx=5)
        
        self.btn_keep = ctk.CTkButton(self.action_frame, text="✅ Keep", fg_color="#388e3c", height=50, font=("Arial", 16, "bold"), command=lambda: self.process_media("moments"))
        self.btn_keep.pack(side="left", expand=True, padx=5)
        ctk.CTkButton(self.action_frame, text="Next ➡️", width=100, fg_color="gray", command=self.next_media).pack(side="left", padx=5)

    def bind_events(self):
        self.bind("<Key-a>", lambda e: self.prev_media())
        self.bind("<Key-d>", lambda e: self.next_media())
        self.bind("<Key-w>", lambda e: self.process_media("moments"))
        self.bind("<Key-s>", lambda e: self.process_media("sampah"))
        self.bind("<space>", lambda e: self.play_video())
        self.bind("<Left>", lambda e: self.prev_media())
        self.bind("<Control-z>", lambda e: self.undo_action())
        self.bind("<Control-Z>", lambda e: self.undo_action())
        self.bind("<BackSpace>", lambda e: self.undo_action())
        self.bind("<Right>", lambda e: self.next_media())
        self.bind("<Up>", lambda e: self.process_media("moments"))
        self.bind("<Down>", lambda e: self.process_media("sampah"))
        self.lbl_media.bind("<Button-1>", self.on_drag_start)
        self.lbl_media.bind("<ButtonRelease-1>", self.on_drag_end)

    def on_drag_start(self, event):
        self.start_x = event.x

    def on_drag_end(self, event):
        delta_x = event.x - self.start_x
        if delta_x > 100: self.prev_media()
        elif delta_x < -100: self.next_media()

    def select_source_dir(self):
        path = filedialog.askdirectory()
        if path:
            self.source_dir = path
            self.load_media_files()
            self.save_config()

    def select_target_dir(self):
        path = filedialog.askdirectory()
        if path:
            self.target_dir = path
            self.save_config()

    def show_initial_state(self):
        # Tampilkan placeholder saat pertama kali buka
        self.update_idletasks()
        w, h = self.preview_frame.winfo_width()-40, self.preview_frame.winfo_height()-40
        if w < 100: w, h = 800, 500
        
        placeholder_file = resource_path("assets/placeholder.png")
        if os.path.exists(placeholder_file):
            img = Image.open(placeholder_file)
            img.thumbnail((w, h))
            photo = ImageTk.PhotoImage(img)
            self.lbl_media.configure(image=photo, text="MomentFlow\nReady to Sort your Memories", font=("Arial", 16), compound="top")
            self.lbl_media.image = photo
        else:
            self.lbl_media.configure(text="MomentFlow\nSilakan pilih folder untuk memulai.", font=("Arial", 18))

    def show_info(self):
        messagebox.showinfo("MomentFlow Info", 
            "Shortcuts:\n"
            "W / Up : Keep (Save to Moments)\n"
            "S / Down : Trash (Move to Sampah)\n"
            "A / Left : Previous\n"
            "D / Right : Next\n"
            "Space : Open File")

    def load_media_files(self):
        if not self.source_dir: return
        
        photo_ext = ('.jpg', '.jpeg', '.png', '.heic', '.webp', '.bmp')
        video_ext = ('.mp4', '.mov', '.avi', '.mkv', '.wmv')
        pdf_ext = ('.pdf')
        doc_ext = ('.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx', '.txt')
        
        try:
            all_files = [os.path.join(self.source_dir, f) for f in os.listdir(self.source_dir) 
                         if os.path.isfile(os.path.join(self.source_dir, f)) and not f.startswith('.')]
            
            filtered = []
            for f in all_files:
                ext = os.path.splitext(f)[1].lower()
                is_photo = ext in photo_ext
                is_video = ext in video_ext
                is_pdf = ext in pdf_ext
                is_doc = ext in doc_ext
                
                if self.check_photo.get() and is_photo:
                    filtered.append(f)
                elif self.check_video.get() and is_video:
                    filtered.append(f)
                elif self.check_pdf.get() and is_pdf:
                    filtered.append(f)
                elif self.check_doc.get() and is_doc:
                    filtered.append(f)
                elif self.check_other.get() and not (is_photo or is_video or is_pdf or is_doc):
                    filtered.append(f)
                    
            self.media_files = filtered
            self.lbl_status.configure(text=f"Ditemukan {len(filtered)} file.")
            
            if filtered:
                self.current_index = 0
                self.show_current_media()
            else:
                self.current_index = -1
                self.show_initial_state()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_current_media(self):
        if not (0 <= self.current_index < len(self.media_files)):
            self.lbl_media.configure(image=None, text="Selesai!")
            return

        file_path = self.media_files[self.current_index]
        self.lbl_filename.configure(text=f"File: {os.path.basename(file_path)}")
        self.lbl_counter.configure(text=f"{self.current_index + 1} / {len(self.media_files)}")
        
        ext = os.path.splitext(file_path)[1].lower()
        self.update_preview(file_path, ext)

    def update_preview(self, file_path, ext):
        self.update_idletasks()
        w, h = self.preview_frame.winfo_width()-40, self.preview_frame.winfo_height()-40
        if w < 100: w, h = 800, 500

        try:
            if ext in ('.jpg', '.jpeg', '.png', '.heic', '.webp', '.bmp'):
                img = Image.open(file_path)
                img.thumbnail((w, h))
                photo = ImageTk.PhotoImage(img)
                self.lbl_media.configure(image=photo, text="")
                self.lbl_media.image = photo
                self.btn_play.configure(text="🖼️ Open Photo (Space)")
            elif ext == '.pdf' and HAS_PYMUPDF:
                doc = fitz.open(file_path)
                page = doc.load_page(0)
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                img.thumbnail((w, h))
                photo = ImageTk.PhotoImage(img)
                self.lbl_media.configure(image=photo, text="")
                self.lbl_media.image = photo
                self.btn_play.configure(text="📕 Open PDF (Space)")
            elif ext in ('.mp4', '.mov', '.avi', '.mkv', '.wmv'):
                cap = cv2.VideoCapture(file_path)
                ret, frame = cap.read()
                cap.release()
                if ret:
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    img = Image.fromarray(frame)
                    img.thumbnail((w, h))
                    photo = ImageTk.PhotoImage(img)
                    self.lbl_media.configure(image=photo, text="")
                    self.lbl_media.image = photo
                else:
                    self.show_placeholder(file_path, ext, w, h, "🎬")
                self.btn_play.configure(text="▶️ Play Video (Space)")
            else:
                icon = "📄"
                if ext in ('.pdf'): icon = "📕"
                elif ext in ('.doc', '.docx'): icon = "📘"
                elif ext in ('.xls', '.xlsx'): icon = "📗"
                elif ext in ('.mp3', '.wav', '.flac'): icon = "🎵"
                self.show_placeholder(file_path, ext, w, h, icon)
                self.btn_play.configure(text=f"📂 Open {ext.upper()} (Space)")
        except:
            self.lbl_media.configure(image=None, text="Gagal memuat preview.")

    def show_placeholder(self, file_path, ext, w, h, icon):
        filename = os.path.basename(file_path)
        placeholder_file = resource_path("assets/placeholder.png")
        if os.path.exists(placeholder_file):
            try:
                img = Image.open(placeholder_file).convert("RGBA")
                img.thumbnail((300, 300))
                photo = ImageTk.PhotoImage(img)
                self.lbl_media.configure(image=photo, text=f"\n\n\n\n\n\n\n\n\n\n\n{icon} [{ext.upper()}]\n{filename}", compound="center")
                self.lbl_media.image = photo
                return
            except:
                pass
        self.lbl_media.configure(image=None, text=f"{icon} [{ext.upper()}]\n{filename}\n\n(No Preview Available)")

    def next_media(self):
        if self.current_index < len(self.media_files) - 1:
            self.current_index += 1
            self.show_current_media()

    def prev_media(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.show_current_media()

    def process_media(self, category):
        if not self.target_dir:
            messagebox.showwarning("Peringatan", "Pilih Folder Tujuan dulu!")
            return
        if not (0 <= self.current_index < len(self.media_files)): return
            
        file_path = self.media_files.pop(self.current_index)
        try:
            target_path = file_manager.move_file(file_path, self.target_dir, category)
            self.history_stack.append({
                "source_path": file_path,
                "target_path": target_path,
                "index": self.current_index
            })
            
            if category == "moments":
                self.flash_preview("#388e3c")
            else:
                self.flash_preview("#d32f2f")
                
            if self.current_index >= len(self.media_files):
                self.current_index = len(self.media_files) - 1
            self.show_current_media()
        except Exception as e:
            # Kembalikan file ke antrean jika pemindahan gagal
            self.media_files.insert(self.current_index, file_path)
            messagebox.showerror("Error", str(e))

    def play_video(self):
        if 0 <= self.current_index < len(self.media_files):
            os.startfile(self.media_files[self.current_index])

    def load_config(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r") as f:
                    config = json.load(f)
                    self.source_dir = config.get("source_dir", "")
                    self.target_dir = config.get("target_dir", "")
                    
                    if self.source_dir and os.path.exists(self.source_dir):
                        self.lbl_status.configure(text="Folder dimuat dari konfigurasi.")
                    if self.target_dir and not os.path.exists(self.target_dir):
                        self.target_dir = ""
            except:
                pass

    def save_config(self):
        try:
            with open(self.config_file, "w") as f:
                json.dump({
                    "source_dir": self.source_dir,
                    "target_dir": self.target_dir
                }, f)
        except:
            pass

    def flash_preview(self, color):
        self.preview_frame.configure(border_color=color, border_width=4)
        self.after(150, lambda: self.preview_frame.configure(border_color="transparent", border_width=0))

    def undo_action(self):
        if not self.history_stack:
            messagebox.showinfo("Undo Info", "Tidak ada aksi yang bisa di-undo.")
            return
            
        action = self.history_stack.pop()
        source_path = action["source_path"]
        target_path = action["target_path"]
        original_index = action["index"]
        
        try:
            if os.path.exists(target_path):
                # Kembalikan file ke folder asal
                os.makedirs(os.path.dirname(source_path), exist_ok=True)
                shutil.move(target_path, source_path)
                
                # Masukkan kembali ke antrean
                self.media_files.insert(original_index, source_path)
                self.current_index = original_index
                
                self.show_current_media()
                self.lbl_status.configure(text=f"Ditemukan {len(self.media_files)} file. (Undo sukses)")
            else:
                messagebox.showerror("Error", "File asal tidak ditemukan di folder tujuan untuk di-undo.")
        except Exception as e:
            messagebox.showerror("Error", f"Gagal melakukan undo: {str(e)}")

if __name__ == "__main__":
    app = MomentFlowApp()
    app.mainloop()
