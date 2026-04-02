#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Anima AIOS v6.3.1 - Session Memory Sync

定时扫描 session JSONL，提取对话追加到记忆文件。
替代之前的实时 Hook（避免 I/O 打挂服务器）。

三重触发机制：
1. 定时扫描（默认 60 分钟）
2. OpenClaw compaction 前（memoryFlush）
3. session 结束时（/new 或 /reset）

Author: 清禾
Date: 2026-04-02
Version: 6.3.1
"""

# 支持直接运行时的相对导入
if __name__ == '__main__':
    import sys
    from pathlib import Path
    core_dir = Path(__file__).parent
    project_dir = core_dir.parent
    if str(project_dir) not in sys.path:
        sys.path.insert(0, str(project_dir))

import json
import os
import sqlite3
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from collections import defaultdict


def _content_hash(content: str) -> str:
    """计算内容的 MD5 哈希（用于去重）"""
    return hashlib.md5(content.encode('utf-8')).hexdigest()[:16]


class SessionMemorySync:
    """
    Session 记忆同步器
    
    职责：
    - 扫描 session JSONL，提取对话
    - 增量检测（只处理新消息）
    - 追加到每日记忆文件
    - 支持定时触发和手动触发
    """
    
    def __init__(self, openclaw_base: Optional[str] = None,
                 facts_base: Optional[str] = None,
                 sync_interval_minutes: int = 60):
        """
        初始化
        
        Args:
            openclaw_base: OpenClaw 基础目录
            facts_base: Facts 基础目录
            sync_interval_minutes: 同步间隔（分钟）
        """
        try:
            from .session_scanner import SessionScanner
        except ImportError:
            from session_scanner import SessionScanner
        self.base_scanner = SessionScanner(openclaw_base, facts_base)
        self.sync_interval = sync_interval_minutes * 60  # 转为秒
        
        # 初始化增量跟踪数据库
        self._init_sync_state()
    
    def _init_sync_state(self):
        """初始化同步状态（SQLite 跟踪已同步位置）"""
        sync_db_path = self.base_scanner.facts_base / "清禾" / "sync_state.db"
        sync_db_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.sync_db = sync_db_path
        conn = sqlite3.connect(str(sync_db_path))
        cursor = conn.cursor()
        
        # 创建同步状态表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sync_progress (
                session_file TEXT PRIMARY KEY,
                last_line_index INTEGER DEFAULT 0,
                last_sync_time TEXT
            )
        """)
        
        # 创建已同步消息表（用于去重）
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS synced_messages (
                content_hash TEXT PRIMARY KEY,
                synced_at TEXT
            )
        """)
        conn.commit()
        conn.close()
    
    def get_last_sync_line(self, session_file: str) -> int:
        """获取上次同步到的行号"""
        conn = sqlite3.connect(str(self.sync_db))
        cursor = conn.cursor()
        cursor.execute(
            "SELECT last_line_index FROM sync_progress WHERE session_file = ?",
            (session_file,)
        )
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else 0
    
    def update_sync_line(self, session_file: str, line_index: int):
        """更新同步进度"""
        conn = sqlite3.connect(str(self.sync_db))
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO sync_progress (session_file, last_line_index, last_sync_time)
            VALUES (?, ?, ?)
        """, (session_file, line_index, datetime.now().isoformat()))
        conn.commit()
        conn.close()
    
    def is_message_synced(self, content_hash: str) -> bool:
        """检查消息是否已同步（用于去重）"""
        conn = sqlite3.connect(str(self.sync_db))
        cursor = conn.cursor()
        cursor.execute(
            "SELECT 1 FROM synced_messages WHERE content_hash = ?",
            (content_hash,)
        )
        row = cursor.fetchone()
        conn.close()
        return row is not None
    
    def mark_message_synced(self, content_hash: str):
        """标记消息已同步"""
        conn = sqlite3.connect(str(self.sync_db))
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR IGNORE INTO synced_messages (content_hash, synced_at)
            VALUES (?, ?)
        """, (content_hash, datetime.now().isoformat()))
        conn.commit()
        conn.close()
    
    def extract_conversations(self, session_file: Path) -> List[Dict]:
        """
        从 session JSONL 提取对话
        
        Args:
            session_file: session 文件路径
        
        Returns:
            [{'role': 'user/assistant', 'content': str, 'timestamp': str, 'content_hash': str}, ...]
        """
        conversations = []
        last_line = self.get_last_sync_line(str(session_file))
        
        try:
            with open(session_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
                # 只读取新行
                new_lines = lines[last_line:]
                
                for i, line in enumerate(new_lines):
                    line = line.strip()
                    if not line:
                        continue
                    
                    try:
                        record = json.loads(line)
                        record_type = record.get('type', '')
                        
                        if record_type == 'message':
                            message = record.get('message', {})
                            role = message.get('role', '')
                            
                            if role in ('user', 'assistant'):
                                # 提取文本内容
                                content_list = message.get('content', [])
                                text = self._extract_text_content(content_list)
                                
                                if text:
                                    conversations.append({
                                        'role': role,
                                        'content': text,
                                        'timestamp': record.get('timestamp', ''),
                                        'line_index': last_line + i + 1
                                    })
                    
                    except json.JSONDecodeError:
                        continue
        
        except Exception as e:
            print(f"⚠️  处理 {session_file} 时出错：{e}")
        
        return conversations
    
    def _extract_text_content(self, content_list: List) -> str:
        """从 content 数组中提取纯文本"""
        texts = []
        
        if not isinstance(content_list, list):
            return ''
        
        for item in content_list:
            if isinstance(item, dict):
                if item.get('type') == 'text':
                    text = item.get('text', '').strip()
                    if text:
                        texts.append(text)
                elif item.get('type') == 'thinking':
                    # 思考过程默认不记录到记忆
                    pass
        
        return '\n'.join(texts)
    
    def append_to_memory(self, agent_name: str, conversations: List[Dict]):
        """
        追加对话到每日记忆文件
        
        Args:
            agent_name: Agent 名称
            conversations: 对话列表
        """
        if not conversations:
            return
        
        # 去重：只处理未同步的消息
        new_conversations = []
        for conv in conversations:
            content_hash = _content_hash(conv['content'])
            if not self.is_message_synced(content_hash):
                new_conversations.append(conv)
                self.mark_message_synced(content_hash)
        
        if not new_conversations:
            return
        
        # 获取日期
        today = datetime.now().strftime('%Y-%m-%d')
        memory_dir = self.base_scanner.facts_base / agent_name / "memory"
        memory_dir.mkdir(parents=True, exist_ok=True)
        
        memory_file = memory_dir / f"{today}.md"
        
        # 构建追加内容
        entries = []
        for conv in new_conversations:
            role_label = "用户" if conv['role'] == 'user' else "Agent"
            timestamp = conv.get('timestamp', '')
            if timestamp:
                # 提取时间部分
                try:
                    dt = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
                    time_str = dt.strftime('%H:%M')
                except:
                    time_str = ''
            else:
                time_str = ''
            
            content = conv['content'].replace('\n', '\n  ')  # 缩进
            entries.append(f"- **{time_str}** [{role_label}]\n  {content}")
        
        # 追加到文件
        with open(memory_file, 'a', encoding='utf-8') as f:
            if memory_file.stat().st_size == 0:
                f.write(f"# {today} 对话记录\n\n")
            
            f.write(f"\n## {datetime.now().strftime('%H:%M')} 新增对话\n\n")
            f.write('\n\n'.join(entries))
            f.write('\n')
        
        print(f"✅ {agent_name}: 追加 {len(new_conversations)} 条对话到 {memory_file.name}")
    
    def scan_and_sync_all(self) -> Dict[str, int]:
        """
        扫描所有 session 并同步到记忆
        
        Returns:
            {agent_name: 新增对话数, ...}
        """
        results = {}
        
        agents_dir = self.base_scanner.agents_dir
        if not agents_dir.exists():
            print(f"⚠️  Agents 目录不存在：{agents_dir}")
            return results
        
        for agent_dir in agents_dir.iterdir():
            if not agent_dir.is_dir():
                continue
            
            agent_name = agent_dir.name
            if agent_name.startswith('.'):
                continue
            
            # 转换为中文名
            cn_name = self.base_scanner._resolve_agent_cn_name(
                agent_name, 
                self.base_scanner.openclaw_base
            )
            
            sessions_dir = agent_dir / 'sessions'
            if not sessions_dir.exists():
                continue
            
            total_convs = []
            
            # 扫描所有 session 文件
            for session_file in sessions_dir.glob('*.jsonl*'):
                # 跳过 .deleted 文件
                if '.deleted' in session_file.name or '.reset' in session_file.name:
                    continue
                
                convs = self.extract_conversations(session_file)
                
                if convs:
                    # 更新同步进度
                    max_line = max(c['line_index'] for c in convs)
                    self.update_sync_line(str(session_file), max_line)
                    total_convs.extend(convs)
            
            if total_convs:
                self.append_to_memory(cn_name, total_convs)
                results[cn_name] = len(total_convs)
        
        return results
    
    def sync_single_session(self, session_file: Path) -> int:
        """
        同步单个 session 文件
        
        Args:
            session_file: session 文件路径
        
        Returns:
            新增对话数
        """
        convs = self.extract_conversations(session_file)
        
        if convs:
            # 更新同步进度
            max_line = max(c['line_index'] for c in convs)
            self.update_sync_line(str(session_file), max_line)
            
            # 获取 Agent 名称
            agent_dir = session_file.parent.parent
            agent_name = agent_dir.name
            cn_name = self.base_scanner._resolve_agent_cn_name(
                agent_name,
                self.base_scanner.openclaw_base
            )
            
            self.append_to_memory(cn_name, convs)
        
        return len(convs)


class MemoryFlushCallback:
    """
    OpenClaw memoryFlush 回调
    
    当 OpenClaw 触发 compaction 前，会调用 memoryFlush。
    这时我们趁机同步一次 session 记忆。
    """
    
    def __init__(self):
        self.sync = SessionMemorySync()
    
    def on_memory_flush(self):
        """memoryFlush 触发时调用"""
        print("🔄 [MemoryFlush Callback] 开始同步 session 记忆...")
        results = self.sync.scan_and_sync_all()
        
        if results:
            print(f"✅ 同步完成：{results}")
        else:
            print("📭 没有新对话需要同步")


def main():
    """主函数 - 手动触发同步"""
    print("=" * 60)
    print("  Anima v6.3.1 - Session Memory Sync")
    print("=" * 60)
    print()
    
    sync = SessionMemorySync()
    
    print("🔍 扫描所有 session 并同步到记忆...\n")
    results = sync.scan_and_sync_all()
    
    print()
    print("=" * 60)
    if results:
        print(f"  同步完成！共 {len(results)} 个 Agent")
        for agent, count in results.items():
            print(f"    {agent}: {count} 条新对话")
    else:
        print("  没有新对话需要同步")
    print("=" * 60)


if __name__ == '__main__':
    main()
