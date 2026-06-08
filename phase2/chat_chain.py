import os
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.chat_history import InMemoryChatMessageHistory, get_buffer_string


class ChatChain:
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
        self.chat_history = InMemoryChatMessageHistory()
        self.prompt = PromptTemplate.from_template(
            "你是一个数据分析助手，支持多轮对话。\n"
            "数据目录: data/\n"
            "历史对话: {history}\n"
            "用户问题: {question}\n"
            "回答:"
        )
        self.chain = self.prompt | self.llm | StrOutputParser()

    def run(self, question: str) -> str:
        history = get_buffer_string(self.chat_history.messages)
        response = self.chain.invoke({"question": question, "history": history})
        self.chat_history.add_user_message(question)
        self.chat_history.add_ai_message(response)
        return response

    def get_history(self):
        return list(self.chat_history.messages)