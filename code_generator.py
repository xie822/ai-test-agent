"""code_generator.py
用例 -> pytest + requests 自动化脚本生成器。
断言层次：HTTP状态码 + 业务code + 关键msg + 响应数据结构(Schema字段)。
Allure 报告集成（优先级标记 + 请求/响应附件），未安装 allure-pytest 时自动跳过，不影响执行。
"""
import json
import re

TEMPLATE = '''# -*- coding: utf-8 -*-
"""
本文件由 ai-test-agent 自动生成，请勿手工修改。
生成时间: {gen_time}
用例总数: {total}
"""
import json

import pytest
import requests

try:  # Allure 报告(可选依赖, 未安装时自动跳过)
    import allure
except ImportError:
    allure = None

BASE_URL = "http://127.0.0.1:8765"
TIMEOUT = 10

SEVERITY_MAP = {{"P0": "blocker", "P1": "critical", "P2": "normal"}}

{test_functions}
'''

FUNC_TMPL = '''@pytest.mark.{prio}
def test_{func_name}():
    """{id} {title}"""
    if allure:
        allure.dynamic.id("{id}")
        allure.dynamic.title("{title}")
        allure.dynamic.severity(allure.severity_level.{sev})
    headers = {headers}
    payload = {params}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "{path}", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == {http_ok}, f"HTTP状态码错误: {{resp.status_code}}"
    assert body.get("code") == {expect_code}, \\
        f"[{id}] 业务code错误: 期望{expect_code}, 实际{{body.get('code')}}, 响应={{body}}"
    assert "{expect_msg}" in str(body.get("msg", "")), \\
        f"[{id}] 响应msg不符合预期: {{body.get('msg')}}"
{extra_asserts}'''


def _func_name(case):
    cid = re.sub(r"^tc_", "", case["id"].lower())  # 去掉id自带的tc_前缀，避免函数名重复
    name = re.sub(r"[^0-9a-zA-Z]+", "_", case["title"].lower())
    name = "".join(ch for ch in name if ord(ch) < 128).strip("_")[:30]
    return "tc_%s_%s" % (cid, name)


def generate_pytest(cases, gen_time="", success_data_fields=None):
    success_data_fields = success_data_fields or []
    funcs = []
    for c in cases:
        # Schema 断言：正向用例额外校验响应 data 中的关键字段是否返回
        extra = ""
        if c["expect_code"] == 0 and success_data_fields:
            for field in success_data_fields:
                extra += (
                    '    assert "%s" in (body.get("data") or {}), \\\n'
                    '        f"[%s] 响应data缺少字段: %s"' % (field, c["id"], field)
                )
        funcs.append(FUNC_TMPL.format(
            prio=c["priority"].lower(), func_name=_func_name(c), id=c["id"], title=c["title"],
            sev={"P0": "BLOCKER", "P1": "CRITICAL", "P2": "NORMAL"}[c["priority"]],
            headers=json.dumps(c.get("headers", {}), ensure_ascii=False),
            params=json.dumps(c.get("params", {}), ensure_ascii=False),
            path=c["path"], http_ok=200, expect_code=c["expect_code"],
            expect_msg=c.get("expect_msg_contains") or "",
            extra_asserts=extra.rstrip("\n") or "    # 无Schema断言(异常用例)",
        ))
    return TEMPLATE.format(gen_time=gen_time, total=len(cases), test_functions="\n\n\n".join(funcs))
