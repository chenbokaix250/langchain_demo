import os
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent
from phase3.tools.csv_tool import read_csv
from phase3.tools.json_tool import read_json
from phase3.tools.sql_tool import query_sql
from phase3.memory.conversation_buffer import DataAgentMemory

class DataAgent:
    def __init__(
        self,
        model_name: str = "MiniMax-M2.7",
        base_url: str = "https://api.minimax.chat/v1",
        api_key: str = None,
    ):
        self.llm = ChatOpenAI(
            model=model_name,
            temperature=0,
            api_key=api_key or os.environ.get("MINIMAX_API_KEY"),
            base_url=base_url,
        )
        self.tools = [read_csv, read_json, query_sql]
        self.memory = DataAgentMemory()
        self.agent = create_react_agent(
            model=self.llm,
            tools=self.tools
        )

    def run(self, question: str) -> str:
        result = self.agent.invoke(
            {"messages": [("user", question)]}
        )
        return result["messages"][-1].content

    def chat(self, question: str) -> str:
        return self.run(question)