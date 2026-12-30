"""Plays NewtonCaper in the simulated Newton.

    python3 tests/test_game.py [-p] [folder for pictures]

-p tests NewtonCaper.pkg instead of the source."""
import sys, textwrap, itertools, collections
import newton
from newton import *
if '-p' in sys.argv: sys.argv.remove('-p'); newton.PKG = os.path.join(HERE, '..', 'NewtonCaper.pkg')
PICS = sys.argv[1] if len(sys.argv) > 1 else None
KIND = lambda c: 0 if c < 7 else 1 if c < 14 else 2
RANGE = (range(0, 7), range(7, 14), range(14, 22))
def ok(n): e = getattr(n.ip, 'errors', []); assert not e, e
def send(n, m, *a): return n.ip.send(n.base, m, list(a))
def G(n, k): return n.v('g').get(sym(k))
def stage(n): return str(G(n, 'stage'))
def text(n, k): return n.v('views')[sym(k)][sym('text')]
def shot(n, f):
    if PICS: n.shot('%s/%s.png' % (PICS, f))
def new(n, level, rivals): n.click('New'); n.pick('%s, %d' % (level, rivals)); ok(n)
def plain(x):
    if isinstance(x, Frame): return {str(k): plain(v) for k, v in x.items()}
    return [plain(v) for v in x] if isinstance(x, Arr) else x

# --- the deck, against a second opinion
PLAN = ['...................'] * 4 + ['....ooooooooooo....'] + ['....o....o....o....'] * 3 + ['....ooooooooooo....'] + ['...................'] * 4
DOORS = {0: [(4, 6)], 1: [(4, 4), (6, 4)], 2: [(8, 4), (10, 4)], 3: [(12, 4), (14, 4)], 4: [(14, 6)], 5: [(12, 8), (14, 8)], 6: [(8, 8), (10, 8)], 7: [(4, 8), (6, 8)]}
def distances(src):
    """by relaxation, not by a queue"""
    d = {(x, y): 99 for y, l in enumerate(PLAN) for x, c in enumerate(l) if c == 'o'}
    if src >= 1000:
        for q in DOORS[src - 1000]: d[q] = 1
    else: d[src % 19, src // 19] = 0
    for _ in range(60):
        for x, y in d: d[x, y] = min([d[x, y]] + [d[q] + 1 for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)) if q in d])
    r = {i: min(d[q] for q in v) + 1 for i, v in DOORS.items()}
    if src >= 1000:
        r.pop(src - 1000)
        if src == 1000: r[4] = 1
        if src == 1004: r[0] = 1
    return {**{y * 19 + x: v for (x, y), v in d.items()}, **{247 + i: v for i, v in r.items()}}
n = Newton(seed=1); ok(n); walk = [y * 19 + x for y, l in enumerate(PLAN) for x, c in enumerate(l) if c == 'o']
for s in walk + [1000 + i for i in range(8)]: assert {i: v for i, v in enumerate(send(n, 'Distances', s)) if v is not None} == distances(s), s
for y in range(13):
    for x in range(19):
        p = send(n, 'PlaceAt', x, y); assert (p == y * 19 + x) == (PLAN[y][x] == 'o')
print('deck checked')

# --- whole games by pen
def fair(n):
    o, N = G(n, 'owner'), G(n, 'n'); assert [sum(1 for c in R if o[c] == 5) for R in RANGE] == [1, 1, 1]
    s = [sum(1 for c in o if c == p) for p in range(N)]; assert s == list(G(n, 'size')) and max(s) - min(s) <= 1 and sum(s) == 19
def honest(n):
    """whatever a rival holds for certain is true, and its facts are too"""
    o = G(n, 'owner')
    for r in range(1, G(n, 'n')):
        k = G(n, 'know')[r]
        for c in range(22):
            for q in list(range(G(n, 'n'))) + [5]:
                v = k[c * 6 + q]; assert v in (-1, 0, 1); assert v == 0 or (v == 1) == (o[c] == q), (r, c, q, v)
        for f in G(n, 'facts')[r]: assert any(o[c] == f[0] for c in f[1:])
def notes_true(n):
    o = G(n, 'owner')
    for c in range(22):
        for q in range(G(n, 'n')): m = G(n, 'notes')[c * 5 + q]; assert m == 0 or (m == 2) == (o[c] == q)
