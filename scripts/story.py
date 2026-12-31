"""Renders assets/hero.webp: the photograph and bio, Hedwig carrying the photograph towards you until it
fills the picture, Hogwarts lighting up, and the express, whose smoke clears to show the bio again.
Also assets/hero-mobile.webp, a tall version for phones. Needs Pillow, numpy and ffmpeg.
The name, tagline and bio come from profile.json: **gold** for highlights, *italic* for a whole line.
Run: python scripts/story.py            (both)
     python scripts/story.py mobile     (one: desktop or mobile)
     python scripts/story.py mobile DIR (a quick look: a few frames saved in DIR)"""
import json, re, subprocess, sys, tempfile
from functools import lru_cache
from html import escape
from multiprocessing import Pool
from pathlib import Path
from hedwig import GRIP, SIZE as OWL, owl
from scenes import *

ROOT = Path(__file__).resolve().parent.parent
P = json.loads((ROOT / "profile.json").read_text())
CELL = {"desktop": (6, 11), "mobile": (5, 10)}      # size of one typed character
SIZE = {"desktop": (900, 649), "mobile": (480, 640)}
ZOOM = 1390 / 480                                  # drawing pixels per phone pixel
WALK, CASTLE, HOLD, TRAIN = 26, 42, 6, 38       # frames
CLEAR, READ, FADE = 9, 42, 8                    # smoke clears, time to read the bio, back to the start
SWOOP, CARRY = 10, 15                           # Hedwig arrives, then flies off with the photograph
PHOTO = {"desktop": (46, 146, 288), "mobile": (26, 34, 196)}     # left, top, width
QUICK, FRAME = 8, 12                            # hundredths of a second per frame: castle and train, and the rest
IVORY, SOFT, AMBER = (241, 234, 219), (213, 214, 222), (217, 174, 98)


def ascii_(im, layout):
    return asciify(im.resize(SIZE[layout], Image.BOX if layout == "desktop" else Image.LANCZOS), *CELL[layout], under=.32, gain=1.35, floor=15)


@lru_cache(4)
def backdrop(lit):
    return castle(lit)


def scene_castle(f, layout):
    im = backdrop(max(0, min(11, f - WALK - 3))).copy()
    left = max(0, 1 - f / WALK) * 800
    spots = (170, 400, 630) if layout == "desktop" else (520, 705, 890)
    ground = lambda x: 1168 + max(0, x / 900) ** 2 * 140
    for i, (x, h, hair, style, scarf) in enumerate(((spots[0], 440, (222, 104, 42), "short", True), (spots[1], 395, (122, 84, 62), "big", False), (spots[2], 425, (58, 64, 98), "short", True))):
        px = x - left * (1 + .12 * i)
        bob = abs(math.sin(f * 1.25 + i * 1.1)) * 12 if left else 0
        lean = math.sin(f * 1.25 + i * 1.1) * 9 if left else 0
        tip = figure(im, px + lean, ground(px) - bob, h, hair, style, i == 2 and f >= WALK, scarf)
        if tip:
            im = glow(im, *tip, 60 + min(1, (f - WALK) / 3) * 75, (255, 214, 130), .95)
    if layout == "mobile":      # the castle side of the scene, with open sky above
        tall = Image.new("RGB", (1390, round(SIZE[layout][1] * ZOOM)), BG); top = tall.height - im.height
        random.seed(5); stars(tall, 45, top); tall.paste(im.crop((410, 0, 1800, im.height)), (0, top)); im = tall
    return ascii_(im, layout)


def scene_train(f, layout):
    flood = max(0, (f - TRAIN + 7) / 6)
    if layout == "mobile":
        return ascii_(train(-1760 + 1700 * f / (TRAIN - 1), f, flood * 1.25, W=1390, H=round(SIZE[layout][1] * ZOOM), y=1403, sky=1023), layout)
    return ascii_(train(-1760 + 2050 * f / (TRAIN - 1), f, flood, H=1298, y=1010), layout)


