"""Erzeugt watchface/src/main/res/raw/watchface.xml (Watch Face Format v2).

Aufruf:  python3 tools/build_watchface.py
Layout: 450 x 450 Raster, Mittelpunkt (225, 225).
"""
import math
import os
import sys
from xml.sax.saxutils import escape, quoteattr

OUT = os.path.join(os.path.dirname(__file__), "..", "watchface", "src", "main", "res", "raw", "watchface.xml")

C = 225

# Testvarianten (nur für die Fehlersuche, siehe .github/workflows/build-apk.yml):
#   --no-motion  ohne Bewegungssensor (keine Gyro-Elemente, Ring und Uhrzeit fest)
#   --no-wake    ohne Weck-Animation
NO_MOTION = "--no-motion" in sys.argv
NO_WAKE = "--no-wake" in sys.argv
#   --minimal    nur Ring, Uhrzeit und Akzentfarbe (prüft, ob der Editor grundsätzlich läuft)
MINIMAL = "--minimal" in sys.argv
ACCENT = "[CONFIGURATION.accent.0]"
ACCENT_DIM = "[CONFIGURATION.accent.1]"
CORAL = "#FFFF5470"
GREEN = "#FF3DDC84"
RED = "#FFFF4545"
YELLOW = "#FFFFD54A"
TRACK = "#FF23262D"
CHIP = "#FF0E1014"
MUTED = "#FF9AA0AA"
FONT = "SYNC_TO_DEVICE"

THEMES = [  # id, Anzeigename-Ressource, Akzent, Akzent gedimmt
    ("0", "theme_cyan", "#FF00E5FF", "#FF0B4B55"),
    ("1", "theme_lime", "#FFB8FF3D", "#FF3D5517"),
    ("2", "theme_orange", "#FFFF8A3D", "#FF5C3015"),
    ("3", "theme_magenta", "#FFFF4FD8", "#FF5A1D4D"),
    ("4", "theme_ice", "#FFE6EEFF", "#FF3A404C"),
]


INT_ATTRS = {"x", "y", "width", "height"}


def a(**kw):
    """Attribute als String. Positions-/Größenangaben müssen im WFF ganzzahlig sein
    (Ausnahme: Formen innerhalb von PartDraw, dort werden Floats erlaubt)."""
    out = []
    for k, v in kw.items():
        if k in INT_ATTRS and isinstance(v, float):
            v = int(round(v))
        out.append(f"{k}={quoteattr(str(v))}")
    return " ".join(out)


def ambient_hide():
    return '<Variant mode="AMBIENT" target="alpha" value="0"/>'


def text(x, y, w, h, template, params, size, color="#FFFFFFFF", weight="NORMAL", align="CENTER",
         tint=None, upper=False, letter_spacing=None, name=None):
    ps = "".join(f"<Parameter expression={quoteattr(p)}/>" for p in params)
    tpl = f"<Template><![CDATA[{template}]]>{ps}</Template>"
    if upper:
        tpl = f"<Upper>{tpl}</Upper>"
    extra = {}
    if tint:
        extra["tintColor"] = tint
    if name:
        extra["name"] = name
    ls = f' letterSpacing="{letter_spacing}"' if letter_spacing is not None else ""
    return (f"<PartText {a(x=x, y=y, width=w, height=h, **extra)}>"
            f"<Text align=\"{align}\" ellipsis=\"TRUE\">"
            f"<Font family=\"{FONT}\" size=\"{size}\" color=\"{color}\" weight=\"{weight}\"{ls}>{tpl}</Font>"
            f"</Text></PartText>")


def image(x, y, w, h, resource, tint=None):
    extra = {"tintColor": tint} if tint else {}
    return f"<PartImage {a(x=x, y=y, width=w, height=h, **extra)}><Image resource={quoteattr(resource)}/></PartImage>"


def ring(size, inset, thickness, color, end_expr=None, start=-140, sweep=280, cap="ROUND"):
    """Arc in einem size x size Feld. end_expr: Ausdruck 0..1 für den Füllstand."""
    d = size - 2 * inset
    end = start + sweep
    transform = ""
    if end_expr is not None:
        transform = f"<Transform target=\"endAngle\" value={quoteattr(f'{start} + {sweep} * clamp({end_expr}, 0, 1)')}/>"
    return (f"<PartDraw {a(x=0, y=0, width=size, height=size)}>"
            f"<Arc {a(centerX=size / 2, centerY=size / 2, width=d, height=d, startAngle=start, endAngle=end)}>"
            f"<Stroke {a(color=color, thickness=thickness, cap=cap)}/>{transform}</Arc></PartDraw>")


def disc(size, fill, stroke=None, stroke_w=2):
    s = f"<Stroke {a(color=stroke, thickness=stroke_w)}/>" if stroke else ""
    h = stroke_w / 2 if stroke else 0
    return (f"<PartDraw {a(x=0, y=0, width=size, height=size)}>"
            f"<Ellipse {a(x=h, y=h, width=size - 2 * h, height=size - 2 * h)}><Fill color=\"{fill}\"/>{s}</Ellipse>"
            f"</PartDraw>")


