"""The tiles of "Follow the light". Each function draws one, with the formulas and directions of its lesson.
P is the light. Real colours only in the prism, the sky and the soap film, where colour is the lesson."""
import math
from tiles.daylight import true
from tiles.kit import BLUE, BODY, C, I, LIT, P, R, Tile, dim, f, fill, head, line, mix, pi, sample, stroke
PICTURES = {}

# ---- helpers of this path ----
def closed(pts): return line(pts) + "Z"
def oval(x, y, a, b): return f"M{f(x - a)} {f(y)}A{f(a)} {f(b)} 0 0 1 {f(x + a)} {f(y)}A{f(a)} {f(b)} 0 0 1 {f(x - a)} {f(y)}Z"
def view(X, Y, size, far, yaw, pitch):
    """True perspective for things on a beam. A place is (along the beam, to its side, up). With yaw > 0 the beam comes towards us, with yaw < 0 it goes away.
    The side is the one with up x side = along: where B points when E points up."""
    cy, sy, cp, sp = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    def at(along, side, up):
        x, near = along * cy - side * sy, along * sy + side * cy
        k = size * far / (far - up * sp - near * cp); return X + k * x, Y - k * (up * cp - near * sp)
    return at
def colour(share, full=False):
    """What the eye makes of white light of which share(wavelength in nm) is left. full: as bright as the screen can show it."""
    g = lambda x, m, a, b: math.exp(-.5 * ((x - m) / (a if x < m else b)) ** 2)
    xyz, white = [0, 0, 0], [0, 0, 0]
    for lam in range(390, 721, 5):
        eye = (1.056 * g(lam, 599.8, 37.9, 31) + .362 * g(lam, 442, 16, 26.7) - .065 * g(lam, 501.1, 20.4, 26.2),
               .821 * g(lam, 568.8, 46.9, 40.5) + .286 * g(lam, 530.9, 16.3, 31.1), 1.217 * g(lam, 437, 11.8, 36) + .681 * g(lam, 459, 26, 13.8))
        for k in range(3): xyz[k] += share(lam) * eye[k]; white[k] += eye[k]
    x, y, z = (q * a / b for q, a, b in zip((.9505, 1, 1.089), xyz, white))
    rgb = [max(0, v) for v in (3.2406 * x - 1.5372 * y - .4986 * z, -.9689 * x + 1.8758 * y + .0415 * z, .0557 * x - .204 * y + 1.057 * z)]
    if full: rgb = [v / max(rgb) for v in rgb]
    curve = lambda v: 12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055
    return true("".join(f"{round(255 * curve(min(1, v))):02x}" for v in rgb))

def waves():      # one line of points in space, the light coming towards us along it. Gold: E, upright. Blue: B, lying flat. In step; when E is up, B points to our side, so that E x B points forward, the way the middle line's arrow head shows. An arrow stands at each peak
    t = Tile("what-waves-in-light"); at = view(102, 72, 41, 7, math.radians(32), math.radians(28)); lam, tall = 2.8, 1.15
    F = lambda x: tall * math.cos(2 * pi * (x - 2) / lam)
    axis, e, b = (lambda x: at(x, 0, 0)), (lambda x: at(x, 0, F(x))), (lambda x: at(x, F(x), 0))
    edges = [-4.5] + [2 + lam * (k / 2 + .25) for k in range(-5, 1)]      # the places where both are zero; the last one is 2.7
    (x1, y1), (x2, y2) = axis(2.7), axis(3.05)
    lobes = [(p, q) for p, q in zip(edges, edges[1:])]; away, near = ([w for w in lobes if (F(sum(w) / 2) > 0) == up] for up in (False, True))
    def sheet(g, some, c, o):
        return "".join(fill(closed([axis(p), *sample(g, p, q, 18), axis(q)]), c, o) for p, q in some)
    def peaks(g, some, c):
        s = ""
        for k in range(5):
            x = 2 - lam / 2 * (4 - k)
            if any(p < x < q for p, q in some): s += t.arrow(*axis(x), *g(x), c, 1.8 + .3 * k, 1, 8 + 1.4 * k)
        return s
    curves = lambda g, some: "".join(line(sample(g, p, q, 18)) for p, q in some)
    s = sheet(b, away, C, .3) + t.line(curves(b, away), C, 2.6, .8) + peaks(b, away, C) + dim([axis(-4.5), axis(2.9)], 2.2, .9) + head(x2, y2, math.atan2(y2 - y1, x2 - x1), 15, "#dfe4ff")
    s += sheet(e, lobes, P, .26) + t.line(curves(e, lobes), P, 3.2) + peaks(e, lobes, P)
    return t.done(s, sheet(b, near, C, .34), t.line(curves(b, near), C, 3), peaks(b, near, C))
