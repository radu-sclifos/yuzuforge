"""Original orbital silhouettes and reusable detail treatments for novelty caps."""
from math import cos, pi, sin

from vectors import Shape

DETAILS = ("minimal", "detailed", "illustrated", "experimental")
THEMES = ("alpine", "orbital")

# All local drawings use a 100-unit height. Width follows each motif.
DISK = "M50 2A48 48 0 1 1 50 98A48 48 0 1 1 50 2Z"
GLINT = "M43 0H57Q60 40 100 43V57Q60 60 57 100H43Q40 60 0 57V43Q40 40 43 0Z"
ECLIPSE = ("M75 9A47 47 0 1 0 91 74A43 43 0 0 1 75 9Z "
           "M73 22L80 36L95 43L80 50L73 65L66 50L51 43L66 36Z")
SATURN = ("M49 49A42 42 0 0 1 124 25Q85 31 49 49Z "
          "M57 76Q98 67 131 49A42 42 0 0 1 57 76Z "
          "M39 40Q-5 60 4 75Q15 89 108 56Q185 28 176 14Q172 6 132 18"
          "L138 24Q165 17 164 21Q149 34 85 54Q26 73 16 68Q12 64 39 50Z")
# Split cloud bands expose the keycap color without overprinting.
GAS_GIANT = ("M9 29Q38 -16 83 16L95 34Q55 23 9 29Z "
             "M4 40Q60 33 98 47V59Q64 48 40 56L3 52Z "
             "M6 64L43 68Q60 56 93 71Q53 128 6 64Z")
PROBE = ("M0 26H47V44H61V31H77L81 12H91L96 31H111V44H126V26H173V74H126"
         "V56H111V69H97Q100 91 118 92H77Q87 83 86 69H61V56H47V74H0Z "
         "M19 34V66H28V34Z M145 34V66H154V34Z")
COMET = ("M0 20L83 31Q110 7 139 28A30 30 0 0 1 112 80L9 88L64 67L25 53L64 43Z "
         "M106 52A15 15 0 1 0 136 52A15 15 0 1 0 106 52Z")
# Broad connected silhouettes, with reverse-wound cabin windows.
LANDER = ("M35 2H75L91 19V48H78V55H94V63H83L101 87H110V97H84V87H91L72 63H38"
          "L19 87H26V97H0V87H9L27 63H16V55H32V48H19V19Z "
          "M32 22V36H49V13H40Z M61 13V36H78V22L70 13Z M45 71H65L70 84H40Z")
FLAG = ("M0 85H21V10H28Q45 0 62 12T94 10V43Q78 52 60 44T28 43V82"
        "L51 72L79 80L100 77V94H0Z")
CRATER = ("M0 89Q18 64 40 73L62 60L89 75L112 70L130 83V96H0Z "
          "M42 81Q58 92 76 81Z M64 17L72 29L85 35L72 41L64 54L57 41L44 35L57 29Z")
ROCKET = ("M0 50Q39 16 107 27L146 3H173L151 30H167V70H151L173 97H146L107 73"
          "Q39 84 0 50Z M46 50A16 16 0 1 0 78 50A16 16 0 1 0 46 50Z "
          "M114 36V64H123V36Z M177 34H191V66H177Z")
PLUME = ("M0 23Q33 21 79 11L54 34L116 45V54L54 66L79 89Q33 79 0 77V64"
         "L34 50L0 36Z")
DOME = ("M0 87H22V56A47 47 0 0 1 104 26L86 39L93 49L111 36L116 54V87H140V96H0Z "
        "M37 62V72H100V62Z M98 34L137 3L146 16L106 45Z")
RADIO = ("M0 68L54 14Q76 51 42 73L51 87H69V96H4V87H15L27 76Z "
         "M78 40Q102 50 99 74H89Q91 58 76 50Z "
         "M80 20Q126 32 121 76H111Q115 40 78 30Z "
         "M84 0Q147 13 143 77H133Q136 22 82 10Z")


