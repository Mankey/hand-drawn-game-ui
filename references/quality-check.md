# Quality check: look at the picture, not at the code

Open the pictures you captured and answer in writing, one line each. "Looks good" is not an answer. If you cannot name a weakness, you have not looked long enough.

## First glance (look for two seconds, then away)

1. What did you see first? It must be the star of the screen.
2. Could you say what this game is about without reading a word?
3. Would someone screenshot this? What exactly would they point at?

## Does it look made by a person?

4. Is anything from the list "What gives a page away" (art-direction.md, part 6) on the screen? Take it out, do not make it smaller.
5. Does at least one thing break out of its frame?
6. Are the sizes clearly different, or is it a grid in disguise?
7. Do the figures *do* something? Cover the text with your hand: is there still a story?
8. Put it next to `assets/example/shop.jpg`. Same layout, same slants, same strike? Then change yours.

## Can it be used?

9. Shrink the picture to 440 px wide. Prices and names still readable? Digits unmistakable (1 or 7, 3 or 8)?
10. Is every buyable thing in the buy colour, and nothing else?
11. Is the close button where it always is, and large enough?
12. Longest possible texts: a price with six digits, the longest name, the user's language. Does it still fit?
13. PC size (`--size 1280x720`): does the screen use the room, or does it sit in a corner? Then `stage()` is missing.

## Does it move well?

14. Take pictures at .3, .6, .9, 1.3 s. Does the star arrive first? Is everything there after 1.5 s?
15. Watch five seconds of the film without sound. More than three things calling for attention? Calm one down.
16. Do two loops run in the same rhythm? Change one.

17. After buying: does the screen say so (stamp, "owned", empty shelf), or does it still show the price?

## Is it honest?

18. Every number from the game's real config, or listed as invented?
19. No fake discount, no pressure, odds visible for random contents?

## Usual weak spots and what helps

| Looks | Because | Do this |
|---|---|---|
| flat | everything has the same brightness | darken the ground, one light field behind the star, `dots` at the bottom of panels |
| busy | every field has texture, all dots the same size | leave two fields plain, lower the opacity of dots to .4, another style for the background than for the figures |
| repetitive | the same hero in every offer | one offer shows only the thing, one shows a customer or an enemy |
| stiff | poses too symmetric | twist torso against hips, tilt the head, `roll` of the camera |
| generic | layout came first, idea later | go back to the loud moment and build the screen around it |
| cheap | lettering untouched | bigger title, two-coloured (`low`), let a figure overlap one letter |
| dead | loops too small or too regular | fewer loops, larger movement, longer pause between them |
| confusing | too many offers | tabs, or make three of them small extras |

Fix the two weakest points, capture again, compare old and new side by side (`python scripts/sheet.py`). Stop when a change no longer makes it clearly better.
