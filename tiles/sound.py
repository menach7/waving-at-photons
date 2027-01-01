"""The tiles of "Follow the sound". Each function draws one, with the formulas and directions of its lesson.
Every path stays inside 240 by 150, so none of them needs a place in the list _clipped of check.py."""
import math, random
from tiles.daylight import true
from tiles.kit import BODY, BUTT, C, GOLD, I, LIT, P, R, Tile, dim, f, fill, head, line, mix, pi, sample, stroke
PICTURES = {}

# ---- helpers of this path ----
def closed(pts): return line(pts) + "Z"
def oval(x, y, a, b): return f"M{f(x - a)} {f(y)}A{f(a)} {f(b)} 0 0 1 {f(x + a)} {f(y)}A{f(a)} {f(b)} 0 0 1 {f(x - a)} {f(y)}Z"
def runs(items, keep):      # the unbroken stretches of `items` that pass the test `keep`
    out = [[]]
    for q in items:
        if keep(q): out[-1].append(q)
        elif out[-1]: out.append([])
    return [q for q in out if len(q) > 1]

def quake():      # rock cut open: a slip deep down sends out two waves. The along wave (smooth) has just reached the house, the across wave (wavy) is behind it by 3.5 to 6, the lesson's speeds
    t = Tile("what-waves-in-sound"); X, Y, top, house = 40, 126, 60, 186
    s = fill("M-1 60V45H241V60Z", LIT) + fill("M-1 60H241V151H-1Z", t.fade(0, 60, 0, 151, (0, "#232849", 1), (1, "#0e1126", 1)))
    s += "".join(fill(oval(x, y, a, b), LIT, .32) for x, y, a, b in ((84, 80, 13, 5), (214, 84, 14, 6), (122, 138, 16, 6), (168, 118, 12, 5), (20, 78, 11, 4)))
    s += dim("M-1 45H241", 1.2, .4) + dim("M-1 60H241", 2, .9)
    far = math.hypot(house - X, Y - top); inside = lambda p: -1 <= p[0] <= 241 and top + 2 <= p[1] <= 151
    def ring(r, swing, c, w, o):
        pts = [(X + (r + swing * math.sin(26 * q)) * math.cos(q), Y + (r + swing * math.sin(26 * q)) * math.sin(q)) for q in sample(lambda q: q, -pi, pi, 280 if swing else 150)]
        return "".join(t.line(run, c, w, o) for run in runs(pts, inside) if len(run) > 8)      # no loose scrap where a wiggle just touches the ground line
    s += t.halo(X, Y, 62, R, .7, 48)
    s += ring(far - 17, 0, P, 2.4, .5) + ring(far, 0, P, 3.6, 1)
    slow = far * 3.5 / 6; s += ring(slow - 17, 4.5, R, 2.2, .5) + ring(slow, 4.5, R, 3.4, 1)
    star = closed([(X + (6.5 if k % 2 else 16) * math.cos(k * pi / 8), Y + (6.5 if k % 2 else 16) * math.sin(k * pi / 8)) for k in range(16)])
    s += fill(star, R) + t.halo(X, Y, 11, "var(--shine)", 1)
    s += fill("M200 27L214 20V47L200 54Z", BODY) + fill("M200 27L214 20L198 4L184 11Z", "#3a416c") + t.block("M168 54V27L184 11L200 27V54Z", 0)
    return t.done(s, dim("M168 54V27L184 11L200 27V54ZM200 27L214 20V47L200 54M184 11L198 4L214 20", 1.8, .95), fill("M179 54V39H189V54Z", "var(--door)"))
PICTURES["what-waves-in-sound"] = quake()

