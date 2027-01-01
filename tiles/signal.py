"""The tiles of "Follow the signal". Each function draws one, with the formulas and directions of its lesson."""
import math
from itertools import product
from tiles.kit import BLUE, BODY, BUTT, C, GOLD, LIT, P, R, STAGE, Tile, dim, f, fill, head, line, mix, pi, sample, stroke
PICTURES = {}

# ---- helpers of this path ----
def closed(pts): return line(pts) + "Z"
def oval(x, y, a, b): return f"M{f(x)} {f(y - b)}A{f(a)} {f(b)} 0 0 1 {f(x)} {f(y + b)}A{f(a)} {f(b)} 0 0 1 {f(x)} {f(y - b)}Z"      # from its top round by its foot, so that a ring may be cut by the left or right edge
def integral(g, a, b, n=240):
    h = (b - a) / n; return h * (sum(g(a + k * h) for k in range(1, n)) + (g(a) + g(b)) / 2)
def J(l, x): return integral(lambda q: math.cos(l * q - x * math.sin(q)), 0, pi) / pi      # the two Bessel functions of a fibre
def K(l, x): return integral(lambda q: math.exp(-x * math.cosh(q)) * math.cosh(l * q), 0, 7)

def on_wire():      # a cable cut open along its length. Behind the front it is charged, with the field from core to shield; ahead of it nothing has happened yet, and the lamp is dark
    t = Tile("a-wave-on-a-wire"); front, y, end = 136, 78, 204
    s = fill(f"M-1 40H{end}V116H-1Z", t.fade(0, 40, 0, 116, (0, "#0d1024", 1), (.5, "#242a4c", 1), (1, "#0d1024", 1)))
    s += fill(f"M-1 40H{front}V116H-1Z", t.fade(0, 0, front, 0, (0, P, .2), (1, P, .5))) + t.halo(front, y, 34, P, .8, 56)
    s += t.block(f"M-1 25H{end}V40H-1Z") + t.block(f"M-1 116H{end}V131H-1Z") + t.block(f"M-1 {y - 8}H{end}V{y + 8}H-1Z")
    s += dim(f"M{end} {y}H207V91H216M223 100V123H{end}", 2.4, .8)      # from the core to the side of the lamp's base, and from its tip back to the shield
    glass = "M217 84C217 77 209 73 209 63A14 14 0 0 1 237 63C237 73 229 77 229 84Z"; s += fill(glass, BODY) + dim("M220.5 83L219 68L221.5 62L223 67L224.5 62L227 68L225.5 83", 1.4, .7) + dim(glass, 2.2, .95)
    s += fill("M217 84H229V96L226 101H220L217 96Z", "#59628f") + dim("M217 88H229M217 92H229M217 96H229", 1.4, .9)
    s += t.line(f"M-1 {y}H{front}", P, 8)
    for x in (20, 54, 88): s += t.arrow(x, y - 13, x, 43, C, 2.8, 1, 10) + t.arrow(x, y + 13, x, 113, C, 2.8, 1, 10)
    return t.done(s, t.line(oval(front, y, 8, 37), P, 3.2), t.arrow(front - 18, 11, front + 26, 11, P, 3))
PICTURES["a-wave-on-a-wire"] = on_wire()

def echo():      # a cut cable at three moments, the first at the top. The pulse runs to the cut, stands twice as high there, and comes back the same way up and as high. Nothing passes the cut. The rows are far enough apart for the double height
    t = Tile("echoes-in-a-cable"); long_, tall, wide = 160, 18, 11; s = ""
    for j, way in enumerate((60, 160, 260)):      # how far the pulse has gone
        x0, y, c = 26 - 8 * j, 40 + 46 * j, C if way < long_ else P
        g = lambda u: tall * math.exp(-(u / wide) ** 2); volts = lambda x: g(x - way) + g(2 * long_ - x - way)
        place = way if way <= long_ else 2 * long_ - way
        s += dim(f"M{x0} {y}H{x0 + long_}", 4, .75) + dim(f"M{x0 + long_ + 15} {y}H241", 4, .35)
        hump = sample(lambda x: (x0 + x, y - volts(x)), max(0, place - 26), min(long_, place + 26), 30)
        s += t.halo(x0 + place, y - 12, 34, c, .5) + fill(closed([(hump[0][0], y), *hump, (hump[-1][0], y)]), t.shade((0, mix(c, 75), 1), (1, mix(c, 25), 1))) + t.line(hump, c, 3)
        if j == 0: s += t.arrow(x0 + 88, y - 12, x0 + 122, y - 12, c, 2.8)
        if j == 2: s += t.arrow(x0 + 32, y - 12, x0 - 2, y - 12, c, 2.8)
    return t.done(s)
