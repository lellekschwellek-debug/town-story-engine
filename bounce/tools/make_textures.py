"""Makes the seamless wall/roof textures in assets/textures (own work, CC0): brick, siding, shingle, plaster, planks, cobble.

    python bounce/tools/make_textures.py            # <kind>_col.jpg (light grey-ish, tinted by town_kit.tmat) + _nrm.jpg
"""
import os

import cv2
import numpy as np

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "textures")
N = 1024


def fbm(rng, base=4, octs=6, sx=1, sy=1):
    """Seamless fractal noise 0..1."""
    out, amp, tot = np.zeros((N, N), np.float32), 1.0, 0.0
    for o in range(octs):
        gx, gy = base * sx * 2 ** o, base * sy * 2 ** o
        if max(gx, gy) > N // 2:
            break
        g = rng.random((gy, gx)).astype(np.float32)
        g = np.pad(g, 2, mode="wrap")
        big = cv2.resize(g, (N + 4 * N // gx, N + 4 * N // gy), interpolation=cv2.INTER_CUBIC)
        px, py = 2 * N // gx, 2 * N // gy
        out += amp * big[py:py + N, px:px + N]
        tot += amp
        amp *= 0.55
    out /= tot
    return np.clip((out - out.min()) / (out.max() - out.min()), 0, 1)


def save(kind, col, h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength
    n = np.dstack([-dx, dy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    cv2.imwrite(os.path.join(OUT, kind + "_col.jpg"), (np.clip(col, 0, 1)[..., ::-1] * 255).astype(np.uint8), [1, 90])
    cv2.imwrite(os.path.join(OUT, kind + "_nrm.jpg"), ((n * 0.5 + 0.5)[..., ::-1] * 255).astype(np.uint8), [1, 92])


def cells(rows, cols, shift, gap_x, gap_y, rng, round_=0.0):
    """Rows of rectangular cells: (distance to the cell edge in px clipped 0..1, id noise, u, v)."""
    y, x = np.mgrid[0:N, 0:N].astype(np.float32)
    r = np.floor(y / N * rows).astype(int) % rows
    sh = (r % 2) * shift
    cx = x / N * cols + sh
    c = np.floor(cx).astype(int) % cols
    u, v = cx - np.floor(cx), y / N * rows - np.floor(y / N * rows)
    ex = np.minimum(u, 1 - u) * N / cols - gap_x
    ey = np.minimum(v, 1 - v) * N / rows - gap_y
    idn = rng.random((rows, cols, 3)).astype(np.float32)[r, c]
    return ex, ey, idn, u, v


def main():
    rng = np.random.default_rng(5)
    fine, big = fbm(rng, 16, 6), fbm(rng, 3, 6)
    g = lambda a: np.dstack([a, a, a])  # noqa: E731
    # brick
    wob = (fbm(rng, 24, 4) - 0.5) * 7
    ex, ey, idn, u, v = cells(16, 6, 0.5, 4, 4, rng)
    e = np.clip((np.minimum(ex, ey) + wob) / 7, 0, 1)
    tone = 0.62 + 0.3 * idn[..., 0] + 0.22 * (fine - 0.5) + 0.12 * (big - 0.5)
    c = g(tone) * np.dstack([np.ones_like(tone), 0.93 + 0.1 * idn[..., 1], 0.9 + 0.12 * idn[..., 2]])
    mort = g(0.93 + 0.12 * (fine - 0.5))
    col = c * e[..., None] + mort * (1 - e[..., None])
    save("brick", col, e * (0.75 + 0.35 * fine), 5.0)
    # wooden siding: 8 lapped boards
    y, x = np.mgrid[0:N, 0:N].astype(np.float32) / N
    grain = fbm(rng, 4, 6, 1, 16)
    v = (y * 8) % 1
    bid = rng.random(8)[np.floor(y * 8).astype(int) % 8]
    lap = np.clip(v / 0.07, 0, 1)
    tone = 0.86 + 0.07 * bid + 0.16 * (grain - 0.5) + 0.07 * (big - 0.5)
    tone = tone * (0.45 + 0.55 * lap)
    save("siding", g(tone), v * 0.9 + grain * 0.14 + (lap - 1) * 0.6, 7.0)
    # roof shingles: 10 rows, staggered, each a little darker at the top (under the next row)
    ex, ey, idn, u, v = cells(10, 10, 0.5, 2.5, 0, rng)
    low = np.clip((1 - v) / 0.10, 0, 1)
    side = np.clip(ex / 4, 0, 1)
    tone = (0.6 + 0.32 * idn[..., 0] + 0.2 * (fine - 0.5)) * (0.5 + 0.5 * np.clip(v / 0.3, 0, 1)) * (0.35 + 0.65 * low) * (0.4 + 0.6 * side)
    save("shingle", g(tone) * np.dstack([np.ones_like(tone), 0.95 + 0.08 * idn[..., 1], 0.95 + 0.1 * idn[..., 2]]), v * low * side + 0.2 * fine, 6.0)
    # plaster
    tone = 0.9 + 0.12 * (fine - 0.5) + 0.12 * (big - 0.5)
    save("plaster", g(tone), fine * 0.8 + 0.3 * big, 4.0)
    # planks (doors, fences): 8 vertical boards
    grain = fbm(rng, 4, 6, 14, 1)
    u = (x * 8) % 1
    gapx = np.clip(np.minimum(u, 1 - u) / 0.045, 0, 1)
    bid = rng.random(8)[np.floor(x * 8).astype(int) % 8]
    tone = (0.72 + 0.2 * bid + 0.4 * (grain - 0.5)) * (0.3 + 0.7 * gapx)
    save("planks", g(tone) * np.array([1.0, 0.95, 0.88], np.float32), gapx + 0.3 * grain, 5.0)
    # cobblestones
    pts = np.array([((i + 0.5 * (j % 2) + rng.uniform(-0.22, 0.22)) / 11, (j + rng.uniform(-0.2, 0.2)) / 12) for j in range(12) for i in range(11)], np.float32)
    d1, d2, ix = np.full((N, N), 9.0, np.float32), np.full((N, N), 9.0, np.float32), np.zeros((N, N), int)
    for k, (a, b) in enumerate(pts):
        dx, dy = np.abs(x - a % 1), np.abs(y - b % 1)
        d = np.hypot(np.minimum(dx, 1 - dx), np.minimum(dy, 1 - dy))
        m = d < d1
        d2 = np.where(m, d1, np.minimum(d2, d))
        ix = np.where(m, k, ix)
        d1 = np.where(m, d, d1)
    e = np.clip((d2 - d1) / 0.022, 0, 1)
    tone = (0.62 + 0.3 * rng.random(len(pts))[ix] + 0.2 * (fine - 0.5)) * (0.42 + 0.58 * e)
    save("cobble", g(tone) * np.array([0.98, 0.98, 1.02], np.float32), np.sqrt(e) + 0.15 * fine, 6.0)
    print("textures ->", os.path.abspath(OUT))


if __name__ == "__main__":
    main()
