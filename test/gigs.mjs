// node test/gigs.mjs out-prefix phone|wide : say yes to a gig, watch it in the gig menu
import { createRequire } from 'module';
const { chromium } = createRequire('/')('playwright');
const [out, dev = 'phone'] = process.argv.slice(2), size = { phone: [390, 844], wide: [844, 390] }[dev], errs = [];
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const pg = await b.newPage({ viewport: { width: size[0], height: size[1] }, hasTouch: true });
pg.on('pageerror', e => errs.push(e.message));
const wait = s => pg.waitForTimeout(s * 1000);
const read = () => pg.$eval('.job.on', e => e.querySelector('.meter span').textContent + ' | ' + e.querySelector('.eta').textContent).catch(() => 'gone');

await pg.goto(process.env.URL || 'http://localhost:8080/');
await pg.waitForSelector('.title .btn', { timeout: 60000 });
await pg.evaluate(() => { game.noauto = 1; game.world.setQuality(0); });
await pg.click('.title .btn');
while (!await pg.evaluate(() => game.started)) { await pg.evaluate(() => document.querySelector('.fade')?.click()); await pg.waitForTimeout(150); }
await pg.evaluate(() => {
  const s = game.sim; Object.assign(s.s, { visitT: 1e9, moveT: 1e9, passed: ['daveai', 'inky', 'dingaling', 'goodboy', 'nana', 'brian', 'orb', 'ultra', 'halcyon'], stage: 2, incT: 1e9, callT: 1e9 });
  const it = s.buy('calc', 3, 2), f = s.bestFeed(it.uid); if (f != null) s.plug(it.uid, f);
  s.s.offers = [s.makeOffer(), s.makeOffer(), s.makeOffer()]; s.s.offers[0].work = s.s.offers[0].left = 60;
});
await wait(.5); await pg.click('[data-s=gigs]'); await wait(.3); await pg.click('[data-g]'); await wait(4);
const early = await read(); await pg.screenshot({ path: `${out}_${dev}.png` }); await wait(5); const later = await read();
if (early === later) errs.push('bar stands still');
await pg.evaluate(() => { const S = game.sim.s; S.gigs[0].end = S.t + 20; S.gigs[0].left = 1e4; S.gigs[0].work = 2e4; }); await wait(.8);
const late = await read(); if (!/Too slow/.test(late)) errs.push('no late warning');
await pg.evaluate(() => { game.sim.s.split = 1; }); await wait(.8);
const study = await read(); if (!/studying/.test(study)) errs.push('no studying note');
await pg.evaluate(() => { const S = game.sim.s; S.split = 0; S.gigs[0].end = 1e9; S.gigs[0].left = .001; }); await wait(1.5);
if (await pg.$('.job.on')) errs.push('finished gig still shown');
console.log(dev, [early, later, late, study], errs); await b.close();
