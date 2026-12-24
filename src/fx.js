import * as THREE from 'three';
// One pool of soft round particles per blend mode.
const N = 700;
class Pool {
  constructor(scene, add) {
    const g = this.g = new THREE.BufferGeometry(); this.p = []; this.i = 0;
    for (const [n, k] of [['position', 3], ['col', 4], ['size', 1]]) g.setAttribute(n, new THREE.BufferAttribute(new Float32Array(N * k), k).setUsage(THREE.DynamicDrawUsage));
    this.m = new THREE.ShaderMaterial({
      transparent: true, depthWrite: false, blending: add ? THREE.AdditiveBlending : THREE.NormalBlending, uniforms: { px: { value: 1 } },
      vertexShader: 'attribute vec4 col; attribute float size; varying vec4 v; uniform float px; void main(){ v=col; vec4 m=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*m; gl_PointSize=size*px/-m.z; }',
      fragmentShader: 'varying vec4 v; void main(){ float d=length(gl_PointCoord-.5)*2.; float a=v.a*' + (add ? 'pow(max(0.,1.-d),1.6)' : 'smoothstep(1.,.35,d)') + '; if(a<.01) discard; gl_FragColor=vec4(v.rgb,a); }',
    });
    const o = new THREE.Points(g, this.m); o.frustumCulled = false; o.renderOrder = add ? 6 : 5; scene.add(o);
  }
  add(o) { this.p[this.i] = o; this.i = (this.i + 1) % N; }
  tick(dt) {
    const P = this.g.attributes.position.array, C = this.g.attributes.col.array, S = this.g.attributes.size.array;
    for (let i = 0; i < N; i++) {
      const o = this.p[i]; if (!o || o.t >= o.life) { S[i] = 0; C[i * 4 + 3] = 0; continue; }
      o.t += dt; const k = o.t / o.life; o.vy -= (o.grav || 0) * dt; o.x += o.vx * dt; o.y += o.vy * dt; o.z += o.vz * dt; const dr = 1 - (o.drag || 0) * dt; o.vx *= dr; o.vy *= dr; o.vz *= dr;
      if (o.grav && o.y < .03) { o.y = .03; o.vy *= -.35; o.vx *= .6; o.vz *= .6; }
      P[i * 3] = o.x; P[i * 3 + 1] = o.y; P[i * 3 + 2] = o.z; C[i * 4] = o.r; C[i * 4 + 1] = o.g; C[i * 4 + 2] = o.b; C[i * 4 + 3] = o.a * Math.min(1, k * 8) * (1 - k); S[i] = o.s * (1 + (o.grow || 0) * k);
    }
    for (const a of ['position', 'col', 'size']) this.g.attributes[a].needsUpdate = true;
  }
}
const c = new THREE.Color(), R = (a = 1) => (Math.random() - .5) * 2 * a;
export class Fx {
  constructor(scene) { this.soft = new Pool(scene, false); this.glow = new Pool(scene, true); }
  px(h, fov) { const v = h / Math.tan(fov * Math.PI / 360); this.soft.m.uniforms.px.value = this.glow.m.uniforms.px.value = v / 2; }
  tick(dt) { this.soft.tick(dt); this.glow.tick(dt); }
  put(pool, p, n, f) { for (let i = 0; i < n; i++) { const o = { x: p.x, y: p.y || 0, z: p.z, vx: 0, vy: 0, vz: 0, t: 0, life: 1, s: .2, a: 1, hex: '#fff' }; f(o, i); c.set(o.hex).convertSRGBToLinear(); o.r = c.r; o.g = c.g; o.b = c.b; pool.add(o); } }
  smoke(p, n = 1, hex = '#5b5560') { this.put(this.soft, p, n, o => { o.x += R(.12); o.z += R(.12); o.vy = .5 + Math.random() * .5; o.vx = R(.15); o.vz = R(.15); o.life = 1.4 + Math.random(); o.s = .22; o.grow = 2.4; o.a = .5; o.hex = hex; }); }
  flame(p, n = 1) { this.put(this.glow, p, n, o => { o.x += R(.3); o.z += R(.3); o.vy = 1 + Math.random() * 1.2; o.life = .35 + Math.random() * .4; o.s = .55; o.grow = -.6; o.a = .9; o.hex = Math.random() < .5 ? '#ff7a2a' : '#ffc04a'; }); }
  sparks(p, n = 14, hex = '#ffd98a') { this.put(this.glow, p, n, o => { o.vx = R(2.4); o.vz = R(2.4); o.vy = 1 + Math.random() * 3; o.grav = 9; o.life = .5 + Math.random() * .5; o.s = .12; o.hex = hex; }); }
  puff(p, n = 14, hex = '#d9c7a6') { this.put(this.soft, p, n, (o, i) => { const a = i / n * 6.3; o.y += .1; o.vx = Math.cos(a) * 2; o.vz = Math.sin(a) * 2; o.vy = .5; o.drag = 3; o.life = .6 + Math.random() * .3; o.s = .3; o.grow = 1.3; o.a = .6; o.hex = hex; }); }
  wave(p, hex = '#9fe0c4') { this.put(this.glow, p, 90, (o, i) => { const a = i / 90 * 6.283; o.vx = Math.cos(a) * 9; o.vz = Math.sin(a) * 9; o.drag = .5; o.life = 1.3; o.s = .55; o.grow = .8; o.hex = hex; }); }
  coins(p, n = 8) { this.put(this.soft, p, n, o => { o.y += .8; o.vx = R(1.3); o.vz = R(1.3); o.vy = 2.6 + Math.random() * 2; o.grav = 9; o.life = 1; o.s = .13; o.hex = Math.random() < .5 ? '#f0b13c' : '#ffdf8a'; }); }
  confetti(p, n = 60) { this.put(this.soft, p, n, o => { o.y += 1.5; o.vx = R(3.4); o.vz = R(3.4); o.vy = 2 + Math.random() * 5; o.grav = 5; o.drag = .6; o.life = 2.2 + Math.random(); o.s = .13; o.hex = ['#e4572e', '#f0b13c', '#9fe0c4', '#f6e7c8', '#2f7f7a'][Math.random() * 5 | 0]; }); }
  spray(p, to, hex = '#eef6f2') { this.put(this.soft, p, 3, o => { const k = 3; o.y += .6; o.vx = (to.x - p.x) * k + R(.6); o.vz = (to.z - p.z) * k + R(.6); o.vy = .4 + R(.4); o.life = .5; o.s = .25; o.grow = 1.8; o.a = .7; o.hex = hex; }); }
  tape(p) { this.put(this.soft, p, 2, o => { o.y += .5 + R(.3); o.vx = R(2); o.vz = R(2); o.vy = 1.5; o.grav = 7; o.life = .6; o.s = .1; o.hex = '#d5dadd'; }); }
  cold(p) { this.put(this.soft, p, 1, o => { o.y += .5; o.vx = R(.7); o.vz = R(.7); o.vy = -.15; o.life = 1.6; o.s = .2; o.grow = 1.5; o.a = .16; o.hex = '#cfeee6'; }); }
  think(p, hex = '#9fe0c4') { this.put(this.glow, p, 1, o => { o.x += R(.35); o.z += R(.35); o.vy = .7; o.life = 1.1; o.s = .1; o.a = .8; o.hex = hex; }); }
  suck(from, to, n = 1, hex = '#fff3c9') { this.put(this.glow, from, n, o => { o.x += R(.4); o.z += R(.4); o.y += .5; o.life = .9; o.vx = (to.x - o.x) / .9; o.vy = (to.y - o.y) / .9; o.vz = (to.z - o.z) / .9; o.s = .2; o.hex = hex; }); }
}
