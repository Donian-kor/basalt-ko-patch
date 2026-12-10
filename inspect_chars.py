# -*- coding: utf-8 -*-
"""monitor.js의 side/colophon/drawList 구간을 repr로 확인한다."""
from pathlib import Path

src = (Path(r"C:\basalt\serve\web") / "monitor.js").read_text(encoding="utf-8").splitlines()
for i in list(range(58, 68)) + list(range(148, 215)):
    print(f"{i}: {src[i - 1]!r}")
