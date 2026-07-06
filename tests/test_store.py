import pytest

from ctx.store import (
    Skill,
    SkillExistsError,
    SkillNotFoundError,
    add_skill,
    delete_skill,
    get_skill,
    list_skills,
    resolve_dependencies,
    update_skill,
)
from ctx.config import get_skills_dir, save_config, Config


def test_add_and_get(monkeypatch, tmp_path, sample_skill):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"))
    save_config(cfg)
    add_skill(sample_skill)
    retrieved = get_skill("python-errors")
    assert retrieved.id == sample_skill.id
    assert retrieved.title == sample_skill.title
    assert retrieved.content == sample_skill.content
    assert retrieved.tags == sample_skill.tags
    assert retrieved.triggers == sample_skill.triggers
    assert retrieved.created != ""
    assert retrieved.updated != ""


def test_add_duplicate(monkeypatch, tmp_path, sample_skill):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"))
    save_config(cfg)
    add_skill(sample_skill)
    with pytest.raises(SkillExistsError):
        add_skill(sample_skill)


def test_get_not_found(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"))
    save_config(cfg)
    with pytest.raises(SkillNotFoundError):
        get_skill("nonexistent")


def test_list_skills(monkeypatch, tmp_path, sample_skill):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"))
    save_config(cfg)
    skills = list_skills()
    assert skills == []
    add_skill(sample_skill)
    skills = list_skills()
    assert len(skills) == 1
    assert skills[0].id == "python-errors"


def test_list_filter_tags(monkeypatch, tmp_path, sample_skill):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"))
    save_config(cfg)
    add_skill(sample_skill)
    s2 = Skill(id="docker", title="Docker", content="content", tags=["devops"])
    add_skill(s2)
    filtered = list_skills(tags=["python"])
    assert len(filtered) == 1
    assert filtered[0].id == "python-errors"
    filtered2 = list_skills(tags=["python", "errors"])
    assert len(filtered2) == 1


def test_delete_skill(monkeypatch, tmp_path, sample_skill):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"))
    save_config(cfg)
    add_skill(sample_skill)
    delete_skill("python-errors")
    with pytest.raises(SkillNotFoundError):
        get_skill("python-errors")


def test_update_skill(monkeypatch, tmp_path, sample_skill):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"))
    save_config(cfg)
    add_skill(sample_skill)
    update_skill("python-errors", {"title": "Updated Title", "tags": ["new"]})
    updated = get_skill("python-errors")
    assert updated.title == "Updated Title"
    assert updated.tags == ["new"]
    assert updated.updated != ""


def test_resolve_dependencies_no_circular(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"))
    save_config(cfg)
    a = Skill(id="a", title="A", content="a", dependencies=["b"])
    b = Skill(id="b", title="B", content="b", dependencies=["c"])
    c = Skill(id="c", title="C", content="c", dependencies=[])
    add_skill(a)
    add_skill(b)
    add_skill(c)
    resolved = resolve_dependencies(["a"])
    assert resolved == ["a", "b", "c"]


def test_resolve_dependencies_circular(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"))
    save_config(cfg)
    a = Skill(id="a", title="A", content="a", dependencies=["b"])
    b = Skill(id="b", title="B", content="b", dependencies=["a"])
    add_skill(a)
    add_skill(b)
    resolved = resolve_dependencies(["a"])
    assert "a" in resolved
    assert "b" in resolved
