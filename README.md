# Hand-Drawn Game UI

A skill for Claude that designs and builds game UI that looks drawn by a person and moves like a cartoon: shops, HUDs, menus, upgrade screens, indexes, reward screens, battle passes and prestige screens, for Roblox or any other engine.

![Shop of a meteor tycoon: starter kit, passes and egg](assets/example/shop.jpg)

| Magnets | HUD |
|---|---|
| ![Magnet upgrade page](assets/example/magnets.jpg) | ![Game screen with the Pull button](assets/example/hud.jpg) |

*Made with this skill: a meteor tycoon in Roblox.*

No image AI. Blender poses the figures, a script inks them like a person with a brush, and a small page engine sets the letters by hand, cuts crooked shapes and moves everything on twos. Screens are built first as a living page in the browser, then filmed as MP4, then exported as sprite sheets plus a Roblox module.

**Every game gets its own look.** The bundled example in `assets/example` only shows how it works. Please do not rebuild it, or every game ends up looking the same.

## What it does

- Finds an art direction for your specific game before any code: world, material, hero, palette, fonts, and what is not allowed
- Draws posed characters, icons and places in ink styles (manga, newsprint, dry brush, crayon, cel)
- Lays out shops and offers that sell honestly: no fake discounts, no resetting countdowns, odds visible
- Animates with impacts and living lines, then films the result
- Exports sprite sheets and a Roblox Luau module (`assets/roblox/InkUi.luau`)

## Install

**Claude app:** upload the `hand-drawn-game-ui.skill` file in the skills settings.

**Claude Code:** clone this repo into your skills folder:

```bash
git clone https://github.com/Mankey/hand-drawn-game-ui.git ~/.claude/skills/hand-drawn-game-ui
```

On Windows that folder is `C:\Users\YOURNAME\.claude\skills\`.

## Requirements

- Blender 4.2 or newer
- Node 22 or newer
- Python 3.10 or newer with `numpy` and `pillow`
- Edge or Chrome
- ffmpeg, for videos

Claude checks this itself at the start (`scripts/doctor.py`) and tells you what is missing. Works best with Claude Code on your own computer. No Blender? `ink.py --image` turns your own finished cut-out pictures into the same style, and everything else still works.

## Say something like

- "Make a sick shop UI for my fishing game. The hero is a pelican."
- "My HUD looks AI-generated. Redo it to fit my horror game."
- "Here is my dragon as a glb. Build a starter pack page and a video of it."

The more you say about your game (character, place, real prices, what is being sold), the less it looks like everyone else's.

## What is in here

| Path | What it is |
|---|---|
| `SKILL.md` | The skill itself: workflow, rules, quality gates |
| `references/` | Art direction, characters and props, layout and selling, motion, engine API, quality check, Roblox export |
| `scripts/` | Doctor, project setup, drawing, inking, capture/film, sheet export, Blender helpers |
| `assets/template/` | The page engine, UI kit and starter project copied into new projects |
| `assets/example/` | One finished project to study, plus the screenshots above |
| `assets/roblox/` | `InkUi.luau`, a tested starting point for Roblox, not a finished game system |
| `LICENSES/` | Font licenses |

## Fonts

Bundled fonts are under the SIL Open Font License, see `LICENSES/`.

---

*(Deutsch)*

Ein Skill für Claude. Er entwirft und baut Shop, HUD und Menüs für dein Spiel, die gezeichnet aussehen und sich wie ein Zeichentrick bewegen. Ohne Bild-KI: Blender stellt die Figuren hin, ein Programm zieht die Tuschelinien darüber.

**Jedes Spiel bekommt seinen eigenen Look.** Der Bergbau-Laden in `assets/example` zeigt nur, wie es geht. Bitte nicht nachbauen, sonst sehen alle gleich aus.

**Installieren**
- Claude App: die Datei `hand-drawn-game-ui.skill` in den Einstellungen bei den Skills hochladen.
- Claude Code: den Ordner `hand-drawn-game-ui` nach `~/.claude/skills/` legen (Windows: `C:\Users\DEINNAME\.claude\skills\`).

**Du brauchst** Blender 4.2 oder neuer, Node 22 oder neuer, Python 3.10 oder neuer mit `numpy` und `pillow`, dazu Edge oder Chrome. Für Videos noch ffmpeg. Claude prüft das am Anfang selbst und sagt, was fehlt. Am besten läuft es mit Claude Code auf dem eigenen PC.

**Sag zum Beispiel**
- „Mach mir ein krasses Shop-UI für mein Angelspiel. Figur ist ein Pelikan.“
- „Mein HUD sieht nach KI aus. Mach es neu, passend zu meinem Horrorspiel.“
- „Hier ist mein Drache als glb. Bau eine Seite für das Starter-Paket und ein Video davon.“

Je mehr du über dein Spiel sagst (Figur, Ort, echte Preise, was verkauft wird), desto weniger sieht es aus wie bei anderen.
