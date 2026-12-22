// screens.js - mining demo. Three screens: hud, shop, forge. Study how they are built, then design your own.
// The idea: a supply shed in a cave. The hero swings the pickaxe out of the poster, all other offers hang around the hole it makes.
const cave = p => backdrop(p, { tones: ['#0e3b48', '#15505c', '#1b6470'], art: 'mine_deep', ratio: 2.2, up: 10 });
const GOLD = '12.4K';

SCREENS.shop = p => {
  cave(p); p = stage(p);                                          // the cave fills every screen, the rest is laid out for a phone and scaled
  // title and tabs hang on the left like notes on a nail
  brush(p, 'bar_0', 4, 6, 128, 60, L.ink, { r: -4 }); word(p, 'SUPPLIES', 14, 48, 38, { low: L.accent, r: -4, max: 112, t0: .1 });
  tabs(p, 8, 84, [['KITS', 'ic_chest', 104], ['TOOLS', 'ic_pick', 104, () => go('forge')], ['LUCK', 'ic_clover', 104], ['BOOSTS', 'ic_potion', 104]], 0, { vertical: true, t0: .15 });
  wallet(p, 634, 4, GOLD, 'ic_coin', .4); closeButton(p, 818, 8, .5, () => go('hud'));

  // ---- the star: a poster the hero breaks out of
  const P = [[128, 78], [520, 58], [548, 380], [138, 390]], a = panel(p, P, '#ff8b26', { t0: .25, force: 6, from: { x: -240, r: -10, big: .5 }, border: 5, shadow: 7 }); cut(a.g, 'star');
  art(a.inside, 'mine_rust', 100, 116, 520, 236); dots(a.inside, 120, 190, 440, 210, '#c43a12', { o: .8 }); brush(a.inside, 'stroke_3', 250, 262, 330, 120, '#ffc52e', { r: -8, o: .9 });
  const hit = strike(.6, 3.8, 3), s = standIn(a, P);
  cracks(a.inside, 456, 330, 200, 5, hit.at[0], 9);
  const hero = part(s, 380, 380, t => { const u = hit.u(t), k = hit.pose(t); return t < .5 ? { gone: 1 } : k === 0 ? { sx: 1 + .05 * Math.min(1, u / .2), sy: 1 - .05 * Math.min(1, u / .2) } : k === 1 ? { x: 5, s: 1.04 } : { s: 1 + .12 * Math.exp(-11 * (u - .4)) * Math.cos(22 * (u - .4)), y: 1.4 * Math.sin(twos(t) * 2.6) }; });
  frames(hero, ['swing_a', 'swing_b', 'swing_c'], 148, -20, 520, 416, hit.pose);
  hit.at.forEach((t, i) => { shake(t, i ? 5 : 11); splat(s, 466, 330, 250, '#fff0d2', t, .22, i); crumbs(p, 462, 340, 40 + i, t, ['#c9bdb6', '#8f8790', '#27a39a'], 11, 105); });
  word(a.front, 'MINER', 146, 132, 64, { low: '#ffe08a', r: -4, max: 150, t0: .55 }); word(a.front, 'KIT', 152, 186, 64, { low: L.accent, r: -4, t0: .8 });
  tag(a.front, 'ONE TIME', 150, 62, 15, L.hot, { fn: t => lean(slam(t, 1.1, { r: -40, big: 1.4 }), -5) });
  [['ic_pick', 'IRON', 'PICKAXE'], ['ic_tnt', '10', 'DYNAMITE'], ['ic_coin', '5K', 'COINS']].forEach(([ic, n, txt], i) => {
    const x = 148 + i * 74, y = 262 - i * 3, g = part(a.front, x + 34, y + 30, t => lean(slam(t, 1 + i * .09, { big: 1.2, r: 24 }), [-3, 2, -1.5][i]));
    area(g, quad(x, y, 68, 64, i + 8), L.paper, { border: 2.4, shadow: 3 }); art(g, ic, x + 12, y - 14, 44); word(g, n, x + 34, y + 46, 19, { an: 'm', st: 4, sh: 1 }); label(g, txt, x + 34, y + 59, 13, { an: 'm', st: 0, color: L.ink, max: 60 });
  });
  hot(price(a.front, 150, 334, 172, 50, '99', { size: .7, border: 3.4, fn: t => lean(slam(t, 1.35, { y: 80, r: 10, big: .8 }), -2 + nudge(Math.max(0, t - 2.4), 3.2)) }), 'buy_kit');

  // ---- right column: danger on top, two small ones below
  const B = [[546, 62], [862, 70], [852, 214], [560, 206]], b = panel(p, B, '#e2402c', { t0: .7, force: 4, from: { x: 260, r: 9, big: .5 } }), bs = standIn(b, B);
  dots(b.inside, 540, 110, 330, 110, '#7d0f22', { o: .8 }); brush(b.inside, 'stroke_2', 540, 86, 340, 90, '#ff7a3c', { r: -5 });
  art(part(bs, 640, 200, t => ({ x: 2.5 * Math.sin(twos(t) * 19), r: 2 * Math.sin(twos(t) * 3) })), 'panic', 536, 28, 206);
  for (let i = 0; i < 5; i++) splat(b.front, 607, 122, 64, L.accent, 1.2 + i * .9, .3, i);
  word(b.front, 'BOOM BOX', 704, 122, 38, { low: L.accent, max: 136, r: 2 }); label(b.front, 'CLEARS A WHOLE LAYER', 706, 142, 16, { max: 138 });
  hot(price(b.front, 712, 154, 128, 42, '149', { r: 1.5 }), 'buy_boom');

  const D = [[562, 222], [702, 226], [694, 384], [556, 382]], d = panel(p, D, '#27a39a', { t0: .9, force: 3, from: { y: 220, r: -10, big: .4 } }), ds = standIn(d, D);
  dots(d.inside, 545, 250, 170, 140, '#0c5a63', { o: .8 });
  falling(d.inside, 556, 222, 140, 150, 6, (g, x, y) => { el('ellipse', { cx: x, cy: y, rx: 8, ry: 9, fill: L.accent, stroke: L.ink, 'stroke-width': 2.4 }, g); });
  frames(ds, ['cash_a', 'cash_b'], 555, 200, 146, 146, t => Math.floor(t * 2.7) % 2);
  brush(d.front, 'bar_1', 556, 308, 146, 36, L.ink, { r: -2 }); word(d.front, '2X COINS', 629, 336, 27, { an: 'm', low: L.accent, max: 122, r: -2 });
  hot(price(d.front, 578, 345, 102, 36, '199', { r: -1.5 }), 'buy_coins');

  const E = [[716, 226], [854, 230], [866, 384], [708, 386]], e = panel(p, E, '#ffc52e', { t0: 1.05, force: 4, from: { x: 90, y: 220, r: 12, big: .4 } }), es = standIn(e, E);
  dots(e.inside, 700, 250, 170, 140, '#e0701a', { o: .8 }); brush(e.inside, 'stroke_1', 700, 232, 180, 90, '#fff0b0', { r: -8 });
  art(part(es, 786, 340, t => ({ r: 1 * Math.sin(twos(t) * 2), sy: 1 + .012 * Math.sin(twos(t) * 4) })), 'boss', 698, 186, 172);
  brush(e.front, 'bar_0', 710, 308, 154, 36, L.ink, { r: 2 }); word(e.front, 'FOREMAN', 787, 336, 27, { an: 'm', low: '#ffb0a0', max: 122, r: 2 });
  hot(price(e.front, 736, 345, 102, 36, '299', { r: 1.2 }), 'buy_foreman');
};

