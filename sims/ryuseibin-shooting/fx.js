// 流星便：弾・爆発・火花・破片・噴射・レーザー
import { THREE } from './core.js';
import { rockGeo } from './models.js';
const V = (x, y, z) => new THREE.Vector3(x, y, z);

// たくさんの四角い板を1回で描く入れ物。1枚＝ [x,y,z,回転] [長さ,太さ,種類,明るさ] [r,g,b,命(0→1)]
class Quads {
  constructor(n, vert, frag, uniforms, opt) {
    this.n = n; this.c = 0; this.A = new Float32Array(n * 4); this.B = new Float32Array(n * 4); this.C = new Float32Array(n * 4);
    const g = this.g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.at = ['A', 'B', 'C'].map(k => { const a = new THREE.InstancedBufferAttribute(this[k], 4); a.setUsage(THREE.DynamicDrawUsage); g.setAttribute('i' + k, a); return a; });
    this.m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexShader: `attribute vec4 iA,iB,iC;varying vec2 u;varying vec4 vB,vC;void main(){u=position.xy;vB=iB;vC=iC;${vert}}`, fragmentShader: `varying vec2 u;varying vec4 vB,vC;${frag}`, uniforms, ...opt })); this.m.frustumCulled = false;
  }
  begin() { this.c = 0; }
  put(x, y, z, r, l, w, k, b, cr, cg, cb, a) { if (this.c >= this.n) return; const i = this.c++ * 4, { A, B, C } = this; A[i] = x; A[i + 1] = y; A[i + 2] = z; A[i + 3] = r; B[i] = l; B[i + 1] = w; B[i + 2] = k; B[i + 3] = b; C[i] = cr; C[i + 1] = cg; C[i + 2] = cb; C[i + 3] = a; }
  end() { this.g.instanceCount = this.c; for (const a of this.at) { a.clearUpdateRanges(); a.addUpdateRange(0, this.c * 4); a.needsUpdate = true; } }
}
const SPIN = 'float c=cos(iA.w),s=sin(iA.w);vec2 q=position.xy*iB.xy;vec3 p=iA.xyz+vec3(q.x*c-q.y*s,q.x*s+q.y*c,0.);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);';
const ADD = { blending: THREE.AdditiveBlending };

