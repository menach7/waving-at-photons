"""The tiles of "Follow the electron". Each function draws one, with the formulas of its lesson."""
import cmath, math, random
from tiles.kit import BLUE, BODY, BUTT, C, GOLD, I, LIT, P, R, Tile, dim, fill, line, mix, pi, sample, stroke
PICTURES = {}

def lumps():      # separate lumps of blue light on one ray strike metal; whole electrons fly off, at different speeds
    t = Tile("light-comes-in-lumps"); x, y, q = 96, 105, math.radians(50)      # where the light strikes, and its slant
    s = fill("M-4 98H244V112H-4Z", t.fade(0, 98, 0, 112, (0, "#1c2140", 1), (1, "#3a416c", 1))) + fill("M-4 112H244V154H-4Z", t.fade(0, 112, 0, 150, (0, "#1c2140", 1), (1, "#0c0f20", 1)))
    s += "".join(t.ball(10 + 22 * k - 11 * j, 125 + 18 * j, 8) for j in (0, 1) for k in range(11 + j))
    s += dim("M-4 98H244", 1, .4) + dim("M-4 112H244", 1.6) + t.halo(x, y, 44, BLUE, .9, 14) + t.halo(x, y, 14, "var(--shine)", .9, 5)
    for u, v, r in ((152, 28, 8), (212, 46, 10)): s += t.trail(x + 6, y - 6, u, v) + t.particle(u, v, r)
    return t.done(s, *(t.photon(x - g * math.cos(q), y - g * math.sin(q), q, 11, 7.5, 8.5, BLUE) for g in (129, 79, 29)))
PICTURES["light-comes-in-lumps"] = lumps()

def two_ways():      # flat waves reach both slits, rings leave both, and single hits build the stripes of just these slits and rings. No electron is drawn on its way: a whole one is found only on the screen (white: the newest hit)
    t = Tile("two-ways-at-once"); wall, screen, lam, slits, wide = 68, 172, 8, (58, 92), 9
    far, gap = screen - wall, slits[1] - slits[0]
    def chance(y):      # two ways added, then squared, inside the broad patch of one slit
        a, b = (math.hypot(far, y - v) for v in slits); q = pi * wide * (y - 75) / math.hypot(far, y - 75) / lam
        return math.cos(pi * (a - b) / lam) ** 2 * (math.sin(q) / q if q else 1) ** 2
    rnd = random.Random(4); hits = []
    while len(hits) < 380:
        y, u = rnd.uniform(14, 136), rnd.random()
        if rnd.random() < chance(y): hits.append((screen + 2 + 55 * u, 75 + (y - 75) * (1 + .15 * u)))      # the screen is turned to face us: its right side is nearer
    s = ""
    for m in range(-2, 3):      # the strong beams, d sin(angle) = m lam
        v = 75 + far * math.tan(math.asin(m * lam / gap))
        s += fill(line([(68, 75), (screen, v - 7), (screen, v + 7)]) + "Z", t.fade(68, 75, screen, 75, (0, P, .1), (1, P, .5)), chance(v))
    rings = "".join(f"M68 {v - r}A{r} {r} 0 0 1 68 {v + r}" for v in slits for r in range(lam, 145, lam)); paint = t.spread(68, 75, 125, (0, P, 1), (1, P, .3))
    s = t.clip("M68 0H171V150H68Z", s + stroke(rings, paint, 4, .16) + stroke(rings, paint, 1.5, .9))
    fronts = "".join(f"M{x} 28V122" for x in range(68 - 2 * lam, 0, -lam)) + "M60 53V63M60 87V97"      # in step with the rings; the last one stands in the slits
    flat = t.fade(0, 28, 0, 122, (0, P, 0), (.25, P, .9), (.75, P, .9), (1, P, 0))
    s += stroke(fronts, flat, 4, .16) + stroke(fronts, flat, 1.8)
    s += "".join(t.block(f"M57 {a}H68V{b}H57Z") for a, b in ((-4, 53), (63, 87), (97, 154))) + "".join(t.halo(68, v, 15, P, .8) for v in slits)
    s += fill("M171 12L230 3V147L171 138Z", t.fade(171, 0, 230, 0, (0, "#0e1126", 1), (1, "#1d2242", 1))) + dim("M171 12L230 3V147L171 138Z", 1.5, .6)
    x, y = screen + 2 + 55 * .5, 75 - far * math.tan(math.asin(lam / gap)) * (1 + .15 * .5)      # on the first stripe above the middle
    return t.done(s, t.dots(hits, P, 2.5), t.halo(x, y, 17, P, .9), t.particle(x, y, 3.6, "var(--spark)"))
PICTURES["two-ways-at-once"] = two_ways()

