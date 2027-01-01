"""The tiles of "Follow the nucleus". Each function draws one, with the formulas of its lesson.
In all of them a proton glows in the path's colour and a neutron is a dim grey-blue ball, as in the lessons' figures (parts.js).
Only in chance() a ball is a whole atom, so a changed one there is an open ring, never a grey-blue ball."""
import math, random
from tiles.kit import BODY, C, I, LIT, P, STAGE, Tile, dim, f, fill, line, mix, pi, sample, stops
PICTURES = {}

# ---- shared by these tiles ----
def part(t, x, y, r, proton):      # one ball of a nucleus, with a dark rim that parts it from the ball behind. No halo: a heap gets one for all
    if proton:
        g = t.define(f'<radialGradient id="@" cx=".36" cy=".3" r=".8">{stops((0, "var(--shine)", 1), (.32, P, 1), (1, f"color-mix(in srgb,{P} 38%,var(--rim))", 1))}</radialGradient>')
        body = f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="url(#{g})"/>'
    else: body = t.ball(x, y, r)
    return body + f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="none" stroke="{STAGE}" stroke-width="{f(max(.8, .1 * r))}"/>'
def alpha(t, x, y, r):      # two protons and two neutrons, held tight
    return t.halo(x, y, 4.6 * r, P, .7) + "".join(part(t, x + u * r, y + v * r, r, p) for u, v, p in ((0, -.95, 0), (-.95, 0, 1), (.95, 0, 0), (0, .9, 1)))

def middle():      # true paths past one gold nucleus on a table seen at a slant: a hyperbola with b = (D/2) cot(angle/2). The nucleus is to scale (7 fm, D/2 = 22.75 fm)
    t = Tile("something-hard-in-the-middle"); X, Y, a = 140, 78, 14      # a: D/2 on the tile
    at = lambda x, y: (X + x + .28 * y, Y - .55 * y)      # x: to the right, y: away from us
    def way(b, lasts):      # aimed b beside the middle; time (from the closest place) and place, from the left edge of the table on
        side, b = math.copysign(1, b), abs(b); e = math.hypot(1, b / a); q = -math.atan2(b, -a); out = []
        for i in range(-225, 226):
            u = i / 50; x, y = a * (math.cosh(u) + e), b * math.sinh(u)
            when, px, py = a * (e * math.sinh(u) + u), x * math.cos(q) - y * math.sin(q), -side * (x * math.sin(q) + y * math.cos(q))
            if not out and px < -104: continue
            if out and when - out[0][0] > lasts: break
            out.append((when, *at(px, py)))
        return out
    thin = lambda q: [(x, y) for _, x, y in q[::4] + q[-1:]]
    corners = [at(-104, -118), at(66, -118), at(66, 118), at(-104, 118)]
    s = fill(line(corners) + "Z", t.fade(0, 13, 0, 143, (0, "#10132a", 1), (1, "#1d2242", 1))) + dim(line(corners) + "Z", 1.2, .45)
    s += t.halo(X, Y, 62, P, .75, 34)
    paint = t.fade(20, 0, 200, 0, (0, C, .25), (1, C, .9))
    for b in (98, 68, -44, -86):      # nearly all go on, a little turned
        q = thin(way(b, 163)); s += t.line(q, paint, 2.2, .65, .3) + t.particle(*q[-1], 4.5, C, .85)
    q = way(4.5, 222); turn = min(range(len(q)), key=lambda i: abs(q[i][0]))      # aimed almost at the middle: turned by 144 degrees, and it never touches
    s += t.line(thin(q[:turn + 1]), paint, 2.4, .8, .3) + t.particle(X, Y, 7 / 22.75 * a, P)
    back = thin(q[turn:])
    return t.done(s, t.line(back, C, 3.5), t.particle(*back[-1], 7.5, C))
PICTURES["something-hard-in-the-middle"] = middle()

