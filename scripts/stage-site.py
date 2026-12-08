#!/usr/bin/env python3
"""Stage site sources: assemble docs/src/ from repo content.

Single source of truth = repo files (AGENTS.md / SKILL.md / references).
This script copies them into docs/src/ preserving paths (so their relative
links keep working) and prepends an English orientation banner.
Hand-written English pages live in docs/ and are tracked in git;
docs/src/ is generated and gitignored.
"""
import pathlib
import shutil

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEST = ROOT / "docs" / "src"

# (source dir, banner link back to English overview page — target relative to docs/)
GROUPS = [
    ("engineering", "engineering/index.md"),
    ("business-analysis", "business-analysis/index.md"),
    ("quality-assurance", "quality-assurance/index.md"),
    ("power-platform", "power-platform/index.md"),
]


def banner(link: str) -> str:
    return (
        "<div class=\"source-note\" markdown=\"span\">"
        "**Source document (Chinese) · 中文原文.** "
        f"English overview: [Domain page]({link}). "
        "The rules themselves are language-neutral: verdicts need `file:line` evidence."
        "</div>\n\n"
    )


def stage() -> None:
    if DEST.exists():
        shutil.rmtree(DEST)
    for group, link in GROUPS:
        src = ROOT / group
        for path in sorted(src.rglob("*.md")):
            rel = path.relative_to(ROOT)
            target = DEST / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            text = path.read_text(encoding="utf-8")
            # depth: docs/src/<group>/... → up to docs/, then overview page
            depth = len(rel.parts)  # e.g. 2 for AGENTS.md
            prefix = "../" * depth
            target.write_text(banner(prefix + link) + text, encoding="utf-8")
    print(f"staged {sum(1 for _ in DEST.rglob('*.md'))} source docs into {DEST.relative_to(ROOT)}/")


if __name__ == "__main__":
    stage()
