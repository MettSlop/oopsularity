import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { clone as skClone } from 'three/addons/utils/SkeletonUtils.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ITEMS, crumbForm } from './data.js';
import { Fx } from './fx.js';
import { Face } from './face.js';
import { Huge, Orbit } from './huge.js';
import { Backdrop } from './backdrops.js';
import { box as fridge } from './fridge.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z), clamp = THREE.MathUtils.clamp, damp = THREE.MathUtils.damp;
const CABLES = ['#e4572e', '#f0b13c', '#9fe0c4', '#f6e7c8', '#2f7f7a', '#c69664'];
const ACT = { run: 'run', walk: 'walk', stroll: 'walk', idle: 'idle', unbox: 'work', fix: 'fix', tape: 'tape', douse: 'panic', talk: 'talk', untape: 'fix', build: 'fix', feed: 'work' };

// spin around the part's own axis, on top of however it was posed
const turn = (o, a) => o.name.startsWith('spinY') ? o.rotateY(a) : o.rotateZ(a);

export class World {
  constructor(canvas, sim, quality) {
    this.sim = sim; this.canvas = canvas;
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(30, 1, .5, 200);
    const pm = new THREE.PMREMGenerator(r); this.scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture; this.scene.environmentIntensity = .32;
    this.key = new THREE.DirectionalLight('#ffe2b0', 1.85); this.key.position.set(4, 8, 3); this.key.castShadow = true;
    this.key.shadow.mapSize.set(2048, 2048); this.key.shadow.bias = -.0006; this.key.shadow.normalBias = .02; this.key.shadow.radius = 3;
    this.hemi = new THREE.HemisphereLight('#bfe6dc', '#5b4636', 1.15);
    this.scene.add(this.key, this.key.target, this.hemi);
    this.floorShade = new THREE.Mesh(new THREE.PlaneGeometry(40, 40).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: .42, color: '#0d1416' }));
    this.floorShade.position.y = .012; this.floorShade.receiveShadow = true; this.scene.add(this.floorShade);
    this.fx = new Fx(this.scene); this.loader = new GLTFLoader(); this.cache = {}; this.mats = {};
    this.items = new Map(); this.actors = new Map(); this.cables = new Map(); this.spots = new Map(); this.anchors = new Set();
    this.view = { yaw: Math.PI / 4, pitch: .72, dist: 14, x: 0, z: 0, y: .4 }; this.want = { ...this.view }; this.shake = 0; this.ray = new THREE.Raycaster();
    this.dead = new THREE.MeshStandardMaterial({ color: '#23262b', roughness: .5 });
    this.boxMat = new THREE.MeshStandardMaterial({ color: '#c69664', roughness: .9 }); this.tapeMat = new THREE.MeshStandardMaterial({ color: '#b9c0c4', roughness: .35, metalness: .35 });
    this.pulse = new THREE.InstancedMesh(new THREE.SphereGeometry(.045, 8, 6), new THREE.MeshBasicMaterial({ color: '#fff0b8' }), 160); this.pulse.frustumCulled = false; this.pulse.count = 0; this.scene.add(this.pulse);
    this.grid = this.makeGrid(); this.scene.add(this.grid);
    this.setQuality(quality); this.resize(); addEventListener('resize', () => this.resize());
  }
  setQuality(q) {
    this.q = q; const dpr = Math.min(devicePixelRatio || 1, [1.1, 1.6, 2][q]); this.r.setPixelRatio(dpr); this.key.shadow.mapSize.setScalar([1024, 2048, 2048][q]); this.key.shadow.map?.dispose(); this.key.shadow.map = null;
    if (q > 0) {
      const rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 });
      this.comp = new EffectComposer(this.r, rt); this.comp.addPass(new RenderPass(this.scene, this.cam)); this.comp.addPass(this.bloom = new UnrealBloomPass(new THREE.Vector2(4, 4), .34, .5, .96)); this.glare(); this.comp.addPass(new OutputPass());
    } else this.comp = null;
    this.resize();
  }
  resize() {
    const w = innerWidth, h = innerHeight; if (!w || !h) return; this.r.setSize(w, h, false); this.comp?.setPixelRatio(this.r.getPixelRatio()); this.comp?.setSize(w, h);
    this.cam.aspect = w / h; this.cam.fov = w < h ? 34 : 28; this.cam.updateProjectionMatrix(); this.fx.px(h * this.r.getPixelRatio(), this.cam.fov); this.w = w; this.h = h;
  }
  async glb(path) {
    return this.cache[path] ||= this.loader.loadAsync(path).then(g => {
      g.scene.traverse(o => { if (o.isMesh) { const n = o.material.name || ''; if (n.startsWith('glow_')) { const c = o.material.color.clone(), e = o.material.emissive; o.material = new THREE.MeshBasicMaterial({ color: (e && e.r + e.g + e.b > .05 ? e.clone() : c), name: n }); o.material.color.multiplyScalar(path.includes('/env/') ? .9 : 1.25); }
        else if (!o.material.map && !o.isSkinnedMesh && path.includes('/items/')) { if (n === 'glass') { o.material.depthWrite = false; o.material.transparent = true; } o.material = this.mats[n] ||= o.material; } } });
      return g;
    });
  }
  // ---- the room ------------------------------------------------------------------------------
  async enter(place) {
    const L = this.sim.L, g = await this.glb(`assets/env/${place}.glb`);
    if (this.room) this.scene.remove(this.room);
    this.room = g.scene; this.spins = []; this.flick = [];
    this.room.traverse(o => {
      if (o.name === 'glow_cities') this.city = o.geometry; if (/^spinY?_/.test(o.name)) this.spins.push(o); if (o.name.startsWith('flicker_')) this.flick.push(o);
      if (o.isMesh && o.material.map && !o.material.isMeshBasicMaterial) { const m = o.material.map; m.anisotropy = 4; o.material = new THREE.MeshBasicMaterial({ map: m, name: o.material.name, side: o.material.side, transparent: o.material.transparent, opacity: o.material.opacity }); }
    });
    this.scene.add(this.room);
    document.body.dataset.place = place; document.querySelector('meta[name=theme-color]')?.setAttribute('content', getComputedStyle(document.body).getPropertyValue('--night').trim() || L.sky);
    this.scene.background = new THREE.Color(L.sky); this.key.color.set(L.key); this.key.intensity = L.keyI ?? 1.85; this.airy = ['laundry', 'pool', 'lab'].includes(place); this.glare(); { const [o, c] = { alley: [.55, '#0a0626'], laundry: [.36, '#5a2a55'], pool: [.42, '#0d3f7a'], ferry: [.52, '#35124f'], lab: [.24, '#1b2f66'], moon: [.8, '#050507'] }[place], m = this.floorShade.material; m.opacity = o; m.color.set(c); } this.hemi.color.set(L.fill); this.hemi.groundColor.set(L.ground ?? '#5b4636'); this.hemi.intensity = L.fillI ?? 1.15;
    this.scene.fog = null;
    if (this.stars) { this.scene.remove(this.stars); this.stars = null; }
    if (place === 'moon') this.makeStars(); if (this.sea) { this.scene.remove(this.sea); this.sea = null; } if (L.sea) this.makeSea(L); this.back?.dispose(); this.back = new Backdrop(this, place, L, new THREE.Box3().setFromObject(this.room)); this.fill(place === 'pool' && L);
    const s = Math.max(L.cols, L.rows) * .72 + 1.5, c = this.key.shadow.camera; c.left = c.bottom = -s; c.right = c.top = s; c.near = 1; c.far = 40; c.updateProjectionMatrix(); this.key.position.set(...(L.keyPos || [5, 10, 3.75])).setLength(16.5);
    const span = Math.max(L.cols, L.rows), fit = this.w < this.h ? span * 2.35 / Math.max(.5, this.cam.aspect * 1.25) : span * 2.15;
    this.maxD = fit * 1.25; Object.assign(this.want, { yaw: Math.PI / 4, pitch: .74, dist: fit, x: 0, z: 0 }); this.view.dist = fit * 1.5; this.view.yaw = .3; this.view.x = this.view.z = 0;
    for (const m of this.items.values()) this.scene.remove(m.root); this.items.clear();
    for (const m of this.cables.values()) this.scene.remove(m.mesh); this.cables.clear();
    for (const m of this.spots.values()) this.scene.remove(m); this.spots.clear();
    this.grid.visible = false; this.layGrid();
    await this.setCrumb(crumbForm(place, this.sim.s.stage));
    for (const it of this.sim.s.items) await this.addItem(it, true);
    await this.setOrbit(); this.syncCables();
  }
  async setOrbit() { if (this.orbit || !this.sim.unlocked('flinger')) return; const g = await this.glb('assets/items/tray.glb').catch(() => null); if (g) this.orbit ||= new Orbit(this, this.scene, g.scene); }
  async launch(from, n) { await this.setOrbit(); this.orbit?.launch(from, n); }
  // the hole helps itself
  eat(uid, hole) { const M = this.items.get(uid), H = this.items.get(hole)?.huge; if (!M || !H) return this.removeItem(uid); this.items.delete(uid); this.syncCables(); (this.eaten ||= []).push({ M, H, t: 0, from: M.root.position.clone() }); }
  makeStars() {
    const n = 900, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) { const v = V(Math.random() - .5, Math.random() - .5, Math.random() - .5).normalize().multiplyScalar(90); v.toArray(a, i * 3); }
    this.stars = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(a, 3)), new THREE.PointsMaterial({ color: '#f6e7c8', size: 1.7, sizeAttenuation: false, transparent: true, opacity: .8 })); this.scene.add(this.stars);
  }
  // the harbour: slow swell, lines of foam, and it fades into the evening
  makeSea(L) {
    const m = new THREE.ShaderMaterial({
      uniforms: { t: { value: 0 }, go: { value: 0 }, sun: { value: new THREE.Color(L.sea?.sun || '#ffb35c') }, deep: { value: new THREE.Color(L.sea?.deep || '#12505a') }, lit: { value: new THREE.Color(L.sea?.lit || '#2f8f8c') }, foam: { value: new THREE.Color('#f3ead2') }, sky: { value: new THREE.Color(L.sky) }, half_: { value: new THREE.Vector2(L.cols / 2 + .35, L.rows / 2 + .35) } },
      vertexShader: 'varying vec3 w; uniform float t; void main(){ vec4 p=modelMatrix*vec4(position,1.); p.y+=sin(p.x*.55+t*.9)*.09+sin(p.z*.7-t*.7)*.08; w=p.xyz; gl_Position=projectionMatrix*viewMatrix*p; }',
      fragmentShader: `varying vec3 w; uniform float t, go; uniform vec3 deep, lit, foam, sky, sun; uniform vec2 half_;
        float vh(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); } float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(vh(i),vh(i+vec2(1,0)),f.x),mix(vh(i+vec2(0,1)),vh(i+vec2(1,1)),f.x),f.y); }
        void main(){ vec2 p=w.xz; p.x-=go*2.6; p+=vec2(sin(p.y*.9+t*.5),cos(p.x*.8-t*.4))*.35; float a=sin(p.x*1.3+t*.8)+sin(p.y*1.7-t*.6)+sin((p.x+p.y)*.9+t*.45); vec3 c=mix(deep,lit,smoothstep(-2.,2.6,a));
        float l=smoothstep(.93,.99,sin(a*2.1+p.x*.35)*.5+.5)*smoothstep(.6,2.2,a); c=mix(c,foam,l*.55); vec2 d=max(abs(w.xz)-half_,0.); float e=length(d); c=mix(c,foam,smoothstep(.75,.35,e+sin(w.x*1.5+w.z*1.3+t*1.1)*.11+sin(w.x*3.7-w.z*3.1-t*.8)*.05)*.8);
        float x=(w.x-w.z)*.7071, z=(w.x+w.z)*.7071, gl=vn(vec2(x*.9+t*.25,z*4.6-t*.7+vn(vec2(x*.5,t*.3))*2.))*.65+vn(vec2(x*2.3-t*.4,z*8.+t))*.35; c+=sun*exp(-pow((x+3.)/(5.+.12*abs(z-20.)),2.))*(.2+.95*smoothstep(.6,.7,gl)); c=mix(c,sky,smoothstep(16.,46.,length(w.xz))*.85); gl_FragColor=vec4(c,1.);
#include <colorspace_fragment>
        }` });
    this.sea = new THREE.Mesh(new THREE.PlaneGeometry(120, 120, 90, 90).rotateX(-Math.PI / 2), m); this.sea.position.y = L.seaY ?? -1.25; this.sea.frustumCulled = false; this.scene.add(this.sea);
  }
  // where everything is white, only lamps may glow
  glare() { if (this.bloom) { this.bloom.threshold = this.airy ? 1.12 : .96; this.bloom.strength = this.airy ? .26 : .34; } }
  // water in the pool: a block of it, as high as the tap was left on
  fill(L) {
    if (this.wet) { this.wet.removeFromParent(); this.wet = null; } if (!L) return; this.pour = this.sim.water;
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, k: { value: 0 }, s: { value: new THREE.Vector2(L.cols, L.rows) } },
      vertexShader: 'varying vec3 w, n; uniform float t; void main(){ vec4 p=modelMatrix*vec4(position,1.); if(position.y>.5) p.y+=sin(p.x*1.4+t*1.7)*.022+sin(p.z*1.8-t*1.3)*.022; w=p.xyz; n=normal; gl_Position=projectionMatrix*viewMatrix*p; }',
      fragmentShader: `varying vec3 w, n; uniform float t, k; uniform vec2 s;
        void main(){ vec3 c=vec3(.05,.45,.8); float a=.5; if(n.y>.5){ vec2 p=w.xz*1.5; for(int i=0;i<3;i++) p+=vec2(sin(p.y*1.3+t*.7+float(i)),cos(p.x*1.2-t*.6))*.42; float l=pow(1.-abs(sin(p.x)*sin(p.y)),9.); vec2 d=s*.5-abs(w.xz); float e=min(d.x,d.y); c=mix(vec3(.08,.55,.85),vec3(.75,.95,1.),l*.75+smoothstep(.16,.02,e+sin(w.x*6.+w.z*5.+t*2.)*.025)*.8); a=.34+.16*k+l*.3; } else a=.42+.25*smoothstep(1.,0.,w.y); gl_FragColor=vec4(c,a);
#include <colorspace_fragment>
        }` });
    this.wet = new THREE.Mesh(new THREE.BoxGeometry(L.cols, 1, L.rows, 28, 1, 24).translate(0, .5, 0), m); this.wet.renderOrder = 3; this.wet.visible = false; this.lvl = this.pour; this.scene.add(this.wet);
  }
  makeGrid() { const g = new THREE.InstancedMesh(new THREE.PlaneGeometry(.9, .9).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ transparent: true, opacity: .5, depthWrite: false }), 200); g.renderOrder = 2; g.visible = false; g.frustumCulled = false; return g; }
  // coloured floor while building: warm where it is hot, cool where it is cold, dark where taken
  layGrid(skip) {
    const L = this.sim.L, occ = this.sim.occupied(skip), m = new THREE.Matrix4(), c = new THREE.Color(); let i = 0;
    for (let x = 0; x < L.cols; x++) for (let z = 0; z < L.rows; z++) {
      if (occ.has(x + ',' + z)) continue; const p = this.sim.cellXZ(x, z), t = this.sim.heatAt(p); m.makeTranslation(p.x, .03, p.z);
      c.set('#2f9f95').lerp(new THREE.Color('#e4572e'), clamp((t - 18) / 55, 0, 1)); this.grid.setMatrixAt(i, m); this.grid.setColorAt(i++, c);
    }
    this.grid.count = i; this.grid.instanceMatrix.needsUpdate = true; if (this.grid.instanceColor) this.grid.instanceColor.needsUpdate = true;
  }
  async setCrumb(form) {
    const g = await this.glb(`assets/chars/crumb${form}.glb`); if (this.crumb) this.scene.remove(this.crumb.root);
    const root = new THREE.Group(), body = g.scene.clone(true); root.add(body); const p = this.sim.crumbPos; root.position.set(p.x, 0, p.z); root.rotation.y = Math.PI / 4;
    let face, spins = [], screen, arms = [], toast = []; body.traverse(o => { if (/^arm_[LR]$/.test(o.name)) arms.push([o, o.rotation.z]); if (/^toast_\d$/.test(o.name)) toast.push([o, o.position.y]);
      if (/^spinY?_/.test(o.name)) spins.push(o);
      if (o.isMesh) { o.castShadow = o.receiveShadow = true; if (o.material.name === 'screen' || o.name === 'screen') screen = o; }
    });
    const box = new THREE.Box3().setFromObject(body); const h = box.max.y;
    face = new Face(this.chars?.[`crumb${form}`]?.aspect || 1.1); face.level = this.sim.s.brain;
    const tex = new THREE.CanvasTexture(face.c); tex.colorSpace = THREE.SRGBColorSpace; tex.flipY = false;
    if (screen) { screen.material = new THREE.MeshBasicMaterial({ map: tex }); screen.material.color.setScalar(1.12); screen.castShadow = false; }
    if (form < 3) { const s = form === 1 ? 1.75 : 1.5; const crate = new THREE.Mesh(new THREE.BoxGeometry(1.15, .5, .95), this.boxMat); crate.position.y = .25; crate.castShadow = crate.receiveShadow = true; root.add(crate); body.position.y = .5; body.scale.setScalar(s); }
    this.crumb = { arms, toast, root, body, face, tex, spins, form, h: form < 3 ? .5 + h * (form === 1 ? 1.75 : 1.5) : h, base: body.position.y, bump: 0 }; root.userData.crumb = true; this.scene.add(root); await this.setHat(fridge.hat);
  }
  // it got cleverer: a wave of light, and every machine jumps when it gets there
  awake() {
    const p = this.crumb.root.position; this.shake = .6; this.fx.wave({ x: p.x, y: .5, z: p.z }); setTimeout(() => this.fx.wave({ x: p.x, y: 1, z: p.z }, '#f0b13c'), 180);
    for (const M of this.items.values()) setTimeout(() => { if (!M.root.parent) return; M.bump = 1; this.fx.sparks({ x: M.root.position.x, y: M.h || .8, z: M.root.position.z }, 7, '#9fe0c4'); }, M.root.position.distanceTo(p) * 105);
  }
  // Thoughts going round its head, more of them with every brain. In the beginning it's just a fly.
  thoughts(dt, t) {
    const C = this.crumb, b = this.sim.s.brain, H = this.halo ||= (() => { const m = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 0), new THREE.MeshBasicMaterial(), 40); m.frustumCulled = false; const c = ['#9fe0c4', '#f0b13c', '#f6e7c8', '#ff9a6a']; for (let i = 0; i < 40; i++) m.setColorAt(i, new THREE.Color(c[i % 4]).multiplyScalar(.95)); this.scene.add(m); return m; })();
    const n = b < 3 ? 1 : [1, 2, 4, 6, 9, 13, 18, 25, 34, 40][b - 3], m = this.hm ||= new THREE.Matrix4(), p = C.root.position, r = C.r ||= (s => Math.max(s.x, s.z) * .5 + .22)(new THREE.Box3().setFromObject(C.body).getSize(V(0, 0, 0))), y = C.h * .62; this.ha = (this.ha || 0) + dt * (.5 + b * .13) * (this.finale ? 5 : 1); if (H.fly !== b < 3) { H.fly = b < 3; H.setColorAt(0, new THREE.Color(H.fly ? '#1c1620' : '#9fe0c4')); H.instanceColor.needsUpdate = true; }
    for (let i = 0; i < n; i++) {
      if (b < 3) { const a = t * 2.7 + Math.sin(t * 5.1), e = r * (.75 + .3 * Math.sin(t * 3.3)); m.makeScale(.035, .028, .035).setPosition(p.x + Math.cos(a) * e, C.h + .12 + Math.sin(t * 7.7) * .1, p.z + Math.sin(a) * e); }
      else { const k = i % 3, a = this.ha * (1 + k * .22) * (k === 1 ? -1 : 1) + Math.floor(i / 3) * 6.283 / Math.ceil((n - k) / 3), tilt = [.35, -.5, 1.05][k], R = r * (1 + k * .13), s = (.026 + .009 * Math.sin(t * 3 + i * 2)) * (1 + b * .03), x = Math.cos(a) * R, z = Math.sin(a) * R; m.makeScale(s, s, s).setPosition(p.x + x * Math.cos(tilt), y + x * Math.sin(tilt) * .75, p.z + z); }
      H.setMatrixAt(i, m);
    }
    H.count = n; H.instanceMatrix.needsUpdate = true;
  }
  // null means: whatever suits the place
  async setHat(id) {
    const C = this.crumb, want = id ?? (this.sim.s.place === 'ferry' ? 'captain' : ''); if (!C) return; C.hat?.removeFromParent(); C.hat = null; C.toast.forEach(([o]) => { o.visible = !want; }); if (!want) return; const g = await this.glb(`assets/items/hat_${want}.glb`).catch(() => null); if (!g || this.crumb !== C) return; C.hat?.removeFromParent();
    const h = C.hat = g.scene.clone(true), S = { 1: [.0, .62], 2: [0, .7], 3: [0, .75], 4: [0, .8], 5: [0, .9], 6: [0, 1] }; h.traverse(o => { if (o.isMesh) o.castShadow = true; });
    // find the top of its head by looking down on it from above
    C.root.updateMatrixWorld(true); C.sz ||= new THREE.Box3().setFromObject(C.body).getSize(V(0, 0, 0)); const c = C.root.position, ray = new THREE.Raycaster(V(c.x, 9, c.z), V(0, -1, 0)), hit = ray.intersectObject(C.body, true).find(x => !x.object.name.startsWith('toast')), k = this.chars?.[`crumb${C.form}`]?.hat, y = hit ? hit.point.y : C.h;
    const s = Math.min(C.sz.x, C.sz.z) * (k?.[1] ?? S[C.form]?.[1] ?? .8); h.position.copy(C.body.worldToLocal(V(c.x + (k?.[0] || 0), y, c.z))); h.scale.setScalar(s / C.body.scale.x); C.body.add(h); C.hatY = h.position.y; C.bump = 1;
  }
  // ---- machines ---------------------------------------------------------------------------------
  async addItem(it, old) {
    if (this.items.has(it.uid)) return; const I = ITEMS[it.id], root = new THREE.Group(); root.userData.uid = it.uid; const M = { root, it, spins: [], glows: [], t: old ? 9 : 0, bump: 0, tape: 0 }; this.items.set(it.uid, M); this.scene.add(root);
    const bw = I.w * .72, bd = I.d * .72; M.box = new THREE.Mesh(new THREE.BoxGeometry(bw, .62, bd), this.boxMat); M.box.position.y = .31; M.box.castShadow = M.box.receiveShadow = true; const st = new THREE.Mesh(new THREE.BoxGeometry(bw * 1.01, .01, .1), this.tapeMat); st.position.y = .312; M.box.add(st); root.add(M.box);
    // an invisible block that is easy to hit with a thumb
    M.hit = new THREE.Mesh(new THREE.BoxGeometry(I.w * .95, 1, I.d * .95), new THREE.MeshBasicMaterial({ visible: false })); M.hit.position.y = .5; root.add(M.hit);
    this.placeItem(it); if (!old) { root.position.y = 5; M.vy = 0; } else M.box.visible = it.state === 'box';
    const g = await this.glb(`assets/items/${it.id}.glb`); const b = M.body = g.scene.clone(true);
    b.traverse(o => {
      if (/^spinY?_/.test(o.name)) M.spins.push(o); if (o.name === 'plug') M.plug = o; if (o.name === 'smoke') M.smoke = o;
      if (o.isMesh) { o.receiveShadow = true; const gl = o.material.name?.startsWith('glow_'); o.castShadow = !gl && o.material.name !== 'glass'; if (gl) { M.glows.push([o, o.material]); } }
    });
    const h = new THREE.Box3().setFromObject(b).max.y; M.h = h; M.hit.scale.y = h; M.hit.position.y = h / 2;
    b.visible = it.state !== 'box'; root.add(b); if (I.k === 'mega') M.huge = new Huge(this, M); this.look(it); this.syncCables(); if (it.up) this.dressItem(it);
  }
  // googly eyes on whatever side faces us, racing stripes behind them
  async dressItem(it) {
    const M = this.items.get(it.uid); if (!M?.body) return; M.extra?.forEach(o => o.removeFromParent()); M.extra = []; M.pupils = []; if (!it.up || ITEMS[it.id].k === 'mega') return;
    const eyes = await this.glb('assets/items/up_eyes.glb').catch(() => null), stripes = it.up > 1 && await this.glb('assets/items/up_stripes.glb').catch(() => null); if (!eyes || this.items.get(it.uid) !== M) return; M.extra.forEach(o => o.removeFromParent()); M.extra = [];
    const I = ITEMS[it.id], a = Math.PI / 4 + it.rot * Math.PI / 2, dir = V(Math.sin(a), 0, Math.cos(a)), side = V(dir.z, 0, -dir.x), y0 = M.root.position.y, sc = M.root.scale.clone(), w = Math.min(I.w, I.d); M.root.position.y = 0; M.root.scale.set(1, 1, 1); M.root.updateMatrixWorld(true);
    const wd = V(Math.SQRT1_2, 0, Math.SQRT1_2), ws = V(Math.SQRT1_2, 0, -Math.SQRT1_2), c = M.root.position, ray = new THREE.Raycaster(); let best = null;
    for (const f of [.86, .78, .7, .62, .54, .46]) for (const q of [0, -.1, .1]) { // two eyes need two spots that are about as far out
      const at = o => { ray.set(V(c.x, M.h * f, c.z).addScaledVector(ws, q + o).addScaledVector(wd, 3), wd.clone().negate()); const h = ray.intersectObject(M.body, true).find(x => x.object.visible); return h ? 3 - h.distance : -9; }, m = at(0), l = at(-.11 * w), r = at(.11 * w), d = Math.max(m, l, r); if (d < -1) continue;
      const score = d * .7 + f * .8 - Math.abs(l - r) * 2.5 - Math.abs(m - (l + r) / 2) * 1.5 - Math.abs(q); if (!best || score > best.score) best = { score, d, y: M.h * f, q };
    }
    M.root.position.y = y0; M.root.scale.copy(sc); if (!best) best = { d: w * .4, y: M.h * .8, q: 0 }; const put = (g, k, back = 0) => { const o = g.scene.clone(true); o.position.set(0, best.y, 0).addScaledVector(dir, best.d - back).addScaledVector(side, best.q); o.rotation.y = a; o.scale.setScalar(k); o.traverse(x => { if (x.isMesh) x.castShadow = true; if (x.name.startsWith('pupil')) M.pupils.push([x, x.position.clone(), 0, 0]); }); M.root.add(o); M.extra.push(o); return o; };
    put(eyes, Math.min(1.5, .85 + (w - 1) * .5 + (I.w * I.d > 3 ? .2 : 0)), .02); if (stripes) { const o = stripes.scene.clone(true); o.position.y = M.h; o.rotation.y = a; o.scale.setScalar(Math.max(.8, w * .9)); o.traverse(x => { if (x.isMesh) x.castShadow = true; }); M.root.add(o); M.extra.push(o); }
  }
  placeItem(it) { const M = this.items.get(it.uid), p = this.sim.pos(it); M.root.position.set(p.x, M.root.position.y, p.z); M.root.rotation.y = -it.rot * Math.PI / 2; if (it.up && M.body) this.dressItem(it); }
  look(it) {
    const M = this.items.get(it.uid); if (!M?.body) return; M.box.visible = it.state === 'box'; M.body.visible = it.state !== 'box';
    M.huge?.sync(); if (M.on !== it.live) { M.on = it.live; for (const [o, m] of M.glows) if (o.material !== M.huge?.holo) o.material = it.live ? m : this.dead; }
    while (M.tape < it.tape && M.tape < 5) { const I = ITEMS[it.id], k = M.tape++, h = M.h, b = new THREE.Mesh(new THREE.BoxGeometry(I.w * .86, .085, I.d * .86), this.tapeMat); b.position.y = h * (.28 + (k * .37 % .55)); b.rotation.set(((k * 7) % 5 - 2) * .07, 0, ((k * 5) % 7 - 3) * .07); b.name = 'tape'; b.castShadow = true; M.root.add(b); }
    if (M.tape > it.tape) { M.tape = it.tape; M.root.children.filter(c => c.name === 'tape').slice(it.tape).forEach(c => M.root.remove(c)); }
  }
  removeItem(uid) { const M = this.items.get(uid); if (M) { this.scene.remove(M.root); this.items.delete(uid); this.syncCables(); } }
  top(uid) { const M = this.items.get(uid); return V(M.root.position.x, M.root.position.y + (M.it.state === 'box' ? .8 : (M.h || 1)) + .1, M.root.position.z); }
  // ---- cables --------------------------------------------------------------------------------------
  plugPos(uid) { const M = this.items.get(uid); if (M?.plug) { const y = M.root.position.y; M.root.position.y = 0; M.root.scale.set(1, 1, 1); M.root.updateMatrixWorld(true); const p = M.plug.getWorldPosition(V(0, 0, 0)); M.root.position.y = y; return p; } const p = this.sim.pos(this.sim.item(uid)); return V(p.x, .15, p.z - .35); }
  srcPos(id) { if (typeof id === 'string') { const o = this.sim.srcOf(id); return V(o.x, o.y, o.z); } return this.plugPos(id); }
  curve(a, b, seed) {
    const rnd = i => { const s = Math.sin(seed * 91.7 + i * 47.3) * 43758.5; return s - Math.floor(s) - .5; }, d = Math.hypot(a.x - b.x, a.z - b.z), n = Math.max(2, Math.round(d * 1.1)), pts = [a.clone()];
    const nx = -(b.z - a.z) / (d + .01), nz = (b.x - a.x) / (d + .01);
    pts.push(V(a.x + rnd(9) * .2, .035, a.z + .12)); for (let i = 1; i < n; i++) { const k = i / n, w = rnd(i) * Math.min(.75, d * .22); pts.push(V(a.x + (b.x - a.x) * k + nx * w, .035, a.z + (b.z - a.z) * k + nz * w)); }
    if (b.y > .3) pts.push(V(b.x + (a.x - b.x) / (d + .1) * .22, .06, b.z + (a.z - b.z) / (d + .1) * .22)); pts.push(b.clone()); return new THREE.CatmullRomCurve3(pts, false, 'catmullrom', .5);
  }
  syncCables() {
    const s = this.sim.s; for (const [uid, c] of this.cables) { const it = this.sim.item(uid); if (!it || it.feed !== c.feed || c.key !== this.cableKey(it)) { this.scene.remove(c.mesh); c.mesh.geometry.dispose(); this.cables.delete(uid); } }
    for (const it of s.items) if (it.feed != null && !this.cables.has(it.uid) && this.items.has(it.uid)) {
      const src = this.srcPos(it.feed); if (!src) continue; const curve = this.curve(this.plugPos(it.uid), src, it.uid), mesh = new THREE.Mesh(new THREE.TubeGeometry(curve, 34, .03, 6), new THREE.MeshStandardMaterial({ color: CABLES[it.uid % CABLES.length], roughness: .55 })); mesh.castShadow = true; mesh.receiveShadow = true;
      this.scene.add(mesh); this.cables.set(it.uid, { mesh, curve, feed: it.feed, key: this.cableKey(it), len: curve.getLength() });
    }
  }
  cableKey(it) { const f = it.feed, o = typeof f === 'number' && this.sim.item(f), M = this.items.get(it.uid), N = o && this.items.get(o.uid); return [it.c, it.r, it.rot, M?.plug ? 1 : 0, o ? [o.c, o.r, o.rot, N?.plug ? 1 : 0].join() : f].join('/'); }
  dragCable(uid, to, ok) { if (this.drag) { this.scene.remove(this.drag); this.drag.geometry.dispose(); this.drag = null; } if (!to) return; this.dragMat ||= new THREE.MeshBasicMaterial(); this.dragMat.color.set(ok ? '#9fe0c4' : '#f0b13c'); this.drag = new THREE.Mesh(new THREE.TubeGeometry(this.curve(this.plugPos(uid), to, 3), 24, .035, 6), this.dragMat); this.scene.add(this.drag); }
  // ---- placing --------------------------------------------------------------------------------------
  async showGhost(id) {
    const g = await this.glb(`assets/items/${id}.glb`); this.hideGhost(); const o = this.ghost = new THREE.Group(), b = g.scene.clone(true);
    this.gMat = new THREE.MeshStandardMaterial({ color: '#9fe0c4', transparent: true, opacity: .62, emissive: '#2f7f7a', emissiveIntensity: .5 }); b.traverse(m => { if (m.isMesh) m.material = this.gMat; }); o.add(b);
    const I = ITEMS[id]; if (I.cool) { const ring = new THREE.Mesh(new THREE.RingGeometry(I.r - .06, I.r, 48).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#9fe0c4', transparent: true, opacity: .8, depthWrite: false })); ring.position.y = .05; o.add(ring); }
    this.scene.add(o); this.grid.visible = true; return o;
  }
  setGhost(id, c, r, rot, ok) { if (!this.ghost) return; const [w, d] = this.sim.size({ id, rot }), p = this.sim.cellXZ(c, r, w, d); this.ghost.position.set(p.x, .04, p.z); this.ghost.rotation.y = -rot * Math.PI / 2; this.gMat.color.set(ok ? '#9fe0c4' : '#e4572e'); this.gMat.emissive.set(ok ? '#2f7f7a' : '#7a1f0c'); }
  hideGhost() { if (this.ghost) this.scene.remove(this.ghost); this.ghost = null; this.grid.visible = false; }
  // ---- problems on the floor ---------------------------------------------------------------------------
  addSpot(n) { const col = { puddle: '#5fb0ae', goo: '#93a33c', foam: '#f3f1e6', dust: '#9b8b76' }[n.look], g = new THREE.Group(); for (let i = 0; i < 9; i++) { const r = .14 + Math.random() * .2, m = new THREE.Mesh(this.blob ||= new THREE.SphereGeometry(1, 14, 10), new THREE.MeshStandardMaterial({ color: col, roughness: n.look === 'puddle' || n.look === 'goo' ? .08 : .95 })); m.position.set((Math.random() - .5) * .75, n.look === 'puddle' ? 0 : r * .3, (Math.random() - .5) * .75); m.scale.set(r * 1.3, n.look === 'puddle' ? .035 : r * (n.look === 'foam' ? .95 : .5), r * 1.3); m.receiveShadow = true; m.castShadow = n.look !== 'puddle'; g.add(m); } g.position.set(n.x, 0, n.z); g.userData.inc = n.id; this.spots.set(n.id, g); this.scene.add(g); }
  removeSpot(id) { const g = this.spots.get(id); if (g) { this.scene.remove(g); this.spots.delete(id); } }
  // ---- animals -----------------------------------------------------------------------------------------
  async addActor(id) {
    if (this.actors.has(id)) return; const A = { id, clip: '', act: {} }; this.actors.set(id, A); const g = await this.glb(`assets/chars/${id}.glb`);
    A.root = new THREE.Group(); A.body = skClone(g.scene); A.root.add(A.body); A.mix = new THREE.AnimationMixer(A.body); A.nodes = {};
    A.body.traverse(o => { A.nodes[o.name] = o; if (o.isMesh) { o.castShadow = o.receiveShadow = true; o.frustumCulled = false; } }); for (const c of g.animations) A.act[c.name] = A.mix.clipAction(c);
    A.root.userData.actor = id; this.scene.add(A.root); if (id === 'raccoon') this.dress(this.outfit || 'hoodie'); this.play(A, 'idle');
  }
  dress(o) { this.outfit = o; const A = this.actors.get('raccoon'); if (!A?.nodes) return; for (const n in A.nodes) if (n.startsWith('outfit_') && A.nodes[n].name.startsWith('outfit_')) A.nodes[n].visible = n.startsWith('outfit_' + o); }
  prop(p) { const A = this.actors.get('raccoon'); if (!A?.nodes) return; for (const n in A.nodes) if (n.startsWith('prop_')) A.nodes[n].visible = n.startsWith('prop_' + p); }
  play(A, name, speed = 1) { if (!A.act[name]) name = A.act.work && name !== 'idle' ? 'work' : 'idle'; const a = A.act[name]; if (!a) return; a.timeScale = speed; if (A.clip === name) return; a.reset().setEffectiveWeight(1); if (name === 'playdead' || name === 'honk') { a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; } a.play(); if (A.act[A.clip]) a.crossFadeFrom(A.act[A.clip], .14, false); A.clip = name; }
  emote(id, clip, secs) { const A = this.actors.get(id); if (A) { A.emo = clip; A.emoT = secs; } }
  // ---- looking and touching --------------------------------------------------------------------------------
  ndc(x, y) { return new THREE.Vector2(x / this.w * 2 - 1, 1 - y / this.h * 2); }
  floor(x, y) { this.ray.setFromCamera(this.ndc(x, y), this.cam); const o = this.ray.ray, k = -o.origin.y / o.direction.y; return k > 0 ? o.origin.clone().addScaledVector(o.direction, k) : null; }
  pickAt(x, y) {
    this.ray.setFromCamera(this.ndc(x, y), this.cam); const list = [...[...this.items.values()].map(m => m.hit), ...this.spots.values()]; if (this.crumb) list.push(this.crumb.root); for (const a of this.actors.values()) if (a.root) { a.hit ||= (() => { const m = new THREE.Mesh(new THREE.BoxGeometry(.8, 1.1, .8), new THREE.MeshBasicMaterial({ visible: false })); m.position.y = .55; a.root.add(m); return m; })(); list.push(a.hit); }
    for (const h of this.ray.intersectObjects(list, true)) { let o = h.object; while (o) { const u = o.userData; if (u.uid || u.crumb || u.inc || u.actor) return u; o = o.parent; } } return null;
  }
  screen(p) { const v = p.clone().project(this.cam); return { x: (v.x + 1) / 2 * this.w, y: (1 - v.y) / 2 * this.h }; }
  pan(dx, dy) { const k = this.want.dist * Math.tan(this.cam.fov * Math.PI / 360) * 2 / this.h, s = Math.sin(this.want.yaw), c = Math.cos(this.want.yaw), fy = dy * k / Math.sin(this.want.pitch), L = this.sim.L; this.want.x = clamp(this.want.x - (c * dx * k) - s * fy, -L.cols / 2, L.cols / 2); this.want.z = clamp(this.want.z + (s * dx * k) - c * fy, -L.rows / 2, L.rows / 2); }
  zoom(f) { this.want.dist = clamp(this.want.dist * f, 6, this.maxD); }
  turn(a) { this.want.yaw = clamp(this.want.yaw + a, .1, 1.47); }
  focus(p, d) { this.want.x = p.x; this.want.z = p.z; if (d) this.want.dist = d; }
  // ---- every frame ---------------------------------------------------------------------------------------------
  frame(dt, t) {
    const sim = this.sim, v = this.view, w = this.want, fx = this.fx; for (const k of ['yaw', 'pitch', 'dist', 'x', 'z']) v[k] = damp(v[k], w[k], 7, dt);
    this.shake = Math.max(0, this.shake - dt * 1.6); const sh = this.shake ** 2 * .35, cp = Math.cos(v.pitch);
    this.cam.position.set(v.x + Math.sin(v.yaw) * cp * v.dist + Math.sin(t * 61) * sh, v.y + Math.sin(v.pitch) * v.dist + Math.sin(t * 47) * sh, v.z + Math.cos(v.yaw) * cp * v.dist); this.back?.frame(dt, t); const Y = sim.s.toy, sailing = Y.sail?.t > 0, spin = sim.s.place === 'laundry' && Y.wash === 3; if (this.back) this.back.go = sailing || spin ? 1 : sim.s.place === 'laundry' && Y.wash === 2 ? .5 : 0; if (spin && !this.finale) { const k = .012 * (1 + Math.sin(t * .8) * .6); this.cam.position.x += Math.sin(t * 53) * k; this.cam.position.y += Math.sin(t * 47) * k; }
    if (this.city && sim.s.place === 'moon') this.city.setDrawRange(0, 3 * Math.ceil(this.city.index.count / 3 * clamp((Math.log10(sim.users + 1) - 7) / 3.5, .04, 1))); // everybody who's up late talking to a toaster
    if (this.wet) { const L = this.lvl = damp(this.lvl, this.pour ?? 0, 1.8, dt); this.wet.visible = L > .015; this.wet.scale.y = .04 + L * .92; this.wet.material.uniforms.t.value = t; this.wet.material.uniforms.k.value = L; if (L > .05) for (const A of this.actors.values()) { const W = sim.workers[A.id]; if (W && (W.act === 'run' || W.act === 'walk') && Math.random() < dt * 9) fx.puff({ x: W.x, y: L * .9, z: W.z }, 1, '#e6f8ff'); } }
    if (this.sea) { this.sea.material.uniforms.t.value = t; this.sea.material.uniforms.go.value = this.back?.drift || 0; const roll = this.roll = damp(this.roll || 0, this.storm > 0 ? .075 : sailing ? .024 : .011, 1.2, dt); this.storm = Math.max(0, (this.storm || 0) - dt); this.cam.up.set(Math.sin(t * (this.storm > 0 ? 1.5 : .55 + roll * 8)) * roll, 1, 0).applyAxisAngle(V(0, 1, 0), v.yaw); } else this.cam.up.set(0, 1, 0); this.cam.lookAt(v.x, v.y, v.z);
    for (const o of this.spins || []) turn(o, dt * (1 + (this.back?.now || 0) * 4) * (o.name.startsWith('spin_clock') ? .1 : o.name.startsWith('spinY') ? 1.4 : 2.4));
    for (const o of this.flick || []) o.visible = Math.sin(t * 3.1) + Math.sin(t * 7.7) * .7 > -1.1 || Math.sin(t * 60) > 0;
    for (const p of sim.L.smoke || []) if (Math.random() < dt * 2.2) fx.smoke({ x: p[0], y: p[1], z: p[2] }, 1, '#9fb0ac');
    for (const M of this.items.values()) {
      const it = M.it, R = M.root; M.t += dt; if (M.huge && !this.finale) M.huge.frame(dt, t);
      if (R.position.y > 0 && !this.finale) { M.vy -= 26 * dt; R.position.y += M.vy * dt; if (R.position.y <= 0) { R.position.y = 0; M.bump = 1; fx.puff(R.position); this.onLand?.(it); } }
      M.bump = Math.max(0, M.bump - dt * 3.2); const b = Math.sin(M.bump * 14) * M.bump * .16; R.scale.set(1 - b, 1 + b, 1 - b); if (!M.body) continue;
      if (M.on !== it.live) this.look(it);
      if (M.pupils) for (const P of M.pupils) { const [o, p] = P, sh = it.live ? 1 + (it.temp > 60) * 1.5 : 0; P[2] += (Math.sin(t * 3.1 + it.uid * 2 + p.x * 9) * .5 * sh + Math.sin(t * 17 + it.uid) * .25 * sh + M.bump * Math.sin(t * 40) * 2 - P[2]) * Math.min(1, dt * 9); P[3] += ((it.live ? Math.cos(t * 2.3 + it.uid) * .5 : -1) + M.bump * Math.cos(t * 37) * 2 - P[3]) * Math.min(1, dt * 9); o.position.set(p.x + clamp(P[2], -1, 1) * .028, p.y + clamp(P[3], -1, 1) * .028, p.z); }
      if (it.live) { const f = 4 + (it.temp > 60 ? 6 : 0); for (const o of M.spins) turn(o, dt * f * (o.name === 'spin_wheel' ? -1 : o.name === 'spinY_dish' ? .1 : o.name.startsWith('spinY') ? .6 : 1)); if (it.eff && Math.random() < dt * .7) fx.think({ x: R.position.x, y: M.h, z: R.position.z }); if (ITEMS[it.id].cool && Math.random() < dt * 5) fx.cold(R.position); }
      const sp = { x: R.position.x, y: M.h * .85, z: R.position.z };
      if (it.state === 'broken') { if (Math.random() < dt * 5) fx.smoke(sp); if (Math.random() < dt * 1.2) fx.sparks(sp, 5); M.body.rotation.z = Math.sin(t * 31) * .008; }
      else if (it.state === 'fire') { fx.flame({ ...sp, y: M.h * .4 }, 2); if (Math.random() < dt * 9) fx.smoke(sp, 1, '#2c2830'); M.body.rotation.z = Math.sin(t * 40) * .02; }
      else { M.body.rotation.z = it.live && it.temp > 74 ? Math.sin(t * 34) * .012 : 0; if (it.live && it.temp > 74 && Math.random() < dt * 3) fx.smoke(sp, 1, '#a59d98'); }
    }
    this.orbit?.frame(dt, t); if (this.orbit && this.finale) this.orbit.suck = Math.min(1, this.finale / 5);
    for (const e of this.eaten || []) { e.t += dt / 1.5; const k = Math.min(1, e.t), h = e.H.at('hole'), a = k * k * 11, r = e.from.distanceTo(h) * (1 - k), b = Math.atan2(e.from.z - h.z, e.from.x - h.x) + a; e.M.root.position.set(h.x + Math.cos(b) * r, h.y * k, h.z + Math.sin(b) * r); e.M.root.rotation.x += dt * 9 * k; e.M.root.scale.set(1 - k * .97, (1 - k) * (1 + k), 1 - k * .97); if (k >= 1) { this.scene.remove(e.M.root); e.H.gulp = 1; e.end = 1; this.onGulp?.(); } } if (this.eaten) this.eaten = this.eaten.filter(e => !e.end);
    // little pulses of electricity
    let n = 0; const m = this.m4 ||= new THREE.Matrix4(); for (const [uid, c] of this.cables) { const it = sim.item(uid); if (it?.live && n < 160) { const p = c.curve.getPointAt(1 - (t * 1.1 / c.len + uid * .37) % 1); this.pulse.setMatrixAt(n++, m.makeTranslation(p.x, p.y, p.z)); } } this.pulse.count = n; this.pulse.instanceMatrix.needsUpdate = true;
    for (const A of this.actors.values()) {
      const W = sim.workers[A.id]; if (!W || !A.root) continue; const moving = W.act === 'run' || W.act === 'walk' || W.act === 'stroll';
      A.root.position.set(W.x, 0, W.z); let d = W.face - A.root.rotation.y; d = Math.atan2(Math.sin(d), Math.cos(d)); A.root.rotation.y += d * Math.min(1, dt * 14);
      if (A.emoT > 0) A.emoT -= dt; let clip = ACT[W.act] || 'work', sp = 1;
      if (moving) { const ref = this.chars?.[A.id]?.[W.act === 'run' ? 'runSpeed' : 'walkSpeed'] || (W.act === 'run' ? 3 : 1.2); sp = clamp(sim.speed(W) * (W.act === 'stroll' ? .5 : 1) / ref, .5, 2.4); } else if (W.act === 'idle' && A.emoT > 0) clip = A.emo; else if (W.act === 'idle' && A.id === 'raccoon' && sim.incidents.some(i => i.kind === 'fire')) clip = 'panic'; else if (A.id === 'possum' && sim.incidents.some(i => i.kind === 'fire')) clip = 'playdead';
      if (A.id !== 'raccoon' && !A.act[clip]) clip = moving ? 'walk' : 'work'; this.play(A, clip, sp); A.mix.update(dt);
      if (A.id === 'raccoon') { const p = W.act === 'tape' ? 'tape' : W.act === 'fix' ? 'wrench' : '-'; if (A.prop !== p) { A.prop = p; this.prop(p); } }
      const j = W.cur; if (j && !moving && W.act !== 'idle') { const q = { x: W.x, y: .5, z: W.z }; if (W.act === 'tape') fx.tape(q); if (W.act === 'fix' && Math.random() < dt * 5) fx.sparks({ x: W.x + Math.sin(W.face) * .4, y: .6, z: W.z + Math.cos(W.face) * .4 }, 4); if (W.act === 'douse') fx.spray(q, W.to); }
      else if (W.act === 'run' && Math.random() < dt * 8) fx.puff({ x: W.x, y: 0, z: W.z }, 1);
    }
    const C = this.crumb; if (C) {
      C.bump = Math.max(0, C.bump - dt * 2.5); const k = Math.sin(C.bump * 15) * C.bump * .14 + Math.sin(t * 2.1) * .008; C.body.scale.y = C.body.scale.x * (1 + k); C.body.position.y = C.base + (C.form === 6 ? Math.sin(t * .9) * .12 : sim.s.brain > 8 ? .1 + Math.sin(t * 1.1) * .05 : 0); if (sim.sulk) C.body.rotation.z = Math.sin(t * 26) * .025; else C.body.rotation.z = sim.s.brain < 3 ? .05 + Math.sin(t * .8) * .035 : 0; this.thoughts(dt, t);
      const wv = C.face.mood === 'happy' || C.face.mood === 'wow' ? 1 : C.face.mood === 'fire' ? 1.4 : .12; C.arms.forEach(([o, z], i) => o.rotation.z = z + (i ? 1 : -1) * Math.sin(t * (wv > .5 ? 13 : 2) + i) * .45 * wv); C.toast.forEach(([o, y], i) => o.position.y = y + Math.max(0, Math.sin(C.bump * 3.1)) * (.16 + i * .05));
      for (const o of C.spins) turn(o, dt * (o.name.startsWith('spinY') ? .8 : 1 + sim.s.split * 4)); const W = sim.workers.raccoon, dx = W.x - C.root.position.x, dz = W.z - C.root.position.z, a = Math.atan2(dx, dz) - C.root.rotation.y; C.face.look = [clamp(Math.sin(a), -1, 1), .2]; C.face.base = sim.sulk ? 'sulk' : sim.ready ? 'wow' : 'ok'; if (!C.face.hold) C.face.mood = C.face.base; C.face.level = sim.s.brain; if (C.face.draw(dt)) C.tex.needsUpdate = true;
      if (sim.tps > 0 && Math.random() < dt * 3 * sim.s.split) { const a = [...this.items.values()].filter(m => m.it.eff); if (a.length) { const p = a[Math.random() * a.length | 0]; fx.suck({ x: p.root.position.x, y: p.h || 1, z: p.root.position.z }, { x: C.root.position.x, y: C.h * .7, z: C.root.position.z }); } }
    }
    if (this.finale && C) { // everything goes into Crumb
      const F = this.finale += dt; this.shake = Math.min(1, .25 + F * .06); w.yaw = .785 + Math.sin(F * .45) * .62; C.face.mood = 'wow'; C.face.hold = 1; C.body.scale.setScalar(1 + F * .07); C.body.rotation.y += dt * F * .6; let i = 0; const c = C.root.position;
      for (const M of this.items.values()) { const st = 1.2 + i++ * .13; if (F < st) continue; const k = Math.min(1, (F - st) / 2.2), a = k * 7 + i, r = (1 - k) * 3 + .1; M.vy = 0; M.root.position.lerp(V(c.x + Math.cos(a) * r, 1.2 + k * 2, c.z + Math.sin(a) * r), Math.min(1, dt * 4)); M.root.rotation.x += dt * 4 * k; M.root.rotation.y += dt * 6 * k; M.root.scale.setScalar(Math.max(.01, 1 - k)); }
      for (const q of this.cables.values()) q.mesh.visible = F < 1.2; this.pulse.count = 0; for (let j = 0; j < 4; j++) { const a = Math.random() * 6.3, r = 5 + Math.random() * 3; fx.suck({ x: c.x + Math.cos(a) * r, y: Math.random() * 3, z: c.z + Math.sin(a) * r }, { x: c.x, y: C.h * .6, z: c.z }, 1, ['#fff3c9', '#9fe0c4', '#f0b13c', '#e4572e'][j]); } if (this.bloom) this.bloom.strength = .34 + F * .14;
      for (const A of this.actors.values()) if (A.root) { this.play(A, 'cheer'); }
    }
    fx.tick(dt); this.comp ? this.comp.render(dt) : this.r.render(this.scene, this.cam);
  }
}
