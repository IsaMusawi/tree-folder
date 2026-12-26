import sys
from pathlib import Path

# Tambahkan folder src/ ke sys.path agar paket core, models, dan ui dapat diimpor
SRC_DIR = Path(__file__).resolve().parent / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))
    
from PyQt6.QtWidgets import QApplication
from src.ui.app_window import FolderTreeWindow


def main() -> None:
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # Tampilan modern & konsisten di Windows/macOS/Linux
    window = FolderTreeWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()