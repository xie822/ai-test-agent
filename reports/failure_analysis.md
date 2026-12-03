# AI 失败用例根因分析报告

## TC_014 quantity边界外-上越界100(校验PRD上限99)

**缺陷归属：服务端缺陷（边界校验漏洞）**。用例「quantity边界外-上越界100(校验PRD上限99)」入参 `{"product_id": 5, "quantity": 100, "pay_type": "wechat"}` 按 PRD 应被拒绝(code=1)，实际服务端返回 code=0 并成功下单。判断：服务端参数校验范围与 PRD 定义不一致（疑似边界值 off-by-one）。**修复建议**：修正服务端校验上限与 PRD 对齐；**回归验证**：修复后重跑本条边界用例，并补充 max-1/max/max+1 三点回归。

> 入参: `{"product_id": 5, "quantity": 100, "pay_type": "wechat"}`  期望 code=1，实际 code=0，响应: `{"code": 0, "msg": "ok", "data": {"order_id": "ORD08093595"}}`

## TC_018 coupon_code传空字符串

**缺陷归属：需求语义待澄清 + 服务端校验缺失**。用例「coupon_code传空字符串」传入空优惠券码，服务端将其视为'未使用优惠券'处理(code=0)。PRD 未明确定义空值语义，存在歧义。**处理建议**：与产品确认空字符串应视为未传还是非法；若视为非法则需补服务端校验，并同步修订 PRD，避免同类歧义。

> 入参: `{"product_id": 5, "quantity": 2, "pay_type": "wechat", "coupon_code": ""}`  期望 code=1，实际 code=0，响应: `{"code": 0, "msg": "ok", "data": {"order_id": "ORD94552951"}}`

---

## 结论：AI 边界用例共发现 **1 个服务端缺陷**，均已定位到具体规则差异，可直接提单。