PICTURES["what-waves-in-light"] = waves()

def prism():      # rays traced through a 60 degree prism as in figure 1. The index runs from 1.44 (red) to 1.68 (violet), many times more than in real glass, so that the fan can be seen
    t = Tile("why-glass-splits-colours"); top, low, X = 14, 128, 102; half = (low - top) / math.sqrt(3); deg = pi / 180
    x0, y0 = X - .5 * half, top + .5 * (low - top); i = math.asin(1.56 / 2)      # in the middle of the face, at the least bend for the middle colour
    def ray(n):      # where this colour leaves the second face, and where it leaves the tile
        r1 = math.asin(math.sin(i) / n); i2 = math.asin(n * math.sin(60 * deg - r1)); b, e = r1 - 30 * deg, 30 * deg - i2
        q = (math.sqrt(3) * (x0 - X) - (y0 - top)) / (-math.sin(b) - math.sqrt(3) * math.cos(b)); x, y = x0 + q * math.cos(b), y0 - q * math.sin(b)
        return (x, y), (246, y - (246 - x) * math.tan(e))
    tri = lambda dx, dy: [(X + dx, top + dy), (X + half + dx, low + dy), (X - half + dx, low + dy)]
    front, back = tri(-9, 6), tri(11, -7)      # a bar of glass; the light crosses it half way in
    hues = ("#ff4b3e", "#ff962e", "#ffe04a", "#4fd66b", "#35c8f0", "#4a7dff", "#9a5cff"); rays = [ray(1.44 + .24 * k / 7) for k in range(8)]
    a = i - 30 * deg
    s = t.glass(closed([front[0], back[0], back[1], front[1]])) + fill(closed(front), mix(C, 14), .8)
    s += t.halo(200, 104, 75, "var(--shine)", .22, 48) + t.line([(-6, y0 + (x0 + 6) * math.tan(a)), (x0, y0)], "var(--white)", 4.5)
    s += fill(closed([(x0, y0 - 2), rays[0][0], rays[-1][0], (x0, y0 + 2)]), "var(--shine)", .75)
    for k, c in enumerate(map(true, hues)):
        (p, u), (q, v) = rays[k], rays[k + 1]; d = closed([p, u, v, q])
        s += f'<path d="{d}" fill="{c}" stroke="{c}" stroke-width=".7"/>'
    return t.done(s, t.glass(closed(front), .75), stroke(line([(front[0][0] - 3, front[0][1] + 13), (front[2][0] + 13, front[2][1] - 14)]), "var(--shine)", 2, .45))
PICTURES["why-glass-splits-colours"] = prism()

def sky():      # a low Sun: its light crosses more and more air, from none to 38 times the air overhead. What is left in the beam is worked out with exp(-0.097 (550 / wavelength)^4 m), its colour drawn at full brightness. The molecules throw the blue to all sides, each as much as is still left: the height of a wave goes as the root of exp(-0.216 m), and the last two have no blue to throw
    t = Tile("why-the-sky-is-blue"); X, Y, ground, air, y = 120, 330, 214, 272, 76; reach = math.sqrt(air ** 2 - (Y - y) ** 2)
    left = lambda m: colour(lambda lam: math.exp(-.097 * (550 / lam) ** 4 * m), True)
    s = t.halo(0, y, 84, "#fff0c4", .8) + fill(oval(0, y, 25, 25), "#fff6dc")
    s += fill("M-4 40H244V154H-4Z", t.spread(X, Y, air, (0, BLUE, .75), (ground / air, BLUE, .75), (.9, BLUE, .3), (1, BLUE, 0)))
    s += fill(f"M-4 154A{ground} {ground} 0 0 1 244 154Z", t.fade(0, 114, 0, 150, (0, "#3a416c", 1), (.4, LIT, 1), (1, BODY, 1)))
    beam = t.fade(X - reach, 0, X + reach, 0, *((k / 7, left(38 * k / 7), 1) for k in range(8)))
    s += t.line([(20, y), (216, y)], beam, 6, 1, .3) + head(239, y, 0, 24, left(38))
    blue = lambda x: math.exp(-.108 * 38 * (x - 50) / (2 * reach))      # the height of the blue wave, against that at the first molecule
    for x, turn, far, size in ((50, -112, 30, 7), (50, -58, 30, 7), (50, 105, 24, 5.6), (84, -75, 30, 7), (84, 65, 23, 5.6), (116, -85, 28, 6)):
        q, k = math.radians(turn), blue(x); s += t.photon(x + far * math.cos(q), y + far * math.sin(q), q, 9 * k, size, size + .4, BLUE, 1.4 + 1.2 * k, .4 + .6 * k, 4 + 4 * k)
    return t.done(s, *(t.ball(x, y, 5.5) for x in (50, 84, 116, 146, 172)))
