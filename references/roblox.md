# From the page into the game

Parts 1 and 2 are for every engine, the rest is for Roblox.

## Contents
1. Decide what is a picture and what is live
2. Cut and pack
3. Roblox: the module
4. Upload
5. Prices, purchases, odds
6. Speed
7. Pitfalls
8. Test plan

## 1. Decide what is a picture and what is live

| Picture (drawn once) | Live (built in the engine) |
|---|---|
| panels, paper, buttons without text, figures, icons, brush strokes, titles that never change | prices, player money, levels, counters, timers, translated text |

A price drawn into a picture is wrong the day somebody changes it. So make an extra screen with the blank pieces:

```js
SCREENS.parts = p => {
  cut(price(p, 40, 40, 172, 50, '', { cur: 'none' }), 'paper_big');
  cut(price(p, 40, 120, 102, 36, '', { cur: 'none' }), 'paper_small');
  cut(price(p, 240, 120, 102, 36, '', { cur: 'none', off: true }), 'paper_off');
  const a = cut(part(p, 500, 160), 'panel_red'); panel(a, quad(420, 60, 180, 200, 3), '#c8442f', { border: 5 });
};
```
`cut(group, 'name')` marks a part, everything with `hot()` is marked already. Cutting a part leaves out all marked parts inside it, so a panel can be saved without its button and its figure.

## 2. Cut and pack

```
node scripts/capture.mjs <project> cuts_shop --p shop --cut star,title,close --versions 3
node scripts/capture.mjs <project> cuts_parts --p parts --cut all --versions 1
python scripts/export_sheets.py <project> export --art hero_a,hero_b,ic_gem --cuts cuts_shop cuts_parts --brushes stroke_0,splat_1 --scale .6
```
Result: `sheet_1.png ...`, `sprites.json` for any engine, `Sprites.luau` for Roblox. Colours of transparent edges are already bled, so there is no dark fringe.

Line versions: 3 for the star and the icons in the HUD, 1 for everything else is a good balance. `--scale`: look at the size on a real phone, twice the page size (capture's default) times .6 is usually enough.

## 3. Roblox: the module

`assets/roblox/InkUi.luau` shows the sheets and moves them with the same names and numbers as the browser page (`part`, `slam`, `nudge`, `twos`, poses, living line, button press). Put it as a ModuleScript beside the ModuleScript `Sprites`, use it from a LocalScript:

```lua
local Ink = require(script.InkUi)
local page = Ink.page(gui.ShopFrame)                 -- uses 874 x 402 coordinates, scales itself
Ink.piece(page, "star")
local kit = Ink.part(page, 236, 359, function(t) return Ink.slam(t, 0.8, { y = 60 }) end)
Ink.piece(kit, "paper_big", 110, 294)                -- moved from its place on the parts screen
local priceText = Ink.text(kit, "...", 244, 359, 30)
Ink.button(kit, 150, 334, 172, 50, function() promptPurchase("StarterKit") end)
page.play()
```

It is a starting point, not a framework: syntax and the basic calls were run in Studio, but it has not been through a published game. Test it in the user's place before you rely on it. Before writing more Roblox code, look at current documentation or Roblox skills if they are available, engine APIs change often.

Fit into the existing game instead of replacing it: find out how its windows are opened and closed, how purchases are triggered and which script fills in the numbers, keep all of that and exchange only the look. Work in a copy of the place.

## 4. Upload

Uploading publishes the pictures under the user's account, so ask first and say how many. Fastest for a handful of sheets: Studio's Asset Manager or the Creator Dashboard. Put the ids into the `Sheets` list, nothing else changes. New images are checked by moderation and may stay empty for a while. Pictures up to 1024 x 1024 are safe everywhere.

Never upload somebody else's art, and look at every sheet before it goes up: no text that could break the rules, no real persons.

## 5. Prices, purchases, odds

- Read Robux prices from the platform at runtime (`MarketplaceService:GetProductInfoAsync`), show a neutral "..." until they arrive. Prices can differ per player.
- Use the official Robux symbol of the platform. The one in the page engine is only a stand-in.
- The button starts the platform's own purchase window. Rewards are given on the server, in the receipt handler, never by the client.
- Random contents (eggs, crates, spins, luck boosts, also when paid with a currency that can be bought): check `PolicyService:GetPolicyInfoForPlayerAsync` and hide or replace the offer when `ArePaidRandomItemsRestricted` is true, enforce it on the server too, show all odds in percent before the purchase, adding up to 100.

## 6. Speed

UI is drawn on top of the game on phones that are already busy.

- One loop for all UI movement, and nothing runs for hidden pages. InkUi does both.
- Load the HUD sheet at start and shop sheets when the shop is opened for the first time. Keep parts that are seen together on the same sheet.
- Touch devices: one line version. Keep entrances and button presses, those carry the feeling.
- Respect reduced motion (InkUi reads `GuiService.ReducedMotionEnabled`).
- Compare the frame rate with the old and the new UI on the weakest phone you have, with the shop open and closed.

## 7. Pitfalls

- `ClipsDescendants` stops working as soon as something above it is rotated. Cut figures off inside the picture instead of clipping them live.
- A `Frame` turns around its middle. InkUi parts are tiny frames sitting on the pivot, so children turn around it correctly.
- `UIStroke` does not scale with `UIScale`. `Ink.text` adjusts it, own strokes need the same.
- `TextSize` ends at 100. Very large words belong into a picture anyway.
- Screens are not all 874 x 402. `Ink.page(parent, size, "Fit")` keeps everything visible; HUD parts should hang on their own corner in separate small pages, otherwise they drift to the middle on wide screens.
- Leave the platform's top bar area free.

## 8. Test plan

Phone, tablet and PC sizes in the device emulator · open and close the shop ten times quickly · buy in test mode, cancel a purchase, not enough money · already owned items · longest language · respawn while the shop is open · gamepad selection if the game supports it. Report which of these you really did.
