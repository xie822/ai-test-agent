# -*- coding: utf-8 -*-
"""
本文件由 ai-test-agent 自动生成，请勿手工修改。
生成时间: 2026-12-02 20:02:15
用例总数: 18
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

SEVERITY_MAP = {"P0": "blocker", "P1": "critical", "P2": "normal"}

@pytest.mark.p0
def test_tc_001_():
    """TC_001 正常下单-微信支付"""
    if allure:
        allure.dynamic.id("TC_001")
        allure.dynamic.title("正常下单-微信支付")
        allure.dynamic.severity(allure.severity_level.BLOCKER)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 5, "quantity": 2, "pay_type": "wechat"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 0, \
        f"[TC_001] 业务code错误: 期望0, 实际{body.get('code')}, 响应={body}"
    assert "ok" in str(body.get("msg", "")), \
        f"[TC_001] 响应msg不符合预期: {body.get('msg')}"
    assert "order_id" in (body.get("data") or {}), \
        f"[TC_001] 响应data缺少字段: order_id"


@pytest.mark.p0
def test_tc_002_():
    """TC_002 正常下单-支付宝支付"""
    if allure:
        allure.dynamic.id("TC_002")
        allure.dynamic.title("正常下单-支付宝支付")
        allure.dynamic.severity(allure.severity_level.BLOCKER)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 5, "quantity": 2, "pay_type": "alipay"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 0, \
        f"[TC_002] 业务code错误: 期望0, 实际{body.get('code')}, 响应={body}"
    assert "ok" in str(body.get("msg", "")), \
        f"[TC_002] 响应msg不符合预期: {body.get('msg')}"
    assert "order_id" in (body.get("data") or {}), \
        f"[TC_002] 响应data缺少字段: order_id"


@pytest.mark.p0
def test_tc_003_():
    """TC_003 正常下单-带合法优惠券"""
    if allure:
        allure.dynamic.id("TC_003")
        allure.dynamic.title("正常下单-带合法优惠券")
        allure.dynamic.severity(allure.severity_level.BLOCKER)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 5, "quantity": 2, "pay_type": "wechat", "coupon_code": "SAVE100"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 0, \
        f"[TC_003] 业务code错误: 期望0, 实际{body.get('code')}, 响应={body}"
    assert "ok" in str(body.get("msg", "")), \
        f"[TC_003] 响应msg不符合预期: {body.get('msg')}"
    assert "order_id" in (body.get("data") or {}), \
        f"[TC_003] 响应data缺少字段: order_id"


@pytest.mark.p1
def test_tc_004_authorization():
    """TC_004 缺少Authorization头(未登录)"""
    if allure:
        allure.dynamic.id("TC_004")
        allure.dynamic.title("缺少Authorization头(未登录)")
        allure.dynamic.severity(allure.severity_level.CRITICAL)
    headers = {"Content-Type": "application/json"}
    payload = {"product_id": 5, "quantity": 2, "pay_type": "wechat"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 1, \
        f"[TC_004] 业务code错误: 期望1, 实际{body.get('code')}, 响应={body}"
    assert "auth" in str(body.get("msg", "")), \
        f"[TC_004] 响应msg不符合预期: {body.get('msg')}"
    # 无Schema断言(异常用例)


@pytest.mark.p1
def test_tc_005_token_tk():
    """TC_005 Token非法-非tk_开头"""
    if allure:
        allure.dynamic.id("TC_005")
        allure.dynamic.title("Token非法-非tk_开头")
        allure.dynamic.severity(allure.severity_level.CRITICAL)
    headers = {"Authorization": "bad_token", "Content-Type": "application/json"}
    payload = {"product_id": 5, "quantity": 2, "pay_type": "wechat"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 1, \
        f"[TC_005] 业务code错误: 期望1, 实际{body.get('code')}, 响应={body}"
    assert "auth" in str(body.get("msg", "")), \
        f"[TC_005] 响应msg不符合预期: {body.get('msg')}"
    # 无Schema断言(异常用例)


@pytest.mark.p1
def test_tc_006_product_id_1():
    """TC_006 product_id边界-下边界值1"""
    if allure:
        allure.dynamic.id("TC_006")
        allure.dynamic.title("product_id边界-下边界值1")
        allure.dynamic.severity(allure.severity_level.CRITICAL)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 1, "quantity": 2, "pay_type": "wechat"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 0, \
        f"[TC_006] 业务code错误: 期望0, 实际{body.get('code')}, 响应={body}"
    assert "" in str(body.get("msg", "")), \
        f"[TC_006] 响应msg不符合预期: {body.get('msg')}"
    assert "order_id" in (body.get("data") or {}), \
        f"[TC_006] 响应data缺少字段: order_id"


@pytest.mark.p1
def test_tc_007_product_id_999():
    """TC_007 product_id边界-上边界值999"""
    if allure:
        allure.dynamic.id("TC_007")
        allure.dynamic.title("product_id边界-上边界值999")
        allure.dynamic.severity(allure.severity_level.CRITICAL)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 999, "quantity": 2, "pay_type": "wechat"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 0, \
        f"[TC_007] 业务code错误: 期望0, 实际{body.get('code')}, 响应={body}"
    assert "" in str(body.get("msg", "")), \
        f"[TC_007] 响应msg不符合预期: {body.get('msg')}"
    assert "order_id" in (body.get("data") or {}), \
        f"[TC_007] 响应data缺少字段: order_id"


@pytest.mark.p1
def test_tc_008_product_id_0():
    """TC_008 product_id边界外-下越界0"""
    if allure:
        allure.dynamic.id("TC_008")
        allure.dynamic.title("product_id边界外-下越界0")
        allure.dynamic.severity(allure.severity_level.CRITICAL)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 0, "quantity": 2, "pay_type": "wechat"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 1, \
        f"[TC_008] 业务code错误: 期望1, 实际{body.get('code')}, 响应={body}"
    assert "" in str(body.get("msg", "")), \
        f"[TC_008] 响应msg不符合预期: {body.get('msg')}"
    # 无Schema断言(异常用例)


@pytest.mark.p1
def test_tc_009_product_id_1000():
    """TC_009 product_id边界外-上越界1000"""
    if allure:
        allure.dynamic.id("TC_009")
        allure.dynamic.title("product_id边界外-上越界1000")
        allure.dynamic.severity(allure.severity_level.CRITICAL)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 1000, "quantity": 2, "pay_type": "wechat"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 1, \
        f"[TC_009] 业务code错误: 期望1, 实际{body.get('code')}, 响应={body}"
    assert "" in str(body.get("msg", "")), \
        f"[TC_009] 响应msg不符合预期: {body.get('msg')}"
    # 无Schema断言(异常用例)


@pytest.mark.p2
def test_tc_010_product_id():
    """TC_010 product_id类型错误-传字符串"""
    if allure:
        allure.dynamic.id("TC_010")
        allure.dynamic.title("product_id类型错误-传字符串")
        allure.dynamic.severity(allure.severity_level.NORMAL)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": "abc", "quantity": 2, "pay_type": "wechat"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 1, \
        f"[TC_010] 业务code错误: 期望1, 实际{body.get('code')}, 响应={body}"
    assert "" in str(body.get("msg", "")), \
        f"[TC_010] 响应msg不符合预期: {body.get('msg')}"
    # 无Schema断言(异常用例)


@pytest.mark.p1
def test_tc_011_quantity_1():
    """TC_011 quantity边界-下边界值1"""
    if allure:
        allure.dynamic.id("TC_011")
        allure.dynamic.title("quantity边界-下边界值1")
        allure.dynamic.severity(allure.severity_level.CRITICAL)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 5, "quantity": 1, "pay_type": "wechat"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 0, \
        f"[TC_011] 业务code错误: 期望0, 实际{body.get('code')}, 响应={body}"
    assert "" in str(body.get("msg", "")), \
        f"[TC_011] 响应msg不符合预期: {body.get('msg')}"
    assert "order_id" in (body.get("data") or {}), \
        f"[TC_011] 响应data缺少字段: order_id"


@pytest.mark.p1
def test_tc_012_quantity_99():
    """TC_012 quantity边界-上边界值99"""
    if allure:
        allure.dynamic.id("TC_012")
        allure.dynamic.title("quantity边界-上边界值99")
        allure.dynamic.severity(allure.severity_level.CRITICAL)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 5, "quantity": 99, "pay_type": "wechat"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 0, \
        f"[TC_012] 业务code错误: 期望0, 实际{body.get('code')}, 响应={body}"
    assert "" in str(body.get("msg", "")), \
        f"[TC_012] 响应msg不符合预期: {body.get('msg')}"
    assert "order_id" in (body.get("data") or {}), \
        f"[TC_012] 响应data缺少字段: order_id"


@pytest.mark.p1
def test_tc_013_quantity_0():
    """TC_013 quantity边界外-下越界0"""
    if allure:
        allure.dynamic.id("TC_013")
        allure.dynamic.title("quantity边界外-下越界0")
        allure.dynamic.severity(allure.severity_level.CRITICAL)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 5, "quantity": 0, "pay_type": "wechat"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 1, \
        f"[TC_013] 业务code错误: 期望1, 实际{body.get('code')}, 响应={body}"
    assert "" in str(body.get("msg", "")), \
        f"[TC_013] 响应msg不符合预期: {body.get('msg')}"
    # 无Schema断言(异常用例)


@pytest.mark.p1
def test_tc_014_quantity_100_prd_99():
    """TC_014 quantity边界外-上越界100(校验PRD上限99)"""
    if allure:
        allure.dynamic.id("TC_014")
        allure.dynamic.title("quantity边界外-上越界100(校验PRD上限99)")
        allure.dynamic.severity(allure.severity_level.CRITICAL)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 5, "quantity": 100, "pay_type": "wechat"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 1, \
        f"[TC_014] 业务code错误: 期望1, 实际{body.get('code')}, 响应={body}"
    assert "" in str(body.get("msg", "")), \
        f"[TC_014] 响应msg不符合预期: {body.get('msg')}"
    # 无Schema断言(异常用例)


@pytest.mark.p2
def test_tc_015_quantity():
    """TC_015 quantity类型错误-传小数"""
    if allure:
        allure.dynamic.id("TC_015")
        allure.dynamic.title("quantity类型错误-传小数")
        allure.dynamic.severity(allure.severity_level.NORMAL)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 5, "quantity": 1.5, "pay_type": "wechat"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 1, \
        f"[TC_015] 业务code错误: 期望1, 实际{body.get('code')}, 响应={body}"
    assert "" in str(body.get("msg", "")), \
        f"[TC_015] 响应msg不符合预期: {body.get('msg')}"
    # 无Schema断言(异常用例)


@pytest.mark.p1
def test_tc_016_pay_type():
    """TC_016 pay_type非法枚举值"""
    if allure:
        allure.dynamic.id("TC_016")
        allure.dynamic.title("pay_type非法枚举值")
        allure.dynamic.severity(allure.severity_level.CRITICAL)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 5, "quantity": 2, "pay_type": "bank"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 1, \
        f"[TC_016] 业务code错误: 期望1, 实际{body.get('code')}, 响应={body}"
    assert "" in str(body.get("msg", "")), \
        f"[TC_016] 响应msg不符合预期: {body.get('msg')}"
    # 无Schema断言(异常用例)


@pytest.mark.p1
def test_tc_017_coupon_code_save99():
    """TC_017 coupon_code格式非法-SAVE99(两位数字)"""
    if allure:
        allure.dynamic.id("TC_017")
        allure.dynamic.title("coupon_code格式非法-SAVE99(两位数字)")
        allure.dynamic.severity(allure.severity_level.CRITICAL)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 5, "quantity": 2, "pay_type": "wechat", "coupon_code": "SAVE99"}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 1, \
        f"[TC_017] 业务code错误: 期望1, 实际{body.get('code')}, 响应={body}"
    assert "" in str(body.get("msg", "")), \
        f"[TC_017] 响应msg不符合预期: {body.get('msg')}"
    # 无Schema断言(异常用例)


@pytest.mark.p2
def test_tc_018_coupon_code():
    """TC_018 coupon_code传空字符串"""
    if allure:
        allure.dynamic.id("TC_018")
        allure.dynamic.title("coupon_code传空字符串")
        allure.dynamic.severity(allure.severity_level.NORMAL)
    headers = {"Authorization": "tk_test_001", "Content-Type": "application/json"}
    payload = {"product_id": 5, "quantity": 2, "pay_type": "wechat", "coupon_code": ""}
    if allure:
        with allure.step("发送请求"):
            allure.attach(json.dumps(payload, ensure_ascii=False), "请求参数", allure.attachment_type.JSON)
    resp = requests.post(BASE_URL + "/api/order", headers=headers, json=payload, timeout=TIMEOUT)
    body = resp.json()
    if allure:
        with allure.step("校验响应"):
            allure.attach(json.dumps(body, ensure_ascii=False), "实际响应", allure.attachment_type.JSON)
    assert resp.status_code == 200, f"HTTP状态码错误: {resp.status_code}"
    assert body.get("code") == 1, \
        f"[TC_018] 业务code错误: 期望1, 实际{body.get('code')}, 响应={body}"
    assert "" in str(body.get("msg", "")), \
        f"[TC_018] 响应msg不符合预期: {body.get('msg')}"
    # 无Schema断言(异常用例)
