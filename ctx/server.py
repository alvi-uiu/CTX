from __future__ import annotations

import json
import os
import webbrowser
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from ctx.config import load_config
from ctx.injector import build_prompt
from ctx.retrieval import rank_skills
from ctx.store import (
    Skill,
    SkillExistsError,
    SkillNotFoundError,
    add_skill,
    delete_skill,
    get_skill,
    list_skills,
    update_skill,
)

app = FastAPI(title="ctx")


class SkillIn(BaseModel):
    id: str
    title: str
    content: str = ""
    tags: list[str] = []
    triggers: list[str] = []
    dependencies: list[str] = []


class SkillOut(BaseModel):
    id: str
    title: str
    content: str
    tags: list[str]
    triggers: list[str]
    dependencies: list[str]
    created: str
    updated: str


class InjectRequest(BaseModel):
    prompt: str


class InjectResult(BaseModel):
    enriched: str
    ranked: list[dict]


class StatsOut(BaseModel):
    total: int
    tags: dict[str, int]


def _to_out(skill: Skill) -> SkillOut:
    return SkillOut(
        id=skill.id,
        title=skill.title,
        content=skill.content,
        tags=skill.tags,
        triggers=skill.triggers,
        dependencies=skill.dependencies,
        created=str(skill.created),
        updated=str(skill.updated),
    )


@app.get("/api/skills", response_model=list[SkillOut])
def api_list_skills():
    return [_to_out(s) for s in list_skills()]


@app.get("/api/skills/{skill_id}", response_model=SkillOut)
def api_get_skill(skill_id: str):
    try:
        return _to_out(get_skill(skill_id))
    except SkillNotFoundError:
        raise HTTPException(404, f"Skill not found: {skill_id}")


@app.post("/api/skills", response_model=SkillOut, status_code=201)
def api_create_skill(skill_in: SkillIn):
    skill = Skill(
        id=skill_in.id,
        title=skill_in.title,
        content=skill_in.content,
        tags=skill_in.tags,
        triggers=skill_in.triggers,
        dependencies=skill_in.dependencies,
    )
    try:
        add_skill(skill)
        return _to_out(get_skill(skill.id))
    except SkillExistsError:
        raise HTTPException(409, f"Skill already exists: {skill.id}")


@app.put("/api/skills/{skill_id}", response_model=SkillOut)
def api_update_skill(skill_id: str, skill_in: SkillIn):
    try:
        get_skill(skill_id)
    except SkillNotFoundError:
        raise HTTPException(404, f"Skill not found: {skill_id}")
    update_skill(skill_id, skill_in.model_dump(exclude_unset=True))
    return _to_out(get_skill(skill_id))


@app.delete("/api/skills/{skill_id}")
def api_delete_skill(skill_id: str):
    try:
        delete_skill(skill_id)
        return {"ok": True}
    except SkillNotFoundError:
        raise HTTPException(404, f"Skill not found: {skill_id}")


@app.post("/api/inject", response_model=InjectResult)
def api_inject(req: InjectRequest):
    config = load_config()
    ranked = rank_skills(req.prompt, config)
    enriched = build_prompt(req.prompt, ranked, config)
    return InjectResult(
        enriched=enriched,
        ranked=[
            {"id": rs.skill.id, "title": rs.skill.title, "score": round(rs.score, 3), "via_dependency": rs.via_dependency}
            for rs in ranked
        ],
    )


@app.get("/api/stats", response_model=StatsOut)
def api_stats():
    skills = list_skills()
    tags: dict[str, int] = {}
    for s in skills:
        for t in s.tags:
            tags[t.lower()] = tags.get(t.lower(), 0) + 1
    return StatsOut(total=len(skills), tags=tags)


STATIC_DIR = Path(__file__).parent / "static"
INDEX_HTML = STATIC_DIR / "index.html"


@app.get("/", response_class=HTMLResponse)
def index():
    if INDEX_HTML.exists():
        return INDEX_HTML.read_text()
    return "<html><body><h1>ctx UI</h1><p>index.html not found</p></body></html>"


def run_ui():
    port = int(os.environ.get("CTX_PORT", "7331"))
    webbrowser.open(f"http://localhost:{port}")
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="info")
