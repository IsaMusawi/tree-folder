import json
from src.core.scanner import DirectoryScanner


class PresetManager:
    """Mengelola ekspor dan impor konfigurasi item yang di-exclude dalam format JSON."""

    @staticmethod
    def save_preset(file_path: str, scanner: DirectoryScanner) -> None:
        """Menyimpan daftar path relatif yang di-uncheck ke file JSON."""
        excluded_paths = [node.rel_path for node in scanner.flat_nodes if not node.checked]
        preset_data = {
            "version": 1,
            "excluded_paths": excluded_paths,
        }
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(preset_data, f, indent=2, ensure_ascii=False)

    @staticmethod
    def load_preset(file_path: str, scanner: DirectoryScanner) -> int:
        """Memuat preset JSON dan menerapkannya ke scanner (mengabaikan path yang tidak ada)."""
        if not scanner.root:
            return 0

        with open(file_path, "r", encoding="utf-8") as f:
            preset_data = json.load(f)

        excluded = preset_data.get("excluded_paths", [])
        if not isinstance(excluded, list):
            raise ValueError("Format file preset JSON tidak valid.")

        scanner.select_all(True)
        excluded_set = {p.replace("\\", "/") for p in excluded}
        applied_count = 0

        for node in scanner.flat_nodes:
            if node.rel_path in excluded_set:
                node.set_checked_recursive(False)
                applied_count += 1

        return applied_count
