from __future__ import annotations

from ctx.config import Config
from ctx.retrieval import RankedSkill

TRUNCATE_AT = 1000


def build_prompt(query: str, ranked_skills: list[RankedSkill], config: Config) -> str:
    if not ranked_skills:
        return query

    blocks: list[str] = []
    for rs in ranked_skills:
        content = rs.skill.content
        suffix = ""
        if len(content) > TRUNCATE_AT:
            content = content[:TRUNCATE_AT]
            suffix = "[truncated]"
        heading = rs.skill.title
        if config.inject_format == "inline":
            blocks.append(f"[{heading}] {content}{suffix}")
        else:
            blocks.append(f"[{heading}]\n{content}{suffix}")

    if config.inject_format == "inline":
        header = "Context: "
        separator = "\n---\n"
    else:
        header = "=== PERSONAL CONTEXT ===\n"
        separator = "\n" + "=" * 24 + "\n"
        header += "\n".join(blocks)
        header += "\n" + separator
        return header + query

    return header + ("\n".join(blocks)) + separator + query
