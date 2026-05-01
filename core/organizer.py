# core/organizer.py
import os
import shutil
from pathlib import Path
from loguru import logger

# File categories and their extensions
FILE_CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico"],
    "Videos": [".mp4", ".avi", ".mov", ".mkv", ".flv", ".wmv", ".mpeg"],
    "Audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".wma", ".m4a"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".xls", ".xlsx", ".ppt", ".pptx"],
    "Archives": [".zip", ".rar", ".tar", ".gz", ".7z", ".bz2"],
    "Code": [".py", ".js", ".html", ".css", ".java", ".cpp", ".c", ".json"],
    "Executables": [".exe", ".msi", ".bat", ".sh"],
    "Miscellaneous": []
}

class FileOrganizer:
    def __init__(self, source_dir: str):
        self.source_dir = Path(source_dir)
        self.moved_files = []  # Track moved files for undo

    def get_category(self, file_extension: str) -> str:
        """Find which category a file belongs to based on extension."""
        for category, extensions in FILE_CATEGORIES.items():
            if file_extension.lower() in extensions:
                return category
        return "Miscellaneous"

    def organize(self):
        """Organize all files in the source directory."""
        logger.info(f"Starting organization of: {self.source_dir}")

        # Get all files in source directory
        files = [f for f in self.source_dir.iterdir() if f.is_file()]

        if not files:
            logger.warning("No files found in the directory!")
            return

        for file in files:
            self.organize_file(str(file))

        logger.success(f"Organization complete! {len(files)} files organized.")

    def organize_file(self, filepath: str):
        """Organize a single file into the correct category folder."""
        file = Path(filepath)

        # Skip hidden files
        if file.name.startswith("."):
            return

        # Get file category
        category = self.get_category(file.suffix)

        # Create category folder if it doesn't exist
        dest_dir = self.source_dir / category
        dest_dir.mkdir(exist_ok=True)

        # Move file to category folder
        dest_path = dest_dir / file.name

        # Handle duplicate filenames
        if dest_path.exists():
            base = file.stem
            ext = file.suffix
            counter = 1
            while dest_path.exists():
                dest_path = dest_dir / f"{base}_{counter}{ext}"
                counter += 1

        shutil.move(str(file), str(dest_path))
        self.moved_files.append((str(dest_path), str(file)))
        logger.info(f"Moved: {file.name} → {category}/")

    def undo_last(self):
        """Undo the last file move."""
        if not self.moved_files:
            logger.warning("Nothing to undo!")
            return

        dest, src = self.moved_files.pop()
        shutil.move(dest, src)
        logger.info(f"Undone: {Path(dest).name} moved back!")

    def undo_all(self):
        """Undo all file moves."""
        while self.moved_files:
            self.undo_last()
        logger.success("All moves undone!")