import json
from langchain_core.tools import tool

@tool
def read_json(path: str) -> str:
    """读取 JSON 文件并返回内容摘要"""
    with open(path, 'r') as f:
        data = json.load(f)
    return f"JSON文件 {path}，共 {len(data)} 条记录。\n内容摘要:\n{json.dumps(data[:5], ensure_ascii=False, indent=2)}"