PICTURES["echoes-in-a-cable"] = echo()

def standing():      # a wave and its full echo on a line that ends in a short (the block): four half waves, all equally long and equally high, with places between them that never move. Thin: the same wave at other moments
    t = Tile("waves-that-stand-on-a-line"); x0, y, half, tall, end = 4, 75, 53, 50, 216
    at = lambda u, v: (x0 + half * u, y - tall * v)      # u: half waves from the left end; v: the swing, 1 at most
    wave = lambda v: sample(lambda u: at(u, v * math.sin(pi * u)), 0, 4, 72)
    s = fill(f"M{end} {y - 60}l8 -7h12l-8 7Z", "#3a416c") + fill(f"M{end + 12} {y - 60}l8 -7v120l-8 7Z", BODY) + t.block(f"M{end} {y - 60}h12v120h-12Z")
    s += "".join(t.halo(*at(u, 0), 36, P, .6, 58) for u in (.5, 1.5, 2.5, 3.5)) + dim([at(0, 0), at(4, 0)], 2.6, .8)
    s += fill(closed(wave(1)), P, .24) + fill(closed(wave(-1)), P, .24) + stroke(line(wave(.5)), P, 1.3, .4) + stroke(line(wave(-.5)), P, 1.3, .4) + stroke(line(wave(-1)), P, 1.8, .55) + t.line(wave(1), P, 3.4)
    for u in (1, 2, 3):
        d = oval(*at(u, 0), 7, 7); s += fill(d, STAGE) + stroke(d, C, 2.6)
    return t.done(s)
PICTURES["waves-that-stand-on-a-line"] = standing()

def across():      # the same two cables twice, cut open, with the power that runs along them drawn above as bands: the width of a band is its power. Above, 50 ohms meets 200 ohms: 36% turns back (red). Below, a piece of 100 ohms lies between (tinted): nothing turns back. The core gets thinner: with air inside, its radius is the shield's times exp(-ohms / 60)
    t = Tile("getting-all-the-power-across"); wide, one, two, all_ = 15, 118, 172, 14; back = .36 * all_; on = all_ - back; s = ""
    def band(d, c, w): return stroke(d, c, f(w + 8), .14, BUTT) + stroke(d, c, f(w), 1, BUTT) + stroke(d, "var(--core)", 2, .7, BUTT)
    for y, pieces in ((54, ((one, 241, 200), (-1, one, 50))), (129, ((two, 241, 200), (one, two, 100), (-1, one, 50)))):      # the far piece first: we see the end of each thicker one
        s += fill(f"M-1 {y - wide}H241V{y + wide}H-1Z", t.fade(0, y - wide, 0, y + wide, (0, "#0d1024", 1), (.5, "#242a4c", 1), (1, "#0d1024", 1)))
        if len(pieces) == 3: s += fill(f"M{one} {y - wide}H{two}V{y + wide}H{one}Z", C, .3)
        s += t.block(f"M-1 {y - wide - 3}H241V{y - wide}H-1Z", 1.2) + t.block(f"M-1 {y + wide}H241V{y + wide + 3}H-1Z", 1.2)
        for x1, x2, ohms in pieces:
            r = wide * math.exp(-ohms / 60); s += fill(f"M{x1} {f(y - r)}H{x2}V{f(y + r)}H{x1}Z", t.fade(0, y - r, 0, y + r, (0, "#59628f", 1), (.3, "#8d95bd", 1), (1, LIT, 1))) + dim(f"M{x1} {f(y - r)}H{x2}M{x1} {f(y + r)}H{x2}", 1.2, .7)
            if x2 < 241: s += fill(oval(x2, y, r / 3.5, r), "#3a416c") + dim(oval(x2, y, r / 3.5, r), 1.2, .8)
    low, high = 22 + (all_ - on) / 2, 22 - (all_ - back) / 2      # the part that goes on, and the part that turns back at the joint
    s += band(f"M{one - 1} {f(low)}H224", P, on) + head(239, low, 0, 19) + band(f"M-1 22H{one}", P, all_)
    s += band(f"M{one - 10} {f(high)}H{one - 2}A6 6 0 0 0 {one - 2} {f(high - 12)}H62", R, back) + head(53, high - 12, pi, 11, R)
    return t.done(s, band("M-1 92H220", P, all_), head(239, 92, 0, 24))
