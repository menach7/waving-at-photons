"""The tiles of "Follow the laser". Each function draws one, with the formulas of its lesson."""
import cmath, math, random
from tiles.kit import BLUE, BODY, C, GOLD, I, LIT, P, R, STAGE, Tile, dim, f, fill, head, line, mix, pi, sample, stroke
PICTURES = {}

# ---- helpers of this path ----
def oval(x, y, rx, ry, turn=0):      # an ellipse as path text; turn=1 runs the other way round, to cut a hole in another one
    return f"M{f(x - rx)} {f(y)}a{f(rx)} {f(ry)} 0 1 {turn} {f(2 * rx)} 0a{f(rx)} {f(ry)} 0 1 {turn} {f(-2 * rx)} 0Z"
def closed(pts): return line(pts) + "Z"
def smooth(u):      # from 0 to 1 with level ends
    u = min(1, max(0, u)); return u * u * (3 - 2 * u)

def swallow():      # 9.6 m of clear water in four layers. Each layer takes half of the red (0.29 per metre) and hardly any of the blue (0.0092 per metre)
    t = Tile("how-a-material-swallows-light"); left, wide, dx, dy, top, floor = 12, 192, 24, -15, 34, 139
    step, mid = (floor - top) / 4, dy / 2      # the beams stand half way back
    sheet = lambda y: f"M{left} {f(y)}l{dx} {dy}h{wide}l{-dx} {-dy}Z"
    beams = ((74, R, .29 * 9.6), (166, BLUE, .0092 * 9.6))
    s = fill(f"M{left} {top}l{dx} {dy}h{wide}V{floor + dy}l{-dx} {-dy}H{left}Z", t.fade(0, top + dy, 0, floor, (0, C, .24), (1, C, .07)))
    for k in range(4, -1, -1):
        y = top + k * step
        s += fill(sheet(y), LIT if k == 4 else C, 1 if k == 4 else .1) + dim(f"M{left} {f(y)}h{wide}", 1.4, .45)
        for x, c, a in beams:
            left_over = math.exp(-a * k / 4); s += t.halo(x, y + mid, 38, c, .9 * left_over, 11) + fill(oval(x, y + mid, 15, 4.5), c, .85 * left_over)
    low, high = -1, floor + mid
    for x, c, a in beams:
        def paint(colour, most):      # full strength down to the water, then the exponential
            places = [top + mid + (floor - top) * j / 8 for j in range(9)]
            return t.fade(0, low, 0, high, (0, colour, most), *(((y - low) / (high - low), colour, most * math.exp(-a * j / 8)) for j, y in enumerate(places)))
        s += t.line(f"M{x} {low}V{f(high)}", paint(c, 1), 12, .9, 0) + stroke(f"M{x} {low}V{f(high)}", paint("var(--core)", .85), 4.5)
    s += dim(f"M{left} {top}V{floor}H{left + wide}V{top}M{left + wide} {floor}l{dx} {dy}V{top + dy}", 1.8, .8) + stroke(sheet(top), C, 1.6, .7)
    return t.done(s)
PICTURES["how-a-material-swallows-light"] = swallow()

def remember():      # light with a short memory on two ways. Equal ways: the lumps meet, and there are stripes. One way longer: they miss each other, and the light is even
    t = Tile("how-long-light-remembers"); x, r, apart = 197, 32, 18; s = ""
    detour = "H5q3 0 3 -3v-18q0 -3 3 -3h18q3 0 3 3v18q0 3 3 3"      # up 24 and down again: with its round corners 44 longer than straight on, so the lump that went this way is 44 behind
    for y, first, second in ((38, 82, 82), (112, 104, 60)):
        s += dim(f"M-1 {y - apart}H134L{x - r} {y}M-1 {y + apart}{detour if first != second else ''}H134L{x - r} {y}", 2, .8) + t.halo(x, y, 50, P, .4)
        rim = oval(x, y, r, r); s += fill(rim, BODY)
        if first == second: s += t.clip(rim, fill(rim, P, .08) + "".join(t.line(f"M{x + d} {y - r}V{y + r}", P, 4, 1, .7) for d in (-26, -13, 0, 13, 26)))
        else: s += fill(rim, P, .5)      # the same light, spread evenly
        s += dim(rim, 2.4, .9) + t.photon(first, y - apart, 0, 11, 8, 8.5, P, 2.8, 1, 8) + t.photon(second, y + apart, 0, 11, 8, 8.5, P, 2.8, 1, 8)      # one light, split in two: the same colour on both ways
    return t.done(s)
