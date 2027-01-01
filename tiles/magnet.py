"""The tiles of "Follow the magnet". Each function draws one, with the formulas and directions of its lesson.
A magnet is red at its north end and blue at its south end, as in the lessons' figures (parts.js), but dim: it gives no light."""
import math
from tiles.kit import BODY, C, GOLD, I, LIT, P, R, Tile, dim, f, fill, head, line, mix, pi, sample, stops, stroke
PICTURES = {}

# ---- helpers of this path ----
def closed(pts): return line(pts) + "Z"
def front(x, y, a, b): return f"M{f(x - a)} {f(y)}A{f(a)} {f(b)} 0 0 0 {f(x + a)} {f(y)}"      # the nearer half of a level ring seen from above, left to right
def back(x, y, a, b): return f"M{f(x - a)} {f(y)}A{f(a)} {f(b)} 0 0 1 {f(x + a)} {f(y)}"       # its further half
def oval(x, y, a, b): return back(x, y, a, b) + f"A{f(a)} {f(b)} 0 0 1 {f(x - a)} {f(y)}Z"
def drum(x, r, b, top, low):      # the side of an upright round bar, from the level `top` to the level `low`
    return front(x, top, r, b) + f"V{f(low)}A{f(r)} {f(b)} 0 0 1 {f(x - r)} {f(low)}Z"
def magnet(t, x, y, r, half, upper, lower, flat=.26):      # an upright round magnet with its middle at x, y
    b, s = flat * r, ""
    for c, top, low in ((upper, y - half, y), (lower, y, y + half)):
        s += fill(drum(x, r, b, top, low), t.fade(x - r, 0, x + r, 0, (0, mix(c, 45), 1), (.3, mix(c, 82), 1), (1, mix(c, 28), 1)))
    lid = oval(x, y - half, r, b)
    return s + fill(lid, mix(upper, 66)) + stroke(lid, "#fff", 1.2, .35)
def bend(t, pts, c, w, h, paint=None):      # a glowing curved arrow along pts
    tip, before = pts[-1], next(q for q in reversed(pts) if math.dist(q, pts[-1]) > .75 * h)
    return t.line([q for q in pts if math.dist(q, tip) > .75 * h], paint or c, w) + head(*tip, math.atan2(tip[1] - before[1], tip[0] - before[0]), h, c)
def trace(B, x, y, step, stop, most=900):      # a field line from x, y on, until stop(x, y)
    out = [(x, y)]
    for _ in range(most):
        u, v = B(x, y); n = math.hypot(u, v); u, v = B(x + step / 2 * u / n, y + step / 2 * v / n); n = math.hypot(u, v)
        x += step * u / n; y += step * v / n; out.append((x, y))
        if stop(x, y): break
    return out

def slow():      # one moment after both were let go: in plastic the magnet is nearly out, in copper two currents hold it. North is down, so the front of the current runs right below it and left above it. Brightness: z / (a² + z²)^(5/2)
    t = Tile("a-magnet-that-falls-slowly"); flat = .26
    def pipe(x, r, wall, top, c, o):      # whole and see-through: a pipe that is cut open would hardly brake
        far = r + wall
        s = fill(back(x, top, far, flat * far) + f"V150H{f(x - far)}Z", t.fade(x - far, 0, x + far, 0, (0, c, .6 * o), (.25, c, .22 * o), (.55, c, .1 * o), (1, c, .5 * o)))
        s += "".join(fill(f"M{f(u)} {top}h{wall}V150h{-wall}Z", t.fade(0, top, 0, 150, (0, c, .95 * o), (1, c, .55 * o))) for u in (x - far, x + r))
        return s + stroke(oval(x, top, r + wall / 2, flat * (r + wall / 2)), c, .7 * wall, o)
    x, y, r, half = 62, 122, 30, 19      # the plastic pipe: the same bore and the same magnet, so that only the stuff of the pipe differs
    s = pipe(x, r, 6, 20, I, .6) + t.trail(x, 36, x, y - half, I, 16, .5) + magnet(t, x, y, 20, half, C, R)
    x, y = 178, 70
    a = r + 3; b = flat * a; copper = mix(P, 58); push = lambda z: abs(z) / (a * a + z * z) ** 2.5
    rings = [(z, way, min(1, push(z) / push(35))) for z, way in ((-35, -1), (35, 1), (53, 1))]
    s += pipe(x, r, 6, 20, copper, 1) + t.halo(x, y, 54, P, .35)
    s += "".join(t.line(back(x, y + z, a, b), P, 2, .6 * o, 0) for z, _, o in rings) + magnet(t, x, y, 20, half, C, R)
    for z, way, o in rings:
        s += t.line(front(x, y + z, a, b), P, 3.4, o) + head(x + 9 * way, y + z + b, 0 if way > 0 else pi, 14, P, o)
    return t.done(s)
