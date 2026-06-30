"""
agent/skill_loader.py

Implements progressive disclosure exactly as described in the Agent Skills
whitepaper (Section 2):
  Level 1: metadata (name + description) -- always loaded, cheap
  Level 2: SKILL.md body -- loaded only when the skill is selected/triggered
  Level 3: bundled scripts/references -- loaded/executed only as referenced

This keeps "active context" small even as the skill library grows, which is
the whole point of the format (see Section 5: "What this means for the token
budget").
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

SKILLS_DIR = Path(__file__).resolve().parent.parent / "skills"


@dataclass
class SkillMetadata:
    name: str
    description: str
    tier: str
    path: Path

    def body(self) -> str:
        """Level 2: load the full SKILL.md body on demand."""
        return (self.path / "SKILL.md").read_text(encoding="utf-8")

    def script_path(self, script_name: str) -> Path:
        """Level 3: resolve a path to a bundled script, loaded only when called."""
        return self.path / "scripts" / script_name


def _parse_frontmatter(skill_md_text: str) -> dict:
    """Minimal YAML frontmatter parser (avoids adding a yaml dependency)."""
    match = re.search(r"^---\n(.*?)\n---", skill_md_text, re.DOTALL)
    if not match:
        return {}
    frontmatter_text = match.group(1)

    fields = {}
    # name
    m = re.search(r"^name:\s*(.+)$", frontmatter_text, re.MULTILINE)
    if m:
        fields["name"] = m.group(1).strip()

    # description (handles the `description: |` multi-line block style)
    m = re.search(r"description:\s*\|\n((?:[ \t]+.+\n?)+)", frontmatter_text)
    if m:
        desc_lines = [line.strip() for line in m.group(1).splitlines()]
        fields["description"] = " ".join(desc_lines)
    else:
        m = re.search(r"^description:\s*(.+)$", frontmatter_text, re.MULTILINE)
        if m:
            fields["description"] = m.group(1).strip()

    # tier (nested under the metadata: block specifically, to avoid matching
    # the word "tier:" if it happens to appear inside the description text)
    metadata_block_match = re.search(r"^metadata:\n((?:[ \t]+.+\n?)+)", frontmatter_text, re.MULTILINE)
    if metadata_block_match:
        m = re.search(r"tier:\s*(.+)", metadata_block_match.group(1))
        if m:
            fields["tier"] = m.group(1).strip()

    return fields


def discover_skills() -> list[SkillMetadata]:
    """Level 1: scan all skills and load ONLY their metadata (cheap, always-on)."""
    skills = []
    for skill_dir in sorted(SKILLS_DIR.iterdir()):
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            continue
        text = skill_md.read_text(encoding="utf-8")
        fields = _parse_frontmatter(text)
        skills.append(SkillMetadata(
            name=fields.get("name", skill_dir.name),
            description=fields.get("description", ""),
            tier=fields.get("tier", "unknown"),
            path=skill_dir,
        ))
    return skills


def route(task_keywords: list[str], skills: list[SkillMetadata]) -> list[SkillMetadata]:
    """
    Very small routing function: in a real ADK/Claude agent, the model itself
    reads each skill's metadata and decides which to load based on the
    description field (this is literally what the description field is for --
    see whitepaper Section 2, "Description: This is your routing algorithm").

    For this deterministic demo (no LLM call required to run end-to-end), we
    simulate that routing decision with simple keyword matching against each
    skill's description, which mirrors what the model is doing under the hood.
    """
    matched = []
    for skill in skills:
        desc_lower = skill.description.lower()
        if any(kw.lower() in desc_lower or kw.lower() in skill.name.lower() for kw in task_keywords):
            matched.append(skill)
    return matched