PICTURES["why-the-sky-is-blue"] = sky()

def trapped():      # glass of index 1.5 below, light at 54 degrees from the upright line: past the limit of 41.8, all of it turns back. Above: lines of equal brightness of the fading field, exp(-2 kappa z) times the width of the beam; it is gone within half a wavelength (80 here)
    t = Tile("light-that-cannot-get-out"); X, Y, q, lam, wide = 120, 76, math.radians(54), 80, 27
    kappa = 2 * pi / lam * math.sqrt((1.5 * math.sin(q)) ** 2 - 1); dx, dy = math.sin(q), math.cos(q)
    s = fill(f"M-4 {Y}L14 {Y - 13}H226L244 {Y}Z", mix(C, 22)) + stroke(f"M-4 {Y}L14 {Y - 13}H226L244 {Y}", C, 1.3, .5)
    s += fill(f"M-4 {Y}H244V154H-4Z", t.fade(0, Y, 0, 150, (0, mix(C, 34), 1), (1, mix(C, 9), 1)))
    path = f"M{f(X - 150 * dx)} {f(Y + 150 * dy)}L{X} {Y}L{f(X + 150 * dx)} {f(Y + 150 * dy)}"
    s += t.clip(f"M-4 {Y}H244V154H-4Z", t.halo(X, Y, 62, P, .7, 40) + t.line(path, P, 14))
    s += stroke(f"M-4 {Y}H244", C, 2.4, .9)
    for level in (.02, .05, .11, .22, .4, .65):
        far = wide * math.sqrt(math.log(1 / level) / 2)
        s += fill(closed(sample(lambda x: (X + x, Y - (math.log(1 / level) - 2 * (x / wide) ** 2) / (2 * kappa)), -far, far, 26)), P, .24)
    for way, far in ((-1, 62), (1, 88)):      # up to the surface, and down again
        s += head(X + way * far * dx, Y + far * dy, math.atan2(way * dy, dx), 27, "#fff3cf")
    return t.done(s)
PICTURES["light-that-cannot-get-out"] = trapped()

def lens():      # 1/98 + 1/73.5 = 1/42. All the light from the tip (gold) and from the foot (red) that falls on the lens, over its whole height, meets again: upside down, 0.75 times as tall, on a screen
    t = Tile("how-a-lens-makes-a-picture"); X, Y, far, focus, edge = 118, 75, 98, 42, 59; back = far * focus / (far - focus); size = back / far
    a, b = X - far, X + back; tip, foot = -35, 31
    s = fill(f"M{f(b - 19)} 20L{f(b + 22)} 6V144L{f(b - 19)} 130Z", t.fade(b - 19, 0, b + 22, 0, (0, "#0e1126", 1), (1, "#262c50", 1))) + dim(f"M{f(b - 19)} 20L{f(b + 22)} 6V144L{f(b - 19)} 130Z", 1.6, .7)
    for y, c in ((foot, R), (tip, P)):
        p, q = (a, Y + y), (b, Y - size * y)
        s += fill(closed([p, (X, Y - edge), q, (X, Y + edge)]), t.fade(a, 0, b, 0, (0, c, .6), (far / (b - a), c, .16), (1, c, .7)))
        s += stroke(closed([p, (X, Y - edge), q, (X, Y + edge)]), c, 1.6, .55) + t.line([p, q], c, 2.4, .85)      # through the middle it goes straight on
    glass = f"M{X} 9Q{X + 29} {Y} {X} 141Q{X - 29} {Y} {X} 9Z"
    s += t.glass(glass) + stroke(f"M{X - 5} 33Q{X - 12} 54 {X - 11.5} 76", "var(--shine)", 2.4, .6)
    for x, k, w in ((a, 1, 6), (b, -size, 4.8)):      # the glowing arrow and its picture
        y1, y2 = Y + k * foot, Y + k * tip; up = 1 if k > 0 else -1; h = 21 * abs(k); paint = t.fade(0, y1, 0, y2, (0, R, 1), (.75, P, 1))
        s += t.halo(x, (y1 + y2) / 2, 30, P, .4, 40 * abs(k)) + t.line([(x, y1), (x, y2 + .8 * h * up)], paint, w) + head(x, y2, -up * pi / 2, h, P)
    return t.done(s)
