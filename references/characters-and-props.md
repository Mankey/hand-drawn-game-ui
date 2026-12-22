# Characters, props, places: poses.py

Every drawing starts as a quick 3D scene, because a computer can pose, light and turn a figure correctly, and then `ink.py` draws over it like a person with a brush. The 3D part never has to look good by itself. It only has to have a **clear silhouette, chunky shapes and plain colours**.

## Contents
1. The loop
2. pose() keys
3. Arms, legs, camera
4. A look for your hero
5. The game's own model
6. Icons
7. Props that exist, and your own
8. Places and tints
9. Without Blender: finished pictures
10. When a drawing looks wrong

## 1. The loop

```
python draw.py <project> all --preview        # contact sheet preview.jpg, about 5 s per drawing. Look at it. Fix poses. Repeat.
python draw.py <project> swing_a,swing_b      # inks only these
python draw.py <project> all                  # everything, all three line versions
python draw.py <project> hero --ink-only      # same pose, new lines: try another style from style.json in seconds
```
Judge poses in the preview as black shapes: would you know what happens if the figure was only a shadow? Expect three to six rounds for the star of the shop and one or two for the rest. `CUT OFF at top` means the camera is too close or aimed wrong. Backgrounds that should fill the frame get `full=True` and are not reported. `fit=.9` in a pose or scene zooms until the drawing fills 90 % of its picture, no more searching for the distance.

## 2. pose() keys

```python
pose('cheer', outfit='jacket', hair='spikes', eyes='anime', mouth='scream', mood='happy', wind=.6, shape=HERO, colors=dict(jacket=(40, 90, 200)),
     hips=(0, 0, 0), torso=(-8, 0, 6), head=(6, 0, -10), pos=(0, 0, 0),
     armR=arm((150, 30, 0), (20, 0, 0), 'fist', 1.3), armL=arm(...), legR=leg((40, 0, 0), (-60, 0, 0), (10, 0, 0)), legL=leg(),
     attach=[('crown', {}), ('in_hand', dict(side='Right', what='sword', turn=(-90, 0, 0)))], camera=cam(12, -4, 9.6, 26, (0, 0, 1.6)))
```

| Key | Values |
|---|---|
| `outfit` | `jacket`, `vest`, `overall`, `shirt` |
| `hair` | `locks`, `spikes`, `cap`, `hat` (hair that only shows below a helmet or crown), `none` |
| `eyes` | `anime`, `dots`, `glasses`, `closed` (asleep, laughing, in pain, depending on `mood`), `none` (for your own face as a prop) · `look=(x, y)` turns the pupils, -1 to 1 |
| `mood` (eyebrows) | `angry`, `happy`, `sad`, `smug`, `None` |
| `mouth` | `flat`, `smile`, `grin`, `scream` |
| `wind` | 0 to 1, lifts the hair |
| `shape` | `NORMAL`, `HERO` (broad, big hands) or your own: `{'Head': 1.6, 'Arm': (1.4, 1.1, 1.4), 'Leg': (1, .8, 1), 'Hand': 1.3}` as (width, height, depth) |
| `colors` | `skin shirt jacket pants shoe sole hair hair2 cap lens frame iris pupil brow` |
| `light` | direction the light comes from, default `(.75, .55, .95)` = top left |

**Layers of one figure**: `body=False` draws only the things in `attach`, from the same camera. So a hat can be squashed, or a hand can lie in front of a panel while the body is behind it:
```python
COOK = dict(outfit='shirt', armR=arm((95, 10, 0)), camera=cam(8, 0, 9, 26, (0, 0, 1.6)))
pose('cook', **COOK, attach=[('apron', {})])
pose('cook_hat', **COOK, attach=[('big_hat', {})], body=False)      # own prop, see part 7
```
On the page give both the same x, y, w and h, and they fit together.

Several figures in one drawing: `scene('duo', [], figures=[dict(...), dict(pos=(2.4, -1, 0), ...)], camera=...)`, each dict takes the keys above.

## 3. Arms, legs, camera

Angles in degrees. The figure looks at you, so its **right arm is on the left side of the picture**.

- `hips`, `torso`: first number leans, **negative = forward**, positive = back. Third number twists.
- `head`: first number positive = looks up, negative = down. Third number turns it.
- `arm(shoulder, elbow, hand, big, long, wrist)`: shoulder is `(lift, spread, swing)`. Lift 0 hangs, 90 points at the viewer, 170 points up. Spread moves a **raised** arm outwards: + for right, - for left. Swing turns a lifted arm to the side.
- `elbow` first number bends, positive only. `wrist` first number tips a tool: with a forward arm, -60 points the tool more at the viewer.
- `leg(hip, knee, foot)`: hip positive lifts the leg forward, knee negative bends it back.
- `cam(az, el, dist, lens, target, roll, aspect)`: small `lens` (20 to 26) with small `dist` (8 to 10) makes whatever is near gigantic. Low camera (`el` -8 to 0) = powerful, high camera = small and funny. `roll` tilts, 3 to 6 is plenty. `aspect=(1.25, 1)` for wide drawings.

What makes a pose strong: twist hips and torso in opposite directions, one leg clearly different from the other, head towards the viewer although the body is not, one hand far in front. Straight limbs at right angles look like a toy on a shelf.

## 4. A look for your hero

