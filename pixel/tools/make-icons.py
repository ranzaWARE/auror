#!/usr/bin/env python3
"""Icone a 32 di Mimus e Quetza, ricavate dalle loro icone attuali (40 e 54
pixel, a pixel pieni) rimpicciolite per area con pxscale.shrink, poi con
l'occhio rimesso a mano: a quella misura sparisce.

Uso: python3 pixel/tools/make-icons.py"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pxscale as P
SPR = os.path.join(os.path.dirname(HERE), 'sprites')


def load(i):
    rows = [l for l in open(os.path.join(SPR, i + '.txt')).read().split('\n') if l and not l.startswith('#')]
    W = max(map(len, rows))
    return np.array([[c == 'X' for c in r.ljust(W, '.')] for r in rows])


for sid, app, eye in (('mimus', 'Mimus', (26, 1)), ('quetza', 'Quetza', (22, 3))):
    g = P.shrink(load(sid), 32, 0.35)
    g[eye[1], eye[0]] = False
    open(os.path.join(SPR, sid + '-icona.txt'), 'w').write(
        '# app: %s\n# kind: icon\n# note: Icona a 32, dall\'icona attuale di %s (%s)\n' % (app, app, sid)
        + '\n'.join(P.sprite_rows(g)) + '\n')
print('ok')
