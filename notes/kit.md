# Home page tiles: light in a dark room

A style guide for the small pictures on the home page. The helpers are in `tiles/kit.py`; `tiles/electron.py` is a good example to read first.

## Style

- A tile is the inside of `<svg viewBox="0 0 240 150">`. The page shows it about 180 px wide: one physics idea, read at a glance. No words, numbers or letters.
- Draw each tile once, for the dark stage. `site.css` paints the stage, with a soft glow in the path's colour: dark on the dark page, pale on the light page. Do not draw a background.
- **On the light page** `tiles/daylight.py` turns each fixed colour into ink on paper. Look at every new tile on both pages. If a colour reads badly there, give it a line in `OWN` or a name in `ROLES`. A colour that is the physics itself (a spectrum, a soap film, a hot body) is written with `daylight.true("#…")`, and is the same on both pages.
- **Only light and particles glow.** Apparatus and inert matter are dim blue-grey. If everything glows, nothing does.
- Look for a strong composition and some depth: a table seen at a slant, a block with a lit top, moments one behind the other.
- Main glowing lines 2.8 to 3.5 wide, quiet ones 1.5 to 2.5, apparatus edges 1.2 to 2.6.
- Neighbours in a path must differ in outline.

The readers are late high school and first-year university students. A bit playful, never childish: no faces or eyes, mascots, toys or candy styling.

## Physics

Read `lesson.md` first. The picture must not show anything the lesson calls wrong.

- A shape that has a formula is computed, with the lesson's formula. Directions come from the lesson's `figure.js`.
- **Waves.** Behind a wall a wave has the same wavelength as before it, only lower. Inside the wall it dies away as a true exponential. In light, the electric and the magnetic wave peak together. Copied photons are in step.
- **States and steps.** The lowest state sits above the bottom of its well, never on it. Steps have their true spacing. No more than two electrons on a shelf, with opposite spins.
- **Clouds.** The dots of a cloud follow the density of the state, the square of its wave.
- **Fields and forces.** Field lines are computed, and crowd where the field is strong. The bend of a path fits the sign of the charge and the direction of the field. An even field turns a magnet but does not pull it.
- **Spin.** A beam splits into exactly two spots.
- **Light.** Rays obey the law of refraction, and the rays through a lens really meet. Beam widths follow the light that is left, for example after each filter. Beams leave a crystal with flat, parallel faces parallel to the way they came.
- **Glow of hot things.** The peak moves to shorter waves as the thing gets hotter, and the hotter curve is higher everywhere.
- **Left and right.** Where a curve leans or a beam bends, check the side against the lesson.

## Colours

| Name | Use |
|---|---|
| `P` | The path's light: the main thing |
| `C`, `R` | A second and a third light or particle. `C` is also glass |
| `I` | Edges of apparatus. Dim: never the main thing |
| `BODY`, `LIT` | Solid matter in the shade, and its lit side |
| `BLUE`, `GOLD` | Light that is really blue; a detector that clicks |
| `STAGE` | The room itself |

Other fixed colours only where the real colour is the lesson (prism, soap film, sky, hot things).

## Limits

- No `<filter>`, no animation, no script. Under 14 kB a tile.
- Ids start with the lesson's folder name. `Tile` does this for you: do not write ids by hand.
- Fixed seeds: `random.Random(4)`, so that each build gives the same picture.
- `check.py` reports a tile whose `<path>` points or `<circle>`s leave 240 by 150 by more than 1, unless its name is in the list `_clipped` there. It does not follow `transform`, so a shape drawn round 0, 0 and moved counts as outside. Halos are ellipses and do not count. All of "Follow the electron" is in the list.

## A tile

```python
from tiles.kit import C, I, P, R, Tile, dim, fill, line, sample
PICTURES = {}

def falling():      # say what it shows and which formula it uses
    t = Tile("my-lesson")                                  # the folder name
    s = t.block("M0 110H240V150H0Z")                       # dim things first
    s += t.trail(120, 20, 120, 80) + t.particle(120, 80, 9)
    return t.done(s)                                       # adds the <defs>: always last
PICTURES["my-lesson"] = falling()
```

A tile goes in the file of its path, such as `tiles/atom.py`. A new path needs a new file, and the file's name in the list in `pictures.py`.

## The kit

`d` is path text or a list of points. `c` is a colour or a paint, `w` a width, `o` a strength from 0 to 1. Angles are in radians, clockwise from the right, since y runs down.

**Glowing** (methods of `Tile`)

| Call | Gives |
|---|---|
| `line(d, c, w, o, core)` | A beam or curve. `core=0` leaves out its white middle |
| `photon(x, y, ang, a, s, lam, c, w, o, h)` | A lump of light round x, y with an arrow head. `a` height, `s` half length, `lam` one wave. It reaches 2.1 s back and 2.1 s + h forward |
| `particle(x, y, r, c, o)` | A glowing ball |
| `trail(x1, y1, x2, y2, c, w, o)` | The way it came, fading in towards x2, y2 |
| `arrow(x1, y1, x2, y2, c, w, o, h)` | A straight glowing arrow |
| `dots(pts, c, w, o)` | A cloud, or hits on a screen, in one path |
| `area(pts, base, c, top, foot)` | The space between a curve and the level `base` |
| `halo(x, y, r, c, o, ry)` | A soft patch of light |

**Dim**

| Call | Gives |
|---|---|
| `t.block(d, edge)` | Solid apparatus, lit from above |
| `t.ball(x, y, r)` | An atom that gives no light |
| `t.glass(d, o)` | Glass |
| `dim(d, w, o, more)` | An edge or a wire |

**Paints**, used as a colour: `t.fade(x1, y1, x2, y2, *stops)` along a line, `t.shade(*stops)` from the top to the foot of a shape, `t.spread(x, y, r, *stops)` outwards. A stop is `(place, colour, strength)`.

**Small helpers**: `fill(d, c, o)`, `stroke(d, c, w, o, more)`, `head(x, y, ang, h, c, o)`, `mix(c, percent)` for a solid colour that hides what is behind it, `t.clip(d, inside)`, `sample(g, a, b, n)` for n + 1 points of a curve, `line(pts)` for path text. `BUTT` as `more` gives square ends, for a bar whose length means something.

## Look at it

At 180 px and at 360 px, on the light page and on the dark one. Is the idea there without the title? Does anything dim compete with the light?