PICTURES["a-magnet-that-falls-slowly"] = slow()

def turns():      # an electron over a north pole, the field up: a true circle seen at a slant, gone round anticlockwise as seen from above. The older places lie at even distances: the speed stays the same. Blue: the force, to the middle
    t = Tile("a-force-that-only-turns"); X, slant, floor, level, r = 120, .42, 100, 62, 74
    at = lambda q, far=r, y=level: (X + far * math.cos(q), y - slant * far * math.sin(q))      # q: anticlockwise from the right, seen from above
    def up(q):      # one arrow of the field, from the pole upwards
        x, y = at(math.radians(q), 88, floor); return dim([(x, y), (x, y - 53)], 3.4, .7) + head(x, y - 62, -pi / 2, 13, I, .85)
    s = fill(drum(X, 104, 104 * slant, floor, floor + 6), t.fade(16, 0, 224, 0, (0, BODY, 1), (.3, "#4a527f", 1), (1, BODY, 1)))
    s += fill(oval(X, floor, 104, 104 * slant), t.spread(X, floor, 104, (0, LIT, 1), (1, BODY, 1))) + dim(oval(X, floor, 104, 104 * slant), 1.6, .8)
    s += up(55) + up(125) + t.halo(X, level, 100, P, .25, 46) + t.line(sample(at, 0, 2 * pi, 72), P, 3, .8)
    now = math.radians(-125)
    for k in range(5, 0, -1): s += t.particle(*at(now - math.radians(34) * k), 7, P, .85 - .13 * k)
    (x, y), long_ = at(now), .68
    s += t.arrow(x, y, x + long_ * (X - x), y + long_ * (level - y), C, 3.4, 1, 13)
    s += t.arrow(x, y, x - long_ * r * math.sin(now), y - long_ * slant * r * math.cos(now), P, 3.8, 1, 14) + t.particle(x, y, 10)
    return t.done(s, up(-15), up(195))
PICTURES["a-force-that-only-turns"] = turns()

