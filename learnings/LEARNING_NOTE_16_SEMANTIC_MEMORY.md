# 学习笔记 - Semantic Memory（语义记忆搜索）

**学习日期：** 2026-03-29  
**技能来源：** 技能仓库 - semantic-memory.zip  
**类型：** 高优先级（与 Anima 核心能力相关）  
**规模：** 工具推荐（memsearch 库）

---

## 📊 五步评估分析

### 第一步：理解原设计

**解决问题：**
- Markdown 记忆文件无法高效检索
- 关键词搜索力不从心（遗漏语义匹配）
- 随着记忆增长，查找特定决策变得困难
- 加载整个文件浪费 Token 在不相关内容上

**核心机制：**
- **向量化索引**：将所有记忆文件转为向量
- **语义搜索**：按含义查询，而非关键词
- **混合搜索**：稠密向量 + BM25 全文搜索 + RRF 重排
- **增量更新**：SHA-256 哈希，仅嵌入新/变更内容
- **文件监视**：自动重新索引变更文件

**使用场景：**
- "我们上次讨论部署架构是什么时候？说了什么？"
- "我关于 X 做了什么决定？"
- "我们选择了哪种缓存方案？"（即使记忆中没有"缓存"一词）

---

### 第二步：对比现状

| | Semantic Memory | Anima AIOS | 差异 |
|---|-----------------|-----------|------|
| **搜索方式** | 向量语义搜索 | ❌ 无 | ⚠️ 可补充 |
| **索引机制** | 向量化 + SHA-256 去重 | ❌ 无 | ⚠️ 可补充 |
| **混合搜索** | 稠密向量 + BM25 + RRF | ❌ 无 | ⚠️ 可补充 |
| **增量更新** | 仅嵌入变更内容 | ❌ 无 | ⚠️ 可补充 |
| **文件监视** | 自动重新索引 | ❌ 无 | ⚠️ 可补充 |

---

### 第三步：评估增强价值

| 吸收点 | 增强价值 | 成本 | 冲突风险 | 分析 |
|-------|---------|------|---------|------|
| **向量化索引** | 🟢 高（语义检索） | 中 | 🟢 无 | 补充 Anima 记忆检索 |
| **混合搜索** | 🟢 高（语义 + 关键词） | 中 | 🟢 无 | 补充检索准确率 |
| **增量更新** | 🟢 高（节省成本） | 低 | 🟢 无 | SHA-256 去重 |
| **文件监视** | 🟡 中（自动索引） | 低 | 🟢 无 | 自动重新索引 |
| **memsearch 集成** | 🟢 高（现成方案） | 低 | 🟢 无 | 直接集成工具 |

---

### 第四步：做出决策

| 吸收点 | 决策 | 原因 |
|-------|------|------|
| 向量化索引 | ✅ 吸收 | 语义检索核心 |
| 混合搜索 | ✅ 吸收 | 准确率提升 |
| 增量更新 | ✅ 吸收 | 节省嵌入成本 |
| 文件监视 | ✅ 吸收 | 自动索引 |
| memsearch 集成 | ✅ 吸收 | 现成可靠方案 |

---

### 第五步：决策原因

#### ✅ 全部吸收（5 项）

1. **向量化索引**
   - 增强：语义检索能力
   - 方式：Embedding 模型转向量
   - 位置：vector_index.py

2. **混合搜索**
   - 增强：语义 + 关键词双重匹配
   - 方式：稠密向量 + BM25 + RRF 重排
   - 位置：hybrid_search.py

3. **增量更新**
   - 增强：节省嵌入成本
   - 方式：SHA-256 内容哈希去重
   - 位置：incremental_indexer.py

4. **文件监视**
   - 增强：自动索引变更
   - 方式：watchdog 库监视文件变化
   - 位置：file_watcher.py

5. **memsearch 集成**
   - 增强：现成可靠方案
   - 方式：pip install memsearch
   - 位置：外部工具集成

---

## 🏗️ 核心架构分析

### 技术方案

```
记忆文件 (Markdown)
    ↓
Embedding 模型 (OpenAI/Google/Voyage/Ollama/Local)
    ↓
向量数据库 (Milvus/SQLite+ 向量/Qdrant/Chroma)
    ↓
查询时：语义搜索 → Top K → 拼接上下文
```

### 核心流程

