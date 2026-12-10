# -*- coding: utf-8 -*-
"""Basalt 엔진 로그(engine.log)를 한국어로 바꿔 보여준다.

- 엔진·로그 파일은 그대로 영어, 화면에 보여줄 때만 ko_log_dict.json으로 치환한다.
- 사용법:
    python -X utf8 ko_log.py                # 마지막 200줄
    python -X utf8 ko_log.py --lines 100    # 마지막 100줄
    python -X utf8 ko_log.py --follow       # 실시간 따라가기 (Ctrl+C 종료)
    python -X utf8 ko_log.py --raw          # 번역 없이 원문 그대로
    python -X utf8 ko_log.py --all          # 번역되지 않고 남은 영문 줄만 표시(사전 보강용)
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

DEFAULT_GLOB = r"C:\Users\donian\.cache\basalt\*\engine.log"


def latest_log(pattern: str) -> Path | None:
    import glob as _glob

    cands = [Path(p) for p in _glob.glob(pattern) if Path(p).is_file()]
    if not cands:
        return None
    return max(cands, key=lambda p: p.stat().st_mtime)


def load_pairs() -> list[tuple[str, str]]:
    p = Path(__file__).with_name("ko_log_dict.json")
    d = json.loads(p.read_text(encoding="utf-8"))
    pairs = d["pairs"] if isinstance(d, dict) else d
    # 긴 조각부터 치환해야 부분 중복이 깨지지 않는다
    return sorted(((str(a), str(b)) for a, b in pairs), key=lambda kv: -len(kv[0]))


class Translator:
    def __init__(self, pairs: list[tuple[str, str]]):
        self.pairs = pairs

    def __call__(self, line: str) -> str:
        for old, new in self.pairs:
            if old in line:
                line = line.replace(old, new)
        return line

    def leftovers(self, line: str) -> bool:
        """번역 사전에 없던 영문 고정 문구가 남아 있으면 True(사전 보강용)."""
        import re

        return bool(re.search(r"\b[a-z]{3,} [a-z]{3,}\b", line))


def tail_lines(path: Path, n: int) -> list[str]:
    with path.open("rb") as f:
        f.seek(0, 2)
        size = f.tell()
        block = 8192
        data = b""
        while size > 0 and data.count(b"\n") <= n:
            step = min(block, size)
            f.seek(size - step)
            data = f.read(step) + data
            size -= step
        lines = data.decode("utf-8", "replace").splitlines()
        return lines[-n:] if len(lines) > n else lines


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--log", default=DEFAULT_GLOB, help="engine.log 경로 또는 글롭(기본: 최신 캐시 폴더)")
    ap.add_argument("--lines", type=int, default=200, help="마지막 N줄 (기본 200)")
    ap.add_argument("--follow", "-f", action="store_true", help="실시간 따라가기")
    ap.add_argument("--raw", action="store_true", help="번역 없이 원문 출력")
    ap.add_argument("--all", action="store_true", help="번역 후에도 영문이 남은 줄만 출력 (사전 보강용)")
    a = ap.parse_args()

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    log = Path(a.log) if "*" not in a.log else latest_log(a.log)
    if not log or not log.is_file():
        print(f"로그 파일을 찾을 수 없습니다: {a.log}")
        return 1

    tr = Translator(load_pairs())
    print(f"# 로그: {log}")
    print("# 사용법: ko_log.bat 100 (최근 100줄) · ko_log.bat follow (실시간) · ko_log.bat raw (원문)")

    for line in tail_lines(log, a.lines):
        out = line if a.raw else tr(line)
        if a.all and not a.raw and (not tr.leftovers(line) or line == tr(line)):
            continue
        print(out)

    if not a.follow:
        return 0

    with log.open("rb") as f:
        f.seek(0, 2)
        while True:
            chunk = f.readline()
            if chunk:
                line = chunk.decode("utf-8", "replace").rstrip("\r\n")
                out = line if a.raw else tr(line)
                if a.all and not a.raw and (not tr.leftovers(line) or line == tr(line)):
                    continue
                print(out, flush=True)
            else:
                time.sleep(0.5)


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except KeyboardInterrupt:
        pass