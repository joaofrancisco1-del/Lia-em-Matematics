#!/usr/bin/env python3
"""
Handcrafted pixel-art 7-zone seamless Bosque scenery (7 x 480x270 = 3360x270),
Batalha sunset Stone Arch backdrop (480x270), Sanctuary Sword Lift cutscene,
and Prologue (3 frames) + Ending (4 frames) illustrated storybook scenes (480x270).

Craft rules enforced:
- Continuous global lighting/road/foliage across all 3360px (ZERO vertical zone seams).
- Ordered 4x4 Bayer dithering for soft atmospheric skies, sunbeams & lamp light cones.
- Sculpted organic pixel-art characters (spiral curls, expressive eyes, real hands/poses).
- 100% opaque pixels on all backgrounds/cutscenes.
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from PIL import Image

from art_characters import C, PixCanvas

IMG_DIR = Path(__file__).resolve().parent.parent / "lia-em-matematics" / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)

# 4x4 Bayer ordered dithering matrix normalized to [0, 1)
BAYER4 = [
    [0 / 16, 8 / 16, 2 / 16, 10 / 16],
    [12 / 16, 4 / 16, 14 / 16, 6 / 16],
    [3 / 16, 11 / 16, 1 / 16, 9 / 16],
    [15 / 16, 7 / 16, 13 / 16, 5 / 16],
]


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def lerp_rgb(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int, int]:
    t = max(0.0, min(1.0, t))
    return (
        int(round(a[0] + (b[0] - a[0]) * t)),
        int(round(a[1] + (b[1] - a[1]) * t)),
        int(round(a[2] + (b[2] - a[2]) * t)),
        255,
    )


def dither_grad_v(c: PixCanvas, x0: int, y0: int, w: int, h: int, stops: list[tuple[int, int, int]]) -> None:
    """Crisp 16-bit ordered-Bayer vertical gradient across curated palette stops."""
    n = len(stops) - 1
    if n <= 0 or h <= 0:
        return
    for dy in range(h):
        y = y0 + dy
        if not (0 <= y < c.h):
            continue
        pos = (dy / max(1, h - 1)) * n
        idx = min(n - 1, int(pos))
        frac = pos - idx
        col_a = stops[idx] + (255,)
        col_b = stops[idx + 1] + (255,)
        row = BAYER4[y & 3]
        for dx in range(w):
            x = x0 + dx
            if 0 <= x < c.w:
                c.px[x, y] = col_b if frac > row[x & 3] else col_a


def blend_p(c: PixCanvas, x: int, y: int, tint: tuple[int, int, int], alpha: float) -> None:
    """Alpha-blend an opaque tint onto an existing pixel (preserves 100% alpha=255)."""
    if 0 <= x < c.w and 0 <= y < c.h:
        r, g, b, a = c.px[x, y]
        if a == 0:
            return
        na = max(0.0, min(1.0, alpha))
        c.px[x, y] = (
            min(255, int(r * (1.0 - na) + tint[0] * na)),
            min(255, int(g * (1.0 - na) + tint[1] * na)),
            min(255, int(b * (1.0 - na) + tint[2] * na)),
            255,
        )


def tint_col(rgba: tuple[int, int, int, int], warmth: float, shade: float = 0.0) -> tuple[int, int, int, int]:
    """Shift grass/earth smoothly from golden morning -> emerald shade -> amber sunset."""
    r, g, b, _ = rgba
    if shade > 0:
        r = int(r * (1 - 0.34 * shade) + 20 * shade)
        g = int(g * (1 - 0.22 * shade) + 48 * shade)
        b = int(b * (1 - 0.14 * shade) + 38 * shade)
    if warmth > 0:
        r = min(255, int(r * (1 - 0.12 * warmth) + 255 * 0.22 * warmth))
        g = min(255, int(g * (1 - 0.14 * warmth) + 150 * 0.14 * warmth))
        b = max(0, int(b * (1 - 0.28 * warmth) + 58 * 0.10 * warmth))
    return (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)), 255)


# ============================================================================
# SEAMLESS GLOBAL BOSQUE FUNCTIONS (x = 0 .. 3359)
# ============================================================================

def bosque_lighting_at(gx: float) -> tuple[float, float]:
    """Continuous smoothstep warmth & shade across all 7 zones -> ZERO vertical seams!"""
    # Waypoints at center of each zone (240, 720, 1200, 1680, 2160, 2640, 3120)
    pts = [
        (0.0, 0.00, 0.00),
        (240.0, 0.00, 0.00),     # Zone 1: bright golden morning
        (720.0, 0.08, 0.00),     # Zone 2: sunlit flower trail
        (1200.0, 0.10, 0.02),    # Zone 3: fresh river meadow
        (1680.0, 0.00, 0.54),    # Zone 4: deep emerald pulsar woods
        (2160.0, 0.16, 0.14),    # Zone 5: mossy stone gate
        (2640.0, 0.26, 0.00),    # Zone 6: golden sanctuary
        (3120.0, 0.80, 0.00),    # Zone 7: amber sunset cliff
        (3400.0, 0.88, 0.00),
    ]
    for i in range(len(pts) - 1):
        x0, w0, s0 = pts[i]
        x1, w1, s1 = pts[i + 1]
        if x0 <= gx <= x1:
            t = smoothstep((gx - x0) / max(1.0, x1 - x0))
            return (w0 + (w1 - w0) * t, s0 + (s1 - s0) * t)
    return (0.88, 0.0)


def bosque_road_cy(gx: float) -> int:
    """Smooth continuous winding dirt road across all 3360px, straightening cleanly at landmarks."""
    amp = 10.0
    # Dampen road curve smoothly around Zone 1 spawn, Zone 3 bridge, Zone 5 altar/gate, Zone 6 pedestal, Zone 7 arch
    for lx, radius in [(120, 140), (1204, 130), (1720, 120), (2280, 160), (2640, 180), (3200, 180)]:
        d = abs(gx - lx)
        if d < radius:
            amp *= smoothstep(d / radius)
    return int(round(150 + math.sin(gx * 0.011) * amp))


def draw_lush_tree(c: PixCanvas, cx: int, cy: int, r: int, warmth: float, shade: float, white_tree: bool = False, species: int = 0) -> None:
    """6 distinct pixel-art tree species (Oak, Spruce Pine, Golden Birch, Apple Blossom, Weeping Willow, Sacred White Blossom)."""
    if white_tree:
        species = 5

    # Ground shadow
    c.ellipse(cx + 1, cy + r + 5, int(r * 0.78), 5, tint_col(C["N0"], warmth, min(1.0, shade + 0.25)))

    if species == 1:
        # SPECIES 1: PINHEIRO DO BOSQUE (layered evergreen spruce with deep teal-pine tiers!)
        c.rect(cx - 4, cy + r - 5, 8, 11, "C0"); c.rect(cx - 3, cy + r - 5, 6, 10, "C1"); c.rect(cx - 2, cy + r - 5, 2, 9, "C2")
        p0 = tint_col((22, 54, 42, 255), warmth, shade)
        p1 = tint_col((42, 96, 64, 255), warmth, shade)
        p2 = tint_col((76, 146, 86, 255), warmth, shade)
        p3 = tint_col((132, 192, 106, 255), warmth, shade)
        tiers = [
            (cy + r - 6, int(r * 0.96), int(r * 0.62)),
            (cy + r - int(r * 0.65), int(r * 0.78), int(r * 0.56)),
            (cy + r - int(r * 1.18), int(r * 0.56), int(r * 0.52)),
        ]
        for base_y, half_w, th in tiers:
            for row in range(th):
                frac = row / max(1, th)
                hw = max(1, int(half_w * (1.0 - frac * 0.85)))
                y = base_y - row
                c.rect(cx - hw - 1, y, hw * 2 + 3, 1, p0)
                c.rect(cx - hw, y, hw * 2 + 1, 1, p1)
                if hw > 2:
                    c.rect(cx - hw + 1, y, max(2, int(hw * 1.2)), 1, p2)
                if hw > 4 and row > th // 3:
                    c.rect(cx - hw + 2, y, max(2, hw // 2), 1, p3)
            # Jagged evergreen bough tips along bottom of tier
            for bx in range(cx - half_w + 2, cx + half_w - 1, 5):
                c.rect(bx, base_y + 1, 3, 2, p0); c.p(bx + 1, base_y + 1, p1)
        return

    if species == 2:
        # SPECIES 2: BÉTULA DOURADA (slender pale white-cream bark trunk with dark stripes + airy sunlit golden-lime foliage!)
        c.rect(cx - 3, cy + r - 8, 6, 14, "C0")
        c.rect(cx - 2, cy + r - 8, 4, 13, "W1")
        c.rect(cx - 2, cy + r - 8, 2, 12, "W2")
        for by in range(cy + r - 6, cy + r + 4, 3):
            c.rect(cx - 2 + (by % 2), by, 2, 1, "K0")
        b0 = tint_col((54, 92, 32, 255), warmth, shade)
        b1 = tint_col((112, 158, 44, 255), warmth, shade)
        b2 = tint_col((176, 206, 66, 255), warmth, shade)
        b3 = tint_col((236, 232, 118, 255), warmth, shade)
        lobes = [
            (0, -2, int(r * 0.72), int(r * 0.86)),
            (-int(r * 0.45), 2, int(r * 0.46), int(r * 0.52)),
            (int(r * 0.45), 1, int(r * 0.46), int(r * 0.52)),
            (-int(r * 0.25), -int(r * 0.55), int(r * 0.42), int(r * 0.44)),
            (int(r * 0.28), -int(r * 0.48), int(r * 0.38), int(r * 0.40)),
        ]
        for dx, dy, rx, ry in lobes:
            c.ellipse(cx + dx, cy + dy, rx + 1.5, ry + 1.5, b0)
        for dx, dy, rx, ry in lobes:
            c.ellipse(cx + dx, cy + dy, rx, ry, b1)
        for dx, dy, rx, ry in lobes:
            c.ellipse(cx + dx - 2, cy + dy - 2, max(2, int(rx * 0.75)), max(2, int(ry * 0.72)), b2)
        c.ellipse(cx - int(r * 0.22), cy - int(r * 0.48), max(2, int(r * 0.32)), max(2, int(r * 0.28)), b3)
        c.ellipse(cx + int(r * 0.20), cy - int(r * 0.30), max(2, int(r * 0.24)), max(2, int(r * 0.22)), b3)
        return

    if species == 4:
        # SPECIES 4: SALGUEIRO DO RIACHO (graceful drooping weeping willow with long hanging teal-emerald leaf curtains!)
        c.rect(cx - 5, cy + r - 8, 10, 14, "C0"); c.rect(cx - 4, cy + r - 8, 8, 13, "C1"); c.rect(cx - 3, cy + r - 7, 3, 11, "C2")
        w0 = tint_col((28, 72, 54, 255), warmth, shade)
        w1 = tint_col((58, 128, 86, 255), warmth, shade)
        w2 = tint_col((104, 178, 114, 255), warmth, shade)
        w3 = tint_col((162, 218, 142, 255), warmth, shade)
        c.ellipse(cx, cy - 2, int(r * 0.92), int(r * 0.72), w0)
        c.ellipse(cx, cy - 2, int(r * 0.84), int(r * 0.64), w1)
        c.ellipse(cx - 3, cy - 5, int(r * 0.66), int(r * 0.48), w2)
        c.ellipse(cx - 5, cy - 8, int(r * 0.38), int(r * 0.28), w3)
        # Long trailing weeping curtains hanging down!
        for dx in range(-int(r * 0.78), int(r * 0.80), 4):
            hang = int(r * 0.92 - abs(dx) * 0.25)
            c.rect(cx + dx, cy - 2, 3, hang, w0)
            c.rect(cx + dx, cy - 2, 2, max(2, hang - 2), w2 if dx < 4 else w1)
            if dx < 0:
                c.rect(cx + dx, cy - 2, 1, max(2, hang // 2), w3)
        return

    # SPECIES 0 (Carvalho Antigo), SPECIES 3 (Macieira / Árvore Florida), SPECIES 5 (Árvore Branca Sagrada)
    c.rect(cx - 5, cy + r - 6, 10, 12, "C0")
    c.rect(cx - 4, cy + r - 6, 8, 11, "C1")
    c.rect(cx - 3, cy + r - 6, 4, 10, "C2")
    c.rect(cx - 3, cy + r - 5, 2, 8, "C3")
    c.rect(cx - 6, cy + r + 3, 3, 3, "C0"); c.p(cx - 5, cy + r + 4, "C2")
    c.rect(cx + 4, cy + r + 3, 3, 3, "C0"); c.p(cx + 5, cy + r + 4, "C1")

    if species == 5:
        d0 = (98, 122, 152, 255)
        d1 = (164, 192, 218, 255)
        d2 = (224, 238, 248, 255)
        d3 = (255, 253, 248, 255)
    elif species == 3:
        # Warm lush orchard green for flowering/fruit tree
        d0 = tint_col((32, 74, 42, 255), warmth, shade)
        d1 = tint_col((68, 134, 58, 255), warmth, shade)
        d2 = tint_col((114, 178, 76, 255), warmth, shade)
        d3 = tint_col((164, 214, 102, 255), warmth, shade)
    else:
        d0 = tint_col(C["N0"], warmth, shade)
        d1 = tint_col(C["N1"], warmth, shade)
        d2 = tint_col(C["N2"], warmth, shade)
        d3 = tint_col(C["N3"], warmth, shade)

    lobes = [
        (0, 1, int(r * 0.96), int(r * 0.78)),
        (-int(r * 0.56), 5, int(r * 0.62), int(r * 0.52)),
        (int(r * 0.56), 5, int(r * 0.62), int(r * 0.52)),
        (-int(r * 0.42), -int(r * 0.42), int(r * 0.58), int(r * 0.50)),
        (int(r * 0.36), -int(r * 0.44), int(r * 0.56), int(r * 0.48)),
        (0, -int(r * 0.60), int(r * 0.52), int(r * 0.42)),
        (0, int(r * 0.42), int(r * 0.68), int(r * 0.42)),
    ]
    for dx, dy, rx, ry in lobes:
        c.ellipse(cx + dx, cy + dy, rx + 2, ry + 2, d0)
    for dx, dy, rx, ry in lobes:
        c.ellipse(cx + dx, cy + dy, rx, ry, d1)
    if species == 5:
        c.line(cx, cy + r - 6, cx - 10, cy + 4, "C1")
        c.line(cx, cy + r - 6, cx + 9, cy + 2, "C1")
    for dx, dy, rx, ry in lobes[:6]:
        c.ellipse(cx + dx - 2, cy + dy - 3, max(2, int(rx * 0.76)), max(2, int(ry * 0.68)), d2)
    sun_tufts = [
        (-int(r * 0.42), -int(r * 0.46), int(r * 0.36), int(r * 0.28)),
        (int(r * 0.06), -int(r * 0.60), int(r * 0.34), int(r * 0.24)),
        (int(r * 0.36), -int(r * 0.36), int(r * 0.26), int(r * 0.20)),
        (-int(r * 0.56), 1, int(r * 0.26), int(r * 0.20)),
    ]
    for dx, dy, rx, ry in sun_tufts:
        c.ellipse(cx + dx, cy + dy, max(2, rx), max(2, ry), d3)
    for dx, dy in [(-int(r * 0.22), 4), (int(r * 0.24), 2), (-int(r * 0.08), -4), (int(r * 0.34), 8)]:
        c.ellipse(cx + dx, cy + dy, max(2, r // 6), max(1, r // 9), d1)
    if species == 3:
        # Coral blossoms & bright berries tucked across canopy!
        for dx, dy, col in [(-11, -6, "R2"), (4, -10, "EW"), (12, 0, "R1"), (-6, 5, "EW"), (5, 6, "R2"), (-14, 3, "R1")]:
            c.rect(cx + dx, cy + dy, 3, 2, "R0" if col != "EW" else "K1")
            c.rect(cx + dx, cy + dy, 2, 2, col)
    elif species == 5:
        for dx, dy in [(-18, -14), (-8, -22), (8, -20), (18, -10), (-22, 2), (20, 4)]:
            c.rect(cx + dx, cy + dy, 2, 2, "EW")
            c.p(cx + dx + 2, cy + dy + 1, "Q3")


def draw_bush(c: PixCanvas, bx: int, by: int, kind: int, warmth: float, shade: float) -> None:
    """4 distinct bush/shrub varieties: Berry Bush, Emerald Fern, Flowering Shrub, Golden Tall-Grass Cluster."""
    n0 = tint_col(C["N0"], warmth, shade)
    n1 = tint_col(C["N1"], warmth, shade)
    n2 = tint_col(C["N2"], warmth, shade)
    n3 = tint_col(C["N3"], warmth, shade)
    if kind == 0:
        # Plump berry bush
        c.ellipse(bx, by + 5, 10, 3, n0)
        for dx, dy, rx, ry in [(0, 0, 8, 5), (-5, 2, 5, 3.5), (5, 2, 5, 3.5)]:
            c.ellipse(bx + dx, by + dy, rx + 1, ry + 1, n0)
        for dx, dy, rx, ry in [(0, 0, 7.5, 4.5), (-5, 2, 4.5, 3), (5, 2, 4.5, 3)]:
            c.ellipse(bx + dx, by + dy, rx, ry, n1)
        c.ellipse(bx - 2, by - 2, 5, 3, n2); c.ellipse(bx - 3, by - 3, 3, 1.8, n3)
        for fx, fy in [(bx - 4, by), (bx + 2, by - 1), (bx + 5, by + 2), (bx - 1, by + 2)]:
            c.p(fx, fy, "R1"); c.p(fx, fy - 1, "R2")
    elif kind == 1:
        # Layered forest fern fronds
        c.ellipse(bx, by + 4, 8, 2.5, n0)
        for dx, dy in [(-7, -2), (-4, -5), (0, -6), (4, -5), (7, -2)]:
            c.line(bx, by + 3, bx + dx, by + dy, n0)
            c.line(bx, by + 2, bx + dx, by + dy - 1, n2 if dx <= 0 else n1)
            c.p(bx + dx, by + dy - 1, n3)
    elif kind == 2:
        # Compact flowering shrub
        c.ellipse(bx, by + 4, 9, 2.5, n0)
        c.shaded_ellipse(bx, by, 8, 5, n1, n2, n3, n0)
        for fx, fy, fc in [(bx - 4, by - 1, "G2"), (bx + 1, by - 2, "EW"), (bx + 4, by + 1, "G2")]:
            c.p(fx, fy, fc); c.p(fx + 1, fy, fc)
    else:
        # Swaying tall grass & meadow reeds
        for dx, h, col in [(-6, 8, n1), (-3, 10, n2), (0, 11, n3), (3, 9, n2), (6, 7, n1)]:
            c.line(bx + dx, by + 4, bx + dx + 2, by + 4 - h, col)
            c.p(bx + dx + 2, by + 4 - h, "G2" if warmth > 0.35 else n3)


def draw_flower(c: PixCanvas, x: int, y: int, petal_col: str | tuple[int, int, int, int], big: bool = False) -> None:
    if not big:
        c.p(x, y + 2, "N0"); c.p(x - 1, y + 2, "N1"); c.p(x + 1, y + 2, "N1")
        c.p(x - 1, y, petal_col); c.p(x + 1, y, petal_col); c.p(x, y - 1, petal_col); c.p(x, y + 1, petal_col)
        c.p(x, y, "G2")
        return
    # Lush unmistakable multi-pixel flower bloom (for countable 2, 3, 4 Zone 2 flowerbeds!)
    c.ellipse(x, y + 4, 4, 2, "N0")
    c.p(x - 3, y + 3, "N2"); c.p(x + 3, y + 3, "N2"); c.p(x, y + 3, "N1")
    # Dark subtle silhouette + 4 plump petals + golden center
    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
        c.ellipse(x + dx, y + dy, 2.2, 2.2, "C0")
    for dx, dy in [(-2, 0), (2, 0), (0, -2), (0, 2)]:
        c.ellipse(x + dx, y + dy, 1.6, 1.6, petal_col)
    c.rect(x - 1, y - 1, 3, 3, "G1")
    c.p(x, y, "G3")


def draw_bosque_base(zone_idx: int) -> PixCanvas:
    """Create seamless 480x270 forest zone with continuous global lighting, patches, road & border trees."""
    c = PixCanvas(480, 270)
    x_offset = zone_idx * 480

    # 1. Column-by-column smoothstep lighting meadow base (ZERO seam at x=0 or x=479!)
    col_cache: list[tuple[tuple[int, int, int, int], ...]] = []
    for x in range(480):
        gx = x_offset + x
        w, s = bosque_lighting_at(gx)
        gb = tint_col(C["N2"], w, s)
        gs = tint_col(C["N1"], w, s)
        gl = tint_col(C["N3"], w, s)
        db = tint_col(C["C3"], w * 0.55, s * 0.45)
        ds = tint_col((154, 112, 62, 255), w * 0.55, s * 0.45)
        dl = tint_col((232, 200, 142, 255), w * 0.55, s * 0.45)
        col_cache.append((gb, gs, gl, db, ds, dl))
        c.rect(x, 0, 1, 270, gb)

    # 2. Seamless global organic grass patches (seeded per 40px global cell so they cross seams smoothly!)
    first_cell = (x_offset - 40) // 40
    last_cell = (x_offset + 520) // 40
    for cell in range(first_cell, last_cell + 1):
        rng_c = random.Random(7001 + cell * 131)
        for _ in range(4):
            gx_p = cell * 40 + rng_c.randint(0, 39)
            py = rng_c.randint(66, 238)
            rx = rng_c.randint(10, 24)
            ry = rng_c.randint(5, 11)
            is_dark = rng_c.random() < 0.55
            lx = gx_p - x_offset
            if -rx - 2 <= lx <= 480 + rx + 2:
                w, s = bosque_lighting_at(gx_p)
                col = tint_col(C["N1"] if is_dark else C["N3"], w, s)
                c.ellipse(lx, py, rx, ry, col)
        # Pixel grass tufts
        for _ in range(10):
            gx_t = cell * 40 + rng_c.randint(0, 39)
            ty = rng_c.randint(78, 224)
            lx = gx_t - x_offset
            if 1 <= lx < 477:
                gb, gs, gl, *_ = col_cache[lx]
                tcol = gl if rng_c.random() < 0.5 else gs
                c.p(lx, ty, tcol); c.p(lx + 1, ty + 1, tcol); c.p(lx + 2, ty, tcol)

    # 3. Seamless winding dirt road with subtle pebbled highlight & organic soft shoulders
    for x in range(480):
        gx = x_offset + x
        cy = bosque_road_cy(gx)
        half_w = 22 if (2400 <= gx <= 2880) else 24
        gb, gs, gl, db, ds, dl = col_cache[x]
        for y in range(cy - half_w, cy + half_w + 1):
            dist = abs(y - cy)
            # Soft organic edge jitter using global coordinates
            edge_jit = ((gx * 5 + y * 3) % 5 == 0)
            if dist >= half_w and edge_jit:
                continue
            if dist >= half_w - 2:
                col = ds
            elif dist <= half_w - 5 and (gx * 3 + y * 7) % 23 == 0:
                col = dl
            elif (gx * 7 + y * 13) % 31 == 0:
                col = ds
            else:
                col = db
            c.p(x, y, col)

    # 4. Seamless global forest border canopies with 5+ distinct tree species & lush varied bushes!
    tree_spacing = 38
    t_start = max(0, (x_offset - 56) // tree_spacing)
    t_end = (x_offset + 536) // tree_spacing
    for ti in range(t_start, t_end + 1):
        rng_t = random.Random(3001 + ti * 79)
        gx_t = ti * tree_spacing + 18 + rng_t.randint(-5, 5)
        lx = gx_t - x_offset
        r_top = rng_t.randint(23, 29)
        y_top = 24 + rng_t.randint(-5, 7)
        r_bot = rng_t.randint(23, 29)
        y_bot = 248 + rng_t.randint(-4, 5)
        w, s = bosque_lighting_at(gx_t)

        # Pick biome-appropriate species among Oak(0), Pine(1), Golden Birch(2), Blossom/Apple(3), Weeping Willow(4)!
        if 1060 <= gx_t <= 1340:
            sp_top = 4 if (ti % 2 == 0) else rng_t.choice([0, 2, 3])
            sp_bot = 4 if (ti % 3 == 0) else rng_t.choice([0, 1, 2])
        elif 1440 <= gx_t <= 1960:
            sp_top = rng_t.choice([1, 1, 0, 4, 2])  # Deep pine & willow woods in Zone 4
            sp_bot = rng_t.choice([1, 0, 1, 2])
        elif 480 <= gx_t <= 980:
            sp_top = rng_t.choice([3, 2, 0, 3, 1])  # Flowering orchard & birch along Flower Trail!
            sp_bot = rng_t.choice([3, 0, 2, 1])
        else:
            sp_top = [0, 1, 2, 3, 0, 1, 3, 2][ti % 8]
            sp_bot = [1, 2, 0, 3, 2, 0, 1, 3][ti % 8]

        # Top canopy (clearings at Cabin, River, Sanctuary Pool, and right half of Zone 7 Cliff Vista)
        skip_top = (
            (265 <= gx_t <= 425)      # Zone 1 Arquimedes cabin
            or (1165 <= gx_t <= 1245) # Zone 3 river
            or (2555 <= gx_t <= 2725) # Zone 6 sanctuary pool
            or (gx_t >= 3035)         # Zone 7 cliff vista opens out smoothly!
        )
        if not skip_top:
            draw_lush_tree(c, lx, y_top, r_top, w, s, species=sp_top)

        # Bottom canopy (clearings at River and right cliff edge of Zone 7)
        skip_bot = (1165 <= gx_t <= 1245) or (gx_t >= 3120)
        if not skip_bot:
            draw_lush_tree(c, lx, y_bot, r_bot, w, s, species=sp_bot)

    # 5. Organic varied bushes, ferns & tall-grass shrubs tucked near tree edges & meadow margins!
    b_start = max(0, (x_offset - 30) // 64)
    b_end = (x_offset + 510) // 64
    for bi in range(b_start, b_end + 1):
        rng_b = random.Random(9011 + bi * 173)
        gx_b = bi * 64 + rng_b.randint(8, 54)
        lx = gx_b - x_offset
        if not (-16 <= lx <= 496):
            continue
        # Keep clear of cabin, river, sanctuary plaza, stone gate, cliff drop
        if (265 <= gx_b <= 445) or (1150 <= gx_b <= 1265) or (2160 <= gx_b <= 2360) or (2500 <= gx_b <= 2780) or gx_b >= 3220:
            continue
        w, s = bosque_lighting_at(gx_b)
        by = rng_b.choice([84, 92, 206, 214])
        draw_bush(c, lx, by, bi % 4, w, s)

    return c


def draw_zone_1() -> Image.Image:
    """Zona 1 — Clareira da Queda (x 0-480): Ancient oak, subtle glowing rune ring (120,150), Arquimedes cabin, 5-tally post."""
    c = draw_bosque_base(0)
    # Huge ancient oak framing top-left
    draw_lush_tree(c, 42, 42, 42, 0.0, 0.0)
    draw_lush_tree(c, 92, 24, 32, 0.0, 0.0)

    # Subtle glowing landing rune circle blended directly ON grass & road at (120, 150) (no ugly green oval over dirt!)
    for deg in range(0, 360, 4):
        rad = math.radians(deg)
        rx = int(round(120 + math.cos(rad) * 26))
        ry = int(round(150 + math.sin(rad) * 15))
        blend_p(c, rx, ry, (111, 231, 221), 0.55)
        blend_p(c, rx, ry + 1, (46, 181, 181), 0.35)
    for deg in range(0, 360, 8):
        rad = math.radians(deg)
        rx = int(round(120 + math.cos(rad) * 18))
        ry = int(round(150 + math.sin(rad) * 10))
        blend_p(c, rx, ry, (255, 249, 212), 0.45)
    # Faint glowing '=' and '+' marks inside landing ring
    for rx, ry in [(102, 147), (132, 153), (118, 138), (119, 160)]:
        c.rect(rx, ry, 5, 1, "Q2"); c.rect(rx, ry + 2, 5, 1, "Q2")
    c.line(116, 150, 124, 150, "Q3"); c.line(120, 146, 120, 154, "Q3")

    # Rustic timber cabin of Arquimedes at (340, 70)
    cx, cy = 340, 70
    # Stone chimney with masonry (live rising smoke is rendered by animated AmbienteBosque: fumaca!)
    c.rect(cx + 26, cy - 42, 13, 26, "K0")
    c.rect(cx + 27, cy - 41, 11, 24, "K2")
    c.rect(cx + 27, cy - 41, 4, 23, "K3")
    for by in range(cy - 36, cy - 18, 5):
        c.line(cx + 27, by, cx + 37, by, "K1")
    # Cabin walls (rich warm log planks + corner log ends)
    c.rect(cx - 48, cy - 12, 96, 48, "C0")
    c.rect(cx - 46, cy - 10, 92, 44, "C2")
    for py in range(cy - 4, cy + 32, 7):
        c.line(cx - 46, py, cx + 45, py, "C1")
        c.line(cx - 46, py + 1, cx + 45, py + 1, "C3")
        c.rect(cx - 50, py - 2, 3, 5, "C0"); c.p(cx - 49, py - 1, "C3")
        c.rect(cx + 47, py - 2, 3, 5, "C0"); c.p(cx + 48, py - 1, "C2")
    # Warm pitched shingled roof
    for i in range(28):
        rw = 110 - i * 3
        c.rect(cx - rw // 2, cy - 10 - i, rw, 2, "R0" if i in (0, 27) else ("C1" if i % 4 == 0 else "R1"))
        if i % 4 == 2:
            c.rect(cx - rw // 2 + 4, cy - 10 - i, max(2, rw // 2), 1, "R2")
    # Cozy doorway, warm glowing mullioned windows & flower boxes
    c.rect(cx - 10, cy + 10, 20, 26, "C0"); c.rect(cx - 8, cy + 12, 16, 24, "C1")
    c.line(cx - 3, cy + 12, cx - 3, cy + 35, "C0"); c.line(cx + 3, cy + 12, cx + 3, cy + 35, "C0")
    c.p(cx + 5, cy + 23, "G2")
    for wx in (cx - 36, cx + 18):
        c.rect(wx, cy + 4, 18, 16, "C0"); c.rect(wx + 2, cy + 6, 14, 12, "G2"); c.rect(wx + 2, cy + 6, 6, 5, "G3")
        c.line(wx + 9, cy + 6, wx + 9, cy + 17, "C0"); c.line(wx + 2, cy + 12, wx + 15, cy + 12, "C0")
        c.rect(wx, cy + 20, 18, 4, "C0"); c.rect(wx + 1, cy + 21, 16, 2, "C2")
        c.p(wx + 4, cy + 19, "R2"); c.p(wx + 9, cy + 19, "G2"); c.p(wx + 14, cy + 19, "EW")

    # Outdoor study table covered with parchment papers right of cabin
    c.rect(404, 88, 36, 18, "C0"); c.rect(405, 89, 34, 12, "C3"); c.rect(405, 99, 34, 2, "C1")
    c.rect(408, 91, 9, 7, "PF"); c.rect(420, 90, 10, 8, "EW"); c.rect(427, 94, 8, 6, "PF")
    c.line(410, 94, 415, 94, "C1"); c.line(422, 93, 428, 93, "C1")

    # Wooden post covered in tally marks in groups of 5 (||||/) — two years of waiting!
    c.rect(274, 72, 12, 36, "C0"); c.rect(275, 73, 10, 34, "C3")
    for ty in (77, 84, 91, 98):
        for dx in range(4):
            c.line(276 + dx * 2, ty, 276 + dx * 2, ty + 4, "C0")
        c.line(276, ty + 4, 283, ty, "R0")

    # Wildflowers (live flying butterflies now emerge periodically from the forest canopy!)
    for fx, fy in [(62, 188), (88, 198), (168, 118), (210, 192), (248, 112), (432, 188), (456, 126)]:
        draw_flower(c, fx, fy, "EW")
    return c.im


def draw_zone_2() -> Image.Image:
    """Zona 2 — Trilha das Flores (x 480-960): Lush countable flowerbeds (2, 3, 4), carved signs, glossy Borrão '+' stain."""
    c = draw_bosque_base(1)

    # Charming oak planters with rich soil & large vivid COUNTABLE blooms (2 coral, 3 golden, 4 white!)
    def flower_bed(x0: int, y0: int, count: int, col: str) -> None:
        w = count * 18 + 16
        c.rect(x0, y0, w, 24, "C0")
        c.rect(x0 + 1, y0 + 1, w - 2, 22, "C2")
        c.rect(x0 + 2, y0 + 1, w - 4, 2, "C3")
        c.rect(x0 + 3, y0 + 4, w - 6, 16, "C1")
        c.rect(x0 + 4, y0 + 5, w - 8, 14, "B1")
        # Corner wooden posts
        for px in (x0, x0 + w - 4):
            for py in (y0, y0 + 20):
                c.rect(px, py, 4, 4, "C0"); c.rect(px + 1, py + 1, 2, 2, "C3")
        for i in range(count):
            draw_flower(c, x0 + 16 + i * 18, y0 + 11, col, big=True)

    flower_bed(68, 92, 2, "R2")    # 2 coral blooms
    flower_bed(152, 182, 3, "G2")  # 3 golden blooms
    flower_bed(264, 92, 4, "EW")   # 4 white blooms

    # Fallen rustic wooden fence
    c.rect(128, 108, 46, 5, "C0"); c.rect(129, 109, 44, 3, "C3")
    c.rect(138, 104, 5, 13, "C0"); c.rect(158, 106, 5, 12, "C0")

    # Carved wooden tutorial signposts at x=40 (world 520) and x=220 (world 700)
    for sx in (40, 220):
        c.ellipse(sx, 132, 6, 2, "N0")
        c.rect(sx - 2, 118, 4, 15, "C0"); c.rect(sx - 1, 118, 2, 14, "C2")
        c.rect(sx - 12, 102, 24, 16, "C0"); c.rect(sx - 11, 103, 22, 14, "C3")
        c.rect(sx - 11, 115, 22, 2, "C2")
        c.line(sx - 8, 107, sx + 8, 107, "C0"); c.line(sx - 8, 111, sx + 6, 111, "C0")

    # Glossy purple Borrão ink puddle at (420, 120) [world 900, 120] with half-erased '+' inside!
    c.ellipse(420, 120, 24, 14, "I0")
    c.ellipse(420, 120, 21, 11, "I1")
    c.ellipse(438, 127, 7, 4, "I0"); c.ellipse(438, 127, 5, 3, "I1")
    c.ellipse(401, 113, 5, 3, "I0"); c.ellipse(401, 113, 4, 2, "I1")
    c.ellipse(412, 116, 6, 3, "I2"); c.p(410, 115, "EW")
    # Faintly glowing half-erased aqua '+'
    c.rect(414, 119, 13, 2, "Q1"); c.rect(416, 119, 8, 1, "Q2")
    c.rect(419, 114, 2, 8, "Q2"); c.p(420, 115, "Q3")
    return c.im


def draw_zone_3() -> Image.Image:
    """Zona 3 — Riacho da Ponte Partida (x 960-1440): Sparkling river, lilypads & frogs, splintered broken bridge."""
    c = draw_bosque_base(2)
    for y in range(270):
        wob = int(round(math.sin(y * 0.075) * 3))
        x0 = 218 + wob
        x1 = 270 + wob
        c.rect(x0 - 5, y, 5, 1, "C1"); c.rect(x0 - 2, y, 2, 1, "C0")
        c.rect(x1, y, 5, 1, "C1"); c.rect(x1, y, 2, 1, "C0")
        c.rect(x0, y, x1 - x0, 1, (44, 108, 156, 255))
        c.rect(x0 + 4, y, x1 - x0 - 8, 1, (79, 163, 209, 255))
        if (y + 3) % 13 == 0:
            c.rect(x0 + 7 + (y % 12), y, 10, 2, (169, 228, 247, 255))
        if y % 8 == 0:
            c.rect(x0 + 1, y, 2, 2, (194, 238, 252, 255))
            c.rect(x1 - 3, y, 2, 2, (194, 238, 252, 255))

    for sx, sy in [(213, 106), (275, 198), (212, 204), (276, 98)]:
        c.shaded_ellipse(sx, sy, 6, 4, "K1", "K2", "K3", "K0")
    for lx, ly in [(240, 92), (248, 206)]:
        c.ellipse(lx, ly, 9, 6, "N0"); c.ellipse(lx, ly, 7, 5, "N2")
        c.p(lx + 6, ly, (79, 163, 209, 255))
        c.ellipse(lx - 1, ly - 1, 3.5, 2.8, "N0"); c.ellipse(lx - 1, ly - 1, 2.6, 2.0, "N3")
        c.p(lx - 2, ly - 3, "G2"); c.p(lx, ly - 3, "G2")

    # Broken wooden bridge decks with nails & splintered ends (gap x=226..262)
    for bx in (198, 260):
        c.rect(bx, 128, 26, 44, "C0")
        for px in range(bx + 2, bx + 24, 6):
            c.rect(px, 130, 5, 40, "C2")
            c.rect(px, 130, 4, 38, "C3")
            c.p(px + 2, 133, "C0"); c.p(px + 2, 165, "C0")
        c.rect(222 if bx == 198 else 258, 136, 4, 8, "C2")
        c.rect(222 if bx == 198 else 258, 154, 5, 7, "C3")
    for fx, fy in [(238, 174), (246, 186)]:
        c.rect(fx, fy, 12, 5, "C0"); c.rect(fx + 1, fy + 1, 10, 3, "C2")

    # Bridge post with glossy Borrão stain where '=' used to be
    c.rect(200, 114, 12, 18, "C0"); c.rect(201, 115, 10, 16, "C2")
    c.ellipse(206, 121, 5, 4, "I0"); c.ellipse(206, 121, 4, 3, "I1"); c.p(205, 120, "I2")
    return c.im


def draw_zone_4() -> Image.Image:
    """Zona 4 — Clareira da Pedra-Pulsar (x 1440-1920): Emerald woods, mushrooms, fireflies, fallen mossy logs."""
    c = draw_bosque_base(3)
    for lx, ly, lw in [(190, 96, 86), (200, 198, 92), (355, 96, 60), (355, 196, 60)]:
        c.rect(lx, ly, lw, 14, "C0")
        c.rect(lx + 1, ly + 1, lw - 2, 12, "C1")
        c.rect(lx + 2, ly + 2, lw - 4, 5, "C2")
        c.ellipse(lx + lw // 2, ly + 4, 12, 3, "N1"); c.ellipse(lx + lw // 2 - 2, ly + 3, 6, 2, "N2")
    for mx, my in [(68, 104), (112, 196), (172, 108), (242, 194), (332, 106), (436, 192)]:
        c.rect(mx - 1, my, 3, 5, "PF")
        c.ellipse(mx, my - 1, 5, 3.2, "R0"); c.ellipse(mx, my - 1, 4, 2.4, "R1")
        c.p(mx - 2, my - 2, "EW"); c.p(mx + 1, my - 1, "EW")
    # Glowing golden fireflies with soft blended halo
    for fx, fy in [(88, 126), (146, 168), (224, 118), (318, 164), (390, 128), (448, 152)]:
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                d = math.hypot(dx, dy)
                if d <= 4.0:
                    blend_p(c, fx + dx, fy + dy, (255, 224, 138), (1.0 - d / 4.5) * 0.45)
        c.p(fx, fy, "G3")
    # Cracked carved stone ring beneath Obelisco at (280, 135)
    c.ellipse(280, 138, 30, 17, "K0"); c.ellipse(280, 138, 28, 15, "K1"); c.ellipse(280, 138, 23, 12, "K2")
    c.line(266, 134, 276, 144, "K0"); c.line(288, 132, 296, 142, "K0")
    return c.im


def draw_zone_5() -> Image.Image:
    """Zona 5 — Portão das Contas (x 1920-2400): Organically feathered mossy cobble courtyard & ancient ivy wall."""
    c = draw_bosque_base(4)
    # Feathered staggered stone flagstones tapering naturally into the meadow!
    rng = random.Random(505)
    for row_i, cy in enumerate(range(92, 206, 14)):
        x_shift = (row_i % 2) * 9
        for cx in range(236 + x_shift, 404, 18):
            dist_edge = min(cx - 236, abs(cy - 148) * 1.4)
            # Feather outer left & top/bottom edges naturally
            if cx < 276 and rng.random() < (276 - cx) / 52.0:
                continue
            if (cy < 104 or cy > 192) and rng.random() < 0.42:
                continue
            sw = rng.randint(13, 16)
            sh = rng.randint(10, 12)
            c.rect(cx, cy, sw, sh, "K0")
            c.rect(cx + 1, cy + 1, sw - 2, sh - 2, "K1")
            c.rect(cx + 1, cy + 1, sw - 3, sh - 3, "K2")
            c.line(cx + 2, cy + 1, cx + sw - 4, cy + 1, "K3")
            # Moss tufts tucked into cobble joints
            if rng.random() < 0.35:
                c.rect(cx + sw - 3, cy + sh - 3, 3, 2, "N1")
                c.p(cx + sw - 2, cy + sh - 3, "N2")

    # Ancient ivy-covered stone wall flanking Portao (x=384..418)
    for wy, wh in [(0, 86), (214, 56)]:
        c.rect(384, wy, 34, wh, "K0")
        c.rect(386, wy, 30, wh, "K1")
        c.rect(388, wy, 22, wh, "K2")
        c.rect(388, wy, 6, wh, "K3")
        for by in range(wy + 8, wy + wh, 14):
            c.line(386, by, 415, by, "K0")
            c.line(386, by + 1, 415, by + 1, "K3")
    for ix, iy in [(386, 78), (412, 82), (388, 218), (410, 224), (398, 24), (402, 54)]:
        c.shaded_ellipse(ix, iy, 8, 6, "N0", "N1", "N2")
    # Glowing aqua stone lanterns
    for lx, ly in [(362, 100), (362, 198)]:
        for dy in range(-9, 10):
            for dx in range(-9, 10):
                d = math.hypot(dx, dy)
                if d <= 9:
                    blend_p(c, lx + dx, ly + dy, (111, 231, 221), (1.0 - d / 10.0) * 0.35)
        c.rect(lx - 5, ly - 8, 10, 16, "K0"); c.rect(lx - 4, ly - 7, 8, 14, "K2")
        c.rect(lx - 2, ly - 4, 4, 5, "Q3")
    return c.im


def draw_zone_6() -> Image.Image:
    """Zona 6 — Santuário da Unidade (x 2400-2880): Reflecting pool, tiled marble plaza, white-blossom tree, soft golden sunbeam."""
    c = draw_bosque_base(5)
    # Tranquil reflecting pool behind plaza with sky/tree reflections & water ripples
    c.ellipse(240, 82, 112, 37, "K0")
    c.ellipse(240, 82, 109, 34, "K2")
    c.ellipse(240, 82, 104, 31, (64, 146, 196, 255))
    c.ellipse(234, 79, 92, 24, (118, 194, 232, 255))
    c.ellipse(226, 76, 68, 16, (176, 228, 248, 255))
    # Soft white blossom reflection in pool!
    c.ellipse(166, 86, 24, 10, (214, 236, 248, 255))
    for rx, ry, rw in [(196, 72, 22), (248, 68, 26), (268, 84, 18), (212, 92, 20)]:
        c.rect(rx, ry, rw, 1, "EW")

    # Carved circular pale-stone sanctuary plaza with radial tile seams & subtle moss
    c.ellipse(240, 150, 96, 56, "K0")
    c.ellipse(240, 150, 93, 53, "K2")
    c.ellipse(240, 150, 86, 48, "K3")
    # Radial stone floor masonry lines
    for deg in range(0, 360, 30):
        rad = math.radians(deg)
        c.line(
            240 + int(math.cos(rad) * 44), 150 + int(math.sin(rad) * 25),
            240 + int(math.cos(rad) * 90), 150 + int(math.sin(rad) * 51),
            "K1",
        )
    c.ellipse(240, 150, 44, 25, "K1")
    c.ellipse(240, 150, 42, 23, "PF")
    c.ellipse(240, 148, 28, 16, "G2")
    c.ellipse(240, 148, 24, 13, "K3")
    # Subtle moss clusters hugging rim
    for mx, my in [(152, 164), (326, 138), (296, 194), (186, 194)]:
        c.shaded_ellipse(mx, my, 7, 4, "N0", "N1", "N2")

    # Solitary sacred white-blossom tree at (128, 56) + scattered drifting white petals
    draw_lush_tree(c, 128, 56, 36, 0.0, 0.0, white_tree=True)
    for px, py in [(152, 92), (178, 114), (206, 98), (286, 106), (312, 134), (192, 178), (274, 176), (160, 132)]:
        c.rect(px, py, 2, 2, "EW")
        c.p(px + 2, py + 1, "Q3")

    # Carved stone pedestal at (240, 135)
    c.rect(224, 126, 32, 20, "K0"); c.rect(225, 127, 30, 18, "K2"); c.rect(226, 128, 28, 7, "K3")
    c.rect(235, 134, 10, 2, "Q2"); c.rect(235, 138, 10, 2, "Q2")

    # Soft translucent alpha-blended golden sunbeam (NO harsh yellow stripes!)
    for y in range(0, 146):
        cx_beam = 166 + y * 0.54
        half_b = 14 + y * 0.09
        for x in range(int(cx_beam - half_b) - 2, int(cx_beam + half_b) + 3):
            if 0 <= x < 480:
                dist = abs(x - cx_beam) / max(1.0, half_b)
                if dist < 1.0:
                    falloff = (1.0 - dist * dist) * 0.36
                    if falloff > BAYER4[y & 3][x & 3] * 0.22:
                        blend_p(c, x, y, (255, 240, 168), falloff)
    # Floating golden dust motes inside beam
    for dx, dy in [(184, 34), (202, 58), (218, 86), (232, 112), (246, 126), (194, 48)]:
        c.p(dx, dy, "G3")
    return c.im


def draw_zone_7() -> Image.Image:
    """Zona 7 — Arco de Pedra (x 2880-3360): Sunset vista, cliffside trees tapering out, monumental carved Stone Arch."""
    c = PixCanvas(480, 270)
    # 1. Dithered warm violet-coral-gold sunset sky on right vista!
    dither_grad_v(c, 0, 0, 480, 190, [
        (88, 52, 114),
        (166, 74, 102),
        (238, 126, 76),
        (255, 186, 106),
        (255, 226, 144),
    ])
    c.rect(0, 190, 480, 80, (255, 226, 144, 255))
    # Low glowing sunset sun + soft sunset clouds
    c.ellipse(424, 92, 26, 26, "G2"); c.ellipse(424, 92, 18, 18, "G3")
    for cx, cy, rx in [(446, 48, 28), (402, 64, 22)]:
        c.ellipse(cx, cy, rx, 6, (255, 168, 116, 255))
        c.ellipse(cx - 2, cy - 2, rx - 5, 3, "G2")
    # Colorful distant mountain valleys & shimmering Portal do Igual
    for x in range(290, 480):
        h1 = 148 + int(math.sin(x * 0.025) * 18)
        h2 = 178 + int(math.cos(x * 0.032) * 14)
        c.rect(x, h1, 1, 270 - h1, (108, 86, 144, 255))
        c.rect(x, h2, 1, 270 - h2, (78, 134, 108, 255))
    c.ellipse(444, 132, 13, 13, "Q1"); c.ellipse(444, 132, 8, 8, "Q2"); c.ellipse(444, 132, 4, 4, "Q3")
    c.rect(441, 130, 6, 1, "EW"); c.rect(441, 133, 6, 1, "EW")

    # 2. Seamless golden-lit meadow covering x=0..385 with textured rocky cliff edge!
    base_meadow = draw_bosque_base(6)
    for y in range(270):
        edge = 382 + int(math.sin(y * 0.05) * 9)
        for x in range(min(480, edge)):
            c.px[x, y] = base_meadow.px[x, y]
        # Stratified rocky cliff rim
        c.rect(edge - 2, y, 4, 1, "K2")
        c.rect(edge + 2, y, 5, 1, "K1")
        c.rect(edge + 7, y, 3, 1, "K0")

    # Scenic sunlit shrubs & golden wildflowers so the upper meadow feels lush & alive
    for bx, by in [(168, 46), (218, 34), (274, 52), (324, 40), (264, 232), (322, 238)]:
        c.shaded_ellipse(bx, by, 14, 9, tint_col(C["N0"], 0.8), tint_col(C["N1"], 0.8), tint_col(C["N2"], 0.8))
        c.ellipse(bx - 4, by - 3, 6, 4, tint_col(C["N3"], 0.8))
    for fx, fy in [(142, 92), (196, 86), (254, 96), (312, 92), (156, 212), (246, 206), (316, 210)]:
        draw_flower(c, fx, fy, "G2")
    for gx, gy in [(62, 106), (118, 198), (186, 112), (242, 196), (294, 104), (344, 196)]:
        c.line(gx, gy + 8, gx + 3, gy, "G1"); c.line(gx + 4, gy + 8, gx + 7, gy + 1, "G2"); c.line(gx - 3, gy + 8, gx, gy + 2, "N2")

    # Monumental Carved Stone Arch at x = 400 (world 3280) with beveled blocks, moss & '=' keystone!
    # North & South massive carved piers
    for py, ph in [(28, 64), (194, 66)]:
        c.rect(382, py, 36, ph, "K0")
        c.rect(384, py + 2, 32, ph - 4, "K1")
        c.rect(385, py + 2, 26, ph - 4, "K2")
        c.rect(385, py + 2, 9, ph - 4, "K3")
        for by in range(py + 12, py + ph - 4, 14):
            c.line(384, by, 415, by, "K0")
            c.line(384, by + 1, 412, by + 1, "K3")
    # Archway span glowing with sunset light + carved blocks
    c.rect(394, 82, 28, 120, "K0")
    c.rect(396, 84, 24, 116, "K1")
    c.rect(398, 86, 18, 112, "K2")
    for by in range(96, 192, 14):
        c.line(396, by, 418, by, "K0")
    c.rect(403, 90, 12, 104, (255, 204, 128, 255))
    c.rect(405, 92, 7, 100, "G3")
    # Lush draped moss & radiant carved '=' keystone on north pier
    c.shaded_ellipse(396, 36, 12, 6, "N0", "N1", "N2")
    c.shaded_ellipse(390, 202, 9, 5, "N0", "N1", "N2")
    c.rect(392, 54, 14, 3, "Q1"); c.rect(393, 55, 12, 1, "Q3")
    c.rect(392, 61, 14, 3, "Q1"); c.rect(393, 62, 12, 1, "Q3")
    return c.im


# ============================================================================
# BATTLE SUNSET BACKDROP (240x135 -> 2x = 480x270)
# ============================================================================

def draw_battle_backdrop() -> Image.Image:
    """FundoBatalha (480x270): Dithered sunset sky, chiseled mossy Stone Arch, valleys & Portal do Igual."""
    c = PixCanvas(240, 135)
    # 1. Smooth ordered-dither sunset sky (keeps top-left rich twilight violet for high HP-text contrast!)
    dither_grad_v(c, 0, 0, 240, 88, [
        (56, 36, 86),
        (104, 54, 116),
        (182, 80, 96),
        (236, 128, 78),
        (255, 206, 122),
    ])
    # Warm sun & layered backlit clouds (keep clear of top-left HP label area!)
    c.ellipse(122, 56, 19, 19, "G1"); c.ellipse(122, 56, 14, 14, "G2"); c.ellipse(122, 56, 9, 9, "G3")
    for cx, cy, rx in [(86, 36, 18), (192, 22, 24), (58, 46, 16)]:
        c.ellipse(cx, cy, rx, 5, (238, 138, 102, 255))
        c.ellipse(cx - 2, cy - 2, rx - 4, 3, "G2")
        c.ellipse(cx - 3, cy - 3, rx - 8, 1.6, "G3")

    # Distant layered sunset valleys & gleaming Portal do Igual on horizon
    for x in range(240):
        y1 = 68 + int(math.sin(x * 0.04) * 7)
        y2 = 77 + int(math.cos(x * 0.055) * 5)
        c.rect(x, y1, 1, 135 - y1, (108, 76, 134, 255))
        c.rect(x, y2, 1, 135 - y2, (70, 124, 98, 255))
    c.ellipse(122, 66, 6, 6, "Q1"); c.ellipse(122, 66, 3, 3, "Q3")

    # Chiseled monumental Stone Arch behind Tobias (individual voussoir stone blocks + sunset rim + moss!)
    acx, acy = 173, 62
    for y in range(8, 86):
        for x in range(116, 230):
            d = math.hypot(x - acx, y - acy)
            if 38.0 <= d <= 53.0:
                ang = math.atan2(y - acy, x - acx)
                # Radial stone block joints every ~18 degrees
                joint = abs(((ang + math.pi) / (math.pi / 9.0)) % 1.0 - 0.5) > 0.45
                if d < 39.6 or d > 51.4 or joint:
                    col = "K0"
                elif d < 42.5 and x < acx + 12:
                    col = "G2" if (x + y) % 2 == 0 else "K3"  # warm sunset rim highlight!
                elif x < acx - 10 or y < 28:
                    col = "K3" if (int(d) % 2 == 0 or d < 46) else "K2"
                else:
                    col = "K1" if d > 47 else "K2"
                c.p(x, y, col)
    # Lush moss drapes on top & sides of Stone Arch
    for mx, my, rx, ry in [(146, 22, 10, 4), (206, 28, 9, 4), (126, 56, 6, 4), (218, 60, 6, 5)]:
        c.shaded_ellipse(mx, my, rx, ry, "N0", "N1", "N2")

    # Sunlit meadow floor & rocky dais
    c.rect(0, 84, 240, 51, (104, 144, 52, 255))
    c.rect(0, 84, 240, 6, (158, 184, 72, 255))
    for gx in range(8, 234, 14):
        c.line(gx, 88, gx + 2, 85, "N3")
    # Tobias's chiseled stone dais at (175, 76)
    c.shaded_ellipse(175, 78, 40, 11, "K0", "K1", "K2", "K0")
    c.shaded_ellipse(175, 75, 36, 9, "K1", "K2", "K3", "K0")
    # Lia's warm sunlit meadow platform at (56, 94)
    c.shaded_ellipse(56, 94, 36, 10, "N1", "N2", "N3", "N0")
    for fx, fy in [(18, 92), (96, 88), (132, 92), (218, 88), (34, 86)]:
        draw_flower(c, fx, fy, "G2")
    return c.im.resize((480, 270), Image.Resampling.NEAREST)


# ============================================================================
# REUSABLE PIXEL-ART CHARACTER & GLYPH PAINTERS FOR ILLUSTRATED CUTSCENES
# ============================================================================

DIGIT_MAP = {
    "1": ["0110", "1110", "0110", "0110", "0110", "1111"],
    "2": ["1110", "0011", "0110", "1100", "1000", "1111"],
    "3": ["1110", "0011", "0110", "0011", "0011", "1110"],
    "4": ["1010", "1010", "1111", "0010", "0010", "0010"],
    "5": ["1111", "1000", "1110", "0011", "0011", "1110"],
    "6": ["0111", "1000", "1110", "1001", "1001", "0110"],
    "+": ["0000", "0100", "1110", "0100", "0000", "0000"],
    "-": ["0000", "0000", "1111", "0000", "0000", "0000"],
    "x": ["0000", "1001", "0110", "0110", "1001", "0000"],
    "=": ["0000", "1111", "0000", "1111", "0000", "0000"],
}


def draw_pixel_glyph(c: PixCanvas, ch: str, x: int, y: int, fg: str, sh: str, s: int = 1) -> None:
    rows = DIGIT_MAP.get(ch)
    if not rows:
        return
    for ry, row in enumerate(rows):
        for rx, bit in enumerate(row):
            if bit == "1":
                c.rect(x + rx * s + 1, y + ry * s + 1, s, s, sh)
    for ry, row in enumerate(rows):
        for rx, bit in enumerate(row):
            if bit == "1":
                c.rect(x + rx * s, y + ry * s, s, s, fg)


def paint_curly_hair_volume(
    c: PixCanvas,
    cx: int,
    cy: int,
    rx: float,
    ry: float,
    backlit: bool = False,
    wind_up: bool = False,
) -> None:
    """Sculpted cascading curly hair mass matching Lia's 96x96 portrait craft (zero polka dots!)."""
    rim_col = "G2" if backlit else "H0"
    # Organic multi-lobe silhouette (never a single flat circle!)
    lobes = [
        (0, 0, rx, ry),
        (-rx * 0.62, ry * 0.25 if not wind_up else -ry * 0.25, rx * 0.52, ry * 0.56),
        (rx * 0.62, ry * 0.25 if not wind_up else -ry * 0.25, rx * 0.52, ry * 0.56),
        (-rx * 0.48, -ry * 0.45, rx * 0.50, ry * 0.45),
        (rx * 0.48, -ry * 0.45, rx * 0.50, ry * 0.45),
        (-rx * 0.66, ry * 0.72 if not wind_up else -ry * 0.55, rx * 0.42, ry * 0.42),
        (rx * 0.66, ry * 0.72 if not wind_up else -ry * 0.55, rx * 0.42, ry * 0.42),
    ]
    if backlit:
        for dx, dy, lrx, lry in lobes:
            c.ellipse(cx + dx, cy + dy, lrx + 2.2, lry + 2.2, "G2")
    for dx, dy, lrx, lry in lobes:
        c.ellipse(cx + dx, cy + dy, lrx + 1.0, lry + 1.0, "H0")
    for dx, dy, lrx, lry in lobes:
        c.ellipse(cx + dx, cy + dy, lrx, lry, "H1")
    # Continuous flowing S-curve curl strands
    strands = [
        [(-0.78, -0.1), (-0.85, 0.2), (-0.76, 0.5), (-0.84, 0.8)],
        [(-0.45, -0.68), (-0.60, -0.4), (-0.52, -0.1), (-0.64, 0.25)],
        [(0.45, -0.68), (0.60, -0.4), (0.52, -0.1), (0.64, 0.25)],
        [(0.78, -0.1), (0.85, 0.2), (0.76, 0.5), (0.84, 0.8)],
        [(-0.12, -0.78), (0.12, -0.78)],
    ]
    for s_idx, pts in enumerate(strands):
        for p_idx, (fx, fy) in enumerate(pts):
            px = int(round(cx + fx * rx))
            py = int(round(cy + (fy * -1 if wind_up else fy) * ry))
            c.rect(px, py + 1, 3, 2, "H0")
            c.rect(px, py, 3, 2, "H2")
            if p_idx <= 1 or backlit:
                c.p(px, py, "H4" if (backlit and p_idx == 0) else "H3")
    if rim_col == "G2":
        c.p(cx - int(rx * 0.5), cy - int(ry * 0.78), "G3")
        c.p(cx + int(rx * 0.45), cy - int(ry * 0.78), "G3")


