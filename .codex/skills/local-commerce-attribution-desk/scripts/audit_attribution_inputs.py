#!/usr/bin/env python3
"""Audit local-commerce attribution CSV inputs.

The script does not mutate source files. It inspects column names, guesses table
types, detects join keys, and reports attribution-readiness gaps.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


ALIASES = {
    "date": ["date", "日期", "时间", "day", "dt"],
    "platform": ["platform", "平台", "来源平台", "投放渠道"],
    "store": ["store", "门店", "店铺", "poi"],
    "service": ["service", "项目", "套餐", "商品", "团购", "package"],
    "campaign": ["campaign", "计划", "广告计划", "推广计划", "单元"],
    "content_id": ["content_id", "素材", "视频", "直播间", "笔记", "note", "creative"],
    "keyword": ["keyword", "关键词", "搜索词", "query", "search"],
    "spend": ["spend", "花费", "消耗", "成本", "cost"],
    "impressions": ["impressions", "曝光", "展示"],
    "clicks": ["clicks", "点击"],
    "lead_id": ["lead_id", "线索id", "线索编号", "表单id"],
    "leads": ["leads", "线索", "私信", "电话", "咨询"],
    "order_id": ["order_id", "订单号", "订单id", "平台订单号"],
    "coupon_id": ["coupon_id", "券码", "券id", "voucher", "voucher_id", "核销码"],
    "redemption_id": ["redemption_id", "核销id", "核销编号"],
    "phone_hash": ["phone_hash", "手机号哈希", "手机哈希", "客户id", "会员id"],
    "paid_at": ["paid_at", "支付时间", "下单时间", "成交时间"],
    "redeemed_at": ["redeemed_at", "核销时间", "到店时间"],
    "gmv": ["gmv", "金额", "支付金额", "核销金额", "成交金额"],
    "refund": ["refund", "退款", "退款金额"],
    "source_words": ["source_words", "客户原话", "来源原话", "搜索原话"],
    "first_source": ["first_source", "首次听说", "首次来源"],
    "last_touch": ["last_touch", "最后触点", "成交前最后触点"],
}

TABLE_HINTS = {
    "ads": {"spend", "campaign", "clicks", "impressions", "keyword", "content_id"},
    "orders": {"order_id", "paid_at", "gmv"},
    "redemptions": {"redemption_id", "redeemed_at", "coupon_id"},
    "leads": {"lead_id", "leads", "phone_hash"},
    "manual_source": {"source_words", "first_source", "last_touch"},
}

REQUIRED_BY_TYPE = {
    "ads": {"date", "platform", "campaign", "spend"},
    "orders": {"order_id", "paid_at", "store", "service", "gmv"},
    "redemptions": {"redeemed_at", "store", "service"},
    "leads": {"lead_id", "platform"},
    "manual_source": {"source_words", "first_source", "last_touch"},
}

JOIN_KEYS = {"order_id", "coupon_id", "lead_id", "phone_hash"}


@dataclass
class CsvAudit:
    path: Path
    row_count: int
    columns: list[str]
    detected: dict[str, str]
    table_type: str
    missing: list[str]


def read_header(path: Path) -> tuple[list[str], int]:
    last_error: Exception | None = None
    for encoding in ("utf-8-sig", "utf-8", "gb18030"):
        try:
            with path.open("r", encoding=encoding, newline="") as f:
                reader = csv.reader(f)
                header = next(reader, [])
                rows = sum(1 for _ in reader)
            return [h.strip() for h in header], rows
        except Exception as exc:  # pragma: no cover - best effort fallback
            last_error = exc
    raise RuntimeError(f"无法读取 {path}: {last_error}")


def normalize(text: str) -> str:
    return text.strip().lower().replace(" ", "").replace("_", "").replace("-", "")


def detect_fields(columns: Iterable[str]) -> dict[str, str]:
    normalized = {normalize(col): col for col in columns}
    detected: dict[str, str] = {}
    for canonical, aliases in ALIASES.items():
        for alias in aliases:
            key = normalize(alias)
            for norm_col, raw_col in normalized.items():
                if key and key in norm_col:
                    detected[canonical] = raw_col
                    break
            if canonical in detected:
                break
    return detected


def guess_table_type(path: Path, detected: dict[str, str]) -> str:
    name = normalize(path.stem)
    filename_hints = {
        "ads": ["ad", "ads", "投放", "广告", "消耗", "巨量", "聚光", "点金"],
        "orders": ["order", "订单", "支付"],
        "redemptions": ["redeem", "核销", "到店"],
        "leads": ["lead", "线索", "私信", "电话", "咨询"],
        "manual_source": ["source", "来源", "问源", "manual", "人工"],
    }
    for table_type, hints in filename_hints.items():
        if any(normalize(hint) in name for hint in hints):
            return table_type

    detected_keys = set(detected)
    scores = {
        table_type: len(detected_keys & hints)
        for table_type, hints in TABLE_HINTS.items()
    }
    best_type, best_score = max(scores.items(), key=lambda item: item[1])
    return best_type if best_score else "unknown"


def audit_file(path: Path) -> CsvAudit:
    columns, row_count = read_header(path)
    detected = detect_fields(columns)
    table_type = guess_table_type(path, detected)
    required = REQUIRED_BY_TYPE.get(table_type, set())
    missing = sorted(required - set(detected))
    return CsvAudit(path, row_count, columns, detected, table_type, missing)


def collect_csvs(inputs: list[Path]) -> list[Path]:
    files: list[Path] = []
    for item in inputs:
        if item.is_dir():
            files.extend(sorted(item.glob("*.csv")))
        elif item.suffix.lower() == ".csv":
            files.append(item)
    return files


def evidence_summary(audits: list[CsvAudit]) -> list[str]:
    lines: list[str] = []
    table_types = {audit.table_type for audit in audits}
    detected_by_table = {audit.table_type: set(audit.detected) for audit in audits}
    all_join_keys = {
        key
        for audit in audits
        for key in set(audit.detected) & JOIN_KEYS
    }

    if len(table_types & {"ads", "orders", "redemptions", "leads", "manual_source"}) < 2:
        lines.append("- 当前文件类型太少，只能做单表描述，不能做跨表归因。")

    if all_join_keys:
        lines.append(f"- 可用 join key：{', '.join(sorted(all_join_keys))}。优先用这些字段建立 A/B 级证据。")
    else:
        lines.append("- 未发现 order_id、coupon_id、lead_id 或 phone_hash。只能做聚合趋势或人工推断。")

    if "orders" in table_types and "redemptions" in table_types:
        shared = detected_by_table.get("orders", set()) & detected_by_table.get("redemptions", set()) & JOIN_KEYS
        if shared:
            lines.append(f"- 订单表与核销表可通过 {', '.join(sorted(shared))} 对账。")
        else:
            lines.append("- 订单表与核销表缺少共同 join key，支付和到店核销会断开。")

    if "ads" in table_types and not any(key in detected_by_table.get("ads", set()) for key in ("campaign", "keyword", "content_id")):
        lines.append("- 投流表缺少计划/关键词/内容 ID，无法定位到具体投流单元。")

    if "manual_source" not in table_types:
        lines.append("- 未发现人工来源表。开环场景建议补 manual_source_log，记录客户原话和最后触点。")

    return lines


def render_markdown(audits: list[CsvAudit]) -> str:
    lines = ["# 本地生活归因 CSV 体检", ""]
    if not audits:
        return "# 本地生活归因 CSV 体检\n\n未发现 CSV 文件。\n"

    lines.extend(["## 文件概览", ""])
    lines.append("| 文件 | 推测类型 | 行数 | 识别字段 | 缺失关键字段 |")
    lines.append("| --- | --- | ---: | --- | --- |")
    for audit in audits:
        detected = ", ".join(f"{k}={v}" for k, v in sorted(audit.detected.items())) or "未识别"
        missing = ", ".join(audit.missing) if audit.missing else "无明显缺口"
        lines.append(f"| {audit.path.name} | {audit.table_type} | {audit.row_count} | {detected} | {missing} |")

    lines.extend(["", "## 证据链判断", ""])
    lines.extend(evidence_summary(audits))
    lines.extend(["", "## 下一步建议", ""])
    lines.append("- 先保留原始导出，不要覆盖平台字段。")
    lines.append("- 能用 ID 连接的先做 A 级归因；不能连接的只做 B/C 级推断。")
    lines.append("- unknown 不要强行分摊，转成下周门店问源和字段补齐任务。")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit CSV inputs for local-commerce attribution analysis.")
    parser.add_argument("inputs", nargs="+", type=Path, help="CSV files or folders containing CSV files.")
    parser.add_argument("--output", "-o", type=Path, help="Write markdown report to this path.")
    args = parser.parse_args()

    files = collect_csvs(args.inputs)
    audits = [audit_file(path) for path in files]
    markdown = render_markdown(audits)
    if args.output:
        args.output.write_text(markdown, encoding="utf-8")
    else:
        print(markdown, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
