# core/watcher.py
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
from loguru import logger

class FileHandler(FileSystemEventHandler):
    def __init__(self, organizer):
        self.organizer = organizer
        super().__init__()

    def on_created(self, event):
        """Called when a new file is created in the folder."""
        if not event.is_directory:
            # Wait a moment for file to finish copying
            time.sleep(1)
            logger.info(f"New file detected: {event.src_path}")
            self.organizer.organize_file(event.src_path)

    def on_moved(self, event):
        """Called when a file is moved into the folder."""
        if not event.is_directory:
            time.sleep(1)
            logger.info(f"File moved in: {event.dest_path}")
            self.organizer.organize_file(event.dest_path)

class FolderWatcher:
    def __init__(self, organizer):
        self.organizer = organizer
        self.observer = Observer()
        self.is_running = False

    def start(self, path: str):
        """Start watching a folder for new files."""
        if self.is_running:
            logger.warning("Watcher is already running!")
            return

        event_handler = FileHandler(self.organizer)
        self.observer.schedule(event_handler, path, recursive=False)
        self.observer.start()
        self.is_running = True
        logger.success(f"👀 Watching folder: {path}")

    def stop(self):
        """Stop watching the folder."""
        if self.is_running:
            self.observer.stop()
            self.observer.join()
            self.is_running = False
            logger.info("Watcher stopped!")

    def is_alive(self) -> bool:
        """Check if watcher is running."""
        return self.observer.is_alive()