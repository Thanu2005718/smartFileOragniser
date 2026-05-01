# core/duplicate_handler.py
import hashlib
from pathlib import Path
from collections import defaultdict
from loguru import logger

class DuplicateHandler:
    def __init__(self, strategy="keep_newest"):
        # strategy options: keep_newest, keep_oldest, keep_largest
        self.strategy = strategy
        self.hash_map = defaultdict(list)

    def get_file_hash(self, filepath: str) -> str:
        """Generate MD5 hash of a file to detect duplicates."""
        h = hashlib.md5()
        try:
            with open(filepath, "rb") as f:
                for chunk in iter(lambda: f.read(8192), b""):
                    h.update(chunk)
            return h.hexdigest()
        except Exception as e:
            logger.error(f"Error hashing {filepath}: {e}")
            return None

    def scan_duplicates(self, directory: str) -> dict:
        """Scan directory and find all duplicate files."""
        self.hash_map.clear()
        directory = Path(directory)

        logger.info(f"Scanning for duplicates in: {directory}")

        for file in directory.rglob("*"):
            if file.is_file():
                file_hash = self.get_file_hash(str(file))
                if file_hash:
                    self.hash_map[file_hash].append(file)

        # Return only duplicates (more than 1 file with same hash)
        duplicates = {
            h: files for h, files in self.hash_map.items()
            if len(files) > 1
        }

        logger.info(f"Found {len(duplicates)} duplicate groups!")
        return duplicates

    def resolve_duplicates(self, duplicates: dict) -> int:
        """Remove duplicate files based on strategy."""
        removed_count = 0

        for file_hash, files in duplicates.items():
            # Sort files based on strategy
            if self.strategy == "keep_newest":
                files.sort(key=lambda f: f.stat().st_mtime, reverse=True)
            elif self.strategy == "keep_oldest":
                files.sort(key=lambda f: f.stat().st_mtime, reverse=False)
            elif self.strategy == "keep_largest":
                files.sort(key=lambda f: f.stat().st_size, reverse=True)

            # Keep first file, delete rest
            keep = files[0]
            duplicates_to_remove = files[1:]

            logger.info(f"Keeping: {keep.name}")

            for duplicate in duplicates_to_remove:
                try:
                    duplicate.unlink()
                    removed_count += 1
                    logger.info(f"Removed duplicate: {duplicate.name}")
                except Exception as e:
                    logger.error(f"Error removing {duplicate.name}: {e}")

        logger.success(f"Removed {removed_count} duplicate files!")
        return removed_count

    def get_duplicate_summary(self, directory: str) -> dict:
        """Get a summary of duplicates without removing them."""
        duplicates = self.scan_duplicates(directory)
        summary = {
            "total_duplicate_groups": len(duplicates),
            "total_duplicate_files": sum(
                len(files) - 1 for files in duplicates.values()
            ),
            "wasted_space_bytes": sum(
                sum(f.stat().st_size for f in files[1:])
                for files in duplicates.values()
            ),
            "details": {
                h: [str(f) for f in files]
                for h, files in duplicates.items()
            }
        }
        return summary