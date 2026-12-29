#!/usr/bin/env python3
"""
Handcrafted pixel-art character, portrait, and guardian sprites for
  Lia em Matematics — Missão 1: A Espada Unitária
Grounded in ART_BIBLE.md + extracted palette from 'Retratos de Uma Heroína em Pixel Art.png'.
Strict 100% opaque/transparent pixel edges (zero stray semi-transparent pixels).
"""

from __future__ import annotations

import math
from pathlib import Path
from PIL import Image

IMG_DIR = Path(__file__).resolve().parent.parent / "lia-em-matematics" / "images"
IMG_DIR.mkdir(parents=True, exist_ok=True)

# Master locked RGBA palette
C = {
    ".": (0, 0, 0, 0),
    # Lia hair (extracted from reference portrait)
    "H0": (48, 12, 14, 255),     # #300C0E deep mahogany outline
    "H1": (60, 22, 28, 255),     # #3C161C dark curl shadow
    "H2": (108, 44, 28, 255),    # #6C2C1C rich brown mid
    "H3": (146, 68, 42, 255),    # #92442A warm curl highlight
    "H4": (187, 116, 57, 255),   # #BB7439 golden rim light
    # Lia skin (extracted from reference portrait)
    "S0": (118, 42, 29, 255),    # #762A1D warm contour
    "S1": (182, 106, 62, 255),   # #B66A3E warm shadow
    "S2": (216, 137, 88, 255),   # #D88958 base brown skin
    "S3": (240, 175, 128, 255),  # #F0AF80 sunlit skin
    "SB": (222, 108, 86, 255),   # #DE6C56 soft coral blush
    "SM": (168, 72, 62, 255),    # #A8483E lip / smile tone
    # Eyes
    "E0": (32, 14, 14, 255),     # dark lash / pupil
    "E1": (126, 62, 28, 255),    # warm amber iris
    "EW": (255, 253, 248, 255),  # catchlight white
    # Lia outfit (GDD Section 3)
    "T0": (22, 68, 72, 255),     # teal dark
    "T1": (44, 124, 122, 255),   # teal base
    "T2": (86, 184, 176, 255),   # teal light
    "M0": (116, 72, 16, 255),    # mustard shadow
    "M1": (214, 156, 44, 255),   # mustard vest
    "M2": (246, 204, 96, 255),   # mustard light
    "R0": (132, 42, 36, 255),    # coral dark
    "R1": (228, 98, 82, 255),    # coral scarf
    "R2": (255, 152, 134, 255),  # coral light
    "B0": (62, 34, 18, 255),     # boot / belt outline
    "B1": (114, 68, 38, 255),    # boot / pouch base
    "B2": (164, 107, 62, 255),   # boot / pouch light
    "P0": (44, 54, 72, 255),     # pants dark
    "P1": (72, 88, 114, 255),    # pants base
    # Gold / Silver / Equal / Borrao
    "G0": (158, 105, 25, 255),
    "G1": (227, 174, 63, 255),
    "G2": (255, 224, 138, 255),
    "G3": (255, 249, 212, 255),
    "V0": (85, 96, 117, 255),    # silver dark
    "V1": (172, 184, 200, 255),  # silver mid
    "V2": (236, 244, 252, 255),  # silver light
    "Q0": (24, 106, 117, 255),   # equal deep
    "Q1": (46, 181, 181, 255),   # equal shade
    "Q2": (111, 231, 221, 255),  # #6FE7DD magic equal
    "Q3": (218, 255, 250, 255),  # bright equal core
    "I0": (22, 12, 38, 255),     # borrao outline
    "I1": (59, 42, 90, 255),     # #3B2A5A borrao ink
    "I2": (126, 87, 181, 255),   # borrao highlight
    # Arquimedes / Stone / Grass / Wood
    "W0": (96, 108, 126, 255),   # beard shadow
    "W1": (212, 220, 232, 255),  # beard mid
    "W2": (255, 253, 248, 255),  # beard bright
    "A0": (132, 92, 42, 255),    # straw dark
    "A1": (212, 168, 86, 255),   # straw mid
    "A2": (248, 220, 140, 255),  # straw light
    "C0": (66, 38, 22, 255),     # wood frame outline
    "C1": (112, 68, 34, 255),    # wood dark
    "C2": (154, 102, 52, 255),   # wood mid
    "C3": (206, 162, 102, 255),  # wood light
    "K0": (61, 64, 61, 255),     # stone outline
    "K1": (110, 112, 104, 255),  # stone dark
    "K2": (158, 158, 142, 255),  # stone base
    "K3": (199, 201, 188, 255),  # stone light
    "N0": (38, 73, 35, 255),     # moss dark
    "N1": (85, 139, 47, 255),    # moss mid
    "N2": (124, 179, 66, 255),   # moss bright
    "N3": (165, 214, 90, 255),   # moss sunlit
    "AS": (244, 198, 164, 255),  # Arquimedes fair skin
    "AD": (212, 154, 120, 255),  # Arquimedes skin shade
    "AR": (224, 136, 118, 255),  # Arquimedes rosy cheek/nose
    "PL": (168, 66, 56, 255),    # plaid accent red
    "PG": (72, 106, 78, 255),    # plaid green
    "SK": (132, 198, 232, 255),  # portrait sky blue
    "SL": (255, 234, 176, 255),  # portrait warm sky
    "PF": (245, 228, 195, 255),  # parchment
}


