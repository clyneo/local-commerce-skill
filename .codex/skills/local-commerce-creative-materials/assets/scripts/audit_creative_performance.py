#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
from pathlib import Path

ALIASES = {
    "creative_id": ["素材", "内容id", "笔记", "视频", "creative", "content"],
    "platform": ["平台", "platform"],
    "title": ["标题", "title"],
    "keyword": ["关键词", "搜索词", "keyword", "query"],
    "spend": ["花费", "消耗", "spend", "cost"],
    "impressions": ["曝光", "展示", "impressions"],
    "clicks": ["点击", "clicks"],
    "leads": ["线索", "私信", "咨询", "leads"],
    "orders": ["订单", "支付", "orders"],
    "redemptions": ["核销", "到店", "redemptions"],
}


def norm(v: str) -> str:
    return v.strip().lower().replace(" ", "").replace("_", "")


def read_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    for enc in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            with path.open("r", encoding=enc, newline="") as f:
                r = csv.DictReader(f)
                return list(r.fieldnames or []), list(r)
        except UnicodeDecodeError:
            continue
    raise RuntimeError(f"无法读取 {path}")


def detect(header: list[str]) -> dict[str, str]:
    n = {norm(h): h for h in header}
    out = {}
    for key, aliases in ALIASES.items():
        for alias in aliases:
            a = norm(alias)
            for nh, raw in n.items():
                if a in nh:
                    out[key] = raw
                    break
            if key in out:
                break
    return out


def number(row: dict[str, str], col: str | None) -> float:
    if not col:
        return 0.0
    raw = str(row.get(col, "")).replace(",", "").replace("%", "").strip()
    try:
        return float(raw)
    except ValueError:
        return 0.0


def render(path: Path, rows: list[dict[str, str]], cols: dict[str, str]) -> str:
    lines = ["# 创意素材表现体检", ""]
    lines.append(f"- 文件：`{path.name}`")
    lines.append(f"- 行数：{len(rows)}")
    lines.append(f"- 已识别字段：{', '.join(f'{k}={v}' for k, v in sorted(cols.items())) or '无'}")
    missing = [k for k in ["creative_id", "impressions", "clicks", "orders"] if k not in cols]
    lines.append(f"- 缺失关键字段：{', '.join(missing) if missing else '无明显缺口'}")
    lines.extend(["", "## 规则提示", ""])
    flagged = 0
    for row in rows[:200]:
        name = row.get(cols.get("creative_id", ""), row.get(cols.get("title", ""), "未命名素材"))
        imp = number(row, cols.get("impressions"))
        clicks = number(row, cols.get("clicks"))
        spend = number(row, cols.get("spend"))
        orders = number(row, cols.get("orders"))
        leads = number(row, cols.get("leads"))
        ctr = clicks / imp if imp else 0
        if imp >= 3000 and ctr < 0.01:
            lines.append(f"- `{name}` 曝光较高但 CTR 低，优先改封面/标题/前 3 秒。")
            flagged += 1
        if clicks >= 100 and orders == 0 and leads == 0:
            lines.append(f"- `{name}` 有点击但无咨询/订单，检查套餐承接、价格和信任证据。")
            flagged += 1
        if spend >= 300 and orders == 0:
            lines.append(f"- `{name}` 已消耗但无订单，暂停前需人工确认是否仍有辅助搜索价值。")
            flagged += 1
    if not flagged:
        lines.append("- 未触发基础异常规则。下一步按平台、关键词和素材方向分组复盘。")
    return "\n".join(lines) + "\n"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("csv_path", type=Path)
    p.add_argument("--output", "-o", type=Path)
    args = p.parse_args()
    header, rows = read_rows(args.csv_path)
    report = render(args.csv_path, rows, detect(header))
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
