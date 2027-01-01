"""The tiles of "Follow the ring". Each function draws one, with the formulas and directions of its lesson."""
import math
from tiles.kit import BODY, C, LIT, P, R, Tile, dim, f, fill, head, line, mix, pi, sample, stroke
PICTURES = {}

# ---- helpers of this path ----
def closed(pts): return line(pts) + "Z"
def oval(x, y, a, b): return f"M{f(x - a)} {f(y)}A{f(a)} {f(b)} 0 0 1 {f(x + a)} {f(y)}A{f(a)} {f(b)} 0 0 1 {f(x - a)} {f(y)}Z"
def disc(t, x, y, a, b, thick, o):      # a round mirror on a level axis, seen from its left: its left face has its middle at x, y. o: how solid it is
    side = f"M{f(x)} {f(y - b)}H{f(x + thick)}A{a} {b} 0 0 1 {f(x + thick)} {f(y + b)}H{f(x)}A{a} {b} 0 0 1 {f(x)} {f(y - b)}Z"
    s = fill(side, t.fade(0, y - b, 0, y + b, (0, "#69739f", 1), (.5, LIT, 1), (1, BODY, 1)), o) + dim(side, 1.4, .7)
    return s + fill(oval(x, y, a, b), t.fade(0, y - b, 0, y + b, (0, "#4a527f", 1), (1, BODY, 1)), o) + dim(oval(x, y, a, b), 1.8, .95)

def mirrors():      # five half waves between two mirrors that reflect 90%. All heights are to scale: in = out = sqrt(1 - R) / (1 + sqrt R) of the tall wave. When the colour fits, all three are the same sine at this moment
    t = Tile("light-between-two-mirrors"); a, b, y, thick, tall, keep = 60, 175, 75, 11, 54, .9      # a, b: the inner faces
    half = (b - a) / 5; small = tall * math.sqrt(1 - keep) / (1 + math.sqrt(keep))
    wave = lambda size, x1, x2, n: sample(lambda x: (x, y - size * math.sin(pi * (x - a) / half)), x1, x2, n)
    end = b + 2 * half      # the way out is drawn up to here, where the wave crosses the axis
    s = t.line(wave(small, b + thick, end, 30), P, 3) + head(end + 10, y, 0, 13) + disc(t, b, y, 8, 64, thick, .88)
    s += t.halo((a + b) / 2, y, 92, P, .55, 70) + t.halo(b, y, 20, P, .7, 40)
    s += fill(line(wave(tall, a, b, 70) + wave(-tall, a, b, 70)[::-1]) + "Z", P, .26) + stroke(line(wave(-tall, a, b, 70)), P, 1.8, .5) + t.line(wave(tall, a, b, 70), P, 3.4)
    s += disc(t, a - thick, y, 8, 64, thick, .88)
    return t.done(s, t.line(wave(small, -4, a - half, 34), P, 3), head(a - half + 10, y, 0, 13))
PICTURES["light-between-two-mirrors"] = mirrors()

def circles():      # a glass ball seen from a little above. Exactly nine waves go into one lap of its equator, so the wave closes on itself; its swing is drawn upright
    t = Tile("light-in-circles"); X, Y, r, a, b, tall, waves = 120, 75, 72, 68, 27, 14, 9
    rim = lambda q: (X + a * math.cos(q), Y + b * math.sin(q))      # q from 0 to pi is the nearer half
    wave = lambda q: (rim(q)[0], rim(q)[1] - tall * math.cos(waves * (q - pi / 2)))
    ball = oval(X, Y, r, r)
    s = t.halo(X, Y + 8, 118, P, .35, 72) + fill(ball, "#0c1230") + fill(ball, t.spread(94, 44, 114, (0, C, .34), (.5, C, .12), (1, C, .34)))
    for start, stop, w, o, tint in ((pi, 2 * pi, 2.4, .5, .1), (0, pi, 3.5, 1, .3)):      # the further half first
        s += fill(line(sample(wave, start, stop, 72) + sample(rim, stop, start, 24)) + "Z", P, tint) + stroke(line(sample(rim, start, stop, 24)), P, 1.4, .45 * o)
        s += t.line(sample(wave, start, stop, 72), P, w, o)
    shine = sample(lambda q: (X + 61 * math.cos(q), Y + 61 * math.sin(q)), math.radians(215), math.radians(250), 12)
    return t.done(s, stroke(ball, C, 2, .85), stroke(line(shine), "var(--shine)", 3, .5))