def strain():      # a sheet with stretches +0.30 and -0.10 and half slide 0.15 (the lesson's numbers, 1000 times too large): its circle is now an oval, pulled along one line and squeezed along the other, at right angles
    t = Tile("stretch-squeeze-and-slide"); X, Y, exx, eyy, exy, r, half = 120, 76, .30, -.10, .15, 34, 40
    at = lambda x, y: (X + (1 + exx) * x + exy * y, Y - exy * x - (1 + eyy) * y)      # y counts upwards here
    turn = math.atan2(2 * exy, exx - eyy) / 2; mean, more = (exx + eyy) / 2, math.hypot((exx - eyy) / 2, exy)
    long_, short = r * (1 + mean + more), r * (1 + mean - more)
    along = lambda g: (X + g * math.cos(turn), Y - g * math.sin(turn)); across = lambda g: (X - g * math.sin(turn), Y - g * math.cos(turn))
    sheet = [at(-half, half), at(half, half), at(half, -half), at(-half, -half)]
    s = fill(closed(sheet), "#232849") + dim(closed(sheet), 2, .9) + t.halo(X, Y, 74, P, .4, 50)      # flat: no lit top and no thickness, or it looks like a tilted slab
    oval_now = closed(sample(lambda q: at(r * math.cos(q), r * math.sin(q)), 0, 2 * pi, 60)[:-1]); first = ' stroke-dasharray="5 6"'      # dashed: the square and the circle as they were
    s += fill(oval_now, P, .28) + stroke(f"M{X - half} {Y - half}h{2 * half}v{2 * half}h{-2 * half}Z", "#aab1d2", 1.8, .8, first) + stroke(oval(X, Y, r, r), "#dfe3f7", 2.4, .95, first)
    s += stroke(line([along(-long_), along(long_)]), P, 2, .8) + stroke(line([across(-short), across(short)]), C, 2, .8) + t.line(oval_now, P, 3.4)
    for side in (1, -1): s += t.arrow(*along(64 * side), *along(106 * side), P, 4.4, 1, 15) + t.arrow(*across(73 * side), *across(47 * side), C, 4, 1, 13)
    return t.done(s)
PICTURES["stretch-squeeze-and-slide"] = strain()

def egg():      # an egg with three different half widths, 0.7, 1 and 1.15, and its two round cuts. Light that goes square through a round cut stays one flash: two directions without a double image. tan² V as in the lesson
    t = Tile("three-speeds-in-one-crystal"); X, Y, k, n = 120, 75, 54, (.7, 1, 1.15); side, up = math.radians(35), math.radians(6)      # how far we stand to the side and above
    right = (math.cos(side), math.sin(side), 0); high = (-math.sin(up) * math.sin(side), math.sin(up) * math.cos(side), math.cos(up))      # axis 1, the thin way, lies to the right, axis 3 stands upright
    near = (math.cos(up) * math.sin(side), -math.cos(up) * math.cos(side), math.sin(up)); dot = lambda a, b: sum(p * q for p, q in zip(a, b))
    at = lambda p: (X + k * dot(right, p), Y - k * dot(high, p))
    def rim(q):      # the outline of the egg as we see it
        c, d = math.cos(q), math.sin(q); w = [n[j] ** 2 * (c * right[j] + d * high[j]) for j in range(3)]; size = math.sqrt(sum((w[j] / n[j]) ** 2 for j in range(3)))
        return at([v / size for v in w])
    b1, b2, b3 = (1 / v ** 2 for v in n); lean = pi / 2 - math.atan(math.sqrt((b1 - b2) / (b2 - b3)))      # from axis 1
    ways = [((math.cos(lean), 0, j * math.sin(lean)), (-j * math.sin(lean), 0, math.cos(lean)), c) for j, c in ((-1, C), (1, P))]
    place = lambda d, g: at([g * v for v in d]); s = t.halo(X, Y, 74, P, .35, 84)
    for d, _, c in ways:      # one flash on its way in, one on its way out, both far enough out to be clear of the egg
        (x1, y1), (x2, y2) = place(d, -1.7), place(d, 1.7); way = math.atan2(y2 - y1, x2 - x1)
        s += stroke(line([place(d, -2.4), (x2, y2)]), c, 1.8, .5) + t.photon(x1, y1, way, 9, 7, 8, c, 3, 1, 0) + t.photon(x2, y2, way, 9, 7, 8, c, 3, 1, 11)
    body = closed(sample(rim, 0, 2 * pi, 60)[:-1])
    s += fill(body, t.spread(X - 14, Y - 24, 88, (0, "var(--lit)", .5), (.55, "#4a527f", .6), (1, "#1c2140", .85))) + dim(body, 2.4, 1)
    cuts = []
    for d, w, c in ways:
        cut = [[math.cos(q) * w[j] + (math.sin(q) if j == 1 else 0) for j in range(3)] for q in sample(lambda q: q, 0, 2 * pi, 96)]      # a circle with the middle width as its radius
        front = lambda p: sum(near[j] * p[j] / n[j] ** 2 for j in range(3)) >= 0
        s += fill(closed([at(p) for p in cut[:-1]]), c, .32) + "".join(stroke(line([at(p) for p in run]), c, 1.4, .4) for run in runs(cut, lambda p: not front(p)))      # filled, so that they are slices and not orbits
        cuts += [t.line([at(p) for p in run], c, 2.8) for run in runs(cut, front)]
    return t.done(s, *cuts)
