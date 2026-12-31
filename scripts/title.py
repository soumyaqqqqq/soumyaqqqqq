"""Draws the section titles in dark and light versions. Needs fonttools.
Run: python scripts/title.py"""
from svgkit import ROOT, text, width

TITLES = {"tech-stack": ("Tech Stack", 76), "projects": ("Projects", 76), "marauders-map": ("The Marauder's Map", 60)}

for file, (title, size) in TITLES.items():
    w = round(width(title, size, "title")) + 20
    for theme, ink in {"dark": "#F1EADB", "light": "#1B2547"}.items():
        (ROOT / "assets" / f"{file}-{theme}.svg").write_text(
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} 84" width="{w}" height="84" role="img" aria-label="{title}">'
            f'<title>{title}</title>{text(title, w / 2, 62, size, "title", ink, "middle")}</svg>\n')