def machine():      # turned by hand, anticlockwise from here; field from the red pole to the blue one. v x B drives the current away from us in the right side and towards us in the left one, and the lamp is lit
    t = Tile("one-machine-two-jobs"); tilt, far, size = math.radians(32), 5, 50
    def at(x, y, z):      # true perspective. x: right, along the field; y: away, along the axle; z: up
        k = size * far / (far + y * math.cos(tilt) - z * math.sin(tilt)); return 120 + k * x, 74 - k * (y * math.sin(tilt) + z * math.cos(tilt))
    s = ""
    for side, c in ((-1, R), (1, C)):
        face = lambda *q: closed([at(side * x, y, z) for x, y, z in q])
        near, away, low, deep = (1.3, -.9, .75), (1.3, .9, .75), (1.3, -.9, -.75), (1.3, .9, -.75)
        for d, share in ((face(near, away, deep, low), 24), (face(near, away, (2.8, .9, .75), (2.8, -.9, .75)), 52), (face(near, low, (2.8, -.9, -.75), (2.8, -.9, .75)), 36)):
            s += fill(d, mix(c, share)) + dim(d, 1.2, .45)
    lamp = (120, 14)
    wheel = lambda y: closed(sample(lambda u: at(.22 * math.cos(u), y, .22 * math.sin(u)), 0, 2 * pi, 24))
    (x1, y1), (x2, y2) = at(-.22, 1.3, 0), at(.22, 1.6, 0)
    s += dim([(x1, y1), (x1 - 3, 30), (117, 26)], 1.8, .8) + dim([(x2, y2), (x2 + 3, 30), (123, 26)], 1.8, .8)
    s += t.halo(*lamp, 46, GOLD, .95, 34) + fill(oval(*lamp, 9.5, 9.5), "#fff1c9") + stroke(oval(*lamp, 9.5, 9.5), GOLD, 2) + t.block("M115 23H125V29H115Z", 1)
    s += dim([at(0, 1.65, 0), at(0, -1.6, 0)], 4.5, .7) + dim(wheel(1.6), 3, .9) + dim(wheel(1.3), 3, .9)
    th = math.radians(-30); c, n = math.cos(th), math.sin(th); long_ = 1.05
    corner = lambda side, y, r=1: at(side * r * c, y, side * r * n)
    loop = [corner(1, long_, .22), corner(1, long_), corner(1, -long_), corner(-1, -long_), corner(-1, long_), corner(-1, long_, .22)]
    s += fill(closed(loop[1:5]), P, .16) + t.line(loop, P, 4)
    for (xa, ya), (xb, yb) in ((loop[2], loop[1]), (loop[4], loop[3])):      # the current
        s += head(xa + .6 * (xb - xa), ya + .6 * (yb - ya), math.atan2(yb - ya, xb - xa), 15, P)
    arm = math.radians(215); grip = at(.42 * math.cos(arm), -1.6, .42 * math.sin(arm))
    s += dim([at(0, -1.6, 0), grip], 5, .9) + t.ball(*grip, 5.5)
    for start in (-16, 164):      # which way the two long sides go
        s += bend(t, sample(lambda q: at(1.06 * math.cos(math.radians(q)), -.2, 1.06 * math.sin(math.radians(q))), start, start + 56, 30), "#fff", 2.6, 11)
    return t.done(s)
PICTURES["one-machine-two-jobs"] = machine()

def pulled():      # a pointed pole. Both arrows are computed: along the slope of B², water away from the strong field, aluminium into it
    t = Tile("pulled-in-or-pushed-out"); X, Y, deep = 120, 108, 130      # the field of one pole at the tip and the opposite one far below
    def B(x, y):      # y: up from the tip
        a, b = math.hypot(x, y) ** 3, math.hypot(x, y + deep) ** 3; return x / a - x / b, y / a - (y + deep) / b
    def slope(x, y):      # the way in which B² grows
        g = lambda u, v: sum(q * q for q in B(u, v)); u, v = g(x + .1, y) - g(x - .1, y), g(x, y + .1) - g(x, y - .1); n = math.hypot(u, v); return u / n, v / n
    out = lambda x, y: abs(x) > 126 or y > 114 or y < -48
    field = "".join(line([(X + x, Y - y) for x, y in trace(B, 8 * math.sin(q), 8 * math.cos(q), 2, out)[::4]]) for q in (math.radians(26 * k) for k in range(-3, 4)))
    s = t.halo(X, Y, 105, P, .55) + t.line(field, t.spread(X, Y, 150, (0, P, 1), (.35, P, .6), (1, P, .2)), 2.4, .8, 0)
    s += fill(f"M{X} {Y - 3}Q{X + 7} {Y} {X + 14} {Y + 9}L{X + 64} 154H{X - 64}L{X - 14} {Y + 9}Q{X - 7} {Y} {X} {Y - 3}Z", t.fade(X - 60, 0, X + 60, 0, (0, BODY, 1), (.36, "#66709f", 1), (1, "#12162f", 1)))
    s += t.halo(X, Y - 2, 24, "var(--heart)", .75)
    q = math.radians(39)
    x, y = -76 * math.sin(q), 76 * math.cos(q); u, v = slope(x, y); a, b = X + x, Y - y      # a drop of water
    drop = f"M{f(a)} {f(b - 23)}C{f(a + 4)} {f(b - 11)} {f(a + 15)} {f(b - 3)} {f(a + 15)} {f(b + 7)}A15 15 0 0 1 {f(a - 15)} {f(b + 7)}C{f(a - 15)} {f(b - 3)} {f(a - 4)} {f(b - 11)} {f(a)} {f(b - 23)}Z"
    s += t.halo(a, b, 34, C, .4) + fill(drop, mix(C, 38)) + t.glass(drop) + stroke(f"M{f(a - 9)} {f(b + 8)}q1 6 6 8", "var(--shine)", 2.2, .8)
    s += t.arrow(a - 24 * u, b + 24 * v, a - 54 * u, b + 54 * v, C, 3.6, 1, 14)
    x, y = 80 * math.sin(q), 80 * math.cos(q); u, v = slope(x, y); a, b = X + x, Y - y      # a ball of aluminium
    return t.done(s, t.ball(a, b, 16), t.arrow(a + 20 * u, b - 20 * v, a + 56 * u, b - 56 * v, P, 4.2, 1, 15))