export class FX {
  constructor(scene, noise, q) {
    this.scene = scene; this.q = q; const low = q < 1;
    // 弾：k=0 とがった光、1 重い玉、2 敵の丸い弾、3 光の輪、4 ぼんやりした光
    this.shots = new Quads(900, SPIN, `void main(){float k=vB.z;vec3 c=vC.rgb;float a;vec3 o;
      if(k<.5){float x=u.x*.5+.5;float w=mix(.05,.62,x*x);float d=abs(u.y)/w;float head=smoothstep(1.,.78,x);a=exp(-d*d*2.6)*x*x*head;float core=exp(-d*d*16.)*smoothstep(.35,.9,x)*head;o=c*a*2.4+vec3(1.)*core*4.5;}
      else if(k<1.5){float r=length(u);a=exp(-r*r*5.);float core=smoothstep(.36,.12,r);o=c*a*1.0+mix(c*1.6,vec3(1.,.88,.62)*2.4,core)*smoothstep(.44,.34,r);}
      else if(k<2.5){float r=length(u);float rim=exp(-pow((r-.46)/.11,2.));float core=smoothstep(.40,.22,r);o=c*(exp(-r*r*4.)*.9+rim*2.8)+vec3(1.,.93,.9)*core*2.8;o*=smoothstep(1.,.75,r);}
      else if(k<3.5){float r=length(u);o=c*exp(-pow((r-.82)/.026,2.))*2.6+c*smoothstep(.9,.4,r)*.03;}
      else{float r=length(u);o=c*exp(-r*r*4.5)*smoothstep(1.,.7,r);}
      gl_FragColor=vec4(o*vB.w,1.);}`, {}, ADD);
    // 炎とけむり：熱さで色が変わり、冷えるとけむりになる
    this.fire = new Quads(low ? 160 : 420, SPIN, `uniform sampler2D t;void main(){float r=length(u);float a=vC.a;float sd=vB.z;vec2 p=u*.5;vec4 n=texture2D(t,p*.55+vec2(sd,sd*1.7)+a*.07),m=texture2D(t,p*1.35-vec2(sd*2.1,sd)+a*.12);
      float d=n.r*.62+m.g*.42+m.b*.22-r*.92-a*a*.62+.10;float den=smoothstep(0.,.34,d);float heat=clamp((1.-a*1.65)*1.25+d*.9-r*.35,0.,1.6);
      vec3 hot=vec3(1.,.34,.07)*heat*heat*3.1+vec3(1.,.74,.38)*pow(heat,5.)*.75;hot*=vB.w;vec3 smoke=vec3(.075,.068,.066)*(0.6+m.r*.9)*(1.+u.y*.55);float cool=smoothstep(.55,.12,heat);
      float al=den*mix(.65,.62,cool)*(1.-smoothstep(.62,1.,a));gl_FragColor=vec4((hot*(1.-cool)*mix(vec3(1.),vC.rgb,.65)+smoke*cool*(.4+vC.rgb*.6))*al*1.25,al);}`, { t: { value: noise } }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
    this.sparks = new Quads(low ? 400 : 1300, SPIN, `void main(){float x=u.x*.5+.5;float d=abs(u.y);float a=(1.-d*d)*x*x*smoothstep(1.,.9,x);gl_FragColor=vec4(vC.rgb*a*vB.w*(1.-vC.a),1.);}`, {}, ADD);
    this.fire.m.renderOrder = 3; this.sparks.m.renderOrder = 4; this.shots.m.renderOrder = 5; scene.add(this.fire.m, this.sparks.m, this.shots.m);
    this.F = []; this.S = []; this.D = []; this.L = [];
    // 破片（熱いうちは赤く光る）
    const dm = new THREE.MeshStandardMaterial({ color: 0x6b7178, metalness: 0.7, roughness: 0.42, flatShading: true }); dm.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute float heat;varying float vH;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvH=heat;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying float vH;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=vec3(1.,.28,.06)*vH*vH*5.;'); };
    const nD = this.nD = low ? 60 : 170; const dg = rockGeo(77, 1, { rough: 2.2, crater: 0 }); dg.scale(1, 0.45, 0.8); this.heat = new THREE.InstancedBufferAttribute(new Float32Array(nD), 1); dg.setAttribute('heat', this.heat);
    this.deb = new THREE.InstancedMesh(dg, dm, nD); this.deb.frustumCulled = false; this.deb.castShadow = false; scene.add(this.deb); this.obj = new THREE.Object3D();
    // 爆発の光（まわりの機体や岩も照らす）
    this.lights = Array.from({ length: low ? 2 : 4 }, () => { const l = new THREE.PointLight(0xffa050, 0, 26, 1.7); l.position.set(0, 0, 2); l.userData = { p: 0, k: 6 }; scene.add(l); return l; });
    this.shocks = [];
    // レーザー：曲がった道すじにそって帯を張る
    const N = this.bn = 48; this.beam = this.ribbon(N, `float n=texture2D(t,vec2(x*.09-time*2.6,y*.08+.3)).r;float d=abs(y);float w=.42+.12*sin(time*50.)+n*.12;vec3 o=c*exp(-d*d*4.2)*1.9*(.7+n*.8)+vec3(1.)*smoothstep(w,w*.35,d)*3.4;`, noise);
    this.guide = this.ribbon(N, `float d=abs(y);float s=smoothstep(.42,.5,abs(fract(x*.9-time*1.2)-.5)*2.);vec3 o=c*(1.-d)*s*.55*(1.-x/26.);`, noise); this.bolts = [];
    scene.add(this.beam, this.guide);
  }
  ribbon(N, frag, noise) {
    const g = new THREE.BufferGeometry(), P = new Float32Array(N * 6), U = new Float32Array(N * 4), I = []; for (let i = 0; i < N - 1; i++) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
    const a = new THREE.BufferAttribute(P, 3), b = new THREE.BufferAttribute(U, 2); a.setUsage(THREE.DynamicDrawUsage); b.setUsage(THREE.DynamicDrawUsage); g.setAttribute('position', a); g.setAttribute('uv', b); g.setIndex(I);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, ...ADD, uniforms: { t: { value: noise }, time: { value: 0 }, c: { value: V(0.3, 1, 0.6) }, k: { value: 1 } }, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 v;uniform sampler2D t;uniform float time,k;uniform vec3 c;void main(){float x=v.x,y=v.y;${frag} gl_FragColor=vec4(o*k,1.);}` })); m.frustumCulled = false; m.visible = false; m.renderOrder = 5; return m;
  }
  setRibbon(m, pts, w) { // pts=[[x,y],...]
    const P = m.geometry.attributes.position.array, U = m.geometry.attributes.uv.array, N = this.bn; let L = 0;
    for (let i = 0; i < N; i++) { const p = pts[Math.min(i, pts.length - 1)], a = pts[Math.max(0, Math.min(i, pts.length - 1) - 1)], b = pts[Math.min(pts.length - 1, i + 1)]; let tx = b[0] - a[0], ty = b[1] - a[1]; const l = Math.hypot(tx, ty) || 1; tx /= l; ty /= l; if (i && i < pts.length) L += Math.hypot(p[0] - a[0], p[1] - a[1]); P.set([p[0] - ty * w, p[1] + tx * w, 0, p[0] + ty * w, p[1] - tx * w, 0], i * 6); U.set([L, 1, L, -1], i * 4); }
    m.geometry.attributes.position.needsUpdate = m.geometry.attributes.uv.needsUpdate = true; m.visible = true;
  }
  light(x, y, p, color = 0xffa050, k = 6) { let b = this.lights[0]; for (const l of this.lights) if (l.intensity < b.intensity) b = l; b.position.set(x, y, 2.4); b.color.set(color); b.userData.p = b.intensity = p; b.userData.k = k; }
  shock(x, y, pow = 1, speed = 1) { this.shocks.push({ x, y, t: 0, pow, speed }); if (this.shocks.length > 6) this.shocks.shift(); }
  puff(x, y, vx, vy, size, life, c = [1, 1, 1], b = 1, z = 0) { if (this.F.length >= this.fire.n) this.F.shift(); this.F.push({ x, y, z, vx, vy, s: size, t: 0, L: life, r: Math.random() * 6.28, w: (Math.random() - 0.5) * 1.4, sd: Math.random(), c, b }); }
  spark(x, y, vx, vy, life, c, b = 4, w = 0.035, z = 0) { if (this.S.length >= this.sparks.n) this.S.shift(); this.S.push({ x, y, z, vx, vy, vz: (Math.random() - 0.5) * 8, t: 0, L: life, c, b, w }); }
  burst(x, y, n, sp, c = [1, 0.55, 0.2], life = 0.6, b = 5) { for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, v = sp * (0.25 + Math.random()); this.spark(x, y, Math.cos(a) * v, Math.sin(a) * v, life * (0.4 + Math.random() * 0.9), c, b); } }
  debris(x, y, n, sp, size = 0.14) { for (let i = 0; i < n; i++) { if (this.D.length >= this.nD) this.D.shift(); const a = Math.random() * 6.283, v = sp * (0.2 + Math.random() * 0.9); this.D.push({ p: V(x, y, 0), v: V(Math.cos(a) * v, Math.sin(a) * v, (Math.random() - 0.4) * v * 0.9), r: V(Math.random() * 6, Math.random() * 6, 0), w: V(Math.random() * 12 - 6, Math.random() * 12 - 6, 0), s: size * (0.4 + Math.random() * 1.1), t: 0, L: 1.6 + Math.random() * 1.6 }); } }
  // size：1＝小さな機械、3＝大きな機械、7＝ボス
  boom(x, y, size = 1, { c = [1, 1, 1], drift = -2, debris = true } = {}) {
    const n = Math.round((this.q < 1 ? 4 : 8) + size * 2.4); for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, d = Math.random() * size * 0.55, v = (0.5 + Math.random() * 2.2) * size ** 0.6; this.puff(x + Math.cos(a) * d, y + Math.sin(a) * d, Math.cos(a) * v + drift, Math.sin(a) * v + 0.3, (0.75 + Math.random() * 0.85) * size ** 0.85, 0.7 + Math.random() * 0.7 + size * 0.1, c, 0.8 + Math.random() * 0.6, (Math.random() - 0.5) * size); }
    this.burst(x, y, Math.round(14 + size * 14), 9 + size * 3.2, [1, 0.62, 0.26], 0.55 + size * 0.06, 6); if (debris) this.debris(x, y, Math.round(3 + size * 3.4), 5 + size * 1.7, 0.1 + size * 0.045);
    this.light(x, y, 90 + size * 130, 0xffa257, 5.5); if (size > 1.4) this.shock(x, y, Math.min(1.6, 0.4 + size * 0.2), 1); this.L.push({ x, y, t: 0, s: size * 1.7 });
  }
  update(dt, bodies, time) {
    const pull = (o, k) => { for (const b of bodies) { const dx = b.x - o.x, dy = b.y - o.y, r2 = Math.max(dx * dx + dy * dy, b.R * b.R), a = b.mu * k / (r2 * Math.sqrt(r2)) * dt; o.vx += dx * a; o.vy += dy * a; } };
    this.fire.begin(); this.F = this.F.filter(p => (p.t += dt) < p.L); for (const p of this.F) { const d = Math.exp(-2.1 * dt); p.vx = p.vx * d - 2.2 * (1 - d); p.vy *= d; p.x += p.vx * dt; p.y += p.vy * dt; p.r += p.w * dt; const a = p.t / p.L, s = p.s * (0.55 + 1.25 * (1 - Math.exp(-a * 4))); this.fire.put(p.x, p.y, p.z, p.r, s, s, p.sd, p.b, p.c[0], p.c[1], p.c[2], a); } this.fire.end();
    this.sparks.begin(); this.S = this.S.filter(p => (p.t += dt) < p.L); for (const p of this.S) { const d = Math.exp(-1.5 * dt); p.vx *= d; p.vy *= d; pull(p, 0.35); p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; const v = Math.hypot(p.vx, p.vy); this.sparks.put(p.x, p.y, p.z, Math.atan2(p.vy, p.vx), 0.06 + v * 0.028, p.w, 0, p.b, p.c[0], p.c[1], p.c[2], p.t / p.L); } this.sparks.end();
    this.D = this.D.filter(p => (p.t += dt) < p.L); const o = this.obj; let i = 0; for (const p of this.D) { const q = { x: p.p.x, y: p.p.y, vx: p.v.x, vy: p.v.y }; pull(q, 0.5); p.v.x = q.vx - 1.2 * dt; p.v.y = q.vy; p.p.addScaledVector(p.v, dt); for (const b of bodies) { const dx = p.p.x - b.x, dy = p.p.y - b.y; if (dx * dx + dy * dy + p.p.z * p.p.z < b.R * b.R) p.t = 9; } o.position.copy(p.p); o.rotation.set(p.r.x += p.w.x * dt, p.r.y += p.w.y * dt, 0); o.scale.setScalar(p.s * Math.max(0, Math.min(1, (p.L - p.t) * 2.4))); o.updateMatrix(); this.deb.setMatrixAt(i, o.matrix); this.heat.array[i] = Math.max(0, 1 - p.t * 1.1); i++; }
    this.deb.count = i; this.deb.instanceMatrix.needsUpdate = true; this.heat.needsUpdate = true;
    for (const l of this.lights) l.intensity *= Math.exp(-l.userData.k * dt); this.shocks = this.shocks.filter(s => (s.t += dt * s.speed) < 0.9); this.L = this.L.filter(l => (l.t += dt) < 0.16);
    this.beam.material.uniforms.time.value = this.guide.material.uniforms.time.value = time % 50;
  }
  // 爆発の瞬間の白い光（弾の入れ物に相乗り）
  drawFlashes() { for (const l of this.L) { const a = 1 - l.t / 0.16; this.shots.put(l.x, l.y, 0.5, 0, l.s * (1.3 - a * 0.3), l.s * (1.3 - a * 0.3), 4, 2.6 * a * a, 1, 0.72, 0.42, 0); } }
}

// 噴射の炎（機体の後ろにつける）
export function plume(noise, color = [0.2, 0.75, 1.6]) {
  const g = new THREE.PlaneGeometry(1, 1, 1, 1); g.translate(-0.5, 0, 0); const mk = r => { const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, ...ADD, uniforms: { t: { value: noise }, time: { value: 0 }, c: { value: V(...color) }, k: { value: 1 } }, vertexShader: 'varying vec2 v;void main(){v=vec2(1.-uv.x,uv.y*2.-1.);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 v;uniform sampler2D t;uniform float time,k;uniform vec3 c;void main(){float q=clamp(1.-v.x,0.,1.),x=clamp(v.x,0.,1.);float n=texture2D(t,vec2(v.x*.5-time*2.2,v.y*.22+.4)).r;float w=mix(.42,.10,pow(x+1e-4,.7))*(.8+n*.5);float d=abs(v.y)/w;float a=exp(-d*d*1.6)*pow(q+1e-4,1.6);float core=exp(-d*d*9.)*q*q*q;float sh=.75+.45*sin(v.x*34.-time*70.)*exp(-v.x*3.);gl_FragColor=vec4((c*a*2.2*(.5+n)+vec3(1.,1.,1.)*core*3.6*sh)*k,1.);}` })); m.rotation.x = r; return m; };
  const o = new THREE.Group(); o.add(mk(0), mk(Math.PI / 2)); o.set = (len, w, k, time) => { o.scale.set(len, w, w); for (const m of o.children) { m.material.uniforms.time.value = time % 40; m.material.uniforms.k.value = k; } }; return o;
}
