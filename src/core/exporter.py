from typing import List, Optional, Tuple
from src.models.tree_node import TreeNode


class MarkdownExporter:
    """Bertanggung jawab membangun output string Markdown dari struktur TreeNode."""

    @classmethod
    def generate_markdown(cls, root: Optional[TreeNode], stats: Tuple[int, int]) -> str:
        """Menghasilkan string dokumen Markdown lengkap."""
        if not root:
            return "# Project Structure\n\nPilih folder terlebih dahulu untuk melihat pratinjau."

        lines: List[str] = [f"{root.name}/"]
        cls._build_ascii_lines(root, prefix="", lines=lines)

        folder_count, file_count = stats
        ascii_block = "\n".join(lines)

        return (
            f"# Project Structure: {root.name}\n\n"
            f"```text\n"
            f"{ascii_block}\n"
            f"```\n\n"
            f"**Ringkasan:** {folder_count} folder, {file_count} file disertakan.\n"
        )

    @classmethod
    def _build_ascii_lines(cls, node: TreeNode, prefix: str, lines: List[str]) -> None:
        """Membangun baris konektor ASCII secara rekursif hanya untuk item yang dicentang."""
        checked_children = [child for child in node.children if child.checked]
        total = len(checked_children)

        for idx, child in enumerate(checked_children):
            is_last = idx == (total - 1)
            connector = "└── " if is_last else "├── "
            display_name = f"{child.name}/" if child.is_dir else child.name
            lines.append(f"{prefix}{connector}{display_name}")

            if child.is_dir:
                extension = "    " if is_last else "│   "
                cls._build_ascii_lines(child, prefix=prefix + extension, lines=lines)
