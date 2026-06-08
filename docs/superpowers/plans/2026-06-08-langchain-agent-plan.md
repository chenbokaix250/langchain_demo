# LangChain Agent 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个数据分析 Agent，分三阶段学习 LangChain 的 Chain、Memory、Agent 特性

**Architecture:** 从简单 LCEL chain 开始，逐步加入 Memory 支持多轮对话，最终升级为自主决策调用工具的 Agent

**Tech Stack:** Python 3.10+, LangChain 0.3.x, LangGraph, Pandas, SQLite

---

## 文件结构

```
domysel/
├── requirements.txt              # 依赖声明
├── data/
│   ├── sales.csv                 # 销售数据样本
│   ├── logs.json                 # 日志数据样本
│   └── schema.sql                # 数据库 schema
├── phase1/
│   └── analyze_chain.py # LCEL chain 实现
├── phase2/
│   └── chat_chain.py             # + Memory 的对话 chain
├── phase3/
│   ├── data_agent.py             # Agent 主入口
│   ├── tools/
│   │   ├── __init__.py
│   │   ├── csv_tool.py           # CSV 读取工具
│   │   ├── json_tool.py          # JSON 读取工具
│   │   └── sql_tool.py           # SQL 查询工具
│   └── memory/
│       └── conversation_buffer.py  # 记忆模块
├── tests/
│   ├── test_analyze_chain.py
│   ├── test_chat_chain.py
│   └── test_data_agent.py
└── docs/
    └── specs/
```

---

## Task 1: 项目初始化

**Files:**
- Create: `requirements.txt`
- Create: `data/sales.csv`
- Create: `data/logs.json`
- Create: `data/schema.sql`

- [ ] **Step 1: 创建 requirements.txt**

```txt
langchain>=0.3.0
langchain-core>=0.3.0
langchain-openai>=0.3.0
langgraph>=0.3.0
pandas>=2.0.0
sqlite3 (stdlib)
```

- [ ] **Step 2: 创建 sales.csv**

```csv
city,product,sales,date
北京,产品A,500,2024-01
北京,产品B,300,2024-01
上海,产品A,400,2024-01
上海,产品B,350,2024-01
广州,产品A,200,2024-01
广州,产品B,150,2024-01
深圳,产品A,600,2024-01
深圳,产品B,450,2024-01
```

- [ ] **Step 3: 创建 logs.json**

```json
[
  {"level": "ERROR", "msg": "连接失败", "timestamp": "2024-01-01T10:00:00"},
  {"level": "INFO", "msg": "请求成功", "timestamp": "2024-01-01T10:01:00"},
  {"level": "WARNING", "msg": "响应超时", "timestamp": "2024-01-01T10:02:00"},
  {"level": "ERROR", "msg": "认证失败", "timestamp": "2024-01-01T10:03:00"},
  {"level": "INFO", "msg": "重试成功", "timestamp": "2024-01-01T10:04:00"}
]
```

- [ ] **Step 4: 创建 schema.sql**

```sql
CREATE TABLE IF NOT EXISTS sales (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    city TEXT NOT NULL,
    product TEXT NOT NULL,
    sales INTEGER NOT NULL,
    date TEXT NOT NULL
);

INSERT INTO sales (city, product, sales, date) VALUES
('北京', '产品A', 500, '2024-01'),
('北京', '产品B', 300, '2024-01'),
('上海', '产品A', 400, '2024-01'),
('上海', '产品B', 350, '2024-01'),
('广州', '产品A', 200, '2024-01'),
('广州', '产品B', 150, '2024-01'),
('深圳', '产品A', 600, '2024-01'),
('深圳', '产品B', 450, '2024-01');
```

- [ ] **Step 5: 初始化数据库**

Run: `sqlite3 data/sales.db< data/schema.sql`

---

## Task 2: Phase 1 — LCEL Analyze Chain

**Files:**
- Create: `phase1/analyze_chain.py`
- Create: `tests/test_analyze_chain.py`

- [ ] **Step 1: 编写测试**