PICTURES["three-speeds-in-one-crystal"] = egg()

def seen(late):      # the colour of white light after crossed filters, when one swing is `late` nm behind: share sin²(pi late / wavelength), summed with the eye's three curves (fits by Wyman and others, 2013)
    g = lambda l, m, a, b: math.exp(-.5 * ((l - m) / (a if l < m else b)) ** 2); got, white = [0, 0, 0], [0, 0, 0]
    for l in range(400, 701, 5):
        x = 1.056 * g(l, 599.8, 37.9, 31) + .362 * g(l, 442, 16, 26.7) - .065 * g(l, 501.1, 20.4, 26.2)
        y = .821 * g(l, 568.8, 46.9, 40.5) + .286 * g(l, 530.9, 16.3, 31.1); z = 1.217 * g(l, 437, 11.8, 36) + .681 * g(l, 459, 26, 13.8)
        for j, v in enumerate((3.2406 * x - 1.5372 * y - .4986 * z, -.9689 * x + 1.8758 * y + .0415 * z, .0557 * x - .204 * y + 1.057 * z)):
            white[j] += v; got[j] += v * math.sin(pi * late / l) ** 2
    share = [min(1, max(0, a / b)) for a, b in zip(got, white)]
    return true("".join(f"{round(255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)):02x}" for v in share))

def ruler():      # a clear ruler with its ends bent down, seen through a round window of crossed filters: true colours, dark along the middle, where there is no stress. Outside the window it is plain clear plastic
    t = Tile("squeezed-plastic-shows-colours"); X, Y, bend, half, r, edge = 120, 75, 190, 27, 64, 1100      # edge: nm behind at the ruler's two edges
    foot = Y + bend; at = lambda far, deg: (X + far * math.sin(math.radians(deg)), foot - far * math.cos(math.radians(deg)))
    def piece(near, far, a, b):      # a part of a ring round the centre of the bend, between two angles from upright
        p, q, u, v = at(far, a), at(far, b), at(near, b), at(near, a)
        return f"M{f(p[0])} {f(p[1])}A{far} {far} 0 0 1 {f(q[0])} {f(q[1])}L{f(u[0])} {f(u[1])}A{near} {near} 0 0 0 {f(v[0])} {f(v[1])}Z"
    low, high = bend - half, bend + half; bar, window = piece(low, high, -30, 30), oval(X, Y, r, r)
    paint = t.spread(X, foot, high, *((far / high, seen(edge * abs(far - bend) / half), 1) for far in (low + 2 * half * j / 44 for j in range(45))))
    s = t.glass(bar) + "".join(t.block(piece(low - 6, high + 6, a, b), 1.8) for a, b in ((-31, -26.5), (26.5, 31)))
    s += "".join(dim(line([(X + g * math.cos(q), Y + g * math.sin(q)) for g in (r + 2, r + 9)]), 6, .8) for q in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4))      # the two filters stand at 45 degrees to the ruler
    s += fill(window, true("#04050c")) + t.clip(window, fill(bar, paint)) + stroke(window, "#4a527f", 6) + dim(window, 1.8, 1)
    return t.done(s)