# --------------------------------------------------------------------------
# Ziffernring: Minuten-/Sekundenstriche als gestrichelte Bögen
# --------------------------------------------------------------------------

def dashed_arc(r, thickness, color, every, dash, end_expr=None, name="ticks"):
    circ = 2 * math.pi * r
    step = circ * every / 60.0
    gap = step - dash
    phase = step - dash / 2  # Strich mittig auf der Position
    d = 2 * r
    transform = f"<Transform target=\"endAngle\" value={quoteattr(end_expr)}/>" if end_expr else ""
    end = 360 if end_expr is None else 0
    return (f"<PartDraw {a(name=name, x=0, y=0, width=450, height=450)}>"
            f"<Arc {a(centerX=C, centerY=C, width=d, height=d, startAngle=-dash / 2 / circ * 360, endAngle=end)}>"
            f"<Stroke {a(color=color, thickness=thickness, dashIntervals=f'{dash:.2f} {gap:.2f}', dashPhase=f'{0:.2f}')}/>"
            f"{transform}</Arc></PartDraw>")


def static_ticks(name):
    return (dashed_arc(217, 9, "#FF2C3038", 1, 2.6, name=f"{name}Sekunden")
            + dashed_arc(214, 15, "#FF6B717C", 5, 4.0, name=f"{name}FuenfMinuten"))


def tick_ring():
    out = [f"<Group {a(name='Striche', x=0, y=0, width=450, height=450)}>{ambient_hide()}{static_ticks('Aktiv')}</Group>"]
    # Fortschritt: bisherige Sekunden leuchten in der Akzentfarbe
    prog = dashed_arc(217, 9, ACCENT, 1, 2.6, end_expr="[SECOND] * 6 + 1", name="SekundenFortschritt")
    head = (f"<PartDraw {a(name='SekundenPunkt', x=0, y=0, width=450, height=450)}>"
            f"<Transform target=\"angle\" value=\"[SECOND] * 6\"/>"
            f"<Ellipse {a(x=C - 5, y=3, width=10, height=10)}><Fill color=\"{ACCENT}\"/></Ellipse></PartDraw>")
    out.append(f"<Group {a(name='SekundenRing', x=0, y=0, width=450, height=450)}>{ambient_hide()}{prog}{head}</Group>")
    return "".join(out)


# --------------------------------------------------------------------------
# Komplikationen (rund)
# --------------------------------------------------------------------------

def complication_body(size, ring_color, fallback_icon=None, short_ring_expr=None, big=True):
    """Gibt die <Complication>-Elemente für einen runden Slot zurück."""
    icon_sz = 24 if big else 20
    val_sz = 21 if big else 16
    inset = 4 if big else 3
    thick = 5 if big else 3
    cx = size / 2
    out = []

    def icon_and_text():
        # Icon oben, Text darunter; jedes Element nur, wenn die Komplikation es liefert
        icon_y = size * 0.20
        text_y = size * 0.46
        text_h = size * 0.34
        icon = image(cx - icon_sz / 2, icon_y, icon_sz, icon_sz, "[COMPLICATION.MONOCHROMATIC_IMAGE]", tint=ring_color)
        fb = (image(cx - icon_sz / 2, icon_y, icon_sz, icon_sz, fallback_icon, tint=ring_color)
              if fallback_icon else "")
        val = text(size * 0.12, text_y, size * 0.76, text_h, "%s", ["[COMPLICATION.TEXT]"], val_sz, weight="SEMI_BOLD")
        val_mid = text(size * 0.1, size * 0.30, size * 0.8, size * 0.40, "%s", ["[COMPLICATION.TEXT]"], val_sz + 2,
                       weight="SEMI_BOLD")
        icon_mid = image(cx - icon_sz * 0.7, cx - icon_sz * 0.7, icon_sz * 1.4, icon_sz * 1.4,
                         "[COMPLICATION.MONOCHROMATIC_IMAGE]", tint=ring_color)
        return (
            "<Condition><Expressions>"
            "<Expression name=\"iconText\"><![CDATA[[COMPLICATION.MONOCHROMATIC_IMAGE] != null && [COMPLICATION.TEXT] != null]]></Expression>"
            "<Expression name=\"nurIcon\"><![CDATA[[COMPLICATION.MONOCHROMATIC_IMAGE] != null]]></Expression>"
            "<Expression name=\"nurText\"><![CDATA[[COMPLICATION.TEXT] != null]]></Expression>"
            "</Expressions>"
            f"<Compare expression=\"iconText\">{icon}{val}</Compare>"
            f"<Compare expression=\"nurIcon\">{icon_mid}</Compare>"
            f"<Compare expression=\"nurText\">{(fb + val) if fallback_icon else val_mid}</Compare>"
            + (f"<Default>{fb}</Default>" if fb else "")
            + "</Condition>"
        )

    base = disc(size, CHIP)
    track = ring(size, inset, thick, TRACK)

    # SHORT_TEXT
    if short_ring_expr:
        sring = ring(size, inset, thick, ring_color, short_ring_expr)
    else:
        sring = ring(size, inset, thick, ring_color)
        sring = sring.replace("<PartDraw ", "<PartDraw alpha=\"110\" ", 1)
    out.append(f"<Complication type=\"SHORT_TEXT\">{base}{track}{sring}{icon_and_text()}</Complication>")

    # RANGED_VALUE
    rexpr = ("([COMPLICATION.RANGED_VALUE_VALUE] - [COMPLICATION.RANGED_VALUE_MIN]) / "
             "([COMPLICATION.RANGED_VALUE_MAX] - [COMPLICATION.RANGED_VALUE_MIN])")
    out.append(f"<Complication type=\"RANGED_VALUE\">{base}{track}{ring(size, inset, thick, ring_color, rexpr)}"
               f"{icon_and_text()}</Complication>")

    # GOAL_PROGRESS
    gexpr = "[COMPLICATION.GOAL_PROGRESS_VALUE] / [COMPLICATION.GOAL_PROGRESS_TARGET_VALUE]"
    out.append(f"<Complication type=\"GOAL_PROGRESS\">{base}{track}{ring(size, inset, thick, ring_color, gexpr)}"
               f"{icon_and_text()}</Complication>")

    # MONOCHROMATIC_IMAGE
    isz = size * 0.46
    out.append(f"<Complication type=\"MONOCHROMATIC_IMAGE\">{disc(size, CHIP, ring_color, 2)}"
               f"{image(cx - isz / 2, cx - isz / 2, isz, isz, '[COMPLICATION.MONOCHROMATIC_IMAGE]', tint=ring_color)}"
               f"</Complication>")

    # SMALL_IMAGE
    isz = size * 0.62
    out.append(f"<Complication type=\"SMALL_IMAGE\">{disc(size, CHIP, ring_color, 2)}"
               f"{image(cx - isz / 2, cx - isz / 2, isz, isz, '[COMPLICATION.SMALL_IMAGE]')}</Complication>")

    # EMPTY: dezenter Platzhalter mit "+"
    out.append(f"<Complication type=\"EMPTY\">{disc(size, CHIP, TRACK, 2)}"
               f"{text(0, size * 0.25, size, size * 0.5, '%s', ['\"+\"'], size * 0.36, color=MUTED)}</Complication>")
    return "".join(out)