PICTURES["how-a-lens-makes-a-picture"] = lens()

def spreads():      # one plate with two gaps, cut through as in the lesson's view from above. The lower gap is three times narrower, so its light is three times wider: the first dark place lies at wavelength x distance / gap. Strength: |sin b / b|, the size of the wave and not its square, so the side bands are too bright, as in the lesson
    t = Tile("squeeze-light-and-it-spreads"); wall, back, far, dx, dy = 58, 66, 200, 26, -6      # the two faces of the plate, the screen, and the way into the picture
    sheet = lambda x, a, b: closed([(x, a), (x + dx, a + dy), (x + dx, b + dy), (x, b)])
    # places in units of the first dark one, b / pi. |sin b / b| is .1, .3, .5, .7, .88 at the first five; in the side band .1 and .2 at the ends of the last two
    bands = [(-q, q, .24) for q in (.9, .75, .6, .45, .28)] + [(way * a, way * b, .12) for a, b in ((1.12, 1.8), (1.3, 1.57)) for way in (1, -1)]
    s = fill(f"M-4 -4H{wall}V154H-4Z", t.fade(0, 0, wall, 0, (0, P, .08), (1, P, .34)))
    s += fill(sheet(back, -4, 156), t.fade(back, 0, back + dx, 0, (0, LIT, 1), (1, BODY, 1))) + fill(sheet(far, 7, 146), "#141936") + dim(sheet(far, 7, 146), 1.5, .7)
    for y, half, dark, o in ((24, 4.5, 8, 1), (98, 1.5, 24, .7)):      # the middle of a gap, half its width, its first dark place; a narrower gap lets less light through
        edge = lambda q: y + half * max(-1, min(1, q))
        s += fill(sheet(back, y - half, y + half), "#fff6dc", o) + fill(closed([(wall, y - half), (back, y - half), (back, y + half), (wall, y + half)]), "#fff6dc")
        for a, b, k in bands:      # through the air, and as a straight stripe on the screen
            s += fill(closed([(back, edge(a)), (far, y + dark * a), (far, y + dark * b), (back, edge(b))]), P, k * o) + fill(sheet(far, y + dark * a, y + dark * b), P, 1.5 * k * o)
        s += t.halo(back, y, 16, P, .7) + t.arrow(8, y, 53, y, P, 3, 1, 15)
    return t.done(s, *(t.block(closed([(wall, a), (back, a), (back, b), (wall, b)]), 1.3) for a, b in ((-4, 19.5), (28.5, 96.5), (99.5, 154))))
PICTURES["squeeze-light-and-it-spreads"] = spreads()

