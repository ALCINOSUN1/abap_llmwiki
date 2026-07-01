"""Cross-file consistency: promoted wiki pages must carry origin_task backref.

Scans `<repo>/tasks/*/outcome.md`. For each `wiki_updates` entry with
`action` in {create, update}, resolves the `target` path (with or without
.md suffix), loads the target page's frontmatter, and verifies:

  1. The target page exists.
  2. Its frontmatter contains `origin_task: <TASK-ID>` matching the
     outcome's `task:` field.

Only outcomes with `status: completed` are checked — an open task may
have planned wiki_updates that haven't been promoted yet.

Returns a list of error strings (empty if consistent). Cross-file, not
per-page — call from run_all alongside validate_crossrefs.
"""
from pathlib import Path
from typing import List
from validators.page_loader import load_page, PageParseError


_PROMOTE_ACTIONS = {"create", "update"}


def _resolve_target(repo: Path, target: str) -> Path:
    if target.endswith(".md"):
        return repo / target
    return repo / f"{target}.md"


def validate_origin_task(repo_root: Path) -> List[str]:
    errors: List[str] = []
    tasks_dir = repo_root / "tasks"
    if not tasks_dir.exists():
        return errors

    for outcome_path in tasks_dir.glob("*/outcome.md"):
        try:
            fm, _ = load_page(outcome_path)
        except PageParseError:
            # An outcome.md without frontmatter is a task-lifecycle bug,
            # not this validator's concern.
            continue

        if fm.get("status") != "completed":
            continue

        task_id = fm.get("task")
        updates = fm.get("wiki_updates") or []
        if not isinstance(updates, list):
            continue

        for entry in updates:
            if not isinstance(entry, dict):
                continue
            action = entry.get("action")
            if action not in _PROMOTE_ACTIONS:
                continue

            target = entry.get("target")
            if not target:
                continue

            target_path = _resolve_target(repo_root, target)
            if not target_path.exists():
                errors.append(
                    f"task {task_id}: promoted target '{target}' not found "
                    f"(expected file {target_path.relative_to(repo_root)})"
                )
                continue

            try:
                target_fm, _ = load_page(target_path)
            except PageParseError as e:
                errors.append(f"task {task_id}: target '{target}' unparseable: {e}")
                continue

            origin = target_fm.get("origin_task")
            if origin is None:
                errors.append(
                    f"task {task_id}: target '{target}' missing "
                    f"origin_task (expected '{task_id}')"
                )
            elif origin != task_id:
                errors.append(
                    f"task {task_id}: target '{target}' has "
                    f"origin_task '{origin}', expected '{task_id}'"
                )

    return errors
