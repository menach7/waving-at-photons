"""The tiles of "Follow the atom". Each function draws one, with the formulas of its lesson."""
import math, random
from tiles.daylight import true
from tiles.kit import BODY, BUTT, GOLD, I, LIT, P, R, STAGE, Tile, dim, f, fill, head, line, mix, path_of_dots, pi, sample, stroke
PICTURES = {}

# ---- helpers of this path ----
def disc(x, y, r):      # a circle as path text
    return f"M{f(x - r)} {f(y)}a{f(r)} {f(r)} 0 1 0 {f(2 * r)} 0a{f(r)} {f(r)} 0 1 0 {f(-2 * r)} 0Z"
def closed(pts): return line(pts) + "Z"
def hole(t, x, y, r=7):      # an empty place: a ring in the electrons' colour, dark inside
    return t.halo(x, y, 2.4 * r, P, .4) + fill(disc(x, y, r), STAGE) + stroke(disc(x, y, r), P, 2.8)
def step(left, right, middle, soft):      # the edge of a band across a junction, the same smooth step as in the lessons' figures
    return lambda x: right + (left - right) / (1 + math.exp((x - middle) / soft))
def contour(psi, level, x0=0, z0=0, n=64, far=8):
    """Where psi(x, z) has fallen to `level`, looking out from x0, z0 in n directions."""
    out = []
    for k in range(n):
        c, s, lo, hi = math.cos(2 * pi * k / n), math.sin(2 * pi * k / n), 0, far
        for _ in range(26):
            m = (lo + hi) / 2
            if psi(x0 + m * c, z0 + m * s) > level: lo = m
            else: hi = m
        out.append((x0 + lo * c, z0 + lo * s))
    return out

def shape():      # hydrogen 3d, m = 0: places drawn from the true chances, seen at a slant. Two lobes of one sign, a ring of the other
    t = Tile("the-shape-of-an-atom"); X, Y, s = 120, 75, 6.2
    lean, near = math.radians(50), math.radians(40)      # the axis leans to the right, and its upper end comes towards us, far enough to open the ring
    cl, sl, cn, sn = math.cos(lean), math.sin(lean), math.cos(near), math.sin(near)
    place = lambda x, y, z: (X + s * (x * cl - y * sl * sn + z * sl * cn), Y - s * (-x * sl - y * cl * sn + z * cl * cn))      # y > 0 is the near side of the ring
    rnd = random.Random(4); groups = {k: [] for k in ("low", "back", "high", "front")}; count = 0
    while count < 680:
        x, y, z = (rnd.uniform(-16, 16) for _ in range(3)); r = math.sqrt(x * x + y * y + z * z)
        if not 0 < r < 16: continue
        a = 3 * (z / r) ** 2 - 1
        if rnd.random() * 95 > r ** 4 * math.exp(-2 * r / 3) * a * a: continue
        groups[("high" if z > 0 else "low") if a > 0 else ("front" if y > 0 else "back")].append(place(x, y, z)); count += 1
    u, v = 6 * s * sl * cn, 6 * s * cl * cn      # the densest places of the lobes, 6 Bohr radii out
    def glow(a, o):      # half of the ring as one soft, broad band under its dots. Not a thin line: that would look like an orbit
        half = line(sample(lambda q: place(7 * math.cos(q), 7 * math.sin(q), 0), a, a + pi, 24))
        return "".join(stroke(half, R, w, round(k * o, 2), BUTT) for w, k in ((26, .1), (17, .14), (9, .2)))
    return t.done(t.halo(X - u, Y + v, 44, P, .4), t.dots(groups["low"], P, 2.6, .7), glow(pi, .8), t.dots(groups["back"], R, 2.4, .7), t.particle(X, Y, 3, "var(--spark)"),
                  t.halo(X + u, Y - v, 48, P, .5), t.dots(groups["high"], P, 3.4), glow(0, 1.2), t.dots(groups["front"], R, 3.4))
PICTURES["the-shape-of-an-atom"] = shape()

