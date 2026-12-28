"""Draws img/banner.gif in the style of The Engineering Eggie: python3 banner.py (needs Pillow and ffmpeg)."""
import subprocess, tempfile
from PIL import Image, ImageDraw

W, H, G, N, SCALE = 192, 74, 63, 288, 6  # G: the ground, which is also the network cable
BLACK, WHITE, YOLK, DIM = "#000000", "#ffffff", "#ffb000", "#3d3d3d"
# The day of an egg, in frames. The last one runs into the first.
WOBBLE, SPILL, BREAKS, GO, HITS, FIXES, GRAB, HUNGRY = 22, 34, 38, 54, (66, 73, 80, 87), 98, 108, 111
EAT, DRINK, FULL, COOK, COFFEE, SWAP, SOUP, GONE = 125, 160, 172, 170, 178, 194, 198, 220  # the cook pours the coffee, then the soup
SIPS, PUT, PLAY, MAGIC = (212, 226), 238, 250, 262
HOME, WORK, LUNCH = 76, 96, 54  # where the egg stands
PATH = [(0, HOME), (GO, HOME), (GO + 8, WORK), (HUNGRY, WORK), (EAT, LUNCH), (SWAP + 2, LUNCH), (SWAP + 16, WORK), (PUT + 4, WORK), (PLAY, HOME), (N, HOME)]
MUG = 133, G - 29  # on top of the small server, where no coffee should be
FONT = {
    "B": "11110 10001 10001 11110 10001 10001 11110",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "N": "10001 11001 10101 10101 10011 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
}
EGG = ["..##..", ".#oo#.", "#oooo#", "#oooo#", "#oooo#", "##oo##", ".####."]


def rect(d, x, y, w, h, c):
    d.rectangle((x, y, x + w - 1, y + h - 1), fill=c)


def box(d, x, y, w, h, c=WHITE, t=2):
    rect(d, x, y, w, h, c); rect(d, x + t, y + t, w - 2 * t, h - 2 * t, BLACK)
    for a, b in ((x, y), (x + w - 1, y), (x, y + h - 1), (x + w - 1, y + h - 1)):
        d.point((a, b), fill=BLACK)


def text(d, words, x, y, c):
    for i, ch in enumerate(words):
        for r, row in enumerate(FONT.get(ch, "").split()):
            d.point([(x + i * 6 + k, y + r) for k, bit in enumerate(row) if bit == "1"], fill=c)


def shell(cell=4, t=2):
    """The outline of the avatar with thin walls, and what is inside it."""
    at = lambda chars: {(x * cell + i, y * cell + j) for y, row in enumerate(EGG) for x, ch in enumerate(row) if ch in chars for i in range(cell) for j in range(cell)}
    body, hole, g = at("#o"), at("o"), cell - t
    wide = {(x + i, y + j) for x, y in hole for i in range(-g, g + 1) for j in range(-g, g + 1)}
    edge = {(x, y) for x, y in body if any(q not in body for q in ((x - t, y), (x + t, y), (x, y - t), (x, y + t)))}
    return body, body - wide | edge


BODY, RING = shell()


