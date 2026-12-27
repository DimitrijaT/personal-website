#!/usr/bin/env python3
"""Trains the letter reader on the home page and writes assets/net.bin and assets/net.json.

    pip install jax && python3 src/net/train.py        about two minutes on four cores

Input is synthetic: every capital of the Macedonian alphabet is described below as pen
strokes, then distorted the way a hand would. assets/net.js draws a visitor's strokes with
the same distance formula used in raster(), so both sides see the same kind of image.
"""
import json
import time
from functools import partial
from pathlib import Path

import jax
import jax.numpy as jnp
import numpy as np

OUT = Path(__file__).resolve().parents[2] / "assets"
ABC = "АБВГДЃЕЖЗЅИЈКЛЉМНЊОПРСТЌУФХЦЧЏШ"
SEG = 72  # line segments kept per sample


def arc(cx, cy, rx, ry, a, b, n=11):
    """Points on an ellipse. Degrees, 0 is right and 90 is down."""
    t = np.radians(np.linspace(a, b, n))
    return [(cx + rx * np.cos(x), cy + ry * np.sin(x)) for x in t]


def bowl(x, y0, y1, w):
    """A half-round bowl opening to the left, as in Р and Б."""
    r = (y1 - y0) / 2
    return [(x, y0), (x + w * .45, y0)] + arc(x + w * .45, y0 + r, w * .55, r, -90, 90) + [(x, y1)]


V = lambda x, a=0, b=1: [(x, a), (x, b)]
H = lambda y, a, b: [(a, y), (b, y)]
O = lambda cx=.4, rx=.4: arc(cx, .5, rx, .5, -90, 270, 21)
ACUTE = [(.3, -.14), (.5, -.36)]
S = arc(.36, .26, .32, .26, -30, -200, 9) + [(.36, .5)] + arc(.36, .75, .34, .25, -60, 160, 10)
Z = arc(.32, .26, .32, .26, -150, 80, 10) + arc(.32, .75, .37, .25, -80, 150, 10)

