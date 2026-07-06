import os
from pathlib import Path

from ctx.config import Config, get_skills_dir, load_config, resolve_editor, save_config


def test_config_defaults():
    cfg = Config()
    assert cfg.max_inject == 3
    assert cfg.min_score == 0.1
    assert cfg.inject_format == "block"


def test_save_and_load(tmp_path):
    cfg = Config(
        skills_dir=str(tmp_path / "myskills"),
        max_inject=5,
        min_score=0.2,
        editor="vim",
        inject_format="inline",
    )
    save_config(cfg)
    loaded = load_config()
    assert loaded.max_inject == 5
    assert loaded.min_score == 0.2
    assert loaded.editor == "vim"
    assert loaded.inject_format == "inline"


def test_get_skills_dir_fallback(monkeypatch, tmp_path):
    cfg = Config(skills_dir=str(tmp_path / "skills"))
    save_config(cfg)
    result = get_skills_dir()
    assert result == tmp_path / "skills"
    assert result.is_dir()
