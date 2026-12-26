import traceback
from PyQt6.QtCore import QObject, QRunnable, pyqtSignal, pyqtSlot
from src.core.scanner import DirectoryScanner
from src.core.exporter import MarkdownExporter


class WorkerSignals(QObject):
    """Sinyal komunikasi aman antara thread worker dan UI utama PyQt6."""
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(object)
    error = pyqtSignal(str)


class ScanWorker(QRunnable):
    """Worker untuk memindai direktori besar di background thread."""

    def __init__(
        self,
        scanner: DirectoryScanner,
        folder_path: str,
        skip_default_ignore: bool = True,
        skip_project_gitignore: bool = True,
    ) -> None:
        super().__init__()
        self.scanner = scanner
        self.folder_path = folder_path
        self.skip_default_ignore = skip_default_ignore
        self.skip_project_gitignore = skip_project_gitignore
        self.signals = WorkerSignals()
        self._is_cancelled = False

    def cancel(self) -> None:
        self._is_cancelled = True

    @pyqtSlot()
    def run(self) -> None:
        try:
            def on_progress(count: int, current_name: str) -> None:
                if self._is_cancelled:
                    raise InterruptedError("Pemindaian dibatalkan oleh pengguna.")
                self.signals.progress.emit(count, current_name)

            self.scanner.load_directory(
                self.folder_path,
                progress_callback=on_progress,
                skip_default_ignore=self.skip_default_ignore,
                skip_project_gitignore=self.skip_project_gitignore,
            )
            if not self._is_cancelled:
                self.signals.finished.emit(self.scanner)
        except InterruptedError:
            pass
        except Exception:
            self.signals.error.emit(traceback.format_exc())


class MarkdownBuildWorker(QRunnable):
    """Worker untuk menghitung statistik dan merakit output Markdown berukuran besar."""

    def __init__(self, scanner: DirectoryScanner, job_id: int) -> None:
        super().__init__()
        self.scanner = scanner
        self.job_id = job_id
        self.signals = WorkerSignals()

    @pyqtSlot()
    def run(self) -> None:
        try:
            stats = self.scanner.get_stats()
            md_content = MarkdownExporter.generate_markdown(self.scanner.root, stats)
            self.signals.finished.emit((self.job_id, stats, md_content))
        except Exception:
            self.signals.error.emit(traceback.format_exc())