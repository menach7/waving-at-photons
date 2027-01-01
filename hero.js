/* The home banner: a swarm of lights under northern lights, over a land of waves you can push.
   The lights spell the site's name, then a hand that waves, then all the other figures of ORDER, and the name again. It is one world:
   a wave in the land lifts the lights as it passes under them, and stirring the sky moves curtains and lights together.
   data-back on .hero sets the background, the same for the name and every figure, and may change at any time:
     now     bright northern lights and land; the name, the sand, the standing wave and the rings take the colours of the sky
     calm    (the default) faint slow northern lights, a few stars, a low muted land
     quiet   a smooth sky with a faint glow at the horizon, a lower and dimmer land
     plain   a soft gradient and nothing else
   The page can ask for a figure: hero.dispatchEvent(new CustomEvent("hero-show", { detail: "prism" })). It stays until "Next figure"
   (or a tap on the sky) or until Play is pressed after Pause. data-figures on .hero lists them, in order: [{ key, name }].
   If anything here fails, the plain words of the page stay (site.css, .hero without .lit).
   The functions in the first part are the physics; check.py tests them, and the order. */
(function () {
  "use strict";
  const TAU = 2 * Math.PI, clamp = (x, a, b) => (x < a ? a : x > b ? b : x);

  /* ---- the physics ---- */
  /* Vibration shape number m of a bar with both ends free, along s from -1 to 1. */
  function bar(m) {
    if (m === 0) return () => Math.SQRT1_2;
    if (m === 1) return (s) => s * Math.sqrt(1.5);
    const even = m % 2 === 0; let k = m * Math.PI / 2;
    for (let i = 0; i < 30; i++) k = even ? m / 2 * Math.PI - Math.atan(Math.tanh(k)) : (m - 1) / 2 * Math.PI + Math.atan(Math.tanh(k));
    const C = Math.cosh(k), c = Math.cos(k), Z = Math.sinh(k), z = Math.sin(k);
    if (even) { const q = Math.sqrt(C * C + c * c); return (s) => (C * Math.cos(k * s) + c * Math.cosh(k * s)) / q; }
    const q = Math.sqrt(Z * Z - z * z); return (s) => (Z * Math.sin(k * s) + z * Math.sinh(k * s)) / q;
  }
  /* A free square plate, after Ritz (1909): u_m(x) u_n(y) + sign u_n(x) u_m(y), with x and y from -1 to 1. Sand gathers where it is 0. */
  function plate([m, n, sign]) { const a = bar(m), b = bar(n); return (x, y) => a(x) * b(y) + sign * b(x) * a(y); }
  const PLATES = [[4, 2, -1], [5, 3, 1], [4, 0, 1], [6, 2, -1], [5, 1, -1], [6, 4, 1]];
  /* A standing wave with three loops, at the share q of its length and the time t. Nodes at q = 0, 1/3, 2/3 and 1. */
  const string = (q, t) => Math.sin(3 * Math.PI * q) * Math.cos(Math.PI * t);
  /* The height of a ring wave at the distance r from its source: wavelength L, phase t. It gets lower on its way out. */
  const ring = (r, L, t) => Math.min(1, 2 * r / L) / Math.sqrt(1 + r / (4 * L)) * Math.cos(TAU * r / L - t);
  /* The figures in the order they are shown: key, name, seconds on show, and what it looks like. Two of one look are never neighbours. */
  const ORDER = [
    ["title", "Waving at Photons", 7, ""], ["hand", "Waving hand", 8, "wave"],
    ["rainbow", "Rainbow", 8, ""], ["emwave", "Light wave flying", 9, "wave"], ["plate-0", "Sand on a plate, 1 of 6", 9.5, "sand"],
    ["clouds", "Electron clouds", 9, ""], ["corkscrew", "Corkscrew light", 9, "wave"], ["photons", "Photons one by one", 17, ""],
    ["string", "Standing wave", 8.5, "wave"], ["prism", "Prism", 9, ""], ["plate-1", "Sand on a plate, 2 of 6", 9.5, "sand"],
    ["packet", "Wave packet", 9, "wave"], ["magnet", "Magnet", 9, ""], ["rings", "Rings from two sources", 9.5, "wave"],
    ["pendulums", "Pendulum row", 10, ""], ["glassring", "Glass ring", 9, "wave"], ["plate-2", "Sand on a plate, 3 of 6", 9.5, "sand"],
    ["blackhole", "Black hole", 9, ""], ["sound", "Sound wave", 9, "wave"], ["hydrogen", "Colours of hydrogen", 8.5, ""],
    ["tunnel", "Tunnelling", 9.5, "wave"], ["bell", "Bell curve", 10, ""], ["ehf", "E = hf", 10, "wave"],
    ["plate-3", "Sand on a plate, 4 of 6", 9.5, "sand"], ["lens", "Lens", 9, ""], ["doppler", "Doppler effect", 10, "wave"],
    ["feynman", "Feynman diagram", 9, ""], ["qubit", "Quantum bit", 9.5, "wave"], ["plate-4", "Sand on a plate, 5 of 6", 9.5, "sand"],
    ["fibre", "Glass fibre", 9, ""], ["slits", "Waves through two gaps", 9.5, "wave"], ["knot", "Lissajous knot", 9, ""],
    ["antenna", "Antenna", 9.5, "wave"], ["uncertain", "Uncertainty", 9.5, ""], ["plate-5", "Sand on a plate, 6 of 6", 9.5, "sand"],
    ["laser", "Laser", 10, ""], ["draw", "Draw your own", 10, "wave"]];
  if (typeof module !== "undefined") { module.exports = { bar, plate, PLATES, string, ring, ORDER }; return; }

  /* ---- small helpers ---- */
  const mix = (a, b, t) => a + (b - a) * t, mix3 = (a, b, t) => [mix(a[0], b[0], t), mix(a[1], b[1], t), mix(a[2], b[2], t)];
  const rnd = (a, b) => a + Math.random() * (b - a), gauss = () => Math.random() + Math.random() + Math.random() + Math.random() - 2;
  const rgb = (c, a = 1) => `rgba(${c[0] | 0},${c[1] | 0},${c[2] | 0},${a.toFixed(3)})`;
  const sheet = (w, h) => { const s = document.createElement("canvas"); s.width = w; s.height = h; return s; };
  const ramp = (stops, t) => { const f = t * (stops.length - 1), k = Math.min(stops.length - 2, Math.floor(f)); return mix3(stops[k], stops[k + 1], f - k); };

  /* ---- the page around the picture ---- */
  const host = document.getElementById("hero"), box = host && host.closest(".hero"); if (!box) return;
  const cv = document.createElement("canvas"), c = cv.getContext("2d"); if (!c) return;      // without a canvas the plain words stay
  const words = box.querySelector(".welcome"), sub = words.querySelector(".sub"), lead = words.querySelector(".lead"), last = words.lastElementChild;
  const NAME = box.querySelector("h1").textContent.trim();
  const add = (tag, name, text, to) => { const e = document.createElement(tag); e.className = name; e.textContent = text; to.append(e); return e; };
  cv.setAttribute("aria-hidden", "true"); host.append(cv);
  const cap = add("p", "hero-cap", "", host), tools = add("div", "hero-tools", "", host), nextB = add("button", "", "Next figure", tools), pauseB = add("button", "", "Pause", tools);
  nextB.type = pauseB.type = "button";
  const small = add("span", "hero-name", NAME, sub); small.setAttribute("aria-hidden", "true");      // the name in small letters, while the lights show a figure

  const calm = matchMedia("(prefers-reduced-motion: reduce)"), system = matchMedia("(prefers-color-scheme: dark)");
  const p = { x: 0, y: 0, vx: 0, vy: 0, lx: 0, ly: 0, down: false, over: false }, art = { y: 0, h: 1 };      // the pointer; the strip of sky the lights live in
  let W = 0, H = 0, far = 1, sky = 1, clock = 0, quiet = 9, dark = false;      // far: where the land begins; sky: how far down the curtains hang

  /* ---- the backgrounds ---- clear: the figures have full colours of their own, in a strip of sky that words and land leave free; aurora: strength
     of the northern lights; glow: only near the horizon; pace: their speed, and that of the swell; high: height of the waves in the land;
     from: where the land begins, as a share of the height; stars: how many, how bright */
  const BACKS = {
    now: { clear: false, aurora: 1, glow: false, pace: 1, land: true, high: 1, from: .565, stars: [1, 1] },
    calm: { clear: true, aurora: .33, glow: false, pace: .4, land: true, high: .6, from: .69, stars: [.25, .5] },
    quiet: { clear: true, aurora: .28, glow: true, pace: .3, land: true, high: .4, from: .8, stars: [0, 0] },
    plain: { clear: true, aurora: 0, glow: false, pace: .3, land: false, high: 0, from: .69, stars: [0, 0] }
  };
  let mood = "calm", scene = BACKS.calm, air = 0;      // air: the clock of the sky and the land

  /* ---- colours: night on the dark page, dawn on the light one ---- */
  function land(stops, tint) {      // by height; each further row is tinted more by the light of the sky
    return Array.from({ length: TINTS }, (_, n) => Array.from({ length: COLS }, (_, q) => rgb(mix3(ramp(stops, q / (COLS - 1)), tint, n / (TINTS - 1) * .6))));
  }
  function column(stops) {      // one column of a curtain, from its top (0) to its lower edge (1)
    const s = sheet(1, 256), g = s.getContext("2d"), l = g.createLinearGradient(0, 0, 0, 256);
    for (const [at, col, a] of stops) l.addColorStop(at, rgb(col, a));
    g.fillStyle = l; g.fillRect(0, 0, 1, 256); return s;
  }
  /* The lights, all in one picture: across, the colours of the northern lights; down, warmer the faster a light moves. */
  const HUES = 18, HEATS = 6, CELL = 40;
  function dots(stops, hot, halo) {
    const s = sheet(HUES * CELL, HEATS * CELL), g = s.getContext("2d"), m = CELL / 2;
    for (let h = 0; h < HUES; h++) for (let k = 0; k < HEATS; k++) {
      const x = h * CELL, y = k * CELL, col = mix3(ramp(stops, h / (HUES - 1)), hot, k / (HEATS - 1)), f = g.createRadialGradient(x + m, y + m, 0, x + m, y + m, m);
      f.addColorStop(0, rgb(col)); f.addColorStop(.27, rgb(col)); f.addColorStop(.38, rgb(col, halo)); f.addColorStop(1, rgb(col, 0));
      g.fillStyle = f; g.fillRect(x, y, CELL, CELL);
    }
    return s;
  }
  /* Full colours, painted over the sky and not added to it, so that they never turn white. A place from 0 to 1 is in a row like that of
     the dots; from 400 to 680 it is a wavelength in nm; WHITE is white light (slate grey on the light page). */
  const ROW = 36, WAVES = 57, WHITE = 2;
  const inkOf = (q) => (q > 100 ? ROW + Math.round((clamp(q, 400, 680) - 400) / 5) : q === WHITE ? ROW + WAVES : Math.round(clamp(q, 0, 1) * (ROW - 1)));
  function inks(row, waves, white, halo) {
    const all = Array.from({ length: ROW }, (_, k) => ramp(row, k / (ROW - 1)));
    for (let k = 0, j = 0; k < WAVES; k++) {
      const nm = 400 + 5 * k; while (j < waves.length - 2 && nm > waves[j + 1][0]) j++;
      all.push(mix3(waves[j][1], waves[j + 1][1], (nm - waves[j][0]) / (waves[j + 1][0] - waves[j][0])));
    }
    all.push(white);
    const s = sheet(all.length * CELL, CELL), g = s.getContext("2d"), m = CELL / 2;
    all.forEach((col, k) => {
      const f = g.createRadialGradient(k * CELL + m, m, 0, k * CELL + m, m, m);
      f.addColorStop(0, rgb(col)); f.addColorStop(.34, rgb(col)); f.addColorStop(.46, rgb(col, halo)); f.addColorStop(1, rgb(col, 0));
      g.fillStyle = f; g.fillRect(k * CELL, 0, CELL, CELL);
    });
    return s;
  }
  const veilOf = (col) => column([[0, col, 0], [.3, col, .25], [.62, col, .85], [.8, col, .7], [1, col, 0]]);      // a soft curtain, without an edge
  const COLS = 64, TINTS = 10;
  const BRIGHT = [[30, 240, 110], [0, 225, 240], [60, 130, 255], [140, 85, 255], [225, 60, 240], [255, 50, 110], [255, 125, 30], [255, 205, 0]];
  const DEEP = [[0, 128, 52], [0, 118, 150], [10, 80, 215], [95, 40, 200], [165, 20, 165], [205, 10, 50], [200, 72, 0], [168, 104, 0]];
  const NIGHT = {
    row: BRIGHT,
    inks: inks(BRIGHT, [[400, [175, 50, 255]], [410, [165, 55, 255]], [435, [85, 85, 255]], [485, [0, 190, 255]], [510, [0, 235, 130]], [540, [70, 240, 40]], [580, [255, 225, 0]], [605, [255, 140, 0]], [640, [255, 40, 30]], [680, [255, 20, 40]]],
      [255, 255, 255], .26),
    soft: [[70, 225, 160], [60, 180, 225], [150, 95, 225]].map(veilOf),
    moods: {
      calm: { sky: ["#060a1c", "#0a1330", "#141a3c"], pal: land([[12, 18, 42], [18, 28, 58], [28, 42, 78], [42, 62, 100], [60, 86, 126], [84, 116, 156]], [50, 110, 120]) },
      quiet: { sky: ["#050817", "#080f26", "#0d1733"], pal: land([[9, 14, 32], [12, 19, 40], [17, 26, 52], [23, 35, 64], [31, 46, 78], [42, 60, 94]], [30, 70, 80]) },
      plain: { sky: ["#080d21", "#0b132c", "#0f1936"] }
    },
    sky: ["#050819", "#0e1d3e", "#43235a"], bright: 1, under: [5, 9, 22], body: [214, 232, 255],
    pal: land([[28, 18, 66], [58, 30, 112], [140, 44, 130], [235, 88, 92], [255, 176, 92], [255, 240, 190]], [80, 245, 170]),
    dots: dots([[140, 255, 185], [125, 246, 228], [146, 212, 255], [192, 182, 255], [240, 168, 255], [255, 164, 208], [255, 184, 150], [255, 224, 130]], [255, 226, 170], .26),
    cols: [
      column([[0, [190, 40, 90], 0], [.22, [170, 50, 120], .16], [.5, [50, 190, 150], .32], [.82, [90, 255, 160], .85], [.93, [170, 255, 190], .9], [.97, [255, 120, 190], .45], [1, [255, 90, 180], 0]]),
      column([[0, [120, 50, 210], 0], [.22, [130, 60, 220], .24], [.5, [60, 140, 220], .4], [.82, [60, 235, 200], .8], [.93, [150, 255, 225], .85], [.97, [200, 120, 255], .45], [1, [180, 90, 255], 0]]),
      column([[0, [210, 40, 120], 0], [.22, [200, 50, 140], .3], [.5, [150, 70, 220], .45], [.82, [90, 170, 240], .75], [.93, [150, 235, 235], .75], [.97, [255, 120, 190], .4], [1, [255, 90, 180], 0]])]
  };
  const DAWN = {
    row: DEEP,
    inks: inks(DEEP, [[400, [125, 0, 190]], [410, [120, 0, 200]], [435, [55, 35, 220]], [485, [0, 112, 190]], [510, [0, 130, 75]], [540, [30, 132, 0]], [580, [180, 118, 0]], [605, [210, 84, 0]], [640, [215, 10, 10]], [680, [190, 0, 20]]],
      [70, 80, 105], .12),
    soft: [[60, 180, 165], [90, 140, 225], [190, 120, 205]].map(veilOf),
    moods: {
      calm: { sky: ["#e3ecf7", "#eef2f7", "#f6efe8"], pal: land([[222, 226, 232], [208, 216, 226], [188, 202, 216], [166, 186, 206], [146, 168, 194], [124, 148, 180]], [150, 140, 200]) },
      quiet: { sky: ["#eef3f9", "#f3f5f8", "#f6f2ec"], pal: land([[232, 235, 239], [224, 229, 235], [213, 221, 230], [201, 212, 224], [188, 202, 217], [174, 190, 208]], [180, 176, 214]) },
      plain: { sky: ["#f1f4f9", "#f5f6f9", "#f7f5f2"] }
    },
    sky: ["#c6dbf1", "#e9eef2", "#f9d9bd"], bright: .8, under: [255, 250, 246], body: [44, 62, 140],
    pal: land([[226, 216, 206], [196, 208, 214], [128, 172, 190], [62, 122, 156], [228, 128, 82], [190, 62, 44]], [126, 78, 214]),
    dots: dots([[0, 92, 82], [0, 84, 122], [22, 68, 168], [80, 46, 178], [132, 28, 146], [164, 22, 92], [170, 40, 40], [152, 62, 0]], [186, 58, 8], .12),
    cols: [
      column([[0, [120, 80, 220], 0], [.22, [124, 84, 222], .26], [.5, [60, 120, 220], .42], [.82, [0, 165, 155], .85], [.93, [0, 150, 135], .9], [.97, [235, 70, 140], .6], [1, [235, 70, 140], 0]]),
      column([[0, [200, 70, 190], 0], [.22, [180, 76, 205], .28], [.5, [120, 86, 225], .45], [.82, [40, 130, 225], .8], [.93, [20, 110, 210], .85], [.97, [160, 70, 220], .5], [1, [160, 70, 220], 0]]),
      column([[0, [240, 100, 120], 0], [.22, [235, 90, 140], .3], [.5, [205, 80, 180], .45], [.82, [135, 86, 222], .75], [.93, [110, 80, 215], .8], [.97, [235, 90, 130], .5], [1, [235, 90, 130], 0]])]
  };

  /* ---- the sky, in bands across the banner. Curtains, lights and land all read these, which ties them together. ---- */
  const NB = 96, bands = () => new Float32Array(NB);
  const lit = bands(), stir = bands(), boost = bands();      // light from the waves below, from the hand, and all of it together
  const sway = bands(), swayV = bands();                     // how far the hand has pushed the sky sideways, px
  const lift = bands(), goal = bands();                      // how far the waves below lift the lights, px
  const tone = bands();                                      // the colour of the curtains, as a place in the row of dots
  const open = bands();                                      // 0 where the words lie on the land, which is kept calmer there; 1 where it is free
  const CARRY = .35;                                         // the lights follow the sideways push less than the curtains do, so that the name stays readable
  const band = (x) => clamp(x / W, 0, 1) * (NB - 1.001);
  const along = (f, x) => { const b = band(x), k = b | 0; return f[k] + (f[k + 1] - f[k]) * (b - k); };
  const veil = (r, s) => clamp(.62 + .55 * Math.sin(s * 3.1 - air * .32 + r * 2), .08, 1), DEPTH = [.85, .62, .46], TONE = [.04, .42, .72];
  let span = 1000, stars = [], pulses = [], near = 0, hx = 0, hy = 0, auto = 1.9, rain = .3;
  function tones() {
    for (let k = 0; k < NB; k++) {
      let sum = 0, all = 0;
      for (let r = 0; r < 3; r++) { const w = DEPTH[r] * veil(r, (k / (NB - 1) * W - sway[k]) / span + r * 3.7) ** 2; sum += w * TONE[r]; all += w; }
      tone[k] = sum / all;
    }
  }
  function pulse(x, a) { pulses.push({ x, a, t: 0 }); if (pulses.length > 5) pulses.shift(); }

  /* ---- the land: a sheet of springs, x across, z away from us (ZN near, ZF far) ---- */
  const F = 620, ZN = 2, ZF = 6;
  let nx = 0, nz = 0, cell = .12, X = 1, K = 1, hor = 0, u, v, ht, sx, sy, acc = 0, coarse = false;
  function push(x, z, a) {
    if (!scene.land) return;
    const ci = (x + X) / cell, cj = (z - ZN) / cell;
    for (let j = Math.max(1, Math.floor(cj - 5)); j < Math.min(nz - 1, cj + 6); j++)
      for (let i = Math.max(1, Math.floor(ci - 5)); i < Math.min(nx - 1, ci + 6); i++) v[j * nx + i] += a * Math.exp(-((i - ci) ** 2 + (j - cj) ** 2) / 5);
  }
  const under = (a) => { const z = clamp(K / Math.max(1, p.y - hor), ZN, ZF - .3); push((p.x - W / 2) * z / F, z, a); };      // push the land under the pointer
  const inSky = () => p.y < far - 4;

  function world(dt, fast) {
    const up = p.over && inSky(), e = 1 - Math.exp(-4 * dt);
    if (up && near < .02) { hx = p.x; hy = p.y; }
    near += ((up ? 1 : 0) - near) * e;
    if (up) { hx += (p.x - hx) * e; hy += (p.y - hy) * e; }
    if (p.over && fast > 8) {
      const way = Math.min(fast * dt, 24);      // pixels moved in this step
      if (up) {      // stirring the sky also ripples the land under it
        push((p.x - W / 2) * 4.6 / F, 4.6, -.001 * way);
        const k0 = band(p.x), wide = 86 * NB / W, shove = clamp(p.vx, -900, 900) * 3 * dt;
        for (let k = 0; k < NB; k++) { const q = Math.exp(-(((k - k0) / wide) ** 2)); stir[k] = Math.min(1, stir[k] + way * .012 * q); swayV[k] += shove * q; }
      } else under(-.0014 * way);
    }
    // left alone: drops on the land, and now and then a pulse along the lights
    rain -= dt; if (rain < 0) { push(rnd(-X * .6, X * .6), rnd(ZN + .8, ZF - .8), rnd(.035, .06)); rain = rnd(.7, 1.6); }
    auto -= dt; if (auto < 0 && quiet > 2) { pulse(rnd(.15, .85) * W, .7); auto = rnd(4, 7); }
    // the wave equation on a grid: the acceleration follows the curvature
    acc = Math.min(acc + dt, .06);
    while (acc > 1 / 60) {
      acc -= 1 / 60;
      for (let j = 1; j < nz - 1; j++) for (let i = 1; i < nx - 1; i++) { const k = j * nx + i; v[k] = (v[k] + .16 * (u[k - 1] + u[k + 1] + u[k - nx] + u[k + nx] - 4 * u[k])) * .988; }
      for (let k = 0; k < u.length; k++) u[k] = clamp(u[k] + v[k], -.42, .42);
    }
    for (const q of pulses) q.t += dt;
    pulses = pulses.filter((q) => q.t < 3.5);
    // what each band of the sky gets from the waves below it, from the hand and from the pulses
    const fade = Math.exp(-1.1 * dt);
    for (let k = 0; k < NB; k++) {
      const x = k / (NB - 1) * W; let top = 0, sum = 0, all = .05;
      for (let j = 1; j < nz - 1; j += 2) {
        const h = u[j * nx + clamp(Math.round(((x - W / 2) * (ZN + j * cell) / F + X) / cell), 0, nx - 1)], a = Math.abs(h);
        top = Math.max(top, a); sum += h * a; all += a;
      }
      goal[k] = clamp(sum / all * 110, -15, 15) * scene.high;      // the highest wave under this band counts most
      const want = clamp((top - .06) * 5, 0, 1); lit[k] += (want - lit[k]) * Math.min(1, dt * (want > lit[k] ? 7 : 1.4));
      stir[k] *= fade;
      let b = lit[k] * .8 + stir[k] * .5 + near * .5 * Math.exp(-(((x - hx) / 130) ** 2));
      for (const q of pulses) b += q.a * 1.1 * (1 - q.t / 3.5) * Math.exp(-(((Math.abs(x - q.x) - q.t * 300) / 60) ** 2));
      boost[k] = Math.min(1.6, b);
    }
    for (let k = 0; k < NB; k++) {
      const l = Math.max(0, k - 1), r = Math.min(NB - 1, k + 1);
      lift[k] += ((goal[l] + 2 * goal[k] + goal[r]) / 4 - lift[k]) * Math.min(1, dt * 10);
      swayV[k] += dt * (40 * (sway[l] + sway[r] - 2 * sway[k]) - 14 * sway[k] - 2.6 * swayV[k]);
    }
    for (let k = 0; k < NB; k++) sway[k] = clamp(sway[k] + swayV[k] * dt, -46, 46);
    tones();
  }

  /* ---- the lights ---- */
  let stage = 0, held = false;      // the place in ORDER; held: the page asked for this figure, so it stays
  let N = 0, dot = 1.4, kind = "title", plateNo = 0, t0 = 0, idle = 0, shown = 0, told = 1, settling = false;      // shown, told: how far the plate and the name are there
  let px, py, ox, oy, vx, vy, fx, fy, fa, al, del, dur, curl, heat, hue, slot;      // one value for each light
  let inkNo;                                                                        // and its full colour (-1: it takes the sky's)
  let qa, qb, qc, qd;                                                               // one value for each place in the figure
  let tx = 0, ty = 0, ta = 1, th = 0, tw = 0;      // a figure's answer: place, strength, its own colour, and how much that counts beside the sky's
  let field = null, lw = 0, lu = 0, lv = 0;        // the plate's shape on a grid, and its height and slope at a point

  const G = 121;
  function shape(mode) {
    const f = plate(mode), w = new Float32Array(G * G), wu = new Float32Array(G * G), wv = new Float32Array(G * G); let top = 0;
    for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) { const h = f(i / (G - 1) * 2 - 1, j / (G - 1) * 2 - 1); w[j * G + i] = h; top = Math.max(top, Math.abs(h)); }
    for (let k = 0; k < w.length; k++) w[k] /= top;
    for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) {
      const i0 = Math.max(0, i - 1), i1 = Math.min(G - 1, i + 1), j0 = Math.max(0, j - 1), j1 = Math.min(G - 1, j + 1);
      wu[j * G + i] = (w[j * G + i1] - w[j * G + i0]) * (G - 1) / (i1 - i0); wv[j * G + i] = (w[j1 * G + i] - w[j0 * G + i]) * (G - 1) / (j1 - j0);
    }
    return { w, wu, wv };
  }
  function look(a, b) {
    const x = clamp(a, 0, 1) * (G - 1.001), y = clamp(b, 0, 1) * (G - 1.001), i = x | 0, j = y | 0, f = x - i, g = y - j, k = j * G + i;
    const A = (1 - f) * (1 - g), B = f * (1 - g), C = (1 - f) * g, D = f * g, { w, wu, wv } = field;
    lw = w[k] * A + w[k + 1] * B + w[k + G] * C + w[k + G + 1] * D;
    lu = wu[k] * A + wu[k + 1] * B + wu[k + G] * C + wu[k + G + 1] * D;
    lv = wv[k] * A + wv[k + 1] * B + wv[k + G] * C + wv[k + G + 1] * D;
  }
  /* Sand hops where the plate moves, and so ends up where it is still. */
  function migrate(s, dt) {
    look(qa[s], qb[s]);
    const pull = 1.9 * dt * (lw - qc[s]) / (lu * lu + lv * lv + 3), hop = .2 * Math.abs(lw) * Math.sqrt(dt);
    let a = qa[s] - pull * lu + hop * gauss(), b = qb[s] - pull * lv + hop * gauss();
    if (a < 0) a = -a; if (a > 1) a = 2 - a; if (b < 0) b = -b; if (b > 1) b = 2 - b;
    qa[s] = a; qb[s] = b;
  }
  const TURN = -.42, CA = Math.cos(TURN), SA = Math.sin(TURN); let plateS = 0, tilt = .6;      // the plate lies at a slant; size() sees it flatter in a wide sky, so that it can be larger
  function onPlate(a, b, z) { const x = (a - .5) * plateS, y = (b - .5) * plateS; tx = W / 2 + x * CA - y * SA; ty = art.y + art.h / 2 + (x * SA + y * CA) * tilt - z; }
  const beat = () => Math.sin(clock * TAU * 2) * 5;

  /* The name: places spread evenly inside the letters, and a soft ground behind them that keeps them clear of the curtains. */
  let letters = null;
  const NAMED = .29;      // in full colours the name goes from green (0) to blue, here as a place in the row
  function spell() {
    const q = 2, w = Math.max(2, Math.round(W * q)), h = Math.max(2, Math.round(art.h * q)), cut = NAME.lastIndexOf(" "), rows = W < 620 && cut > 0 ? [NAME.slice(0, cut), NAME.slice(cut + 1)] : [NAME];
    const face = (z) => `700 ${z}px "Avenir Next", Avenir, "Segoe UI", "Helvetica Neue", Arial, sans-serif`;
    const s = sheet(w, h), g = s.getContext("2d", { willReadFrequently: true });
    g.font = face(100);
    const wide = Math.max(1, ...rows.map((r) => g.measureText(r).width)), z = Math.min(90 * w / wide, h * (rows.length > 1 ? (scene.clear ? .44 : .36) : scene.clear ? .78 : .56));
    const write = (to) => { to.font = face(z); to.textAlign = "center"; to.textBaseline = "alphabetic"; rows.forEach((r, i) => to.fillText(r, w / 2, h / 2 + z * .29 + (i - (rows.length - 1) / 2) * z * 1.08)); };
    write(g);
    const d = g.getImageData(0, 0, w, h).data, pts = [];
    let ink = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 120) ink++;
    if (ink < 300 || ink > w * h / 2) throw new Error("the letters cannot be read back from the canvas");      // some browsers hide what a canvas holds
    const strip = Math.max(2, Math.round(Math.sqrt(ink / N) * 1.6));
    for (let y0 = 0; y0 < h; y0 += strip) for (let x = 0; x < w; x++) for (let y = y0; y < Math.min(h, y0 + strip); y++) if (d[(y * w + x) * 4 + 3] > 120) pts.push(y * w + x);
    dot = clamp(Math.sqrt(ink / N) / q * .4, 1, 1.75);
    const ground = (T) => {
      const b = sheet(w, h), f = b.getContext("2d");
      if (scene.clear) {      // on a calm background only the letters themselves, in the colours of their lights
        const l = f.createLinearGradient(0, 0, w, 0); for (let k = 0; k < 5; k++) l.addColorStop(k / 4, rgb(ramp(T.row, NAMED * k / 4), .4));
        f.fillStyle = l; write(f); return b;
      }
      f.shadowColor = rgb(T.under); f.shadowBlur = z * .3; f.fillStyle = rgb(T.under, .62); write(f);
      f.shadowColor = "transparent"; f.fillStyle = rgb(T.body, .24); write(f); return b;
    };
    letters = { pts, w, h, q, night: ground(NIGHT), dawn: ground(DAWN) };
  }

  /* The figures: set() fills the places, at(s) says where place s is now. */
  const FIG = {
    title: {
      set() {
        const P = letters.pts, n = P.length;
        for (let s = 0; s < N; s++) { const k = P[Math.min(n - 1, Math.floor((s + Math.random()) * n / N))]; qa[s] = (k % letters.w) / letters.q; qb[s] = art.y + Math.floor(k / letters.w) / letters.q; }
        cap.textContent = "";
      },
      at(s) { tx = qa[s]; ty = qb[s]; ta = 1; th = NAMED * tx / W; tw = 0; }
    },
    plate: {
      set(keep) {
        const m = PLATES[plateNo]; field = shape(m);
        for (let s = 0; s < N; s++) { if (!keep) { qa[s] = Math.random(); qb[s] = Math.random(); } qc[s] = gauss() * .045; }
        cap.textContent = `Sand on a square plate, mode (${m[0]}, ${m[1]}) ${m[2] > 0 ? "+" : "\u2212"} (${m[1]}, ${m[0]})`;
      },
      at(s) {
        look(qa[s], qb[s]); onPlate(qa[s], qb[s], lw * beat() + Math.abs(lw) * 7 * Math.random());
        ta = 1; th = GOLD; tw = .7;      // one colour: sand has no height or phase to show
      }
    },
    string: {
      set() {
        for (let s = 0; s < N; s++) { qa[s] = (Math.floor(s / 6) + Math.random()) / Math.ceil(N / 6); qb[s] = .9 + .1 * (s % 6) / 5; qc[s] = gauss() * .9; qd[s] = Math.abs(string(qa[s], 0)); }
        cap.textContent = "A standing wave with three loops: the nodes stay still";
      },
      at(s) {
        const h = qb[s] * string(qa[s], clock - t0);
        tx = W * (.07 + .86 * qa[s]); ty = art.y + art.h * .5 - art.h * .45 * h + qc[s] + qd[s] * gauss() * .7;
        ta = .55 + .45 * qb[s]; th = .5 + .5 * h; tw = .75;      // gold at the crests, green in the troughs
      }
    },
    rings: {
      set() {
        for (let s = 0; s < N; s++) {      // spread evenly over an oval that fades out at its rim
          const a = ((s * .7548776662) % 1 - .5) * 2, b = ((s * .5698402910) % 1 - .5) * 2;
          qa[s] = a * W * .48; qb[s] = b * art.h * .94; qc[s] = clamp((1 - a * a - b * b) * 2.5, 0, 1);
        }
        cap.textContent = "Rings from two sources: bright where crests meet";
      },
      at(s) {
        const L = clamp(W * .085, 44, 88), a = L * .09, t = (clock - t0) * TAU * .55, x = qa[s], y = qb[s]; let h = 0, gx = 0, gy = 0;
        for (let k = -1; k < 2; k += 2) {      // each bit of water goes round: up and down, and to and fro a quarter of a beat later
          const dx = x - k * W * .15, r = Math.sqrt(dx * dx + y * y) + .01, z = a * ring(r, L, t + Math.PI / 2) / r;
          h += a * ring(r, L, t); gx -= z * dx; gy -= z * y;
        }
        tx = W / 2 + x + gx; ty = art.y + art.h * .5 + (y + gy) * .5 - h;
        const up = clamp(.45 + h / (2.2 * a), 0, 1); ta = (.16 + .84 * up) * qc[s]; th = up; tw = .8;
      }
    }
  };

  /* ---- the kit for the figures below ----
     A figure is an object with set() and at(s), like those above. It may also say:
       pure: true    its colours mean something exact: they are painted full and untouched (see inks), whatever the sky or the speed of a light;
       quick: true   its lights reach their places in half the time;
       draws: true   the pointer draws in the sky instead of pushing the lights; the figure then has pen(x, y, start). */
  const GREEN = 0, CYAN = .14, BLUE = .29, VIOLET = .43, ROSE = .74, GOLD = 1;      // places in the row of colours
  const spectrum = (q) => mix(660, 405, clamp(q, 0, 1));      // a wavelength in nm: from red (0) through yellow, green and blue to violet (1)
  const mid = () => art.y + art.h / 2, age = () => clock - t0;      // the middle line of the sky; seconds since the figure began
  const ends = (x) => clamp(Math.min(x, W - x) / 40, 0, 1);      // fades at the left and right edges
  function put(x, y, a, colour) { tx = x; ty = y; ta = a; th = colour; tw = 1; }
  /* The place at the share u of the way round a rectangle. */
  function frame(x0, y0, x1, y1, u) {
    const a = x1 - x0, b = y1 - y0; let d = u * 2 * (a + b);
    if (d < a) { tx = x0 + d; ty = y0; } else if ((d -= a) < b) { tx = x1; ty = y0 + d; } else if ((d -= b) < a) { tx = x1 - d; ty = y1; } else { tx = x0; ty = y1 - (d - a); }
  }
  /* A line is a list x, y, x, y ... with equal steps. share() gives it to the places from number `from` on, by length: qa is the line, qb the way along it. */
  function share(lines, from) {
    let all = 0, k = 0, gone = 0; for (const P of lines) all += P.length;
    for (let s = from; s < N; s++) {
      const d = (s - from + Math.random()) / (N - from) * all;
      while (k < lines.length - 1 && d >= gone + lines[k].length) gone += lines[k++].length;
      qa[s] = k; qb[s] = (d - gone) / lines[k].length;
    }
  }
  function ride(P, q) { const f = clamp(q, 0, 1) * (P.length / 2 - 1.001), i = f | 0, g = f - i, k = 2 * i; tx = mix(P[k], P[k + 2], g); ty = mix(P[k + 1], P[k + 3], g); }
  /* Places spread evenly, from left to right, in whatever paint(g) draws on a sheet as large as the lights' strip of sky. */
  function ink(paint) {
    const q = 2, w = Math.max(2, Math.round(W * q)), h = Math.max(2, Math.round(art.h * q)), g = sheet(w, h).getContext("2d", { willReadFrequently: true }), P = [];
    g.scale(q, q); paint(g);
    const d = g.getImageData(0, 0, w, h).data;
    for (let x = 0; x < w; x++) for (let y = 0; y < h; y++) if (d[(y * w + x) * 4 + 3] > 120) P.push(x / q, art.y + y / q);
    if (!P.length) throw new Error("nothing was painted for this figure");
    return P;
  }
  function onInk(P, s, q) { const k = 2 * Math.min(P.length / 2 - 1, Math.floor(q * P.length / 2)); qa[s] = P[k]; qb[s] = P[k + 1]; }
  const MATHS = '"STIX Two Text", "STIX Two Math", "Cambria Math", Georgia, "Times New Roman", serif';

  /* ---- the other figures ---- */
  Object.assign(FIG, {
    /* E up and down, B at right angles to it (towards us, drawn down and to the left), in step; E x B points to the right, the way it flies. */
    emwave: {
      pure: true,
      set() {
        for (let s = 0; s < N; s++) { const x = (s + Math.random()) / N, line = s % 4 < 2; qa[s] = line ? x : Math.round(x * W / 14) * 14 / W; qb[s] = s % 2; qc[s] = line ? 1 : Math.random(); }
        cap.textContent = "Light: an electric and a magnetic wave at right angles";
      },
      at(s) {
        const x = qa[s] * W, L = clamp(W * .3, 170, 380), a = qc[s] * art.h * .47 * Math.cos(TAU * (x / L - age() * .3)), on = ends(x) * (qc[s] === 1 ? 1 : .5);
        if (qb[s]) put(x, mid() - a, on, GOLD); else put(x - .62 * a, mid() + .42 * a, on, BLUE);
      }
    },
    /* Circular polarisation: the field keeps its length and turns once per wavelength. */
    corkscrew: {
      pure: true,
      set() {
        for (let s = 0; s < N; s++) { const x = (s + Math.random()) / N, line = s % 5 < 3; qa[s] = line ? x : Math.round(x * W / 13) * 13 / W; qc[s] = line ? 1 : Math.random(); }
        cap.textContent = "Circularly polarised light: the field turns like a corkscrew";
      },
      at(s) {
        const x = qa[s] * W, f = TAU * (x / clamp(W * .24, 150, 300) - age() * .3), a = qc[s] * art.h * .43, y = Math.cos(f), z = Math.sin(f);
        put(x - .3 * a * z, mid() - a * y + .14 * a * z, ends(x) * (.3 + .35 * (1 + z)) * (qc[s] === 1 ? 1 : .55), GOLD);      // one colour, as light of one wavelength has; brighter where it is nearer
      }
    },
    /* Hydrogen, l = n - 1, with r in units of the likeliest radius on the axis: the density is f^2 (r exp(1 - r))^(2l), at most 1. Like the shapes in a
       textbook, a cloud is drawn only where its density is above `cut`; it then ends at the radius `far`. The axis z lies level, as the sky is wide and low. */
    clouds: (() => {
      const KINDS = [      // size: the drawn radius, as a share of the height of the sky
        { l: 1, cut: .18, far: 2.95, size: .8, f: (y, z) => z },                        // 2p
        { l: 2, cut: .07, far: 2.66, size: .6, f: (y, z) => (3 * z * z - 1) / 2 },      // 3d z2: two lobes and a ring
        { l: 2, cut: .15, far: 2.33, size: .56, f: (y, z) => 2 * y * z }];              // 3d, four leaves
      let n = 1, fit = 1;
      return {
        pure: true,
        set() {
          n = clamp(Math.floor(W / (art.h * 1.5)), 1, 3); fit = Math.min(1, .47 * W / n / (art.h * .8));
          const row = [[1], [0, 1], [0, 1, 2]][n - 1];
          for (let s = 0; s < N; s++) {
            const { l, cut, far: end, size: big, f } = KINDS[row[s % n]], k = big / end; let x, y, z, w, d;
            do { x = rnd(-end, end); y = rnd(-end, end); z = rnd(-end, end); const r = Math.hypot(x, y, z) + 1e-6; w = f(y / r, z / r); d = w * w * (r * Math.exp(1 - r)) ** (2 * l); } while (d < cut || d < Math.random());
            qa[s] = x * k; qb[s] = y * k; qc[s] = z * k; qd[s] = (s % n + 1) * (w > 0 ? 1 : -1);
          }
          cap.textContent = ["An electron cloud of hydrogen: 3d", "Electron clouds of hydrogen, not to one scale: 2p and 3d", "Electron clouds of hydrogen, not to one scale: 2p and two kinds of 3d"][n - 1];
        },
        at(s) {      // the cloud rocks a little about the upright line, never so far that its lobes hide each other
          const R = art.h * fit, t = .28 * Math.sin(clock * .7), near = qa[s] * Math.cos(t) - qc[s] * Math.sin(t);
          put(W * (Math.abs(qd[s]) - .5) / n + R * (qc[s] * Math.cos(t) + qa[s] * Math.sin(t)), mid() - R * qb[s], clamp(.75 + .6 * near, .4, 1), qd[s] > 0 ? GOLD : BLUE);
        }
      };
    })(),
    /* The screen behind two slits, one light at a time: cos^2 fringes under the sinc^2 of one slit (slit distance = 6 slit widths). */
    photons: {
      pure: true, quick: true,
      set() {
        for (let s = 0; s < N; s++) {
          let x, e; do { x = rnd(-4.6, 4.6); e = Math.PI * x / 6 + 1e-6; } while (Math.random() > (Math.cos(Math.PI * x) * Math.sin(e) / e) ** 2);
          const q = (s * .6180339887) % 1;
          qa[s] = W * (.5 + .49 * x / 4.6); qb[s] = art.y + art.h * rnd(.02, .94); qd[s] = q < .45 ? .3 + 4.4 * q : 2.3 + 21.8 * (q - .45);      // when it lands: nearly half in the first 2.3 s, the rest up to 14 s
        }
        cap.textContent = "Behind two slits: photons land one by one and build stripes";
      },
      at(s) { const t = age() % 20, a = t - qd[s]; put(qa[s], qb[s], a < 0 ? 0 : clamp(a * 9, 0, 1) * clamp((20 - t) / .8, 0, 1), a < .4 ? GOLD : CYAN); }
    },
    /* A plane wave meets a wall with two gaps, at the heights c and -c. Behind it, let m be the mean of a point's distances to the gaps and e half their
       difference. The two ring waves add up to 2 cos(ke) cos(km - wt): so the crests are the ellipses m = const, half a wave later where cos(ke) < 0,
       and the strength belongs to e, that is, to the direction. Only crests are drawn. Each light keeps its e, chosen with the chance cos^2(ke), and
       rides out on a crest: many lights in the bright directions, none in the dark ones. */
    slits: (() => {
      let L = 1, wall = 0, c0 = 1;
      const reach = (e) => Math.min(Math.hypot(W - wall, c0), art.h * .5 * c0 / (Math.abs(e) + .001));      // the largest m still in the sky
      return {
        pure: true,
        set() {
          L = clamp(W * .06, 32, 70); wall = W * .2; c0 = art.h * .36;
          const top = reach(0);
          for (let s = 0; s < N; s++) {
            qc[s] = s < N * .08 ? 1 : s < N * .23 ? 2 : 0; qa[s] = Math.floor(Math.random() * 60); qd[s] = gauss();      // the wall, the wave before it, the rings
            if (qc[s] === 1) do qb[s] = rnd(-.5, .5) * art.h; while (Math.abs(Math.abs(qb[s]) - c0) < art.h * .07);
            else if (qc[s]) qb[s] = rnd(-.48, .46) * art.h;
            else do qb[s] = rnd(-.999, .999) * c0; while (Math.random() > Math.cos(TAU * qb[s] / L) ** 2 * (reach(qb[s]) / top) ** 1.5);
          }
          cap.textContent = "A wave through two gaps: strong in some directions, gone in others";
        },
        at(s) {
          const t = age() * .7, e = qb[s];
          if (qc[s] === 1) { put(wall + qd[s] * 2, mid() + e, .9, WHITE); return; }
          if (qc[s]) { const n = Math.ceil(wall / L), x = wall + L * ((qa[s] + t) % n - n) + qd[s]; put(x, mid() + e, x > 0 && x < wall ? .9 : 0, GOLD); return; }
          const n = Math.ceil(reach(e) / L) + 1, m = L * ((qa[s] + t) % n + (Math.cos(TAU * e / L) < 0 ? .5 : 0)) + qd[s];
          const x = wall + Math.sqrt(Math.max(0, (m * m - c0 * c0) * (1 - e * e / (c0 * c0)))), y = m * e / c0;
          put(x, mid() + y, x < W && Math.abs(y) < art.h * .49 ? clamp((m - c0) / (.3 * L), 0, 1) : 0, GOLD);
        }
      };
    })(),
    /* A bar magnet as two poles: the lines leave N, enter S, and close inside the bar. */
    magnet: (() => {
      let lines = [], a = 1, B = 1, D = 1, edge = 0, from = 0;
      return {
        pure: true,
        set() {
          a = W * .2; B = a + art.h * .08; D = art.h * .08; lines = []; edge = Math.round(N * .15); from = Math.round(N * .22);
          for (let i = 0; i < 22; i++) {
            const P = [], q = (i + .5) / 22 * TAU; let x = a + 6 * Math.cos(q), y = 6 * Math.sin(q), n = 0;
            while (n++ < 900 && Math.abs(x) < W / 2 + 20 && Math.abs(y) < art.h / 2 + 10 && Math.hypot(x + a, y) > 8) {
              P.push(W / 2 + x, mid() + y);
              const r = Math.hypot(x - a, y) ** 3, l = Math.hypot(x + a, y) ** 3, gx = (x - a) / r - (x + a) / l, gy = y / r - y / l, g = Math.hypot(gx, gy);
              x += 6 * gx / g; y += 6 * gy / g;
            }
            lines.push(P);
            if (Math.hypot(x + a, y) > 8) { const Q = []; for (let k = P.length - 2; k >= 0; k -= 2) Q.push(W - P[k], P[k + 1]); lines.push(Q); }      // it left the sky: its mirror image comes back in
          }
          share(lines, from);
          for (let s = 0; s < N; s++) { if (s < from) qb[s] = Math.random(); qc[s] = gauss() * .45; }
          cap.textContent = "The field of a bar magnet: from north to south, and back inside";
        },
        at(s) {
          if (s < edge) { frame(W / 2 - B, mid() - D, W / 2 + B, mid() + D, qb[s]); put(tx, ty, 1, tx > W / 2 ? ROSE : BLUE); return; }
          if (s < from) { const q = (qb[s] + age() * 25 / B) % 1; put(W / 2 + (2 * q - 1) * B, mid() + qc[s] * D, .7, q > .5 ? ROSE : BLUE); return; }
          const P = lines[qa[s]]; ride(P, (qb[s] + age() * 50 / (3 * P.length)) % 1);
          const x = tx - W / 2, y = ty - mid(), n = Math.hypot(x - a, y), z = Math.hypot(x + a, y);
          put(tx + qc[s], ty, Math.abs(x) < B && Math.abs(y) < D ? 0 : 1, mix(ROSE, BLUE, n / (n + z)));
        }
      };
    })(),
    /* Hertz's field lines of a small upright dipole: sin^2(q) (sin w + cos w / kr) = c, with w = kr - time. Each place solves this for kr. */
    antenna: (() => {
      let M = 1, L = 1;
      return {
        pure: true,
        set() {
          L = clamp(art.h * .8, 110, 190); M = Math.ceil(W / 2 / L) + 1;
          for (let s = 0; s < N; s++) {
            const rod = s < N * .05; qa[s] = rod ? -1 : s % M; qb[s] = rnd(-1, 1);
            qc[s] = rod ? gauss() * 1.6 : [.3, .62, .9][Math.floor(Math.random() * 3)] * (Math.random() < .5 ? -1 : 1); qd[s] = Math.floor(Math.random() * 4);
          }
          cap.textContent = "A small antenna: loops of electric field break off and fly away";
        },
        at(s) {
          const t = age() * .32;
          if (qa[s] < 0) { put(W / 2 + qc[s], mid() + qb[s] * art.h * .15, 1, mix(BLUE, GOLD, .5 - .5 * qb[s] * Math.cos(TAU * t))); return; }
          const w = TAU * ((qa[s] + t) % M) + (qc[s] < 0 ? Math.PI : 0), b = Math.abs(qc[s]), back = qd[s] % 2 > .5; let r = w + 1.5, C = 0;
          for (let i = 0; i < 4; i++) {      // r is kr, C the cosine of the angle from the rod, kept inside the loop and inside the sky
            const A = Math.sqrt(1 + 1 / (r * r)); C = Math.sin(qb[s] * Math.PI / 2) * Math.min(Math.sqrt(1 - b / A), art.h * .5 * TAU / (L * r));
            const e = Math.asin(clamp(b / ((1 - C * C) * A), 0, 1)); r = Math.max(.3, w + (back ? Math.PI - e : e) - Math.atan(1 / r));
          }
          const R = r * L / TAU, x = W / 2 + (qd[s] > 1.5 ? 1 : -1) * R * Math.sqrt(Math.max(0, 1 - C * C));
          put(x, mid() - R * C, clamp((r - 1.2) / 1.5, 0, 1) * ends(x) * (1 - .4 * clamp(2 * R / W, 0, 1)), qc[s] > 0 ? GOLD : BLUE);
        }
      };
    })(),
    /* Snell's law at both faces of an equal-sided prism, for each colour. The index runs from 1.30 (red) to 1.48 (violet), a wider spread than in glass. */
    prism: {
      pure: true,
      set() {
        for (let s = 0; s < N; s++) { qa[s] = s < N * .14 ? -1 : Math.random(); qb[s] = Math.random(); qc[s] = gauss() * .5; }
        cap.textContent = "A prism: white light is all the colours together";
      },
      at(s) {
        const S = art.h * .98, d = S * .288675, A = Math.PI / 6, cA = Math.cos(A), x0 = W * .34, y0 = art.y + art.h * .62;      // d: from the middle of the prism to a face
        if (qa[s] < 0) {
          const k = Math.min(2, qb[s] * 3 | 0), f = qb[s] * 3 - k, vx = [0, S / 2, -S / 2, 0], vy = [-2 * d, d, d, -2 * d];
          put(x0 + mix(vx[k], vx[k + 1], f), y0 + mix(vy[k], vy[k + 1], f), .6, WHITE); return;
        }
        const n = mix(1.3, 1.48, qa[s]), g = qc[s] * 4, up = Math.min(.26, Math.atan(1.06 * art.h / W)), ex = -d * cA + g * .5, ey = d * .5 + g * cA;      // where it enters; y is up here
        const a1 = Math.asin(Math.sin(up + A) / n) - A, a2 = A + Math.asin(clamp(n * Math.sin(a1 - A), -1, 1));      // its direction inside, and behind
        const l1 = (x0 + ex) / Math.cos(up), l2 = (d - ex * cA - ey * .5) / Math.cos(a1 - A), qx = ex + l2 * Math.cos(a1), qy = ey + l2 * Math.sin(a1);
        const l3 = Math.min((W - x0 - qx) / Math.cos(a2), (art.h * .38 + qy) / Math.max(.02, -Math.sin(a2))), all = l1 + n * l2 + l3;
        let w = (qb[s] * all + age() * 150) % all, x, y;      // slower in the glass
        const col = w < l1 ? WHITE : spectrum(qa[s]);      // white until it enters the glass
        if (w < l1) { x = ex - (l1 - w) * Math.cos(up); y = ey - (l1 - w) * Math.sin(up); }
        else if ((w -= l1) < n * l2) { x = ex + w / n * Math.cos(a1); y = ey + w / n * Math.sin(a1); }
        else { w -= n * l2; x = qx + w * Math.cos(a2); y = qy + w * Math.sin(a2); }
        put(x0 + x, y0 - y, 1, col);
      }
    },
    /* Falling drops shine in the colour of the angle at which we see them: 42 degrees for red, 40.6 for violet; the second bow, from 50 degrees on, is reversed. */
    rainbow: {
      pure: true,
      set() {
        for (let s = 0; s < N; s++) { qa[s] = (s + Math.random()) / N; qb[s] = Math.random(); qc[s] = s % 4 ? 1 : 0; }
        cap.textContent = "A rainbow: each falling drop shows the colour of its angle";
      },
      at(s) {
        const up = art.h * .8, half = W * .46, R = (half * half + up * up) / (2 * up), wide = Math.max(R * .043, 14), y0 = art.y + art.h * .1 + R;      // on a phone a little wider than real
        const dx = (qa[s] - .5) * W, arc = y0 - Math.sqrt(Math.max(0, R * R - dx * dx)), win = wide * 1.5, fall = age() * 55;
        const y = qc[s] ? arc - wide * .15 + (qb[s] + fall / win) % 1 * win : art.y + (qb[s] + fall / art.h) % 1 * art.h;      // most drops fall through the bow, some anywhere
        const r = Math.hypot(dx, y0 - y), q = (R - r) / wide, z = (r - 1.2 * R) / (1.6 * wide);
        if (q >= 0 && q <= 1) put(W / 2 + dx, y, 1, spectrum(q));
        else if (z >= 0 && z <= 1) put(W / 2 + dx, y, .5, spectrum(z));
        else put(W / 2 + dx, y, q > 1 ? .2 : .07, WHITE);      // brighter inside the bow than outside it
      }
    },
    /* The visible lines of hydrogen, in their true places from 395 to 675 nm, over a faint full spectrum. */
    hydrogen: {
      pure: true,
      set() {
        const LINES = [[656.3, .4], [486.1, .68], [434, .87], [410.2, 1]];
        for (let s = 0; s < N; s++) {
          const r = Math.random(); qa[s] = s % 6 ? LINES.find((l) => r <= l[1])[0] : rnd(395, 675);
          qb[s] = Math.random(); qc[s] = s % 6 ? gauss() * 5 : 0; qd[s] = Math.random();
        }
        cap.textContent = "Hydrogen's own colours: violet, blue-violet, cyan-blue and red";
      },
      at(s) {      // each light is a photon that flashes, fades, and comes again at another height
        const n = Math.floor(qd[s] + age() * .3), f = qd[s] + age() * .3 - n;
        put(W * (.04 + .92 * (qa[s] - 395) / 280) + qc[s], art.y + art.h * (.02 + .94 * ((qb[s] + n * .6180339887) % 1)), (s % 6 ? 1 : .35) * (1 - f * f) * clamp(f * 12, 0, 1), qa[s]);      // its colour is its wavelength
      }
    },
    /* A ring seen from a little above, with a whole number of waves round it, fed by a straight guide in front that runs the same way. */
    glassring: {
      pure: true,
      set() {
        for (let s = 0; s < N; s++) { qa[s] = Math.random(); qb[s] = gauss(); qc[s] = s < N * .22 ? 1 : 0; }
        cap.textContent = "Light circling in a glass ring: a whole number of waves fits";
      },
      at(s) {
        const m = W < 620 ? 16 : 40, A = W * .44, B = art.h * .29, y0 = mid() - art.h * .08, w = age() * TAU * .8;
        if (qc[s]) { const x = (qa[s] - .5) * W, h = Math.cos(m * x / A - w); put(W / 2 + x, y0 + B + art.h * .16 - art.h * .05 * h + qb[s] * 1.4, ends(W / 2 + x), h > 0 ? GOLD : BLUE); return; }      // crests gold, troughs blue, nothing between: it is light of one wavelength
        const f = qa[s] * TAU - age() * .1, front = Math.sin(f), h = Math.cos(m * f + w), r = 1 + qb[s] * .016;
        put(W / 2 + A * r * Math.cos(f), y0 + B * r * front - art.h * (.05 + .02 * front) * h, .68 + .32 * front, h > 0 ? GOLD : BLUE);
      }
    },
    /* Two mirrors and a beam between them. The light doubles about once a second until it is steady; a part leaves through the right mirror. */
    laser: {
      pure: true,
      set() {
        const n = Math.round(W * 1.5 / 34), out = Math.max(2, Math.round(W * .2 / 34));
        for (let s = 0; s < N; s++) {
          qd[s] = s < N * .1 ? 0 : s % 8 ? 1 : 2; qa[s] = qd[s] === 2 ? Math.floor(Math.random() * out) / out : Math.floor(Math.random() * n) / n;      // in ranks: photons made in step
          qb[s] = qd[s] ? gauss() * .8 : rnd(-1, 1); qc[s] = qd[s] ? (s * .6180339887) % 1 : gauss();
        }
        cap.textContent = "A laser: between two mirrors, light makes excited atoms add more light in step";
      },
      at(s) {
        const x1 = W * .05, x2 = W * .8, D = x2 - x1, y = qb[s];
        if (!qd[s]) { put((s % 2 ? x1 + art.h * .1 * y * y : x2 - art.h * .1 * y * y) + qc[s] * 1.6, mid() + y * art.h * .46, 1, CYAN); return; }
        const t = age() % 16, on = qc[s] < .04 * 2 ** t ? clamp((16 - t) / .8, 0, 1) : 0, go = age() * 150; let x;
        if (qd[s] === 2) x = x2 + (qa[s] + go / (W - x2)) % 1 * (W - x2); else { const q = (qa[s] + go / (2 * D)) % 1; x = x1 + D * (q < .5 ? 2 * q : 2 - 2 * q); }
        put(x, mid() + y * art.h * .13 * Math.sqrt(1 + ((x - (x1 + x2) / 2) / (D * .32)) ** 2), on, ROSE);
      }
    },
    /* The exact free Gaussian packet: it moves at v, its crests at v/2, and it widens by sqrt(1 + (t/T)^2) with T = 2 s^2 k / v. */
    packet: {
      pure: true,
      set() {
        for (let s = 0; s < N; s++) { qa[s] = 6.8 * ((s + Math.random()) / N - .5); qb[s] = s % 5 ? .2 + .8 * (s % 5) / 4 : 0; qc[s] = s % 2 ? 1 : -1; }
        cap.textContent = "A wave packet: a free particle travels and spreads out";
      },
      at(s) {
        const t = age() % 8.8, v = W * .13, s0 = W * .055, k = TAU / clamp(W * .05, 26, 64), b = t * v / (2 * s0 * s0 * k), wide = Math.sqrt(1 + b * b), g = qa[s], z = g * s0 * wide;
        const top = Math.exp(-g * g / 4) / Math.sqrt(wide), h = Math.cos(k * (z + v * t / 2) + g * g * b / 4 - Math.atan(b) / 2), x = W * .1 + v * t + z;
        put(x, mid() - art.h * .47 * top * (qb[s] ? qb[s] * h : qc[s]), (qb[s] ? .15 + .85 * top : .45 * top) * clamp(t * 3, 0, 1) * clamp((8.8 - t) * 2, 0, 1) * (x > 0 && x < W ? 1 : 0), .5 + .5 * h);
      }
    },
    /* A plane wave meets a wall twice as high as its energy (so the decay rate inside equals k): the exact answer, wall from 0 to d, C = cosh kd. */
    tunnel: {
      pure: true,
      set() {
        for (let s = 0; s < N; s++) { qa[s] = (s + Math.random()) / N; qb[s] = .2 + .8 * (s % 5) / 4; qc[s] = s % 10 ? 0 : 1; qd[s] = Math.random(); }
        cap.textContent = "Tunnelling: a part of the wave comes out behind the wall";
      },
      at(s) {
        const k = TAU / clamp(W * .11, 60, 130), d = 1.6 / k, x0 = W * .52, w = age() * TAU * .55, C = Math.cosh(1.6), T = Math.tanh(1.6), x = qa[s] * W - x0; let h, chance;
        if (qc[s]) { frame(x0, art.y + art.h * .03, x0 + d, art.y + art.h * .95, qd[s]); put(tx, ty, 1, ROSE); return; }
        if (x < 0) { h = Math.cos(k * x - w) - T * Math.sin(k * x + w); chance = 1 + T * T - 2 * T * Math.sin(2 * k * x); }
        else if (x < d) { const q = k * (x - d); h = (Math.cosh(q) * Math.cos(w) + Math.sinh(q) * Math.sin(w)) / C; chance = Math.cosh(2 * q) / (C * C); }
        else { h = Math.cos(k * (x - d) - w) / C; chance = 1 / (C * C); }
        put(x0 + x, mid() - art.h * .24 * h * qb[s], ends(x0 + x) * (.45 + .55 * qb[s]), mix(BLUE, GOLD, clamp(chance / 3.7, 0, 1)));
      }
    },
    /* Pendulum number k makes 22 + k swings in 30 s, so its length goes as 1/(22 + k)^2. They swing towards us and away; we look down at a slant. */
    pendulums: {
      pure: true,
      set() {
        const n = W < 620 ? 9 : 17;
        for (let s = 0; s < N; s++) {
          const part = s % 12; qa[s] = Math.floor(Math.random() * n); qd[s] = part === 0 ? 0 : part < 5 ? 1 : 2;      // the beam, the strings, the bobs
          const r = Math.sqrt(Math.random()), f = rnd(0, TAU); qb[s] = qd[s] === 2 ? r * Math.cos(f) : Math.random(); qc[s] = qd[s] === 2 ? r * Math.sin(f) : gauss() * .7;
        }
        cap.textContent = "A row of pendulums, each a little quicker than the last";
      },
      at(s) {
        const n = W < 620 ? 9 : 17, top = art.y + art.h * .14;
        if (!qd[s]) { put(W * (.02 + .96 * qb[s]), top + qc[s], .8, VIOLET); return; }
        const far = art.h * .21, k = 22 + qa[s], l = art.h * .96 * (22 / k) ** 2, z = far * Math.cos(TAU * k * age() / 30), y = .62 * Math.sqrt(l * l - z * z) + .78 * z;
        const x = W * (qa[s] + .5) / n, r = Math.min(W / n * .3, art.h * .075) * (1 + .25 * z / far), col = mix(BLUE, GOLD, .5 + .5 * z / far);
        if (qd[s] === 1) put(x + qc[s], top + y * qb[s], .45, col); else put(x + qb[s] * r, top + y + qc[s] * r, 1, col);
      }
    },
    /* Three vibrations at right angles, 3 : 5 : 7, turned about the long axis. */
    knot: {
      pure: true,
      set() { for (let s = 0; s < N; s++) { qa[s] = (s + Math.random()) / N * TAU; qb[s] = gauss(); } cap.textContent = "Three vibrations, 3 : 5 : 7, tie a Lissajous knot"; },
      at(s) {
        const f = qa[s] + age() * .05, a = age() * .35, y = Math.cos(5 * f + .2), z = Math.cos(7 * f), near = (y * Math.sin(a) + z * Math.cos(a)) / Math.SQRT2;
        put(W * (.5 + .47 * Math.cos(3 * f + .7)), mid() - art.h * .34 * (y * Math.cos(a) - z * Math.sin(a)) + qb[s], .62 + .38 * near, mix(BLUE, GOLD, .5 + .5 * near));
      }
    },
    /* Rays drawn as dashes that start level. The glass holds the middle ones up longest, so that all of them reach the focus at the same moment. */
    lens: {
      pure: true,
      set() {
        const n = Math.round(W / 26);
        for (let s = 0; s < N; s++) { qc[s] = s % 9 ? 0 : 1; qa[s] = qc[s] ? Math.random() : (Math.floor(Math.random() * n) + .5 * Math.random()) / n; qb[s] = Math.round(rnd(-7.49, 7.49)) / 7; }
        cap.textContent = "A lens: all the light meets at the focus, at the same moment";
      },
      at(s) {
        const x0 = W * .34, f = W * .33, top = art.h * .45, thick = art.h * .12;
        if (qc[s]) { const q = 4 * qa[s], y = q < 2 ? q - 1 : 3 - q; put(x0 + (q < 2 ? 1 : -1) * thick * (1 - y * y), mid() + y * top * 1.03, 1, BLUE); return; }
        const y = qb[s] * top, t = thick * (1 - qb[s] ** 2), l = Math.hypot(f - t, y), wait = Math.hypot(f, top) - t - l, x = (qa[s] + age() * 110 / W) % 1 * W - x0;      // t: half the glass on this ray
        if (x < -t) put(x0 + x, mid() + y, ends(x0 + x), CYAN);
        else if (x < t + wait) put(x0 - t + 2 * t * (x + t) / (2 * t + wait + .001), mid() + y, 1, CYAN);
        else { const g = (x - t - wait) / l; put(x0 + t + (f - t) * g, mid() + y * (1 - g), 1, CYAN); }      // a lens does not change the colour of light
      }
    },
    /* A driven quantum bit: its arrow goes over the top (0) and the bottom (1) of the sphere. To the right, the height of its tip in the time before now. */
    qubit: (() => {
      const LEAN = .3, SIDE = .5, cL = Math.cos(LEAN), sL = Math.sin(LEAN), cS = Math.cos(SIDE), sS = Math.sin(SIDE);
      return {
        pure: true,
        set() {
          for (let s = 0; s < N; s++) {      // 0 rim, 1 equator, 2 the arrow's circle, 3 its shaft, 4 its head, 5 the curve
            const g = s % 20; qd[s] = g < 3 ? 0 : g < 5 ? 1 : g < 7 ? 2 : g < 9 ? 3 : g < 10 ? 4 : 5; qa[s] = Math.random(); qb[s] = .25 + .75 * (Math.floor(s / 20) % 4) / 3; qc[s] = gauss();
          }
          cap.textContent = "A quantum bit turning from 0 to 1 and back";
        },
        at(s) {
          const R = art.h * .44, x0 = Math.max(R + 12, W * .17), t = age() * TAU * .22, g = qd[s], q = qa[s];
          if (g === 5) {
            const from = x0 + R + W * .05, x = q * (W * .98 - from), h = Math.cos(t - TAU * x / clamp(W * .2, 110, 240));
            put(from + x, mid() - R * cL * h * qb[s] + qc[s], .4 + .6 * qb[s], mix(BLUE, GOLD, .5 + .5 * h * qb[s])); return;
          }
          const f = q * TAU, X = Math.sin(t) * cS, Y = Math.cos(t) * cL + Math.sin(t) * sS * sL;      // the tip, as we see it, up positive
          if (g === 0) put(x0 + R * Math.cos(f), mid() - R * Math.sin(f), .55, VIOLET);
          else if (g === 1) put(x0 + R * Math.cos(f), mid() - R * Math.sin(f) * sL, .5, VIOLET);
          else if (g === 2) put(x0 + R * Math.sin(f) * cS, mid() - R * (Math.cos(f) * cL + Math.sin(f) * sS * sL), .5, mix(BLUE, GOLD, .5 + .5 * Math.cos(f)));
          else if (g === 3) put(x0 + R * X * q + qc[s] * 1.5, mid() - R * Y * q + qc[s] * .8, 1, mix(BLUE, GOLD, .5 + .5 * Math.cos(t)));
          else { const l = Math.hypot(X, Y), b = .24 * q, w = .5 * b * clamp(qc[s] * 2, -1, 1), dx = X / l, dy = Y / l; put(x0 + R * (X - b * dx - w * dy), mid() - R * (Y - b * dy + w * dx), 1, mix(BLUE, GOLD, .5 + .5 * Math.cos(t))); }
        }
      };
    })(),
    /* Each light is knocked left or right 24 times (the 24 bits in qd) and lands on the pile of its bin: the binomial law, close to a bell curve. */
    bell: (() => {
      const ones = (n) => { let k = 0; for (; n; n &= n - 1) k++; return k; };
      return {
        pure: true,
        set() {
          const pile = new Int32Array(25);
          for (let s = 0; s < N; s++) { qd[s] = Math.floor(Math.random() * 2 ** 24); const k = ones(qd[s] | 0); qa[s] = k - 12; qb[s] = pile[k]++ + .5; qc[s] = rnd(-.46, .46); }
          cap.textContent = "A bell curve: 24 random knocks, left or right, for each light";
        },
        at(s) {      // the last ones land after about 8 s, so that the whole bell is seen before the next figure
          const t = age() % 22, wide = W / 19, fall = (t - (s / N - .3) * 9.5) * art.h * .9, rest = art.h * (.95 - .64 * qb[s] / (.1612 * N)), on = clamp((22 - t) / .8, 0, 1);      // .1612: the share of the middle bin
          if (fall < 0) { put(W / 2, art.y, 0, CYAN); return; }
          if (fall >= rest) { const z = Math.abs(qa[s]) / 2.449; put(W / 2 + (qa[s] + qc[s]) * wide, art.y + rest, on, z < 1 ? GOLD : z < 2 ? ROSE : BLUE); return; }
          const r = clamp(fall / (art.h * .27), 0, 1) * 24, n = Math.min(23, r | 0), bits = qd[s] | 0, k = ones(bits & ((1 << n) - 1)) + (r - n) * ((bits >> n) & 1);
          put(W / 2 + (k - r / 2 + qc[s] * r / 24) * wide, art.y + fall, on, CYAN);
        }
      };
    })(),
    /* Three rays, traced step by step and mirrored at the walls of a gently bent fibre. All stay flatter than the limit for glass in air (48 degrees). */
    fibre: (() => {
      const bend = () => Math.min(art.h * .1, W * W * 2e-5);      // never too tight, so that the rays stay below the limit on a phone too
      const axis = (x) => art.y + art.h * .49 + bend() * Math.sin(TAU * 1.5 * x / W), slope = (x) => bend() * TAU * 1.5 / W * Math.cos(TAU * 1.5 * x / W);
      let lines = [], from = 0;
      return {
        pure: true,
        set() {
          const b = art.h * .3; from = Math.round(N * .26); lines = [];
          for (const a of [.16, .33, .5]) {
            const P = []; let x = -8, y = axis(-8), dx = Math.cos(a), dy = Math.sin(a);
            for (let n = 0; n < 3000 && x < W + 8; n++) {
              P.push(x, y); x += 4 * dx; y += 4 * dy;
              const off = y - axis(x), m = slope(x), side = Math.sign(off);
              if (Math.abs(off) > b && (dy - m * dx) * side > 0) { const k = 2 * (dx + m * dy) / (1 + m * m); dx = k - dx; dy = k * m - dy; y = axis(x) + side * b; }
            }
            lines.push(P);
          }
          share(lines, from);
          for (let s = 0; s < N; s++) { if (s < from) { qa[s] = Math.random(); qb[s] = s % 2 ? 1 : -1; } qc[s] = gauss() * 1.3; }
          cap.textContent = "Light in a glass fibre: mirrored at the wall, again and again";
        },
        at(s) {
          if (s < from) { const x = qa[s] * W; put(x, axis(x) + qb[s] * art.h * .315 + qc[s] * .5, .75, BLUE); return; }
          const P = lines[qa[s]]; ride(P, (qb[s] + age() * 130 / (2 * P.length)) % 1); put(tx, ty + qc[s], 1, GOLD);      // one colour: the rays differ only in their angle
        }
      };
    })(),
    /* Light paths round a black hole of mass m (a length): each is pulled by 3 m b^2 / r^4, which gives the exact Schwarzschild orbits. */
    blackhole: (() => {
      let lines = [], cols = [], from = 0;
      return {
        pure: true,
        set() {
          const m = art.h * .04, x0 = W * .36; lines = []; cols = []; from = Math.round(N * .07);
          for (let i = -9; i <= 9; i++) {
            const P = [], b = i / 9 * art.h * .47; let x = -x0 - 8, y = b, dx = 1, dy = 0, r = Math.hypot(x, y);
            for (let n = 0; n < 2500 && r > 2 * m && x < W - x0 + 8 && x > -x0 - 30 && Math.abs(y) < art.h * .6; n++) {
              P.push(x0 + x, mid() + y);
              const g = -6 * m * b * b / r ** 5; dx += g * x; dy += g * y; x += 2 * dx; y += 2 * dy; r = Math.hypot(x, y);
            }
            lines.push(P); cols.push(r <= 2 * m ? ROSE : CYAN);      // swallowed, or only bent
          }
          share(lines, from);
          for (let s = 0; s < N; s++) { if (s < from) qb[s] = rnd(0, TAU); qc[s] = gauss() * .6; }
          cap.textContent = "Light passing a black hole: bent, or swallowed";
        },
        at(s) {
          if (s < from) { const r = art.h * .08 + qc[s], f = qb[s]; put(W * .36 + r * Math.cos(f), mid() + r * Math.sin(f), 1, VIOLET); return; }      // it stands still: this hole does not spin
          const P = lines[qa[s]]; ride(P, (qb[s] + age() * 130 / P.length) % 1); put(tx, ty + qc[s], 1, cols[qa[s]]);
        }
      };
    })(),
    /* A source at 0.42 of the wave speed. Every ring stays centred where it was sent out. */
    doppler: {
      pure: true,
      set() {
        const n = Math.ceil(W * .9 / clamp(W * .075, 28, 90));
        for (let s = 0; s < N; s++) { qa[s] = s < N * .04 ? -1 : s % n; qb[s] = rnd(-1, 1); qc[s] = Math.random() < .5 ? -1 : 1; qd[s] = gauss(); }
        cap.textContent = "The Doppler effect: short waves ahead, long waves behind";
      },
      at(s) {
        const t = age() % 14, v = W * .075, speed = v / .42, L = clamp(W * .075, 28, 90), n = Math.ceil(W * .9 / L), on = clamp((14 - t) * 2, 0, 1), x0 = -W * .05;
        if (qa[s] < 0) { put(x0 + v * t + qd[s] * 4, mid() + qb[s] * 5, on, GOLD); return; }
        const a = (t + qa[s] * L / speed) % (n * L / speed), r = speed * a, f = qb[s] * Math.asin(Math.min(1, art.h * .5 / (r + .01))), x = x0 + v * (t - a) + qc[s] * r * Math.cos(f);
        put(x, mid() + r * Math.sin(f), x > 0 && x < W ? on * (1 - .75 * r / (W * .9)) : 0, spectrum(.5 + .48 * qc[s] * Math.cos(f)));
      }
    },
    /* Air: each light swings to and fro along x; where neighbours come closer the pressure is high. */
    sound: {
      pure: true,
      set() { for (let s = 0; s < N; s++) { qa[s] = (s * .7548776662) % 1; qb[s] = (s * .5698402910) % 1; } cap.textContent = "A sound wave: the squeeze travels on, the air only swings to and fro"; },
      at(s) {
        const L = clamp(W * .26, 150, 320), x = W * (1.1 * qa[s] - .05), f = TAU * (x / L - age() * .35), high = .5 - .5 * Math.cos(f);
        put(x + .75 * L / TAU * Math.sin(f) + gauss(), art.y + art.h * (.02 + .95 * qb[s]) + gauss(), .4 + .6 * high, mix(BLUE, GOLD, high));
      }
    },
    /* Time runs to the right: an electron and its antiparticle meet, become a photon, and it makes a new pair. Arrows run backwards on antiparticles. */
    feynman: (() => {
      const LEGS = [[.03, .06, .3, .5, 1], [.03, .92, .3, .5, -1], [.3, .5, .7, .5, 0], [.7, .5, .97, .06, 1], [.7, .5, .97, .92, -1]];
      return {
        pure: true,
        set() {
          for (let s = 0; s < N; s++) { const g = s % 20; qd[s] = g < 2 ? 1 : 0; qa[s] = g < 2 ? [0, 1, 3, 4][Math.floor(Math.random() * 4)] : g < 8 ? 2 : [0, 1, 3, 4][g % 4]; qb[s] = Math.random(); qc[s] = gauss(); }
          cap.textContent = "A Feynman diagram: a pair becomes a photon, then a new pair";
        },
        at(s) {
          const [a, b, c1, d, way] = LEGS[qa[s]], x0 = a * W, y0 = art.y + b * art.h, dx = (c1 - a) * W, dy = (d - b) * art.h, l = Math.hypot(dx, dy), ux = dx / l, uy = dy / l, col = way > 0 ? GOLD : way < 0 ? ROSE : CYAN;
          if (qd[s]) { const back = 18 * qb[s] * way, side = 11 * qb[s] * (qc[s] > 0 ? 1 : -1); put(x0 + dx / 2 + ux * (9 * way - back) - uy * side, y0 + dy / 2 + uy * (9 * way - back) + ux * side, 1, col); return; }
          const q = (qb[s] + age() * 80 / l) % 1, wave = way ? 0 : art.h * .16 * Math.min(1, q * 12, (1 - q) * 12) * Math.sin(TAU * (7 * q - age() * .9));
          put(x0 + dx * q - uy * qc[s] * 1.4, y0 + dy * q + ux * qc[s] * 1.4 + wave, 1, col);
        }
      };
    })(),
    /* The name's pun: a plain outline of a hand that waves, and the waves it sends out. HAND: thick strokes (width, then points); their joint edge is the outline. */
    hand: (() => {
      const HAND = [[.2, -.1, 0, .13, .02, .1, .24, -.04, .24, -.1, 0], [.2, .01, .02, .03, .24], [.115, -.12, 0, -.2, -.5], [.12, -.02, 0, -.04, -.66], [.115, .08, 0, .13, -.58], [.1, .17, .04, .28, -.4], [.125, -.08, .2, -.3, .02, -.38, -.12], [.27, .03, .25, .03, .8]];
      return {
        pure: true,
        set() {
          const P = ink((g) => {
            g.translate(W / 2, art.h * .62); g.scale(art.h * .76, art.h * .76); g.lineCap = g.lineJoin = "round";
            for (const [how, more] of [["source-over", .018], ["destination-out", -.018]]) {
              g.globalCompositeOperation = how;
              for (const [w, ...xy] of HAND) { g.lineWidth = w + more; g.beginPath(); for (let k = 0; k < xy.length; k += 2) g.lineTo(xy[k], xy[k + 1]); g.stroke(); }
            }
          }), n = Math.round(N * .45), M = Math.max(1, Math.ceil((W / 2 - art.h * .5) / clamp(W * .07, 40, 84)));
          for (let s = 0; s < N; s++) { if (s < n) onInk(P, s, (s + Math.random()) / n); else { qa[s] = s % M; qb[s] = rnd(-1, 1); } qc[s] = s < n ? 0 : Math.random() < .5 ? -1 : 1; }
          cap.textContent = "Waving";
        },
        at(s) {
          if (!qc[s]) { const f = .28 * Math.sin(age() * TAU * .8), y0 = art.y + art.h, x = qa[s] - W / 2, y = qb[s] - y0; put(W / 2 + x * Math.cos(f) - y * Math.sin(f), y0 + x * Math.sin(f) + y * Math.cos(f), 1, GOLD); return; }
          const L = clamp(W * .07, 40, 84), M = Math.max(1, Math.ceil((W / 2 - art.h * .5) / L)), q = (qa[s] + age() * .8) % M, r = art.h * .5 + q * L, f = qb[s] * Math.min(.6, Math.asin(Math.min(1, art.h * .46 / r)));
          put(W / 2 + qc[s] * r * Math.cos(f), mid() + r * Math.sin(f), clamp(q * 3, 0, 1) * (1 - .8 * q / M), BLUE);
        }
      };
    })(),
    /* E = hf: a wave whose frequency f slowly goes up and down passes behind the letters; the colour everywhere is that of the light at that place. */
    ehf: (() => {
      let half = 0;
      const pitch = (t) => .5 - .5 * Math.cos(.35 * t), turns = (t) => t + .375 * (t - Math.sin(.35 * t) / .35);      // f = 1 + .75 pitch, from red to violet; turns: f added up over time
      return {
        pure: true,
        set() {
          const P = ink((g) => {
            const face = (z) => `italic 600 ${z}px ${MATHS}`; g.font = face(100);
            const w = g.measureText("E = hf").width, z = Math.min(art.h * .9, 80 * W / w);
            g.font = face(z); g.textAlign = "center"; g.fillText("E = hf", W / 2, art.h / 2 + z * .27); half = w * z / 200 + 12;
          }), n = Math.round(N * (W < 620 ? .85 : .5));
          for (let s = 0; s < N; s++) { if (s < n) onInk(P, s, (s + Math.random()) / n); else { qa[s] = Math.random() * W; qb[s] = .25 + .75 * (s % 4) / 3; } qc[s] = s < n ? 1 : 0; }
          cap.textContent = "The energy of a photon goes with its frequency";
        },
        at(s) {
          const x = qa[s], speed = W * .2, t = age() - x / speed, col = spectrum(pitch(t));
          if (qc[s]) put(x, qb[s], 1, col);
          else put(x, mid() - art.h * .34 * qb[s] * Math.sin(TAU * speed / clamp(W * .12, 60, 150) * turns(t)), ends(x) * clamp((Math.abs(x - W / 2) - half) / 40, 0, 1), col);
        }
      };
    })(),
    /* The lights of "x" spread while those of "p" gather, and the other way round: the product of the two widths stays the same. */
    uncertain: {
      pure: true,
      set() {
        const PARTS = ["\u0394x", " \u0394p", " \u2265 \u0127/2"], cut = []; let z = 0;
        const P = ink((g) => {
          const face = (z) => `italic 600 ${z}px ${MATHS}`; g.font = face(100);
          const wide = PARTS.map((t) => g.measureText(t).width), all = wide.reduce((a, b) => a + b, 0); z = Math.min(art.h * .74, 90 * W / all);
          g.font = face(z); let x = W / 2 - all * z / 200; PARTS.forEach((t, i) => { g.fillText(t, x, art.h / 2 + z * .26); x += wide[i] * z / 100; cut.push(x); });
        });
        for (let s = 0; s < N; s++) {
          onInk(P, s, (s + Math.random()) / N); const k = qa[s] < cut[0] + z * .06 ? 1 : qa[s] < cut[1] + z * .06 ? 2 : 0, size = k ? z / 90 : 0;
          qc[s] = gauss() * size; qd[s] = k + clamp(gauss() * .22, -.45, .45);      // the group, and beside the point the sideways share
        }
        cap.textContent = "Uncertainty: the sharper the place, the vaguer the momentum";
      },
      at(s) {
        const k = Math.round(qd[s]), wide = 3 * Math.exp((k === 1 ? 1 : -1) * 1.15 * Math.sin(age() * .9));
        put(qa[s] + (k ? (qd[s] - k) * art.h * .022 * wide : 0), qb[s] + qc[s] * wide, 1, k === 1 ? GOLD : k === 2 ? CYAN : VIOLET);
      }
    },
    /* The visitor's own line: points a few pixels apart, as shares of the sky, each with the speed of the pen; a wave runs along it. */
    draw: (() => {
      let line = null, own = false, then = 0;
      return {
        pure: true, draws: true,
        pen(x, y, start) {
          const now = performance.now(), a = clamp(x / W, 0, 1), b = clamp((y - art.y) / art.h, .02, .94);
          if (start) { if (!own || now - then > 4000) line = []; own = true; line.push([a, b, 0, true]); then = now; return; }      // after a rest, a new picture
          const o = line[line.length - 1], dx = (a - o[0]) * W, dy = (b - o[1]) * art.h, d = Math.hypot(dx, dy), n = Math.floor(d / 4); if (!n) return;
          const fast = clamp(d / (now - then + 1) / 1.2, 0, 1);
          for (let i = 1; i <= n; i++) line.push([o[0] + dx * i * 4 / d / W, o[1] + dy * i * 4 / d / art.h, mix(o[2], fast, .4 * i / n), false]);
          then = now; if (line.length > 2000) line.splice(0, line.length - 2000);
        },
        set() {
          if (!line) line = Array.from({ length: 700 }, (_, i) => { const x = i / 699 - .5, g = Math.exp(-((x / .24) ** 2)); return [.5 + .92 * x, .48 - .4 * g * Math.cos(44 * x), g, i === 0]; });      // until somebody draws
          for (let s = 0; s < N; s++) { qc[s] = gauss() * 1.2; qd[s] = 0; }
          cap.textContent = "Draw in the sky: the lights follow your line";
        },
        at(s) {
          const f = s / N * line.length, i = Math.min(line.length - 1, f | 0), a = line[i], b = line[i + 1] && !line[i + 1][3] ? line[i + 1] : a, g = f - i, x = mix(a[0], b[0], g) * W, y = art.y + mix(a[1], b[1], g) * art.h;
          const k = qd[s] ? .2 : 1; qd[s] = 1; qa[s] += (x - qa[s]) * k; qb[s] += (y - qb[s]) * k;      // the lights hurry after the pen
          const w = Math.sin(i * .1 - age() * 5); put(qa[s] + qc[s], qb[s] + qc[s] * .6 + 2.5 * w, .75 + .25 * w, mix(BLUE, GOLD, a[2]));
        }
      };
    })()
  });

  /* A light's colour: on a clear background the figure's own; else the curtain behind it, pinker higher up, and the figure it is part of. */
  const tint = (x, y) => (scene.clear ? (th > 1 ? .5 : clamp(th, 0, 1)) : clamp(mix(along(tone, x) + .24 * (1 - (y - art.y) / art.h), th, th > 1 ? 0 : tw), 0, 1));      // th > 1 is not in this row

  function go(name, now) {
    const stay = !now && name === "plate" && kind === "plate", gone = clock - t0;
    kind = name; t0 = now ? clock - 9 : clock; idle = 0;
    FIG[name].set(stay); box.classList.toggle("away", name !== "title");
    if (stay) { for (let i = 0; i < N; i++) del[i] -= gone; return; }      // the same plate, a new note: the sand simply moves on
    const at = FIG[name].at, pure = !!FIG[name].pure, haste = FIG[name].quick ? .5 : 1;
    if (now) {
      told = name === "title" ? 1 : 0; shown = name === "plate" ? 1 : 0;
      if (name === "plate") for (let k = 0; k < 260; k++) for (let s = 0; s < N; s++) migrate(s, 1 / 60);
      for (let i = 0; i < N; i++) {
        slot[i] = i; at(i); px[i] = fx[i] = tx; py[i] = fy[i] = ty; al[i] = fa[i] = ta; hue[i] = tint(tx, ty); inkNo[i] = pure ? inkOf(th) : scene.clear ? inkOf(hue[i]) : -1;
        ox[i] = oy[i] = vx[i] = vy[i] = heat[i] = del[i] = curl[i] = 0; dur[i] = 1;
      }
      return;
    }
    // Lights and places are paired roughly from left to right, so that the swarm flows in streams.
    const loose = W * .16, from = [], to = [], kf = new Float32Array(N), kt = new Float32Array(N);
    for (let i = 0; i < N; i++) { from.push(i); to.push(i); kf[i] = px[i] + rnd(-loose, loose); at(i); kt[i] = tx + rnd(-loose, loose) * .5; }
    from.sort((a, b) => kf[a] - kf[b]); to.sort((a, b) => kt[a] - kt[b]);
    for (let n = 0; n < N; n++) {
      const i = from[n]; slot[i] = to[n];
      fx[i] = px[i] - along(sway, px[i]) * CARRY; fy[i] = py[i] + along(lift, px[i]); fa[i] = al[i]; ox[i] = oy[i] = 0;
      del[i] = haste * (.55 * n / N + rnd(0, .35)); dur[i] = haste * rnd(1.35, 2.1); curl[i] = rnd(.35, .85);
    }
  }
  function enter(n, now) {      // figure number n of ORDER
    const key = ORDER[n][0], sand = key.startsWith("plate-"), name = sand ? "plate" : key;
    stage = n; if (sand) plateNo = +key.slice(6);
    if (W && H) go(name, now); else kind = name;      // no room yet: size() starts it later
  }
  function advance(now) { held = false; enter((stage + 1) % ORDER.length, now); }

  function swarm(dt) {
    if (!held && quiet > 1.5 && !settling) { idle += dt; if (idle > ORDER[stage][2]) { cap.setAttribute("aria-live", "off"); advance(false); } }
    const at = FIG[kind].at, sand = kind === "plate", since = clock - t0, pure = !!FIG[kind].pure, hand = p.over && !FIG[kind].draws;
    shown += ((sand ? 1 : 0) - shown) * Math.min(1, dt * 2.2);
    told += ((kind === "title" ? clamp((since - 1) / 1.2, 0, 1) : 0) - told) * Math.min(1, dt * 4);
    const R = clamp(art.h * .25, 46, 66), R2 = R * R, wx = clamp(p.vx, -900, 900) * 6.5, wy = clamp(p.vy, -900, 900) * 6.5, floor = art.y + art.h;
    const cool = Math.min(1, dt * 3.4), warm = Math.min(1, dt * 14), turn = Math.min(1, dt * 3);
    for (let i = 0; i < N; i++) {
      const s = slot[i], f = clamp((since - del[i]) / dur[i], 0, 1), exact = pure && f === 1;
      if (sand && f > .9) migrate(s, dt);
      at(s);
      let x = tx, y = ty, a = ta;
      if (f < 1) {      // on its way, along a bent path
        const e = f < .5 ? 4 * f * f * f : 1 - (2 - 2 * f) ** 3 / 2, m = 1 - e, dx = tx - fx[i], dy = ty - fy[i], d = Math.sqrt(dx * dx + dy * dy) + .01, b = Math.min(d * curl[i], art.h * .62) / d;
        x = m * m * fx[i] + 2 * m * e * ((fx[i] + tx) / 2 - dy * b) + e * e * tx; y = m * m * fy[i] + 2 * m * e * ((fy[i] + ty) / 2 + dx * b) + e * e * ty; a = mix(fa[i], ta, e);
      }
      hue[i] += (tint(x, y) - hue[i]) * (exact ? 1 : turn);
      if (!pure && !scene.clear) inkNo[i] = -1; else if (f > .5) inkNo[i] = inkOf(pure ? th : hue[i]);      // it takes its new colour half way there
      const landed = since - del[i] - dur[i] * .92;      // a short rattle as each light lands
      if (landed > 0 && landed < 1.6) { const j = 1.5 * Math.exp(-landed * 3); x += j * gauss(); y += j * gauss(); }
      // the hand pushes the lights apart and pulls them along; a spring brings them back
      let ax = -15 * ox[i] - 4.6 * vx[i], ay = -15 * oy[i] - 4.6 * vy[i];
      if (hand) {
        const dx = px[i] - p.x, dy = py[i] - p.y, r2 = dx * dx + dy * dy;
        if (r2 < R2 * 6) { const w = Math.exp(-r2 / R2), r = Math.sqrt(r2) + .5; ax += w * (2700 * dx / r + wx); ay += w * (2700 * dy / r + wy); }
      }
      vx[i] += ax * dt; vy[i] += ay * dt; ox[i] += vx[i] * dt; oy[i] += vy[i] * dt;
      // the same sky and the same waves as everything else: pushed sideways with the curtains, lifted by what passes below
      const b = band(x), k = b | 0, g = b - k;
      x += ox[i] + (sway[k] + (sway[k + 1] - sway[k]) * g) * CARRY; y += oy[i] - lift[k] - (lift[k + 1] - lift[k]) * g;
      const go = Math.min(1, Math.max(exact ? 0 : Math.hypot(x - px[i], y - py[i]) / dt / 430, .4 * boost[k]));
      heat[i] += (go - heat[i]) * (go > heat[i] ? warm : cool);
      px[i] = x; py[i] = y; al[i] = y > floor - 10 ? a * clamp((floor + 4 - y) / 14, 0, 1) : a;
    }
  }

  /* ---- drawing ---- */
  function draw() {
    const T = dark ? NIGHT : DAWN, M = T.moods[mood] || T, t = air, glow = dark ? "lighter" : "source-over", back = c.createLinearGradient(0, 0, 0, scene.clear ? H : far + 30);
    M.sky.forEach((col, i) => back.addColorStop([0, .6, 1][i], col));
    c.globalAlpha = 1; c.globalCompositeOperation = "source-over"; c.fillStyle = back; c.fillRect(0, 0, W, H);
    if (dark) {
      c.fillStyle = "#eaf2ff";
      for (const s of stars) { c.globalAlpha = (.55 + .35 * Math.sin(t * s[4] + s[3])) * scene.stars[1]; c.beginPath(); c.arc(s[0], s[1], s[2], 0, TAU); c.fill(); }
    }
    // the northern lights: three curtains, the back one first. "now": with rays and bright edges, quieter while the name is there; else soft, and the same for all
    const B = 4, fine = scene.clear ? 0 : 1, cols = fine ? T.cols : T.soft, hush = T.bright * scene.aurora * (1 - .35 * told * fine);
    c.globalCompositeOperation = glow;
    for (let r = scene.aurora ? 2 : -1; r >= 0; r--) for (let x = 0; x < W; x += B) {
      const at = x - along(sway, x), s = at / span + r * 3.7, more = along(boost, x);
      const bend = Math.sin(s * 5 + t * .45) * .5 + Math.sin(s * 11 - t * .6 + r) * .28 + fine * Math.sin(s * 23 + t * .9) * .1;
      const rays = .62 + fine * (.24 * Math.sin(at * .09 + 4 * Math.sin(s * 6 + t * .6)) + .14 * Math.sin(at * .23 - t * 1.6 + r));
      const base = scene.glow ? far + 14 + bend * 8 : sky * (.9 - r * .15) + bend * sky * .15 + near * Math.exp(-(((x - hx) / 130) ** 2)) * (hy - sky * .5) * .35;
      const tall = (scene.glow ? Math.min(120, H * .28) : sky * (.66 + .16 * Math.sin(s * 7 + t * .5))) * (1 + more * .3);
      c.globalAlpha = clamp(veil(r, s) * rays * DEPTH[r] + more * (fine ? .36 : .6), 0, 1) * hush;
      c.drawImage(cols[r], 0, 0, 1, 256, x, base - tall, B, tall);
    }
    c.globalCompositeOperation = "source-over"; c.globalAlpha = 1;
    if (scene.land) ground(M.pal, t);
    if (told > .01) {      // the soft ground of the name moves with its lights, in strips that meet at whole pixels
      const from = dark ? letters.night : letters.dawn, q = letters.q, edge = (x) => Math.round((x + along(sway, x) * CARRY) * ratio) / ratio;
      c.globalAlpha = told;
      for (let x = 0; x < W; x += 8) { const w = Math.min(8, letters.w / q - x), a = edge(x), b = edge(x + 8); if (w > 0 && b > a) c.drawImage(from, x * q, 0, w * q, letters.h, a, art.y - along(lift, x + 4), (b - a) * w / 8, letters.h / q); }
    }
    if (shown > .01 && field) {      // the plate itself, bending very slightly
      const z = kind === "plate" ? beat() : 0, n = 28;
      c.beginPath();
      for (let e = 0; e < 4; e++) for (let k = 0; k < n; k++) {
        const q = k / n, a = [q, 1, 1 - q, 0][e], b = [0, q, 1, 1 - q][e];
        look(a, b); onPlate(a, b, lw * z); c.lineTo(tx + along(sway, tx) * CARRY, ty - along(lift, tx));
      }
      c.closePath(); c.globalAlpha = shown; c.lineWidth = 1;
      c.fillStyle = dark ? "rgba(120,150,210,.10)" : "rgba(50,70,130,.07)"; c.fill();
      c.strokeStyle = dark ? "rgba(160,190,240,.38)" : "rgba(40,58,120,.36)"; c.stroke();
    }
    c.globalCompositeOperation = glow;
    for (let i = 0; i < N; i++) {
      const a = al[i]; if (a < .02 || inkNo[i] >= 0) continue;
      const r = dot * 3.3 * (1 + heat[i] * .22);
      c.globalAlpha = a; c.drawImage(T.dots, Math.round(hue[i] * (HUES - 1)) * CELL, Math.min(HEATS - 1, heat[i] * HEATS | 0) * CELL, CELL, CELL, px[i] - r, py[i] - r, 2 * r, 2 * r);
    }
    c.globalCompositeOperation = "source-over";      // the lights with a full colour cover what is behind them
    const big = dot * (scene.clear ? 3.8 : 3.3);
    for (let i = 0; i < N; i++) {
      const a = al[i]; if (a < .02 || inkNo[i] < 0) continue;
      const r = big * (1 + heat[i] * .22);
      c.globalAlpha = Math.min(1, a); c.drawImage(T.inks, inkNo[i] * CELL, 0, CELL, CELL, px[i] - r, py[i] - r, 2 * r, 2 * r);
    }
    c.globalAlpha = 1;
  }
  function ground(rows, t) {      // the land: a slow swell and the pushed waves, seen in perspective
    for (let j = 0; j < nz; j++) {
      const z = ZN + j * cell, s = F / z, y0 = hor + K / z, high = s * scene.high;
      for (let i = 0; i < nx; i++) {
        const x = i * cell - X, k = j * nx + i, h = u[k] + .09 * Math.sin(1.5 * x + 1.1 * z - 1.2 * t) + .066 * Math.sin(-1.1 * x + 2 * z - 1.7 * t) + .036 * Math.sin(3 * x + .5 * z - 2.1 * t);
        ht[k] = h; sx[k] = W / 2 + x * s; sy[k] = y0 - h * high; if (j === 0) sy[k] = Math.max(sy[k], H + 4);      // the front edge stays out of view
      }
    }
    const q = coarse ? 2 : 1, grid = scene.clear ? 4 : 11;      // how much lighter the lines of the grid are
    c.lineWidth = .8; c.lineJoin = "round";
    for (let j = (Math.floor((nz - 1) / q) - 1) * q; j >= 0; j -= q) {
      const back = .4 + .6 * j / (nz - 1);
      c.globalAlpha = clamp((nz - 1 - j) / 7, .1, 1);
      for (let i = 0; i + q < nx; i += q) {
        const a = j * nx + i, b = a + q, e = a + nx * q, f = e + q;
        if ((sx[b] < -20 && sx[f] < -20) || (sx[a] > W + 20 && sx[e] > W + 20)) continue;
        const k = band((sx[a] + sx[b]) / 2) | 0, m = (ht[a] + ht[b] + ht[e] + ht[f]) / 4, slope = (ht[a] - ht[e]) / q;
        const top = dark ? mix(36, COLS - 1, open[k]) | 0 : COLS - 1;      // no bright crests behind light words
        const n = clamp(Math.round((m * 2.1 + slope * 2.2 + .36) * COLS), 0, top), pal = rows[clamp((.1 + boost[k] * .6) * back, 0, 1) * (TINTS - 1) + .5 | 0];
        c.beginPath(); c.moveTo(sx[a], sy[a]); c.lineTo(sx[b], sy[b]); c.lineTo(sx[f], sy[f]); c.lineTo(sx[e], sy[e]); c.closePath();
        c.fillStyle = pal[n]; c.fill(); c.strokeStyle = pal[Math.min(top, n + grid)]; c.stroke();
      }
    }
    c.globalAlpha = 1;
  }

  /* ---- size, time and the controls ---- */
  let ratio = 1, limit = 1.75, slow = 0, raf = 0, then = 0, playing = false, seen = true, dead = false;
  function sharp() { ratio = Math.min(devicePixelRatio || 1, limit); cv.width = Math.max(1, Math.round(W * ratio)); cv.height = Math.max(1, Math.round(H * ratio)); }
  function size() {
    mood = Object.keys(BACKS).includes(box.dataset.back) ? box.dataset.back : "calm"; scene = BACKS[mood];
    W = box.clientWidth; H = box.clientHeight; if (!W || !H) return;
    const narrow = getComputedStyle(words).position !== "absolute", top = words.offsetTop, foot = top + last.offsetTop + last.offsetHeight + 18;      // on a phone the words stand between the lights and the land, else on the land
    if (scene.clear) {      // the figures between the buttons and the words, with nothing else there; on a phone the caption (two lines at most) has its own place under them
      art.y = narrow ? 44 : 46; art.h = Math.max(120, (narrow ? top + sub.offsetTop - 56 : top - 2) - art.y);
      far = narrow ? Math.min(Math.max(foot, H * scene.from), H - 60) : Math.max(H * scene.from, Math.min(art.y + art.h + 45, H - 60));
    } else {
      far = narrow ? Math.min(foot, H - 90) : H * scene.from;
      art.y = narrow ? 44 : 34; art.h = Math.max(120, (narrow ? top + sub.offsetTop - 28 : far - 2) - art.y);
    }
    sky = narrow ? art.y + art.h + 24 : far;
    sharp();
    const front = far + 1.48 * (H - far); K = (front - far) / (1 / ZN - 1 / ZF); hor = front - K / ZN;
    X = ZF * W / 2 / F + .2; cell = Math.max(.125, X / 60); nx = Math.ceil(2 * X / cell) + 1; nz = Math.ceil((ZF - ZN) / cell) + 1;
    [u, v, ht, sx, sy] = Array.from({ length: 5 }, () => new Float32Array(nx * nz));
    const right = words.offsetLeft + lead.offsetLeft + lead.offsetWidth;
    for (let k = 0; k < NB; k++) { const e = clamp((k / (NB - 1) * W - right + 40) / 180, 0, 1); open[k] = narrow ? 1 : e * e * (3 - 2 * e); }
    for (const f of [lit, stir, boost, sway, swayV, lift]) f.fill(0);
    span = clamp(W * 1.2, 420, 1000); pulses = []; hx = W / 2; hy = sky * .5;
    stars = Array.from({ length: Math.round(W * far / 1300 * scene.stars[0]) }, () => [rnd(0, W), rnd(0, far), Math.random() ** 3 * 1.3 + .45, rnd(0, TAU), rnd(.6, 2)]);
    N = Math.round(clamp(W * art.h / 62, 1400, 4200));
    [px, py, ox, oy, vx, vy, fx, fy, fa, al, del, dur, curl, heat, hue, qa, qb, qc, qd] = Array.from({ length: 19 }, () => new Float32Array(N)); slot = new Int32Array(N); inkNo = new Int16Array(N).fill(-1);
    const tall = art.h - (scene.clear ? 24 : 34); tilt = clamp(tall / (W * .6), .25, .6);      // a phone keeps .6
    plateS = Math.min(tall / (1.321 * tilt), W * .9 / 1.321);
    tones(); spell(); go(kind, true);
  }
  function step(dt) {
    clock += dt; air += dt * scene.pace;
    p.vx = mix(p.vx, (p.x - p.lx) / dt, .45); p.vy = mix(p.vy, (p.y - p.ly) / dt, .45); p.lx = p.x; p.ly = p.y;
    const fast = Math.hypot(p.vx, p.vy); quiet = p.over && (fast > 8 || p.down) ? 0 : quiet + dt;
    world(dt, fast); swarm(dt);
  }
  function paint() { if (!W || !H) return; c.setTransform(ratio, 0, 0, ratio, 0, 0); draw(); }
  function settle(secs) { if (!W || !H) return; settling = true; for (let i = Math.max(1, Math.round(secs * 60)); i > 0; i--) step(1 / 60); settling = false; }
  function guard(f) {      // if a figure fails, go back to the name; if that fails too, take the picture away and leave the plain words
    if (dead) return;
    try { f(); return; } catch (e) { console.error(`hero.js, ${ORDER[stage][0]}:`, e); settling = false; }
    if (stage) try { stage = 0; kind = "title"; held = false; size(); settle(1 / 60); paint(); return; } catch (e) { console.error("hero.js:", e); }
    dead = true; box.classList.remove("lit", "away"); host.replaceChildren(); small.remove(); delete box.dataset.figures;
  }
  function theme() {      // the site's switch sets data-theme; without it the system decides
    const set = document.documentElement.dataset.theme; dark = set ? set === "dark" : system.matches; box.dataset.sky = dark ? "night" : "dawn";
  }
  const STILL = 2.7;      // seconds let pass before a picture that stands still
  const fresh = () => guard(() => { size(); settle(playing ? 1 / 60 : STILL); paint(); });

  function tick(now) {
    raf = 0; if (dead || !playing || !seen || document.hidden || !W) return;
    const gap = (now - then) / 1000; then = now;
    guard(() => {
      step(clamp(gap, .004, 1 / 30)); paint();
      // If the machine cannot keep up: fewer pixels first, then a coarser land.
      slow = gap > .024 && gap < .2 ? slow + 1 : Math.max(0, slow - 1);
      if (slow > 50 && !coarse) {
        const was = ratio; slow = 0;
        while (limit > 1 && Math.min(devicePixelRatio || 1, limit) === was) limit = limit > 1.3 ? 1.25 : 1;
        if (Math.min(devicePixelRatio || 1, limit) === was) coarse = true; else { sharp(); paint(); }
      }
    });
    raf = requestAnimationFrame(tick);
  }
  function wake() { if (!raf && playing && seen && !dead && !document.hidden) { then = performance.now(); raf = requestAnimationFrame(tick); } }
  function play(on) {
    playing = on; pauseB.textContent = on ? "Pause" : "Play"; pauseB.setAttribute("aria-label", on ? "Pause the moving picture" : "Play the moving picture");
    if (on) wake(); else p.over = p.down = false;
  }

  theme(); play(!calm.matches);
  box.classList.add("lit");      // hides the plain title; all in one go with the first picture, and guard() brings it back if that fails
  fresh(); if (dead) return;
  box.dataset.figures = JSON.stringify(ORDER.map(([key, name]) => ({ key, name })));

  pauseB.addEventListener("click", () => { if (!playing) held = false; play(!playing); });      // Play goes on with the cycle
  const asked = (change) => guard(() => {
    cap.setAttribute("aria-live", "polite");      // read out when asked for, not when the figures change by themselves
    if (playing) change(false); else { change(true); settle(2); paint(); }
  });
  nextB.addEventListener("click", () => asked(advance));
  box.addEventListener("hero-show", (e) => {
    const n = ORDER.findIndex((f) => f[0] === e.detail); if (n < 0) return;
    asked((now) => { held = true; if (n !== stage) enter(n, now); });
  });

  let downX = 0, downY = 0, downAt = 0, still = false, drawing = false, stroke = false;      // drawing: pressed in "draw your own"; stroke: and the line has begun
  const where = (e) => { const r = box.getBoundingClientRect(); p.x = e.clientX - r.left - box.clientLeft; p.y = e.clientY - r.top - box.clientTop; if (!p.over) { p.over = true; p.lx = p.x; p.ly = p.y; p.vx = p.vy = 0; } };
  const live = (e) => e.isPrimary && playing && !dead && W;
  box.addEventListener("pointermove", (e) => {
    if (!live(e) || (e.pointerType === "touch" && !p.down)) return;
    where(e); const dx = Math.abs(p.x - downX), dy = Math.abs(p.y - downY), fig = FIG[kind];
    if (Math.hypot(dx, dy) > 9) still = false;
    if (!drawing || !p.down || !fig.draws) return;
    // A finger starts a line sideways; up or down it scrolls the page, as everywhere (touch-action in site.css), and leaves the picture alone.
    if (!stroke && (e.pointerType === "touch" ? dx > 6 && dx > dy : dx + dy > 3)) { stroke = true; fig.pen(downX, downY, true); }
    if (stroke) { fig.pen(p.x, p.y, false); idle = 0; }
  });
  box.addEventListener("pointerdown", (e) => {
    if (!live(e) || e.button > 0 || e.target.closest("a, button")) return;
    where(e); p.down = still = true; downX = p.x; downY = p.y; downAt = performance.now(); quiet = 0;
    stroke = false; drawing = !!FIG[kind].draws && inSky(); if (drawing) { still = false; return; }
    if (inSky()) { pulse(p.x, 1); push((p.x - W / 2) * 4.6 / F, 4.6, -.07); } else { under(-.12); pulse(p.x, .8); }
  });
  const off = (e) => { p.down = drawing = false; if (e.pointerType === "touch") p.over = false; };
  box.addEventListener("pointerup", (e) => {      // a tap on the sky: the next figure
    if (!e.isPrimary) return;
    const tap = p.down && still && performance.now() - downAt < 500 && inSky(); off(e);
    if (tap && live(e)) guard(() => { cap.setAttribute("aria-live", "off"); advance(false); });
  });
  box.addEventListener("pointercancel", off);      // the finger scrolls the page instead (touch-action in site.css)
  box.addEventListener("pointerleave", () => { p.over = p.down = drawing = false; });

  new ResizeObserver(() => { if (!dead && (box.clientWidth !== W || box.clientHeight !== H)) { fresh(); wake(); } }).observe(box);
  new IntersectionObserver((list) => { seen = list[list.length - 1].isIntersecting; wake(); }).observe(box);
  document.addEventListener("visibilitychange", wake);
  const repaint = () => { theme(); guard(paint); };
  new MutationObserver(repaint).observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
  new MutationObserver(() => { fresh(); wake(); }).observe(box, { attributes: true, attributeFilter: ["data-back"] });      // another background: other room for words and figures, so measure again
  system.addEventListener("change", repaint);
  calm.addEventListener("change", () => play(!calm.matches));
})();
