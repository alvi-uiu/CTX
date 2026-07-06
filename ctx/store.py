from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path
from typing import Optional

import frontmatter

from ctx.config import get_skills_dir

SKILL_ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


class SkillNotFoundError(LookupError):
    def __init__(self, skill_id: str):
        self.skill_id = skill_id
        super().__init__(f"Skill not found: {skill_id}")


class SkillExistsError(ValueError):
    def __init__(self, skill_id: str):
        self.skill_id = skill_id
        super().__init__(f"Skill already exists: {skill_id}")


class InvalidSkillIdError(ValueError):
    def __init__(self, skill_id: str):
        self.skill_id = skill_id
        super().__init__(
            f"Invalid skill id: '{skill_id}'. Must be kebab-case: lowercase letters, numbers, hyphens."
        )


@dataclass
class Skill:
    id: str
    title: str
    content: str
    tags: list[str] = field(default_factory=list)
    triggers: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    created: str = ""
    updated: str = ""


def validate_id(skill_id: str) -> None:
    if not SKILL_ID_RE.match(skill_id):
        raise InvalidSkillIdError(skill_id)


def _path_for(skill_id: str) -> Path:
    return get_skills_dir() / f"{skill_id}.md"


def add_skill(skill: Skill) -> None:
    validate_id(skill.id)
    path = _path_for(skill.id)
    if path.exists():
        raise SkillExistsError(skill.id)
    today = str(date.today())
    skill.created = today
    skill.updated = today
    _write_skill(path, skill)


def get_skill(skill_id: str) -> Skill:
    validate_id(skill_id)
    path = _path_for(skill_id)
    if not path.exists():
        raise SkillNotFoundError(skill_id)
    return _read_skill(path)


def list_skills(tags: Optional[list[str]] = None) -> list[Skill]:
    skills_dir = get_skills_dir()
    if not skills_dir.is_dir():
        return []
    all_skills = []
    for p in sorted(skills_dir.glob("*.md")):
        skill = _read_skill(p)
        if tags:
            skill_tags = set(t.lower() for t in skill.tags)
            if not all(t.lower() in skill_tags for t in tags):
                continue
        all_skills.append(skill)
    all_skills.sort(key=lambda s: s.updated, reverse=True)
    return all_skills


def delete_skill(skill_id: str) -> None:
    validate_id(skill_id)
    path = _path_for(skill_id)
    if not path.exists():
        raise SkillNotFoundError(skill_id)
    path.unlink()


def update_skill(skill_id: str, updates: dict) -> None:
    skill = get_skill(skill_id)
    for key, val in updates.items():
        if hasattr(skill, key) and val is not None:
            setattr(skill, key, val)
    skill.updated = date.today().isoformat()
    _write_skill(_path_for(skill_id), skill)


def resolve_dependencies(skill_ids: list[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    _resolve_deps(skill_ids, seen, result, path=[])
    return result


def _resolve_deps(ids: list[str], seen: set[str], result: list[str], path: list[str]) -> None:
    for sid in ids:
        if sid in path:
            from rich import print as rprint
            rprint(f"[yellow]Warning: circular dependency detected for '{sid}', skipping cycle[/yellow]")
            continue
        if sid in seen:
            continue
        seen.add(sid)
        result.append(sid)
        try:
            skill = get_skill(sid)
            if skill.dependencies:
                _resolve_deps(skill.dependencies, seen, result, path + [sid])
        except (SkillNotFoundError, InvalidSkillIdError):
            pass


def _read_skill(path: Path) -> Skill:
    raw = frontmatter.loads(path.read_text())
    meta = raw.metadata
    created = meta.get("created", "")
    updated = meta.get("updated", "")
    if not isinstance(created, str):
        created = str(created)
    if not isinstance(updated, str):
        updated = str(updated)
    return Skill(
        id=meta.get("id", path.stem),
        title=meta.get("title", path.stem),
        content=raw.content.strip(),
        tags=meta.get("tags", []),
        triggers=meta.get("triggers", []),
        dependencies=meta.get("dependencies", []),
        created=created,
        updated=updated,
    )


def _write_skill(path: Path, skill: Skill) -> None:
    meta = {
        "id": skill.id,
        "title": skill.title,
        "tags": skill.tags,
        "triggers": skill.triggers,
        "dependencies": skill.dependencies,
        "created": skill.created,
        "updated": skill.updated,
    }
    content = frontmatter.dumps(frontmatter.Post(skill.content, **meta))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