**1. 索引流程：**
```bash
# 安装
pip install memsearch

# 配置
memsearch config init

# 索引（首次全量）
memsearch index ~/path/to/your/memory/

# 增量索引（仅新/变更内容）
memsearch index ~/path/to/your/memory/
```

**2. 搜索流程：**
```bash
# 语义搜索
memsearch search "我们选择了哪种缓存方案？"

# 输出：最相关的记忆片段 + 来源文件
```

**3. 实时同步：**
```bash
# 启动文件监视器
memsearch watch ~/path/to/your/memory/

# 自动：文件变更 → 重新索引
```

---

### 关键技术洞察

**1. SHA-256 内容哈希去重**
```python
# 每个数据块由 SHA-256 内容哈希标识
import hashlib

def compute_chunk_hash(content: str) -> str:
    return hashlib.sha256(content.encode()).hexdigest()

# 重新运行索引时：
# - 哈希匹配 → 跳过（零浪费 API 调用）
# - 哈希不匹配 → 重新嵌入
```

**2. 混合搜索（Hybrid Search）**
```
查询："我们选择了哪种缓存方案？"

1. 稠密向量搜索（语义相似性）
   - "Redis"（即使没有"缓存"一词）
   - "Memcached"
   - "本地存储"

2. BM25 全文搜索（关键词匹配）
   - "缓存"
   - "方案"
   - "选择"

3. RRF 重排（Reciprocal Rank Fusion）
   - 合并两个结果集
   - 按倒数排名融合
   - 返回最佳匹配
```

**3. 增量更新逻辑**
```python
def incremental_index(memory_dir: Path, existing_hashes: dict):
    new_chunks = []
    
    for file in memory_dir.glob("*.md"):
        content = file.read_text()
        chunks = split_into_chunks(content)
        
        for chunk in chunks:
            chunk_hash = compute_chunk_hash(chunk)
            
            # 仅嵌入新/变更内容
            if chunk_hash not in existing_hashes:
                embedding = embed(chunk)
                new_chunks.append({
                    'content': chunk,
                    'embedding': embedding,
                    'hash': chunk_hash,
                    'source': str(file)
                })
    
    # 批量插入向量数据库
    if new_chunks:
        vector_db.insert(new_chunks)
        update_hashes(new_chunks)
```

---

## 💡 对 Anima 的启发

### 1. 向量化索引实现

**当前 Anima：**
- 无向量检索能力

**增强后：**
```python
# ~/.anima/core/vector_index.py

from pathlib import Path
from typing import List, Dict
import hashlib
from sentence_transformers import SentenceTransformer

class VectorIndexer:
    """向量索引器"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
        self.index_dir = Path("~/.anima/vector_index/").expanduser()
        self.index_dir.mkdir(parents=True, exist_ok=True)
        self.hashes_file = self.index_dir / "chunk_hashes.json"
        self.existing_hashes = self.load_hashes()
    
    def index_memory_files(self, memory_dir: Path):
        """索引记忆文件"""
        new_chunks = []
        
        for file in memory_dir.glob("*.md"):
            content = file.read_text(encoding='utf-8')
            chunks = self.split_into_chunks(content, file)
            
            for chunk in chunks:
                chunk_hash = self.compute_hash(chunk['content'])
                
                # 增量更新：仅嵌入新/变更内容
                if chunk_hash not in self.existing_hashes:
                    embedding = self.model.encode(chunk['content'])
                    new_chunks.append({
                        'content': chunk['content'],
                        'embedding': embedding.tolist(),
                        'hash': chunk_hash,
                        'source': str(file),
                        'start_line': chunk['start_line'],
                        'end_line': chunk['end_line']
                    })
        
        # 批量插入向量数据库
        if new_chunks:
            self.insert_to_vector_db(new_chunks)
            self.update_hashes(new_chunks)
        
        return len(new_chunks)
    
    def split_into_chunks(self, content: str, file: Path) -> List[Dict]:
        """分块（按段落/标题）"""
        chunks = []
        lines = content.split('\n')
        current_chunk = []
        start_line = 0
        
        for i, line in enumerate(lines):
            # 按标题分块
            if line.startswith('#'):
                if current_chunk:
                    chunks.append({
                        'content': '\n'.join(current_chunk),
                        'start_line': start_line,
                        'end_line': i
                    })
                current_chunk = [line]
                start_line = i
            else:
                current_chunk.append(line)
        
        # 添加最后一个块
        if current_chunk:
            chunks.append({
                'content': '\n'.join(current_chunk),
                'start_line': start_line,
                'end_line': len(lines)
            })
        
        return chunks
    
    def compute_hash(self, content: str) -> str:
        """计算 SHA-256 哈希"""
        return hashlib.sha256(content.encode()).hexdigest()
    
    def insert_to_vector_db(self, chunks: List[Dict]):
        """插入向量数据库（简化版：使用 FAISS）"""
        import faiss
        import numpy as np
        
        embeddings = np.array([c['embedding'] for c in chunks], dtype=np.float32)
        
        # 加载或创建索引
        index_path = self.index_dir / "faiss.index"
        if index_path.exists():
            index = faiss.read_index(str(index_path))
        else:
            index = faiss.IndexFlatL2(embeddings.shape[1])
        
        # 添加向量
        index.add(embeddings)
        
        # 保存索引
        faiss.write_index(index, str(index_path))
        
        # 保存元数据
        self.save_metadata(chunks)
    
    def load_hashes(self) -> Dict:
        """加载现有哈希"""
        if self.hashes_file.exists():
            import json
            return json.loads(self.hashes_file.read_text(encoding='utf-8'))
        return {}
    
    def update_hashes(self, chunks: List[Dict]):
        """更新哈希记录"""
        for chunk in chunks:
            self.existing_hashes[chunk['hash']] = {
                'source': chunk['source'],
                'timestamp': datetime.now().isoformat()
            }
        
        import json
        self.hashes_file.write_text(
            json.dumps(self.existing_hashes, indent=2, ensure_ascii=False),
            encoding='utf-8'
        )
    
    def save_metadata(self, chunks: List[Dict]):
        """保存元数据"""
        metadata_file = self.index_dir / "metadata.jsonl"
        with open(metadata_file, 'a', encoding='utf-8') as f:
            for chunk in chunks:
                import json
                f.write(json.dumps(chunk, ensure_ascii=False) + '\n')
```

