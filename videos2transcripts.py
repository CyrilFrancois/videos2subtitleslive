import os
import sys
import threading
import tkinter as tk
from tkinter import filedialog
import customtkinter as ctk
import whisper
from datetime import datetime

# Set appearance and theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class TranscriberApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("AI Video Transcriber")
        self.geometry("900x700")

        # Data storage
        self.folder_path = os.path.dirname(os.path.abspath(__file__))
        self.checkbox_vars = {}
        self.progress_bars = {}

        # --- UI Layout Config ---
        self.grid_rowconfigure(2, weight=2) # List area
        self.grid_rowconfigure(3, weight=1) # Log area
        self.grid_columnconfigure(0, weight=1)
        
        # 1. Top Section: Folder Selection
        self.top_frame = ctk.CTkFrame(self)
        self.top_frame.grid(row=0, column=0, padx=20, pady=10, sticky="ew")
        
        self.btn_select = ctk.CTkButton(self.top_frame, text="1. Select Folder", command=self.select_folder)
        self.btn_select.pack(pady=(10, 5))

        self.lbl_folder = ctk.CTkLabel(self.top_frame, text=f"Folder: {self.folder_path}", font=("Arial", 11))
        self.lbl_folder.pack(pady=5)

        # 2. Middle Section: Language Selection
        self.mid_frame = ctk.CTkFrame(self)
        self.mid_frame.grid(row=1, column=0, padx=20, pady=5, sticky="ew")
        
        self.lang_label = ctk.CTkLabel(self.mid_frame, text="2. Transcription Language:")
        self.lang_label.pack(side="left", padx=10, pady=10)
        
        self.lang_choice = ctk.CTkComboBox(self.mid_frame, values=["fr", "en", "es", "de", "it", "ja", "ko", "zh"])
        self.lang_choice.set("fr") # Default to French
        self.lang_choice.pack(side="left", padx=10)

        # 3. Content Section: Scrollable List
        self.scroll_frame = ctk.CTkScrollableFrame(self, label_text="3. Select Files to Process")
        self.scroll_frame.grid(row=2, column=0, padx=20, pady=10, sticky="nsew")

        # 4. Log Section: Real-time feedback
        self.log_textbox = ctk.CTkTextbox(self, height=150, font=("Courier New", 12))
        self.log_textbox.grid(row=3, column=0, padx=20, pady=10, sticky="nsew")
        self.log_textbox.configure(state="disabled") # Read-only initially
        self.log("System Ready. Select a folder to begin.")

        # 5. Bottom Section: Action Button
        self.btn_run = ctk.CTkButton(
            self, text="START TRANSCRIPTION", command=self.start_threads, 
            fg_color="#2ecc71", hover_color="#27ae60", font=("Arial", 14, "bold"), height=45
        )
        self.btn_run.grid(row=4, column=0, padx=20, pady=20, sticky="ew")

        # Initial scan of the script directory
        self.scan_folder(self.folder_path)

    def log(self, message):
        """Adds a timestamped message to the internal log window."""
        self.log_textbox.configure(state="normal")
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_textbox.insert("end", f"[{timestamp}] {message}\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def select_folder(self):
        selected = filedialog.askdirectory(initialdir=self.folder_path)
        if selected:
            self.folder_path = selected
            self.lbl_folder.configure(text=f"Folder: {self.folder_path}")
            self.scan_folder(selected)

    def scan_folder(self, path):
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()
        
        self.checkbox_vars = {}
        self.progress_bars = {}

        valid_ext = (".mp4", ".mkv", ".avi", ".mov", ".flv", ".webm")
        try:
            files = [f for f in os.listdir(path) if f.lower().endswith(valid_ext)]
            if not files:
                self.log(f"No video files found in: {path}")
                return

            for file in files:
                row = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
                row.pack(fill="x", pady=2, padx=5)
                
                var = tk.BooleanVar(value=True)
                self.checkbox_vars[file] = var
                
                cb = ctk.CTkCheckBox(row, text=file, variable=var)
                cb.pack(side="left", padx=5)
                
                pb = ctk.CTkProgressBar(row, width=150)
                pb.set(0)
                pb.pack(side="right", padx=10)
                self.progress_bars[file] = pb
            
            self.log(f"Found {len(files)} video files.")
        except Exception as e:
            self.log(f"Error scanning folder: {e}")

    def start_threads(self):
        selected_files = [f for f, var in self.checkbox_vars.items() if var.get()]
        if not selected_files:
            self.log("Error: No files selected!")
            return

        self.btn_run.configure(state="disabled", text="PROCESSING...")
        lang = self.lang_choice.get()
        
        thread = threading.Thread(target=self.process_videos, args=(selected_files, lang), daemon=True)
        thread.start()

    def process_videos(self, selected_files, lang):
        try:
            self.log("Loading Whisper Model (base)... this may take a moment.")
            model = whisper.load_model("base")
            self.log("Model loaded successfully.")
            
            for file_name in selected_files:
                input_path = os.path.join(self.folder_path, file_name)
                output_name = f"{os.path.splitext(file_name)[0]}_{lang}.srt"
                output_path = os.path.join(self.folder_path, output_name)

                self.log(f"Starting transcription: {file_name}")
                self.progress_bars[file_name].configure(mode="indeterminate")
                self.progress_bars[file_name].start()

                # Transcribe with verbose=True logic manually handled for logging
                result = model.transcribe(input_path, language=lang)
                
                with open(output_path, "w", encoding="utf-8") as srt:
                    for i, segment in enumerate(result['segments'], 1):
                        start = self.format_time(segment['start'])
                        end = self.format_time(segment['end'])
                        text = segment['text'].strip()
                        srt.write(f"{i}\n{start} --> {end}\n{text}\n\n")
                
                self.log(f"Finished! Saved as {output_name}")
                self.progress_bars[file_name].stop()
                self.progress_bars[file_name].configure(mode="determinate")
                self.progress_bars[file_name].set(1.0)
                
        except Exception as e:
            self.log(f"CRITICAL ERROR: {e}")
        finally:
            self.btn_run.configure(state="normal", text="START TRANSCRIPTION")
            self.log("All tasks completed.")

    def format_time(self, seconds):
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"

if __name__ == "__main__":
    app = TranscriberApp()
    app.mainloop()