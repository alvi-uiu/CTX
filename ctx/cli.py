import os
import re
import shlex
import subprocess
import sys
from pathlib import Path
from typing import List, Optional

import typer
from rich import print as rprint
from rich.console import Console
from rich.table import Table

from ctx.config import Config, get_skills_dir, init_defaults, load_config, resolve_editor, save_config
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
from ctx.wrap import run_wrapped

app = typer.Typer(no_args_is_help=True)
console = Console()

_GENERATE_ID = re.compile(r"[^a-z0-9]+")


@app.callback()
def callback():
    pass


@app.command()
def init():
    """Initialize ctx: creates config and skills directory."""
    init_defaults()
    skills_dir = get_skills_dir()
    rprint(f"[green]ctx initialized.[/green] Skills directory: [bold]{skills_dir}[/bold]")


@app.command()
def new(
    title: Optional[str] = typer.Option(None, "--title", "-t", help="Skill title"),
    tags: Optional[str] = typer.Option(None, "--tags", help="Comma-separated tags"),
    triggers: Optional[str] = typer.Option(None, "--triggers", help="Comma-separated trigger words"),
):
    """Create a new skill interactively or via flags."""
    if title is None:
        title = typer.prompt("Title")
    if tags is None:
        tags_str = typer.prompt("Tags (comma-separated)")
    else:
        tags_str = tags
    if triggers is None:
        triggers_str = typer.prompt("Triggers (comma-separated, for retrieval)")
    else:
        triggers_str = triggers

    tags_list = [t.strip() for t in tags_str.split(",") if t.strip()]
    triggers_list = [t.strip() for t in triggers_str.split(",") if t.strip()]

    skill_id = _GENERATE_ID.sub("-", title.lower()).strip("-")

    if not skill_id:
        rprint("[red]Error: could not generate id from title[/red]")
        raise typer.Exit(1)

    existing = list_skills()
    existing_ids = {s.id for s in existing}
    if skill_id in existing_ids:
        suffix = 2
        while f"{skill_id}-{suffix}" in existing_ids:
            suffix += 1
        skill_id = f"{skill_id}-{suffix}"

    editor = resolve_editor()
    content = ""
    if not sys.stdin.isatty():
        content = sys.stdin.read().strip()
    elif editor:
        rprint(f"Opening {editor} to write skill content...")
        content = _edit_content(editor, initial="# " + title + "\n\n")
    else:
        rprint("[yellow]No editor found. Enter content below (Ctrl+D to finish):[/yellow]")
        content = sys.stdin.read().strip()

    skill = Skill(
        id=skill_id,
        title=title,
        content=content,
        tags=tags_list,
        triggers=triggers_list,
    )
    try:
        add_skill(skill)
        rprint(f"[green]Skill created:[/green] [bold]{skill_id}[/bold]")
    except SkillExistsError:
        rprint(f"[red]Error: skill '{skill_id}' already exists[/red]")
        raise typer.Exit(1)


@app.command()
def list(
    tags: Optional[str] = typer.Option(None, "--tags", help="Filter by tags (comma-separated, AND)"),
):
    """List all skills."""
    tag_list = [t.strip() for t in tags.split(",") if t.strip()] if tags else None
    skills = list_skills(tag_list)
    if not skills:
        rprint("[dim]No skills found. Create one with [bold]ctx new[/bold][/dim]")
        return
    table = Table(show_header=True)
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Title", style="green")
    table.add_column("Tags")
    table.add_column("Updated")
    for s in skills:
        tag_str = ", ".join(s.tags) if s.tags else ""
        table.add_row(s.id, s.title, tag_str, s.updated)
    console.print(table)


@app.command()
def view(skill_id: str = typer.Argument(..., help="Skill ID")):
    """View a skill's full content."""
    try:
        skill = get_skill(skill_id)
    except SkillNotFoundError:
        rprint(f"[red]Skill not found: {skill_id}[/red]")
        raise typer.Exit(1)
    rprint(f"[bold cyan]ID:[/bold cyan]      {skill.id}")
    rprint(f"[bold green]Title:[/bold green]   {skill.title}")
    rprint(f"[bold]Tags:[/bold]      {', '.join(skill.tags) if skill.tags else '[dim]none[/dim]'}")
    rprint(f"[bold]Triggers:[/bold]  {', '.join(skill.triggers) if skill.triggers else '[dim]none[/dim]'}")
    rprint(f"[bold]Created:[/bold]   {skill.created}")
    rprint(f"[bold]Updated:[/bold]   {skill.updated}")
    rprint(f"[bold]Deps:[/bold]      {', '.join(skill.dependencies) if skill.dependencies else '[dim]none[/dim]'}")
    rprint("")
    rprint(skill.content)


@app.command()
def delete(skill_id: str = typer.Argument(..., help="Skill ID")):
    """Delete a skill."""
    try:
        skill = get_skill(skill_id)
    except SkillNotFoundError:
        rprint(f"[red]Skill not found: {skill_id}[/red]")
        raise typer.Exit(1)
    confirm = typer.prompt(f"Delete skill '{skill_id}'? [y/N]", default="n")
    if confirm.lower() != "y":
        rprint("[dim]Aborted.[/dim]")
        return
    delete_skill(skill_id)
    rprint(f"[green]Deleted:[/green] {skill_id}")


