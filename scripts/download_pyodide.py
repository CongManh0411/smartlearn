"""
Tải trọn bộ Pyodide v0.26.4 (core runtime + numpy, pandas, scikit-learn và các gói phụ thuộc)
về thư mục `app/static/pyodide/` để SmartLearn Coding Lab chạy 100% offline / mạng yếu.

Cách chạy:
    .venv\\Scripts\\python.exe scripts/download_pyodide.py
"""

from __future__ import annotations

import json
import sys
import urllib.error
import urllib.request
from collections import deque
from pathlib import Path

PYODIDE_VERSION = "0.26.4"
CDN_BASE = f"https://cdn.jsdelivr.net/pyodide/v{PYODIDE_VERSION}/full"
TARGET_DIR = Path(__file__).resolve().parent.parent / "app" / "static" / "pyodide"

CORE_FILES = [
    "pyodide.js",
    "pyodide.mjs",
    "pyodide.asm.js",
    "pyodide.asm.wasm",
    "python_stdlib.zip",
    "pyodide-lock.json",
]

REQUESTED_PACKAGES = [
    "numpy",
    "pandas",
    "scikit-learn",
    "sqlite3",
]


def download_file(url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 0:
        return
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "SmartLearn-Pyodide-Fetcher/1.0"},
    )
    tmp = dest.with_suffix(dest.suffix + ".part")
    with urllib.request.urlopen(req, timeout=120) as resp, tmp.open("wb") as out:
        while True:
            chunk = resp.read(1024 * 256)
            if not chunk:
                break
            out.write(chunk)
    tmp.replace(dest)


def collect_package_files(lock_path: Path, root_packages: list[str]) -> list[str]:
    lock_data = json.loads(lock_path.read_text(encoding="utf-8"))
    packages_map: dict[str, dict] = lock_data.get("packages", {})

    # Hỗ trợ ánh xạ tên import -> tên package chuẩn trong pyodide-lock.json
    import_to_pkg: dict[str, str] = {}
    for pkg_name, meta in packages_map.items():
        import_to_pkg[pkg_name.lower()] = pkg_name
        for imp in meta.get("imports", []):
            import_to_pkg[imp.lower()] = pkg_name

    visited: set[str] = set()
    queue: deque[str] = deque()
    for name in root_packages:
        resolved = import_to_pkg.get(name.lower(), name)
        if resolved in packages_map and resolved not in visited:
            visited.add(resolved)
            queue.append(resolved)

    files: list[str] = []
    while queue:
        pkg_name = queue.popleft()
        meta = packages_map[pkg_name]
        file_name = meta.get("file_name")
        if file_name:
            files.append(file_name)
        for dep in meta.get("depends", []):
            dep_resolved = import_to_pkg.get(dep.lower(), dep)
            if dep_resolved in packages_map and dep_resolved not in visited:
                visited.add(dep_resolved)
                queue.append(dep_resolved)

    return files


def main() -> int:
    TARGET_DIR.mkdir(parents=True, exist_ok=True)
    print(f"[Pyodide] Tải Pyodide v{PYODIDE_VERSION} vào: {TARGET_DIR}")

    for idx, fname in enumerate(CORE_FILES, start=1):
        dest = TARGET_DIR / fname
        url = f"{CDN_BASE}/{fname}"
        print(f"  [Core {idx}/{len(CORE_FILES)}] {fname} ...", end=" ", flush=True)
        download_file(url, dest)
        print(f"OK ({dest.stat().st_size / (1024 * 1024):.2f} MB)")

    lock_path = TARGET_DIR / "pyodide-lock.json"
    pkg_files = collect_package_files(lock_path, REQUESTED_PACKAGES)
    print(
        f"[Pyodide] Cần tải {len(pkg_files)} gói bánh xe cho {', '.join(REQUESTED_PACKAGES)} "
        "(gồm đầy đủ phụ thuộc):"
    )

    for idx, fname in enumerate(pkg_files, start=1):
        dest = TARGET_DIR / fname
        url = f"{CDN_BASE}/{fname}"
        print(f"  [Pkg {idx}/{len(pkg_files)}] {fname} ...", end=" ", flush=True)
        download_file(url, dest)
        print(f"OK ({dest.stat().st_size / (1024 * 1024):.2f} MB)")

    total_mb = sum(f.stat().st_size for f in TARGET_DIR.rglob("*") if f.is_file()) / (1024 * 1024)
    print(f"[Pyodide] Hoàn tất! Tổng dung lượng offline: {total_mb:.2f} MB tại {TARGET_DIR}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except urllib.error.URLError as exc:
        print(f"\n[LỖI MẠNG] Không tải được Pyodide từ {CDN_BASE}: {exc}", file=sys.stderr)
        raise SystemExit(1)
