"""The tiles of "Follow the spin". Each function draws one, with the formulas of its lesson.
In all of them P is the spin (or the current) that the lesson follows, and C the second light: a field, the way a tip goes, the other answer."""
import math
from tiles.kit import BODY, BUTT, C, I, LIT, P, R, STAGE, Tile, dim, f, fill, head, line, mix, pi, sample, stroke
PICTURES = {}

# ---- shared by these tiles ----
def camera(X, Y, size, yaw, pitch):
    """The view of the lessons' figures, without perspective. A place is (x to the right, y away from us, z up).
    Gives at(v), its place on the tile, and near(v), which is above 0 when v points towards us."""
    ca, sa, ce, se = math.cos(yaw), math.sin(yaw), math.cos(pitch), math.sin(pitch)
    deep = lambda v: v[1] * ca - v[0] * sa
    return (lambda v: (X + size * (v[0] * ca + v[1] * sa), Y - size * (v[2] * ce + deep(v) * se))), (lambda v: v[2] * se - deep(v) * ce)
def solid(at, near, half, paint, turn=lambda v: v, mid=(0, 0, 0)):
    """A box with half sizes `half` round `mid`, then turned. paint(axis, n): the colour of a face, from its axis on the box and the way n it faces in the room."""
    out = ""
    for ax in range(3):
        u, v = [k for k in range(3) if k != ax]
        for sg in (1, -1):
            n = turn(tuple(sg if k == ax else 0 for k in range(3)))
            if near(n) < .01: continue
            pts = []
            for p, q in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
                c = list(mid); c[ax] += sg * half[ax]; c[u] += p * half[u]; c[v] += q * half[v]; pts.append(at(turn(tuple(c))))
            out += f'<path d="{line(pts)}Z" fill="{paint(ax, n)}" stroke="{STAGE}" stroke-width="1.2" stroke-linejoin="round"/>'
    return out