PICTURES["how-long-light-remembers"] = remember()

def turned():      # a half-wave sheet at 45 degrees: light that swings upright leaves swinging crosswise. Drawn in depth as figure 2 of the lesson, with its formula, but with a longer wave and a steeper slant, so that the crosswise wave does not fold back over itself
    t = Tile("crystals-that-turn-light"); A, y0, X, lam, th, late = 44, 76, 92, 76, pi / 4, .5
    at = lambda x, up, across: (x + .28 * A * across, y0 - A * up + .5 * A * across)
    def out(p):      # the part along the sheet's own direction, and the slower part, which falls behind
        a, b = math.cos(th) * math.cos(p), -math.sin(th) * math.cos(p + 2 * pi * late)
        return a * math.cos(th) - b * math.sin(th), a * math.sin(th) + b * math.cos(th)
    def wave(x0, x1, g, n):
        pts = sample(lambda x: at(x, *g(2 * pi * (x - X) / lam)), x0, x1, n)
        swings = "".join(line([(x, y0), at(x, *g(2 * pi * (x - X) / lam))]) for x in (x0 + k * lam / 8 for k in range(int((x1 - x0) / lam * 8) + 1)))      # from the beam to the curve: they show which way it swings
        return fill(closed([(x0, y0), *pts, (x1, y0)]), P, .2) + stroke(swings, P, 1.8, .7) + t.line(pts, P, 3.2)
    s = dim(f"M0 {y0}H230", 1.4, .6) + head(239, y0, 0, 11) + wave(X + lam / 8, X + 1.75 * lam, out, 76)     # we look from the left: what is on the right lies behind the sheet
    sheet = closed([at(X, u, v) for u, v in ((1.15, -.95), (1.15, .95), (-1.15, .95), (-1.15, -.95))])
    s += t.halo(X, y0, 52, C, .3) + t.glass(sheet) + stroke(line([at(X, q * math.cos(th), q * math.sin(th)) for q in (-1, 1)]), C, 2.4, .9)
    return t.done(s, wave(0, X - 4, lambda p: (math.cos(p), 0), 76))
PICTURES["crystals-that-turn-light"] = turned()

def switch():      # a chip at the voltage that makes it dark: the upper wave falls a quarter behind, the lower gets a quarter ahead, and crest meets trough at the join. The light leaves sideways, into the chip
    t = Tile("a-voltage-that-switches-light"); mid, apart, lam, a = 70, 26, 20, 9; split, join, x1, x2 = 42, 196, 78, 160
    def arm(side):      # side -1: the upper arm
        def g(x):
            way = smooth((x - split) / (x1 - split)) * smooth((join - x) / (join - x2)); push = min(1, max(0, (x - x1) / (x2 - x1)))
            size = a * (2 ** .5 + (1 - 2 ** .5) * smooth((x - split + 6) / 12))      # half of the light goes each way
            return x, mid + side * apart * way - size * math.sin(2 * pi * (x - join) / lam - side * push * pi / 2)
        return g
    s = fill("M18 18H226V122H18Z", t.fade(0, 18, 0, 122, (0, "#1c2140", 1), (1, LIT, 1))) + fill("M18 122H226V138H18Z", BODY) + dim("M18 122V18H226V122M18 122H226V138H18Z", 1.6, .6)
    s += "".join(fill(f"M{x1} {y}H{x2}v8H{x1}Z", I, .4) for y in (22, 110))      # the outer strips, at 0 V
    s += t.halo(119, mid, 58, GOLD, .3, 18) + fill(f"M{x1} {mid - 7}H{x2}v14H{x1}Z", t.shade((0, GOLD, 1), (1, mix(GOLD, 45), 1)))
    for side in (-1, 1): s += fill(f"M{join - 2} {mid + 2 * side}L226 {mid + 34 * side}V{mid + 14 * side}Z", t.fade(join - 2, 0, 226, 0, (0, P, .6), (1, P, .03)))
    s += dim(f"M{join + 6} {mid}H240", 2.4, .7, ' stroke-dasharray="1 8"')
    s += t.line(sample(arm(1), split, join, 150), P, 2.8) + t.line(sample(arm(-1), split, join, 150), P, 2.8)
    return t.done(s, t.line(sample(arm(1), -1, split, 44), P, 3.4))