def play(n, choose, log=None, limit=4000):
    """a whole game by pen; choose(n) names the cards to ask about, or a charge"""
    rounds = 0; steps = 0
    while stage(n) != 'over':
        s, t = stage(n), G(n, 'turn'); steps += 1; assert steps < limit
        fair(n); honest(n); notes_true(n); ok(n)
        if s == 'pick':
            q = G(n, 'q'); hand = list(send(n, 'Hand')); can = [c for c in hand if c in q[sym('cards')]]; assert len(can) > 1 and t > 0
            wrong = [i for i, c in enumerate(hand) if c not in can]
            if wrong: i = wrong[0]; n.poke('tray', i % 4 * 76 + 9, i // 4 * 28 + 9); assert stage(n) == 'pick'
            i = hand.index(n.rng.choice(can)); n.poke('tray', i % 4 * 76 + 9, i // 4 * 28 + 9); assert stage(n) != 'pick'
        elif t > 0 or s == 'answer':
            if steps % 3: n.run(1200)
            else: n.poke('board', 150, 20)
        elif s == 'roll':
            rounds += 1; c = choose(n, 'charge')
            if c: n.click('Charge'); pick(n, c); n.click('Charge', n.v('gNoteSlip')); assert stage(n) == 'over'; break
            n.click('Roll'); assert 1 <= G(n, 'die') <= 6
        elif s == 'move':
            d = distances(G(n, 'pos')[0]); go = {i: v for i, v in d.items() if 0 < v <= G(n, 'die')}
            far = [i for i, v in d.items() if v > G(n, 'die')]
            if far: poke_at(n, n.rng.choice(far)); assert stage(n) == 'move'
            rooms = [i for i in go if i >= 247]; i = choose(n, 'go', go, d) if steps % 11 else None
            if i is None: n.click('Stay')
            else: poke_at(n, i); assert G(n, 'pos')[0] == (i if i < 247 else i - 247 + 1000)
            assert (stage(n) == 'ask') == (i is not None and i >= 247)
        elif s == 'ask':
            sl = n.v('gNoteSlip'); assert sl
            if steps % 5 == 0: n.click('Close', sl); assert stage(n) == 'ask'; n.click('Ask'); sl = n.v('gNoteSlip')
            n.click('Ask', sl); assert stage(n) == 'ask' and n.v('gNoteSlip')            # nothing picked yet
            place = 14 + G(n, 'pos')[0] - 1000; c = choose(n, 'ask'); pick(n, [21 if place != 21 else 20]); assert n.v('gPicks')[2] == place
            pick(n, c); n.click('Ask', sl); assert stage(n) == 'answer' and list(G(n, 'q')[sym('cards')]) == [c[0], c[1], place] and not n.v('gNoteSlip')
        elif s == 'done':
            e = list(G(n, 'log')[-1]); o = G(n, 'owner'); N = G(n, 'n'); first = next((p for p in range(1, N) if any(o[c] == p for c in e[1:4])), -1)
            assert e[0] == 0 and e[4] == first and (n.v('gPanel') is not None) == (first >= 0)
            if first >= 0: assert o[n.v('gPanel')[0]] == first and G(n, 'notes')[n.v('gPanel')[0] * 5 + first] == 2; assert steps % 4 or [n.poke('board', 9, 9), n.v('gPanel')][1] is None
            n.click('Done')
    fair(n); ok(n); return rounds
def poke_at(n, i):
    if i < 247: x, y = i % 19, i // 19
    else: a = [(1, 6), (4, 1), (9, 1), (14, 1), (17, 6), (14, 11), (9, 11), (4, 11)][i - 247]; x, y = a
    n.poke('board', 1 + x * 16 + 8, 1 + y * 16 + 8)
def pick(n, cards):
    for c in cards:
        k = KIND(c); b = send(n, 'NoteBlock', k); n.slip_tap(n.v('gNoteSlip'), b[0] + 20, b[1] + 14 + (c - RANGE[k][0]) * b[2] + b[2] // 2)

class Sleuth:
    """a player who uses the notebook alone"""
    def left(s, n, k): N = G(n, 'n'); return [c for c in RANGE[k] if all(G(n, 'notes')[c * 5 + p] != 2 for p in range(N))]
    def sure(s, n, k):
        N = G(n, 'n'); L = s.left(n, k); x = [c for c in L if all(G(n, 'notes')[c * 5 + p] == 1 for p in range(N))]; return x or (L if len(L) == 1 else [])
    def __call__(s, n, what, go=None, d=None):
        if what == 'go':                                        # to a place still in doubt, or towards one
            L = [c - 14 + 247 for c in (s.left(n, 2) if not s.sure(n, 2) else RANGE[2])]
            near = [i for i in go if i >= 247 and i in L] or [i for i in go if i >= 247]
            if near: return n.rng.choice(near)
            aim = min((i for i in d if i >= 247), key=lambda i: (i not in L, d[i])); door = min(DOORS[aim - 247], key=lambda q: d[q[1] * 19 + q[0]])
            return min(go, key=lambda i: abs(i % 19 - door[0]) + abs(i // 19 - door[1]))
        if what == 'charge': q = [s.sure(n, k) for k in (0, 1, 2)]; return [x[0] for x in q] if all(q) else None
        return [n.rng.choice(s.sure(n, k) or s.left(n, k)) for k in (0, 1)]
n = Newton(seed=3); wins = collections.Counter(); outs = 0
for q in range(27):
    lv, r = ('Easy', 'Medium', 'Hard')[q % 3], 2 + q // 3 % 3; new(n, lv, r); assert G(n, 'n') == r + 1 and G(n, 'level') == q % 3
    rounds = play(n, Sleuth()); wins[lv, 'you' if G(n, 'winner') == 0 else 'rival' if G(n, 'winner') > 0 else 'wrong'] += 1; wins[lv, 'rounds'] += rounds; outs += sum(1 for x in G(n, 'out') if x)
    w = G(n, 'winner'); assert w >= 0; assert sorted(n.v('gPanel')) == [c for c in range(22) if G(n, 'owner')[c] == 5]
assert sum(n.v('gScore')) == 27; print('27 games by pen:', dict(wins), 'rivals out:', outs)

# --- how strong are they?  Rivals against each other, the player only answers
def idle(n):
    while stage(n) != 'over':
        s, t = stage(n), G(n, 'turn')
        if all(G(n, 'out')[1:]): return None
        if s == 'pick': h = list(send(n, 'Hand')); i = next(i for i, c in enumerate(h) if c in G(n, 'q')[sym('cards')]); n.poke('tray', i % 4 * 76 + 9, i // 4 * 28 + 9)
        elif t == 0 and s == 'roll': n.click('Roll'); n.click('Stay')
        else: n.run(1200)
        honest(n)
    return len(G(n, 'log'))
for lv in ('Easy', 'Medium', 'Hard'):
    got = []
    for q in range(12): new(n, lv, 3); got.append(idle(n))
    print(lv, 'rivals solve it after', sorted(x or 0 for x in got), 'questions')

# --- a rival doesn't peek: the hidden cards dealt otherwise, the same move
for q in range(12):
    new(n, 'Hard', 3)
    while len(G(n, 'log')) < 4 and stage(n) != 'over':
        if stage(n) == 'pick': h = list(send(n, 'Hand')); i = next(i for i, c in enumerate(h) if c in G(n, 'q')[sym('cards')]); n.poke('tray', i % 4 * 76 + 9, i // 4 * 28 + 9)
        elif G(n, 'turn') == 0: n.click('Roll'); n.click('Stay')
        else: n.run(1200)
    if stage(n) == 'over': continue
    r = 1 + q % 3; o0 = list(G(n, 'owner')); got = []
    for z in range(2):
        if z:
            other = [c for c in range(22) if o0[c] != r]; sh = [o0[c] for c in other]; n.rng.shuffle(sh)
            for c, v in zip(other, sh): G(n, 'owner')[c] = v
        n.rng.seed(q); send(n, 'Deduce', r); n.v('g')[sym('die')] = 4; got.append((send(n, 'WhereTo', r), send(n, 'WhatToAsk', r, 0), send(n, 'WhatToAsk', r, 1), plain(send(n, 'Solution', r))))
    for c in range(22): G(n, 'owner')[c] = o0[c]
    assert got[0] == got[1]
print('rivals are honest')

# --- charges: wrong ones, right ones, everybody else out
n = Newton(seed=21); new(n, 'Medium', 2)
def my_turn(n):
    while not (G(n, 'turn') == 0 and stage(n) == 'roll'):
        assert stage(n) != 'over'
        if stage(n) == 'pick': h = list(send(n, 'Hand')); i = next(i for i, c in enumerate(h) if c in G(n, 'q')[sym('cards')]); n.poke('tray', i % 4 * 76 + 9, i // 4 * 28 + 9)
        else: n.run(1200)
my_turn(n); ans = [c for c in range(22) if G(n, 'owner')[c] == 5]; bad = [next(c for c in RANGE[0] if c != ans[0])] + ans[1:]
sc = list(n.v('gScore')); n.click('Charge'); n.click('Charge', n.v('gNoteSlip')); assert stage(n) == 'roll'; pick(n, bad); shot(n, 'charge'); n.click('Charge', n.v('gNoteSlip'))
assert stage(n) == 'over' and G(n, 'winner') == -1 and text(n, 'status') == 'A wrong charge' and n.v('gScore')[3] == sc[3] + 1; n.run(9000); assert stage(n) == 'over'
new(n, 'Medium', 2); my_turn(n); ans = [c for c in range(22) if G(n, 'owner')[c] == 5]; n.v('g')[sym('turn')] = 1; send(n, 'Charge', 1, *bad) if bad != ans else None
assert G(n, 'out')[1] and stage(n) == 'roll' and G(n, 'turn') == 2; send(n, 'Charge', 2, *bad); assert G(n, 'turn') == 0
for _ in range(3): n.click('Roll'); n.click('Stay'); assert G(n, 'turn') == 0 and stage(n) == 'roll'
n.click('Charge'); pick(n, ans); n.click('Charge', n.v('gNoteSlip')); assert G(n, 'winner') == 0 and text(n, 'status') == 'Case solved!'; shot(n, 'over')
# a rival who is out still answers
new(n, 'Easy', 2); my_turn(n); G(n, 'out')[1] = True; mine = lambda p, k: next((c for c in RANGE[k] if G(n, 'owner')[c] == p), None)
a = mine(1, 0); a = 0 if a is None else a; b = mine(1, 1); b = 7 if b is None else b; n.v('g')[sym('pos')][0] = 1002; send(n, 'AskAll', 0, a, b, 16); n.run(1000); assert stage(n) == 'done' and G(n, 'log')[-1][4] == 1; ok(n)

# --- the notebook by pen, prefs, log, help
n = Newton(seed=5); new(n, 'Hard', 4); n.click('Notes'); c = next(c for c in range(22) if G(n, 'owner')[c] != 0); b = send(n, 'NoteBlock', KIND(c)); seen = []
for _ in range(4): n.slip_tap(n.v('gNoteSlip'), b[0] + b[3] + 3 * b[4] + 5, b[1] + 14 + (c - RANGE[KIND(c)][0]) * b[2] + 5); seen.append(G(n, 'notes')[c * 5 + 3])
assert seen == [1, 2, 3, 0]; pick(n, [0, 7, 14]); assert list(n.v('gPicks')) == [None] * 3; n.click('Log', n.v('gNoteSlip')); assert 'Nobody' in n.v('gPageView')[sym('text')]; n.click('OK', n.v('gTextSlip')); n.click('Close', n.v('gNoteSlip')); assert not n.v('gNoteSlip')
info = next(k for k in n.base[sym('kids')] if n.ip.lookup(k, sym('DoInfoHelp'), False)[1])
def fit(t): lines = sum(max(1, len(textwrap.wrap(l, 50))) for l in t.replace('\r', '\n').split('\n')); assert lines <= 16, (lines, t)
n.ip.send(info, 'DoInfoHelp', []); shot(n, 'help')
for i in range(3): fit(n.v('gPageView')[sym('text')]); n.click('Next' if i < 2 else 'OK', n.v('gTextSlip'))
n.ip.send(info, 'DoInfoAbout', []); assert '0.5.1' in n.v('gPageView')[sym('text')]; n.click('OK', n.v('gTextSlip'))
n.ip.send(info, 'DoInfoPrefs', []); shot(n, 'prefs'); n.v('gSoundBox')[sym('viewValue')] = None; n.v('gPassBox')[sym('viewValue')] = None; n.click('OK', n.v('gPrefsSlip')); assert n.v('gSoundOff') and n.v('gPassOff')
k = n.sounds; new(n, 'Hard', 2); play(n, Sleuth()); assert n.sounds == k; o = G(n, 'owner')
assert all(G(n, 'notes')[c * 5 + p] != 1 or any(G(n, 'notes')[c * 5 + z] == 2 for z in range(5)) for c in range(22) for p in (1, 2)), 'passes marked although switched off'
send(n, 'ShowLog'); shot(n, 'log'); assert 'showed' in n.v('gPageView')[sym('text')]
while n.v('gTextSlip'): fit(n.v('gPageView')[sym('text')]); n.click(str(send(n, 'PageButton')), n.v('gTextSlip'))
assert G(n, 'log') and len(G(n, 'log')) <= 60

# --- leaving at any moment and coming back
n = Newton(seed=8); new(n, 'Medium', 3); seen = set(); sl = Sleuth()
for q in range(400):
    s = stage(n)
    if s == 'over': new(n, 'Medium', 3); continue
    if s not in seen or q % 40 == 0:
        seen.add(s); g = plain(n.v('g')); p = n.prefs; n.close(n.base); n.run(9000); ok(n); assert not n.slips
        n = Newton(seed=q, prefs=p); h = plain(n.v('g'))
        assert {k: v for k, v in h.items() if k != 'lines'} == {k: v for k, v in g.items() if k != 'lines'}, s
        s = stage(n)
    if s == 'pick': h = list(send(n, 'Hand')); i = next(i for i, c in enumerate(h) if c in G(n, 'q')[sym('cards')]); shot(n, 'pick'); n.poke('tray', i % 4 * 76 + 9, i // 4 * 28 + 9)
    elif G(n, 'turn') > 0 or s == 'answer': n.run(1200)
    elif s == 'roll': n.click('Roll')
    elif s == 'move': go = [i for i, v in distances(G(n, 'pos')[0]).items() if 0 < v <= G(n, 'die')]; shot(n, 'move') if q > 30 else 0; poke_at(n, max(go))
    elif s == 'ask': n.v('gNoteSlip') or n.click('Ask'); c = sl(n, 'ask'); pick(n, c); shot(n, 'ask'); n.click('Ask', n.v('gNoteSlip'))
    elif s == 'done': shot(n, 'shown'); n.click('Done')
assert seen >= {'roll', 'move', 'ask', 'answer', 'pick', 'done'}, seen; print('leaving and coming back checked in', sorted(seen))
# New in the middle of things
for _ in range(6): new(n, 'Easy', 2); n.run(700)
ok(n)

# --- the clock: how long the slowest step takes
for rate in (100000, 400000):
    n = Newton(seed=9); n.rate = rate; new(n, 'Hard', 4); worst = 0
    for q in range(150):
        if stage(n) == 'over': break
        a = n.ip.steps
        if stage(n) == 'pick': h = list(send(n, 'Hand')); i = next(i for i, c in enumerate(h) if c in G(n, 'q')[sym('cards')]); n.poke('tray', i % 4 * 76 + 9, i // 4 * 28 + 9)
        elif G(n, 'turn') == 0: n.click('Roll'); n.click('Stay')
        else: send(n, 'Step', n.v('gToken'))
        worst = max(worst, n.ip.steps - a)
    print('at %d codes a second the longest step takes %.2f s' % (rate, worst / rate))

# --- nothing overlaps, on any screen
def rect(b): return [b[sym(k)] for k in ('left', 'top', 'right', 'bottom')]
for w, h in ((320, 434), (320, 480), (480, 274), (434, 320), (480, 290)):
    n = Newton(w, h, seed=5); new(n, 'Hard', 4); L = send(n, 'Layout'); q = [rect(b) for b in list(L[sym('btns')]) + [L[sym(k)] for k in ('status', 'board', 'tray', 'message')]]
    q += [[L[sym('infoLeft')], L[sym('bottomTop')], L[sym('infoLeft')] + 18, L[sym('bottomTop')] + 16], [w - 22, h - 24, w - 6, h - 6]]
    for i, a in enumerate(q):
        assert a[0] >= 2 and a[1] >= 2 and a[2] <= w - 2 and a[3] <= h - 2 and a[2] - a[0] >= 16 and a[3] - a[1] >= 13, (w, h, a)
        for b in q[:i]: assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1], (w, h, a, b)
    for r in (2, 3, 4):
        new(n, 'Hard', r); s = rect(send(n, 'NoteBox', sym('slip'))); g = rect(send(n, 'NoteBox', sym('grid'))); assert s[2] <= w - 4 and s[3] <= h - 4 and g[2] <= s[2] and g[3] <= s[3] - 24, (w, h, s, g)
        for k in range(3): b = send(n, 'NoteBlock', k); assert b[0] + b[3] + (r + 1) * b[4] <= g[2] - g[0] and b[1] + 14 + len(RANGE[k]) * b[2] <= g[3] - g[1] and b[3] >= 48, (w, h, r, k, list(b), g)
    my_turn(n); n.click('Roll'); shot(n, 'size%dx%d' % (w, h)); n.click('Notes'); shot(n, 'notes%dx%d' % (w, h)); ok(n)
    assert not getattr(n, 'tight', None), (w, h, n.tight)
print('all good')
