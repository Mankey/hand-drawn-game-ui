# Art direction: find a look that belongs to this one game

Read this before touching any file. The tools can draw almost anything, so the look has to come from decisions. If you skip this step you will end up with the demo in other colours, and every game made with this skill will look like a sister of the next. That is the one failure that ruins the whole thing: players notice "I have seen this" faster than they notice quality.

## Contents
1. The five decisions
2. What is the UI made of? (table of ideas)
3. Colour
4. Lettering
5. The hand (ink style and shape settings)
6. What gives a page away as machine-made
7. Write it down

## 1. The five decisions

Take them in this order, together with the user if they are around. If they only said "make it sick", decide yourself, tell them the idea in two sentences and go.

1. **World**: what does the player do, where, and who with? Take three nouns from the actual game (a fishing game: harbour, bait, storm). Everything you draw comes from these nouns.
2. **Material**: what would this UI be made of if it existed in that world? A harbour shop is painted on boat planks; a detective game lives on a cork board. One material per game.
3. **Hero**: one character or creature that appears in every important place, always with the same clothes. Use the game's own figure if it has one.
4. **One loud moment**: the single thing people would screenshot. A shark biting through the shop panel. A chef slamming the price on the counter with a cleaver. Everything else stays calmer than this.
5. **Palette and lettering**, see below.

Test for the idea: describe the screen without colours and without the word "cool". "A ferret sells gadgets out of an open trench coat, each offer hangs in a pocket" is an idea. "Colourful panels with a dynamic character" is not.

## 2. What is the UI made of?

Starting points, not a menu. Mix the game's world into them.

| Game about | Material | Panels are | Page change | Loud moment |
|---|---|---|---|---|
| fishing, pirates | painted boat planks | planks with rope, crooked nails | a wave washes over | a fish jumps through the shop and drags a price tag along |
| cooking, restaurants | order slips and a greasy counter | slips on a rail, cutting boards | a cloth wipes the counter | cleaver splits the offer into "old price" and "new content" |
| detective, horror | cork board at night | photos, torn notes, red thread | flashlight goes out and on | a hand reaches out of a photo |
| racing, cars | garage wall | licence plates, stickers on metal | tyre skids across | car door opens, driver throws out the keys |
| pets, farm | sticker album | die-cut stickers with white rim | page is turned | the pet kicks its own sticker off the page |
| space, robots | cargo crate labels | stamped sheet metal, hazard stripes | airlock closes | robot arm punches the price into metal |
| magic school | chalk board and notebook | chalk frames, taped notes | sponge wipes the board | a doodle climbs out of the notebook |
| fighting, anime | printed comic page | slanted comic panels | ink strokes | a fist breaks the panel border |
| city life, tycoon | street posters | wheat-paste posters, layered | new poster is slapped on top | the owner leans out of a billboard |
| digging, survival | supply shed | posters nailed to rock | dust cloud | the pickaxe cracks the poster (this is the bundled demo, so choose something else) |

If the user's game matches a row, do not copy the row either; ask what only their game has and let that thing *do* something to the material. Example: a cooking game would get order slips and a cleaver. But in this one the guests are monsters. So the guest has bitten through the menu card, its open mouth is the main offer, and the page change is two rows of teeth. Same row, but nobody else has it.

## 3. Colour

- Five or six colours named after things ("lamp yellow", "wet teal"). Write the names into `look.js`.
- **Ground** dark and quiet or light and quiet, never both. **Two loud colours** that fight each other. **One colour that only ever means "you can buy or press this"**, used nowhere else, so the eye finds every button at once.
- Give each offer its own colour field, but let neighbours differ in brightness as well as in hue. Check with a grey copy of the screen: the best offer must still win.
- Lines are the darkest tone of the palette (deep plum, bottle green, coffee), never pure black. This alone makes the drawing look printed and not generated.
- Backgrounds are the same drawing as the world art, reduced to three or four tones with `tints` in `style.json`. The background then belongs to the picture and still stays behind it.
- Skip purple-to-blue gradients, neon on black and rainbow borders. They are the default of half the games on the market.

## 4. Lettering

