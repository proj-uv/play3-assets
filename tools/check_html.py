#!/usr/bin/env python3
"""HTML 문법 검사 스크립트 (표준 라이브러리만 사용).

저장소의 HTML 파일은 <html>/<body> 없이 본문 조각 형태이므로
전체 문서 검증기 대신 아래 항목만 검사한다.

- UTF-8 인코딩
- 여는 태그/닫는 태그 짝 불일치 (닫히지 않은 태그, 짝 없는 닫는 태그)

사용법:
    python3 tools/check_html.py [파일 또는 디렉터리 ...]
    (인자가 없으면 저장소 전체의 *.html 을 검사한다)
"""

import sys
from html.parser import HTMLParser
from pathlib import Path

# 닫는 태그가 없는 요소 (void elements)
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}

# 닫는 태그를 생략해도 되는 요소
OPTIONAL_END_TAGS = {
    "p", "li", "dt", "dd", "tr", "td", "th",
    "thead", "tbody", "tfoot", "option", "optgroup", "colgroup",
}

SKIP_DIRS = {".git", "node_modules"}


class TagBalanceChecker(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []  # (tag, line)
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID_TAGS:
            self.stack.append((tag, self.getpos()[0]))

    def handle_startendtag(self, tag, attrs):
        # <tag /> 형태: 스택에 넣지 않는다
        pass

    def handle_endtag(self, tag):
        line = self.getpos()[0]
        if tag in VOID_TAGS:
            return
        if not any(t == tag for t, _ in self.stack):
            self.errors.append(f"line {line}: unexpected closing tag </{tag}>")
            return
        while self.stack:
            top, top_line = self.stack.pop()
            if top == tag:
                break
            if top not in OPTIONAL_END_TAGS:
                self.errors.append(
                    f"line {top_line}: <{top}> is not closed (before </{tag}> at line {line})"
                )

    def finish(self):
        for tag, line in self.stack:
            if tag not in OPTIONAL_END_TAGS:
                self.errors.append(f"line {line}: <{tag}> is not closed")


def check_file(path):
    try:
        text = path.read_bytes().decode("utf-8")
    except UnicodeDecodeError as e:
        return [f"not valid UTF-8 ({e})"]
    checker = TagBalanceChecker()
    checker.feed(text)
    checker.close()
    checker.finish()
    return checker.errors


def collect_files(args):
    targets = [Path(a) for a in args] or [Path(".")]
    files = []
    for target in targets:
        if target.is_dir():
            files.extend(
                p for p in sorted(target.rglob("*.html"))
                if not SKIP_DIRS.intersection(p.parts)
            )
        elif target.is_file():
            files.append(target)
        else:
            print(f"{target}: file not found")
            sys.exit(1)
    return files


def main():
    files = collect_files(sys.argv[1:])
    if not files:
        print("No HTML files found.")
        return 0

    failed = False
    for path in files:
        errors = check_file(path)
        if errors:
            failed = True
            print(f"FAIL {path.as_posix()}")
            for err in errors:
                print(f"  - {err}")
        else:
            print(f"OK   {path.as_posix()}")

    if failed:
        print("\nHTML syntax check failed.")
        return 1
    print("\nAll HTML files are valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
