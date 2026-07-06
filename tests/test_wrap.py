from ctx.config import Config, save_config
from ctx.wrap import run_wrapped
from ctx.store import Skill, add_skill


def test_wrap_no_matching_skills(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"))
    save_config(cfg)
    code = run_wrapped(["echo", "hello"], cfg)
    assert code == 0


def test_wrap_with_skills(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    cfg = Config(skills_dir=str(tmp_path / "skills"), min_score=0.0)
    save_config(cfg)
    skill = Skill(
        id="test", title="Test", content="world",
        tags=[], triggers=["hello"],
    )
    add_skill(skill)
    code = run_wrapped(["echo", "hello"], cfg)
    assert code == 0


def test_wrap_stdin(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("sys.stdin.isatty", lambda: False)
    monkeypatch.setattr("sys.stdin.read", lambda: "test prompt")
    cfg = Config(skills_dir=str(tmp_path / "skills"), min_score=0.0)
    save_config(cfg)
    code = run_wrapped(["cat"], cfg)
    assert code == 0


def test_extract_last_positional():
    from ctx.wrap import _extract_prompt
    cmd = ["python3", "-c", "code", "my prompt"]
    prompt, idx, stdin = _extract_prompt(cmd)
    assert prompt == "my prompt"
    assert idx == 3
    assert not stdin
