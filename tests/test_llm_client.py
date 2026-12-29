"""大模型审核模块单元测试：证据回溯、重试、离线降级。"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "ml"))

import llm_client


def test_evidence_is_substring():
    text = "第三章课后题资料免费领，加微信"
    ev, s, e = llm_client.find_evidence(text, "ad")
    assert ev in text
    assert text[s:e] == ev


def test_moderate_structure():
    r = llm_client.LLMClient().moderate("身份证号发群里了")
    for k in ["label", "confidence", "evidence", "evidence_span", "degraded", "retries", "parse_ok"]:
        assert k in r
    assert r["evidence_in_text"] is True


def test_retry_and_degrade():
    class Probe(llm_client.LLMClient):
        def __init__(self):
            super().__init__(backend="mock")
            self.n = 0

        def chat(self, messages, temperature=0.2, max_tokens=512):
            self.n += 1
            if self.n == 1:
                return "{bad json"
            return json.dumps({"label": "normal", "confidence": 0.8, "evidence": "自习"})

    r = Probe().moderate("图书馆三楼自习")
    assert r["retries"] == 1 and r["parse_ok"] is True

    bad = llm_client.LLMClient(backend="local", base_url="http://127.0.0.1:9/v1")
    assert bad.moderate("身份证号")["degraded"] is True
