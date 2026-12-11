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
# Weck-Animationen (Always-on -> aktiv). Weiße Frames, die auf der Uhr in der
# Akzentfarbe eingefärbt werden.
#   cockpit_XX: Die Sekundenstriche leuchten wie beim Selbsttest eines
#               Auto-Cockpits reihum auf und laufen dann wieder aus.
#   warp_XX:    Lichtstreifen schießen aus der Mitte nach außen (Warp-Sprung).
# --------------------------------------------------------------------------
COCKPIT_FRAMES = 16
WARP_FRAMES = 14
# Kleine Frames (werden auf der Uhr auf 450 px skaliert): wenig Speicher, damit
# der Zifferblatt-Editor die Vorschau schnell laden kann.
COCKPIT_SIZE = 300
WARP_SIZE = 240


def _glow(line, radius, gain=1.8):
    from PIL import ImageChops, ImageFilter
    glow = line.filter(ImageFilter.GaussianBlur(radius)).point(lambda v: min(255, int(v * gain)))
    return ImageChops.lighter(line, glow)


def _save_alpha(alpha, size, name):
    alpha = alpha.resize((size, size), Image.LANCZOS)
    frame = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    frame.putalpha(alpha)
    frame.save(os.path.join(OUT, name + ".png"), optimize=True)


