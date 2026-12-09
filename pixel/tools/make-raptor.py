#!/usr/bin/env python3
"""Raptor a 48, cinque pose, chiaro e scuro, dai pixel della mascotte in app
(backend/public/img/raptor, larga 50, cella 4). Niente ridimensionamento:
si correggono pochi pixel e si tolgono colonne ripetute del corpo.

Correzioni, una per una approvate da Marco:
  - schiena curva: un arco basso con il punto piu alto sui fianchi
  - coda piu lunga di 3 pixel
  - braccia rifatte: due, piegate, separate da un pixel vuoto
  - artiglio a falce alzato sul piede
  - niente pixel sciolti nella bocca (denti a bocca chiusa, pixel in bocca aperta)
  - 5 colonne ripetute in meno nel corpo, per stare in 48

dorme e una posa nuova: sulla schiena, zampe in aria, la testa dell'app a
bocca aperta capovolta, coda verso l'alto, Z che escono dalla bocca.
saluta = l'ingresso dell'app: corre, frena, ruggisce.

Uso: python3 pixel/tools/make-raptor.py <percorso di raptor>
     python3 pixel/tools/make-raptor.py <percorso di raptor> --app [cartella]
       scrive le GIF nel formato dell'app (di base: backend/public/img/raptor)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pxscale as P

SRC = os.path.join(sys.argv[1], 'backend', 'public', 'img', 'raptor')
OUT = os.path.join(os.path.dirname(HERE), 'gif')
SPR = os.path.join(os.path.dirname(HERE), 'sprites')
INK = {'chiaro': (28, 28, 30), 'scuro': (240, 240, 245)}
PAD = 4
ARM = '''
XXX.XX.......
.XX..XX......
.XX...XXXX...
..XXX..XXXX..
...XXX.X.X.X.
...X.X.......
'''.strip().split('\n')
ARM_AT = (-5, 1)   # rispetto al petto


def read(pose, theme, cell=4):
    im = Image.open(os.path.join(SRC, 'raptor-%s-%s.gif' % (pose, theme)))
    frames, ms = [], []
    for f in range(im.n_frames):
        im.seek(f)
        A = np.array(im.convert('RGBA'))[1::cell, 1::cell]
        frames.append({(x + PAD, y + PAD): tuple(int(v) for v in A[y, x, :3]) for y, x in zip(*np.where(A[..., 3] > 0))})
        ms.append(im.info.get('duration', 100))
    return frames, ms


def runs_of(xs):
    out = []
    for x in sorted(xs):
        if out and x == out[-1][1] + 1:
            out[-1][1] = x
        else:
            out.append([x, x])
    return out


def back_row(pts):
    rows = {}
    for x, y in pts:
        rows.setdefault(y, []).append(x)
    back = min(y for y in rows if max(e - s + 1 for s, e in runs_of(rows[y])) >= 22)
    return back, rows


def chest(pts):
    back, rows = back_row(pts)
    cy = back + 6
    longest = max(runs_of(rows[cy]), key=lambda r: r[1] - r[0])
    return longest[1], cy


def fix(f, ink, mouth_closed=True):
    pts = {p for p, c in f.items() if c == ink}
    xs = [x for x, _ in pts]; ys = [y for _, y in pts]
    # coda: tre pixel in piu sulla punta
    x0 = min(xs); y0 = min(y for x, y in pts if x == x0)
    for dx, dy in [(-1, 0), (-2, 0), (-3, 0), (-1, -1), (-3, -1), (-1, 1)]:
        pts.add((x0 + dx, y0 + dy))
    # schiena curva
    back, rows = back_row(pts)
    bs, be = max(runs_of(rows[back]), key=lambda r: r[1] - r[0])
    L = be - bs
    for x in range(bs + L // 6, be - L // 4):
        pts.add((x, back - 1))
    for x in range(bs + L // 3, bs + L * 3 // 5):
        pts.add((x, back - 2))
    # braccia: via le vecchie, dentro le nuove
    cx, cy = chest(pts)
    ax, ay = cx + ARM_AT[0], cy + ARM_AT[1]
    zone = {(x, y) for x, y in pts if x >= ax + 2 and ay <= y < ay + 7}
    for comp in (P.components(zone) if zone else []):
        if not any(y == ay + 6 for _, y in comp):
            pts -= comp
    for y, row in enumerate(ARM):
        for x, c in enumerate(row):
            if c == 'X':
                pts.add((ax + x, ay + y))
    # artiglio a falce sui piedi
    bot = max(ys)
    for y in range(bot, bot - 6, -1):
        for s, e in runs_of([x for x, yy in pts if yy == y]):
            if e - s >= 4 and not any((x, y + 1) in pts for x in range(s, e + 1)):
                pts.add((s + 3, y - 1)); pts.add((s + 4, y - 2))
    # bocca: niente denti sotto la bocca chiusa, niente pixel solitari dentro
    hx = max(xs) - 8; hy = min(ys) + 12
    for x, y in list(pts):
        if x >= hx and y <= hy and (x, y - 1) in pts and (x - 1, y) not in pts \
                and (x + 1, y) not in pts and (x, y + 1) not in pts:
            pts.discard((x, y))
    for x, y in list(pts):
        if x >= hx and y <= hy and not any((x + dx, y + dy) in pts for dx in (-1, 0, 1) for dy in (-1, 0, 1) if dx or dy):
            pts.discard((x, y))
    g = {p: c for p, c in f.items() if c != ink}
    for p in pts:
        g[p] = ink
    return g


def drop(frames, ink, k):
    """Toglie k colonne del corpo, quelle che ripetono la vicina in tutti i fotogrammi."""
    allp = [p for f in frames for p, c in f.items() if c == ink]
    X0 = min(x for x, _ in allp)
    W = max(x for f in frames for x, _ in f) + 2
    def col(f, i):
        return frozenset(y for (x, y), c in f.items() if c == ink and x == i)
    cost = {i: sum(len(col(f, i) ^ col(f, i + 1)) for f in frames) for i in range(X0 + 10, X0 + 24)}
    got = []
    for i in sorted(cost, key=lambda i: (cost[i], i)):
        if len(got) == k:
            break
        if all(abs(i - j) > 1 for j in got):
            got.append(i)
    keep = [i for i in range(W) if i not in got]
    mp = {o: n for n, o in enumerate(keep)}
    out = []
    for f in frames:
        g = {}
        for (x, y), c in f.items():
            if c == ink and x in mp:
                g[(mp[x], y)] = ink
        acc = {}
        for p, c in f.items():
            if c != ink:
                acc.setdefault(c, set()).add(p)
        for c, ps in acc.items():
            for comp in P.components(ps):
                ax = min(x for x, _ in comp); v = ax
                while v not in mp:
                    v += 1
                for x, y in comp:
                    g[(mp[v] + x - ax, y)] = c
        out.append(g)
    return out


def to_masks(frames):
    xs = [x for f in frames for x, _ in f]; ys = [y for f in frames for _, y in f]
    x0, y0 = min(xs), min(ys); H, W = max(ys) - y0 + 1, max(xs) - x0 + 1
    out = []
    for f in frames:
        d = {}
        for (x, y), c in f.items():
            d.setdefault(c, np.zeros((H, W), bool))[y - y0, x - x0] = True
        out.append(d)
    return out, (H, W)


# ---- dorme: sulla schiena, zampe in aria -----------------------------------

def label(m):
    lab = np.zeros(m.shape, int); n = 0
    for y0, x0 in zip(*np.where(m)):
        if lab[y0, x0]:
            continue
        n += 1; st = [(y0, x0)]; lab[y0, x0] = n
        while st:
            y, x = st.pop()
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    Y, X = y + dy, x + dx
                    if 0 <= Y < m.shape[0] and 0 <= X < m.shape[1] and m[Y, X] and not lab[Y, X]:
                        lab[Y, X] = n; st.append((Y, X))
    return lab, n


def frame_mask(pose, f, theme, cell=4):
    im = Image.open(os.path.join(SRC, 'raptor-%s-%s.gif' % (pose, theme))); im.seek(f)
    A = np.array(im.convert('RGBA'))[1::cell, 1::cell]
    return A, (A[..., 3] > 0) & np.all(A[..., :3] == INK[theme], -1)


def sleeper(theme, b):
    W, H, HEADY = 48, 28, 10
    M = np.zeros((H, W), bool)
    # testa dell'app a bocca aperta (ruggisce), capovolta come il corpo
    _, R = frame_mask('ruggisce', 2, theme)
    for y in range(0, 17):
        for x in range(34, R.shape[1]):
            if R[y, x] and (y <= 12 or x >= 41) and 0 <= x - 2 < W:
                M[HEADY + 16 - y, x - 2] = True
    HEAD = M.copy()
    def ell(bb):
        im = Image.new('1', (W, H), 0); ImageDraw.Draw(im).ellipse(bb, fill=1); M[:] |= np.array(im, bool)
    def poly(p):
        im = Image.new('1', (W, H), 0); ImageDraw.Draw(im).polygon(p, fill=1); M[:] |= np.array(im, bool)
    def line(p, q, w=2):
        (x0, y0), (x1, y1) = p, q; n = max(abs(x1 - x0), abs(y1 - y0))
        for i in range(n + 1):
            x = round(x0 + (x1 - x0) * i / max(n, 1)); y = round(y0 + (y1 - y0) * i / max(n, 1))
            M[y:y + w, x:x + w] = True
    # zampe dell'app (aspetta), ognuna intera, capovolte: piede in aria
    _, S = frame_mask('aspetta', 0, 'chiaro')
    ys, xs = np.where(S); G = S[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()
    for x, y in [(26, 31), (27, 30), (34, 31), (35, 30)]:
        G[y, x] = True                              # artiglio a falce
    lab, n = label(G[20:33])
    def leg(c0, c1, ox, oy):
        sub = np.zeros_like(G[20:33])
        for k in range(1, n + 1):
            yy, xx = np.where(lab == k)
            if c0 <= xx.mean() < c1:
                sub |= (lab == k)
        sub = sub[1:, c0:c1][::-1]
        for y, x in zip(*np.where(sub)):
            M[oy + y, ox + x] = True
    ell((7, 19 - b, 31, 26))                        # corpo: schiena tonda a terra, pancia in alto
    poly([(28, 20), (35, 14), (37, 17), (31, 23)])  # collo
    line((7, 20), (3, 14), 3)                       # coda verso l'alto
    line((3, 14), (1, 8), 2)
    line((1, 8), (0, 6), 1)
    leg(20, 30, 6, 8 - b); line((12, 19 - b), (11, 19 - b), 3)
    leg(27, 38, 14, 5 - b); line((20, 19 - b), (20, 16 - b), 3)
    line((26, 19 - b), (26, 16 - b), 2)             # braccio piegato sul petto
    line((25, 15 - b), (24, 16 - b), 2)
    # niente pixel sciolti (la testa resta com'e)
    Pd = np.pad(M, 1)
    nb = sum(np.roll(np.roll(Pd, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)[1:-1, 1:-1]
    M[(nb <= 1) & M & (np.arange(W)[None, :] < 36)] = False
    leg(20, 30, 6, 8 - b); leg(27, 38, 14, 5 - b)
    M[:, 38:] &= HEAD[:, 38:]
    M |= HEAD
    return M


def dorme(theme):
    ink = INK[theme]
    im = Image.open(os.path.join(SRC, 'raptor-dorme-%s.gif' % theme))
    frames, ms = [], []
    TOP = 20
    for i in range(im.n_frames):
        im.seek(i); A = np.array(im.convert('RGBA'))[1::4, 1::4]
        ms.append(im.info.get('duration', 700))
        acc = {}
        for y, x in zip(*np.where(A[..., 3] > 0)):
            c = tuple(int(v) for v in A[y, x, :3])
            if c != ink:
                acc.setdefault(c, []).append((x, y))
        M = sleeper(theme, i % 2)
        H, W = M.shape
        f = {ink: np.hstack([np.vstack([np.zeros((TOP, W), bool), M]), np.zeros((H + TOP, 8), bool)])}
        for c, pts in acc.items():               # le Z dell'app, sopra la bocca
            mx = min(x for x, _ in pts); my = max(y for _, y in pts)
            Z = np.zeros((H + TOP, W + 8), bool)
            for x, y in pts:
                X, Y = x - mx + 42, y - my + TOP + 1
                if 0 <= Y < H + TOP:
                    Z[Y, X] = True
            f[c] = Z
        frames.append(f)
    allm = np.zeros_like(frames[0][ink])
    for f in frames:
        for m in f.values():
            allm |= m
    y0 = np.where(allm.any(1))[0].min(); x1 = np.where(allm.any(0))[0].max() + 1
    frames = [{c: m[y0:, :x1] for c, m in f.items()} for f in frames]
    return frames, frames[0][ink].shape, ms


def save_app_gif(frames, path, durations, cols, rows, cell=4, gap=1):
    """Formato dell'app Raptor: cella 4 px con 1 px di spazio, tela fissa, sfondo trasparente."""
    colours = sorted({c for f in frames for c in f.values()})
    palette = [0, 0, 0] + [v for c in colours for v in c]
    idx = {c: k + 1 for k, c in enumerate(colours)}
    imgs = []
    for f in frames:
        im = Image.new('P', (cols * cell, rows * cell), 0)
        im.putpalette(palette + [0] * (768 - len(palette)))
        for (x, y), c in f.items():
            if 0 <= x < cols and 0 <= y < rows:
                im.paste(idx[c], (x * cell, y * cell, x * cell + cell - gap, y * cell + cell - gap))
        imgs.append(im)
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=durations, loop=0,
                 disposal=2, transparency=0, optimize=False)


