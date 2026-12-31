"""Checks that the README's images exist, the SVGs are valid and profile.json makes sense. Run: python scripts/check.py"""
import json, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
problems = []

readme = (ROOT / "README.md").read_text(encoding="utf-8")
for link in sorted(set(re.findall(r'(?:src|srcset)="([^"]+)"', readme) + re.findall(r"!\[[^\]]*\]\(([^)\s]+)", readme))):
    if not link.startswith(("http://", "https://")) and not (ROOT / link).is_file():
        problems.append(f"README.md uses {link}, but that file doesn't exist.")
for svg in sorted((ROOT / "assets").rglob("*.svg")):
    try:
        ET.parse(svg)
    except ET.ParseError as e:
        problems.append(f"{svg.relative_to(ROOT)} is not a valid SVG: {e}")
try:
    profile = json.loads((ROOT / "profile.json").read_text(encoding="utf-8"))
    for key in ("first_name", "last_name", "tagline"):
        if not isinstance(profile.get(key), str) or not profile[key].strip():
            problems.append(f'profile.json needs some text for "{key}".')
    bio = profile.get("bio")
    if not isinstance(bio, list) or not bio or not all(isinstance(line, str) for line in bio):
        problems.append('profile.json needs "bio" to be a list of lines in quotes.')
except ValueError as e:
    problems.append(f"profile.json is not valid JSON (often a missing comma or quote): {e}")

for p in problems:
    print(f"::error::{p}")
print("Everything is fine." if not problems else f"{len(problems)} problem(s) found.")
sys.exit(bool(problems))
