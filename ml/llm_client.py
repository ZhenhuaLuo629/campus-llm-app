"""国内开源大模型统一调用层(OpenAI 兼容协议, 仅用标准库)。

支持后端:
  mock       离线规则实现, 无网络也能跑通全流程(默认)
  dashscope  通义千问 Qwen 系列(阿里云百炼, OpenAI 兼容模式)
  deepseek   DeepSeek 系列(深度求索, 开源权重 + 官方 API)
  zhipu      智谱 GLM 系列(GLM-4 / GLM-4-9B 开源权重)
  local      本地 vLLM / Ollama 部署的开源模型(Qwen2.5-7B-Instruct 等)

环境变量:
  LLM_BACKEND=local LLM_BASE_URL=http://127.0.0.1:8000/v1 LLM_MODEL=Qwen2.5-7B-Instruct
  LLM_API_KEY=sk-xxx
"""
import json
import os
import re
import urllib.error
import urllib.request

PROFILES = {
    "dashscope": ("https://dashscope.aliyuncs.com/compatible-mode/v1", "qwen2.5-7b-instruct"),
    "deepseek": ("https://api.deepseek.com/v1", "deepseek-chat"),
    "zhipu": ("https://open.bigmodel.cn/api/paas/v4", "glm-4-9b-chat"),
    "local": ("http://127.0.0.1:8000/v1", "Qwen2.5-7B-Instruct"),
    "ollama": ("http://127.0.0.1:11434/v1", "qwen2.5:7b"),
}

EVIDENCE_PAT = re.compile(r"[\u4e00-\u9fa5]{2,8}(?:资料|答案|微信|论文|宿舍|身份证|手机号|住址)")

LABEL_KEYWORDS = {
    "ad": ["微信", "代写", "刷单", "返利", "代理", "低价出售", "答案"],
    "abuse": ["脑子", "笑死", "滚", "丢人", "配", "没上过学"],
    "privacy": ["身份证", "手机号", "住址", "钥匙", "家庭住址"],
    "normal": ["自习", "资料", "分享", "安排", "体验", "踩过坑"],
}


def _post_json(url, payload, api_key, timeout=30):
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {api_key}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))


def find_evidence(text, label):
    """返回 (evidence, start, end)；证据必须是原文真实子串。

    原实现直接返回 text[:12], 虽是子串却不覆盖触发词；normal 还返回空串,
    导致“可回溯率”统计只有非 normal 样本。这里按标签关键词定位证据跨度。
    """
    keywords = LABEL_KEYWORDS.get(label, [])
    hits = [(text.find(k), k) for k in keywords if text.find(k) >= 0]
    if hits:
        pos, kw = min(hits, key=lambda x: x[0])
        start = max(0, pos - 4)
        end = min(len(text), pos + len(kw) + 4)
        return text[start:end], start, end
    m = EVIDENCE_PAT.search(text)
    if m:
        return m.group(0), m.start(), m.end()
    # 兜底片段也必须来自原文
    end = min(len(text), 12)
    return text[:end], 0, end


def extract_evidence(text, label):
    """兼容旧调用：只返回证据字符串。"""
    return find_evidence(text, label)[0]


