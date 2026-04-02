#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Anima AIOS v6.3.1 - Memory Cron Scheduler

定时调度器，定期触发 session 记忆同步。

支持：
- 定时同步（默认 60 分钟）
- 独立进程运行
- 与 OpenClaw cron 集成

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

import time
import signal
import sys as _sys
import argparse
import threading
from datetime import datetime
from pathlib import Path
from typing import Optional


class MemoryCronScheduler:
    """
    记忆同步定时调度器
    
    在独立进程中运行，定期触发 session 记忆同步。
    """
    
    def __init__(self, interval_minutes: int = 60):
        """
        初始化调度器
        
        Args:
            interval_minutes: 同步间隔（分钟）
        """
        self.interval_seconds = interval_minutes * 60
        self.running = False
        self._thread: Optional[threading.Thread] = None
        
        # 信号处理
        signal.signal(signal.SIGINT, self._handle_signal)
        signal.signal(signal.SIGTERM, self._handle_signal)
    
    def _handle_signal(self, signum, frame):
        """处理退出信号"""
        print("\n📤 收到退出信号，正在停止调度器...")
        self.stop()
        sys.exit(0)
    
    def _sync_loop(self):
        """同步循环"""
        try:
            from session_memory_sync import SessionMemorySync
        except ImportError:
            from anima_aios.core.session_memory_sync import SessionMemorySync
        
        sync = SessionMemorySync()
        
        while self.running:
            try:
                now = datetime.now()
                print(f"\n⏰ [{now.strftime('%H:%M:%S')}] 开始同步 session 记忆...")
                
                results = sync.scan_and_sync_all()
                
                if results:
                    for agent, count in results.items():
                        print(f"  ✅ {agent}: +{count} 条")
                else:
                    print(f"  📭 没有新对话")
                
            except Exception as e:
                print(f"  ❌ 同步出错：{e}")
            
            # 等待下一次触发
            elapsed = 0
            while self.running and elapsed < self.interval_seconds:
                time.sleep(1)
                elapsed += 1
    
    def start(self, daemon: bool = False):
        """
        启动调度器
        
        Args:
            daemon: 是否以守护进程模式运行
        """
        if self.running:
            print("⚠️ 调度器已在运行")
            return
        
        self.running = True
        
        print(f"🚀 启动记忆同步调度器（间隔 {self.interval_seconds // 60} 分钟）")
        
        if daemon:
            # 守护进程模式：在后台运行
            self._thread = threading.Thread(target=self._sync_loop, daemon=True)
            self._thread.start()
        else:
            # 前台模式
            self._sync_loop()
    
    def stop(self):
        """停止调度器"""
        if not self.running:
            return
        
        self.running = False
        print("🛑 调度器已停止")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='Anima 记忆同步调度器')
    parser.add_argument(
        '--interval', '-i',
        type=int,
        default=60,
        help='同步间隔（分钟），默认 60（1小时）'
    )
    parser.add_argument(
        '--daemon', '-d',
        action='store_true',
        help='以守护进程模式运行'
    )
    parser.add_argument(
        '--once', '-1',
        action='store_true',
        help='只运行一次，不循环'
    )
    
    args = parser.parse_args()
    
    if args.once:
        # 单次运行
        print("=" * 60)
        print("  Anima v6.3.1 - Session Memory Sync (单次)")
        print("=" * 60)
        
        try:
            from session_memory_sync import SessionMemorySync
        except ImportError:
            from anima_aios.core.session_memory_sync import SessionMemorySync
        sync = SessionMemorySync()
        results = sync.scan_and_sync_all()
        
        print()
        if results:
            for agent, count in results.items():
                print(f"  ✅ {agent}: +{count} 条")
        else:
            print("  📭 没有新对话")
    else:
        # 循环运行
        scheduler = MemoryCronScheduler(interval_minutes=args.interval)
        scheduler.start(daemon=args.daemon)


if __name__ == '__main__':
    main()