def _ease_out(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def make_cockpit_frames():
    n, sz, ss = COCKPIT_FRAMES, COCKPIT_SIZE, 3
    big = sz * ss
    c = big / 2
    k = big / 450.0
    for i in range(n):
        t = i / (n - 1)
        fill = _ease_out(t / 0.5) * 60          # wie viele Striche leuchten
        drain = _ease_out((t - 0.5) / 0.5) * 60 if t > 0.5 else 0  # wie viele wieder aus
        line = Image.new("L", (big, big), 0)
        d = ImageDraw.Draw(line)
        for tick in range(60):
            if tick > fill or tick < drain:
                continue
            lead = fill - tick               # 0 = vorderster Strich
            bright = 1.0 if lead < 1 else max(0.55, 1 - lead / 40)
            if t > 0.5:
                bright *= 0.85
            major = tick % 5 == 0
            r0 = (204 if major else 210) * k
            if lead < 1.5 and t <= 0.5:
                r0 -= 8 * k                  # vorderster Strich etwas länger
            r1 = 222 * k
            ang = math.radians(tick * 6 - 90)
            ca, sa = math.cos(ang), math.sin(ang)
            d.line([c + r0 * ca, c + r0 * sa, c + r1 * ca, c + r1 * sa],
                   fill=int(255 * bright), width=int((5 if major else 3.4) * k))
        # innerer Lichtkreis blitzt kurz auf, wenn der Kreis geschlossen ist
        flash = max(0.0, 1 - abs(t - 0.5) / 0.18)
        if flash > 0:
            R = 198 * k
            d.ellipse([c - R, c - R, c + R, c + R], outline=int(150 * flash), width=int(2 * k))
        _save_alpha(_glow(line, 7 * k), sz, f"cockpit_{i:02d}")


def make_warp_frames():
    import random
    n, sz, ss = WARP_FRAMES, WARP_SIZE, 3
    big = sz * ss
    c = big / 2
    k = big / 450.0
    rnd = random.Random(7)
    streaks = []
    for _ in range(110):
        streaks.append((rnd.uniform(0, 2 * math.pi),       # Richtung
                        rnd.uniform(5, 60),                 # Startradius
                        rnd.uniform(0.0, 0.35),             # Startzeit
                        rnd.uniform(0.75, 1.35),            # Tempo
                        rnd.uniform(1.4, 3.2)))             # Dicke
    for i in range(n):
        t = i / (n - 1)
        line = Image.new("L", (big, big), 0)
        d = ImageDraw.Draw(line)
        # Blitz in der Mitte zu Beginn
        fl = max(0.0, 1 - t / 0.3)
        if fl > 0:
            R = (20 + 50 * t) * k
            d.ellipse([c - R, c - R, c + R, c + R], fill=int(200 * fl))
        for ang, r0, start, speed, th in streaks:
            u = (t - start) / (1 - start) if t >= start else -1
            if u < 0:
                continue
            head = r0 + 260 * (u ** 2) * speed    # beschleunigt nach außen
            length = 10 + 120 * u * speed           # Bewegungsunschärfe
            tail = max(r0, head - length)
            if tail > 228:
                continue
            a = min(1.0, u * 5) * max(0.0, 1 - max(0.0, head - 170) / 70)
            ca, sa = math.cos(ang), math.sin(ang)
            d.line([c + tail * k * ca, c + tail * k * sa, c + min(head, 228) * k * ca, c + min(head, 228) * k * sa],
                   fill=int(255 * a), width=max(1, int(th * k)))
        _save_alpha(_glow(line, 5 * k, 1.5), sz, f"warp_{i:02d}")


def make_glint():
    """Weicher Lichtschein für den Bewegungseffekt (wird per Neigung verschoben)."""
    from PIL import ImageFilter
    sz = 300
    a = Image.new("L", (sz, sz), 0)
    d = ImageDraw.Draw(a)
    d.ellipse([60, 95, 240, 205], fill=255)          # etwas flach, wie eine Spiegelung
    a = a.filter(ImageFilter.GaussianBlur(38))
    im = Image.new("RGBA", (sz, sz), (255, 255, 255, 0))
    im.putalpha(a)
    im.save(os.path.join(OUT, "glint.png"), optimize=True)


def make_ring_glow():
    """Weiches Leuchten entlang des Ziffernrings (für das Aufladen bei Bewegung)."""
    from PIL import ImageFilter
    sz, ss = 450, 2
    a = Image.new("L", (sz * ss, sz * ss), 0)
    d = ImageDraw.Draw(a)
    c, r = sz * ss / 2, 214 * ss
    d.ellipse([c - r, c - r, c + r, c + r], outline=255, width=14 * ss)
    a = a.filter(ImageFilter.GaussianBlur(9 * ss)).resize((sz, sz), Image.LANCZOS)
    im = Image.new("RGBA", (sz, sz), (255, 255, 255, 0))
    im.putalpha(a)
    im.save(os.path.join(OUT, "ring_glow.png"), optimize=True)


# --------------------------------------------------------------------------
# Symbole für die Auswahllisten im Zifferblatt-Editor ("Anpassen").
# Ohne eigene Symbole muss die Uhr für jede Option ein Vorschaubild des ganzen
# Zifferblatts rendern; das hat den Editor auf "Wird geladen" hängen lassen.
# --------------------------------------------------------------------------
OPT = 96
CY = (0, 229, 255, 255)
DIM = (70, 78, 90, 255)
BG = (20, 23, 29, 255)


def _opt_canvas():
    s = 4
    img = Image.new("RGBA", (OPT * s, OPT * s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse([0, 0, OPT * s - 1, OPT * s - 1], fill=BG)
    return img, d, s


def _opt_save(img, name):
    img.resize((OPT, OPT), Image.LANCZOS).save(os.path.join(OUT, name + ".png"), optimize=True)


def _ticks(d, s, lit, total=24, r0=30, r1=40, col_on=CY, col_off=DIM):
    c = OPT * s / 2
    for i in range(total):
        ang = math.radians(i * 360 / total - 90)
        col = col_on if i < lit else col_off
        d.line([c + r0 * s * math.cos(ang), c + r0 * s * math.sin(ang),
                c + r1 * s * math.cos(ang), c + r1 * s * math.sin(ang)], fill=col, width=3 * s)


def _slash(d, s):
    d.line([26 * s, 70 * s, 70 * s, 26 * s], fill=(255, 84, 112, 255), width=6 * s)


def _arc_arrow(d, s, start, end, r=28, col=CY, w=5):
    c = OPT * s / 2
    d.arc([c - r * s, c - r * s, c + r * s, c + r * s], start, end, fill=col, width=w * s)
    a = math.radians(end)
    hx, hy = c + r * s * math.cos(a), c + r * s * math.sin(a)
    tx, ty = -math.sin(a), math.cos(a)            # Tangente in Drehrichtung
    nx, ny = math.cos(a), math.sin(a)
    L = 11 * s
    d.polygon([(hx + tx * L, hy + ty * L), (hx + nx * L * 0.7, hy + ny * L * 0.7),
               (hx - nx * L * 0.7, hy - ny * L * 0.7)], fill=col)


def _bolt(d, s, cx=48, cy=48, k=1.0, col=(255, 213, 74, 255)):
    pts = [(2, -16), (-8, 2), (0, 2), (-3, 16), (9, -3), (1, -3), (4, -16)]
    d.polygon([((cx + x * k) * s, (cy + y * k) * s) for x, y in pts], fill=col)


def _clock_text(img, s, mode):
    from PIL import ImageFont
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 34 * s)
    d = ImageDraw.Draw(img)
    c = OPT * s / 2
    kw = dict(font=f, anchor="mm")
    if mode == "dim":
        d.text((c, c), "12", fill=(150, 155, 165, 255), **kw)
    elif mode == "outline":
        d.text((c, c), "12", fill=BG, stroke_width=2 * s, stroke_fill=(235, 240, 250, 255), **kw)
    else:
        d.text((c, c), "12", fill=CY, **kw)


def make_option_icons():
    # Weck-Animation
    img, d, s = _opt_canvas(); _ticks(d, s, 16); _opt_save(img, "opt_wake_cockpit")
    img, d, s = _opt_canvas(); c = OPT * s / 2
    for i in range(12):
        a = math.radians(i * 30 + 10)
        d.line([c + 10 * s * math.cos(a), c + 10 * s * math.sin(a), c + 38 * s * math.cos(a), c + 38 * s * math.sin(a)],
               fill=CY, width=3 * s)
    d.ellipse([c - 7 * s, c - 7 * s, c + 7 * s, c + 7 * s], fill=(255, 255, 255, 255))
    _opt_save(img, "opt_wake_warp")
    img, d, s = _opt_canvas(); _ticks(d, s, 0); _slash(d, s); _opt_save(img, "opt_wake_off")
    img, d, s = _opt_canvas(); _ticks(d, s, 10); _bolt(d, s, k=1.1); _opt_save(img, "opt_wake")

    # Bewegung
    img, d, s = _opt_canvas(); _arc_arrow(d, s, 200, 330); _bolt(d, s, cy=54, k=1.0); _opt_save(img, "opt_motion_spin_charge")
    img, d, s = _opt_canvas(); _arc_arrow(d, s, 160, 400); _opt_save(img, "opt_motion_spin")
    for name, off in (("opt_motion_parallax", 7), ("opt_motion_strong", 13)):
        img, d, s = _opt_canvas(); c = OPT * s / 2
        r = 20 * s
        d.ellipse([c - r - off * s, c - r, c + r - off * s, c + r], outline=DIM, width=4 * s)
        d.ellipse([c - r + off * s, c - r, c + r + off * s, c + r], outline=CY, width=4 * s)
        _opt_save(img, name)
    img, d, s = _opt_canvas(); _arc_arrow(d, s, 160, 400, col=DIM); _slash(d, s); _opt_save(img, "opt_motion_off")
    img, d, s = _opt_canvas(); _arc_arrow(d, s, 120, 330); _opt_save(img, "opt_motion")

    # Always-on: Uhrzeit-Stil
    for mode in ("dim", "outline", "accent"):
        img, d, s = _opt_canvas(); _clock_text(img, s, mode); _opt_save(img, f"opt_aod_time_{mode}")
    img, d, s = _opt_canvas(); _clock_text(img, s, "dim")
    d = ImageDraw.Draw(img); d.ellipse([60 * s, 14 * s, 80 * s, 34 * s], fill=CY); d.ellipse([66 * s, 10 * s, 86 * s, 30 * s], fill=BG)
    _opt_save(img, "opt_aod_time")

    # Always-on: Inhalt
    def bars(rows):
        img, d, s = _opt_canvas()
        for y, w, h, col in rows:
            d.rounded_rectangle([(48 - w / 2) * s, y * s, (48 + w / 2) * s, (y + h) * s], radius=h * s / 2, fill=col)
        return img
    W2 = (235, 240, 250, 255)
    _opt_save(bars([(30, 22, 5, DIM), (42, 52, 13, W2)]), "opt_aod_layout_minimal")
    _opt_save(bars([(24, 22, 5, DIM), (34, 52, 13, W2), (54, 14, 7, CY), (66, 30, 5, DIM)]), "opt_aod_layout_info")
    _opt_save(bars([(38, 60, 20, W2)]), "opt_aod_layout_time")
    _opt_save(bars([(28, 22, 5, DIM), (40, 52, 13, W2), (60, 30, 5, DIM)]), "opt_aod_layout")

    # Always-on: Ring
    img, d, s = _opt_canvas(); _ticks(d, s, 0, col_off=(120, 128, 140, 255)); _opt_save(img, "opt_aod_ring")


if __name__ == "__main__":
    make_glint()
    make_ring_glow()
    for f in os.listdir(OUT):
        if f.startswith(("wake_", "cockpit_", "warp_")):
            os.remove(os.path.join(OUT, f))
    make_cockpit_frames()
    make_warp_frames()
    make_option_icons()
    print("Weck-Animationen erzeugt:", COCKPIT_FRAMES, "+", WARP_FRAMES, "Frames")
