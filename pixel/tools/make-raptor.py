#!/usr/bin/env python3
"""Raptor a 64, cinque pose, chiaro e scuro. Parte dalle GIF della mascotte in
app (backend/public/img/raptor, larga 50, cella 4) e la porta a 64 con pxscale.
saluta = l'ingresso dell'app: corre, frena, ruggisce.

Uso: python3 pixel/tools/make-raptor.py <percorso di raptor>"""
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pxscale as P

SRC = os.path.join(sys.argv[1], 'backend', 'public', 'img', 'raptor')
OUT = os.path.join(os.path.dirname(HERE), 'gif')
SPR = os.path.join(os.path.dirname(HERE), 'sprites')
INK = {'chiaro': (28, 28, 30), 'scuro': (240, 240, 245)}


def read(pose, theme, cell=4):
    im = Image.open(os.path.join(SRC, 'raptor-%s-%s.gif' % (pose, theme)))
    frames, ms = [], []
    for f in range(im.n_frames):
        im.seek(f)
        A = np.array(im.convert('RGBA'))[1::cell, 1::cell]
        frames.append({(x, y): tuple(int(v) for v in A[y, x, :3]) for y, x in zip(*np.where(A[..., 3] > 0))})
        ms.append(im.info.get('duration', 100))
    return frames, ms


POSES = {'aspetta': ['aspetta'], 'muove': ['corre'], 'dorme': ['dorme'], 'festeggia': ['ruggisce'],
         'saluta': ['corre', 'corre', 'frena', 'ruggisce']}
S = 64 / 50
widths = {}
for theme in ('chiaro', 'scuro'):
    ink = INK[theme]
    for name, srcs in POSES.items():
        frames, ms = [], []
        for s in srcs:
            f, m = read(s, theme); frames += f; ms += m
        scaled, shape = P.scale_frames(frames, S, ink)
        P.save_gif(scaled, shape, os.path.join(OUT, 'raptor-%s-%s.gif' % (name, theme)), ms)
        if theme == 'chiaro':
            widths[name] = P.ink_width(scaled, ink)
            extra = '# scale: come le altre pose di Raptor (sdraiato è più corto)\n' if name == 'dorme' else ''
            open(os.path.join(SPR, 'raptor-%s.txt' % name), 'w').write(
                '# app: Raptor\n# kind: mascot\n# note: Raptor, posa %s, a 64 dalla mascotte in app (primo fotogramma; animazione in gif/)\n%s' % (name, extra)
                + '\n'.join(P.sprite_rows(scaled[0][ink])) + '\n')
print(widths)