# Every letter has one or more ways of being written; each way is a list of strokes.
LETTERS = {
    "А": [[[(0, 1), (.4, 0), (.8, 1)], H(.64, .15, .65)], [[(0, 1), (.4, 0)], [(.4, 0), (.8, 1)], H(.6, .12, .68)]],
    "Б": [[V(0), H(0, 0, .65), bowl(0, .45, 1, .68)], [[(.65, 0), (0, 0), (0, 1)] + bowl(0, .45, 1, .68)[::-1]]],
    "В": [[V(0), bowl(0, 0, .47, .58), bowl(0, .47, 1, .68)], [V(0), bowl(0, 0, .47, .6) + bowl(0, .47, 1, .66)]],
    "Г": [[[(0, 1), (0, 0), (.62, 0)]], [V(0), H(0, 0, .62)]],
    "Д": [[[(.14, .8), (.26, 0), (.7, 0), (.7, .8)], [(0, 1), (0, .8), (.84, .8), (.84, 1)]],
          [[(.1, .8), (.42, 0), (.74, .8)], [(0, 1), (0, .8), (.84, .8), (.84, 1)]],
          [[(.16, .8), (.2, 0), (.7, 0), (.7, .8)], H(.8, 0, .86), V(0, .8, 1), V(.86, .8, 1)]],
    "Ѓ": [[[(0, 1), (0, 0), (.62, 0)], ACUTE], [V(0), H(0, 0, .62), ACUTE]],
    "Е": [[[(.62, 0), (0, 0), (0, 1), (.62, 1)], H(.48, 0, .52)], [V(0), H(0, 0, .62), H(.5, 0, .54), H(1, 0, .62)],
          [arc(.36, .25, .34, .25, -30, -260, 9) + arc(.36, .75, .38, .25, -100, -330, 9)]],
    "Ж": [[V(.5), [(0, 0), (1, 1)], [(1, 0), (0, 1)]], [V(.5), [(0, 0), (.42, .5), (0, 1)], [(1, 0), (.58, .5), (1, 1)]],
          [V(.5), [(0, 0), (.36, .48), (0, 1)], [(1, 0), (.64, .48), (1, 1)], H(.48, .36, .64)]],
    "З": [[Z], [arc(.32, .26, .32, .26, -150, 90, 10) , arc(.32, .75, .37, .25, -90, 150, 10)]],
    "Ѕ": [[S]],
    "И": [[[(0, 0), (0, 1), (.7, 0), (.7, 1)]], [V(0), [(0, 1), (.7, 0)], V(.7)]],
    "Ј": [[[(.5, 0), (.5, .72)] + arc(.25, .72, .25, .28, 0, 165, 9)], [H(0, .2, .75), [(.5, 0), (.5, .72)] + arc(.25, .72, .25, .28, 0, 165, 9)]],
    "К": [[V(0), [(.66, 0), (0, .55)], [(.2, .4), (.7, 1)]], [V(0), [(.66, 0), (.06, .5), (.7, 1)]]],
    "Л": [[[(0, 1), (.38, 0), (.76, 1)]], [[(0, 1), (.12, .9), (.2, 0), (.72, 0), (.72, 1)]], [[(0, 1), (.22, .0), (.72, 0)], V(.72)]],
    "Љ": [[[(0, 1), (.1, .9), (.18, 0), (.52, 0), (.52, 1)], bowl(.52, .45, 1, .5)], [[(0, 1), (.28, 0), (.54, 0), (.54, 1)] + bowl(.54, .45, 1, .5)[::-1]],
          [[(0, 1), (.28, 0), (.56, 1)], bowl(.5, .5, 1, .5)]],
    "М": [[[(0, 1), (0, 0), (.45, .65), (.9, 0), (.9, 1)]], [[(0, 1), (.12, 0), (.48, .85), (.84, 0), (.96, 1)]]],
    "Н": [[V(0), V(.7), H(.5, 0, .7)], [V(0), H(.48, 0, .7), V(.7)]],
    "Њ": [[V(0), H(.47, 0, .5), V(.5), bowl(.5, .47, 1, .5)], [V(0), H(.45, 0, .5), V(.5) + bowl(.5, .45, 1, .5)[::-1]]],
    "О": [[O()], [O(.36, .36)]],
    "П": [[[(0, 1), (0, 0), (.7, 0), (.7, 1)]], [V(0), H(0, 0, .7), V(.7)]],
    "Р": [[V(0), bowl(0, 0, .52, .64)], [[(0, 1)] + bowl(0, 0, .52, .64)]],
    "С": [[arc(.42, .5, .42, .5, -45, -315, 17)], [arc(.4, .5, .4, .5, -65, -295, 17)]],
    "Т": [[H(0, 0, .8), V(.4)]],
    "Ќ": [[V(0), [(.66, 0), (0, .55)], [(.2, .4), (.7, 1)], ACUTE], [V(0), [(.66, 0), (.06, .5), (.7, 1)], ACUTE]],
    "У": [[[(0, 0), (.36, .58)], [(.72, 0), (.2, 1)]], [[(0, 0), (.38, .6)], [(.74, 0), (.36, .72)] + arc(.18, .74, .2, .26, 30, 130, 6)]],
    "Ф": [[V(.45), arc(.45, .42, .45, .3, -90, 270, 21)], [arc(.45, .42, .45, .28, -90, 270, 21), V(.45, -.05, 1)]],
    "Х": [[[(0, 0), (.75, 1)], [(.75, 0), (0, 1)]]],
    "Ц": [[[(0, 0), (0, .85), (.66, .85)], [(.66, 0), (.66, .85), (.82, .85), (.82, 1.08)]], [[(0, 0), (0, .85), (.84, .85), (.84, 1.08)], V(.68, 0, .85)]],
    "Ч": [[[(0, 0), (0, .38)] + arc(.26, .38, .26, .16, 180, 90, 5) + [(.62, .5)], V(.62)], [[(0, 0), (0, .5), (.62, .5)], V(.62)]],
    "Џ": [[[(0, 0), (0, .86), (.68, .86), (.68, 0)], V(.34, .86, 1.12)], [V(0, 0, .86), H(.86, 0, .68), V(.68, 0, .86), V(.34, .86, 1.12)]],
    "Ш": [[[(0, 0), (0, 1), (.96, 1), (.96, 0)], V(.48)], [V(0), V(.48), V(.96), H(1, 0, .96)]],
}
assert "".join(LETTERS) == ABC