def bent(t, pts, c, w, h, o=1, core=.85):      # a glowing arrow along a curve; its head takes the last quarter of the points
    k = max(1, len(pts) // 4); (x1, y1), (x2, y2) = pts[-1 - k], pts[-1]
    return t.line(pts[:-k], c, w, o, core) + head(x2, y2, math.atan2(y2 - y1, x2 - x1), h, c, o)

def loop():      # a loop of current and its own field (Biot and Savart, as in the figure): up inside, down outside. Anticlockwise seen from above, so the near side runs to the right
    t = Tile("a-current-is-a-magnet"); at, _ = camera(120, 78, 47, 0, .4)
    turns = [math.cos(2 * pi * (k + .5) / 60) for k in range(60)]
    def way(r, z):      # the direction of the field, r from the axis and z above the loop
        a = b = 0.0
        for c in turns:
            w = (r * r + 1 - 2 * r * c + z * z) ** -1.5; a += c * z * w; b += (1 - r * c) * w
        n = math.hypot(a, b); return a / n, b / n
    def trace(r):      # one line: from the far crossing, below the loop, up through it at r, and over
        z, h, up = 0.0, .03, [(r, 0.0)]
        for _ in range(500):
            a, b = way(r, z); a, b = way(r + a * h / 2, z + b * h / 2); r += a * h; z += b * h; up.append((r, z))
            if z <= 0 or r > 2.65: break
        up = up[:-1:5] + up[-1:]
        return [(r, -z) for r, z in up[::-1]] + up[1:]
    place = lambda pts, q: [at((r * math.cos(q), r * math.sin(q), z)) for r, z in pts]
    near_, far_ = trace(.75), trace(.5)
    def petal(deg, o):
        pts = place(near_, math.radians(deg)); x, y = pts[-1]
        return t.line(pts, C, 2.2, o, 0) + head(x, y + 6, pi / 2, 11, C, o)
    ring = lambda a, b: [at((math.cos(math.radians(q)), math.sin(math.radians(q)), 0)) for q in range(a, b + 1, 6)]
    s = t.halo(120, 78, 80, P, .4, 40) + petal(50, .35) + petal(130, .35) + t.line(ring(0, 180), P, 4.5, .6, .4)
    s += "".join(t.line(place(far_, q), C, 2, .4, 0) for q in (0, pi)) + petal(0, .85) + petal(180, .85) + t.arrow(120, 143, 120, 7, C, 3.4, 1, 15)
    outside = []      # the two petals towards us: the inner part passes behind the near wire, the rest in front of it
    for deg in (230, 310):
        q = math.radians(deg); inner = [k for k, (r, _z) in enumerate(near_) if r < 1]; a, b = inner[0], inner[-1]
        s += t.line(place(near_[a:b + 1], q), C, 2.2, .75, 0)
        x, y = place(near_[-1:], q)[0]
        outside.append(t.line(place(near_[:a + 1], q), C, 2.2, .75, 0) + t.line(place(near_[b:], q), C, 2.2, .75, 0) + head(x, y + 6, pi / 2, 11, C, .85))
    s += t.line(ring(180, 360), P, 7)
    (x1, y1), (x2, y2) = ring(294, 306)[::2]
    return t.done(s, *outside, head(x2 + 4, y2 - 1, math.atan2(y2 - y1, x2 - x1), 21, "#fff"))
PICTURES["a-current-is-a-magnet"] = loop()

def turned():      # a bar magnet on a table seen at a slant, in an even field to the right: equal and opposite pushes on its ends, so it turns (the pale fans) and stays where it is
    t = Tile("turned-or-pulled"); at, near = camera(120, 80.5, 1, 0, .669); lean, L = math.radians(55), 78
    c, d = math.cos(lean), math.sin(lean); turn = lambda v: (v[0] * c - v[1] * d, v[0] * d + v[1] * c, v[2])
    s = "".join(dim(f"M-4 {y}H222", 2, .4) + head(233, y, 0, 11, I, .55) for y in (9, 53, 97, 141))      # evenly spaced: the same field everywhere
    for half in (0, pi):
        arc = [at((L * math.cos(q + half), L * math.sin(q + half), 0)) for q in sample(lambda q: q, lean, .06, 20)]
        s += fill(line([at((0, 0, 0)), *arc]) + "Z", P, .17) + bent(t, arc, P, 2, 11, .6, 0)
    tone = lambda colour: lambda ax, n: mix(colour, 80 if n[2] > .5 else 46)
    s += solid(at, near, (L / 2, 13, 7), tone(R), turn, (L / 2, 0, 7)) + solid(at, near, (L / 2, 13, 7), tone(C), turn, (-L / 2, 0, 7))
    for sg in (1, -1):
        x, y = at(turn((sg * L, 0, 7))); s += t.halo(x, y, 20, P, .5) + t.arrow(x, y, x + sg * 64, y, P, 4.2, 1, 16)
    return t.done(s)
PICTURES["turned-or-pulled"] = turned()

def two_answers():      # Stern and Gerlach: a pointed pole over a hollow one, seen at a slant. In the magnet the paths bend as time squared, then run straight: two spots, and only a dim stain where a smear was expected
    t = Tile("spin-has-two-answers"); x1, x2, wall = 50, 112, 208
    at = lambda x, w, y: (x - .45 * w, 75 + y - .3 * w)      # x: along the beam, w: away from us, y: down
    top = [(-27, -58), (27, -58), (27, -30), (0, -13), (-27, -30)]
    foot = [(-30, 58), (-30, 9), (-20, 9), (-12, 20), (0, 25), (12, 20), (20, 9), (30, 9), (30, 58)]
    side = lambda a, b, share: fill(line([at(x1, *a), at(x1, *b), at(x2, *b), at(x2, *a)]) + "Z", mix(I, share)) + dim([at(x1, *b), at(x2, *b)], 1.2, .5)
    end = lambda shape: t.block([at(x1, *q) for q in shape + shape[:1]], 1.8)
    s = side(top[0], top[1], 42) + side(top[4], top[3], 14) + side(top[0], top[4], 25) + end(top)
    s += side(foot[7], foot[6], 42) + side(foot[6], foot[5], 26) + side(foot[5], foot[4], 34)
    s += side(foot[1], foot[2], 42) + side(foot[0], foot[1], 25) + end(foot)      # nothing of the magnet stands between us and the beam
    plate = line([at(wall, w, y) for w, y in ((-38, -58), (-38, 58), (38, 58), (38, -58))]) + "Z"
    s += fill(plate, t.fade(190, 0, 226, 0, (0, "#0e1126", 1), (1, "#1d2242", 1))) + dim(plate, 1.5, .6)
    bend, long_ = 9, x2 - x1
    drop = lambda x: bend * ((x - x1) / long_) ** 2 if x < x2 else bend + 2 * bend / long_ * (x - x2)
    far = drop(wall); disc = lambda y, r: line([at(wall, r * math.cos(q), y + r * math.sin(q)) for q in sample(lambda q: q, 0, 2 * pi, 24)]) + "Z"
    pill = [(8 * math.cos(q), (far if math.sin(q) > 0 else -far) + 8 * math.sin(q)) for q in sample(lambda q: q, .01, 2 * pi - .01, 25)]
    s += fill(line([at(wall, *q) for q in pill]) + "Z", I, .2)
    s += t.line("M-6 75H50", P, 4) + t.particle(20, 75, 7)
    for sg, colour in ((-1, P), (1, C)):
        pts = [(x, 75 + sg * drop(x)) for x in sample(lambda x: x, x1, x2, 16)] + [(wall, 75 + sg * far)]
        paint = P if sg < 0 else t.fade(x1, 0, x2, 0, (0, P, 1), (1, C, 1))
        s += t.line(pts, paint, 3.4) + t.halo(wall, 75 + sg * far, 28, colour, .95) + fill(disc(sg * far, 10), colour) + fill(disc(sg * far, 5.5), "var(--shine)", .9)
    return t.done(s)
PICTURES["spin-has-two-answers"] = two_answers()

def name_():      # an electron whose spin leans, and the label tied to it: a ket with the same arrow written inside. The thing glows, its name is only printed
    t = Tile("a-name-for-a-state"); lean = math.radians(40); u, v = math.sin(lean), -math.cos(lean)
    X, Y, x, y = 50, 86, 178, 75      # the middle of the electron, and of the arrow on the label
    s = t.halo(X, Y, 62, P, .35) + t.block("M112 62L134 34H232V116H134L112 88Z", 2) + f'<circle cx="124" cy="75" r="4" fill="{STAGE}"/>'
    s += dim("M124 75C110 104 86 112 60 95", 2, .95)      # the string
    s += stroke("M150 48V102M207 48L221 75L207 102", "#dfe4ff", 5)
    s += stroke(line([(x - 25 * u, y - 25 * v), (x + 17 * u, y + 17 * v)]), P, 4.5) + head(x + 30 * u, y + 30 * v, lean - pi / 2, 15, P)
    return t.done(s, t.arrow(X - 28 * u, Y - 28 * v, X + 60 * u, Y + 60 * v, P, 5, 1, 19), t.particle(X, Y, 12))
PICTURES["a-name-for-a-state"] = name_()

def round_():      # an electron's spin, 42 degrees from the field, seen from a little above. Anticlockwise from above, as in the figure: the tip goes sideways along the ring (C) and keeps its tilt
    t = Tile("why-a-spin-goes-round"); at, _ = camera(120, 134, 118, 0, .347); tilt = math.radians(42)
    tip = lambda deg: at((math.sin(tilt) * math.cos(math.radians(deg)), math.sin(tilt) * math.sin(math.radians(deg)), math.cos(tilt)))
    now, before = -50, -150; foot = at((0, 0, 0)); x, y = tip(now); x0 = tip(before)[0]
    s = "".join(dim(f"M{u} 138V24", 2, .35) + head(u, 13, -pi / 2, 12, I, .45) for u in (20, 220))      # the field, the same on every side
    ring = [tip(q) for q in range(0, 361, 8)]; s += fill(ring, P, .1) + t.line(ring, C, 2, .4, 0)
    s += dim(f"M120 146V16", 2.6, .75) + head(120, 4, -pi / 2, 14, I, .9)
    s += fill([foot] + [tip(q) for q in range(180, 361, 9)], t.fade(0, 134, 0, 50, (0, P, .05), (1, P, .22)))
    past = [tip(q) for q in range(before, now + 1, 5)]
    s += fill([foot] + past, t.fade(x0, 0, x, 0, (0, P, 0), (1, P, .6))) + t.line(past, t.fade(x0, 0, x, 0, (0, C, 0), (1, C, 1)), 3.4, 1, 0)
    u, v = tip(now + 1); n = math.hypot(u - x, v - y); u, v = (u - x) / n, (v - y) / n      # straight along the ring: the way the push sends the tip
    s += t.arrow(x, y, x + 44 * u, y + 44 * v, C, 3.6, 1, 15) + t.arrow(*foot, x, y, P, 6, 1, 21)
    return t.done(s, t.particle(*foot, 9))
PICTURES["why-a-spin-goes-round"] = round_()

def twice():      # the lesson's box and its two quarter turns, about the upright line (C) and about the line to the right (R). Above: C then R. Below: R then C. Each end is worked out
    t = Tile("turn-it-twice"); swing = lambda v: (-v[1], v[0], v[2]); tip = lambda v: (v[0], -v[2], v[1])
    colours = ("var(--face)", I, P)
    def box(X, Y, turn): return t.halo(X, Y, 46, P, .3) + solid(*camera(X, Y, 23, .5, .4), (1.25, .8, .45), lambda ax, n: mix(colours[ax], 88 if n[2] > .5 else 72 if n[1] < -.5 else 46), turn)
    def sign(X, Y, upright):      # the circle of a turn, its line, and the quarter that is made, on the side towards us
        at, _ = camera(X, Y, 20, .5, .4)
        if upright: circle, axis, a, c = lambda q: at((math.cos(q), math.sin(q), 0)), (0, 0, 1.3), .5 - 3 * pi / 4, C
        else: circle, axis, a, c = lambda q: at((0, math.cos(q), math.sin(q))), (1.2, 0, 0), math.radians(154) - pi / 4, R
        return dim([at(tuple(-k for k in axis)), at(axis)], 1.6, .7) + dim(sample(circle, 0, 2 * pi, 28), 1.6, .5) + bent(t, sample(circle, a, a + pi / 2, 16), c, 3.2, 12)
    s = "".join(stroke(f"M38 75C66 75 62 {y} 92 {y}H198", I, 28, .1) for y in (38, 112))      # one start, two ways
    s += sign(99, 38, True) + sign(144, 38, False) + sign(99, 112, False) + sign(144, 112, True)
    return t.done(s, box(38, 75, lambda v: v), box(200, 38, lambda v: tip(swing(v))), box(200, 112, lambda v: swing(tip(v))))
PICTURES["turn-it-twice"] = twice()

def pair():      # one source, two equal particles that carry no arrow of their own, and far apart two plates, both the same way up: one answers up, the other down. The particles have just arrived: there is no answer before that
    t = Tile("two-spins-one-answer")
    s = fill("M56 124H184L230 142H10Z", t.fade(0, 124, 0, 142, (0, "#10132a", 1), (1, "#1d2242", 1)))
    for flip, colour in ((0, P), (1, C)):
        X = lambda x: 240 - x if flip else x
        plate = f"M{X(10)} 8L{X(56)} 26V124L{X(10)} 142Z"
        s += fill(plate, t.fade(X(10), 0, X(56), 0, (0, LIT, 1), (1, BODY, 1))) + dim(plate, 1.8, .75)
        s += t.halo(X(33), 75, 34, colour, .6, 58) + (t.arrow(X(33), 45, X(33), 112, colour, 6, 1, 23) if flip else t.arrow(X(33), 105, X(33), 38, colour, 6, 1, 23))
        s += t.line([(X(120), 75), (X(66), 75)], t.fade(X(120), 0, X(66), 0, (0, P, .3), (1, P, 1)), 3.5, .8, 0) + t.particle(X(62), 75, 8.5)
    return t.done(s, t.halo(120, 75, 30, P, .8), t.block("M120 61L134 75L120 89L106 75Z", 2))
PICTURES["two-spins-one-answer"] = pair()

def qubit():      # the ball of directions: the arrow, the way it was turned down from the top (a turn about a level line), its height on the axis, and the only two answers, a lamp at each end
    t = Tile("the-quantum-bit"); X, Y, size = 120, 75, 65; at, _ = camera(X, Y, size, 0, .347); lean, east = math.radians(58), math.radians(-22)
    there = lambda q: at((math.sin(q) * math.cos(east), math.sin(q) * math.sin(east), math.cos(q)))
    x, y = there(lean); level = at((0, 0, math.cos(lean)))[1]; north, south = at((0, 0, 1)), at((0, 0, -1))
    belt = lambda a, b: [at((math.cos(math.radians(q)), math.sin(math.radians(q)), 0)) for q in range(a, b + 1, 9)]
    s = t.halo(X, Y, 118, P, .3) + dim(belt(0, 180), 1.6, .4) + t.ball(*south, 6.5) + dim([south, north], 2, .6)
    s += f'<circle cx="{X}" cy="{Y}" r="{size}" fill="{t.spread(X, Y, size, (0, P, .04), (.7, P, .1), (1, P, .42))}" stroke="{P}" stroke-width="1.8" stroke-opacity=".75"/>'
    s += f'<ellipse cx="92" cy="38" rx="17" ry="8" transform="rotate(-38 92 38)" fill="{t.shade((0, "var(--shine)", .4), (1, "var(--shine)", 0))}"/>'      # a shine on the glass
    s += fill([(X, Y), (x, y), (X, level)], P, .14) + stroke(f"M{X} {Y}V{f(level)}", P, 9, .5, BUTT) + stroke(f"M{f(x)} {f(y)}L{X} {f(level)}", I, 2, .8, ' stroke-dasharray="1 6"')
    s += t.line(sample(there, 0, lean, 18), t.fade(X, 0, x, 0, (0, C, .1), (1, C, 1)), 3, .9, 0)
    s += dim(belt(180, 360), 2.2, .7) + t.ball(*north, 6.5) + t.arrow(X, Y, x, y, P, 5.6, 1, 20)
    return t.done(s, t.particle(X, Y, 5))
PICTURES["the-quantum-bit"] = qubit()
