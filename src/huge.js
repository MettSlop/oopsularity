// The looks of the huge things: assembly in phases, plasma, wobbling rings, flying trays, a small hole.
import * as THREE from 'three';
const V = (x, y, z) => new THREE.Vector3(x, y, z), clamp = THREE.MathUtils.clamp, damp = THREE.MathUtils.damp;
const VS = 'varying vec2 u; varying vec3 n; varying vec3 e; void main(){ u=uv; vec4 m=modelViewMatrix*vec4(position,1.); n=normalize(normalMatrix*normal); e=normalize(-m.xyz); gl_Position=projectionMatrix*m; }';
const NOISE = 'float h(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.5);} float ns(vec2 p,float w){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);float a=mod(i.x,w),b=mod(i.x+1.,w);return mix(mix(h(vec2(a,i.y)),h(vec2(b,i.y)),f.x),mix(h(vec2(a,i.y+1.)),h(vec2(b,i.y+1.)),f.x),f.y);}';
const END = '\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n}';
const shade = (body, o = {}) => new THREE.ShaderMaterial({ uniforms: { t: { value: 0 }, k: { value: 0 } }, vertexShader: VS, fragmentShader: 'varying vec2 u; varying vec3 n; varying vec3 e; uniform float t,k;' + NOISE + 'void main(){' + body + END, ...o });
const glow = { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending };
const MATS = {
  // u runs round the ring, v round the tube: strands race along it and wind around it
  plasma: () => shade('float v=u.y*6.2832; float a=ns(vec2(u.x*20.-t*3.,sin(v)*2.2+t*.6),20.),b=ns(vec2(u.x*40.-t*8.,cos(v)*3.4-t*.8),40.); float s=pow(.5+.5*sin(v*2.+u.x*62.83-t*5.+a*5.),7.); float r=1.-abs(dot(n,e)); float q=smoothstep(.25,.85,a*.65+b*.5); vec3 c=mix(vec3(.42,.04,.09),vec3(1.,.3,.07),q); c=mix(c,vec3(1.,.72,.25),smoothstep(.55,1.,b)*.7); c+=s*vec3(.55,1.,.85)*.75; c+=r*r*vec3(.9,.25,.4)*.6; gl_FragColor=vec4(c*(.2+.8*min(k,2.2)),1.);'),
  disk: () => shade('float a=u.x*6.2832, q=u.y; float s=ns(vec2(u.x*16.+t*(1.3-q)*2.6+q*7.,q*9.),16.), f=ns(vec2(u.x*48.+t*(1.4-q)*6.+q*16.,q*22.),48.); vec3 c=mix(vec3(1.,.93,.72),vec3(1.,.42,.12),smoothstep(0.,.6,q)); c=mix(c,vec3(.2,.6,.58),smoothstep(.55,1.,q)); float al=smoothstep(0.,.07,q)*pow(1.-q,.8)*(.3+s*.9+f*.55); gl_FragColor=vec4(c*al*.55*min(k,1.5)*(1.+.45*sin(a+1.)),1.);', { ...glow, side: THREE.DoubleSide }),
  hole: () => shade('float r=pow(1.-abs(dot(n,e)),3.5); gl_FragColor=vec4(vec3(1.,.72,.36)*r*1.6*min(k,1.5),1.);'),
  floor: () => shade('float d=length(u-.5)*2.; gl_FragColor=vec4(vec3(1.,.62,.3)*pow(max(0.,1.-d),2.2)*k*(.5+.08*sin(t*9.)),1.);', glow),
};
const bounce = x => x < .36 ? 7.56 * x * x : x < .73 ? 7.56 * (x -= .545) * x + .75 : x < .91 ? 7.56 * (x -= .818) * x + .9375 : 1;

