"""Shared helpers for AUROR pixel mascots: scale a sprite to the rule's width
and write GIFs by the rule (cell 8, gap 1 = 1/8, transparent background).

Scaling keeps the drawing rather than resampling it: every solid pixel grows
to its nearest neighbours, while thin details (1-pixel crests, teeth, claws,
fringes — any lit pixel with 3 or fewer lit neighbours) stay one pixel, so
they do not thicken into blobs."""
import numpy as np
from PIL import Image

CELL, GAP = 8, 1


def to_grid(cells):
    """{(x, y): colour} -> (dict of colour -> bool array, origin)."""
    xs = [x for x, _ in cells]; ys = [y for _, y in cells]
    x0, y0 = min(xs), min(ys)
    W, H = max(xs) - x0 + 1, max(ys) - y0 + 1
    layers = {}
    for (x, y), c in cells.items():
        layers.setdefault(c, np.zeros((H, W), bool))[y - y0, x - x0] = True
    return layers, (x0, y0)


def neigh(g):
    p = np.pad(g.astype(int), 1); H, W = g.shape
    return sum(p[1 + dy:1 + dy + H, 1 + dx:1 + dx + W] for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dy or dx)


def scale_mask(m, s, shape):
    H, W = m.shape
    thin = m & (neigh(m) <= 3)
    solid = m & ~thin
    nh, nw = shape
    ys = np.minimum(((np.arange(nh) + 0.5) / s).astype(int), H - 1)
    xs = np.minimum(((np.arange(nw) + 0.5) / s).astype(int), W - 1)
    out = solid[ys][:, xs]
    # A thin pixel stays one pixel thick, but stretches along its line: a
    # horizontal run fills every target column it covers, a vertical one every
    # row, so lines do not break into dots.
    for y, x in zip(*np.where(thin)):
        Y, X = int((y + 0.5) * s), int((x + 0.5) * s)
        horiz = (x > 0 and m[y, x - 1]) or (x + 1 < W and m[y, x + 1])
        vert = (y > 0 and m[y - 1, x]) or (y + 1 < H and m[y + 1, x])
        xs_ = range(int(x * s), max(int(x * s) + 1, int((x + 1) * s))) if horiz else [X]
        ys_ = range(int(y * s), max(int(y * s) + 1, int((y + 1) * s))) if vert else [Y]
        for YY in ys_:
            for XX in xs_:
                if YY < nh and XX < nw:
                    out[YY, XX] = True
    return out


def components(cells):
    cells = set(cells); out = []
    while cells:
        st = [cells.pop()]; comp = set(st)
        while st:
            x, y = st.pop()
            for dx in (-2, -1, 0, 1, 2):
                for dy in (-2, -1, 0, 1, 2):
                    n = (x + dx, y + dy)
                    if n in cells:
                        cells.discard(n); comp.add(n); st.append(n)
        out.append(comp)
    return out


def scale_frames(frames, s, ink=None):
    """frames: list of {(x, y): colour} in one shared coordinate space.
    Only the ink is scaled. Accents (any other colour: Z, hearts, text) are a
    separate layer by the rule: each piece keeps its own pixels and only moves
    to where its corner lands, so letters stay readable."""
    allc = {}
    for f in frames:
        allc.update(f)
    xs = [x for x, _ in allc]; ys = [y for _, y in allc]
    x0, y0 = min(xs), min(ys)
    W, H = max(xs) - x0 + 1, max(ys) - y0 + 1
    shape = (int(np.ceil(H * s)), int(np.ceil(W * s)))
    out = []
    for f in frames:
        layers, acc = {}, {}
        for (x, y), c in f.items():
            if ink is not None and c != ink:
                acc.setdefault(c, set()).add((x - x0, y - y0))
            else:
                layers.setdefault(c, np.zeros((H, W), bool))[y - y0, x - x0] = True
        res = {c: scale_mask(m, s, shape) for c, m in layers.items()}
        for c, pts in acc.items():
            m = res.setdefault(c, np.zeros(shape, bool))
            for comp in components(pts):
                ax, ay = min(x for x, _ in comp), min(y for _, y in comp)
                AX, AY = int(round(ax * s)), int(round(ay * s))
                for x, y in comp:
                    X, Y = AX + x - ax, AY + y - ay
                    if 0 <= Y < shape[0] and 0 <= X < shape[1]:
                        m[Y, X] = True
        out.append(res)
    return out, shape


def ink_width(scaled, ink):
    m = np.zeros_like(next(iter(scaled[0].values())))
    for f in scaled:
        if ink in f:
            m |= f[ink]
    xs = np.where(m.any(0))[0]
    return xs.max() - xs.min() + 1


def save_gif(scaled, shape, path, durations, pad=1):
    H, W = shape
    colours = sorted({c for f in scaled for c in f})
    palette = [0, 0, 0] + [v for c in colours for v in c]
    idx = {c: k + 1 for k, c in enumerate(colours)}
    imgs = []
    for f in scaled:
        im = Image.new('P', ((W + 2 * pad) * CELL, (H + 2 * pad) * CELL), 0)
        im.putpalette(palette + [0] * (768 - len(palette)))
        for c, m in f.items():
            for y, x in zip(*np.where(m)):
                X, Y = (x + pad) * CELL, (y + pad) * CELL
                im.paste(idx[c], (X, Y, X + CELL - GAP, Y + CELL - GAP))
        imgs.append(im)
    if not isinstance(durations, list):
        durations = [durations] * len(imgs)
    imgs[0].save(path, save_all=True, append_images=imgs[1:], duration=durations, loop=0,
                 disposal=2, transparency=0, optimize=False)


def sprite_rows(mask):
    ys, xs = np.where(mask)
    g = mask[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return [''.join('X' if v else '.' for v in r) for r in g]


def shrink(m, w, thr=0.42):
    """Shrink a mask to w pixels wide by area: a target pixel is lit when
    enough of the source it covers is lit. For icons, where the subject
    must fit the 32 grid."""
    H, W = m.shape
    K = 16
    big = Image.fromarray(np.kron(m.astype(np.uint8) * 255, np.ones((K, K), np.uint8)))
    h = max(1, round(H * w / W))
    small = np.array(big.resize((w, h), Image.BOX)) / 255
    return small > thr