```python
# tests/test_analyze_chain.py
import pytest
from phase1.analyze_chain import AnalyzeChain

def test_chain_basic_invocation():
    chain = AnalyzeChain()
    result = chain.run("哪个城市的销售额最高")
    assert "深圳" in result or "city" in result.lower()

def test_chain_top_products():
    chain = AnalyzeChain()
    result = chain.run("找出销售额最高的三款产品")
    assert "产品A" in result or "product" in result.lower()
```

- [ ] **Step 2: 运行测试验证失败**

Run: `pytest tests/test_analyze_chain.py -v`
Expected: FAIL — module not found

- [ ] **Step 3: 实现 AnalyzeChain**

```python
# phase1/analyze_chain.py
import os
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain.schema import StrOutputParser

class AnalyzeChain:
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0)
        self.prompt = PromptTemplate.from_template(
            "你是一个数据分析助手。根据用户的问题，回答问题。\n"
            "数据目录: data/\n"
            "- CSV文件: data/sales.csv\n"
            "- JSON文件: data/logs.json\n"
            "- SQLite: data/sales.db\n"
            "用户问题: {question}\n"
            "回答:"
        )
        self.chain = self.prompt | self.llm | StrOutputParser()

    def run(self, question: str) -> str:
        return self.chain.invoke({"question": question})
```

- [ ] **Step 4: 运行测试验证通过**

Run: `pytest tests/test_analyze_chain.py -v`
Expected: PASS

- [ ] **Step 5: 手动验证**

Run: `python phase1/analyze_chain.py "哪个城市的销售额最高"`
Expected: 输出包含分析结果

---

## Task 3: Phase 2 — Chat Chain with Memory

**Files:**
- Create: `phase2/chat_chain.py`
- Create: `tests/test_chat_chain.py`

- [ ] **Step 1: 编写测试**

```python
# tests/test_chat_chain.py
import pytest
from phase2.chat_chain import ChatChain

def test_chat_chain_context():
    chain = ChatChain()
    chain.run("你好，我想分析销售数据")
    response = chain.run("哪个城市的销售额最高")
    assert len(response) > 0

def test_chat_chain_memory_persistence():
    chain = ChatChain()
    chain.run("你好")
    history = chain.get_history()
    assert len(history) > 0
```

- [ ] **Step 2: 运行测试验证失败**

Run: `pytest tests/test_chat_chain.py -v`
Expected: FAIL — module not found

- [ ] **Step 3: 实现 ChatChain**

```python
# phase2/chat_chain.py
import os
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate, MessagesPlaceholder
from langchain.schema import StrOutputParser
from langchain.memory import ConversationBufferMemory
from langchain.callbacks.tracer import ChainTracerError

class ChatChain:
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0)
        self.memory = ConversationBufferMemory(
            memory_key="history",
            return_messages=True
        )
        self.prompt = PromptTemplate.from_template(
            "你是一个数据分析助手，支持多轮对话。\n"
            "数据目录: data/\n"
            "历史对话: {history}\n"
            "用户问题: {question}\n"
            "回答:"
        )
        self.chain = self.prompt | self.llm | StrOutputParser()

    def run(self, question: str) -> str:
        history = self.memory.load_memory_variables({}).get("history", [])
        response = self.chain.invoke({"question": question, "history": history})
        self.memory.save_context(
            {"question": question},
            {"response": response}
        )
        return response

    def get_history(self):
        return self.memory.load_memory_variables({}).get("history", [])
```

- [ ] **Step 4: 运行测试验证通过**

Run: `pytest tests/test_chat_chain.py -v`
Expected: PASS

- [ ] **Step 5: 手动验证**

Run: `python phase2/chat_chain.py`
交互测试多轮对话

---

## Task 4: Phase 3 — Data Agent with Tools

**Files:**
- Create: `phase3/tools/__init__.py`
- Create: `phase3/tools/csv_tool.py`
- Create: `phase3/tools/json_tool.py`
- Create: `phase3/tools/sql_tool.py`
- Create: `phase3/memory/conversation_buffer.py`
- Create: `phase3/data_agent.py`
- Create: `tests/test_data_agent.py`

- [ ] **Step 1: 编写 CSV Tool**

