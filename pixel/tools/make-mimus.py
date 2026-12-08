#!/usr/bin/env python3
"""Mimus come su Auror TV (largo 48), cinque pose (aspetta, muove, dorme, festeggia, saluta), chiaro
e scuro. Parte dal Mimus 2.0 di Auror TV (scripts/auror-mimus-music.py, largo
48) senza ingrandirlo.

Uso: python3 pixel/tools/make-mimus.py <percorso di auror-tv>"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pxscale as P

src = os.path.join(sys.argv[1], 'scripts', 'auror-mimus-music.py')
spec = importlib.util.spec_from_file_location('mm', src)
M = importlib.util.module_from_spec(spec); spec.loader.exec_module(M)

OUT = os.path.join(os.path.dirname(HERE), 'gif')
SPR = os.path.join(os.path.dirname(HERE), 'sprites')
RED = (222, 42, 52)
HEART_BIG = [".XX.XX.", "XXXXXXX", "XXXXXXX", ".XXXXX.", "..XXX..", "...X..."]
HEART_SMALL = [".X.X.", "XXXXX", ".XXX.", "..X.."]
HI = ["X.X.XXX", "X.X..X.", "XXX..X.", "X.X..X.", "X.X.XXX"]


def cells(rows, ox, oy):
    return {(ox + x, oy + y) for y, r in enumerate(rows) for x, c in enumerate(r) if c == 'X'}


def pic(ink_cells, ink, extra=()):
    p = M.Picture()
    p.put(ink_cells, ink)
    for c, col in extra:
        p.put(c, col, gap=True)
    return dict(p.c)


def poses(ink):
    m = M.mimus
    idle = [m('dot'), m('dot', bob=1, legs='crouch', head_dy=1), m('dot'), m('closed'), m('dot'),
            m('dot', head_dy=-1), m('dot'), m('dot', near='out', far='rest')]
    idle_ms = [500, 300, 400, 140, 600, 300, 300, 600]
    run = [dict(p.c) for p in M.sprite_run('', ink)]
    sleep = [dict(p.c) for p in M.sprite_sleep('', ink)]
    party = []
    for i in range(8):
        body, down = M.dancer(i, eye='happy', near='up', far='up', mouth=(i % 2 == 0))
        h = cells(HEART_BIG, 49, -7) if i % 2 == 0 else cells(HEART_SMALL, 50, -6)
        party.append(pic(body, ink, [(h, RED)]))
    hello = []
    for k in range(8):
        bob = -1 if k % 2 else 0
        hello.append(pic(m('dot', bob=bob, legs=M.run_legs(k, bob), near='hold', far='hold', head_dy=1), ink))
    hello.append(pic(m('dot', bob=1, legs='crouch', head_dy=1), ink))
    for i in range(6):
        hello.append(pic(m('dot', mouth=True, near='up' if i % 2 == 0 else 'out', far='rest'), ink,
                         [(cells(HI, 49, -6), M.AMBER)]))
    hello_ms = [100] * 8 + [300] + [260] * 5 + [900]
    return {
        'aspetta': ([pic(f, ink) for f in idle], idle_ms),
        'muove': (run, 100),
        'dorme': (sleep, 700),
        'festeggia': (party, 250),
        'saluta': (hello, hello_ms),
    }


S = 1   # come su Auror TV: largo 48, non ingrandito
widths = {}
for theme, ink in (('chiaro', M.INK_LIGHT), ('scuro', M.INK)):
    for name, (frames, ms) in poses(ink).items():
        scaled, shape = P.scale_frames(frames, S, ink)
        P.save_gif(scaled, shape, os.path.join(OUT, 'mimus-%s-%s.gif' % (name, theme)), ms)
        if theme == 'chiaro':
            widths[name] = P.ink_width(scaled, ink)
            rows = P.sprite_rows(scaled[0][ink])
            extra = '# scale: 48, come Mimus su Auror TV\n'
            open(os.path.join(SPR, 'mimus-%s.txt' % name), 'w').write(
                '# app: Mimus\n# kind: mascot\n# note: Mimus, posa %s, a 48 come il Mimus 2.0 di Auror TV (primo fotogramma; animazione in gif/)\n%s' % (name, extra)
                + '\n'.join(rows) + '\n')
print(widths)
