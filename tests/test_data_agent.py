import pytest
from phase3.data_agent import DataAgent

def test_agent_csv_query():
    agent = DataAgent()
    result = agent.run("分析 data/sales.csv，哪个城市销售额最高")
    assert len(result) > 0

def test_agent_json_query():
    agent = DataAgent()
    result = agent.run("查看 data/logs.json，有多少条错误日志")
    assert len(result) > 0

def test_agent_sql_query():
    agent = DataAgent()
    result = agent.run("用 SQL 查询 data/sales.db，找出销售额超过 400 的记录")
    assert len(result) > 0