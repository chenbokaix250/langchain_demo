import pandas as pd
from langchain_core.tools import tool

@tool
def read_csv(path: str) -> str:
    """读取 CSV 文件并返回内容摘要"""
    df = pd.read_csv(path)
    return f"CSV文件 {path}，共 {len(df)} 行。\n列名: {list(df.columns)}\n前5行:\n{df.head().to_string()}"