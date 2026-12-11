"""Erzeugt die weißen Icons (werden auf der Uhr per tintColor eingefärbt).

Aufruf:  python3 tools/make_icons.py
Ergebnis: watchface/src/main/res/drawable-nodpi/*.png
"""
import math
import os

from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(__file__), "..", "watchface", "src", "main", "res", "drawable-nodpi")
S = 4            # Supersampling
N = 96           # Zielgröße
W = (255, 255, 255, 255)


def canvas():
    img = Image.new("RGBA", (N * S, N * S), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img)


def save(img, name):
    img.resize((N, N), Image.LANCZOS).save(os.path.join(OUT, name + ".png"))


def p(v):
    return v * S


def sun(d, cx=48, cy=48, r=15, rays=True):
    d.ellipse([p(cx - r), p(cy - r), p(cx + r), p(cy + r)], fill=W)
    if rays:
        for i in range(8):
            a = math.radians(i * 45)
            x1, y1 = cx + math.cos(a) * (r + 8), cy + math.sin(a) * (r + 8)
            x2, y2 = cx + math.cos(a) * (r + 17), cy + math.sin(a) * (r + 17)
            d.line([p(x1), p(y1), p(x2), p(y2)], fill=W, width=p(6))
            for (x, y) in ((x1, y1), (x2, y2)):
                d.ellipse([p(x - 3), p(y - 3), p(x + 3), p(y + 3)], fill=W)


def moon(img, cx=48, cy=48, r=26):
    d = ImageDraw.Draw(img)
    d.ellipse([p(cx - r), p(cy - r), p(cx + r), p(cy + r)], fill=W)
    d.ellipse([p(cx - r + 16), p(cy - r - 8), p(cx + r + 16), p(cy + r - 8)], fill=(0, 0, 0, 0))


def cloud(d, dx=0, dy=0, scale=1.0, fill=W):
    def e(x0, y0, x1, y1):
        d.ellipse([p(dx + x0 * scale), p(dy + y0 * scale), p(dx + x1 * scale), p(dy + y1 * scale)], fill=fill)
    e(14, 40, 46, 72)
    e(30, 22, 70, 62)
    e(54, 38, 84, 68)
    d.rounded_rectangle([p(dx + 28 * scale), p(dy + 48 * scale), p(dx + 70 * scale), p(dy + 72 * scale)],
                        radius=p(6), fill=fill)


def drops(d, n=3, heavy=False, y0=72):
    xs = [30, 48, 66] if n == 3 else [24, 38, 52, 66]
    for x in xs:
        L = 18 if heavy else 12
        d.line([p(x + 3), p(y0), p(x - 3), p(y0 + L)], fill=W, width=p(5))


def flakes(d, n=3, y0=80):
    xs = [30, 48, 66] if n == 3 else [24, 40, 56, 72]
    for i, x in enumerate(xs):
        y = y0 + (6 if i % 2 else 0)
        d.ellipse([p(x - 4), p(y - 4), p(x + 4), p(y + 4)], fill=W)


def wave_lines(d, ys, x0=14, x1=82):
    for y in ys:
        d.rounded_rectangle([p(x0), p(y - 3), p(x1), p(y + 3)], radius=p(3), fill=W)