def paint_sparkle(c: PixCanvas, x: int, y: int, core: str = "Q3", arm: str = "Q2", r: int = 2) -> None:
    c.p(x, y, core)
    for d in range(1, r + 1):
        col = core if d == 1 and r > 2 else arm
        c.p(x - d, y, col); c.p(x + d, y, col); c.p(x, y - d, col); c.p(x, y + d, col)


def paint_tobias_sculpted(c: PixCanvas, cx: int, cy: int, cured: bool = True) -> None:
    """Hero-scale sculpted chiseled stone golem Tobias for Final 1 (zero plain flat gray circles!)."""
    # Ground shadow
    c.ellipse(cx, cy + 32, 38, 7, "N0")
    # Chunky mossy stone shoulders/arms
    for side in (-1, 1):
        ax = cx + side * 32
        c.shaded_ellipse(ax, cy + 12, 12, 15, "K1", "K2", "K3", "K0")
        c.line(ax - 5, cy + 10, ax + 5, cy + 14, "K0")  # stone facet seam
    # Big chiseled boulder torso with stone texture facets & warm sunset rim
    c.shaded_ellipse(cx, cy + 10, 31, 24, "K1", "K2", "K3", "K0")
    # Faceted stone planes & subtle cracks
    c.line(cx - 24, cy + 4, cx - 14, cy + 12, "K1"); c.line(cx - 23, cy + 3, cx - 14, cy + 10, "K3")
    c.line(cx + 16, cy + 18, cx + 25, cy + 12, "K0")
    c.line(cx - 18, cy + 24, cx - 8, cy + 28, "K0")
    # Warm golden sunset rim highlight on upper-left boulder edge
    for deg in range(190, 260, 4):
        rad = math.radians(deg)
        c.p(int(cx + math.cos(rad) * 29), int(cy + 10 + math.sin(rad) * 22), "G2")

    # Sculpted rounded stone head nestled into shoulders
    hy = cy - 22
    c.shaded_ellipse(cx, hy, 22, 17, "K1", "K2", "K3", "K0")
    # Chiseled stone brow & cheek bevels
    c.line(cx - 16, hy - 5, cx + 16, hy - 5, "K1")
    c.line(cx - 15, hy - 6, cx + 12, hy - 6, "K3")
    # Lush moss crown studded with tiny white & golden flowers!
    c.shaded_ellipse(cx - 8, hy - 14, 13, 5.5, "N0", "N1", "N2", "N0")
    c.shaded_ellipse(cx + 6, hy - 13, 8, 4.0, "N0", "N1", "N2")
    c.ellipse(cx - 10, hy - 16, 6, 2.5, "N3")
    for fx, fy, fc in [(cx - 12, hy - 16, "EW"), (cx - 4, hy - 17, "G2"), (cx + 5, hy - 15, "EW")]:
        c.p(fx, fy, fc); c.p(fx + 1, fy, fc)
    # Shoulder moss tuft
    c.shaded_ellipse(cx + 26, cy - 2, 7, 4, "N0", "N1", "N2")
    c.p(cx + 25, cy - 4, "G2")

    # Expressive warm glowing golden eyes!
    for ex in (cx - 9, cx + 9):
        c.ellipse(ex, hy, 5.5, 5.0, "K0")
        c.ellipse(ex, hy, 4.2, 3.8, "G1")
        c.ellipse(ex - 0.6, hy - 0.6, 3.0, 2.6, "G2")
        c.rect(ex - 2, hy - 2, 2, 2, "G3")
        if cured:
            # Joyful upturned smile lid at bottom of eyes
            c.rect(ex - 3, hy + 2, 7, 2, "K2")
            c.line(ex - 3, hy + 2, ex + 3, hy + 2, "K0")
    # Warm gentle stone smile!
    c.line(cx - 8, hy + 9, cx + 8, hy + 9, "K0")
    c.p(cx - 9, hy + 8, "K0"); c.p(cx - 10, hy + 7, "K0")
    c.p(cx + 9, hy + 8, "K0"); c.p(cx + 10, hy + 7, "K0")
    c.line(cx - 7, hy + 10, cx + 7, hy + 10, "K3")

    if cured:
        # Radiant cyan '=' chest core with soft dithered glow halo!
        for dy in range(-22, 23):
            for dx in range(-24, 25):
                d = math.hypot(dx / 24.0, dy / 22.0)
                if d < 1.0:
                    blend_p(c, cx + dx, cy + 12 + dy, (111, 231, 221), (1.0 - d) * 0.45)
        c.ellipse(cx, cy + 12, 16, 13, "Q0")
        c.ellipse(cx, cy + 12, 14, 11, "Q1")
        c.ellipse(cx, cy + 12, 11, 8, "Q2")
        c.rect(cx - 8, cy + 7, 16, 4, "Q3"); c.rect(cx - 7, cy + 8, 14, 2, "EW")
        c.rect(cx - 8, cy + 14, 16, 4, "Q3"); c.rect(cx - 7, cy + 15, 14, 2, "EW")