PICTURES["getting-all-the-power-across"] = across()

def three():      # the voltage along one cable, from the top as in the title: settled (a straight line), spreading (erfc), travelling (a sharp front). Dashed: the same cable a little earlier. The settled one has no earlier: it no longer changes. The rows do not overlap
    t = Tile("settle-spread-or-travel"); wide, tall, s = 200, 37, ""
    melt = lambda far, end: sample(lambda u: (u, math.erfc(u / far)), 0, end, 40)
    for j, (c, shape, before) in enumerate(((P, [(0, 1), (1, 0)], None), (R, melt(.42, 1), melt(.14, .3)), (C, [(0, 1), (.56, 1), (.56, 0), (1, 0)], [(.26, 1), (.26, 0)]))):
        x0, base = 30 - 12 * j, 46 + 47 * j; at = lambda q: [(x0 + wide * u, base - tall * v) for u, v in q]; pts = at(shape)
        s += dim(f"M{x0} {base}H{x0 + wide}", 2, .6) + fill(closed([(x0, base), *pts]), t.fade(0, base - tall, 0, base, (0, mix(c, 62), 1), (1, mix(c, 14), 1))) + t.line(pts, c, 3.2)
        if before: s += stroke(line(at(before)), "#fff", 1.6, .55, ' stroke-dasharray="2 5"')
    return t.done(s, t.arrow(130, 121, 170, 121, C, 2.8))      # the front runs on
PICTURES["settle-spread-or-travel"] = three()

def pluck():      # a string pulled one fifth along, the first three simple waves in it at their true sizes, and the first four added up: nearly the corner
    t = Tile("any-shape-from-simple-shapes"); x0, wide, base, tall, p = 20, 200, 104, 84, .2
    b = lambda n: 2 * math.sin(n * pi * p) / (n * n * pi * pi * p * (1 - p))
    at = lambda u, v: (x0 + wide * u, base - tall * v); s = t.block("M6 86H20V122H6Z") + t.block("M220 86H234V122H220Z") + dim(f"M{x0} {base}H{x0 + wide}", 1.4, .5)
    simple = [(c, sample(lambda u: at(u, b(n) * math.sin(n * pi * u)), 0, 1, 50)) for n, c in ((1, R), (2, C), (3, GOLD))]
    s += "".join(fill(closed(pts), c, .26) for c, pts in simple) + dim([at(0, 0), at(p, 1), at(1, 0)], 3, .85) + "".join(t.line(pts, c, 2.4, .9, .3) for c, pts in simple)
    s += t.line(sample(lambda u: at(u, sum(b(n) * math.sin(n * pi * u) for n in range(1, 5))), 0, 1, 60), P, 3.4)
    return t.done(s, dim("M65.5 0V18A5.5 5.5 0 0 1 54.5 18", 4, 1))      # a hook holds the string from below its corner: something above it could only push it down
PICTURES["any-shape-from-simple-shapes"] = pluck()

def every():      # waves shaped like balls round a source; far away (dots) the small piece you meet is flat. The arrow says which way it goes
    t = Tile("waves-in-every-direction"); X, Y, lam = 38, 75, 22
    s = fill(oval(X, Y, 3 * lam, 3 * lam), t.spread(X, Y, 3 * lam, (0, P, .5), (1, P, .06)))
    s += "".join(t.line(oval(X, Y, k * lam, k * lam), P, 3, 1.15 - .22 * k) for k in (3, 2, 1)) + t.particle(X, Y, 7)
    s += dim(f"M114 {Y}H128", 3.4, .9, ' stroke-dasharray=".1 7"')
    for k in range(3):
        x = 150 + lam * k; d = closed([(x - 13, 41), (x + 13, 21), (x + 13, 109), (x - 13, 129)]); s += fill(d, P, .22) + t.line(d, P, 2.4, .75, .4)
    return t.done(s, t.arrow(150, Y, 239, Y, C, 3.4))