def make():
    os.makedirs(OUT, exist_ok=True)

    img, d = canvas(); sun(d); save(img, "wx_clear_day")
    img, d = canvas(); moon(img); save(img, "wx_clear_night")

    img, d = canvas()
    d.ellipse([p(18), p(18), p(78), p(78)], outline=W, width=p(6))
    d.arc([p(36), p(28), p(60), p(52)], start=180, end=90, fill=W, width=p(6))
    d.line([p(48), p(51), p(48), p(58)], fill=W, width=p(6))
    d.ellipse([p(44), p(63), p(52), p(71)], fill=W)
    save(img, "wx_unknown")

    img, d = canvas(); cloud(d, dy=0); save(img, "wx_cloudy")

    img, d = canvas()
    sun(d, cx=34, cy=34, r=12, rays=True)
    cloud(d, dx=3, dy=5, scale=0.98, fill=(0, 0, 0, 0))
    cloud(d, dx=8, dy=10, scale=0.9)
    save(img, "wx_partly_day")

    img, d = canvas()
    moon(img, cx=34, cy=32, r=17)
    d = ImageDraw.Draw(img)
    cloud(d, dx=3, dy=7, scale=0.98, fill=(0, 0, 0, 0))
    cloud(d, dx=8, dy=12, scale=0.9)
    save(img, "wx_partly_night")

    img, d = canvas(); cloud(d, dy=-10); drops(d); save(img, "wx_rain")
    img, d = canvas(); cloud(d, dy=-12); drops(d, n=4, heavy=True, y0=66); save(img, "wx_heavy_rain")
    img, d = canvas(); cloud(d, dy=-10); flakes(d); save(img, "wx_snow")
    img, d = canvas(); cloud(d, dy=-12); flakes(d, n=4, y0=74); flakes(d, n=3, y0=88); save(img, "wx_heavy_snow")

    img, d = canvas(); cloud(d, dy=-10)
    d.line([p(30 + 3), p(72), p(30 - 3), p(84)], fill=W, width=p(5))
    d.ellipse([p(44), p(78), p(52), p(86)], fill=W)
    d.line([p(66 + 3), p(72), p(66 - 3), p(84)], fill=W, width=p(5))
    save(img, "wx_sleet")

    img, d = canvas(); cloud(d, dy=-12)
    d.polygon([(p(52), p(60)), (p(36), p(80)), (p(48), p(80)), (p(42), p(94)), (p(62), p(72)), (p(50), p(72)), (p(58), p(60))], fill=W)
    save(img, "wx_thunder")

    img, d = canvas(); cloud(d, dy=-14, scale=0.95); wave_lines(d, [74, 86]); save(img, "wx_fog")
    img, d = canvas(); wave_lines(d, [30, 48, 66], 16, 80); save(img, "wx_mist")

    img, d = canvas()
    for y, L in ((30, 58), (48, 70), (66, 46)):
        d.rounded_rectangle([p(12), p(y - 3), p(12 + L), p(y + 3)], radius=p(3), fill=W)
    d.arc([p(56), p(16), p(84), p(44)], start=180, end=90, fill=W, width=p(6))
    d.arc([p(50), p(60), p(74), p(84)], start=270, end=180, fill=W, width=p(6))
    save(img, "wx_windy")

    # --- UI-Icons ---------------------------------------------------------
    img, d = canvas()
    d.rounded_rectangle([p(18), p(30), p(74), p(66)], radius=p(8), outline=W, width=p(6))
    d.rounded_rectangle([p(76), p(40), p(84), p(56)], radius=p(3), fill=W)
    save(img, "ic_battery")

    img, d = canvas()
    d.polygon([(p(54), p(8)), (p(22), p(54)), (p(44), p(54)), (p(38), p(88)), (p(74), p(38)), (p(52), p(38)), (p(60), p(8))], fill=W)
    save(img, "ic_bolt")

    img, d = canvas()
    d.ellipse([p(18), p(20), p(78), p(80)], outline=W, width=p(7))
    d.line([p(48), p(32), p(48), p(52)], fill=W, width=p(7))
    d.line([p(48), p(52), p(60), p(62)], fill=W, width=p(7))
    d.line([p(14), p(24), p(28), p(10)], fill=W, width=p(8))
    d.line([p(82), p(24), p(68), p(10)], fill=W, width=p(8))
    d.line([p(26), p(80), p(20), p(88)], fill=W, width=p(7))
    d.line([p(70), p(80), p(76), p(88)], fill=W, width=p(7))
    save(img, "ic_alarm")

    img, d = canvas()
    d.rounded_rectangle([p(14), p(20), p(82), p(84)], radius=p(10), outline=W, width=p(6))
    d.rectangle([p(14), p(20), p(82), p(38)], fill=W)
    d.rounded_rectangle([p(28), p(10), p(36), p(28)], radius=p(3), fill=W)
    d.rounded_rectangle([p(60), p(10), p(68), p(28)], radius=p(3), fill=W)
    for x in (30, 48, 66):
        for y in (52, 68):
            d.rounded_rectangle([p(x - 5), p(y - 5), p(x + 5), p(y + 5)], radius=p(2), fill=W)
    save(img, "ic_calendar")

    img, d = canvas()
    d.ellipse([p(10), p(18), p(50), p(58)], fill=W)
    d.ellipse([p(46), p(18), p(86), p(58)], fill=W)
    d.polygon([(p(12), p(44)), (p(84), p(44)), (p(48), p(84))], fill=W)
    save(img, "ic_heart")


