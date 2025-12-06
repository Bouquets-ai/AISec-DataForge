import sys
import os

# Add project root to path
# We need to add the parent directory of 'src' (project root) to sys.path
# so that 'import src.gui...' works correctly.
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from PySide6.QtWidgets import QApplication
from src.gui.main_window import MainWindow
from src.log_utils.logger import setup_logger

def main():
    setup_logger()
    app = QApplication(sys.argv)
    
    # Set style/theme if needed
    app.setStyle("Fusion")
    
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
