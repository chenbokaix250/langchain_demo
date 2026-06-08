import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

class AnalyzeChain:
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