---

### 2. 混合搜索实现

**当前 Anima：**
- 无搜索能力

**增强后：**
```python
# ~/.anima/core/hybrid_search.py

from typing import List, Dict, Tuple
from pathlib import Path
import faiss
import numpy as np
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer

class HybridSearcher:
    """混合搜索（语义 + 关键词）"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model = SentenceTransformer(model_name)
        self.index_dir = Path("~/.anima/vector_index/").expanduser()
        
        # 加载 FAISS 索引
        self.faiss_index = self.load_faiss_index()
        
        # 加载 BM25 索引
        self.bm25_index = self.load_bm25_index()
        
        # 加载元数据
        self.metadata = self.load_metadata()
    
    def search(self, query: str, top_k: int = 5) -> List[Dict]:
        """混合搜索"""
        # 1. 语义搜索（FAISS）
        query_embedding = self.model.encode([query])
        faiss_scores, faiss_indices = self.faiss_index.search(query_embedding, top_k)
        
        faiss_results = []
        for i, idx in enumerate(faiss_indices[0]):
            if idx < len(self.metadata):
                faiss_results.append({
                    'content': self.metadata[idx]['content'],
                    'source': self.metadata[idx]['source'],
                    'score': faiss_scores[0][i],
                    'method': 'semantic'
                })
        
        # 2. 关键词搜索（BM25）
        bm25_results = self.bm25_search(query, top_k)
        
        # 3. RRF 重排（Reciprocal Rank Fusion）
        reranked = self.reciprocal_rank_fusion(faiss_results, bm25_results, k=60)
        
        return reranked[:top_k]
    
    def bm25_search(self, query: str, top_k: int) -> List[Dict]:
        """BM25 关键词搜索"""
        from rank_bm25 import BM25Okapi
        
        # 分词查询
        query_tokens = query.split()
        
        # BM25 评分
        scores = self.bm25_index.get_scores(query_tokens)
        
        # 取 Top K
        top_indices = np.argsort(scores)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            if scores[idx] > 0:
                results.append({
                    'content': self.metadata[idx]['content'],
                    'source': self.metadata[idx]['source'],
                    'score': float(scores[idx]),
                    'method': 'keyword'
                })
        
        return results
    
    def reciprocal_rank_fusion(
        self, 
        results1: List[Dict], 
        results2: List[Dict], 
        k: int = 60
    ) -> List[Dict]:
        """RRF 重排"""
        from collections import defaultdict
        
        # 合并结果
        fused_scores = defaultdict(float)
        content_map = {}
        
        # 结果集 1（语义搜索）
        for i, result in enumerate(results1):
            rank = i + 1
            fused_scores[result['content']] += 1 / (k + rank)
            content_map[result['content']] = result
        
        # 结果集 2（关键词搜索）
        for i, result in enumerate(results2):
            rank = i + 1
            fused_scores[result['content']] += 1 / (k + rank)
            content_map[result['content']] = result
        
        # 按融合分数排序
        reranked = []
        for content, score in sorted(fused_scores.items(), key=lambda x: x[1], reverse=True):
            result = content_map[content].copy()
            result['fused_score'] = score
            reranked.append(result)
        
        return reranked
    
    def load_faiss_index(self):
        """加载 FAISS 索引"""
        import faiss
        index_path = self.index_dir / "faiss.index"
        if index_path.exists():
            return faiss.read_index(str(index_path))
        return None
    
    def load_bm25_index(self):
        """加载 BM25 索引"""
        from rank_bm25 import BM25Okapi
        
        metadata_file = self.index_dir / "metadata.jsonl"
        if not metadata_file.exists():
            return None
        
        # 加载所有文档
        documents = []
        with open(metadata_file, 'r', encoding='utf-8') as f:
            for line in f:
                import json
                doc = json.loads(line)
                documents.append(doc['content'].split())
        
        return BM25Okapi(documents)
    
    def load_metadata(self) -> List[Dict]:
        """加载元数据"""
        metadata_file = self.index_dir / "metadata.jsonl"
        if not metadata_file.exists():
            return []
        
        metadata = []
        with open(metadata_file, 'r', encoding='utf-8') as f:
            for line in f:
                import json
                metadata.append(json.loads(line))
        
        return metadata
```

