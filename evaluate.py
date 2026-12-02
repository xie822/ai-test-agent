"""evaluate.py
AI 生成用例的质量评测：
将 AI 产出用例与"人工评审确认的金标准测试点清单"对比，计算：
- 测试点覆盖率（金标准被覆盖的比例）
- 冗余用例数（AI 生成但金标准之外的多余/重复用例）
输出 reports/eval_report.md —— 这是"评测闭环"，面试可重点讲。
"""
import json
import re

# 金标准测试点 -> 识别关键词（命中任一关键词即视为覆盖该测试点）
GOLDEN_KEYWORDS = {
    "正常下单-微信支付": ["微信"],
    "正常下单-支付宝支付": ["支付宝"],
    "正常下单-带优惠券": ["优惠券"],
    "缺少Authorization": ["缺少authorization", "未登录"],
    "Token非法-非tk_开头": ["token非法", "非tk_"],
    "product_id边界0": ["下越界0", "值0"],
    "product_id边界1": ["下边界值1"],
    "product_id边界999": ["上边界值999"],
    "product_id边界1000": ["上越界1000"],
    "product_id非整数": ["传字符串"],
    "quantity边界0": ["下越界0"],
    "quantity边界1": ["下边界值1"],
    "quantity边界99": ["上边界值99"],
    "quantity边界100": ["上越界100"],
    "quantity非整数": ["传小数"],
    "pay_type非法枚举": ["非法枚举"],
    "coupon_code非法格式": ["格式非法", "非法格式"],
    "coupon_code传空字符串": ["传空字符串", "传空"],
}


def _norm(s):
    return re.sub(r"\s+", "", s.lower())


def evaluate(cases, golden):
    covered, missing = {}, []
    case_blob = [_norm(c["title"]) for c in cases]
    for point in golden:
        hit = None
        for key, kws in GOLDEN_KEYWORDS.items():
            if key in point or any(k in _norm(point) for k in kws):
                hit = key
                break
        if hit is None:
            continue
        if any(any(kw in t for kw in GOLDEN_KEYWORDS[hit]) for t in case_blob):
            covered[point] = hit
        else:
            missing.append(point)
    rate = len(covered) / max(len(golden), 1) * 100
    # 冗余用例: 未命中任何金标准测试点的用例数(需人工评审确认是否保留)
    hit_flags = []
    for c in cases:
        t = _norm(c["title"])
        hit = any(any(kw in t for kw in kws) for kws in GOLDEN_KEYWORDS.values())
        hit_flags.append(hit)
    return {
        "golden_total": len(golden),
        "covered": len(covered),
        "coverage_rate": round(rate, 1),
        "missing": missing,
        "redundant_cases": sum(1 for h in hit_flags if not h),
    }


def render_report(metrics, total_cases):
    lines = [
        "# AI 用例生成质量评测报告", "",
        f"- 金标准测试点总数：**{metrics['golden_total']}** 条",
        f"- AI 用例总数：**{total_cases}** 条",
        f"- 测试点覆盖率：**{metrics['coverage_rate']}%**（{metrics['covered']}/{metrics['golden_total']}）",
        f"- 冗余用例：{metrics.get('redundant_cases', 0)} 条（未命中金标准，需人工评审取舍）",
        "",
    ]
    if metrics["missing"]:
        lines.append("## 未覆盖的测试点")
        lines += [f"- {p}" for p in metrics["missing"]]
        lines.append("")
    lines += ["## 评测说明", "",
              "- 金标准来自人工评审确认的测试点清单（等价类+边界值方法沉淀）；",
              "- 覆盖率反映 AI 用例对既定测试设计的还原度，冗余用例由人工评审剔除；",
              "- 该评测可随模型/Prompt 变更反复执行，形成 Prompt 回归评测闭环。", ""]
    return "\n".join(lines)
