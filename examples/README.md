# Example skills

Place your skill `.md` files in this directory to test them, or copy them to `~/.ctx/skills/`.

## python-patterns.md

```markdown
---
id: python-patterns
title: Python patterns I use
tags: [python, patterns]
triggers: [singleton, factory, decorator, pattern]
---

- Prefer composition over inheritance
- Use `@dataclass` for data containers
- Factory functions over factory classes
- Decorators for cross-cutting concerns
```

## git-workflow.md

```markdown
---
id: git-workflow
title: Git workflow
tags: [git, workflow]
triggers: [commit, branch, merge, rebase, push]
---

- Feature branches from main: `feature/descriptive-name`
- Commit messages: `type(scope): description` (e.g. `feat(auth): add login`)
- Rebase before merging, never merge commits from feature branches
- Delete branch after merge
```
