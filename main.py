import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(color)


def blend(x, y, color, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + color[k] * a)


def ellipse(cx, cy, rx, ry, color, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = int(max(rx, ry)) + 2
    for y in range(int(cy - ext), int(cy + ext) + 1):
        for x in range(int(cx - ext), int(cx + ext) + 1):
            dx, dy = x - cx, y - cy
            u = (dx * cr + dy * sr) / rx
            v = (-dx * sr + dy * cr) / ry
            if u * u + v * v <= 1.0:
                put(x, y, color)


def ring(cx, cy, rx, ry, thick, color, rot=0.0, a0=0.0, a1=6.2832):
    steps = 900
    for s in range(steps + 1):
        t = a0 + (a1 - a0) * s / steps
        x = cx + rx * math.cos(t) * math.cos(rot) - ry * math.sin(t) * math.sin(rot)
        y = cy + rx * math.cos(t) * math.sin(rot) + ry * math.sin(t) * math.cos(rot)
        ellipse(x, y, thick, thick, color)


def polygon(points, color):
    ys = [p[1] for p in points]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        nodes = []
        for i in range(len(points)):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % len(points)]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                put(x, y, color)


def line(x1, y1, x2, y2, thick, color):
    n = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for i in range(n + 1):
        ellipse(x1 + (x2 - x1) * i / n, y1 + (y2 - y1) * i / n, thick, thick, color)


def paw(cx, cy, scale, color):
    ellipse(cx, cy, 26 * scale, 20 * scale, color)
    for dx, dy in ((-34, -22), (-12, -34), (12, -34), (34, -22)):
        ellipse(cx + dx * scale, cy + dy * scale, 11 * scale, 14 * scale, color)


WALL = (250, 238, 214)
FLOOR = (222, 178, 128)
INK = (52, 44, 48)
ORANGE = (238, 138, 60)
CREAM = (255, 226, 188)
DARK = (196, 96, 44)
PINK = (244, 150, 150)
TERRA = (190, 92, 58)
TERRA_D = (150, 66, 42)
SOIL = (96, 64, 44)
GREEN = (86, 158, 92)
GREEN_D = (58, 120, 70)