PICTURES["waves-in-every-direction"] = every()

def comes_back():      # one lamp over glass of 1.5. The flatter the light meets it, the more comes back. How bright a ray is drawn: the size of its field, the root of Fresnel's share, for both swings together
    t = Tile("how-much-comes-back"); x0, y0, top, n = 22, 50, 98, 1.5
    s, over = t.glass("M12 90H241V106H-1Z") + t.glass("M-1 106H241V151H-1Z", .8), ""
    for x in (40, 100, 180):
        q = math.atan2(x - x0, top - y0); inside = math.asin(math.sin(q) / n); a, b = math.cos(q), math.cos(inside)
        share = (((a - n * b) / (a + n * b)) ** 2 + ((n * a - b) / (n * a + b)) ** 2) / 2
        go = min((241 - x) / math.tan(q), top + 1); down = min(151 - top, (241 - x) / math.tan(inside))      # how far up and down until the edge
        s += t.line([(x, top), (x + down * math.tan(inside), top + down)], P, 3, round(math.sqrt(1 - share), 2), .5)
        over += t.line([(x0, y0), (x, top)], P, 3) + t.line([(x, top), (x + go * math.tan(q), top - go)], P, 3.4, round(math.sqrt(share), 2)) + t.halo(x, top, 16, P, .7, 6)
    return t.done(s, over, t.halo(x0, y0, 44, GOLD, .7), t.particle(x0, y0, 9, GOLD))
PICTURES["how-much-comes-back"] = comes_back()

def pipe():      # two pipes, equally wide, with the field along their middle. Above: a wave of 1.25 widths goes through, stretched. Below: one of 4 widths only reaches in and dies, as exp(-kappa z)
    t = Tile("waves-in-a-metal-pipe"); a, mouth, high, low, size = 44, 52, 37, 112, 14
    s = ""
    for y in (high, low):
        s += fill(f"M{mouth} {y - 22}H241V{y + 22}H{mouth}Z", t.fade(0, y - 22, 0, y + 22, (0, STAGE, 1), (.5, "#1c2140", 1), (1, STAGE, 1)))
        s += t.block(f"M{mouth} {y - 32}H241V{y - 22}H{mouth}Z") + t.block(f"M{mouth} {y + 22}H241V{y + 32}H{mouth}Z")
    lam = 1.25 * a; inside = lam / math.sqrt(1 - (lam / 2 / a) ** 2); long_ = 4 * a; k = 2 * pi / long_; kap = math.sqrt((pi / a) ** 2 - k * k); turn = math.atan(kap / k)
    s += "".join(t.halo(mouth + inside * (.25 + m / 2), high, 19, P, .55, 21) for m in range(5)) + t.halo(mouth, low, 34, R, .5, 20)
    stop = mouth + 2.5 * inside
    run = sample(lambda x: (x, high - size * math.sin(2 * pi * (x - mouth) / (lam if x < mouth else inside))), -1, stop, 110)
    die = sample(lambda x: (x, low - size * (math.cos(k * (x - mouth) + turn) / math.cos(turn) if x < mouth else math.exp(-kap * (x - mouth)))), -1, mouth + 90, 60)
    return t.done(s, t.line(run, P, 3.4), head(240, high, 0, 14), t.line(die, t.fade(mouth, 0, mouth + 90, 0, (0, R, 1), (1, R, .1)), 3.4, 1, .4))
PICTURES["waves-in-a-metal-pipe"] = pipe()

