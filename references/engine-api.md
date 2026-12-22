# Engine reference (engine.js, kit.js)

One page, one SVG, no libraries. A screen is a function that draws into a group once; after that every movement is a function of time. `render(t)` therefore always shows the same picture for the same `t`, which is why it can be filmed and checked.

## Contents
1. Files and addresses
2. Screens, clicks, film
3. Moving things
4. Pictures and brushes
5. Shapes
6. Lettering
7. Prices and tags
8. Impact
9. Kit parts
10. Recipes
11. Mistakes that cost time

## 1. Files and addresses

`look.js` (colours, fonts, hand) → `engine.js` → `kit.js` → `screens.js`. Pictures are in `art/` (`name_0.png`, `_1`, `_2`), strokes in `brush/`.

`index.html?p=shop` opens a screen live and clickable · `?p=film` plays the film · `&t=3` freezes second 3 · `&w=1280&h=720` other size. `W` and `H` are the size of the screen, so there are two ways to build:

- **HUD**: place things at the edges with `W - 90`, `H - 60`. They stay in the corners on every screen.
- **Shop, upgrade, reward**: draw the background first, then `p = stage(p)`. From there on use fixed coordinates for `LOOK.size` (874 x 402). On a PC the whole layout grows and stays in the middle. Without `stage` it would sit in the top left corner.

In code: `L` is the look (`L.ink`, `L.buy`, `L.accent` ...).

## 2. Screens, clicks, film

```js
SCREENS.shop = (p, opt) => { ... };                         // p = group to draw into
hot(g, 'buy_kit', () => go('thanks'));                      // makes g clickable, gives it a name and the press movement. Returns g
cut(g, 'panel_red');                                        // marks g so that capture.mjs --cut can save it as its own picture
start([{ screen: 'hud', secs: 3, taps: { shop: 2.4 } }, { screen: 'shop', secs: 6, taps: { buy_kit: 4.2 } }]);   // last line of screens.js
```

`taps` shows a finger and the press movement of the part with that `hot` name at that second (seconds count from the start of the screen). It does not run the button's action, because every picture of a film must depend on the time alone. What happens after the tap is passed as an option: `{ screen: 'shop', secs: 7, taps: { buy_kit: 5.4 }, opt: { sold: 5.5 } }`, and the screen reads `opt.sold` as the second of the purchase. The live action calls the same thing: `() => go('shop', { sold: .1 })`. The page change starts .42 s before a screen ends, so the tap that causes it belongs at about `secs - .55`. `start([...], { loop: true })` begins and ends covered by the page change, then the film repeats without a visible seam. Its first picture is covered too, so leave it out when the film is posted in a chat that shows the first picture as preview.

## 3. Moving things

`part(p, px, py, fn)` returns a group that turns and scales around the point `px, py`. `fn(t)` returns any of `{x, y, r, s, sx, sy, o}` (shift, angle, scale, opacity) or `{gone: 1}`. Without `fn` it stands still.

| Call | What it gives |
|---|---|
| `slam(t, t0, {x, y, r, big, d})` | flies in from that offset, squashes, settles. Before `t0` it is gone |
| `lean(z, angle)` | adds a resting angle to a slam |
| `press(t, t0)` | scale of a button press |
| `nudge(t, every, strength)` | short wiggle, long rest, returns an angle |
| `spring(t, t0, strength)` | one decaying swing |
| `twos(t)` | time in twelfths, for everything alive |
| `shake(t0, force)` | jolts the whole screen, 3 light to 11 brutal |
| `onTime(fn)` | anything else that changes, e.g. a counter |

Parts can sit inside parts: panel slams in, the figure inside breathes, its icon wiggles.

## 4. Pictures and brushes

- `art(p, name, x, y, w, h, {dir, phase})` drawing with boiling line. Give `w` and `h` the proportions of the drawing (`aspect` in poses.py). Leave out `h` for squares.
- `frames(p, [names], x, y, w, h, t => index)` poses of one movement. All of them share the same box, so draw them with the same camera. Index -1 shows nothing.
- `brush(p, name, x, y, w, h, color, {r, o})` a stroke in any colour. Names: `stroke_0..3` (dry, frayed), `bar_0..2` (full, good behind text), `splat_0..2`, `dots`, `dots_side`, `wash_0..2`, `paper`.
- `dots(p, x, y, w, h, color, {o, side})` printed dots that fade out to the top. The lower edge is straight and hard: it belongs at the bottom edge of a panel (`q.inside`), never in the open.

## 5. Shapes

- `quad(x, y, w, h, seed, j)` four corners of a rectangle nobody measured. `j` = how far they are off.
- `area(p, points, color, {border, rim, shadow, wild, seed})` filled shape with hand-made border.
- `panel(p, points, color, {t0, from, force, border, rim, shadow, seed, wash, fn})` big field. Returns `{g, inside, front, x0, x1, y0, y1, mx, my}`. Backgrounds into `inside` (clipped to the shape), content into `front`.
- `standIn(q, points)` group for a figure that may stick out at the top and sides but is cut at the panel's bottom edge.

Points run clockwise from the top left: `[[x, y], [x, y], [x, y], [x, y]]`. Any number of points works, only `standIn` needs the bottom right and bottom left corner as points 3 and 4.

