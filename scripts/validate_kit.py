#!/usr/bin/env -S uv run
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6.0"]
# ///
"""Validate every skill and agent in the kit against the rules in CONTRIBUTING.md.

Run it:  uv run scripts/validate_kit.py
Or:      ./scripts/validate_kit.py

What it checks, per file:

1. Frontmatter is present, starts on the first line, and parses as YAML.
2. `name` is set and matches the file's own location — the skill's directory, or the agent's
   filename — because a mismatch is not cosmetic, it is a skill that fails to load correctly.
3. `description` is set and reads as a trigger ("use when...", "use on...", "use for..."),
   not a summary of contents. A description that only says what the file is will not surface
   at the right moment.
4. No placeholder text has been left in from the templates — TODO, TBD, bracketed
   `[placeholder]` text, or the literal example names from `templates/`.

Templates under `templates/` are excluded on purpose: they are meant to contain the
placeholders this script flags everywhere else.

Exit code is nonzero if anything is found, so this is what CI runs on every pull request.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
AGENTS_DIR = ROOT / "agents"

PLACEHOLDER_PATTERNS = [
    r"\bTODO\b",
    r"\bTBD\b",
    r"\bFIXME\b",
    r"\byour-skill-name\b",
    r"\byour-agent-name\b",
    r"lorem ipsum",
    r"\[the [a-z].*?\]",       # "[the specific situation ...]" left in from the template
    r"\[who, specifically",
    r"\[first rule",
    r"\[second rule",
]

TRIGGER_WORDS = ("use when", "use on", "use for", "use before", "use after", "use as", "use whenever")


class Finding:
    def __init__(self, path: Path, message: str):
        self.path = path
        self.message = message

    def __str__(self) -> str:
        return f"{self.path.relative_to(ROOT)}: {self.message}"


def split_frontmatter(text: str) -> tuple[str | None, str]:
    """Return (yaml_block, rest) or (None, text) if there is no leading frontmatter."""
    if not text.startswith("---"):
        return None, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, text
    # parts[0] is empty (text started with "---"), parts[1] is the yaml, parts[2] is the rest
    return parts[1], parts[2]


def check_file(path: Path, expected_name: str) -> list[Finding]:
    findings: list[Finding] = []
    text = path.read_text(encoding="utf-8")

    yaml_block, body = split_frontmatter(text)
    if yaml_block is None:
        findings.append(Finding(path, "no frontmatter — file must start with a '---' block"))
        return findings  # nothing else to check without frontmatter

    try:
        meta = yaml.safe_load(yaml_block) or {}
    except yaml.YAMLError as exc:
        findings.append(Finding(path, f"frontmatter is not valid YAML: {exc}"))
        return findings

    if not isinstance(meta, dict):
        findings.append(Finding(path, "frontmatter did not parse to a mapping"))
        return findings

    name = meta.get("name")
    if not name or not isinstance(name, str) or not name.strip():
        findings.append(Finding(path, "`name` is missing or empty"))
    elif name.strip() != expected_name:
        findings.append(
            Finding(path, f"`name: {name.strip()}` does not match expected `{expected_name}`")
        )

    description = meta.get("description")
    if not description or not isinstance(description, str) or not description.strip():
        findings.append(Finding(path, "`description` is missing or empty"))
    else:
        d = description.strip().lower()
        if not any(trigger in d for trigger in TRIGGER_WORDS):
            findings.append(
                Finding(
                    path,
                    "`description` doesn't read as a trigger ('use when ...', 'use on ...') — "
                    "it should say when to reach for this, not summarise what it contains",
                )
            )

    full_text = text
    for pattern in PLACEHOLDER_PATTERNS:
        if re.search(pattern, full_text, re.IGNORECASE):
            findings.append(Finding(path, f"placeholder text left in (matched `{pattern}`)"))

    return findings


def main() -> int:
    all_findings: list[Finding] = []

    if SKILLS_DIR.is_dir():
        for skill_dir in sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir()):
            skill_file = skill_dir / "SKILL.md"
            if not skill_file.exists():
                all_findings.append(Finding(skill_dir, "directory has no SKILL.md"))
                continue
            all_findings.extend(check_file(skill_file, expected_name=skill_dir.name))

    if AGENTS_DIR.is_dir():
        for agent_file in sorted(AGENTS_DIR.glob("*.md")):
            if agent_file.name == "README.md":
                continue
            all_findings.extend(check_file(agent_file, expected_name=agent_file.stem))

    if not all_findings:
        n_skills = len(list(SKILLS_DIR.iterdir())) if SKILLS_DIR.is_dir() else 0
        n_agents = len(list(AGENTS_DIR.glob("*.md"))) - 1 if AGENTS_DIR.is_dir() else 0
        print(f"OK — {n_skills} skills and {n_agents} agents checked, nothing to report.")
        return 0

    print(f"{len(all_findings)} problem(s) found:\n")
    for finding in all_findings:
        print(f"  - {finding}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
