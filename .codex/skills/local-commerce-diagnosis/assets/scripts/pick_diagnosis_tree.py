#!/usr/bin/env python3
import argparse
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

TREES = {
    "gmv": ["GMV 下滑", "先拆流量、转化、客单、核销、退款。"],
    "核销": ["核销率低", "查预约、档期、套餐预期、路线和低价客户。"],
    "退款": ["退款升高", "查承诺、排期、服务体验、差评和客服记录。"],
    "广告": ["广告成本升高", "查素材疲劳、关键词竞争、承接页和核销口径。"],
    "达人": ["达人没效果", "查本地匹配、内容场景、报价、归因和门店承接。"],
    "素材": ["素材疲劳", "查 CTR、评论、重复角度、支付/私信变化。"],
    "unknown": ["unknown 来源高", "查问源 SOP、客户原话、券码和手机号哈希。"],
}

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("symptom")
    p.add_argument("--output", "-o", type=Path)
    args = p.parse_args()
    text = args.symptom.lower()
    for key, value in TREES.items():
        if key.lower() in text:
            report = f"# {value[0]}\n\n{value[1]}\n"
            if args.output:
                args.output.write_text(report, encoding="utf-8")
            else:
                print(report, end="")
            return 0
    report = "# 通用诊断\n\n先定义症状、时间范围、指标变化，再拆平台、达人、素材、门店和数据口径。\n"
    if args.output:
        args.output.write_text(report, encoding="utf-8")
    else:
        print(report, end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