PICTURES["squeezed-plastic-shows-colours"] = ruler()

def fewer():      # a cube crystal seen face on, with a quarter turn that brings it back to itself, and its table of 6 x 6 as in figure 2 of the lesson: of 36 places only 12 are filled, with three numbers. p11 (path colour) and p12 (blue-green) for the stretches, p44 (gold) for the slides. No sizes are drawn: crystal and glass answer so differently that they do not fit on one scale
    t = Tile("how-few-numbers-a-crystal-needs"); X, Y, h, r, x0, y0, step, wide = 58, 82, 30, 54, 127, 33, 17, 13; pale = "#c3c9e6"
    s = t.block(f"M{X - h} {Y - h}h{2 * h}v{2 * h}h{-2 * h}Z", 2) + "".join(t.ball(X + 19 * i, Y + 19 * j, 5.5) for i in (-1, 0, 1) for j in (-1, 0, 1))
    for start in (-3 * pi / 4, pi / 4):      # two arrows, each a quarter turn long, both clockwise
        ring = lambda q: (X + r * math.cos(q), Y + r * math.sin(q)); end = start + pi / 2
        s += stroke(line(sample(ring, start, end - .17, 16)), pale, 3) + head(*ring(end), end + pi / 2 - .1, 13, pale)
    cell = lambda i, j: f"M{x0 + step * j} {y0 + step * i}h{wide}v{wide}h{-wide}Z"
    kind = lambda i, j: (P if i == j else C) if i < 3 and j < 3 else GOLD if i == j else None      # row i, column j
    table = lambda c: "".join(cell(i, j) for i in range(6) for j in range(6) if kind(i, j) == c)
    s += fill(table(None), "#141830") + dim(table(None), 1.2, .45) + t.halo(x0 + 23, y0 + 23, 50, P, .4) + t.halo(x0 + 74, y0 + 74, 44, GOLD, .3)
    return t.done(s, *(stroke(table(c), c, 7, .18) + fill(table(c), c) for c in (C, P, GOLD)))
PICTURES["how-few-numbers-a-crystal-needs"] = fewer()

def bragg():      # denser sheets of sound run up from the sound maker. The beam meets them at a slant, each sheet sends a little of it back, all these parts are parallel, and together they are the new beam. Angles drawn far too large
    t = Tile("sound-that-bends-light"); X, Y, gap, slope, w, dx, dy = 120, 67, 20, .5, 82, 18, -10      # the beam runs half way back in the crystal
    x0, x1, top, foot = 64, 158, 20, 124
    s = fill(f"M{x0} {foot}H{x1}l{dx} {dy}V{foot + 16 + dy}L{x1} {foot + 16}H{x0}Z", BODY) + t.block(f"M{x0} {foot}H{x1}V{foot + 16}H{x0}Z", 1.8) + dim(f"M{x1} {foot + 16}l{dx} {dy}V{foot + dy}l{-dx} {-dy}", 1.6, .7)
    s += t.halo(X, 72, 84, P, .4, 66)
    for k in range(2, -3, -1):      # the lowest sheet first
        y = Y + k * gap - dy / 2; sheet = f"M{X - w / 2 - dx / 2} {y}h{w}l{dx} {dy}h{-w}Z"
        s += stroke(sheet, P, 7, .14) + fill(sheet, mix(P, 62), .8) + stroke(sheet, P, 1.8, .9)
    s += stroke(f"M{x0} {top}H{x1}V{foot}H{x0}ZL{x0 + dx} {top + dy}H{x1 + dx}V{foot + dy}L{x1} {foot}M{x1} {top}l{dx} {dy}", C, 1.5, .5)
    s += t.line([(X, Y), (236, Y + slope * (236 - X))], R, 2.2, .45, 0)      # what goes straight on
    for k, end in ((-1, 170), (1, 236)):      # weak reflections from the sheets above and below
        x, y = X + k * gap / slope, Y + k * gap; s += t.line([(x, y), (end, y - slope * (end - x))], R, 1.8, .5, 0)
    s += t.line([(-1, Y - slope * (X + 1)), (X, Y)], R, 3.8)
    return t.done(s, t.halo(X, Y, 16, "var(--spot)", .8), t.arrow(X, Y, 238, Y - slope * (238 - X), R, 4.2, 1, 16))
