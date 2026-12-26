from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT_DIR / "src"
ROOT_MAIN = ROOT_DIR / "main.py"
BUILD_DIR = ROOT_DIR / "build"
BUILD_SRC_DIR = BUILD_DIR / "src"

# File entry-point paket yang dipertahankan sebagai .py agar struktur paket tetap dikenali Python
KEEP_AS_PY = {"__init__.py", "__main__.py"}


def clean_previous_artifacts() -> None:
    """Membersihkan hasil kompilasi lama di build/ tanpa menghapus .venv maupun skrip launcher."""
    BUILD_DIR.mkdir(parents=True, exist_ok=True)

    # Hapus folder build/src lama
    if BUILD_SRC_DIR.is_dir():
        shutil.rmtree(BUILD_SRC_DIR)

    # Hapus sisa folder/file build lama jika sebelumnya pernah ter-build langsung di root build/
    if SRC_DIR.is_dir():
        for item in SRC_DIR.iterdir():
            legacy_target = BUILD_DIR / item.name
            if item.is_dir() and legacy_target.is_dir():
                shutil.rmtree(legacy_target)
            elif item.is_file() and legacy_target.is_file():
                legacy_target.unlink()

    # Hapus artefak kompilasi main.* lama di build/
    for old_main in BUILD_DIR.glob("main*.pyd"):
        old_main.unlink()
    for old_pyi in BUILD_DIR.glob("main*.pyi"):
        old_pyi.unlink()


def compile_file_with_nuitka(py_file: Path, output_dir: Path, use_mingw: bool = False) -> None:
    """Mengompilasi satu file .py menjadi ekstensi biner native .pyd menggunakan Nuitka."""
    output_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        sys.executable,
        "-m",
        "nuitka",
        "--module",
        f"--output-dir={output_dir}",
        "--remove-output",
        "--no-pyi-file",
        "--assume-yes-for-downloads",
    ]
    if use_mingw:
        cmd.append("--mingw64")

    cmd.append(str(py_file))

    print(f"[NUITKA] Compiling: {py_file.relative_to(ROOT_DIR)} -> {output_dir.relative_to(ROOT_DIR)}")
    subprocess.run(cmd, check=True)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Compile folder-tree-generator modules into native .pyd binaries using Nuitka."
    )
    parser.add_argument(
        "engine",
        nargs="?",
        default="nuitka",
        help="Engine kompilasi (default: nuitka).",
    )
    parser.add_argument(
        "--mingw64",
        action="store_true",
        help="Gunakan MinGW64 compiler jika Microsoft C++ Build Tools tidak tersedia.",
    )
    args = parser.parse_args()

    if args.engine.lower() != "nuitka":
        raise ValueError(f"Engine tidak didukung: {args.engine}. Gunakan 'nuitka'.")

    if not SRC_DIR.is_dir():
        raise FileNotFoundError(f"Direktori source tidak ditemukan: {SRC_DIR}")
    if not ROOT_MAIN.is_file():
        raise FileNotFoundError(f"File entry-point utama tidak ditemukan: {ROOT_MAIN}")

    clean_previous_artifacts()
    BUILD_SRC_DIR.mkdir(parents=True, exist_ok=True)

    compiled_count = 0
    copied_count = 0

    # 1. Kompilasi seluruh modul di dalam src/ ke build/src/ agar import `from src...` tetap valid
    for src_item in sorted(SRC_DIR.rglob("*")):
        if src_item.is_dir() or "__pycache__" in src_item.parts:
            continue
        if src_item.suffix in {".pyc", ".pyo"}:
            continue

        rel_path = src_item.relative_to(SRC_DIR)
        dest_item = BUILD_SRC_DIR / rel_path
        dest_item.parent.mkdir(parents=True, exist_ok=True)

        if src_item.name in KEEP_AS_PY:
            shutil.copy2(src_item, dest_item)
            copied_count += 1
        elif src_item.suffix == ".py":
            compile_file_with_nuitka(src_item, dest_item.parent, use_mingw=args.mingw64)
            compiled_count += 1
        else:
            # Menyalin file non-Python (.defaultignore, ikon, QSS, dll.) ke build/src/
            shutil.copy2(src_item, dest_item)
            copied_count += 1

    # Pastikan build/src/__init__.py ada agar paket `src` terisolasi penuh di dalam build/
    build_src_init = BUILD_SRC_DIR / "__init__.py"
    if not build_src_init.exists():
        build_src_init.write_text("", encoding="utf-8")
        copied_count += 1

    # 2. Kompilasi root main.py menjadi build/main.<abi>.pyd
    compile_file_with_nuitka(ROOT_MAIN, BUILD_DIR, use_mingw=args.mingw64)
    compiled_count += 1

    # 3. Salin requirements.txt ke build/ agar siap untuk distribusi ke mesin klien
    root_req = ROOT_DIR / "requirements.txt"
    if root_req.is_file():
        shutil.copy2(root_req, BUILD_DIR / "requirements.txt")
        copied_count += 1

    print("=" * 64)
    print("[SUCCESS] Build Nuitka selesai!")
    print(f"          Modul terkompilasi (.pyd) : {compiled_count}")
    print(f"          File pendukung disalin    : {copied_count}")
    print(f"          Lokasi output             : {BUILD_DIR}")
    print("=" * 64)


if __name__ == "__main__":
    main()