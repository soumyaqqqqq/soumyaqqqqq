"""Hedwig in flight, seen from the front, drawn with simple shapes."""
import math, random
from PIL import Image, ImageDraw, ImageFilter

SIZE = 1400                       # canvas; her claws close at GRIP
GRIP = (700, 900)
WHITE, SHADE, LINE, FLECK = (250, 251, 255), (196, 206, 230), (128, 142, 180), (46, 50, 68)


def feather(d, x, y, angle, length, wide, fill, rnd):
    """One long feather from x,y. Angles are in degrees, 0 = right and 90 = up."""
    a = math.radians(angle); c, s = math.cos(a), -math.sin(a)
    at = lambda t, w: (x + c * length * t - s * w * wide, y + s * length * t + c * w * wide)
    d.polygon([at(0, -.35), at(.45, -.5), at(.85, -.46), at(.96, -.25), at(1, 0), at(.96, .25), at(.85, .46), at(.45, .5), at(0, .35)], fill=fill, outline=LINE, width=4)
    for t in (.5, .68, .86):
        if rnd.random() < .8:
            d.line((*at(t, -.28), *at(t + .02, .22)), fill=FLECK, width=9)


def wing(d, side, flap, rnd):
    """flap: 1 fully raised, -1 fully lowered."""
    turn = lambda a: a if side > 0 else 180 - a
    step = lambda p, a, n: (p[0] + side * math.cos(math.radians(a)) * n, p[1] - math.sin(math.radians(a)) * n)
    arm, hand = 12 + 38 * flap, 6 + 52 * flap
    shoulder = (700 + side * 66, 560)
    wrist = step(shoulder, arm, 235)
    for i in range(9):            # long feathers of the hand, tip first
        t = i / 8
        feather(d, *step(wrist, hand, 60 * (1 - t)), turn(hand - 4 - 78 * t), 345 - 105 * t, 62, WHITE if i % 2 else (232, 237, 250), rnd)
    for i in range(8):            # feathers of the arm
        t = i / 7
        feather(d, *step(wrist, arm + 180, 235 * t), turn(arm - 84 - 8 * t), 235 - 20 * t, 66, WHITE if i % 2 else (232, 237, 250), rnd)
    tip = step(wrist, hand, 120)
    for a, b, w in ((shoulder, wrist, 104), (wrist, tip, 78)):
        d.line((*a, *b), fill=WHITE, width=w)
        for p in (a, b):
            d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=WHITE)
    for i in range(16):           # flecks along the top of the wing
        t = rnd.random(); p = (shoulder[0] + (wrist[0] - shoulder[0]) * t, shoulder[1] + (wrist[1] - shoulder[1]) * t + rnd.uniform(-20, 44))
        d.line((*p, p[0] + side * 5, p[1] + 17), fill=FLECK, width=9)


def owl(flap):
    """RGBA drawing of her body, and one of just the claws, which go in front of whatever she carries."""
    im = Image.new("RGBA", (SIZE, SIZE)); d = ImageDraw.Draw(im); rnd = random.Random(4)
    for a in (-122, -110, -98, -58, -70, -82, -90):
        feather(d, 700, 760, a, 225, 66, SHADE, rnd)
    for side in (-1, 1):
        wing(d, side, flap, rnd)
    d.ellipse((588, 480, 812, 850), fill=SHADE)
    d.ellipse((598, 478, 802, 826), fill=WHITE)
    for _ in range(20):
        x, y = rnd.uniform(-70, 70), rnd.uniform(600, 780)
        d.arc((700 + x - 13, y - 13, 700 + x + 13, y + 10), 20, 160, fill=LINE, width=6)
    for side in (-1, 1):          # downy legs
        x = 700 + side * 48
        d.ellipse((x - 38, 770, x + 38, 892), fill=WHITE, outline=SHADE, width=5)
    d.ellipse((586, 330, 814, 556), fill=SHADE)
    d.ellipse((590, 322, 810, 542), fill=WHITE)
    for side in (-1, 1):
        x = 700 + side * 49
        d.ellipse((x - 50, 384, x + 50, 486), fill=(228, 233, 247))
        d.ellipse((x - 33, 402, x + 33, 466), fill=(26, 26, 34))
        d.ellipse((x - 26, 407, x + 26, 461), fill=(255, 186, 30))
        d.ellipse((x - 12, 420, x + 12, 446), fill=(10, 10, 14))
        d.line((x - side * 34, 412, x + side * 44, 388), fill=WHITE, width=16)
    d.polygon([(678, 456), (722, 456), (714, 494), (700, 520), (686, 494)], fill=(24, 24, 32))
    claws = Image.new("RGBA", im.size); c = ImageDraw.Draw(claws)
    for side in (-1, 1):
        for k in (-24, 0, 24):
            x = 700 + side * 48 + k
            c.ellipse((x - 13, 868, x + 13, 912), fill=WHITE, outline=LINE, width=3)
            c.polygon([(x - 9, 900), (x + 9, 900), (x, 936)], fill=(24, 24, 32))
    return im, claws
