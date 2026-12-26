from __future__ import annotations

import os
import sys
from pathlib import Path

BUILD_DIR = Path(__file__).resolve().parent
ROOT_DIR = BUILD_DIR.parent

os.chdir(BUILD_DIR)

# Isolasi runtime: blokir folder root proyek (.. yang berisi main.py & src/*.py) dari sys.path
blocked_paths = {ROOT_DIR.resolve()}
cleaned_sys_path: list[str] = []
for entry in sys.path:
    try:
        resolved = Path(entry or ".").resolve()
        if resolved in blocked_paths:
            continue
    except OSError:
        pass
    cleaned_sys_path.append(entry)

sys.path = [str(BUILD_DIR), *cleaned_sys_path]


def launch() -> None:
    import main as app_main
    import src.core.scanner as scanner_mod

    print(f"[BUILD RUNTIME] Loaded main    from: {app_main.__file__}")
    print(f"[BUILD RUNTIME] Loaded scanner from: {scanner_mod.__file__}")

    app_main.main()


if __name__ == "__main__":
    launch()