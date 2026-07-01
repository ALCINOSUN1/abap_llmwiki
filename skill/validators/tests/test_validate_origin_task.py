"""Tests for validate_origin_task.

Cross-file consistency validator:
For every wiki_updates entry with action in {create, update} inside
tasks/<TASK-ID>/outcome.md, the referenced target page must exist and
its frontmatter must have `origin_task: <TASK-ID>`.

This catches the class of bug where a rule is promoted from a task but
the origin_task backref is forgotten, silently breaking traceability.
"""
from pathlib import Path
from validators.validate_origin_task import validate_origin_task


def _write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _outcome(task_id: str, wiki_updates_yaml: str) -> str:
    return f"""---
task: {task_id}
status: completed
closed: "2026-07-01"
wiki_updates:
{wiki_updates_yaml}
---

# Outcome
Body.
"""


def test_no_tasks_dir_returns_no_errors(tmp_path: Path):
    repo = tmp_path / "repo"
    repo.mkdir()
    assert validate_origin_task(repo) == []


def test_empty_wiki_updates_returns_no_errors(tmp_path: Path):
    repo = tmp_path / "repo"
    _write(
        repo / "tasks" / "DEV-2026-07-x" / "outcome.md",
        _outcome("DEV-2026-07-x", "  []"),
    )
    assert validate_origin_task(repo) == []


def test_status_not_completed_is_skipped(tmp_path: Path):
    repo = tmp_path / "repo"
    _write(
        repo / "tasks" / "DEV-2026-07-x" / "outcome.md",
        """---
task: DEV-2026-07-x
status: open
wiki_updates:
  - {action: create, target: "wiki/rules/R-X-001", kind: rule}
---
Body.
""",
    )
    # Not yet promoted → no error even if target doesn't exist
    assert validate_origin_task(repo) == []


def test_happy_path_origin_task_matches(tmp_path: Path):
    repo = tmp_path / "repo"
    _write(
        repo / "tasks" / "DEV-2026-07-x" / "outcome.md",
        _outcome(
            "DEV-2026-07-x",
            '  - {action: create, target: "wiki/rules/R-X-001", kind: rule}',
        ),
    )
    _write(
        repo / "wiki" / "rules" / "R-X-001.md",
        """---
type: rule
id: R-X-001
origin_task: DEV-2026-07-x
---
Body.
""",
    )
    assert validate_origin_task(repo) == []


def test_missing_origin_task_field(tmp_path: Path):
    repo = tmp_path / "repo"
    _write(
        repo / "tasks" / "DEV-2026-07-x" / "outcome.md",
        _outcome(
            "DEV-2026-07-x",
            '  - {action: create, target: "wiki/rules/R-X-001", kind: rule}',
        ),
    )
    _write(
        repo / "wiki" / "rules" / "R-X-001.md",
        """---
type: rule
id: R-X-001
---
Body.
""",
    )
    errors = validate_origin_task(repo)
    assert len(errors) == 1
    assert "R-X-001" in errors[0]
    assert "origin_task" in errors[0]
    assert "DEV-2026-07-x" in errors[0]


def test_mismatched_origin_task_value(tmp_path: Path):
    repo = tmp_path / "repo"
    _write(
        repo / "tasks" / "DEV-2026-07-x" / "outcome.md",
        _outcome(
            "DEV-2026-07-x",
            '  - {action: create, target: "wiki/rules/R-X-001", kind: rule}',
        ),
    )
    _write(
        repo / "wiki" / "rules" / "R-X-001.md",
        """---
type: rule
id: R-X-001
origin_task: DEV-2026-07-y
---
Body.
""",
    )
    errors = validate_origin_task(repo)
    assert len(errors) == 1
    assert "R-X-001" in errors[0]
    assert "DEV-2026-07-x" in errors[0]
    assert "DEV-2026-07-y" in errors[0]


def test_missing_target_file(tmp_path: Path):
    repo = tmp_path / "repo"
    _write(
        repo / "tasks" / "DEV-2026-07-x" / "outcome.md",
        _outcome(
            "DEV-2026-07-x",
            '  - {action: create, target: "wiki/rules/R-MISSING", kind: rule}',
        ),
    )
    errors = validate_origin_task(repo)
    assert len(errors) == 1
    assert "R-MISSING" in errors[0]
    assert "not found" in errors[0].lower()


def test_action_other_than_create_or_update_ignored(tmp_path: Path):
    repo = tmp_path / "repo"
    _write(
        repo / "tasks" / "DEV-2026-07-x" / "outcome.md",
        _outcome(
            "DEV-2026-07-x",
            '  - {action: deprecate, target: "wiki/rules/R-OLD", kind: rule}',
        ),
    )
    # deprecate does not require origin_task
    assert validate_origin_task(repo) == []


def test_target_with_md_extension_also_resolves(tmp_path: Path):
    """target may or may not include .md; both should work."""
    repo = tmp_path / "repo"
    _write(
        repo / "tasks" / "DEV-2026-07-x" / "outcome.md",
        _outcome(
            "DEV-2026-07-x",
            '  - {action: create, target: "wiki/rules/R-X-001.md", kind: rule}',
        ),
    )
    _write(
        repo / "wiki" / "rules" / "R-X-001.md",
        """---
type: rule
id: R-X-001
origin_task: DEV-2026-07-x
---
Body.
""",
    )
    assert validate_origin_task(repo) == []


def test_multiple_updates_all_checked(tmp_path: Path):
    repo = tmp_path / "repo"
    _write(
        repo / "tasks" / "DEV-2026-07-x" / "outcome.md",
        _outcome(
            "DEV-2026-07-x",
            '''  - {action: create, target: "wiki/rules/R-A", kind: rule}
  - {action: update, target: "wiki/rules/R-B", kind: rule}''',
        ),
    )
    _write(
        repo / "wiki" / "rules" / "R-A.md",
        """---
type: rule
origin_task: DEV-2026-07-x
---
""",
    )
    _write(
        repo / "wiki" / "rules" / "R-B.md",
        """---
type: rule
---
""",
    )
    errors = validate_origin_task(repo)
    assert len(errors) == 1
    assert "R-B" in errors[0]