PICTURES["a-voltage-that-switches-light"] = switch()

def one_way():      # going (above): upright, turned 45 degrees in the clear crystal rod inside the ring magnet, through the slanted filter. Coming back (below): turned 45 degrees on, so it lies flat at the upright filter and stops
    t = Tile("a-one-way-street-for-light"); Y, k, go, back, first, ring, thick, second = 75, .5, 56, 94, 40, 104, 26, 198
    rod, far, deep = 84, 140, 124     # the crystal's two ends (the far one is hidden by the magnet), and how deep we see into it
    part = 45 * (deep - rod) / (far - rod)      # the turn from its near end to there
    def at(x, y, r, turn):      # turn: degrees clockwise for someone who faces the laser, so the top tips away from us. We look from the left: away is to the left on the tile
        q = math.radians(turn); return x - k * r * math.sin(q), y - r * math.cos(q)
    def band(x0, x1, y, turn, end=None):      # a beam with its swing: a ribbon that stands, slants or lies, or twists from `turn` to `end`
        end = turn if end is None else end
        a, b, c, d = at(x0, y, 12, turn), at(x1, y, 12, end), at(x1, y, -12, end), at(x0, y, -12, turn)
        s = "" if turn == end == 90 else fill(closed([a, b, c, d]), P, .32) + stroke(line([a, b]) + line([d, c]), P, 1.6, .85)
        return s + t.line(f"M{x0} {y}H{x1}", P, 3)
    def sieve(x, turn):      # it passes the swing along its slits
        d = oval(x, Y, 46 * k, 46); s = fill(d, mix(C, 34), .62) + dim(d, 2.4, .9)
        for y in (go, back):
            slit = line([at(x, y, 17, turn), at(x, y, -17, turn)]); s += stroke(slit, STAGE, 6.5) + stroke(slit, C, 2.2)
        return s
    s = band(second, 228, go, 45) + head(240, go, 0, 14) + band(second, 236, back, 45) + sieve(second, 45)
    s += band(ring + thick, second, go, 45) + band(ring + thick, second, back, 45)
    side = lambda a, b: f"M{a} {Y - 62}H{b}A31 62 0 0 1 {b} {Y + 62}H{a}A31 62 0 0 0 {a} {Y - 62}Z"      # the magnet's outside: its two poles
    s += fill(side(ring + 13, ring + thick), t.shade((0, mix(C, 52), 1), (1, mix(C, 20), 1))) + fill(side(ring, ring + 13), t.shade((0, mix(R, 52), 1), (1, mix(R, 20), 1)))
    s += fill(oval(ring, Y, 21, 42), STAGE) + fill(oval(ring, Y, 31, 62) + oval(ring, Y, 21, 42, 1), t.shade((0, mix(R, 66), 1), (1, mix(R, 30), 1))) + dim(oval(ring, Y, 31, 62) + oval(ring, Y, 21, 42), 1.4, .6)
    hole = f"M-1 0H{ring}V{Y - 42}A21 42 0 0 1 {ring} {Y + 42}V150H-1Z"
    tube, near = f"M{rod} {Y - 35}H{ring + 30}V{Y + 35}H{rod}A17.5 35 0 0 1 {rod} {Y - 35}Z", oval(rod, Y, 17.5, 35)
    crystal = fill(tube, STAGE, .75) + fill(tube, t.shade((0, "var(--shine)", .36), (1, C, .16))) + stroke(tube, C, 1.4, .7) + fill(near, "var(--shine)", .1) + stroke(near, C, 1.6, .9)
    s += t.clip(hole, crystal + band(first, rod, go, 0) + band(rod, deep, go, 0, part) + band(first + 14, rod, back, 90) + band(rod, deep, back, 90, 90 - part)) + sieve(first, 0)
    return t.done(s, t.halo(first + 6, back, 20, P, .9), head(first + 2, back, pi, 14), band(-1, first, go, 0))
PICTURES["a-one-way-street-for-light"] = one_way()

