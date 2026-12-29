// シャッターの向こう・時計屋：光の焼きこみ。たくさんの向き・灯りの場所から影を取って、頂点ごとに足していく（やわらかい影と、部屋のすみの暗さができる）
// 光の組は8つ。1つの点につき RGBA を2枚（A＝組0〜3、B＝組4〜7）。色と強さは描く時にかけるので、朝・夜・灯りのつけ消しで焼きなおさなくてよい
import { THREE, PRE, VF, V3, V4, un } from './uchi3d-core.js';
const PROJ = `uniform vec4 uTi,uLp;uniform vec3 uAx,uAy,uAz;
vec3 pj(vec3 p){vec3 q;if(uLp.w>.5){vec3 v=p-uLp.xyz;float d=length(v);v/=d;vec3 l=vec3(dot(v,uAx),dot(v,uAy),dot(v,uAz));q=vec3(l.xy/(1.02+max(l.z,-.9)),d/uTi.w);if(l.z<-.30)q.x=9.;}else{vec3 v=(p-uTi.xyz)/uTi.w;q=vec3(dot(v,uAx),dot(v,uAy),.5-.5*dot(v,uAz));}return vec3(clamp(q.xy,-9.,9.)*.5+.5,q.z);}
`;
export class LightBake {
  constructor(v, size = 1024) {
    const T = THREE; this.v = v; const d = new T.DepthTexture(size, size, T.UnsignedIntType); d.minFilter = d.magFilter = T.NearestFilter; this.dt = new T.WebGLRenderTarget(size, size, { type: T.UnsignedByteType, depthTexture: d, depthBuffer: true, stencilBuffer: false });
    const U = this.U = { uTi: un(V4(0, 0, 0, 1)), uLp: un(V4()), uAx: un(V3()), uAy: un(V3()), uAz: un(V3()), uD: un(d), uGw: un(V4()), uBi: un(.012), uRad: un(1), uSk: un(V4(-1, -1, -1, -1)), uPo: un(null), uNo: un(null) }, raw = (vs, fs, o) => new T.RawShaderMaterial({ glslVersion: T.GLSL3, vertexShader: vs, fragmentShader: fs, uniforms: U, ...o });
    this.md = raw(PRE + PROJ + `uniform vec4 uSk;in vec3 position;in vec4 aM;void main(){vec3 q=pj(position);vec4 e=abs(uSk-aM.z*255.);gl_Position=mod(floor(aM.w*255.+.5),2.)>.5||q.x>4.||min(min(e.x,e.y),min(e.z,e.w))<.3?vec4(3.,3.,3.,1.):vec4(q*2.-1.,1.);}`, PRE + `out vec4 o;void main(){o=vec4(1.);}`, { side: T.DoubleSide, blending: T.NoBlending });
    this.mp = raw(VF, PRE + PROJ + `uniform sampler2D uD,uPo,uNo;uniform vec4 uGw;uniform float uBi,uRad;in vec2 vU;out vec4 o0;
void main(){ivec2 px=ivec2(gl_FragCoord.xy);vec4 A=texelFetch(uPo,px,0);if(A.w<-.5)discard;vec3 vP=A.xyz,vN=normalize(texelFetch(uNo,px,0).xyz*2.-1.);float b=uBi;vec3 L=uAz;float at=1.;if(uLp.w>.5){vec3 l=uLp.xyz-vP;float d2=dot(l,l);at=1./(d2+uRad);L=l/sqrt(d2);}float nl=dot(vN,L);if(nl<=0.){o0=vec4(0.);return;}vec3 q=pj(vP+vN*b);if(q.x>1.||q.y>1.||q.x<0.||q.y<0.){o0=vec4(0.);return;}float s=0.;vec2 r=1./vec2(textureSize(uD,0));for(int i=0;i<4;i++){float d=textureLod(uD,q.xy+(vec2(float(i&1),float(i>>1))-.5)*r*1.6,0.).r;s+=step(q.z-.0009,d);}o0=uGw*(nl*s*.25*at);}`, { depthTest: false, depthWrite: false, blending: T.CustomBlending, blendEquation: T.AddEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor, transparent: true });
    this.s1 = new T.Scene(); this.c = new T.Camera(); this.m1 = new T.Mesh(new T.BufferGeometry(), this.md); this.m1.frustumCulled = false; this.s1.add(this.m1); this.s1.matrixAutoUpdate = false;
  }
  // 先に式を用意しておく（待ち）
  pre() { const S = new THREE.Scene(); for (const m of [this.md, this.mp]) { const h = new THREE.Mesh(this.v.tri, m); h.frustumCulled = false; S.add(h); } return this.v._cmp(S, this.v.pc).catch(() => { }); }
  // g＝光を受ける形（影も、この形が落とす。aM.w の1の位が1の物は影を落とさない） S＝[{ g:0〜7, w, d:[光の来る向き] } | { g, w, p:[光の場所], a:[向き] }]。sk＝影を落とさない部分の番号4つ
  *vert(g, S, { c = [0, 0, 0], r = 10, bias = .012, rad = .25, occ = g } = {}) {
    const T = THREE, v = this.v, rd = v.rd, U = this.U, A = g.attributes, n = A.position.count, W = 512, H = Math.max(1, Math.ceil(n / W)), P = A.position.array, N = A.aN.array, F = new Float32Array(W * H * 4), B = new Uint8Array(W * H * 4); for (let i = 0; i < W * H; i++) { const j = i * 4, k = i * 3; if (i >= n) { F[j + 3] = -1; continue; } F[j] = P[k]; F[j + 1] = P[k + 1]; F[j + 2] = P[k + 2]; B[j] = N[j] + 128; B[j + 1] = N[j + 1] + 128; B[j + 2] = N[j + 2] + 128; if ((i & 32767) === 32767) yield; }
    const dt = (a, ty) => { const t = new T.DataTexture(a, W, H, T.RGBAFormat, ty); t.minFilter = t.magFilter = T.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; return t; }, tp = dt(F, T.FloatType), tn = dt(B, T.UnsignedByteType), mk = () => new T.WebGLRenderTarget(W, H, { type: T.HalfFloatType, format: T.RGBAFormat, minFilter: T.NearestFilter, magFilter: T.NearestFilter, depthBuffer: false, stencilBuffer: false }), RA = mk(), RB = mk(); rd.initTexture(tp); yield 1; rd.initTexture(tn); yield 1;
    const old = this.m1.geometry; this.m1.geometry = occ; if (!old.attributes.position) old.dispose(); for (const t of [RA, RB]) { rd.setRenderTarget(t); rd.clear(true, false); } rd.setRenderTarget(null); let i = 0, t0 = performance.now(); yield 1;
    for (const s of S) {
      U.uPo.value = tp; U.uNo.value = tn; U.uTi.value.set(...c, r); U.uBi.value = bias; U.uRad.value = rad; const z = V3(...(s.p ? s.a : s.d)).normalize(), h = i * 2.39996, up = Math.abs(z.y) < .9 ? V3(0, 1, 0) : V3(1, 0, 0), x0 = V3().crossVectors(up, z).normalize(), y0 = V3().crossVectors(z, x0), x = x0.clone().multiplyScalar(Math.cos(h)).addScaledVector(y0, Math.sin(h)), y = V3().crossVectors(z, x); U.uAx.value.copy(x); U.uAy.value.copy(y); U.uAz.value.copy(z); if (s.p) U.uLp.value.set(...s.p, 1); else U.uLp.value.set(0, 0, 0, 0); U.uGw.value.set(0, 0, 0, 0).setComponent(s.g & 3, s.w); U.uSk.value.set(...(s.sk || [-1, -1, -1, -1]));
      rd.setRenderTarget(this.dt); rd.clear(true, true); rd.render(this.s1, this.c); const q = v.pq, ac = rd.autoClear; rd.autoClear = false; q.material = this.mp; rd.setRenderTarget(s.g < 4 ? RA : RB); rd.render(v.ps, v.pc); rd.autoClear = ac; rd.setRenderTarget(null); i++; if (performance.now() - t0 > 7 || i % 4 === 0) { yield i % 12 === 0 ? 2 : 1; t0 = performance.now(); }
    }
    tp.dispose(); tn.dispose(); return [RA, RB];
  }
  done() { this.dt.depthTexture.dispose(); this.dt.dispose(); this.md.dispose(); this.mp.dispose(); }
}
// 半球の向きを、まんべんなく n 本（軸 a のまわり。wd＝広がり 0〜1）
export const dome = (n, a = [0, 1, 0], y0 = 0) => { const z = V3(...a).normalize(), up = Math.abs(z.y) < .9 ? V3(0, 1, 0) : V3(1, 0, 0), x = V3().crossVectors(up, z).normalize(), y = V3().crossVectors(z, x); return Array.from({ length: n }, (_, i) => { const h = y0 + (1 - y0) * (i + .5) / n, t = i * 2.39996, r = Math.sqrt(Math.max(0, 1 - h * h)), c = Math.cos(t) * r, s = Math.sin(t) * r; return [x.x * c + y.x * s + z.x * h, x.y * c + y.y * s + z.y * h, x.z * c + y.z * s + z.z * h]; }); };
