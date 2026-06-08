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