def green():      # two infrared photons go into a crystal and one green one leaves, with half the wavelength
    t = Tile("two-reds-make-a-green"); X, Y, q, lam = 122, 75, math.radians(17), 17
    s = t.halo(X, Y, 62, P, .5) + fill("M94 42l16-13h46l-16 13Z", C, .34) + fill("M140 42l16-13v78l-16 13Z", C, .12) + t.glass("M94 42H140V120H94Z") + stroke("M94 42l16-13h46l-16 13M156 29v78l-16 13", C, 1.6, .8)
    near = lambda g, side: (X - g * math.cos(q), Y - side * g * math.sin(q))
    for side in (1, -1): s += t.line(line([near(34, side), (X, Y)]), t.fade(*near(34, side), X, Y, (0, R, 1), (1, R, .3)), 3, .9, 0)
    s += t.line(f"M{X} {Y}H172", t.fade(X, 0, 172, 0, (0, P, .4), (1, P, 1)), 3.2, 1, 0) + t.halo(X, Y, 18, "var(--heart)", .8)
    s += "".join(t.photon(*near(73, side), side * q, 13, 14, lam, R, 3.2, 1, 9) for side in (1, -1))
    return t.done(s, t.photon(198, Y, 0, 26, 12, lam / 2, P, 3.2, 1, 13))
PICTURES["two-reds-make-a-green"] = green()

def in_step():      # the green wave inside two crystals, on one scale. Plain: it grows for one length, dies in the next, twice. Striped, turned over after each such length: it goes on growing
    t = Tile("keeping-in-step"); x0, l, unit, lam, fine = 20, 52, 9, 13, 8      # l: how far green grows by itself; unit: its size then
    def wave(y, striped, end):      # every slice adds a little green, out of step by dk z; a turned-over stripe adds it the other way round
        total, pts = 0j, [(x0, y)]
        for i in range((end - x0) * fine):
            z = (i + .5) / fine
            if z < 4 * l: total += (-1 if striped and int(z / l) % 2 else 1) * cmath.exp(-1j * pi * z / l) / fine
            if i % fine == fine - 1: z += .5 / fine; pts.append((x0 + z, y - unit * pi / (2 * l) * (total * cmath.exp(2j * pi * z / lam)).real))
        return t.line(pts, P, 2.8)
    s, right = "", x0 + 4 * l
    for y, half, striped in ((25, 15, False), (99, 42, True)):
        s += t.halo(-4, y, 34, R, .5)
        for j in range(4):
            a = x0 + j * l; o = .34 if striped and j % 2 else .1
            s += fill(f"M{a} {y - half}h{l}v{2 * half}h{-l}Z", C, o) + fill(f"M{a} {y - half}l8 -7h{l}l-8 7Z", C, o + .14)
        s += fill(f"M{right} {y - half}l8 -7v{2 * half}l-8 7Z", C, .16) + stroke(f"M{x0} {y - half}H{right}V{y + half}H{x0}ZL{x0 + 8} {y - half - 7}H{right + 8}L{right} {y - half}M{right + 8} {y - half - 7}v{2 * half}l-8 7", C, 1.4, .6)
        s += t.line(f"M-1 {y}H241", R, 2.4, .7, 0)
    return t.done(s, wave(25, False, right), wave(99, True, 240))
PICTURES["keeping-in-step"] = in_step()

def broad():      # three atoms alike: one flies towards the screen and is seen bluer, one rests, one flies away and is seen redder. Together they make one wide line, a bell
    t = Tile("why-a-line-is-never-sharp"); x = 184; rows = ((28, BLUE, 9, 60, 1), (75, P, 12, 47, 0), (122, R, 16, 34, -1))      # height, colour seen, its wave, place of the atom, which way it flies
    s = "".join(t.trail(at - 36 * to, y, at, y, P, 6, .8) + head(at + 24 * to, y, 0 if to > 0 else pi, 10, I) for y, _, _, at, to in rows if to)      # the trail behind, a dim arrow head in front
    bell = sample(lambda y: (x + 48 * math.exp(-((y - 75) / 49) ** 2), y), 0, 150, 50); tint = lambda o: t.fade(0, 0, 0, 150, (0, BLUE, o), (.19, BLUE, o), (.5, P, o), (.81, R, o), (1, R, o))
    s += t.halo(x + 12, 75, 62, P, .35, 90) + fill(closed([(x, 0), *bell, (x, 150)]), tint(.5)) + t.line(bell, tint(1), 3.4) + dim(f"M{x} 0V150", 2.6, .9)
    return t.done(s, "".join(t.particle(at, y, 9.5, P) + t.photon(129, y, 0, 13, 13, lam, c, 3, 1, 10) for y, c, lam, at, _ in rows))
