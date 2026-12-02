"""llm_client.py
统一的大模型调用客户端。

- 配置环境变量 OPENAI_API_KEY（可选 OPENAI_BASE_URL / MODEL_NAME）后，
  走 OpenAI 兼容协议调用真实大模型（DeepSeek / 通义 / Kimi / GPT 均兼容）。
- 未配置时自动降级为离线 Mock 模式（mode="mock"），
  由各模块的确定性生成器接管，保证项目零依赖、可离线运行演示。
"""
import json
import os
import urllib.request


class LLMClient:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY", "").strip()
        self.base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
        self.model = os.getenv("MODEL_NAME", "gpt-4o-mini")
        self.mode = "api" if self.api_key else "mock"

    # ---------- 对外接口 ----------
    def chat(self, system: str, user: str) -> str:
        """发送一轮对话，返回模型文本输出。mock 模式下由调用方自行走本地生成器。"""
        if self.mode != "api":
            raise RuntimeError("LLMClient 处于 mock 模式，请调用各模块的 mock 生成器")
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": 0.2,
        }
        req = urllib.request.Request(
            self.base_url + "/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": "Bearer " + self.api_key,
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=120) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        return data["choices"][0]["message"]["content"]

    def extract_json(self, text: str):
        """从模型输出中稳健地提取 JSON（容忍 ```json 代码块包裹）。"""
        text = text.strip()
        m = None
        if "```" in text:
            for chunk in text.split("```"):
                chunk = chunk.strip()
                if chunk.startswith("json"):
                    chunk = chunk[4:].strip()
                if chunk.startswith("[") or chunk.startswith("{"):
                    m = chunk
                    break
        if m is None:
            start = min(
                (i for i in (text.find("["), text.find("{")) if i >= 0),
                default=-1,
            )
            m = text[start:] if start >= 0 else text
        # 截到最后一个闭合括号
        for closer in ("]", "}"):
            last = m.rfind(closer)
            if last != -1:
                m = m[: last + 1]
                break
        return json.loads(m)