def draw():
    for y in range(H):
        c = WALL if y < 720 else FLOOR
        for x in range(W):
            put(x, y, c)
    for y in range(720, H, 72):
        line(0, y, W, y, 2, (198, 152, 104))
    ellipse(512, 880, 430, 92, (206, 158, 108))
    # picture frame, crooked, on the wall
    polygon([(120, 120), (330, 96), (344, 300), (134, 326)], (170, 120, 80))
    polygon([(142, 140), (312, 120), (324, 282), (154, 302)], (214, 232, 238))
    ellipse(232, 196, 44, 44, (248, 206, 92))
    polygon([(154, 302), (324, 282), (300, 302), (180, 302)], GREEN)
    # spilled soil trail from the pot toward the cat
    for cx, cy, rx, ry in ((700, 856, 150, 34), (596, 876, 110, 28),
                           (512, 858, 72, 20), (788, 884, 96, 24)):
        ellipse(cx, cy, rx, ry, SOIL)
    for cx, cy, r in ((640, 838, 13), (560, 884, 10), (736, 896, 12),
                      (470, 876, 8), (812, 852, 9), (604, 850, 7)):
        ellipse(cx, cy, r, r * 0.7, (74, 48, 32))
    # overturned flowerpot on its side, mouth facing left
    polygon([(700, 700), (700, 852), (880, 820), (880, 732)], TERRA)
    ellipse(880, 776, 26, 46, TERRA_D)
    ellipse(700, 776, 30, 78, TERRA_D)
    ellipse(700, 776, 20, 62, SOIL)
    line(700, 706, 880, 736, 7, TERRA_D)
    line(700, 846, 880, 818, 7, TERRA_D)
    # plant flopped out of the mouth onto the floor
    line(692, 770, 600, 822, 7, GREEN_D)
    line(692, 756, 616, 786, 6, GREEN_D)
    for cx, cy, rx, ry, rot in ((596, 830, 52, 20, 0.5), (560, 800, 44, 17, -0.4),
                                (626, 790, 40, 15, 0.9), (540, 846, 38, 14, 0.2)):
        ellipse(cx, cy, rx, ry, GREEN, rot)
    ellipse(516, 820, 17, 17, (232, 92, 110))
    ellipse(516, 820, 7, 7, (250, 206, 92))
    # cat tail curling up behind the body
    ring(196, 700, 96, 150, 26, ORANGE, rot=0.35, a0=2.6, a1=5.6)
    ring(196, 700, 96, 150, 27, DARK, rot=0.35, a0=5.15, a1=5.6)
    # body, sitting upright and proud
    ellipse(372, 700, 168, 196, ORANGE)
    ellipse(372, 742, 104, 142, CREAM)
    for dx in (-120, -84, 84, 120):
        line(372 + dx, 580, 372 + dx * 1.08, 640, 9, DARK)
    # front legs straight down, paws planted in the soil
    line(316, 760, 308, 884, 34, ORANGE)
    line(428, 760, 436, 884, 34, ORANGE)
    ellipse(306, 896, 46, 24, CREAM)
    ellipse(440, 896, 46, 24, CREAM)
    for x in (288, 308, 328, 422, 442, 462):
        line(x, 884, x, 902, 3, INK)
    ellipse(232, 884, 62, 30, ORANGE)
    ellipse(514, 884, 62, 30, ORANGE)
    # ears
    polygon([(252, 392), (282, 238), (386, 330)], ORANGE)
    polygon([(492, 392), (462, 238), (358, 330)], ORANGE)
    polygon([(278, 356), (294, 282), (348, 330)], PINK)
    polygon([(466, 356), (450, 282), (396, 330)], PINK)
    # head
    ellipse(372, 430, 168, 148, ORANGE)
    ellipse(372, 492, 96, 72, CREAM)
    for dx in (-52, 0, 52):
        line(372 + dx, 292, 372 + dx, 336, 9, DARK)
    # huge innocent eyes looking up and away from the mess
    for cx in (308, 436):
        ellipse(cx, 428, 44, 52, (255, 255, 255))
        ellipse(cx - 12, 412, 24, 30, (70, 140, 110))
        ellipse(cx - 14, 410, 12, 17, INK)
        ellipse(cx - 20, 398, 7, 7, (255, 255, 255))
    # raised brows: who, me?
    ring(308, 372, 46, 26, 6, DARK, a0=3.4, a1=5.9)
    ring(436, 372, 46, 26, 6, DARK, a0=3.4, a1=5.9)
    # nose and tiny innocent mouth
    polygon([(356, 486), (388, 486), (372, 504)], PINK)
    ring(356, 506, 17, 13, 4, INK, a0=0.2, a1=2.9)
    ring(388, 506, 17, 13, 4, INK, a0=0.2, a1=2.9)
    for side in (-1, 1):
        for dy, tilt in ((-14, -26), (2, -4), (18, 20)):
            line(372 + side * 84, 488 + dy, 372 + side * 196,
                 488 + dy + tilt, 3, (120, 104, 96))
    ellipse(268, 500, 30, 16, PINK)
    ellipse(476, 500, 30, 16, PINK)
    # halo of innocence
    ring(372, 206, 92, 24, 9, (250, 206, 92))
    # muddy paw prints leading away from the pot to the cat
    paw(660, 918, 0.8, SOIL)
    paw(576, 946, 0.8, SOIL)
    paw(492, 920, 0.8, SOIL)
    # one soil smudge on the cat's cheek
    ellipse(486, 462, 16, 9, SOIL, rot=0.6)


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def main():
    draw()
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.png", "wb") as fh:
        fh.write(png)
    os.chmod("/output/entry.png", 0o644)


if __name__ == "__main__":
    main()
