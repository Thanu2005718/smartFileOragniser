# main.py
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent))

from utils.logger import setup_logger
from gui.app import run_app

def main():
    # Setup logger first
    setup_logger()
    
    # Launch the GUI application
    run_app()

if __name__ == "__main__":
    main()