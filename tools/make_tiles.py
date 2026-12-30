#!/usr/bin/env python3
"""Draws the 22 cards as gray pictures for the Newton.

    python3 tools/make_tiles.py [preview.png]      (needs Pillow)

Writes src/tiles.ns: every picture 28 dots wide for the deck and the hand, and
48 for a card on show.  The form is the one Newton OS 2.1 uses for its own gray
icons: 4-bit 'cbits, 0 white to 15 black, after a 16-byte header."""
import math, os, struct, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = 16      # drawn 16 times as large, on 48 by 48
W, L, M, G, B = 0, 3, 6, 10, 15                                                # white to black
class Pen:
    def __init__(s): s.im = Image.new('L', (48 * K, 48 * K), 255); s.d = ImageDraw.Draw(s.im)
    c = staticmethod(lambda v: None if v is None else 255 - v * 17)
    def o(s, x0, y0, x1, y1, f=W, w=1.6): s.d.ellipse([v * K for v in (x0, y0, x1, y1)], s.c(f), 0 if w else None, round(w * K))
    def r(s, x0, y0, x1, y1, f=W, w=1.6, q=0): s.d.rounded_rectangle([v * K for v in (x0, y0, x1, y1)], q * K, s.c(f), 0 if w else None, round(w * K))
    def p(s, pts, f=W, w=1.6):
        q = [(x * K, y * K) for x, y in pts]; s.d.polygon(q, s.c(f))
        if w: s.l(pts + pts[:1], w)
    def l(s, pts, w=1.6, f=B):
        s.d.line([(x * K, y * K) for x, y in pts], s.c(f), round(w * K), 'curve')
        for x, y in pts: s.d.ellipse([(x - w / 2) * K, (y - w / 2) * K, (x + w / 2) * K, (y + w / 2) * K], s.c(f))
    def a(s, x0, y0, x1, y1, a, b, w=1.6, f=B): s.d.arc([v * K for v in (x0, y0, x1, y1)], a, b, s.c(f), round(w * K))
    def pie(s, x0, y0, x1, y1, a, b, f=W, w=1.6): s.d.pieslice([v * K for v in (x0, y0, x1, y1)], a, b, s.c(f), 0 if w else None, round(w * K))
def bust(s, coat, skin=W):
    s.pie(5, 34, 43, 66, 180, 360, coat); s.r(20, 30, 28, 38, skin, 1.4, 2); s.o(13, 11, 35, 36, skin)
def eyes(s, y=22, d=5, r=1.3):
    for x in (24 - d, 24 + d): s.o(x - r, y - r, x + r, y + r, B, 0)
def smile(s, y=25, w=5): s.a(24 - w, y - 3, 24 + w, y + 5, 25, 155, 1.5)

def bram(s):                                    # a flat cap, a beard and soot
    bust(s, G); s.pie(12, 14, 36, 41, 0, 180, B); s.o(19, 25, 29, 31, W, 0); smile(s, 25, 3.5); eyes(s, 21)
    s.pie(9, 5, 39, 27, 180, 360, M); s.p([(9, 15), (25, 15), (22, 19), (6, 19)], B); s.o(31, 23, 34, 26, L, 0)
def odile(s):                                   # a tall bun, earrings, pearls
    s.o(17, 1, 31, 13, B); s.o(11, 8, 37, 34, B); bust(s, L); s.pie(12, 9, 36, 31, 195, 345, B, 0); eyes(s); s.o(21, 26, 27, 31, B, 0)
    for x in (12, 36): s.o(x - 2, 27, x + 2, 32, W, 1.2)
    for i in range(7): x = 15 + i * 3; s.o(x - 1.5, 36 + 3 * math.sin(math.pi * i / 6) - 1, x + 1.5, 39 + 3 * math.sin(math.pi * i / 6) - 1, W, .8)
def fitch(s):                                   # curls, a ruff and three balls
    bust(s, M)
    for i in range(9): t = math.pi * (1 + i / 8); x, y = 24 + 12 * math.cos(t), 21 + 9 * math.sin(t); s.o(x - 3.5, y - 3.5, x + 3.5, y + 3.5, G, 1)
    eyes(s, 23); smile(s, 27)
    for i in range(6): s.o(9 + i * 5, 34, 14.5 + i * 5, 40, W, 1.2)
    for x, y, f in ((8, 9, B), (24, 4, W), (40, 9, M)): s.o(x - 4, y - 4, x + 4, y + 4, f, 1.4)
