"""prompts.py
结构化 Prompt 模板。
设计公式：角色设定 + 方法论约束 + 输入材料 + 输出格式（JSON Schema）+ Few-shot 示例。
这是本项目"Prompt 工程"能力的核心体现。
"""

CASE_DESIGN_SYSTEM = """你是一位拥有10年经验的资深软件测试工程师(QA)，精通等价类划分、
边界值分析、错误推测法和场景法。你将为给定的 HTTP 接口设计完整的测试用例集。
要求：
1. 每个必填参数都要覆盖：正常等价类、边界值(min/min+1/max-1/max)、边界外值、缺失、类型错误；
2. 枚举参数覆盖全部合法枚举值 + 非法枚举值；
3. 格式约束参数覆盖合法格式、非法格式、空字符串；
4. 覆盖鉴权缺失/非法场景；
5. 优先级划分：P0(核心正向) / P1(主要异常) / P2(边缘场景)；
6. 只输出 JSON 数组，不要输出任何解释文字。"""

CASE_DESIGN_USER_TMPL = """请阅读以下接口文档，输出测试用例 JSON 数组。

【接口文档】
{spec_text}

【输出格式】每个元素包含字段：
{{
  "id": "TC_001",
  "title": "用例名称(中文, 体现场景)",
  "priority": "P0|P1|P2",
  "method": "POST",
  "path": "/api/order",
  "headers": {{"Authorization": "tk_test_001"}},
  "params": {{"product_id": 1, "quantity": 1, "pay_type": "wechat"}},
  "expect_code": 0,
  "expect_msg_contains": "ok"
}}

【Few-shot 示例】
[
  {{"id": "TC_001", "title": "正常下单-微信支付", "priority": "P0", "method": "POST",
    "path": "/api/order", "headers": {{"Authorization": "tk_test_001"}},
    "params": {{"product_id": 5, "quantity": 1, "pay_type": "wechat"}},
    "expect_code": 0, "expect_msg_contains": "ok"}},
  {{"id": "TC_002", "title": "quantity下边界-1(值0,应拒绝)", "priority": "P1", "method": "POST",
    "path": "/api/order", "headers": {{"Authorization": "tk_test_001"}},
    "params": {{"product_id": 5, "quantity": 0, "pay_type": "wechat"}},
    "expect_code": 1, "expect_msg_contains": ""}}
]"""

FAILURE_ANALYSIS_SYSTEM = """你是一位资深测试开发工程师(SDET)，擅长对自动化测试失败用例做根因分析。
给定失败用例的入参、期望结果与实际结果，请判断：
1. 缺陷归属：服务端缺陷 / 脚本问题(断言或数据错误) / 环境问题；
2. 依据 PRD 规则说明判断理由；
3. 给出修复建议与回归验证方法。
用中文输出，控制在 150 字以内，结论先行。"""

FAILURE_ANALYSIS_USER_TMPL = """【PRD 关键规则】
{rules}

【失败用例】
标题: {title}
请求参数: {params}
期望: HTTP {expect_status}, code={expect_code}
实际: HTTP {actual_status}, code={actual_code}, 响应={actual_body}
"""
