// シミュラボ cine：映画のような絵を出す3Dの土台（2026-12-25）
// HDRで描く → すみの影(AO) → 光のにじみ → 光の筋 → ピントのぼけ → 色づくり。画質は端末の速さを見て自動で変える。
// 使い方： const c = new Cine(el, {fov, exposure, bloom, look:'day'…}); c.scene.add(…); c.view({tgt,dist,th,ph}); c.on((dt,t)=>{…});
import * as THREE from '../three/three.module.js';
export { THREE };
export const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerp = (a, b, k) => a + (b - a) * k, smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
export const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), rng = s => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const ease = { io: k => k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2, out: k => 1 - Math.pow(1 - k, 3), in: k => k * k * k, back: k => 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2), lin: k => k, bounce: k => { const n = 7.5625, d = 2.75; return k < 1 / d ? n * k * k : k < 2 / d ? n * (k -= 1.5 / d) * k + .75 : k < 2.5 / d ? n * (k -= 2.25 / d) * k + .9375 : n * (k -= 2.625 / d) * k + .984375; } };
export const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;
export const lin = h => { const c = new THREE.Color(h); return V3(c.r, c.g, c.b); };

// ───────── 模様の部品（GLSL） ─────────
export const NOISE = `
float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float h13(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float n2(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h12(i),h12(i+vec2(1,0)),f.x),mix(h12(i+vec2(0,1)),h12(i+vec2(1,1)),f.x),f.y);}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fbm2(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n2(p);p=mat2(1.6,1.2,-1.2,1.6)*p+3.7;a*=.5;}return s;}
float fbm3(vec3 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n3(p);p=mat3(.36,.48,-.8,-.8,.6,0.,.48,.64,.6)*p*2.03+vec3(11.3,5.7,8.1);a*=.5;}return s;}
`;
const VS = `varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const qg = new THREE.BufferGeometry(); qg.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); qg.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 2, 0, 0, 2]), 2));
const qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), qm = new THREE.Mesh(qg), qs = new THREE.Scene(); qm.frustumCulled = false; qs.add(qm); qs.matrixWorldAutoUpdate = false;
export function pass(r, mat, target) { qm.material = mat; r.setRenderTarget(target); r.render(qs, qc); }
export const fs = (frag, u = {}, o = {}) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: 'varying vec2 vUv;\n' + frag, uniforms: Object.fromEntries(Object.entries(u).map(([k, v]) => [k, v && typeof v === 'object' && 'value' in v ? v : { value: v }])), depthTest: false, depthWrite: false, toneMapped: false, ...o });
// くり返せる雑音の絵。r=大きなむら g=中くらい b=すじ a=細かい粒
export function noiseTex(r, size = 512) {
  if (r.__nz) return r.__nz;
  const rt = new THREE.WebGLRenderTarget(size, size, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, depthBuffer: false, anisotropy: 4 });
  const m = fs(`${NOISE}float pn(vec2 x,float p,float s){vec2 i=floor(x),f=fract(x);f=f*f*f*(f*(f*6.-15.)+10.);
#define H(o) h13(vec3(mod(i+o,p),s))
return mix(mix(H(vec2(0)),H(vec2(1,0)),f.x),mix(H(vec2(0,1)),H(vec2(1,1)),f.x),f.y);}
float pf(vec2 u,float p,float s){float a=.5,r=0.;for(int i=0;i<6;i++){r+=a*pn(u*p,p,s+float(i)*7.);p*=2.;a*=.5;}return r;}
float pr(vec2 u,float p,float s){float a=.5,r=0.;for(int i=0;i<5;i++){float n=1.-abs(pn(u*p,p,s+float(i)*3.)*2.-1.);r+=a*n*n;p*=2.;a*=.5;}return r;}
void main(){gl_FragColor=vec4(smoothstep(.2,.8,pf(vUv,4.,1.)),smoothstep(.2,.8,pf(vUv,8.,40.)),pr(vUv,4.,90.),smoothstep(.2,.8,pf(vUv,32.,130.)));}`);
  pass(r, m, rt); r.setRenderTarget(null); m.dispose(); return r.__nz = rt.texture;
}

// ───────── 色の仕上げ（look） ─────────  lift=暗い所の色 gain=明るい所の色 sat=あざやかさ con=めりはり
export const LOOKS = {
  day: { lift: [.004, .006, .012], gain: [1.02, 1, .98], sat: 1.12, con: .16, vig: .32 },
  golden: { lift: [.012, .006, .014], gain: [1.06, 1, .92], sat: 1.14, con: .16, vig: .4 },
  night: { lift: [.002, .005, .014], gain: [.98, 1, 1.05], sat: 1.12, con: .14, vig: .45 },
  sea: { lift: [.0, .01, .016], gain: [.96, 1.01, 1.03], sat: 1.12, con: .14, vig: .45 },
  body: { lift: [.012, .002, .004], gain: [1.05, .99, .97], sat: 1.08, con: .12, vig: .5 },
  studio: { lift: [.004, .004, .005], gain: [1, 1, 1], sat: 1.06, con: .1, vig: .22 },
  space: { lift: [0, 0, 0], gain: [1, 1, 1.02], sat: 1.06, con: .12, vig: .25 },
};

const DOWN = `uniform sampler2D t;uniform vec2 px;uniform float th;vec3 s(float x,float y){vec3 c=texture2D(t,vUv+vec2(x,y)*px).rgb;return (c.r>=0.&&c.g>=0.&&c.b>=0.)?min(c,vec3(40.)):vec3(0.);}
void main(){vec3 a=s(-1.,-1.)+s(1.,-1.)+s(-1.,1.)+s(1.,1.),b=s(-.5,-.5)*0.+s(0.,0.);vec3 r=a*.2+b*.2;if(th>0.){float l=max(r.r,max(r.g,r.b));r*=smoothstep(th*.55,th*2.4,l);r/=1.+l*.02;}gl_FragColor=vec4(r,1.);}`;
const UP = `uniform sampler2D t;uniform vec2 px;uniform float k;
#define S(x,y) texture2D(t,vUv+vec2(x,y)*px).rgb
void main(){vec3 r=S(0.,0.)*4.+(S(-1.,0.)+S(1.,0.)+S(0.,1.)+S(0.,-1.))*2.+S(-1.,-1.)+S(1.,-1.)+S(-1.,1.)+S(1.,1.);gl_FragColor=vec4(r/16.*k,1.);}`;
const DEP = `uniform sampler2D tZ;uniform vec2 nf;float lz(vec2 u){float z=texture2D(tZ,u).x*2.-1.;return 2.*nf.x*nf.y/(nf.y+nf.x-z*(nf.y-nf.x));}`;
const AO = `${DEP}${NOISE}uniform vec4 prj;uniform vec2 px;uniform float R,mx;
vec3 P(vec2 u){float z=lz(u);return vec3((u*2.-1.)*prj.xy*z,-z);}
void main(){vec3 p=P(vUv);if(-p.z>mx){gl_FragColor=vec4(1.);return;}
vec3 a=P(vUv+vec2(px.x,0.))-p,b=p-P(vUv-vec2(px.x,0.)),c=P(vUv+vec2(0.,px.y))-p,d=p-P(vUv-vec2(0.,px.y));
vec3 dx=abs(a.z)<abs(b.z)?a:b,dy=abs(c.z)<abs(d.z)?c:d,n=normalize(cross(dx,dy));
float r=R/(-p.z),an=h12(gl_FragCoord.xy)*6.283,o=0.;vec2 as=vec2(prj.y/prj.x,1.)/prj.y*.5;
for(int i=0;i<14;i++){float f=(float(i)+.5)/14.,g=an+float(i)*2.39996;vec2 u=vUv+vec2(cos(g),sin(g))*sqrt(f)*r*as;vec3 q=P(u)-p;float l=length(q);o+=max(0.,dot(n,q)/(l+1e-4)-.12)*smoothstep(R*1.6,R*.2,l);}
gl_FragColor=vec4(clamp(1.-o/14.*2.1,0.,1.));}`;
const BLUR = `${DEP}uniform sampler2D t;uniform vec2 d;void main(){float z=lz(vUv),s=0.,w=0.;for(int i=-3;i<=3;i++){vec2 u=vUv+d*float(i);float k=exp(-float(i*i)*.14)*exp(-abs(lz(u)-z)/(z*.03+.02));s+=texture2D(t,u).x*k;w+=k;}gl_FragColor=vec4(s/w);}`;
// ピントのぼけ（前後どちらも）。a=ぼけの大きさ
const COC = `${DEP}uniform sampler2D t;uniform vec3 fo;void main(){float z=lz(vUv);vec3 c=texture2D(t,vUv).rgb;c=(c.r>=0.&&c.g>=0.&&c.b>=0.)?min(c,vec3(30.)):vec3(0.);gl_FragColor=vec4(c,clamp((z-fo.x)/z*fo.y,-1.,1.));}`;
const BOK = `uniform sampler2D t;uniform vec2 px;uniform float R;void main(){vec4 c=texture2D(t,vUv);float me=abs(c.a);vec3 s=c.rgb;float w=1.;for(int i=1;i<44;i++){float f=float(i),r=sqrt(f/43.),g=f*2.39996;vec2 o=vec2(cos(g),sin(g))*r*R;vec4 q=texture2D(t,vUv+o*px);float k=smoothstep(r-.16,r+.02,abs(q.a));if(q.a>c.a)k*=smoothstep(0.,.12,max(me-r+.14,0.)+.02);k*=1.+min(dot(q.rgb,vec3(.33)),6.)*.3;s+=q.rgb*k;w+=k;}float e=me*2.;for(int i=0;i<4;i++){float g=float(i)*1.5708+.785;e+=abs(texture2D(t,vUv+vec2(cos(g),sin(g))*px*1.2).a);}gl_FragColor=vec4(s/w,e/6.);}`;
const RAY = `uniform sampler2D tZ,t;uniform vec2 s;uniform float stp,asp,m;float f(vec2 u){if(m>0.)return texture2D(t,u).x;if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)return 0.;vec2 q=(u-s)*vec2(asp,1.);return step(.99999,texture2D(tZ,u).x)*min(dot(texture2D(t,u).rgb,vec3(.33)),4.)*exp(-dot(q,q)*20.);}
void main(){vec2 d=(s-vUv)*stp/16.;vec2 u=vUv+d*(m>0.?0.:fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))));float a=0.;for(int i=0;i<16;i++){a+=f(u)*(m>0.?1.:1.-.03*float(i));u+=d;}gl_FragColor=vec4(a*.0625);}`;
const FIN = `uniform sampler2D tS,tB,tD,tA,tR;uniform vec3 lift,gain,flash,rayC;uniform float ex,bl,sat,con,vig,time,grain,aoK,dofK,rayK,fade,ca,flK;uniform vec2 res;${NOISE}
vec3 aces(vec3 v){v=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*v;vec3 a=v*(v+.0245786)-.000090537,b=v*(.983729*v+.432951)+.238081;return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b),0.,1.);}
vec3 ok(vec3 k){return (k.r>=0.&&k.g>=0.&&k.b>=0.)?k:vec3(0.);}
void main(){vec2 q=vUv-.5;vec3 c;if(ca>0.){vec2 o=q*dot(q,q)*ca;c=vec3(texture2D(tS,vUv-o).r,texture2D(tS,vUv).g,texture2D(tS,vUv+o).b);}else c=texture2D(tS,vUv).rgb;c=ok(c);
if(aoK>0.){float a=texture2D(tA,vUv).x;float l=dot(c,vec3(.33));c*=mix(1.,a,aoK*(1.-smoothstep(1.2,4.,l)));}
if(dofK>0.){vec4 d=texture2D(tD,vUv);c=mix(c,ok(d.rgb),smoothstep(.05,.22,d.a));}
c+=ok(texture2D(tB,vUv).rgb)*bl;if(rayK>0.)c+=rayC*texture2D(tR,vUv).x*rayK;
c*=1.-smoothstep(.12,.62,dot(q,q)*1.35)*vig*1.6;c=c*ex*gain+lift;float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,sat);c=aces(max(c,0.)*1.25);
c=mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c));c=mix(c,c*c*(3.-2.*c),con);c=mix(c,flash,flK);c*=1.-fade;
c+=(h12(gl_FragCoord.xy+fract(time*7.13)*311.)-.5)*grain;gl_FragColor=vec4(c,1.);}`;

export class Cine {
  constructor(el, o = {}) {
    this.el = el; this.o = o = { fov: 38, near: .1, far: 3000, exposure: 1, bloom: .5, threshold: 1.1, look: 'day', grain: .02, ao: .8, aoR: .8, aoFar: 80, dof: 0, rays: 0, shadow: 2048, ca: 0, minDist: 1, maxDist: 1e4, minPh: -.15, maxPh: 1.5, drag: true, zoom: true, ...o };
    const mob = matchMedia('(max-width:640px)').matches; const load = el.querySelector('.load');
    let r; try { r = this.r = new THREE.WebGLRenderer({ antialias: false, stencil: false, alpha: false, powerPreference: 'high-performance' }); } catch (e) { el.classList.add('cine'); if (load) load.textContent = 'この端末では3D表示が使えません（数字と説明は見られます）'; throw e; }
    r.toneMapping = THREE.NoToneMapping; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.setPixelRatio(1); r.info.autoReset = false; r.shadowMap.enabled = !!o.shadow; r.shadowMap.type = THREE.PCFSoftShadowMap;
    try { const g = r.getContext(), e = g.getExtension('WEBGL_debug_renderer_info'); this.gpu = e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : ''; this.soft = /basic render|swiftshader|llvmpipe|software/i.test(this.gpu); } catch (e) { }
    const q = +(new URLSearchParams(location.search).get('q') ?? NaN); this.lock = !isNaN(q); this.q = this.lock ? q : this.soft ? 0 : mob ? 2 : 3; this.half = !!r.extensions.get('EXT_color_buffer_float') || !!r.extensions.get('EXT_color_buffer_half_float');
    const cv = this.canvas = r.domElement; cv.className = 'cine-cv'; el.prepend(cv); el.classList.add('cine'); cv.addEventListener('webglcontextlost', e => { e.preventDefault(); this.lost = 1; if (o.lostUI !== false) this._lt = setTimeout(() => { const d = this._lo = document.createElement('div'); d.className = 'cine-lost'; d.innerHTML = '<p>3Dの表示が止まりました</p><button type="button">もう一度読みこむ</button>'; d.lastChild.onclick = () => location.reload(); el.appendChild(d); }, 2500); }); cv.addEventListener('webglcontextrestored', () => { this.lost = 0; clearTimeout(this._lt); this._lo?.remove(); this.resize(true); this.sky?.set({}, true); this._go(); });
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(o.fov, 1.6, o.near, o.far); this.t = 0; this.fns = []; this.tw = []; this.lbs = []; this.running = false; this.vis = true; this.tick = 0; this.slow = 0; this.flK = 0; this.fade = 0; this.shakeK = 0; this.speed = 1;
    this.mDown = fs(DOWN, { t: null, px: new THREE.Vector2(), th: 0 }); this.mUp = fs(UP, { t: null, px: new THREE.Vector2(), k: 1 }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
    const nf = { value: new THREE.Vector2() }, z = { value: null }; this.uz = z; this.unf = nf;
    this.mAO = fs(AO, { tZ: z, nf, prj: new THREE.Vector4(), px: new THREE.Vector2(), R: 1, mx: 80 }); this.mBl = fs(BLUR, { tZ: z, nf, t: null, d: new THREE.Vector2() }); this.mCoc = fs(COC, { tZ: z, nf, t: null, fo: V3(10, 1, 0) }); this.mBok = fs(BOK, { t: null, px: new THREE.Vector2(), R: 12 }); this.mRay = fs(RAY, { tZ: z, t: null, s: new THREE.Vector2(), stp: 1, asp: 1, m: 0 });
    this.mFin = fs(FIN, { tS: null, tB: null, tD: null, tA: null, tR: null, lift: V3(), gain: V3(1, 1, 1), flash: V3(1, 1, 1), rayC: V3(1, .9, .75), ex: 1, bl: .5, sat: 1, con: .1, vig: .3, time: 0, grain: .02, aoK: 0, dofK: 0, rayK: 0, fade: 0, ca: 0, flK: 0, res: new THREE.Vector2() });
    this.focus = null; this.look(o.look); this._cam(); this.resize(true);
    new ResizeObserver(() => this.resize()).observe(el); new IntersectionObserver(e => { this.vis = e[e.length - 1].isIntersecting; this._go(); }, { rootMargin: '80px' }).observe(el); document.addEventListener('visibilitychange', () => this._go());
    if (load) this.ready = () => { if (load.isConnected) { load.classList.add('off'); setTimeout(() => load.remove(), 700); } }; else this.ready = () => { };
  }
  look(k, dur = 0) { const L = typeof k === 'string' ? LOOKS[k] : k, u = this.mFin.uniforms, a = { l: u.lift.value.clone(), g: u.gain.value.clone(), s: u.sat.value, c: u.con.value, v: u.vig.value }, l = V3(...L.lift), g = V3(...L.gain), f = k => { u.lift.value.lerpVectors(a.l, l, k); u.gain.value.lerpVectors(a.g, g, k); u.sat.value = lerp(a.s, L.sat, k); u.con.value = lerp(a.c, L.con, k); u.vig.value = lerp(a.v, L.vig, k); }; dur ? this.tween(dur, f) : f(1); return this; }
  // ── 画質：3=すべて 2=ふつう 1=軽い 0=とても遅い端末
  setQ(q) { q = clamp(q, 0, 3); if (q === this.q) return; this.q = q; this.resize(true); this.onQ?.(q); }
  resize(force) {
    const el = this.el, cw = Math.max(2, el.clientWidth), ch = Math.max(2, el.clientHeight); if (!force && cw === this.cw && ch === this.ch) return; this.cw = cw; this.ch = ch; const q = this.q, d = window.devicePixelRatio || 1; let s = [Math.min(d, 1) * .6, Math.min(d, 1.1), Math.min(d, 1.6), Math.min(d, 2)][q]; const cap = [2.6e5, 8e5, 1.5e6, 2.8e6][q]; if (cw * ch * s * s > cap) s = Math.sqrt(cap / (cw * ch));
    const w = this.w = Math.max(2, Math.round(cw * s)), h = this.h = Math.max(2, Math.round(ch * s)); this.r.setSize(w, h, false); (this.rts || []).forEach(t => { t.depthTexture?.dispose(); t.dispose(); }); const type = this.half ? THREE.HalfFloatType : THREE.UnsignedByteType, mk = (a, b, o = {}) => new THREE.WebGLRenderTarget(Math.max(2, Math.round(a)), Math.max(2, Math.round(b)), { type, depthBuffer: false, ...o });
    this.rt = mk(w, h, { depthBuffer: true, samples: q >= 1 ? 4 : 0 }); this.rt.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); this.mips = []; let a = w, b = h; for (let i = 0; i < (q >= 1 ? 6 : 4); i++) { a /= 2; b /= 2; this.mips.push(mk(a, b)); } const R8 = { type: THREE.UnsignedByteType }; this.a1 = mk(w / 2, h / 2, R8); this.a2 = mk(w / 2, h / 2, R8); this.c1 = mk(w / 2, h / 2); this.c2 = mk(w / 2, h / 2); this.ry = mk(w / 4, h / 4); this.ry2 = mk(w / 4, h / 4); this.rts = [this.rt, this.ry2, this.a1, this.a2, this.c1, this.c2, this.ry, ...this.mips]; this.cam.aspect = cw / ch; this._fit(); this.onResize?.(cw, ch); if (!this.running) this.draw(0);
  }
  _fit() { const a = this.cam.aspect, f = this.fov ?? this.o.fov, base = this.o.wide ?? 1.25, half = Math.tan(f * Math.PI / 360); this.cam.fov = a < base ? Math.min(78, Math.atan(half * Math.pow(base / a, this.o.squeeze ?? .62)) * 360 / Math.PI) : f; this.cam.updateProjectionMatrix(); }
  // ── 太陽の光と影。area=影をつける広さ
  sun(dir = [.5, .8, .4], color = 0xfff1dc, power = 3.2, area = 30, center = [0, 0, 0]) {
    let L = this.sunL; if (!L) { L = this.sunL = new THREE.DirectionalLight(); this.scene.add(L, L.target); if (this.o.shadow) { L.castShadow = true; const n = this.q >= 2 ? this.o.shadow : 1024; L.shadow.mapSize.set(n, n); L.shadow.bias = -.0003; } } L.color.set(color); L.intensity = power; this.sunDir = V3(...dir).normalize(); const c = V3(...center); L.target.position.copy(c); L.position.copy(c).addScaledVector(this.sunDir, area * 2.4); L.target.updateMatrixWorld();
    if (this.o.shadow) { const s = L.shadow.camera; s.left = s.bottom = -area; s.right = s.top = area; s.near = area * .2; s.far = area * 5.2; s.updateProjectionMatrix(); L.shadow.normalBias = area / 900; L.shadow.radius = 2.4; L.shadow.needsUpdate = true; } return L;
  }
  // 空の色から、まわりの光（反射）を作る。sky.js の Sky か、色の並び [上,横,下] を渡す
  env(src, k = 1) {
    const g = new THREE.PMREMGenerator(this.r); let sc; if (Array.isArray(src)) { sc = new THREE.Scene(); const [a, b, c] = src.map(lin); sc.add(new THREE.Mesh(new THREE.SphereGeometry(10, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, uniforms: { a: { value: a }, b: { value: b }, c: { value: c } }, vertexShader: 'varying vec3 p;void main(){p=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec3 p;uniform vec3 a,b,c;void main(){float y=normalize(p).y;vec3 k=y>0.?mix(b,a,pow(y,.55)):mix(b,c,pow(-y,.35));k+=vec3(5.)*smoothstep(.93,.97,dot(normalize(p),normalize(vec3(.5,.75,.4))))+vec3(1.6)*smoothstep(.86,.9,dot(normalize(p),normalize(vec3(-.8,.35,.3))));gl_FragColor=vec4(k,1.);}' }))); } else sc = src;
    const old = this._env, rt = g.fromScene(sc, 0, .1, 100); this._env = rt; this.scene.environment = rt.texture; this.envK(k); old?.dispose(); g.dispose(); return this;
  }
  envK(k) { this._ek = k; this.scene.traverse(o => { if (o.material && !Array.isArray(o.material) && 'envMapIntensity' in o.material) { o.material.userData.ek ??= o.material.envMapIntensity; o.material.envMapIntensity = o.material.userData.ek * k; } }); return this; }
  // ── カメラ：指で回す・近づく・決めた場所へなめらかに移る
  _cam() {
    this.c0 = { tgt: V3(), dist: 10, th: .5, ph: .35 }; this.c1_ = { tgt: V3(), dist: 10, th: .5, ph: .35 }; this.par = new THREE.Vector2(); const el = this.canvas, P = new Map(); let pd = 0; el.style.touchAction = this.o.touch || 'pan-y'; if (!this.o.drag) return;
    el.addEventListener('pointerdown', e => { P.set(e.pointerId, [e.clientX, e.clientY]); if (P.size === 2) { const a = [...P.values()]; pd = Math.hypot(a[0][0] - a[1][0], a[0][1] - a[1][1]); } this.held = 1; });
    addEventListener('pointermove', e => { const p = P.get(e.pointerId); if (!p || this.noDrag) return; const g = this.c1_, dx = e.clientX - p[0], dy = e.clientY - p[1]; p[0] = e.clientX; p[1] = e.clientY; if (P.size === 2) { const a = [...P.values()], d = Math.hypot(a[0][0] - a[1][0], a[0][1] - a[1][1]); if (pd) this.dolly(pd / d); pd = d; return; } this.user = 1; this.idle = 0; g.th -= dx * .0062; g.ph = clamp(g.ph + dy * .0046, this.o.minPh, this.o.maxPh); });
    const up = e => { P.delete(e.pointerId); if (!P.size) this.held = 0; }; addEventListener('pointerup', up); addEventListener('pointercancel', up);
    if (this.o.zoom) { el.addEventListener('wheel', e => { if (!e.ctrlKey && !this.o.wheel) return; e.preventDefault(); this.dolly(e.deltaY > 0 ? 1.12 : .89); }, { passive: false }); const z = document.createElement('div'); z.className = 'cine-zoom'; z.innerHTML = '<button type="button" aria-label="近づく">＋</button><button type="button" aria-label="離れる">－</button>'; this.el.appendChild(z); z.children[0].onclick = () => this.dolly(.78); z.children[1].onclick = () => this.dolly(1.28); }
  }
  dolly(k) { this.c1_.dist = clamp(this.c1_.dist * k, this.o.minDist, this.o.maxDist); this.user = 1; }
  // 目的地。snap=すぐ移る。k=移る速さ（大きいほど速い）。spin=ゆっくり回り続ける速さ
  view(v, { snap = false, k = 2.6, spin = 0 } = {}) { const g = this.c1_; if (v.tgt) g.tgt.set(...(v.tgt.isVector3 ? v.tgt.toArray() : v.tgt)); for (const n of ['dist', 'th', 'ph']) if (v[n] != null) g[n] = v[n]; if (v.fov) this.fovT = v.fov; this.ck = k; this.spin = spin; if (!snap) { const d = (this.c0.th - g.th) % (Math.PI * 2); this.c0.th = g.th + (d > Math.PI ? d - Math.PI * 2 : d < -Math.PI ? d + Math.PI * 2 : d); } if (snap || reduced()) { this._fd = 0; this.c0.tgt.copy(g.tgt); this.c0.dist = g.dist; this.c0.th = g.th; this.c0.ph = g.ph; if (v.fov) { this.fov = v.fov; this._fit(); } } return this; }
  shake(k = 1) { if (!reduced()) this.shakeK = Math.max(this.shakeK, k); }
  _camStep(dt) {
    if (this.fovT && Math.abs((this.fov ?? this.o.fov) - this.fovT) > .02) { this.fov = damp(this.fov ?? this.o.fov, this.fovT, this.ck || 2.6, dt); this._fit(); } if (this.free) { this.free(this.cam, dt, this.t); } else { const a = this.c0, g = this.c1_, k = this.ck || 2.6; if (this.spin && !this.held && !reduced()) g.th += this.spin * dt; a.tgt.lerp(g.tgt, 1 - Math.exp(-k * dt)); a.dist = Math.exp(damp(Math.log(a.dist), Math.log(g.dist), k, dt)); a.th = damp(a.th, g.th, this.held ? 14 : k * 1.3, dt); a.ph = damp(a.ph, g.ph, this.held ? 14 : k * 1.3, dt); const c = Math.cos(a.ph); this.cam.position.set(a.tgt.x + Math.sin(a.th) * c * a.dist, a.tgt.y + Math.sin(a.ph) * a.dist, a.tgt.z + Math.cos(a.th) * c * a.dist); this.cam.lookAt(a.tgt); if (this.floor != null) { const y = typeof this.floor === 'function' ? this.floor(this.cam.position.x, this.cam.position.z) : this.floor; if (this.cam.position.y < y) { this.cam.position.y = y; this.cam.lookAt(a.tgt); } } }
    if (this.shakeK > .001) { const s = this.shakeK * .012 * (this.free ? 1 : 1), t = this.t; this.cam.rotateX(Math.sin(t * 71) * s); this.cam.rotateY(Math.sin(t * 57 + 1) * s); this.shakeK *= Math.exp(-4 * dt); }
  }
  // ── 動き：dur秒かけて f(0→1)。止める関数を返す。await もできる（.done）
  tween(dur, f, { e = ease.io, delay = 0, end } = {}) { const o = { t: -delay, dur, f, e, end }; o.done = new Promise(r => o.res = r); this.tw.push(o); if (delay <= 0) f(e(0)); this._go(); const stop = () => { o.dead = 1; o.res(); }; stop.done = o.done; return stop; }
  wait(s) { return this.tween(s, () => { }).done; }
  flash(col = 0xffffff, k = .9, dur = .5) { if (reduced()) k *= .3; this.mFin.uniforms.flash.value.copy(lin(col)); this.tween(dur, x => this.flK = k * (1 - x), { e: ease.out }); }
  fadeTo(v, dur = .5) { const a = this.fade; return this.tween(dur, k => this.fade = lerp(a, v, k)).done; }
  // ── 名札：3Dの点に付く文字。重なったら、奥のものを消す
  label(text, pos, { cls = '', obj = null, dy = 0, line = false, html = false } = {}) { const d = document.createElement('div'); d.className = 'cine-l ' + cls; d.innerHTML = '<span></span>'; const s = d.firstChild; html ? s.innerHTML = text : s.textContent = text; if (line) d.classList.add('ln'); this.el.appendChild(d); const L = { d, s, p: Array.isArray(pos) ? V3(...pos) : pos || V3(), obj, dy, on: true, pr: this.lbs.length, set: t => { if (s.textContent !== t) { s.textContent = t; L.w = 0; } return L; }, show: v => { L.on = v; if (!v) d.classList.remove('on'); return L; }, remove: () => { d.remove(); this.lbs.splice(this.lbs.indexOf(L), 1); } }; this.lbs.push(L); return L; }
  _labels() {
    const v = this._lv ||= V3(), A = []; for (const L of this.lbs) { if (!L.on) continue; if (L.obj) { L.obj.updateWorldMatrix(true, false); v.copy(L.p).applyMatrix4(L.obj.matrixWorld); } else v.copy(L.p); v.y += L.dy; const z = v.distanceTo(this.cam.position); v.project(this.cam); if (v.z > 1 || Math.abs(v.x) > 1.05 || Math.abs(v.y) > 1.1) { L.d.classList.remove('on'); continue; } if (!L.w) { L.w = L.s.offsetWidth; L.h = L.s.offsetHeight; } let x = (v.x * .5 + .5) * this.cw, y = (-v.y * .5 + .5) * this.ch; x = clamp(x, L.w / 2 + 6, this.cw - L.w / 2 - 6); A.push([z, L, x, y]); }
    A.sort((a, b) => (b[1].key ? 1 : 0) - (a[1].key ? 1 : 0) || a[0] - b[0]); const B = []; for (const [, L, x, y] of A) { const h = L.h, r = [x - L.w / 2 - 3, y - h - (L.d.classList.contains('ln') ? 26 : 0) - 2, x + L.w / 2 + 3, y + 2]; const hit = r[1] < 2 || B.some(b => r[0] < b[2] && r[2] > b[0] && r[1] < b[3] && r[3] > b[1]); L.d.classList.toggle('on', !hit); if (!hit) { B.push(r); L.d.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; } }
  }
  // 画面の点 → 3Dの線（押したものを調べる）
  ray(e) { const b = this.canvas.getBoundingClientRect(), R = this._rc ||= new THREE.Raycaster(); R.setFromCamera(new THREE.Vector2((e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2), this.cam); return R; }
  // 動かさずに押したとき（回す操作と区別する）
  tap(fn) { let p = null; this.canvas.addEventListener('pointerdown', e => p = [e.clientX, e.clientY, performance.now()]); this.canvas.addEventListener('pointerup', e => { if (p && Math.hypot(e.clientX - p[0], e.clientY - p[1]) < 9 && performance.now() - p[2] < 600) fn(this.ray(e), e); p = null; }); return this; }
  on(f) { this.fns.push(f); return this; }
  calm(sec = 3) { this.calmT = Math.max(this.calmT || 0, performance.now() + sec * 1000); return this; }   // 場面の切りかえ・読みこみの間は、画質の自動調整を休む
  start() { this.q0 ??= this.q; this.want = true; this.calm(5); this.ready(); this._go(); return this; }
  stop() { this.want = false; }
  _go() { const go = this.want && this.vis && !document.hidden && !this.lost; if (go && !this.running) { this.running = true; this.last = performance.now(); requestAnimationFrame(this._f ||= n => this._frame(n)); } else if (!go) this.running = false; }
  _frame(n) {
    if (!this.running) return; const raw = (n - this.last) / 1000; this.last = n; const dt = Math.min(.05, Math.max(0, raw)) * this.speed; this.step(dt); this.draw(dt); requestAnimationFrame(this._f);
    // 遅ければ画質を下げる（影やにじみは最後まで残す）
    if (!document.hidden && raw > 0 && raw < .5) { const lim = Math.min(raw, this.ms ? this.ms * .003 + .01 : raw); this.ms = this.ms ? this.ms * .95 + lim * 50 : raw * 1000; if (this.calmT > performance.now()) this.tick = 0; else if (!this.lock && ++this.tick > 50) { if (this.q > 0 && this.ms > [0, 44, 31, 27][this.q]) { if (this.upT && performance.now() - this.upT < 20000) this.upd = 1; this.tick = 0; this.ms = 0; this.setQ(this.q - 1); this.draw(0); } else if (this.tick > 350) { this.tick = 51; if (this.ms < 17.6 && this.q < this.q0 && !this.upd) { this.upT = performance.now(); this.ms = 0; this.tick = 0; this.calm(1); this.setQ(this.q + 1); this.draw(0); } } } }
  }
  step(dt) { this.t += dt; for (let i = 0; i < this.tw.length; i++) { const o = this.tw[i]; if (o.dead) { this.tw.splice(i--, 1); continue; } o.t += dt; if (o.t < 0) continue; const k = clamp(o.t / o.dur); o.f(o.e(k)); if (k >= 1) { this.tw.splice(this.tw.indexOf(o), 1); i--; o.end?.(); o.res(); } } for (const f of this.fns) f(dt, this.t); this._camStep(dt); }
  draw(dt = 0) {
    const r = this.r, q = this.q, o = this.o, c = this.cam; if (this.lost || !this.rt) return; r.info.reset(); c.updateMatrixWorld(); for (const f of this.pre || []) f(r, c); r.setRenderTarget(this.rt); r.render(this.scene, c); this.tris = r.info.render.triangles; this.calls = r.info.render.calls; this.uz.value = this.rt.depthTexture; this.unf.value.set(c.near, c.far); const T = this.rt.texture, F = this.mFin.uniforms, dn = (a, b, th) => { const u = this.mDown.uniforms; u.t.value = a.texture; u.px.value.set(1 / a.width, 1 / a.height); u.th.value = th; pass(r, this.mDown, b); };
    const ao = o.ao > 0 && q >= 2; if (ao) { const u = this.mAO.uniforms, f = Math.tan(c.fov * Math.PI / 360); u.prj.value.set(f * c.aspect, f, 0, 0); u.px.value.set(1 / this.a1.width, 1 / this.a1.height); u.R.value = o.aoR; u.mx.value = o.aoFar; pass(r, this.mAO, this.a1); const b = this.mBl.uniforms; b.t.value = this.a1.texture; b.d.value.set(1 / this.a1.width, 0); pass(r, this.mBl, this.a2); b.t.value = this.a2.texture; b.d.value.set(0, 1 / this.a1.height); pass(r, this.mBl, this.a1); }
    const df = o.dof > 0 && q >= 2; if (df) { const fd = this.focus == null ? this.free ? 10 : this.c0.dist : this.focus.isVector3 ? this.focus.distanceTo(c.position) : this.focus, u = this.mCoc.uniforms; u.t.value = T; u.fo.value.set(this._fd = this._fd ? damp(this._fd, fd, 5, dt || .016) : fd, o.dof * 3, 0); pass(r, this.mCoc, this.c1); const b = this.mBok.uniforms; b.t.value = this.c1.texture; b.px.value.set(1 / this.c1.width, 1 / this.c1.height); b.R.value = this.h * .011; pass(r, this.mBok, this.c2); }
    const M = this.mips; dn(this.rt, M[0], o.threshold / (o.exposure || 1)); for (let i = 1; i < M.length; i++) dn(M[i - 1], M[i], 0); for (let i = M.length - 1; i > 0; i--) { const u = this.mUp.uniforms; u.t.value = M[i].texture; u.px.value.set(1 / M[i].width, 1 / M[i].height); u.k.value = .85; const ac = r.autoClear; r.autoClear = false; pass(r, this.mUp, M[i - 1]); r.autoClear = ac; }
    let ry = 0; if (o.rays > 0 && q >= 1 && this.sunDir) { const p = (this._sp ||= V3()).copy(this.sunDir).multiplyScalar(c.far * .5).add(c.position).project(c); if (p.z < 1) { const e = Math.max(Math.abs(p.x), Math.abs(p.y)); ry = o.rays * (1 - smooth(1, 1.7, e)); if (ry > .003) { const u = this.mRay.uniforms; u.t.value = M[0].texture; u.s.value.set(p.x * .5 + .5, p.y * .5 + .5); u.asp.value = c.aspect; u.m.value = 0; u.stp.value = .9; pass(r, this.mRay, this.ry); u.m.value = 1; u.t.value = this.ry.texture; u.stp.value = .1; pass(r, this.mRay, this.ry2); u.t.value = this.ry2.texture; u.stp.value = .03; pass(r, this.mRay, this.ry); } } }
    F.tS.value = T; F.tB.value = M[0].texture; F.tD.value = this.c2.texture; F.tA.value = this.a1.texture; F.tR.value = this.ry.texture; F.ex.value = o.exposure; F.bl.value = o.bloom / M.length; F.time.value = this.t % 97; F.grain.value = o.grain; F.aoK.value = ao ? o.ao : 0; F.dofK.value = df ? 1 : 0; F.rayK.value = ry; F.fade.value = this.fade; F.flK.value = this.flK; F.ca.value = q >= 2 ? o.ca : 0; F.res.value.set(this.w, this.h); pass(r, this.mFin, null); if (this.lbs.length) this._labels();
  }
}