PICTURES["sound-that-bends-light"] = bragg()

def switched():      # sound in bursts climbs a crystal. While a burst is at the beam the light leaves upwards, else it goes straight on: where one beam has light the other has a gap. Sound is far slower than light: only the order is right
    t = Tile("light-switched-by-sound"); X, Y, slope, x0, x1, top, foot, beat, lit = 66, 74, .36, 44, 88, 14, 128, 58, 15      # beat, lit: along the beams, across the tile
    s = fill(f"M{x1} {top}l14 -9V{foot - 9}L{x1} {foot}Z", "#10132a") + fill(f"M{x0} {top}l14 -9H{x1 + 14}L{x1} {top}Z", C, .3) + t.glass(f"M{x0} {top}H{x1}V{foot}H{x0}Z")
    s += stroke(f"M{x0} {top}l14 -9H{x1 + 14}V{foot - 9}L{x1} {foot}M{x1} {top}l14 -9", C, 1.5, .6) + t.block(f"M{x0 - 4} {foot}H{x1 + 4}V146H{x0 - 4}Z", 1.8)
    for middle in (Y - 46, Y, Y + 46):
        s += t.halo((x0 + x1) / 2, middle, 34, P, .8, 21)
        s += "".join(t.line(f"M{x0 + 5} {middle + j * 10}H{x1 - 5}", P, 4.4, .95, .5) for j in (-1, 0, 1) if top + 4 < middle + j * 10 < foot - 3)
    s += t.line([(-1, Y - slope * (X + 1)), (X, Y)], R, 6)
    bit = lambda a, b, side: [(x, Y + side * slope * (x - X)) for x in (a, b)]
    for k in range(3):
        for side, a, b in ((-1, max(X, X + k * beat - lit + 3), X + k * beat + lit - 3), (1, X + k * beat + lit + 3, X + (k + 1) * beat - lit - 3)):      # the round ends add 3. Equally wide: each beam in its turn has all the light
            s += t.line(bit(a, b - 10 if k == 2 else b, side), R, 6)
            if k == 2: s += head(*bit(b + 3, b + 3, side)[0], math.atan(side * slope), 16, R)      # the head is part of the last piece and ends where it ends
    return t.done(s, t.halo(X, Y, 15, "var(--spot)", .8), t.arrow(22, 134, 22, 92, P, 3.4))      # the arrow: the sound climbs
PICTURES["light-switched-by-sound"] = switched()

