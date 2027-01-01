(function () {
  "use strict";
  const red = (k) => (parseInt(k.paper.slice(1, 3), 16) < 128 ? "#ff8a9c" : "#7f1230");
  const HBARC = 197.327, KE2 = 1.43996, C = 2.99792458e8, MA = 4.001506 * 931.494, DEPTH = 35, YEAR = 3.15576e7;
  /* an alpha particle of energy E leaving a nucleus of Z protons and A protons and neutrons */
  function escape(E, Z, A) {
    const m = MA * A / (A + 4), R = 1.2 * (Math.cbrt(A) + Math.cbrt(4)), b = 2 * Z * KE2 / E, x = R / b;
    const G = 2 * Math.sqrt(2 * m * E) / HBARC * b * (Math.acos(Math.sqrt(x)) - Math.sqrt(x * (1 - x)));
    const v = Math.sqrt(2 * (E + DEPTH) / m) * C;
    return { m, R, b, G, high: 2 * Z * KE2 / R, T: Math.LN2 * (2 * R * 1e-15 / v) * Math.exp(G) };
  }
  const fmt = (v) => String(v).replace(/\B(?=(\d{3})+(?!\d))/g, " ");
  const UNITS = [[1e-9, 1000, "billionth of a second", "billionths of a second"],
    [1e-6, 1000, "millionth of a second", "millionths of a second"],
    [1e-3, 1000, "thousandth of a second", "thousandths of a second"],
    [1, 120, "second", "seconds"], [60, 120, "minute", "minutes"], [3600, 48, "hour", "hours"],
    [86400, 730, "day", "days"], [YEAR, 1e6, "year", "years"],
    [1e6 * YEAR, 1000, "million years", "million years"], [1e9 * YEAR, Infinity, "thousand million years", "thousand million years"]];
  const time = (s) => {
    for (const [unit, next, one, many] of UNITS) {
      const n = +(s / unit).toPrecision(2);
      if (n < next) return fmt(n) + " " + (n === 1 ? one : many);
    }
  };
  const SUP = { "-": "⁻", 0: "⁰", 1: "¹", 2: "²", 3: "³", 4: "⁴", 5: "⁵", 6: "⁶", 7: "⁷", 8: "⁸", 9: "⁹" };
  const power = (n) => "10" + String(n).split("").map((c) => SUP[c]).join("");

  /* ---- fig1: the wall ---- */
  const LEFT = [["lead-208", 82, 208], ["thorium-234", 90, 234]];
  Lab("fig1", { h: 430, foot: true, animate: true,
    label: "A graph of energy against distance from the middle of a nucleus: a deep well, then a wall that falls off as the particle goes outward. A level line marks the particle's energy, and its wave swings inside the well, fades in the wall and goes on outside",
    say: (s) => { const e = escape(+s.E, LEFT[s.z][1], LEFT[s.z][2]); return "With " + (+s.E).toFixed(2) + " million electron volts, leaving " + LEFT[s.z][0] + ", the wall is " + Math.round(e.b - e.R) + " femtometres thick and the half-life is " + time(e.T) + "."; },
    find: [["With thorium-234, make it last a thousand million years.", (s) => +s.z === 1 && escape(+s.E, LEFT[s.z][1], LEFT[s.z][2]).T >= 1e9 * YEAR],
      ["Now make it last less than a second.", (s) => escape(+s.E, LEFT[s.z][1], LEFT[s.z][2]).T < 1]],
    controls: [{ name: "z", label: "Left behind", options: ["lead-208", "thorium-234"], value: 1 },
      { name: "E", label: "Energy", min: 4, max: 9, step: 0.01, value: 5.4, show: (v) => (+v).toFixed(2) + " MeV" }],
    draw(k, s, t) {
      const [, Z, A] = LEFT[s.z], E = +s.E, e = escape(E, Z, A), { R, b } = e;
      const X = (r) => 80 + 800 / 70 * r, Y = (v) => 208 - 5.4 * v;
      /* axes */
      k.line([[80, 30], [80, 408]], k.soft, 1.5); k.line([[80, Y(0)], [884, Y(0)]], k.line_, 1.5);
      for (const v of [-35, 0, 10, 20, 30]) { k.line([[75, Y(v)], [80, Y(v)]], k.soft, 1.5); k.text(String(v), 70, Y(v) + 6, { c: k.soft, size: 15, align: "right" }); }
      k.text("energy, MeV", 16, 22, { c: k.soft, size: 16 });
      for (const r of [20, 40, 60]) { k.line([[X(r), Y(0)], [X(r), Y(0) + 5]], k.soft, 1.5); k.text(r + " fm", X(r), Y(0) + 22, { c: k.soft, size: 15, align: "center" }); }
      /* the well and the wall */
      const wall = [[X(0), Y(-DEPTH)], [X(R), Y(-DEPTH)], [X(R), Y(e.high)]];
      for (let i = 1; i <= 80; i++) { const r = R + (70 - R) * i / 80; wall.push([X(r), Y(2 * Z * KE2 / r)]); }
      const under = [[X(R), Y(E)], [X(R), Y(e.high)]];
      for (let i = 1; i <= 40; i++) { const r = R + (b - R) * i / 40; under.push([X(r), Y(2 * Z * KE2 / r)]); }
      k.area([...under, [X(b), Y(E)]], k.wash, 1);
      k.line(wall, k.ink, 3);
      /* the particle's energy */
      k.line([[X(0), Y(E)], [884, Y(E)]], red(k), 1.2, [6, 5]);
      k.line([[X(b), Y(E)], [X(b), Y(0)]], k.soft, 1, [3, 4]);
      /* its wave: a sketch */
      const amp = 30, w = 5 * t, kin = 2 * Math.PI / (2 * Math.PI * HBARC / Math.sqrt(2 * e.m * (E + DEPTH)));
      /* the wave inside is nudged so that it always meets the wall at the same height: a sketch that shows the fading at every energy */
      const ks = (Math.round(kin * R / Math.PI + 0.25) - 0.25) * Math.PI / R, sign = Math.sign(Math.sin(ks * R));
      const inside = []; for (let i = 0; i <= 90; i++) { const r = R * i / 90; inside.push([X(r), Y(E) - amp * sign * Math.sin(ks * r) * Math.cos(w)]); }
      /* decay scales down from G so the wave fades visibly at every energy and follows the energy outside */
      const decay = e.G / 40, edge = amp * Math.SQRT1_2 * Math.cos(w), mid = [];
      for (let i = 0; i <= 60; i++) { const f = i / 60; mid.push([X(R + (b - R) * f), Y(E) - edge * Math.exp(-decay * f)]); }
      const size = Math.SQRT1_2 * Math.exp(-decay), out = []; let phase = 0;      /* leaves the wall with no jump; drawn far too big */
      for (let r = b, i = 0; r <= 70; r += 0.25, i++) {
        if (i > 0) { const q = Math.sqrt(2 * e.m * Math.max(0, E - 2 * Z * KE2 / r)) / HBARC; phase += q * 0.25; }
        out.push([X(r), Y(E) - amp * size * Math.cos(phase - w)]);
      }
      for (const part of [inside, mid, out]) if (part.length > 1) k.line(part, red(k), 2.5);
      /* names */
      k.text("inside the", X(0) + 8, Y(-DEPTH) - 30, { size: 16 }); k.text("nucleus", X(0) + 8, Y(-DEPTH) - 10, { size: 16 });
      k.text("the wall: the push of the other protons", X(24), Y(e.high) + 4, { size: 16 });
      k.line([[X(24) - 6, Y(e.high)], [X(R) + 8, Y(e.high) - 1]], k.soft, 1);
      k.text("out at " + Math.round(b) + " fm", X(b), Y(0) + 46, { size: 17, bold: true, align: b > 55 ? "right" : "center" });
      k.text("the wave outside is drawn far too big", 884, 408, { c: k.soft, size: 15, align: "right" });
      k.foot("half-life: " + time(e.T), "wall: " + Math.round(b - R) + " fm thick", "one knock: 1 in " + power(Math.round(e.G / Math.LN10)));
    } });

  /* ---- fig2: half-life against energy ---- */
  /* name, energy set free in MeV (from NIST masses), protons left behind, protons and neutrons left behind, measured half-life in seconds */
  const DOTS = [["polonium-212", 8.954, 82, 208, 294.4e-9, 1], ["polonium-214", 7.833, 82, 210, 163.47e-6, 1], ["polonium-216", 6.906, 82, 212, 0.1437], ["polonium-218", 6.115, 82, 214, 185.8],
    ["radon-222", 5.590, 84, 218, 3.82146 * 86400, 1], ["polonium-210", 5.407, 82, 206, 138.376 * 86400, 1], ["radium-226", 4.871, 86, 222, 1600 * YEAR, 1, [10, 8]], ["thorium-230", 4.770, 88, 226, 75400 * YEAR],
    ["uranium-234", 4.858, 90, 230, 245500 * YEAR], ["uranium-238", 4.270, 90, 234, 4.463e9 * YEAR, 1, [10, 16]], ["thorium-232", 4.082, 88, 228, 1.4e10 * YEAR, 1, [8, -4]]];
  const near = (E) => DOTS.filter((d) => Math.abs(d[1] - E) < 0.03).sort((a, b) => Math.abs(a[1] - E) - Math.abs(b[1] - E))[0];
  const own = (d) => escape(d[1], d[2], d[3]).T;
  Lab("fig2", { h: 420, foot: true, label: "Half-life against the energy set free, on a scale of powers of ten: measured nuclei as dots, the simple model as rings and a line",
    say: (s) => { const d = near(+s.E); return d ? "For " + d[0] + " the model gives a half-life of " + time(own(d)) + ". It is measured at " + time(d[4]) + "."
      : "At " + (+s.E).toFixed(2) + " million electron volts the line gives a half-life of " + time(escape(+s.E, 86, 222).T) + "."; },
    find: [["Set the slider on the dot that waits longest.", (s) => { const d = near(+s.E); return !!d && d[0] === "thorium-232"; }],
      ["Now on the one that waits less than a millionth of a second.", (s) => { const d = near(+s.E); return !!d && d[0] === "polonium-212"; }]],
    controls: [{ name: "E", label: "Energy", min: 4, max: 9.2, step: 0.01, value: 6, show: (v) => (+v).toFixed(2) + " MeV" }],
    draw(k, s) {
      const X = (E) => 240 + (E - 3.9) * 116, Y = (T) => 46 + (18 - Math.log10(T)) * 12.4;
      for (const [e, label] of [[-6, "a millionth of a second"], [0, "1 second"], [Math.log10(YEAR), "1 year"], [Math.log10(1e6 * YEAR), "a million years"], [Math.log10(1e9 * YEAR), "a thousand million years"]]) {
        k.line([[240, Y(10 ** e)], [876, Y(10 ** e)]], k.line_, 1); k.text(label, 230, Y(10 ** e) + 5, { c: k.soft, size: 15, align: "right" });
      }
      k.line([[240, 40], [240, Y(1e-8)], [876, Y(1e-8)]], k.soft, 1.5);
      for (let n = -7; n <= 18; n++) k.line([[240, Y(10 ** n)], [247, Y(10 ** n)]], k.soft, 1.5);      // one mark for each power of ten, in seconds
      for (const E of [4, 5, 6, 7, 8, 9]) { k.line([[X(E), Y(1e-8)], [X(E), Y(1e-8) + 5]], k.soft, 1.5); k.text(String(E), X(E), Y(1e-8) + 22, { c: k.soft, size: 15, align: "center" }); }
      k.text("half-life (each small mark up: 10 times longer)", 16, 20, { bold: true, size: 18 });
      k.text("energy set free, MeV", 876, Y(1e-8) + 42, { c: k.soft, size: 15, align: "right" });
      const line = []; for (let i = 0; i <= 100; i++) { const E = 4 + 5.2 * i / 100; line.push([X(E), Y(escape(E, 86, 222).T)]); }
      k.line(line, k.soft, 2);
      for (const [name, E, Z, A, T, named, at] of DOTS) {
        k.ring(X(E), Y(escape(E, Z, A).T), 5.5, k.ink, 1.5); k.dot(X(E), Y(T), 5.5, red(k));
        if (named) { const [dx, dy] = at || (E > 8.5 ? [-10, 14] : [10, -6]); k.text(name, X(E) + dx, Y(T) + dy, { size: 15, align: dx < 0 ? "right" : "left" }); }
      }
      k.line([[X(+s.E), 40], [X(+s.E), Y(1e-8)]], red(k), 1.5, [5, 5]);
      k.dot(540, 62, 5.5, red(k)); k.text("measured", 558, 67, { size: 15 });
      k.ring(540, 86, 5.5, k.ink, 1.5); k.text("the model, same nucleus", 558, 91, { size: 15 });
      k.line([[528, 110], [552, 110]], k.soft, 2); k.text("the model, 86 protons left", 558, 115, { size: 15 });
      const d = near(+s.E);
      /* beside a dot, compare it with the model for that nucleus, not with the line for 86 protons */
      if (d) k.foot(d[0], "measured: " + time(d[4]), "model: " + time(own(d)));
      else k.foot("line: " + time(escape(+s.E, 86, 222).T), "no dot here", (+s.E).toFixed(2) + " MeV");
    } });
})();