def slot(slot_id, name_res, x, y, size, provider, provider_type, ring_color, **kw):
    types = "SHORT_TEXT RANGED_VALUE GOAL_PROGRESS MONOCHROMATIC_IMAGE SMALL_IMAGE EMPTY"
    return (f"<ComplicationSlot {a(slotId=slot_id, displayName=name_res, x=x, y=y, width=size, height=size, supportedTypes=types, isCustomizable='TRUE')}>"
            f"<DefaultProviderPolicy {a(defaultSystemProvider=provider, defaultSystemProviderType=provider_type)}/>"
            f"<BoundingOval {a(x=0, y=0, width=size, height=size, outlinePadding=3)}/>"
            f"{ambient_hide()}"
            f"{complication_body(size, ring_color, **kw)}"
            f"</ComplicationSlot>")


# --------------------------------------------------------------------------
# Feste Elemente
# --------------------------------------------------------------------------

SLOT_TYPES = "SHORT_TEXT LONG_TEXT RANGED_VALUE GOAL_PROGRESS MONOCHROMATIC_IMAGE SMALL_IMAGE EMPTY"


def date_text(x, y):
    return text(x, y, 240, 36, "%s  %s. %s", ["[DAY_OF_WEEK_S]", "[DAY]", "[MONTH_S]"], 25,
                color=ACCENT, weight="SEMI_BOLD", upper=True, letter_spacing=0.08)


def date_slot():
    """Datum als Komplikations-Feld.

    Das Feld zeichnet immer das eigene Datum. Antippen öffnet die App der hier
    gewählten Komplikation (z. B. Business Kalender). Ab Werk ist "Nächster Termin"
    des Systems eingestellt, das öffnet den Standard-Kalender.
    """
    x, y, w, h = 105, 44, 240, 40
    body = "".join(f"<Complication type=\"{t}\">{date_text(0, 2)}</Complication>" for t in SLOT_TYPES.split())
    return (f"<ComplicationSlot {a(slotId=6, displayName='slot_date', x=x, y=y, width=w, height=h, supportedTypes=SLOT_TYPES, isCustomizable='TRUE')}>"
            f"<DefaultProviderPolicy {a(defaultSystemProvider='NEXT_EVENT', defaultSystemProviderType='SHORT_TEXT')}/>"
            f"<BoundingRoundBox {a(x=0, y=0, width=w, height=h, cornerRadius=h / 2, outlinePadding=2)}/>"
            f"{ambient_hide()}{body}</ComplicationSlot>")


