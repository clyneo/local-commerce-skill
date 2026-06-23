---
name: local-commerce-attribution-analysis
description: Use when analyzing local commerce merchant traffic attribution, especially Douyin, Xiaohongshu, Meituan, search keywords, ad campaigns, content notes, leads, coupons, appointments, store visits, redemptions, refunds, or manually reconciled non-closed-loop data.
---

# Local Commerce Attribution Analysis

## Overview

Use this skill to analyze non-closed-loop local commerce growth data. The core rule: attribution is an evidence chain, not a single magic number. Keep platform-reported attribution, merchant-side reconciliation, and inferred attribution separate.

This is most useful for restaurants, beauty salons, gyms, parent-child services, photography studios, pet stores, repair services, and other local commerce merchants buying traffic on Douyin, Xiaohongshu, and Meituan.

## Core Questions

Start by making the business question explicit:

- Which platform brought the customer: Douyin, Xiaohongshu, Meituan, organic search, offline referral, private domain, or unknown?
- Which traffic unit likely drove the customer: ad campaign, promoted note, POI page, group-buy listing, live room, short video, search result, creator content, or brand search?
- What did the customer search: brand term, category term, geo term, pain-point term, price/promo term, competitor term, or unknown?
- Which outcome matters: lead, phone call, IM consultation, paid order, appointment, store visit, redemption, repeat purchase, review, or refund?

If the user asks which platform a customer came from, which traffic campaign caused a visit, or what keywords customers searched, do not jump to a final answer. First identify what evidence exists and what is missing.

## Minimum Data Map

Ask for or inspect these exports when available. Do not require all of them before producing a useful first pass.

| Data source | Useful fields | Why it matters |
| --- | --- | --- |
| Douyin / local commerce ads | date, campaign, creative/video/live room, POI, keyword/search term if available, spend, impressions, clicks, leads, orders, GMV | Captures paid exposure and platform-side attribution. |
| Xiaohongshu / ads or note data | date, campaign, note ID, keyword/search query if available, search/interest source, spend, clicks, leads, comments, private messages | Often explains discovery intent before conversion happens elsewhere. |
| Meituan / promotion data | date, campaign, group-buy package, search keyword if available, spend, clicks, paid orders, redemptions, refunds | Often closer to transaction and redemption, but may miss upstream influence. |
| Order/coupon export | order ID, voucher ID, phone hash, platform, store, service/package, paid time, paid amount, refund | Anchors payment facts. |
| Redemption/POS/export | redemption ID, voucher ID, phone hash, store, service, redemption time, amount, staff | Anchors actual store visit and fulfillment. |
| CRM/manual sheet | phone hash, source asked by staff, appointment note, customer words, keyword heard, salesperson, follow-up status | Fills the non-closed-loop gap. Treat as useful but lower confidence. |

Use privacy-preserving joins when possible. Hash phone numbers before analysis unless the user explicitly needs raw identifiers and has permission.

## Evidence Levels

Label every attribution claim with one of these levels.

| Level | Meaning | Examples |
| --- | --- | --- |
| Strong | Deterministic join key connects touchpoint to outcome. | Same platform order ID, voucher ID, redemption ID, lead ID, or hashed phone connects ad/lead/order/redemption. |
| Medium | Probable match using campaign, service/package, store, and time window. | A Xiaohongshu promoted note drove consultation on the same package within 24 hours, then a matching Meituan order appeared. |
| Weak | Directional correlation only. | Brand search rose after Douyin spend, but no user-level join exists. |
| Unknown | No defensible evidence. | Customer paid offline and staff did not record source; platform exports cannot link back. |

Never present Medium or Weak evidence as exact attribution. Use language like "likely influenced", "assisted", "correlated with", or "needs confirmation".

## Analysis Workflow

1. Preserve raw platform fields first.
   Keep original campaign names, note IDs, search terms, package names, POI names, order IDs, voucher IDs, timestamps, and platform attribution windows. Do not collapse them into "source" too early.

2. Build a unified funnel table.
   Use these columns when creating a working table:

```text
date, platform, store, service, touchpoint_type, campaign_id, campaign_name,
creative_or_note_id, keyword, landing_entity, spend, impressions, clicks,
leads, paid_orders, redemptions, gmv, refunds, join_key, evidence_level
```

