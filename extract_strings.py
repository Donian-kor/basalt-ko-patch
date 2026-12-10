"""Basalt 웹 UI에서 번역 후보 문자열을 추출한다 (사전 작성용 도구).

JS는 문자열 리터럴만 안전하게 훑고, HTML은 텍스트 노드와
title/placeholder/aria-label/alt/content 속성만 본다.
"""
from __future__ import annotations

import re
from collections import Counter
from pathlib import Path

WEB = Path(r"C:\basalt\serve\web")
JS_FILES = ["app.js", "monitor.js", "logs.js"]
HTML_FILES = ["index.html", "monitor.html"]


def js_strings(src: str) -> list[str]:
    """JS 소스에서 문자열 리터럴만 추출한다. 정규식/주석/템플릿 표현식은 건너뛴다."""
    out: list[str] = []
    i, n = 0, len(src)
    prev = ""  # 직전 비공백 문자: 정규식 리터럴 판별용
    while i < n:
        c = src[i]
        if c in " \t\r\n":
            i += 1
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "/":
            j = src.find("\n", i)
            i = n if j < 0 else j + 1
            continue
        if c == "/" and i + 1 < n and src[i + 1] == "*":
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
            continue
        if c == "/" and prev in "=(,:[!&|?{};+" or (c == "/" and not prev):
            j = i + 1
            in_class = False
            while j < n:
                ch = src[j]
                if ch == "\\":
                    j += 2
                    continue
                if ch == "[":
                    in_class = True
                elif ch == "]":
                    in_class = False
                elif ch == "/" and not in_class:
                    j += 1
                    while j < n and src[j].isalpha():
                        j += 1
                    break
                elif ch == "\n":
                    break
                j += 1
            i = j
            continue
        if c in "'\"":
            q = c
            i += 1
            buf: list[str] = []
            while i < n:
                ch = src[i]
                if ch == "\\" and i + 1 < n:
                    nxt = src[i + 1]
                    buf.append({"n": "\n", "t": "\t", "r": "\r"}.get(nxt, nxt))
                    i += 2
                    continue
                if ch == q:
                    i += 1
                    break
                buf.append(ch)
                i += 1
            out.append("".join(buf))
            prev = "'str'"
            continue
        if c == "`":
            i += 1
            buf: list[str] = []
            while i < n:
                ch = src[i]
                if ch == "\\" and i + 1 < n:
                    buf.append(src[i + 1])
                    i += 2
                    continue
                if ch == "`" :
                    i += 1
                    break
                if ch == "$" and i + 1 < n and src[i + 1] == "{":
                    depth = 1
                    i += 2
                    while i < n and depth:
                        if src[i] == "{":
                            depth += 1
                        elif src[i] == "}":
                            depth -= 1
                        elif src[i] in "'\"`":
                            q2 = src[i]
                            i += 1
                            while i < n and src[i] != q2:
                                i += 2 if src[i] == "\\" else 1
                        i += 1
                    buf.append("{}")
                    continue
                buf.append(ch)
                i += 1
            out.append("".join(buf))
            prev = "'str'"
            continue
        prev = c
        i += 1
    return out


def html_strings(src: str) -> list[str]:
    out: list[str] = []
    for m in re.finditer(r">([^<>]+)<", src):
        t = m.group(1).strip()
        if t:
            out.append(t)
    for m in re.finditer(r'(?:title|placeholder|aria-label|alt|content)="([^"]*)"', src):
        t = m.group(1).strip()
        if t:
            out.append(t)
    m = re.search(r"<title>([^<]*)</title>", src)
    if m:
        out.append(m.group(1))
    return out


def candidate(s: str) -> bool:
    if not s or len(s) > 160:
        return False
    if not re.search(r"[A-Za-z]", s):
        return False
    if "://" in s or s.startswith(("/", "#", ".", "--", "data:", "$", "{")):
        return False
    if re.fullmatch(r"[A-Za-z_$][\w$]*", s):
        return False
    if any(x in s for x in ("<", ">", "=", ";", "var(", "function", "\\", "\n")):
        return False
    if s.endswith(("(", ")", ",", ":", "}", "{", ".")):
        return False
    if not (re.search(r"[a-z] [a-z]", s) or re.search(r"[A-Z][a-z]{2,}", s)):
        return False
    return True


def clean(s: str) -> str:
    """템플릿 자리표시자와 과도한 공백을 정리한다."""
    s = re.sub(r"\s*\{\}\s*", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def main() -> None:
    counts: Counter[str] = Counter()
    for name in HTML_FILES:
        for raw in html_strings((WEB / name).read_text(encoding="utf-8")):
            s = clean(raw)
            if candidate(s):
                counts[s] += 1
    for name in JS_FILES:
        for raw in js_strings((WEB / name).read_text(encoding="utf-8")):
            s = clean(raw)
            if candidate(s):
                counts[s] += 1
    lines = [f"{c:3d}  {s}" for s, c in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0].lower()))]
    lines.append(f"\n# 후보 {len(counts)}개")
    out = Path(__file__).with_name("strings_raw.txt")
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"추출 완료: {out} ({len(counts)}개)")


if __name__ == "__main__":
    main()