def mode(l, V, low, high):      # the strength of a fibre's pattern across it, 1 at most: J inside the core, K outside, joined smoothly. l: dark lines through the middle; low, high: where to look for u
    gap = lambda u: u * J(l + 1, u) / J(l, u) - (lambda w: w * K(l + 1, w) / K(l, w))(math.sqrt(V * V - u * u))
    for _ in range(26):
        u = (low + high) / 2
        if gap(u) < 0: low = u
        else: high = u
    w = math.sqrt(V * V - u * u); edge = J(l, u) / K(l, w)
    across = [(k / 40, (J(l, u * k / 40) if k <= 40 else edge * K(l, w * k / 40)) ** 2) for k in range(101)]; most = max(v for _, v in across)
    return [(r, v / most) for r, v in across]

def patterns():      # the ends of two fibres of the same glass, for the same colour. The thin core (V = 1.99) has room for one round spot; in the wider one (V = 5) this is one of the patterns that fit
    t = Tile("shapes-that-travel"); s, r = "", 50; Y, left, right, thin = 81, 57, 175, 14; thick = thin * 5 / 1.99
    for x, core in ((left, thin), (right, thick)):
        q = r / math.sqrt(2); s += fill(f"M{f(x - q)} {f(Y - q)}l14 -14A{r} {r} 0 0 1 {f(x + q + 14)} {f(Y + q - 14)}l-14 14Z", t.fade(x - q, Y - q, x + q, Y + q, (0, "#3a416c", 1), (1, BODY, 1)))
        s += fill(oval(x, Y, r, r), t.fade(0, Y - r, 0, Y + r, (0, "#262c50", 1), (1, "#10132a", 1))) + dim(oval(x, Y, r, r), 2, .9) + fill(oval(x, Y, core, core), C, .16)
    spot = mode(0, 1.99, .01, 1.9899); reach = 2.5 * thin
    s += t.halo(left, Y, 44, P, .35) + fill(oval(left, Y, reach, reach), t.spread(left, Y, reach, *((q / 2.5, P, v if q < 2.5 else 0) for q, v in spot[::10]))) + fill(oval(left, Y, 11, 11), t.spread(left, Y, 11, (0, "var(--heart)", .95), (1, "var(--heart)", 0)))
    across = mode(2, 5, 3.84, 4.9999); s += t.halo(right, Y, 58, P, .35)
    for level, c, o in ((.1, P, .25), (.3, P, .4), (.55, P, .7), (.82, "var(--heart)", .75)):      # the light is stronger than `level` inside each line
        most = math.acos(math.sqrt(level)) / 2 * .995; out, back = [], []
        for q in sample(lambda v: v, -most, most, 14):
            inside = [p for p, v in across if v * math.cos(2 * q) ** 2 >= level]
            if inside: out.append((max(inside), q)); back.append((min(inside), q))
        s += fill("".join(closed([(right + thick * p * math.cos(q + turn), Y + thick * p * math.sin(q + turn)) for p, q in out + back[::-1]]) for turn in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4)), c, o)
    return t.done(s, stroke(oval(left, Y, thin, thin), C, 1.8, .7), stroke(oval(right, Y, thick, thick), C, 1.8, .7))
PICTURES["shapes-that-travel"] = patterns()

def far():      # 1 km of very clean glass: blue (450 nm) and green (530 nm) are thrown aside and fade, light beyond red (1550 nm) goes on. No eye sees that one, so it does not glow: the lesson's dull red inside a dashed outline. Loss 0.8 / lambda^4 + 7.8e11 exp(-48.5 / lambda) dB
    t = Tile("how-far-light-can-go"); s = ""
    for lam, c, y1, y2 in ((.45, BLUE, 32, 58), (.53, "#62e08c", 79, 81), (1.55, "#c4586a", 126, 104)):
        loss = .8 / lam ** 4 + 7.8e11 * math.exp(-48.5 / lam); left = lambda x: 10 ** (-loss * x / 240 / 10); y = lambda x: y1 + (y2 - y1) * x / 240
        paint = lambda colour, most: t.fade(0, y1, 240, y2, *((k / 8, colour, most * left(30 * k)) for k in range(9)))
        s += t.glass([(-1, y1 - 12), (241, y2 - 7), (241, y2 + 7), (-1, y1 + 12)], .75)
        if lam > .7:      # unseen
            s += stroke(line([(-1, y1), (222, y(222))]), paint(c, .6), 7) + "".join(stroke(line([(-1, y1 + side * 5), (222, y(222) + side * 5)]), c, 1.6, 1, ' stroke-dasharray="5 5"') for side in (-1, 1)) + head(240, y(240), math.atan2(y2 - y1, 240), 17, c)
            continue
        s += t.line([(-1, y1), (241, y2)], paint(c, 1), 7, 1, 0) + stroke(line([(-1, y1), (241, y2)]), paint("var(--core)", .8), 2.6)
        for x, side in ((16, -1), (42, 1), (70, -1), (100, 1)):      # thrown aside, by the same rule
            o = round((.45 / lam) ** 4 * left(x), 2)
            if o > .12: s += t.arrow(x, y(x) + 13 * side, x + 11, y(x) + 29 * side, c, 2.4, o, 9)
    return t.done(s)