PICTURES["why-a-line-is-never-sharp"] = broad()

def picks():      # the gain (a hill, 1.51 GHz wide), the loss (a water level at half its height) and the colours that fit between mirrors 30 cm apart, 0.5 GHz from one to the next. Only the three above the water shine
    t = Tile("which-colours-a-laser-picks"); X, base, tall, wide = 120, 143, 122, 84; gap = wide * .5 / 1.51
    gain = lambda x: math.exp(-4 * math.log(2) * ((x - X) / wide) ** 2); loss = base - tall / 2
    hill = sample(lambda x: (x, base - tall * gain(x)), 0, 240, 80); behind = [(x + 9, y - 7) for x, y in hill if x < 231]
    s = fill(closed([(9, base), *behind, (behind[-1][0], base)]), I, .16) + fill(closed([(0, base), *hill, (240, base)]), t.fade(0, 20, 0, base, (0, "#59628f", 1), (1, BODY, 1))) + dim(hill, 2, .9)
    marks = [(X + k * gap, base - max(6, tall * gain(X + k * gap))) for k in range(-4, 5)]
    lit = [(x, y) for x, y in marks if y < loss]
    s += "".join(dim(f"M{f(x)} {base}V{f(y)}", 5, .9) for x, y in marks if y >= loss) + "".join(t.line(f"M{f(x)} {base}V{f(loss)}", P, 4, .45, 0) for x, _ in lit)
    s += fill("M-1 91H241V151H-1Z", t.fade(0, 91, 0, 151, (0, C, .26), (1, C, .08))) + fill("M-1 91L14 73H226L241 91Z", C, .3) + stroke("M-1 91H241", C, 1.8, .85)
    for x, y in lit: s += t.halo(x, loss, 15, P, .9, 5) + t.halo(x, y, 24, P, .6) + t.line(f"M{f(x)} {f(loss)}V{f(y)}", P, 5.5)
    return t.done(s)
PICTURES["which-colours-a-laser-picks"] = picks()

def gas():      # the relay in the tube: a fast electron (white) hits helium (small, gold as in the lesson), helium knocks into neon (large, cyan as in the lesson), and neon gives red light along the tube. Dim: more helium, waiting
    t = Tile("a-laser-in-a-tube-of-gas"); Y = 75
    s = t.halo(116, Y, 120, R, .3, 56) + t.line(f"M14 {Y}H220", R, 3.6, .7, 0) + t.line(f"M228 {Y}H241", R, 2.4, .85, .5)      # stronger between the mirrors than outside
    s += "".join(t.ball(x, y, 6.5) for x, y in ((46, 52), (84, 48), (124, 104), (150, 49), (166, 103), (196, 52), (194, 100)))
    s += t.trail(26, 110, 47, 104, "var(--mark)", 2.6, .9) + t.particle(49, 103.4, 3.6, "var(--mark)") + t.trail(62, 99, 98, 84, GOLD, 5, .9)
    s += t.particle(99, 83.5, 8, GOLD) + t.particle(122, Y, 14, C) + t.halo(107, 80.5, 14, "var(--shine)", .9)
    s += t.photon(173, Y, 0, 16, 11, 11, R, 3.2, 1, 11)
    s += t.glass("M32 34H202Q212 34 212 44V106Q212 116 202 116H32Q22 116 22 106V44Q22 34 32 34Z", .55) + stroke("M34 41H200", "var(--shine)", 2, .3)
    return t.done(s, t.block("M6 42H14V108H6Z"), t.glass("M220 42H228V108H220Z"))
PICTURES["a-laser-in-a-tube-of-gas"] = gas()