def weather_view(fallback):
    """Wetteranzeige (Icon, Temperatur, Höchst-/Tiefstwert). fallback: Inhalt ohne Wetterdaten."""
    def icon_font(prefix):
        return (f"<PartText {a(x=0, y=0, width=34, height=34)}><Text>"
                f"<BitmapFont family=\"{prefix}\" size=\"34\"><Template><![CDATA[%s]]>"
                f"<Parameter expression=\"[WEATHER.CONDITION] &lt;= 15 ? [WEATHER.CONDITION] : 0\"/>"
                f"</Template></BitmapFont></Text></PartText>")

    available = (
        f"<Group {a(name='WetterIcon', x=0, y=0, width=34, height=34)}>"
        "<Condition><Expressions><Expression name=\"isDay\">[WEATHER.IS_DAY]</Expression></Expressions>"
        f"<Compare expression=\"isDay\">{icon_font('wx_day')}</Compare>"
        f"<Default>{icon_font('wx_night')}</Default></Condition></Group>"
        + text(42, 0, 62, 34, "%s°", ["[WEATHER.TEMPERATURE]"], 27, weight="SEMI_BOLD", align="START")
        + text(104, 3, 96, 30, "%s° / %s°", ["[WEATHER.TEMPERATURE_HIGH]", "[WEATHER.TEMPERATURE_LOW]"], 18,
               color=MUTED, align="START")
    )
    return (f"<Group {a(name='Wetter', x=10, y=6, width=200, height=34)}>"
            "<Condition><Expressions>"
            "<Expression name=\"wetterDa\">[WEATHER.IS_AVAILABLE]</Expression>"
            "</Expressions>"
            f"<Compare expression=\"wetterDa\">{available}</Compare>"
            f"<Default>{fallback}</Default></Condition></Group>")


def weather_slot():
    """Wetter als Komplikations-Feld.

    Das Watch Face Format kann per <Launch> nur feste System-Ziele öffnen, eine
    Wetter-App gehört nicht dazu. Eine Komplikation öffnet beim Antippen aber immer
    die App ihres Anbieters. Das Feld zeichnet die eigene Wetteranzeige; fehlen die
    System-Wetterdaten, zeigt es Text/Icon der gewählten Komplikation.
    """
    missing = (image(0, 0, 34, 34, "wx_unknown", tint=MUTED)
               + text(42, 0, 150, 34, "%s°", ['"--"'], 27, color=MUTED, align="START"))
    from_complication = (
        "<Condition><Expressions>"
        "<Expression name=\"hatText\"><![CDATA[[COMPLICATION.TEXT] != null]]></Expression>"
        "</Expressions><Compare expression=\"hatText\">"
        + "<Condition><Expressions>"
        + "<Expression name=\"wxIcon\"><![CDATA[[COMPLICATION.MONOCHROMATIC_IMAGE] != null]]></Expression>"
        + "</Expressions><Compare expression=\"wxIcon\">"
        + image(0, 0, 34, 34, "[COMPLICATION.MONOCHROMATIC_IMAGE]", tint="#FFFFFFFF")
        + "</Compare></Condition>"
        + text(42, 0, 158, 34, "%s", ["[COMPLICATION.TEXT]"], 27, weight="SEMI_BOLD", align="START")
        + f"</Compare><Default>{missing}</Default></Condition>"
    )
    body = ""
    for t in SLOT_TYPES.split():
        fb = missing if t in ("EMPTY", "MONOCHROMATIC_IMAGE", "SMALL_IMAGE") else from_complication
        body += f"<Complication type=\"{t}\">{weather_view(fb)}</Complication>"
    x, y, w, h = 122, 84, 220, 46
    return (f"<ComplicationSlot {a(slotId=5, displayName='slot_weather', x=x, y=y, width=w, height=h, supportedTypes=SLOT_TYPES, isCustomizable='TRUE')}>"
            f"<DefaultProviderPolicy {a(defaultSystemProvider='EMPTY', defaultSystemProviderType='EMPTY')}/>"
            f"<BoundingRoundBox {a(x=0, y=0, width=w, height=h, cornerRadius=h / 2, outlinePadding=2)}/>"
            f"{ambient_hide()}{body}</ComplicationSlot>")


def clock_block():
    return (
        f"<DigitalClock {a(x=20, y=124, width=318, height=124)}>"
        f"{ambient_hide()}"
        f"<TimeText {a(format='hh:mm', hourFormat='SYNC_TO_DEVICE', align='CENTER', x=0, y=0, width=318, height=124)}>"
        f"<Font family=\"{FONT}\" size=\"112\" color=\"#FFFFFFFF\" weight=\"MEDIUM\"/></TimeText>"
        "</DigitalClock>"
        f"<Group {a(name='Sekunden', x=334, y=168, width=70, height=56)}>{ambient_hide()}"
        f"<DigitalClock {a(x=0, y=0, width=70, height=56)}>"
        f"<TimeText {a(format='ss', align='START', x=0, y=0, width=70, height=56)}>"
        f"<Font family=\"{FONT}\" size=\"40\" color=\"{ACCENT}\" weight=\"MEDIUM\"/></TimeText>"
        "</DigitalClock></Group>"
    )