def ingrid(s):                                  # a straw hat with a leaf, two braids
    for x in (12, 36):
        for i in range(4): s.o(x - 3, 22 + i * 5, x + 3, 28 + i * 5, L, 1.2)
    bust(s, M); eyes(s, 23); smile(s, 26); s.o(3, 11, 45, 20, L); s.pie(13, 2, 35, 27, 180, 360, L); s.r(13, 12, 35, 15.5, B, 0)
    s.p([(27, 13), (31, 4), (38, 2), (37, 9)], W, 1.3); s.l([(28, 12), (36, 4)], 1)
def tobias(s):                                  # bald, side whiskers, an eyeglass on a chain
    bust(s, B); eyes(s); s.a(18, 12, 30, 19, 200, 340, 1)
    for x in (13, 35): s.o(x - 4, 19, x + 4, 32, L, 1.4)
    s.p([(20, 27), (28, 27), (26, 29.5), (22, 29.5)], G, 0); s.o(24.5, 17.5, 33.5, 26.5, None, 1.8); s.l([(33, 24), (36, 32), (33, 41)], 1, W); s.l([(33, 24), (35, 30)], 1)
    s.p([(24, 38), (17, 35), (17, 42)], W, 1); s.p([(24, 38), (31, 35), (31, 42)], W, 1)
def zuri(s):                                    # a wound scarf, round spectacles, a compass
    bust(s, W, M); s.pie(10, 3, 38, 31, 180, 360, W); s.o(28, 1, 39, 11, W)
    for i in range(3): s.a(10 - 4 + i * 4, 5 + i * 2, 40 + i * 3, 30, 185, 290, 1.4)
    s.l([(11, 17), (37, 17)], 2)
    for x in (19, 29): s.o(x - 4.5, 19, x + 4.5, 28, W, 1.6)
    eyes(s, 23.5); s.l([(23, 23), (25, 23)]); s.a(20, 26, 28, 33, 25, 155, 1.5); s.p([(24, 38), (26, 42), (24, 47), (22, 42)], B, 0); s.o(17, 37, 31, 51, None, 1.2)
def pascal(s):                                  # a puffed hat and a great mustache
    bust(s, W); eyes(s, 22)
    s.p([(24, 26), (17, 25), (11, 29), (17, 31), (24, 28.5), (31, 31), (37, 29), (31, 25)], B, 0)
    for x, y, r in ((15, 8, 7), (33, 8, 7), (24, 7, 6.5)): s.o(x - r, y - r, x + r, y + r)
    s.r(13, 9, 35, 18, W); s.r(14, 7, 34, 12, W, 0)
    for y in (39, 44):
        for x in (20, 28): s.o(x - 1.4, y - 1.4, x + 1.4, y + 1.4, B, 0)
def cello(s):
    s.l([(24, 4), (24, 46)], 2); s.o(15, 15, 33, 29, M); s.o(11, 25, 37, 43, M); s.o(16, 17, 32, 40, M, 0)
    s.o(9, 23, 15, 30, W, 0); s.o(33, 23, 39, 30, W, 0); s.a(8, 22, 16, 31, 290, 70); s.a(32, 22, 40, 31, 110, 250)
    s.r(22, 5, 26, 28, B, 0); s.o(21, 1, 27, 7, B); s.r(19, 34, 29, 36, B, 0); s.l([(18, 26), (17, 32)], 1.4); s.l([(30, 26), (31, 32)], 1.4)
def teapot(s):
    s.o(30, 17, 45, 33, None, 3); s.p([(14, 24), (3, 16), (6, 14), (17, 20)], L); s.o(10, 14, 38, 41, L); s.r(16, 39, 32, 43, G)
    s.pie(16, 9, 32, 22, 180, 360, G); s.o(21, 4, 27, 10, B); s.a(14, 18, 30, 38, 150, 230, 2, W)
    for x, y in ((24, 25), (30, 30), (24, 35), (18, 30)): s.o(x - 2, y - 2, x + 2, y + 2, B, 0)
def hatbox(s):
    s.a(12, 1, 36, 26, 180, 360, 2); s.r(8, 18, 40, 43, W); s.o(8, 37, 40, 47, W); s.r(9, 30, 39, 42, W, 0)
    for x in (13, 20, 27, 34): s.r(x, 24, x + 3.5, 44, M, 0)
    s.l([(8, 20), (8, 41)]); s.l([(40, 20), (40, 41)]); s.r(6, 15, 42, 24, G); s.o(6, 9, 42, 20, L); s.p([(24, 15), (15, 11), (15, 19)], B, 0); s.p([(24, 15), (33, 11), (33, 19)], B, 0)
