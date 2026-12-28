// バーベルと続く道の3D：GPUで先に焼いておく物（2026-12-27 担当B。旅館版 choba3d-bake.js の写し）
//  1 模様（木目・漆・焼きもの・料理）……色とでこぼことざらつきを、その場で計算して描く
//  2 まわりの景色の絵（つやのある物に映る）……ざらつきごとに、だんだんぼかした8枚
//  3 光の焼きこみ……たくさんの向きから影を取って、頂点ごとに足していく。やわらかい影と、料理をすけて通る光ができる
// どれも yield しながら少しずつ進める（画面を止めない）
import { THREE, abs } from './bar3d-geo.js';
import { LIB, TRI, ENV_N, V3, V4, u, raw } from './bar3d-core.js';
export const PAT = LIB + `
float hp(vec2 i,vec2 p){return h2(mod(i,p)+.5);}
float pn(vec2 x,vec2 p){vec2 i=floor(x),f=fract(x);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(hp(i,p),hp(i+vec2(1.,0.),p),f.x),mix(hp(i+vec2(0.,1.),p),hp(i+vec2(1.,1.),p),f.x),f.y);}
float pn(vec2 x,float p){return pn(x,vec2(p));}
float pf(vec2 x,vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*pn(x,p);x*=2.;p*=2.;a*=.5;}return s;}
float pf(vec2 x,float p){return pf(x,vec2(p));}
vec3 vo(vec2 x,vec2 p){vec2 n=floor(x),f=fract(x);float a=9.,b=9.;float id=0.;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){vec2 g=vec2(float(i),float(j)),o=vec2(hp(n+g,p),hp(n+g+37.,p));vec2 r=g+o-f;float d=dot(r,r);if(d<a){b=a;a=d;id=hp(n+g+71.,p);}else if(d<b)b=d;}return vec3(sqrt(a),sqrt(b),id);}
float ss(float a,float b,float x){return smoothstep(a,b,x);}
float ln(float x,float w){return exp(-x*x/(w*w));}
vec3 hx(int c){return vec3(float(c>>16&255),float(c>>8&255),float(c&255))/255.;}
in vec2 vU;out vec4 o0;uniform int uK;uniform float uMd;uniform vec4 uP;
struct Q{vec3 c;float h,r,a,m;}; // 色, 高さ, ざらつき, くぼみの暗さ, 印
`;
// 出す絵は1回に1枚ずつ（1回に2枚へ描くと、Windowsでは描く時にシェーダーが作り直されて、画面が1〜2秒止まる）
const END = `void main(){Q q=Q(vec3(1.),0.,.5,1.,0.);pat(vU,q);o0=uMd<.5?vec4(sqrt(clamp(q.c,0.,1.)),q.m):vec4(q.h,q.r,q.a,1.);}`;
const F_NRM = LIB + `uniform sampler2D uA;uniform vec4 uP;in vec2 vU;out vec4 o;float h(ivec2 p,ivec2 s){return texelFetch(uA,(p+s)%s,0).r;}void main(){ivec2 p=ivec2(gl_FragCoord.xy),s=textureSize(uA,0);float k=uP.x*float(s.x);
 vec2 g=vec2(h(p+ivec2(1,0),s)-h(p-ivec2(1,0),s),h(p+ivec2(0,1),s)-h(p-ivec2(0,1),s))*.5*k;vec3 n=normalize(vec3(-g,1.));vec4 b=texelFetch(uA,p,0);o=vec4(n.xy*.5+.5,b.g,b.b);}`;