def battery_chip(x, y, size=84):
    pct = "[BATTERY_PERCENT] / 100"
    inset, thick, cx = 4, 5, size / 2

    def ring_in(color):
        return ring(size, inset, thick, color, pct)

    icon = (
        "<Condition><Expressions>"
        "<Expression name=\"laedt\">[BATTERY_CHARGING_STATUS]</Expression>"
        "<Expression name=\"leer\">[BATTERY_PERCENT] &lt;= 20</Expression>"
        "</Expressions>"
        f"<Compare expression=\"laedt\">{ring_in(YELLOW)}{image(cx - 12, size * 0.20, 24, 24, 'ic_bolt', tint=YELLOW)}</Compare>"
        f"<Compare expression=\"leer\">{ring_in(RED)}{image(cx - 12, size * 0.20, 24, 24, 'ic_battery', tint=RED)}</Compare>"
        f"<Default>{ring_in(GREEN)}{image(cx - 12, size * 0.20, 24, 24, 'ic_battery', tint=GREEN)}</Default>"
        "</Condition>"
    )
    return (f"<Group {a(name='Akku_TippStatus', x=x, y=y, width=size, height=size)}>"
            f"<Launch target=\"BATTERY_STATUS\"/>{ambient_hide()}"
            f"{disc(size, CHIP)}{ring(size, inset, thick, TRACK)}{icon}"
            + text(size * 0.12, size * 0.46, size * 0.76, size * 0.34, "%s%s", ["[BATTERY_PERCENT]", "\"%\""], 21, weight="SEMI_BOLD")
            + "</Group>")


WAKE_STYLES = [  # id, Anzeigename, Frame-Präfix, Anzahl, Bilder/s
    ("0", "wake_cockpit", "cockpit", 16, 22),
    ("1", "wake_warp", "warp", 14, 20),
    ("2", "wake_off", None, 0, 0),
]


# --------------------------------------------------------------------------
# Bewegungseffekt (Beschleunigungssensor): Ring und Uhrzeit verschieben sich beim
# Neigen gegeneinander, ein Lichtschein wandert wie eine Spiegelung übers Glas.
# --------------------------------------------------------------------------
MOTION = [  # id, Anzeigename, Ring px, Uhrzeit px, Lichtschein px, Lichtschein-Deckkraft, Drehung °, Aufladen
    ("0", "motion_spin_charge", 6, 3, 90, 70, 20, True),
    ("1", "motion_spin", 6, 3, 90, 70, 20, False),
    ("2", "motion_parallax", 6, 3, 90, 70, 0, False),
    ("3", "motion_strong", 12, 6, 150, 115, 0, False),
    ("4", "motion_off", 0, 0, 0, 0, 0, False),
]

# Drehen des Rings: Handgelenk drehen (Rollen, ANGLE_X) dreht den Ring mit, höchstens um "Drehung °".
# Aufladen: Der Ring leuchtet bei Bewegung auf. Zwei Anteile:
#   - Ruck/Schwung: Abweichung der gemessenen Beschleunigung von der Erdanziehung (9,81 m/s²);
#     ruhig gehalten ist sie ~0, bei schneller Bewegung steigt sie.
#   - Neigung: je weiter das Handgelenk gedreht wird (über 8° hinaus), desto heller.
ACC_DEV = ("abs(sqrt([ACCELEROMETER_X] * [ACCELEROMETER_X] + [ACCELEROMETER_Y] * [ACCELEROMETER_Y]"
           " + [ACCELEROMETER_Z] * [ACCELEROMETER_Z]) - 9.81)")
CHARGE_ALPHA = f"clamp(45 * {ACC_DEV} + 5 * clamp(abs([ACCELEROMETER_ANGLE_X]) - 8, 0, 40), 0, 230)"


def gyro(px, invert=False):
    if not px:
        return ""
    sgn = "-" if invert else ""
    fx = f"{sgn}({px} / 60) * clamp([ACCELEROMETER_ANGLE_X], -60, 60)"
    fy = f"{sgn}({px} / 60) * clamp([ACCELEROMETER_ANGLE_Y], -60, 60)"
    return f"<Gyro x={quoteattr(fx)} y={quoteattr(fy)}/>"


def charge_layer(oid):
    """Aufgeladener Ring: alle Striche in der Akzentfarbe plus weiches Leuchten, Deckkraft je nach Bewegung."""
    lit = (dashed_arc(217, 9, ACCENT, 1, 2.6, name=f"LadenSek{oid}")
           + dashed_arc(214, 15, ACCENT, 5, 4.0, name=f"LadenFuenf{oid}"))
    return (f"<Group {a(name='Aufladen' + oid, x=0, y=0, width=450, height=450, alpha=0)}>"
            f"<Gyro alpha={quoteattr(CHARGE_ALPHA)}/>{ambient_hide()}"
            f"{image(0, 0, 450, 450, 'ring_glow', tint=ACCENT)}{lit}</Group>")