def listens():      # a footstep presses on the ground, the push reaches a glass fibre, and the uneven spots under the foot send back a changed echo, small and faint, towards the box at the left. The strong flash has gone on to the right
    t = Tile("a-fibre-that-listens"); X, top, Y, tube = 158, 62, 113, 15
    s = fill("M-1 62V48H241V62Z", LIT) + fill("M-1 62H241V151H-1Z", t.fade(0, 62, 0, 151, (0, "#232849", 1), (1, "#0e1126", 1))) + dim("M-1 48H241", 1.2, .4) + dim("M-1 62H241", 2, .9)
    s += fill(oval(X, 57, 34, 4), "#05060f", .7) + t.halo(X, top + 24, 62, P, .55, 50)
    glass = f"M-1 {Y - tube}H241V{Y + tube}H-1Z"
    s += fill(glass, "#0c1230") + fill(glass, t.fade(0, Y - tube, 0, Y + tube, (0, C, .4), (.5, C, .1), (1, C, .26))) + stroke(f"M-1 {Y - tube}H241M-1 {Y + tube}H241", C, 1.8, .85)
    rnd = random.Random(4); spots = []
    for _ in range(500):
        x, y = rnd.uniform(4, 236), rnd.uniform(Y - 10, Y + 10)
        if len(spots) < 24 and all(math.hypot(x - u, y - v) > 10 for u, v in spots): spots.append((x, y))
    under = [p for p in spots if abs(p[0] - X) < 30]
    s += "".join(fill(oval(x, y, 2, 2), I, .75) for x, y in spots if (x, y) not in under)
    for r, w, o in ((16, 3.6, 1), (30, 3.2, .85), (44, 2.8, .65)): s += t.line(f"M{X - r} {top + 2}A{r} {r} 0 0 0 {X + r} {top + 2}", P, w, o)
    s += t.halo(X, Y, 42, P, .9, 20) + "".join(t.halo(x, y, 8, "var(--heart)", .8) + fill(oval(x, y, 2.6, 2.6), "#fff") for x, y in under)
    s += t.photon(208, Y, 0, 12, 7, 8, R, 3.4, 1, 13)      # nearly all the light goes on
    s += t.photon(74, Y, pi, 5, 9, 9, R, 2, .6, 8)      # the echo: small and faint
    boot = "M141 0H166V28Q167 36 181 39Q190 42 190 52H138Z"
    s += fill(boot, t.fade(138, 0, 190, 0, (0, "#4a527f", 1), (1, LIT, 1))) + dim("M141 0L138 52M166 0V28Q167 36 181 39Q190 42 190 52", 2, .95)
    return t.done(s, fill("M136 51H192V57H136Z", "#6d76a2"))
PICTURES["a-fibre-that-listens"] = listens()

def hears():      # the same two sources (red) read twice. Behind, a long flash: the piece of fibre heard at once (bar) is longer than the way between them, and they melt into one hump. In front, a short flash: two peaks, and more noise. Each has its own scale
    t = Tile("how-well-a-fibre-hears"); a, b, soft = 84, 156, 14; s = ""
    for base, piece, unit, shake, w in ((62, 104, 28, .5, 2.8), (134, 26, 70, 2.1, 3.4)):
        rnd = random.Random(4); part = lambda x, m: (math.erf((x - m + piece / 2) / soft / 2 ** .5) - math.erf((x - m - piece / 2) / soft / 2 ** .5)) / 2      # a soft source, summed over the piece
        curve = [(x, min(base, base - 2 - unit * (part(x, a) + part(x, b)) + rnd.gauss(0, shake))) for x in range(0, 241, 5)]
        front = base > 100
        s += fill(closed([(0, base), *curve, (240, base)]), t.fade(0, base - 56, 0, base, (0, mix(P, 70), 1), (1, mix(P, 16), 1))) + t.line(curve, P, w, 1 if front else .8, .85 if front else .5)
        s += dim(f"M0 {base}H240", 2, .8) + "".join(t.particle(x, base, 6, R) for x in (a, b)) + stroke(f"M{120 - piece / 2} {base + 11}h{piece}", C, 5, 1, BUTT)
    return t.done(s)
PICTURES["how-well-a-fibre-hears"] = hears()

