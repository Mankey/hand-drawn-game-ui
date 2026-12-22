// kit.js - parts most game UIs need. They take colours and fonts from look.js. Change them freely: this file belongs to your project.
const lit = (hex, k) => { const n = parseInt(hex.slice(1), 16), c = [n >> 16, n >> 8 & 255, n & 255].map(v => Math.round(k > 0 ? v + (255 - v) * k : v * (1 + k))); return '#' + c.map(v => v.toString(16).padStart(2, '0')).join(''); };   // lit('#336699', .3) lighter, -.3 darker

// full-screen place in a few layers. o: art (drawing, tinted), ratio of that drawing, tones [flat, stroke, stroke], sway px, up px, extra(p) draws between sky and art
function backdrop(p, o) {
  const [a, b, c] = o.tones; el('rect', { x: -40, y: -40, width: W + 80, height: H + 80, fill: a }, p);
  brush(p, 'stroke_1', -60, H * .02, W + 180, H * .3, b, { r: -2 }); brush(p, 'stroke_0', -40, H * .2, W + 160, H * .28, c, { r: 1.5 });
  if (o.extra) o.extra(p);
  if (o.art) { const w = W + 60, h = w / (o.ratio || 2.2), d = part(p, W / 2, H, t => ({ x: Math.sin(t * .25) * (o.sway ?? 6) })); art(d, o.art, -30, H - h + (o.up ?? 26), w, h); }
}
function drift(p, name, x, y, w, h, speed) { const g = part(p, x, y, t => ({ x: ((twos(t) * speed + x + w) % (W + w * 1.4)) - x - w })); art(g, name, x, y, w, h); return g; }   // clouds, fish, birds ...