PICTURES["light-in-circles"] = circles()

def fibre():      # the best gap: all the light of the ring's own colour leaves the fibre, so its far end is dark. Below the ball the light runs to the right, so it goes round anticlockwise
    t = Tile("getting-light-into-a-ring"); X, Y, r, level = 158, 32, 85, 137; lap = r - 9
    thick = lambda x: 3.2 + 7 * (1 - math.exp(-((x - X) / 62) ** 2))      # half the fibre: drawn out thin beside the ball
    edge = lambda side: sample(lambda x: (x, level + side * thick(x)), -4, 244, 31)
    ball = oval(X, Y, r, r)
    s = stroke(ball, P, 20, .1) + stroke(ball, P, 10, .16)      # the field that reaches out of the glass
    s += fill(ball, "#0c1230") + fill(ball, t.spread(X - 28, Y - 8, 120, (0, C, .07), (.6, C, .14), (1, C, .36))) + stroke(ball, C, 1.8, .85)
    glass = closed(edge(-1) + edge(1)[::-1])
    s += fill(glass, t.fade(0, level - 10, 0, level + 10, (0, C, .4), (1, C, .1))) + stroke(line(edge(-1)), C, 1.6, .75) + stroke(line(edge(1)), C, 1.6, .5)
    s += t.line(f"M-4 {level}H{X + 26}", t.fade(X - 24, 0, X + 24, 0, (0, P, 1), (1, P, 0)), 4.4, 1, 0) + stroke(f"M-4 {level}H{X - 22}", "var(--core)", 1.8, .85)
    s += t.halo(X, (Y + r + level) / 2 - 2, 46, P, 1, 19) + t.line(oval(X, Y, lap, lap), P, 6)
    for q in (math.radians(168), math.radians(38)):      # q: clockwise from the right; the light moves towards smaller q
        x, y = X + lap * math.cos(q), Y + lap * math.sin(q); u, v = math.sin(q), -math.cos(q)
        s += head(x + 11 * u, y + 11 * v, math.atan2(v, u), 22, "#fff")
    return t.done(s, head(62, level, 0, 17, "#fff"))
PICTURES["getting-light-into-a-ring"] = fibre()

def airy(x):      # from its power series, as in the lesson's figure.js
    u = a = 1.0; v = b = x
    for n in range(1, 40):
        a *= x ** 3 / ((3 * n - 1) * 3 * n); b *= x ** 3 / (3 * n * (3 * n + 1)); u += a; v += b
    return .3550280538878172 * u - .2588194037928068 * v

