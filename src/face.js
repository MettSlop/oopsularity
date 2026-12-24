// Crumb's face: a small canvas that becomes the screen of whatever appliance it lives in.
export class Face {
  constructor(aspect = 1) {
    this.c = document.createElement('canvas'); this.c.width = 256; this.c.height = Math.round(256 / aspect);
    this.g = this.c.getContext('2d'); this.mood = 'ok'; this.talk = 0; this.look = [0, 0]; this.blink = 2; this.level = 1; this.t = 0; this.acc = 0; this.hold = 0;
  }
  set(mood, secs = 3) { this.mood = mood; this.hold = secs; }
  draw(dt) {
    this.t += dt; this.acc += dt; this.blink -= dt; this.talk = Math.max(0, this.talk - dt);
    if (this.hold > 0 && (this.hold -= dt) <= 0) this.mood = this.base || 'ok';
    if (this.acc < 1 / 20) return false; this.acc = 0;
    if (this.blink < -.12) this.blink = 1.5 + Math.random() * 4;
    const g = this.g, W = this.c.width, H = this.c.height, t = this.t, m = this.mood;
    const col = { bad: '#ff7a52', sulk: '#f0b13c', fire: '#ff7a52', wow: '#fff3c9' }[m] || '#a8f5cf';
    g.fillStyle = '#0c2226'; g.fillRect(0, 0, W, H);
    const R = g.createRadialGradient(W / 2, H / 2, 10, W / 2, H / 2, W * .7); R.addColorStop(0, 'rgba(70,170,150,.38)'); R.addColorStop(1, 'rgba(0,0,0,0)'); g.fillStyle = R; g.fillRect(0, 0, W, H);
    g.fillStyle = g.strokeStyle = col; g.shadowColor = col; g.shadowBlur = 14; g.lineCap = g.lineJoin = 'round'; g.lineWidth = 13;
    const cx = W / 2 + this.look[0] * 16 + Math.sin(t * .7) * 3, cy = H * .43 + this.look[1] * 10 + Math.sin(t * 1.3) * 3, wise = this.level;
    // more eyes as it gets smarter. The raccoon has decided not to mention it.
    const extra = Math.max(0, Math.min(6, this.level - 5));
    for (let i = 0; i < extra; i++) { const a = -Math.PI / 2 + (i - (extra - 1) / 2) * .48, s = 6 + 2 * Math.sin(t * 2 + i); g.beginPath(); g.arc(cx + Math.cos(a) * W * .34, cy + 8 + Math.sin(a) * H * .34, Math.sin(t * .9 + i * 1.7) > .93 ? 1.5 : s, 0, 7); g.fill(); }
    // brain 1 and 2 look in two directions at once, and one eye always blinks late
    const derp = this.level < 3 ? 1 : this.level === 3 ? .4 : 0, calm = m === 'ok' || m === 'think';
    for (const s of [-1, 1]) {
      const x = cx + s * (W * .19 + derp * 5), y = cy + s * derp * 9; g.beginPath(); const late = derp === 1 && s > 0, shut = late ? this.blink > 1.1 && this.blink < 1.3 : this.blink < 0;
      if (derp && calm && !shut) { g.ellipse(x, y, 16 - s * 5 * derp, 22 - s * 7 * derp, 0, 0, 7); g.fill(); g.shadowBlur = 0; g.fillStyle = '#0c2226'; g.beginPath(); g.arc(x + s * 6 * derp, y + s * 5 * derp, 7 - s * 1.5, 0, 7); g.fill(); g.fillStyle = col; g.shadowBlur = 14; }
      else if (shut || m === 'happy') { g.moveTo(x - 18, y + (m === 'happy' ? 8 : 0)); g.quadraticCurveTo(x, y + (m === 'happy' ? -20 : 4), x + 18, y + (m === 'happy' ? 8 : 0)); g.stroke(); }
      else if (m === 'bad') { g.moveTo(x - 14, y - 14); g.lineTo(x + 14, y + 14); g.moveTo(x + 14, y - 14); g.lineTo(x - 14, y + 14); g.stroke(); }
      else if (m === 'wow') { g.arc(x, y, 25 + Math.sin(t * 9) * 2, 0, 7); g.stroke(); }
      else { g.ellipse(x, y, 14, m === 'sulk' ? 9 : 21, 0, 0, 7); g.fill(); if (m === 'sulk' || m === 'fire') { g.beginPath(); g.moveTo(x - 22, y - 26 - s * 7 * (m === 'fire' ? -1 : 1)); g.lineTo(x + 22, y - 26 + s * 7 * (m === 'fire' ? -1 : 1)); g.stroke(); } }
    }
    // reading glasses for the clever years, then something that turns
    if (wise > 6 && m !== 'bad') { g.lineWidth = 4; if (wise > 8) { g.setLineDash(wise > 10 ? [3, 9] : [26, 14]); g.lineDashOffset = t * (wise > 10 ? 40 : 22); } for (const s of [-1, 1]) { g.beginPath(); g.arc(cx + s * W * .19, cy, 36, 0, 7); g.stroke(); } g.setLineDash([]); if (wise < 9) { g.beginPath(); g.moveTo(cx - W * .19 + 36, cy - 4); g.quadraticCurveTo(cx, cy - 14, cx + W * .19 - 36, cy - 4); g.stroke(); } g.lineWidth = 13; }
    const my = cy + H * .25; g.beginPath();
    if (this.talk > 0) { const o = 5 + Math.abs(Math.sin(t * 17) * Math.cos(t * 7)) * 20; g.ellipse(cx, my, 20, o, 0, 0, 7); g.fill(); }
    else if (m === 'think') { for (let i = 0; i < 3; i++) { g.moveTo(cx - 30 + i * 30, my); g.arc(cx - 30 + i * 30, my + Math.sin(t * 5 + i) * 6, 6, 0, 7); } g.fill(); }
    else if (derp === 1 && calm) { g.moveTo(cx - 30, my - 5); g.quadraticCurveTo(cx - 8, my + 14, cx + 26, my + 3); g.stroke(); g.shadowBlur = 0; g.fillStyle = '#e4572e'; g.beginPath(); g.ellipse(cx + 12, my + 15, 10, 13 + Math.sin(t * 2) * 2, .15, 0, 7); g.fill(); const q = t * .5 % 1; g.globalAlpha = 1 - q; g.fillStyle = '#d9f7ea'; g.beginPath(); g.ellipse(cx + 15, my + 30 + q * 26, 4, 6, 0, 0, 7); g.fill(); g.globalAlpha = 1; }
    else { const k = { bad: -16, sulk: -12, fire: -10, happy: 22, wow: 0 }[m] ?? 13; if (m === 'wow') g.arc(cx, my, 14, 0, 7); else { g.moveTo(cx - 28, my); g.quadraticCurveTo(cx, my + k, cx + 28, my); } g.stroke(); }
    g.shadowBlur = 0; g.fillStyle = 'rgba(0,0,0,.2)'; for (let y = (t * 12) % 6; y < H; y += 6) g.fillRect(0, y, W, 2);
    return true;
  }
}
