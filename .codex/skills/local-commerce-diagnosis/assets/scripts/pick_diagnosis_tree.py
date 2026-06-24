#!/usr/bin/env python3
import argparse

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
    args = p.parse_args()
    text = args.symptom.lower()
    for key, value in TREES.items():
        if key.lower() in text:
            print(f"# {value[0]}\n\n{value[1]}")
            return 0
    print("# 通用诊断\n\n先定义症状、时间范围、指标变化，再拆平台、达人、素材、门店和数据口径。")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
