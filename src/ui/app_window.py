from typing import Dict, Optional
from PyQt6.QtCore import Qt, QThreadPool, QTimer
from PyQt6.QtGui import QFont
from PyQt6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSplitter,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.models.tree_node import TreeNode
from src.core.scanner import DirectoryScanner
from src.core.preset import PresetManager
from src.core.workers import MarkdownBuildWorker, ScanWorker
from src.ui.theme import AppTheme


class FolderTreeWindow(QMainWindow):
    """Jendela utama aplikasi desktop berbasis PyQt6 dengan desain UI modern."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Markdown Folder Tree Generator")
        self.resize(1260, 800)
        self.setMinimumSize(960, 620)

        self.scanner = DirectoryScanner()
        self.thread_pool = QThreadPool.globalInstance()
        self.node_to_item: Dict[str, QTreeWidgetItem] = {}

        self._active_scan_worker: Optional[ScanWorker] = None
        self._md_job_counter: int = 0
        self._is_syncing_tree: bool = False
        self._is_dark_mode: bool = True

        self._search_timer = QTimer(self)
        self._search_timer.setSingleShot(True)
        self._search_timer.setInterval(180)
        self._search_timer.timeout.connect(self._apply_search_visibility)

        self._setup_ui()
        self._apply_theme()
        self._trigger_markdown_update()

    def _setup_ui(self) -> None:
        central = QWidget()
        central.setObjectName("CentralWidget")
        self.setCentralWidget(central)

        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(16, 16, 16, 16)
        main_layout.setSpacing(12)

        # ======================================================================
        # 1. HEADER / TOP BAR CARD
        # ======================================================================
        header_card = QFrame()
        header_card.setObjectName("CardPanel")
        header_layout = QHBoxLayout(header_card)
        header_layout.setContentsMargins(16, 12, 16, 12)
        header_layout.setSpacing(12)

        # Brand Title & Subtitle
        title_box = QVBoxLayout()
        title_box.setSpacing(2)
        lbl_title = QLabel("🌳 Folder Tree Generator")
        lbl_title.setObjectName("AppTitle")
        lbl_sub = QLabel("Ekspor struktur proyek ke Markdown dengan cepat & bersih")
        lbl_sub.setObjectName("SubTitle")
        title_box.addWidget(lbl_title)
        title_box.addWidget(lbl_sub)
        header_layout.addLayout(title_box)

        # Separator vertikal tipis
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet("color: #475569;")
        header_layout.addWidget(sep)

        # Tombol Pilih Folder
        self.btn_select_folder = QPushButton("📁 Pilih Folder")
        self.btn_select_folder.setObjectName("PrimaryBtn")
        self.btn_select_folder.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_select_folder.clicked.connect(self._on_select_folder)
        header_layout.addWidget(self.btn_select_folder)

        # Path Box
        self.lbl_selected_path = QLabel("Belum ada folder yang dipilih...")
        self.lbl_selected_path.setObjectName("PathLabel")
        header_layout.addWidget(self.lbl_selected_path, stretch=1)

        # Tombol Batal Scan (Muncul saat scanning)
        self.btn_cancel_scan = QPushButton("✕ Batalkan")
        self.btn_cancel_scan.setObjectName("DangerBtn")
        self.btn_cancel_scan.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_cancel_scan.setVisible(False)
        self.btn_cancel_scan.clicked.connect(self._on_cancel_scan)
        header_layout.addWidget(self.btn_cancel_scan)

        # Tombol Toggle Dark / Light Mode
        self.btn_theme = QPushButton("☀️ Light Mode")
        self.btn_theme.setObjectName("GhostBtn")
        self.btn_theme.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_theme.clicked.connect(self._toggle_theme)
        header_layout.addWidget(self.btn_theme)

        main_layout.addWidget(header_card)

        # ======================================================================
        # 2. LOADING PROGRESS CARD (Muncul saat pemindaian berlangsung)
        # ======================================================================
        self.loading_card = QFrame()
        self.loading_card.setObjectName("CardPanel")
        loading_layout = QVBoxLayout(self.loading_card)
        loading_layout.setContentsMargins(16, 10, 16, 10)
        loading_layout.setSpacing(6)

        self.lbl_loading = QLabel("Memindai direktori...")
        self.lbl_loading.setStyleSheet("font-weight: 600; font-size: 12px;")
        loading_layout.addWidget(self.lbl_loading)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 0)
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(6)
        loading_layout.addWidget(self.progress_bar)

        self.loading_card.setVisible(False)
        main_layout.addWidget(self.loading_card)

        # ======================================================================
        # 3. MAIN CONTENT SPLITTER (2 PANEL KARTU)
        # ======================================================================
        splitter = QSplitter(Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter, stretch=1)

        # ---------------- PANEL KIRI: EXPLORER & FILTER ----------------
        left_card = QFrame()
        left_card.setObjectName("CardPanel")
        left_layout = QVBoxLayout(left_card)
        left_layout.setContentsMargins(14, 14, 14, 14)
        left_layout.setSpacing(10)

        # Header Panel Kiri + Badge Statistik
        left_header = QHBoxLayout()
        lbl_explorer = QLabel("Struktur Direktori")
        lbl_explorer.setStyleSheet("font-size: 14px; font-weight: 700;")
        left_header.addWidget(lbl_explorer)
        left_header.addStretch()

        self.lbl_stats = QLabel("0 folder • 0 file")
        self.lbl_stats.setObjectName("StatsBadge")
        left_header.addWidget(self.lbl_stats)
        left_layout.addLayout(left_header)

        # Search Bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Cari file atau folder secara real-time...")
        self.search_input.setClearButtonEnabled(True)
        self.search_input.textChanged.connect(lambda: self._search_timer.start())
        left_layout.addWidget(self.search_input)

        # Toolbar Baris 1: Seleksi & Auto-Exclude
        toolbar1 = QHBoxLayout()
        toolbar1.setSpacing(6)

        btn_select_all = QPushButton("☑ Select All")
        btn_select_all.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_select_all.clicked.connect(self._on_select_all)
        toolbar1.addWidget(btn_select_all)

        btn_deselect_all = QPushButton("☐ Deselect All")
        btn_deselect_all.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_deselect_all.clicked.connect(self._on_deselect_all)
        toolbar1.addWidget(btn_deselect_all)

        btn_exclude_ignored = QPushButton("🚫 Exclude Build & .gitignore")
        btn_exclude_ignored.setObjectName("WarningBtn")
        btn_exclude_ignored.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_exclude_ignored.clicked.connect(self._on_exclude_ignored)
        toolbar1.addWidget(btn_exclude_ignored)
        toolbar1.addStretch()
        left_layout.addLayout(toolbar1)

        # Toolbar Baris 2: Expand/Collapse All & Preset JSON
        toolbar2 = QHBoxLayout()
        toolbar2.setSpacing(6)

        btn_expand_all = QPushButton("▼ Expand All")
        btn_expand_all.setObjectName("GhostBtn")
        btn_expand_all.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_expand_all.clicked.connect(self._on_expand_all)
        toolbar2.addWidget(btn_expand_all)

        btn_collapse_all = QPushButton("▶ Collapse All")
        btn_collapse_all.setObjectName("GhostBtn")
        btn_collapse_all.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_collapse_all.clicked.connect(self._on_collapse_all)
        toolbar2.addWidget(btn_collapse_all)

        toolbar2.addStretch()

        btn_save_preset = QPushButton("💾 Save Preset")
        btn_save_preset.setObjectName("GhostBtn")
        btn_save_preset.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save_preset.clicked.connect(self._on_save_preset)
        toolbar2.addWidget(btn_save_preset)

        btn_load_preset = QPushButton("📂 Load Preset")
        btn_load_preset.setObjectName("GhostBtn")
        btn_load_preset.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_load_preset.clicked.connect(self._on_load_preset)
        toolbar2.addWidget(btn_load_preset)
        left_layout.addLayout(toolbar2)

        # Tree Widget
        self.tree_widget = QTreeWidget()
        self.tree_widget.setHeaderHidden(True)
        self.tree_widget.setUniformRowHeights(True)
        self.tree_widget.setAnimated(True)
        self.tree_widget.itemChanged.connect(self._on_tree_item_changed)
        self.tree_widget.itemExpanded.connect(self._on_item_expanded_state)
        self.tree_widget.itemCollapsed.connect(self._on_item_collapsed_state)
        left_layout.addWidget(self.tree_widget, stretch=1)

        splitter.addWidget(left_card)

        # ---------------- PANEL KANAN: LIVE MARKDOWN PREVIEW ----------------
        right_card = QFrame()
        right_card.setObjectName("CardPanel")
        right_layout = QVBoxLayout(right_card)
        right_layout.setContentsMargins(14, 14, 14, 14)
        right_layout.setSpacing(10)

        preview_header = QHBoxLayout()
        lbl_preview = QLabel("📄 Live Markdown Preview (.md)")
        lbl_preview.setStyleSheet("font-size: 14px; font-weight: 700;")
        preview_header.addWidget(lbl_preview)

        self.lbl_status_notif = QLabel("")
        self.lbl_status_notif.setObjectName("StatusNotif")
        preview_header.addWidget(self.lbl_status_notif)
        preview_header.addStretch()

        btn_copy = QPushButton("📋 Copy Markdown")
        btn_copy.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_copy.clicked.connect(self._on_copy_clipboard)
        preview_header.addWidget(btn_copy)

        btn_save_md = QPushButton("⬇ Save as .md")
        btn_save_md.setObjectName("SuccessBtn")
        btn_save_md.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save_md.clicked.connect(self._on_save_markdown)
        preview_header.addWidget(btn_save_md)

        right_layout.addLayout(preview_header)

        self.preview_box = QPlainTextEdit()
        self.preview_box.setReadOnly(True)
        self.preview_box.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        mono_font = QFont("Consolas", 11)
        mono_font.setStyleHint(QFont.StyleHint.Monospace)
        self.preview_box.setFont(mono_font)
        right_layout.addWidget(self.preview_box, stretch=1)

        splitter.addWidget(right_card)
        splitter.setSizes([580, 660])

    # ==========================================================================
    # THEME SWITCHER (DARK / LIGHT)
    # ==========================================================================

    def _toggle_theme(self) -> None:
        self._is_dark_mode = not self._is_dark_mode
        self._apply_theme()

    def _apply_theme(self) -> None:
        if self._is_dark_mode:
            self.setStyleSheet(AppTheme.DARK)
            self.btn_theme.setText("☀️ Light Mode")
        else:
            self.setStyleSheet(AppTheme.LIGHT)
            self.btn_theme.setText("🌙 Dark Mode")

    # ==========================================================================
    # BACKGROUND SCANNING DENGAN QTHREADPOOL
    # ==========================================================================

    def _set_scanning_state(self, active: bool, message: str = "") -> None:
        self.btn_select_folder.setEnabled(not active)
        self.btn_cancel_scan.setVisible(active)
        self.loading_card.setVisible(active)
        if message:
            self.lbl_loading.setText(message)

    def _on_select_folder(self) -> None:
        folder_path = QFileDialog.getExistingDirectory(self, "Pilih Folder Proyek")
        if not folder_path:
            return

        self.lbl_selected_path.setText(folder_path)
        self.search_input.clear()
        self._set_scanning_state(True, "Memulai pemindaian direktori...")

        worker = ScanWorker(
            scanner=self.scanner,
            folder_path=folder_path,
            skip_default_ignore=True,
            skip_project_gitignore=True,
        )
        worker.signals.progress.connect(self._on_scan_progress)
        worker.signals.finished.connect(self._on_scan_finished)
        worker.signals.error.connect(self._on_worker_error)

        self._active_scan_worker = worker
        self.thread_pool.start(worker)

    def _on_cancel_scan(self) -> None:
        if self._active_scan_worker:
            self._active_scan_worker.cancel()
            self._active_scan_worker = None
        self._set_scanning_state(False)
        self._show_status_notification("Pemindaian dibatalkan.")

    def _on_scan_progress(self, count: int, current_name: str) -> None:
        self.lbl_loading.setText(f"⏳ Memindai... ({count:,} item ditemukan) — {current_name}")

    def _on_scan_finished(self, _scanner: DirectoryScanner) -> None:
        self._active_scan_worker = None
        total_items = len(self.scanner.flat_nodes)
        self.lbl_loading.setText(f"Merender struktur pohon ({total_items:,} item)...")
        QApplication.processEvents()

        self._populate_tree_widget()
        self._set_scanning_state(False)
        self._trigger_markdown_update()

    def _on_worker_error(self, error_trace: str) -> None:
        self._active_scan_worker = None
        self._set_scanning_state(False)
        QMessageBox.critical(self, "Error Pemrosesan", f"Terjadi kesalahan:\n{error_trace}")

    # ==========================================================================
    # POPULASI QTreeWidget & EXPAND / COLLAPSE ALL
    # ==========================================================================

    def _populate_tree_widget(self) -> None:
        self._is_syncing_tree = True
        self.tree_widget.setUpdatesEnabled(False)
        self.tree_widget.blockSignals(True)

        self.tree_widget.clear()
        self.node_to_item.clear()

        root_node = self.scanner.root
        if root_node:
            root_item = QTreeWidgetItem(self.tree_widget)
            root_item.setText(0, f"📂 {root_node.name}/")
            font = root_item.font(0)
            font.setBold(True)
            root_item.setFont(0, font)
            root_item.setExpanded(True)
            self.node_to_item[root_node.rel_path] = root_item

            for node in self.scanner.flat_nodes:
                parent_rel = node.parent.rel_path if node.parent else "."
                parent_item = self.node_to_item.get(parent_rel, root_item)

                item = QTreeWidgetItem(parent_item)
                icon = "📁" if node.is_dir else "📄"
                item.setText(0, f"{icon} {node.name}")
                item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                item.setCheckState(
                    0, Qt.CheckState.Checked if node.checked else Qt.CheckState.Unchecked
                )
                item.setData(0, Qt.ItemDataRole.UserRole, node)

                if node.is_dir:
                    f = item.font(0)
                    f.setBold(True)
                    item.setFont(0, f)
                    item.setExpanded(node.expanded)

                self.node_to_item[node.rel_path] = item

        self.tree_widget.blockSignals(False)
        self.tree_widget.setUpdatesEnabled(True)
        self._is_syncing_tree = False

    def _on_expand_all(self) -> None:
        if not self.scanner.root:
            return
        self.tree_widget.setUpdatesEnabled(False)
        self.scanner.set_expand_all(True)
        self.tree_widget.expandAll()
        self.tree_widget.setUpdatesEnabled(True)

    def _on_collapse_all(self) -> None:
        if not self.scanner.root:
            return
        self.tree_widget.setUpdatesEnabled(False)
        self.scanner.set_expand_all(False)
        self.tree_widget.collapseAll()
        root_item = self.node_to_item.get(".")
        if root_item:
            root_item.setExpanded(True)
        self.tree_widget.setUpdatesEnabled(True)

    def _on_item_expanded_state(self, item: QTreeWidgetItem) -> None:
        node: Optional[TreeNode] = item.data(0, Qt.ItemDataRole.UserRole)
        if node and node.is_dir:
            node.expanded = True

    def _on_item_collapsed_state(self, item: QTreeWidgetItem) -> None:
        node: Optional[TreeNode] = item.data(0, Qt.ItemDataRole.UserRole)
        if node and node.is_dir:
            node.expanded = False

    # ==========================================================================
    # CHECKBOX, SEARCH, & KOMPUTASI MARKDOWN DI BACKGROUND
    # ==========================================================================

    def _on_tree_item_changed(self, item: QTreeWidgetItem, column: int) -> None:
        if self._is_syncing_tree or column != 0:
            return

        node: Optional[TreeNode] = item.data(0, Qt.ItemDataRole.UserRole)
        if not node:
            return

        new_state = item.checkState(0) == Qt.CheckState.Checked
        node.set_checked_recursive(new_state)
        if new_state:
            node.update_ancestors_state()

        self._sync_all_check_states()
        self._trigger_markdown_update()

    def _sync_all_check_states(self) -> None:
        self._is_syncing_tree = True
        self.tree_widget.setUpdatesEnabled(False)
        self.tree_widget.blockSignals(True)

        for node in self.scanner.flat_nodes:
            item = self.node_to_item.get(node.rel_path)
            if item:
                target_state = (
                    Qt.CheckState.Checked if node.checked else Qt.CheckState.Unchecked
                )
                if item.checkState(0) != target_state:
                    item.setCheckState(0, target_state)

        self.tree_widget.blockSignals(False)
        self.tree_widget.setUpdatesEnabled(True)
        self._is_syncing_tree = False

    def _apply_search_visibility(self) -> None:
        if not self.scanner.root:
            return

        query = self.search_input.text()
        self.scanner.apply_search_filter(query)

        self.tree_widget.setUpdatesEnabled(False)
        for node in self.scanner.flat_nodes:
            item = self.node_to_item.get(node.rel_path)
            if item:
                item.setHidden(not node.visible)
                if node.is_dir and query.strip() and node.visible:
                    item.setExpanded(True)
        self.tree_widget.setUpdatesEnabled(True)

    def _trigger_markdown_update(self) -> None:
        self._md_job_counter += 1
        current_job = self._md_job_counter

        worker = MarkdownBuildWorker(self.scanner, current_job)
        worker.signals.finished.connect(self._on_markdown_ready)
        self.thread_pool.start(worker)

    def _on_markdown_ready(self, payload: tuple) -> None:
        job_id, stats, md_content = payload
        if job_id != self._md_job_counter:
            return

        self.lbl_stats.setText(f"{stats[0]:,} folder • {stats[1]:,} file")
        self.preview_box.setPlainText(md_content)

    # ==========================================================================
    # AKSI TOMBOL, PRESET, & EKSPOR
    # ==========================================================================

    def _on_select_all(self) -> None:
        if not self.scanner.root:
            return
        self.scanner.select_all(True)
        self._sync_all_check_states()
        self._trigger_markdown_update()

    def _on_deselect_all(self) -> None:
        if not self.scanner.root:
            return
        self.scanner.select_all(False)
        self._sync_all_check_states()
        self._trigger_markdown_update()

    def _on_exclude_ignored(self) -> None:
        if not self.scanner.root:
            return
        self.scanner.uncheck_ignored_and_build_items()
        self._sync_all_check_states()
        self._trigger_markdown_update()
        self._show_status_notification("✓ Build & .gitignore di-exclude!")

    def _on_save_preset(self) -> None:
        if not self.scanner.root:
            QMessageBox.warning(self, "Peringatan", "Pilih folder proyek terlebih dahulu.")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Simpan Konfigurasi Preset",
            f"{self.scanner.root.name}_preset.json",
            "JSON Files (*.json)",
        )
        if not file_path:
            return

        try:
            PresetManager.save_preset(file_path, self.scanner)
            self._show_status_notification("✓ Preset tersimpan!")
        except OSError as exc:
            QMessageBox.critical(self, "Error", f"Gagal menyimpan preset:\n{exc}")

    def _on_load_preset(self) -> None:
        if not self.scanner.root:
            QMessageBox.warning(self, "Peringatan", "Pilih folder proyek terlebih dahulu.")
            return

        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Muat Konfigurasi Preset",
            "",
            "JSON Files (*.json)",
        )
        if not file_path:
            return

        try:
            PresetManager.load_preset(file_path, self.scanner)
            self._sync_all_check_states()
            self._trigger_markdown_update()
            self._show_status_notification("✓ Preset dimuat!")
        except Exception as exc:
            QMessageBox.critical(self, "Error", f"Gagal memuat preset:\n{exc}")

    def _on_copy_clipboard(self) -> None:
        QApplication.clipboard().setText(self.preview_box.toPlainText())
        self._show_status_notification("✓ Tersalin ke Clipboard!")

    def _on_save_markdown(self) -> None:
        if not self.scanner.root:
            QMessageBox.warning(self, "Peringatan", "Pilih folder proyek terlebih dahulu.")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Simpan Struktur Direktori sebagai Markdown",
            f"{self.scanner.root.name}_structure.md",
            "Markdown Files (*.md);;All Files (*.*)",
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", encoding="utf-8") as f:
                f.write(self.preview_box.toPlainText())
            self._show_status_notification("✓ File .md tersimpan!")
        except OSError as exc:
            QMessageBox.critical(self, "Error", f"Gagal menyimpan file Markdown:\n{exc}")

    def _show_status_notification(self, message: str) -> None:
        self.lbl_status_notif.setText(message)
        QTimer.singleShot(2500, lambda: self.lbl_status_notif.setText(""))