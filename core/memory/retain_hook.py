"""
Anima v6.5 记忆 Retain Hook

在对话结束后自动提取关键信息并写入 AnimaDB。

两种触发方式：
1. OpenClaw hook 写入 ~/.anima/queue/incoming.jsonl（主要方式）
2. Python 代码直接调用 hook.enqueue()（备用方式）

核心原则：**绝不影响正常对话**
- 所有写入在后台线程完成
- OpenClaw hook 写文件 < 1ms
- Python daemon 批量读队列，不阻塞 OpenClaw

用法：
    # Python daemon 启动（定期运行）
    python3 -m core.memory.retain_daemon

    # 或在代码中使用
    from core.memory.retain_hook import RetainHook
    hook = RetainHook(agent_id="清禾")
    hook.shutdown()  # session 结束时
"""

import hashlib
import json
import logging
import os
import threading
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

from .storage import AnimaDB, MemoryFact

logger = logging.getLogger(__name__)


# ============================================================
# 轻量过滤器（< 0.1ms）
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
        from collections import OrderedDict
        self._seen: OrderedDict[str, None] = OrderedDict()
        self._max_size = max_size
        self._lock = threading.Lock()

    def is_duplicate(self, text: str) -> bool:
        h = hashlib.md5(text.encode()).hexdigest()
        with self._lock:
            if h in self._seen:
                self._seen.move_to_end(h)  # LRU: 最近使用移到末尾
                return True
            self._seen[h] = None
            if len(self._seen) > self._max_size:
                self._seen.popitem(last=False)  # 淘汰最旧的
        return False


# ============================================================
# 队列条目
# ============================================================

@dataclass
class RetainItem:
    content: str
    source: str = ""
    direction: str = "sent"
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    metadata: dict = field(default_factory=dict)

    @staticmethod
    def from_json(line: str) -> "RetainItem | None":
        try:
            obj = json.loads(line.strip())
            if not obj.get("content"):
                return None
            return RetainItem(
                content=obj["content"],
                source=obj.get("sessionKey", "") or obj.get("source", ""),
                direction=obj.get("direction", "sent"),
                timestamp=obj.get("timestamp", datetime.now().isoformat()),
                metadata=obj,
            )
        except (json.JSONDecodeError, KeyError):
            return None


# ============================================================
# 后台写入线程
# ============================================================

class BackgroundWriter(threading.Thread):
    """
    监听 ~/.anima/queue/incoming.jsonl，批量写入数据库。

    OpenClaw hook 写文件，Python daemon 读文件，两边完全解耦。
    """

    def __init__(
        self,
        db: AnimaDB,
        agent_id: str,
        queue_path: str = "~/.anima/queue/incoming.jsonl",
        batch_size: int = 5,
        poll_interval: float = 10.0,
    ):
        super().__init__(daemon=True, name="anima-retain-writer")
        self.db = db
        self.agent_id = agent_id
        self.queue_path = Path(queue_path).expanduser()
        self.queue_path.parent.mkdir(parents=True, exist_ok=True)
        self.batch_size = batch_size
        self.poll_interval = poll_interval

        self._lock = threading.Lock()
        self._stop = False
        self._stats = {"read": 0, "flushed": 0, "skipped": 0, "errors": 0, "dropped": 0, "enqueued": 0}
        self._deduper = ContentDeduper()
        self._queue: deque[RetainItem] = deque(maxlen=100)
        self._event = threading.Event()

    def run(self):
        logger.info(f"RetainHook writer started, watching {self.queue_path}")
        while not self._stop:
            self._event.wait(timeout=self.poll_interval)
            self._event.clear()
            self._drain_all()

        # 停止前最后 drain
        self._drain_all(all_remaining=True)
        logger.info("RetainHook writer stopped")

    def enqueue(self, item: RetainItem):
        """直接入队（供 RetainHook.on_post_execute 调用）"""
        with self._lock:
            self._queue.append(item)
            self._stats["enqueued"] += 1
        self._event.set()

    def _drain_all(self, all_remaining: bool = False):
        """同时处理队列文件和直接入队的内容"""
        # 1. 处理直接入队的（已在 enqueue 前去重，不再二次检查）
        direct_items = []
        with self._lock:
            if all_remaining:
                direct_items = list(self._queue)
                self._queue.clear()
            else:
                for _ in range(min(self.batch_size, len(self._queue))):
                    direct_items.append(self._queue.popleft())

        if direct_items:
            self._write_batch(direct_items)

        # 2. 处理队列文件
        self._drain_queue(all_remaining=all_remaining)

    def _drain_queue(self, all_remaining: bool = False):
        """从队列文件读取新条目并写入数据库（原子 rename 防并发丢数据）"""
        if not self.queue_path.exists():
            return

        # 原子 rename：先把队列文件改名，再读取处理
        tmp_path = self.queue_path.with_suffix('.processing')
        try:
            self.queue_path.rename(tmp_path)
        except (FileNotFoundError, OSError):
            return  # 文件不存在或被其他进程抢走

        try:
            content = tmp_path.read_text(encoding="utf-8")
            lines = content.splitlines()
        except Exception as e:
            logger.warning(f"Failed to read queue file: {e}")
            # 恢复文件
            try:
                tmp_path.rename(self.queue_path)
            except OSError:
                pass
            return

        new_items = []
        kept_lines = []  # 未处理的行保留下来
        seen_count = 0

        for line in lines:
            if not line.strip():
                continue
            item = RetainItem.from_json(line)
            if item is None:
                kept_lines.append(line)  # 格式错误的行也保留
                continue

            if self._deduper.is_duplicate(item.content):
                seen_count += 1
                kept_lines.append(line)  # 重复的行保留
                continue

            if not all_remaining and len(new_items) >= self.batch_size:
                kept_lines.append(line)  # 超过批量的行保留，不处理
                continue

            new_items.append(item)

        if new_items:
            self._write_batch(new_items)

        # 先写回保留的行，再删临时文件（原子性）
        try:
            self.queue_path.write_text("\n".join(kept_lines) + "\n", encoding="utf-8")
        except Exception as e:
            logger.warning(f"Failed to rewrite queue file: {e}")

        try:
            tmp_path.unlink()
        except OSError:
            pass

        with self._lock:
            self._stats["read"] += len(new_items) + seen_count
            self._stats["skipped"] += seen_count

    def _write_batch(self, items: list[RetainItem]):
        facts = [
            MemoryFact(
                text=item.content,
                fact_type="experience",
                agent_id=self.agent_id,
                source=f"hook:{item.source}" if item.source else "hook",
                tags=["auto_retain"],
            )
            for item in items
        ]
        try:
            self.db.save_facts_batch(facts)
            with self._lock:
                self._stats["flushed"] += len(facts)
            logger.debug(f"Flushed {len(facts)} items from queue")
        except Exception as e:
            with self._lock:
                self._stats["errors"] += 1
            logger.warning(f"Write failed: {e}")

    def shutdown(self, timeout: float = 5.0):
        self._stop = True
        self.join(timeout=timeout)

    @property
    def stats(self) -> dict:
        with self._lock:
            return {**self._stats}