def motion_back():
    """Lichtschein, Ring (verschoben, gedreht, aufgeladen) und Uhrzeit, je nach Einstellung."""
    if NO_MOTION:
        return (f"<Group {a(name='Ring', x=0, y=0, width=450, height=450)}>{tick_ring()}</Group>"
                f"<Group {a(name='Uhrzeit', x=0, y=0, width=450, height=450)}>{clock_block()}</Group>")
    opts = ""
    for oid, _, ring_px, clock_px, glint_px, glint_a, rot, charge in MOTION:
        glint = ""
        if glint_px:
            glint = (f"<Group {a(name='Lichtschein' + oid, x=75, y=75, width=300, height=300, alpha=glint_a)}>"
                     f"{gyro(glint_px, invert=True)}{ambient_hide()}"
                     f"{image(0, 0, 300, 300, 'glint', tint=ACCENT)}</Group>")
        inner = tick_ring() + (charge_layer(oid) if charge else "")
        if rot:
            spin = f"clamp({rot / 40:.3f} * [ACCELEROMETER_ANGLE_X], -{rot}, {rot})"
            inner = (f"<Group {a(name='Drehen' + oid, x=0, y=0, width=450, height=450, pivotX=0.5, pivotY=0.5)}>"
                     f"<Gyro angle={quoteattr(spin)}/>{inner}</Group>")
        ring = f"<Group {a(name='Ring' + oid, x=0, y=0, width=450, height=450)}>{gyro(ring_px)}{inner}</Group>"
        clock = (f"<Group {a(name='Uhrzeit' + oid, x=0, y=0, width=450, height=450)}>"
                 f"{gyro(clock_px, invert=True)}{clock_block()}</Group>")
        opts += f"<ListOption id=\"{oid}\"><Group {a(name='Bewegung' + oid, x=0, y=0, width=450, height=450)}>{glint}{ring}{clock}</Group></ListOption>"
    return f"<ListConfiguration id=\"motion\">{opts}</ListConfiguration>"


def wake_animation():
    """Animation beim Aufwachen aus dem Always-on-Modus (ON_VISIBLE), wählbar im Editor.

    Die Frames sind weiß (tools/make_icons.py) und werden in der Akzentfarbe
    eingefärbt. Vor und nach dem Abspielen ist die Animation unsichtbar.
    """
    if NO_WAKE:
        return ""
    opts = ""
    for oid, _, prefix, count, fps in WAKE_STYLES:
        inner = ""
        if prefix:
            frames = "".join(f"<Image resource=\"{prefix}_{i:02d}\"/>" for i in range(count))
            inner = (f"<PartAnimatedImage {a(name='Weck_' + prefix, x=0, y=0, width=450, height=450, tintColor=ACCENT)}>"
                     "<AnimationController play=\"ON_VISIBLE\" beforePlaying=\"HIDE\" afterPlaying=\"HIDE\" loopCount=\"1\"/>"
                     f"<SequenceImages loopCount=\"1\" frameRate=\"{fps}\">{frames}</SequenceImages>"
                     "</PartAnimatedImage>")
        opts += (f"<ListOption id=\"{oid}\"><Group {a(name='Weck' + oid, x=0, y=0, width=450, height=450)}>"
                 f"{ambient_hide()}{inner}</Group></ListOption>")
    return f"<ListConfiguration id=\"wakeAnim\">{opts}</ListConfiguration>"


# --------------------------------------------------------------------------
# Always-on-Display: eigene Ebenen, nur im Ruhemodus sichtbar, im Editor wählbar
# --------------------------------------------------------------------------

def aod_only(name, inner):
    return (f"<Group {a(name=name, x=0, y=0, width=450, height=450, alpha=0)}>"
            "<Variant mode=\"AMBIENT\" target=\"alpha\" value=\"255\"/>"
            f"{inner}</Group>")


AOD_TIME = [("0", "aod_time_dim"), ("1", "aod_time_outline"), ("2", "aod_time_accent")]
AOD_LAYOUT = [("0", "aod_layout_minimal"), ("1", "aod_layout_info"), ("2", "aod_layout_time")]