SCREENS.hud = p => {                                              // the playing field stays free: big things only at the edges
  backdrop(p, { tones: ['#2a2140', '#3b2c58', '#4b3a68'] }); art(p, 'mine', -80, -40, W + 160, (W + 160) / 2.2);      // stand-in for the running game, leave it out in the real one
  hudButton(p, 'shop', 'ic_chest', 'SHOP', 48, 96, 54, '#ff8b26', { i: 0, action: () => go('shop') });
  hudButton(p, 'forge', 'ic_pick', 'FORGE', 48, 176, 54, '#27a39a', { i: 1, alert: '!', action: () => go('forge') });
  hudButton(p, 'book', 'ic_book', 'FINDS', 48, 256, 54, '#5a86d8', { i: 2 });
  wallet(p, 40, 10, GOLD, 'ic_coin', .1);
  const top = part(p, W / 2, 26, t => slam(t, .05, { y: -60, big: .1 }));
  bar(top, W / 2 - 110, 14, 220, 24, .72, L.hot, { t0: .4 }); word(top, 'LAYER 12', W / 2, 34, 21, { an: 'm', st: 4.4 }); art(top, 'ic_gem', W / 2 + 90, 4, 42);
  art(part(p, W - 60, 34, t => ({ r: twos(t) * 26 })), 'ic_gear', W - 86, 8, 52);
  const gift = part(p, W - 122, 42, t => ({ r: nudge(t, 2.4, 9) })); art(gift, 'ic_gift', W - 158, -2, 70); badge(gift, W - 98, 16, '2');
  // one small poster for the best offer, never more than one
  const sx = W - 134, sy = 104, P = [[sx, sy + 4], [sx + 90, sy - 3], [sx + 94, sy + 82], [sx + 5, sy + 86]], q = panel(p, P, '#ff8b26', { t0: .3, from: { x: 130, r: 20, big: .4 } });
  dots(q.inside, sx, sy + 20, 100, 70, '#c43a12', { o: .9 }); art(part(standIn(q, P), sx + 46, sy + 80, t => ({ y: -2 * Math.abs(Math.sin(twos(t) * 2.4)) })), 'swing_a', sx - 42, sy - 42, 170, 136);
  word(q.front, 'MINER KIT', sx + 47, sy + 74, 19, { an: 'm', max: 86, st: 4.6, r: -3 }); hot(price(q.front, sx + 12, sy + 80, 70, 28, '99', { border: 2.2 }), 'kit', () => go('shop'));
  // the one button that is pressed all the time
  const f = part(p, W - 116, H - 78, t => { const v = t % 1.8; return { s: 1 + .05 * Math.exp(-7 * v) * Math.cos(20 * v), r: -3 }; });
  brush(f, 'bar_1', W - 206, H - 118, 180, 84, L.ink); brush(f, 'bar_1', W - 200, H - 112, 168, 72, L.hot); brush(f, 'stroke_2', W - 156, H - 108, 100, 18, '#ff9a7a');
  art(part(f, W - 176, H - 74, t => { const v = t % 1.8; return { r: v < .2 ? -40 * Math.sin(v / .2 * 3.14) : 0 }; }), 'ic_pick', W - 226, H - 128, 100); word(f, 'DIG', W - 134, H - 58, 44, { low: '#ffd98a', max: 86 }); hot(f, 'dig');
};

