"""Procedural teaching illustrations and cue tones for the offline animatic."""

import array
import math
import os
import random
import wave
from functools import lru_cache
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont


@lru_cache(None)
def font(n):
    candidates = [
        os.environ.get("CITY_FONT"),
        "/System/Library/Fonts/Supplemental/Songti.ttc",
        "C:/Windows/Fonts/msyh.ttc",
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    ]
    for name in candidates:
        if name and Path(name).is_file():
            return ImageFont.truetype(name, n)
    raise SystemExit("请设置 CITY_FONT 为本机中文字体文件的路径")


latin = font
colors = [
    "153147 eab687",
    "51272b ecc17a",
    "164d41 f38559",
    "103d47 f1b14a",
    "163955 58d4c6",
    "18365d 97c6de",
    "492b37 fe8154",
    "123d58 edb988",
    "512430 e89950",
    "4b3b2c e5ad48",
]


def mix(a, b, t):
    return tuple(round(x * (1 - t) + y * t) for x, y in zip(a, b))


def paint(j, i, word, cn, title, key):
    rng = random.Random(700 * j + i)
    dark, gold = [ImageColor.getrgb("#" + s) for s in colors[j % len(colors)].split()]
    paper = (252, 240, 211)
    night = i >= 23 or 9 <= i < 14
    sky = mix(dark, (0, 5, 15), 0.42) if night else mix(paper, gold, 0.18)
    ink = paper if night else dark
    img = Image.new("RGB", (1960, 1080))
    d = ImageDraw.Draw(img)
    for y in range(1080):
        d.line((0, y, 1960, y), mix(sky, gold, (y / 1080) ** 2 * 0.8))

    def disk(x, y, r, c):
        d.ellipse((x - r, y - r, x + r, y + r), fill=c)

    def line(x, y, u, v, c, w=3):
        d.line((x, y, u, v), c, w)

    def rect(x, y, w, h, c):
        d.rectangle((x, y, x + w, y + h), fill=c)

    def poly(points, c):
        d.polygon(points, c)

    x = 480 + (i * 317 + j * 103) % 1020
    disk(x, 490, 118, gold if night else mix(gold, (218, 66, 27), 0.4))
    for h in range(3):
        points = [
            (
                a,
                630
                - h * 14
                + int(
                    43 * math.sin(a / 250 + i + h)
                    + 27 * math.sin(a / 130 + h)
                    + rng.random() * 6
                ),
            )
            for a in range(0, 1961, 5)
        ]
        poly(points + [(1960, 1080), (0, 1080)], mix(sky, dark, 0.15 + h * 0.12))

    def arc(a):
        return int(593 + (a - 980) ** 2 * 0.00018)

    base = mix(dark, (0, 0, 0), 0.25)

    def roof(x, y, w, count):
        for n in range(count):
            v = y - n * 55
            b = w - n * 13
            rect(x - b * 0.63, v - 50, b * 1.26, 51, base)
            for m in range(-3, 4):
                rect(x + m * b * 0.16 - 3, v - 34, 6, 27, gold)
            poly(
                [
                    (x - b, v - 45),
                    (x - b * 0.65, v - 50),
                    (x, v - 95),
                    (x + b * 0.65, v - 50),
                    (x + b, v - 45),
                    (x + b * 0.8, v - 31),
                    (x - b * 0.8, v - 31),
                ],
                base,
            )
            line(x - b, v - 45, x + b, v - 45, gold, 2)

    def bridge(y):
        for a in range(0, 1960, 6):
            b = y - 165 + int((a - 980) ** 2 * 0.00026)
            if b < y:
                line(a, b, a + 7, y - 165 + int((a + 7 - 980) ** 2 * 0.00026), base, 12)
                if a % 42 == 0:
                    line(a, b, a, y, base, 4)
        rect(0, y, 1960, 18, base)
        for a in range(50, 1960, 160):
            rect(a, y, 17, 200, base)

    if (
        i == 29
        or i in [0, 5, 17, 25]
        or any(
            q in word for q in ["大厦", "塔", "楼", "广场", "金融", "天际", "市中心"]
        )
    ):
        for a in range(0, 1960, 25):
            h = rng.randint(32, 155)
            w = rng.randint(18, 48)
            y = arc(a) - h
            rect(a, y, w, h + 10, dark)
            for b in range(y + 7, y + h, 11):
                if rng.random() < 0.5:
                    line(a + 4, b, a + w - 4, b, mix(dark, gold, 0.6), 2)
        if j in [1, 8, 9]:
            roof(980, 610, 230 if j != 9 else 100, 3 if j != 9 else 5)
            if j == 9:
                roof(1170, 610, 100, 5)
        elif j in [5, 6, 7]:
            bridge(590)
            if j == 5:
                roof(510, 570, 88, 4)
            if j == 6:
                roof(1370, 535, 175, 3)
            if j == 7:
                poly([(845, 730), (915, 490), (915, 730)], paper)
        elif j == 10:
            pass
        elif j == 0:
            line(980, 620, 980, 279, base, 12)
            for a in [-45, 0, 45]:
                line(980 + a, 620, 980 + a * 0.46, 359, base, 12)
            for b, r in [(495, 67), (355, 39)]:
                disk(980, b, r, base)
                d.ellipse((980 - r, b - r, 980 + r, b + r), outline=gold, width=3)
        elif j == 2:
            for a in range(-85, 90, 8):
                line(980 + a, 602, 980 - a * 0.62, 316, base, 4)
            line(999, 345, 999, 252, base, 5)
        else:
            poly(
                [(856, 605), (875, 345), (960, 277 if j == 4 else 359), (998, 605)],
                base,
            )
            for a in range(5):
                line(880, 355 + 45 * a, 985, 450 + 45 * a, gold, 3)
            if j == 3:
                line(879, 350, 879, 256, base, 5)
    elif any(q in word for q in ["桥", "轨", "道", "索", "线", "路", "绳", "缆"]):
        bridge(580)
    elif any(
        q in word
        for q in ["门", "寺", "檐", "亭", "庙", "殿", "城墙", "瓦", "阁", "祠", "院"]
    ):
        roof(980, 605, 285, 2)
    elif any(
        q in word
        for q in [
            "海",
            "江",
            "河",
            "湖",
            "波",
            "水",
            "湾",
            "浪",
            "潮",
            "渡",
            "船",
            "帆",
        ]
    ):
        poly([(650, 559), (1240, 559), (1150, 615), (726, 615)], base)
        line(960, 553, 960, 328, base, 6)
        poly([(952, 344), (952, 544), (720, 544)], ink)
        poly([(973, 392), (973, 544), (1130, 544)], gold)
    else:
        for radius in range(248, 20, -13):
            d.arc(
                (980 - radius, 606 - radius, 980 + radius, 606 + radius),
                180,
                360,
                fill=mix(dark, gold, (radius % 43) / 55),
                width=9,
            )
        for m in range(24):
            angle = m * math.pi / 23
            disk(980 + 223 * math.cos(angle), 606 - 223 * math.sin(angle), 5, gold)
    poly([(a, arc(a)) for a in range(0, 1961, 4)] + [(1960, 1080), (0, 1080)], base)
    for n in range(43):
        off = 9 + n * 12
        d.line(
            [
                (a, arc(a) + off + int(8 * math.sin(a / 150 + n / 6)))
                for a in range(0, 1961, 10)
            ],
            fill=mix(base, gold, 0.14 + 0.23 * (n % 6 == 0)),
            width=2,
        )
    for n in range(450):
        a = rng.randint(0, 1960)
        y = rng.randint(650, 1080)
        if y > arc(a):
            line(
                a, y, a + rng.randint(3, 46), y, mix(base, gold, rng.random() * 0.46), 2
            )
    d.text((980, 93), "  ".join(key.upper()), font=latin(33), fill=ink, anchor="mm")
    d.text(
        (980, 193),
        title if i == 29 else word,
        font=font(min(74, 1550 // max(1, len(title if i == 29 else word)))),
        fill=ink,
        anchor="mm",
    )
    d.text(
        (980, 905),
        cn if i == 29 else " · ".join(cn),
        font=font(48),
        fill=paper,
        anchor="mm",
    )
    line(913, 967, 1047, 967, gold, 3)
    return img


def score(j, frames, path):
    hz = 24000
    buf = array.array("h", [0]) * (20 * hz)
    for i, f in enumerate(frames[:-1]):
        start = f * 800
        freq = 220 * 2 ** (([0, 3, 5, 7, 10, 12, 15][(i * 3 + j) % 7] + j % 4) / 12)
        for n in range(min(len(buf) - start, 72000 if i == 29 else 13500)):
            t = n / hz
            v = math.sin(6.283185 * freq * t) + 0.28 * math.sin(
                6.283185 * freq * 2.005 * t
            )
            buf[start + n] += int(
                4700 * v * min(1, t * 150) * math.exp(-t * (1.3 if i == 29 else 7))
                + 3400 * math.sin(6.283185 * (88 * t - 28 * t * t)) * math.exp(-18 * t)
            )
    with wave.open(str(path), "wb") as w:
        w.setparams((1, 2, hz, 0, "NONE", ""))
        w.writeframes(buf.tobytes())