def birdcage(s):
    s.o(20, 1, 28, 9, None, 2); s.pie(9, 7, 39, 43, 180, 360, W); s.r(9, 24, 39, 41, W)
    s.r(10, 22, 38, 27, W, 0)
    for x in (14, 19, 24, 29, 34): s.l([(x, 10 + abs(x - 24) ** 2 * .06), (x, 41)], 1.2)
    s.l([(10, 27), (38, 27)], 1.6); s.r(6, 40, 42, 46, G); s.l([(17, 34), (31, 34)], 2.4)
def globe(s):
    s.r(13, 42, 35, 46, G); s.l([(24, 38), (24, 43)], 3); s.a(6, 1, 42, 41, 300, 130, 2.4); s.o(8, 5, 38, 35, L)
    s.p([(13, 12), (22, 8), (25, 14), (19, 18), (20, 26), (15, 23)], G, 0); s.p([(27, 18), (35, 15), (36, 23), (30, 31), (27, 25)], G, 0)
    s.a(8, 14, 38, 26, 0, 180, 1); s.l([(35, 3), (32, 8)], 2); s.l([(14, 32), (11, 37)], 2)
def loaf(s):
    s.r(4, 17, 44, 40, M, 1.8, 11); s.r(6, 31, 42, 39, L, 0, 4)
    for x in (12, 21, 30): s.p([(x, 28), (x + 7, 19), (x + 9, 21), (x + 3, 30)], W, 1.2)
    for x, y in ((14, 12), (24, 9), (34, 12)): s.a(x - 2, y - 7, x + 2, y - 2, 90, 270, 1.4); s.a(x - 2, y - 2.6, x + 2, y + 2.4, 270, 90, 1.4)
def umbrella(s):
    s.l([(24, 3), (24, 39)], 2.4); s.a(24, 34, 34, 46, 0, 180, 2.4); s.pie(4, 6, 44, 46, 180, 360, G)
    s.p([(17, 26), (24, 6), (31, 26)], L, 1.4)
    for i in range(3): x = 4 + i * 40 / 3; s.pie(x, 21, x + 40 / 3, 31, 180, 360, W, 0); s.a(x, 21, x + 40 / 3, 31, 180, 360)
    s.l([(24, 22), (24, 39)], 2.4)
def bridge(s):                                  # the ship's wheel
    for i in range(8): t = math.pi * i / 4; s.l([(24 + 6 * math.cos(t), 24 + 6 * math.sin(t)), (24 + 21 * math.cos(t), 24 + 21 * math.sin(t))], 3.2)
    s.o(9, 9, 39, 39, None, 5); s.o(11, 11, 37, 37, None, 1.4); s.a(10.5, 10.5, 37.5, 37.5, 0, 360, 1.6, L); s.o(18, 18, 30, 30, M); s.o(22, 22, 26, 26, B, 0)
def archive(s):                                 # rolled plans and a drawer
    for x, y, f in ((8, 8, L), (20, 4, W), (32, 9, M)): s.r(x, y, x + 9, 34, f, 1.6, 3); s.o(x, y - 2, x + 9, y + 5, W); s.o(x + 3, y, x + 6, y + 3, B, 0)
    s.r(4, 25, 44, 44, G); s.r(8, 29, 40, 40, W); s.r(18, 32, 30, 36, B, 0, 2)
def aviary(s):                                  # a bird on a perch
    s.l([(4, 39), (44, 39)], 3); s.p([(15, 28), (3, 36), (6, 28), (12, 22)], G); s.o(11, 13, 35, 35, L); s.o(24, 6, 40, 22, L); s.o(26, 14, 34, 24, L, 0)
    s.p([(39, 11), (47, 14), (39, 17)], B, 0); s.o(31, 11, 34.5, 14.5, B, 0); s.pie(9, 13, 29, 33, 20, 180, G); s.l([(21, 35), (21, 39)], 2); s.l([(26, 34), (26, 39)], 2)
def theater(s):                                 # a stage with its curtains
    s.r(4, 6, 44, 43, W); s.r(4, 37, 44, 44, G)
    s.p([(5, 7), (20, 7), (17, 22), (8, 37), (5, 37)], M); s.p([(43, 7), (28, 7), (31, 22), (40, 37), (43, 37)], M)
    for i in range(4): s.pie(4 + i * 10, 1, 14 + i * 10, 15, 0, 180, B, 1); 
    s.r(3, 4, 45, 8, B); s.o(19, 33, 29, 39, L, 1.2)
