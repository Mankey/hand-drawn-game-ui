# Layout, and selling without tricks

## Contents
1. How a screen is composed
2. Layout ideas for a shop
3. Offers: what sells
4. The HUD
5. Upgrade, index, rewards
6. Fair play
7. Sizes that work on phones

## 1. How a screen is composed

Decide the order in which the eye should travel, then make sizes match it: **1 star, 2 or 3 supporting actors, a few extras.** The star takes 35 to 50 % of the area. If two things are equally big, neither is the star.

- Draw a thumbnail first, four or five blobs, in words or ASCII. Only then calculate coordinates.
- Neighbouring panels share a crooked seam: give both the same slanted border and leave 8 to 14 px between them. Slants of 2 to 5 degrees feel lively, more than 8 feels like an accident.
- Something from the star has to leave its panel: a fist, a hat, a tail. `standIn()` is made for that, it cuts the figure only at the bottom.
- The face points towards the price or the title, never out of the screen.
- Lay text on calm ground. If the picture is busy, put a brush bar behind the word.
- Leave one corner nearly empty. Full everywhere looks like a leaflet.

## 2. Layout ideas for a shop (landscape phone)

```
A  star left, wall of small offers     B  star in the middle, offers orbit it     C  market stall
+-----------+----+----+                +----+-----------+----+                    ===== awning, title =====
|           | a  | b  |                | a  |           | c  |                    [a] [b] [ seller ] [c]
|   STAR    +----+----+                +----+   STAR    +----+                    ------ counter ---------
|           |  c      |                | b  |           | d  |                     prices lie on the counter
+-----------+---------+                +----+-----------+----+

D  one long strip that scrolls         E  open suitcase / coat / album            F  duel of two offers
[ STAR ][ a ][ b ][ c ][ d ...         lid: title + star                          small kit  \  big kit
 cut the last one off on purpose       inside: offers in odd pockets              one diagonal, two heroes
```

A and D are the easiest to extend later. C, E and F are the ones people remember. With more than six offers use tabs, with more than twelve use a strip that scrolls.

## 3. Offers: what sells

One offer = one picture, one benefit, one price. That is all a player reads.

1. **Picture shows the result**, not the item: do not draw a bottle, draw the hero after drinking it.
2. **Benefit in two words**: "2X COINS", "CLEARS A LAYER". If it needs a sentence, the offer is too complicated.
3. **Price on the button** and nothing else on it. The button has the same colour everywhere.
4. **A starter kit** comes first for new players: cheap, once per player, three useful things. Show exactly what is inside, with numbers.
5. **Three sizes of the same thing** (x1, x3, x10) with the real saving next to the bigger ones. Calculate the percentage from the actual prices.
6. **Show what the player owns** (money, gems) on every page where they decide.
7. **Sell in the moment of need**, in small: one little poster in the HUD, or a line on the defeat screen. Not a pop-up after every fight.
8. **After buying, celebrate**: that is the best moment to use the loudest movement you have. The player should feel clever.

Use the numbers from the game's real config. Never invent prices, effects or odds for a mock-up that may go live; ask, or mark them clearly as placeholders.

## 4. The HUD

The game is the star, the HUD is the frame. Big things only at the edges, the middle and the lower part of a phone screen stay free for thumbs and for the action.

- Four menu buttons at most. Icon with one word, no boxes behind them: a splat of colour is enough.
- One main action button, clearly the biggest, on the right where the thumb is.
- Exactly one offer in the HUD. If something new can be done (upgrade affordable, reward waiting), that button hops; everything else stays still.
- Progress as one stroke that fills up, with the next goal written on it.
- Numbers that change should bump for a moment when they do.

## 5. Upgrade, index, rewards

- **Upgrade**: show now → next in big letters, the price, and let the icon do what it stands for (the pickaxe digs, the heart beats). Unaffordable = greyed button but the same readable text.
- **Index / collection**: unknown entries as dark silhouettes with a real outline, never as question marks in boxes. Rare things get another material and another shape, not only another colour.
- **Rewards**: the thing itself lands on the screen, then the number, then the button. In that order.
- **Prestige / rebirth**: say in one line what stays and what is reset, before the button.

## 6. Fair play

Many players are children. A shop can be loud and wanted and still honest, and the platforms check it.

- no fake discounts, no invented "was 999", no countdown that starts again
- no words that push ("buy now!", "last chance!", "your friends all have it")
- random contents: show the odds before the purchase, on Roblox also respect `PolicyService` (paid random items are blocked for some players)
- the close button is always visible, in the same place, at least 40 px
- no price button where the thumb already rests, no purchase without the platform's own confirmation
- buying must never be needed to go on playing

If the user asks for something from this list, say in one sentence why it hurts them (refunds, moderation, angry parents) and offer the honest version that also works: a good starter kit, a visible benefit, a real limited item with a real date.

## 7. Sizes that work on phones

Everything is laid out for 874 x 402, the visible area of a phone in landscape. PC is the same page with more air (`?w=1280&h=720`).

| Thing | Size |
|---|---|
| smallest text | 11 px, better 13 |
| prices | 17 px or more |
| buttons | 40 px high or more, 8 px apart |
| HUD icons | 50 to 60 px |
| titles | 38 to 65 px |
| keep free | 34 px left and right for the notch, on Roblox also the top left 110 x 44 px for the platform's own buttons |
