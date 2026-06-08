import sqlite3
from langchain_core.tools import tool

@tool
def query_sql(db_path: str, sql: str) -> str:
    """执行 SQL 查询并返回结果"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute(sql)
    results = cursor.fetchall()
    columns = [description[0] for description in cursor.description] if cursor.description else []
    conn.close()
    if not results:
        return "查询结果为空"
    return f"查询结果 ({len(results)} 行):\n列名: {columns}\n{results[:10]}"