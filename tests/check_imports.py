import sys
import os

# Simulate main.py path setup
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    print("Attempting imports...")
    from src.gui.main_window import MainWindow
    from src.convert.stream_converter import StreamConverter
    print("Imports successful!")
except Exception as e:
    print(f"Import failed: {e}")
    sys.exit(1)
