#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
from pathlib import Path


def num(v: str) -> float:
    try:
        return float(str(v).replace("%", "").replace(",", "").strip())
    except ValueError:
        return 0.0


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("csv_path", type=Path)
    p.add_argument("--output", "-o", type=Path)
    args = p.parse_args()
    with args.csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    lines = ["# 巡检异常清单", ""]
    flagged = 0
    for row in rows:
        metric = row.get("指标") or row.get("metric") or ""
        prev = num(row.get("昨日值") or row.get("previous") or "0")
        curr = num(row.get("今日值") or row.get("current") or "0")
        change = (curr - prev) / prev if prev else 0
        if prev and abs(change) >= 0.3:
            sev = "P1" if abs(change) >= 0.5 else "P2"
            lines.append(f"- {sev} `{metric}` 变化 {change:.0%}：{prev:g} -> {curr:g}。需要人工复查。")
            flagged += 1
    if not flagged:
        lines.append("- 未发现超过 30% 的基础波动；继续按清单巡检。")
    report = "\n".join(lines) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