def aod_clock():
    x, y, w, h = 66, 124, 318, 124  # im Ruhemodus mittig (keine Sekunden)

    def digital(color):
        return (f"<DigitalClock {a(x=x, y=y, width=w, height=h)}>"
                f"<TimeText {a(format='hh:mm', hourFormat='SYNC_TO_DEVICE', align='CENTER', x=0, y=0, width=w, height=h)}>"
                f"<Font family=\"{FONT}\" size=\"112\" color=\"{color}\" weight=\"MEDIUM\"/></TimeText></DigitalClock>")

    def outline(hour_expr):
        return (f"<PartText {a(x=x, y=y, width=w, height=h)}><Text align=\"CENTER\">"
                f"<Font family=\"{FONT}\" size=\"112\" color=\"#00000000\" weight=\"MEDIUM\">"
                "<Outline color=\"#FFFFFFFF\" width=\"2.5\"/>"
                f"<Template><![CDATA[%s:%s]]><Parameter expression=\"{hour_expr}\"/>"
                "<Parameter expression=\"[MINUTE_Z]\"/></Template></Font></Text></PartText>")

    outline_grp = (f"<Group {a(name='AODUmriss', x=0, y=0, width=450, height=450)}>"
                   "<Condition><Expressions><Expression name=\"h24\">[IS_24_HOUR_MODE]</Expression></Expressions>"
                   f"<Compare expression=\"h24\">{outline('[HOUR_0_23_Z]')}</Compare>"
                   f"<Default>{outline('[HOUR_1_12]')}</Default></Condition></Group>")
    styles = {"0": digital("#FFCFCFCF"), "1": outline_grp, "2": digital(ACCENT)}
    opts = "".join(f"<ListOption id=\"{i}\">{aod_only('AODUhr' + i, styles[i])}</ListOption>" for i, _ in AOD_TIME)
    return f"<ListConfiguration id=\"aodTime\">{opts}</ListConfiguration>"


def aod_extras():
    date = date_text(105, 46)
    info = (
        date
        + image(140, 268, 26, 26, "ic_battery", tint=MUTED)
        + text(170, 264, 70, 34, "%s%s", ["[BATTERY_PERCENT]", "\"%\""], 22, color=MUTED, align="START")
        + "<Condition><Expressions><Expression name=\"wxAod\">[WEATHER.IS_AVAILABLE]</Expression></Expressions>"
        + "<Compare expression=\"wxAod\">"
        + f"<PartText {a(x=244, y=266, width=28, height=28, tintColor=MUTED)}><Text>"
        + "<BitmapFont family=\"wx_day\" size=\"28\"><Template><![CDATA[%s]]>"
        + "<Parameter expression=\"[WEATHER.CONDITION] &lt;= 15 ? [WEATHER.CONDITION] : 0\"/>"
        + "</Template></BitmapFont></Text></PartText>"
        + text(276, 264, 70, 34, "%s°", ["[WEATHER.TEMPERATURE]"], 22, color=MUTED, align="START")
        + "</Compare></Condition>"
    )
    content = {"0": date, "1": info, "2": ""}
    opts = "".join(f"<ListOption id=\"{i}\">{aod_only('AODInfo' + i, content[i])}</ListOption>" for i, _ in AOD_LAYOUT)
    return f"<ListConfiguration id=\"aodLayout\">{opts}</ListConfiguration>"


def aod_ring():
    return ("<BooleanConfiguration id=\"aodRing\"><BooleanOption id=\"TRUE\">"
            f"{aod_only('AODRing', static_ticks('AOD'))}</BooleanOption></BooleanConfiguration>")


def alarm_button(x, y, size=60):
    isz = 28
    return (f"<Group {a(name='Wecker_TippAlarm', x=x, y=y, width=size, height=size)}>"
            f"<Launch target=\"ALARM\"/>{ambient_hide()}"
            f"{disc(size, CHIP, ACCENT, 2)}"
            f"{image(size / 2 - isz / 2, size / 2 - isz / 2, isz, isz, 'ic_alarm', tint=ACCENT)}"
            "</Group>")


def bitmap_fonts():
    codes = {  # WEATHER.CONDITION -> Icon (Tag, Nacht)
        0: ("wx_unknown", "wx_unknown"),
        1: ("wx_clear_day", "wx_clear_night"),
        2: ("wx_cloudy", "wx_cloudy"),
        3: ("wx_fog", "wx_fog"),
        4: ("wx_heavy_rain", "wx_heavy_rain"),
        5: ("wx_heavy_snow", "wx_heavy_snow"),
        6: ("wx_rain", "wx_rain"),
        7: ("wx_snow", "wx_snow"),
        8: ("wx_clear_day", "wx_clear_night"),
        9: ("wx_thunder", "wx_thunder"),
        10: ("wx_sleet", "wx_sleet"),
        11: ("wx_snow", "wx_snow"),
        12: ("wx_rain", "wx_rain"),
        13: ("wx_mist", "wx_mist"),
        14: ("wx_partly_day", "wx_partly_night"),
        15: ("wx_windy", "wx_windy"),
    }
    out = ["<BitmapFonts>"]
    for fam, idx in (("wx_day", 0), ("wx_night", 1)):
        out.append(f"<BitmapFont name=\"{fam}\">")
        for code, res in codes.items():
            tag = "Character" if code < 10 else "Word"
            out.append(f"<{tag} name=\"{code}\" resource=\"{res[idx]}\" width=\"96\" height=\"96\"/>")
        out.append("</BitmapFont>")
    out.append("</BitmapFonts>")
    return "".join(out)


# Standardwerte. Auf der Pixel Watch des Nutzers lässt sich das Anpassen bei selbst
# installierten Zifferblättern nicht benutzen (auch nicht bei Googles Beispiel), daher
# gelten diese Werte fest.
DEFAULTS = {"accent": "4", "wakeAnim": "1", "motion": "0", "aodTime": "0", "aodLayout": "0"}


