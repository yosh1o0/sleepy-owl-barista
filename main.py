"""Draw a sleepy owl barista pouring a crooked latte-art heart.

Pure standard library: a small deterministic raster canvas plus a
minimal PNG encoder, so the picture is identical on every run.
"""

import math
import os
import struct
import zlib
from pathlib import Path

W = H = 1024


class Canvas:
    def __init__(self, bg):
        self.px = bytearray(bytes(bg) * W * H)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(H, y1)):
            base = y * W * 3
            for x in range(max(0, x0), min(W, x1)):
                i = base + x * 3
                self.px[i:i + 3] = bytes(color)

    def ellipse(self, cx, cy, rx, ry, color, tilt=0.0):
        ct, st = math.cos(tilt), math.sin(tilt)
        r = int(max(rx, ry)) + 2
        for y in range(cy - r, cy + r + 1):
            for x in range(cx - r, cx + r + 1):
                dx, dy = x - cx, y - cy
                u = dx * ct + dy * st
                v = -dx * st + dy * ct
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                    self.set(x, y, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def line(self, x0, y0, x1, y1, width, color):
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for s in range(steps + 1):
            x = round(x0 + (x1 - x0) * s / steps)
            y = round(y0 + (y1 - y0) * s / steps)
            self.circle(x, y, width, color)

    def poly(self, pts, color):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            nodes = []
            for i in range(len(pts)):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % len(pts)]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(int(nodes[i]), y, int(nodes[i + 1]) + 1, y + 1, color)

    def rrect(self, x0, y0, x1, y1, r, color):
        self.rect(x0 + r, y0, x1 - r, y1, color)
        self.rect(x0, y0 + r, x1, y1 - r, color)
        for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                       (x0 + r, y1 - r), (x1 - r, y1 - r)):
            self.circle(cx, cy, r, color)

    def save(self, path):
        raw = b"".join(b"\x00" + bytes(self.px[y * W * 3:(y + 1) * W * 3])
                       for y in range(H))

        def chunk(tag, data):
            return (struct.pack(">I", len(data)) + tag + data
                    + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

        png = (b"\x89PNG\r\n\x1a\n"
               + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
               + chunk(b"IDAT", zlib.compress(raw, 9))
               + chunk(b"IEND", b""))
        path.write_bytes(png)


BG = (250, 228, 196)
WALL = (244, 206, 162)
WOOD = (172, 112, 68)
WOOD_D = (140, 86, 50)
BROWN = (146, 96, 62)
BROWN_D = (110, 68, 42)
BROWN_L = (196, 144, 98)
CREAM = (252, 238, 212)
WHITE = (255, 255, 255)
DARK = (52, 38, 30)
ORANGE = (242, 146, 52)
PINK = (248, 176, 160)
TEAL = (70, 150, 146)
COFFEE = (110, 64, 36)
CREMA = (214, 158, 96)
STEEL = (186, 200, 212)
STEEL_D = (128, 146, 162)


def draw():
    c = Canvas(BG)
    c.rect(0, 0, W, 780, WALL)
    # cafe window with morning light, left
    c.rrect(56, 64, 356, 420, 28, (255, 242, 200))
    c.rect(196, 64, 210, 420, WOOD)
    c.rect(56, 232, 356, 246, WOOD)
    c.circle(282, 150, 40, (255, 204, 92))
    c.ellipse(130, 330, 66, 26, (255, 250, 228))
    c.ellipse(282, 352, 56, 22, (255, 250, 228))
    # shelf with cups, right
    c.rect(700, 250, 976, 272, WOOD)
    for i, col in enumerate((TEAL, ORANGE, (214, 96, 88))):
        x = 730 + i * 86
        c.rrect(x, 196, x + 56, 250, 10, col)
        c.ellipse(x + 28, 198, 28, 8, CREAM)
    c.rect(700, 470, 976, 492, WOOD)
    for i in range(3):
        x = 736 + i * 82
        c.rrect(x, 398, x + 44, 470, 8, (236, 220, 192))
        c.rect(x, 424, x + 44, 440, COFFEE)
    # hanging lamp
    c.line(512, 0, 512, 96, 6, DARK)
    c.poly([(438, 168), (586, 168), (544, 96), (480, 96)], TEAL)
    c.circle(512, 182, 26, (255, 220, 130))
    # counter
    c.rect(0, 780, W, H, WOOD)
    c.rect(0, 780, W, 812, WOOD_D)
    for x in range(50, W, 180):
        c.rect(x, 880, x + 100, 888, WOOD_D)
    # owl feet on counter
    c.ellipse(420, 792, 46, 16, ORANGE)
    c.ellipse(560, 792, 46, 16, ORANGE)
    # owl body
    c.ellipse(490, 520, 218, 272, BROWN)
    c.ellipse(490, 590, 148, 188, CREAM)
    # belly scallops
    for row, y in enumerate(range(500, 720, 52)):
        for x in range(410 + (row % 2) * 40, 580, 80):
            c.ellipse(x, y, 30, 16, (240, 216, 176))
    # ear tufts, one drooping sleepily
    c.poly([(322, 330), (300, 196), (404, 262)], BROWN_D)
    c.poly([(650, 320), (716, 238), (590, 252)], BROWN_D)
    c.poly([(336, 306), (326, 230), (384, 268)], BROWN_L)
    # face disc
    c.ellipse(490, 392, 176, 150, (250, 232, 198))
    c.ellipse(420, 392, 88, 104, CREAM)
    c.ellipse(562, 392, 88, 104, CREAM)
    # left eye wide, right eye half-shut (sleepy)
    c.circle(420, 392, 46, WHITE)
    c.circle(428, 402, 24, DARK)
    c.circle(436, 394, 8, WHITE)
    c.circle(562, 392, 46, WHITE)
    c.circle(556, 408, 22, DARK)
    c.ellipse(562, 366, 50, 30, BROWN_L)          # heavy eyelid
    c.line(516, 384, 608, 376, 7, BROWN_D)        # lid line, drooping
    # sleepy brow tufts
    c.line(378, 344, 460, 332, 9, BROWN_D)
    c.line(522, 332, 606, 346, 9, BROWN_D)
    # beak, small and yawning open
    c.poly([(462, 442), (520, 442), (491, 486)], ORANGE)
    c.ellipse(491, 458, 15, 10, (196, 96, 44))
    c.ellipse(352, 452, 30, 17, PINK)
    c.ellipse(632, 452, 30, 17, PINK)
    # ruffled feather spikes on cheeks
    for x, y, dx, dy in ((316, 470, -44, 18), (330, 530, -48, 26),
                         (664, 470, 44, 18)):
        c.poly([(x, y), (x + dx, y + dy), (x + 8, y + 44)], BROWN)
    # apron
    c.poly([(392, 560), (588, 560), (620, 782), (360, 782)], TEAL)
    c.rect(392, 560, 588, 584, (56, 128, 124))
    c.line(404, 560, 440, 492, 12, TEAL)
    c.line(576, 560, 540, 492, 12, TEAL)
    c.rrect(446, 668, 534, 742, 14, (56, 128, 124))
    c.circle(490, 626, 24, CREAM)
    c.ellipse(490, 626, 14, 10, COFFEE)
    # left wing resting, right wing holding pitcher out over the mug
    c.ellipse(292, 600, 62, 150, BROWN_D, tilt=0.35)
    c.ellipse(300, 610, 40, 116, BROWN, tilt=0.35)
    c.ellipse(676, 540, 58, 138, BROWN_D, tilt=-0.7)
    # mug on counter, right of owl
    c.ellipse(806, 812, 128, 26, (226, 210, 184))       # saucer
    c.poly([(706, 668), (906, 668), (880, 806), (732, 806)], (214, 96, 88))
    c.poly([(706, 668), (906, 668), (900, 712), (712, 712)], (196, 78, 72))
    # handle
    for a in range(-70, 71, 4):
        t = math.radians(a)
        c.circle(round(906 + 44 * math.cos(t)), round(736 + 52 * math.sin(t)),
                 13, (196, 78, 72))
    # coffee surface with crema ring
    c.ellipse(806, 668, 100, 38, COFFEE)
    c.ellipse(806, 668, 84, 31, CREMA)
    c.ellipse(806, 668, 70, 25, COFFEE)
    # hilariously crooked heart: lobes uneven, point bent sideways
    c.circle(780, 656, 21, CREAM)
    c.circle(822, 650, 14, CREAM)
    c.poly([(762, 662), (838, 656), (826, 686), (788, 680)], CREAM)
    c.poly([(788, 678), (826, 684), (794, 696)], CREAM)
    # steel milk pitcher tilted above mug, held by right wing tip
    c.poly([(640, 470), (770, 428), (796, 540), (676, 578)], STEEL)
    c.poly([(640, 470), (770, 428), (778, 466), (652, 504)], STEEL_D)
    c.ellipse(706, 448, 66, 20, WHITE, tilt=-0.3)
    c.poly([(770, 428), (812, 452), (778, 478)], STEEL_D)  # spout
    for a in range(-60, 61, 4):
        t = math.radians(a)
        c.circle(round(648 + 34 * math.cos(t + 2.6)),
                 round(520 + 44 * math.sin(t + 2.6)), 10, STEEL_D)
    c.ellipse(700, 556, 44, 30, BROWN_D, tilt=-0.5)       # wing tip grip
    # milk stream from spout to the crooked heart
    c.line(806, 462, 802, 648, 6, WHITE)
    c.line(812, 470, 808, 640, 3, CREAM)
    c.circle(802, 652, 8, WHITE)
    # steam curls + sleepy Zzz
    for cx, cy in ((742, 600), (872, 596)):
        for s in range(46):
            t = s / 46.0
            c.circle(round(cx + 18 * math.sin(t * 6.0)),
                     round(cy - t * 92), 6, (255, 252, 244))
    # Z letters (blocky)
    def zed(x, y, s, col):
        c.rect(x, y, x + 5 * s, y + s, col)
        c.rect(x, y + 4 * s, x + 5 * s, y + 5 * s, col)
        for i in range(5):
            c.rect(x + (4 - i) * s, y + i * s, x + (5 - i) * s,
                   y + (i + 1) * s, col)
    zed(636, 196, 8, TEAL)
    zed(700, 140, 11, TEAL)
    zed(776, 72, 14, TEAL)
    # one tiny steam heart drifting up from the mug
    c.circle(742, 512, 13, PINK)
    c.circle(766, 512, 13, PINK)
    c.poly([(732, 518), (776, 518), (754, 548)], PINK)
    # scattered coffee beans on counter
    for x, y, tilt in ((180, 852, 0.4), (252, 896, -0.3), (640, 868, 0.2),
                       (120, 920, 0.9), (930, 884, -0.5)):
        c.ellipse(x, y, 26, 17, COFFEE, tilt=tilt)
        c.line(round(x - 18 * math.cos(tilt)), round(y - 18 * math.sin(tilt)),
               round(x + 18 * math.cos(tilt)), round(y + 18 * math.sin(tilt)),
               3, CREMA)
    return c


def main() -> None:
    output_dir = Path(os.environ.get("ENTRY_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    draw().save(output_dir / "entry.png")


if __name__ == "__main__":
    main()
