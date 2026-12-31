"""Tiny SVG helpers. Text becomes outlines, because GitHub never loads web fonts inside images."""
import math
from functools import lru_cache
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.pens.filterPen import FilterPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

ROOT = Path(__file__).resolve().parent.parent
FONTS = {"title": "Jacquard24", "fell": "IMFELLEnglishRoman", "felli": "IMFELLEnglishItalic"}


class Simplify(FilterPen):
    """Drops outline segments too small to see. The antique font has thousands."""

    def __init__(self, out, smallest):
        super().__init__(out)
        self.min = smallest

    def moveTo(self, pt):
        self.last = pt
        self._outPen.moveTo(pt)

    def _far(self, pt):
        if pt is None or math.dist(pt, self.last) < self.min:
            return False
        self.last = pt
        return True

    def lineTo(self, pt):
        if self._far(pt):
            self._outPen.lineTo(pt)

    def curveTo(self, *pts):
        if self._far(pts[-1]):
            self._outPen.curveTo(*pts)

    def qCurveTo(self, *pts):
        if pts[-1] is None or self._far(pts[-1]):
            self._outPen.qCurveTo(*pts)


@lru_cache(None)
def font(key):
    f = TTFont(ROOT / "fonts" / f"{FONTS[key]}.ttf")
    return f.getGlyphSet(), f.getBestCmap(), f["head"].unitsPerEm


def width(s, size, key):
    gs, cmap, upm = font(key)
    return sum(gs[cmap.get(ord(c), ".notdef")].width for c in s) * size / upm


def text(s, x, y, size, key, fill, anchor="start"):
    gs, cmap, upm = font(key)
    k = size / upm
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width(s, size, key)
    simple = Simplify(pen := SVGPathPen(gs, lambda v: f"{v:.1f}".removesuffix(".0")), .7 if key.startswith("fell") else .2)
    for c in s:
        g = gs[cmap.get(ord(c), ".notdef")]
        if c != " ":
            g.draw(TransformPen(simple, (k, 0, 0, -k, x, y)))
        x += g.width * k
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'
