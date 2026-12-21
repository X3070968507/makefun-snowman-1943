#!/usr/bin/env python3
"""A snowman patiently queues for hot coffee — drawn with PIL, deterministically."""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample, then downscale to 1024 for smooth edges
W = 1024 * S
INK = (74, 44, 34, 255)
CREAM = (255, 243, 222, 255)


def sc(v):
    return v * S


def box(d, xy, **kw):
    d.rounded_rectangle([sc(x) for x in xy], radius=sc(kw.pop("r", 10)), **kw)


def ell(d, xy, **kw):
    d.ellipse([sc(x) for x in xy], **kw)


def line(d, pts, fill, width):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=sc(width), joint="curve")


def poly(d, pts, **kw):
    d.polygon([(sc(x), sc(y)) for x, y in pts], **kw)


def arc(d, xy, a0, a1, fill, width):
    d.arc([sc(x) for x in xy], a0, a1, fill=fill, width=sc(width))


def gradient(size, top, bottom):
    img = Image.new("RGB", (1, size))
    for y in range(size):
        t = y / max(1, size - 1)
        img.putpixel((0, y), tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)))
    return img.resize((size, size)).convert("RGBA")


def steam(d, x, y, h=90, color=(255, 255, 255, 210), w=9):
    pts = []
    for i in range(41):
        t = i / 40
        pts.append((x + math.sin(t * math.pi * 2.2) * 13 * (0.4 + t), y - t * h))
    line(d, pts, color, w)


def cup(d, x, y, s=1.0, body=(255, 252, 246, 255), sleeve=(196, 108, 62, 255), lid=True):
    """Takeaway coffee cup centred at x, top at y."""
    w1, w2, h = 34 * s, 25 * s, 78 * s
    poly(d, [(x - w1, y), (x + w1, y), (x + w2, y + h), (x - w2, y + h)], fill=body, outline=INK, width=sc(4))
    poly(d, [(x - w1 + 4 * s, y + 26 * s), (x + w1 - 4 * s, y + 26 * s),
             (x + w2 + 2 * s, y + 56 * s), (x - w2 - 2 * s, y + 56 * s)], fill=sleeve)
    ell(d, [x - 9 * s, y + 32 * s, x + 9 * s, y + 50 * s], fill=(255, 226, 170, 255))
    if lid:
        box(d, [x - w1 - 5 * s, y - 16 * s, x + w1 + 5 * s, y + 4 * s], r=8 * s,
            fill=(120, 72, 48, 255), outline=INK, width=sc(4))


