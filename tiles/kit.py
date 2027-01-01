"""Helpers for the home page tiles: light in a dark room. The rules and a worked example are in notes/kit.md.

A tile is the inside of an <svg viewBox="0 0 240 150">. site.css paints the dark stage behind it and sets the colours, in both page themes.
Glow is made of layered strokes and radial gradients, never of an SVG <filter>: a hundred tiles share one page."""
import math
pi = math.pi
P, I, C, R = "var(--p)", "var(--ink)", "var(--cyan)", "var(--red)"      # the path's light, dim apparatus, glass or a second light, a third light
STAGE, BODY, LIT = "#090b1a", "#171b33", "#2b3158"                      # the dark room; inert matter in the shade; its side towards the light
GOLD, BLUE = "#ffd166", "#5aa8ff"                                       # a detector that clicks; light that is really blue

# ---- numbers and paths, written as short as SVG allows (pictures.py uses these too) ----
f = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
tenths = lambda v: round(float(f"{v:.1f}") * 10)
def num(v):                                   # v in tenths
    a, d = divmod(abs(v), 10)
    return ("-" if v < 0 else "") + (str(a) if not d else f"{a or ''}.{d}")
def nums(seq):
    out = ""
    for v in seq: s = num(v); out += s if not out or s[0] == "-" else " " + s
    return out
def line(pts):
    q = [(tenths(x), tenths(y)) for x, y in pts]
    steps = [(x - u, y - v) for (u, v), (x, y) in zip(q, q[1:]) if (x, y) != (u, v)]
    return "M" + nums(q[0]) + ("l" + nums(n for s in steps for n in s) if steps else "")
