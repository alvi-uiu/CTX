<div align="center">

# CTX

### Context injection for AI agents

**Your AI agent shouldn't need to learn your conventions every session. CTX indexes your personal skills and silently injects them into every prompt — your agent stays sharp, you stop repeating yourself.**

[![CI](https://github.com/alvi-uiu/CTX/actions/workflows/ci.yml/badge.svg)](https://github.com/alvi-uiu/CTX/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-%E2%89%A53.10-blue.svg)](pyproject.toml)
[![PRs welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

<img src="cat.png" alt="CTX mascot" width="600">

</div>

---

## Why

Every time you ask an AI agent to do something specific to your setup — your dotfiles, your project conventions, how you solved X problem last week — the agent has no memory. You re-explain, or it guesses wrong.

CTX fixes that. Each skill is a markdown file with metadata (tags, trigger keywords, dependencies). When you run `ctx inject "your prompt"` or `ctx wrap -- claude "your prompt"`, CTX:

1. Scores all your skills against the prompt using TF-IDF + cosine similarity
2. Picks the top N relevant skills
3. Expands dependency chains
4. Injects them as context before the prompt reaches the agent

No more repeating yourself.

---

## Quick start

```bash
# Install
pip install ctx-agent

# Initialize — creates ~/.ctx/ with config + skills directory
ctx init

# Add your first skill
ctx new --title "Python error handling" --tags "python,errors" --triggers "exception,raise"

# View your library
ctx list

# Search by relevance
ctx search "how to handle exceptions in python"

# Inject context into a prompt
ctx inject "fix my exception handler"

# Transparently wrap any AI agent command
ctx wrap -- claude "explain this function"
```

---

## How skills work

Each skill is a `.md` file with YAML frontmatter:

```markdown
---
id: python-error-handling
title: Python error handling conventions
tags: [python, errors, exceptions]
triggers: [exception, try, catch, error handling, raise]
dependencies: [python-project-structure]
---

When writing Python, always use specific exception types, never bare `except:`.
Log errors with context using `logging.exception()`, not `print()`.
Custom exceptions should inherit from a project-level `AppError` base class.
Re-raise with `raise ... from err` to preserve traceback chain.
```

| Field | Description |
|---|---|
| `id` | Kebab-case unique identifier |
| `title` | Human-readable name |
| `tags` | Category tags for filtering |
| `triggers` | Keywords that boost retrieval score |
| `dependencies` | Co-inject these skills when this one matches |

---

## Commands

| Command | Description |
|---|---|
| `ctx init` | Create config, skills directory, example skill |
| `ctx new` | Create a skill (interactive or `--flags`) |
| `ctx list [--tags X,Y]` | List skills, filter by tags (AND) |
| `ctx view <id>` | Show full skill content |
| `ctx edit <id>` | Open skill in `$EDITOR` |
| `ctx delete <id>` | Remove a skill (confirms first) |
| `ctx search <query>` | Rank skills by relevance |
| `ctx inject [--dry-run] <prompt>` | Enrich a prompt with context |
| `ctx export [--ids a,b]` | Export skills as formatted block |
| `ctx stats` | Skill count, tag cloud, last updated |
| `ctx config [key] [value]` | View or set configuration |
| `ctx wrap -- <command>` | Run command with injected context |
| `ctx ui` | Launch retro themed local web UI |

---

## Configuration

File: `~/.ctx/config.toml`

```toml
skills_dir = "~/.ctx/skills"
max_inject = 3
min_score = 0.1
editor = ""          # falls back to $EDITOR → nano → vi
inject_format = "block"   # "block" or "inline"
```

Project-level override: create `.ctx/skills/` in your current working directory and it takes priority.

---

## Web UI

`ctx ui` launches a retro-themed local web app on `localhost:7331`:

- Browse and search your skill library
- Create, edit, delete skills in the browser
- **Test injection** — type a prompt and see exactly which skills match with live scores

---

## Directory structure

```
~/.ctx/
├── config.toml
└── skills/
    ├── example-skill.md
    └── your-skills.md
```

A `.ctx/skills/` directory in your project root overrides the global one.

---

## Project structure

```
CTX/
├── .editorconfig
├── .github/
│   ├── workflows/ci.yml
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE.md
├── .gitignore
├── CHANGELOG.md
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
├── SECURITY.md
├── cat.png
├── pyproject.toml
├── examples/
├── ctx/
│   ├── __init__.py
│   ├── cli.py
│   ├── config.py
│   ├── injector.py
│   ├── retrieval.py
│   ├── server.py
│   ├── static/index.html
│   ├── store.py
│   └── wrap.py
└── tests/
    ├── conftest.py
    ├── test_config.py
    ├── test_injector.py
    ├── test_retrieval.py
    ├── test_store.py
    └── test_wrap.py
```

---

## Development

```bash
git clone https://github.com/alvi-uiu/CTX
cd CTX
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
pytest
```

---

## License

MIT
