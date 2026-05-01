# core/undo_manager.py
import json
import shutil
from pathlib import Path
from dataclasses import dataclass, asdict
from loguru import logger

@dataclass
class MoveOperation:
    source: str
    destination: str
    filename: str
    timestamp: str

class UndoManager:
    def __init__(self, history_file=".organizer_history.json"):
        self.history_file = history_file
        self.stack = self._load()

    def record(self, src: str, dest: str):
        """Record a file move operation."""
        from datetime import datetime
        operation = MoveOperation(
            source=src,
            destination=dest,
            filename=Path(src).name,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        self.stack.append(operation)
        self._save()
        logger.debug(f"Recorded move: {Path(src).name}")

    def undo_last(self):
        """Undo the last file move operation."""
        if not self.stack:
            logger.warning("Nothing to undo!")
            return None

        op = self.stack.pop()
        try:
            shutil.move(op.destination, op.source)
            self._save()
            logger.success(f"Undone: {op.filename} moved back!")
            return op
        except Exception as e:
            logger.error(f"Error undoing {op.filename}: {e}")
            return None

    def undo_all(self):
        """Undo all recorded file moves."""
        if not self.stack:
            logger.warning("Nothing to undo!")
            return 0

        count = 0
        while self.stack:
            result = self.undo_last()
            if result:
                count += 1

        logger.success(f"Undone {count} operations!")
        return count

    def get_history(self) -> list:
        """Get list of all recorded operations."""
        return [asdict(op) for op in self.stack]

    def clear_history(self):
        """Clear all recorded operations."""
        self.stack.clear()
        self._save()
        logger.info("History cleared!")

    def _save(self):
        """Save history to JSON file."""
        try:
            with open(self.history_file, "w") as f:
                json.dump(
                    [asdict(op) for op in self.stack], f, indent=2
                )
        except Exception as e:
            logger.error(f"Error saving history: {e}")

    def _load(self) -> list:
        """Load history from JSON file."""
        try:
            with open(self.history_file) as f:
                data = json.load(f)
                return [MoveOperation(**op) for op in data]
        except FileNotFoundError:
            return []
        except Exception as e:
            logger.error(f"Error loading history: {e}")
            return []