def giant():      # lifted atoms (gold, as in the lesson) pile up to three times the limit (dashed) while the shutter is closed. It opens: dn/dt = -nq, dq/dt = (n - 1)q, and one flash takes 94% of them. After the opening time is stretched; the light has its own scale
    t = Tile("one-giant-flash"); base, unit, start, opens, stay, r = 142, 25, 4, 152, 4.6, 3
    fills = lambda x: r * (1 - math.exp(-2 * (x - start) / (opens - start))) / (1 - math.exp(-2))
    n, q, dt, run = r, .002, .005, []
    for i in range(int((240 - opens) / stay / dt) + 1):
        if i % 50 == 0: run.append((opens + i * dt * stay, n, q))
        n, q = n - n * q * dt, q + (n - 1) * q * dt
    most = max(q for _, _, q in run); peak = next(x for x, _, q in run if q == most)
    store = sample(lambda x: (x, base - unit * fills(x)), start, opens, 60) + [(x, base - unit * n) for x, n, _ in run[1:]]
    light = [(x, base - 128 * q / most) for x, _, q in run if q > .004 * most]
    rnd = random.Random(4); heap = []
    for _ in range(4000):      # atoms under the curve, none on top of another
        x, y = rnd.uniform(start + 3, 164), rnd.uniform(base - r * unit, base - 4)
        level = next(v for u, v in store if u >= x)
        if y > level + 5 and all(math.hypot(x - u, y - v) > 7.6 for u, v in heap): heap.append((x, y))
    s = t.halo(peak, 60, 74, P, .6, 92) + t.area(store, base, GOLD, .3, .08) + t.dots(heap, GOLD, 4.2) + t.line(store, GOLD, 2.4, .9, .5)
    s += dim(f"M0 {base - unit}H240", 1.8, .75, ' stroke-dasharray="8 8"') + dim(f"M0 {base}H240", 2.2, .8)
    return t.done(s, t.area(light, base, P, .95, .5), t.line(light, P, 3.4), t.halo(peak, 24, 26, "var(--heart)", .6))
PICTURES["one-giant-flash"] = giant()

def crests():      # five steady waves, evenly spaced in frequency, with their crests together in the middle; below, their sum on the same scale: five times as high there, and small elsewhere
    t = Tile("the-shortest-flash"); X, a, Y = 120, 6.5, 113; rates = (6, 7.5, 9, 10.5, 12)      # waves in the width of the tile
    wave = lambda n, x: a * math.cos(2 * pi * n * (x - X) / 240)
    s = fill("M96 0H144V150H96Z", t.fade(96, 0, 144, 0, (0, "var(--heart)", 0), (.5, "var(--heart)", .26), (1, "var(--heart)", 0))) + t.halo(X, Y, 74, P, .6, 44)
    for k, (n, c) in enumerate(zip(rates, (R, GOLD, P, C, BLUE))): s += t.line(sample(lambda x: (x, 11 + 16.5 * k - wave(n, x)), 0, 240, 96), c, 2.2, .85, .35)
    total = sample(lambda x: (x, Y - sum(wave(n, x) for n in rates)), 0, 240, 160)
    return t.done(s, fill(closed([(0, Y), *total, (240, Y)]), P, .35), t.line(total, P, 3.2))
PICTURES["the-shortest-flash"] = crests()

