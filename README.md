# LangChain 数据分析 Agent 项目

通过三个阶段渐进式学习 LangChain 核心特性：Chain → Memory → Agent

---

## 项目结构

```
domysel/
├── phase1/analyze_chain.py    # LCEL Chain 基础
├── phase2/chat_chain.py       # + Memory 多轮对话
├── phase3/
│   ├── data_agent.py          # Agent 主入口
│   ├── tools/
│   │   ├── csv_tool.py # CSV 读取工具
│   │   ├── json_tool.py       # JSON 读取工具
│   │   └── sql_tool.py        # SQL 查询工具
│   └── memory/
│       └── conversation_buffer.py # 记忆模块
├── data/
│   ├── sales.csv             # 销售数据样本
│   ├── logs.json             # 日志数据样本
│   └── sales.db             # SQLite 数据库
└── tests/                   # 单元测试
```

---

## 快速开始

```bash
# 设置 API Key
export MINIMAX_API_KEY=your_api_key_here

# 安装依赖
pip install -r requirements.txt

# Phase 1: LCEL Chain
python phase1/analyze_chain.py "哪个城市销售额最高"

# Phase 2: 多轮对话
python phase2/chat_chain.py

# Phase 3: Agent
python phase3/data_agent.py "用 SQL 查询 data/sales.db 哪个城市销售额最高"
```

---

## 代码解析

### Phase 1: LCEL Chain

**文件**: `phase1/analyze_chain.py`

```python
class AnalyzeChain:
    def __init__(self, model_name: str = "MiniMax-M2.7", ...):
        self.llm = ChatOpenAI(...) # ① LLM 实例
        self.prompt = PromptTemplate.from_template(...) # ② Prompt 模板
        self.chain = self.prompt | self.llm | StrOutputParser()  # ③ LCEL 管道

    def run(self, question: str) -> str:
        return self.chain.invoke({"question": question})  # ④ 调用链
```

**核心知识点**:

| 概念 | 说明 |
|------|------|
| `ChatOpenAI` | LangChain 的 LLM 接口，支持 OpenAI 兼容 API（base_url） |
| `PromptTemplate` | 可复用 prompt 模板，`{variable}` 占位符动态填充 |
| `StrOutputParser` | 将 LLM 输出解析为字符串 |
| `\|` (pipe) | LCEL 核心语法，将组件串联成处理管道 |
| `chain.invoke()` | 同步调用链式处理流 |

**LCEL 管道工作原理**:

```
User Input → {"question": "哪个城市销售额最高"}
    ↓
PromptTemplate.format(question="...")
    ↓
ChatOpenAI.invoke(prompt)
    ↓
StrOutputParser.invoke(output)
    ↓
Result: "深圳，销售额 1050"
```

---

### Phase 2: Memory 多轮对话

**文件**: `phase2/chat_chain.py`

```python
class ChatChain:
    def __init__(self, ...):
        self.chat_history = InMemoryChatMessageHistory()  # ① 内存消息历史
        self.prompt = PromptTemplate.from_template(
            "...历史对话: {history}..."              # ② 历史注入位置
        )
        self.chain = self.prompt | self.llm | StrOutputParser()

    def run(self, question: str) -> str:
        history = get_buffer_string(self.chat_history.messages)  # ③ 读取历史
        response = self.chain.invoke({"question": question, "history": history})
        self.chat_history.add_user_message(question)           # ④ 保存用户消息
        self.chat_history.add_ai_message(response)             # ⑤ 保存 AI 响应
        return response
```

**核心知识点**:

| 概念 | 说明 |
|------|------|
| `InMemoryChatMessageHistory` | 内存存储的对话历史（适合 demo，生产环境用数据库） |
| `get_buffer_string()` | 将消息列表转为字符串格式注入 prompt |
| 对话循环 | 用户问 → 读历史 → 调用 LLM → 保存上下文 → 返回 |

**多轮对话流程**:

```
第1轮: user="你好" →  history="" →  AI="你好，有什么可以帮你"
第2轮: user="哪个城市最高" → history="用户:你好\nAI:你好，有什么可以帮你"
        →  AI:"深圳销售额最高" (AI 能感知完整上下文)
```

**API 变更注意**: LangChain 0.3+ 将 `ConversationBufferMemory` 移至 `langchain-community`，改用 `InMemoryChatMessageHistory` + `get_buffer_string` 组合实现相同功能。

---

### Phase 3: Agent 自主决策

**文件**: `phase3/data_agent.py`