def vector(center, path, height, ink, span=100, dx=0, dy=0):
    """Place a Shape or raw path in a 100-unit-high frame. Distances are in mm."""
    if isinstance(path, Shape):
        if not path.contours:
            raise ValueError("empty shape, omit this layer or adjust the clipping operands")
        path = path.path()
    return dict(x=round(center + dx, 3), y=round(-1.35 + dy, 3), lockX="left",
                colorId=ink, vectDef=path, vectViewbox=f"0 0 {span} 100",
                vectScale=round(height / 0.1905, 3))


def orbital(label, width, ink, accent, light, illustrated):
    center = width * 9.525 + 0.1
    layers = []

    def add(path, h, color, span=100, x=0, y=0):
        layers.append(vector(center, path, h, color, span, x, y))

    if not illustrated:
        light = accent = ink
    if label == "space" and width >= 4:
        add(SATURN, 10.2, accent, 180)
        for side in (-1, 1):
            add(GLINT, 2.7, light, x=side * 11.6, y=side * 2.4)
            add(GAS_GIANT if side < 0 else ECLIPSE, 5.8, ink, x=side * 17, y=-side)
            add("M0 46H95V54H0Z", 5, light, x=side * 24)
            add(DISK, 3.4, accent, x=side * 30, y=side * 0.7)
            if width >= 5.5:
                add(GLINT, 2.6, light, x=side * 36, y=-side * 2.5)
                if illustrated and width >= 6:
                    if side < 0:
                        add(PROBE, 6.7, ink, 173, -44.5)
                    else:
                        add(COMET, 7.2, ink, 157, 44.5)
                else:
                    add("M0 44H70V56H0ZM84 44H100V56H84Z", 6, ink, x=side * 43)
        if illustrated:
            add(DISK, 1.8, light, x=-11, y=3)
            add(DISK, 1.8, light, x=11, y=-3)
    elif label == "enter" and width >= 2.25:
        add(LANDER, 9.8, ink, 110)
        add(FLAG, 8, accent, x=10.4, y=0.8)
        add(CRATER, 5.9, light, 130, -10.6, 2.2)
        if illustrated:
            add(DISK, 3, accent, x=-13.6, y=-3.5)
            add(GLINT, 2.4, light, x=-8.5, y=-2.9)
    elif label == "backspace" and width >= 1.75:
        h = min(8.0, (width * 19.05 - 11) / 3.4)
        add(ROCKET, h, ink, 191, -0.63 * h)
        add(PLUME, h, accent, 116, h)
        if illustrated:
            add(GLINT, 2.1, light, x=-1.23 * h, y=-h / 2 - 1.3)
            add(GLINT, 2.0, light, x=-1.48 * h, y=h / 2 + 1.25)
    elif label == "tab" and width >= 1.5:
        add(RADIO, 8, ink, 145)
    elif label == "caps-lock" and width >= 1.5:
        add(DOME, 9, ink, 150)
        add(GLINT, 2.8, accent, x=-9, y=-2.5)
    elif label == "shift" and width >= 1.75:
        add(SATURN, 8, ink, 180)
        add(GLINT, 2.5, accent, x=-9)
    elif label in ("alt", "ctrl", "fn", "super", "home", "end"):
        shape = {"alt": SATURN, "ctrl": DISK, "fn": GLINT, "super": DOME,
                 "home": LANDER, "end": FLAG}[label]
        span = {"alt": 180, "super": 150, "home": 110}.get(label, 100)
        add(shape, min(7.5, (width * 19.05 - 10) * 100 / span), ink, span)
    else:
        add(ECLIPSE, 7.8, ink)
    return layers


def bands(center, width, ink, accent, light):
    """Sample a family of offset sinusoidal ribbons without overlapping layers."""
    span = min(100, width * 19.05 - 11)
    layers = []
    for i, color in enumerate((ink, accent, light, accent, ink)):
        points = []
        for j in range(25):
            phase = j * pi / 12
            x = span * j / 24
            y = (i - 2) * 1.8 + 0.34 * sin(phase * 2) + 0.14 * cos(phase + i)
            points.append((x, y))
        # One closed path per ribbon. The validator uses polygon bounds.
        outline = points + [(x, y + 0.75) for x, y in reversed(points)]
        path = "M" + "L".join(f"{x * 10:.2f} {50 + y * 10:.2f}" for x, y in outline) + "Z"
        layers.append(vector(center, path, 10, color, round(span * 10, 2)))
    return layers
