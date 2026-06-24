#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
from pathlib import Path

FIELDS = {
    "name": ["达人", "博主", "creator", "name"],
    "platform": ["平台", "platform"],
    "profile_url": ["主页", "链接", "url", "profile"],
    "city": ["城市", "city"],
    "area": ["商圈", "区域", "area"],
    "tags": ["标签", "品类", "内容", "tags"],
    "followers": ["粉丝", "followers"],
    "engagement": ["互动", "点赞", "收藏", "评论", "engagement"],
    "price": ["报价", "价格", "price", "fee"],
    "status": ["状态", "stage", "status"],
    "next_step": ["下一步", "next"],
    "owner": ["负责人", "owner"],
    "risk": ["风险", "备注", "risk"],
}

REQUIRED = ["name", "platform", "profile_url", "city", "tags", "status", "next_step", "owner"]


def norm(value: str) -> str:
    return value.strip().lower().replace(" ", "").replace("_", "")


def read_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    for encoding in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            with path.open("r", encoding=encoding, newline="") as f:
                reader = csv.DictReader(f)
                return list(reader.fieldnames or []), list(reader)
        except UnicodeDecodeError:
            continue
    raise RuntimeError(f"无法读取 {path}")


def detect(header: list[str]) -> dict[str, str]:
    normalized = {norm(h): h for h in header}
    found: dict[str, str] = {}
    for key, aliases in FIELDS.items():
        for alias in aliases:
            a = norm(alias)
            for nh, raw in normalized.items():
                if a in nh:
                    found[key] = raw
                    break
            if key in found:
                break
    return found


def filled_rate(rows: list[dict[str, str]], column: str | None) -> float:
    if not rows or not column:
        return 0.0
    filled = sum(1 for row in rows if str(row.get(column, "")).strip())
    return filled / len(rows)


def render(path: Path, header: list[str], rows: list[dict[str, str]], found: dict[str, str]) -> str:
    lines = ["# 达人建联表体检", ""]
    lines.append(f"- 文件：`{path.name}`")
    lines.append(f"- 行数：{len(rows)}")
    lines.append(f"- 已识别字段：{', '.join(f'{k}={v}' for k, v in sorted(found.items())) or '无'}")
    missing = [key for key in REQUIRED if key not in found]
    lines.append(f"- 缺失关键字段：{', '.join(missing) if missing else '无明显缺口'}")
    lines.extend(["", "## 管道健康度", ""])
    for key in ["profile_url", "city", "tags", "price", "status", "next_step", "owner", "risk"]:
        rate = filled_rate(rows, found.get(key))
        lines.append(f"- {key}: {rate:.0%} 已填写")
    lines.extend(["", "## 建议", ""])
    if "profile_url" not in found:
        lines.append("- 补达人主页链接，否则无法复查内容真实性。")
    if "city" not in found or "area" not in found:
        lines.append("- 补城市/商圈，本地生活达人不能只按粉丝量筛选。")
    if "status" not in found or "next_step" not in found:
        lines.append("- 补状态和下一步动作，否则建联管道会停在聊天记录里。")
    if "price" not in found:
        lines.append("- 补报价或报价状态，后续才能接毛利和核销测算。")
    if not any(line.startswith("- 补") for line in lines[-5:]):
        lines.append("- 字段结构基本可用，下一步按 A/B/C 分级筛选。")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_path", type=Path)
    parser.add_argument("--output", "-o", type=Path)
    args = parser.parse_args()
    header, rows = read_csv(args.csv_path)
    report = render(args.csv_path, header, rows, detect(header))
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
