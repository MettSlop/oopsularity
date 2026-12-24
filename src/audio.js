// Music with sample-accurate loops, one sprite of sound effects, and nothing at all until the first tap.
let ctx, master, mus, sfx, amb, sprite, map, M, cur = {}, want = {}, bufs = {};
export const vol = { music: .8, sfx: 1 };
export async function unlock() {
  if (ctx) { if (ctx.state !== 'running') ctx.resume(); return; }
  const C = window.AudioContext || window.webkitAudioContext; if (!C) return; ctx = new C(); ctx.resume();
  master = ctx.createDynamicsCompressor(); master.threshold.value = -12; master.connect(ctx.destination);
  [mus, sfx, amb] = [0, 0, 0].map(() => { const g = ctx.createGain(); g.connect(master); return g; }); levels();
  document.addEventListener('visibilitychange', () => document.hidden ? ctx.suspend() : ctx.resume());
  try {
    [map, M] = await Promise.all(['sfx', 'music'].map(f => fetch(`assets/snd/${f}.json`).then(r => r.json())));
    sprite = await load(map.file || 'sfx.mp3'); for (const k in want) start(k, want[k]);
    const more = await fetch('assets/snd/sfx2.json').then(r => r.json()), b2 = await load('sfx2.mp3'); extra = { map: more, buf: b2 };
    const m3 = await fetch('assets/snd/sfx3.json').then(r => r.json()), b3 = await load('sfx3.mp3'); extra3 = { map: m3, buf: b3 };
  } catch (e) { console.warn('sound is off:', e.message); }
}
const load = f => bufs[f] ||= fetch('assets/snd/' + f).then(r => { if (!r.ok) throw Error(f); return r.arrayBuffer(); }).then(b => new Promise((y, n) => ctx.decodeAudioData(b, y, n)));
export function levels() { if (!ctx) return; mus.gain.value = vol.music * .75; amb.gain.value = vol.sfx * .5; sfx.gain.value = vol.sfx; }
async function start(slot, name) {
  if (!M || cur[slot]?.name === name) return; const old = cur[slot], t = ctx.currentTime; cur[slot] = { name };
  if (old?.g) { old.g.gain.cancelScheduledValues(t); old.g.gain.setValueAtTime(old.g.gain.value, t); old.g.gain.linearRampToValueAtTime(0, t + .8); old.src.stop(t + .9); }
  if (old?.file && old.name !== name) delete bufs[old.file]; // a decoded track is 20 MB, keep only what is playing
  const d = name && (M[name] || M.tracks?.[name]); if (!d) return; const buf = await load(d.file || name + '.mp3').catch(() => null); if (!buf || cur[slot].name !== name) return;
  const src = ctx.createBufferSource(), g = ctx.createGain(); src.buffer = buf; const a = d.loopStart ?? d.start ?? 0, b = d.loopEnd ?? d.end ?? buf.duration; if (d.loop !== false) { src.loop = true; src.loopStart = a; src.loopEnd = b; }
  g.gain.value = 0; g.gain.linearRampToValueAtTime(d.gain ?? 1, ctx.currentTime + .6); src.connect(g).connect(slot === 'amb' ? amb : mus); src.start(0, a); Object.assign(cur[slot], { src, g, file: d.file || name + '.mp3' });
}
export function music(name) { want.mus = name; if (ctx && M) start('mus', name); }
export function ambience(name) { want.amb = name; if (ctx && M) start('amb', name); }
let extra, extra3, hums = {}; const last = {};
// quiet machine loops: hum(null) stops the one from a mini game, purr() follows the camera
function loop(name, slot, v) { let h = hums[slot]; if (h && h.name !== name) { h.s.stop(); delete hums[slot]; h = null; } if (!name || !extra || !ctx) return; if (!h) { const [a, d] = extra.map[name], s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = extra.buf; s.loop = true; s.loopStart = a; s.loopEnd = a + d; g.gain.value = 0; s.connect(g).connect(sfx); s.start(0, a); h = hums[slot] = { name, s, g }; } h.g.gain.setTargetAtTime(v, ctx.currentTime, .25); }
export const hum = (name, v = .5) => loop(name, 'game', v);
export const purr = (name, v) => loop(v > .01 ? name : null, name, v);
export function play(name, o = {}) {
  if (!sprite || !ctx || ctx.state !== 'running') return; const S = map.sprites || map; let e = S[name], from = sprite; if (!e && extra) { e = extra.map[name]; from = extra.buf; } if (!e && extra3) { e = extra3.map[name]; from = extra3.buf; } if (!e) return; const t = ctx.currentTime; if (t - (last[name] || 0) < (o.gap ?? .04)) return; last[name] = t;
  const [a, d] = Array.isArray(e) ? e : [e.start, e.dur], s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = from; s.playbackRate.value = o.rate || 1; g.gain.value = o.vol ?? 1; s.connect(g).connect(sfx); s.start(0, a, d); return s;
}
export const any = (name, n, o) => play(name + (1 + Math.random() * n | 0), o);
// music steps back for a moment
export function duck(secs) { if (!ctx || !mus) return; const g = mus.gain, t = ctx.currentTime, v = vol.music * .75; g.cancelScheduledValues(t); g.setTargetAtTime(v * .45, t, .08); g.setTargetAtTime(v, t + secs, .4); }
let burning;
export function fire(on) {
  if (!!burning === on || !sprite || !map?.fire_loop) return; if (!on) { burning.stop(); burning = null; return; }
  const [a, d] = map.fire_loop, s = burning = ctx.createBufferSource(); s.buffer = sprite; s.loop = true; s.loopStart = a; s.loopEnd = a + d; s.connect(sfx); s.start(0, a);
}