def click():      # a flash has warmed a drop. One shell of sound runs out: a push (outer half), then a pull, p = (r - ct) / 2r. The shell is as thick as the drop is wide. The two halves are not on one scale
    t = Tile("light-you-can-hear"); X, Y, a, far = 98, 88, 14, 44; rim, inner = far + a, far - a
    star = closed([(X + (4.5 if k % 2 else 12) * math.cos(k * pi / 8), 14 + (4.5 if k % 2 else 12) * math.sin(k * pi / 8)) for k in range(16)])
    s = fill(f"M{X - 5} 20H{X + 5}L{X + a} {Y}H{X - a}Z", t.fade(0, 20, 0, Y, (0, "#fff", .14), (1, "#fff", .04))) + fill(star, "#fff", .22) + stroke(star, "#fff", 1.6, .75)      # the flash is over: only its burst, hollow, and a very faint trace of its way
    s += dim("M212 88H241", 4, .9) + t.block("M184 76Q184 72 188 72H210Q214 72 214 76V100Q214 104 210 104H188Q184 104 184 100Z", 2) + fill("M184 77H190V99H184Z", "#8d95bd")      # the microphone; the sound is not there yet
    p = lambda r: abs(r - far) / r; push = [far + a * j / 4 for j in range(5)]; pull = [inner + a * j / 4 for j in range(5)]
    paint = t.spread(X, Y, rim, (inner / rim - .002, C, 0), *((r / rim, C, .7 * p(r) / p(inner)) for r in pull), *((r / rim, P, p(r) / p(rim)) for r in push))
    s += t.halo(X, Y, 84, P, .45) + fill(oval(X, Y, rim, rim), paint) + t.line(oval(X, Y, rim - 1, rim - 1), P, 3.4) + stroke(oval(X, Y, inner, inner), C, 1.8, .7)
    return t.done(s, t.particle(X, Y, a, R))
PICTURES["light-you-can-hear"] = click()

def vessel():      # an arm cut across, with blurred light from above. Three detectors each know only how far away the click began: a thin arc right across the arm. Dashed: that distance, drawn on purpose not towards the vessel, since a detector does not know the direction. All three arcs cross at the vessel
    t = Tile("seeing-blood-with-sound"); X, Y, bx, by = 120, 72, 134, 74; arm = oval(X, Y, 112, 60)
    s = t.halo(X, 6, 120, R, .5, 26) + fill(arm, t.fade(0, 12, 0, 132, (0, "#2a2745", 1), (1, "#10132a", 1))) + t.clip(arm, t.halo(X, 22, 128, R, .6, 78)) + dim(arm, 2.4, .85)
    s += "".join(fill(oval(x, y, a, b), "#59628f", .55) + dim(oval(x, y, a, b), 1.5, .5) for x, y, a, b in ((74, 88, 16, 13), (180, 92, 13, 11)))
    inside = lambda p: ((p[0] - X) / 110) ** 2 + ((p[1] - Y) / 58) ** 2 < 1
    for x, y, aside in ((22, 22, -.28), (218, 24, -.3), (96, 140, -.5)):
        q, far = math.atan2(by - y, bx - x), math.hypot(bx - x, by - y); on = lambda v: (x + far * math.cos(v), y + far * math.sin(v))      # a place on this detector's arc
        s += stroke(line([(x, y), on(q + aside)]), P, 1.6, .6, ' stroke-dasharray="1 5"') + "".join(t.line(run, P, 2, .9, .5) for run in runs(sample(on, q - 2, q + 2, 130), inside))
        at = lambda u, v: (x + u * math.cos(q) - v * math.sin(q), y + u * math.sin(q) + v * math.cos(q))
        s += t.block(closed([at(-5, -12), at(4, -12), at(4, 12), at(-5, 12)]), 1.8) + stroke(line([at(4, -10), at(4, 10)]), "#aab1d2", 3)
    return t.done(s, t.halo(bx, by, 30, R, .9), t.particle(bx, by, 9.5, R), t.halo(bx, by, 9, "var(--shine)", .7))
PICTURES["seeing-blood-with-sound"] = vessel()