def person(d, x, ground, h, coat, hat, skin, scarf, flip=1, cup_in_hand=False, watch=False):
    """Simple bundled-up customer in profile-ish view, facing `flip` direction."""
    head_r = h * 0.115
    hy = ground - h + head_r
    # legs / boots
    line(d, [(x - 14, ground - h * 0.34), (x - 16, ground - 12)], (62, 58, 74, 255), 20)
    line(d, [(x + 16, ground - h * 0.34), (x + 20, ground - 12)], (62, 58, 74, 255), 20)
    box(d, [x - 34, ground - 16, x - 2, ground], r=7, fill=(52, 38, 34, 255))
    box(d, [x + 6, ground - 16, x + 40, ground], r=7, fill=(52, 38, 34, 255))
    # coat body
    box(d, [x - h * 0.17, hy + head_r * 0.55, x + h * 0.17, ground - h * 0.27], r=42,
        fill=coat, outline=INK, width=sc(5))
    line(d, [(x, hy + head_r * 0.7), (x, ground - h * 0.30)], (0, 0, 0, 60), 5)
    for i in range(3):
        ell(d, [x - 6, hy + head_r + 34 + i * 42, x + 6, hy + head_r + 46 + i * 42], fill=CREAM)
    # arm reaching forward-down
    ax, ay = x + flip * h * 0.15, hy + head_r + h * 0.13
    hx, hyy = x + flip * h * 0.30, ground - h * 0.42
    line(d, [(ax, ay), (x + flip * h * 0.27, ay + h * 0.16), (hx, hyy)], coat, 30)
    ell(d, [hx - 15, hyy - 15, hx + 15, hyy + 15], fill=scarf, outline=INK, width=sc(4))
    if cup_in_hand:
        cup(d, hx + flip * 10, hyy - 118, 0.82)
        steam(d, hx + flip * 10, hyy - 146, 62, (255, 255, 255, 210), 7)
    if watch:
        ell(d, [hx - 17, hyy - 17, hx + 17, hyy + 17], fill=(255, 250, 235, 255), outline=INK, width=sc(4))
        line(d, [(hx, hyy), (hx, hyy - 11)], INK, 4)
        line(d, [(hx, hyy), (hx + 9, hyy + 4)], INK, 4)
    # head
    ell(d, [x - head_r, hy - head_r, x + head_r, hy + head_r], fill=skin, outline=INK, width=sc(5))
    # hat
    arc(d, [x - head_r - 3, hy - head_r - 14, x + head_r + 3, hy + head_r * 0.55], 180, 360, hat, 30)
    box(d, [x - head_r - 6, hy - head_r * 0.42, x + head_r + 6, hy - head_r * 0.08], r=12,
        fill=hat, outline=INK, width=sc(4))
    ell(d, [x - 13, hy - head_r - 34, x + 13, hy - head_r - 8], fill=CREAM, outline=INK, width=sc(3))
    # face: eye looking toward flip, nose, cheek, small mouth
    ex = x + flip * head_r * 0.38
    ell(d, [ex - 5, hy - 4, ex + 5, hy + 8], fill=INK)
    ell(d, [x + flip * head_r * 0.78 - 8, hy + 6, x + flip * head_r * 0.78 + 8, hy + 22], fill=skin)
    ell(d, [x + flip * head_r * 0.18 - 13, hy + 14, x + flip * head_r * 0.18 + 13, hy + 34],
        fill=(244, 150, 130, 160))
    arc(d, [x + flip * head_r * 0.30 - 14, hy + 12, x + flip * head_r * 0.30 + 14, hy + 36],
        15, 120, INK, 4)
    # scarf
    box(d, [x - head_r * 0.95, hy + head_r * 0.62, x + head_r * 0.95, hy + head_r * 1.12], r=16,
        fill=scarf, outline=INK, width=sc(4))
    box(d, [x - flip * head_r * 0.75 - 13, hy + head_r * 0.95, x - flip * head_r * 0.75 + 13,
            hy + head_r * 1.95], r=10, fill=scarf, outline=INK, width=sc(4))


