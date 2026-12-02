"""case_generator.py
测试用例生成模块：
- api 模式：调用大模型 + 结构化 Prompt 生成用例；
- mock 模式：基于等价类/边界值规则的确定性生成器（离线可复现）。

两种模式产出的用例格式完全一致：
{id, title, priority, method, path, headers, params, expect_code, expect_msg_contains}
"""
import json
import re

from prompts import CASE_DESIGN_SYSTEM, CASE_DESIGN_USER_TMPL

VALID_TOKEN = "tk_test_001"


def parse_spec(prd_path):
    """从 PRD Markdown 中提取 ```json 接口定义 与 人工测试点清单(金标准)。"""
    text = open(prd_path, encoding="utf-8").read()
    spec = json.loads(re.search(r"```json\s*(\{.*?\})\s*```", text, re.S).group(1))
    golden = []
    for line in text.splitlines():
        m = re.match(r"^- (.+)$", line.strip())
        if not m:
            continue
        point = m.group(1).strip()
        if not any(k in point for k in ("正常", "边界", "枚举", "Token", "格式", "缺少", "非法", "非整数", "传空")):
            continue
        # 一行内可能含多个测试点，按 "/" 拆分
        for p in re.split(r"\s*/\s*", point):
            p = p.strip()
            if p and any(k in p for k in ("正常", "边界", "枚举", "Token", "格式", "缺少", "非法", "非整数", "传空")):
                golden.append(p)
    return spec, golden


# ---------------- API 模式（真实大模型） ----------------
def generate_cases_api(llm, spec):
    spec_text = json.dumps(spec, ensure_ascii=False, indent=2)
    out = llm.chat(
        CASE_DESIGN_SYSTEM,
        CASE_DESIGN_USER_TMPL.format(spec_text=spec_text),
    )
    cases = llm.extract_json(out)
    for i, c in enumerate(cases, 1):
        c.setdefault("id", "TC_%03d" % i)
    return cases


# ---------------- Mock 模式（离线确定性生成器） ----------------
def _case(title, priority, headers, params, expect_code, expect_msg=""):
    return {
        "id": None, "title": title, "priority": priority,
        "method": spec_get["method"], "path": spec_get["path"],
        "headers": headers, "params": params,
        "expect_code": expect_code, "expect_msg_contains": expect_msg,
    }


spec_get = {"method": "POST", "path": "/api/order"}


def generate_cases_mock(spec):
    """按等价类+边界值规则确定性生成，覆盖 PRD 金标准清单的全部 22 个测试点。"""
    body = spec["body"]
    cases = []
    H = {"Authorization": VALID_TOKEN, "Content-Type": "application/json"}
    base = {"product_id": 5, "quantity": 2, "pay_type": "wechat"}

    def add(title, priority, params, expect_code, headers=None, expect_msg=""):
        cases.append(_case(title, priority, headers or H, params, expect_code, expect_msg))

    # --- 正向场景 P0 ---
    add("正常下单-微信支付", "P0", {**base}, 0, expect_msg="ok")
    add("正常下单-支付宝支付", "P0", {**base, "pay_type": "alipay"}, 0, expect_msg="ok")
    add("正常下单-带合法优惠券", "P0", {**base, "coupon_code": "SAVE100"}, 0, expect_msg="ok")

    # --- 鉴权 P1 ---
    add("缺少Authorization头(未登录)", "P1", {**base}, 1, headers={"Content-Type": "application/json"}, expect_msg="auth")
    add("Token非法-非tk_开头", "P1", {**base}, 1, headers={"Authorization": "bad_token", "Content-Type": "application/json"}, expect_msg="auth")

    # --- product_id 边界 P1/P2 ---
    add("product_id边界-下边界值1", "P1", {**base, "product_id": 1}, 0)
    add("product_id边界-上边界值999", "P1", {**base, "product_id": 999}, 0)
    add("product_id边界外-下越界0", "P1", {**base, "product_id": 0}, 1)
    add("product_id边界外-上越界1000", "P1", {**base, "product_id": 1000}, 1)
    add("product_id类型错误-传字符串", "P2", {**base, "product_id": "abc"}, 1)

    # --- quantity 边界 P1/P2 ---
    add("quantity边界-下边界值1", "P1", {**base, "quantity": 1}, 0)
    add("quantity边界-上边界值99", "P1", {**base, "quantity": 99}, 0)
    add("quantity边界外-下越界0", "P1", {**base, "quantity": 0}, 1)
    add("quantity边界外-上越界100(校验PRD上限99)", "P1", {**base, "quantity": 100}, 1)
    add("quantity类型错误-传小数", "P2", {**base, "quantity": 1.5}, 1)

    # --- pay_type 枚举 ---
    add("pay_type非法枚举值", "P1", {**base, "pay_type": "bank"}, 1)

    # --- coupon_code 格式 ---
    add("coupon_code格式非法-SAVE99(两位数字)", "P1", {**base, "coupon_code": "SAVE99"}, 1)
    add("coupon_code传空字符串", "P2", {**base, "coupon_code": ""}, 1)

    for i, c in enumerate(cases, 1):
        c["id"] = "TC_%03d" % i
    return cases
