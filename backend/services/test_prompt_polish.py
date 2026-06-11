"""Tests for prompt_polish 的降级安全性。Run: python -m pytest services/test_prompt_polish.py -v"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services import prompt_polish


def test_disabled_without_key(monkeypatch):
    """没配 LLM_API_KEY → is_enabled False、polish 返回 None（调用方降级词表）。"""
    monkeypatch.delenv("LLM_API_KEY", raising=False)
    assert prompt_polish.is_enabled() is False
    assert prompt_polish.polish_poem_to_imagery("一只鸟在天上飞") is None


def test_disabled_with_blank_key(monkeypatch):
    """空白 key 也算未配置。"""
    monkeypatch.setenv("LLM_API_KEY", "   ")
    assert prompt_polish.is_enabled() is False


def test_empty_text_returns_none(monkeypatch):
    """空文本直接返回 None，不发请求。"""
    monkeypatch.setenv("LLM_API_KEY", "fake-key-for-test")
    assert prompt_polish.polish_poem_to_imagery("") is None
    assert prompt_polish.polish_poem_to_imagery("   ") is None


def test_network_failure_degrades(monkeypatch):
    """配了 key 但网络/接口失败 → 返回 None，绝不抛异常打断生图。"""
    monkeypatch.setenv("LLM_API_KEY", "fake-key-for-test")
    monkeypatch.setenv("LLM_BASE_URL", "http://127.0.0.1:9")  # 不可达端口
    monkeypatch.setenv("LLM_TIMEOUT", "1")
    prompt_polish._cache.clear()
    assert prompt_polish.polish_poem_to_imagery("孤帆远影碧空尽") is None
