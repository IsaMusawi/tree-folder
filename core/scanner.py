import os
from typing import List, Optional, Set, Tuple
from models.tree_node import TreeNode

SYSTEM_FOLDERS: Set[str] = {".git", "__pycache__", "node_modules", ".venv", ".DS_Store"}


class DirectoryScanner:
    """Mengelola pemindaian direktori, filter pencarian, dan kalkulasi statistik."""

    def __init__(self) -> None:
        self.root: Optional[TreeNode] = None
        self.flat_nodes: List[TreeNode] = []

    def load_directory(self, root_path: str) -> None:
        """Memindai direktori dari root_path dan menyusun pohon node."""
        root_name = os.path.basename(os.path.normpath(root_path)) or root_path
        self.root = TreeNode(
            name=root_name,
            full_path=root_path,
            rel_path=".",
            is_dir=True,
            depth=0,
            checked=True,
        )
        self.flat_nodes = []
        self._scan_recursive(self.root)

    def _scan_recursive(self, current_node: TreeNode) -> None:
        """Memindai subdirektori secara rekursif dan menangani PermissionError."""
        try:
            entries = list(os.scandir(current_node.full_path))
        except (PermissionError, OSError):
            return

        dirs = []
        files = []
        for entry in entries:
            try:
                if entry.is_dir(follow_symlinks=False):
                    dirs.append(entry)
                else:
                    files.append(entry)
            except OSError:
                continue

        # Urutkan folder terlebih dahulu (alfabetis), lalu file (alfabetis)
        dirs.sort(key=lambda e: e.name.lower())
        files.sort(key=lambda e: e.name.lower())

        for entry in dirs + files:
            is_dir = entry.is_dir(follow_symlinks=False)
            rel_path = os.path.relpath(entry.path, self.root.full_path).replace("\\", "/")
            child_node = TreeNode(
                name=entry.name,
                full_path=entry.path,
                rel_path=rel_path,
                is_dir=is_dir,
                depth=current_node.depth + 1,
                parent=current_node,
                checked=True,
            )
            current_node.children.append(child_node)
            self.flat_nodes.append(child_node)

            if is_dir:
                self._scan_recursive(child_node)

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
                    curr = curr.parent

    def select_all(self, state: bool) -> None:
        """Mencentang atau men-uncheck seluruh item."""
        if self.root:
            self.root.set_checked_recursive(state)

    def uncheck_system_folders(self) -> None:
        """Men-uncheck folder sistem bawaan secara manual."""
        for node in self.flat_nodes:
            if node.name in SYSTEM_FOLDERS:
                node.set_checked_recursive(False)

    def get_stats(self) -> Tuple[int, int]:
        """Mengembalikan tuple (jumlah_folder_terpilih, jumlah_file_terpilih)."""
        folders = sum(1 for n in self.flat_nodes if n.is_dir and n.checked)
        files = sum(1 for n in self.flat_nodes if not n.is_dir and n.checked)
        return folders, files
