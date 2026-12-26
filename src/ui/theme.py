class AppTheme:
    """Menyediakan stylesheet QSS modern untuk mode Dark dan Light pada PyQt6."""

    DARK = """
    QMainWindow, QWidget#CentralWidget {
        background-color: #0F172A;
        color: #E2E8F0;
        font-family: "Segoe UI", "Inter", sans-serif;
        font-size: 13px;
    }

    QFrame#CardPanel {
        background-color: #1E293B;
        border: 1px solid #334155;
        border-radius: 10px;
    }

    QLabel#AppTitle {
        font-size: 16px;
        font-weight: 700;
        color: #F8FAFC;
    }

    QLabel#SubTitle {
        font-size: 12px;
        color: #94A3B8;
    }

    QLabel#PathLabel {
        background-color: #0F172A;
        border: 1px solid #334155;
        border-radius: 6px;
        padding: 6px 10px;
        color: #CBD5E1;
        font-family: "Consolas", monospace;
        font-size: 12px;
    }

    QLabel#StatsBadge {
        background-color: #1E3A8A;
        color: #93C5FD;
        border: 1px solid #2563EB;
        border-radius: 12px;
        padding: 3px 12px;
        font-weight: 600;
        font-size: 12px;
    }

    QLabel#StatusNotif {
        color: #34D399;
        font-weight: 600;
        font-size: 12px;
    }

    QLineEdit {
        background-color: #0F172A;
        border: 1px solid #334155;
        border-radius: 7px;
        padding: 7px 12px;
        color: #F1F5F9;
        selection-background-color: #3B82F6;
    }
    QLineEdit:focus {
        border: 1px solid #3B82F6;
    }

    QPushButton {
        background-color: #334155;
        color: #F1F5F9;
        border: 1px solid #475569;
        border-radius: 6px;
        padding: 6px 12px;
        font-weight: 600;
    }
    QPushButton:hover {
        background-color: #475569;
        border-color: #64748B;
    }
    QPushButton:pressed {
        background-color: #1E293B;
    }
    QPushButton:disabled {
        background-color: #1E293B;
        color: #64748B;
        border-color: #334155;
    }

    QPushButton#PrimaryBtn {
        background-color: #2563EB;
        color: #FFFFFF;
        border: 1px solid #3B82F6;
        padding: 7px 16px;
    }
    QPushButton#PrimaryBtn:hover {
        background-color: #1D4ED8;
    }

    QPushButton#SuccessBtn {
        background-color: #059669;
        color: #FFFFFF;
        border: 1px solid #10B981;
    }
    QPushButton#SuccessBtn:hover {
        background-color: #047857;
    }

    QPushButton#WarningBtn {
        background-color: #D97706;
        color: #FFFFFF;
        border: 1px solid #F59E0B;
    }
    QPushButton#WarningBtn:hover {
        background-color: #B45309;
    }

    QPushButton#DangerBtn {
        background-color: #DC2626;
        color: #FFFFFF;
        border: 1px solid #EF4444;
    }
    QPushButton#DangerBtn:hover {
        background-color: #B91C1C;
    }

    QPushButton#GhostBtn {
        background-color: transparent;
        border: 1px solid #334155;
        color: #CBD5E1;
    }
    QPushButton#GhostBtn:hover {
        background-color: #334155;
        color: #FFFFFF;
    }

    QTreeWidget {
        background-color: #0F172A;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 6px;
        outline: none;
        color: #E2E8F0;
    }
    QTreeWidget::item {
        padding: 4px 6px;
        border-radius: 5px;
    }
    QTreeWidget::item:hover {
        background-color: #1E293B;
    }
    QTreeWidget::item:selected {
        background-color: #1E3A8A;
        color: #FFFFFF;
    }

    QPlainTextEdit {
        background-color: #0B1120;
        border: 1px solid #334155;
        border-radius: 8px;
        padding: 12px;
        color: #E2E8F0;
        selection-background-color: #2563EB;
    }

    QProgressBar {
        background-color: #0F172A;
        border: 1px solid #334155;
        border-radius: 4px;
    }
    QProgressBar::chunk {
        background-color: #3B82F6;
        border-radius: 3px;
    }

    QSplitter::handle {
        background-color: transparent;
        width: 8px;
    }

    /* Scrollbar Minimalis Modern */
    QScrollBar:vertical {
        background: transparent;
        width: 8px;
        margin: 2px;
    }
    QScrollBar::handle:vertical {
        background: #475569;
        border-radius: 4px;
        min-height: 24px;
    }
    QScrollBar::handle:vertical:hover {
        background: #64748B;
    }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
    }
    QScrollBar:horizontal {
        background: transparent;
        height: 8px;
        margin: 2px;
    }
    QScrollBar::handle:horizontal {
        background: #475569;
        border-radius: 4px;
        min-width: 24px;
    }
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        width: 0px;
    }
    """

    LIGHT = """
    QMainWindow, QWidget#CentralWidget {
        background-color: #F1F5F9;
        color: #1E293B;
        font-family: "Segoe UI", "Inter", sans-serif;
        font-size: 13px;
    }

    QFrame#CardPanel {
        background-color: #FFFFFF;
        border: 1px solid #CBD5E1;
        border-radius: 10px;
    }

    QLabel#AppTitle {
        font-size: 16px;
        font-weight: 700;
        color: #0F172A;
    }

    QLabel#SubTitle {
        font-size: 12px;
        color: #64748B;
    }

    QLabel#PathLabel {
        background-color: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-radius: 6px;
        padding: 6px 10px;
        color: #334155;
        font-family: "Consolas", monospace;
        font-size: 12px;
    }

    QLabel#StatsBadge {
        background-color: #DBEAFE;
        color: #1E40AF;
        border: 1px solid #93C5FD;
        border-radius: 12px;
        padding: 3px 12px;
        font-weight: 600;
        font-size: 12px;
    }

    QLabel#StatusNotif {
        color: #059669;
        font-weight: 600;
        font-size: 12px;
    }

    QLineEdit {
        background-color: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-radius: 7px;
        padding: 7px 12px;
        color: #0F172A;
        selection-background-color: #3B82F6;
    }
    QLineEdit:focus {
        border: 1px solid #2563EB;
        background-color: #FFFFFF;
    }

    QPushButton {
        background-color: #F1F5F9;
        color: #1E293B;
        border: 1px solid #CBD5E1;
        border-radius: 6px;
        padding: 6px 12px;
        font-weight: 600;
    }
    QPushButton:hover {
        background-color: #E2E8F0;
        border-color: #94A3B8;
    }
    QPushButton:pressed {
        background-color: #CBD5E1;
    }
    QPushButton:disabled {
        background-color: #F8FAFC;
        color: #94A3B8;
    }

    QPushButton#PrimaryBtn {
        background-color: #2563EB;
        color: #FFFFFF;
        border: 1px solid #1D4ED8;
        padding: 7px 16px;
    }
    QPushButton#PrimaryBtn:hover {
        background-color: #1D4ED8;
    }

    QPushButton#SuccessBtn {
        background-color: #059669;
        color: #FFFFFF;
        border: 1px solid #047857;
    }
    QPushButton#SuccessBtn:hover {
        background-color: #047857;
    }

    QPushButton#WarningBtn {
        background-color: #D97706;
        color: #FFFFFF;
        border: 1px solid #B45309;
    }
    QPushButton#WarningBtn:hover {
        background-color: #B45309;
    }

    QPushButton#DangerBtn {
        background-color: #DC2626;
        color: #FFFFFF;
        border: 1px solid #B91C1C;
    }
    QPushButton#DangerBtn:hover {
        background-color: #B91C1C;
    }

    QPushButton#GhostBtn {
        background-color: transparent;
        border: 1px solid #CBD5E1;
        color: #334155;
    }
    QPushButton#GhostBtn:hover {
        background-color: #F1F5F9;
        color: #0F172A;
    }

    QTreeWidget {
        background-color: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        padding: 6px;
        outline: none;
        color: #1E293B;
    }
    QTreeWidget::item {
        padding: 4px 6px;
        border-radius: 5px;
    }
    QTreeWidget::item:hover {
        background-color: #E2E8F0;
    }
    QTreeWidget::item:selected {
        background-color: #DBEAFE;
        color: #1E3A8A;
    }

    QPlainTextEdit {
        background-color: #F8FAFC;
        border: 1px solid #CBD5E1;
        border-radius: 8px;
        padding: 12px;
        color: #0F172A;
        selection-background-color: #BFDBFE;
    }

    QProgressBar {
        background-color: #E2E8F0;
        border: 1px solid #CBD5E1;
        border-radius: 4px;
    }
    QProgressBar::chunk {
        background-color: #2563EB;
        border-radius: 3px;
    }

    QSplitter::handle {
        background-color: transparent;
        width: 8px;
    }

    QScrollBar:vertical {
        background: transparent;
        width: 8px;
        margin: 2px;
    }
    QScrollBar::handle:vertical {
        background: #CBD5E1;
        border-radius: 4px;
        min-height: 24px;
    }
    QScrollBar::handle:vertical:hover {
        background: #94A3B8;
    }
    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
        height: 0px;
    }
    QScrollBar:horizontal {
        background: transparent;
        height: 8px;
        margin: 2px;
    }
    QScrollBar::handle:horizontal {
        background: #CBD5E1;
        border-radius: 4px;
        min-width: 24px;
    }
    QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
        width: 0px;
    }
    """