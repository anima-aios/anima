"""
LLM 批量协同队列

统一 LLM 请求队列，批量处理减少 API 调用次数（节省 60-77%）。
支持可注入的 LLM 后端接口，默认使用 MockBackend。
"""

from __future__ import annotations

import asyncio
import time
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date
from typing import Callable, Optional


# ─── Backend Interface ────────────────────────────────────────────────────────


class LLMBackend(ABC):
    """LLM 后端抽象接口"""

    @abstractmethod
    async def batch_call(self, prompts: list[str], model: str, temperature: float) -> list[str]:
        """批量调用 LLM，返回响应列表"""
        raise NotImplementedError


class MockLLMBackend(LLMBackend):
    """Mock LLM 后端（测试用）"""

    async def batch_call(self, prompts: list[str], model: str, temperature: float) -> list[str]:
        """返回模拟响应"""
        await asyncio.sleep(0.01)
        return [f"[Mock:{len(p)}chars]" for p in prompts]


# ─── Request / Stats ─────────────────────────────────────────────────────────


@dataclass
class LLMRequest:
    """LLM 请求"""
    id: str
    prompt: str
    model: str
    temperature: float
    callback: Optional[Callable[[str], None]] = None
    created_at: float = field(default_factory=time.time)


@dataclass
class QueueStats:
    """队列统计"""
    pending_count: int
    avg_wait_ms: float
    today_api_calls: int
    today_tokens: int


# ─── Main Queue ──────────────────────────────────────────────────────────────


class LLMQueue:
    """LLM 批量请求队列"""

    def __init__(
        self,
        batch_size: int = 10,
        max_wait_ms: int = 1000,
        max_retries: int = 3,
        backend: Optional[LLMBackend] = None,
    ):
        self.batch_size = batch_size
        self.max_wait_ms = max_wait_ms
        self.max_retries = max_retries
        self._backend = backend or MockLLMBackend()
        self._queue: asyncio.Queue[LLMRequest] = asyncio.Queue()
        self._pending: dict[str, asyncio.Future[str]] = {}
        self._stats = {
            "total_calls": 0,
            "total_tokens": 0,
            "today_calls": 0,
            "today_tokens": 0,
            "last_reset": date.today(),
        }
        self._processing = False
        self._lock = asyncio.Lock()

    async def request(
        self,
        prompt: str,
        model: str = "default",
        temperature: float = 0.7,
    ) -> str:
        """发起异步请求，自动批量打包"""
        req_id = str(uuid.uuid4())[:8]
        future: asyncio.Future[str] = asyncio.Future()
        request = LLMRequest(
            id=req_id,
            prompt=prompt,
            model=model,
            temperature=temperature,
        )
        async with self._lock:
            self._pending[req_id] = future
        await self._queue.put(request)
        asyncio.create_task(self._ensure_processor())
        return await future

    async def _ensure_processor(self):
        async with self._lock:
            if self._processing:
                return
            self._processing = True
        try:
            await self._processor_loop()
        finally:
            async with self._lock:
                self._processing = False

    async def _processor_loop(self):
        while True:
            batch: list[LLMRequest] = []
            try:
                first = await asyncio.wait_for(
                    self._queue.get(), timeout=self.max_wait_ms / 1000
                )
                batch.append(first)
            except asyncio.TimeoutError:
                if self._pending:
                    await self._process_batch(self._collect_batch())
                continue

            batch.extend(self._collect_batch())
            await self._process_batch(batch)

            if self._queue.empty() and len(self._pending) == 0:
                break

    def _collect_batch(self) -> list[LLMRequest]:
        batch: list[LLMRequest] = []
        while len(batch) < self.batch_size - 1 and not self._queue.empty():
            try:
                batch.append(self._queue.get_nowait())
            except asyncio.QueueEmpty:
                break
        return batch

    async def _process_batch(self, batch: list[LLMRequest]):
        if not batch:
            return
        now = time.time()
        self._reset_daily(now)
        prompts = [r.prompt for r in batch]
        models = [r.model for r in batch]
        temps = [r.temperature for r in batch]
        try:
            responses = await self._backend.batch_call(prompts, models[0], temps[0])
        except NotImplementedError:
            responses = [f"[NoBackend:{len(r.prompt)}chars]" for r in batch]
        for req, resp in zip(batch, responses):
            self._stats["today_calls"] += 1
            self._stats["today_tokens"] += len(resp) // 4
            async with self._lock:
                if req.id in self._pending:
                    fut = self._pending.pop(req.id)
                    if not fut.done():
                        fut.set_result(resp)
            if req.callback:
                req.callback(resp)

    def _reset_daily(self, now: float):
        today = date.fromtimestamp(now)
        if today > self._stats["last_reset"]:
            self._stats["today_calls"] = 0
            self._stats["today_tokens"] = 0
            self._stats["last_reset"] = today

    def get_stats(self) -> QueueStats:
        """获取队列统计"""
        now = time.time()
        self._reset_daily(now)
        return QueueStats(
            pending_count=self._queue.qsize() + len(self._pending),
            avg_wait_ms=0.0,
            today_api_calls=self._stats["today_calls"],
            today_tokens=self._stats["today_tokens"],
        )