@lru_cache(None)
def face():
    return Image.open(ROOT / "art" / "hermione.png").convert("RGB")


def tall(w):
    """Height of a print w wide."""
    return round((w - round(w * .05) * 2) * face().height / face().width) + round(w * .05 * 4.2)


def pin(art, cx, cy, w, tilt):
    """Paste the print, w wide and centred on cx,cy."""
    w = round(w); edge, h = round(w * .05), tall(w)
    paper = Image.new("RGBA", (w + 80, h + 80))
    ImageDraw.Draw(paper).rectangle((40, 40, w + 40, h + 40), fill=(244, 237, 220, 255))
    paper.paste(face().resize((w - edge * 2, h - round(edge * 4.2)), Image.LANCZOS), (40 + edge, 40 + edge))
    paper = paper.rotate(tilt, Image.BICUBIC)
    shade = Image.new("RGBA", paper.size, (4, 6, 14, 255)); shade.putalpha(paper.getchannel("A").point(lambda v: v // 2))
    for im, off in ((shade, w // 58), (paper, 0)):
        art.paste(im, (round(cx - paper.width / 2) + off, round(cy - paper.height / 2) + off), im)


@lru_cache(None)
def card(layout, photo=True):
    """The photograph with the name and bio, drawn at double size and reduced."""
    Z, (W, H) = 2, SIZE[layout]
    F = lambda k, size: ImageFont.truetype(str(ROOT / "fonts" / f"{k}.ttf"), round(size * Z))
    art = Image.new("RGB", (W * Z, H * Z), BG)
    d = ImageDraw.Draw(art)
    left, up, wide = PHOTO[layout]
    high = tall(wide * Z) / Z
    if photo:
        pin(art, (left + wide / 2) * Z, (up + high / 2) * Z, wide * Z, 3)

    def bio(x, y, w, size, ink=True):
        """Wrapped paragraphs. y is the first baseline; returns the last one."""
        for n, line in enumerate(P["bio"]):
            italic = line.startswith("*") and not line.startswith("**")
            font = F("IMFELLEnglishItalic" if italic else "IMFELLEnglishRoman", size)
            y, cx = y + size * 2.05 * bool(n), x
            for i, part in enumerate([line.strip("*")] if italic else line.split("**")):
                for j, word in enumerate(part.split(" ")):
                    cx += font.getlength(" ") / Z * bool(j)
                    ww = font.getlength(word) / Z
                    if word and cx + ww > x + w and word[0].isalnum():
                        cx, y = x, y + size * 1.38
                    if ink:
                        d.text((cx * Z, y * Z), word, font=font, fill=AMBER if i % 2 else SOFT, anchor="ls")
                    cx += ww
        return y

    write = lambda s, x, y, font, fill: d.text((x * Z, y * Z), s, font=font, fill=fill, anchor="ls")
    if layout == "desktop":
        x, w, size = 382, 480, 26
        top = up + high / 2 - (bio(x, 96, w, size, False) - 48) / 2
        write(f"{P['first_name']} {P['last_name']}", x - 2, top, F("Jacquard24", 72), IVORY)
        write(P["tagline"], x, top + 36, F("IBMPlexMonoRegular", 15), IVORY)
        bio(x, top + 92, w, size)
    else:
        for i, name in enumerate((P["first_name"], P["last_name"])):
            write(name, 250, up + high / 2 - 8 + i * 54, F("Jacquard24", 62), IVORY)
        write(P["tagline"], 28, up + high + 52, F("IBMPlexMonoRegular", 20), IVORY)
        bio(28, up + high + 104, 426, 26)
    return art.resize((W, H), Image.LANCZOS)


def hedwig(im, x, y, scale, flap, lean, front):
    """Draw her, in characters, with her claws at x,y. front: just the claws."""
    (W, H), cw, ch = SIZE[layout_of(im)], 4, 7
    bird = owl(round(flap, 2))[front].rotate(lean, Image.BICUBIC, center=GRIP)
    # crop to the part of her that lands inside the picture, then scale it
    sheet = bird.transform((W // cw * cw + cw, H // ch * ch + ch), Image.AFFINE, (1 / scale, 0, GRIP[0] - x / scale, 0, 1 / scale, GRIP[1] - y / scale), Image.BICUBIC)
    if scale < .6:                # reduce smoothly when she is small
        small = bird.resize((round(OWL * scale),) * 2, Image.LANCZOS)
        sheet = Image.new("RGBA", sheet.size); sheet.paste(small, (round(x - GRIP[0] * scale), round(y - GRIP[1] * scale)))
    if not sheet.getbbox():
        return im
    flat = Image.new("RGB", sheet.size, BG); flat.paste(sheet, (0, 0), sheet)
    drawn = flat if front else asciify(flat, cw, ch, under=.62, gain=1.3, detail=.5)
    im.paste(drawn.crop((0, 0, W, H)), (0, 0), sheet.getchannel("A").crop((0, 0, W, H)))
    return im


def layout_of(im):
    return next(k for k, size in SIZE.items() if size == im.size)


def flight(f, layout):
    """Hedwig swoops in, takes the photograph and brings it closer until it is all you see."""
    W, H = SIZE[layout]
    left, up, wide = PHOTO[layout]
    cx, cy, size = left + wide / 2, up + tall(wide) / 2, .27 if layout == "desktop" else .19
    grip = 12 if layout == "desktop" else 74      # how far below the photograph's top edge she lands
    flap = math.sin(f * 1.5 + .4)
    ease = lambda t: t * t * (3 - 2 * t)
    if f < SWOOP:
        t = ease(min(1, f / (SWOOP - 2)))
        x, y = W * 1.12 + (cx - W * 1.12) * t, H * .1 + (up + grip - H * .1) * t + math.sin(t * math.pi) * H * .22
        im = card(layout).copy()
        return hedwig(hedwig(im, x, y, size * (.62 + .38 * t), flap, 16 * (1 - t), 0), x, y, size * (.62 + .38 * t), flap, 16 * (1 - t), 1)
    t = (f - SWOOP + 1) / CARRY
    full = max(W * 1.16, H / tall(1000) * 1000 * 1.5)       # wide enough for the picture itself to cover everything
    w = wide * (full / wide) ** (t ** 1.5)
    k = ease(t)
    px, py = cx + (W / 2 - cx) * k, cy + (H / 2 + tall(full) * .07 - cy) * k + math.sin(min(1, t * 1.6) * math.pi) * H * .07 - flap * 5 * (1 - t)
    tilt = 3 * (1 - k) + math.sin(t * 9) * 5 * (1 - t)
    slip = grip * max(0, 1 - t * 3)               # her claws slide up to the top edge
    top = py - tall(w) / 2 + slip + w * .03
    im, near = card(layout, False).copy(), size * w / wide
    if slip > 20:                 # still in front of it
        pin(im, px, py, w, tilt)
        im = hedwig(im, px, top, near, flap, tilt, 0)
    else:
        im = hedwig(im, px, top, near, flap, tilt, 0)
        pin(im, px, py, w, tilt)
    return hedwig(im, px, top, near, flap, tilt, 1)


def dissolve(a, b, t, layout):
    """Swap a for b in soft drifting patches of whole characters. t runs 0..1."""
    (W, H), (cw, ch) = SIZE[layout], CELL[layout]
    r = np.random.default_rng(3)
    size = (W // cw, H // ch)
    cloud = np.asarray(Image.fromarray((r.random((7, 9)) * 255).astype("uint8")).resize(size, Image.BICUBIC)) / 255.
    cloud = cloud * .75 + r.random(size[::-1]) * .25
    cloud = cloud.argsort(axis=None).argsort().reshape(cloud.shape) / cloud.size
    mask = Image.fromarray(((cloud < t) * 255).astype("uint8")).resize((size[0] * cw, size[1] * ch), Image.NEAREST)
    out = a.copy(); out.paste(b, (0, 0), mask)
    return out


def render(job):
    """Draw one picture, then save it once for each frame that uses it."""
    kind, f, frames, folder, layout = job
    if kind == "castle":
        im = scene_castle(f, layout)
    elif kind == "train":
        im = scene_train(f, layout)
    elif kind == "clear":
        im = dissolve(scene_train(TRAIN - 1, layout), card(layout), (f + 1) / (CLEAR + 1), layout)
    elif kind == "owl":
        im = flight(f, layout)
    elif kind == "fade":
        im = dissolve(flight(SWOOP + CARRY - 1, layout), scene_castle(0, layout), (f + 1) / (FADE + 1), layout)
    else:
        im = card(layout)
    for i in frames:
        im.save(f"{folder}/{i:04}.png", compress_level=1)


def jobs(folder, layout):
    """Every picture with the frame numbers it fills."""
    out, n = [], 0
    for kind, f, times in ([("card", 0, READ)] + [("owl", f, 1) for f in range(SWOOP + CARRY)] + [("fade", f, 1) for f in range(FADE)]
                           + [("castle", f, 1) for f in range(CASTLE - 1)] + [("castle", CASTLE - 1, HOLD + 1)] + [("train", f, 1) for f in range(TRAIN)]
                           + [("clear", f, 1) for f in range(CLEAR)]):
        out.append((kind, f, list(range(n, n + times)), folder, layout))
        n += times
    return out


def encode(folder, out):
    """Animated WebP: looks the same as a GIF at well under half the size."""
    a = READ + SWOOP + CARRY + FADE; b = a + CASTLE + HOLD + TRAIN        # the quick part runs from a to b
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "100", "-i", f"{folder}/%04d.png",      # 100: times are in hundredths
        "-vf", f"setpts=N*{FRAME}-{FRAME - QUICK}*clip(N-{a}\\,0\\,{b - a})", "-fps_mode", "passthrough",
        "-c:v", "libwebp_anim", "-quality", "50", "-compression_level", "4", "-loop", "0", str(out)], check=True)


def build(layout):
    with tempfile.TemporaryDirectory() as tmp:
        with Pool(10) as pool:
            pool.map(render, jobs(tmp, layout), chunksize=3)
        encode(tmp, ROOT / "assets" / ("hero.webp" if layout == "desktop" else "hero-mobile.webp"))


def describe():
    """Keep the header's description in README.md (for screen readers) in step with profile.json."""
    words = " ".join(P["bio"]).replace("*", "")
    alt = escape(f"{P['first_name']} {P['last_name']}. {P['tagline']}. {words} Beside the words is a photograph of Hermione. Hedwig flies off with it, "
                 "Hogwarts lights up and the Hogwarts Express passes, all drawn in ASCII.")
    readme = ROOT / "README.md"
    old = readme.read_text(encoding="utf-8")
    new = re.sub(r'(<img src="assets/hero\.webp"[^>]*? alt=")[^"]*"', lambda m: m[1] + alt + '"', old)
    if new != old:
        readme.write_text(new, encoding="utf-8")


if __name__ == "__main__":
    args = sys.argv[1:]
    if len(args) == 2:
        with Pool(4) as pool:
            pool.map(render, [(k, f, i[:1], d, l) for k, f, i, d, l in jobs(args[1], args[0]) if (k, f) in (("castle", 14), ("castle", 41), ("train", 20), ("train", 35), ("clear", 4), ("card", 0), ("owl", 5), ("owl", 9), ("owl", 14), ("owl", 19), ("fade", 3))])
    else:
        for layout in args or SIZE:
            build(layout)
        describe()