export class Huge {
  constructor(world, M) {
    this.w = world; this.M = M; this.id = M.it.id; this.n = {}; this.ph = []; this.k = M.it.on ? 1 : 0; this.drop = 9; this.fx = [];
    M.body.traverse(o => { this.n[o.name] = o; if (o.name === 'hole_1') this.n.hole = o; if (/^phase_\d$/.test(o.name)) this.ph[+o.name.slice(6)] = o; });
    for (const o of Object.values(this.n)) o.home = { p: o.position.clone(), r: o.rotation.clone(), s: o.scale.clone() };
    this.live = []; for (const k of ['plasma', 'disk', 'hole']) { const o = this.n[k]; if (o) { const m = MATS[k](); o.traverse(x => { if (x.isMesh) { x.material = m; x.castShadow = x.receiveShadow = false; M.glows = M.glows.filter(g => g[0] !== x); } }); this.live.push(m); } }
    const d = MATS.floor(), f = this.glow = new THREE.Mesh(new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), d); this.live.push(d); f.scale.setScalar({ donut: 9, hole: 5.5, maybe: 5, flinger: 0.01 }[this.id] || 5); f.position.y = .025; f.renderOrder = 1; M.root.add(f);
    if (world.q > 0 && this.id !== 'flinger') { this.lamp = new THREE.PointLight({ donut: '#ffb070', maybe: '#9fe0c4', hole: '#ff9a4a' }[this.id], 0, 9, 1.6); this.lamp.position.y = 1.3; M.root.add(this.lamp); }
    M.body.traverse(o => { if (o.isMesh) o.real = o.material; }); this.sync();
  }
  // finished phases are solid, the next one is a drawing until the work is done
  sync() {
    const it = this.M.it; this.holo ||= new THREE.MeshBasicMaterial({ color: '#6fd8cc', wireframe: true, transparent: true, opacity: .16, depthWrite: false });
    this.ph.forEach((g, i) => { if (!g) return; const next = i === it.phase + 1 && it.need > 0; g.visible = i <= it.phase || next; if (g.isHolo !== next) { g.isHolo = next; g.traverse(o => { if (o.isMesh) { o.material = next ? this.holo : o.real; o.castShadow = !next && !o.real.name?.startsWith('glow_') && !o.real.isShaderMaterial; } }); this.M.on = null; } });
  }
  built() { this.sync(); this.drop = 0; this.w.look(this.M.it); }
  at(name) { const o = this.n[name]; return o ? o.getWorldPosition(V(0, 0, 0)) : this.M.root.position.clone().setY(1.2); }
  ignite() { this.flash = 1; this.w.shake = 1; const p = this.at(this.id === 'hole' ? 'hole' : 'core'); for (let i = 0; i < 4; i++) this.w.fx.sparks(p, 24, i % 2 ? '#ffd98a' : '#9fe0c4'); }
  flip(v) { this.kick = 1; this.v = v; } // the quantum one changed its mind
  peeked() { this.kick = 1.6; this.blink = -1.2; }
  fling(n, done) { this.shot = { t: 0, n, done }; }
  frame(dt, t) {
    const M = this.M, it = M.it, n = this.n, w = this.w, on = it.live || (it.on && this.id === 'hole') ? 1 : 0, busy = it.need > 0; this.k = damp(this.k, on, on ? 1.4 : 5, dt); this.flash = Math.max(0, (this.flash || 0) - dt * .55); const k = this.k * (1 + this.flash * 3);
    for (const m of this.live) { m.uniforms.t.value = t; m.uniforms.k.value = k; } if (this.glow) this.glow.material.uniforms.k.value = Math.min(k, 1.8) * ({ maybe: .3, hole: .35 }[this.id] || .7);
    if (this.lamp) this.lamp.intensity = Math.min(k, 2) * (({ hole: 1.6, maybe: 1.5 }[this.id] || 6) + Math.sin(t * 13) * .5); if (this.holo) this.holo.opacity = .13 + Math.sin(t * 3) * .05;
    if (this.drop < 1.1) { this.drop += dt * 1.15; const g = this.ph[it.phase]; if (g) { g.position.y = g.home.p.y + 3.2 * (1 - bounce(Math.min(1, this.drop))); if (!this.thud && this.drop > .36) { this.thud = 1; w.shake = Math.max(w.shake, .55); w.fx.puff(M.root.position, 26); this.w.onLand?.(it); } } } else this.thud = 0;
    if (busy && Math.random() < dt * 5) { const a = Math.random() * 6.3, r = 1.1; w.fx.sparks({ x: M.root.position.x + Math.cos(a) * r, y: .5 + Math.random() * 1.6, z: M.root.position.z + Math.sin(a) * r }, 6); }
    if (this.id === 'donut') { for (let i = 0; i < 8; i++) { const c = n['coil_' + i]; if (c) c.scale.copy(c.home.s).multiplyScalar(1 + this.k * .075 * Math.max(0, Math.sin(t * 6 - i * .785)) ** 4); } if (n.plasma) { n.plasma.visible = this.k > .02; n.plasma.scale.copy(n.plasma.home.s).multiplyScalar(1 + Math.sin(t * 5.3) * .012 * k); } if (on && Math.random() < dt * 9) { const a = Math.random() * 6.3; w.fx.think({ x: M.root.position.x + Math.cos(a) * 1.2, y: 1.3, z: M.root.position.z + Math.sin(a) * 1.2 }, '#ffcf8a'); } }
    if (this.id === 'maybe') {
      this.kick = Math.max(0, (this.kick || 0) - dt * .8); this.sp = damp(this.sp || 0, this.k * (.5 + (this.v || 1) * .7) + this.kick * 9, 4, dt); for (let i = 0; i < 4; i++) { const r = n['ring_' + i]; if (r) { r.rotation.y += dt * this.sp * (i % 2 ? -1 : 1) * (1 + i * .3); r.position.y = r.home.p.y + Math.sin(t * 1.7 + i * 1.3) * .035 * this.k + Math.sin(t * 40 + i) * .02 * this.kick; } }
      this.blink = (this.blink ?? 2) - dt; if (this.blink < -.16 && this.blink > -.5) this.blink = 2 + Math.random() * 4; if (n.eye) n.eye.scale.y = n.eye.home.s.y * (this.blink < -1 ? 1.35 : this.blink < 0 ? .08 : 1); if (this.blink <= -.5) this.blink += 0; if (this.blink < -2.4) this.blink = 1;
      if (n.core) n.core.scale.copy(n.core.home.s).multiplyScalar(1 + (.1 * Math.sin(t * 4) + this.kick * .3) * this.k); if (on && Math.random() < dt * 6) w.fx.cold({ x: M.root.position.x, y: .3, z: M.root.position.z }); if (this.kick > .5) w.fx.think(this.at('core'), pickHex());
    }
    if (this.id === 'flinger' && n.arm) {
      const S = this.shot; let a = on ? Math.sin(t * 1.3) * .012 : 0; if (S) { S.t += dt; const q = S.t; a = q < .55 ? .05 * Math.sin(q / .55 * 1.57) : q < .73 ? .13 - (q - .55) / .18 * 2.25 : -2.12 * Math.exp(-(q - .73) * 2.2) * Math.cos((q - .73) * 3.2); if (q > .69 && !S.gone) { S.gone = 1; w.shake = Math.max(w.shake, .5); w.launch(this.at('tray'), S.n); if (n.tray) n.tray.visible = false; } if (q > 2.7) { this.shot = null; if (n.tray) n.tray.visible = true; w.fx.puff(this.at('tray'), 6); } }
      n.arm.rotation.x = n.arm.home.r.x + a * (this.dir || 1);
    }
    if (this.id === 'hole') {
      const h = w.sim.s.hunger, wild = clamp(1 - h / 25, 0, 1.5) * this.k; if (n.gimbal_0) n.gimbal_0.rotation.x += dt * (.5 + wild * 3) * this.k; if (n.gimbal_1) n.gimbal_1.rotation.y += dt * (.8 + wild * 3) * this.k; this.gulp = Math.max(0, (this.gulp || 0) - dt * 1.2);
      const s = Math.max(.001, this.k) * (1 + Math.sin(t * 2.2) * .03 + Math.sin(this.gulp * 12) * this.gulp * .35), j = wild * .05; for (const x of ['hole', 'disk']) if (n[x]) { n[x].visible = this.k > .02; n[x].scale.copy(n[x].home.s).multiplyScalar(s); n[x].position.x = n[x].home.p.x + Math.sin(t * 23) * j; n[x].position.z = n[x].home.p.z + Math.cos(t * 19) * j; }
      if (on && Math.random() < dt * (8 + wild * 14)) { const a = Math.random() * 6.3, r = 1.8 + Math.random() * 1.6; w.fx.suck({ x: M.root.position.x + Math.cos(a) * r, y: Math.random() * 1.6, z: M.root.position.z + Math.sin(a) * r }, this.at('hole'), 1, ['#ffcf8a', '#9fe0c4', '#ff8a4a'][Math.random() * 3 | 0]); }
      if (n.bowl) n.bowl.rotation.z = n.bowl.home.r.z + (wild > .9 ? Math.sin(t * 17) * .12 : 0);
    }
  }
}
const pickHex = () => ['#9fe0c4', '#f0b13c', '#ff8a6a', '#fff3c9'][Math.random() * 4 | 0];

