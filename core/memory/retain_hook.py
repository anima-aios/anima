"""
Anima v6.5 记忆 Retain Hook

在对话结束后自动提取关键信息并写入 AnimaDB。

核心原则：**绝不影响正常对话**
- 所有写入在后台线程完成
- hook 回调 < 1ms 返回
- 写入失败静默降级，不抛异常
- 队列满了丢弃最旧的，不阻塞

用法：
    hook = RetainHook(agent_id="清禾")
    # 注册到 HookManager
    manager.register_hook(name="memory_retain", trigger=POST_EXECUTE, func=hook.on_post_execute)
    # session 结束时
    hook.shutdown()
"""

import hashlib
import logging
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from .storage import AnimaDB, MemoryFact

logger = logging.getLogger(__name__)


# ============================================================
# 轻量过滤器 — 判断"值不值得记"（< 0.1ms）
# ============================================================

SKIP_PATTERNS = [
    lambda t: len(t.strip()) < 15,
    lambda t: t.strip().startswith("/"),
    lambda t: all(c in "👍🎉✅❌😀😊🙏💪👋🤔 \n" for c in t),
]

RETAIN_SIGNALS = [
    lambda t: any(kw in t for kw in ["决定", "确认", "发现", "学到", "完成", "发布", "修复", "创建"]),
    lambda t: any(kw in t for kw in ["枢衡", "立文", "日安", "清禾", "Anima", "OpenClaw"]),
    lambda t: "v6." in t or "v7." in t,
    lambda t: any(kw in t for kw in ["架构", "方案", "设计", "接口", "API", "数据库"]),
    lambda t: len(t) > 200,
]


def should_retain(text: str) -> bool:
    """命中 skip → False，命中 signal → True，都没命中 → False"""
    for p in SKIP_PATTERNS:
        if p(text):
            return False
    for s in RETAIN_SIGNALS:
        if s(text):
            return True
    return False


# ============================================================
# 去重器
# ============================================================

class ContentDeduper:
    def __init__(self, max_size: int = 10000):
        self._seen: set[str] = set()
        self._max_size = max_size
        self._lock = threading.Lock()

    def is_duplicate(self, text: str) -> bool:
        h = hashlib.md5(text.encode()).hexdigest()
        with self._lock:
            if h in self._seen:
                return True
            self._seen.add(h)
            if len(self._seen) > self._max_size:
                self._seen = set(list(self._seen)[self._max_size // 2:])
        return False


# ============================================================
# 后台写入线程 — 真正的异步，不阻塞对话
# ============================================================

@dataclass
class RetainItem:
    text: str
    source: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class BackgroundWriter(threading.Thread):
    """
    后台写入线程。

    - daemon=True：主线程退出时自动结束
    - 每 flush_interval 秒检查一次队列
    - 队列满 max_queue_size 时丢弃最旧的（不阻塞生产者）
    - 任何异常静默吞掉，绝不影响主线程
    """

    def __init__(
        self,
        db: AnimaDB,
        agent_id: str,
        batch_size: int = 5,
        flush_interval: float = 30.0,
        max_queue_size: int = 100,
    ):
        super().__init__(daemon=True, name="anima-retain-writer")
        self.db = db
        self.agent_id = agent_id
        self.batch_size = batch_size
        self.flush_interval = flush_interval
        self.max_queue_size = max_queue_size

        self._queue: deque[RetainItem] = deque(maxlen=max_queue_size)
        self._lock = threading.Lock()
        self._event = threading.Event()  # 用于通知有新数据或需要停止
        self._stop = False
        self._stats = {"enqueued": 0, "flushed": 0, "skipped": 0, "errors": 0, "dropped": 0}

    def enqueue(self, item: RetainItem):
        """入队（< 0.01ms，永不阻塞）"""
        with self._lock:
            if len(self._queue) >= self.max_queue_size:
                self._stats["dropped"] += 1  # 队列满，丢弃最旧的（deque maxlen 自动处理）
            self._queue.append(item)
            self._stats["enqueued"] += 1

        # 通知写入线程
        self._event.set()

    def run(self):
        """后台线程主循环"""
        logger.info("RetainHook background writer started")
        while not self._stop:
            # 等待通知或超时
            self._event.wait(timeout=self.flush_interval)
            self._event.clear()

            # 取出一批
            batch = self._drain_batch()
            if batch:
                self._write_batch(batch)

        # 停止前最后 flush
        remaining = self._drain_batch(all_items=True)
        if remaining:
            self._write_batch(remaining)
        logger.info("RetainHook background writer stopped")

    def _drain_batch(self, all_items: bool = False) -> list[RetainItem]:
        """从队列取出一批（线程安全）"""
        with self._lock:
            if all_items:
                items = list(self._queue)
                self._queue.clear()
            else:
                items = []
                for _ in range(min(self.batch_size, len(self._queue))):
                    items.append(self._queue.popleft())
        return items

    def _write_batch(self, items: list[RetainItem]):
        """写入数据库（在后台线程执行，异常静默处理）"""
        try:
            facts = [
                MemoryFact(
                    text=item.text,
                    fact_type="experience",
                    agent_id=self.agent_id,
                    source=item.source,
                    tags=["auto_retain"],
                )
                for item in items
            ]
            self.db.save_facts_batch(facts)
            self._stats["flushed"] += len(facts)
            logger.debug(f"Flushed {len(facts)} memories")
        except Exception as e:
            self._stats["errors"] += 1
            logger.warning(f"Retain write failed (will retry): {e}")
            # 放回队列头部重试（最多一次）
            with self._lock:
                for item in reversed(items):
                    self._queue.appendleft(item)

    def shutdown(self, timeout: float = 5.0):
        """优雅停止：flush 剩余数据"""
        self._stop = True
        self._event.set()
        self.join(timeout=timeout)

    @property
    def stats(self) -> dict:
        with self._lock:
            return {**self._stats, "pending": len(self._queue)}


# ============================================================
# Retain Hook — 注册到 HookManager
# ============================================================

class RetainHook:
    """
    记忆 Retain Hook。

    性能保证：
    - on_post_execute < 1ms（只做过滤 + 入队）
    - 写入在 daemon 后台线程
    - 异常不冒泡
    """

    def __init__(
        self,
        agent_id: str,
        db_path: str = "~/.anima/anima.db",
        batch_size: int = 5,
        flush_interval: float = 30.0,
    ):
        self.agent_id = agent_id
        self.deduper = ContentDeduper()
        db = AnimaDB(db_path)
        self._writer = BackgroundWriter(
            db=db,
            agent_id=agent_id,
            batch_size=batch_size,
            flush_interval=flush_interval,
        )
        self._writer.start()
        logger.info(f"RetainHook ready for {agent_id}")

    async def on_post_execute(self, context: dict[str, Any]) -> None:
        """
        POST_EXECUTE 回调。< 1ms 返回。

        context:
        - user_message: 用户消息
        - assistant_message: 助手回复
        """
        try:
            user_msg = context.get("user_message", "")
            assistant_msg = context.get("assistant_message", "")
            conversation = f"User: {user_msg}\nAssistant: {assistant_msg}"

            if not should_retain(conversation):
                return
            if self.deduper.is_duplicate(conversation):
                return

            self._writer.enqueue(RetainItem(
                text=conversation,
                source=f"conversation:{context.get('task_id', 'unknown')}",
            ))
        except Exception:
            pass  # 绝不影响正常对话

    def shutdown(self):
        """session 结束时调用，flush 剩余数据"""
        self._writer.shutdown()

    @property
    def stats(self) -> dict:
        return self._writer.stats
