# Motion: why it feels drawn and not tweened

Computers move things smoothly. Cartoons do not, and that difference is what people feel. Four habits make up the look.

## The four habits

1. **On twos.** Characters and icons change 12 times a second, not 60. Wrap time in `twos(t)` for everything that is alive. Impacts and entrances keep the smooth clock, so they stay crisp.
2. **The line boils.** Every drawing exists three times with slightly different lines; the engine swaps them 8 times a second. Nothing on screen is ever completely frozen, even when it stands still. You get this for free from `art()`, `area()` and `word()`.
3. **Wait, then hit.** Anticipation (0.2 to 0.3 s), one smeared frame (0.1 s), then the hit and a long hold. The hold is where the player looks at the offer. A strike every 3 to 4 seconds is enough.
4. **Weight.** Things arrive big and fast, squash on impact and settle in half a second. Heavy things shake the screen, light ones do not.

## Timing table

| Event | How long | Call |
|---|---|---|
| panel lands | .16 s + settle | `slam(t, t0, {x, y, r, big})` with `force` 3 to 6 for the shake |
| next panel | .12 to .2 s later | stagger `t0`, star first, small ones after it |
| title | 35 ms per letter | `word(..., {t0})` |
| button press | .1 s down, .3 s back | automatic for everything registered with `hot()` |
| button asks for attention | .45 s wiggle every 2.5 to 3.5 s | `nudge(t, every)` |
| hit | shake 5 to 11, splat .2 s, crumbs .8 s | `shake`, `splat`, `crumbs`, `cracks` |
| page change | .85 s in total, new page appears at .42 s | `go(name)` or the film list |

Everything that enters is finished after 1.5 s. A player who wants to buy must not wait for the show.

## What may move while the player reads

Pick three things per screen: the star, one smaller loop, one nudge. More and the eye gives up; fewer and it looks like a picture. Different loops need different rhythms (2.7, 3.8, 1.7 seconds), otherwise the whole page breathes in step like a screensaver.

Let things move the way they would: a heart beats, coins fall and tumble, a potion bubbles, a nervous character trembles, a king barely moves at all. A generic up-and-down float on every icon is the animated version of the rounded card.

## Poses for a strike

Three drawings with the same camera and the same picture size:

- **a, wind-up**: body twisted away, weight on the back leg, eyes already on the target
- **b, smear**: arm half-way and stretched (`long=1.15`), hair flying (`wind=.7`), mouth open. Only visible for a tenth of a second, so it may look ugly on its own
- **c, hit**: the hand or tool close to the camera and enormous (`big=1.4 to 1.9`, lens 20 to 26), the body small behind it

```js
const hit = strike(.6, 3.8, 3);                       // first at .6 s, every 3.8 s, three times
frames(hero, ['swing_a', 'swing_b', 'swing_c'], x, y, w, h, hit.pose);
hit.at.forEach((t, i) => { shake(t, i ? 5 : 11); splat(p, hx, hy, 250, '#fff', t, .22, i); crumbs(p, hx, hy, 40 + i, t, '#998', 10); });
```

For a simple loop two drawings are enough: `t => Math.floor(t * 2.7) % 2`.

## Page changes

The default is five ink strokes in the colour `LOOK.wipe`. It is a good default and also the thing everybody will recognise, so replace `wipe()` in `engine.js` with one that fits the material: a wave, a shutter, a cloth, a page being turned, a swarm. The rules stay: fully covered at .33 s, new page visible from .42 s, over by .85 s.

## Reduced motion and weak phones

- Offer a switch. When it is on, call `render()` with a fixed time after the entrance (for example 4) and swap pages without the wipe.
- In a real game only the visible page may animate. Stop loops of hidden pages.
- The boiling line costs three pictures per drawing. On weak phones use one version and keep the entrances; those carry most of the feeling.