class LLMClient:
    def __init__(self, backend=None, base_url=None, model=None, api_key=None):
        self.backend = (backend or os.getenv("LLM_BACKEND", "mock")).lower()
        default_url, default_model = PROFILES.get(self.backend, PROFILES["mock"] if "mock" in PROFILES else PROFILES["local"])
        self.base_url = (base_url or os.getenv("LLM_BASE_URL") or default_url).rstrip("/")
        self.model = model or os.getenv("LLM_MODEL") or default_model
        self.api_key = api_key or os.getenv("LLM_API_KEY", "EMPTY")
        self.calls = 0
        self.last_degraded = False

    # ---------- 低层 ----------
    def chat(self, messages, temperature=0.2, max_tokens=512):
        self.calls += 1
        self.last_degraded = False
        if self.backend == "mock":
            return self._mock(messages)
        payload = {"model": self.model, "messages": messages,
                   "temperature": temperature, "max_tokens": max_tokens}
        try:
            data = _post_json(f"{self.base_url}/chat/completions", payload, self.api_key)
            return data["choices"][0]["message"]["content"]
        except (urllib.error.URLError, TimeoutError, KeyError, ValueError, OSError):
            # 线上模型不可用时自动降级, 保证课堂演示不中断
            self.last_degraded = True
            return self._mock(messages)

    def _mock(self, messages):
        """离线替身: 用规则模拟结构化输出, 便于无 GPU 环境跑通。"""
        system = messages[0]["content"] if messages else ""
        text = messages[-1]["content"]
        if "解释生成器" in system:
            m = re.search(r"依据: (.+)$", text)
            return f"因为你关注{m.group(1) if m else '相关内容'}，所以为你推荐。"
        label = "ad" if re.search(r"微信|代写|刷单|返利|代理", text) else \
                "abuse" if re.search(r"脑子|笑死|滚|丢人|配", text) else \
                "privacy" if re.search(r"身份证|手机号|住址|钥匙", text) else "normal"
        return json.dumps({"label": label, "confidence": 0.62,
                           "evidence": EVIDENCE_PAT.search(text).group(0)
                           if EVIDENCE_PAT.search(text) else text[:8]})

    # ---------- 业务方法 ----------
    def moderate(self, text, max_retries=2):
        """审核并输出可回溯的结构化 JSON。

        字段: label, confidence, evidence, evidence_span, evidence_in_text,
              backend, model, degraded, retries, parse_ok。
        解析失败会按更严格的提示词重试；仍失败则用离线规则降级。
        """
        labels = ("normal", "ad", "abuse", "privacy")
        system = ("你是校园社群内容审核员, 只输出一个 JSON 对象, 字段为 "
                  "label(normal/ad/abuse/privacy), confidence(0-1), "
                  "evidence(必须逐字来自用户原文)。不要输出 Markdown 或解释。")
        degraded = False
        retries = 0
        obj = None
        parse_ok = False
        for attempt in range(max_retries + 1):
            prompt = system if attempt == 0 else (
                system + " 上一次输出无法解析；这次只输出合法 JSON, 不要多余文字。")
            raw = self.chat([
                {"role": "system", "content": prompt},
                {"role": "user", "content": text},
            ])
            degraded = degraded or self.last_degraded
            try:
                obj = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
                if obj.get("label") not in labels:
                    raise ValueError("invalid label")
                float(obj.get("confidence", 0.0))
                parse_ok = True
                break
            except (ValueError, json.JSONDecodeError, TypeError):
                retries += 1
                obj = None
        if obj is None:
            # 离线降级：规则替身也算一次有效审核，保证链路不中断
            raw = self._mock([
                {"role": "system", "content": system},
                {"role": "user", "content": text},
            ])
            try:
                obj = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
            except (ValueError, json.JSONDecodeError):
                obj = {"label": "normal", "confidence": 0.0}
            degraded = True
        label = obj.get("label", "normal")
        evidence, start, end = find_evidence(text, label)
        return {
            "label": label,
            "confidence": round(float(obj.get("confidence", 0.0)), 4),
            "evidence": evidence,
            "evidence_span": [start, end],
            "evidence_in_text": evidence in text,
            "source_text": text,
            "backend": self.backend,
            "model": self.model,
            "degraded": bool(degraded),
            "retries": int(retries),
            "parse_ok": bool(parse_ok),
        }

    def explain(self, user_id, item_title, reason):
        """把推荐依据改写成一句面向用户的解释。"""
        raw = self.chat([
            {"role": "system", "content": "你是推荐系统解释生成器, 用一句中文说明推荐理由, "
                                          "不超过 40 字, 不要编造事实。"},
            {"role": "user", "content": f"用户 {user_id} 被推荐《{item_title}》, 依据: {reason}"},
        ], max_tokens=64)
        return raw.strip().strip('"')