def glue():      # 5 protons and 5 neutrons (boron-10) in two close-packed layers. Light sits only where neighbours touch: the glue. An arrow on every proton: the way the four others push it, added up by 1/distance². The five sums differ by less than a fifth, so the arrows are equally long
    t = Tile("the-glue-in-the-middle"); x0, y0, r, d, lean = 120, 75, 15.5, 27.4, 4      # d: from one middle to the next
    at = lambda far, deg: (x0 + far * math.cos(math.radians(deg + lean)), y0 + far * math.sin(math.radians(deg + lean)))
    s = t.halo(x0, y0, 100, C, .4, 74); protons = []
    for deg, p in ((90, 1), (210, 0), (330, 1)):      # the layer behind, in the hollows: further away, so darker
        x, y = at(2 * d / 3 ** .5, deg); s += part(t, x, y, r, p) + f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{STAGE}" fill-opacity=".45"/>'
        if p: protons.append((x, y, d * (2 / 3) ** .5))      # the third number: how far behind the front layer
    ring = [at(d, 60 * k) for k in range(6)]; protons += [(x, y, 0) for x, y in ring[1::2]]
    s += "".join(part(t, x, y, r, k % 2) for k, (x, y) in enumerate(ring)) + part(t, x0, y0, r, 0)
    seams, half = "", 2.2      # a short patch where two neighbours meet; longer ones would join into a hexagon
    for (x1, y1), (x2, y2) in [((x0, y0), q) for q in ring] + list(zip(ring, ring[1:] + ring[:1])):
        mx, my, ux, uy = (x1 + x2) / 2, (y1 + y2) / 2, (x2 - x1) / d, (y2 - y1) / d
        s += t.halo(mx, my, 9.5, C, .9); seams += line([(mx - half * uy, my + half * ux), (mx + half * uy, my - half * ux)])
    s += t.line(seams, C, 4)
    for q in protons:
        others = [(q[0] - o[0], q[1] - o[1], math.dist(q, o) ** 3) for o in protons if o != q]
        a = math.atan2(sum(v / n for _, v, n in others), sum(u / n for u, _, n in others)); ca, sa = math.cos(a), math.sin(a)
        s += t.arrow(q[0] + (r + 3) * ca, q[1] + (r + 3) * sa, q[0] + (r + 25) * ca, q[1] + (r + 25) * sa, P, 3, .9, 12)
    return t.done(s)
PICTURES["the-glue-in-the-middle"] = glue()

def lighter():      # the same four parts on both pans: loose on the low one, joined on the high one, and the light that took the missing weight along
    t = Tile("lighter-than-its-parts"); px, py, arm, lean, hang, wide = 104, 26, 64, .2, 70, 38
    lx, ly, rx, ry = px - arm * math.cos(lean), py + arm * math.sin(lean), px + arm * math.cos(lean), py - arm * math.sin(lean)
    s = t.block("M82 134H126L137 147H71Z", 1.2) + t.block(f"M100 {py}H108L109 137H99Z", 1.2)
    s += t.block(line([(lx, ly - 2), (px, py - 6), (rx, ry - 2), (rx, ry + 2), (px, py + 6), (lx, ly + 2)]) + "Z", 1.4) + t.ball(px, py, 5)
    for x, y in ((lx, ly), (rx, ry)):
        foot = y + hang; a, b = f(x - wide), f(foot)
        s += dim([(x - wide, foot), (x, y), (x + wide, foot)], 1.5, .6) + t.block(f"M{a} {b}a{wide} 17 0 0 0 {2 * wide} 0Z", 0)
        rim = f"M{a} {b}a{wide} 8 0 1 0 {2 * wide} 0a{wide} 8 0 1 0 {-2 * wide} 0Z"; s += fill(rim, BODY) + dim(rim, 1.8, .9)
    for k, (p, up) in enumerate(((1, 5), (0, 8), (1, 4), (0, 7))):
        x, y = lx + 19.5 * (k - 1.5), ly + hang - up; s += (t.halo(x, y, 21, P, .5) if p else "") + part(t, x, y, 8, p)
    hx, hy, q = rx, ry + hang - 14, -.42
    return t.done(s, alpha(t, hx, hy, 8), t.photon(hx + 45 * math.cos(q), hy + 45 * math.sin(q), q, 12, 6.5, 8, C))
PICTURES["lighter-than-its-parts"] = lighter()