if __name__ == "__main__":
    make()
    print("Icons erzeugt in", os.path.abspath(OUT))



# --------------------------------------------------------------------------
# Weck-Animation (Always-on -> aktiv): Ein Lichtbogen läuft einmal um den Rand,
# dazu eine Lichtwelle aus der Mitte. Die Frames sind weiß und werden auf der
# Uhr in der Akzentfarbe eingefärbt.
# --------------------------------------------------------------------------
WAKE_FRAMES = 20
WAKE_SIZE = 260  # wird auf 450 px skaliert; das weiche Leuchten verträgt das


def make_wake_frames():
    from PIL import ImageChops, ImageFilter

    def ease_out(x):
        x = max(0.0, min(1.0, x))
        return 1 - (1 - x) ** 3

    n, sz, ss = WAKE_FRAMES, WAKE_SIZE, 3
    big = sz * ss
    c = big / 2
    k = big / 450.0  # 450er Koordinaten -> Pixel
    for i in range(n):
        t = i / (n - 1)
        line = Image.new("L", (big, big), 0)
        d = ImageDraw.Draw(line)

        # 1) Lichtwelle aus der Mitte
        r = (40 + 180 * ease_out(t / 0.85)) * k
        a = int(255 * max(0.0, 1 - t / 0.85) ** 1.4)
        if a > 0:
            w = max(1, int((7 - 5 * t) * k))
            d.ellipse([c - r, c - r, c + r, c + r], outline=a, width=w)

        # 2) Lichtbogen am Rand mit Schweif
        head = 360 * ease_out(t / 0.75)
        fade = 1.0 if t < 0.75 else max(0.0, 1 - (t - 0.75) / 0.25)
        R, tail, steps = 216 * k, 110, 48
        for s_ in range(steps):
            f0 = s_ / steps
            a0 = max(0.0, head - tail * (1 - f0))
            a1 = head - tail * (1 - (s_ + 1) / steps)
            if a1 <= 0:
                continue
            d.arc([c - R, c - R, c + R, c + R], start=a0 - 90, end=a1 - 90 + 0.5,
                  fill=int(255 * fade * f0 ** 1.6), width=int(9 * k))
        if fade > 0 and head > 0:
            hx = c + R * math.cos(math.radians(head - 90))
            hy = c + R * math.sin(math.radians(head - 90))
            hr = 8 * k
            d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=int(255 * fade))

        # Leuchten: scharfe Linie plus weicher Schein
        glow = line.filter(ImageFilter.GaussianBlur(12 * k)).point(lambda v: min(255, int(v * 1.8)))
        alpha = ImageChops.lighter(line, glow).resize((sz, sz), Image.LANCZOS)
        frame = Image.new("RGBA", (sz, sz), (255, 255, 255, 0))
        frame.putalpha(alpha)
        frame.save(os.path.join(OUT, f"wake_{i:02d}.png"), optimize=True)


if __name__ == "__main__":
    make_wake_frames()
    print("Weck-Animation erzeugt:", WAKE_FRAMES, "Frames")
