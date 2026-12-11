"""Baut preview/index.html (Live-Vorschau) und das Vorschaubild für die Uhr.

Aufruf:  python3 preview/build_preview.py
Benötigt: Pillow; für das Vorschaubild zusätzlich Node + Playwright.
"""
import base64
import io
import json
import os
import subprocess

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "watchface", "src", "main", "res", "drawable-nodpi")
W = (255, 255, 255, 255)


def b64(img):
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def extra_icons():
    """Icons, die auf der Uhr von den Komplikationen selbst kommen (nur für die Vorschau)."""
    S, N = 4, 96
    out = {}

    def c():
        im = Image.new("RGBA", (N * S, N * S), (0, 0, 0, 0))
        return im, ImageDraw.Draw(im)

    def p(v):
        return v * S

    im, d = c()  # Fußabdrücke
    d.ellipse([p(18), p(14), p(42), p(50)], fill=W)
    d.ellipse([p(20), p(54), p(40), p(70)], fill=W)
    d.ellipse([p(54), p(30), p(78), p(66)], fill=W)
    d.ellipse([p(56), p(70), p(76), p(86)], fill=W)
    out["ic_steps"] = im
    im, d = c()  # Sonnenuntergang
    d.pieslice([p(22), p(30), p(74), p(82)], 180, 360, fill=W)
    d.rounded_rectangle([p(10), p(60), p(86), p(67)], radius=p(3), fill=W)
    for ang in (-150, -120, -90, -60, -30):
        import math
        a = math.radians(ang)
        d.line([p(48 + math.cos(a) * 34), p(56 + math.sin(a) * 34), p(48 + math.cos(a) * 44), p(56 + math.sin(a) * 44)], fill=W, width=p(6))
    d.rounded_rectangle([p(28), p(74), p(68), p(80)], radius=p(3), fill=W)
    out["ic_sun"] = im
    im, d = c()  # Glocke
    d.pieslice([p(20), p(14), p(76), p(74)], 180, 360, fill=W)
    d.rectangle([p(20), p(44), p(76), p(68)], fill=W)
    d.polygon([(p(14), p(72)), (p(82), p(72)), (p(76), p(64)), (p(20), p(64))], fill=W)
    d.ellipse([p(40), p(74), p(56), p(88)], fill=W)
    out["ic_bell"] = im
    return {k: b64(v.resize((N, N), Image.LANCZOS)) for k, v in out.items()}


def main():
    icons = {}
    for name in ("wx_partly_day", "ic_heart", "ic_battery", "ic_alarm"):
        icons[name] = b64(Image.open(os.path.join(RES, name + ".png")))
    icons.update(extra_icons())
    src = open(os.path.join(HERE, "preview.src.html"), encoding="utf-8").read()
    html = src.replace("__ICONS__", json.dumps(icons))
    out = os.path.join(HERE, "index.html")
    open(out, "w", encoding="utf-8").write(html)
    print("geschrieben:", out)


if __name__ == "__main__":
    main()