# ============================================================================
# 8 HANDCRAFTED STORYBOOK CUTSCENES (painted at 240x135 -> 2x = 480x270)
# ============================================================================

def draw_prologue_1() -> Image.Image:
    """Quadro 1 — Quarto da Lia, noite. Estante, janela com lua, luminária com luz quente dithered, caderno brilhando."""
    c = PixCanvas(240, 135)
    # 1. Cozy bedroom walls with subtle dithered twilight indigo gradient & wood wainscoting
    dither_grad_v(c, 0, 0, 240, 82, [(30, 24, 52), (44, 34, 68), (58, 42, 76)])
    c.rect(0, 74, 240, 4, "C0"); c.rect(0, 75, 240, 2, "C2")
    c.rect(0, 78, 240, 57, (58, 38, 32, 255))
    for vx in range(0, 240, 16):
        c.line(vx, 78, vx, 134, "C0")

    # 2. Wooden bookshelf with colorful books & tiny brass globe (far left wall)
    c.rect(4, 10, 44, 58, "C0"); c.rect(6, 12, 40, 54, "C1")
    for sy in (28, 46, 64):
        c.rect(5, sy, 42, 3, "C0"); c.rect(6, sy + 1, 40, 1, "C2")
    # Colorful pixel book spines
    books_r1 = [(8, 16, 5, 12, "R1"), (13, 18, 4, 10, "T1"), (18, 15, 5, 13, "M1"), (24, 17, 4, 11, "I2"), (30, 19, 5, 9, "N1")]
    books_r2 = [(8, 34, 5, 12, "M1"), (14, 32, 4, 14, "R0"), (19, 35, 6, 11, "T2"), (27, 33, 5, 13, "G1")]
    for bx, by, bw, bh, bc in books_r1 + books_r2:
        c.rect(bx, by, bw, bh, "C0"); c.rect(bx + 1, by + 1, bw - 2, bh - 2, bc)
        c.line(bx + 1, by + 3, bx + bw - 2, by + 3, "G2")
    # Tiny antique desk globe on middle shelf
    c.ellipse(39, 39, 4, 4, "T1"); c.p(38, 38, "N2"); c.p(40, 40, "T2"); c.line(37, 45, 41, 45, "G1")

    # 3. Framed star chart on center-left wall
    c.rect(58, 14, 24, 18, "C0"); c.rect(60, 16, 20, 14, (24, 22, 50, 255))
    for sx, sy in [(64, 20), (70, 24), (75, 19), (67, 27)]:
        c.p(sx, sy, "G2")
    c.line(64, 20, 70, 24, "Q0"); c.line(70, 24, 75, 19, "Q0")

    # 4. Tall wooden window with deep starry night sky, glowing crescent moon & cool moonlight sill (right side)
    c.rect(162, 8, 66, 58, "C0"); c.rect(164, 10, 62, 54, "C2")
    c.rect(167, 13, 56, 48, (18, 18, 44, 255))
    dither_grad_v(c, 167, 13, 56, 48, [(16, 16, 40), (26, 28, 62), (38, 42, 82)])
    for sx, sy in [(174, 20), (186, 30), (214, 18), (208, 44), (176, 48), (196, 17)]:
        c.p(sx, sy, "G3" if sx % 2 == 0 else "Q3")
    # Glowing crescent moon with soft halo (carved mathematically so night sky & stars show cleanly!)
    for dy in range(-12, 13):
        for dx in range(-12, 13):
            d = math.hypot(dx, dy)
            if d < 12:
                blend_p(c, 198 + dx, 28 + dy, (255, 244, 184), (1.0 - d / 12.0) * 0.25)
    for dy in range(-9, 10):
        for dx in range(-9, 10):
            d_moon = math.hypot(dx, dy)
            d_cut = math.hypot(dx - 4.2, dy + 1.8)
            if d_moon <= 8.2 and d_cut > 6.8:
                c.p(198 + dx, 28 + dy, "G3" if d_moon < 6.0 and dx < 1 else "G2")
    # Window muntins & glowing moonlight sill
    c.rect(193, 13, 3, 48, "C0"); c.rect(194, 13, 1, 48, "C2")
    c.rect(167, 36, 56, 3, "C0"); c.rect(167, 37, 56, 1, "C2")
    c.rect(158, 64, 74, 5, "C0"); c.rect(160, 65, 70, 3, "C3")

    # 5. Rich wood-grain study desk across bottom half
    c.rect(14, 68, 174, 34, "C0"); c.rect(16, 70, 170, 30, "C2")
    c.rect(16, 70, 170, 6, "C3")
    for gy in (78, 86, 94):
        c.line(18, gy, 182, gy, "C1")

    # 6. Soft blended warm golden study lamp light cone (NOT a flat yellow oval!)
    for y in range(38, 100):
        lx_center = 48 + (y - 38) * 0.65
        radius = 12 + (y - 38) * 0.92
        for x in range(max(16, int(lx_center - radius)), min(184, int(lx_center + radius))):
            dist = abs(x - lx_center) / max(1.0, radius)
            if dist < 1.0:
                strength = (1.0 - dist * dist) * 0.44 * max(0.25, 1.0 - (y - 38) / 85.0)
                if strength > BAYER4[y & 3][x & 3] * 0.16:
                    blend_p(c, x, y, (255, 224, 128), strength)

    # Vintage yellow-brass curved study lamp (left side of desk)
    c.ellipse(38, 72, 10, 4, "C0"); c.ellipse(38, 71, 8, 3, "G0"); c.ellipse(37, 70, 6, 2, "G2")
    c.line(36, 70, 32, 46, "G0"); c.line(37, 70, 33, 46, "G1")
    c.line(32, 46, 44, 38, "G0"); c.line(33, 46, 45, 39, "G2")
    # Curved lampshade
    c.ellipse(47, 41, 10, 6, "C0"); c.ellipse(47, 40, 8.5, 5, "G1"); c.ellipse(45, 38, 5, 3, "G2")
    c.ellipse(49, 44, 7, 2.5, "G3")

    # 7. Expressive Lia seated at desk in 3/4 view leaning over the glowing notebook!
    # Back cascading curly hair
    paint_curly_hair_volume(c, 114, 46, 17, 15, backlit=False)
    # Warm golden rim light along left side of curls from the desk lamp!
    for lx, ly in [(97, 40), (96, 45), (98, 50), (102, 34), (107, 32)]:
        c.rect(lx, ly, 2, 2, "H4")
    # Sculpted 3/4 face looking slightly down-left toward the notebook
    c.ellipse(110, 50, 9.5, 9.5, "S0")
    c.ellipse(110, 50, 8.5, 8.5, "S2")
    c.ellipse(108, 48, 6.2, 6.0, "S3")
    c.p(107, 54, "SB"); c.p(114, 54, "SB")  # warm cheek blush
    # Expressive eyes looking thoughtfully down at the page
    for ex in (105, 112):
        c.rect(ex, 49, 3, 3, "EW")
        c.rect(ex, 50, 2, 2, "E0")
        c.p(ex + 1, 49, "E1"); c.p(ex, 49, "EW")
        c.line(ex, 48, ex + 2, 48, "E0")
    # Soft thoughtful eyebrows & gentle expression
    c.line(104, 46, 107, 46, "H0"); c.line(112, 46, 115, 46, "H0")
    c.line(108, 56, 111, 56, "SM")
    # Forehead curl tendril & tiny gold earring
    c.p(108, 42, "H0"); c.p(109, 43, "H2"); c.p(110, 44, "H0")
    c.p(118, 53, "G2")
    # Layered torso: coral scarf, mustard vest, teal sleeves & arms resting on desk!
    c.rect(98, 59, 26, 15, "M0"); c.rect(100, 60, 22, 13, "M1"); c.rect(100, 60, 11, 10, "M2")
    c.rect(101, 58, 19, 4, "R0"); c.rect(102, 59, 17, 2, "R1"); c.rect(103, 59, 8, 1, "R2")
    # Left & right teal arms bent onto desk
    c.rect(91, 62, 10, 11, "T0"); c.rect(92, 63, 8, 9, "T1"); c.rect(92, 63, 4, 7, "T2")
    c.rect(120, 62, 11, 12, "T0"); c.rect(121, 63, 9, 10, "T1")
    # Lia's brown hands resting beside notebook
    c.ellipse(94, 74, 4, 2.5, "S0"); c.ellipse(94, 74, 3, 2, "S2"); c.p(93, 73, "S3")
    c.ellipse(125, 75, 4, 2.5, "S0"); c.ellipse(125, 75, 3, 2, "S2")

    # 8. Open antique leather-bound notebook glowing softly in aqua + crumpled homework sheets!
    # Soft aqua glow radiating upward from the open notebook onto Lia's chin & desk!
    for dy in range(-18, 14):
        for dx in range(-22, 23):
            d = math.hypot(dx / 22.0, dy / 18.0)
            if d < 1.0:
                blend_p(c, 110 + dx, 78 + dy, (111, 231, 221), (1.0 - d) * 0.36)
    c.rect(88, 72, 44, 20, "C0"); c.rect(90, 73, 40, 18, "R0")
    c.rect(93, 74, 16, 15, "PF"); c.rect(111, 74, 16, 15, "PF")
    c.line(109, 74, 109, 88, "C1")
    # Sketch & glowing equation marks inside open notebook
    c.line(98, 77, 98, 86, "C0"); c.line(95, 86, 102, 86, "G1")
    c.rect(114, 79, 9, 2, "Q2"); c.rect(118, 76, 3, 9, "Q3")
    paint_sparkle(c, 119, 71, "Q3", "Q2", 2)
    paint_sparkle(c, 102, 68, "G3", "Q2", 1)

    # Crumpled math homework paper balls & flat sheet with pencil on desk
    c.rect(52, 76, 22, 14, "C0"); c.rect(53, 77, 20, 12, "W1"); c.rect(54, 78, 18, 10, "W2")
    for sy in (80, 83, 86):
        c.line(56, sy, 68, sy, "K2")
    for px, py in [(60, 88), (76, 78), (144, 77), (158, 84)]:
        c.ellipse(px, py, 5, 4, "C0"); c.ellipse(px, py, 4, 3, "W1")
        c.p(px - 2, py - 1, "W2"); c.p(px - 1, py - 1, "W2"); c.p(px + 1, py, "W0")
    return c.im.resize((480, 270), Image.Resampling.NEAREST)