PICTURES["how-far-light-can-go"] = far()

def spread():      # one flash in a fibre, early and late, running right: three times as long, the root of three lower, with the short waves in front and the long ones behind
    t = Tile("why-pulses-spread"); y, lam, a, size, grow = 75, 11, 56, 8, 3; k = 2 * pi / lam
    def flash(x, s, tall, bend): return sample(lambda z: (x + z, y - tall * math.exp(-(z / s) ** 2 / 2) * math.cos(k * z + bend * z * z)), -2.6 * s, 2.6 * s, int(17 * 5.2 * s / lam))
    late, wide = 158, size * grow; paint = t.fade(late - 44, 0, late + 44, 0, (0, R, 1), (.5, P, 1), (1, BLUE, 1))
    s = t.glass(f"M-1 {y - 17}H241V{y + 17}H-1Z", .6) + t.halo(42, y, 46, P, .7, 70) + t.halo(late - 28, y, 40, R, .45) + t.halo(late + 28, y, 40, BLUE, .5)
    s += t.line(flash(42, size, a, 0), P, 3) + head(76, y, 0, 12) + t.line(flash(late, wide, a / math.sqrt(grow), .00486 * k), paint, 3, 1, .55)
    return t.done(s, head(235, y, 0, 13, BLUE))
PICTURES["why-pulses-spread"] = spread()

def together():      # a flash whose colours are sorted, short waves in front, runs through a coil of special fibre and leaves with them all together: a third as long and three times as high
    t = Tile("putting-a-pulse-back-together"); base, low, wide = 126, 32, 20
    hump = lambda x, s, tall: sample(lambda z: (x + z, base - tall * math.exp(-(z / s) ** 2)), -2.4 * s, 2.4 * s, 44)
    colours = lambda o: t.fade(20, 0, 84, 0, (0, R, o), (.5, P, o), (1, BLUE, o)); before, after = hump(52, wide, low), hump(203, wide / 3, 3 * low)
    s = stroke(f"M-1 {base}H226", C, 3, .75) + t.halo(130, base - 32, 58, C, .3)
    for x in (120, 130, 140): d = oval(x, base - 31, 24, 31); s += stroke(d, STAGE, 7.5) + stroke(d, C, 3.4, .9)
    s += t.halo(52, base - 10, 58, P, .4, 34) + fill(closed(before), colours(.6)) + t.line(before, colours(1), 3.4, 1, .5)
    s += t.halo(203, 80, 46, P, .75, 78) + fill(closed(after), P, .8) + fill(closed(hump(203, wide / 5, 2.7 * low)), "var(--heart)", .75)
    return t.done(s, t.line(after, P, 3.4), head(240, base, 0, 14, C))
PICTURES["putting-a-pulse-back-together"] = together()

