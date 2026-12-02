"""ClaudeClient가 긴 응답 도중 끊긴 연결(httpx.RemoteProtocolError)을 다시 시도하는지 (API 호출 없음)."""
from types import SimpleNamespace

import pytest

from stairs_agents import llm

httpx = llm._http_module()   # anthropic 판에 따라 httpx2 또는 httpx


class FakeStream:
    def __init__(self, outcome):
        self.outcome = outcome

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def get_final_message(self):
        if isinstance(self.outcome, Exception):
            raise self.outcome
        return SimpleNamespace(content=[SimpleNamespace(type="text", text=self.outcome)], stop_reason="end_turn")


def make_client(monkeypatch, outcomes):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setattr(llm.time, "sleep", lambda s: None)
    c = llm.ClaudeClient(retries=3)
    calls = iter(outcomes)
    c.client = SimpleNamespace(messages=SimpleNamespace(stream=lambda **kw: FakeStream(next(calls))))
    return c


def test_dropped_stream_is_retried(monkeypatch):
    drop = httpx.RemoteProtocolError("peer closed connection without sending complete message body (incomplete chunked read)")
    c = make_client(monkeypatch, [drop, "ok"])
    assert c.complete("mechanics", "spec", "sys", "user") == "ok"


def test_gives_up_after_retries(monkeypatch):
    drop = httpx.ReadError("connection reset")
    c = make_client(monkeypatch, [drop, drop, drop])
    with pytest.raises(llm.LLMError, match="API 호출 실패"):
        c.complete("developer", "code", "sys", "user")


def test_other_errors_are_not_retried(monkeypatch):
    c = make_client(monkeypatch, [ValueError("bad"), "ok"])
    with pytest.raises(ValueError):
        c.complete("planner", "plan", "sys", "user")