SCREENS.forge = p => {
  cave(p); p = stage(p);
  brush(p, 'bar_0', 14, 2, 150, 62, L.ink, { r: -3 }); word(p, 'FORGE', 34, 50, 46, { low: '#ff8b26', r: -3, max: 116, t0: .1 });
  wallet(p, 634, 4, GOLD, 'ic_coin', .4); closeButton(p, 818, 8, .5, () => go('hud'));
  // three slabs of rock, not in one line, each one moves the way its thing moves
  [['PICKAXE', 'ic_pick', 4, 'x1.5', 'x2', '8.2K', 1, '#ff8b26', '#b63a10'], ['HEALTH', 'ic_heart', 3, '150', '200', '9.9K', 1, '#ff7d94', '#a8173c'], ['LUCK', 'ic_clover', 2, 'x1.2', 'x1.5', '21K', 0, '#7ccb3e', '#1f6f2a']].forEach(([n, ic, lv, now, next, cost, ok, c, c2], i) => {
    const x = 26 + i * 278, up = [0, 14, -4][i], P = [[x + 6, 82 + up], [x + 268, 74 + up], [x + 258, 340 + up * .6], [x, 348 + up * .6]], q = panel(p, P, c, { t0: .3 + i * .13, force: 4, from: { y: i % 2 ? 280 : -280, r: i % 2 ? 9 : -9, big: .3 }, border: 4.6 }), m = q.mx, y = q.y0;
    dots(q.inside, q.x0, y + 80, 280, 190, c2, { o: .8 }); brush(q.inside, 'stroke_' + i, q.x0 - 6, y + 14, 290, 100, '#fff', { r: -8, o: .35 });
    const k = part(q.front, m, y + 90, t => { const v = twos(t), u = t % 1.7; return i === 0 ? { r: u < .3 ? 26 * u / .3 : u < .42 ? 26 - 60 * (u - .3) / .12 : -34 * Math.exp(-5 * (u - .42)) } : i === 1 ? { s: 1 + .09 * Math.max(0, Math.sin(v * 6.6)) } : { r: 14 * Math.sin(v * 2) }; }); art(k, ic, m - 86, y - 6, 172);
    tag(q.front, 'LEVEL ' + lv, q.x0 + 12, y + 8, 17, L.ink, { r: -6 });
    brush(q.front, 'bar_' + i, q.x0 + 14, y + 142, 236, 48, L.ink, { r: i % 2 ? 1.5 : -1.5 }); word(q.front, n, m, y + 180, 41, { an: 'm', low: '#ffe89a', max: 190, r: i % 2 ? 1.5 : -1.5 });
    word(q.front, now, m - 26, y + 216, 25, { an: 'e' }); arrow(q.front, m - 4, y + 208, i); word(q.front, next, m + 20, y + 219, 34, { color: '#e6ff6a' });
    hot(price(q.front, m - 88, y + 224, 176, 44, cost, { cur: 'ic_coin', off: !ok, size: .64, fn: t => ({ r: (i % 2 ? 1 : -1) + (ok ? nudge(t - i * .5 + 3, 2.6) : 0) }) }), 'up_' + n.toLowerCase());
  });
  const u = part(p, 437, 374, t => slam(t, .9, { y: 60, big: .1 })); brush(u, 'bar_2', 120, 354, 640, 46, L.ink); label(u, 'NEXT: LAVA DRILL', 150, 383, 20, { st: 0 }); bar(u, 306, 366, 280, 20, .64, L.buy, { t0: 1.1 }); word(u, 'LEVEL 5', 690, 384, 24, { an: 'm', st: 0, sh: 0, color: L.accent });
};

start([{ screen: 'hud', secs: 3, taps: { shop: 2.45 } }, { screen: 'shop', secs: 6, taps: { buy_kit: 4.2, close: 5.5 } }, { screen: 'forge', secs: 4, taps: { up_pickaxe: 2.8 } }]);