def two_roads():      # figure 1 on a table seen at a slant: one full lump comes in; later it is on both roads, equally far along, each part 1/sqrt(2) as high; the right detector clicks, the far one is silent
    t = Tile("one-photon-two-roads")
    at = lambda a, b: (52 + 104 * a + 34 * b, 118 - 60 * b)      # a: to the right, b: away from us
    first, far_left, last, near_right, long_, short = at(0, 0), at(0, 1), at(1, 1), at(1, 0), 1, .55      # the roads are 1 long and .55 deep
    def plate(p, glass):      # upright, at 45 degrees to the beam: it turns "to the right" into "away"
        x, y = p; d = f"M{x - 15} {y - 3}L{x + 15} {y - 23}V{y + 3}L{x - 15} {y + 23}Z"
        return t.glass(d) if glass else fill(d, t.shade((0, "#6d76a2", 1), (1, "#262c50", 1)), .92) + dim(d, 1.5, .9)
    s = fill("M12 146H172L218 64H58Z", t.fade(0, 64, 0, 146, (0, "#10132a", 1), (1, "#1d2242", 1))) + dim("M12 146H172L218 64", 1.2, .4)
    s += plate(far_left, False) + stroke(line([last, at(1, 1.5)]), I, 2, .7, ' stroke-dasharray="1 6"')
    s += t.line(line([(-10, 118), first, far_left, last, (214, 58)]) + line([first, near_right, last]), P, 2.4, .55)
    gone = .66      # the same way gone from the first half-mirror on both roads; further on, the near mirror would hide the lower arrow head
    s += t.photon(12, 118, 0, 14, 6.5, 7.5, P, 2.8, 1, 6)
    for x, y in (at((gone - short) / long_, 1), at(gone / long_, 0)): s += t.photon(x, y, 0, 14 * .5 ** .5, 6.5, 7.5, P, 2.3, .7, 6)
    dome = "M0-13a13 13 0 0 1 0 26Z"
    s += f'<g transform="translate(207 28) rotate(-60)">{t.block(dome)}</g>' + t.halo(219, 58, 30, GOLD, .95) + f'<g transform="translate(214 58)">{fill(dome, "#fff1c9")}{stroke(dome, GOLD, 2.5)}</g>'
    return t.done(s, plate(last, True), plate(near_right, False), plate(first, True))
PICTURES["one-photon-two-roads"] = two_roads()

def pin():      # left the wave, right its speeds: a third of the width gives three times the spread. The bars reach one spread to either side
    t = Tile("you-cannot-pin-it-down"); s = ""
    for y, base, bar, sx, a, tall in ((38, 62, 71, 17, 16, 52), (106, 128, 143, 17 / 3, 16 * 3 ** .5, 52 / 3)):      # the same chance in all, above and below
        sv = 85 / sx; env = lambda x: a * math.exp(-x * x / (4 * sx * sx)); n = 3.4 * sx
        s += dim(f"M6 {y}H122", 1.2, .4) + fill(line(sample(lambda x: (64 + x, y - env(x)), -n, n, 40) + sample(lambda x: (64 + x, y + env(x)), n, -n, 40)) + "Z", P, .2)
        s += t.line(sample(lambda x: (64 + x, y - env(x) * math.cos(2 * pi * x / 12)), -n, n, int(2.2 * n)), P, 2.8)
        bell = sample(lambda v: (184 + v, base - tall * math.exp(-v * v / (2 * sv * sv))), -48, 48, 80)
        s += t.area(bell, base, C) + t.line(bell, C, 2.8)
        s += "".join(stroke(f"M{x - w:.1f} {bar}H{x + w:.1f}", c, 4, 1, BUTT) for x, w, c in ((64, sx, P), (184, sv, C)))
    return t.done(s)
PICTURES["you-cannot-pin-it-down"] = pin()

def steps():      # one, two and three half waves between hard walls, at their true heights 1 : 4 : 9
    t = Tile("why-a-small-box-has-steps"); left, right, floor = 50, 190, 138
    s = fill("M62 -4H178V126H62Z", "#0d1024") + fill("M50 -4H62V126L50 138Z", I, .2) + fill("M190 -4H178V126L190 138Z", I, .2) + fill("M50 138L62 126H178L190 138Z", I, .3)
    s += t.block(f"M-4 -4H{left}V{floor}H{right}V-4H244V154H-4Z", 0) + dim(f"M{left} -4V{floor}H{right}V-4", 2.6, 1)
    for n in (3, 2, 1):
        y = floor - 13 * n * n; wave = lambda k: sample(lambda u: (left + (right - left) * u, y - 11 * k * math.sin(pi * n * u)), 0, 1, 56)
        s += t.halo(120, y, 78, P, .3, 20) + dim(f"M{left} {y}H{right}", 1.2, .6) + fill(line(wave(1) + wave(-1)[::-1]) + "Z", P, .22) + stroke(line(wave(-1)), P, 1.5, .5) + t.line(wave(1), P, 3.2)
    return t.done(s)
PICTURES["why-a-small-box-has-steps"] = steps()

