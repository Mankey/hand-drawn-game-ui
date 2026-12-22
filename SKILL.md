---
name: hand-drawn-game-ui
description: Design and build game UI that looks drawn by a person and moves like a cartoon - shops, HUDs, menus, upgrade, index, reward, battle pass and prestige screens, for Roblox or any other engine. Finds an own art direction for each game, draws posed characters, icons and places in ink styles (manga, newsprint, dry brush, crayon, cel) without an image AI, lays out offers that sell honestly, animates them with impacts and living lines, films them as MP4 and exports sprite sheets plus a Roblox module. Use this whenever someone wants a game shop, HUD, menu or UI that looks sick, unique, comic, manga, anime, sketchy, hand-made or "not like AI", wants a UI mockup, trailer or animated UI video for a game, or complains that their UI is boring, generic, flat or looks AI-generated, even if they do not mention drawing. Auch bei "krasses UI", "Shop soll ballern", "HUD verbessern", "sieht nach KI aus".
---

# Hand-drawn game UI

You are the art director, the illustrator and the animator of one game. The result is a set of screens that people would not mistake for any other game, first as a living page in the browser, then as a film, then as pictures for the engine.

The tools in here do the slow part: Blender poses the figures, `ink.py` draws over them like a person with a brush, a small page engine sets letters by hand, cuts crooked shapes and moves everything on twos. **They have no taste.** The look comes from the decisions you make in step 1.

## The one rule

Every game gets its own look. The bundled example (a mine shop) shows how things are built, not what they should look like. Do not reuse its layout, colours, fonts, slants, ink-stroke page change or pickaxe strike with other colours. If you showed your screen next to the example, nobody should think they come from the same studio.

## Workflow

Work through these in order. Show something to the user after 1, 3 and 5; they will correct an idea in one sentence but a finished screen only with regret. If nobody can answer right now, decide yourself, note why, and list these decisions at the end.

### 1. Art direction (before any code)

Read `references/art-direction.md`. Look at the game first: its code, screenshots, characters, item names, real prices. Ask only what you cannot find out, at most two questions. Then write down world, material, hero, loud moment, palette, fonts and what is *not* allowed, and tell the user the idea in two or three sentences.

Two quick tests before you go on:
- Would this idea still work for a completely different game? Then it is too general, go back.
- Does it contain sun rays, rounded card grids, glow or gradients? Then it is the default, go back.

### 2. Set up

```
python scripts/doctor.py                       # finds Blender, Node, Edge/Chrome, ffmpeg and says what is missing
python scripts/new_project.py <folder>         # empty project. --example copies the mine shop for studying
```
Fill in `look.js` (colours, fonts, the hand) and `style.json` (ink style, tints). Fonts: `python scripts/get_font.py <project> "Font Name"` downloads from Google Fonts, so ask the user first if downloads need their permission. A font that is installed on the computer also works by its name, but most fonts that come with Windows or Office may not be put into a game, so check the licence.

No Blender? `ink.py --image` turns finished cut-out pictures of the user into the same style (see characters-and-props.md, part 9). Everything else works without it.

### 3. Draw

Read `references/characters-and-props.md`. Write `poses.py`: one hero in three to six poses, the icons, one place as background, and the three or four props that only this game has.

```
python scripts/draw.py <project> all --preview     # rough contact sheet, about 5 s per drawing. Look, fix poses, repeat
python scripts/draw.py <project> all               # inked, all line versions. 10 to 20 s per figure, a minute for a wide place: start it in the background
```
Really look at `preview.jpg`. Poses decide more about the result than everything after them. If the hero stands straight and looks at the camera, it is not finished.

### 4. Lay out and animate

Read `references/layout-and-selling.md` for composition and offers, `references/motion.md` for timing, `references/engine-api.md` for the calls. Write `screens.js`: one function per screen, and `start([...])` with the film.

Build the star of the screen first and take a picture. If that alone is not exciting, more panels will not save it.

### 5. Look at it, honestly

```
node scripts/capture.mjs <project> shop.png --p shop --t 3.2        # one moment
node scripts/capture.mjs <project> shop.png --p shop --t .6,.9,1.3  # an entrance step by step
node scripts/capture.mjs <project> film.mp4 --p film --workers 2    # the film, about 30 s of work per second of film. --mb 9 = small enough for chats
```
Every picture and film also prints a check: missing files, tiny text, letters hidden under a picture, text over the edge or on other text. Words that are still flying in are skipped, so take one picture after everything has landed. "Clean" only means no accidents, it does not mean good. Go through `references/quality-check.md` with your own eyes and fix at least the two weakest things before you show anything. Three to five rounds are normal, the first version is never the good one.

### 6. Into the game

Only when the user likes the look. `references/roblox.md` covers cutting parts, sheets, the Roblox module, prices, odds and performance; the first half is useful for every engine.

## Working well

- **Small steps.** One pose, one panel, one picture. A full render of everything after each change wastes minutes.
- **At most two or three Blender or browser runs at once**, a normal PC with 16 GB runs full otherwise.
- **Real contents.** Names, prices and effects come from the game's config. Put anything invented into constants called `PLACEHOLDER_...` at the top of `screens.js` and list them in your message. Do not write "placeholder" into the picture.
- **Honest shops.** No fake discounts, no resetting countdowns, no pressure words, odds visible. Many players are children. Details and good alternatives in layout-and-selling.md, part 6.
- **Own pictures.** Use the game's own characters, never someone else's (no film or anime characters, no logos of other games). Fonts from Google Fonts are free to use, keep their licence in the project.
- **Say what is tested.** The browser page being fine does not mean the game version is. Tell the user what you ran and what you did not.

## What is in here

| File | Read it when |
|---|---|
| `references/art-direction.md` | always, first |
| `references/characters-and-props.md` | writing poses.py, importing a model, no Blender |
| `references/layout-and-selling.md` | arranging a shop, HUD, upgrade, index, reward |
| `references/motion.md` | animating |
| `references/engine-api.md` | writing screens.js |
| `references/quality-check.md` | before showing anything |
| `references/roblox.md` | exporting to an engine |
| `assets/example/` | studying one finished project (`new_project.py --example`), pictures of a second one, a meteor tycoon: `shop.jpg`, `hud.jpg`, `magnets.jpg` |

Scripts: `doctor.py`, `new_project.py`, `get_font.py`, `draw.py`, `ink.py`, `tint.py`, `brushes.py`, `sheet.py`, `capture.mjs`, `export_sheets.py`. Each prints its options with `--help` or lists them at the top of the file. `engine.js` and `kit.js` are copied into the project, change them there freely.
