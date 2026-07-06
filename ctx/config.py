from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import Optional

import platformdirs

try:
    import tomllib as tomli
except ModuleNotFoundError:
    import tomli

import tomli_w

CONFIG_DIR = Path(platformdirs.user_config_dir("ctx", ensure_exists=True))
CONFIG_PATH = CONFIG_DIR / "config.toml"
SKILLS_DIR = CONFIG_DIR / "skills"
LOCAL_OVERRIDE = Path(".ctx")


class Config:
    def __init__(
        self,
        skills_dir: str = "",
        max_inject: int = 3,
        min_score: float = 0.1,
        editor: str = "",
        inject_format: str = "block",
    ):
        self.skills_dir = skills_dir or str(SKILLS_DIR)
        self.max_inject = max_inject
        self.min_score = min_score
        self.editor = editor
        self.inject_format = inject_format

    def to_dict(self) -> dict:
        return {
            "skills_dir": self.skills_dir,
            "max_inject": self.max_inject,
            "min_score": self.min_score,
            "editor": self.editor,
            "inject_format": self.inject_format,
        }

    @classmethod
    def from_dict(cls, d: dict) -> Config:
        return cls(
            skills_dir=d.get("skills_dir", ""),
            max_inject=d.get("max_inject", 3),
            min_score=d.get("min_score", 0.1),
            editor=d.get("editor", ""),
            inject_format=d.get("inject_format", "block"),
        )


def load_config() -> Config:
    if not CONFIG_PATH.exists():
        return Config()
    with open(CONFIG_PATH, "rb") as f:
        data = tomli.load(f)
    return Config.from_dict(data)


def save_config(config: Config) -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_PATH, "wb") as f:
        tomli_w.dump(config.to_dict(), f)


def get_skills_dir() -> Path:
    local = Path.cwd() / LOCAL_OVERRIDE / "skills"
    if local.is_dir():
        return local
    path = Path(load_config().skills_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def resolve_editor() -> str:
    cfg = load_config()
    if cfg.editor:
        return cfg.editor
    env = os.environ.get("EDITOR", "")
    if env:
        return env
    for name in ["nano", "vi"]:
        if shutil.which(name):
            return name
    return ""


def init_defaults() -> None:
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    skills = get_skills_dir()
    skills.mkdir(parents=True, exist_ok=True)
    example = skills / "example-skill.md"
    if not example.exists():
        example.write_text(
            """\
---
id: python-error-handling
title: Python error handling conventions
tags: [python, errors, exceptions]
triggers: [exception, try, catch, error handling, raise]
created: 2025-01-10
updated: 2025-01-10
dependencies: []
---

When writing Python, always use specific exception types, never bare `except:`.
Log errors with context using `logging.exception()`, not `print()`.
Custom exceptions should inherit from a project-level `AppError` base class.
Re-raise with `raise ... from err` to preserve traceback chain.
"""
        )
    config = load_config()
    save_config(config)
