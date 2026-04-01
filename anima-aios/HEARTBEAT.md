# Anima AIOS v6.3.1 - Memory Sync Heartbeat

## v6.3.1 Session Memory Sync

### 功能
定时扫描 session JSONL，提取对话追加到记忆文件。
- **触发方式**：定时扫描（1小时）+ OpenClaw memoryFlush
- **去重机制**：MD5(content[:50]) hash

### 启动方式

#### 方式1：后台定时调度器
```bash
cd ~/.openclaw/workspace-qinghe/anima-repo-new
python3 -m anima_aios.core.memory_cron_scheduler --daemon
```

#### 方式2：单次同步
```bash
cd ~/.openclaw/workspace-qinghe/anima-repo-new
python3 -m anima_aios.core.memory_cron_scheduler --once
```

### OpenClaw memoryFlush 集成

当 OpenClaw 触发 memoryFlush（compaction 前），模型会自动收到提醒写入记忆。
可以在 HEARTBEAT.md 中配置提醒：

```
## Session Memory Sync

当 session 积累较多对话时，可以触发一次同步：
bash cd ~/.openclaw/workspace-qinghe/anima-repo-new && python3 -m anima_aios.core.memory_cron_scheduler --once
```

### 调度器管理

```bash
# 查看进程
ps aux | grep memory_cron_scheduler

# 停止
pkill -f memory_cron_scheduler

# 重启
python3 -m anima_aios.core.memory_cron_scheduler --daemon
```

---

_Anima v6.3.1_
