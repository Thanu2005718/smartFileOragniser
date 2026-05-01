# core/categorizer.py
import mimetypes
from pathlib import Path
from loguru import logger

MIME_CATEGORIES = {
    "image/jpeg": "Images",
    "image/png": "Images",
    "image/gif": "Images",
    "image/webp": "Images",
    "image/svg+xml": "Images",
    "image/bmp": "Images",
    "video/mp4": "Videos",
    "video/x-msvideo": "Videos",
    "video/quicktime": "Videos",
    "video/x-matroska": "Videos",
    "video/x-ms-wmv": "Videos",
    "audio/mpeg": "Audio",
    "audio/wav": "Audio",
    "audio/flac": "Audio",
    "audio/aac": "Audio",
    "audio/ogg": "Audio",
    "application/pdf": "Documents",
    "application/msword": "Documents",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document": "Documents",
    "application/vnd.ms-excel": "Documents",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": "Documents",
    "text/plain": "Documents",
    "application/zip": "Archives",
    "application/x-rar-compressed": "Archives",
    "application/x-tar": "Archives",
    "application/gzip": "Archives",
    "application/x-7z-compressed": "Archives",
    "text/x-python": "Code",
    "text/javascript": "Code",
    "text/html": "Code",
    "text/css": "Code",
    "application/json": "Code",
}

class FileCategorizer:
    def __init__(self):
        mimetypes.init()

    def get_mime_type(self, filepath: str) -> str:
        mime_type, _ = mimetypes.guess_type(filepath)
        return mime_type or "unknown"

    def get_category(self, filepath: str) -> str:
        mime_type = self.get_mime_type(filepath)
        category = MIME_CATEGORIES.get(mime_type, None)
        if category:
            logger.debug(f"MIME detected: {mime_type} → {category}")
            return category
        ext = Path(filepath).suffix.lower()
        return self.get_category_by_extension(ext)

    def get_category_by_extension(self, extension: str) -> str:
        extension_map = {
            ".jpg": "Images", ".jpeg": "Images", ".png": "Images",
            ".gif": "Images", ".bmp": "Images", ".svg": "Images",
            ".mp4": "Videos", ".avi": "Videos", ".mov": "Videos",
            ".mkv": "Videos", ".flv": "Videos", ".wmv": "Videos",
            ".mp3": "Audio", ".wav": "Audio", ".flac": "Audio",
            ".aac": "Audio", ".ogg": "Audio", ".wma": "Audio",
            ".pdf": "Documents", ".doc": "Documents", ".docx": "Documents",
            ".txt": "Documents", ".xls": "Documents", ".xlsx": "Documents",
            ".ppt": "Documents", ".pptx": "Documents",
            ".zip": "Archives", ".rar": "Archives", ".tar": "Archives",
            ".gz": "Archives", ".7z": "Archives",
            ".py": "Code", ".js": "Code", ".html": "Code",
            ".css": "Code", ".java": "Code", ".cpp": "Code",
            ".json": "Code", ".xml": "Code",
            ".exe": "Executables", ".msi": "Executables",
            ".bat": "Executables", ".sh": "Executables",
        }
        return extension_map.get(extension, "Miscellaneous")

    def categorize_files(self, directory: str) -> dict:
        categorized = {}
        for file in Path(directory).iterdir():
            if file.is_file():
                category = self.get_category(str(file))
                if category not in categorized:
                    categorized[category] = []
                categorized[category].append(file.name)
                logger.info(f"{file.name} → {category}")
        return categorized