/* ── 1 模様 ── */
export class TexSet {
  // size＝1枚の大きさ n＝枚数
  constructor(v, size, n) {
    const T = THREE, mk = () => { const t = new T.WebGLArrayRenderTarget(size, size, n, { depthBuffer: false }); const x = t.texture; x.format = T.RGBAFormat; x.type = T.UnsignedByteType; x.minFilter = T.LinearMipmapLinearFilter; x.magFilter = T.LinearFilter; x.wrapS = x.wrapT = T.RepeatWrapping; x.generateMipmaps = false; x.anisotropy = v.lite ? 1 : 4; t.depthBuffer = false; return t; };
    this.v = v; this.a = mk(); this.n = mk(); this.sz = size; this.tmp = new T.WebGLRenderTarget(size, size, { type: T.HalfFloatType, format: T.RGBAFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthBuffer: false }); const U = { uA: u(this.tmp.texture), uP: u(V4(1)) }; this.mn = raw(TRI, F_NRM, U, { depthTest: false, depthWrite: false, blending: T.NoBlending }); this.P = U; this.ms = [];
  }
  // 模様の組：code＝GLSL の pat(vec2 u,inout Q q)。uK で場合分け
  // ks＝その組の中の、使う番号だけ（長いシェーダーは組み立てに何秒もかかるので、分けて同時に組み立てる）
  prog(code, ks) { if (ks) { const i = code.indexOf(' if(uK==0)'), B = code.slice(i, code.lastIndexOf('}')).split(/\n else (?=if\(uK==|\{)/); code = code.slice(0, i) + ks.map(k => (k === B.length - 1 ? `if(uK==${k})` : '') + B[k]).join('\n') + '}'; } const m = raw(TRI, PAT + code + END, { uK: u(0), uMd: u(0), uP: u(V4()) }, { depthTest: false, depthWrite: false, blending: THREE.NoBlending }); this.ms.push(m); return m; }
  // 組を、いくつかの小さなシェーダーに分ける：G=[[番号…],…] → 番号ごとの材質
  split(code, G) { const o = []; for (const g of G) { const m = this.prog(code, g); for (const k of g) o[k] = m; } return o; }
  get mats() { return [this.mn, ...this.ms]; }
  // L=[[番号, 組, uK, でこぼこの強さ, uP],…]
  *paint(L) { const { v, Q = this.v.Q } = this, r = v.rd; for (const [i, m, k, b = .02, p] of L) { m.uniforms.uK.value = k; if (p) m.uniforms.uP.value.set(...p); m.uniforms.uMd.value = 0; Q.draw(r, m, this.a, i); m.uniforms.uMd.value = 1; Q.draw(r, m, this.tmp); this.P.uP.value.set(b, 0, 0, 0); Q.draw(r, this.mn, this.n, i); r.setRenderTarget(null); yield 1; } }
  mips() { const { gl, rd } = this.v; for (const t of [this.a, this.n]) { const x = rd.properties.get(t.texture).__webglTexture; rd.state.bindTexture(gl.TEXTURE_2D_ARRAY, x); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); rd.state.unbindTexture(); } }
  done() { this.tmp.dispose(); for (const m of this.mats) m.dispose(); }
  free() { this.a.dispose(); this.n.dispose(); }
}
/* 1枚だけの大きな模様（けやきの台・お膳の絵）。rgb＋a＝印、向き＋ざらつき の2枚 */
export class TexOne {
  constructor(v, w, h, code) { const T = THREE, o = { format: T.RGBAFormat, type: T.UnsignedByteType, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, generateMipmaps: true, depthBuffer: false, wrapS: T.RepeatWrapping, wrapT: T.RepeatWrapping, anisotropy: v.lite ? 1 : 8 }; this.v = v; this.a = new T.WebGLRenderTarget(w, h, o); this.n = new T.WebGLRenderTarget(w, h, o); this.tmp = new T.WebGLRenderTarget(w, h, { type: T.HalfFloatType, format: T.RGBAFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthBuffer: false }); const q = { depthTest: false, depthWrite: false, blending: T.NoBlending }, U = { uA: u(this.tmp.texture), uP: u(V4(1)) }; this.P = U; this.m = raw(TRI, PAT + code + END, { uK: u(0), uMd: u(0), uP: u(V4()) }, q); this.mn = raw(TRI, F_NRM, U, q); }
  get mats() { return [this.m, this.mn]; }
  *paint(k = 0, b = .02, p) { const r = this.v.rd, Q = this.v.Q; this.m.uniforms.uK.value = k; if (p) this.m.uniforms.uP.value.set(...p); this.P.uP.value.set(b, 0, 0, 0); this.m.uniforms.uMd.value = 0; Q.draw(r, this.m, this.a); yield 1; this.m.uniforms.uMd.value = 1; Q.draw(r, this.m, this.tmp); yield 1; Q.draw(r, this.mn, this.n); r.setRenderTarget(null); yield 1; }
  done() { this.tmp.dispose(); for (const m of this.mats) m.dispose(); }
  free() { this.a.dispose(); this.n.dispose(); }
}
/* ── 2 まわりの景色の絵：code＝GLSL の vec4 sky(vec3 d)。4つの光の組の強さを返す ── */
export class Env {
  constructor(v, code, size) {
    const T = THREE, t = this.t = new T.WebGLArrayRenderTarget(size, size, ENV_N, { depthBuffer: false }), x = t.texture; x.format = T.RGBAFormat; x.type = T.HalfFloatType; x.minFilter = x.magFilter = T.LinearFilter; x.generateMipmaps = false; t.depthBuffer = false; this.v = v; const o = { depthTest: false, depthWrite: false, blending: T.NoBlending };
    this.a = raw(TRI, LIB + code + `in vec2 vU;out vec4 o;uniform vec4 uP;void main(){vec4 s=vec4(0.);for(int i=0;i<4;i++){vec2 q=gl_FragCoord.xy+(vec2(float(i&1),float(i>>1))-.5)*.5;s+=sky(octD(q*uP.x));}o=min(s*.25,vec4(60.));}`, { uP: u(V4(1 / size)) }, o);
    this.b = raw(TRI, LIB + `uniform sampler2DArray uI;uniform vec4 uP;in vec2 vU;out vec4 o;void main(){vec3 n=octD(gl_FragCoord.xy*uP.x),t=normalize(cross(n,abs(n.y)<.9?vec3(0.,1.,0.):vec3(1.,0.,0.))),b=cross(n,t);vec4 s=vec4(0.);float w=0.;for(int i=0;i<40;i++){float f=(float(i)+.5)/40.,a=float(i)*2.39996+uP.w,r=sqrt(-2.*log(1.-f*.985))*uP.z;vec3 d=normalize(n+(t*cos(a)+b*sin(a))*tan(min(r,1.35)));s+=textureLod(uI,vec3(octE(d),uP.y),0.);w+=1.;}o=s/w;}`, { uI: u(null), uP: u(V4()) }, o);
    this.cpm = raw(TRI, LIB + `uniform sampler2DArray uI;uniform float uL;out vec4 o;void main(){o=texelFetch(uI,ivec3(ivec2(gl_FragCoord.xy),int(uL)),0);}`, { uI: u(null), uL: u(0) }, o);
  }
  get mats() { return [this.a, this.b, this.cpm]; }
  // ざらつき ro の、映りこみの広がり（角度）
  *bake() {
    const { v } = this, r = v.rd, sz = this.t.width, T = THREE, sg = i => 1.05 * (i / (ENV_N - 1)) ** 2 * 1.0; v.Q.draw(r, this.a, this.t, 0); r.setRenderTarget(null); yield 1;
    // 前の段の絵を読んで、つぎの段へ書く（同じ配列の別の段なので、いったん写しを作る）
    const cp = new T.WebGLArrayRenderTarget(sz, sz, ENV_N, { depthBuffer: false }), x = cp.texture; x.format = T.RGBAFormat; x.type = T.HalfFloatType; x.minFilter = x.magFilter = T.LinearFilter; x.generateMipmaps = false; cp.depthBuffer = false; v.Q.draw(r, this.a, cp, 0); for (let i = 1; i < ENV_N; i++) { const s = Math.sqrt(Math.max(0, sg(i) ** 2 - sg(i - 1) ** 2)); this.b.uniforms.uI.value = cp.texture; this.b.uniforms.uP.value.set(1 / sz, i - 1, s, i * 1.7); v.Q.draw(r, this.b, this.t, i); this.b.uniforms.uI.value = this.t.texture; if (i < ENV_N - 1) { this.cpm.uniforms.uI.value = this.t.texture; this.cpm.uniforms.uL.value = i; v.Q.draw(r, this.cpm, cp, i); } r.setRenderTarget(null); yield 1; } cp.dispose();
  }
  done() { for (const m of this.mats) m.dispose(); }
  free() { this.t.dispose(); }
}
/* ── 3 光の焼きこみ ──
   samples=[{ g:0〜3 光の組, w:強さ, d:[光の来る向き] } または { g, w, p:[光の場所], a:[向き] }]
   tiles＝部品ごとに分けて焼く時の [まん中x,y,z, 半径]（お膳。皿ごとに、ほかの皿の影は入れない）。なければ全体で1つ */
const PROJ = `uniform vec4 uTi[24],uLp;uniform vec3 uAx,uAy,uAz;uniform float uN;
vec3 pj(vec3 p,int k){vec4 T=uTi[uN>1.5?k:0];vec3 q;if(uLp.w>.5){vec3 v=p-uLp.xyz;float d=length(v);v/=d;vec3 l=vec3(dot(v,uAx),dot(v,uAy),dot(v,uAz));q=vec3(l.xy/(1.05+l.z),d/T.w);if(l.z<-.25)q.x=9.;}else{vec3 v=(p-T.xyz)/T.w;q=vec3(dot(v,uAx),dot(v,uAy),.5-.5*dot(v,uAz));}
 float n=uN>1.5?float(k):0.;vec2 t=vec2(mod(n,uN),floor(n/uN));return vec3(((clamp(q.xy,-9.,9.)*.5+.5)+t)/uN,q.z);}
`;
export class LightBake {
  constructor(v, { size = 1024, sss = false } = {}) {
    const T = THREE; this.v = v; this.sss = sss; this.sz = size; const d = new T.DepthTexture(size, size, T.UnsignedIntType); d.minFilter = d.magFilter = T.NearestFilter; this.dt = new T.WebGLRenderTarget(size, size, { type: T.UnsignedByteType, depthTexture: d, depthBuffer: true }); const U = this.U = { uTi: u(Array.from({ length: 24 }, () => V4(0, 0, 0, 1))), uLp: u(V4()), uAx: u(V3()), uAy: u(V3()), uAz: u(V3()), uN: u(1), uD: u(d), uGw: u(V4()), uBi: u(.012), uRad: u(1) };
    this.md = raw(PROJ + `in vec3 position;in vec4 aI;void main(){int k=int(aI.x*255.+.5);vec3 q=pj(position,k);gl_Position=aI.y*255.>200.||q.x>8.?vec4(3.,3.,3.,1.):vec4(q*2.-1.,1.);}`, `out vec4 o;void main(){o=vec4(1.);}`, U, { side: T.DoubleSide, blending: T.NoBlending });
    // 点ごとの光：場所と向きを絵にして送り、1枚の絵として足していく
    U.uPo = u(null); U.uNo = u(null); this.mp = raw(TRI, LIB + PROJ + `uniform sampler2D uD,uPo,uNo;uniform vec4 uGw;uniform float uBi,uRad;in vec2 vU;layout(location=0) out vec4 o0;layout(location=1) out vec4 o1;
void main(){ivec2 px=ivec2(gl_FragCoord.xy);vec4 A=texelFetch(uPo,px,0),B=texelFetch(uNo,px,0);if(A.w<-.5)discard;vec3 vP=A.xyz,vN=normalize(B.xyz*2.-1.);int k=int(A.w+.5);vec4 T=uTi[uN>1.5?k:0];float b=uBi*T.w;vec3 L=uAz;float at=1.;if(uLp.w>.5){vec3 l=uLp.xyz-vP;float d2=dot(l,l);at=1./(d2+uRad);L=l/sqrt(d2);}float nl=dot(vN,L);vec3 q=pj(vP+vN*b,k);float s=0.,z=0.;vec2 r=1./vec2(textureSize(uD,0));for(int i=0;i<4;i++){float d=textureLod(uD,q.xy+(vec2(float(i&1),float(i>>1))-.5)*r*1.4,0.).r;s+=step(q.z-.0006,d);z+=max(q.z-d,0.);}s*=.25;z*=.25;
 o0=uGw*(max(nl,0.)*s*at);float th=z*T.w*(uLp.w>.5?1.:2.),l=mix(.015,.55,B.a*B.a);o1=uGw*(at*exp(-th/l)*(.35+.65*max(nl*.6+.4,0.)));}`, U, { depthTest: false, depthWrite: false, blending: T.CustomBlending, blendEquation: T.AddEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor, transparent: true });
    this.s1 = new T.Scene(); this.c = new T.Camera(); this.m1 = new T.Mesh(new T.BufferGeometry(), this.md); this.m1.frustumCulled = false; this.s1.add(this.m1);
  }
  // g＝光を受ける点（position・aN・aI・aM・nv） occ＝影を落とす形 → { a: 明るさの絵, b: すけた光の絵 }。1行は512点
  *vert(g, samples, { tiles = null, c = [0, 0, 0], r = 10, bias = .008, rad = .5, occ = null } = {}) {
    const T = THREE, v = this.v, rd = v.rd, U = this.U, n = g.nv, W = 512, H = Math.ceil(n / W), A = g.attributes, P = A.position.array, N = A.aN.array, I = A.aI.array, M = A.aM.array, F = new Float32Array(W * H * 4), B = new Uint8Array(W * H * 4); for (let i = 0; i < W * H; i++) { const j = i * 4, k = i * 3; if (i >= n) { F[j + 3] = -1; continue; } F[j] = P[k]; F[j + 1] = P[k + 1]; F[j + 2] = P[k + 2]; F[j + 3] = I[j]; B[j] = N[j] + 128; B[j + 1] = N[j + 1] + 128; B[j + 2] = N[j + 2] + 128; B[j + 3] = M[j + 3]; if ((i & 65535) === 65535) yield; }
    const dt = (a, ty) => { const t = new T.DataTexture(a, W, H, T.RGBAFormat, ty); t.minFilter = t.magFilter = T.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; return t; }, tp = dt(F, T.FloatType), tn = dt(B, T.UnsignedByteType); rd.initTexture(tp); yield 1; rd.initTexture(tn); yield 1; U.uPo.value = tp; U.uNo.value = tn;
    const t = new T.WebGLMultipleRenderTargets(W, H, 2, { type: T.HalfFloatType, format: T.RGBAFormat, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false }); const nn = tiles ? Math.ceil(Math.sqrt(tiles.length)) : 1; U.uN.value = nn; if (tiles) tiles.forEach((q, i) => U.uTi.value[i].set(...q)); else U.uTi.value[0].set(...c, r); U.uBi.value = bias; U.uRad.value = rad;
    this.m1.geometry = occ || g.lo || g; rd.setClearColor(0, 0); rd.setRenderTarget(t); rd.clear(true, false); let i = 0; yield 1;
    for (const s of samples) {
      const z = V3(...(s.p ? s.a : s.d)).normalize(), h = i * 2.39996, up = abs(z.y) < .9 ? V3(0, 1, 0) : V3(1, 0, 0), x0 = V3().crossVectors(up, z).normalize(), y0 = V3().crossVectors(z, x0), x = x0.clone().multiplyScalar(Math.cos(h)).addScaledVector(y0, Math.sin(h)), y = V3().crossVectors(z, x); U.uAx.value.copy(x); U.uAy.value.copy(y); U.uAz.value.copy(z); if (s.p) U.uLp.value.set(...s.p, 1); else U.uLp.value.set(0, 0, 0, 0); U.uGw.value.set(0, 0, 0, 0).setComponent(s.g, s.w);
      rd.setRenderTarget(this.dt); rd.clear(true, true); rd.render(this.s1, this.c); v.Q.draw(rd, this.mp, t); rd.setRenderTarget(null); if (++i % 3 === 0) yield 1;
    }
    tp.dispose(); tn.dispose(); return { a: t.texture[0], b: t.texture[1], rt: t };
  }
  get mats() { return [this.md, this.mp]; }
  done() { this.dt.depthTexture.dispose(); this.dt.dispose(); this.md.dispose(); this.mp.dispose(); }
}
// 半球の向きを、まんべんなく n 本（y が上）
export const dome = (n, y0 = 0) => Array.from({ length: n }, (_, i) => { const y = y0 + (1 - y0) * (i + .5) / n, a = i * 2.39996, r = Math.sqrt(Math.max(0, 1 - y * y)); return [Math.cos(a) * r, y, Math.sin(a) * r]; });
