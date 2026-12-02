# PRD：商城下单接口（POST /api/order）

> 本 PRD 是 ai-test-agent 的演示输入。真实项目中可替换为你负责的任何业务接口文档。

## 1. 业务背景

商城 Web 端用户在下单页提交订单。前端调用下单接口创建订单，支持微信/支付宝两种支付方式，支持使用优惠券。

## 2. 接口定义

```json
{
  "method": "POST",
  "path": "/api/order",
  "headers": {
    "Authorization": "string, 必填, 登录后颁发的Bearer Token, 格式 tk_开头",
    "Content-Type": "application/json"
  },
  "body": {
    "product_id": "int, 必填, 商品ID, 取值范围 1-999",
    "quantity":   "int, 必填, 购买数量, 取值范围 1-99",
    "pay_type":   "string, 必填, 支付方式, 枚举值: wechat / alipay",
    "coupon_code": "string, 选填, 优惠券码, 格式: SAVE + 3位数字, 如 SAVE100"
  },
  "response_success": { "code": 0, "msg": "ok", "data": { "order_id": "string" } },
  "response_error":   { "code": 1, "msg": "具体错误原因" }
}
```

## 3. 业务规则

1. 未携带 Token 或 Token 格式非法（非 tk_ 开头）→ 返回 code=1, msg 包含 "auth"
2. product_id 超出 1-999 → code=1
3. quantity 超出 1-99 → code=1（含边界值 0、1、99、100）
4. pay_type 非枚举值 → code=1
5. coupon_code 格式非法 → code=1
6. 全部校验通过 → code=0, 返回订单号

## 4. 人工评审确认的测试点清单（评测金标准，共 18 条）

- 正常下单-微信支付
- 正常下单-支付宝支付
- 正常下单-带优惠券
- 缺少Authorization头
- Token非法-非tk_开头
- product_id边界0(下越界)
- product_id边界1(下边界)
- product_id边界999(上边界)
- product_id边界1000(上越界)
- product_id非整数(传字符串)
- quantity边界0(下越界)
- quantity边界1(下边界)
- quantity边界99(上边界)
- quantity边界100(上越界)
- quantity非整数(传小数)
- pay_type非法枚举
- coupon_code非法格式
- coupon_code传空字符串