def echo():      # a fibre at a slant with the one sound that fits: its stripes are half a wave of light apart. Light goes in (red), a weaker echo comes back (gold, as in the lesson's figure: another colour only to tell them apart, and away from the blue-green of the glass), and it gathers on its way
    t = Tile("light-that-bounces-off-sound"); q, gap, tube, flat, long_ = math.radians(-14), 24, 36, 9, 92
    at = lambda u, v: (120 + u * math.cos(q) - v * math.sin(q), 75 + u * math.sin(q) + v * math.cos(q))      # u: along the fibre, v: across it
    round_ = lambda u, a, b, n: sample(lambda w: at(u + flat * math.sin(w), -tube * math.cos(w)), a, b, n)      # a cut through the fibre; 0 to pi is its right side
    body = closed(round_(long_, 0, pi, 16) + round_(-long_, pi, 2 * pi, 16))
    s = t.halo(120, 75, 116, P, .4, 66) + fill(body, "#0c1230") + fill(body, t.fade(*at(0, -tube), *at(0, tube), (0, C, .4), (.5, C, .08), (1, C, .26)))
    for k in range(-3, 4):
        d = closed(round_(k * gap, 0, 2 * pi, 28)[:-1]); s += stroke(d, P, 8, .14) + fill(d, P, .42) + stroke(d, P, 2.2, .9)
    s += stroke(body, C, 1.8, .8) + stroke(closed(round_(-long_, 0, 2 * pi, 28)[:-1]), C, 1.6, .6)
    wave = lambda a, b, v, size: sample(lambda u: at(u, v - size * math.cos(pi * u / gap)), a, b, 90)      # one wave is two gaps long
    s += t.line(wave(-116, 104, -15, 11), R, 3.4) + head(*at(119, -15), q, 15, R)
    s += t.line(wave(-102, 84, 16, 7.5), t.fade(*at(-102, 16), *at(84, 16), (0, GOLD, 1), (.5, GOLD, .8), (1, GOLD, 0)), 3.2, 1, 0)
    return t.done(s, head(*at(-117, 16), q + pi, 15, GOLD))
PICTURES["light-that-bounces-off-sound"] = echo()

def loop():      # 15 mW into 20 km, the first two kilometres or so, with the lesson's sums. Light in (red, above) shrinks, light back (below, gold as in the tile before) grows towards the laser, and the sound between them is strongest at the laser's end. Widths are powers
    t = Tile("light-that-makes-its-own-sound"); leff = lambda km: (1 - math.exp(-.0460517 * km)) / .0460517
    G = 2.5e-11 * .015 * leff(20) * 1e3 / 80e-12; lo, hi = 0, 1
    for _ in range(60):      # the share sent back, from a faint start of 1e-9
        r = (lo + hi) / 2; c = 1 - r
        if r * c / (math.expm1(G * c) + c) > 1e-9: hi = r
        else: lo = r
    r = lo; c = 1 - r; x0, x1, up, down, wide = 34, 241, 45, 105, 23
    def back(x):      # light coming back at the place x on the tile
        e = math.exp(-3 * (max(x, x0) - x0) / (x1 - x0)); return c * r * e / (c + r - r * e)
    size = lambda x: math.sqrt((c + back(x)) * back(x) / r)      # the sound, 1 at the laser's end
    fibre = f"M{x0} 12H241V138H{x0}Z"
    s = fill(fibre, t.fade(0, 12, 0, 138, (0, C, .28), (.5, C, .06), (1, C, .18))) + stroke(f"M241 12H{x0}V138H241", C, 1.8, .7) + t.halo(x0 + 6, 75, 92, P, .7, 74)
    for k in range(12):
        x = x0 + 10 + 17 * k; h = 57 * size(x); s += t.line(f"M{x} {f(75 - h)}V{f(75 + h)}", P, 5, round(.35 + .6 * size(x), 2), .5)
    def flow(y, power, a, b, colour):
        edge = lambda side: sample(lambda x: (x, y + side * wide * power(x)), a, b, 36)
        d = closed(edge(-1) + edge(1)[::-1]); return stroke(d, colour, 6, .16) + fill(d, t.fade(0, y - wide, 0, y + wide, (0, mix(colour, 58), 1), (.5, colour, 1), (1, mix(colour, 58), 1)), .93)
    s += flow(up, lambda x: c + back(x), 0, 224, R) + head(239, up, 0, 21, R) + stroke(f"M0 {up}H222", "var(--core)", 3, .75)
    s += flow(down, back, 26, 238, GOLD) + head(2, down, pi, 34, GOLD)
    return t.done(s, stroke(f"M22 {down}H132", t.fade(22, 0, 132, 0, (0, "var(--core)", .8), (1, "var(--core)", 0)), 3))
PICTURES["light-that-makes-its-own-sound"] = loop()