def bits():      # every order of five bits laid on top of each other, each bit smeared by the fibre (a bell, 0.34 of a bit wide). The gap in the middle is still open
    t = Tile("how-many-bits-fit"); wide, n = .34 * math.sqrt(2), 30; places = [2 * k / n - 1 for k in range(n + 1)]
    one = lambda u: (math.erf((u + .5) / wide) - math.erf((u - .5) / wide)) / 2
    at = lambda u, v: (120 + 121 * u, 130 - 110 * v); runs = [(b[2], [sum(one(u - k + 2) for k in range(5) if b[k]) for u in places]) for b in product((0, 1), repeat=5)]
    top = [min(v[k] for on, v in runs if on) for k in range(n + 1)]; foot = [max(v[k] for on, v in runs if not on) for k in range(n + 1)]
    gap = [(u, a, b) for u, a, b in zip(places, top, foot) if a > b]
    s = t.halo(120, 75, 110, P, .3, 80) + fill(closed([at(u, a) for u, a, _ in gap] + [at(u, b) for u, _, b in gap[::-1]]), t.fade(66, 0, 174, 0, (0, GOLD, .1), (.5, GOLD, .5), (1, GOLD, .1)))
    return t.done(s, t.line("".join(line([at(u, v) for u, v in zip(places, run)]) for _, run in runs), P, 2, .8, .4))
PICTURES["how-many-bits-fit"] = bits()

def feeds():      # a weak wave crosses a stretch of fibre with lifted atoms and leaves nine times as high, the same wave in step. The pump comes in by a second fibre and is used up on the way
    t = Tile("a-fibre-that-feeds-the-light"); y, lam, a, x1, x2, end = 68, 17, 4, 70, 194, 226
    size = lambda x: a * 9 ** (min(max(x - x1, 0), x2 - x1) / (x2 - x1))
    wave = sample(lambda x: (x, y - size(x) * math.sin(2 * pi * (x - end) / lam)), -1, end, 190)
    s = t.glass("M-1 24H241V112H-1Z", .6) + fill(f"M{x1} 24H{x2}V112H{x1}Z", GOLD, .1) + t.halo(206, y, 58, P, .6, 56)
    s += t.line(f"M-1 142C44 142 30 {y} {x1} {y}H{x2}", t.fade(x1, 0, x2, 0, (0, C, 1), (1, C, 0)), 7, .8, .35)
    s += "".join(t.particle(u, v, 5.2, GOLD) for u, v in ((80, 44), (92, 92), (110, 42), (124, 97), (142, 37), (156, 102), (172, 33)))
    return t.done(s, t.line(wave, P, 3), head(240, y, 0, 15))
PICTURES["a-fibre-that-feeds-the-light"] = feeds()

def aerial():      # an aerial half a wave long and the loops of field that leave it: strong to the sides, none along the wire. Field lines of a short shaken charge: sin^2(angle) times F(r) is the same all along a line
    t = Tile("how-a-wire-sends-radio"); X, Y, lam, level = 120, 75, 74, .6; k = 2 * pi / lam; late = k * 71 - pi / 2
    F = lambda r: math.sin(k * r - late) + math.cos(k * r - late) / (k * r)
    s, runs, r = t.halo(X, Y, 70, P, .4), [], 8      # from 8 on the innermost loop starts by itself, at about 10, and closes there in a point
    while r < 119:      # the stretches of r where a line of this level can be
        if abs(F(r)) >= level:
            a = r
            while r < 119 and F(r) * F(a) > 0 and abs(F(r)) >= level: r += .25
            runs.append((a, r - .25))
        r += .25
    for j, (a, b) in enumerate(runs):
        c, o = (P, C)[j % 2], (1, .85, .65)[min(j, 2)]
        half = [(q, q * math.sqrt(max(0, 1 - level / abs(F(q))))) for q in sample(lambda v: (a + b) / 2 - (b - a) / 2 * math.cos(v), 0, pi, 18)]      # how far out, and how high there
        for side in (1, -1):
            d = closed([(X + side * math.sqrt(q * q - h * h), Y - h) for q, h in half] + [(X + side * math.sqrt(q * q - h * h), Y + h) for q, h in half[::-1]])
            s += fill(d, c, .3 * o) + t.line(d, c, 3, o)
    s += "".join(t.arrow(X + side * 20, 140, X + side * 60, 140, "#fff", 2.4, .85, 10) for side in (-1, 1))      # the loops run outwards
    arm = f"M{X} {f(Y - lam / 4)}V{Y - 4}M{X} {Y + 4}V{f(Y + lam / 4)}"
    return t.done(s, t.halo(X, Y, 20, "var(--heart)", .6, 32), stroke(arm, STAGE, 9), stroke(arm, "#c3c9e6", 5.5))