def app_export(dest):
    """GIF per l'app Raptor (backend/public/img/raptor), stessi nomi e stessa tela
    delle originali: 63x38 celle in piedi, 63x27 dorme. Una sola scelta di colonne
    per tutte le pose in piedi, cosi nell'ingresso (corre, frena, ruggisce,
    aspetta) il Raptor non salta di un pixel tra una fase e l'altra."""
    for theme in ('chiaro', 'scuro'):
        ink = INK[theme]
        poses = ['corre', 'frena', 'ruggisce', 'aspetta']
        allf, spans, durs = [], [], []
        for s in poses:
            f, m = read(s, theme)
            spans.append((len(allf), len(allf) + len(f))); durs.append(m)
            allf += [fix(fr, ink) for fr in f]
        allf = drop(allf, ink, 5)
        xs = [x for f in allf for (x, y), c in f.items() if c == ink]
        ys = [y for f in allf for (x, y), c in f.items() if c == ink]
        dx = 1 - min(xs); dy = 36 - max(ys)   # coda a colonna 1, piedi alla riga 36 come prima
        for s, (a, b), m in zip(poses, spans, durs):
            fr = [{(x + dx, y + dy): c for (x, y), c in f.items()} for f in allf[a:b]]
            save_app_gif(fr, os.path.join(dest, 'raptor-%s-%s.gif' % (s, theme)), m, 63, 38)
        # dorme: tela 63x27, schiena a terra sulla riga 25, Z dell'app al loro posto
        im = Image.open(os.path.join(SRC, 'raptor-dorme-%s.gif' % theme))
        fr, ms = [], []
        for i in range(im.n_frames):
            im.seek(i); A = np.array(im.convert('RGBA'))[1::4, 1::4]
            ms.append(im.info.get('duration', 700))
            M = sleeper(theme, i % 2)
            yy, xx = np.where(M)
            ox, oy = 1 - xx.min(), 25 - yy.max()
            g = {(x + ox, y + oy): ink for y, x in zip(yy, xx)}
            for y, x in zip(*np.where(A[..., 3] > 0)):
                c = tuple(int(v) for v in A[y, x, :3])
                if c != ink:
                    g[(x, y)] = c
            fr.append(g)
        save_app_gif(fr, os.path.join(dest, 'raptor-dorme-%s.gif' % theme), ms, 63, 27)
    print('GIF dell\'app scritte in', dest)


