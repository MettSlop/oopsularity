// node test/share.mjs : the picture that shows up when somebody shares the link (docs/share.jpg), a slice of every place
import { createRequire } from 'module'; const { chromium } = createRequire('/')('playwright');
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), pg = await b.newPage({ viewport: { width: 420, height: 630 } });
await pg.goto(process.env.URL || 'http://localhost:8080/'); await pg.waitForSelector('.title .btn', { timeout: 60000 });
await pg.evaluate(() => { game.noauto = 1; game.big = async () => { }; for (const i of ['hud', 'marks']) document.getElementById(i).style.display = 'none'; document.querySelectorAll('.title').forEach(e => e.remove()); game.sim.on = () => { }; game.world.setQuality(2); });
const set = { alley: [3, 2, 9], laundry: [8, 4, 11], pool: [15, 6, 14], ferry: [22, 8, 14], lab: [26, 9, 15], moon: [32, 11, 21] }, pics = [];
for (const [place, [stage, brain, dist]] of Object.entries(set)) {
  await pg.evaluate(async ([place, stage, brain, dist]) => {
    const s = game.sim, w = game.world; Object.assign(s.s, { stage, place, brain, cash: 1e18, incT: 1e9, callT: 1e9, visitT: 1e9, items: [] }); s.incidents = []; s.enterRoom(); await w.enter(place); game.outfit(); const c = s.crumbPos, R = s.workers.raccoon; R.x = c.x + 1.7; R.z = c.z + 1.5; R.queue = []; R.face = Math.PI / 4;
    Object.assign(w.want, { x: c.x + .9, z: c.z + .9, dist }); Object.assign(w.view, w.want); w.emote('raccoon', 'cheer', 30); w.crumb.face.set('wow', 30); game.pause = 1; if (place === 'laundry') w.back.root.children.forEach(o => { if (o !== w.back.ground) o.visible = false; });
  }, [place, stage, brain, dist]);
  await pg.waitForTimeout(3200); pics.push('data:image/jpeg;base64,' + (await pg.screenshot({ type: 'jpeg', quality: 95 })).toString('base64'));
}
await pg.setViewportSize({ width: 1200, height: 630 });
await pg.evaluate(async pics => {
  const d = document.createElement('div'); d.style.cssText = 'position:fixed;inset:0;z-index:99;background:#101018;overflow:hidden';
  d.innerHTML = pics.map((p, i) => `<div style="position:absolute;top:0;height:630px;left:${i * 216 - 90}px;width:307px;clip-path:polygon(90px 0,100% 0,217px 100%,0 100%);background:url(${p}) 50% 50%/420px 630px"></div>`).join('') + '<div style="position:absolute;inset:0;background:linear-gradient(#0000 55%,#0d0a1ce0)"></div><h1 style="font:400 118px Marker;color:#fff;text-shadow:0 0 12px #ff3fa4,0 0 44px #ff3fa4,0 6px 0 #0009;position:absolute;left:0;right:0;bottom:36px;text-align:center;transform:rotate(-2deg)">Oopsularity</h1>';
  document.body.append(d); await document.fonts.load('118px Marker'); await new Promise(r => setTimeout(r, 400));
}, pics);
await pg.screenshot({ path: process.argv[2] || new URL('../docs/share.jpg', import.meta.url).pathname, type: 'jpeg', quality: 86 }); await b.close();
