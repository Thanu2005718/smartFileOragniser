# core/archiver.py
import shutil
import zipfile
from datetime import datetime
from pathlib import Path
from loguru import logger

class Archiver:
    def __init__(self, archive_root: str, compress=True):
        self.archive_root = Path(archive_root)
        self.compress = compress
        self.archived_count = 0

    def get_archive_path(self, filepath: str) -> Path:
        """Generate year/month folder structure for archiving."""
        file = Path(filepath)
        mtime = datetime.fromtimestamp(file.stat().st_mtime)
        year = str(mtime.year)
        month = f"{mtime.month:02d}_{mtime.strftime('%B')}"
        return self.archive_root / year / month

    def archive_file(self, filepath: str) -> bool:
        """Archive a single file into year/month folder."""
        try:
            file = Path(filepath)
            dest_dir = self.get_archive_path(filepath)
            dest_dir.mkdir(parents=True, exist_ok=True)

            if self.compress:
                # Create zip file
                zip_path = dest_dir / f"{file.name}.zip"
                with zipfile.ZipFile(
                    zip_path, "w", zipfile.ZIP_DEFLATED
                ) as zf:
                    zf.write(file, file.name)
                file.unlink()  # Remove original
                logger.info(f"Compressed & archived: {file.name} → {dest_dir}")
            else:
                # Just move file
                dest_path = dest_dir / file.name
                shutil.move(str(file), str(dest_path))
                logger.info(f"Archived: {file.name} → {dest_dir}")

            self.archived_count += 1
            return True

        except Exception as e:
            logger.error(f"Error archiving {filepath}: {e}")
            return False

    def archive_old_files(self, source_dir: str, days_threshold: int = 180):
        """Archive files older than specified days."""
        source = Path(source_dir)
        cutoff = datetime.now().timestamp() - (days_threshold * 86400)
        archived = 0

        logger.info(
            f"Archiving files older than {days_threshold} days in {source}"
        )

        for file in source.rglob("*"):
            if file.is_file() and file.stat().st_mtime < cutoff:
                if self.archive_file(str(file)):
                    archived += 1

        logger.success(f"Archived {archived} old files!")
        return archived

    def get_archive_summary(self, source_dir: str, days_threshold: int = 180):
        """Preview which files would be archived without actually archiving."""
        source = Path(source_dir)
        cutoff = datetime.now().timestamp() - (days_threshold * 86400)
        files_to_archive = []

        for file in source.rglob("*"):
            if file.is_file() and file.stat().st_mtime < cutoff:
                files_to_archive.append({
                    "name": file.name,
                    "size": file.stat().st_size,
                    "last_modified": datetime.fromtimestamp(
                        file.stat().st_mtime
                    ).strftime("%Y-%m-%d"),
                    "archive_destination": str(
                        self.get_archive_path(str(file))
                    )
                })

        return files_to_archive