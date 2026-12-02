"""failure_analyzer.py
失败用例根因分析：
- api 模式：将失败上下文交给大模型做根因归因；
- mock 模式：基于规则的确定性归因（对比期望/实际，识别边界校验漏洞类缺陷）。
输出 reports/failure_analysis.md。
"""
import json

RULES = """1. 未携带Token或Token非tk_开头 -> code=1, msg含"auth"
2. product_id 超出 1-999 -> code=1
3. quantity 超出 1-99 -> code=1
4. pay_type 仅允许 wechat/alipay
5. coupon_code 格式 SAVE+3位数字
6. 全部通过 -> code=0"""


def _mock_analyze_one(case, actual):
    """规则化根因分析：期望拒绝但实际通过 => 服务端校验漏洞。"""
    exp = case["expect_code"]
    act = actual.get("code")
    if exp == 1 and act == 0:
        if "空" in case["title"] or "空字符串" in case["title"]:
            return (
                f"**缺陷归属：需求语义待澄清 + 服务端校验缺失**。用例「{case['title']}」传入空优惠券码，"
                f"服务端将其视为'未使用优惠券'处理(code=0)。PRD 未明确定义空值语义，存在歧义。"
                f"**处理建议**：与产品确认空字符串应视为未传还是非法；若视为非法则需补服务端校验，"
                f"并同步修订 PRD，避免同类歧义。"
            )
        return (
            f"**缺陷归属：服务端缺陷（边界校验漏洞）**。"
            f"用例「{case['title']}」入参 `{json.dumps(case['params'], ensure_ascii=False)}` "
            f"按 PRD 应被拒绝(code=1)，实际服务端返回 code=0 并成功下单。"
            f"判断：服务端参数校验范围与 PRD 定义不一致（疑似边界值 off-by-one）。"
            f"**修复建议**：修正服务端校验上限与 PRD 对齐；"
            f"**回归验证**：修复后重跑本条边界用例，并补充 max-1/max/max+1 三点回归。"
        )
    if exp == 0 and act == 1:
        return (
            f"**缺陷归属：待确认（可能为脚本问题）**。用例「{case['title']}」参数合法但被拒绝，"
            f"需核对该参数是否触发了其他字段校验规则，或检查测试数据准备。"
        )
    if actual.get("http_status") != 200:
        return f"**缺陷归属：环境/服务问题**。HTTP 层异常（{actual.get('http_status')}），先确认服务可用性。"
    return "行为符合预期，无需分析。"


def analyze(cases, failures, llm=None):
    """failures: [{case_id, http_status, body}] -> Markdown 报告"""
    by_id = {c["id"]: c for c in cases}
    lines = ["# AI 失败用例根因分析报告", ""]
    bug_count = 0
    for f in failures:
        case = by_id[f["case_id"]]
        if llm is not None and llm.mode == "api":
            out = llm.chat(
                __import__("prompts").FAILURE_ANALYSIS_SYSTEM,
                __import__("prompts").FAILURE_ANALYSIS_USER_TMPL.format(
                    rules=RULES, title=case["title"],
                    params=json.dumps(case["params"], ensure_ascii=False),
                    expect_status=200, expect_code=case["expect_code"],
                    actual_status=f["http_status"], actual_code=f["body"].get("code"),
                    actual_body=json.dumps(f["body"], ensure_ascii=False),
                ),
            )
            analysis = out.strip()
        else:
            analysis = _mock_analyze_one(case, {"code": f["body"].get("code"), "http_status": f["http_status"]})
        if "服务端缺陷" in analysis:
            bug_count += 1
        lines += [f"## {case['id']} {case['title']}", "", analysis, "",
                  f"> 入参: `{json.dumps(case['params'], ensure_ascii=False)}`  "
                  f"期望 code={case['expect_code']}，实际 code={f['body'].get('code')}，响应: `{json.dumps(f['body'], ensure_ascii=False)}`", ""]
    if bug_count:
        lines += ["---", "",
                  f"## 结论：AI 边界用例共发现 **{bug_count} 个服务端缺陷**，均已定位到具体规则差异，可直接提单。", ""]
    return "\n".join(lines), bug_count