def film():      # a film in a square frame of thin wire, hung upright, and two bubbles. Its water has run down: next to nothing thick at the top, where it is black, and 580 nm at the foot. Colours worked out from sin^2(2 pi n d / wavelength), n = 1.33
    t = Tile("colours-of-a-soap-film"); X, top, low, half = 90, 18, 132, 62
    thick = lambda u: 580 * u ** 1.3
    paint = t.fade(0, top, 0, low, *((k / 32, colour(lambda lam: math.sin(2 * pi * 1.33 * thick(k / 32) / lam) ** 2), 1) for k in range(33)))
    a, b = X - half, X + half; frame = f"M{a + 9} {top}H{b - 9}A9 9 0 0 1 {b} {top + 9}V{low - 9}A9 9 0 0 1 {b - 9} {low}H{a + 9}A9 9 0 0 1 {a} {low - 9}V{top + 9}A9 9 0 0 1 {a + 9} {top}Z"
    s = t.halo(X, 88, 120, "#ff9be0", .3, 90) + fill(frame, paint)
    for d in (f"M{X} -4V{top}", frame): s += stroke(d, "#3a416c", 4.6) + stroke(d, I, 1.8, .95)
    for x, y, r in ((197, 48, 20), (188, 104, 11)):      # clear in the middle, with coloured rims
        s += fill(oval(x, y, r, r), t.spread(x, y, r, (0, C, .03), (.6, C, .1), (.86, "#ff9be0", .4), (1, P, .8))) + stroke(oval(x, y, r, r), "#dfe4ff", 1.3, .7)
        s += stroke(f"M{f(x - .55 * r)} {f(y - .2 * r)}A{f(.59 * r)} {f(.59 * r)} 0 0 1 {f(x - .1 * r)} {f(y - .58 * r)}", "var(--white)", 1.8, .8)
    foot = low + 1      # a drop gathers at the lowest place
    return t.done(s, fill(f"M{X} {foot}C{X + 2} {foot + 5} {X + 6} {foot + 6} {X + 6} {foot + 10}A6 6 0 0 1 {X - 6} {foot + 10}C{X - 6} {foot + 6} {X - 2} {foot + 5} {X} {foot}Z", mix(C, 70)), stroke(f"M{X - 3} {foot + 10}v1", "var(--shine)", 2, .9))
PICTURES["colours-of-a-soap-film"] = film()