def belt():      # left: the ball (radius 50 um) with the belt round its equator, seen from 20 degrees above. Right: its rim cut through and enlarged, as in figure 1 of the lesson. The simplest belt, by the lesson's formulas and to scale in both: 5 um high, 1.5 um deep, brightest 1 um under the surface, and dark deeper in
    t = Tile("the-belt-of-light"); X, Y, r, W, win, um, edge = 56, 75, 48, 180, 54, 10, 196      # W, win: the middle and the radius of the enlarged view; um: one micrometre there; edge: the surface of the ball there
    lap, low = .98 * r, .98 * r * math.sin(math.radians(20)); ring = lambda q: (X + lap * math.cos(q), Y + low * math.sin(q))      # q from 0 to pi is the nearer half
    ball = oval(X, Y, r, r); shine = sample(lambda q: (X + 40 * math.cos(q), Y + 40 * math.sin(q)), math.radians(215), math.radians(250), 10)
    s = t.halo(X, Y + 6, 84, P, .35, 62) + fill(ball, "#0c1230") + fill(ball, t.spread(38, 54, 78, (0, C, .34), (.5, C, .12), (1, C, .34)))
    s += t.line(sample(ring, pi, 2 * pi, 30), P, 4.6, .35, .3) + stroke(ball, C, 2, .85) + stroke(line(shine), "var(--shine)", 2.6, .5) + t.line(sample(ring, 0, pi, 30), P, 4.6) + head(X + 9, Y + low, 0, 17, "#fff")
    spot, small = X + r - (edge - W) / um * r / 50, win / um * r / 50      # the same view, at its true size on the ball
    lean = math.asin((win - small) / (W - spot)); touch = lambda x, q, side: (x - q * math.sin(lean), Y - side * q * math.cos(lean))
    s += "".join(dim([touch(spot, small, side), touch(W, win, side)], 1.6, .7) for side in (1, -1)) + stroke(oval(spot, Y, small, small), "#fff", 1.8, .9)
    field = lambda d: airy((max(d, 0) + .235) / .92 - 2.338) * math.exp(min(d, 0) / .235)      # d: depth under the surface, um
    depths = sample(lambda d: (d, field(d) ** 2), -.4, 4.4, 96); top = max(v for _, v in depths)
    bend = lambda x, h: (x - h * h / (100 * um), Y - h)      # the surface curves away with a radius of 50 um
    def lump(level):      # where the light is stronger than `level` of its peak; up and down it falls as exp(-283 (height / 50 um)^2)
        half = [(edge - um * d, um * 50 * math.sqrt(math.log(v / top / level) / 283)) for d, v in depths if v > level * top]
        return closed([bend(x, h) for x, h in half] + [bend(x, -h) for x, h in half[::-1]])
    rim = sample(lambda h: bend(edge, h), win, -win, 24); glass = closed([(W - win, Y - win), *rim, (W - win, Y + win)]); view = oval(W, Y, win, win)
    cut = fill(view, "var(--air)") + fill(glass, "#0c1230") + fill(glass, t.fade(W - win, 0, edge, 0, (0, C, .1), (1, C, .26)))
    cut += "".join(fill(lump(level), P, o) for level, o in ((.05, .1), (.12, .14), (.25, .2), (.4, .3), (.55, .4), (.7, .5))) + fill(lump(.84), "var(--heart)", .85) + stroke(line(rim), C, 2.6, .95)
    return t.done(s, t.clip(view, cut), dim(view, 2.6, .95))
PICTURES["the-belt-of-light"] = belt()

def speck():      # above: the rim of a large ball, light that stands still in it, and a speck at a crest. Below: the light left in the fibre, by the lesson's formula for a speck of 80 nm; frequency grows to the right, so the dip that moved (red, like the speck) is the left one
    t = Tile("a-ring-that-feels-a-speck"); X, Y, r, mid, step, tall = 120, -78, 150, 132, 2 * pi / 24, 14
    at = lambda q, far: (X + far * math.sin(q), Y + far * math.cos(q))      # q: from straight down, to the right
    wide = math.asin(120 / r); rim = sample(lambda q: at(q, r), -wide, wide, 40)
    s = fill(line([(0, 0), *rim, (240, 0)]) + "Z", t.spread(X, Y, r, (.5, C, .05), (.85, C, .14), (1, C, .36))) + stroke(line(rim), C, 2, .9)
    swing = lambda q: tall * math.cos(pi * (q / step + 1)); end = 3.5 * step      # the wave at one moment, with a crest at the speck (q = -step) and a node at each end
    reach = lambda side: sample(lambda q: at(q, mid + side * abs(swing(q))), -end, end, 84)      # how far it swings, as the faint outline in figure 1 of the lesson
    s += "".join(t.halo(*at(k * step, mid), 27, P, .8 if k == -1 else .3) for k in range(-3, 4))      # the light at the speck is the strongest to the eye
    s += fill(closed(reach(1) + reach(-1)[::-1]), P, .16) + stroke(line(reach(1)) + line(reach(-1)), P, 1.5, .45) + t.line(sample(lambda q: at(q, mid + swing(q)), -end, end, 98), P, 3.4)
    sx, sy = at(-step, r + 10)
    s += t.particle(sx, sy, 10, R)
    size, width, scale = 80, 193.4 / 100, 12      # nm, MHz, and units of the tile for each MHz
    split, more = 2.03 * (size / 50) ** 3, .0074 * (size / 50) ** 6; own = sx + scale * split      # `own`: the colour of the ring without a speck
    def left(d):      # as in figure.js
        out, off = 1, 0
        for w, place in ((width, 0), (width + more, -split)):
            h, e = w / 2, d - place; out -= width / 4 * h / (h * h + e * e); off += width / 4 * e / (h * h + e * e)
        return out * out + off * off
    curve = sample(lambda x: (x, 150 - 50 * left((x - own) / scale)), 0, 240, 150)
    paint = t.fade(sx, 0, own, 0, (0, R, 1), (.35, R, 1), (.65, P, 1), (1, P, 1))
    s += fill(line([(0, 150), *curve, (240, 150)]) + "Z", paint, .2)
    return t.done(s, t.line(curve, paint, 3.2))