## 6. Lettering

`word(p, text, x, y, size, {...})`, `y` is the base line. Returns the group, `.wide` is its width.

| Option | Meaning |
|---|---|
| `f` | `'d'` loud (default), `'b'` calm, `'i'` extra |
| `color`, `low`, `lowAt` | fill, second colour for the lower part, where it starts |
| `an` | `'m'` centred, `'e'` ends at x |
| `max` | shrinks to this width. Set it whenever text can change or be translated |
| `r`, `skew` | angle, slant |
| `st`, `sh` | outline and shadow, 0 = none |
| `t0`, `step` | letters slam in one after the other |
| `wild`, `seed` | disorder, another arrangement |

`label(...)` is the same with the calm font, thin outline and little disorder. `measure(text, size, font)` returns the width. `lit('#hex', .3)` lightens, `-.3` darkens.

## 7. Prices and tags

- `price(p, x, y, w, h, '99', {cur, off, fn, r, size, color, dark, shape})` torn paper button. `cur` = `'coin'`, `'robux'`, `'none'` or an icon name like `'ic_gem'`; default is `currency` in look.js. `off: true` = cannot afford it. `shape: (x, y, w, h) => points` replaces the torn paper by your own outline. The Robux mark is a hand-drawn stand-in; inside Roblox use the official one.
- `tag(p, 'NEW', x, y, size, color, {r, fn, an, text})` small crooked label.

## 8. Impact

`splat(p, x, y, size, color, t0, seconds, n)` · `crumbs(p, x, y, seed, t0, colorOrList, count, reach)` · `cracks(p, x, y, length, seed, t0, count)` (stay). Put cracks into `inside`, splats under the hand, crumbs on top of everything.

`strike(t0, every, count)` returns `{pose(t), u(t), at: [hit times]}` for three-pose hits, see motion.md.

## 9. Kit parts (kit.js belongs to the project, change it)

`backdrop(p, {tones, art, ratio, up, sway, extra})` · `drift(p, art, x, y, w, h, speed)` · `tabs(p, x, y, [[text, icon, width, action]], active, {vertical, t0})` (names: `tab_<text>`) · `wallet(p, x, y, text, icon, t0)` · `closeButton(p, x, y, t0, action)` (name `close`) · `badge(p, x, y, text)` · `bar(p, x, y, w, h, value, color, {t0})` · `arrow(p, x, y)` · `hudButton(p, name, icon, text, x, y, size, color, {i, alert, action, from})` · `falling(p, x, y, w, h, count, draw)` · `rising(p, x, y, w, h, count)`.

They are there to save time on the boring parts. If tabs or HUD buttons should be special in this game (hooks, keys, licence plates), rewrite them.

## 10. Recipes

**An offer panel**
```js
const P = [[546, 62], [862, 70], [852, 214], [560, 206]], q = panel(p, P, '#e2402c', { t0: .7, force: 4, from: { x: 260, r: 9 } });
dots(q.inside, 540, 110, 330, 110, '#7d0f22', { o: .8 });                       // 1 tone at the bottom
brush(q.inside, 'stroke_2', 540, 86, 340, 90, '#ff7a3c', { r: -5 });            // 2 one bold stroke behind the figure
art(part(standIn(q, P), 640, 200, t => ({ r: 2 * Math.sin(twos(t) * 3) })), 'panic', 536, 28, 206);   // 3 figure, breaks out at the top
word(q.front, 'BOOM BOX', 704, 122, 38, { low: L.accent, max: 142 });           // 4 name or benefit
hot(price(q.front, 712, 154, 128, 42, '149'), 'buy_boom');                      // 5 price
```

**A sticker instead of a comic panel**: `area(p, points, color, { rim: 6, border: 1.5, shadow: 3, wild: .5 })`

**A shape of your own** (hexagon, fish, plank): any list of points.
```js
const plank = (x, y, w, h) => [[x, y + 4], [x + 14, y], [x + w - 9, y + 2], [x + w, y + h * .4], [x + w - 7, y + h], [x + 8, y + h - 3], [x + 3, y + h * .6]];
panel(p, plank(120, 80, 400, 90), '#b9763c');  price(p, 200, 120, 130, 40, '75', { shape: plank });
```

**A counter that counts up**
```js
const g = el('g', {}, p), steps = [0, 40, 75, 100].map(n => word(g, String(n), 400, 200, 40, { an: 'm' }));
onTime(t => { const k = Math.min(3, Math.floor((t - 1) * 12)); steps.forEach((s, i) => s.style.display = i === Math.max(0, k) ? '' : 'none'); });
```

## 11. Mistakes that cost time

- Random numbers inside `fn(t)`: the picture then differs on every call and flickers. Take them from `rnd(seed)` once, outside.
- `t0` set for a figure but not for its panel: the figure hangs in the air for a moment.
- Text drawn before the figure: it disappears behind it. Order in the code = order on the screen.
- `art()` with the wrong proportions squeezes the drawing. Width / height must equal `aspect`.
- A picture drawn after a word may cover it. The check names the hidden letters, move the word or draw it later.
- Letters are single elements. To change a text, draw the new one and hide the old one.
