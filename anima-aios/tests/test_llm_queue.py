"""测试 LLM Queue 模块"""

import asyncio
import time
import pytest

from core.llm_queue import LLMQueue, LLMRequest, QueueStats


class TestLLMRequest:
    def test_request_creation(self):
        req = LLMRequest(
            id="test-001",
            prompt="Hello world",
            model="gpt-4",
            temperature=0.7,
        )
        assert req.id == "test-001"
        assert req.prompt == "Hello world"
        assert req.model == "gpt-4"
        assert req.temperature == 0.7
        assert req.callback is None

    def test_request_with_callback(self):
        results: list[str] = []

        def capture(text: str):
            results.append(text)

        req = LLMRequest(
            id="test-002",
            prompt="Test prompt",
            model="default",
            temperature=0.5,
            callback=capture,
        )
        assert req.callback is not None
        req.callback("response")
        assert results == ["response"]


class TestQueueStats:
    def test_stats_creation(self):
        stats = QueueStats(
            pending_count=5,
            avg_wait_ms=120.5,
            today_api_calls=100,
            today_tokens=5000,
        )
        assert stats.pending_count == 5
        assert stats.avg_wait_ms == 120.5
        assert stats.today_api_calls == 100
        assert stats.today_tokens == 5000


class TestLLMQueueInit:
    def test_default_config(self):
        q = LLMQueue()
        assert q.batch_size == 10
        assert q.max_wait_ms == 1000
        assert q.max_retries == 3

    def test_custom_config(self):
        q = LLMQueue(batch_size=5, max_wait_ms=500, max_retries=5)
        assert q.batch_size == 5
        assert q.max_wait_ms == 500
        assert q.max_retries == 5


class TestLLMQueueAsync:
    @pytest.mark.asyncio
    async def test_single_request(self):
        q = LLMQueue()
        result = await q.request("Hello")
        assert isinstance(result, str)
        assert "Hello" in result or result.startswith("[Mock:")

    @pytest.mark.asyncio
    async def test_multiple_requests(self):
        q = LLMQueue(batch_size=10, max_wait_ms=200)
        results = await asyncio.gather(
            q.request("Prompt 1"),
            q.request("Prompt 2"),
            q.request("Prompt 3"),
        )
        assert len(results) == 3
        assert all(isinstance(r, str) for r in results)

    @pytest.mark.asyncio
    async def test_different_models(self):
        q = LLMQueue()
        r1 = await q.request("Test", model="gpt-4")
        r2 = await q.request("Test", model="claude-3")
        assert isinstance(r1, str)
        assert isinstance(r2, str)

    @pytest.mark.asyncio
    async def test_different_temperatures(self):
        q = LLMQueue()
        r1 = await q.request("Test", temperature=0.1)
        r2 = await q.request("Test", temperature=1.5)
        assert isinstance(r1, str)
        assert isinstance(r2, str)

    @pytest.mark.asyncio
    async def test_stats_initial(self):
        q = LLMQueue()
        stats = q.get_stats()
        assert isinstance(stats, QueueStats)
        assert stats.pending_count == 0
        assert stats.today_api_calls >= 0
        assert stats.today_tokens >= 0

    @pytest.mark.asyncio
    async def test_stats_after_requests(self):
        q = LLMQueue(batch_size=10)
        await asyncio.gather(
            q.request("A"),
            q.request("B"),
            q.request("C"),
        )
        stats = q.get_stats()
        assert stats.today_api_calls == 3
        assert stats.today_tokens >= 0

    @pytest.mark.asyncio
    async def test_batch_waits_for_size(self):
        q = LLMQueue(batch_size=3, max_wait_ms=5000)
        start = time.time()
        await asyncio.gather(
            q.request("1"),
            q.request("2"),
            q.request("3"),
        )
        elapsed = time.time() - start
        assert elapsed < 2

    @pytest.mark.asyncio
    async def test_empty_queue_stats(self):
        q = LLMQueue()
        stats = q.get_stats()
        assert stats.avg_wait_ms == 0.0
        assert stats.pending_count == 0