def shine():      # 1s + 2p, equal parts, at the top of the swing; dashed: half a beat later. Red: the centre of the cloud, 0.745 Bohr radii up. Light leaves sideways and swings the same way
    t = Tile("how-atoms-make-light"); X, Y, s = 62, 75, 14
    def psi(x, z):
        r = math.hypot(x, z); return math.exp(-r) / math.sqrt(pi) + z * math.exp(-r / 2) / (4 * math.sqrt(2 * pi))
    at = lambda level, way: [(X + s * x, Y - way * s * z) for x, z in contour(psi, level)]
    later = closed(at(.05, -1))
    s_ = fill(later, P, .08) + stroke(later, P, 1.8, .55, ' stroke-dasharray="3 5"') + t.halo(X, Y - 22, 62, P, .5)
    s_ += "".join(fill(closed(at(level, 1)), P, .2) for level in (.05, .075, .11, .17, .27)) + t.line(closed(at(.05, 1)), P, 2.4)
    s_ += t.halo(X, Y, 17, "var(--heart)", .6) + t.particle(X, Y, 3, "var(--spark)") + t.particle(X, Y - .745 * s, 5, R)
    return t.done(s_, t.photon(178, Y, 0, 27, 17, 17, P, 3.2, 1, 13))
PICTURES["how-atoms-make-light"] = shine()

def jumps():      # left: 2p, two soft lobes of opposite sign round one nucleus, to 1s, a round cloud, and light leaves. Right: 2s to 1s, and all stays dark. Dots: flat slices through the middle, drawn from the true chances; 1s is drawn larger than to scale
    t = Tile("which-jumps-shine"); a, b, y1, y2 = 44, 200, 37, 124; rnd = random.Random(4)
    def cut(x0, y0, s, chance, most, far, n):      # n places in the slice, out to `far` Bohr radii, s units each
        out = []
        while len(out) < n:
            x, z = rnd.uniform(-far, far), rnd.uniform(-far, far); r = math.hypot(x, z)
            if r < far and rnd.random() * most < chance(r, z): out.append((x0 + s * x, y0 - s * z))
        return out
    lobes = cut(a, y1, 4.1, lambda r, z: z * z * math.exp(-r), .55, 8, 260); small = lambda x, n: cut(x, y2, 7.5, lambda r, z: math.exp(-2 * r), 1, 2.7, n)
    quiet = lambda pts: stroke(path_of_dots(pts), I, 2.1, .6)
    s = t.halo(a, y1 - 13, 19, P, .7, 15) + t.halo(a, y1 + 13, 19, R, .7, 15) + t.dots([q for q in lobes if q[1] < y1], P, 2.4) + t.dots([q for q in lobes if q[1] >= y1], R, 2.4) + t.particle(a, y1, 2.6, "var(--spark)")
    s += t.arrow(a, 76, a, 100, P, 3, 1, 11) + t.halo(a, y2, 24, P, .8) + t.dots(small(a, 130), P, 2.4) + t.particle(a, y2, 2.6, "var(--spark)")
    s += t.photon(116, 88, 0, 18, 14, 14, P, 3.2, 1, 11)
    s += fill(disc(b, y1, 30), I, .1) + quiet(cut(b, y1, 3.4, lambda r, z: (2 - r) ** 2 * math.exp(-r), 4, 9, 170)) + fill(disc(b, y1, 2.4), I)      # a 2s cloud has one empty shell
    s += dim(f"M{b} 75V90", 2.6, .6, ' stroke-dasharray="1 7"') + head(b, 101, pi / 2, 9, I, .6)
    return t.done(s, fill(disc(b, y2, 19), I, .1), quiet(small(b, 110)), fill(disc(b, y2, 2.4), I))
PICTURES["which-jumps-shine"] = jumps()

def alike():      # two to a shelf, one up and one down. The next one goes over the full shelves to the first with a free place
    t = Tile("no-two-alike"); wide, places = 76, (22, 54)      # each shelf begins to the right of the full places below it: nothing stands under it like a post
    def shelf(x, y):
        s = fill(f"M{x} {y}h{wide}l12 -9h{-wide}Z", t.fade(0, y - 9, 0, y, (0, "#3a416c", 1), (1, "#59628f", 1))) + fill(f"M{x + wide} {y}l12 -9v7l-12 9Z", BODY)
        s += fill(f"M{x} {y}h{wide}v7h{-wide}Z", t.fade(0, y, 0, y + 7, (0, LIT, 1), (1, BODY, 1))) + dim(f"M{x} {y}h{wide}", 1.6, .9)
        return s + "".join(fill(f"M{x + p - 11} {y - 4.5}a11 3 0 1 0 22 0a11 3 0 1 0 -22 0Z", STAGE, .75) for p in places)
    def electron(x, y, up):      # its foot stands at y
        m, h = y - 17, 17 if up else -17
        return t.arrow(x, m + h, x, m - h, P, 3.6, 1, 13) + t.particle(x, m, 7.5)
    s = ""
    for x, y, n in ((8, 138, 2), (76, 92, 2), (144, 46, 1)):
        s += shelf(x, y)
        if n == 1:      # the way the last one came
            way = sample(lambda u: ((1 - u) ** 2 * 6 + 2 * u * (1 - u) * 44 + u * u * 154, (1 - u) ** 2 * 90 + 2 * u * (1 - u) * 12 + u * u * 25), 0, 1, 30)
            s += t.line(way, t.fade(6, 90, 154, 25, (0, P, 0), (1, P, 1)), 4, .8, 0) + t.halo(x + places[0], y - 19, 40, P, .5)
        s += "".join(electron(x + p, y - 4, k == 0) for k, p in enumerate(places[:n]))
    return t.done(s)