def user_config():
    # Jede Liste und jede Option bekommt ein eigenes Symbol (opt_*.png, tools/make_icons.py).
    # Ohne Symbol rendert der Editor für jede Option eine Vorschau des ganzen Zifferblatts
    # (inkl. Animation und Bewegungssensor) und bleibt dabei auf "Wird geladen" hängen.
    def lst(cid, label, options, default=None):
        default = default or DEFAULTS.get(cid, "0")
        o = "".join(f"<ListOption id=\"{i}\" displayName=\"{n}\" screenReaderText=\"{n}\" icon=\"opt_{n}\"/>"
                    for i, n, *_ in options)
        icon = "opt_" + label.replace("_label", "")
        return (f"<ListConfiguration id=\"{cid}\" displayName=\"{label}\" screenReaderText=\"{label}\" "
                f"icon=\"{icon}\" defaultValue=\"{default}\">{o}</ListConfiguration>")

    colors = "".join(f"<ColorOption id=\"{i}\" displayName=\"{n}\" colors=\"{c1} {c2}\"/>" for i, n, c1, c2 in THEMES)
    if MINIMAL:
        return ("<UserConfigurations>"
                f"<ColorConfiguration id=\"accent\" displayName=\"accent_label\" screenReaderText=\"accent_label\" defaultValue=\"{DEFAULTS['accent']}\">{colors}</ColorConfiguration>"
                "</UserConfigurations>")
    return ("<UserConfigurations>"
            f"<ColorConfiguration id=\"accent\" displayName=\"accent_label\" screenReaderText=\"accent_label\" defaultValue=\"{DEFAULTS['accent']}\">{colors}</ColorConfiguration>"
            + ("" if NO_WAKE else lst("wakeAnim", "wake_label", WAKE_STYLES))
            + ("" if NO_MOTION else lst("motion", "motion_label", MOTION))
            + lst("aodTime", "aod_time_label", AOD_TIME)
            + lst("aodLayout", "aod_layout_label", AOD_LAYOUT)
            + "<BooleanConfiguration id=\"aodRing\" displayName=\"aod_ring_label\" screenReaderText=\"aod_ring_label\" "
            "icon=\"opt_aod_ring\" defaultValue=\"TRUE\"/>"
            + "</UserConfigurations>")


def build():
    chip, small = 84, 60
    row_y = 294 - chip // 2
    bottom_y = 380 - small // 2
    if MINIMAL:
        scene = ("<Scene backgroundColor=\"#FF000000\">"
                 f"<Group {a(name='Ring', x=0, y=0, width=450, height=450)}>{tick_ring()}</Group>"
                 f"<Group {a(name='Uhrzeit', x=0, y=0, width=450, height=450)}>{clock_block()}</Group>"
                 "</Scene>")
    else:
        scene = None
    scene = scene or (
        "<Scene backgroundColor=\"#FF000000\">"
        + motion_back()
        + aod_ring()
        + wake_animation()
        + date_slot()
        + weather_slot()
        + aod_clock()
        + aod_extras()
        # Chip-Reihe: Puls | Schritte | Akku
        + slot(1, "slot_heart", 112 - chip // 2, row_y, chip, "HEART_RATE", "SHORT_TEXT", CORAL,
               fallback_icon="ic_heart")
        + slot(2, "slot_steps", C - chip // 2, row_y, chip, "STEP_COUNT", "SHORT_TEXT", ACCENT,
               short_ring_expr="[STEP_PERCENT] / 100")
        + battery_chip(338 - chip // 2, row_y, chip)
        # Untere Reihe: Shortcut | Wecker | Shortcut
        + slot(3, "slot_left", 150 - small // 2, bottom_y, small, "SUNRISE_SUNSET", "SHORT_TEXT", ACCENT, big=False)
        + slot(7, "slot_center", C - small // 2, bottom_y, small, "APP_SHORTCUT", "SMALL_IMAGE", ACCENT, big=False)
        + slot(4, "slot_right", 300 - small // 2, bottom_y, small, "UNREAD_NOTIFICATION_COUNT", "SHORT_TEXT", ACCENT,
               big=False)
        + "</Scene>"
    )
    xml = (
        "<?xml version=\"1.0\" encoding=\"utf-8\"?>\n"
        "<!-- Automatisch erzeugt von tools/build_watchface.py - Änderungen bitte dort vornehmen. -->\n"
        "<WatchFace width=\"450\" height=\"450\">"
        "<Metadata key=\"CLOCK_TYPE\" value=\"DIGITAL\"/>"
        "<Metadata key=\"PREVIEW_TIME\" value=\"10:08:32\"/>"
        + user_config() + ("" if MINIMAL else bitmap_fonts()) + scene +
        "</WatchFace>\n"
    )
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(xml)
    print("geschrieben:", os.path.abspath(OUT))


if __name__ == "__main__":
    build()