if len(sys.argv) > 2 and sys.argv[2] == '--app':
    app_export(sys.argv[3] if len(sys.argv) > 3 else SRC)
    sys.exit(0)


POSES = {'aspetta': ['aspetta'], 'muove': ['corre'], 'festeggia': ['ruggisce'],
         'saluta': ['corre', 'corre', 'frena', 'ruggisce']}
widths = {}
for theme in ('chiaro', 'scuro'):
    ink = INK[theme]
    for name in ('aspetta', 'muove', 'dorme', 'festeggia', 'saluta'):
        if name == 'dorme':
            scaled, shape, ms = dorme(theme)
        else:
            frames, ms = [], []
            for s in POSES[name]:
                f, m = read(s, theme)
                frames += [fix(fr, ink) for fr in f]; ms += m
            scaled, shape = to_masks(drop(frames, ink, 5))
        P.save_gif(scaled, shape, os.path.join(OUT, 'raptor-%s-%s.gif' % (name, theme)), ms)
        if theme == 'chiaro':
            rows = P.sprite_rows(scaled[0][ink])
            widths[name] = len(rows[0])
            extra = '' if len(rows[0]) == 48 else '# scale: come le altre pose di Raptor\n'
            open(os.path.join(SPR, 'raptor-%s.txt' % name), 'w').write(
                "# app: Raptor\n# kind: mascot\n# note: Raptor, posa %s, a 48 dai pixel dell'app (primo fotogramma; animazione in gif/)\n%s" % (name, extra)
                + '\n'.join(rows) + '\n')
print(widths)