The loud font is the voice of the game. Bundled for a quick start: Bangers (cheeky, comic), Dela Gothic One (heavy, Japanese poster), Anton (tall, newspaper), Fredoka (round, friendly). Better: get one that nobody else has with `scripts/get_font.py`.

| Mood | Worth trying from Google Fonts |
|---|---|
| wood, western, harbour | Rye, Sancreek, Chango |
| horror, dirty | Creepster, Rubik Wet Paint, Nosifer (one word only) |
| sweet, pets | Chewy, Baloo 2 (800), Lilita One |
| anime, fighting | Dela Gothic One, RocknRoll One, Reggae One |
| school, notebook | Gochi Hand, Patrick Hand, Rubik Doodle Shadow |
| machines, racing | Black Ops One, Russo One, Bungee |
| street, posters | Bowlby One, Alfa Slab One, Rammetto One |

- Two fonts are enough: one loud, one calm and narrow for everything small. Barlow Condensed 800 is a good calm partner for most.
- Check that the font has the letters of the user's language (ä, ş, ł). Use `--subset latin-ext` for Turkish, Polish and similar.
- Digits must be unmistakable, a price of 149 that reads as 749 is a disaster. In Bangers, Anton, Barlow and most comic fonts the 1 looks like a 7 as soon as it leans. `LOOK.fonts.n` is the font for digits, preset to Dela Gothic One because its 1 has a foot. If you change it, write 149 and 749 next to each other and look. If letters stick together, raise `LOOK.track`.
- `word()` sets every letter by hand: size, angle and height differ slightly. Keep `wild` near 1 for titles, .5 for prices, .25 for small text. More is not funnier, it is only harder to read.

## 5. The hand

`style.json` picks the ink style for all drawings:

| style | reads as | goes well with |
|---|---|---|
| `manga` | brush line, hatching, fine dots | action, anime, adventure |
| `newsprint` | thin line, big printed dots, colour slips out of the line | street, retro, comedy |
| `brush` | very fat dry brush, deep shadows | horror, fighting, dark worlds |
| `crayon` | rough pencil line, visible strokes | pets, school, farm |
| `cel` | clean line, two flat tones | cartoon, cosy, sports |

`look.js` decides how shapes are cut. Four quite different hands:

| Hand | border | rim | shadow | wild | rough |
|---|---|---|---|---|---|
| comic page | 3.6 | 0 | 5 | 1.1 | 3.2 |
| stickers | 1.6 | 5 | 3 | .5 | 1 |
| cut paper | 0 | 0 | 5 | 1.4 | .6 |
| scratchy zine | 5 | 0 | 0 | 1.8 | 6 |

Choose the pair that fits the material: a sticker album wants `crayon` or `cel` with a rim, a horror cork board wants `brush` with cut paper. Shapes also do not have to be four-sided. `area()` and `panel()` take any list of points, and `price()` takes `shape:` for your own button (a fish, a bone, a licence plate).

## 6. What gives a page away as machine-made

People spot these in a second, and then nothing else on the screen counts:

- sun rays or a glowing burst behind the product
- identical rounded cards in a tidy grid, all with the same icon-title-price stack
- smooth gradients, glass, glow around everything
- everything centred, everything the same size, equal gaps everywhere
- characters standing straight and smiling at the camera
- emojis or thin line icons
- decoration that has nothing to do with the game: random sparkles, confetti, hexagons
- text that explains the design ("Epic deals await you!")

What makes it look made by a person: a clear favourite (one thing is far bigger), something that breaks its frame, overlaps, jokes in the details (the helmet is too big), empty spots on purpose, one crooked mistake that was left in because it is charming.

## 7. Write it down

Put this at the top of the project's `look.js`, then keep to it:

```
// World: night harbour, bait, storm.  Material: painted boat planks.
// Hero: Olga the pelican, yellow rain hat, always slightly annoyed.
// Loud moment: Olga spits the starter kit onto the counter.
// Colours: fog blue ground, buoy red + mustard, mint = buy.  Font: Chango + Barlow Condensed.
// Not allowed here: comic slants, ink wipes (that is the demo).
```
