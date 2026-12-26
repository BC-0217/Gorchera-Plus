"""Windowed entry point, packaged separately from the stdio executable."""
from pathlib import Path
import sys

if not getattr(sys, "frozen", False):
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from gplus.manager_ui import main

if __name__ == "__main__":
    main()