3. Separate platform-reported attribution from merchant attribution.
   Platform-reported attribution answers "what the platform claims." Merchant attribution answers "what we can reconcile across platforms, orders, redemptions, and store notes." Keep both.

4. Join from strongest to weakest.
   Prefer voucher/order/lead/phone-hash joins. If missing, use store + service + campaign + time window. If still missing, only report aggregate correlation.

5. Analyze keywords by intent.
   Group search terms into:
   - Brand: store name, brand name, branch name.
   - Category: hotpot, massage, hair salon, kids photography.
   - Geo: nearby, Wangjing, Sanlitun, Chaoyang.
   - Pain/use case: shoulder pain, birthday dinner, date, weekend kids activity.
   - Price/promo: cheap, coupon, group buy, discount.
   - Competitor: competing store or chain names.
   - Unknown/hidden: platform does not expose query or query is too broad.

6. Produce a source-to-outcome matrix.
   At minimum include platform, campaign/content/keyword group, spend, clicks, leads, paid orders, redemptions, GMV, refunds, CPC, CPL, paid CAC, redeemed CAC, redemption rate, ROAS, and evidence level.

7. State the operational implication.
   Do not stop at metrics. Translate findings into decisions: budget allocation, keyword expansion, content angle, package design, staff source-capture SOP, or offline follow-up.

## Output Format

Use this structure for reports:

```markdown
## 结论
- 我们能确定什么：...
- 我们只能推断什么：...
- 现在还不知道什么：...

## 平台与投流归因
| 平台 | 计划/内容/关键词组 | 花费 | 支付 | 核销 | GMV | 证据等级 | 解释 |

## 搜索关键词
| 关键词组 | 意图 | 对应平台 | 结果 | 建议 |

## 断点
- 缺少哪些字段导致无法闭环。
- 哪些平台口径不能直接相加。
- 哪些门店手工记录需要补。

## 下周动作
- 预算动作：需要人工确认。
- 内容/关键词动作：需要人工确认。
- 数据采集动作：谁记录、记录什么、什么时候复盘。
```

## Local Commerce Specific Heuristics

- Meituan often sits closer to paid order and redemption. It may undercount upstream Douyin or Xiaohongshu influence.
- Xiaohongshu often contributes discovery and search intent. If users later buy on Meituan or call the store, treat Xiaohongshu as assisted attribution unless a deterministic join exists.
- Douyin can drive both direct group-buy conversion and demand creation. Separate live room/video/POI/search/campaign effects when exports allow.
- A high paid-order count with low redemption may be a package promise, appointment, distance, or service-capacity problem, not only a traffic problem.
- A platform keyword can be partial or sampled. Do not infer "no search demand" just because the platform did not expose all queries.
- When platform totals disagree with merchant totals, keep a reconciliation gap row instead of forcing numbers to match.

## Human-in-the-Loop Rules

- Do not recommend automatic budget changes from uncertain attribution.
- Do not claim exact cross-platform source if there is no strong join key.
- Do not merge all platform ROAS into one number without explaining different attribution windows.
- Do not treat staff-reported source as fact; use it as Medium or Weak evidence depending on collection quality.
- Always include the next data-capture step that would improve confidence.

## Practical Data-Capture SOP

For merchants who currently "连猜带蒙", recommend a lightweight SOP:

- Add one required source field to appointment/POS sheets: first heard from where, last touch before purchase, keyword or customer phrase.
- Store phone as hash across lead, order, and redemption tables.
- Record package/service name consistently across platforms.
- Export platform data on the same cadence, ideally daily or weekly.
- Keep a manual "unknown source" bucket. Reducing unknown is a goal; hiding unknown creates fake certainty.

## Common Mistakes

- Mistake: "美团核销最高，所以所有客户都是美团来的." Fix: distinguish transaction platform from demand-generation platform.
- Mistake: "小红书没有订单，所以没价值." Fix: check search, notes, consultation, branded query lift, and assisted conversions.
- Mistake: "平台后台 ROAS 可以直接相加." Fix: attribution windows and counted outcomes differ; normalize before comparison.
- Mistake: "客户说从网上看到就算抖音." Fix: classify vague self-report as Weak unless linked to a campaign, note, keyword, or platform.
