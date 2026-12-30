"""Writes the sounds as NewtonScript constants (unsigned 8-bit samples).   python3 tools/make_sounds.py > src/sounds.ns"""
import math, random
RATE = 11013.215; w = 2 * math.pi / RATE; rnd = random.Random(7)
def const(name, v):
    v = bytes(max(0, min(255, int(128 + x))) for x in v); v += b'\x80' * (-len(v) % 4); h = v.hex().upper()
    return ("DefConst('%s, {\n    sndFrameType: 'simpleSound,\n    samples: MakeBinaryFromHex(\n%s, 'samples),\n"
            "    samplingRate: 11013.215,\n    dataType: 1,\n    compressionType: 0\n});\n\n") % (name, '\n'.join('    "%s"' % h[i:i + 96] for i in range(0, len(h), 96)))
def tone(notes, n, amp=90):
    return [amp * min(1, i / 40) * (1 - i / n) ** 1.5 * (math.sin(i * w * f) + .3 * math.sin(i * w * f * 2.76) * (1 - i / n) ** 4) / 1.2 for f in notes for i in range(n)]
def thud(n, f, amp): return [amp * (1 - i / n) ** 2 * math.sin(i * w * f * (1 - .3 * i / n)) for i in range(n)]
def hiss(n, amp):
    out, y = [], 0
    for i in range(n): y += .5 * (rnd.uniform(-1, 1) - y); out.append(amp * math.sin(math.pi * i / n) * y)
    return out
print('// Sounds, made by tools/make_sounds.py\n')
print(const('kNcStepSnd', thud(700, 260, 70)), end='')
print(const('kNcDieSnd', sum((thud(n, f, a) for n, f, a in ((420, 900, 80), (520, 780, 90), (640, 840, 70), (900, 700, 100))), [])), end='')
print(const('kNcCardSnd', hiss(1100, 150)), end='')
print(const('kNcBellSnd', tone((1318.5,), 2600, 70)), end='')
print(const('kNcWinSnd', tone((440, 554.37, 659.26, 880, 1108.7), 1300)), end='')
print(const('kNcLoseSnd', tone((349.23, 311.13, 233.08), 1900)), end='')