---

### 3. 文件监视实现

**当前 Anima：**
- 无自动索引

**增强后：**
```python
# ~/.anima/core/file_watcher.py

from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileModifiedEvent, FileCreatedEvent
import time

class MemoryFileHandler(FileSystemEventHandler):
    """记忆文件变更处理器"""
    
    def __init__(self, indexer):
        self.indexer = indexer
        self.debounce_timer = None
        self.debounce_seconds = 5  # 5 秒防抖
    
    def on_modified(self, event):
        """文件修改事件"""
        if isinstance(event, FileModifiedEvent):
            self.schedule_reindex(event.src_path)
    
    def on_created(self, event):
        """文件创建事件"""
        if isinstance(event, FileCreatedEvent):
            self.schedule_reindex(event.src_path)
    
    def schedule_reindex(self, file_path: str):
        """调度重新索引（防抖）"""
        import threading
        
        if self.debounce_timer:
            self.debounce_timer.cancel()
        
        self.debounce_timer = threading.Timer(
            self.debounce_seconds,
            self.reindex_file,
            args=[file_path]
        )
        self.debounce_timer.start()
    
    def reindex_file(self, file_path: str):
        """重新索引文件"""
        print(f"检测到文件变更：{file_path}")
        
        try:
            path = Path(file_path)
            if path.suffix == '.md':
                # 仅索引新/变更内容
                new_count = self.indexer.index_single_file(path)
                print(f"索引完成：{new_count} 个新数据块")
        except Exception as e:
            print(f"索引失败：{e}")

class FileWatcher:
    """文件监视器"""
    
    def __init__(self, memory_dir: Path, indexer):
        self.memory_dir = memory_dir
        self.indexer = indexer
        self.observer = Observer()
    
    def start(self):
        """启动监视"""
        handler = MemoryFileHandler(self.indexer)
        self.observer.schedule(handler, str(self.memory_dir), recursive=True)
        self.observer.start()
        
        print(f"开始监视记忆文件变更：{self.memory_dir}")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            self.stop()
    
    def stop(self):
        """停止监视"""
        self.observer.stop()
        self.observer.join()
        print("文件监视已停止")
```

---

### 4. memsearch 集成

**当前 Anima：**
- 无外部工具集成