def chip():      # a chip on its metal block, with a contact and a wire on top. Its split ends are its mirrors: light grows in the thin layer and leaves at both, spreading wide because the opening is so small
    t = Tile("a-laser-on-a-chip"); x0, x1, dx, dy, top, thin, foot = 34, 136, 26, -20, 52, 74, 96      # dx, dy: from the front to the back
    sx, sy = x1 + dx / 2, thin + dy / 2; slope = 42 / (222 - sx); back = x0 + dx / 2      # the bright spots are half way back in the end faces
    s = fill(f"M{f(back)} {f(sy)}L-1 {f(sy - slope * (back + 1))}V{f(sy + slope * (back + 1))}Z", t.fade(back, 0, -1, 0, (0, P, .85), (1, P, .3)))
    s += fill("M14 98H138L166 76H42Z", "#3a416c") + fill("M138 98L166 76V128L138 150Z", "#10132a") + t.block("M14 98H138V150H14Z", 1.4) + dim("M138 98L166 76V128L138 150", 1.4, .6)
    end = lambda a, b: f"M{x1} {a}l{dx} {dy}V{b + dy}L{x1} {b}Z"
    s += fill(f"M{x0} {top}H{x1}V{thin}H{x0}Z", mix(C, 32)) + fill(end(top, thin), mix(C, 20)) + fill(f"M{x0} {thin}H{x1}V{foot}H{x0}Z", mix(R, 32)) + fill(end(thin, foot), mix(R, 20))
    s += fill(f"M{x0} {top}l{dx} {dy}H{x1 + dx}l{-dx} {-dy}Z", mix(C, 46)) + fill(f"M{x0 + 7} {top - 5}l12 -10H{x1 + 19}l-12 10Z", "var(--lit)")
    s += dim(f"M{x0} {top}H{x1}V{foot}H{x0}ZL{x0 + dx} {top + dy}H{x1 + dx}V{foot + dy}L{x1} {foot}M{x1} {top}l{dx} {dy}", 1.5, .8) + dim("M96 42C96 16 78 6 54 0", 2.8, 1)
    s += t.halo(85, thin, 62, P, .6, 15) + stroke(f"M{x1} {thin}l{dx} {dy}", P, 2.2, .8) + t.line(f"M{x0} {thin}H{x1}", P, 3.2)
    s += fill(f"M{f(sx)} {f(sy)}L222 {f(sy - 42)}V{f(sy + 42)}Z", t.fade(sx, 0, 222, 0, (0, P, .95), (1, P, .25))) + fill(oval(222, sy, 9, 42), P, .3) + stroke(oval(222, sy, 9, 42), P, 2, .8)
    return t.done(s, t.halo(222, sy, 16, P, .7, 44), t.halo(sx, sy, 20, "var(--heart)", .95))
PICTURES["a-laser-on-a-chip"] = chip()

def sandwich():      # energy steps across a layer 0.2 micrometres thick with 30% aluminium outside. Electrons lie in the dip, holes under the bump, and the light (above, the true lowest wave of the layer) has its middle in the same place
    t = Tile("light-held-in-a-sandwich"); X, half = 120, 28
    V = pi * .2 / .85 * math.sqrt(3.6 ** 2 - 3.4 ** 2); a, b = 0, min(V, pi / 2 - 1e-6)
    for _ in range(50):      # u tan u = w, u^2 + w^2 = V^2
        u = (a + b) / 2
        if u * math.tan(u) < math.sqrt(V * V - u * u): a = u
        else: b = u
    w = math.sqrt(V * V - u * u)
    def strength(x):
        q = abs(x - X) / half; return math.cos(u * q) ** 2 if q <= 1 else (math.cos(u) * math.exp(-w * (q - 1))) ** 2
    l, r = X - half, X + half; Ec, Ev, up, down = 91, 117, 27, 27 * .46 / .79      # the walls: 0.79 to 0.46, as in the lesson. The gap is not to scale
    edge = [(-1, Ec - up), (l, Ec - up), (l, Ec), (r, Ec), (r, Ec - up), (241, Ec - up)]; floor = [(-1, Ev + down), (l, Ev + down), (l, Ev), (r, Ev), (r, Ev + down), (241, Ev + down)]
    s = fill(f"M0 0H{l}V150H0ZM{r} 0H240V150H{r}Z", LIT, .38) + fill("M0 0H240V150H0Z", t.fade(0, 0, 240, 0, *((k / 16, P, .5 * strength(15 * k)) for k in range(17))))
    s += fill(closed(edge + [(x, y + 7) for x, y in edge[::-1]]), "#454d7c") + dim(edge, 2.6, 1)
    s += fill(closed([(-1, 150), *floor, (241, 150)]), t.fade(0, Ev, 0, 150, (0, "#3a416c", 1), (1, BODY, 1))) + dim(floor, 2.6, 1)
    for x in (100, 113.3, 126.7, 140):
        s += t.particle(x, Ec - 8, 5.6, C) + t.halo(x, Ev + 8.5, 11, GOLD, .4) + fill(oval(x, Ev + 8.5, 4.6, 4.6), STAGE) + stroke(oval(x, Ev + 8.5, 4.6, 4.6), GOLD, 2.4)
    hump = sample(lambda x: (x, 55 - 47 * strength(x)), 0, 240, 96)
    return t.done(s, t.area(hump, 55, P, .8, .15), t.line(hump, P, 3.4))
PICTURES["light-held-in-a-sandwich"] = sandwich()
