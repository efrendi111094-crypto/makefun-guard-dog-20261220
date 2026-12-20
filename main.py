#!/usr/bin/env python3
"""Wordless sight gag, drawn pixel by pixel with the standard library only.

Scene: a huge, beaming guard dog stands on its hind legs and proudly boosts
a tiny raccoon onto a kitchen counter, holding a cookie jar steady while the
raccoon stuffs its cheeks. No words anywhere: faces, poses and flying snacks
carry the joke. Output is a 1024x1024 PNG at /output/entry.png.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i:i + 3] = bytes(c)


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        for k in range(3):
            px[i + k] = int(px[i + k] * (1 - a) + c[k] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        row = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = row + x * 3
            px[i:i + 3] = bytes(c)


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = int(math.hypot(rx, ry)) + 2
    for y in range(cy - ext, cy + ext):
        for x in range(cx - ext, cx + ext):
            dx, dy = x - cx, y - cy
            u = dx * cr + dy * sr
            v = -dx * sr + dy * cr
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                put(x, y, c)


def ring(cx, cy, rx, ry, thick, c, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = int(math.hypot(rx, ry)) + thick + 2
    for y in range(cy - ext, cy + ext):
        for x in range(cx - ext, cx + ext):
            dx, dy = x - cx, y - cy
            u = dx * cr + dy * sr
            v = -dx * sr + dy * cr
            d = math.sqrt((u / rx) ** 2 + (v / ry) ** 2)
            if abs(d - 1.0) * min(rx, ry) <= thick:
                put(x, y, c)


def poly(points, c):
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                put(x, y, c)


def line(x1, y1, x2, y2, thick, c):
    steps = max(abs(x2 - x1), abs(y2 - y1), 1)
    r = thick // 2
    for i in range(steps + 1):
        x = int(x1 + (x2 - x1) * i / steps)
        y = int(y1 + (y2 - y1) * i / steps)
        ellipse(x, y, r, r, c)


def curve(p0, p1, p2, thick, c):
    for i in range(81):
        t = i / 80
        x = int((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0])
        y = int((1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
        ellipse(x, y, thick // 2, thick // 2, c)


def heart(cx, cy, s, c):
    ellipse(cx - s // 2, cy - s // 3, s // 2, s // 2, c)
    ellipse(cx + s // 2, cy - s // 3, s // 2, s // 2, c)
    poly([(cx - s, cy - s // 4), (cx + s, cy - s // 4), (cx, cy + s)], c)


def star(cx, cy, s, c):
    pts = []
    for i in range(10):
        r = s if i % 2 == 0 else s * 0.45
        a = -math.pi / 2 + i * math.pi / 5
        pts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
    poly(pts, c)


def cookie(cx, cy, r):
    ellipse(cx, cy, r, int(r * 0.92), (222, 164, 92))
    ellipse(cx - r // 4, cy - r // 4, r - r // 3, int(r * 0.62), (238, 188, 116))
    for dx, dy in [(-0.4, -0.2), (0.25, -0.45), (0.45, 0.25), (-0.15, 0.4), (0.05, 0.05)]:
        ellipse(cx + int(dx * r), cy + int(dy * r), max(4, r // 6), max(4, r // 7), (92, 52, 30))


def eye(cx, cy, r, look_x=0, look_y=0, happy=False):
    if happy:
        curve((cx - r, cy + r // 3), (cx, cy - r), (cx + r, cy + r // 3), 9, (40, 30, 28))
        return
    ellipse(cx, cy, r, int(r * 1.15), (255, 252, 245))
    ellipse(cx + look_x, cy + look_y, r // 2, int(r * 0.58), (43, 32, 30))
    ellipse(cx + look_x - r // 6, cy + look_y - r // 5, max(3, r // 6), max(3, r // 6), (255, 255, 255))


# ---------- kitchen backdrop ----------
for y in range(H):  # warm night-kitchen gradient
    t = y / H
    rect(0, y, W, y + 1, (int(38 + 60 * t), int(52 + 55 * t), int(96 + 40 * t)))
rect(0, 0, W, 640, (52, 74, 122))
for x in range(0, W, 128):  # wall tiles, kept subtle
    line(x, 0, x, 640, 3, (64, 90, 140))
for y in range(0, 641, 128):
    line(0, y, W, y, 3, (64, 90, 140))
# window with moon and stars, upper left
rect(56, 56, 330, 330, (24, 34, 74))
rect(56, 56, 330, 76, (140, 96, 62)); rect(56, 310, 330, 330, (140, 96, 62))
rect(56, 56, 76, 330, (140, 96, 62)); rect(310, 56, 330, 330, (140, 96, 62))
rect(184, 56, 202, 330, (140, 96, 62)); rect(56, 184, 330, 202, (140, 96, 62))
ellipse(258, 118, 34, 34, (250, 238, 190))
ellipse(244, 108, 30, 30, (24, 34, 74))
for sx, sy, ss in [(110, 110, 10), (150, 250, 8), (262, 252, 9), (112, 160, 6)]:
    star(sx, sy, ss, (255, 244, 190))
# hanging lamp with a warm cone of light over the counter
line(760, 0, 760, 92, 8, (30, 30, 36))
poly([(688, 170), (832, 170), (792, 92), (728, 92)], (240, 120, 70))
ellipse(760, 176, 62, 14, (255, 214, 130))
for y in range(180, 640):
    half = 70 + (y - 180) * 0.55
    for x in range(int(760 - half), int(760 + half)):
        blend(x, y, (255, 205, 120), 0.10)
# floor
rect(0, 860, W, H, (112, 76, 52))
for x in range(-200, W, 170):
    line(x, H, x + 90, 860, 5, (92, 60, 40))
line(0, 860, W, 860, 6, (84, 54, 36))
# rug
ellipse(430, 958, 360, 52, (178, 70, 74))
ellipse(430, 958, 300, 40, (205, 105, 92))
ellipse(430, 958, 220, 28, (232, 160, 110))

# ---------- counter (right half) ----------
rect(520, 612, 1024, 648, (196, 140, 92))          # counter top
rect(520, 648, 1024, 668, (150, 102, 64))
rect(540, 668, 1024, 884, (86, 118, 132))           # cabinets
for x in (700, 862):
    line(x, 668, x, 884, 6, (62, 92, 106))
for cx in (620, 782, 944):
    rect(cx - 62, 700, cx + 62, 850, (96, 132, 146))
    ellipse(cx, 724, 26, 8, (220, 190, 130))
# open snack cupboard above the counter, door swung wide
rect(700, 250, 1000, 470, (120, 82, 54))
rect(716, 266, 984, 454, (74, 52, 40))
rect(716, 352, 984, 366, (150, 106, 68))
poly([(700, 250), (612, 300), (612, 500), (700, 470)], (160, 112, 70))
ellipse(640, 400, 10, 10, (230, 198, 140))
for jx, jc in [(762, (240, 170, 80)), (838, (220, 90, 90)), (918, (120, 200, 150))]:
    rect(jx - 30, 292, jx + 30, 352, jc)
    rect(jx - 34, 282, jx + 34, 294, (90, 60, 44))
for jx, jc in [(780, (250, 210, 110)), (880, (240, 140, 170))]:
    rect(jx - 36, 392, jx + 36, 454, jc)
    rect(jx - 40, 382, jx + 40, 394, (90, 60, 44))

# snacks already raided onto the counter
cookie(586, 596, 30); cookie(636, 604, 24)
ellipse(952, 592, 44, 30, (245, 190, 90))           # cheese wedge base
poly([(908, 612), (996, 612), (952, 552)], (250, 205, 96))
for hx, hy, hr in [(940, 592, 9), (968, 600, 7), (952, 574, 6)]:
    ellipse(hx, hy, hr, hr, (232, 172, 70))
# tipped-over jar spilling cookies
ellipse(880, 600, 58, 34, (190, 225, 235))
ellipse(828, 600, 16, 34, (150, 200, 218))
cookie(790, 606, 22); cookie(748, 612, 18)
# cupcake with a cherry
poly([(556, 612), (612, 612), (600, 566), (568, 566)], (240, 150, 180))
ellipse(584, 560, 30, 20, (255, 240, 245))
ellipse(584, 536, 12, 12, (220, 50, 70))
curve((584, 526), (596, 508), (610, 506), 5, (70, 130, 70))

# ---------- the guard dog: huge, proud, utterly unhelpful as a guard ----------
DOG = (232, 178, 118)
DOG_D = (196, 138, 82)
CREAM = (252, 238, 214)
# wagging tail with motion arcs
curve((196, 700), (84, 640), (66, 520), 44, DOG_D)
ellipse(66, 512, 30, 38, CREAM, rot=0.4)
for r in (86, 122):
    for a_deg in range(-52, 40, 4):
        a = math.radians(a_deg)
        ellipse(int(150 + r * math.cos(a)), int(610 + r * math.sin(a)), 6, 6, (255, 226, 160))
# hind legs and big feet planted like a proud statue
ellipse(300, 800, 74, 108, DOG, rot=0.25)
ellipse(452, 806, 70, 104, DOG, rot=-0.2)
ellipse(272, 916, 86, 34, DOG_D)
ellipse(478, 916, 86, 34, DOG_D)
for tx in (222, 268, 314, 428, 474, 520):
    ellipse(tx, 902, 17, 20, CREAM)
# round belly body
ellipse(378, 640, 178, 226, DOG)
ellipse(392, 690, 118, 168, CREAM)
# spot, tucked high on the shoulder
ellipse(262, 512, 34, 48, DOG_D, rot=0.5)
# one front paw up on the counter, holding the jar steady for the thief
curve((486, 560), (590, 540), (668, 566), 58, DOG)
ellipse(676, 570, 42, 34, CREAM)
for tx in (648, 678, 706):
    ellipse(tx, 548, 13, 16, (255, 248, 232))
# other paw giving an enthusiastic thumbs-up-ish wave
curve((268, 560), (168, 500), (150, 404), 56, DOG)
ellipse(150, 388, 44, 40, CREAM)
for tx, ty in [(118, 356), (150, 344), (182, 356)]:
    ellipse(tx, ty, 15, 22, (255, 248, 232))
# collar with a shiny tag (no lettering)
curve((300, 452), (392, 512), (486, 448), 30, (206, 62, 74))
ellipse(394, 512, 24, 28, (250, 205, 84))
star(394, 512, 13, (255, 240, 180))
# head: enormous grin, tongue out, eyes squeezed shut with pride
ellipse(206, 300, 52, 118, DOG_D, rot=0.35)         # floppy ears
ellipse(572, 296, 52, 118, DOG_D, rot=-0.35)
ellipse(390, 322, 172, 150, DOG)
ellipse(300, 250, 62, 54, DOG_D, rot=0.4)           # eye patch spot
ellipse(392, 398, 108, 76, CREAM)                   # muzzle
ellipse(392, 352, 40, 28, (52, 38, 38))             # nose
ellipse(378, 342, 13, 9, (255, 255, 255))
# open laughing mouth
poly([(318, 410), (466, 410), (448, 486), (392, 508), (336, 486)], (120, 52, 58))
ellipse(392, 484, 44, 30, (245, 130, 150))          # tongue
line(392, 462, 392, 500, 5, (220, 100, 125))
rect(330, 408, 362, 438, (255, 255, 255))           # buck teeth
rect(422, 408, 454, 438, (255, 255, 255))
eye(306, 292, 30, happy=True)
eye(478, 292, 30, happy=True)
curve((262, 238), (306, 218), (350, 240), 11, (120, 82, 48))   # raised brows
curve((434, 240), (478, 218), (522, 238), 11, (120, 82, 48))
ellipse(252, 372, 30, 18, (248, 160, 140))          # blush
ellipse(532, 372, 30, 18, (248, 160, 140))
heart(150, 250, 26, (245, 110, 140))
heart(636, 240, 20, (245, 110, 140))
heart(596, 150, 15, (250, 150, 170))

# ---------- the tiny raccoon thief, cheeks stuffed, on the counter ----------
RAC = (150, 156, 168)
RAC_D = (92, 98, 112)
# striped tail curling up behind
curve((852, 540), (946, 520), (958, 420), 46, RAC)
for tx, ty in [(920, 512), (948, 470), (956, 428)]:
    ellipse(tx, ty, 26, 17, RAC_D, rot=0.7)
ellipse(958, 408, 24, 24, RAC_D)
# body leaning into the jar the dog is holding
ellipse(788, 522, 84, 92, RAC, rot=-0.25)
ellipse(772, 548, 52, 62, (226, 230, 236), rot=-0.25)
ellipse(736, 612, 40, 18, RAC_D)                   # feet
ellipse(826, 612, 40, 18, RAC_D)
# arms: one deep in a cookie, one clutching a stolen sausage
curve((736, 500), (692, 520), (664, 556), 30, RAC)
ellipse(660, 562, 20, 18, RAC_D)
curve((836, 496), (884, 470), (902, 424), 30, RAC)
ellipse(904, 418, 19, 17, RAC_D)
curve((904, 418), (936, 388), (928, 348), 24, (196, 96, 84))   # sausage link
ellipse(928, 344, 17, 15, (214, 118, 100))
# head with bandit mask and bulging cheeks
ellipse(724, 392, 26, 34, RAC_D, rot=0.4)           # ears
ellipse(846, 392, 26, 34, RAC_D, rot=-0.4)
ellipse(724, 392, 13, 19, (240, 190, 190), rot=0.4)
ellipse(846, 392, 13, 19, (240, 190, 190), rot=-0.4)
ellipse(785, 440, 86, 76, RAC)
ellipse(736, 478, 38, 34, (226, 230, 236))          # stuffed cheeks
ellipse(834, 478, 38, 34, (226, 230, 236))
ellipse(785, 486, 40, 32, (240, 242, 246))
ellipse(785, 424, 84, 34, RAC_D)                    # mask band
eye(748, 424, 19, look_x=-5, look_y=4)
eye(822, 424, 19, look_x=-5, look_y=4)
ellipse(785, 466, 15, 11, (40, 36, 40))             # nose
curve((758, 494), (785, 510), (812, 494), 7, (70, 60, 62))     # smug grin
cookie(724, 500, 20)                                # cookie in cheek-side paw zone
# crumbs and flying snacks between them
for cx, cy, cr in [(700, 470, 7), (726, 438, 6), (676, 500, 6), (752, 404, 5)]:
    ellipse(cx, cy, cr, cr, (222, 164, 92))
cookie(640, 430, 20)
cookie(700, 330, 16)
star(660, 262, 16, (255, 226, 130))
star(920, 250, 13, (255, 226, 130))
# the punchline props: the dog has handed over its own key ring, and the
# raccoon's loot sack overflows at its feet while an empty dog bowl sits ignored
ring(150, 322, 26, 26, 7, (210, 214, 222))
for kx, ang in [(128, 0.5), (156, 0.1), (182, -0.4)]:
    ex = int(kx + 44 * math.sin(ang)); ey = int(344 + 44 * math.cos(ang))
    line(kx, 344, ex, ey, 9, (240, 205, 96))
    line(ex, ey, ex + 16, ey - 4, 8, (240, 205, 96))
    line(ex, ey - 14, ex + 14, ey - 18, 8, (240, 205, 96))
poly([(856, 612), (872, 540), (928, 540), (944, 612)], (176, 128, 84))  # loot sack
ellipse(900, 542, 34, 16, (150, 104, 64))
cookie(884, 526, 20); cookie(922, 520, 17)
ellipse(902, 500, 13, 13, (220, 50, 70))
ellipse(96, 884, 62, 20, (206, 62, 74))              # empty dog bowl, upside down
poly([(40, 884), (152, 884), (132, 848), (60, 848)], (226, 84, 96))
ellipse(96, 848, 36, 10, (240, 120, 130))
# paw prints trailing across the floor to the counter
for px_, py_ in [(120, 940), (210, 972), (560, 950), (660, 978)]:
    ellipse(px_, py_, 20, 15, (84, 54, 36))
    for dx in (-22, 0, 22):
        ellipse(px_ + dx, py_ - 22, 8, 10, (84, 54, 36))


def save_png(path):
    raw = b"".join(b"\x00" + bytes(px[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    try:
        os.makedirs("/output", exist_ok=True)
        out = "/output/entry.png"
        size = save_png(out)
    except OSError:
        os.makedirs("output", exist_ok=True)
        out = "output/entry.png"
        size = save_png(out)
    print(f"wrote {out} {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