# ============================================================
# RetainHook — 主入口（兼容旧接口）
# ============================================================

class RetainHook:
    """
    记忆 Retain Hook 主类。

    兼容旧接口（直接 enqueue），同时也由 BackgroundWriter 从队列文件读取。
    """

    def __init__(
        self,
        agent_id: str,
        db_path: str = "~/.anima/anima.db",
        queue_path: str = "~/.anima/queue/incoming.jsonl",
        poll_interval: float = 10.0,
        batch_size: int = 5,
    ):
        self.agent_id = agent_id
        self._db = AnimaDB(db_path)
        self._writer = BackgroundWriter(
            db=self._db,
            agent_id=agent_id,
            queue_path=queue_path,
            poll_interval=poll_interval,
            batch_size=batch_size,
        )
        self._writer.start()
        logger.info(f"RetainHook ready for {agent_id}")

    async def on_post_execute(self, context: dict[str, Any]) -> None:
        """兼容旧接口（目前由队列文件驱动）"""
        try:
            user_msg = context.get("user_message", "")
            assistant_msg = context.get("assistant_message", "")
            conversation = f"User: {user_msg}\nAssistant: {assistant_msg}"
            if not should_retain(conversation):
                return
            # 去重也在 enqueue 前做，避免 stat 膨胀
            if self._writer._deduper.is_duplicate(conversation):
                return
            self._writer.enqueue(RetainItem(content=conversation, source="post_execute"))
        except Exception:
            pass

    def shutdown(self):
        self._writer.shutdown()

    @property
    def stats(self) -> dict:
        return self._writer.stats


# ============================================================
# 启动入口
# ============================================================

def main():
    import argparse

    parser = argparse.ArgumentParser(description="Anima Retain Hook Daemon")
    parser.add_argument("--agent", default="default", help="Agent ID")
    parser.add_argument("--db", default="~/.anima/anima.db", help="AnimaDB path")
    parser.add_argument("--queue", default="~/.anima/queue/incoming.jsonl", help="Queue file")
    parser.add_argument("--poll", type=float, default=10.0, help="Poll interval (seconds)")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    db = AnimaDB(args.db)
    writer = BackgroundWriter(
        db=db,
        agent_id=args.agent,
        queue_path=args.queue,
        poll_interval=args.poll,
    )
    writer.start()
    logger.info(f"Daemon running. PID={threading.current_thread().ident}")
    while True:
        time.sleep(60)


if __name__ == "__main__":
    main()
