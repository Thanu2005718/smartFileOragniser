# gui/app.py
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox
from pathlib import Path
from loguru import logger
import json
import sys

sys.path.append(str(Path(__file__).parent.parent))

from core.organizer import FileOrganizer
from core.watcher import FolderWatcher
from core.duplicate_handler import DuplicateHandler
from core.archiver import Archiver
from core.undo_manager import UndoManager
from utils.logger import setup_logger
from utils.scheduler import FileScheduler
from utils.email_reports import EmailReporter
from ml.classifier import MLFileClassifier

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class SmartFileOrganizerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("🗂️ Smart File Organizer")
        self.geometry("1100x750")
        self.resizable(True, True)

        # Core components
        self.organizer = None
        self.watcher = None
        self.undo_manager = UndoManager()
        self.scheduler = FileScheduler()
        self.ml_classifier = None
        self.selected_folder = None
        self.is_watching = False
        self.is_dark_mode = True
        self.use_ml = False

        # Stats
        self.total_files_organized = 0
        self.total_duplicates_removed = 0
        self.total_space_saved = 0

        setup_logger()
        self.build_ui()

    def build_ui(self):
        """Build the main UI layout."""

        # ── Top Bar ──
        self.top_frame = ctk.CTkFrame(self)
        self.top_frame.pack(fill="x", padx=20, pady=10)

        self.title_label = ctk.CTkLabel(
            self.top_frame,
            text="🗂️ Smart File Organizer",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.title_label.pack(side="left", padx=15, pady=10)

        # Theme toggle
        self.theme_btn = ctk.CTkButton(
            self.top_frame,
            text="☀️ Light Mode",
            command=self.toggle_theme,
            width=130,
            fg_color="gray"
        )
        self.theme_btn.pack(side="right", padx=5, pady=10)

        # ML toggle
        self.ml_btn = ctk.CTkButton(
            self.top_frame,
            text="🤖 ML: OFF",
            command=self.toggle_ml,
            width=120,
            fg_color="gray"
        )
        self.ml_btn.pack(side="right", padx=5, pady=10)

        # ── Folder Selection ──
        self.folder_frame = ctk.CTkFrame(self)
        self.folder_frame.pack(fill="x", padx=20, pady=5)

        self.folder_label = ctk.CTkLabel(
            self.folder_frame,
            text="📂 No folder selected",
            font=ctk.CTkFont(size=13)
        )
        self.folder_label.pack(side="left", padx=15, pady=10)

        self.browse_btn = ctk.CTkButton(
            self.folder_frame,
            text="📁 Browse Folder",
            command=self.select_folder,
            width=150
        )
        self.browse_btn.pack(side="right", padx=15, pady=10)

        # ── Main Buttons ──
        self.btn_frame = ctk.CTkFrame(self)
        self.btn_frame.pack(fill="x", padx=20, pady=5)

        self.organize_btn = ctk.CTkButton(
            self.btn_frame,
            text="▶ Organize Now",
            command=self.start_organizing,
            fg_color="green",
            width=150
        )
        self.organize_btn.pack(side="left", padx=8, pady=10)

        self.watch_btn = ctk.CTkButton(
            self.btn_frame,
            text="👀 Start Watching",
            command=self.toggle_watching,
            fg_color="blue",
            width=150
        )
        self.watch_btn.pack(side="left", padx=8, pady=10)

        self.duplicate_btn = ctk.CTkButton(
            self.btn_frame,
            text="🔍 Find Duplicates",
            command=self.find_duplicates,
            fg_color="orange",
            width=150
        )
        self.duplicate_btn.pack(side="left", padx=8, pady=10)

        self.undo_btn = ctk.CTkButton(
            self.btn_frame,
            text="↩ Undo Last",
            command=self.undo_last,
            fg_color="gray",
            width=130
        )
        self.undo_btn.pack(side="left", padx=8, pady=10)

        self.schedule_btn = ctk.CTkButton(
            self.btn_frame,
            text="⏰ Schedule",
            command=self.open_schedule_window,
            fg_color="purple",
            width=120
        )
        self.schedule_btn.pack(side="left", padx=8, pady=10)

        self.email_btn = ctk.CTkButton(
            self.btn_frame,
            text="📧 Email Report",
            command=self.open_email_window,
            fg_color="teal",
            width=130
        )
        self.email_btn.pack(side="left", padx=8, pady=10)

        # ── Progress Bar ──
        self.progress_frame = ctk.CTkFrame(self)
        self.progress_frame.pack(fill="x", padx=20, pady=5)

        self.progress_label = ctk.CTkLabel(
            self.progress_frame,
            text="Ready",
            font=ctk.CTkFont(size=12)
        )
        self.progress_label.pack(pady=5)

        self.progress_bar = ctk.CTkProgressBar(self.progress_frame)
        self.progress_bar.pack(fill="x", padx=15, pady=5)
        self.progress_bar.set(0)

        # ── Stats Dashboard ──
        self.stats_frame = ctk.CTkFrame(self)
        self.stats_frame.pack(fill="x", padx=20, pady=5)

        self.stats_title = ctk.CTkLabel(
            self.stats_frame,
            text="📊 Statistics Dashboard",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.stats_title.pack(pady=5)

        self.stats_boxes_frame = ctk.CTkFrame(self.stats_frame)
        self.stats_boxes_frame.pack(fill="x", padx=10, pady=5)

        # Files Organized
        self.files_box = ctk.CTkFrame(
            self.stats_boxes_frame, fg_color="green"
        )
        self.files_box.pack(side="left", expand=True, fill="x", padx=5)
        ctk.CTkLabel(
            self.files_box,
            text="📦 Files Organized",
            font=ctk.CTkFont(size=11)
        ).pack(pady=2)
        self.files_count_label = ctk.CTkLabel(
            self.files_box,
            text="0",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.files_count_label.pack(pady=2)

        # Duplicates Removed
        self.dup_box = ctk.CTkFrame(
            self.stats_boxes_frame, fg_color="orange"
        )
        self.dup_box.pack(side="left", expand=True, fill="x", padx=5)
        ctk.CTkLabel(
            self.dup_box,
            text="🗑️ Duplicates Removed",
            font=ctk.CTkFont(size=11)
        ).pack(pady=2)
        self.dup_count_label = ctk.CTkLabel(
            self.dup_box,
            text="0",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.dup_count_label.pack(pady=2)

        # Space Saved
        self.space_box = ctk.CTkFrame(
            self.stats_boxes_frame, fg_color="purple"
        )
        self.space_box.pack(side="left", expand=True, fill="x", padx=5)
        ctk.CTkLabel(
            self.space_box,
            text="💾 Space Saved",
            font=ctk.CTkFont(size=11)
        ).pack(pady=2)
        self.space_count_label = ctk.CTkLabel(
            self.space_box,
            text="0 KB",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        self.space_count_label.pack(pady=2)

        # Current Folder
        self.folder_box = ctk.CTkFrame(
            self.stats_boxes_frame, fg_color="blue"
        )
        self.folder_box.pack(side="left", expand=True, fill="x", padx=5)
        ctk.CTkLabel(
            self.folder_box,
            text="📁 Current Folder",
            font=ctk.CTkFont(size=11)
        ).pack(pady=2)
        self.folder_count_label = ctk.CTkLabel(
            self.folder_box,
            text="None",
            font=ctk.CTkFont(size=11, weight="bold")
        )
        self.folder_count_label.pack(pady=2)

        # ── Log Box ──
        self.log_label = ctk.CTkLabel(
            self,
            text="📋 Activity Log",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.log_label.pack(pady=5)

        self.log_box = ctk.CTkTextbox(
            self, height=160,
            font=ctk.CTkFont(size=12)
        )
        self.log_box.pack(fill="both", expand=True, padx=20, pady=5)

        # ── Bottom Buttons ──
        self.bottom_frame = ctk.CTkFrame(self)
        self.bottom_frame.pack(fill="x", padx=20, pady=10)

        self.clear_btn = ctk.CTkButton(
            self.bottom_frame,
            text="🗑️ Clear Log",
            command=self.clear_log,
            fg_color="red",
            width=120
        )
        self.clear_btn.pack(side="left", padx=10)

        self.archive_btn = ctk.CTkButton(
            self.bottom_frame,
            text="📦 Archive Old Files",
            command=self.archive_old_files,
            fg_color="brown",
            width=160
        )
        self.archive_btn.pack(side="left", padx=10)

        self.refresh_btn = ctk.CTkButton(
            self.bottom_frame,
            text="🔄 Refresh Stats",
            command=self.refresh_stats,
            fg_color="teal",
            width=140
        )
        self.refresh_btn.pack(side="left", padx=10)

    # ── Feature Methods ──

    def toggle_theme(self):
        """Toggle dark/light mode."""
        if self.is_dark_mode:
            ctk.set_appearance_mode("light")
            self.theme_btn.configure(text="🌙 Dark Mode")
            self.is_dark_mode = False
            self.log("☀️ Switched to Light Mode!")
        else:
            ctk.set_appearance_mode("dark")
            self.theme_btn.configure(text="☀️ Light Mode")
            self.is_dark_mode = True
            self.log("🌙 Switched to Dark Mode!")

    def toggle_ml(self):
        """Toggle ML classification on/off."""
        if not self.use_ml:
            self.log("🤖 Loading ML classifier...")
            thread = threading.Thread(target=self.load_ml)
            thread.daemon = True
            thread.start()
        else:
            self.use_ml = False
            self.ml_classifier = None
            self.ml_btn.configure(
                text="🤖 ML: OFF", fg_color="gray"
            )
            self.log("🤖 ML Classification disabled!")

    def load_ml(self):
        """Load ML classifier in background."""
        try:
            self.ml_classifier = MLFileClassifier()
            self.use_ml = True
            self.ml_btn.configure(
                text="🤖 ML: ON", fg_color="green"
            )
            self.log("✅ ML Classifier loaded and ready!")
        except Exception as e:
            self.log(f"❌ ML Error: {e}")

    def select_folder(self):
        """Open folder browser."""
        folder = filedialog.askdirectory(
            title="Select Folder to Organize"
        )
        if folder:
            self.selected_folder = folder
            folder_name = Path(folder).name
            self.folder_label.configure(text=f"📂 {folder}")
            self.organizer = FileOrganizer(folder)
            self.watcher = FolderWatcher(self.organizer)
            self.folder_count_label.configure(text=folder_name)
            self.log(f"✅ Selected folder: {folder}")

    def start_organizing(self):
        """Start organizing in separate thread."""
        if not self.selected_folder:
            messagebox.showwarning(
                "No Folder", "Please select a folder first!"
            )
            return
        thread = threading.Thread(target=self.organize_files)
        thread.daemon = True
        thread.start()

    def organize_files(self):
        """Organize files with optional ML."""
        try:
            self.progress_label.configure(text="Organizing files...")
            self.progress_bar.set(0)
            self.log("🚀 Starting organization...")

            files = list(Path(self.selected_folder).iterdir())
            files = [f for f in files if f.is_file()]
            total = len(files)

            if total == 0:
                self.log("⚠️ No files found!")
                self.progress_bar.set(0)
                self.progress_label.configure(text="No files found")
                return

            for i, file in enumerate(files):
                # Use ML or normal organizer
                if self.use_ml and self.ml_classifier:
                    category = self.ml_classifier.predict(str(file))
                    dest_dir = Path(self.selected_folder) / category
                    dest_dir.mkdir(exist_ok=True)
                    import shutil
                    dest = dest_dir / file.name
                    if not dest.exists():
                        shutil.move(str(file), str(dest))
                    self.log(f"🤖 ML: {file.name} → {category}/")
                else:
                    self.organizer.organize_file(str(file))
                    self.log(f"📦 Moved: {file.name}")

                progress = (i + 1) / total
                self.progress_bar.set(progress)
                self.progress_label.configure(
                    text=f"Organizing: {file.name}"
                )
                self.total_files_organized += 1
                self.files_count_label.configure(
                    text=str(self.total_files_organized)
                )

            self.progress_label.configure(
                text="✅ Organization Complete!"
            )
            self.progress_bar.set(1.0)
            self.log(f"✅ Done! {total} files organized!")

        except Exception as e:
            self.log(f"❌ Error: {e}")
            logger.error(f"Error: {e}")

    def toggle_watching(self):
        """Start/stop folder watching."""
        if not self.selected_folder:
            messagebox.showwarning(
                "No Folder", "Please select a folder first!"
            )
            return

        if not self.is_watching:
            self.watcher.start(self.selected_folder)
            self.is_watching = True
            self.watch_btn.configure(
                text="⏹ Stop Watching", fg_color="red"
            )
            self.log(f"👀 Watching: {self.selected_folder}")
        else:
            self.watcher.stop()
            self.is_watching = False
            self.watch_btn.configure(
                text="👀 Start Watching", fg_color="blue"
            )
            self.log("⏹ Stopped watching!")

    def find_duplicates(self):
        """Find and remove duplicates."""
        if not self.selected_folder:
            messagebox.showwarning(
                "No Folder", "Please select a folder first!"
            )
            return

        self.log("🔍 Scanning for duplicates...")
        handler = DuplicateHandler()
        summary = handler.get_duplicate_summary(self.selected_folder)

        total_files = summary["total_duplicate_files"]
        wasted_space = summary["wasted_space_bytes"] / 1024

        self.log(f"🔍 Duplicate files: {total_files}")
        self.log(f"💾 Wasted space: {wasted_space:.2f} KB")

        if total_files > 0:
            confirm = messagebox.askyesno(
                "Duplicates Found",
                f"Found {total_files} duplicate files!\n"
                f"Wasted space: {wasted_space:.2f} KB\n\n"
                f"Remove them?"
            )
            if confirm:
                duplicates = handler.scan_duplicates(
                    self.selected_folder
                )
                removed = handler.resolve_duplicates(duplicates)
                self.total_duplicates_removed += removed
                self.total_space_saved += wasted_space
                self.dup_count_label.configure(
                    text=str(self.total_duplicates_removed)
                )
                self.space_count_label.configure(
                    text=f"{self.total_space_saved:.1f} KB"
                )
                self.log(f"✅ Removed {removed} duplicates!")
        else:
            messagebox.showinfo(
                "No Duplicates", "No duplicates found! 🎉"
            )

    def open_schedule_window(self):
        """Open scheduling window."""
        if not self.selected_folder:
            messagebox.showwarning(
                "No Folder", "Please select a folder first!"
            )
            return

        # Create popup window
        win = ctk.CTkToplevel(self)
        win.title("⏰ Schedule Auto-Organization")
        win.geometry("400x350")
        win.grab_set()

        ctk.CTkLabel(
            win,
            text="⏰ Schedule Auto-Organization",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=15)

        # Daily schedule
        ctk.CTkLabel(
            win, text="Daily Schedule Time:",
            font=ctk.CTkFont(size=13)
        ).pack(pady=5)

        time_frame = ctk.CTkFrame(win)
        time_frame.pack(pady=5)

        ctk.CTkLabel(time_frame, text="Hour (0-23):").pack(
            side="left", padx=5
        )
        hour_entry = ctk.CTkEntry(time_frame, width=60)
        hour_entry.insert(0, "9")
        hour_entry.pack(side="left", padx=5)

        ctk.CTkLabel(time_frame, text="Minute (0-59):").pack(
            side="left", padx=5
        )
        minute_entry = ctk.CTkEntry(time_frame, width=60)
        minute_entry.insert(0, "0")
        minute_entry.pack(side="left", padx=5)

        # Interval schedule
        ctk.CTkLabel(
            win, text="Or run every X hours:",
            font=ctk.CTkFont(size=13)
        ).pack(pady=10)

        interval_frame = ctk.CTkFrame(win)
        interval_frame.pack(pady=5)

        ctk.CTkLabel(interval_frame, text="Every:").pack(
            side="left", padx=5
        )
        interval_entry = ctk.CTkEntry(interval_frame, width=60)
        interval_entry.insert(0, "1")
        interval_entry.pack(side="left", padx=5)
        ctk.CTkLabel(interval_frame, text="hour(s)").pack(
            side="left", padx=5
        )

        # Buttons
        def set_daily():
            try:
                hour = int(hour_entry.get())
                minute = int(minute_entry.get())
                self.scheduler.add_daily_job(
                    self.organizer, hour, minute
                )
                self.log(
                    f"⏰ Daily schedule set at "
                    f"{hour:02d}:{minute:02d}!"
                )
                win.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        def set_interval():
            try:
                hours = int(interval_entry.get())
                self.scheduler.add_interval_job(
                    self.organizer, hours
                )
                self.log(
                    f"⏰ Interval schedule set every {hours} hour(s)!"
                )
                win.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ctk.CTkButton(
            win,
            text="✅ Set Daily Schedule",
            command=set_daily,
            fg_color="green"
        ).pack(pady=8)

        ctk.CTkButton(
            win,
            text="✅ Set Interval Schedule",
            command=set_interval,
            fg_color="blue"
        ).pack(pady=8)

    def open_email_window(self):
        """Open email report window."""
        win = ctk.CTkToplevel(self)
        win.title("📧 Email Report")
        win.geometry("450x400")
        win.grab_set()

        ctk.CTkLabel(
            win,
            text="📧 Send Organization Report",
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(pady=15)

        # Email fields
        fields = [
            ("Your Gmail:", "sender@gmail.com"),
            ("App Password:", ""),
            ("Send Report To:", "receiver@gmail.com"),
        ]

        entries = []
        for label, placeholder in fields:
            ctk.CTkLabel(
                win, text=label,
                font=ctk.CTkFont(size=13)
            ).pack(pady=3)
            entry = ctk.CTkEntry(win, width=300)
            entry.insert(0, placeholder)
            entry.pack(pady=3)
            entries.append(entry)

        def send_report():
            try:
                sender = entries[0].get()
                password = entries[1].get()
                receiver = entries[2].get()

                reporter = EmailReporter(sender, password)
                success = reporter.send_report(
                    receiver_email=receiver,
                    files_organized=self.total_files_organized,
                    duplicates_removed=self.total_duplicates_removed,
                    space_saved=self.total_space_saved,
                    folder_path=self.selected_folder or "N/A"
                )

                if success:
                    messagebox.showinfo(
                        "Success", "Report sent successfully! 📧"
                    )
                    self.log(f"📧 Report sent to {receiver}!")
                    win.destroy()
                else:
                    messagebox.showerror(
                        "Error", "Failed to send email!"
                    )
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ctk.CTkButton(
            win,
            text="📧 Send Report",
            command=send_report,
            fg_color="teal"
        ).pack(pady=15)

        ctk.CTkLabel(
            win,
            text="⚠️ Use Gmail App Password\n"
                 "(Not your regular password)",
            font=ctk.CTkFont(size=11),
            text_color="orange"
        ).pack(pady=5)

    def archive_old_files(self):
        """Archive old files."""
        if not self.selected_folder:
            messagebox.showwarning(
                "No Folder", "Please select a folder first!"
            )
            return

        confirm = messagebox.askyesno(
            "Archive Old Files",
            "Archive files older than 180 days?\n"
            "They will be compressed and moved."
        )
        if confirm:
            archive_path = str(
                Path(self.selected_folder) / "Archives"
            )
            archiver = Archiver(archive_path, compress=True)
            archived = archiver.archive_old_files(
                self.selected_folder, days_threshold=180
            )
            self.log(f"📦 Archived {archived} old files!")

    def undo_last(self):
        """Undo last operation."""
        result = self.undo_manager.undo_last()
        if result:
            self.log(f"↩ Undone: {result.filename}")
            if self.total_files_organized > 0:
                self.total_files_organized -= 1
                self.files_count_label.configure(
                    text=str(self.total_files_organized)
                )
        else:
            self.log("⚠️ Nothing to undo!")

    def refresh_stats(self):
        """Refresh statistics."""
        if self.selected_folder:
            folder = Path(self.selected_folder)
            total = sum(
                1 for f in folder.rglob("*") if f.is_file()
            )
            self.log(f"🔄 Stats refreshed! Total files: {total}")

    def log(self, message: str):
        """Add timestamped message to log."""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_box.configure(state="normal")
        self.log_box.insert("end", f"[{timestamp}] {message}\n")
        self.log_box.configure(state="disabled")
        self.log_box.see("end")

    def clear_log(self):
        """Clear log box."""
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")

def run_app():
    app = SmartFileOrganizerApp()
    app.mainloop()

if __name__ == "__main__":
    run_app()