```python
class DataAgent:
    def __init__(self, ...):
        self.tools = [read_csv, read_json, query_sql]  # ① 注册工具列表
        self.agent = create_react_agent(
            model=self.llm,
            tools=self.tools                            # ② 绑定工具
        )

    def run(self, question: str) -> str:
        result = self.agent.invoke({"messages": [("user", question)]})
        return result["messages"][-1].content
```

**工具定义示例** (`csv_tool.py`):

```python
@tool
def read_csv(path: str) -> str:
    """读取 CSV 文件并返回内容摘要"""
    df = pd.read_csv(path)
    return f"CSV文件 {path}，共 {len(df)} 行。\n列名: {list(df.columns)}..."
```

**核心知识点**:

| 概念 | 说明 |
|------|------|
| `@tool` 装饰器 | LangChain Tool 的标准装饰器，自动生成 schema |
| `create_react_agent` | LangGraph 预构建的 ReAct 推理 Agent |
| ReAct 模式 | Reasoning + Acting：思考问题 → 选择工具 → 执行 →观察结果 → 循环 |
| 工具调用 | Agent自主决定调用哪个工具，传入什么参数 |

**ReAct Agent 工作流程**:

```
用户问题: "分析 data/sales.csv，哪个城市销售额最高"
    ↓
LLM 思考: "用户想分析 CSV 文件，应该调用 read_csv 工具"
    ↓
调用 read_csv(path="data/sales.csv")
    ↓
Tool 返回: CSV 内容摘要
    ↓
LLM 思考: "现在需要分析哪个城市销售额最高，可以用 query_sql"
    ↓
调用 query_sql(db_path="data/sales.db", sql="SELECT city, SUM(sales)...")
    ↓
Tool 返回: 深圳1050
    ↓
最终回答: "销售额最高的城市是深圳，总销售额 1050"
```

**SQL Tool bug修复**: `cursor.description` 在执行不返回结果的 SQL（如 INSERT/CREATE）时为 `None`，需要先检查：

```python
columns = [description[0] for description in cursor.description] if cursor.description else []
```

---

## 知识图谱

```
LangChain 核心概念
├── Model I/O
│   ├── ChatOpenAI / OpenAI / Anthropic  ← LLM 接口
│   ├── PromptTemplate                    ← Prompt 模板
│   └── StrOutputParser / JSONParser ← 输出解析
├── Chains
│   └── LCEL (LangChain Expression Language) ← | 管道语法
├── Memory
│   ├── ConversationBufferMemory          ← 对话历史（已迁移）
│   └── InMemoryChatMessageHistory         ← 替代方案
├── Tools
│   ├── @tool 装饰器                      ← 工具定义
│   └── ToolKit ← 工具集合
└── Agents
    ├── create_react_agent                ← ReAct 推理 Agent
    └── LangGraph                         ← Agent 状态机框架
```

---

## API 兼容模型配置

项目使用 OpenAI 兼容接口，可接入任何提供 OpenAI-compatible API 的模型：

```python
ChatOpenAI(
    model="MiniMax-M2.7",                          # 模型名
    base_url="https://api.minimax.chat/v1",         # API 端点
    api_key=os.environ.get("MINIMAX_API_KEY"),      # API Key
    temperature=0, # 温度参数
)
```

**支持的模型类型**:
- OpenAI GPT-4 / GPT-3.5
- MiniMax M2.7 / abab 系列
- 任何提供 `/v1/chat/completions` 兼容接口的模型

---

## 测试结果

| 阶段 | 测试项 | 状态 |
|------|--------|------|
| Phase 1 | LCEL Chain 调用 | ✅ 通过 |
| Phase 2 | Memory 多轮对话 | ✅ 通过 |
| Phase 3 | CSV/JSON/SQL Tool 直接调用 | ✅ 通过 |
| Phase 3 | Agent ReAct 自主调用 | ✅ 通过（需明确指定工具） |

**已知限制**: MiniMax M2.7 在模糊请求（如"分析 data/sales.csv"）时工具选择可能不稳定，建议明确指定工具类型。

---

## 扩展方向

1. **持久化 Memory** — 替换 InMemory 为 Redis/数据库存储
2. **更多数据源 Tool** — 添加 Excel、API、爬虫等工具
3. **Streaming 输出** — 支持流式响应
4. **Function Calling Agent** — 使用 `create_function_call_agent` 替代 ReAct
5. **Human-in-the-loop** — Agent 执行前需人类确认