// Baking trays going round and round the whole place.
export class Orbit {
  constructor(world, scene, tray) {
    this.w = world; this.root = new THREE.Group(); scene.add(this.root); this.parts = []; this.fly = []; this.n = 0; this.suck = 0; tray.updateMatrixWorld(true);
    tray.traverse(o => { if (o.isMesh) { const g = o.geometry.clone().applyMatrix4(o.matrixWorld), m = new THREE.InstancedMesh(g, o.material, 48); m.frustumCulled = false; m.count = 0; this.root.add(m); this.parts.push(m); } }); this.tray = tray; this.m = new THREE.Matrix4(); this.q = new THREE.Quaternion(); this.e = new THREE.Euler(); this.s = V(1, 1, 1);
  }
  spot(i, t) { const L = this.w.sim.L, R = Math.max(L.cols, L.rows) * .5 * (1.62 + (i % 3) * .13) * (1 - this.suck), a = i * 2.39996 + t * .11, y = Math.sin(a + 2.36) * R * .42 + 1 + Math.sin(i * 7.7) * .5; return V(Math.cos(a) * R, y, Math.sin(a) * R); }
  launch(from, n) { const o = this.tray.clone(true); o.scale.setScalar(1.25); this.root.add(o); o.position.copy(from); this.fly.push({ o, from: from.clone(), i: n - 1, t: 0 }); }
  frame(dt, t) {
    const flying = this.fly.length; let c = 0; for (let i = 0; i < Math.max(0, this.w.sim.s.trays - flying); i++) { const p = this.spot(i, t); this.e.set(t * .7 + i, t * .4 + i * 2, i); this.q.setFromEuler(this.e); this.s.setScalar(1.25 * (1 - this.suck)); this.m.compose(p, this.q, this.s); for (const x of this.parts) x.setMatrixAt(c, this.m); c++; if (Math.random() < dt * .05) this.w.fx.sparks(p, 1, '#fff3c9'); }
    for (const x of this.parts) { x.count = c; x.instanceMatrix.needsUpdate = true; }
    for (const f of this.fly) { f.t += dt / 2.3; const k = Math.min(1, f.t), to = this.spot(f.i, t); f.o.position.lerpVectors(f.from, to, 1 - (1 - k) ** 2); f.o.position.y += Math.sin(k * 3.14) * 9; f.o.rotation.set(t * 14 * (1 - k) + t * .7 + f.i, t * .4 + f.i * 2, f.i); this.w.fx.suck(f.o.position, f.o.position, 1, '#ffd98a'); if (k >= 1) { this.root.remove(f.o); f.end = 1; this.w.fx.sparks(to, 12, '#fff3c9'); this.w.onOrbit?.(); } } this.fly = this.fly.filter(f => !f.end);
  }
}
