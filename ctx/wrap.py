from __future__ import annotations

import subprocess
import sys

from ctx.config import Config, load_config
from ctx.injector import build_prompt
from ctx.retrieval import rank_skills


def run_wrapped(command: list[str], config: Config) -> int:
    if not command:
        return 0

    prompt, prompt_idx, use_stdin = _extract_prompt(command)

    if prompt is None:
        return subprocess.run(command).returncode

    ranked = rank_skills(prompt, config)
    enriched = build_prompt(prompt, ranked, config)

    if use_stdin:
        return subprocess.run(command, input=enriched, text=True).returncode

    modified = list(command)
    modified[prompt_idx] = enriched
    return subprocess.run(modified).returncode


def _extract_prompt(command: list[str]):
    for i, arg in enumerate(command):
        if arg in ("--message", "-m") and i + 1 < len(command):
            return command[i + 1], i + 1, False

    for i in range(len(command) - 1, 0, -1):
        arg = command[i]
        if not arg.startswith("-") and not command[i - 1].startswith("-"):
            return arg, i, False

    if not sys.stdin.isatty():
        prompt = sys.stdin.read().strip()
        return prompt, -1, True

    return None, -1, False