// tabs in a row (or a column with o.vertical). list: [[text, icon, width, action]]
function tabs(p, x, y, list, active, o = {}) {
  list.forEach(([txt, ic, w, action], i) => {
    const on = i === active, h = on ? 46 : 38, X = o.vertical ? x + (on ? 0 : -7) : x, Y = o.vertical ? y : y + (on ? 0 : 5);
    const g = part(p, X + w / 2, Y + h / 2, t => lean(slam(t, (o.t0 || .2) + i * .06, o.vertical ? { x: -90, r: 8, big: .1 } : { y: -60, r: 14, big: .1 }), on ? -2.5 : [1.2, -1, 1.5, -1.4][i % 4]));
    area(g, quad(X, Y, w, h, i + 3, 7), on ? L.accent : lit(L.paper, -.12), { border: on ? L.border : L.border * .7, shadow: on ? L.shadow : L.shadow * .5 });
    if (on) brush(g, 'stroke_0', X + 5, Y + h - 17, w - 12, 14, lit(L.accent, -.25));
    if (ic) art(g, ic, X + 1, Y - 2, h + 2, h + 2);
    word(g, txt, X + (ic ? h - 1 : 10), Y + h * .5 + 6.5, 17, { max: w - (ic ? h + 4 : 18), sh: 1.2, st: 4.4, wild: .6 });
    if (!on) hot(g, 'tab_' + txt.toLowerCase().replace(/\W+/g, '_'), action);
    if (o.vertical) y += h + 8; else x += w + 9;
  });
}
function wallet(p, x, y, txt, icon, t0 = 0, o = {}) {            // what the player owns, right where they decide
  const w = 46 + measure(txt, 19), g = part(p, x + w / 2, y + 20, t => slam(t, t0, { y: -50, big: .1 }));
  brush(g, 'bar_1', x + 10, y + 1, w + 8, 38, o.color || L.ink, { r: 1 });
  const b = part(g, x + 18, y + 20, t => ({ r: -6 + 3 * Math.sin(twos(t) * 3), y: -Math.abs(Math.sin(twos(t) * 3)) * 1.5 })); art(b, icon, x - 3, y - 1, 42, 42);
  word(g, txt, x + 45, y + 27, 19, { sh: 1, st: 0, wild: .5 }); return g;
}
function closeButton(p, x, y, t0 = 0, action) {
  const g = part(p, x + 20, y + 20, t => slam(t, t0, { r: 90, big: 1 }));
  area(g, quad(x, y, 41, 40, 9), L.hot, { border: 3 });
  for (const r of [43, -46]) brush(g, 'bar_' + (r > 0 ? 0 : 2), x - 1, y + 13, 44, 14, '#fff', { r });
  return hot(g, 'close', action);
}
function badge(p, x, y, txt, color) { const g = part(p, x, y, t => ({ s: 1 + .1 * Math.sin(twos(t) * 7) })); el('circle', { cx: x, cy: y, r: 10, fill: color || L.hot, stroke: L.ink, 'stroke-width': 3, filter: 'url(#rough2)' }, g); word(g, txt, x, y + 5, 13, { an: 'm', st: 0, sh: 0, wild: 0 }); return g; }
function bar(p, x, y, w, h, value, color, o = {}) {              // progress as one brush stroke that fills up. value 0..1 or fn(t)
  brush(p, 'bar_2', x - 4, y - 5, w + 10, h + 10, L.ink); brush(p, 'bar_1', x, y, w, h, o.empty || lit(L.ink, .22)); const f = brush(p, 'bar_1', x, y, w, h, color).f;
  onTime(t => f.setAttribute('width', (w + 4) * clamp((typeof value === 'function' ? value(t) : value) * clamp((t - (o.t0 || 0)) / .5))));
}
function arrow(p, x, y, s = 0, color = '#fff') { const g = part(p, x, y, t => ({ x: 2.5 * Math.sin(twos(t) * 6 + s) })); el('polygon', { points: `${x - 11},${y - 3.6} ${x},${y - 4.4} ${x - .6},${y - 9.5} ${x + 13},${y - .4} ${x + .8},${y + 9} ${x},${y + 4} ${x - 10.4},${y + 3.4}`, fill: color, stroke: L.ink, 'stroke-width': 4.4, 'stroke-linejoin': 'round', 'paint-order': 'stroke' }, g); }
// HUD button: a splat of colour, a big icon that keeps moving, one word. o: alert '!' hops, i = number for timing
function hudButton(p, name, icon, txt, x, y, size, color, o = {}) {
  const i = o.i || 0, g = part(p, x + size / 2, y + size / 2, t => { const e = slam(t, .1 + i * .07, { x: o.from ?? -90, big: .4, r: 20 }); return e.gone ? e : { ...e, y: o.alert ? -Math.max(0, Math.sin(twos(t) * 5)) * 3 : 0 }; });
  brush(g, 'splat_' + (i % 3), x - size * .42, y - size * .44, size * 1.84, size * 1.84, color, { r: i * 50 });
  const k = part(g, x + size / 2, y + size / 2, t => ({ r: [-4, 3, 3, -4][i % 4] + 3.5 * Math.sin(twos(t) * 2 + i) })); art(k, icon, x - size * .12, y - size * .2, size * 1.24, size * 1.24);
  word(g, txt, x + size / 2, y + size + 6, W > 900 ? 17 : 15.5, { an: 'm', seed: i + 3, r: [-3, 2, 2, -3][i % 4], max: size * 1.14, st: 4.6 });
  if (o.alert) badge(g, x + size - 1, y + 3, o.alert);
  return hot(g, name, o.action);
}
function falling(p, x, y, w, h, n, draw, seed = 9) {              // money, leaves, snow ... draw(g, x, y, i) paints one piece
  const r = rnd(seed); for (let i = 0; i < n; i++) { const a = r() * w, v = 26 + r() * 26, o = r() * h, s = .55 + r() * .5, ph = r() * 6; draw(part(p, x + a, y, t => { const z = twos(t), u = (z * v + o) % (h + 40); return { y: u - 20, x: Math.sin(z * 2 + ph) * 12, r: Math.sin(z * 2.6 + ph) * 38, sx: s * Math.cos(z * 3.4 + ph), sy: s }; }), x + a, y, i); }
}
function rising(p, x, y, w, h, n, seed = 3) { const r = rnd(seed); for (let i = 0; i < n; i++) { const a = (r() - .5) * w, o = r() * 2, k = 2.5 + r() * 3.5; const g = part(p, x + a, y, t => { const u = ((twos(t) + o) % 1.7) / 1.7; return { y: -h * u, x: 5 * Math.sin(u * 9 + seed), s: .5 + u * .7, o: u > .85 ? 0 : 1 }; }); el('circle', { cx: x + a, cy: y, r: k, fill: '#fff', stroke: L.ink, 'stroke-width': 2 }, g); } }   // bubbles
// three-pose strike that repeats: wind up, smear, hit. Returns {pose(t), at: [hit times]} for frames(), shake(), splat(), crumbs()
function strike(t0, every, n = 4) { const pose = t => { const v = t - t0; if (v < 0) return 0; const u = v % every; return u < .26 ? 0 : u < .40 ? 1 : 2; }; return { pose, u: t => t < t0 ? 0 : (t - t0) % every, at: Array.from({ length: n }, (_, i) => t0 + i * every + .40) }; }