PICTURES["pulled-in-or-pushed-out"] = pulled()

def floats():      # a round magnet, north up, over a plate that lets no field in: its field and that of its mirror image, so the lines run flat along the plate
    t = Tile("metal-without-resistance"); X, G, h, r, half = 120, 112, 53, 29, 12      # G: the plate's surface under the magnet; h: how high its middle floats
    spots = [(0, 0, 1)] + [(r * k / 4.5 * math.cos(q), r * k / 4.5 * math.sin(q), 8 * k / 6) for k in (1, 2, 3, 4) for q in (pi * (j + .5) / 6 for j in range(6))]      # an even sheet of poles (place, weight); the half behind the cut counts for both
    sheets = ((h + half, 1), (h - half, -1), (-h - half, 1), (half - h, -1))
    poles = [(a, b * b, c, sign * w) for c, sign in sheets for a, b, w in spots]
    def B(x, y):
        u = v = 0
        for a, bb, c, q in poles: dx, dy = x - a, y - c; k = q / (dx * dx + dy * dy + bb + 9) ** 1.5; u += k * dx; v += k * dy
        return u, v
    ends = lambda x, y: abs(x) > 300 or y > 300 or (abs(x) < r and abs(y - h) < half)
    field = ""
    for x0 in (5, 11, 17, 23, 27.5):
        run = []
        for x, y in trace(B, x0, h + half + 3, 2, ends)[::3]:
            if x < 128 and y < G + 8: run.append((x, y))
            elif run: field += "".join(line([(X + g * a, G - b) for a, b in run]) for g in (1, -1)); run = []
        if len(run) > 1: field += "".join(line([(X + g * a, G - b) for a, b in run]) for g in (1, -1))
    s = fill("M-4 131L26 95H214L244 131Z", t.fade(0, 95, 0, 131, (0, "#232949", 1), (1, "#4a527f", 1))) + t.block("M-4 131H244V154H-4Z", 0) + dim("M-4 131H244", 2.2, .9) + dim("M-4 131L26 95H214L244 131", 1.2, .5)
    # The currents in the skin of the plate go round in a ring. They are as strong as the field along the surface: none right under the magnet. Glow: their square.
    # They act as the mirror magnet, north down: clockwise seen from above, so the front runs to the left
    skin = lambda x: abs(B(x, 0)[0]); most = max(range(10, 60), key=skin); flat = .21
    glow = t.define(f'<radialGradient id="@">{stops((0, C, 0), *((k / 10, C, (skin(8 * k) / skin(most)) ** 2) for k in range(1, 10)), (1, C, 0))}</radialGradient>')
    s += f'<ellipse cx="{X}" cy="{G}" rx="80" ry="{f(80 * flat)}" fill="url(#{glow})"/>'
    s += t.line(oval(X, G, most, flat * most), C, 2, .7, 0) + head(X - 6, G + flat * most, pi, 11, C)
    return t.done(s, t.line(field, P, 2.8, .9, .6), magnet(t, X, G - h, r, half, R, C))
PICTURES["metal-without-resistance"] = floats()

