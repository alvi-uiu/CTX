from ctx.config import Config
from ctx.retrieval import rank_skills
from ctx.store import Skill, add_skill
from ctx.config import save_config


def test_rank_skills_empty(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"))
    save_config(cfg)
    result = rank_skills("anything", cfg)
    assert result == []


def test_rank_skills_ranks_correctly(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"), min_score=0.0)
    save_config(cfg)
    s1 = Skill(
        id="python-errors",
        title="Python error handling",
        content="Use specific exception types.",
        tags=["python", "errors"],
        triggers=["exception", "raise", "try"],
    )
    s2 = Skill(
        id="docker",
        title="Docker basics",
        content="Build and run containers.",
        tags=["devops"],
        triggers=["container", "docker"],
    )
    add_skill(s1)
    add_skill(s2)
    ranked = rank_skills("how to handle exceptions in python", cfg)
    assert len(ranked) > 0
    assert ranked[0].skill.id == "python-errors"
    assert ranked[0].score >= ranked[1].score if len(ranked) > 1 else True


def test_rank_skills_respects_max_inject(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"), min_score=0.0, max_inject=1)
    save_config(cfg)
    s1 = Skill(id="a", title="Alpha", content="x", triggers=["x"])
    s2 = Skill(id="b", title="Beta", content="x", triggers=["x"])
    add_skill(s1)
    add_skill(s2)
    ranked = rank_skills("x", cfg)
    assert len(ranked) <= 1
