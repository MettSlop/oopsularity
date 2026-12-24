import * as THREE from 'three';
// What's around the room: every place stands somewhere else. One big ground each, painted by a small shader, and a few things in the air.
const HEAD = `varying vec3 w; uniform float t, go; uniform vec2 h, mid; uniform vec3 P[8];
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
float noise(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hash(i),hash(i+vec2(1,0)),f.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ return noise(p)*.55+noise(p*2.1+7.)*.3+noise(p*4.3+3.)*.15; }
float box(vec2 p, vec2 b){ vec2 d=abs(p)-b; return length(max(d,0.))+min(max(d.x,d.y),0.); }
`;
const TAIL = `
 gl_FragColor=vec4(c,1.);
 #include <colorspace_fragment>
}`;
const START = `void main(){ vec2 p=w.xz-mid; float e=box(p,h); vec3 c; vec2 q=vec2(p.x-p.y,p.x+p.y)*.7071; float far=length(p);`;
const SHADE = (dir, s, soft) => ` c*=1.-${s.toFixed(2)}*smoothstep(${soft.toFixed(2)},${(-soft).toFixed(2)},box(p-vec2(${dir}),h)); c*=1.-.38*exp(-max(e,0.)*1.7);`;

const GROUND = {
  // a wet street, and signs you can only see in the puddles
  alley: { pal: ['#120c26', '#2a1f47', '#e8c45a', '#ff3f93', '#3dffa0', '#5a7bff'], code: `
    float n=fbm(p*.42), wet=smoothstep(.4,.6,n+.12*noise(p*2.6)); c=mix(P[0],P[1],noise(p*11.)*.4+n*.55);
    float lane=smoothstep(.13,.08,abs(p.x-h.x-3.6))*step(.42,fract(p.y*.22))+smoothstep(.13,.08,abs(p.y-h.y-3.6))*step(.42,fract(p.x*.22)); c=mix(c,P[2],lane*(.25+.4*noise(p*7.)));
    float curb=smoothstep(.06,.02,abs(e-1.3)); c=mix(c,P[1]*1.7,curb*.7); c*=e<1.3?1.18:1.;
    float x=q.x+(noise(p*1.7+t*.7)-.5)*1.1, g=.75+.25*sin(t*2.1), z=.5+.5*sin(q.y*1.3+noise(p*3.+t)*4.);
    vec3 neon=P[3]*(1.3*exp(-pow((x+3.4)/1.3,2.))+.9*exp(-pow((x-9.5)/1.7,2.))+.7*exp(-pow((x+14.)/2.,2.)))+P[4]*g*(exp(-pow((x-3.6)/1.,2.))+.7*exp(-pow((x+8.6)/1.4,2.)))+P[5]*.55*exp(-pow((x-15.)/2.6,2.))+P[2]*.5*exp(-pow((x-.4)/.6,2.));
    c+=neon*(wet*(.4+.34*z)+.06);
    for(int i=0;i<2;i++){ vec2 u=p*.95+float(i)*vec2(3.7,8.1), k=floor(u); float a=t*.55+hash(k)*7., s=min(1.,fract(a)*2.4); vec2 o=vec2(hash(k+floor(a)),hash(k+floor(a)+4.))*.5+.25; float r=length(fract(u)-o); c+=vec3(.55,.5,.8)*smoothstep(.03,0.,abs(r-s*.26))*(1.-s)*(.05+wet*.3); }
    c=mix(c,P[0],smoothstep(13.,34.,far));` + SHADE('.6,.5', .35, .8) },
  // somebody's table cloth
  laundry: { pal: ['#fff3f7', '#ffb3d0', '#ff8fbb', '#fff7cf'], code: `
    vec2 g=fract(p*.36+.25); float a=smoothstep(.49,.51,abs(g.x-.5)*2.), b=smoothstep(.49,.51,abs(g.y-.5)*2.), th=.93+.07*sin(p.x*42.)*sin(p.y*42.);
    c=mix(P[0],P[1],(a+b)*.42); c=mix(c,P[2],a*b*.55)*th; float fold=noise(vec2(q.x*.22,q.y*.05)); c*=.93+.12*fold;
    c=mix(c,P[3],.35*smoothstep(.35,.8,noise(q*.12+vec2(t*.02,0.))));` + SHADE('1.1,-.8', .24, 1.1) },
  // the lawn is in better shape than the pool
  pool: { pal: ['#6cc644', '#57b13a', '#f4ecd2', '#fffdf0', '#ffd93b', '#3f8f2c'], code: `
    float s=smoothstep(-.06,.06,sin(p.x*1.05)); c=mix(P[0],P[1],s); c*=.9+.2*noise(p*vec2(9.,22.)); c=mix(c,P[5],.25*fbm(p*.5));
    vec2 k=floor(p*.9), f=fract(p*.9)-.5-vec2(hash(k)-.5,hash(k+9.)-.5)*.6; float r=length(f), an=atan(f.y,f.x); if(hash(k+3.)>.66&&e>1.9){ c=mix(c,P[3],smoothstep(.02,0.,r-.075-.03*cos(an*6.))); c=mix(c,P[4],smoothstep(.01,0.,r-.032)); }
    float path=smoothstep(1.62,1.5,e); vec2 u=p*.8; u.x+=.5*mod(floor(u.y),2.); vec2 v=fract(u); float gap=smoothstep(0.,.05,min(min(v.x,1.-v.x),min(v.y,1.-v.y))); c=mix(c,mix(c*.8,P[2]*(.9+.12*hash(floor(u))),gap),path);
    c*=1.-.22*smoothstep(.5,.68,fbm(p*.09+vec2(t*.035,t*.012)));` + SHADE('-1.5,-.2', .42, .12) },
  lab: { pal: ['#f3f6fa', '#d5dfec', '#1757ff', '#ffffff'], code: `
    c=mix(P[3],P[0],smoothstep(2.,16.,far)); vec2 g=abs(fract(p*.5)-.5)*2.; float fw=fwidth(p.x)*1.6, l=max(smoothstep(1.-.03-fw,1.,g.x),smoothstep(1.-.03-fw,1.,g.y)); c=mix(c,P[1],l*.75*smoothstep(26.,6.,far));
    vec2 k=floor(p*.5+.5); float mx=smoothstep(.95,1.,g.x), my=smoothstep(.95,1.,g.y), a=hash(vec2(k.x,1.)), b=hash(vec2(2.,k.y)); float sx=smoothstep(.94,1.,sin(p.y*.35-t*(1.2+a)*sign(a-.5)+a*40.))*step(.55,a), sy=smoothstep(.94,1.,sin(p.x*.35-t*(1.2+b)*sign(b-.5)+b*40.))*step(.55,b);
    c=mix(c,P[2],(mx*sx+my*sy)*.8*smoothstep(24.,8.,far));` + SHADE('.9,1.', .16, 1.5) },
  // small moon, big holes
  moon: { ball: 27, pal: ['#8f8d92', '#d8d3c8', '#2a2830', '#6fb4ff'], more: `
    float hole(vec2 p, float s){ p*=s; vec2 k=floor(p); float r=.12+.3*hash(k+1.7); if(hash(k+5.1)<.55) return 0.; vec2 o=vec2(r)+vec2(hash(k),hash(k+8.))*(1.-2.*r); float d=length(fract(p)-o)/r; return (.34*exp(-pow((d-1.)*3.6,2.))-.62*smoothstep(1.,.25,d))*r/s; }
    float hgt(vec2 p){ return hole(p,.12)*1.1+hole(p+31.,.31)*.8+hole(p+77.,.85)*.6+fbm(p*.7)*.5+noise(p*5.)*.035; }`, code: `
    vec2 d=vec2(.05,0.); float a=hgt(p), gx=(hgt(p+d.xy)-a)/.05, gz=(hgt(p+d.yx)-a)/.05; vec3 nn=normalize(vec3(-gx,1.,-gz)), n2=normalize(N+vec3(nn.x,0.,nn.z)); float lit=max(0.,dot(n2,normalize(L)));
    c=mix(P[0],P[1],fbm(p*1.7+4.)*.8)*(.05+1.1*pow(lit,1.15))+P[3]*.05*(1.-lit);` + SHADE('-1.9,-.9', .86, .05) },
};

