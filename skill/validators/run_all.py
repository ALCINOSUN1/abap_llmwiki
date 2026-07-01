"""Run all validators over a wiki directory.

Returns a dict: {relative_page_path: [error strings]}.
Empty dict = fully clean.

Also usable as a CLI: `python -m validators.run_all path/to/wiki`
"""
from pathlib import Path
from typing import Dict, List
import sys
from validators.validate_frontmatter import validate_frontmatter
from validators.validate_extensions import validate_extensions
from validators.validate_ztokens import validate_ztokens
from validators.validate_release import validate_release
from validators.validate_crossrefs import validate_crossrefs


def run_all_validations(wiki_root: Path) -> Dict[str, List[str]]:
    result: Dict[str, List[str]] = {}
    if not wiki_root.exists():
        return result

    for md in wiki_root.rglob("*.md"):
        errors: List[str] = []
        errors.extend(validate_frontmatter(md))
        errors.extend(validate_extensions(md))
        errors.extend(validate_ztokens(md))
        errors.extend(validate_release(md))
        if errors:
            rel = str(md.relative_to(wiki_root)).replace("\\", "/")
            result[rel] = errors

    # Crossrefs are cross-page; keyed under a synthetic entry
    crossref_errors = validate_crossrefs(wiki_root)
    if crossref_errors:
        result["__crossrefs__"] = crossref_errors

    return result


def _main():
    if len(sys.argv) != 2:
        print("Usage: python -m validators.run_all <wiki_root>", file=sys.stderr)
        sys.exit(2)
    root = Path(sys.argv[1])
    results = run_all_validations(root)
    if not results:
        print("OK: no errors.")
        sys.exit(0)
    for page, errs in results.items():
        print(f"\n{page}:")
        for e in errs:
            print(f"  - {e}")
    total = sum(len(v) for v in results.values())
    print(f"\nTotal: {total} error(s) across {len(results)} page(s).")
    sys.exit(1)


if __name__ == "__main__":
    _main()
