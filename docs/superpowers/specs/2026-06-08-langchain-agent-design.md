# LangChain Agent 项目设计

## 项目目标

通过一个数据分析 Agent 项目，分阶段学习 LangChain 三大核心特性：

1. **Chain** — 工作流的串联
2. **Memory** — 对话上下文记忆
3. **Agent** — 自主决策与工具调用

## 阶段一：Chain 基础

### 目标
构建一个数据查询 chain，用户用自然语言提问，LLM 理解意图后返回分析结果。

### 架构
```
User Input → PromptTemplate → LLM → OutputParser → Result
```

### 组件
- `analyze_chain.py` — 使用 LangChain Expression Language (LCEL) 构建 chain
- 支持简单的数据分析意图识别（如：统计、排序、筛选）

### 验证
```bash
python analyze_chain.py "哪个城市的销售额最高"
```

---

## 阶段二：加入 Memory

### 目标
在 chain 基础上增加对话记忆，支持多轮追问。

### 架构
```
Session History → ConversationBufferMemory → chain.run()
```

### 组件
- `chat_chain.py` — 在 LCEL chain 中注入 Memory
- `BufferMemory` 保存对话历史
- 支持 conversation chain 模式

### 验证
```bash
python chat_chain.py
# > 你好，我想分析销售数据
# < 你好！请告诉我你想分析什么
# > 哪个城市的销售额最高
# < 北京，销售额500 万
# > 环比增长多少
# < 12%
```

---

## 阶段三：升级为 Agent

### 目标
Agent 能自主判断调用哪个 tool（CSV Reader / JSON Reader / SQL Query）。

### 架构
```
User Input → Agent（推理+决策）
    ├── CSVTool — 读 CSV 文件
    ├── JSONTool — 读 JSON 文件
    └── SQLTool — 查数据库
    ↓
LLM（ReAct 模式）→ 执行 Tool → 返回结果
    ↓
Memory — 保存对话历史
```

### 组件
- `data_agent.py` — 主入口
- `tools/` — 工具集
  - `csv_tool.py`
  - `json_tool.py`
  - `sql_tool.py`
- `memory/` — 记忆模块
- `agent/` — Agent 核心逻辑

### 验证
```bash
python data_agent.py "分析 data/sales.csv，找出 Top3 产品"
python data_agent.py "查询 JSON 文件，找出异常日志"
python data_agent.py "哪个城市的销售额最高" （跨数据源）
```

---

## 技术栈

- Python 3.10+
- LangChain 0.3.x
- LangGraph（Agent 状态机）
- Pandas（数据处理）
- 支持 LLM：OpenAI GPT-4 / Anthropic Claude

---

## 项目结构

```
domysel/
├── phase1/
│   └── analyze_chain.py
├── phase2/
│   └── chat_chain.py
├── phase3/
│   ├── data_agent.py
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── csv_tool.py
│   │   ├── json_tool.py
│   │   └── sql_tool.py
│   └── memory/
│       └── conversation_buffer.py
├── data/
│   ├── sales.csv
│   ├── logs.json
│   └── schema.sql
├── docs/
│   └── specs/
└── requirements.txt
```

---

## 数据格式

### CSV (sales.csv)
```csv
city,product,sales,date
北京,产品A,500万,2024-01
上海,产品B,300万,2024-01
```

### JSON (logs.json)
```json
[
  {"level": "ERROR", "msg": "连接失败", "timestamp": "2024-01-01T10:00:00"},
  {"level": "INFO", "msg": "请求成功", "timestamp": "2024-01-01T10:01:00"}
]
```

### SQL (SQLite)
- 表：`sales`
- 字段：`city, product, sales, date`

---

## 成功标准

1. **Phase 1** — LCEL chain 能正确识别分析意图并输出结构化结果
2. **Phase 2** — 多轮对话中，Memory 能正确保存和回溯上下文
3. **Phase 3** — Agent 能自主选择正确的数据源 tool 并返回准确结果

---

## 局限性（Scope）

- 仅支持本地数据文件（CSV/JSON/SQLite），不涉及远程 API
- 不涉及部署、认证、权限等生产环境话题
- LLM 使用成本由用户自行管理