const spray = (n, f) => { const a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set(f(i), i * 3); return new THREE.BufferAttribute(a, 3); }, R = (a, b) => a + Math.random() * (b - a);

export class Backdrop {
  constructor(world, place, L, room) {
    this.root = new THREE.Group(); this.u = { t: { value: 0 }, go: { value: 0 } }; this.go = 0; this.drift = 0; world.scene.add(this.root); this.w = world; const G = GROUND[place], q = world.q ? 1 : .5;
    if (G) {
      const y = L.groundY ?? Math.max(-2.5, room.min.y) - .01, U = Object.assign(this.u, { h: { value: new THREE.Vector2(L.cols / 2 + .9, L.rows / 2 + .9) }, mid: { value: new THREE.Vector2(-.4, -.4) }, P: { value: Array.from({ length: 8 }, (_, i) => new THREE.Color(G.pal[i] || '#000')) }, L: { value: new THREE.Vector3(...(L.keyPos || [-.75, .42, .1])) } });
      const mat = new THREE.ShaderMaterial({ uniforms: U, vertexShader: 'varying vec3 w, N; void main(){ vec4 p=modelMatrix*vec4(position,1.); w=p.xyz; N=normal; gl_Position=projectionMatrix*viewMatrix*p; }', fragmentShader: 'varying vec3 N; uniform vec3 L;\n' + HEAD + (G.more || '') + START + G.code + TAIL });
      const g = G.ball ? new THREE.SphereGeometry(G.ball, 72, 48).translate(0, y - G.ball + .35, 0) : new THREE.PlaneGeometry(240, 240).rotateX(-Math.PI / 2).translate(0, y, 0), m = this.ground = new THREE.Mesh(g, mat); m.frustumCulled = false; m.renderOrder = -2; this.root.add(m); this.y = y;
    }
    const s = Math.max(L.cols, L.rows) * .9 + 4;
    if (place === 'alley') this.add(new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', (() => { const n = 420 * q | 0, a = new Float32Array(n * 6); for (let i = 0; i < n; i++) { const x = R(-s, s), y = R(0, 12), z = R(-s, s); a.set([x, y, z, x + .06, y + R(.35, .7), z], i * 6); } return new THREE.BufferAttribute(a, 3); })()).setAttribute('top', (() => { const n = 420 * q | 0, a = new Float32Array(n * 2); for (let i = 0; i < n; i++) a[i * 2 + 1] = 1; return new THREE.BufferAttribute(a, 1); })()),
      new THREE.ShaderMaterial({ uniforms: this.u, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'uniform float t; attribute float top; varying float a; void main(){ vec3 p=position; float len=top*.5; p.y=mod(p.y-len-t*13.,12.)+len; a=.34*(1.-top)*smoothstep(12.,9.,p.y); gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }', fragmentShader: 'varying float a; void main(){ gl_FragColor=vec4(.75,.7,1.,a); }' })));
    if (place === 'laundry') this.add(new THREE.Points(new THREE.BufferGeometry().setAttribute('position', spray(64 * q | 0, () => [R(-s, s), R(0, 9), R(-s, s)])).setAttribute('k', spray(64 * q | 0, () => [R(.12, .5), R(.25, .7), R(0, 6.28)])),
      new THREE.ShaderMaterial({ uniforms: Object.assign(this.u, { px: { value: 900 } }), transparent: true, depthWrite: false, vertexShader: 'uniform float t, px, go; attribute vec3 k; varying float a, o; void main(){ vec3 p=position; float y=mod(p.y+t*k.y*(1.+go),9.); p.y=y-.5; p.x+=sin(t*.7+k.z)*.5; p.z+=cos(t*.5+k.z*2.)*.4; a=smoothstep(0.,1.,y)*smoothstep(9.,8.3,y); o=k.z; vec4 m=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*m; gl_PointSize=k.x*(1.+.4*go)*px/-m.z; }',
        fragmentShader: 'varying float a, o; uniform float t; void main(){ vec2 u=gl_PointCoord*2.-1.; float r=length(u); if(r>1.) discard; float rim=smoothstep(.55,1.,r); vec3 c=.62+.38*cos(6.28*(vec3(0.,.33,.67)+r*.9+u.y*.35+o)+t*.6); float s=smoothstep(.2,.1,length(u-vec2(-.38,-.42)))+.5*smoothstep(.12,.05,length(u-vec2(.42,.4))); gl_FragColor=vec4(mix(c,vec3(1.),s),a*(rim*.75+s+.07)*smoothstep(1.,.94,r)); }' })));
    if (place === 'ferry') { this.gulls = []; const wing = new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array([0, 0, -.12, .62, .05, -.02, 0, 0, .14, .62, .05, -.02, 1.05, -.03, .16, .34, .02, .12]), 3)), mat = new THREE.MeshBasicMaterial({ color: '#fff3e2', side: THREE.DoubleSide }), body = new THREE.SphereGeometry(.11, 8, 6).scale(1, .9, 3); for (let i = 0; i < 5; i++) { const g = new THREE.Group(), a = new THREE.Mesh(wing, mat), b = new THREE.Mesh(wing, mat); b.scale.x = -1; g.add(new THREE.Mesh(body, mat), a, b); g.scale.setScalar(R(.7, 1.05)); this.root.add(g); this.gulls.push({ g, a, b, r: R(7, 15), y: R(4.5, 8), s: R(.12, .22) * (i % 2 ? 1 : -1), o: i * 1.3 }); } }
  }
  add(o) { o.frustumCulled = false; o.renderOrder = 4; this.root.add(o); }
  // go: how hard the place is being played with right now, 0 to 1
  frame(dt, t) {
    this.now = THREE.MathUtils.damp(this.now || 0, this.go, 1.6, dt); this.drift += dt * this.now; this.u.t.value = t; this.u.go.value = this.now; if (this.u.px) this.u.px.value = this.w.fx.soft.m.uniforms.px.value * 2;
    for (const G of this.gulls || []) { const a = G.o + t * G.s, f = Math.sin(t * 7 + G.o * 3) * Math.max(0, Math.sin(t * .6 + G.o)) * .7 + .12; G.g.position.set(Math.cos(a) * G.r, G.y + Math.sin(t * .8 + G.o) * .5, Math.sin(a) * G.r); G.g.rotation.set(0, -a + (G.s > 0 ? Math.PI : 0), .25 * Math.sign(G.s)); G.a.rotation.z = f; G.b.rotation.z = -f; }
  }
  dispose() { this.root.removeFromParent(); this.root.traverse(o => { o.geometry?.dispose(); o.material?.dispose?.(); }); }
}
