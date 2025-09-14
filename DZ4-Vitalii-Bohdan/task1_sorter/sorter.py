#!/usr/bin/env python3
"""
Рекурсивно обходить вихідну директорію та копіює всі файли у директорію призначення,
розкладаючи їх по підпапках за розширенням файлу.

Використання:
    python sorter.py SRC_DIR [DEST_DIR]
де DEST_DIR за замовчуванням = "dist"

Приклади:
    python sorter.py ./testdata
    python sorter.py ./testdata ./output
"""
from __future__ import annotations
import argparse
import shutil
from pathlib import Path
import sys

def unique_target_path(target: Path) -> Path:
    """Якщо файл вже існує у місці призначення — додаємо суфікс _1, _2, ..."""
    if not target.exists():
        return target
    stem, suffix = target.stem, target.suffix
    parent = target.parent
    i = 1
    while True:
        candidate = parent / f"{stem}_{i}{suffix}"
        if not candidate.exists():
            return candidate
        i += 1

def copy_file_to_ext_dir(file_path: Path, dest_root: Path) -> None:
    ext = file_path.suffix.lower().lstrip(".") or "_no_ext"
    target_dir = dest_root / ext
    target_dir.mkdir(parents=True, exist_ok=True)
    target = unique_target_path(target_dir / file_path.name)
    shutil.copy2(file_path, target)

def walk_and_copy(src_dir: Path, dest_root: Path) -> None:
    try:
        with os.scandir(src_dir) as it:  # використаємо os.scandir для швидкості
            for entry in it:
                try:
                    p = Path(entry.path)
                    if entry.is_dir(follow_symlinks=False):
                        walk_and_copy(p, dest_root)
                    elif entry.is_file(follow_symlinks=False):
                        copy_file_to_ext_dir(p, dest_root)
                except PermissionError:
                    print(f"[WARN] Немає доступу: {p}")
                except FileNotFoundError:
                    print(f"[WARN] Не знайдено (ймовірно, переміщено): {p}")
    except PermissionError:
        print(f"[WARN] Немає доступу до директорії: {src_dir}")

# os імпортуємо після оголошення функції, щоб підкреслити використання тільки тут
import os  # noqa: E402

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Рекурсивне сортування файлів за розширеннями")
    parser.add_argument("src", type=Path, help="Шлях до вихідної директорії")
    parser.add_argument("dest", type=Path, nargs="?", default=Path("dist"), help="Шлях до директорії призначення (за замовчуванням: dist)")
    return parser.parse_args()

def main() -> int:
    args = parse_args()
    src: Path = args.src
    dest: Path = args.dest

    if not src.exists() or not src.is_dir():
        print(f"[ERROR] Вихідна директорія не існує або це не директорія: {src}")
        return 2

    dest.mkdir(parents=True, exist_ok=True)

    try:
        walk_and_copy(src, dest)
    except Exception as e:  # фінальна страховка
        print(f"[ERROR] Непередбачена помилка: {e}")
        return 1

    print(f"Готово! Файли скопійовано до: {dest}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
