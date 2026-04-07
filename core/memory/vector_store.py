"""
Anima v6.5 向量层 — Qdrant 本地文件模式（可选依赖）

架构决策（立文确认 2026-04-06）：
- Qdrant 本地文件模式，零服务，pip install 即用
- 向量维度由 Ollama 模型决定（Gemma 4 26B）
- 支持按 fact_type / agent_id / time 过滤
- 未安装 qdrant_client 时优雅降级：所有操作返回空结果

用法：
    vs = AnimaVectorStore("~/.anima/vectors")
    vs.upsert("fact_id", embedding, {"text": "...", "fact_type": "world"})
    results = vs.search(query_embedding, limit=20)
"""

import json
import logging
import urllib.request
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

# Qdrant 可选导入
try:
    from qdrant_client import QdrantClient
    from qdrant_client.models import (
        Distance,
        FieldCondition,
        Filter,
        MatchValue,
        PointStruct,
        VectorParams,
    )
    QDRANT_AVAILABLE = True
except ImportError:
    QDRANT_AVAILABLE = False
    logger.info(
        "qdrant_client not installed. Vector search disabled. "
        "Install with: pip install qdrant-client"
    )

COLLECTION_NAME = "anima_memories"


class AnimaVectorStore:
    """
    Anima 向量存储。

    基于 Qdrant 本地文件模式，零服务依赖。
    未安装 qdrant_client 时自动降级：所有写入静默跳过，所有查询返回空列表。
    """

    def __init__(
        self,
        storage_path: str = "~/.anima/vectors",
        vector_size: int = 3584,
        ollama_url: str = "http://localhost:11434",
        embed_model: str = "nomic-embed-text",
    ):
        self.storage_path = Path(storage_path).expanduser()
        self.ollama_url = ollama_url
        self.embed_model = embed_model
        self._vector_size = vector_size
        self._available = QDRANT_AVAILABLE
        self.client = None

        if not self._available:
            logger.warning("AnimaVectorStore running in degraded mode (no qdrant_client)")
            return

        self.storage_path.mkdir(parents=True, exist_ok=True)

        # 检测向量维度
        try:
            test_emb = self.embed("test")
            self._vector_size = len(test_emb)
            logger.info(f"Detected embedding dimension: {self._vector_size}")
        except Exception as e:
            logger.warning(f"Failed to detect embedding dimension, using default {vector_size}: {e}")

        # 初始化 Qdrant
        self.client = QdrantClient(path=str(self.storage_path))
        self._ensure_collection()

    @property
    def available(self) -> bool:
        """是否可用（qdrant 已安装且初始化成功）"""
        return self._available and self.client is not None

    def _ensure_collection(self):
        """确保 collection 存在"""
        collections = [c.name for c in self.client.get_collections().collections]
        if COLLECTION_NAME not in collections:
            self.client.create_collection(
                COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=self._vector_size,
                    distance=Distance.COSINE,
                ),
            )
            logger.info(f"Created collection '{COLLECTION_NAME}' with dim={self._vector_size}")

    # ============================================================
    # Embedding（Ollama API）
    # ============================================================

    def embed(self, text: str) -> list[float]:
        """通过 Ollama 获取文本 embedding"""
        payload = json.dumps({"model": self.embed_model, "input": text}).encode("utf-8")
        req = urllib.request.Request(
            f"{self.ollama_url}/api/embed",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read().decode("utf-8"))
        return result["embeddings"][0]

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """批量 embedding"""
        payload = json.dumps({"model": self.embed_model, "input": texts}).encode("utf-8")
        req = urllib.request.Request(
            f"{self.ollama_url}/api/embed",
            data=payload,
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.loads(resp.read().decode("utf-8"))
        return result["embeddings"]

    # ============================================================
    # 写入
    # ============================================================

    def upsert(self, fact_id: str, text: str, metadata: dict[str, Any] | None = None):
        """
        写入单条记忆向量。

        Args:
            fact_id: 记忆 ID（与 AnimaDB 的 fact_id 对应）
            text: 记忆文本
            metadata: payload 元数据（fact_type, agent_id, created_at 等）
        """
        if not self.available:
            return

        embedding = self.embed(text)
        payload = metadata or {}
        payload["text"] = text

        self.client.upsert(
            COLLECTION_NAME,
            points=[PointStruct(
                id=self._str_to_int_id(fact_id),
                vector=embedding,
                payload={**payload, "_fact_id": fact_id},
            )],
        )

    def upsert_batch(self, items: list[dict]):
        """
        批量写入。

        Args:
            items: [{"fact_id": "...", "text": "...", "metadata": {...}}, ...]
        """
        if not self.available or not items:
            return

        texts = [item["text"] for item in items]
        embeddings = self.embed_batch(texts)

        points = []
        for item, emb in zip(items, embeddings):
            payload = item.get("metadata", {})
            payload["text"] = item["text"]
            payload["_fact_id"] = item["fact_id"]
            points.append(PointStruct(
                id=self._str_to_int_id(item["fact_id"]),
                vector=emb,
                payload=payload,
            ))

        self.client.upsert(COLLECTION_NAME, points=points)
        logger.info(f"Upserted {len(points)} vectors")

    # ============================================================
    # 检索
    # ============================================================

    def search(
        self,
        query: str,
        limit: int = 20,
        agent_id: str | None = None,
        fact_type: str | None = None,
    ) -> list[dict]:
        """
        语义检索。

        Args:
            query: 自然语言查询
            limit: 返回数量
            agent_id: 过滤 agent
            fact_type: 过滤类型

        Returns:
            [{"fact_id": "...", "text": "...", "score": 0.95, ...}, ...]
        """
        if not self.available:
            return []

        query_embedding = self.embed(query)
        return self.search_by_vector(query_embedding, limit, agent_id, fact_type)

    def search_by_vector(
        self,
        query_vector: list[float],
        limit: int = 20,
        agent_id: str | None = None,
        fact_type: str | None = None,
    ) -> list[dict]:
        """通过向量检索"""
        if not self.available:
            return []

        # 构建过滤条件
        conditions = []
        if agent_id:
            conditions.append(FieldCondition(key="agent_id", match=MatchValue(value=agent_id)))
        if fact_type:
            conditions.append(FieldCondition(key="fact_type", match=MatchValue(value=fact_type)))

        query_filter = Filter(must=conditions) if conditions else None

        results = self.client.query_points(
            COLLECTION_NAME,
            query=query_vector,
            query_filter=query_filter,
            limit=limit,
        )

        return [
            {
                "fact_id": r.payload.get("_fact_id", str(r.id)),
                "text": r.payload.get("text", ""),
                "score": r.score,
                "fact_type": r.payload.get("fact_type", ""),
                "agent_id": r.payload.get("agent_id", ""),
            }
            for r in results.points
        ]

    # ============================================================
    # 管理
    # ============================================================

    def count(self) -> int:
        """返回向量数量"""
        if not self.available:
            return 0
        info = self.client.get_collection(COLLECTION_NAME)
        return info.points_count

    def delete(self, fact_id: str):
        """删除单条向量"""
        if not self.available:
            return
        self.client.delete(
            COLLECTION_NAME,
            points_selector=[self._str_to_int_id(fact_id)],
        )

    def stats(self) -> dict:
        """统计信息"""
        if not self.available:
            return {
                "collection": COLLECTION_NAME,
                "vectors": 0,
                "dimension": self._vector_size,
                "storage_path": str(self.storage_path),
                "status": "degraded (qdrant_client not installed)",
            }
        info = self.client.get_collection(COLLECTION_NAME)
        return {
            "collection": COLLECTION_NAME,
            "vectors": info.points_count,
            "dimension": self._vector_size,
            "storage_path": str(self.storage_path),
            "status": "active",
        }

    @staticmethod
    def _str_to_int_id(s: str) -> int:
        """UUID 字符串转确定性 int（跨进程稳定，碰撞概率极低）"""
        import uuid as _uuid
        try:
            return _uuid.UUID(s).int >> 64
        except ValueError:
            # 非 UUID 格式，用 md5 确保确定性
            import hashlib
            return int(hashlib.md5(s.encode()).hexdigest(), 16) >> 64