def engines(s):                                 # two cogs
    def cog(x, y, r, n, f):
        for i in range(n): t = 2 * math.pi * i / n; s.l([(x, y), (x + (r + 3) * math.cos(t), y + (r + 3) * math.sin(t))], 4.6)
        s.o(x - r, y - r, x + r, y + r, f); s.o(x - r * .4, y - r * .4, x + r * .4, y + r * .4, W)
    cog(17, 19, 12, 10, M); cog(35, 35, 8, 8, L)
def mailroom(s):                                # letters
    s.p([(13, 8), (43, 4), (45, 23), (16, 27)], L); s.r(4, 17, 38, 41, W); s.l([(5, 18), (21, 31), (37, 18)]); s.l([(5, 40), (16, 27)], 1.2); s.l([(37, 40), (26, 27)], 1.2); s.o(17, 26, 25, 34, B, 0)
def loft(s):                                    # needle and sailcloth
    s.p([(9, 40), (15, 8), (40, 34)], L); s.l([(14, 14), (12, 40)], 1); s.l([(15, 9), (26, 37)], 1)
    for i in range(5): s.l([(17 + i * 5, 14 + i * 5), (20.5 + i * 5, 10.5 + i * 5)], 1.8)
    s.l([(43, 5), (28, 45)], 2.6); s.l([(42.3, 7), (41.3, 9.6)], 1, W); s.l([(42, 7), (32, 3), (24, 6), (15, 3), (6, 7)], 1.2)
def baths(s):                                   # a tub with bubbles
    for x, y, r in ((12, 17, 5), (21, 14, 6), (31, 17, 5), (25, 5, 2.6), (35, 8, 3.2)): s.o(x - r, y - r, x + r, y + r, W, 1.3)
    s.pie(5, 1, 43, 42, 0, 180, L); s.r(2, 19, 46, 24, W, 1.6, 2); s.p([(12, 38), (17, 41), (12, 46)], B, 0); s.p([(36, 38), (31, 41), (36, 46)], B, 0)
CARDS = [bram, odile, fitch, ingrid, tobias, zuri, pascal, cello, teapot, hatbox, birdcage, globe, loaf, umbrella, bridge, archive, aviary, theater, engines, mailroom, loft, baths]

def tile(f, S):
    s = Pen(); f(s); im = s.im.resize((S, S), Image.LANCZOS); q = list(im.tobytes())
    return [[max(0, min(15, round((255 - v) / 17 * (1.12 if S < 40 else 1)))) for v in q[i * S:i * S + S]] for i in range(S)]
def pack(l):
    S = len(l); rb = (S + 7) // 8 * 4
    return struct.pack('>IHHhhhh', 0, rb, 0, 0, 0, S, S) + b''.join(bytes(r[i] << 4 | r[i + 1] for i in range(0, S, 2)).ljust(rb, b'\0') for r in l)
def hexs(b): h = b.hex().upper(); return '\n'.join('        "%s"' % h[i:i + 96] for i in range(0, len(h), 96))
T = [tile(f, S) for S in (28, 48) for f in CARDS]
out = ['// Pictures, made by tools/make_tiles.py\n'] + ["DefConst('kNcBox%d, {left: 0, top: 0, right: %d, bottom: %d});" % (S, S, S) for S in (28, 48)] + ['']
for i, l in enumerate(T): out.append("DefConst('kNcPic%d, {\n    bounds: kNcBox%d,\n    colorData: {bitdepth: 4, cbits: MakeBinaryFromHex(\n%s, 'cbits)}});\n" % (i, len(l), hexs(pack(l))))
for n, a in (('Pics', 0), ('Bigs', 22)): out.append("DefConst('kNc%s, [%s]);\n" % (n, ', '.join(('\n    ' if i % 11 == 0 else '') + 'kNcPic%d' % (a + i) for i in range(22))))
open(HERE + '/src/tiles.ns', 'w').write('\n'.join(out))
if len(sys.argv) > 1:
    im = Image.new('L', (11 * 52, 2 * 52 + 2 * 32), 200)
    for i, l in enumerate(T):
        S = len(l); t = Image.new('L', (S, S)); t.putdata([255 - v * 17 for r in l for v in r]); j = i % 22
        im.paste(t, (j % 11 * 52 + 2, 104 + j // 11 * 32 + 2 if S == 28 else j // 11 * 52 + 2))
    im.resize((im.width * 3, im.height * 3), 0).save(sys.argv[1])
print(len(T), 'pictures')
