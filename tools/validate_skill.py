"""Check YuzuForge release inputs. PyYAML is only needed for release checks."""
import json
from pathlib import Path
import re

import yaml

from package_skill import SKILL


def validate(root: Path):
    for path in ("SKILL.md", "artwork.md", "LICENSE", "agents/openai.yaml", "scripts/yuzu.py",
                 "assets/example.json", "assets/fonts.json", "assets/icons.json"):
        file = root / path
        if not file.is_file() or not file.stat().st_size:
            raise ValueError(f"Missing or empty skill file: {path}")

    text = (root / "SKILL.md").read_text(encoding="utf-8")
    match = re.match(r"\A---\n(.*?)\n---\n(.+)", text, re.S)
    if not match or not match[2].strip():
        raise ValueError("SKILL.md requires YAML front matter and instructions")
    if "](artwork.md)" not in match[2]:
        raise ValueError("SKILL.md must link directly to the artwork guide")
    meta = yaml.safe_load(match[1])
    if not isinstance(meta, dict) or meta.get("name") != root.name:
        raise ValueError("Skill name must match the directory")
    description = meta.get("description")
    if not isinstance(description, str) or not 1 <= len(description.strip()) <= 1024:
        raise ValueError("Expected a skill description of 1–1024 characters")

    agent = yaml.safe_load((root / "agents/openai.yaml").read_text(encoding="utf-8"))
    if not isinstance(agent, dict) or not isinstance(agent.get("interface"), dict):
        raise ValueError("Expected an interface mapping in agents/openai.yaml")
    for doc in root.glob("*.md"):
        for link in re.findall(r"\]\(([^)#\s]+)", doc.read_text(encoding="utf-8")):
            if "://" not in link and not (doc.parent / link).exists():
                raise ValueError(f"{doc.name}: missing local link {link}")
    for asset in (root / "assets").rglob("*.json"):
        with asset.open(encoding="utf-8-sig") as source:
            json.load(source)
    print(f"Validated {root.name} skill structure")


if __name__ == "__main__":
    validate(SKILL)