```python
# phase3/tools/csv_tool.py
import pandas as pd
from langchain.tools import tool

@tool
def read_csv(path: str) -> str:
    """读取 CSV 文件并返回内容摘要"""
    df = pd.read_csv(path)
    return f"CSV文件 {path}，共 {len(df)} 行。\n列名: {list(df.columns)}\n前5行:\n{df.head().to_string()}"
```

- [ ] **Step 2: 编写 JSON Tool**

```python
# phase3/tools/json_tool.py
import json
from langchain.tools import tool

@tool
def read_json(path: str) -> str:
    """读取 JSON 文件并返回内容摘要"""
    with open(path, 'r') as f:
        data = json.load(f)
    return f"JSON文件 {path}，共 {len(data)} 条记录。\n内容摘要:\n{json.dumps(data[:5], ensure_ascii=False, indent=2)}"
```

- [ ] **Step 3: 编写 SQL Tool**

```python
# phase3/tools/sql_tool.py
import sqlite3
from langchain.tools import tool

@tool
def query_sql(db_path: str, sql: str) -> str:
    """执行 SQL 查询并返回结果"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(sql)
    results = cursor.fetchall()
    columns = [description[0] for description in cursor.description]
    conn.close()
    if not results:
        return "查询结果为空"
    return f"查询结果 ({len(results)} 行):\n列名: {columns}\n{results[:10]}"
```

- [ ] **Step 4: 编写 Memory 模块**

```python
# phase3/memory/conversation_buffer.py
from langchain.memory import ConversationBufferMemory

class DataAgentMemory:
    def __init__(self):
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )

    def save_context(self, inputs: dict, outputs: dict):
        self.memory.save_context(inputs, outputs)

    def load_variables(self):
        return self.memory.load_memory_variables({})

    def clear(self):
        self.memory.clear()
```

- [ ] **Step 5: 编写 Data Agent 主入口**

```python
# phase3/data_agent.py
import os
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from phase3.tools.csv_tool import read_csv
from phase3.tools.json_tool import read_json
from phase3.tools.sql_tool import query_sql
from phase3.memory.conversation_buffer import DataAgentMemory

class DataAgent:
    def __init__(self, model_name: str = "gpt-4"):
        self.llm = ChatOpenAI(model=model_name, temperature=0)
        self.tools = [read_csv, read_json, query_sql]
        self.memory = DataAgentMemory()
        self.agent = create_react_agent(
            model=self.llm,
            tools=self.tools,
            checkpointer=self.memory.memory
        )

    def run(self, question: str) -> str:
        result = self.agent.invoke(
            {"messages": [("user", question)]},
            config={"configurable": {"thread_id": "default"}}
        )
        return result["messages"][-1].content

    def chat(self, question: str) -> str:
        return self.run(question)
```

- [ ] **Step 6: 编写测试**

```python
# tests/test_data_agent.py
import pytest
from phase3.data_agent import DataAgent

def test_agent_csv_query(monkeypatch):
    agent = DataAgent()
    result = agent.run("分析 data/sales.csv，哪个城市销售额最高")
    assert len(result) > 0

def test_agent_json_query(monkeypatch):
    agent = DataAgent()
    result = agent.run("查看 data/logs.json，有多少条错误日志")
    assert len(result) > 0

def test_agent_sql_query(monkeypatch):
    agent = DataAgent()
    result = agent.run("用 SQL 查询 data/sales.db，找出销售额超过 400 的记录")
    assert len(result) > 0
```

- [ ] **Step 7: 运行测试验证通过**

Run: `pytest tests/test_data_agent.py -v`
Expected: PASS

- [ ] **Step 8: 手动验证**

Run: `python phase3/data_agent.py "分析 data/sales.csv，找出销售额最高的城市"`
Expected: 输出分析结果

---

## 验证步骤

1. **Phase 1**: `python phase1/analyze_chain.py "哪个城市的销售额最高"`
2. **Phase 2**: `python phase2/chat_chain.py` — 多轮对话测试
3. **Phase 3**: `python phase3/data_agent.py "分析 data/sales.csv"` — Agent 自主调用 tool

---

## 成功标准

- [ ] Phase 1 — LCEL chain 正确输出分析结果
- [ ] Phase 2 — 多轮对话中 Memory 正确保存和回溯
- [ ] Phase 3 — Agent 自主选择正确 tool 并返回结果