def path_of_dots(pts):                        # row by row, so that the steps between dots are short
    q = sorted(((tenths(x), tenths(y)) for x, y in pts), key=lambda p: (p[1] // 60, p[0] if p[1] // 60 % 2 == 0 else -p[0]))
    return "M" + nums(q[0]) + "h0" + "".join(f"m{nums((x - u, y - v))}h0" for (u, v), (x, y) in zip(q, q[1:]))
stroke = lambda d, c=P, w=4, o=1, more="": f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"' + (f' opacity="{o}"' if o != 1 else "") + f'{more}/>'

# ---- small things that need no id ----
way = lambda d: d if isinstance(d, str) else line(d)                    # every d below may be path text or a list of points
sample = lambda g, a, b, n=60: [g(a + (b - a) * k / n) for k in range(n + 1)]
faint = lambda name, o: f' {name}="{o:.2g}"' if o < 1 else ""
fill = lambda d, c=P, o=1: f'<path d="{way(d)}" fill="{c}"{faint("fill-opacity", o)}/>'
dim = lambda d, w=2, o=.8, more="": stroke(way(d), I, w, o, more)       # an edge or a wire of apparatus: it does not glow
mix = lambda c, share: f"color-mix(in srgb,{c} {share}%,{STAGE})"       # a solid colour, `share` percent of c on the stage
BUTT = ' style="stroke-linecap:butt"'                                   # for `more`: square ends, where a length is meant
def head(x, y, ang, h, c=P, o=1):                                       # an arrow head with its tip at x, y
    ca, sa = math.cos(ang), math.sin(ang); at = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca)
    return fill(line([(x, y), at(-h, .58 * h), at(-.8 * h, 0), at(-h, -.58 * h)]) + "Z", c, o)
def stops(*q):                                                          # (place 0 to 1, colour, strength 0 to 1), ...
    return "".join(f'<stop offset="{at:.3g}" style="stop-color:{c}' + (f";stop-opacity:{o:.3g}" if o < 1 else "") + '"/>' for at, c, o in q)

GLOW = ((12, .07), (6.5, .14), (2.6, .3), (0, 1))                       # what is added to a line's width, and how strong that layer is

class Tile:
    """One tile. Its methods give SVG text; gradients and long paths go into <defs> once, under ids that start with the slug."""
    def __init__(self, slug): self.slug, self.known, self.defs = slug, {}, []
    def define(self, what):
        """Keep `what`, with "@" where its id goes. Gives the id; the same `what` is kept once."""
        if what not in self.known:
            self.known[what] = f"{self.slug}-{len(self.known) + 1}"; self.defs.append(what.replace("@", self.known[what]))
        return self.known[what]
    def done(self, *parts): return "<defs>" + "".join(self.defs) + "</defs>" + "".join(parts)

    # ---- paints: use them as a colour ----
    def fade(self, x1, y1, x2, y2, *q):
        """Colours along the line from x1, y1 to x2, y2 (places on the tile)."""
        return f'url(#{self.define(f"""<linearGradient id="@" gradientUnits="userSpaceOnUse" x1="{f(x1)}" y1="{f(y1)}" x2="{f(x2)}" y2="{f(y2)}">{stops(*q)}</linearGradient>""")})'
    def shade(self, *q):
        """Colours from the top to the foot of whatever shape it fills."""
        return f'url(#{self.define(f"""<linearGradient id="@" x1="0" y1="0" x2="0" y2="1">{stops(*q)}</linearGradient>""")})'
    def spread(self, x, y, r, *q):
        """Colours outwards from x, y (places on the tile)."""
        return f'url(#{self.define(f"""<radialGradient id="@" gradientUnits="userSpaceOnUse" cx="{f(x)}" cy="{f(y)}" r="{f(r)}">{stops(*q)}</radialGradient>""")})'

    # ---- what glows ----
    def line(self, d, c=P, w=3, o=1, core=.85):
        """A beam or a glowing curve. core: how white its middle is; 0 for a quiet one."""
        d = way(d); one = f'<use href="#{self.define(f"""<path id="@" d="{d}"/>""")}"' if len(d) > 60 else f'<path d="{d}"'
        layers = [(w + more, c, a * o) for more, a in GLOW] + ([(w * .38, "var(--core)", core * o)] if core else [])
        return '<g fill="none" stroke-linecap="round" stroke-linejoin="round">' + "".join(f'{one} stroke="{k}" stroke-width="{f(v)}"{faint("stroke-opacity", a)}/>' for v, k, a in layers) + "</g>"
    def halo(self, x, y, r, c=P, o=.6, ry=None):
        """A soft patch of light, round, or flat with its own ry."""
        g = self.define(f'<radialGradient id="@">{stops((0, c, 1), (.35, c, .42), (1, c, 0))}</radialGradient>')
        return f'<ellipse cx="{f(x)}" cy="{f(y)}" rx="{f(r)}" ry="{f(ry or r)}" fill="url(#{g})"{faint("fill-opacity", o)}/>'
    def particle(self, x, y, r, c=P, o=1):
        """A glowing ball."""
        g = self.define(f'<radialGradient id="@" cx=".36" cy=".32" r=".75">{stops((0, "var(--shine)", 1), (.32, c, 1), (1, f"color-mix(in srgb,{c} 45%,var(--rim))", 1))}</radialGradient>')
        return self.halo(x, y, 3 * r, c, .6 * o) + f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="url(#{g})"{faint("fill-opacity", o)}/>'
    def trail(self, x1, y1, x2, y2, c=P, w=3.5, o=.8):
        """The way a particle came: nothing at x1, y1, strongest at x2, y2, where the particle goes."""
        return self.line(line([(x1, y1), (x2, y2)]), self.fade(x1, y1, x2, y2, (0, c, 0), (1, c, 1)), w, o, 0)
    def photon(self, x, y, ang=0, a=12, s=8, lam=8.5, c=P, w=2.8, o=1, h=9):
        """A lump of light with its middle at x, y, flying along ang (radians, clockwise from the right). a: height of the swing, s: half length, lam: one wave.
        It reaches 2.1 s back and 2.1 s + h forward. h=0 leaves the arrow head out."""
        ca, sa = math.cos(ang), math.sin(ang); at = lambda u, v: (x + u * ca - v * sa, y + u * sa + v * ca); e = 2.1 * s
        wave = sample(lambda u: at(u, a * math.exp(-(u / s) ** 2) * math.cos(2 * pi * u / lam)), -e, e, int(28 * e / lam))
        return self.halo(x, y, 1.9 * s, c, .35 * o) + self.line(wave, c, w, o) + (head(*at(e + h, 0), ang, h + 1, c, o) if h else "")
    def arrow(self, x1, y1, x2, y2, c=P, w=3, o=1, h=None):
        """A glowing straight arrow. For a dim one: dim() and head(..., I)."""
        h = h or 3.4 * w; ang = math.atan2(y2 - y1, x2 - x1)
        return self.line(line([(x1, y1), (x2 - .8 * h * math.cos(ang), y2 - .8 * h * math.sin(ang))]), c, w, o) + head(x2, y2, ang, h, c, o)
    def dots(self, pts, c=P, w=3, o=1):
        """Many glowing dots (a cloud, hits on a screen) in one path. w: their width."""
        ref = self.define(f'<path id="@" d="{path_of_dots(pts)}"/>')
        return f'<g fill="none" stroke="{c}" stroke-linecap="round"><use href="#{ref}" stroke-width="{f(2.7 * w)}" stroke-opacity="{.16 * o:.2g}"/><use href="#{ref}" stroke-width="{f(w)}"{faint("stroke-opacity", o)}/></g>'
    def area(self, pts, base, c=P, top=.6, foot=.06):
        """The space between a curve and the level y = base, strongest at the curve's highest place."""
        return fill(line([(pts[0][0], base), *pts, (pts[-1][0], base)]) + "Z", self.fade(0, min(y for _, y in pts), 0, base, (0, c, top), (1, c, foot)))

    # ---- what does not glow ----
    def block(self, d, edge=1.5):
        """A solid piece of apparatus, lit a little from above."""
        d = way(d); return fill(d, self.shade((0, LIT, 1), (1, BODY, 1))) + (dim(d, edge, .7) if edge else "")
    def ball(self, x, y, r):
        """An atom or a ball that gives no light."""
        g = self.define(f'<radialGradient id="@" cx=".36" cy=".3" r=".8">{stops((0, "var(--ball-hi)", 1), (1, "var(--ball-lo)", 1))}</radialGradient>')
        return f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="url(#{g})"/>'
    def glass(self, d, o=1):
        d = way(d); return fill(d, self.shade((0, C, .3), (1, C, .08)), o) + stroke(d, C, 1.6, f(.8 * o))
    def clip(self, d, inside):
        return f'<g clip-path="url(#{self.define(f"""<clipPath id="@"><path d="{d}"/></clipPath>""")})">{inside}</g>'