Put everything that stays the same into one dict and use it in every pose. Two unusual features are enough to be remembered: hat too large, one orange glove, tiny legs, huge glasses. Exaggerate with `shape`, a head of 1.5 to 1.7 reads well at small sizes.

## 5. The game's own model

If the game has a figure, use it, players want to see *that*. Export it posed as .glb, .fbx, .obj or .blend:

```python
scene('dragon', [('rubble', dict(items=[(-2, 1, 0, .6), (2.2, .6, 0, .5)]))], models=[dict(path='dragon.glb', height=5, turn=(0, 0, 25), paint={'Body': (230, 80, 60)})], camera=cam(-14, 4, 11, 32, (0, 0, 2.4)))
```
`height` scales it, `turn` rotates it (you see its back? add 180 to the last number), `paint` replaces material colours by name (the names are printed while drawing). Models that are light grey everywhere need `paint`. Very detailed or realistic models give dirty lines; use a simplified version. In Roblox Studio: right click the model, Export Selection, gives an .obj. Only use models the user made or may use.

## 6. Icons

`icon('fish', [('my_fish', dict(turn=(0, 10, -15), s=1.1))])` makes `ic_fish`. All icons share one camera and are inked with thicker lines (`icon_weight` in style.json), which is why they look like one set.

Shown at 50 px, only the outline survives. One object per icon, fat, slightly turned. Icons fill their picture by themselves (`fit=.86`), so `s` only matters between several things in one icon. If two icons have the same outline, change one of them.

## 7. Props that exist, and your own

Ready: `bill bundle coin pile sack crown throne chest gift gem heart potion bolt star clover clock muscle big_fist gear book heads crate pickaxe sword dynamite helmet rubble in_hand house town mine cloud`. Most take `pos, turn, s` and `color`. `sack` has a dollar sign, `sign=False` makes it a flour sack. `in_hand` follows the wrist; with `free=True` the thing stays at the hand but keeps its own direction, which is right for signs, pans and cards that should face the viewer.

They are generic. The three or four props that carry your idea should be built for this game, it is ten to thirty lines each:

```python
import numpy as np

@prop
def fish(b, K, pos=(0, 0, 0), turn=(0, 0, 0), s=1.0):
    with b.at(pos, euler(turn), s):
        b.ball((0, 0, 0), (1.2, .45, .75), 'P_orange')                       # body: size per axis
        b.slab([(-1.0, 0), (-1.9, .7), (-1.6, 0), (-1.9, -.7)], .18, 'P_orangedk', center=(-1.45, 0))   # tail: flat cut-out, outline in x and z
        b.ball((.65, .38, .18), .2, 'P_white')                               # eye, on the front side (+y)
        b.ball((.70, .54, .18), .1, 'P_black')
        b.tube([(.2, .45, -.1), (.5, .5, -.25), (.8, .42, -.2)], .05, 'P_black')   # mouth: tube along points
```

Building blocks of `b`: `box(mat, V(x, y, z), hard)` soft box (hard 3 = pillow, 9 = crisp) · `ball(pos, r, mat)` · `tube(points, r, mat)`, `r` may be a list to get thicker and thinner · `lathe([(radius, z), ...], mat)` turned shape such as bottle or bell · `slab([(x, z), ...], thickness, mat, center)` flat cut-out · `ring(r, z, thickness, mat)` · `at(pos, matrix, scale)` for nesting. x = side, **+y = towards the viewer**, z = up. Because the viewer stands in front, +x is the left side of the picture.

Colours: `P_` plus `green greendk gold golddk red reddk wood wooddk white grey dark glass purple blue paper black pink stone teal tealdk orange orangedk lamp`. Own ones: `PROP_COLORS['mustard'] = (214, 160, 30)` at the top of poses.py, then `'P_mustard'`.

Make thin things twice as thick as in reality, otherwise the line swallows them.

## 8. Places and tints

`scene('harbour', [('my_harbour', {})], camera=cam(0, 5, 46, 48, (0, 0, 5), 0, (2.2, 1)))` draws a wide place once in full colour. In `style.json` turn it into backgrounds:

```json
"tints": { "harbour_night": ["harbour", "#0c2036", "#1d4a68", "#4e8aa0", "#ffd257"] }
```
dark, middle, light and, if wanted, a glow for everything that was strongly yellow (lamps, windows). `house(...)` and `town` give crooked houses, `curl=0` for plain roofs.

## 9. Without Blender: finished pictures

`python ink.py --image cutout.png <project>/art hero --style brush` takes a picture **with transparent background** and gives it the same line, paint and boiling. Shading is only guessed, so results are weaker than with 3D; good for photos of real objects, sprites and renders the user already has. Take only pictures the user made or may use.

## 10. When a drawing looks wrong

| Problem | Fix |
|---|---|
| soft or blurry because it is shown very large | `"sizes": {"monster": 1800}` in style.json draws only this one larger |
| dirty, too many lines | fewer small parts, or larger picture: `figure_size` 1400 |
| lines too thin or fat when shown small | `"weights": {"hero": 1.3}` in style.json for one drawing, `icon_weight` for all icons |
| face too dark | turn the head to the light, or `light=(.2, 1, .7)` (more from the front) |
| figure melts into the panel | another panel colour, or a pale `brush` stroke between them. Not a glow |
| hand and tool are one lump | turn the wrist, or move the tool out with `pos` |
| looks like a plastic toy | another style, more twist in the pose, `wind`, stronger `shape` |
