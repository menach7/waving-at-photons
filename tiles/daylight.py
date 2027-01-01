"""The light page's version of the home tiles. The tiles are drawn once, for the dark room; build.py passes each one through themed(),
which turns every fixed colour into a variable with the dark colour as its fallback, and writes tiles.css (css()) with the light values.
On the dark page the variables are unset, so a tile there is exactly as drawn. A colour that reads badly on paper gets its own line in OWN."""
import math, re
HEX = re.compile(r'(?<!url\()(?<!href=")#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})(?![\w-])')
PAPER = "#fbfbff"
# the colours the kit builds solids from: by hand, so that light still falls from above
OWN = {"090b1a": PAPER, "171b33": "#c6cbe2", "2b3158": "#e6e9f6",
       "fff": "#2f3459",      # a white arrow or mark: strong ink. White that is light has a name in ROLES
       "ffd166": "#d39400",   # gold
       "fff1c9": "#ffdc66", "fff6dc": "#ffdc66",      # a lit lamp, the Sun, light in a gap: bright yellow, not mustard
       "fff0c4": "#f7c52b", "fff3cf": "#7d5200",      # the hottest body; arrow heads on a golden beam
       "0c1230": "#e3eafa", "0d1024": "#f3f4fb",      # inside clear glass; an open space
       "05060f": "#b3b9d3", "ffb45e": "#ee8a1d"}      # a shadow; orange light
# names the kit uses where one colour has two jobs (kit.py): dark, then light
ROLES = {"core": ("#fff", "rgb(255 255 255 / .38)"),      # the white middle of a glowing line
         "shine": ("#fff", "#fff"),                       # the highlight on a glowing ball
         "rim": ("#090b1a", "#1d2046"),                   # what its edge is mixed with
         "ball-hi": ("#7d86b0", "#dde0f0"), "ball-lo": ("#1c2140", "#747ca6"),      # an atom that gives no light
         # names for one place in a tile
         "heart": ("#fff", "var(--p)"),                   # the brightest middle of the path's light: on paper, more of its colour
         "spot": ("#fff", "var(--red)"),                  # the same where red beams meet
         "spark": ("#fff", "#e08a00"),                    # a small white light that stands alone: amber
         "mark": ("#fff", "#5b3fd6"),                     # the one electron to look at, among gold ones
         "white": ("#fff", "#a3aac6"),                    # light that must stay white: silver
         "face": ("#dfe4ff", "#b9c0e0"), "lit": ("#aab1d2", "#e4e8f6"),      # the pale side of a box; a lit surface
         "air": ("#05060f", PAPER), "door": ("#0d1024", "#8f96b8")}

themed = lambda svg: HEX.sub(lambda m: f"var(--t{m[1].lower()},{m[0]})", svg)

def _lin(v): return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4
def _gam(v): return 12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055
def _lch(h):
    if len(h) == 3: h = "".join(c * 2 for c in h)
    r, g, b = (_lin(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4))
    l, m, s = (v ** (1 / 3) for v in (.4122214708 * r + .5363325363 * g + .0514459929 * b, .2119034982 * r + .6806995451 * g + .1073969566 * b, .0883024619 * r + .2817188376 * g + .6299787005 * b))
    L, a, b = .2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s, .0259040371 * l + .7827717662 * m - .808675766 * s
    return L, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360
def _hex(L, C, H):
    while True:      # less colour until it fits on a screen
        a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
        l, m, s = ((L + p * a + q * b) ** 3 for p, q in ((.3963377774, .2158037573), (-.1055613458, -.0638541728), (-.0894841775, -1.291485548)))
        rgb = (4.0767416621 * l - 3.3077115913 * m + .2309699292 * s, -1.2684380046 * l + 2.6097574011 * m - .3413193965 * s, -.0041960863 * l - .7034186147 * m + 1.707614701 * s)
        if all(-1e-4 <= v <= 1.0001 for v in rgb) or C < .002: break
        C *= .96
    return "#" + "".join(f"{round(255 * _gam(min(1, max(0, v)))):02x}" for v in rgb)

def day(h):
    """The colour on paper for the colour h (hex, no #) in the dark room. Real colours keep their hue; greys and darks swap ends."""
    if h in OWN: return OWN[h]
    L, C, H = _lch(h)
    yellow = 70 < H < 115
    if L > .86 and C > .03 and yellow: return _hex(.74, .15, H)      # a warm glow stays warm
    if C >= .09: return _hex(min(L, .76 if yellow else .64), C, H) if L > .4 else _hex(.8, C * .6, H)
    if L < .45: return _hex(.97 - .5 * L, C * .7, H)
    if L < .75: return _hex(1.15 - L, C, H)
    return _hex(max(.3, 1.25 - L), C, H)

def css(tiles):
    """The stylesheet for the colours these tiles use."""
    seen = sorted({m[1].lower() for s in tiles for m in HEX.finditer(s)})
    light = "".join(f"--t{h}:{day(h)};" for h in seen) + "".join(f"--{k}:{v[1]};" for k, v in ROLES.items())
    dark = "".join(f"--t{h}:initial;" for h in seen) + "".join(f"--{k}:{v[0]};" for k, v in ROLES.items())
    return ("/* Made by build.py from tiles/daylight.py: the colours of the home tiles on the light page and on paper. */\n"
            f'.path li svg {{{light}}}\n@media screen {{ :root[data-theme="dark"] .path li svg {{{dark}}} }}\n')

def true(h):
    """A colour that is the physics itself (a spectrum, a soap film, a hot body): written so that themed() leaves it alone, the same on both pages."""
    h = h.lstrip("#"); h = "".join(c * 2 for c in h) if len(h) == 3 else h
    return f"rgb({int(h[:2], 16)},{int(h[2:4], 16)},{int(h[4:], 16)})"
