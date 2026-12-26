from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class TreeNode:
    """Merepresentasikan satu simpul (folder atau file) dalam hierarki direktori."""
    name: str
    full_path: str
    rel_path: str
    is_dir: bool
    depth: int
    parent: Optional["TreeNode"] = None
    children: List["TreeNode"] = field(default_factory=list)
    checked: bool = True
    visible: bool = True
    expanded: bool = True  # State baru untuk Expand/Collapse

    def set_checked_recursive(self, state: bool) -> None:
        """Mengubah status centang node ini beserta seluruh turunannya secara rekursif."""
        self.checked = state
        for child in self.children:
            child.set_checked_recursive(state)

    def update_ancestors_state(self) -> None:
        """Memastikan folder induk ikut tercentang jika salah satu anaknya dicentang."""
        if self.checked and self.parent is not None:
            curr = self.parent
            while curr is not None:
                curr.checked = True
                curr = curr.parent

    def is_effectively_visible(self) -> bool:
        """
        Node tampil di UI jika:
        1. Node tersebut lolos filter pencarian (`self.visible == True`), DAN
        2. Seluruh folder induk di atasnya dalam keadaan terbuka (`expanded == True`).
        """
        if not self.visible:
            return False
        curr = self.parent
        while curr is not None:
            if not curr.expanded:
                return False
            curr = curr.parent
        return True