def sample(rng, strokes):
    """One handwritten-looking version of a letter, as SEG segments fitted to a 28 px square."""
    k = rng.uniform(.4, 1.25)
    a, shear, sx = rng.normal(0, .085 * k), rng.normal(.03, .14 * k), rng.uniform(.72, 1.35)
    m = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]]) @ np.array([[sx, -shear], [0, 1]])
    fx, fy, px, py = rng.uniform(1.5, 5, 2).tolist() + rng.uniform(0, 6.3, 2).tolist()
    wob, seg = .022 * k, []
    for s in strokes:
        p = np.array(s, float)
        # Redraw along the length so straight strokes can bend too.
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        n = max(3, min(18, int(d[-1] * 9)))
        u = np.union1d(np.linspace(0, d[-1], n), d[1:-1] if len(p) < 7 else [])
        p = np.c_[np.interp(u, d, p[:, 0]), np.interp(u, d, p[:, 1])]
        c = p.mean(0)
        p = c + (p - c) * rng.normal(1, .055 * k, 2) + rng.normal(0, .026 * k, 2)
        p += rng.normal(0, .02 * k, 2) * np.linspace(-1, 1, len(p))[:, None] * 2
        p += wob * np.c_[np.sin(fx * p[:, 1] * 2 + px), np.sin(fy * p[:, 0] * 2 + py)] + rng.normal(0, .006 * k, p.shape)
        p = p @ m.T
        seg.append(np.c_[p[:-1], p[1:]])
    seg = np.concatenate(seg)[:SEG]
    lo, hi = seg.reshape(-1, 2).min(0), seg.reshape(-1, 2).max(0)
    seg = (seg - np.tile((lo + hi) / 2, 2)) * (20 / max(hi - lo)) + 14
    return np.concatenate([seg, np.full((SEG - len(seg), 4), 99.)]).astype(np.float32), rng.uniform(1.0, 1.45)


def batch(args):
    seed, n = args
    rng = np.random.default_rng(seed)
    y = rng.integers(0, len(ABC), n)
    xs = [sample(rng, LETTERS[ABC[i]][rng.integers(len(LETTERS[ABC[i]]))]) for i in y]
    return np.stack([a for a, _ in xs]), np.array([r for _, r in xs], np.float32), y


PIX = jnp.stack(jnp.meshgrid(jnp.arange(28) + .5, jnp.arange(28) + .5), -1).reshape(-1, 1, 2)


@jax.jit
def raster(seg, r):
    """Ink per pixel: pen radius + 0.5 minus the distance to the nearest stroke, clipped to 0..1."""
    def one(s, r):
        a, b = s[:, :2], s[:, 2:]
        d = b - a
        t = jnp.clip(((PIX - a) * d).sum(-1) / jnp.maximum((d * d).sum(-1), 1e-6), 0, 1)
        q = jnp.sqrt(((a + t[..., None] * d - PIX) ** 2).sum(-1)).min(1)
        return jnp.clip(r + .5 - q, 0, 1).reshape(28, 28)
    return jax.vmap(one)(seg, r)


SHAPES = [("c1", (5, 5, 1, 8)), ("c2", (3, 3, 8, 16)), ("d1", (400, 64)), ("d2", (64, len(ABC)))]


def init(key):
    p = {}
    for (n, s), k in zip(SHAPES, jax.random.split(key, len(SHAPES))):
        p[n + "w"] = jax.random.normal(k, s) * np.sqrt(2 / np.prod(s[:-1]))
        p[n + "b"] = jnp.zeros(s[-1])
    return p


