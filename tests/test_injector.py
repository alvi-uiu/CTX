from ctx.config import Config
from ctx.injector import build_prompt
from ctx.retrieval import RankedSkill
from ctx.store import Skill


def test_inject_empty():
    cfg = Config()
    result = build_prompt("hello world", [], cfg)
    assert result == "hello world"


def test_inject_block_format():
    cfg = Config(inject_format="block")
    skill = Skill(id="test", title="Test Skill", content="This is test content.")
    ranked = [RankedSkill(skill=skill, score=0.5)]
    result = build_prompt("my query", ranked, cfg)
    assert "=== PERSONAL CONTEXT ===" in result
    assert "[Test Skill]" in result
    assert "This is test content." in result
    assert "my query" in result


def test_inject_inline_format():
    cfg = Config(inject_format="inline")
    skill = Skill(id="test", title="Test Skill", content="This is test content.")
    ranked = [RankedSkill(skill=skill, score=0.5)]
    result = build_prompt("my query", ranked, cfg)
    assert "Context:" in result
    assert "[Test Skill]" in result
    assert "This is test content." in result
    assert "my query" in result


def test_inject_truncation():
    cfg = Config()
    content = "x" * 1200
    skill = Skill(id="long", title="Long Skill", content=content)
    ranked = [RankedSkill(skill=skill, score=0.5)]
    result = build_prompt("q", ranked, cfg)
    assert "[truncated]" in result
    assert len(result) < len(content) + 100