PICTURES["no-two-alike"] = alike()

def address():      # arsenic as a house at night, filled from the ground up: a window is one cloud, with room for two. Shuttered ground floor: argon's 18 electrons, not counted out, as the bracket does. Then 4s with 2, 3d with 10, 4p with one in each window. White: the last electron, and a map pin at its address
    t = Tile("an-address-for-every-electron"); mid = 112
    def house(x, y, a, foot):      # the front from x to a, the roof and the right side
        s = fill([(x, y), (x + 16, y - 10), (a + 16, y - 10), (a, y)], "#3a416c") + fill([(a, y), (a + 16, y - 10), (a + 16, foot - 10), (a, foot)], BODY)
        return s + t.block(f"M{x} {y}H{a}V{foot}H{x}Z", 1.4) + dim([(x, y), (x + 16, y - 10), (a + 16, y - 10), (a, y)], 1.2, .5) + dim([(a + 16, y - 10), (a + 16, foot - 10), (a, foot)], 1.2, .5)
    window = lambda x, y, w, h: f"M{f(x - w)} {f(y - h)}h{2 * w}v{2 * h}h{-2 * w}Z"
    def pin(x, y, r=8, h=18):      # a map pin with its tip at x, y: a disc and the two lines from the tip that touch it
        c = r / h; q = math.sqrt(1 - c * c); top = y - h
        return t.halo(x, top, 26, "var(--mark)", .45) + fill(f"M{f(x)} {f(y)}L{f(x - r * q)} {f(top + r * c)}A{r} {r} 0 1 1 {f(x + r * q)} {f(top + r * c)}Z", "var(--mark)") + fill(disc(x, top, 3), STAGE)
    s = house(14, 115, 210, 143) + house(22, 24, 202, 115); shut = window(mid, 129, 84, 9)
    s += fill(shut, STAGE, .6) + dim(shut, 1.2, .6) + dim("M31 124.5H193M31 129H193M31 133.5H193", 1, .35)
    rows = [(mid + 35 * (k - (n - 1) / 2), y, each, c) for y, n, each, c in ((99, 1, 2, R), (70, 5, 2, P), (41, 3, 1, GOLD)) for k in range(n)]
    s += "".join(t.halo(x, y, 28, c, .55, 20) for x, y, _, c in rows)
    for x, y, each, c in rows:
        last = (x, y, each, c) == rows[-1]; d = window(x, y, 15, 11)
        s += fill(d, STAGE) + stroke(d, c, 1.6, .8) + (t.halo(x - 7, y, 30, "var(--mark)", .5) if last else "") + t.particle(x - 7, y, 5.6, "var(--mark)" if last else c)
        s += t.particle(x + 7, y, 5.6, c) if each == 2 else dim(disc(x + 7, y, 4.8), 1.6, .7)      # dim ring: a free place
    return t.done(s, pin(rows[-1][0], 29))
PICTURES["an-address-for-every-electron"] = address()