def egg(d, f):
    (f0, x0), (f1, x1) = next((a, b) for a, b in zip(PATH, PATH[1:]) if a[0] <= f < b[0])
    x, step = round(x0 + (x1 - x0) * (f - f0) / (f1 - f0)), (x1 > x0) - (x1 < x0)
    hop = {BREAKS + 6: 2, BREAKS + 7: 4, BREAKS + 8: 3, BREAKS + 9: 1, FIXES + 4: 2, FIXES + 5: 3, FIXES + 6: 1}
    y = G - 31 - hop.get(f, f // 2 % 2 if step else 0)
    d.point([(x + a, y + b) for a, b in BODY], fill=BLACK); d.point([(x + a, y + b) for a, b in RING], fill=WHITE)
    for k, lx in enumerate((6, 16)):
        lift = 2 if step and (f // 2 + k) % 2 else 0
        rect(d, x + lx, y + 27, 2, 4 - lift, WHITE); rect(d, x + lx - (lx < 9 or step < 0), y + 30 - lift, 3, 1, WHITE)
    eating, sip = EAT + 2 <= f < SWAP, any(a <= f < a + 9 for a in SIPS)
    worried = BREAKS + 5 <= f < FIXES
    look = -1 if step < 0 else 0 if eating or sip else 1
    up = 2 if eating and f < DRINK else 0
    for ex in (6, 16):
        if f % 36 in (28, 29) or sip or DRINK <= f < FULL: rect(d, x + ex + look, y + 13, 2, 1, WHITE)
        else: rect(d, x + ex + look, y + 10, 2, 4, WHITE)
    if worried or eating and f < FULL:
        rect(d, x + 10 + look, y + 16 - up, 4, 1 if GO <= f < FIXES else 3, YOLK)
    else:
        rect(d, x + 9 + look, y + 16, 1, 1, YOLK); rect(d, x + 14 + look, y + 16, 1, 1, YOLK); rect(d, x + 10 + look, y + 17, 4, 1, YOLK)
    if not eating:
        rect(d, x - 2, y + 16, 2, 1, WHITE); rect(d, x - 2, y + 16, 1, 4, WHITE)
    if eating:
        if f < DRINK:
            bowl(d, x + 5, y + 20, broth=True)
            for k in range(3):  # noodles on their way up
                d.point([(x + 10 + k + (f + j) // 2 % 2, y + 17 + j) for j in range(3) if k != 1 or (f + j) % 3], fill=WHITE)
        else:
            bowl(d, x + 5, y + (15 if f < FULL else 20))
    elif f < GO or f >= PLAY:
        rect(d, x + 24, y + 16, 4, 1, WHITE); handheld(d, x + 27, y + 6, f, worried)
    elif sip:
        mug(d, x + 9, y + 14, f, 5 if f < SIPS[1] else 2)
    elif HUNGRY <= f < PUT:
        rect(d, x + 24, y + 16, 3, 1, WHITE); mug(d, x + 27, y + 12, f, 0 if f < EAT + 2 or f > SIPS[1] else 2 if f > SIPS[0] else 5)
    elif GRAB <= f < HUNGRY or PUT <= f < PUT + 4:  # up to the top of the server
        rect(d, x + 24, y + 16, 3, 1, WHITE); rect(d, x + 26, y + 6, 1, 10, WHITE); rect(d, x + 26, y + 6, MUG[0] - x - 26, 1, WHITE)
    elif f >= PUT:
        rect(d, x + 24, y + 16, 2, 1, WHITE); rect(d, x + 25, y + 16, 1, 4, WHITE)
    elif any(h <= f < h + 3 for h in HITS):  # the wrench lands
        rect(d, x + 24, y + 16, 3, 1, WHITE); rect(d, x + 26, y + 15, 5, 2, YOLK); rect(d, x + 30, y + 13, 3, 6, YOLK); rect(d, x + 31, y + 15, 2, 2, BLACK)
        k = min(f - h for h in HITS if h <= f)
        d.point([(x + 32 + a * (k + 1), y + 11 - b * (k + 1)) for a, b in ((0, 1), (-1, 1), (1, 1))] + [(x + 31 - k, y + 21 + k)], fill=YOLK)
    else:
        rect(d, x + 24, y + 16, 3, 1, WHITE); rect(d, x + 26, y + 9, 2, 8, YOLK); rect(d, x + 24, y + 6, 6, 3, YOLK); rect(d, x + 26, y + 6, 2, 2, BLACK)
    if BREAKS + 6 <= f < GO or FIXES + 2 <= f < GRAB:
        bubble(d, x - 2, f < GO)


def steam(d, x, y, f):
    for i in range(2):
        up = (f // 3 + i * 3) % 6
        if up < 5: d.point([(x + i * 3 + (up + k) % 2, y - up - k) for k in range(2)], fill=WHITE if up < 3 else DIM)


def bowl(d, x, y, broth=False):
    for w, h, dx, dy in ((17, 4, -1, -1), (15, 3, 0, 3), (11, 2, 2, 5)):  # keeps it apart from the egg behind it
        rect(d, x + dx, y + dy, w, h, BLACK)
    if broth: rect(d, x + 2, y - 1, 11, 1, YOLK)
    rect(d, x, y, 15, 2, WHITE); rect(d, x + 1, y + 2, 13, 2, WHITE); rect(d, x + 3, y + 4, 9, 2, WHITE); rect(d, x + 5, y + 6, 5, 1, WHITE)


def mug(d, x, y, f, left):
    rect(d, x - 1, y - 1, 11, 10, BLACK); box(d, x, y, 8, 9, t=1); rect(d, x + 1, y, 6, 1, BLACK)
    if left: rect(d, x + 1, y + 8 - left, 6, left, YOLK)
    rect(d, x + 8, y + 2, 2, 1, WHITE); rect(d, x + 9, y + 2, 1, 4, WHITE); rect(d, x + 8, y + 5, 2, 1, WHITE)
    if left > 1: steam(d, x + 2, y - 2, f)


def handheld(d, x, y, f, paused):
    box(d, x, y, 16, 9, t=1); box(d, x, y + 9, 16, 9, t=1)
    if paused:
        rect(d, x + 6, y + 3, 1, 3, WHITE); rect(d, x + 9, y + 3, 1, 3, WHITE)
    else:  # a tiny game: jump over what comes
        step = f % 18
        rect(d, x + 2, y + 6, 12, 1, DIM); rect(d, x + 13 - step * 11 // 17, y + 5, 1, 1, WHITE)
        rect(d, x + 4, y + (2 if 10 <= step <= 15 else 4), 2, 2, YOLK)
    rect(d, x + 2, y + 12, 1, 3, WHITE); rect(d, x + 5, y + 11, 6, 5, YOLK if f // 9 % 2 else DIM); rect(d, x + 13, y + 13, 1, 1, YOLK)


def bubble(d, x, alarm):
    box(d, x, 15, 13, 13, t=1); d.point([(x + 9, 27), (x + 10, 27), (x + 10, 28), (x + 11, 28), (x + 11, 29)], fill=WHITE)
    if alarm:
        rect(d, x + 5, 18, 2, 4, YOLK); rect(d, x + 5, 23, 2, 2, YOLK)
    else:
        for y in (21, 22):
            d.line((x + 3, y, x + 5, y + 2), fill=YOLK); d.line((x + 5, y + 2, x + 9, y - 2), fill=YOLK)


def stall(d, f):
    lit = WHITE if f in (12, 13, 16) else YOLK
    box(d, 5, 10, 45, 16); text(d, "BUN BO", 10, 16, lit)
    d.point([(19, 13), (18, 14)], fill=lit)    # Ú
    d.point([(41, 13), (42, 14)], fill=lit)    # Ò
    rect(d, 7, 26, 2, G - 26, WHITE); rect(d, 46, 26, 2, G - 26, WHITE)
    for i in range(8):
        c = YOLK if i % 2 else WHITE
        rect(d, 4 + i * 6, 28, 6, 5, c); rect(d, 5 + i * 6, 33, 4, 1, c)
    box(d, 3, 49, 49, G - 49); rect(d, 3, 49, 49, 2, WHITE)
    rect(d, 10, 54, 16, 1, WHITE); rect(d, 10, 57, 10, 1, WHITE)
    if COOK < f < GONE: cook(d, f)
    if EAT + 2 <= f < SWAP:
        mug(d, 31, 40, f, max(0, min(5, (f - COFFEE) // 2)))
        return
    bowl(d, 28, 42, broth=not SWAP <= f < SOUP + 6)
    if not SWAP <= f < SOUP + 14:
        d.line((37, 40, 42, 36), fill=WHITE); d.line((39, 40, 44, 37), fill=WHITE); steam(d, 31, 39, f)


def cook(d, f):
    """Comes up from behind the counter, under a conical hat, pours twice and is gone."""
    y = 49 - round(10 * min((f - COOK) / 5, 1, (GONE - f) / 5))
    seen = lambda x, dy, w, h, c: y + dy < 49 and rect(d, x, y + dy, w, min(h, 49 - y - dy), c)
    for dy, half in enumerate((0, 2, 4, 6)): seen(17 - half, dy, 2 * half + 1, 1, WHITE)
    seen(12, 4, 1, 6, WHITE); seen(22, 4, 1, 6, WHITE)
    seen(14, 5, 1, 2, WHITE); seen(19, 5, 1, 2, WHITE); seen(15, 8, 4, 1, YOLK)
    if any(a - 2 <= f < a + 14 for a in (COFFEE, SOUP)):
        d.line((23, 45, 29, 39), fill=WHITE); rect(d, 29, 38, 5, 1, WHITE)
        if any(a <= f < a + 13 for a in (COFFEE, SOUP)): rect(d, 33, 39, 2, 3, YOLK); d.point((33 + f % 2, 39), fill=BLACK)


def coffee(d, f, nudge):
    """The mug on the server: it wobbles, falls over and runs down the front. Later it is back, and full by magic."""
    x, y = MUG[0] + nudge, MUG[1]
    if f < SPILL:
        mug(d, x + (f // 2 % 2 if f >= WOBBLE else 0), y, f, 5)
    elif f < HUNGRY:
        rect(d, x + 1, y + 1, 9, 1, WHITE); rect(d, x + 1, y + 8, 9, 1, WHITE); rect(d, x + 9, y + 1, 1, 8, WHITE)
        rect(d, x + 4, y - 1, 1, 2, WHITE); rect(d, x + 7, y - 1, 1, 2, WHITE); rect(d, x + 4, y - 1, 4, 1, WHITE)
        dry = sum(f >= h for h in HITS) * 5
        if f < FIXES:
            if not dry: rect(d, x, y + 6, 6, 2, YOLK)
            for k, long in enumerate((12, 17, 9, 14)):
                n = min(long, (f - SPILL) * 3 - k * 2) - dry
                if n > 0: rect(d, x - 3 + k * 3, y + 9, 2, n, YOLK)
    elif f >= PUT:
        left = max(0, min(5, (f - MAGIC) // 2))
        mug(d, x, y, f, left)
        if MAGIC - 2 <= f < MAGIC + 14:
            for k, (a, b) in enumerate(((-3, 6), (-2, 0), (3, -4), (10, -2), (12, 5))):
                if (f // 2 + k) % 3 == 0: rect(d, x + a - 1, y + b, 3, 1, YOLK); rect(d, x + a, y + b - 1, 1, 3, YOLK)
                elif (f // 2 + k) % 3 == 1: d.point((x + a, y + b), fill=WHITE)


def boxes(d, f, on):
    c = WHITE if on or f % 4 < 2 and not BREAKS + 6 <= f < HITS[-1] else DIM
    x, y = 129 + any(f == h + 1 for h in HITS), G - 20
    box(d, x, y, 20, 20, c)
    if on:
        for ex in (5, 13): rect(d, x + ex, y + (7 if f % 36 in (9, 10) else 5), 2, 1 if f % 36 in (9, 10) else 4, WHITE)
        rect(d, x + 6, y + 12, 1, 1, YOLK); rect(d, x + 13, y + 12, 1, 1, YOLK); rect(d, x + 7, y + 13, 6, 1, YOLK)
    else:
        for ex in (4, 12):
            d.point([(x + ex + a, y + 5 + b) for a in range(4) for b in range(4) if a == b or a + b == 3], fill=c)
        rect(d, x + 7, y + 13, 6, 1, c)
    x, y = 158, G - 28
    box(d, x, y, 26, 28, c); rect(d, x + 4, y + 23, 18, 1, c)
    for i in range(3):
        box(d, x + 4 + i * 6 + (i > 0), y + 4, 5, 17, c, 1)
        if on and (f // 2 * 7 + i * 5) % 9 > 1: rect(d, x + 6 + i * 6 + (i > 0), y + 17, 1, 2, YOLK)


def frame(f):
    im = Image.new("RGB", (W, H), BLACK); d = ImageDraw.Draw(im)
    broken = BREAKS <= f < FIXES
    rect(d, 0, G, W, 1, WHITE)
    for x in range(0, W + 24, 24):  # packets on the cable; none move while it is broken
        at = min(f, BREAKS) if f < FIXES else f - FIXES + BREAKS
        rect(d, (x + at * 2) % (W + 24) - 12, G, 3, 1, DIM if broken else YOLK)
    stall(d, f); boxes(d, f, not broken); coffee(d, f, any(f == h + 1 for h in HITS))
    egg(d, f)
    return im.resize((W * SCALE, H * SCALE), Image.NEAREST)


with tempfile.TemporaryDirectory() as tmp:
    for f in range(N):
        frame(f).save(f"{tmp}/{f:03}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", "12.5", "-i", f"{tmp}/%03d.png", "-vf",
                    "split[a][b];[a]palettegen=max_colors=8[p];[b][p]paletteuse=dither=none:diff_mode=rectangle", "img/banner.gif"], check=True)
