#!/usr/bin/env python3
from pathlib import Path
import argparse

TEMPLATE = """# 本地生活{period}复盘

## 一句话结论

## 目标与实际

## 指标拆解

## 达人/素材/投流/门店承接

## 保留 / 停止 / 加码 / 验证

## 下周期行动清单

| 动作 | 负责人 | 截止时间 | 验证指标 | 是否需人工确认 |
| --- | --- | --- | --- | --- |
"""

def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--period", default="周")
    p.add_argument("--output", type=Path, default=Path("local_commerce_review.md"))
    args = p.parse_args()
    args.output.write_text(TEMPLATE.format(period=args.period), encoding="utf-8")
    print(args.output)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
