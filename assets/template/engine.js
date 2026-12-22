// engine.js - draws a game UI that looks made by hand and moves like a cartoon. No libraries, one SVG, everything is a function of time.
// Full reference: references/engine-api.md. Colours, fonts and borders come from look.js, screens from screens.js.
const NS = 'http://www.w3.org/2000/svg', Q = new URLSearchParams(location.search);
const L = Object.assign({
  ink: '#17101d', paper: '#fff6df', buy: '#35c04a', buyDark: '#159038', locked: '#a79db8', lockedDark: '#7d7292', hot: '#ee3a34', info: '#2a9fe8', accent: '#ffd02e',
  fonts: { d: ['Dela Gothic One', 400, 'normal'], b: ['Barlow Condensed', 800, 'normal'], i: ['Barlow Condensed', 900, 'italic'] },
  border: 3.4, rim: 0, rimColor: '#ffffff', shadow: 4, wild: 1, rough: 3.1, boil: 8, onTwos: 12, paperGrain: .5, track: -.035, currency: 'coin', size: [874, 402],
}, window.LOOK || {});
let W = +Q.get('w') || L.size[0], H = +Q.get('h') || L.size[1], S, DEF, ALL, id = 0, C;
const SCREENS = {}, CACHE = {}, missing = [], IMG = {};

