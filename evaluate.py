"""evaluate.py
AI 生成用例的质量评测（三维度严格评测）：
将 AI 产出用例与"人工评审确认的结构化金标准"对比，一个测试点只有在
【标题命中】+【入参符合规则】+【期望业务码正确】三者同时满足时才算真正覆盖。

相比旧版"只看标题关键词"的评测，新版能抓出"标题写对但入参/期望是错的"这类
伪覆盖用例——这正是评测 AI 生成用例质量时最容易被忽略的陷阱。

支持的操作符(op)：eq / neq / regex / not_regex / type / nin / missing / neq_prefix
输出 reports/eval_report.md —— 这是"评测闭环"，面试可重点讲。
"""
import json
import os
import re

GOLDEN_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "demo", "golden_cases.json")


def _norm(s):
    return re.sub(r"\s+", "", str(s).lower())


def _check_rule(actual, rule):
    """按规则校验单个字段值，返回 (是否通过, 说明)。"""
    op, expect = rule.get("op"), rule.get("value")
    if op == "eq":
        ok = actual == expect
    elif op == "neq":
        ok = actual != expect
    elif op == "regex":
        ok = bool(re.fullmatch(expect, str(actual)))
    elif op == "not_regex":
        ok = not bool(re.fullmatch(expect, str(actual)))
    elif op == "type":
        py = {"int": int, "float": float, "str": str, "bool": bool}.get(expect)
        ok = py is not None and isinstance(actual, py) and not (expect == "int" and isinstance(actual, bool))
        if expect == "int":
            ok = isinstance(actual, int) and not isinstance(actual, bool)
        elif expect == "float":
            ok = isinstance(actual, float)
        elif expect == "str":
            ok = isinstance(actual, str)
        elif expect == "bool":
            ok = isinstance(actual, bool)
    elif op == "nin":
        ok = actual not in expect
    elif op == "missing":
        ok = actual is None
    elif op == "neq_prefix":
        ok = not (isinstance(actual, str) and actual.startswith(expect))
    else:
        ok = False
    return ok, "" if ok else "期望 %s %s，实际 %r" % (op, expect, actual)


def _match_case(case, point):
    """判断一个用例是否真正覆盖某测试点，返回 (是否覆盖, 失败原因列表)。"""
    reasons = []
    # 维度1：标题关键词
    title = _norm(case.get("title", ""))
    if not any(_norm(k) in title for k in point["title_keywords"]):
        reasons.append("标题未命中关键词")
    # 维度2：入参规则
    for field, rule in point.get("param_rules", {}).items():
        ok, why = _check_rule(case.get("params", {}).get(field), rule)
        if not ok:
            reasons.append("入参 %s %s" % (field, why))
    # 维度2b：请求头规则
    headers = case.get("headers", {})
    for field, rule in point.get("header_rules", {}).items():
        ok, why = _check_rule(headers.get(field), rule)
        if not ok:
            reasons.append("请求头 %s %s" % (field, why))
    # 维度3：期望业务码
    if case.get("expect_code") != point["expect_code"]:
        reasons.append("期望code应为%s实际%s" % (point["expect_code"], case.get("expect_code")))
    return len(reasons) == 0, reasons


def load_golden(path=GOLDEN_PATH):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return data["points"]


def evaluate(cases, golden=None):
    """golden: 结构化测试点列表(默认从 demo/golden_cases.json 读取)。"""
    if golden is None:
        golden = load_golden()
    covered, title_only, missing = [], [], []
    for point in golden:
        # 找出标题命中的候选用例
        title_hits = [c for c in cases
                      if any(_norm(k) in _norm(c.get("title", "")) for k in point["title_keywords"])]
        if not title_hits:
            missing.append({"id": point["id"], "title": point["title"], "reason": "无用例标题命中"})
            continue
        # 在候选中找三者全部满足的用例
        full = [c for c in title_hits if _match_case(c, point)[0]]
        if full:
            covered.append({"id": point["id"], "title": point["title"], "case": full[0]["id"]})
        else:
            # 标题对但入参/期望错 -> 伪覆盖（旧评测会误判为覆盖）
            reasons = _match_case(title_hits[0], point)[1]
            title_only.append({"id": point["id"], "title": point["title"],
                               "case": title_hits[0]["id"], "reasons": reasons})
    total = len(golden)
    rate = round(len(covered) / max(total, 1) * 100, 1)
    # 冗余用例：未命中任何金标准的用例数
    hit_ids = {x["case"] for x in covered} | {x["case"] for x in title_only}
    redundant = [c["id"] for c in cases if c["id"] not in hit_ids]
    return {
        "golden_total": total,
        "covered": len(covered),
        "covered_list": covered,
        "title_only": title_only,
        "missing": missing,
        "coverage_rate": rate,
        "redundant_cases": len(redundant),
        "redundant_ids": redundant,
        "old_style_rate": round((len(covered) + len(title_only)) / max(total, 1) * 100, 1),
    }


def render_report(metrics, total_cases):
    lines = [
        "# AI 用例生成质量评测报告（三维度严格评测）", "",
        "> 评测标准：一个测试点只有在 **标题命中 + 入参符合规则 + 期望业务码正确** 三者同时满足时才算真正覆盖。", "",
        f"- 金标准测试点总数：**{metrics['golden_total']}** 条",
        f"- AI 用例总数：**{total_cases}** 条",
        f"- 严格覆盖率：**{metrics['coverage_rate']}%**（{metrics['covered']}/{metrics['golden_total']}）",
        f"- 旧式覆盖率（仅看标题）：{metrics['old_style_rate']}%",
        f"- 伪覆盖用例：{len(metrics['title_only'])} 条（标题对但入参/期望错）",
        f"- 冗余用例：{metrics['redundant_cases']} 条", "",
    ]
    if metrics["title_only"]:
        lines += ["## ⚠️ 伪覆盖用例（旧评测会误判为通过）", "",
                  "| 测试点 | 用例 | 未通过原因 |", "|---|---|---|"]
        for x in metrics["title_only"]:
            lines.append("| %s %s | %s | %s |" % (x["id"], x["title"], x["case"], "；".join(x["reasons"])))
        lines.append("")
    if metrics["missing"]:
        lines += ["## 未覆盖的测试点", ""]
        lines += ["- %s %s（%s）" % (x["id"], x["title"], x["reason"]) for x in metrics["missing"]]
        lines.append("")
    if metrics["redundant_ids"]:
        lines += ["## 冗余用例（未命中任何金标准）", "",
                  "- " + "、".join(metrics["redundant_ids"]), ""]
    lines += ["## 评测说明", "",
              "- 金标准为人工评审确认的结构化清单（demo/golden_cases.json），含标题关键词、入参规则、期望业务码；",
              "- 支持操作符：eq/neq/regex/not_regex/type/nin/missing/neq_prefix，可表达边界值、枚举、类型、格式等各类校验；",
              "- 严格评测能识别'标题写对但参数错误'的伪覆盖，比仅比对标题更接近真实用例质量；",
              "- 该评测可随模型/Prompt 变更反复执行，形成 Prompt 回归评测闭环。", ""]
    return "\n".join(lines)