def bond():      # one electron shared by two nuclei, waves in step: true levels of exp(-r) + exp(-r'). The nuclei are 3.4 Bohr radii apart, further than the 2.49 where they would rest, so both are driven inwards
    t = Tile("why-atoms-hold-together"); X, Y, s, half = 120, 75, 29, 1.7
    psi = lambda x, z: math.exp(-math.hypot(x - half, z)) + math.exp(-math.hypot(x + half, z))
    at = lambda level, x0=0: closed([(X + s * x, Y - s * z) for x, z in contour(psi, level, x0, 0, 36 if x0 else 72, 1.7 if x0 else 8)])      # 1.7: do not look as far as the other nucleus
    q = t.halo(X, Y, 125, P, .4, 85) + "".join(fill(at(level), P, .2) for level in (.12, .17, .24, .33)) + t.line(at(.12), P, 2.2, .8)
    for side in (-1, 1):
        x = X + side * half * s
        q += fill(at(.55, side * half), P, .45) + t.arrow(x - side * 15, Y, X + side * 7, Y, "#fff", 3.4, 1, 12) + t.particle(x, Y, 10, R)
    return t.done(q)
PICTURES["why-atoms-hold-together"] = bond()

def bands():      # two rods, each between its clamps in the circuit of a lamp, drawn as their bands: energy upwards. Left: a band filled half way; its top electrons have free places just above them and run, and the lamp shines. Right: a full band, a gap, an empty band; nothing can move, and the lamp stays dark
    t = Tile("why-metal-conducts"); wide, foot = 80, 140
    band = lambda x, y, low: f"M{x} {y}h{wide}V{low}h{-wide}Z"
    def rod(x, lit):      # the wire, the two clamps and the lamp
        m = x + wide // 2; glass = disc(m, 20, 12); thread = f"M{m - 12} 20h5l3 -6 4 12 4 -12 3 6h5"
        s = dim(f"M{m - 12} 20H{x - 10}V92H{x - 5}M{m + 12} 20H{x + wide + 10}V92H{x + wide + 5}", 2, .8) + "".join(t.block(f"M{u} 44h5v100h-5Z", 1.2) for u in (x - 5, x + wide))
        if lit: return s + t.halo(m, 20, 42, GOLD, .95) + fill(glass, "#fff1c9") + stroke(glass, GOLD, 2.5) + stroke(thread, mix(GOLD, 55), 1.8)
        return s + fill(glass, STAGE) + dim(glass, 2, .8) + dim(thread, 1.6, .6)
    def filled(x, y, o): return fill(band(x, y, foot), t.fade(0, y, 0, foot, (0, mix(P, round(70 * o)), 1), (1, mix(P, round(28 * o)), 1)))
    x = 20; s = t.halo(x + 40, 97, 64, P, .5, 44) + fill(band(x, 54, foot), I, .1) + filled(x, 97, 1) + dim(band(x, 54, foot), 1.6, .7) + t.line(f"M{x} 97h{wide}", P, 3)
    for u in (x + 14, x + 52): s += t.particle(u, 86, 6.5) + t.arrow(u + 10, 86, u + 26, 86, P, 3, 1, 10)
    s += rod(x, True); x = 140
    s += fill(band(x, 50, 72), I, .1) + dim(band(x, 50, 72), 1.6, .7) + filled(x, 104, .62) + dim(band(x, 104, foot), 1.6, .7)
    s += "".join(t.particle(x + 6.75 + 13.3 * k, 113, 5.6, P, .7) for k in range(6))      # shoulder to shoulder at the top of the full band
    return t.done(s, rod(x, False))
PICTURES["why-metal-conducts"] = bands()

def lamp():      # a junction with its slope nearly gone: electrons come over from the right, one falls through the gap into a hole, and one photon leaves
    t = Tile("light-from-a-junction"); gap = 62; up = step(42, 58, 118, 9); low = lambda x: up(x) + gap
    edge, floor = (sample(lambda x: (x, g(x)), -4, 244, 50) for g in (up, low)); back = [(x, y - 7) for x, y in floor]
    s = fill(closed([(-4, -4), *edge, (244, -4)]), t.fade(0, 0, 0, 58, (0, I, .02), (1, I, .24))) + dim(edge, 2.6, .9)
    s += fill(closed(back + floor[::-1]), I, .32) + fill(closed([(-4, 154), *floor, (244, 154)]), t.fade(0, 104, 0, 150, (0, LIT, 1), (1, BODY, 1))) + dim(floor, 2.4, .9)
    s += "".join(t.particle(x, up(x) - 11, 7.5) for x in (168, 196, 224)) + t.trail(150, up(150) - 11, 114, up(114) - 11) + t.particle(112, up(112) - 11, 7.5)
    s += "".join(hole(t, x, low(x) + 14) for x in (14, 38, 92)) + hole(t, 65, low(65) + 14, 8)
    s += t.halo(65, 78, 34, R, .5) + t.trail(65, 30, 65, 80, P, 4.5, .9) + t.particle(65, 84, 8.5)
    return t.done(s, t.photon(140, 86, 0, 17, 17, 15, R, 3.4, 1, 13))
