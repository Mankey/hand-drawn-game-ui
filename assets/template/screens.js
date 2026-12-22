// screens.js - your screens. Each one is a function that draws into p. All calls are explained in <skill>/references/engine-api.md
// Open index.html?p=<name>  -  test picture: node capture.mjs <project> out.png --p <name> --t 3
SCREENS.hello = p => {                                            // only proves that everything works, delete it
  el('rect', { width: W, height: H, fill: lit(L.info, -.55) }, p);
  const q = panel(p, [[210, 90], [660, 78], [648, 318], [222, 326]], L.accent, { t0: .1, force: 4, from: { y: -300, r: 9 } });
  dots(q.inside, 200, 180, 470, 150, L.hot, { o: .5 });
  word(q.front, 'IT WORKS', 435, 190, 64, { an: 'm', t0: .3 });
  label(q.front, 'now give it a look of its own', 435, 224, 22, { an: 'm', st: 0, color: L.ink });
  hot(price(q.front, 350, 250, 170, 48, '100'), 'try');
};

start([{ screen: 'hello', secs: 4, taps: { try: 2.5 } }]);        // this list is the film: ?p=film
