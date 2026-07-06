from __future__ import annotations

from dataclasses import dataclass, field

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from ctx.config import Config
from ctx.store import Skill, list_skills, resolve_dependencies


@dataclass
class RankedSkill:
    skill: Skill
    score: float
    via_dependency: bool = False


def rank_skills(query: str, config: Config) -> list[RankedSkill]:
    skills = list_skills()
    if not skills:
        return []

    docs = []
    for s in skills:
        parts = [s.title, *s.triggers, *s.tags, s.content]
        docs.append(" ".join(parts))

    vectorizer = TfidfVectorizer(stop_words="english")
    tfidf_matrix = vectorizer.fit_transform(docs)
    query_vec = vectorizer.transform([query])
    scores = cosine_similarity(query_vec, tfidf_matrix).flatten()

    ranked: list[RankedSkill] = []
    for i, s in enumerate(skills):
        if scores[i] >= config.min_score:
            ranked.append(RankedSkill(skill=s, score=float(scores[i]), via_dependency=False))

    ranked.sort(key=lambda r: r.score, reverse=True)
    ranked = ranked[: config.max_inject]

    dep_ids = resolve_dependencies([r.skill.id for r in ranked])
    existing_ids = {r.skill.id for r in ranked}
    for dep_id in dep_ids:
        if dep_id not in existing_ids:
            try:
                from ctx.store import get_skill
                dep_skill = get_skill(dep_id)
                ranked.append(RankedSkill(skill=dep_skill, score=0.0, via_dependency=True))
                existing_ids.add(dep_id)
            except Exception:
                pass

    return ranked