def draw_prologue_2() -> Image.Image:
    """Quadro 2 — Close no caderno: desenho da Espada em forma de 1, '1 x 1 = 1' brilhando e mão pixel-art com lápis!"""
    c = PixCanvas(240, 135)
    # Warm wood tabletop with planks
    c.rect(0, 0, 240, 135, "C1")
    for wy in range(14, 135, 22):
        c.line(0, wy, 239, wy, "C0")
        c.line(0, wy + 1, 239, wy + 1, "C2")

    # Large antique leather-bound open notebook with brass corners & stitched spine
    c.rect(18, 7, 204, 92, "C0")
    c.rect(21, 10, 198, 86, "R0")
    # Decorative brass corner clasps
    for bx, by in [(21, 10), (211, 10), (21, 88), (211, 88)]:
        c.rect(bx, by, 8, 8, "G0"); c.rect(bx + 1, by + 1, 6, 6, "G2")
    # Stacked page thickness edges
    c.rect(27, 14, 186, 78, "C2")
    # Left & Right aged parchment pages with soft center gutter shadow
    c.rect(29, 13, 88, 76, "PF")
    c.rect(121, 13, 88, 76, "PF")
    c.rect(114, 13, 4, 76, (218, 196, 158, 255))
    c.rect(118, 13, 4, 76, "C1")
    c.rect(122, 13, 3, 76, (218, 196, 158, 255))
    # Faint ruled notebook lines on both pages
    for ly in range(23, 85, 8):
        c.line(35, ly, 111, ly, (222, 204, 170, 255))
        c.line(127, ly, 203, ly, (222, 204, 170, 255))

    # Left page: crisp detailed sketch of the '1'-shaped Espada Unitária + geometry arc notes!
    # Faint compass circle behind sword sketch
    for deg in range(0, 360, 10):
        rad = math.radians(deg)
        c.p(int(72 + math.cos(rad) * 24), int(50 + math.sin(rad) * 24), (196, 172, 136, 255))
    # Crisp vertical '1' blade with angled top serif beak
    c.rect(68, 22, 9, 44, "C0")
    c.rect(70, 24, 5, 40, "V2")
    c.rect(72, 25, 2, 38, "G2")
    for i in range(9):
        c.rect(68 - i, 24 + i, 5, 4, "C0")
        c.rect(69 - i, 25 + i, 3, 2, "V2")
    # Ornate golden crossguard + cyan gem + grip
    c.rect(54, 64, 37, 8, "C0"); c.rect(56, 66, 33, 4, "G1"); c.rect(58, 66, 29, 2, "G2")
    c.rect(70, 66, 5, 4, "Q1"); c.rect(71, 67, 3, 2, "Q3")
    c.rect(68, 72, 9, 9, "C0"); c.rect(70, 72, 5, 7, "C2")
    # Small marginal doodle scribbles & '=' mark
    c.rect(40, 22, 10, 2, "C1"); c.rect(40, 26, 8, 2, "C1")
    c.rect(92, 24, 10, 2, "Q1"); c.rect(92, 28, 10, 2, "Q1")

    # Right page: Soft radiant aqua-cyan glow centered on the final written '1'!
    for dy in range(-32, 33):
        for dx in range(-36, 37):
            d = math.hypot(dx / 36.0, dy / 32.0)
            if d < 1.0:
                strength = (1.0 - d * d) * 0.62
                if strength > BAYER4[(50 + dy) & 3][(174 + dx) & 3] * 0.20:
                    blend_p(c, 174 + dx, 50 + dy, (111, 231, 221), strength)
    # Crisp bold '1 x 1 = 1' using our pixel glyph painter!
    draw_pixel_glyph(c, "1", 128, 41, "C0", "C2", 2)
    draw_pixel_glyph(c, "x", 141, 41, "C0", "C2", 2)
    draw_pixel_glyph(c, "1", 153, 41, "C0", "C2", 2)
    draw_pixel_glyph(c, "=", 166, 41, "Q0", "Q2", 2)
    # The final blazing white-cyan '1' just finished by Lia's pencil!
    draw_pixel_glyph(c, "1", 180, 39, "EW", "Q0", 3)

    # Floating cyan sparkles & magic runes rising off the right page!
    for rx, ry, rsz in [(138, 24, 2), (176, 20, 3), (196, 30, 2), (146, 69, 2), (192, 72, 2), (104, 34, 2)]:
        paint_sparkle(c, rx, ry, "EW", "Q2", rsz)

    # Anatomically readable pixel-art hand of Lia holding a hexagonal yellow pencil (bottom-right)!
    # Yellow pencil angled from glowing '1' tip (190, 56) up-right to (228, 24)
    for t in range(44):
        px = int(round(190 + t * 0.86))
        py = int(round(56 - t * 0.72))
        if t < 4:
            c.rect(px, py, 2, 2, "C0")        # graphite point
        elif t < 9:
            c.rect(px - 1, py - 1, 3, 3, "PF")  # sharpened wood cone
        elif t < 38:
            c.rect(px - 2, py - 2, 5, 5, "G0")  # yellow pencil body outline
            c.rect(px - 1, py - 1, 3, 3, "G1")
            c.p(px - 1, py - 1, "G2")
        elif t < 41:
            c.rect(px - 2, py - 2, 5, 5, "V0"); c.rect(px - 1, py - 1, 3, 3, "V2")  # silver ferrule
        else:
            c.rect(px - 2, py - 2, 5, 5, "R0"); c.rect(px - 1, py - 1, 3, 3, "R2")  # pink eraser!

    # Lia's shaded warm-brown hand wrapping cleanly around the pencil + teal sleeve cuff!
    # Wrist & teal sleeve entering from bottom-right corner
    for step in range(18):
        c.rect(212 + step, 68 + step, 24, 14, "T0")
        c.rect(214 + step, 70 + step, 20, 10, "T1")
        c.rect(215 + step, 70 + step, 8, 5, "T2")
    # Palm & back of hand
    c.ellipse(214, 62, 13, 10, "S0")
    c.ellipse(214, 62, 11, 8, "S2")
    c.ellipse(211, 59, 7, 5, "S3")
    # Curled lower fingers resting beneath pencil
    for fx, fy in [(204, 65), (208, 68), (213, 70)]:
        c.ellipse(fx, fy, 4.5, 3.0, "S0"); c.ellipse(fx, fy, 3.5, 2.2, "S1"); c.p(fx - 1, fy - 1, "S2")
    # Index finger arched along top of pencil
    for t in range(11):
        fx = 200 + t
        fy = 49 + int(t * 0.35)
        c.ellipse(fx, fy, 3.2, 2.6, "S0")
        c.ellipse(fx, fy, 2.3, 1.8, "S2")
        c.p(fx - 1, fy - 1, "S3")
    # Thumb wrapping over front side of pencil
    for t in range(9):
        tx = 199 + t
        ty = 57 + int(t * 0.15)
        c.ellipse(tx, ty, 3.4, 2.5, "S0")
        c.ellipse(tx, ty, 2.5, 1.7, "S2")
        c.p(tx - 1, ty - 1, "S3")

    return c.im.resize((480, 270), Image.Resampling.NEAREST)


