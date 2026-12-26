import os
import fnmatch
from pathlib import Path
from typing import Callable, List, Optional, Tuple
from src.models.tree_node import TreeNode

# Lokasi file .defaultignore di root direktori aplikasi
DEFAULT_IGNORE_FILE = Path(__file__).resolve().parent.parent / ".defaultignore"


class DirectoryScanner:
    """Mengelola pemindaian direktori, filter pencarian, ignore patterns, dan statistik."""

    def __init__(self) -> None:
        self.root: Optional[TreeNode] = None
        self.flat_nodes: List[TreeNode] = []
        self.default_patterns: List[str] = []
        self.gitignore_patterns: List[str] = []

    def load_directory(
        self,
        root_path: str,
        progress_callback: Optional[Callable[[int, str], None]] = None,
        skip_default_ignore: bool = True,
        skip_project_gitignore: bool = True,
    ) -> None:
        """
        Memindai direktori dari root_path dan menyusun pohon node.
        Item yang cocok dengan .defaultignore (dan .gitignore proyek jika aktif)
        akan langsung dilewati saat scanning agar proses jauh lebih cepat dan ringan.
        """
        root_name = os.path.basename(os.path.normpath(root_path)) or root_path
        self.root = TreeNode(
            name=root_name,
            full_path=root_path,
            rel_path=".",
            is_dir=True,
            depth=0,
            checked=True,
            expanded=True,
        )
        self.flat_nodes = []

        self.default_patterns = (
            self._parse_ignore_file(DEFAULT_IGNORE_FILE) if skip_default_ignore else []
        )
        self.gitignore_patterns = (
            self._parse_ignore_file(Path(root_path) / ".gitignore")
            if skip_project_gitignore
            else []
        )

        active_skip_patterns = self.default_patterns + self.gitignore_patterns
        counter = [0]
        self._scan_recursive(self.root, counter, progress_callback, active_skip_patterns)

    @staticmethod
    def _parse_ignore_file(file_path: Path) -> List[str]:
        """Membaca file berformat .gitignore dan mengembalikan daftar polanya."""
        patterns: List[str] = []
        if not file_path.is_file():
            return patterns

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                for raw_line in f:
                    line = raw_line.strip()
                    if not line or line.startswith("#") or line.startswith("!"):
                        continue
                    patterns.append(line)
        except OSError:
            pass
        return patterns

    @staticmethod
    def _is_ignored(name: str, rel_path: str, is_dir: bool, patterns: List[str]) -> bool:
        """Mengecek apakah entri file/folder cocok dengan daftar pola ignore."""
        for pattern in patterns:
            clean_pat = pattern.rstrip("/")
            # Jika pola berakhir dengan '/', hanya berlaku untuk folder
            if pattern.endswith("/") and not is_dir:
                continue

            if clean_pat.startswith("/"):
                clean_pat = clean_pat.lstrip("/")
                if fnmatch.fnmatch(rel_path, clean_pat) or rel_path.startswith(clean_pat + "/"):
                    return True
            else:
                if (
                    fnmatch.fnmatch(name, clean_pat)
                    or fnmatch.fnmatch(rel_path, clean_pat)
                    or fnmatch.fnmatch(rel_path, f"*/{clean_pat}")
                    or f"/{clean_pat}/" in f"/{rel_path}/"
                ):
                    return True
        return False

    def _scan_recursive(
        self,
        current_node: TreeNode,
        counter: List[int],
        progress_callback: Optional[Callable[[int, str], None]],
        skip_patterns: List[str],
    ) -> None:
        """Memindai subdirektori secara rekursif dan langsung melewati item yang di-ignore."""
        try:
            entries = list(os.scandir(current_node.full_path))
        except (PermissionError, OSError):
            return

        dirs = []
        files = []
        for entry in entries:
            try:
                is_dir = entry.is_dir(follow_symlinks=False)
                rel_path = os.path.relpath(entry.path, self.root.full_path).replace("\\", "/")

                # SKIP TOTAL: Jangan buat node & jangan masuki folder jika cocok dengan ignore
                if skip_patterns and self._is_ignored(entry.name, rel_path, is_dir, skip_patterns):
                    continue

                if is_dir:
                    dirs.append((entry, rel_path))
                else:
                    files.append((entry, rel_path))
            except OSError:
                continue

        dirs.sort(key=lambda item: item[0].name.lower())
        files.sort(key=lambda item: item[0].name.lower())

        for entry, rel_path in dirs:
            child_node = TreeNode(
                name=entry.name,
                full_path=entry.path,
                rel_path=rel_path,
                is_dir=True,
                depth=current_node.depth + 1,
                parent=current_node,
                checked=True,
                expanded=True,
            )
            current_node.children.append(child_node)
            self.flat_nodes.append(child_node)

            counter[0] += 1
            if progress_callback and counter[0] % 30 == 0:
                progress_callback(counter[0], entry.name)

            self._scan_recursive(child_node, counter, progress_callback, skip_patterns)

        for entry, rel_path in files:
            child_node = TreeNode(
                name=entry.name,
                full_path=entry.path,
                rel_path=rel_path,
                is_dir=False,
                depth=current_node.depth + 1,
                parent=current_node,
                checked=True,
                expanded=True,
            )
            current_node.children.append(child_node)
            self.flat_nodes.append(child_node)

            counter[0] += 1
            if progress_callback and counter[0] % 30 == 0:
                progress_callback(counter[0], current_node.name)

    def uncheck_ignored_and_build_items(self) -> None:
        """Cadangan untuk men-uncheck item yang cocok dengan pola ignore jika scan tanpa skip."""
        patterns = self.default_patterns + self.gitignore_patterns
        for node in self.flat_nodes:
            if not node.checked:
                continue
            if self._is_ignored(node.name, node.rel_path, node.is_dir, patterns):
                node.set_checked_recursive(False)

    def apply_search_filter(self, query: str) -> None:
        """Menyaring visibilitas UI tanpa mereset status centang."""
        if not self.root:
            return

        q = query.strip().lower()
        if not q:
            for node in self.flat_nodes:
                node.visible = True
            return

        for node in self.flat_nodes:
            node.visible = False

        for node in self.flat_nodes:
            if q in node.name.lower():
                node.visible = True
                curr = node.parent
                while curr is not None and curr != self.root:
                    curr.visible = True
                    curr.expanded = True
                    curr = curr.parent

    def set_expand_all(self, state: bool) -> None:
        """Membuka (expand) atau menutup (collapse) seluruh folder."""
        for node in self.flat_nodes:
            if node.is_dir:
                node.expanded = state

    def select_all(self, state: bool) -> None:
        """Mencentang atau men-uncheck seluruh item."""
        if self.root:
            self.root.set_checked_recursive(state)

    def get_stats(self) -> Tuple[int, int]:
        """Mengembalikan tuple (jumlah_folder_terpilih, jumlah_file_terpilih)."""
        folders = sum(1 for n in self.flat_nodes if n.is_dir and n.checked)
        files = sum(1 for n in self.flat_nodes if not n.is_dir and n.checked)
        return folders, files