def chance():      # one half-life gone: 12 of 24 atoms have changed, which ones is drawn by chance, and one changes just now and throws out a ray. As in the lesson's figure 1, a filled ball is an atom not yet changed and an open ring a changed one
    t = Tile("nobody-knows-which-one-is-next"); rnd = random.Random(4); rows, cols = 4, 6
    size = lambda k: 1 / (.952 + .22 * k)      # rows at even distances, seen in true perspective; k = 0 is the nearest
    ground = lambda z: -75.7 + 193 * z
    at = lambda i, k: (120 + 37 * (i - 2.5) * size(k), ground(size(k)))
    gone = set(rnd.sample([(i, k) for k in range(rows) for i in range(cols)], rows * cols // 2))
    now = min(sorted(gone), key=lambda q: (rows - q[1], abs(q[0] - 2)))      # the one that changes now: in the last row, near the middle, if chance allows, so that its ray has only the dark behind it
    ring = lambda x, y, r, c, w: f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="none" stroke="{c}" stroke-width="{f(w)}"/>'
    edge = lambda z: (105 * z, ground(z) + 8 * z); (w1, y1), (w2, y2) = edge(1.1), edge(.585)
    floor = line([(120 - w1, y1), (120 - w2, y2), (120 + w2, y2), (120 + w1, y1)]) + "Z"
    s = fill(floor, t.fade(0, y2, 0, y1, (0, "#12162f", 1), (1, "#232949", 1))) + dim(floor, 1.4, .5)
    for k in reversed(range(rows)):
        for i in range(cols):
            x, y = at(i, k); r = 12.5 * size(k)
            if (i, k) == now: s += t.halo(x, y, 3.4 * r, C, 1) + t.halo(x, y, 1.7 * r, "var(--shine)", .7) + ring(x, y, r - .8, "#fff", 2.2)
            else: s += ring(x, y, r - .8, I, 2.2 * size(k)) if (i, k) in gone else t.particle(x, y, r)
    x, y = at(*now); q, far = math.radians(-58), 12.5 * size(now[1]) + 1.5 * 7      # the lump, 1.5 s long to either side, begins right at the edge of its atom
    return t.done(s, t.photon(x + far * math.cos(q), y + far * math.sin(q), q, 11, 7, 8, C))
PICTURES["nobody-knows-which-one-is-next"] = chance()

def three():      # paper stops the alpha particle, a metal plate stops the electron, and the gamma ray goes on through both
    t = Tile("three-ways-to-fall-apart"); sx, sy, paper, plate, thick = 30, 75, 94, 160, 10
    up, level, down = -.47, 0, .25      # the slopes of the three ways: alpha, gamma, beta. In this order a magnet would part them too, with gamma straight on
    at = lambda x, k: (x, sy + k * (x - sx))
    ray = lambda x1, x2, k, c, w, o: t.line([at(x1, k), at(x2, k)], c, w, o, 0)
    # sheets stand across the rays and are seen a little from the left, so that we see the side that is hit
    face = lambda x: line([(x - 11, 14), (x + 11, 40), (x + 11, 136), (x - 11, 110)]) + "Z"
    s = ray(plate, 198, level, "var(--spark)", 2, .6)      # behind the plate
    n = plate + 11
    s += fill([(plate - 11, 14), (plate - 11 + thick, 14), (n + thick, 40), (n, 40)], I, .6) + fill([(n, 40), (n + thick, 40), (n + thick, 136), (n, 136)], BODY)
    s += fill(face(plate), t.shade((0, "#4a527f", 1), (1, "#232949", 1))) + dim(face(plate), 1.6, .8) + dim([(plate - 11, 14), (plate - 11 + thick, 14), (n + thick, 40), (n + thick, 136), (n, 136)], 1.6, .8) + dim([(n, 40), (n + thick, 40)], 1.6, .8)
    s += ray(paper, plate, down, C, 2.6, .8) + ray(paper, plate, level, "var(--spark)", 2, .6) + t.halo(*at(plate, down), 20, C, .9) + t.halo(*at(plate, level), 9, "var(--spark)", .7)
    s += fill(face(paper), I, .34) + dim(face(paper), 1.5, .9)      # paper: thin, and light shines through it
    s += t.halo(*at(paper, up), 24, P, .9) + ray(sx, paper - 4, up, P, 4, .8) + ray(sx, paper, down, C, 2.6, .8) + ray(sx, paper, level, "var(--spark)", 2, .6)
    s += t.halo(36, sy, 26, P, 1)
    s += fill([(3, 46), (27, 46), (36, 56), (12, 56)], I, .5) + fill([(3, 46), (12, 56), (12, 98), (3, 88)], LIT) + t.block(line([(12, 56), (36, 56), (36, 98), (12, 98)]) + "Z", 1.4)      # the source in its lead
    return t.done(s, alpha(t, *at(paper - 9, up), 5.5), t.particle(*at(plate - 5, down), 5, C), t.photon(*at(208, level), math.atan(level), 13, 6.5, 7.5, "var(--spark)"))
PICTURES["three-ways-to-fall-apart"] = three()

def leak():      # polonium-212 cut through its middle: a well 35 MeV deep, the wall V = 2Zke²/r, and the particle's wave on the level of its energy, 8.95 MeV
    t = Tile("out-through-the-wall"); Z, A, E, deep, hbarc = 82, 208, 8.954, 35, 197.327
    K, m = 2 * Z * 1.43996, 3727.38 * A / (A + 4); R, b = 1.2 * (A ** (1 / 3) + 4 ** (1 / 3)), K / E      # fm: where the wall starts, and where the particle leaves it
    x0, wide, high, zero = 52, 3.4, 2.2, 65.1
    X, V = lambda r: x0 + wide * r, lambda v: zero - high * v
    level, last = V(E), (240 - x0) / wide
    slope = lambda r1, r2, n: sample(lambda r: (X(r), V(K / abs(r))), r1, r2, n)
    top = slope(-x0 / wide, -R, 10) + [(X(-R), V(-deep)), (X(R), V(-deep))] + slope(R, last, 50)
    behind = [(0, top[0][1] - 6)] + [(min(240, x + 5), y - 6) for x, y in top]
    s = fill(line([(0, 150), *behind, (240, 150)]) + "Z", mix(I, 45)) + fill(line([(0, 150), *top, (240, 150)]) + "Z", t.fade(0, 0, 0, 150, (0, "#3a416c", 1), (.5, LIT, 1), (1, BODY, 1)))
    s += dim(top, 2, .85) + dim(f"M0 {level:.1f}H240", 1.2, .4) + t.halo(x0, level, 48, P, .6, 34)
    # the wave. Inside, three and a half waves instead of the true eight, or it would blur; in the wall the true shape of the fading, but far too weak; outside the true lengths
    size, k, sign = 20, 3.5 * pi / R, -1
    left = lambda r: math.acos(math.sqrt(min(1, r / b))) - math.sqrt(max(0, r / b * (1 - r / b)))      # how much wall is still ahead (the bracket in the lesson's G)
    steep = 1.3 * math.sqrt(b / R - 1) / b / left(R)      # the share lost in each fm where the fading begins: 1.3 times the slope of left at R, over left(R)
    for _ in range(9): k = (3.5 * pi + math.atan(steep / k)) / R      # so the wave meets the wall just past a crest, with this same slope: no corner
    edge = size * abs(math.sin(k * R)); fade = lambda r: edge * math.exp(-1.3 * (1 - left(r) / left(R)))
    wave = sample(lambda r: (X(-r), level + fade(r)), x0 / wide, R, 10) + sample(lambda r: (X(r), level - size * sign * math.sin(k * r)), -R, R, 84)[1:] + sample(lambda r: (X(r), level - fade(r)), R, b, 30)[1:]
    n, turned = 90, 0; step = (last - b) / n
    for i in range(1, n + 1):
        r = b + step * i; turned += math.sqrt(2 * m * (E - K / (r - step / 2))) / hbarc * step; wave.append((X(r), level - fade(b) * math.cos(turned)))
    s += fill(line([(0, level), *wave, (240, level)]) + "Z", P, .25)
    return t.done(s, t.line(wave, P, 3.2), alpha(t, 207, level, 4.8))
PICTURES["out-through-the-wall"] = leak()