def draw_prologue_3() -> Image.Image:
    """Quadro 3 — A queda no túnel de luz: vórtice Bayer dithered, números girando, Lia dinâmica e Borrão espreitando!"""
    c = PixCanvas(240, 135)
    vortex_pal = [
        (20, 14, 48, 255),
        (28, 46, 98, 255),
        (38, 112, 148, 255),
        (78, 198, 206, 255),
        (168, 246, 240, 255),
        (255, 242, 186, 255),
    ]
    # 1. Swirling magical perspective vortex with ordered Bayer dithering!
    for y in range(135):
        row = BAYER4[y & 3]
        for x in range(240):
            dx = x - 120
            dy = (y - 54) * 1.15
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Radial bright speed streaks + spiraling depth gradient
            ray = 0.5 + 0.5 * math.sin(ang * 8.0 + d * 0.09)
            depth = max(0.0, min(1.0, 1.0 - d / 138.0))
            val = min(0.999, depth * 0.82 + ray * 0.24) * (len(vortex_pal) - 1)
            idx = int(val)
            frac = val - idx
            c.px[x, y] = vortex_pal[min(len(vortex_pal) - 1, idx + 1)] if frac > row[x & 3] else vortex_pal[idx]

    # 2. Floating golden outlined numbers (1..6) & math operators swirling around the tunnel!
    glyphs = [
        ("1", 34, 20, 2), ("2", 188, 18, 2), ("3", 44, 68, 2),
        ("4", 174, 54, 2), ("5", 72, 14, 1), ("6", 156, 22, 1),
        ("+", 62, 46, 2), ("=", 160, 74, 2), ("x", 22, 48, 1), ("-", 206, 40, 1),
    ]
    for ch, gx, gy, gs in glyphs:
        draw_pixel_glyph(c, ch, gx, gy, "G3" if gs == 2 else "G2", "I0", gs)

    # 3. Dynamic tumbling Lia mid-air (streaming upward spiral curls, billowing coral scarf, expressive face!)
    cx, cy = 120, 52
    # Outstretched teal arms & warm brown hands reaching for balance
    c.line(cx - 8, cy + 8, cx - 26, cy - 2, "T0"); c.line(cx - 8, cy + 9, cx - 25, cy - 1, "T1")
    c.line(cx - 8, cy + 10, cx - 25, cy, "T1"); c.line(cx - 8, cy + 7, cx - 25, cy - 3, "T2")
    c.ellipse(cx - 27, cy - 2, 3.2, 2.8, "S0"); c.ellipse(cx - 27, cy - 2, 2.2, 2.0, "S2")
    c.line(cx + 8, cy + 8, cx + 26, cy - 4, "T0"); c.line(cx + 8, cy + 9, cx + 25, cy - 3, "T1")
    c.line(cx + 8, cy + 10, cx + 25, cy - 2, "T1"); c.line(cx + 8, cy + 7, cx + 25, cy - 5, "T2")
    c.ellipse(cx + 27, cy - 4, 3.2, 2.8, "S0"); c.ellipse(cx + 27, cy - 4, 2.2, 2.0, "S2")

    # Kicked foreshortened denim legs & brown adventurer boots
    c.rect(cx - 10, cy + 20, 7, 13, "P0"); c.rect(cx - 9, cy + 21, 5, 10, "P1")
    c.rect(cx - 12, cy + 31, 8, 5, "B0"); c.rect(cx - 11, cy + 32, 6, 3, "B2")
    c.rect(cx + 4, cy + 18, 7, 11, "P0"); c.rect(cx + 5, cy + 19, 5, 9, "P1")
    c.rect(cx + 5, cy + 27, 8, 5, "B0"); c.rect(cx + 6, cy + 28, 6, 3, "B2")

    # Shaded mustard vest + leather belt & wooden dice pouch
    c.rect(cx - 9, cy + 5, 18, 16, "M0")
    c.rect(cx - 8, cy + 6, 16, 14, "M1")
    c.rect(cx - 7, cy + 6, 8, 10, "M2")
    c.rect(cx - 9, cy + 17, 18, 3, "B0"); c.rect(cx + 3, cy + 16, 5, 5, "B0"); c.rect(cx + 4, cy + 17, 3, 3, "B2")

    # Billowing shaded S-curve coral scarf flying upward on both sides!
    for side in (-1, 1):
        for t in range(18):
            sx = cx + side * (6 + t)
            sy = cy + 5 - int(t * 0.7 + math.sin(t * 0.45) * 3)
            c.rect(sx - 1, sy - 1, 4, 4, "R0")
            c.rect(sx, sy, 2, 2, "R1")
            if t % 3 == 0:
                c.p(sx, sy, "R2")
    c.rect(cx - 8, cy + 4, 16, 4, "R0"); c.rect(cx - 7, cy + 5, 14, 2, "R1")

    # Streaming upward curly hair & surprised expressive face!
    paint_curly_hair_volume(c, cx, cy - 8, 15, 13, backlit=False, wind_up=True)
    c.ellipse(cx, cy - 3, 8.5, 8.2, "S0"); c.ellipse(cx, cy - 3, 7.5, 7.2, "S2"); c.ellipse(cx - 1, cy - 5, 5, 4.5, "S3")
    # Wide surprised eyes + raised brows + cute 'o' mouth!
    for ex in (cx - 5, cx + 2):
        c.rect(ex, cy - 5, 3, 3, "EW"); c.rect(ex + 1, cy - 4, 2, 2, "E0"); c.p(ex, cy - 5, "EW")
        c.line(ex, cy - 7, ex + 2, cy - 7, "H0")
    c.ellipse(cx, cy + 1, 2.2, 2.4, "R0"); c.p(cx, cy + 1, "R1")

    # 4. Ominous glossy purple Borrão ink tendril & drop watching from bottom-right corner!
    for t in range(28):
        ix = 239 - t
        iy = 98 - int(math.sin(t * 0.14) * 16 + t * 0.35)
        r = max(3, 14 - t // 3)
        c.ellipse(ix, iy, r, r, "I0")
    c.ellipse(216, 78, 15, 14, "I0")
    c.ellipse(216, 78, 13, 12, "I1")
    c.ellipse(222, 88, 16, 12, "I1")
    # Glossy violet specular rim & wet highlight
    c.ellipse(210, 72, 4, 3, "I2"); c.p(209, 71, "EW")
    # Watching luminous narrow pale-yellow eyes!
    c.rect(208, 78, 5, 2, "G2"); c.p(209, 78, "G3")
    c.rect(217, 78, 5, 2, "G2"); c.p(218, 78, "G3")
    return c.im.resize((480, 270), Image.Resampling.NEAREST)


def draw_sanctuary_sword_scene() -> Image.Image:
    """Zona 6 full-screen illustration: Sanctuary columns, blended golden shaft, Lia raising the gleaming '1' sword with both hands!"""
    c = PixCanvas(240, 135)
    # 1. Atmospheric dark twilight-teal sanctuary backdrop with stone column silhouettes
    dither_grad_v(c, 0, 0, 240, 135, [(16, 20, 34), (24, 34, 52), (34, 50, 68)])
    # Silhouetted ancient carved sanctuary columns framing left & right
    for px in (14, 202):
        c.rect(px, 0, 24, 108, (22, 28, 44, 255))
        c.rect(px + 2, 0, 5, 108, (40, 52, 74, 255))
        c.rect(px - 3, 18, 30, 5, (34, 44, 64, 255))
        c.rect(px - 3, 86, 30, 5, (34, 44, 64, 255))

    # 2. Radiant soft-blended golden sunbeam pouring straight down center!
    for y in range(112):
        half_w = 24 + y * 0.28
        for x in range(max(0, int(120 - half_w)), min(240, int(120 + half_w))):
            dist = abs(x - 120) / max(1.0, half_w)
            if dist < 1.0:
                strength = (1.0 - dist * dist) * 0.85
                if strength > BAYER4[y & 3][x & 3] * 0.25:
                    col = (255, 248, 204) if dist < 0.35 else (246, 198, 92)
                    blend_p(c, x, y, col, strength)

    # 3. Massive gleaming silver-and-gold '1'-shaped Espada Unitária held straight up!
    for dy in range(-28, 28):
        for dx in range(-18, 19):
            d = math.hypot(dx / 18.0, dy / 28.0)
            if d < 1.0:
                blend_p(c, 120 + dx, 26 + dy, (218, 255, 250), (1.0 - d) * 0.45)
    # Beveled silver '1' blade + sharp angled top serif beak
    c.rect(115, 4, 10, 38, "V0")
    c.rect(116, 5, 8, 36, "V1")
    c.rect(117, 6, 5, 34, "V2")
    c.rect(119, 7, 2, 32, "EW")
    for i in range(9):
        c.rect(115 - i, 7 + i, 5, 4, "V0")
        c.rect(116 - i, 8 + i, 3, 2, "V2")
    # Ornate golden crossguard ('1' horizontal base) with glowing aqua gem!
    c.rect(103, 40, 34, 8, "G0")
    c.rect(105, 41, 30, 6, "G1")
    c.rect(106, 42, 28, 2, "G3")
    c.rect(117, 41, 6, 6, "Q0"); c.rect(118, 42, 4, 4, "Q2"); c.p(119, 43, "EW")
    # Leather grip hilt
    c.rect(117, 48, 6, 13, "C0"); c.rect(118, 48, 4, 12, "C2")

    # 4. Lia below with BOTH teal-sleeved arms sweeping cleanly UP in a triumphant U-arc past her curls!
    arm_pts_by_side = []
    for side in (-1, 1):
        pts = []
        for t in range(32):
            frac = t / 31.0
            # Wide heroic shoulder-to-elbow sweep clearing her curls, then angling smoothly in to the grip!
            ax = int(round(120 + side * (16 + math.sin(frac * math.pi) * 14 - frac * 11)))
            ay = int(round(90 - frac * 37))
            pts.append((ax, ay))
        arm_pts_by_side.append((side, pts))
    # Two-pass smooth sleeves (Pass 1 outline, Pass 2 teal fill, Pass 3 highlight — zero striping!)
    for _side, pts in arm_pts_by_side:
        for ax, ay in pts:
            c.ellipse(ax, ay, 4.4, 3.8, "T0")
    for _side, pts in arm_pts_by_side:
        for ax, ay in pts:
            c.ellipse(ax, ay, 3.2, 2.7, "T1")
    for side, pts in arm_pts_by_side:
        for ax, ay in pts[::2]:
            c.p(ax - side, ay - 1, "T2")
        # Hands gripping the hilt cleanly one above the other (y=51 and y=56)!
        hx = 120 + side * 2
        hy = 51 if side == -1 else 56
        c.ellipse(hx, hy, 4.0, 3.2, "S0")
        c.ellipse(hx, hy, 3.0, 2.3, "S2")
        c.p(hx - 1, hy - 1, "S3")

    # Voluminous backlit cascading spiral curls + golden halo rim!
    paint_curly_hair_volume(c, 120, 79, 16, 13, backlit=True)
    # Sculpted determined face tilted up looking toward the sword!
    c.ellipse(120, 80, 9.2, 8.8, "S0"); c.ellipse(120, 80, 8.2, 7.8, "S2"); c.ellipse(119, 78, 5.8, 5.2, "S3")
    c.p(114, 83, "SB"); c.p(126, 83, "SB")
    # Bright determined eyes gazing up with sparkle catchlights!
    for ex in (114, 123):
        c.rect(ex, 77, 3, 4, "EW")
        c.rect(ex, 77, 3, 3, "E1")
        c.rect(ex + 1, 77, 2, 2, "E0")
        c.p(ex, 77, "EW")
        c.line(ex, 76, ex + 2, 76, "E0")
    c.line(114, 74, 117, 75, "H0"); c.line(123, 75, 126, 74, "H0")
    c.line(118, 85, 122, 85, "SM"); c.p(123, 84, "SM")
    # Forehead curl & tiny golden earrings
    c.p(119, 72, "H0"); c.p(120, 73, "H2"); c.p(119, 74, "H0")
    c.p(111, 82, "G2"); c.p(129, 82, "G2")

    # Mustard vest & flowing sunlit coral scarf
    c.rect(107, 88, 26, 20, "M0"); c.rect(109, 89, 22, 18, "M1"); c.rect(111, 89, 10, 14, "M2")
    c.rect(110, 87, 20, 4, "R0"); c.rect(111, 88, 18, 2, "R1"); c.rect(113, 88, 10, 1, "R2")
    # Billowing scarf tail catching breeze
    c.line(130, 89, 144, 94, "R0"); c.line(130, 90, 143, 95, "R1"); c.line(130, 91, 141, 96, "R2")

    # Swirling cyan magic sparkles & floating white sanctuary petals
    for sx, sy, sr in [(84, 24, 3), (156, 22, 3), (76, 58, 2), (164, 54, 2), (92, 80, 2), (148, 78, 2)]:
        paint_sparkle(c, sx, sy, "EW", "Q2", sr)
    for px, py in [(48, 30), (62, 74), (178, 38), (192, 70), (54, 52), (184, 86)]:
        c.rect(px, py, 3, 2, "EW"); c.p(px + 2, py + 1, "Q3")
    return c.im.resize((480, 270), Image.Resampling.NEAREST)


def draw_ending_1() -> Image.Image:
    """Final Quadro 1 — Tobias curado: golem esculpido com '=' azul-água brilhando e bolhas/fios do Borrão se dissipando."""
    c = PixCanvas(240, 135)
    # 1. Radiant rose-gold sunset sky with wispy sunlit clouds & soft light rays
    dither_grad_v(c, 0, 0, 240, 96, [
        (118, 62, 114),
        (188, 86, 104),
        (240, 144, 92),
        (255, 206, 128),
        (255, 236, 174),
    ])
    for cx, cy, rx in [(42, 26, 26), (196, 24, 28), (74, 48, 18), (178, 54, 20)]:
        c.ellipse(cx, cy, rx, 5, (255, 174, 128, 255))
        c.ellipse(cx - 2, cy - 2, rx - 5, 3, "G2")
    # Mossy sunset cliff ground
    c.rect(0, 92, 240, 43, "N1"); c.rect(0, 92, 240, 5, "N2")
    for fx, fy in [(28, 96), (62, 98), (186, 97), (214, 95)]:
        draw_flower(c, fx, fy, "G2")

    # 2. Hero sculpted stone Tobias centered!
    paint_tobias_sculpted(c, 118, 66, cured=True)

    # 3. Wispy dissolving purple Borrão ink tendrils & glossy bubbles lifting off his chest into sparkles!
    for t in range(18):
        wx = int(136 + t * 2.2)
        wy = int(68 - t * 2.4 + math.sin(t * 0.5) * 4)
        blend_p(c, wx, wy, (94, 62, 146), 0.45)
        blend_p(c, wx + 1, wy, (59, 42, 90), 0.35)
    for bx, by, br in [(148, 54, 6.5), (164, 39, 5.2), (178, 24, 4.2), (156, 21, 3.2), (194, 15, 2.5)]:
        c.ellipse(bx, by, br, br, "I0")
        c.ellipse(bx, by, max(1, br - 1.0), max(1, br - 1.0), "I1")
        c.ellipse(bx - br * 0.28, by - br * 0.28, max(1, br * 0.35), max(1, br * 0.35), "I2")
        c.p(int(bx - br * 0.3), int(by - br * 0.3), "EW")
    # Dissolving aqua & gold sparkles where ink evaporates
    for sx, sy in [(186, 12), (202, 18), (168, 12), (96, 52), (144, 72)]:
        paint_sparkle(c, sx, sy, "EW", "Q2", 2)
    return c.im.resize((480, 270), Image.Resampling.NEAREST)


def draw_ending_2() -> Image.Image:
    """Final Quadro 2 — O Arco se abre: vista panorâmica dos vales, rio dourado, Portal do Igual e os três heróis de costas!"""
    c = PixCanvas(240, 135)
    # 1. Sweeping warm sky transitioning from soft twilight blue to golden peach horizon
    dither_grad_v(c, 0, 0, 240, 90, [
        (86, 118, 178),
        (132, 156, 206),
        (214, 168, 162),
        (255, 204, 138),
        (255, 232, 172),
    ])
    for cx, cy, rx in [(72, 22, 24), (168, 20, 26), (120, 32, 18)]:
        c.ellipse(cx, cy, rx, 5, (255, 224, 182, 255))
        c.ellipse(cx - 2, cy - 2, rx - 6, 2.5, "EW")

    # 2. Layered panoramic colorful valleys & winding golden sunlit river!
    for x in range(240):
        y1 = 58 + int(math.sin(x * 0.032) * 8 + math.cos(x * 0.07) * 3)
        y2 = 70 + int(math.cos(x * 0.042) * 7)
        y3 = 80 + int(math.sin(x * 0.055 + 1.2) * 5)
        c.rect(x, y1, 1, 135 - y1, (124, 104, 162, 255))
        c.rect(x, y2, 1, 135 - y2, (86, 144, 118, 255))
        c.rect(x, y3, 1, 135 - y3, (74, 128, 72, 255))
    # Glittering golden river winding from distant Portal toward foreground
    for ry in range(62, 90):
        frac = (ry - 62) / 28.0
        rx = int(120 + math.sin(frac * 4.2) * (10 + frac * 18))
        rw = int(2 + frac * 7)
        c.rect(rx - rw // 2, ry, rw, 1, "G2")
        if ry % 2 == 0:
            c.p(rx, ry, "G3")

    # Radiant shining Portal do Igual ('=') beaming on the distant central ridge!
    for dy in range(-18, 19):
        for dx in range(-18, 19):
            d = math.hypot(dx, dy)
            if d < 18:
                blend_p(c, 120 + dx, 46 + dy, (111, 231, 221), (1.0 - d / 18.0) * 0.55)
    c.ellipse(120, 46, 11, 11, "Q1"); c.ellipse(120, 46, 7, 7, "Q2"); c.ellipse(120, 46, 4, 4, "Q3")
    c.rect(116, 44, 8, 2, "EW"); c.rect(116, 47, 8, 2, "EW")

    # 3. Monumental carved Stone Arch pillars framing left & right (beveled blocks + ivy + sunset rim!)
    for px, is_left in [(10, True), (206, False)]:
        c.rect(px, 6, 24, 88, "K0")
        c.rect(px + 2, 8, 20, 84, "K1")
        c.rect(px + (3 if is_left else 2), 8, 16, 84, "K2")
        # Inner sunset rim highlight
        rim_x = px + 19 if is_left else px + 2
        c.rect(rim_x, 8, 3, 84, "K3")
        c.rect(rim_x + (1 if is_left else 0), 12, 1, 76, "G2")
        # Masonry block lines
        for by in range(18, 88, 14):
            c.line(px + 2, by, px + 21, by, "K0")
            c.line(px + 2, by + 1, px + 20, by + 1, "K3")
        # Decorative carved top capital & draped emerald ivy
        c.rect(px - 2, 4, 28, 7, "K0"); c.rect(px, 5, 24, 5, "K2"); c.rect(px, 5, 24, 2, "K3")
        c.shaded_ellipse(px + (16 if is_left else 8), 16, 8, 5, "N0", "N1", "N2")
        c.shaded_ellipse(px + (18 if is_left else 6), 24, 6, 5, "N0", "N1", "N2")
        c.shaded_ellipse(px + (6 if is_left else 18), 78, 7, 4, "N0", "N1", "N2")

    # 4. Foreground sunlit wildflower cliff meadow
    c.rect(0, 88, 240, 47, "N2"); c.rect(0, 88, 240, 4, "N3")
    for fx, fy in [(44, 92), (96, 94), (144, 93), (196, 92)]:
        draw_flower(c, fx, fy, "G2")

    # 5. Detailed pixel-art back views of the three heroes standing side by side!
    # --- ARQUIMEDES (left, x=72) — sculpted rounded shoulders, boots, coat drape & cane! ---
    ax = 72
    c.ellipse(ax, 92, 11, 2.5, "N0")
    # Pants & boots
    c.rect(ax - 5, 86, 4, 6, "C0"); c.rect(ax - 4, 86, 2, 5, "C1")
    c.rect(ax + 1, 86, 4, 6, "C0"); c.rect(ax + 2, 86, 2, 5, "C1")
    # Sculpted rounded shoulders & warm tweed coat flaring slightly at hem + arms at sides!
    c.ellipse(ax, 74, 10.5, 6.5, "C0")
    c.rect(ax - 9, 73, 18, 14, "C0")
    c.ellipse(ax, 74, 9.2, 5.5, "C2")
    c.rect(ax - 8, 73, 16, 13, "C2")
    c.rect(ax - 7, 73, 6, 12, "C3")
    c.line(ax - 8, 82, ax + 7, 82, "C1")  # coat belt seam
    # Right arm reaching slightly out to hold tall wooden ruler-cane!
    c.rect(ax + 7, 74, 5, 4, "C0"); c.rect(ax + 7, 75, 4, 2, "C2"); c.p(ax + 10, 75, "AS")
    # Fluffy white hair wisps tucked cleanly under wide woven straw hat!
    c.ellipse(ax, 67, 6.5, 4.0, "W0"); c.ellipse(ax, 67, 5.5, 3.2, "W1"); c.ellipse(ax - 1, 66, 3.5, 2.0, "W2")
    # Woven straw hat with red ribbon
    c.ellipse(ax, 64, 11.5, 3.4, "C0"); c.ellipse(ax, 63.5, 10.2, 2.6, "A1"); c.ellipse(ax - 2, 63, 5, 1.3, "A2")
    c.ellipse(ax, 60.5, 6.4, 3.8, "C0"); c.ellipse(ax, 60.5, 5.4, 3.0, "A1"); c.ellipse(ax - 1, 59.5, 3, 1.5, "A2")
    c.rect(ax - 5, 62, 10, 2, "R0"); c.rect(ax - 4, 62, 8, 1, "R1")
    # Tall wooden ruler cane held cleanly in right hand
    c.line(ax + 11, 60, ax + 13, 92, "C0"); c.line(ax + 12, 60, ax + 14, 92, "A1")
    for ry in range(64, 88, 4):
        c.p(ax + 11, ry, "C0")

    # --- LIA (center, x=116) ---
    lx = 116
    c.ellipse(lx, 92, 10, 2, "N0")
    # Boots & denim legs
    c.rect(lx - 5, 84, 4, 8, "P0"); c.rect(lx - 4, 84, 2, 7, "P1"); c.rect(lx - 5, 89, 4, 3, "B0")
    c.rect(lx + 1, 84, 4, 8, "P0"); c.rect(lx + 2, 84, 2, 7, "P1"); c.rect(lx + 1, 89, 4, 3, "B0")
    # Mustard vest, teal sleeves & belt pouch
    c.rect(lx - 6, 70, 12, 15, "M0"); c.rect(lx - 5, 71, 10, 13, "M1"); c.rect(lx - 4, 71, 5, 10, "M2")
    c.rect(lx - 9, 72, 3, 8, "T0"); c.rect(lx - 8, 73, 2, 6, "T1")
    c.rect(lx + 6, 71, 4, 8, "T0"); c.rect(lx + 6, 72, 3, 6, "T1")
    c.rect(lx - 6, 82, 12, 2, "B0"); c.rect(lx + 2, 81, 4, 4, "B2")
    # Billowing coral scarf tails catching the valley wind!
    c.rect(lx - 5, 69, 10, 3, "R0"); c.rect(lx - 4, 70, 8, 2, "R1")
    c.line(lx - 4, 72, lx - 11, 79, "R0"); c.line(lx - 3, 72, lx - 10, 78, "R1"); c.line(lx - 2, 72, lx - 9, 77, "R2")
    # Backlit sculpted cascading curly hair!
    paint_curly_hair_volume(c, lx, 62, 10, 9, backlit=True)
    # Gleaming '1'-shaped Espada Unitária held proudly at her right side!
    c.rect(lx + 10, 50, 5, 25, "V0"); c.rect(lx + 11, 51, 3, 23, "V2"); c.p(lx + 12, 52, "EW")
    c.line(lx + 10, 52, lx + 7, 56, "V0"); c.line(lx + 10, 53, lx + 8, 56, "V2")
    c.rect(lx + 7, 73, 11, 4, "G0"); c.rect(lx + 8, 74, 9, 2, "G2"); c.p(lx + 12, 74, "Q3")

    # --- TOBIAS (right, x=166) ---
    tx = 166
    c.ellipse(tx, 92, 18, 3, "N0")
    c.shaded_ellipse(tx - 15, 74, 6, 8, "K1", "K2", "K3", "K0")
    c.shaded_ellipse(tx + 15, 74, 6, 8, "K1", "K2", "K3", "K0")
    c.shaded_ellipse(tx, 74, 17, 15, "K1", "K2", "K3", "K0")
    c.shaded_ellipse(tx, 54, 11, 9, "K1", "K2", "K3", "K0")
    c.shaded_ellipse(tx - 4, 46, 6, 3, "N0", "N1", "N2")
    c.p(tx - 5, 45, "EW"); c.p(tx - 2, 46, "G2")
    # Subtle warm sunset rim on Tobias's upper shoulders & glowing aqua aura peeking around his chest!
    c.rect(tx - 5, 71, 10, 2, "Q2"); c.rect(tx - 5, 75, 10, 2, "Q2")
    return c.im.resize((480, 270), Image.Resampling.NEAREST)


def draw_ending_3() -> Image.Image:
    """Final Quadro 3 — O caderno: Lia (esq, 3/4) estende o caderno de couro e Arquimedes (dir, 3/4) o reconhece surpreso!"""
    c = PixCanvas(240, 135)
    # 1. Warm golden-hour cliffside backdrop with distant Stone Arch & cypress silhouettes!
    dither_grad_v(c, 0, 0, 240, 110, [
        (134, 70, 96),
        (198, 104, 86),
        (244, 158, 96),
        (255, 208, 134),
        (255, 232, 168),
    ])
    c.rect(0, 92, 240, 43, (124, 156, 66, 255))
    # Subtle warm silhouetted sunset clouds & distant trees behind them
    for cx, cy, rx in [(44, 20, 24), (194, 18, 22), (118, 26, 20)]:
        c.ellipse(cx, cy, rx, 5, (255, 182, 128, 255))
        c.ellipse(cx - 2, cy - 2, rx - 5, 2.5, "G2")
    for x in range(240):
        yh = 82 + int(math.sin(x * 0.035) * 6)
        c.rect(x, yh, 1, 16, (148, 118, 114, 255))

    # 2. LIA (left, x=58) in sculpted 3/4 profile holding out the antique leather notebook!
    lx = 58
    # Layered torso (mustard vest, teal sleeve, coral scarf)
    c.rect(lx - 15, 64, 30, 34, "M0"); c.rect(lx - 13, 65, 26, 32, "M1"); c.rect(lx - 12, 65, 13, 24, "M2")
    c.rect(lx - 20, 67, 8, 22, "T0"); c.rect(lx - 19, 68, 6, 20, "T1"); c.rect(lx - 18, 68, 3, 16, "T2")
    # Coral scarf knotted neatly with shaded folds
    c.rect(lx - 12, 61, 24, 6, "R0"); c.rect(lx - 11, 62, 22, 4, "R1"); c.rect(lx - 10, 62, 12, 2, "R2")
    c.rect(lx - 14, 66, 6, 12, "R0"); c.rect(lx - 13, 66, 4, 11, "R1"); c.p(lx - 12, 68, "R2")

    # Sculpted cascading curly hair (3/4 view — rich layered S-waves, zero solid circle blob!)
    paint_curly_hair_volume(c, lx - 3, 44, 19, 17, backlit=False)
    # Warm sunset rim along top/right edge of Lia's curls
    for rx, ry in [(lx + 10, 32), (lx + 14, 38), (lx + 12, 44), (lx + 4, 29)]:
        c.rect(rx, ry, 2, 2, "H4")
    # Expressive sculpted 3/4 face looking right toward Arquimedes!
    c.ellipse(lx + 4, 48, 10.5, 11.2, "S0")
    c.ellipse(lx + 4, 48, 9.5, 10.2, "S2")
    c.ellipse(lx + 6, 46, 6.5, 6.5, "S3")
    c.p(lx + 9, 52, "SB"); c.p(lx + 10, 52, "SB")  # warm cheek blush
    # Expressive bright 3/4 eyes (left eye larger, far right eye slightly foreshortened)
    c.rect(lx + 3, 45, 4, 4, "EW"); c.rect(lx + 4, 45, 3, 4, "E1"); c.rect(lx + 5, 46, 2, 2, "E0"); c.p(lx + 4, 45, "EW")
    c.line(lx + 3, 44, lx + 6, 44, "E0")
    c.rect(lx + 10, 45, 3, 4, "EW"); c.rect(lx + 11, 45, 2, 4, "E1"); c.rect(lx + 11, 46, 2, 2, "E0"); c.p(lx + 10, 45, "EW")
    c.line(lx + 10, 44, lx + 12, 44, "E0")
    # Gentle raised eyebrows, cute nose & warm curious smile
    c.line(lx + 3, 42, lx + 6, 42, "H0"); c.line(lx + 10, 42, lx + 12, 42, "H0")
    c.p(lx + 9, 49, "S1"); c.line(lx + 5, 54, lx + 9, 54, "SM"); c.p(lx + 10, 53, "SM")
    # Iconic forehead curl & golden hoop earring!
    c.p(lx + 7, 38, "H0"); c.p(lx + 8, 39, "H2"); c.p(lx + 9, 40, "H0")
    c.rect(lx - 4, 52, 2, 2, "G2"); c.p(lx - 4, 52, "G3")

    # Lia's extended teal arm (two-pass smooth sleeve -> zero striping!) & warm-brown hands holding out the notebook!
    lia_arm_pts = [(lx + 10 + t, 72 - int(t * 0.22)) for t in range(28)]
    for ax, ay in lia_arm_pts:
        c.ellipse(ax, ay, 4.4, 3.8, "T0")
    for ax, ay in lia_arm_pts:
        c.ellipse(ax, ay, 3.3, 2.7, "T1")
    for ax, ay in lia_arm_pts[::2]:
        c.p(ax, ay - 2, "T2")
    # Antique leather-bound notebook held firmly between them at (104..136, 52..78)!
    for dy in range(-18, 19):
        for dx in range(-22, 23):
            d = math.hypot(dx / 22.0, dy / 18.0)
            if d < 1.0:
                blend_p(c, 118 + dx, 65 + dy, (255, 238, 168), (1.0 - d) * 0.30)
    c.rect(101, 52, 34, 27, "C0")
    c.rect(103, 54, 30, 23, "R0")
    c.rect(103, 54, 5, 23, "C1")
    c.rect(108, 56, 23, 19, "R1")
    for bx, by in [(103, 54), (128, 54), (103, 72), (128, 72)]:
        c.rect(bx, by, 5, 5, "G0"); c.rect(bx + 1, by + 1, 3, 3, "G2")
    c.rect(111, 59, 17, 13, "G0"); c.rect(112, 60, 15, 11, "G2")
    draw_pixel_glyph(c, "1", 118, 62, "R0", "G1", 1)
    c.rect(133, 55, 3, 21, "PF"); c.line(134, 55, 134, 75, "C2")
    c.rect(120, 77, 3, 7, "R1"); c.p(121, 83, "R0")
    c.ellipse(100, 66, 4.5, 4.0, "S0"); c.ellipse(100, 66, 3.5, 3.0, "S2"); c.p(99, 65, "S3")
    c.ellipse(112, 78, 5.0, 3.2, "S0"); c.ellipse(112, 78, 4.0, 2.3, "S2")

    # 3. ARQUIMEDES (right, x=182) with natural rounded shoulders & smooth reaching sleeve!
    qx = 182
    # Sculpted rounded jacket shoulders & cozy tweed torso (zero boxy square corners!)
    c.ellipse(qx, 74, 20, 10, "C0")
    c.rect(qx - 18, 74, 36, 26, "C0")
    c.ellipse(qx, 74, 18.5, 8.8, "C2")
    c.rect(qx - 16, 74, 32, 25, "C2")
    c.ellipse(qx - 5, 73, 10, 6, "C3")
    c.rect(qx - 15, 74, 11, 24, "C3")
    # Crisp plaid vest V-inset & coat lapels
    for py in range(72, 96, 4):
        for px in range(qx - 11, qx + 3, 4):
            c.p(px, py, "PL"); c.p(px + 2, py + 2, "PG")
    c.line(qx - 11, 70, qx - 11, 97, "C1"); c.line(qx + 3, 70, qx + 3, 97, "C1")
    # Smooth two-pass reaching sleeve of Arquimedes (zero striping!)
    arq_arm_pts = [(qx - 14 - t, 76 - int(t * 0.45)) for t in range(20)]
    for hx, hy in arq_arm_pts:
        c.ellipse(hx, hy, 4.4, 3.8, "C0")
    for hx, hy in arq_arm_pts:
        c.ellipse(hx, hy, 3.3, 2.7, "C2")
    for hx, hy in arq_arm_pts[::2]:
        c.p(hx, hy - 2, "C3")
    c.ellipse(qx - 35, 67, 4.8, 4.2, "C0"); c.ellipse(qx - 35, 67, 3.8, 3.2, "AS"); c.p(qx - 37, 65, "EW")

    # Sculpted 3/4 head facing left toward the notebook
    c.ellipse(qx - 2, 48, 11.5, 11.5, "C0")
    c.ellipse(qx - 2, 48, 10.5, 10.5, "AD")
    c.ellipse(qx - 3, 47, 9.2, 9.2, "AS")
    c.ellipse(qx - 6, 51, 2.4, 1.8, "AR")  # rosy nose
    c.ellipse(qx + 4, 52, 2.2, 1.5, "AR")  # rosy cheek
    # Lush sculpted layered white beard & mustache (zero plain white ball!)
    for bx, by, rx, ry in [(qx - 3, 61, 10, 7.5), (qx - 9, 59, 6, 5.5), (qx + 4, 59, 6, 5.5), (qx - 4, 66, 7.5, 5)]:
        c.ellipse(bx, by, rx + 1.0, ry + 1.0, "W0")
    for bx, by, rx, ry in [(qx - 3, 61, 9.2, 6.8), (qx - 9, 59, 5.2, 4.8), (qx + 4, 59, 5.2, 4.8), (qx - 4, 66, 6.8, 4.2)]:
        c.ellipse(bx, by, rx, ry, "W1")
    c.ellipse(qx - 5, 59, 6.5, 4.2, "W2"); c.ellipse(qx - 2, 63, 4.5, 3.2, "W2")
    # Mustache & surprised open 'o' mouth peeking under mustache!
    c.ellipse(qx - 8, 54, 4.5, 2.0, "W2"); c.ellipse(qx - 1, 54, 4.5, 2.0, "W2")
    c.ellipse(qx - 5, 57, 2.4, 2.2, "R0"); c.p(qx - 5, 57, "R1")

    # Glinting brass-rimmed spectacles with wide startled eyes & raised bushy white eyebrows!
    for ex in (qx - 11, qx - 1):
        c.ellipse(ex, 46, 4.2, 4.0, "G0")
        c.ellipse(ex, 46, 3.2, 3.0, "Q3")
        c.rect(ex - 1, 45, 2, 2, "E0")
        c.p(ex - 2, 44, "EW")
    c.line(qx - 7, 46, qx - 5, 46, "G0")
    # High raised bushy white eyebrows!
    c.rect(qx - 14, 39, 6, 2, "W2"); c.p(qx - 13, 38, "W2")
    c.rect(qx - 4, 39, 6, 2, "W2"); c.p(qx - 2, 38, "W2")

    # Detailed woven straw hat with angled brim, straw texture & red band!
    c.ellipse(qx, 36, 22, 5.5, "C0")
    c.ellipse(qx, 35.5, 20.5, 4.4, "A0")
    c.ellipse(qx - 1, 34.8, 19.0, 3.4, "A1")
    c.ellipse(qx - 4, 34.0, 11.0, 2.0, "A2")
    c.ellipse(qx, 29, 12.0, 6.8, "C0")
    c.ellipse(qx, 29, 10.8, 5.8, "A1")
    c.ellipse(qx - 2, 27.5, 7.0, 3.6, "A2")
    c.rect(qx - 10, 32, 20, 3, "R0"); c.rect(qx - 9, 32, 18, 2, "R1")
    for sx in range(qx - 8, qx + 9, 3):
        c.p(sx, 28, "A0")

    # Crisp stylized surprise shock marks above Arquimedes!
    c.rect(qx - 24, 14, 4, 11, "C0"); c.rect(qx - 23, 15, 2, 9, "G3")
    c.rect(qx - 24, 27, 4, 4, "C0"); c.rect(qx - 23, 28, 2, 2, "G3")
    c.line(qx - 15, 16, qx - 12, 21, "G3"); c.line(qx - 31, 20, qx - 27, 23, "G3")
    return c.im.resize((480, 270), Image.Resampling.NEAREST)


def draw_ending_4() -> Image.Image:
    """Final Quadro 4 — Cartão elegante de encerramento com brasão dourado da Espada Unitária, Vale das Somas e gota viscosa do Borrão!"""
    c = PixCanvas(240, 135)
    # 1. Deep velvety twilight starry sky (ordered Bayer dither!)
    dither_grad_v(c, 0, 0, 240, 135, [
        (16, 10, 32),
        (26, 16, 52),
        (42, 26, 74),
        (60, 36, 92),
    ])
    # Twinkling stars & delicate constellation dots
    rng = random.Random(108)
    for _ in range(44):
        sx = rng.randint(6, 234)
        sy = rng.randint(6, 86)
        c.p(sx, sy, "G3" if rng.random() < 0.45 else "Q2")
    for sx, sy in [(32, 24), (72, 16), (168, 22), (218, 52), (56, 62)]:
        paint_sparkle(c, sx, sy, "EW", "Q2", 2)

    # Misty dark silhouette of 'O Vale das Somas' mountains along lower horizon!
    for x in range(240):
        m1 = 78 + int(math.sin(x * 0.028) * 10 + math.cos(x * 0.06) * 5)
        m2 = 86 + int(math.cos(x * 0.036 + 1.0) * 7)
        c.rect(x, m1, 1, 135 - m1, (32, 22, 58, 255))
        c.rect(x, m2, 1, 135 - m2, (22, 16, 42, 255))

    # 2. Regal pixel-art golden filigree emblem crest at center (120, 46)!
    # Soft celestial cyan-gold aura behind crest
    for dy in range(-36, 37):
        for dx in range(-44, 45):
            d = math.hypot(dx / 44.0, dy / 36.0)
            if d < 1.0:
                blend_p(c, 120 + dx, 46 + dy, (111, 231, 221), (1.0 - d) * 0.22)
    # Emerald laurel wreath leaves curving along bottom-left & bottom-right of crest!
    for side in (-1, 1):
        for i in range(5):
            ang = math.radians(15 + i * 16)
            lx = int(120 + side * math.cos(ang) * 35)
            ly = int(50 + math.sin(ang) * 24)
            c.ellipse(lx, ly, 4.2, 2.6, "N0")
            c.ellipse(lx, ly, 3.2, 1.8, "N2")
            c.p(lx - side, ly - 1, "N3")
    # Ornate beveled golden oval frame with filigree cardinal jewels
    c.ellipse(120, 46, 35, 27, "C0")
    c.ellipse(120, 46, 33, 25, "G0")
    c.ellipse(120, 46, 31, 23, "G1")
    c.ellipse(120, 46, 29, 21, "G2")
    c.ellipse(120, 46, 26, 18, "G0")
    c.ellipse(120, 46, 24, 16, "I0")
    c.ellipse(120, 46, 22, 14, (36, 24, 66, 255))
    # Cardinal diamond filigree studs on golden ring
    for fx, fy in [(120, 21), (120, 71), (88, 46), (152, 46)]:
        c.ellipse(fx, fy, 3.2, 3.2, "G0"); c.ellipse(fx, fy, 2.0, 2.0, "Q3")

    # Gleaming beveled '1'-shaped Espada Unitária & radiant '=' inside medallion!
    c.rect(118, 32, 4, 22, "V0"); c.rect(119, 33, 2, 20, "V2"); c.p(119, 34, "EW")
    c.line(118, 34, 114, 38, "V0"); c.line(118, 35, 115, 38, "V2")
    c.rect(112, 52, 16, 4, "G0"); c.rect(113, 53, 14, 2, "G2"); c.p(119, 53, "Q3")
    c.rect(118, 56, 4, 4, "C0"); c.rect(119, 56, 2, 3, "C2")
    for ex in (100, 129):
        c.rect(ex, 42, 10, 3, "Q1"); c.rect(ex + 1, 43, 8, 1, "Q3")
        c.rect(ex, 48, 10, 3, "Q1"); c.rect(ex + 1, 49, 8, 1, "Q3")
    paint_sparkle(c, 125, 34, "EW", "G2", 2)

    # 3. Viscous, organic, glossy purple Borrão ink drips trickling menacingly from top edge!
    # Main ominous right drip (tapered curving neck + heavy glossy teardrop bulb!)
    for y in range(0, 42):
        # Taper smoothly from wide puddle at top (y=0) -> narrow neck (y=24) -> wide bulb (y=42)
        wob = math.sin(y * 0.14) * 1.4
        if y < 22:
            rad = 9.0 - y * 0.27
        else:
            rad = 3.2 + ((y - 22) / 20.0) * 6.8
        cx_d = 194 + wob
        c.ellipse(cx_d, y, rad + 1.3, 2.2, "I0")
    for y in range(0, 42):
        wob = math.sin(y * 0.14) * 1.4
        rad = (9.0 - y * 0.27) if y < 22 else (3.2 + ((y - 22) / 20.0) * 6.8)
        cx_d = 194 + wob
        c.ellipse(cx_d, y, max(1.2, rad), 2.0, "I1")
    # Glossy lower teardrop bulb + cool violet rim + bright wet specular streak!
    c.ellipse(194, 44, 10.5, 11.5, "I0")
    c.ellipse(194, 44, 9.0, 10.0, "I1")
    c.ellipse(190, 41, 3.2, 5.0, "I2")
    c.rect(189, 38, 2, 4, "EW"); c.p(190, 44, "EW")
    # Tiny secondary hanging bead about to fall!
    c.ellipse(195, 62, 3.2, 4.0, "I0"); c.ellipse(195, 62, 2.2, 3.0, "I1"); c.p(194, 61, "EW")

    # Smaller secondary organic trickle on upper-left edge
    for y in range(0, 22):
        rad = (6.0 - y * 0.18) if y < 14 else (3.5 + (y - 14) * 0.35)
        c.ellipse(42, y, rad + 1.2, 2.0, "I0")
    for y in range(0, 22):
        rad = (6.0 - y * 0.18) if y < 14 else (3.5 + (y - 14) * 0.35)
        c.ellipse(42, y, max(1.0, rad), 1.8, "I1")
    c.ellipse(42, 24, 5.5, 6.2, "I0"); c.ellipse(42, 24, 4.3, 5.0, "I1")
    c.ellipse(40, 22, 1.6, 2.4, "I2"); c.p(40, 21, "EW")
    return c.im.resize((480, 270), Image.Resampling.NEAREST)


def main() -> None:
    zones = [draw_zone_1, draw_zone_2, draw_zone_3, draw_zone_4, draw_zone_5, draw_zone_6, draw_zone_7]
    for idx, fn in enumerate(zones):
        fn().save(IMG_DIR / f"zonabosque-zonas-{idx:03d}.png")

    draw_battle_backdrop().save(IMG_DIR / "fundobatalha-default-000.png")
    draw_sanctuary_sword_scene().save(IMG_DIR / "cenaespada-default-000.png")

    draw_prologue_1().save(IMG_DIR / "quadrohistoria-prologo-000.png")
    draw_prologue_2().save(IMG_DIR / "quadrohistoria-prologo-001.png")
    draw_prologue_3().save(IMG_DIR / "quadrohistoria-prologo-002.png")
    draw_ending_1().save(IMG_DIR / "quadrohistoria-final-000.png")
    draw_ending_2().save(IMG_DIR / "quadrohistoria-final-001.png")
    draw_ending_3().save(IMG_DIR / "quadrohistoria-final-002.png")
    draw_ending_4().save(IMG_DIR / "quadrohistoria-final-003.png")

    print("ART_WORLD_STORY_OK")


if __name__ == "__main__":
    main()
