import pytest

from ctx.store import Skill


@pytest.fixture
def tmp_skills_dir(tmp_path):
    skills_dir = tmp_path / "skills"
    skills_dir.mkdir()
    return skills_dir


@pytest.fixture
def sample_skill():
    return Skill(
        id="python-errors",
        title="Python error handling",
        content="Always use specific exception types.",
        tags=["python", "errors"],
        triggers=["exception", "raise", "try"],
        dependencies=[],
    )
