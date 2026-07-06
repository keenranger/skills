#!/usr/bin/env python3
"""Validate the public skills catalog structure."""

from __future__ import annotations

import json
import re
from pathlib import Path

try:
    import yaml
except ImportError as exc:  # pragma: no cover - exercised by CI environment setup
    raise SystemExit("Missing dependency: pyyaml") from exc


ROOT = Path(__file__).resolve().parents[1]
REQUIRED_SKILL_FILES = (
    "SKILL.md",
    "agents/openai.yaml",
    "references/luma-api.md",
    "templates/luma-interest-profile.example.json",
)
FORBIDDEN_PATTERNS = (
    "BEGIN PRIVATE",
    "BEGIN SECRET",
)
SECRET_PATTERNS = (
    re.compile(r"LUMA_API_KEY=[A-Za-z0-9_\-]{12,}"),
    re.compile(r"x-luma-api-key:\s*[A-Za-z0-9_\-]{12,}", re.IGNORECASE),
)


def fail(message: str) -> None:
    raise SystemExit(f"validate.py: {message}")


def load_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        fail(f"{path.relative_to(ROOT)} is invalid JSON: {exc}")


def load_yaml(path: Path) -> dict:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        fail(f"{path.relative_to(ROOT)} is invalid YAML: {exc}")
    if not isinstance(data, dict):
        fail(f"{path.relative_to(ROOT)} must contain a mapping")
    return data


def check_public_boundary(path: Path) -> None:
    text = path.read_text(encoding="utf-8")
    for pattern in FORBIDDEN_PATTERNS:
        if pattern in text:
            fail(f"{path.relative_to(ROOT)} contains forbidden public-boundary marker: {pattern}")
    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            fail(f"{path.relative_to(ROOT)} appears to contain a concrete secret value")


def main() -> None:
    catalog = load_json(ROOT / "catalog.json")
    skills = catalog.get("skills")
    if not isinstance(skills, list) or not skills:
        fail("catalog.json must include a non-empty skills list")

    for skill in skills:
        name = skill.get("name")
        rel_path = skill.get("path")
        description = skill.get("description")
        if not name or not rel_path or not description:
            fail("each catalog skill needs name, path, and description")

        skill_dir = ROOT / rel_path
        if not skill_dir.is_dir():
            fail(f"{rel_path} does not exist")

        for required in REQUIRED_SKILL_FILES:
            required_path = skill_dir / required
            if not required_path.is_file():
                fail(f"{rel_path} is missing {required}")
            check_public_boundary(required_path)

        skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
        if f"name: {name}" not in skill_md:
            fail(f"{rel_path}/SKILL.md frontmatter must include name: {name}")

        agent_config = load_yaml(skill_dir / "agents/openai.yaml")
        interface = agent_config.get("interface")
        if not isinstance(interface, dict) or not interface.get("display_name"):
            fail(f"{rel_path}/agents/openai.yaml needs interface.display_name")

        example_profile = load_json(skill_dir / "templates/luma-interest-profile.example.json")
        boundary = example_profile.get("privacy_boundary")
        if not isinstance(boundary, dict) or "keep_local_private" not in boundary:
            fail(f"{rel_path} example profile must document keep_local_private")

    print(f"Validated {len(skills)} skill(s).")


if __name__ == "__main__":
    main()
