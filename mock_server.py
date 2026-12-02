"""mock_server.py
被测系统：本地商城下单接口 Mock 服务。
实现 PRD 的全部业务规则，并刻意保留一处"边界校验漏洞"（quantity 上限按 <=100 而非 <=99 判断），
用于演示 AI 生成的边界值用例如何发现服务端缺陷。

启动: python mock_server.py   (监听 127.0.0.1:8765)
"""
import json
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8765


def handle_order(headers, payload):
    # 规则1: 鉴权
    auth = headers.get("Authorization", "")
    if not auth or not auth.startswith("tk_"):
        return {"code": 1, "msg": "auth failed: invalid token"}

    pid, qty = payload.get("product_id"), payload.get("quantity")
    pay, coupon = payload.get("pay_type"), payload.get("coupon_code")

    # 规则2: product_id 1-999
    if not isinstance(pid, int) or isinstance(pid, bool) or not (1 <= pid <= 999):
        return {"code": 1, "msg": "product_id invalid"}

    # 规则3: quantity 1-99 —— 注意: 这里是"埋"的缺陷, 实际按 <=100 校验
    if not isinstance(qty, int) or isinstance(qty, bool):
        return {"code": 1, "msg": "quantity invalid"}
    if qty < 1 or qty > 100:  # BUG: PRD 要求上限 99, 服务端写成 100
        return {"code": 1, "msg": "quantity invalid"}

    # 规则4: pay_type 枚举
    if pay not in ("wechat", "alipay"):
        return {"code": 1, "msg": "pay_type invalid"}

    # 规则5: coupon_code 可选, 格式 SAVE + 3位数字
    if coupon not in (None, ""):
        if not re.fullmatch(r"SAVE\d{3}", str(coupon)):
            return {"code": 1, "msg": "coupon_code invalid"}

    oid = abs(hash(json.dumps(payload, sort_keys=True))) % 100000000
    return {"code": 0, "msg": "ok", "data": {"order_id": "ORD%08d" % oid}}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # 静默访问日志

    def do_POST(self):
        if self.path != "/api/order":
            self._json(404, {"code": 1, "msg": "not found"})
            return
        length = int(self.headers.get("Content-Length", 0))
        try:
            payload = json.loads(self.rfile.read(length).decode("utf-8") or "{}")
        except Exception:
            self._json(400, {"code": 1, "msg": "bad json"})
            return
        result = handle_order(self.headers, payload)
        self._json(200, result)

    def _json(self, status, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    print("Mock server listening on http://127.0.0.1:%d ..." % PORT)
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
