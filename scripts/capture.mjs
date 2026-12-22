// capture.mjs - photographs or films a project page with an invisible Chrome/Edge. No packages needed, Node 22 or newer.
// node capture.mjs <project> <out.png|out.jpg> --p shop --t 5            one picture at second 5 (repeat: --t 1,3,5 gives out_1.png ...)
// node capture.mjs <project> <out.mp4> --p film [--fps 24] [--workers 2]  whole film (needs ffmpeg). --mb 9 keeps it under 9 MB, --crf 17..28 sets the quality
// node capture.mjs <project> <folder> --p shop --cut all|name,name [--versions 3]   saves cut() and hot() parts as transparent pictures for a game engine
// options: --size 874x402  --scale 2  --from 0 --to 6 (seconds)  --browser <path>  --keep (keep single frames)
// Prints missing files, text that is too small, over the edge, or lying on other text.
import { spawn, spawnSync } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path'; import os from 'node:os'; import { pathToFileURL } from 'node:url';
const A = process.argv.slice(2), pos = [], o = { p: '', t: '3', fps: '24', workers: '1', size: '', scale: '2', from: '0', to: '' };
for (let i = 0; i < A.length; i++) if (A[i].startsWith('--')) { const k = A[i].slice(2); o[k] = A[i + 1] && !A[i + 1].startsWith('--') ? A[++i] : '1'; } else pos.push(A[i]);
const [project, out] = pos; if (!out) { console.error('usage: node capture.mjs <project> <out.png|out.mp4> [--p screen] [--t seconds]'); process.exit(2); }
const find = (env, names, files) => { if (process.env[env]) return process.env[env]; for (const f of files) if (f && fs.existsSync(f)) return f; for (const n of names) { const r = spawnSync(process.platform === 'win32' ? 'where' : 'which', [n], { encoding: 'utf8' }); if (r.status === 0) return r.stdout.split(/\r?\n/)[0]; } };
const PF = process.env.ProgramFiles, PX = process.env['ProgramFiles(x86)'], LA = process.env.LOCALAPPDATA;
const exe = o.browser || find('BROWSER_PATH', ['google-chrome', 'chromium', 'chromium-browser', 'microsoft-edge'], process.platform === 'win32'
  ? [`${PX}/Microsoft/Edge/Application/msedge.exe`, `${PF}/Microsoft/Edge/Application/msedge.exe`, `${PF}/Google/Chrome/Application/chrome.exe`, `${LA}/Google/Chrome/Application/chrome.exe`]
  : ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge']);
if (!exe) { console.error('No Chrome or Edge found. Pass --browser <path>.'); process.exit(3); }
function wingetFfmpeg() { try { const b = path.join(LA, 'Microsoft/WinGet/Packages'), p = path.join(b, fs.readdirSync(b).find(d => d.startsWith('Gyan.FFmpeg'))); return path.join(p, fs.readdirSync(p).find(d => d.startsWith('ffmpeg')), 'bin/ffmpeg.exe'); } catch { } }
const wait = ms => new Promise(r => setTimeout(r, ms)), video = /\.(mp4|webm)$/i.test(out);
const pad = o.cut ? 200 : 0, [w, h] = (o.size || '874x402').split('x').map(Number);
const query = new URLSearchParams({ live: '0', t: '0', w, h, ...(o.p ? { p: o.p } : {}) });
const url = pathToFileURL(path.resolve(project, 'index.html')).href + '?' + query;

async function open() {                                          // own browser with its own throw-away profile and a free port
  const prof = fs.mkdtempSync(path.join(os.tmpdir(), 'handdrawn-'));
  const kid = spawn(exe, ['--headless=new', '--remote-debugging-port=0', '--user-data-dir=' + prof, '--no-first-run', '--no-default-browser-check', '--hide-scrollbars', '--allow-file-access-from-files', '--force-color-profile=srgb', 'about:blank'], { stdio: 'ignore' });
  let port, page; const pf = path.join(prof, 'DevToolsActivePort');
  for (let i = 0; i < 120 && !page; i++) { try { port ||= fs.readFileSync(pf, 'utf8').split('\n')[0]; page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(q => q.type === 'page'); } catch { } if (!page) await wait(250); }
  if (!page) { kid.kill(); throw new Error('browser did not start: ' + exe); }
  const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => ws.onopen = r);
  let nr = 0; const todo = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { todo.get(d.id)(d); todo.delete(d.id); } };
  const cdp = (method, params = {}) => new Promise(r => { todo.set(++nr, r); ws.send(JSON.stringify({ id: nr, method, params })); });
  const js = async a => { const r = await cdp('Runtime.evaluate', { expression: a, awaitPromise: true, returnByValue: true }); if (r.result?.exceptionDetails) throw new Error(r.result.exceptionDetails.exception?.description || r.result.exceptionDetails.text); return r.result?.result?.value; };
  await cdp('Page.enable'); await cdp('Emulation.setDeviceMetricsOverride', { width: w + pad, height: h + pad, deviceScaleFactor: +o.scale, mobile: false }); await cdp('Page.navigate', { url });
  const close = async () => { cdp('Browser.close'); await wait(400); kid.kill(); try { fs.rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { } };
  for (let i = 0; i < 200; i++) { const s = await js('window.failed ? "!" + window.failed : window.ready === 1 ? "ok" : ""').catch(() => ''); if (s === 'ok') return { js, cdp, close, shot: async (t, f) => { await js(`render(${t})`); const r = await cdp('Page.captureScreenshot', f.endsWith('png') ? { format: 'png' } : { format: 'jpeg', quality: 94 }); fs.writeFileSync(f, Buffer.from(r.result.data, 'base64')); } }; if (s?.[0] === '!') { await close(); throw new Error('page error: ' + s.slice(1)); } await wait(200); }
  await close(); throw new Error('page never got ready');
}
const tell = (t, r) => { const bad = Object.entries(r).filter(([, v]) => v.length); console.log(`check at ${t}s:`, bad.length ? bad.map(([k, v]) => `${k}: ${v.join(', ')}`).join(' | ') : 'clean'); };
try {
  fs.mkdirSync(path.dirname(path.resolve(out)), { recursive: true });
  const first = await open(), began = Date.now();
  if (o.cut) {
    const all = await first.js('cutList()'), want = o.cut === 'all' ? all : o.cut.split(','), n = +(o.versions || 3), t = A.includes('--t') ? +o.t : 20; fs.mkdirSync(out, { recursive: true });
    await first.cdp('Emulation.setDefaultBackgroundColorOverride', { color: { r: 0, g: 0, b: 0, a: 0 } });
    for (const name of want) for (let v = 0; v < n; v++) { await first.js(`cutOut(${JSON.stringify(name)}, ${v}, ${t})`); const r = await first.cdp('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(out, `${name.replace(/[^\w-]+/g, '-')}_${v}.png`), Buffer.from(r.result.data, 'base64')); }
    fs.writeFileSync(path.join(out, 'cuts.json'), JSON.stringify({ screen: o.p, scale: +o.scale, margin: 100, size: [w, h], names: want.map(q => q.replace(/[^\w-]+/g, '-')) })); await first.close();
    console.log(`${want.length} parts x ${n} in ${out}: ${want.join(', ')}`);
  } else if (!video) {
    const T = o.t.split(',').map(Number);
    for (const t of T) { const f = T.length > 1 ? out.replace(/(\.\w+)$/, `_${t}$1`) : out; await first.shot(t, f); tell(t, await first.js(`check(${t})`)); console.log('picture', f); }
    await first.close();
  } else {
    const ff = find('FFMPEG_PATH', ['ffmpeg'], ['C:/ffmpeg/bin/ffmpeg.exe', wingetFfmpeg()]); if (!ff) { await first.close(); throw new Error('ffmpeg not found. Install it or set FFMPEG_PATH.'); }
    const fps = +o.fps, end = +o.to || await first.js('window.seconds || 6'), a = Math.round(+o.from * fps), z = Math.round(end * fps), n = Math.max(1, +o.workers), dir = o.keep ? path.resolve(out) + '_frames' : fs.mkdtempSync(path.join(os.tmpdir(), 'handdrawn-film-'));
    fs.mkdirSync(dir, { recursive: true });
    const crew = [first]; while (crew.length < n) crew.push(await open());
    let next = a, done = 0, mark = 1; const step = 12, total = z - a;                       // each browser takes the next dozen frames
    await Promise.all(crew.map(async b => { while (next < z) { const s = next; next += step; for (let i = s; i < Math.min(z, s + step); i++) { await b.shot(i / fps, path.join(dir, String(i - a).padStart(5, '0') + '.jpg')); done++; } if (done >= total * mark / 10) { const s = (Date.now() - began) / 1000; mark = Math.floor(done / total * 10) + 1; console.log(`${done}/${total} frames, ${s.toFixed(0)}s, about ${(s / done * (total - done)).toFixed(0)}s left`); } } }));
    const found = {}; for (let t = +o.from + .5; t < end; t++) { await first.js(`render(${t})`); for (const [k, v] of Object.entries(await first.js(`check(${t})`))) for (const x of v) ((found[k] ||= {})[x] ||= []).push(t); }
    console.log('check of the film:', Object.keys(found).length ? Object.entries(found).map(([k, v]) => `${k}: ${Object.entries(v).map(([x, T]) => `${x} at ${T[0]}s`).join(', ')}`).join(' | ') : 'clean');
    await Promise.all(crew.map(b => b.close()));
    const vf = 'scale=trunc(iw/2)*2:trunc(ih/2)*2:out_color_matrix=bt709:out_range=tv,format=yuv420p';
    const rate = Math.floor(+o.mb * 8000 / (total / fps)), quality = o.mb ? ['-b:v', rate + 'k', '-maxrate', Math.floor(rate * 1.4) + 'k', '-bufsize', rate * 2 + 'k'] : ['-crf', o.crf || '19'];
    const r = spawnSync(ff, ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', path.join(dir, '%05d.jpg'), '-vf', vf, '-c:v', 'libx264', ...quality, '-preset', 'medium', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-color_range', 'tv', '-movflags', '+faststart', path.resolve(out)], { encoding: 'utf8' });
    if (r.status) throw new Error('ffmpeg: ' + r.stderr); if (!o.keep) fs.rmSync(dir, { recursive: true, force: true });
    console.log(`film ${out}  ${(total / fps).toFixed(1)}s, ${(fs.statSync(out).size / 1e6).toFixed(1)} MB, made in ${((Date.now() - began) / 1000).toFixed(0)}s`);
  }
  process.exit(0);
} catch (e) { console.error('FAILED', e.message); process.exit(1); }
