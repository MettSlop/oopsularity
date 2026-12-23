// Installing the game as an app, and playing it without a connection.
import { card } from './moments.js';
let ask = null;
addEventListener('beforeinstallprompt', e => { e.preventDefault(); ask = e; });
if ('serviceWorker' in navigator && location.protocol === 'https:') navigator.serviceWorker.register('sw.js').catch(() => { });
export const canInstall = () => !matchMedia('(display-mode: standalone), (display-mode: fullscreen)').matches && !navigator.standalone && window.top === window;
export async function install() {
  if (ask) { ask.prompt(); const r = await ask.userChoice.catch(() => null); if (r?.outcome === 'accepted') ask = null; return; }
  const ios = /iPad|iPhone|iPod/.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  await card('Put it on my phone', ios ? '<p>In Safari, tap the <b>Share</b> button, then <b>Add to Home Screen</b>.</p>' : '<p>Open this page in <b>Chrome</b> (from inside another app: the <b>⋮</b> menu, then "Open in Chrome").</p><p>Then <b>⋮</b> and <b>Add to Home screen</b> or <b>Install app</b>.</p>', 'Got it');
}