PICTURES["how-a-wire-sends-radio"] = aerial()

def smith():      # the walk to the middle. Along the cable towards the source the dot goes clockwise round the middle, up to the circle through the middle; then a coil takes it clockwise along that circle
    t = Tile("how-to-use-a-smith-chart"); X, Y, size, echo_ = 120, 75, 71, .7
    at = lambda g: (X + size * g.real, Y - size * g.imag); chart = lambda z: at((z - 1) / (z + 1))
    circle = lambda r: oval(X + size * r / (1 + r), Y, size / (1 + r), size / (1 + r))      # one resistance
    s = t.halo(X, Y, 118, P, .3, 90) + fill(oval(X, Y, size, size), t.fade(0, Y - size, 0, Y + size, (0, LIT, 1), (1, "#0f1228", 1)))
    s += dim(f"M{X - size} {Y}H{X + size}" + circle(.3) + circle(3), 1.6, .5) + dim("".join(line(sample(lambda q: chart(complex(math.tan(q), v)), 0, 1.56, 26)) for v in (1, -1)), 1.6, .5) + dim(oval(X, Y, size, size), 3, 1)
    s += stroke(circle(1), C, 2.4, .85); start, meet = math.radians(75), -math.acos(echo_)      # on the circle of 1 the echo is cos(angle) long
    walk = sample(lambda q: at(echo_ * complex(math.cos(q), math.sin(q))), start, meet, 40)
    last = sample(lambda x: chart(complex(1, x)), -2 * math.sqrt(1 / (1 - echo_ ** 2) - 1), 0, 30)      # from the meeting place to no reactance
    s += t.halo(X, Y, 30, GOLD, .9) + t.line(walk, P, 3.8) + t.line(last, GOLD, 3.8)
    turn = walk[22]; q = start + (meet - start) * 22 / 40; s += head(turn[0] + 6 * math.sin(q), turn[1] + 6 * math.cos(q), math.atan2(math.cos(q), math.sin(q)), 14)
    return t.done(s, t.particle(*walk[0], 7, R), t.particle(X, Y, 6.5, GOLD))
PICTURES["how-to-use-a-smith-chart"] = smith()

def array():      # six aerials half a wave apart, each later than its neighbour on the left. Their round waves share one slanted front, and the beam leaves to the right at 30 degrees
    t = Tile("many-antennas-one-beam"); x0, y, gap, n, first, aim = 34, 109, 28, 6, 98, math.radians(30); lean, up = math.sin(aim), math.cos(aim)
    far_ = [first - k * gap * lean for k in range(n)]; touch = [(x0 + k * gap + q * lean, y - q * up) for k, q in enumerate(far_)]      # how far each wave has come, and where the front touches it
    (a, b), (c, d) = touch[0], touch[-1]; more = (241 - c) / lean; long_ = min(more, d / up); short = b / up
    s = fill(closed([(a, b), (a + short * lean, 0), (c + long_ * lean, d - long_ * up), (c, d)]), t.fade((a + c) / 2, (b + d) / 2, (a + c) / 2 + 80 * lean, (b + d) / 2 - 80 * up, (0, P, .6), (1, P, .12)))
    s += fill("M20 121H196L214 109H38Z", "#3a416c") + t.block("M20 121H196V139H20Z") + fill("M196 121L214 109V127L196 139Z", BODY) + dim("M20 121L38 109H214V127L196 139M196 121L214 109", 1.4, .6)
    for k, q in enumerate(far_):
        x = x0 + k * gap; s += t.line(sample(lambda v: (x + q * math.sin(v), y - q * math.cos(v)), math.radians(-18), math.radians(62), 16), C, 2, .6, 0)
    s += "".join(dim(f"M{x0 + k * gap} {y + 6}V{y}", 4, 1) + t.particle(x0 + k * gap, y, 4.6, C) for k in range(n))
    m, h = (a + c) / 2, (b + d) / 2
    return t.done(s, t.line([(a - 6, b - 6 * lean / up), (c + 6, d + 6 * lean / up)], P, 4), t.arrow(m + 5 * lean, h - 5 * up, m + 58 * lean, h - 58 * up, P, 4))
PICTURES["many-antennas-one-beam"] = array()