@app.command()
def edit(skill_id: str = typer.Argument(..., help="Skill ID")):
    """Edit a skill in $EDITOR."""
    try:
        skill = get_skill(skill_id)
    except SkillNotFoundError:
        rprint(f"[red]Skill not found: {skill_id}[/red]")
        raise typer.Exit(1)
    editor = resolve_editor()
    if not editor:
        rprint("[red]No editor found. Set $EDITOR or run: ctx config set editor nano[/red]")
        raise typer.Exit(1)
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
        f.write(f"# {skill.title}\n\n")
        f.write(skill.content)
        tmp = f.name
    subprocess.call([editor, tmp])
    content = Path(tmp).read_text().strip()
    os.unlink(tmp)
    update_skill(skill_id, {"content": content})
    rprint(f"[green]Updated:[/green] {skill_id}")


@app.command()
def search(
    query: str = typer.Argument(..., help="Search query"),
):
    """Search skills by relevance to a query."""
    config = load_config()
    ranked = rank_skills(query, config)
    if not ranked:
        rprint("[dim]No matching skills found.[/dim]")
        return
    table = Table(show_header=True)
    table.add_column("Score", style="yellow")
    table.add_column("ID", style="cyan")
    table.add_column("Title", style="green")
    table.add_column("Via Dep", style="dim")
    for rs in ranked[:10]:
        dep = "[dim]dep[/dim]" if rs.via_dependency else ""
        table.add_row(f"{rs.score:.3f}", rs.skill.id, rs.skill.title, dep)
    console.print(table)


@app.command()
def inject(
    prompt: str = typer.Argument(..., help="The prompt to enrich"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Show what would be injected"),
):
    """Enrich a prompt with relevant skills."""
    config = load_config()
    ranked = rank_skills(prompt, config)
    result = build_prompt(prompt, ranked, config)
    if dry_run:
        rprint("[yellow]DRY RUN — this is what would be injected:[/yellow]")
        rprint("")
    rprint(result)


@app.command()
def export(
    ids: Optional[str] = typer.Option(None, "--ids", help="Comma-separated skill IDs to export"),
):
    """Export skills as a formatted block."""
    if ids:
        skill_ids = [s.strip() for s in ids.split(",") if s.strip()]
        skills = []
        for sid in skill_ids:
            try:
                skills.append(get_skill(sid))
            except SkillNotFoundError:
                rprint(f"[yellow]Warning: skill not found: {sid}[/yellow]")
    else:
        skills = list_skills()
    if not skills:
        rprint("[dim]No skills to export.[/dim]")
        return
    blocks: list[str] = []
    for s in skills:
        blocks.append(f"[{s.title}]\n{s.content}")
    rprint("=== PERSONAL CONTEXT ===")
    rprint("\n\n".join(blocks))
    rprint("=" * 24)


@app.command()
def stats():
    """Show skill statistics."""
    skills = list_skills()
    if not skills:
        rprint("[dim]No skills yet.[/dim]")
        return
    from collections import Counter
    tag_counts: Counter = Counter()
    for s in skills:
        for t in s.tags:
            tag_counts[t.lower()] += 1
    sorted_skills = sorted(skills, key=lambda s: s.updated, reverse=True)
    rprint(f"[bold]Total skills:[/bold] {len(skills)}")
    if tag_counts:
        tag_str = "  ".join(f"[cyan]{tag}[dim]({count})[/dim]" for tag, count in tag_counts.most_common())
        rprint(f"[bold]Tags:[/bold]       {tag_str}")
    if sorted_skills:
        latest = sorted_skills[0]
        rprint(f"[bold]Last updated:[/bold] [green]{latest.id}[/green] on {latest.updated}")


@app.command()
def config(
    key: Optional[str] = typer.Argument(None, help="Config key"),
    value: Optional[str] = typer.Argument(None, help="Config value"),
):
    """View or set configuration."""
    cfg = load_config()
    if key is None:
        d = cfg.to_dict()
        for k, v in d.items():
            rprint(f"[bold]{k}[/bold] = [green]{v}[/green]")
        return
    if value is not None:
        typed_val: str | int | float = value
        current = getattr(cfg, key, None)
        if current is not None:
            if isinstance(current, bool):
                typed_val = value.lower() in ("true", "yes", "1")
            elif isinstance(current, int):
                typed_val = int(value)
            elif isinstance(current, float):
                typed_val = float(value)
        setattr(cfg, key, typed_val)
        save_config(cfg)
        rprint(f"[green]Set[/green] {key} = {typed_val}")
        return
    current = getattr(cfg, key, None)
    if current is None:
        rprint(f"[red]Unknown key: {key}[/red]")
        raise typer.Exit(1)
    rprint(f"[bold]{key}[/bold] = [green]{current}[/green]")


@app.command()
def wrap(
    command: List[str] = typer.Argument(..., help="Command to wrap (use -- before the command)"),
):
    """Run a command with automatically injected context."""
    config = load_config()
    exit_code = run_wrapped(command, config)
    raise typer.Exit(exit_code)


@app.command()
def ui():
    """Launch the local web UI for managing skills."""
    from ctx.server import run_ui
    run_ui()


def _edit_content(editor: str, initial: str = "") -> str:
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
        f.write(initial)
        tmp = f.name
    subprocess.call([editor, tmp])
    content = Path(tmp).read_text().strip()
    os.unlink(tmp)
    return content