def still():      # steps 1 and 2 mixed equally: the chance at nine moments, the first in front, the last one whole beat later at the back
    t = Tile("how-still-waves-move"); x0, y0, wide, dx, dy, n = 32, 134, 150, 4.75, -8.5, 8
    def moment(j):
        beat = math.cos(2 * pi * j / n)
        return sample(lambda u: (x0 + dx * j + wide * u, y0 + dy * j - 17 * (math.sin(pi * u) ** 2 + math.sin(2 * pi * u) ** 2 + 2 * math.sin(pi * u) * math.sin(2 * pi * u) * beat)), 0, 1, 46)
    def wall(x):
        d = f"M{x} {y0}L{x + dx * n} {y0 + dy * n}v-56L{x} {y0 - 56}Z"; return fill(d, I, .14) + dim(d, 1.4, .55)
    s = wall(x0) + fill(f"M{x0} {y0}h{wide}l{dx * n} {dy * n}h{-wide}Z", I, .12)
    for j in range(n, -1, -1):
        s += f'<path d="{line(moment(j))}Z" fill="{t.shade((0, mix(P, 66 - 5 * j), 1), (1, mix(P, 14), 1))}" stroke="{P}" stroke-width="1.5" stroke-linejoin="round" stroke-opacity="{1 - .08 * j:.2f}"/>'
    s += t.line(moment(0), P, 3)
    return t.done(s, wall(x0 + wide), t.particle(x0 + wide * (.5 - 16 / 9 / pi ** 2), y0, 6, R))      # red: the average place now
PICTURES["how-still-waves-move"] = still()

def spring():      # a well cut in a block, true even steps, and the lowest state half a step above the bottom, with its true bell, which reaches past the ends
    t = Tile("a-spring-that-never-rests"); X, bottom, d, k = 120, 140, 25, .013
    well = sample(lambda x: (X + x, bottom - k * x * x), -106, 106, 70); level = lambda n: bottom - (n + .5) * d; end = lambda n: math.sqrt((n + .5) * d / k)
    back = [(x, y - 9) for x, y in well]
    s = fill(line(well) + f"L244 -6V154H-4V-6Z", t.fade(0, 0, 0, 150, (0, LIT, 1), (1, BODY, 1))) + fill(line(well + back[::-1]) + "Z", I, .3) + dim(back, 1, .4) + dim(well, 2.6, 1)
    s += "".join(dim(f"M{X - end(n):.1f} {level(n)}H{X + end(n):.1f}", 2, .75) for n in range(1, 5))
    a = end(0); bell = sample(lambda x: (X + x, level(0) - 58 * math.exp(-(x / a) ** 2)), -2.3 * a, 2.3 * a, 64)
    s += t.halo(X, 100, 74, P, .45, 58) + t.area(bell, level(0), P, .85, .25) + t.halo(X, level(0), 46, P, .8, 9)
    return t.done(s, stroke(f"M{X - a:.1f} {level(0)}H{X + a:.1f}", P, 2), t.line(bell, P, 3.2))
PICTURES["a-spring-that-never-rests"] = spring()

def wall():      # exact solution for a flat wall: wave in, dying inside, a small wave of the same length out. The pale band is the wave's size: it has bumps where the wave meets its echo
    t = Tile("through-the-wall"); k, kap, x1, x2, mid = 2 * pi / 34, .05, 108, 134, 75; w, q = x2 - x1, 1j * k
    grow, die = (1 + q / kap) / 2 * cmath.exp(-kap * w), (1 - q / kap) / 2 * cmath.exp(kap * w)      # inside, for a wave of size 1 on the far side
    value, slope = die + grow, kap * (grow - die); wave_in, echo = (value + slope / q) / 2, (value - slope / q) / 2
    def psi(x):
        if x < x1: return wave_in * cmath.exp(q * (x - x1)) + echo * cmath.exp(-q * (x - x1))
        if x > x2: return cmath.exp(q * (x - x2))
        return die * cmath.exp(-kap * (x - x1)) + grow * cmath.exp(kap * (x - x1))
    size = 50 / max(abs(psi(x)) for x in range(x1)); turn = cmath.exp(-1j * cmath.phase(psi(x1 + 2)))      # the moment when it stands high at the wall
    now = sample(lambda x: (x, mid - size * (psi(x) * turn).real), -2, 242, 250); band = lambda side: sample(lambda x: (x, mid - side * size * abs(psi(x))), -2, 242, 122)
    s = fill(f"M{x1} -4H{x2}V154H{x1}Z", t.fade(x1, 0, x2, 0, (0, "#4a527f", 1), (1, "#232949", 1))) + dim(f"M{x1} -4V154M{x2} -4V154", 2.6, 1) + dim(f"M0 {mid}H240", 1.2, .5)
    s += fill(line(band(1) + band(-1)[::-1]) + "Z", P, .15) + fill(line([(-2, mid), *now, (242, mid)]) + "Z", P, .25) + t.halo(x1, mid - 20, 40, P, .4)
    return t.done(s, t.line(now, P, 3.4))
PICTURES["through-the-wall"] = wall()