def snowman(d, cx, ground):
    # soft shadow + melt puddle
    ell(d, [cx - 175, ground - 26, cx + 185, ground + 30], fill=(120, 160, 200, 90))
    ell(d, [cx - 150, ground - 18, cx + 165, ground + 24], fill=(168, 205, 238, 200))
    ell(d, [cx - 95, ground - 8, cx + 60, ground + 14], fill=(205, 232, 252, 220))
    # body: two snowballs with pale blue shading
    ell(d, [cx - 138, ground - 300, cx + 138, ground - 6], fill=(252, 253, 255, 255), outline=(150, 178, 205, 255), width=sc(5))
    ell(d, [cx - 138, ground - 300, cx + 40, ground - 6], fill=(226, 240, 252, 62))
    ell(d, [cx - 102, ground - 478, cx + 102, ground - 268], fill=(255, 255, 255, 255), outline=(150, 178, 205, 255), width=sc(5))
    ell(d, [cx - 102, ground - 478, cx + 18, ground - 268], fill=(228, 242, 253, 62))
    # buttons
    for by in (ground - 238, ground - 178, ground - 118):
        ell(d, [cx + 26, by, cx + 48, by + 22], fill=(64, 48, 44, 255))
        ell(d, [cx + 31, by + 4, cx + 39, by + 12], fill=(255, 255, 255, 200))
    # stick arms: left arm politely down, right arm holding coins out toward counter
    line(d, [(cx - 92, ground - 400), (cx - 185, ground - 330), (cx - 225, ground - 268)], (110, 72, 44, 255), 13)
    line(d, [(cx - 205, ground - 300), (cx - 248, ground - 322)], (110, 72, 44, 255), 8)
    line(d, [(cx - 218, ground - 282), (cx - 252, ground - 262)], (110, 72, 44, 255), 8)
    line(d, [(cx + 92, ground - 405), (cx + 176, ground - 330), (cx + 232, ground - 300)], (110, 72, 44, 255), 13)
    line(d, [(cx + 216, ground - 306), (cx + 244, ground - 338)], (110, 72, 44, 255), 8)
    line(d, [(cx + 226, ground - 300), (cx + 264, ground - 292)], (110, 72, 44, 255), 8)
    # coins ready in twiggy fingers
    for dx, dy in ((238, -344), (268, -322)):
        ell(d, [cx + dx - 17, ground + dy - 17, cx + dx + 17, ground + dy + 17],
            fill=(250, 199, 84, 255), outline=(176, 124, 34, 255), width=sc(4))
        ell(d, [cx + dx - 9, ground + dy - 9, cx + dx + 9, ground + dy + 9],
            outline=(214, 158, 52, 255), width=sc(3))
    # head
    hy = ground - 560
    ell(d, [cx - 88, hy - 88, cx + 88, hy + 88], fill=(255, 255, 255, 255), outline=(150, 178, 205, 255), width=sc(5))
    ell(d, [cx - 88, hy - 88, cx - 8, hy + 88], fill=(228, 242, 253, 100))
    # earmuffs
    arc(d, [cx - 92, hy - 104, cx + 92, hy + 60], 180, 360, (196, 52, 62, 255), 15)
    ell(d, [cx - 112, hy - 38, cx - 62, hy + 30], fill=(214, 64, 74, 255), outline=INK, width=sc(4))
    ell(d, [cx + 62, hy - 38, cx + 112, hy + 30], fill=(214, 64, 74, 255), outline=INK, width=sc(4))
    ell(d, [cx - 98, hy - 22, cx - 76, hy + 14], fill=(244, 130, 138, 255))
    # hopeful eyes gazing right/up toward the coffee
    for ex in (cx + 6, cx + 52):
        ell(d, [ex - 10, hy - 34, ex + 10, hy - 8], fill=(52, 40, 38, 255))
        ell(d, [ex + 1, hy - 31, ex + 8, hy - 22], fill=(255, 255, 255, 255))
    arc(d, [cx - 14, hy - 58, cx + 26, hy - 26], 200, 330, INK, 6)   # raised brows
    arc(d, [cx + 34, hy - 58, cx + 74, hy - 26], 200, 330, INK, 6)
    # carrot nose pointing at the counter
    poly(d, [(cx + 34, hy - 6), (cx + 138, hy + 12), (cx + 30, hy + 24)],
         fill=(242, 122, 42, 255), outline=(196, 84, 26, 255), width=sc(4))
    line(d, [(cx + 66, hy + 2), (cx + 70, hy + 16)], (196, 84, 26, 255), 5)
    line(d, [(cx + 96, hy + 7), (cx + 99, hy + 17)], (196, 84, 26, 255), 5)
    # rosy cheeks + patient little smile
    ell(d, [cx - 58, hy + 16, cx - 14, hy + 46], fill=(248, 160, 150, 170))
    ell(d, [cx + 52, hy + 30, cx + 88, hy + 56], fill=(248, 160, 150, 150))
    arc(d, [cx - 12, hy + 18, cx + 56, hy + 74], 25, 125, INK, 7)
    # one brave melt drip off the chin
    poly(d, [(cx + 58, hy + 82), (cx + 70, hy + 82), (cx + 64, hy + 118)], fill=(168, 205, 238, 255))
    ell(d, [cx + 54, hy + 104, cx + 74, hy + 128], fill=(168, 205, 238, 255))
    ell(d, [cx + 58, hy + 108, cx + 65, hy + 118], fill=(235, 248, 255, 255))
    ell(d, [cx - 44, hy - 66, cx - 28, hy - 42], fill=(168, 205, 238, 255))  # forehead melt bead
    ell(d, [cx - 40, hy - 62, cx - 34, hy - 52], fill=(235, 248, 255, 255))
    # red scarf with stripes, tail hanging
    box(d, [cx - 96, hy + 66, cx + 96, hy + 118], r=24, fill=(204, 48, 60, 255), outline=INK, width=sc(5))
    for sx in (-62, -18, 28, 68):
        line(d, [(cx + sx, hy + 70), (cx + sx - 8, hy + 114)], (255, 214, 120, 255), 9)
    box(d, [cx - 88, hy + 104, cx - 40, hy + 238], r=14, fill=(204, 48, 60, 255), outline=INK, width=sc(5))
    for i in range(3):
        line(d, [(cx - 86, hy + 140 + i * 34), (cx - 42, hy + 140 + i * 34)], (255, 214, 120, 255), 8)
    for i in range(4):
        line(d, [(cx - 82 + i * 12, hy + 236), (cx - 82 + i * 12, hy + 258)], (204, 48, 60, 255), 6)