PICTURES["light-from-a-junction"] = lamp()

def cell():      # a photon lifts an electron over the gap; the electron rolls down to the right, the hole moves up to the left. Slope to gap as in the lesson's silicon cell, 0.75 eV to 1.12 eV, and the light comes in from the right, as there
    t = Tile("a-current-from-light"); gap, x0 = 62, 112; up = step(30, 72, x0, 15); low = lambda x: up(x) + gap
    edge, floor = (sample(lambda x: (x, g(x)), -4, 244, 62) for g in (up, low)); slide = [(x + 9, y - 7) for x, y in edge]
    s = fill(closed(edge + slide[::-1]), I, .36) + dim(slide, 1.2, .5) + dim(edge, 2.6, 1)
    s += fill(closed([(-4, 154), *floor, (244, 154)]), t.fade(0, 92, 0, 150, (0, LIT, 1), (1, BODY, 1))) + dim(floor, 2.6, 1)
    roll = lambda x: (x, up(x) - 12); climb = lambda x: (x, low(x) + 13)
    s += t.halo(x0, up(x0) + gap / 2, 34, R, .6) + t.trail(*climb(x0), *roll(x0), P, 3.2, .7)
    s += t.line(sample(roll, x0, 184, 30), t.fade(x0, 0, 184, 0, (0, P, .35), (1, P, 1)), 5, .9, 0) + t.arrow(*roll(196), *roll(228), P, 5, 1, 17) + t.particle(*roll(188), 9.5)
    s += t.line(sample(climb, x0, 58, 30), t.fade(x0, 0, 58, 0, (0, P, .3), (1, P, .9)), 3.4, .7, 0) + t.arrow(*climb(44), *climb(14), P, 3.6, .9, 14) + hole(t, *climb(52), 8.5)
    return t.done(s, t.photon(168, 98, math.atan2(-15, -56), 15, 14, 13, R, 3.4, 1, 12))      # through the gap, to the middle of the lift
PICTURES["a-current-from-light"] = cell()

def hot():      # Planck's law in equal steps of wavelength, 0.2 to 1.6 micrometres, at 5000, 4400 and 3800 K, all on one scale. The hottest stands at the back; its peak lies at the shortest wave
    t = Tile("why-hot-things-glow"); tall = 112
    def u(lam, T):
        x = 14388 / (lam * T); return 0 if x > 500 else lam ** -5 / math.expm1(x)
    most = u(2898 / 5000, 5000)
    s = fill("M-4 124H244V154H-4Z", t.fade(0, 124, 0, 152, (0, "#1c2140", 1), (1, "#2b3158", 1))) + t.halo(66, 40, 95, "#fff0c4", .4, 80)
    for T, c, base in ((5000, "#fff0c4", 125), (4400, true("#ff9d35"), 133), (3800, true("#ff4b30"), 141)):
        curve = sample(lambda x: (x, base - tall * u(.2 + 1.4 * max(x, 0) / 240, T) / most), -4, 244, 84); peak = min(y for _, y in curve)
        s += fill(closed([(-4, base), *curve, (244, base)]), t.fade(0, peak, 0, base, (0, mix(c, 82), 1), (1, mix(c, 26), 1))) + t.line(curve, c, 3)
    return t.done(s)
PICTURES["why-hot-things-glow"] = hot()

def copies():      # between two mirrors: one photon, then two, then four, all alike and in step. Red: lifted atoms, each about to give one copy
    t = Tile("light-that-copies-itself")
    s = t.block("M3 9L15 3V147L3 141Z") + dim("M15 3V147", 3, 1)
    for x, rows in ((44, (75,)), (111, (48, 102)), (182, (21, 57, 93, 129))):
        s += "".join(t.photon(x, y, 0, 14, 9, 9, P, 3, 1, 8) for y in rows)
    s += t.particle(80, 75, 6.5, R) + t.particle(147, 48, 6, R) + t.particle(147, 102, 6, R)
    return t.done(s, t.glass("M225 3L237 9V141L225 147Z"))
PICTURES["light-that-copies-itself"] = copies()