def forward(p, x, key=None):
    conv = lambda x, w, b: jax.nn.relu(jax.lax.conv_general_dilated(x, w, (2, 2), "VALID", dimension_numbers=("NHWC", "HWIO", "NHWC")) + b)
    x = conv(x[..., None], p["c1w"], p["c1b"])
    x = conv(x, p["c2w"], p["c2b"]).reshape(x.shape[0], -1)
    x = jax.nn.relu(x @ p["d1w"] + p["d1b"])
    if key is not None:
        x = x * jax.random.bernoulli(key, .8, x.shape) / .8
    return x @ p["d2w"] + p["d2b"]


def loss(p, x, y, key):
    q = jax.nn.log_softmax(forward(p, x, key))
    return -(.95 * q[jnp.arange(len(y)), y] + .05 * q.mean(1)).mean()


@jax.jit
def step(p, m, v, i, lr, x, y, key):
    g = jax.grad(loss)(p, x, y, key)
    m = jax.tree.map(lambda m, g: .9 * m + .1 * g, m, g)
    v = jax.tree.map(lambda v, g: .999 * v + .001 * g * g, v, g)
    f = lr * jnp.sqrt(1 - .999 ** i) / (1 - .9 ** i)
    return jax.tree.map(lambda p, m, v: p - f * m / (jnp.sqrt(v) + 1e-8), p, m, v), m, v


def main():
    from multiprocessing import get_context
    t0 = time.time()
    with get_context("spawn").Pool(4) as pool:
        parts = pool.map(batch, [(i, 4000) for i in range(32)] + [(9001 + i, 2500) for i in range(2)])
    draw = lambda ps: (np.concatenate([np.asarray(raster(s[i:i + 500], r[i:i + 500])) for s, r, _ in ps for i in range(0, len(s), 500)]), np.concatenate([y for *_, y in ps]))
    (X, Y), (Xt, Yt) = draw(parts[:32]), draw(parts[32:])
    print("data", X.shape, f"{time.time() - t0:.0f}s", flush=True)
    p = init(jax.random.key(3))
    m = v = jax.tree.map(jnp.zeros_like, p)
    rng, key, i, B, EPOCHS = np.random.default_rng(0), jax.random.key(1), 0, 256, 12
    total = EPOCHS * (len(X) // B)
    for ep in range(EPOCHS):
        for idx in rng.permutation(len(X))[:len(X) // B * B].reshape(-1, B):
            i += 1
            key, k = jax.random.split(key)
            p, m, v = step(p, m, v, i, .0025 * (.5 + .5 * np.cos(np.pi * i / total)) + 1e-5, X[idx], Y[idx], k)
        acc = float((forward(p, Xt).argmax(1) == Yt).mean())
        print(ep, f"{acc:.4f} {time.time() - t0:.0f}s", flush=True)

    # One signed byte per weight, one scale per tensor.
    blob, meta, q = b"", [], {}
    for n, s in SHAPES:
        for part in ("w", "b"):
            w = np.asarray(p[n + part])
            scale = float(np.abs(w).max() / 127)
            i8 = np.round(w / scale).astype(np.int8)
            blob += i8.tobytes()
            meta.append([n + part, list(w.shape), scale])
            q[n + part] = jnp.asarray(i8 * scale, jnp.float32)
    out = forward(q, Xt).argmax(1)
    acc = float((out == Yt).mean())
    (OUT / "net.bin").write_bytes(blob)
    # The page uses the first form of each letter when it writes one itself.
    show = {c: [[[round(float(a), 3), round(float(b), 3)] for a, b in s] for s in LETTERS[c][0]] for c in ABC}
    (OUT / "net.json").write_text(json.dumps({"abc": ABC, "accuracy": round(acc, 4), "tensors": meta, "strokes": show}, ensure_ascii=False, separators=(",", ":")))
    print("quantised", round(acc, 4), len(blob), "bytes")
    wrong = {}
    for a, b in zip(Yt, np.asarray(out)):
        if a != b:
            wrong[ABC[a] + "→" + ABC[b]] = wrong.get(ABC[a] + "→" + ABC[b], 0) + 1
    print(sorted(wrong.items(), key=lambda t: -t[1])[:12])


if __name__ == "__main__":
    main()