def filters():      # three filters, turned by 0, 45 and 90 degrees (the lines show what each lets through). Malus: 1/2, 1/4 and 1/8 of the light is left, and the beam is drawn that much thinner
    t = Tile("a-filter-that-lets-more-through"); at = view(114, 67, 56, 12, math.radians(40), math.radians(12)); places = (-1.75, 0, 1.75)
    def pane(x, turn, h):
        a = math.radians(turn); put = lambda u, v: at(x, h * (u * math.cos(a) - v * math.sin(a)), h * (u * math.sin(a) + v * math.cos(a)))      # v: along what it lets through
        d = closed([put(u, v) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        return fill(d, mix(C, 24), .62) + dim("".join(line([put(u, -.8), put(u, .8)]) for u in (-.6, -.2, .2, .6)), 2.6, .75) + stroke(d, C, 2.4, .85)
    def beam(x1, x2, share):
        s = ""
        for wide, c, o in ((1.9, P, .16), (1.4, P, .22), (1, P, 1), (.4, "var(--core)", .8)):
            r = .4 * share * wide; s += fill(closed([at(x1, 0, r), at(x2, 0, r), at(x2, 0, -r), at(x1, 0, -r)]), c, o)
        return s
    s = beam(-4.2, places[0], 1)
    for x, on, turn, h, share in ((places[0], places[1], 0, .86, 1 / 2), (places[1], places[2], 45, .78, 1 / 4), (places[2], 3.4, 90, .86, 1 / 8)):
        s += pane(x, turn, h) + t.halo(*at(x, 0, 0), 18 + 26 * share, P, .75) + beam(x, on, share)
    return t.done(s)
PICTURES["a-filter-that-lets-more-through"] = filters()

def crystal():      # one point of light under a block of calcite, two above it, all of one colour. Left: the ordinary ray, straight on; its light swings square to the picture (along the depth of the block). Right: the other one, carried off to the side, and upright again when it leaves; its light swings in the picture. The real angle is 6.2 degrees; here it is about 30
    t = Tile("one-crystal-two-speeds"); x, off, low, top = 98, 38, 105, 41      # the rays run half way into the block
    A, B, D, E = (44, 112), (154, 112), (176, 48), (66, 48); deep = lambda p: (p[0] + 24, p[1] - 14)
    def swing(x, y, u, v):      # a double arrow: the way the light swings
        q = math.atan2(v, u); return stroke(line([(x - .6 * u, y - .6 * v), (x + .6 * u, y + .6 * v)]), "#fff", 2.6) + head(x + u, y + v, q, 8, "#fff") + head(x - u, y - v, q + pi, 8, "#fff")
    s = t.halo(124, 78, 105, C, .3, 62) + t.line([(x, 134), (x, low)], P, 4.5)
    s += fill(closed([A, B, D, E]), t.fade(0, 48, 0, 112, (0, mix(C, 30), 1), (1, mix(C, 13), 1)), .86) + fill(closed([B, deep(B), deep(D), D]), mix(C, 11), .9) + fill(closed([E, D, deep(D), deep(E)]), mix(C, 44), .9)
    s += stroke(line([A, deep(A), deep(B)]) + line([deep(A), deep(E)]), C, 1.3, .4)
    s += t.halo(x, low, 20, "var(--heart)", .7) + t.line([(x + off, top), (x, low)], P, 4.2) + t.line([(x, low), (x, top)], P, 4.2)
    s += stroke(closed([A, B, D, E]) + line([E, deep(E), deep(D), D]) + line([deep(D), deep(B), B]), C, 2.2, .9)
    for u in (x, x + off): s += t.halo(u, top, 15, P, .7, 7) + t.line([(u, top), (u, 12)], P, 4.2) + t.particle(u, 10, 7.5)
    return t.done(s, swing(x, 28, 12.1, -7.1), swing(x + off, 28, 14, 0), t.particle(x, 137, 8))
PICTURES["one-crystal-two-speeds"] = crystal()

def bead():      # light from below, brought to a point by a strong lens; the bead rests a little above that point. Rays traced through it with the lesson's angles (index 1.59 in water, 1.33): it makes the spreading light straighter. Red: what drives it back to the middle
    t = Tile("holding-a-bead"); X, Y, r, g, n = 120, 64, 22, 10, 1.59 / 1.33      # g: how far the point lies below the middle of the bead
    put = lambda x, up: (X + x, Y - up); glass = 72; roof = 70                      # the lens, below the middle, and a place above the tile
    def ray(q):      # one ray from the lower left, q from the upright line: its places on the lens, on the bead, on the axis, on the bead and at the top
        s = g * math.cos(q) - math.sqrt(r * r - (g * math.sin(q)) ** 2); x1, y1 = s * math.sin(q), s * math.cos(q) - g
        i, inner = math.asin(g * math.sin(q) / r), math.asin(g * math.sin(q) / r / n); q1, q2, way = q - (i - inner), q - 2 * (i - inner), 2 * r * math.cos(inner)
        x2, y2 = x1 + way * math.sin(q1), y1 + way * math.cos(q1)
        return [((g - glass) * math.tan(q), -glass), (x1, y1), (0, y1 - x1 / math.tan(q1)), (x2, y2), (x2 + (roof - y2) * math.tan(q2), roof)]
    paint = t.spread(X, Y + g, 120, (0, P, .95), (.2, P, .6), (.6, P, .3), (1, P, .2)); s = ""
    for deg in (47, 33, 17):
        a, b, c, d, e = ray(math.radians(deg)); flip = lambda p: (-p[0], p[1])
        s += fill(closed([put(*p) for p in ((a[0], -90), a, b, c, flip(b), flip(a), (-a[0], -90))]) + closed([put(*p) for p in (c, d, e, flip(e), flip(d))]), paint, .55)
        if deg == 47: s += t.line("".join(line([put(k * x, y) for x, y in ((a[0], -86), a, b, c, d, e)]) for k in (1, -1)), P, 1.8, .7, 0)
    y = Y + glass
    s += t.glass(f"M{X - 78} {y}Q{X} {y - 24} {X + 78} {y}Q{X} {y + 24} {X - 78} {y}Z") + t.halo(X, Y, 48, C, .45)
    ball = oval(X, Y, r, r)
    s += fill(ball, t.spread(X - 7, Y - 8, 32, (0, C, .1), (.6, C, .3), (1, C, .65))) + t.halo(X, Y + g - 1, 17, "var(--shine)", 1) + stroke(ball, C, 2.6) + stroke(f"M{X - 14} {Y - 4}A15 15 0 0 1 {X - 4} {Y - 14}", "var(--shine)", 3, .85)
    return t.done(s, *(t.arrow(X + k * 82, Y, X + k * 31, Y, R, 4.4, 1, 16) for k in (-1, 1)))
PICTURES["holding-a-bead"] = bead()
