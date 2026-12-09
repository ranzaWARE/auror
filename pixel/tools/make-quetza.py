#!/usr/bin/env python3
"""Quetza a 48, cinque pose (aspetta, muove, dorme, festeggia, saluta), chiaro
e scuro. Parte dal Quetzalcoatlus di Quetza (docs/make-icon.py, largo 54:
ali su, a metà, giù, becco aperto, «HI») e lo porta a 48 togliendo colonne e righe ripetute (pxscale.drop_frames).

Uso: python3 pixel/tools/make-quetza.py <percorso di quetza> <percorso di auror-tv>"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pxscale as P


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


Q = load(os.path.join(sys.argv[1], 'docs', 'make-icon.py'), 'q')
M = load(os.path.join(sys.argv[2], 'scripts', 'auror-mimus-music.py'), 'mm')   # Z, colori

OUT = os.path.join(os.path.dirname(HERE), 'gif')
SPR = os.path.join(os.path.dirname(HERE), 'sprites')
RED, AMBER, LAVENDER = (222, 42, 52), M.AMBER, M.LAVENDER
HEART_BIG = [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]
HEART_SMALL = [".X.X.", "XXXXX", ".XXX.", "..X.."]


def cells(rows, ox, oy):
    return {(ox + x, oy + y) for y, r in enumerate(rows) for x, c in enumerate(r) if c in 'X#'}


WINGS = {w: Q.pose(w) for w in ('up', 'mid', 'down')}
HEAD = {(x, y) for x, y in WINGS['mid'] if 2 <= y <= 10 and x >= 33}
OPEN = (WINGS['mid'] - HEAD) | {(33 + x, 2 + y) for x, y in Q.grid(Q.MOUTH_OPEN)}
HI = Q.grid(Q.HI)


def body(wing='mid', oy=1, closed=False, beak=False):
    b = OPEN if beak else WINGS[wing]
    if beak and wing != 'mid':   # beak open while flapping: that wing, this head
        b = (WINGS[wing] - HEAD) | {(33 + x, 2 + y) for x, y in Q.grid(Q.MOUTH_OPEN)}
    if closed:
        b = b | {Q.EYE}
    return {(x, y + oy) for x, y in b}


def frame(ink, b, extra=()):
    p = M.Picture()
    p.put(b, ink)
    for c, col in extra:
        p.put(c, col, gap=True)
    return dict(p.c)


def poses(ink):
    flap = [('up', 2), ('mid', 1), ('down', 0), ('mid', 1)]
    idle = [frame(ink, body('mid', oy)) for oy in (1, 1, 2, 2)] + [frame(ink, body('mid', 2, closed=True))] + \
           [frame(ink, body('mid', oy)) for oy in (2, 1, 1)]
    run = [frame(ink, body(w, oy)) for w, oy in flap]
    zs = [(M.Z_SMALL, 57, 2), (M.Z_SMALL, 61, -3), (M.Z_BIG, 65, -10)]
    sleep = []
    for i in range(4):
        ex = [(cells(z, x, y - (i % 2)), LAVENDER) for k, (z, x, y) in enumerate(zs) if (i + 4 - k) % 4 < 3]
        sleep.append(frame(ink, body('mid', 1 + (i % 2), closed=True), ex))
    party = []
    for i in range(8):
        w, oy = flap[i % 4]
        h = cells(HEART_BIG, 50, -8) if i % 2 == 0 else cells(HEART_SMALL, 51, -7)
        party.append(frame(ink, body(w, oy, beak=True), [(h, RED)]))
    hello = [frame(ink, body(w, oy)) for w, oy in flap * 2]
    hello += [frame(ink, body('mid', 1, beak=True), [({(48 + x, -6 + y) for x, y in HI}, AMBER)]) for _ in range(6)]
    return {
        'aspetta': (idle, [500, 400, 500, 300, 140, 500, 400, 600]),
        'muove': (run, 110),
        'dorme': (sleep, 700),
        'festeggia': (party, 180),
        'saluta': (hello, [110] * 8 + [260] * 5 + [900]),
    }


widths = {}
for theme, ink in (('chiaro', M.INK_LIGHT), ('scuro', M.INK)):
    for name, (frames, ms) in poses(ink).items():
        scaled, shape = P.drop_frames(frames, ink, 48)
        P.save_gif(scaled, shape, os.path.join(OUT, 'quetza-%s-%s.gif' % (name, theme)), ms)
        if theme == 'chiaro':
            widths[name] = P.ink_width(scaled, ink)
            rows = P.sprite_rows(scaled[0][ink])
            extra = '# scale: come le altre pose di Quetza (in animazione arriva a 48)\n' if len(rows[0]) != 48 else ''
            open(os.path.join(SPR, 'quetza-%s.txt' % name), 'w').write(
                '# app: Quetza\n# kind: mascot\n# note: Quetza, posa %s, a 48 dal Quetzalcoatlus di Quetza (primo fotogramma; animazione in gif/)\n%s' % (name, extra)
                + '\n'.join(rows) + '\n')
print(widths)
