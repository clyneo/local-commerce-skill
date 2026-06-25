#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
from pathlib import Path

KEYS = {
    "date": ["日期", "date"],
    "store": ["门店", "store"],
    "platform": ["平台", "platform"],
    "service": ["项目", "套餐", "service"],
    "paid_orders": ["支付订单", "订单"],
    "paid_gmv": ["支付gmv", "支付金额", "gmv"],
    "redemptions": ["核销订单", "核销"],
    "redeemed_gmv": ["核销gmv", "核销金额"],
    "refund": ["退款"],
    "ad_spend": ["广告花费", "投放花费", "消耗"],
    "creator_spend": ["达人花费", "达人"],
    "cost": ["成本", "直接成本"],
}


def norm(x: str) -> str:
    return x.lower().replace(" ", "").replace("_", "")


def read_header(path: Path) -> list[str]:
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            with path.open("r", encoding=enc, newline="") as f:
                return list(csv.DictReader(f).fieldnames or [])
        except UnicodeDecodeError:
            continue
    raise RuntimeError(f"无法读取 {path}")


def detect(header: list[str]) -> dict[str, str]:
    n = {norm(h): h for h in header}
    out = {}
    for k, aliases in KEYS.items():
        for alias in aliases:
            a = norm(alias)
            for nh, raw in n.items():
                if a in nh:
                    out[k] = raw
                    break
            if k in out:
                break
    return out


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("csv_path", type=Path)
    p.add_argument("--output", "-o", type=Path)
    args = p.parse_args()
    found = detect(read_header(args.csv_path))
    required = ["date", "store", "service", "paid_gmv", "redemptions", "refund", "ad_spend", "cost"]
    missing = [k for k in required if k not in found]
    lines = [
        "# 经营分析字段体检",
        "",
        f"- 文件：`{args.csv_path.name}`",
        f"- 已识别字段：{', '.join(f'{k}={v}' for k, v in sorted(found.items())) or '无'}",
        f"- 缺失关键字段：{', '.join(missing) if missing else '无明显缺口'}",
    ]
    if "paid_gmv" in found and "redemptions" not in found:
        lines.append("- 有支付口径但缺核销口径，不能直接判断到店收入。")
    if "cost" not in found:
        lines.append("- 缺成本字段，只能分析 GMV，不能精确分析利润。")
    report = "\n".join(lines) + "\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
