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