**增强后：**
```python
# ~/.anima/tools/memsearch_integration.py

import subprocess
from pathlib import Path

class MemsearchIntegration:
    """memsearch 集成"""
    
    def __init__(self):
        self.memory_dir = Path("~/.anima/").expanduser()
        self.check_installed()
    
    def check_installed(self):
        """检查是否已安装"""
        try:
            result = subprocess.run(
                ['memsearch', '--version'],
                capture_output=True,
                text=True,
                check=True
            )
            print(f"memsearch 已安装：{result.stdout.strip()}")
        except subprocess.CalledProcessError:
            print("memsearch 未安装，请运行：pip install memsearch")
            raise
    
    def configure(self, embedding_provider: str = "local"):
        """配置 memsearch"""
        subprocess.run(
            ['memsearch', 'config', 'init'],
            check=True
        )
        
        subprocess.run(
            ['memsearch', 'config', 'set', 'embedding.provider', embedding_provider],
            check=True
        )
    
    def index(self):
        """索引记忆文件"""
        print(f"正在索引记忆文件：{self.memory_dir}")
        
        result = subprocess.run(
            ['memsearch', 'index', str(self.memory_dir)],
            capture_output=True,
            text=True,
            check=True
        )
        
        print(f"索引完成：{result.stdout}")
        return result.stdout
    
    def search(self, query: str, top_k: int = 5):
        """搜索记忆"""
        print(f"搜索：{query}")
        
        result = subprocess.run(
            ['memsearch', 'search', query, '--top-k', str(top_k)],
            capture_output=True,
            text=True,
            check=True
        )
        
        return self.parse_search_results(result.stdout)
    
    def watch(self):
        """启动文件监视"""
        print(f"启动文件监视：{self.memory_dir}")
        
        subprocess.run(
            ['memsearch', 'watch', str(self.memory_dir)],
            check=True
        )
    
    def parse_search_results(self, output: str) -> list:
        """解析搜索结果"""
        # 解析 memsearch 输出格式
        results = []
        
        for line in output.split('\n'):
            if line.strip():
                # 提取内容、来源、分数
                results.append({
                    'content': line,
                    'source': 'unknown',
                    'score': 0.0
                })
        
        return results
```

---

## 📋 吸收行动计划

### 本周完成（P1）

1. **集成 memsearch 工具**
   ```bash
   # 安装
   pip install memsearch
   
   # 配置
   memsearch config init
   memsearch config set embedding.provider local
   
   # 索引
   memsearch index ~/.anima/
   ```

2. **实现向量索引器**
   ```python
   # ~/.anima/core/vector_index.py
   - SHA-256 哈希去重
   - 增量更新
   - FAISS 索引
   ```

### 本月完成（P2）

3. **实现混合搜索**
   ```python
   # ~/.anima/core/hybrid_search.py
   - 语义搜索（FAISS）
   - 关键词搜索（BM25）
   - RRF 重排
   ```

4. **实现文件监视**
   ```python
   # ~/.anima/core/file_watcher.py
   - watchdog 库
   - 防抖机制
   - 自动重新索引
   ```

---

## ⚠️ 注意事项

### 1. 与 Anima 5 层记忆整合
- 向量化索引适用于 L2 情景记忆和 L3 语义记忆
- L1 工作记忆不需要向量化（临时性）
- L4 知识宫殿和 L5 元认知需要特殊处理

### 2. 成本优化
- **本地 Embedding**：使用 `all-MiniLM-L6-v2`（免费）
- **增量更新**：SHA-256 去重，仅嵌入变更内容
- **批量索引**：减少 API 调用次数

### 3. 性能考虑
- **FAISS 索引**：快速相似度搜索
- **BM25 索引**：快速关键词匹配
- **RRF 重排**：合并两个结果集

### 4. 替代方案
- **memsearch**：现成工具，快速集成
- **自建方案**：FAISS + BM25 + RRF，更灵活
- **云端方案**：OpenAI Embedding + Pinecone，更强大

---

## 🔗 相关文件

- 技能源码：`/home/技能仓库/semantic-memory.zip`（gzip 格式）
- 解压目录：`/tmp/semantic-memory-skill/`
- 核心文档：
  - `README.md` - 英文说明（4KB）
  - `README_CN.md` - 中文说明（3KB）
- 外部工具：
  - [memsearch GitHub](https://github.com/zilliztech/memsearch)
  - [memsearch 文档](https://zilliztech.github.io/memsearch/)
  - [Milvus 向量数据库](https://milvus.io/)

---

_记录时间：2026-03-29 02:50_  
_记录人：清禾_  
_下次回顾：2026-04-05（周报复盘）_
