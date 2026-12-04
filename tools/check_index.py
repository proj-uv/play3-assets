#!/usr/bin/env python3
"""GitHub Pages용 index 파일 존재 검사 (표준 라이브러리만 사용).

디렉터리 URL(`/path/`)은 index.html 또는 index.json 이 없으면 404가 된다.
배포 대상 디렉터리에 둘 중 하나가 있는지 확인한다.

사용법:
    python3 tools/check_index.py [디렉터리 ...]
    (인자가 없으면 저장소 루트부터 전체를 검사한다)
"""

import sys
from pathlib import Path

SKIP_DIRS = {".git", ".github", "node_modules"}
INDEX_NAMES = ("index.html", "index.json")


def has_index(directory: Path) -> bool:
    return any((directory / name).is_file() for name in INDEX_NAMES)


def collect_dirs(args):
    targets = [Path(a) for a in args] or [Path(".")]
    dirs = []
    for target in targets:
        if not target.exists():
            print(f"{target}: path not found")
            sys.exit(1)
        if target.is_file():
            target = target.parent
        # 루트(또는 지정 디렉터리) 자체도 검사한다
        if not SKIP_DIRS.intersection(target.resolve().parts):
            dirs.append(target)
        for path in sorted(target.rglob("*")):
            if not path.is_dir():
                continue
            if SKIP_DIRS.intersection(path.parts):
                continue
            dirs.append(path)
    # 중복 제거, 경로 순
    seen = set()
    unique = []
    for d in dirs:
        key = d.resolve()
        if key in seen:
            continue
        seen.add(key)
        unique.append(d)
    return unique


def main():
    dirs = collect_dirs(sys.argv[1:])
    if not dirs:
        print("No directories to check.")
        return 0

    missing = []
    for directory in dirs:
        rel = directory.as_posix()
        if rel in (".", ""):
            rel = "."
        if has_index(directory):
            print(f"OK   {rel}/")
        else:
            missing.append(rel)
            print(f"FAIL {rel}/ (missing {' or '.join(INDEX_NAMES)})")

    if missing:
        print("\nMissing index files:")
        for path in missing:
            print(f"  - {path}/")
        print(
            "\nGitHub Pages returns 404 for directories without "
            "index.html or index.json."
        )
        return 1

    print("\nAll directories have an index file.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
