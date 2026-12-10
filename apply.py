# -*- coding: utf-8 -*-
"""Basalt 웹 UI 한국어 패치 적용/복원/진단.

사용법:
  python -X utf8 apply.py            # 패치 적용 (원본 자동 백업)
  python -X utf8 apply.py restore    # 마지막 적용 직전 원본으로 복원
  python -X utf8 apply.py check      # 현재 파일 기준 미번역(미적중) 문구 진단

대상 폴더는 인수로 바꿀 수 있다:  python apply.py --web C:\\basalt\\serve\\web
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from pathlib import Path

PATCH_DIR = Path(__file__).resolve().parent
DEFAULT_WEB = Path(r"C:\basalt\serve\web")
FILES = ["index.html", "monitor.html", "app.js", "monitor.js"]
STATE = PATCH_DIR / "state.json"
BACKUP = PATCH_DIR / "backup"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def load_state() -> dict:
    return json.loads(STATE.read_text("utf-8")) if STATE.exists() else {}


def save_state(s: dict) -> None:
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")


def node_check(files: list[Path]) -> bool:
    """node가 있으면 JS 문법을 검사한다. 없으면 생략(True)."""
    if shutil.which("node") is None:
        print("  (node 미발견 — JS 문법 검사 생략)")
        return True
    ok = True
    for f in files:
        r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True)
        if r.returncode != 0:
            ok = False
            print(f"  [문법 오류] {f.name}: {r.stderr.strip()[:300]}")
    if ok:
        print("  node --check 통과")
    return ok


def cmd_apply(web: Path) -> int:
    dic = json.loads((PATCH_DIR / "ko_dict.json").read_text(encoding="utf-8"))
    state = load_state()
    BACKUP.mkdir(exist_ok=True)
    patched: list[Path] = []
    fail = False

    for name in FILES:
        target = web / name
        if not target.is_file():
            print(f"[건너뜀] {name}: 파일 없음")
            continue
        cur = target.read_bytes()
        cur_hash = sha(cur)
        # 이미 우리가 패치한 파일이면(사전에만 항목이 추가된 경우) 백업을 덮어쓰지 않고
        # 사전만 다시 적용한다. 원본은 이때 손대지 않는다.
        already = state.get(name, {}).get("after") == cur_hash
        if not already:
            shutil.copyfile(target, BACKUP / name)
        # Basalt 웹 파일은 CRLF 줄바꿈을 쓴다. 사전은 LF 기준으로 적혀 있으므로
        # 치환 전에 줄바꿈을 LF로 통일한다(검사 도구와 같은 기준).
        text = cur.decode("utf-8").replace("\r\n", "\n")
        ok = miss = 0
        for old, new in dic.get(name, []):
            # 이미 번역돼 있으면(치환 결과가 파일에 존재) 건너뛴다: 코드를 추가하는
            # 항목이 중복 삽입되어 문법이 깨지는 것을 막는다.
            if old in text and new not in text:
                text = text.replace(old, new)
                ok += 1
            elif not already and old not in text:
                miss += 1
                print(f"  [미적중·영어 유지] {name}: {old[:70]}")
        if ok == 0 and already:
            print(f"[이미 적용] {name}")
            continue
        target.write_bytes(text.encode("utf-8"))
        patched.append(target)
        state[name] = {"before": state.get(name, {}).get("before", cur_hash),
                       "after": sha(target.read_bytes())}
        print(f"[적용] {name}: {ok}개 치환" + ("" if not already else " (사전 보강)"))

    save_state(state)
    if patched:
        js = [p for p in patched if p.suffix == ".js"]
        if js and not node_check(js):
            fail = True
        print("완료 — 브라우저에서 Ctrl+F5로 새로고침하세요. (서버 재시작 불필요)")
    else:
        print("변경된 파일 없음.")
    return 1 if fail else 0


def cmd_restore(web: Path) -> int:
    state = load_state()
    if not BACKUP.is_dir():
        print("백업 폴더가 없습니다. 적용 이력이 없거나 이미 지워졌습니다.")
        return 1
    n = 0
    for name in FILES:
        src = BACKUP / name
        if not src.is_file():
            continue
        shutil.copyfile(src, web / name)
        state.pop(name, None)
        n += 1
        print(f"[복원] {name}")
    save_state(state)
    print(f"완료 — {n}개 파일을 마지막 적용 직전 상태로 되돌렸습니다.")
    return 0


def cmd_check(web: Path) -> int:
    dic = json.loads((PATCH_DIR / "ko_dict.json").read_text(encoding="utf-8"))
    state = load_state()
    total = stale = 0
    for name in FILES:
        target = web / name
        if not target.is_file():
            continue
        cur_hash = sha(target.read_bytes())
        pairs = dic.get(name, [])
        total += len(pairs)
        if state.get(name, {}).get("after") == cur_hash:
            print(f"{name}: 패치 적용 중, 사전 {len(pairs)}개")
            continue
        text = target.read_text(encoding="utf-8")
        miss = [old for old, _ in pairs if old not in text]
        stale += len(miss)
        print(f"{name}: 미적중 {len(miss)}/{len(pairs)}"
              + ("" if state.get(name) else " (아직 패치 전)"))
        for old in miss:
            print(f"  - {old[:90]}")
    print(f"\n총 {total}개 중 미적중 {stale}개"
          + (" — Basalt가 업데이트되어 일부 문구가 바뀌었습니다. build_dict.py의 해당 좌변을 새 문구로 고치세요."
             if stale else ""))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", nargs="?", default="apply",
                    choices=["apply", "restore", "check"])
    ap.add_argument("--web", type=Path, default=DEFAULT_WEB)
    a = ap.parse_args()
    if not (a.web / "index.html").is_file():
        print(f"웹 폴더를 찾을 수 없습니다: {a.web}")
        print("  --web C:\\basalt\\serve\\web 처럼 지정하거나, Basalt 설치 위치를 확인하세요.")
        return 1
    return {"apply": cmd_apply, "restore": cmd_restore, "check": cmd_check}[a.mode](a.web)


if __name__ == "__main__":
    sys.exit(main())