def iron():      # a block of iron: each small magnet agrees with its neighbours, whole regions point one way, and the regions that point up have won most of the block
    t = Tile("why-iron-remembers"); left, right, top, foot, dx, dy = 12, 212, 34, 138, 16, -16
    walls = [lambda y: left, lambda y: 68 + 6 * math.sin(y / 24) + .2 * (y - 86), lambda y: 118 + 5 * math.sin(y / 20 + 2) + .12 * (y - 86), lambda y: 183 + 6 * math.sin(y / 26 + 4) - .16 * (y - 86), lambda y: right]
    up = lambda k: k % 2 == 0      # regions 0 and 2 point up, 1 and 3 down
    edge = lambda k: sample(lambda y: (walls[k](y), y), top, foot, 14)
    s = t.halo(110, 86, 130, P, .3, 84)
    for k in range(4):
        a, b = walls[k](top), walls[k + 1](top)
        s += fill(closed([(a, top), (b, top), (b + dx, top + dy), (a + dx, top + dy)]), mix(P, 78 if up(k) else 22))
        s += fill(closed(edge(k) + edge(k + 1)[::-1]), t.fade(0, top, 0, foot, (0, mix(P, 62), 1), (1, mix(P, 34), 1)) if up(k) else mix(P, 11))
    s += fill(closed([(right, top), (right + dx, top + dy), (right + dx, foot + dy), (right, foot)]), mix(P, 7))
    s += "".join(dim(edge(k), 2, .75) for k in (1, 2, 3))
    s += dim(f"M{left} {top}H{right}V{foot}H{left}ZM{left} {top}l{dx} {dy}H{right + dx}V{foot + dy}L{right} {foot}M{right} {top}l{dx} {dy}", 1.8, .8)
    shafts, heads = {1: "", 0: ""}, ""
    for y in (52, 86, 120):
        for x in range(25, 210, 25):
            if min(abs(x - w(y)) for w in walls) < 8: continue      # too near to a wall to be drawn
            k = sum(x > w(y) for w in walls) - 1; way = -1 if up(k) else 1
            shafts[up(k)] += f"M{x} {y - 12 * way}V{y + 5 * way}"; heads += head(x, y + 13 * way, way * pi / 2, 11, "#fff" if up(k) else P, 1 if up(k) else .75)
    return t.done(s, t.line(shafts[1], "#fff", 3.2, .85, 0), stroke(shafts[0], P, 3.2, .75), heads)
PICTURES["why-iron-remembers"] = iron()

def flip():      # each ball with an arrow is an electron and its spin (angular momentum), blue as in the lesson; it is not a small magnet as in the iron tile. Those that were up go over to down, so the rod turns the other way: anticlockwise seen from above, its front to the right
    t = Tile("flip-the-spins"); X, r, b, top, foot, a, level, deep = 120, 42, 9, 22, 134, 90, 114, 18
    ring = lambda q: (X + a * math.cos(q), level + deep * math.sin(q))      # q = 90 degrees is the place nearest to us
    s = dim(f"M{X} -4V{top}", 2, .9) + stroke(back(X, level, a, deep), P, 2, .3)
    s += fill(drum(X, r, b, top, foot), mix(I, 14)) + fill(drum(X, r, b, top, foot), t.fade(X - r, 0, X + r, 0, (0, I, .5), (.28, I, .2), (.6, I, .04), (1, I, .36)))
    s += fill(oval(X, top, r, b), "#4a527f") + dim(oval(X, top, r, b), 1.5, .9) + dim(f"M{X} {top - 6}V{top}", 2, .9) + dim(f"M{X - r} {top}V{foot}M{X + r} {top}V{foot}" + front(X, foot, r, b), 1.6, .75)
    s += t.halo(X, 80, 56, C, .4, 60)
    waiting = {(1, 0), (0, 1), (2, 2)}      # not yet turned over
    for j, y in enumerate((49, 78, 107)):
        for i, x in enumerate((94, 120, 146)):
            if (i, j) in waiting: s += stroke(f"M{x} {y + 12}V{y - 4}", mix(C, 55), 3) + head(x, y - 13, -pi / 2, 11, mix(C, 55)) + t.ball(x, y + 4, 4.5)
            else: s += t.arrow(x, y - 12, x, y + 13, C, 3, 1, 11) + t.particle(x, y - 4, 4.5, C)
    way = sample(ring, math.radians(200), math.radians(24), 60)
    return t.done(s, bend(t, way, P, 5, 20, t.fade(X - a, 0, X, 0, (0, P, .25), (1, P, 1))))
PICTURES["flip-the-spins"] = flip()
