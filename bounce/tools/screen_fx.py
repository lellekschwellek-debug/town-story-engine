"""Screen effects drawn over the finished frames (2D, no re-render): plan.json beats may carry

    "fx": [["flash", "w3", 0.8, "#ffd870"],      white/coloured flash that fades in 0.3 s (strength, colour)
           ["speed", "w2", "w5", 0.8],           comic speed lines around the edge from w2 to w5 (9 = end of the beat)
           ["freeze", "w1", 9],                  time stands still: cold, pale colours
           ["glitch", "w1", "w4"],               broken-screen stripes and colour shift
           ["heat", 0, 9],                       air shimmering above a fire
           ["slash", "w2", 0.3],                 a white sword cut across the screen (seconds)
           ["black", "w2", 0.2],                 eyes closed (seconds)
           ["confetti", "w1", 9]]                colourful confetti

Every frame also gets a soft vignette and a gentle glow of the bright parts.  Use: FX(clip_dir).apply(rgb_float, t)
"""
import json
import os
import re

import cv2
import numpy as np


def _rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


class FX:
    def __init__(self, clip, w=1080, h=1920):
        self.w, self.h, self.ev = w, h, []
        beats = json.load(open(os.path.join(clip, "plan.json"), encoding="utf8"))["beats"]
        tm = json.load(open(os.path.join(clip, "timings.json")))
        T, k = tm["times"], 0
        starts = []
        for b in beats:
            starts.append(k)
            k += len(b["text"].split())
        for i, b in enumerate(beats):
            t0 = 0.0 if i == 0 else T[starts[i]][0]
            t1 = T[starts[i + 1]][0] if i + 1 < len(beats) else tm["duration"]

            def at(v):
                if isinstance(v, (int, float)):
                    return min(t0 + v, t1)
                m = re.match(r"w(\d+)([+-][\d.]+)?$", v)
                return min(T[starts[i] + int(m[1])][0] + float(m[2] or 0), t1)
            for e in b.get("fx", []):
                a = at(e[1])
                if e[0] in ("flash",):
                    self.ev.append((e[0], a, a + 0.32, e[2] if len(e) > 2 else 0.8, e[3] if len(e) > 3 else "#ffffff"))
                elif e[0] in ("slash", "black"):
                    self.ev.append((e[0], a, a + e[2], 1.0, None))
                else:
                    self.ev.append((e[0], a, at(e[2]) if len(e) > 2 else t1, e[3] if len(e) > 3 else 1.0, None))
        y, x = np.mgrid[0:h, 0:w].astype(np.float32)
        self.y, self.x = y, x
        d = np.hypot((x - w / 2) / (w * 0.78), (y - h * 0.47) / (h * 0.66))
        self.vig = (1 - 0.34 * np.clip(d - 0.45, 0, 1) ** 1.6)[..., None]
        self.edge = np.clip(d - 0.42, 0, 1)[..., None]

    def _lines(self, t, s):
        """Speed lines: thin white wedges pointing at the middle, new ones every 2 frames."""
        rng = np.random.default_rng(int(t * 12))
        im = np.zeros((self.h // 2, self.w // 2), np.uint8)
        cx, cy = self.w / 4, self.h * 0.24
        for _ in range(int(46 * s) + 8):
            a = rng.uniform(0, 2 * np.pi)
            r0, wd = rng.uniform(0.66, 1.0), rng.uniform(0.008, 0.03)
            p = [(cx + np.cos(q) * R * self.w * 0.42, cy + np.sin(q) * R * self.h * 0.36) for q, R in ((a, r0), (a - wd, 2.6), (a + wd, 2.6))]
            cv2.fillPoly(im, [np.array(p, np.int32)], int(rng.uniform(110, 230)), cv2.LINE_AA)
        return cv2.resize(im, (self.w, self.h)).astype(np.float32)[..., None] / 255 * min(1, 0.35 + 0.5 * s)

    def apply(self, x, t):
        live = [e for e in self.ev if e[1] - 1e-6 <= t < e[2]]
        kinds = {e[0] for e in live}
        if "heat" in kinds:
            amp = 3.2 * np.clip((self.y / self.h - 0.15) * 1.6, 0.2, 1)
            x = cv2.remap(x, self.x + amp * np.sin(self.y / 23 - t * 9) * np.sin(self.y / 61 + t * 4), self.y + 1.5 * np.sin(self.x / 31 + t * 7), cv2.INTER_LINEAR,
                          borderMode=cv2.BORDER_REFLECT)
        small = cv2.resize(x, (self.w // 6, self.h // 6), interpolation=cv2.INTER_AREA)          # glow of the bright parts
        hot = np.clip(small - 0.72, 0, 1) * 1.5
        glow = cv2.resize(cv2.GaussianBlur(hot, (0, 0), 7), (self.w, self.h))
        x = 1 - (1 - x) * (1 - np.clip(glow * 0.55, 0, 1))
        x = x * self.vig
        for (k, a, b, s, c) in live:
            u = (t - a) / max(1e-6, b - a)
            if k == "freeze":
                g = (x @ np.array([0.3, 0.6, 0.1], np.float32))[..., None]
                m = min(1.0, (t - a) / 0.12)
                cold = (g * 0.62 + x * 0.38) * np.array([0.80, 0.95, 1.16], np.float32)
                x = x * (1 - m) + (cold + self.edge * np.array([0.05, 0.10, 0.18], np.float32)) * m
            elif k == "glitch":
                rng = np.random.default_rng(int(t * 24) // 2)
                sh = int(rng.uniform(5, 16) * (1 if rng.random() < 0.75 else 0))
                y_ = x.copy()
                y_[..., 0], y_[..., 2] = np.roll(x[..., 0], sh, 1), np.roll(x[..., 2], -sh, 1)
                for _ in range(int(rng.integers(2, 7))):
                    y0, hh = int(rng.uniform(0, self.h - 80)), int(rng.uniform(8, 75))
                    y_[y0:y0 + hh] = np.roll(y_[y0:y0 + hh], int(rng.uniform(-90, 90)), 1)
                y_[(np.arange(self.h) // 3) % 2 == 0] *= 0.9
                x = y_
        for (k, a, b, s, c) in live:
            u = (t - a) / max(1e-6, b - a)
            if k == "speed":
                x = 1 - (1 - x) * (1 - self._lines(t, s) * min(1, (b - t) / 0.12 + 0.2))
            elif k == "confetti":
                rng = np.random.default_rng(4)
                x = np.ascontiguousarray(x)
                q = t - a
                for _ in range(130):
                    x0, sp, ph, sz, y0 = rng.uniform(0, self.w), rng.uniform(420, 900), rng.uniform(0, 6.3), rng.uniform(9, 20), rng.uniform(-1500, 700)
                    col = ((1, .35, .4), (1, .85, .25), (.3, .8, 1), (.5, .95, .45), (.85, .5, 1))[int(rng.integers(5))]
                    py = y0 + sp * q
                    if -30 < py < self.h + 30:
                        px = x0 + 45 * np.sin(q * 3 + ph)
                        p = cv2.boxPoints(((px, py), (sz, sz * (0.25 + 0.75 * abs(np.cos(q * 7 + ph)))), np.degrees(ph + q * 3)))
                        cv2.fillPoly(x, [p.astype(np.int32)], col, cv2.LINE_AA)
            elif k == "slash":
                v = min(1, u / 0.3)
                x0, y0, x1, y1 = self.w * 1.1, self.h * 0.10, -self.w * 0.1, self.h * 0.72
                d = np.abs((self.x - x0) * (y1 - y0) - (self.y - y0) * (x1 - x0)) / np.hypot(x1 - x0, y1 - y0)
                w_ = 26 * (1 - max(0, u - 0.3) / 0.7) * np.sin(np.pi * np.clip((x0 - self.x) / (x0 - x1), 0, 1)) + 0.5
                on = ((x0 - self.x) / (x0 - x1) < v).astype(np.float32)
                x = np.clip(x + (np.clip(1.4 - d / w_, 0, 1) + 0.55 * np.exp(-d / 60) * (1 - u))[..., None] * on[..., None] * np.array([1, .95, .72], np.float32), 0, 1)
            elif k == "flash":
                x = x + (_rgb(c) - x) * min(0.92, s) * (1 - u) ** 2
            elif k == "black":
                lid = np.sin(np.pi * min(1, max(0, u))) ** 0.6
                x = x * (np.abs(self.y / self.h - 0.5) < 0.5 * (1 - lid))[..., None]
        return np.clip(x, 0, 1).astype(np.float32)