PICTURES["a-ring-that-feels-a-speck"] = speck()

def warm():      # y = 1 / (1 + (x - p y)^2) for no warming (at the back), p = 3 and p = 6 (in front), swept to longer waves, which are to the right: a long lean, then a sudden drop. The redder, the warmer: the warming is p y
    t = Tile("a-ring-that-warms-itself"); s = t.halo(130, 100, 130, P, .35, 70)
    def sweep(p):      # with y = sin² q the whole curve is x = p sin² q - cot q; where it folds back the ring lets go
        out, top = [], -99
        for q in sample(lambda v: v, .06, pi - .06, 130):
            y = math.sin(q) ** 2; x = p * y - math.cos(q) / math.sin(q)
            if x <= top: continue
            if out and out[-1][1] - y > .3: out.append((top, y))      # straight down
            out.append((x, y)); top = x
        return out
    for p, base, high, w in ((0, 110, 80, 2.4), (3, 125, 86, 2.6), (6, 140, 92, 3.5)):
        pts = [(66 + 15 * x, base - high * y) for x, y in sweep(p) if -5 < x < 12.1]      # -5 and 12.1: all three run off both edges
        hot = f"color-mix(in srgb,{R} {15 * p}%,{P})"; top = base - high
        s += fill(line([(pts[0][0], base), *pts, (pts[-1][0], base)]) + "Z", t.fade(0, top, 0, base, (0, mix(hot, 62), 1), (1, mix(P, 13), 1)))
        s += dim(f"M-4 {base}H244", 1.4, .5) + t.line(pts, t.fade(0, top, 0, base, (0, hot, 1), (.9, P, 1)), w, 1 if p == 6 else .8, .85 if p == 6 else .4)
    return t.done(s)
PICTURES["a-ring-that-warms-itself"] = warm()

def comb():      # one colour (the path's) runs into a ring on a chip; what comes out has the same colour in the middle and new ones at even steps, in pairs: lower in frequency (redder) to the left, higher (more violet) to the right, as in the lesson's figure. The tints are far too strong and the heights a sketch
    t = Tile("a-ruler-made-of-light"); X, Y, a, b, level, pump, step = 60, 92, 45, 21, 128, 176, 18
    tints = {-3: R, -2: "#ffb45e", -1: "#86dc8a", 0: P, 1: "#7d8dff", 2: "#9a74ff", 3: "#bb5cff"}
    s = fill("M-4 142L22 56H218L244 142V154H-4Z", t.fade(0, 56, 0, 150, (0, "#10132a", 1), (1, "#20264a", 1))) + dim("M-4 142L22 56H218L244 142", 1.2, .4)
    s += stroke(oval(X, Y + 6, a, b), "#05060f", 14, .8) + stroke(oval(X, Y, a, b), mix(C, 30), 13) + stroke(oval(X, Y, a + 6.5, b + 6.5), C, 1.4, .6) + stroke(oval(X, Y, a - 6.5, b - 6.5), C, 1.4, .6)
    s += stroke(f"M-4 {level}H114", mix(C, 26), 9) + t.halo(X, (Y + b + level) / 2, 30, P, .9, 11)
    s += t.line(f"M-4 {level}H{X}", P, 3.6) + t.line(f"M{X} {level}H113", P, 3, .8, 0) + head(36, level, 0, 15, P)
    s += t.halo(X, Y, 62, P, .5, 34) + t.line(oval(X, Y, a, b), P, 3.6)
    for m, side in ((-3, 1), (3, -1)): s += stroke(oval(X, Y, a + 4.2 * side, b + 4.2 * side) + f"M{X + 14} {f(level - 3 * side)}H112", tints[m], 1.5, .8)      # the new colours are made in the ring, go round in it and leave with the rest
    s += t.halo(pump, level + 1, 74, P, .6, 12) + dim(f"M114 {level}H238", 2, .8)
    for m in (-3, 3, -2, 2, -1, 1, 0):
        high = 106 if m == 0 else 106 * .78 * math.exp(-abs(m) / 4.5)
        s += t.line(f"M{pump + m * step} {level - 2}V{f(level - high)}", tints[m], 5 if m else 6)
    return t.done(s)
PICTURES["a-ruler-made-of-light"] = comb()