// ================================================================ basics
function rnd(s) { let a = s | 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
function el(n, a = {}, p) { const e = document.createElementNS(NS, n); for (const k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; }
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const twos = t => Math.floor(t * L.onTwos + 1e-4) / L.onTwos;   // characters move 12x a second, like drawn animation
const newCtx = g => ({ g, parts: [], boils: [], shakes: [], hot: {}, cuts: {} });

// ================================================================ movement: fn(t) returns {x, y, r, s, sx, sy, o} or {gone: 1}
function part(p, px, py, fn) { const g = el('g', {}, p); g.px = px; g.py = py; if (fn) C.parts.push([g, fn]); return g; }   // px, py = pivot
function onTime(fn) { C.parts.push([null, fn]); }               // anything else that changes with time
function place(g, z, t) {
  if (!z || z.gone) { g.style.display = 'none'; return; }
  g.style.display = '';
  const s = (z.s ?? 1) * (g.hit !== undefined ? press(t, g.hit) : 1), sx = (z.sx ?? 1) * s, sy = (z.sy ?? 1) * s;
  g.setAttribute('transform', `translate(${(g.px + (z.x || 0)).toFixed(2)} ${(g.py + (z.y || 0)).toFixed(2)}) rotate(${(z.r || 0).toFixed(2)}) scale(${sx.toFixed(4)} ${sy.toFixed(4)}) translate(${-g.px} ${-g.py})`);
  if (z.o !== undefined) g.setAttribute('opacity', z.o);
}
// flies in big, squashes on impact, settles. o: x, y, r = where from, big = extra size, d = seconds
function slam(t, t0, o = {}) {
  if (t < t0) return { gone: 1 };
  const d = o.d || .16, u = (t - t0) / d;
  if (u < 1) { const k = (1 - u) * (1 - u); return { x: (o.x || 0) * k, y: (o.y || 0) * k, r: (o.r || 0) * k, s: 1 + (o.big ?? .7) * k }; }
  const v = t - t0 - d, f = Math.exp(-9 * v) * Math.cos(30 * v);
  return { r: (o.r || 0) * -.10 * f, sx: 1 + .06 * f, sy: 1 - .08 * f };
}
const lean = (z, r) => z.gone ? z : { ...z, r: (z.r || 0) + r };  // slam plus a resting angle
const spring = (t, t0, a = .12) => t < t0 ? 0 : a * Math.exp(-8 * (t - t0)) * Math.sin(26 * (t - t0));
const press = (t, t0) => { const v = t - t0; return v < 0 || v > .5 ? 1 : v < .1 ? 1 - .14 * v / .1 : 1 - .14 * Math.exp(-14 * (v - .1)) * Math.cos(34 * (v - .1)); };
const nudge = (t, every = 2.6, a = 4) => { const v = t % every; return v < .45 ? a * Math.sin(v * 38) * (1 - v / .45) : 0; };   // short wiggle, long rest
const shake = (t0, force) => C.shakes.push([t0, force]);        // whole screen jolts
function hot(g, name, action) { g.style.cursor = 'pointer'; C.hot[name] = C.cuts[name] = g; const c = C; g.addEventListener('click', () => { if (FILM) return; g.hit = c.now; if (action) setTimeout(action, 130); }); return g; }

const cut = (g, name) => { C.cuts[name] = g; return g; };       // can be saved as its own transparent picture: capture.mjs --cut

// fixed coordinates for LOOK.size, scaled and centred on other screens: backdrop(p); p = stage(p); then draw as if the screen were a phone
const stage = p => { const [w, h] = L.size, k = Math.min(W / w, H / h); return el('g', { transform: `translate(${(W - w * k) / 2} ${(H - h * k) / 2}) scale(${k})` }, p); };

// ================================================================ pictures
function art(p, name, x, y, w, h, o = {}) {                      // inked drawing, three versions in turn = living line
  const g = el('g', {}, p);
  g.b = [0, 1, 2].map(i => el('image', { href: `${o.dir || 'art'}/${name}_${i}.png`, x, y, width: w, height: h ?? w, preserveAspectRatio: 'none' }, g));
  g.ph = o.phase ?? id++; C.boils.push(g); return g;
}
function frames(p, names, x, y, w, h, pick) {                    // poses of one movement, pick(t) -> index
  const g = el('g', {}, p), B = names.map(n => art(g, n, x, y, w, h, { phase: 0 }));
  onTime(t => { const k = pick(t); B.forEach((b, i) => b.style.display = i === k ? '' : 'none'); });
  return g;
}
function brush(p, name, x, y, w, h, color, o = {}) {             // one brush stroke, splat, dots ... in any colour. o: r angle, o opacity
  const m = 'm' + id++, k = el('mask', { id: m, style: 'mask-type:alpha', maskUnits: 'userSpaceOnUse', x: x - 5, y: y - 5, width: w + 10, height: h + 10 }, DEF);
  el('image', { href: `brush/${name}.png`, x, y, width: w, height: h, preserveAspectRatio: 'none' }, k);
  const g = el('g', { transform: o.r ? `rotate(${o.r} ${x + w / 2} ${y + h / 2})` : '' }, p);
  g.f = el('rect', { x: x - 2, y: y - 2, width: w + 4, height: h + 4, fill: color, mask: `url(#${m})`, opacity: o.o ?? 1 }, g);
  return g;
}
const dots = (p, x, y, w, h, color, o = {}) => brush(p, o.side ? 'dots_side' : 'dots', x, y, w, h, color, { o: o.o ?? .5 });

// ================================================================ crooked shapes
const pts = P => P.map(q => q[0].toFixed(1) + ',' + q[1].toFixed(1)).join(' ');
const center = P => [P.reduce((a, q) => a + q[0], 0) / P.length, P.reduce((a, q) => a + q[1], 0) / P.length];
const quad = (x, y, w, h, seed = 1, j = 5) => { const r = rnd(seed * 97 + 5), z = () => (r() - .5) * j; return [[x + z(), y + z()], [x + w + z(), y + z()], [x + w + z(), y + h + z()], [x + z(), y + h + z()]]; };  // rectangle nobody measured
function bend(P, r, wild) {                                      // extra points, so no edge is straight
  const O = [];
  P.forEach((a, i) => { const b = P[(i + 1) % P.length], l = Math.hypot(b[0] - a[0], b[1] - a[1]), n = Math.max(1, Math.round(l / 70)); for (let k = 0; k < n; k++) { const u = k / n; O.push([a[0] + (b[0] - a[0]) * u + (k ? (r() - .5) * wild : 0), a[1] + (b[1] - a[1]) * u + (k ? (r() - .5) * wild : 0)]); } });
  return O;
}
function grow(P, w, r) {                                         // outline with a different thickness at every point
  const [mx, my] = center(P);
  return P.map(q => { const dx = q[0] - mx, dy = q[1] - my, l = Math.hypot(dx, dy) || 1, k = w * (.65 + r() * .95); return [q[0] + Math.sign(dx) * k * (Math.abs(dx) / l * .6 + .5), q[1] + Math.sign(dy) * k * (Math.abs(dy) / l * .6 + .5)]; });
}
function area(p, P, color, o = {}) {                             // filled shape + rim + hand-made border + hard shadow, three versions
  const g = el('g', {}, p), w = o.border ?? L.border, sh = (o.shadow ?? L.shadow), seed = o.seed || (P[0][0] * 7 + P[0][1] * 13 | 0), rim = o.rim ?? L.rim;
  const inner = bend(P, rnd(seed), (o.wild ?? 2.2) * L.wild);
  g.inner = inner;
  g.b = [0, 1, 2].map(i => {
    const k = el('g', { filter: `url(#rough${i})` }, g), out = grow(inner, w + rim, rnd(seed + 31 + i * 3));
    if (sh) el('polygon', { points: pts(out.map(q => [q[0] + sh, q[1] + sh * 1.35])), fill: L.ink }, k);
    if (w) el('polygon', { points: pts(out), fill: L.ink }, k);
    if (rim) el('polygon', { points: pts(grow(inner, rim, rnd(seed + 7))), fill: L.rimColor }, k);
    el('polygon', { points: pts(inner), fill: color }, k);
    return k;
  });
  g.ph = id++; C.boils.push(g); return g;
}
// big field. Returns {g, inside, front, x0, x1, y0, y1, mx, my}: draw backgrounds into .inside (clipped), content into .front (may stick out)
function panel(p, P, color, o = {}) {
  const [mx, my] = center(P), g = part(p, mx, my, o.fn || (t => slam(t, o.t0 ?? -9, o.from))), f = area(g, P, color, o), c = 'c' + id++;
  el('polygon', { points: pts(f.inner) }, el('clipPath', { id: c }, DEF));
  const inside = el('g', { 'clip-path': `url(#${c})` }, g), X = P.map(q => q[0]), Y = P.map(q => q[1]), x0 = Math.min(...X), x1 = Math.max(...X), y0 = Math.min(...Y), y1 = Math.max(...Y);
  if (o.wash !== 0) el('image', { href: `brush/wash_${id % 3}.png`, x: x0 - 10, y: y0 - 10, width: x1 - x0 + 40, height: y1 - y0 + 30, preserveAspectRatio: 'none', opacity: o.wash ?? .5 }, inside);
  if (o.t0 !== undefined && o.force) shake(o.t0 + .15, o.force);
  return { g, inside, front: el('g', {}, g), x0, x1, y0, y1, mx, my };
}
// lets a figure stick out at the top and sides but cuts it at the panel's bottom edge
function standIn(q, P) { const c = 'c' + id++, [, , br, bl] = P; el('polygon', { points: `-200,-300 ${W + 200},-300 ${W + 200},${br[1] - 1} ${br[0]},${br[1] - 1} ${bl[0]},${bl[1] - 1} -200,${bl[1] - 1}` }, el('clipPath', { id: c }, DEF)); return el('g', { 'clip-path': `url(#${c})` }, q.front); }

// ================================================================ lettering, set letter by letter
const meter = document.createElement('canvas').getContext('2d');
const fontOf = (c, f) => f === 'd' && L.fonts.n && /\d/.test(c) ? 'n' : f;   // LOOK.fonts.n = other font for digits, if a 1 looks like a 7
function measure(txt, size, f = 'd') { return (txt.match(/\d+|\D+/g) || []).reduce((a, s) => { const [fam, wt, st] = L.fonts[fontOf(s, f)]; meter.font = `${st} ${wt} ${size}px "${fam}"`; return a + meter.measureText(s).width; }, 0); }
// o: f font d|b|i, color, low = second colour at the bottom, an 'm'|'e', r angle, st outline, sh shadow, max width, t0 = letters slam in one by one, wild, seed, plain
function word(p, txt, x, y, size, o = {}) {
  const [fam, wt, st0] = L.fonts[o.f || 'd'], r = rnd(o.seed || txt.length * 17 + (size | 0)), wild = (o.wild ?? 1) * L.wild;
  let cx = 0; const track = o.track ?? (o.f ? .01 : L.track);
  const B = [...txt].map(c => { const s = 1 + (r() - .45) * .22 * wild, b = { c, x: cx, s, r: (r() - .5) * 11 * wild, y: (r() - .5) * size * .11 * wild }; b.w = measure(c, size, o.f) * s; cx += b.w + size * track; return b; });
  if (o.max && cx > o.max) return word(p, txt, x, y, size * o.max / cx * .995, { ...o, max: 0 });
  const off = o.an === 'm' ? -cx / 2 : o.an === 'e' ? -cx : 0;
  const g = el('g', { transform: `translate(${x} ${y}) rotate(${o.r || 0}) skewX(${o.skew || 0})`, 'font-family': `"${fam}"`, 'font-weight': wt, 'font-style': st0 }, p);
  g.wide = cx; g.setAttribute('class', 'word'); g.txt = txt; g.size = size;
  const st = o.st ?? Math.max(3, size * .17), sh = o.sh ?? size * .075, me = el('g', {}, g);
  if (!o.plain && size >= 17) { me.setAttribute('filter', 'url(#rough0)'); me.isText = 1; me.ph = id++; C.boils.push(me); }
  const layer = (dx, dy, a) => { const k = el('g', { transform: `translate(${dx} ${dy})`, ...a }, me); B.forEach((b, i) => { const n = fontOf(b.c, o.f || 'd') === 'n' && L.fonts.n, q = el('text', { 'font-size': size * b.s, ...(n ? { 'font-family': `"${n[0]}"`, 'font-weight': n[1], 'font-style': n[2] } : {}) }); q.textContent = b.c; const h = el('g', { transform: `translate(${off + b.x + b.w / 2} ${b.y}) rotate(${b.r}) translate(${-b.w / 2} 0)` }, k); if (o.t0 !== undefined) part(h, b.w / 2, -size * .35, t => slam(t, o.t0 + i * (o.step ?? .035), { big: 1.3, r: b.r * 5, d: .12 })).appendChild(q); else h.appendChild(q); }); return k; };
  const line = { fill: L.ink, stroke: L.ink, 'stroke-width': st, 'stroke-linejoin': 'round' };
  if (st) { if (sh) layer(sh, sh * 1.5, line); layer(0, 0, line); }
  g.fill = layer(0, 0, { fill: o.color || '#fff' });
  if (o.low) {                                                   // second colour, its border pulled by hand
    const c = 'c' + id++, K = []; for (let i = 0; i <= 9; i++) K.push([off - 9 + (cx + 18) * i / 9, -size * (o.lowAt ?? .34) + (r() - .5) * size * .12 + (i / 9 - .5) * size * -.10]);
    el('polygon', { points: pts([...K, [off + cx + 20, size], [off - 20, size]]) }, el('clipPath', { id: c }, DEF));
    el('g', { 'clip-path': `url(#${c})` }, me).appendChild(layer(0, 0, { fill: o.low }));
  }
  return g;
}
const label = (p, txt, x, y, size, o = {}) => word(p, txt, x, y, size, { f: 'b', wild: .25, sh: 0, plain: 1, ...o, st: o.st ?? 3 });   // small calm text

// ================================================================ prices and tags
function robux(p, x, y, g) {                                     // Robux-style hexagon, drawn by hand
  const k = el('g', { transform: `translate(${x} ${y}) rotate(-7)` }, p), h = r => [0, 1, 2, 3, 4, 5].map(i => [Math.sin(i * Math.PI / 3 + .04) * r, -Math.cos(i * Math.PI / 3 + .04) * r * 1.04]);
  el('polygon', { points: pts(h(g)), fill: '#fff', stroke: L.ink, 'stroke-width': g * .30, 'stroke-linejoin': 'round' }, k);
  el('polygon', { points: pts(h(g * .56)), fill: 'none', stroke: L.ink, 'stroke-width': g * .22, 'stroke-linejoin': 'round' }, k);
  el('rect', { x: -g * .2, y: -g * .2, width: g * .4, height: g * .4, fill: L.ink }, k); return k;
}
function coin(p, x, y, g) { const k = el('g', { transform: `translate(${x} ${y}) rotate(-9)` }, p); el('ellipse', { rx: g * .96, ry: g, fill: L.accent, stroke: L.ink, 'stroke-width': g * .3 }, k); el('path', { d: `M${-g * .12} ${-g * .42} L${g * .16} ${-g * .5} L${g * .12} ${g * .46} L${-g * .16} ${g * .42} Z`, fill: L.ink }, k); return k; }
// torn paper button with a price. One colour (LOOK.buy) for everything that can be bought. o.cur: 'robux' | 'coin' | 'none' | icon name in art/
function price(p, x, y, w, h, txt, o = {}) {
  const g = part(p, x + w / 2, y + h / 2, o.fn || (() => ({ r: o.r || 0 }))), seed = x * 3 + y * 11 | 0, r = rnd(seed), z = () => (r() - .5) * h * .16 * L.wild, off = o.off;
  const P = o.shape ? o.shape(x, y, w, h) : [[x + z(), y + z() + h * .06], [x + w * .5, y - h * .03 + z() * .5], [x + w + z(), y + z()], [x + w - h * .07 + z(), y + h * .48], [x + w + z(), y + h + z()], [x + w * .45, y + h + h * .04], [x + z(), y + h - h * .02 + z()], [x + h * .08, y + h * .5]];
  area(g, P, off ? L.locked : o.color || L.buy, { border: o.border ?? 2.6, shadow: o.shadow ?? 2.8, wild: 1, seed });
  brush(g, 'stroke_' + (seed % 3), x + w * .03, y + h * .50, w * .90, h * .5, off ? L.lockedDark : o.dark || L.buyDark, { r: -1.5 });
  brush(g, 'stroke_2', x + w * .08, y + h * .03, w * .5, h * .24, '#ffffff', { o: .75, r: -2 });
  const size = h * (o.size ?? .60), cur = o.cur || L.currency;
  if (cur === 'none') word(g, txt, x + w / 2, y + h * .70, size, { an: 'm', seed, max: w * .84, wild: .7 });
  else {
    const tw = Math.min(measure(txt, size) * 1.02 + txt.length * size * Math.max(0, L.track), w * .9 - size * 1.05), a = x + w / 2 - (tw + size * 1.05) / 2;
    if (cur === 'robux') robux(g, a + size * .42, y + h * .49, size * .44); else if (cur === 'coin') coin(g, a + size * .42, y + h * .49, size * .42); else art(g, cur, a - size * .25, y + h * .5 - size * .72, size * 1.4);
    word(g, txt, a + size * 1.05, y + h * .71, size, { seed, wild: .7, max: tw });
  }
  return g;
}
function tag(p, txt, x, y, size, color, o = {}) {                // small crooked label. o.fn or o.r for its angle
  const w = measure(txt, size, o.f) + size * 1.2, h = size * 1.75, x0 = o.an === 'm' ? x - w / 2 : x, g = part(p, x0 + w / 2, y + h / 2, o.fn || (() => ({ r: o.r ?? -4 })));
  area(g, quad(x0, y, w, h, x * 5 + y | 0), color, { border: o.border ?? 2, shadow: o.shadow ?? 2, wild: 1 });
  word(g, txt, x0 + w / 2, y + h * .5 + size * (o.f ? .34 : .37), size, { an: 'm', f: o.f, color: o.text || '#fff', st: o.st ?? 0, sh: 0, wild: .5, plain: size < 15 });
  g.w = w; return g;
}

// ================================================================ impact: cracks, splats, crumbs
function cracks(p, x, y, len, seed, t0, n0 = 6) {
  const r = rnd(seed), g = part(p, x, y, t => t < t0 ? { gone: 1 } : {}), K = [];
  for (let k = 0; k < n0; k++) {
    let a = k * 6.28 / n0 + r() * .9, px = x, py = y, l = len * (.45 + r() * .75); const P = [[x, y]], n = 5;
    for (let i = 0; i < n; i++) { a += (r() - .5) * 1.25; px += Math.cos(a) * l / n; py += Math.sin(a) * l / n; P.push([px, py]); if (r() < .45) { const b = a + (r() < .5 ? 1 : -1) * (.6 + r() * .5), q = l / n * (.5 + r()); K.push([[px, py], [px + Math.cos(b) * q, py + Math.sin(b) * q]]); } }
    K.push(P);
  }
  const seg = (P, i, d, c, w) => el('line', { x1: P[i][0] + d, y1: P[i][1] + d * 1.4, x2: P[i + 1][0] + d, y2: P[i + 1][1] + d * 1.4, stroke: c, 'stroke-width': w * (1 - i / P.length) + .5, 'stroke-linecap': 'round' }, g);
  K.forEach(P => { for (let i = 0; i < P.length - 1; i++) seg(P, i, 1, '#fff', 3.6); for (let i = 0; i < P.length - 1; i++) seg(P, i, 0, L.ink, 3.4); });
  return g;
}
function splat(p, x, y, size, color, t0, secs = .34, n = 0) {    // paint bursts for a few frames
  const k = part(p, x, y, t => { const v = t - t0; if (v < 0 || v > secs) return { gone: 1 }; const u = v / secs; return { s: .45 + .75 * Math.pow(u, .35), r: n * 70, o: u > .7 ? (1 - u) / .3 : 1 }; });
  brush(k, 'splat_' + (n % 3), x - size / 2, y - size / 2, size, size, color); return k;
}
function crumbs(p, x, y, seed, t0, color, n = 9, far = 90) {     // bits fly off in an arc
  const r = rnd(seed);
  for (let i = 0; i < n; i++) {
    const a = -Math.PI * (.05 + .9 * r()), v = far * (1.4 + r() * 1.8), dr = (r() - .5) * 900, s = 4 + r() * 8;
    const g = part(p, x, y, t => { const u = twos(t) - t0; return u < 0 || u > .8 ? { gone: 1 } : { x: Math.cos(a) * v * u, y: Math.sin(a) * v * u + 420 * u * u, r: dr * u }; });
    el('polygon', { points: pts([0, 1, 2, 3].map(k => { const b = k * 1.57 + r() * .9; return [x + Math.cos(b) * s, y + Math.sin(b) * s * .8]; })), fill: Array.isArray(color) ? color[i % color.length] : color, stroke: L.ink, 'stroke-width': 2.2, 'stroke-linejoin': 'round' }, g);
  }
}

// ================================================================ clock, screens, film
let PLAN = [], FILM = false, OVER, WIPES = [];
function drawCtx(c, t, still) {
  c.now = t; const f = Math.floor(t * L.boil + 1e-4);
  for (const g of c.boils) { const k = (f + g.ph) % 3; if (g.k === k) continue; g.k = k; if (g.isText) g.setAttribute('filter', `url(#rough${k})`); else g.b.forEach((b, i) => b.style.display = i === k ? '' : 'none'); }
  for (const [g, fn] of c.parts) { const z = fn(t); if (g) place(g, z, t); }
  if (still) return;
  let x = 0, y = 0;
  for (const [t0, w] of c.shakes) { const v = t - t0; if (v >= 0 && v < .6) { const e = w * Math.exp(-9 * v); x += e * Math.sin(v * 95 + t0 * 7); y += e * Math.cos(v * 83 + t0 * 3); } }
  ALL.setAttribute('transform', `translate(${x.toFixed(2)} ${y.toFixed(2)})`);
}
window.render = t => {
  let k = 0; PLAN.forEach((q, i) => { if (t >= q.start) k = i; });
  const q = PLAN[k]; if (!q) return;
  for (const o of PLAN) if (o.ctx !== q.ctx) o.ctx.g.style.display = 'none';
  q.ctx.g.style.display = ''; drawCtx(q.ctx, t - q.start); drawCtx(OVER, t, 1);
};
function build(name, opt) { if (!SCREENS[name]) throw new Error(`no screen "${name}". Known: ${Object.keys(SCREENS)}`); const c = C = newCtx(el('g', {}, ALL)); SCREENS[name](c.g, opt || {}); return c; }
function wipe(p) {                                               // five ink strokes sweep over the screen, the new screen waits behind them
  const at = t => { for (const w of WIPES) if (t >= w && t < w + .85) return twos(t) - w; return -1; };
  for (let i = 0; i < 5; i++) {
    const y = -30 + i * (H + 40) / 5, h = (H + 40) / 5 * 1.9, g = part(p, 0, 0, t => { const v = at(t) - i * .035, u = v / .30; if (u < 0 || v > .62) return { gone: 1 }; return u < 1 ? { x: -W * 1.5 * (1 - u) } : { x: W * 1.7 * Math.min(1, (v - .30) / .30) }; });
    const b = el('g', { transform: `rotate(${-6 + i * .8} ${W / 2} ${y})` }, g), c = L.wipe || L.ink; el('rect', { x: 40, y: y + h * .14, width: W * 1.05, height: h * .72, fill: c }, b); brush(b, 'stroke_' + (i % 4), W * .72, y, W * .7, h, c); brush(b, 'stroke_' + ((i + 1) % 4), -W * .30, y, W * .6, h, c, { r: 180 });
  }
}
function finger(p, x, y, t0) { const g = part(p, x, y, t => { const v = t - t0 + .12; if (v < 0 || v > .42) return { gone: 1 }; return { s: v < .12 ? 1.5 - 4 * v : 1 + (v - .12) * 1.6, o: v < .12 ? 1 : 1 - (v - .12) / .3 }; }); el('circle', { cx: x, cy: y, r: 17, fill: '#fff', 'fill-opacity': .55, stroke: L.ink, 'stroke-width': 4 }, g); }
const installed = f => ['monospace', 'serif'].some(k => { const w = n => { meter.font = `40px ${n}`; return meter.measureText('Rg17mW').width; }; return w(`"${f}", ${k}`) !== w(k); });   // font of this computer
let T0 = 0;
function go(name, opt) {                                         // live: change screen behind the wipe. With opt the screen is built anew, e.g. go('shop', { sold: .1 })
  const now = (performance.now() - T0) / 1000; if (WIPES.length && now - WIPES[WIPES.length - 1] < .7) return;
  WIPES = [now];
  setTimeout(() => { const old = PLAN[0].ctx, ctx = opt ? build(name, opt) : CACHE[name] ||= build(name); Object.values(ctx.hot).forEach(g => g.hit = undefined); old.g.style.display = 'none'; if (old !== ctx && !Object.values(CACHE).includes(old)) old.g.remove(); PLAN = [{ ctx, start: now + .42 }]; }, 330);
}
// film: [{screen, secs, opt, taps: {hotName: seconds}}]. Every tapped part must be registered with hot(). o.loop: begins and ends covered by the page change
async function start(film, o = {}) {
  await Promise.all(Object.values(L.fonts).map(([f, w, s]) => document.fonts.load(`${s} ${w} 40px "${f}"`, 'ABC123').then(r => { if (!r.length && !installed(f)) missing.push('font ' + f); })));
  S = el('svg', { viewBox: `0 0 ${W} ${H}`, width: '100%', height: '100%', style: 'position:absolute;inset:0;display:block' }, document.body);
  DEF = el('defs', {}, S);
  [3, 11, 27].forEach((s, i) => { const f = el('filter', { id: 'rough' + i, x: '-8%', y: '-14%', width: '116%', height: '128%' }, DEF); el('feTurbulence', { type: 'fractalNoise', baseFrequency: '.055', numOctaves: 2, seed: s, result: 'n' }, f); el('feDisplacementMap', { in: 'SourceGraphic', in2: 'n', scale: L.rough, xChannelSelector: 'R', yChannelSelector: 'G' }, f); });
  ALL = el('g', {}, S); const over = el('g', {}, S), want = Q.get('p') || Object.keys(SCREENS)[0];
  if (want === 'film') {
    FILM = true; let at = 0;
    for (const q of film) { const ctx = build(q.screen, q.opt); PLAN.push({ ctx, start: at, q }); at += q.secs; if (q !== film[film.length - 1]) WIPES.push(at - .42); }
    if (o.loop) WIPES.push(-.42, at - .42);
    window.seconds = at; C = OVER = newCtx(over);
    for (const { ctx, start, q } of PLAN) for (const n in q.taps || {}) { const g = ctx.hot[n]; if (!g) throw new Error(`film taps "${n}" but screen "${q.screen}" has no hot("${n}")`); g.hit = q.taps[n]; const m = new DOMPoint(g.px, g.py).matrixTransform(S.getScreenCTM().inverse().multiply(g.parentNode.getScreenCTM())); finger(over, m.x, m.y, start + g.hit); }
  } else { PLAN = [{ ctx: CACHE[want] = build(want), start: 0 }]; C = OVER = newCtx(over); }
  wipe(over);
  const pat = el('pattern', { id: 'grain', width: 256, height: 256, patternUnits: 'userSpaceOnUse' }, DEF); el('image', { href: 'brush/paper.png', width: 256, height: 256 }, pat);
  el('rect', { width: W, height: H, fill: 'url(#grain)', opacity: L.paperGrain, 'pointer-events': 'none', id: 'grainRect' }, S);
  await Promise.all([...document.querySelectorAll('image')].map(b => { const u = b.getAttribute('href'), i = IMG[u] = new Image(); i.src = u; return i.decode().catch(() => missing.push(b.getAttribute('href'))); }));
  render(+Q.get('t') || 0); window.ready = 1;
  if (Q.get('live') !== '0' && Q.get('t') === null) { T0 = performance.now(); (function r() { const t = (performance.now() - T0) / 1000; render(FILM ? t % window.seconds : t); requestAnimationFrame(r); })(); }
}
// one part alone, straight, without the cut/hot parts inside it, in line version v. Used by capture.mjs --cut
window.cutList = () => Object.keys(PLAN[0].ctx.cuts);
window.cutOut = (name, v, t) => {
  const c = PLAN[0].ctx, g = c.cuts[name]; if (!g) throw new Error(`no cut("${name}") or hot("${name}") on this screen. Known: ${window.cutList()}`);
  render(t); ALL.setAttribute('transform', ''); S.setAttribute('viewBox', `-100 -100 ${W + 200} ${H + 200}`); document.documentElement.style.background = document.body.style.background = 'transparent';
  document.getElementById('grainRect').style.display = 'none'; ALL.style.visibility = 'hidden';
  for (const n in c.cuts) c.cuts[n].style.visibility = 'hidden'; g.style.visibility = 'visible';
  for (let e = g; e && e !== ALL; e = e.parentNode) if (e.px !== undefined) place(e, {}, t);
  for (const b of c.boils) { b.k = v; if (b.isText) b.setAttribute('filter', `url(#rough${v})`); else b.b.forEach((q, i) => q.style.display = i === v ? '' : 'none'); }
};
// is this shape or picture really painted at that point of the window? pictures are asked for their transparency
function solid(q, x, y) {
  if (+(q.getAttribute('opacity') ?? 1) < .5 || q.getAttribute('fill') === 'none') return false;
  const mask = q.getAttribute('mask'), im = mask ? document.querySelector(mask.slice(4, -1) + ' image') : q.tagName === 'image' ? q : null; if (!im) return true;
  const i = IMG[im.getAttribute('href')], n = 160; if (!i) return false;
  try { i.map ||= (() => { const c = document.createElement('canvas'); c.width = c.height = n; const k = c.getContext('2d'); k.drawImage(i, 0, 0, n, n); return k.getImageData(0, 0, n, n).data; })(); } catch { return false; }
  const p = new DOMPoint(x, y).matrixTransform(q.getScreenCTM().inverse()), at = (v, a, b) => clamp(Math.floor((v - im.getAttribute(a)) / im.getAttribute(b) * n), 0, n - 1);
  return i.map[(at(p.y, 'y', 'height') * n + at(p.x, 'x', 'width')) * 4 + 3] > 140;
}
function hidden(g) {                                             // letters of a word that something else is painted over
  const over = (x, y) => { for (const e of document.elementsFromPoint(x, y)) { if (g.contains(e)) return false; if (e === S || !ALL.contains(e)) continue; if (!e.closest('.word') && solid(e, x, y)) return true; } return false; };
  return [...g.fill.querySelectorAll('text')].filter(q => q.textContent.trim()).filter(q => { const r = q.getBoundingClientRect(), P = [[.5, .4], [.5, .62], [.3, .5], [.7, .5]].map(([u, v]) => [r.x + r.width * u, r.y + r.height * v]); return P.filter(([x, y]) => x > 0 && y > 0 && x < innerWidth && y < innerHeight && over(x, y)).length > 2; }).map(q => q.textContent);
}
// read by capture.mjs: missing files, tiny text, letters under a picture, text over the edge, text on text. Words that are still flying in are left out
window.check = (t = 0) => {
  const box = g => g.getBoundingClientRect(), all = [...ALL.querySelectorAll('.word')].filter(g => g.getClientRects().length && box(g).width > 1), a = all.map(box);
  render(t + .05); const calm = all.map(box).map((b, i) => Math.hypot(b.left - a[i].left, b.top - a[i].top, b.width - a[i].width) < 1.5); render(t);
  const K = all.map((g, i) => ({ g, t: g.txt, r: a[i], calm: calm[i] })).filter(k => k.calm).map(k => ({ ...k, b: { left: k.r.left, right: k.r.right, width: k.r.width, top: k.r.top + k.r.height * .24, bottom: k.r.bottom - k.r.height * .22, height: k.r.height * .54 } }));
  const tiny = [], edge = new Set(), clash = new Set(), under = [];
  for (const { g, t, b } of K) {
    const m = g.getScreenCTM(), px = g.size * Math.hypot(m.a, m.b); if (px < 10.5) tiny.push(`${t} (${px.toFixed(1)} px)`);
    if (b.left < 1 || b.top < 1 || b.right > innerWidth - 1 || b.bottom > innerHeight - 1) edge.add(t);
    const h = hidden(g); if (h.length) under.push(`${t} (${h.join('')})`);
  }
  K.forEach(({ t, b }, i) => K.slice(i + 1).forEach(({ t: u, b: c }) => { const w = Math.min(b.right, c.right) - Math.max(b.left, c.left), h = Math.min(b.bottom, c.bottom) - Math.max(b.top, c.top); if (w > 0 && h > 0 && w * h > .22 * Math.min(b.width * b.height, c.width * c.height)) clash.add(t + ' / ' + u); }));
  return { missing: [...new Set(missing)], tooSmall: tiny, covered: under, overEdge: [...edge], textOnText: [...clash] };
};
window.addEventListener('error', e => { window.failed = String(e.error?.stack || e.message); });
window.addEventListener('unhandledrejection', e => { window.failed = String(e.reason?.stack || e.reason); });