class PixCanvas:
    """Crisp integer pixel-art canvas with shape, cluster, and selective-outline helpers."""

    def __init__(self, w: int, h: int, bg: tuple[int, int, int, int] = (0, 0, 0, 0)):
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), bg)
        self.px = self.im.load()

    def p(self, x: int, y: int, col: str | tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            rgba = C[col] if isinstance(col, str) else col
            if rgba[3] > 0:
                self.px[x, y] = (rgba[0], rgba[1], rgba[2], 255)

    def clear(self, x: int, y: int) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = (0, 0, 0, 0)

    def rect(self, x0: int, y0: int, w: int, h: int, col: str | tuple[int, int, int, int]) -> None:
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                self.p(x, y, col)

    def box(self, x0: int, y0: int, w: int, h: int, col: str | tuple[int, int, int, int]) -> None:
        for x in range(x0, x0 + w):
            self.p(x, y0, col)
            self.p(x, y0 + h - 1, col)
        for y in range(y0, y0 + h):
            self.p(x0, y, col)
            self.p(x0 + w - 1, y, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: str | tuple[int, int, int, int]) -> None:
        if rx <= 0 or ry <= 0:
            return
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            dy = (y + 0.5 - cy) / ry
            for x in range(x0, x1 + 1):
                dx = (x + 0.5 - cx) / rx
                if dx * dx + dy * dy <= 1.0:
                    self.p(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: str | tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def shaded_ellipse(self, cx: float, cy: float, rx: float, ry: float, dark: str, base: str, light: str, outline: str | None = None) -> None:
        if outline:
            self.ellipse(cx, cy, rx + 1.0, ry + 1.0, outline)
        self.ellipse(cx, cy, rx, ry, dark)
        self.ellipse(cx - rx * 0.14, cy - ry * 0.14, rx * 0.86, ry * 0.86, base)
        self.ellipse(cx - rx * 0.30, cy - ry * 0.30, rx * 0.48, ry * 0.45, light)

    def auto_outline(self, outline_col: str) -> None:
        rgba = C[outline_col]
        src = self.im.copy().load()
        for y in range(self.h):
            for x in range(self.w):
                if src[x, y][3] == 0:
                    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < self.w and 0 <= ny < self.h and src[nx, ny][3] > 0:
                            self.px[x, y] = rgba
                            break

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.im.save(path, format="PNG")


# ============================================================================
# 1. PORTRAITS (96x96 — painted on crisp 48x48 pixel grid & upscaled 2x NEAREST
#    with crisp carved oak frame so every pixel cluster pops like Stardew Valley!)
# ============================================================================

def draw_portrait_frame(c: PixCanvas, bg_mode: str = "meadow") -> None:
    """48x48 portrait backdrop & carved oak border (upscaled 2x -> 96x96)."""
    # Cozy sunlit background
    for y in range(3, 45):
        for x in range(3, 45):
            if bg_mode == "meadow":
                col = "SK" if y < 24 else ("SL" if y < 29 else ("N2" if y < 37 else "N1"))
            elif bg_mode == "sunset":
                col = (224, 118, 76, 255) if y < 20 else ((255, 184, 108, 255) if y < 30 else "K1")
            elif bg_mode == "sanctuary":
                col = (68, 126, 148, 255) if y < 24 else ("Q1" if y < 32 else "K2")
            else:
                col = "PF"
            c.p(x, y, col)
    if bg_mode == "meadow":
        # Distant sunny bushes & tree clusters
        c.ellipse(9, 28, 6, 5, "N1")
        c.ellipse(8, 27, 4, 3, "N2")
        c.ellipse(39, 27, 7, 6, "N1")
        c.ellipse(38, 25, 5, 4, "N2")
        c.p(12, 34, "EW"); c.p(36, 36, "G2")
    elif bg_mode == "sunset":
        c.ellipse(36, 22, 6, 6, "G2")
        c.ellipse(35, 21, 4, 4, "G3")


def finish_portrait_border(c: PixCanvas) -> None:
    # Carved wooden outer frame (3px thick on 48x48 = 6px crisp border on 96x96)
    c.box(0, 0, 48, 48, "C0")
    c.box(1, 1, 46, 46, "C2")
    c.box(2, 2, 44, 44, "C1")
    # Top-left bright bevel highlight
    for i in range(2, 46):
        c.p(i, 1, "C3")
        c.p(1, i, "C3")
    # Golden corner rivets
    for rx, ry in [(2, 2), (45, 2), (2, 45), (45, 45)]:
        c.p(rx, ry, "G2")


def build_lia_portrait(expr: str) -> Image.Image:
    """Faithful to 'Retratos de Uma Heroína em Pixel Art.png' + GDD Section 3 outfit."""
    c = PixCanvas(48, 48)
    draw_portrait_frame(c, "meadow" if expr != "determinada" else "sanctuary")

    # 1. Back hair mass (rich voluminous cascading dark brown spiral curls, organic wavy silhouette)
    curl_back = [
        (24, 9, 10, 6), (16, 11, 6.5, 6), (32, 11, 6.5, 6),
        (11, 18, 6.2, 6.5), (37, 18, 6.2, 6.5),
        (9.5, 26, 6.2, 6.8), (38.5, 26, 6.2, 6.8),
        (8.8, 34, 6.4, 6.8), (39.2, 34, 6.4, 6.8),
        (10.5, 42, 6.8, 5.5), (37.5, 42, 6.8, 5.5),
        (14.5, 44, 5.2, 4.5), (33.5, 44, 5.2, 4.5),
    ]
    for cx, cy, rx, ry in curl_back:
        c.ellipse(cx, cy, rx + 1.0, ry + 1.0, "H0")
    for cx, cy, rx, ry in curl_back:
        c.ellipse(cx, cy, rx, ry, "H1")
    # Deep shadow valleys between outer curl tiers (organic curly volume!)
    for vx, vy in [(13, 15), (35, 15), (11, 23), (37, 23), (10, 31), (38, 31), (11, 39), (37, 39)]:
        c.ellipse(vx, vy, 2.2, 1.4, "H0")

    # 2. Shoulders, Teal Blouse, Mustard Vest & Coral Scarf (GDD §3)
    c.ellipse(24, 44, 13, 8, "T0")
    c.ellipse(24, 43, 12, 7, "T1")
    c.ellipse(21, 41, 8, 4, "T2")
    # Mustard vest straps over shoulders
    c.rect(16, 37, 4, 8, "M0")
    c.rect(17, 37, 2, 8, "M1")
    c.p(17, 38, "M2"); c.p(17, 40, "M2")
    c.rect(28, 37, 4, 8, "M0")
    c.rect(29, 37, 2, 8, "M1")
    c.p(29, 38, "M2"); c.p(29, 40, "M2")
    # Neck
    c.rect(21, 32, 6, 6, "S0")
    c.rect(22, 32, 4, 5, "S2")
    c.rect(22, 32, 4, 2, "S1")  # chin cast shadow
    # Coral scarf wrapped cozily around collar
    c.ellipse(24, 37, 7, 3, "R0")
    c.ellipse(24, 36.5, 6, 2.3, "R1")
    c.ellipse(22, 36, 3.5, 1.3, "R2")
    # Scarf knot & hanging tail on right
    c.rect(26, 38, 3, 5, "R0")
    c.rect(27, 38, 2, 4, "R1")
    c.p(27, 39, "R2")

    # 3. Face (warm brown oval with top-left light & chin contour)
    c.ellipse(24, 23, 8.8, 10.2, "S0")
    c.ellipse(24, 23, 7.8, 9.2, "S1")
    c.ellipse(23.5, 22.3, 7.2, 8.5, "S2")
    c.ellipse(22.2, 20.5, 4.6, 5.2, "S3")
    # Soft coral blush cheeks
    c.ellipse(18.5, 25.5, 1.8, 1.1, "SB")
    c.ellipse(29.5, 25.5, 1.8, 1.1, "SB")
    # Cute nose bridge + warm highlight
    c.p(23, 24, "S3"); c.p(24, 25, "S1"); c.p(23, 25, "S2")

    # Gold hoop earrings (iconic detail from reference portrait!)
    for ex in (15, 32):
        c.p(ex, 26, "G1"); c.p(ex, 27, "G2"); c.p(ex + (0 if ex == 15 else 1), 27, "G0")

    # 4. Expressive Eyes, Brows & Mouth per expression
    if expr == "feliz":
        # Joyful curved closed eyes (^ ^) matching top-middle reference portrait!
        for bx in (18, 27):
            c.p(bx, 23, "E0"); c.p(bx + 1, 22, "E0"); c.p(bx + 2, 22, "E0"); c.p(bx + 3, 23, "E0")
        # Relaxed high brows
        c.line(18, 19, 21, 19, "H0"); c.line(27, 19, 30, 19, "H0")
        # Wide beam smile
        c.line(21, 28, 27, 28, "S0")
        c.rect(22, 29, 4, 2, "EW")
        c.line(22, 30, 26, 30, "SM")
    else:
        # Warm expressive amber-brown eyes with soft upper eyelid fold & crisp catchlights
        for eye_x in (18, 26):
            # Soft eyelid shadow crease above lashes
            c.line(eye_x, 19, eye_x + 3, 19, "S1")
            # Almond sclera (1px side corner, rich big amber iris — no wide-eyed square stare!)
            c.rect(eye_x, 21, 4, 3, "EW")
            ix0 = eye_x + 1 if eye_x == 18 else eye_x
            c.rect(ix0, 21, 3, 4, "E1")
            c.rect(ix0 + 1, 22, 2, 2, "E0")
            # Warm dark upper lash arch with winged outer corner
            c.line(eye_x, 20, eye_x + 3, 20, "E0")
            c.p(eye_x - 1 if eye_x == 18 else eye_x + 4, 21, "E0")
            # Crisp top-left catchlight
            c.p(ix0, 21, "EW")
            # Soft warm lower lid highlight
            c.line(eye_x + 1, 25, eye_x + 2, 25, "S1")

        if expr == "neutra":
            c.line(18, 18, 21, 18, "H0"); c.line(27, 18, 30, 18, "H0")
            c.line(22, 28, 26, 28, "SM"); c.p(23, 29, "S1"); c.p(25, 29, "S1")
        elif expr == "surpresa":
            c.line(18, 17, 21, 17, "H0"); c.line(27, 17, 30, 17, "H0")
            # Cute open 'o' mouth
            c.rect(23, 28, 3, 3, "S0")
            c.p(24, 29, "R1")
        elif expr == "preocupada":
            # Angled worried inner brows
            c.p(18, 19, "H0"); c.p(19, 19, "H0"); c.p(20, 18, "H0"); c.p(21, 18, "H0")
            c.p(27, 18, "H0"); c.p(28, 18, "H0"); c.p(29, 19, "H0"); c.p(30, 19, "H0")
            # Small concerned mouth
            c.p(22, 29, "SM"); c.p(23, 28, "SM"); c.p(24, 28, "SM"); c.p(25, 28, "SM"); c.p(26, 29, "SM")
        elif expr == "determinada":
            # Focused angled inner brows + confident smirk + magic cyan sparkle!
            c.p(18, 18, "H0"); c.p(19, 18, "H0"); c.p(20, 19, "H0"); c.p(21, 19, "H0")
            c.p(27, 19, "H0"); c.p(28, 19, "H0"); c.p(29, 18, "H0"); c.p(30, 18, "H0")
            c.line(22, 28, 25, 28, "SM"); c.p(26, 27, "SM")
            c.p(7, 10, "Q3"); c.p(7, 9, "Q2"); c.p(7, 11, "Q2"); c.p(6, 10, "Q2"); c.p(8, 10, "Q2")

    # 5. Organic interlocking wavy spiral curl strands (NO uniform polka-dots!)
    def draw_curl_strand(pts: list[tuple[int, int]], has_rim: bool = False) -> None:
        # Dark crevice shadow beneath strand, rich brown body, warm crescent ridge on top-left
        for x, y in pts:
            c.rect(x, y + 1, 2, 2, "H0")
        for x, y in pts:
            c.rect(x, y, 2, 2, "H2")
        for idx, (x, y) in enumerate(pts):
            if idx % 2 == 0:
                c.p(x, y, "H3")
                if has_rim and idx < 3:
                    c.p(x, y, "H4")

    # Crown wavy curls flowing from center part
    draw_curl_strand([(22, 7), (19, 8), (16, 10), (14, 13)], has_rim=True)
    draw_curl_strand([(26, 7), (29, 8), (32, 10), (34, 13)], has_rim=True)
    draw_curl_strand([(20, 10), (17, 12), (14, 15)], has_rim=True)
    draw_curl_strand([(28, 10), (31, 12), (34, 15)], has_rim=False)
    # Left cascading S-curve spiral locks
    draw_curl_strand([(12, 16), (10, 19), (12, 22), (10, 26), (12, 29)], has_rim=True)
    draw_curl_strand([(9, 23), (8, 27), (10, 31), (8, 35), (10, 39)], has_rim=False)
    draw_curl_strand([(13, 28), (11, 32), (13, 36), (11, 41), (13, 43)], has_rim=False)
    draw_curl_strand([(8, 37), (9, 41), (11, 44)], has_rim=False)
    # Right cascading S-curve spiral locks
    draw_curl_strand([(35, 16), (37, 19), (35, 22), (37, 26), (35, 29)], has_rim=False)
    draw_curl_strand([(38, 23), (39, 27), (37, 31), (39, 35), (37, 39)], has_rim=False)
    draw_curl_strand([(34, 28), (36, 32), (34, 36), (36, 41), (34, 43)], has_rim=False)
    draw_curl_strand([(39, 37), (38, 41), (36, 44)], has_rim=False)

    # Loose curly forehead tendrils (iconic signature from reference portrait!)
    c.p(23, 13, "H0"); c.p(24, 13, "H2"); c.p(25, 14, "H2"); c.p(24, 15, "H1"); c.p(23, 16, "H0"); c.p(23, 14, "H3")
    c.p(17, 14, "H1"); c.p(18, 14, "H2"); c.p(17, 15, "H0")
    c.p(30, 14, "H1"); c.p(31, 15, "H0")

    finish_portrait_border(c)
    return c.im.resize((96, 96), Image.Resampling.NEAREST)


def build_arquimedes_portrait(expr: str) -> Image.Image:
    c = PixCanvas(48, 48)
    draw_portrait_frame(c, "meadow")

    # Plaid vest & cozy jacket shoulders
    c.ellipse(24, 44, 14, 8, "C0")
    c.ellipse(24, 43, 13, 7, "C2")
    for y in range(38, 45):
        for x in range(15, 33):
            if (x + y) % 4 == 0:
                c.p(x, y, "PL")
            elif x % 4 == 0:
                c.p(x, y, "PG")
    # Shirt collar
    c.ellipse(24, 37, 6, 3, "W1")

    # Head base
    c.ellipse(24, 24, 8.2, 8.8, "C0")
    c.ellipse(24, 24, 7.2, 7.8, "AD")
    c.ellipse(23.2, 23, 6.4, 6.8, "AS")
    # Rosy cheeks & friendly bulbous nose
    c.ellipse(19, 26, 1.5, 1.0, "AR")
    c.ellipse(29, 26, 1.5, 1.0, "AR")
    c.ellipse(24, 26, 2.0, 1.5, "AR")
    c.p(23, 25, "EW")

    # Fluffy white beard & mustache
    beard_blobs = [(24, 33, 7.5, 5.5), (19, 31, 4.5, 4.2), (29, 31, 4.5, 4.2), (24, 36, 5.5, 3.8)]
    for cx, cy, rx, ry in beard_blobs:
        c.ellipse(cx, cy, rx + 0.8, ry + 0.8, "W0")
    for cx, cy, rx, ry in beard_blobs:
        c.ellipse(cx, cy, rx, ry, "W1")
    c.ellipse(22.5, 31.5, 4.8, 3.2, "W2")
    c.ellipse(26.5, 31.5, 3.6, 2.6, "W2")
    # Mustache
    c.ellipse(21.5, 28.5, 3.2, 1.5, "W2")
    c.ellipse(26.5, 28.5, 3.2, 1.5, "W2")
    # Mouth peek under mustache
    if expr == "feliz":
        c.line(22, 30, 26, 30, "SM"); c.p(23, 31, "EW"); c.p(24, 31, "EW"); c.p(25, 31, "EW")
    elif expr == "preocupado":
        c.line(23, 30, 25, 30, "C0")
    else:
        c.line(23, 30, 25, 30, "SM")

    # Eyes + Wider Round Spectacles (clean joyful curved eyes on feliz!)
    for ex in (18, 27):
        c.ellipse(ex + 1.5, 22.5, 3.3, 2.7, "G0")
        c.ellipse(ex + 1.5, 22.5, 2.4, 1.9, "Q3")
        if expr == "feliz":
            c.p(ex, 23, "E0"); c.p(ex + 1, 22, "E0"); c.p(ex + 2, 22, "E0"); c.p(ex + 3, 23, "E0")
        else:
            c.p(ex + 1, 22, "E0"); c.p(ex + 2, 22, "E0"); c.p(ex + 1, 21, "EW")
    c.line(22, 22, 25, 22, "G0")  # bridge of glasses
    # Bushy white brows
    if expr == "preocupado":
        c.line(17, 19, 21, 18, "W2"); c.line(27, 18, 31, 19, "W2")
    else:
        c.line(17, 18, 21, 18, "W2"); c.line(27, 18, 31, 18, "W2")

    # Woven Straw Hat (wide sunny brim + rounded crown + brown band)
    c.ellipse(24, 15.5, 16.5, 4.2, "C0")
    c.ellipse(24, 15.2, 15.2, 3.3, "A0")
    c.ellipse(23.5, 14.6, 14.2, 2.5, "A1")
    c.ellipse(21, 14.2, 8.5, 1.5, "A2")
    # Crown
    c.ellipse(24, 11.2, 9.2, 5.2, "C0")
    c.ellipse(24, 11.2, 8.2, 4.4, "A1")
    c.ellipse(22.2, 10.2, 5.2, 2.8, "A2")
    # Straw weave texture & ribbon band
    c.rect(16, 13, 16, 2, "R0")
    c.rect(17, 13, 14, 1, "R1")
    for sx in range(18, 31, 3):
        c.p(sx, 10, "A0")

    finish_portrait_border(c)
    return c.im.resize((96, 96), Image.Resampling.NEAREST)


def build_tobias_portrait(cured: bool) -> Image.Image:
    c = PixCanvas(48, 48)
    draw_portrait_frame(c, "sanctuary" if cured else "sunset")
    # Mossy rounded boulder head/shoulders
    c.shaded_ellipse(24, 38, 16, 10, "K1", "K2", "K3", "K0")
    c.shaded_ellipse(24, 23, 13.5, 12.5, "K1", "K2", "K3", "K0")
    # Cute moss cap & wildflowers on top-left
    c.shaded_ellipse(18, 12, 7.5, 3.8, "N0", "N1", "N2", "N0")
    c.ellipse(26, 12.5, 4.5, 2.5, "N2")
    c.p(16, 11, "N3"); c.p(20, 11, "EW"); c.p(26, 12, "G2")
    # Big adorable golden eyes!
    for ex in (18, 29):
        c.ellipse(ex, 22, 3.4, 3.4, "K0")
        c.ellipse(ex, 22, 2.5, 2.5, "G1")
        c.ellipse(ex - 0.4, 21.6, 1.8, 1.8, "G2")
        c.p(ex - 1, 21, "G3")
        if not cured:
            # Slightly confused/sad angled rock brow
            c.line(ex - 3, 18 if ex == 18 else 19, ex + 3, 19 if ex == 18 else 18, "K0")
    # Expression + Chest mark (= or purple blotch)
    if cured:
        # Warm stone smile + radiant cyan '=' on chest!
        c.line(20, 28, 28, 28, "K0")
        c.p(19, 27, "K0"); c.p(29, 27, "K0")
        c.ellipse(24, 39, 7, 5, "Q1")
        c.rect(19, 37, 10, 2, "Q3")
        c.rect(19, 41, 10, 2, "Q3")
        c.p(11, 18, "Q3"); c.p(37, 16, "G2")
    else:
        # Confused wobbly mouth + purple Borrão ink splatter on chest
        c.line(21, 28, 27, 28, "K0")
        c.ellipse(24, 39, 7.5, 5.2, "I0")
        c.ellipse(24, 39, 6.2, 4.2, "I1")
        c.ellipse(22, 38, 2.5, 1.8, "I2")
        c.p(29, 36, "I1"); c.p(18, 42, "I1")

    finish_portrait_border(c)
    return c.im.resize((96, 96), Image.Resampling.NEAREST)


def build_sign_portrait() -> Image.Image:
    c = PixCanvas(48, 48)
    draw_portrait_frame(c, "parchment")
    c.rect(22, 28, 4, 15, "C1")
    c.rect(10, 12, 28, 18, "C0")
    c.rect(11, 13, 26, 16, "C2")
    c.rect(12, 14, 24, 14, "C3")
    c.line(15, 18, 33, 18, "C0")
    c.line(15, 22, 29, 22, "C0")
    finish_portrait_border(c)
    return c.im.resize((96, 96), Image.Resampling.NEAREST)


# ============================================================================
# 2. LIA OVERWORLD (24x32 — crisp native pixel art, grounded feet at y=30!)
# ============================================================================

def draw_lia_overworld_frame(direction: str, action: str, frame: int, has_sword: bool) -> Image.Image:
    c = PixCanvas(24, 32)
    # Disney timing bob & stride offsets
    bob_y = 0
    leg_l = 0
    leg_r = 0
    arm_swing = 0
    scarf_lag = 0
    lean_x = 0

    if action == "parada":
        bob_y = 1 if frame == 1 else 0
    elif action == "andar":
        # 4-beat Disney Contact -> Down -> Passing -> Up
        bob_y = [0, 1, 0, -1][frame % 4]
        leg_l = [-2, 0, 2, 0][frame % 4]
        leg_r = [2, 0, -2, 0][frame % 4]
        arm_swing = [1, 0, -1, 0][frame % 4]
        scarf_lag = [0, 1, 1, 0][frame % 4]
    elif action == "correr":
        bob_y = [0, 1, -1, 0][frame % 4]
        leg_l = [-3, -1, 3, 1][frame % 4]
        leg_r = [3, 1, -3, -1][frame % 4]
        arm_swing = [2, 0, -2, 0][frame % 4]
        scarf_lag = 2 if frame % 2 == 0 else 1
        lean_x = 1 if direction == "lado" else 0
    elif action == "dash":
        if direction == "lado":
            bob_y = -1 if frame == 0 else 0
            lean_x = 2
            scarf_lag = 3
        elif direction == "frente":
            # Vertical downward dash (+Y): dynamic crouch-dive forward with wide stride!
            bob_y = 1 if frame == 0 else 2
            leg_l = -2 if frame == 0 else -1
            leg_r = 2 if frame == 0 else 1
            arm_swing = 2
            scarf_lag = 3
        else:
            # Vertical upward dash (-Y): dynamic sprint-burst upward with heels kicking back!
            bob_y = -2 if frame == 0 else -1
            leg_l = 2 if frame == 0 else 1
            leg_r = -2 if frame == 0 else -1
            arm_swing = -2
            scarf_lag = 3
    elif action == "escudo":
        bob_y = 1

    # Ground contact shadow strictly tucked under boots (zero orphan pixels!)
    if direction in ("frente", "costas"):
        c.rect(8, 30, 8, 1, "B0")
    else:
        c.rect(9, 30, 6, 1, "B0")

    # --- LEGS & BOOTS (feet locked at y=30 on grounded poses) ---
    foot_y = 30
    if direction in ("frente", "costas"):
        ly = foot_y - (1 if leg_l < 0 else 0)
        ry = foot_y - (1 if leg_r < 0 else 0)
        # Left leg + boot
        c.rect(8, 24 + bob_y, 3, ly - (24 + bob_y), "P0")
        c.rect(9, 24 + bob_y, 2, ly - (25 + bob_y), "P1")
        c.rect(8, ly - 2, 3, 3, "B0")
        c.rect(9, ly - 2, 2, 2, "B1")
        c.p(9, ly - 2, "B2")
        # Right leg + boot
        c.rect(13, 24 + bob_y, 3, ry - (24 + bob_y), "P0")
        c.rect(13, 24 + bob_y, 2, ry - (25 + bob_y), "P1")
        c.rect(13, ry - 2, 3, 3, "B0")
        c.rect(13, ry - 2, 2, 2, "B1")
        c.p(14, ry - 2, "B2")
    else:
        # Side stride (facing right; Construct 3 mirrors for left!)
        lx = 10 + leg_l
        rx = 12 + leg_r
        for bx in (lx, rx):
            c.rect(bx, 24 + bob_y, 3, 5, "P0")
            c.rect(bx + 1, 24 + bob_y, 1, 4, "P1")
            c.rect(bx, 28, 4, 3, "B0")
            c.rect(bx + 1, 28, 2, 2, "B1")
            c.p(bx + 1, 28, "B2")

    # --- TORSO: Teal Blouse + Mustard Vest + Belt & Dice Pouch ---
    ty = 17 + bob_y
    tx = 8 + lean_x
    if direction == "lado":
        c.rect(tx, ty, 8, 8, "T0")
        c.rect(tx + 1, ty + 1, 6, 6, "T1")
        c.rect(tx + 1, ty + 1, 4, 3, "T2")
        # Mustard vest
        c.rect(tx + 1, ty + 1, 5, 6, "M0")
        c.rect(tx + 2, ty + 1, 3, 5, "M1")
        c.p(tx + 2, ty + 2, "M2")
        # Belt & dice pouch
        c.rect(tx + 1, ty + 6, 6, 2, "B0")
        c.rect(tx + 2, ty + 5, 3, 3, "B2")
        # Swinging arm
        ax = tx + 3 + arm_swing
        c.rect(ax, ty + 2, 3, 4, "T1")
        c.rect(ax, ty + 5, 2, 2, "S2")
    else:
        c.rect(7, ty, 10, 8, "T0")
        c.rect(8, ty + 1, 8, 6, "T1")
        c.rect(9, ty + 1, 6, 3, "T2")
        # Mustard vest panels
        c.rect(8, ty + 1, 3, 6, "M1"); c.p(9, ty + 2, "M2")
        c.rect(13, ty + 1, 3, 6, "M1"); c.p(14, ty + 2, "M2")
        if direction == "costas":
            c.rect(8, ty + 1, 8, 6, "M1")
            c.rect(9, ty + 1, 5, 4, "M2")
        # Belt + dice pouch on right hip
        c.rect(8, ty + 6, 8, 2, "B0")
        c.rect(14, ty + 5, 3, 3, "B2"); c.p(15, ty + 6, "B1")
        # Arms
        c.rect(6, ty + 2 + max(0, arm_swing), 2, 4, "T1")
        c.rect(6, ty + 5 + max(0, arm_swing), 2, 2, "S2")
        c.rect(16, ty + 2 + max(0, -arm_swing), 2, 4, "T1")
        c.rect(16, ty + 5 + max(0, -arm_swing), 2, 2, "S2")

    # --- CORAL SCARF (with Disney Follow-Through lag!) ---
    sy = ty
    if direction == "lado":
        c.rect(tx + 1, sy, 6, 2, "R1")
        c.p(tx + 2, sy, "R2")
        # Trailing scarf tail behind her
        c.rect(tx - 2 - scarf_lag, sy + 1, 3 + scarf_lag, 2, "R0")
        c.rect(tx - 1 - scarf_lag, sy + 1, 2 + scarf_lag, 1, "R1")
    else:
        c.rect(8, sy, 8, 2, "R0")
        c.rect(9, sy, 6, 2, "R1")
        c.rect(9, sy, 4, 1, "R2")
        if direction == "costas":
            c.rect(11, sy + 2, 3, 2 + min(2, scarf_lag), "R1")
            c.p(12, sy + 2, "R2")

    # --- HEAD & VOLUMINOUS CURLY HAIR ---
    hy = 4 + bob_y
    hx = 12 + lean_x
    # Big fluffy curly hair cloud silhouette with bouncy irregular curl puffs!
    c.ellipse(hx, hy + 5.5, 7.2, 6.2, "H0")
    c.ellipse(hx, hy + 5.5, 6.2, 5.4, "H1")
    # Expressive curly puffs breaking the smooth circle outline
    for cx, cy, r in [(hx - 6, hy + 6, 2.2), (hx + 6, hy + 6, 2.2), (hx - 5, hy + 10, 2.4), (hx + 5, hy + 10, 2.4), (hx - 3, hy + 1, 2.4), (hx + 3, hy + 1, 2.4), (hx, hy, 2.2)]:
        c.ellipse(cx, cy, r, r - 0.2, "H0")
    for cx, cy, r in [(hx - 5, hy + 6, 2.0), (hx + 5, hy + 6, 2.0), (hx - 4, hy + 10, 2.0), (hx + 4, hy + 10, 2.0), (hx - 3, hy + 2, 2.2), (hx + 3, hy + 2, 2.2), (hx, hy + 1, 2.0)]:
        c.ellipse(cx, cy, r, r - 0.2, "H1")
        c.rect(int(cx - 1), int(cy - 1), 2, 1, "H2")
        if cy < hy + 5:
            c.p(int(cx - 1), int(cy - 1), "H3")

    if direction == "frente":
        # Warm face oval
        c.rect(hx - 4, hy + 5, 8, 7, "S0")
        c.rect(hx - 3, hy + 5, 6, 6, "S2")
        c.rect(hx - 3, hy + 5, 4, 3, "S3")
        # Eyes + white catchlight
        c.rect(hx - 3, hy + 7, 2, 2, "E0"); c.p(hx - 3, hy + 7, "EW")
        c.rect(hx + 1, hy + 7, 2, 2, "E0"); c.p(hx + 1, hy + 7, "EW")
        # Rosy blush
        c.p(hx - 3, hy + 9, "SB"); c.p(hx + 2, hy + 9, "SB")
        # Forehead curly bangs + gold earrings
        c.p(hx - 2, hy + 4, "H2"); c.p(hx, hy + 5, "H1"); c.p(hx + 2, hy + 4, "H2")
        c.p(hx - 4, hy + 9, "G2"); c.p(hx + 3, hy + 9, "G2")
    elif direction == "lado":
        # Profile face looking right
        c.rect(hx - 1, hy + 5, 6, 7, "S0")
        c.rect(hx, hy + 5, 4, 6, "S2")
        c.rect(hx + 1, hy + 5, 3, 3, "S3")
        # Eye + catchlight
        c.rect(hx + 2, hy + 7, 2, 2, "E0"); c.p(hx + 2, hy + 7, "EW")
        c.p(hx + 2, hy + 9, "SB")
        # Gold earring & trailing curls on left side
        c.p(hx, hy + 9, "G2")
        c.ellipse(hx - 4 - (1 if scarf_lag > 1 else 0), hy + 9, 2.8, 3.0, "H1")
        c.p(hx - 5, hy + 8, "H2"); c.p(hx - 3, hy + 6, "H3")
    else:
        # Back view: full lush dark curls with warm chestnut highlights!
        for cx, cy in [(hx - 3, hy + 5), (hx + 2, hy + 5), (hx - 2, hy + 9), (hx + 2, hy + 9), (hx, hy + 7)]:
            c.ellipse(cx, cy, 2.2, 2.0, "H2")
            c.p(cx - 1, cy - 1, "H3")

    # --- ESPADA UNITÁRIA ('1'-shaped silver-gold sword) when temEspada ---
    if has_sword:
        if direction == "lado":
            sx = hx + 5
            sy2 = ty - 2
            # Silver '1' blade angled proudly forward
            c.rect(sx, sy2, 2, 10, "V0")
            c.line(sx, sy2, sx, sy2 + 8, "V2")
            c.p(sx - 1, sy2 + 1, "G2")  # top beak of '1'
            c.rect(sx - 1, sy2 + 8, 4, 2, "G1")  # wide base of '1'
            c.p(sx, sy2 + 8, "G3")
        elif direction == "frente":
            sx = 18
            sy2 = ty - 1
            c.rect(sx, sy2, 2, 10, "V0")
            c.line(sx, sy2, sx, sy2 + 8, "V2")
            c.p(sx - 1, sy2 + 1, "G2")
            c.rect(sx - 1, sy2 + 8, 4, 2, "G1")
        else:
            # Carried strapped diagonally on back (clear silhouette!)
            c.line(15, ty - 3, 19, ty + 6, "V0")
            c.line(15, ty - 2, 18, ty + 5, "V2")
            c.p(14, ty - 2, "G2")
            c.rect(17, ty + 5, 3, 2, "G1")

    # --- ACTION VFX: Directional Dash cyan streaks or Shield glowing '=' ---
    if action == "dash":
        if direction == "lado":
            # Horizontal trailing cyan wind streaks behind back (-X when facing +X; mirrored cleanly for -X!)
            off = 0 if frame == 0 else 1
            for y in (11, 17, 23):
                c.line(1 + off, y, 5 + off, y, "Q2")
                c.p(5 + off, y, "Q3")
        elif direction == "frente":
            # Vertical UPWARD trailing streaks ABOVE head/shoulders when dashing DOWN (+Y)!
            off = 0 if frame == 0 else 1
            for x, y0, y1 in [(5, 1 + off, 7 + off), (12, 0 + off, 4 + off), (18, 1 + off, 7 + off)]:
                c.line(x, y0, x, y1, "Q2")
                c.p(x, y1, "Q3")
            # Subtle speed glow at boots
            c.rect(7, 29, 10, 1, "Q2")
        else:
            # Vertical DOWNWARD trailing streaks BELOW heels & scarf when dashing UP (-Y)!
            off = 0 if frame == 0 else 1
            for x, y0, y1 in [(5, 24 - off, 30 - off), (12, 26 - off, 31 - off), (18, 24 - off, 30 - off)]:
                c.line(x, y0, x, y1, "Q2")
                c.p(x, y0, "Q3")
            # Upward air wake near shoulders
            c.p(4, 15, "Q2"); c.p(19, 15, "Q2")
    elif action == "escudo":
        sx = 18 if direction == "lado" else 12
        sy2 = 19
        c.ellipse(sx, sy2, 4, 5, "Q1")
        c.ellipse(sx, sy2, 3, 4, "Q2")
        c.rect(sx - 2, sy2 - 2, 4, 1, "Q3")
        c.rect(sx - 2, sy2 + 1, 4, 1, "Q3")

    return c.im


# ============================================================================
# 3. ARQUIMEDES OVERWORLD (24x32 — straw hat, white beard, wooden ruler-cane!)
# ============================================================================

def draw_arquimedes_overworld(frame: int) -> Image.Image:
    c = PixCanvas(24, 32)
    bob = 1 if frame == 1 else 0
    c.rect(7, 30, 10, 1, "C0")
    # Short cozy legs & shoes (feet at y=30)
    c.rect(8, 26, 3, 4, "C0"); c.rect(9, 26, 2, 3, "C1")
    c.rect(13, 26, 3, 4, "C0"); c.rect(13, 26, 2, 3, "C1")
    # Plaid vest torso
    ty = 18 + bob
    c.rect(7, ty, 10, 8, "C0")
    c.rect(8, ty + 1, 8, 6, "C2")
    for y in range(ty + 1, ty + 7):
        for x in range(8, 16):
            if (x + y) % 3 == 0:
                c.p(x, y, "PL")
            elif x % 3 == 0:
                c.p(x, y, "PG")
    # Wooden ruler-cane in right hand (marked ticks!)
    c.rect(18, 16, 2, 14, "C0")
    c.line(18, 16, 18, 29, "A1")
    for ry in (18, 21, 24, 27):
        c.p(19, ry, "C0")
    c.rect(16, ty + 3, 2, 2, "AS")
    # Face + Fluffy white beard
    hy = 9 + bob
    c.rect(8, hy + 2, 8, 6, "C0")
    c.rect(9, hy + 2, 6, 5, "AS")
    # Round spectacles
    c.rect(9, hy + 3, 2, 2, "Q3"); c.p(10, hy + 3, "E0")
    c.rect(13, hy + 3, 2, 2, "Q3"); c.p(14, hy + 3, "E0")
    c.p(11, hy + 3, "G0"); c.p(12, hy + 3, "G0")
    # Beard
    c.ellipse(12, hy + 8.5, 4.5, 3.0, "W0")
    c.ellipse(12, hy + 8.2, 3.8, 2.4, "W1")
    c.ellipse(11.5, hy + 7.8, 2.6, 1.5, "W2")
    # Wide straw hat!
    c.ellipse(12, hy + 1.5, 8.2, 2.2, "C0")
    c.ellipse(12, hy + 1.3, 7.2, 1.6, "A1")
    c.ellipse(11, hy + 1.0, 4.5, 1.0, "A2")
    c.ellipse(12, hy - 0.5, 4.5, 2.5, "C0")
    c.ellipse(12, hy - 0.5, 3.6, 1.8, "A1")
    c.p(11, hy - 1, "A2")
    c.line(9, hy, 15, hy, "R1")
    return c.im


# ============================================================================
# 4. TOBIAS OVERWORLD (48x48) & TOBIAS BATTLE (96x96)
# ============================================================================

def draw_tobias(size: int, anim: str, frame: int) -> Image.Image:
    """Draws Tobias on a 48x48 pixel grid; upscaled 2x NEAREST for 96x96 Battle!"""
    c = PixCanvas(48, 48)
    bob = 1 if (anim in ("parado", "curado") and frame == 1) else 0
    shake_x = (-2 if frame == 0 else 2) if anim == "dano" else 0
    atk_lift = [-3, 2, 0][frame % 3] if anim == "ataque" else 0

    # Ground shadow
    c.ellipse(24, 44, 15, 3, "K0")

    # Sturdy rounded stone feet (anchored at y=44!)
    c.shaded_ellipse(16 + shake_x, 41, 5.2, 3.5, "K1", "K2", "K3", "K0")
    c.shaded_ellipse(32 + shake_x, 41, 5.2, 3.5, "K1", "K2", "K3", "K0")

    # Big round friendly boulder torso
    cx = 24 + shake_x
    cy = 27 + bob
    c.shaded_ellipse(cx, cy, 14.5, 13.5, "K1", "K2", "K3", "K0")

    # Cute thick rounded stone arms
    arm_y_l = 27 + bob + (atk_lift if anim == "ataque" else 0)
    arm_y_r = 27 + bob - (atk_lift if anim == "ataque" else 0)
    c.shaded_ellipse(cx - 14, arm_y_l, 4.8, 6.2, "K1", "K2", "K3", "K0")
    c.shaded_ellipse(cx + 14, arm_y_r, 4.8, 6.2, "K1", "K2", "K3", "K0")

    # Rounded head boulder nestled warmly into shoulders
    hy = 14 + bob
    c.shaded_ellipse(cx, hy, 9.8, 7.8, "K1", "K2", "K3", "K0")
    # Moss & tiny white flowers on head and shoulder!
    c.shaded_ellipse(cx - 4, hy - 6, 5.2, 2.5, "N0", "N1", "N2", "N0")
    c.ellipse(cx + 3, hy - 5.5, 3.2, 1.8, "N2")
    c.p(cx - 5, hy - 7, "N3"); c.p(cx - 2, hy - 7, "EW"); c.p(cx + 3, hy - 6, "G2")
    c.shaded_ellipse(cx + 10, cy - 9, 4.2, 2.4, "N0", "N1", "N2", "N0")
    c.p(cx + 10, cy - 10, "EW")

    # Big cute golden eyes!
    for ex in (cx - 4, cx + 4):
        c.ellipse(ex, hy, 2.8, 2.8, "K0")
        c.ellipse(ex, hy, 2.0, 2.0, "G1")
        c.ellipse(ex - 0.3, hy - 0.3, 1.3, 1.3, "G2")
        c.p(ex - 1, hy - 1, "G3")

    if anim == "dano":
        # Cute startled '><' squeeze AND keep purple Borrão chest stain visible!
        c.line(cx - 6, hy - 2, cx - 2, hy + 1, "K0")
        c.line(cx + 6, hy - 2, cx + 2, hy + 1, "K0")
        c.ellipse(cx, hy + 4, 2, 1.5, "K0")
        c.ellipse(cx, cy + 2, 6.8, 5.4, "I0")
        c.ellipse(cx, cy + 2, 5.6, 4.4, "I1")
        c.ellipse(cx - 1.5, cy + 1, 2.2, 1.6, "I2")
        c.p(cx + 6, cy - 1, "I1"); c.p(cx - 5, cy + 6, "I1")
    elif anim == "curado":
        # Happy smile + radiant cyan '=' on chest!
        c.line(cx - 3, hy + 4, cx + 3, hy + 4, "K0")
        c.p(cx - 4, hy + 3, "K0"); c.p(cx + 4, hy + 3, "K0")
        c.ellipse(cx, cy + 2, 7.2, 5.5, "Q1")
        c.ellipse(cx, cy + 2, 5.8, 4.4, "Q2")
        c.rect(cx - 4, cy, 8, 2, "Q3")
        c.rect(cx - 4, cy + 3, 8, 2, "Q3")
        # Joyful sparkles
        sp_off = 0 if frame == 0 else 2
        for sx, sy in [(8, 12 - sp_off), (39, 10 + sp_off), (40, 34 - sp_off)]:
            c.p(sx, sy, "Q3"); c.p(sx - 1, sy, "Q2"); c.p(sx + 1, sy, "Q2"); c.p(sx, sy - 1, "Q2"); c.p(sx, sy + 1, "Q2")
    else:
        # Confused purple Borrão ink stain where '=' used to be
        c.line(cx - 2, hy + 4, cx + 2, hy + 4, "K0")
        c.ellipse(cx, cy + 2, 6.8, 5.4, "I0")
        c.ellipse(cx, cy + 2, 5.6, 4.4, "I1")
        c.ellipse(cx - 1.5, cy + 1, 2.2, 1.6, "I2")
        c.p(cx + 6, cy - 1, "I1"); c.p(cx - 5, cy + 6, "I1")
        if anim == "ataque":
            # Purple magic energy aura around lifted fists!
            c.ellipse(cx - 14, arm_y_l, 5.5, 5.5, "I2")
            c.ellipse(cx - 14, arm_y_l, 3.5, 3.5, "I1")
            c.ellipse(cx + 14, arm_y_r, 5.5, 5.5, "I2")
            c.ellipse(cx + 14, arm_y_r, 3.5, 3.5, "I1")

    if size == 96:
        return c.im.resize((96, 96), Image.Resampling.NEAREST)
    return c.im


# ============================================================================
# 5. LIA BATTLE (64x96 — 3/4 back-right view facing Tobias! Drawn on 32x48 -> 2x)
# ============================================================================

def draw_lia_battle(anim: str, frame: int) -> Image.Image:
    c = PixCanvas(32, 48)
    bob = 1 if (anim == "parada" and frame == 1) else 0
    recoil = -3 if (anim == "dano" and frame == 0) else (-1 if anim == "dano" else 0)
    lunge = [ -2, 3, 2, 0 ][frame % 4] if anim == "ataque" else 0

    bx = 12 + recoil + lunge
    # Ground shadow (feet anchored at y=46)
    c.ellipse(bx, 46, 8, 2, "H0")

    # Boots & pants
    c.rect(bx - 5, 35 + bob, 4, 11 - bob, "P0"); c.rect(bx - 4, 35 + bob, 2, 8 - bob, "P1")
    c.rect(bx - 5, 42, 5, 4, "B0"); c.rect(bx - 4, 42, 3, 3, "B1"); c.p(bx - 4, 42, "B2")
    c.rect(bx + 2, 34 + bob, 4, 12 - bob, "P0"); c.rect(bx + 3, 34 + bob, 2, 9 - bob, "P1")
    c.rect(bx + 2, 42, 5, 4, "B0"); c.rect(bx + 3, 42, 3, 3, "B1"); c.p(bx + 3, 42, "B2")

    # Torso (3/4 back view: mustard vest, teal sleeves, belt & dice pouch!)
    ty = 22 + bob
    c.rect(bx - 6, ty, 13, 13, "M0")
    c.rect(bx - 5, ty + 1, 11, 11, "M1")
    c.rect(bx - 4, ty + 1, 7, 7, "M2")
    # Teal sleeves
    c.rect(bx - 8, ty + 2, 3, 7, "T0"); c.rect(bx - 7, ty + 2, 2, 6, "T1"); c.p(bx - 7, ty + 3, "T2")
    c.rect(bx + 6, ty + 2, 3, 7, "T0"); c.rect(bx + 6, ty + 2, 2, 6, "T1"); c.p(bx + 7, ty + 3, "T2")
    # Belt & wooden dice pouch on back-right hip
    c.rect(bx - 6, ty + 10, 13, 3, "B0")
    c.rect(bx + 2, ty + 9, 5, 5, "B0")
    c.rect(bx + 3, ty + 10, 3, 3, "B2")
    c.p(bx + 4, ty + 10, "G2")

    # Coral scarf knotted at back with fluttering tails!
    tail_shift = 1 if frame % 2 == 1 else 0
    c.rect(bx - 5, ty - 1, 11, 3, "R0")
    c.rect(bx - 4, ty, 9, 2, "R1")
    c.rect(bx - 3, ty, 5, 1, "R2")
    c.rect(bx - 4 - tail_shift, ty + 2, 4, 6, "R0")
    c.rect(bx - 3 - tail_shift, ty + 2, 2, 5, "R1")
    c.p(bx - 3 - tail_shift, ty + 3, "R2")

    # Voluminous cascading wavy curly hair (3/4 back view — flowing vertical S-curve locks, zero polka-dots!)
    hy = 12 + bob
    for dx, dy, rx, ry in [(0, 2, 9.5, 9.2), (-6, 6, 4.2, 5.5), (5, 7, 3.8, 4.5), (-3, -4, 5.0, 4.0), (3, -4, 4.8, 3.8)]:
        c.ellipse(bx + dx, hy + dy, rx + 0.8, ry + 0.8, "H0")
    for dx, dy, rx, ry in [(0, 2, 9.0, 8.8), (-6, 6, 3.8, 5.0), (5, 7, 3.4, 4.0), (-3, -4, 4.5, 3.6), (3, -4, 4.3, 3.4)]:
        c.ellipse(bx + dx, hy + dy, rx, ry, "H1")
    # Peek of cheek & gold earring on right profile
    c.rect(bx + 6, hy + 3, 2, 4, "S2"); c.p(bx + 7, hy + 4, "S3"); c.p(bx + 6, hy + 6, "G2")
    # Flowing continuous vertical S-curve curly locks (NO isolated speckled dots!)
    # Warm sunlit crown highlight following top-left light source
    c.ellipse(bx - 2, hy - 3, 5.2, 3.0, "H2")
    c.ellipse(bx - 3, hy - 4, 3.2, 1.8, "H3")
    c.p(bx - 4, hy - 5, "H4"); c.p(bx - 3, hy - 5, "H4")
    # Continuous cascading S-shaped wave ribbons separated by dark H0 crevices
    lock_paths = [
        [(bx - 7, hy + 0), (bx - 8, hy + 2), (bx - 8, hy + 4), (bx - 7, hy + 6), (bx - 7, hy + 8), (bx - 8, hy + 10)],
        [(bx - 4, hy - 2), (bx - 5, hy + 0), (bx - 5, hy + 2), (bx - 4, hy + 4), (bx - 4, hy + 6), (bx - 5, hy + 8), (bx - 4, hy + 10)],
        [(bx - 1, hy - 3), (bx - 1, hy - 1), (bx + 0, hy + 1), (bx + 0, hy + 3), (bx - 1, hy + 5), (bx - 1, hy + 7), (bx + 0, hy + 9)],
        [(bx + 3, hy - 2), (bx + 4, hy + 0), (bx + 4, hy + 2), (bx + 3, hy + 4), (bx + 4, hy + 6), (bx + 4, hy + 8)],
    ]
    for l_idx, path in enumerate(lock_paths):
        for p_idx, (wx, wy) in enumerate(path):
            c.p(wx + 2, wy + 1, "H0")  # shadow crevice on right/bottom of each lock
            c.rect(wx, wy, 2, 2, "H2")
            # Smooth sunlit left-edge specular along upper half of left/center locks
            if l_idx <= 2 and p_idx <= 3:
                c.p(wx, wy, "H3")

    # Espada Unitária ('1'-shaped silver-gold sword) & Animation Actions
    if anim == "ataque":
        if frame == 0:
            # Disney Anticipation pullback behind shoulder!
            c.line(bx + 7, ty + 2, bx + 2, ty - 8, "V0")
            c.line(bx + 6, ty + 1, bx + 2, ty - 7, "V2")
            c.p(bx + 1, ty - 6, "G2")
            c.rect(bx + 5, ty + 1, 4, 2, "G1")
        elif frame == 1:
            # Disney Active Frame + Crisp Opaque Crescent Smear Arc (#6FE7DD + #FFE08A)!
            for a_deg in range(-65, 55, 4):
                rad = math.radians(a_deg)
                for rr, col in [(13, "Q1"), (12, "Q2"), (11, "Q3"), (10, "G2")]:
                    sx = int(round(bx + 5 + math.cos(rad) * rr))
                    sy = int(round(ty + 1 + math.sin(rad) * rr))
                    c.p(sx, sy, col)
            c.line(bx + 7, ty + 4, bx + 16, ty - 4, "V2")
            c.p(bx + 15, ty - 5, "G3")
        elif frame == 2:
            # Follow-through overshoot low forward
            c.line(bx + 8, ty + 6, bx + 16, ty + 10, "V0")
            c.line(bx + 8, ty + 5, bx + 15, ty + 9, "V2")
            c.p(bx + 15, ty + 8, "G2")
        else:
            # Recovery guard
            c.line(bx + 8, ty + 5, bx + 14, ty - 5, "V0")
            c.line(bx + 8, ty + 4, bx + 13, ty - 5, "V2")
            c.p(bx + 12, ty - 4, "G2")
    elif anim == "defesa":
        # Glowing '=' Bracelete do Igual Energy Barrier in front of Lia!
        c.ellipse(bx + 11, ty + 4, 5.5, 11.5, "Q0")
        c.ellipse(bx + 11, ty + 4, 4.4, 10.2, "Q2")
        c.ellipse(bx + 11, ty + 4, 2.8, 8.2, "Q3")
        c.rect(bx + 9, ty + 1, 5, 2, "Q0")
        c.rect(bx + 9, ty + 5, 5, 2, "Q0")
    elif anim == "vitoria":
        # Heroic Espada Unitária raised straight into the sky with golden sparkles!
        sx = bx + 8
        c.rect(sx, 2, 3, 21, "V0")
        c.rect(sx + 1, 3, 1, 18, "V2")
        c.p(sx - 1, 4, "G2"); c.p(sx - 2, 5, "G2")  # serif beak of '1'
        c.rect(sx - 2, 20, 7, 3, "G0"); c.rect(sx - 1, 21, 5, 1, "G2")
        for gx, gy in [(sx - 4, 5), (sx + 5, 8), (sx + 4, 2)]:
            c.p(gx, gy, "G3"); c.p(gx - 1, gy, "G2"); c.p(gx + 1, gy, "G2")
    else:
        # Ready combat stance holding the '1' sword forward-right
        sx = bx + 9
        sy2 = ty - 9 + bob
        c.rect(sx, sy2, 3, 15, "V0")
        c.rect(sx + 1, sy2 + 1, 1, 12, "V2")
        c.p(sx - 1, sy2 + 2, "G2"); c.p(sx - 2, sy2 + 3, "G1")
        c.rect(sx - 2, sy2 + 12, 7, 3, "G0")
        c.rect(sx - 1, sy2 + 13, 5, 1, "G2")

    return c.im.resize((64, 96), Image.Resampling.NEAREST)


def main() -> None:
    # 1. Portraits (96x96)
    for expr in ("neutra", "surpresa", "preocupada", "determinada", "feliz"):
        build_lia_portrait(expr).save(IMG_DIR / f"retrato-lia_{expr}-000.png")
    for expr in ("neutro", "preocupado", "feliz"):
        build_arquimedes_portrait(expr).save(IMG_DIR / f"retrato-arq_{expr}-000.png")
    build_tobias_portrait(False).save(IMG_DIR / "retrato-tobias_ataque-000.png")
    build_tobias_portrait(True).save(IMG_DIR / "retrato-tobias_curado-000.png")
    build_sign_portrait().save(IMG_DIR / "retrato-placa-000.png")

    # 2. Lia Overworld (24x32 — all 30 animations)
    frame_counts = {"parada": 2, "andar": 4, "correr": 4, "dash": 2, "escudo": 2}
    for suffix, has_sw in (("", False), ("_esp", True)):
        for d in ("frente", "costas", "lado"):
            for act, n_f in frame_counts.items():
                for f in range(n_f):
                    im = draw_lia_overworld_frame(d, act, f, has_sw)
                    im.save(IMG_DIR / f"liamapa-{act}_{d}{suffix}-{f:03d}.png")

    # 3. Arquimedes Overworld (24x32)
    for f in range(2):
        draw_arquimedes_overworld(f).save(IMG_DIR / f"arquimedes-parado-{f:03d}.png")

    # 4. Tobias Overworld (48x48) & Battle (96x96)
    for anim, n_f in [("parado", 2), ("ataque", 2)]:
        for f in range(n_f):
            draw_tobias(48, anim, f).save(IMG_DIR / f"tobiasmapa-{anim}-{f:03d}.png")
    for anim, n_f in [("parado", 2), ("ataque", 3), ("dano", 2), ("curado", 2)]:
        for f in range(n_f):
            draw_tobias(96, anim, f).save(IMG_DIR / f"tobiasbatalha-{anim}-{f:03d}.png")

    # 5. Lia Battle (64x96)
    for anim, n_f in [("parada", 2), ("ataque", 4), ("defesa", 2), ("dano", 2), ("vitoria", 2)]:
        for f in range(n_f):
            draw_lia_battle(anim, f).save(IMG_DIR / f"liabatalha-{anim}-{f:03d}.png")

    print("ART_CHARACTERS_OK")


if __name__ == "__main__":
    main()