def main():
    img = gradient(W, (255, 226, 190), (255, 205, 168))
    d = ImageDraw.Draw(img, "RGBA")

    # snowy window on the left: cold blue outside vs warm cafe
    box(d, [36, 54, 356, 520], r=26, fill=(146, 190, 228, 255), outline=(122, 78, 54, 255), width=sc(14))
    for (x, y, r) in [(90, 120, 9), (170, 90, 7), (260, 140, 10), (320, 100, 7), (120, 230, 8),
                      (230, 250, 9), (310, 300, 8), (80, 340, 9), (180, 380, 7), (290, 420, 9),
                      (130, 460, 8), (240, 470, 7)]:
        ell(d, [x - r, y - r, x + r, y + r], fill=(255, 255, 255, 235))
    ell(d, [44, 448, 220, 522], fill=(238, 247, 255, 255))   # snow drifts outside
    ell(d, [190, 462, 348, 522], fill=(224, 240, 252, 255))
    box(d, [36, 54, 356, 520], r=26, outline=(122, 78, 54, 255), width=sc(14))
    line(d, [(196, 60), (196, 514)], (122, 78, 54, 255), 12)
    line(d, [(42, 288), (350, 288)], (122, 78, 54, 255), 12)
    # little pine outside
    poly(d, [(292, 250), (258, 350), (326, 350)], fill=(52, 110, 86, 255))
    poly(d, [(292, 300), (248, 420), (336, 420)], fill=(44, 98, 76, 255))
    box(d, [284, 416, 300, 452], r=4, fill=(110, 72, 44, 255))

    # menu board above the counter (icons only, no gibberish text)
    box(d, [688, 64, 984, 300], r=20, fill=(66, 52, 52, 255), outline=(122, 78, 54, 255), width=sc(10))
    cup(d, 770, 128, 0.9, body=(255, 244, 220, 255), sleeve=(214, 64, 74, 255))
    steam(d, 770, 104, 34, (255, 240, 210, 230), 6)
    for i, wlen in enumerate((120, 92, 108)):
        box(d, [836, 122 + i * 44, 836 + wlen, 138 + i * 44], r=8, fill=(255, 236, 205, 220))
    ell(d, [730, 238, 762, 270], fill=(250, 199, 84, 255))   # croissant-ish dots row
    ell(d, [756, 232, 792, 268], fill=(232, 164, 84, 255))
    ell(d, [786, 238, 818, 270], fill=(250, 199, 84, 255))
    for i, wlen in enumerate((96, 118)):
        box(d, [836, 238 + i * 0, 836 + wlen, 254], r=8, fill=(255, 236, 205, 180))

    # hanging lamps with warm glow
    for lx in (470, 640):
        line(d, [(lx, 0), (lx, 92)], INK, 6)
        ell(d, [lx - 72, 100, lx + 72, 226], fill=(255, 214, 130, 46))
        poly(d, [(lx - 58, 150), (lx + 58, 150), (lx + 26, 92), (lx - 26, 92)],
             fill=(196, 84, 52, 255), outline=INK, width=sc(4))
        ell(d, [lx - 20, 140, lx + 20, 178], fill=(255, 226, 150, 255))

    # garland across the top
    pts = [(x, 34 + math.sin(x / 1024 * math.pi * 3) * 16) for x in range(370, 690, 16)]
    line(d, pts, (58, 116, 84, 255), 7)
    for i, (x, y) in enumerate(pts[::3]):
        ell(d, [x - 9, y + 4, x + 9, y + 24], fill=[(214, 64, 74, 255), (250, 199, 84, 255),
                                                   (96, 168, 220, 255)][i % 3])

    # wooden floor
    d.rectangle([0, sc(838), W, W], fill=(176, 116, 76, 255))
    for i in range(7):
        line(d, [(0, 862 + i * 26), (1024, 862 + i * 26)], (150, 94, 58, 255), 4)
    for x in range(60, 1024, 170):
        line(d, [(x, 840), (x - 46, 1024)], (150, 94, 58, 120), 4)
    # queue path: dotted footprints / floor markers leading to the counter
    for i, x in enumerate(range(150, 700, 78)):
        ell(d, [x - 17, 922 + (i % 2) * 24, x + 17, 940 + (i % 2) * 24], fill=(140, 84, 48, 90))

    # counter on the right
    box(d, [724, 560, 1024, 600], r=10, fill=(122, 78, 54, 255), outline=INK, width=sc(5))
    d.rectangle([sc(740), sc(600), W, sc(872)], fill=(150, 96, 62, 255))
    for x in range(786, 1024, 64):
        line(d, [(x, 606), (x, 866)], (128, 78, 48, 255), 5)
    box(d, [724, 856, 1024, 884], r=8, fill=(122, 78, 54, 255))
    # espresso machine + steaming cups waiting on the counter
    box(d, [884, 408, 1006, 562], r=16, fill=(92, 96, 108, 255), outline=INK, width=sc(5))
    box(d, [900, 428, 990, 478], r=10, fill=(58, 62, 74, 255))
    ell(d, [972, 492, 996, 516], fill=(214, 64, 74, 255), outline=INK, width=sc(3))
    line(d, [(930, 500), (930, 534)], (200, 205, 215, 255), 10)
    cup(d, 930, 532, 0.55)
    steam(d, 930, 512, 46, (255, 255, 255, 190), 6)
    cup(d, 792, 478, 0.95)
    steam(d, 792, 448, 78, (255, 255, 255, 220), 8)
    cup(d, 858, 490, 0.8, sleeve=(96, 150, 190, 255))
    steam(d, 858, 464, 62, (255, 255, 255, 200), 7)

    # the queue: bundled customer behind (checking watch), snowman, customer at counter
    person(d, 182, 884, 400, (112, 84, 168, 255), (74, 56, 128, 255), (246, 196, 158, 255),
           (250, 199, 84, 255), flip=1, watch=True)
    person(d, 664, 884, 420, (52, 128, 112, 255), (36, 96, 84, 255), (198, 138, 102, 255),
           (244, 150, 90, 255), flip=1)
    snowman(d, 440, 892)

    # gentle vignette
    vig = Image.new("L", (W, W), 0)
    vd = ImageDraw.Draw(vig)
    vd.ellipse([-W * 0.25, -W * 0.25, W * 1.25, W * 1.25], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    dark = Image.new("RGBA", (W, W), (70, 36, 24, 70))
    img = Image.composite(img, Image.alpha_composite(img, dark), vig)

    out_img = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)
    target = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    out_img.save(target, "PNG", optimize=True)
    print(f"wrote {target} {out_img.size}")


if __name__ == "__main__":
    main()
