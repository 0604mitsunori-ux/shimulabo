// グラデーションネイル：爪の形・塗り（顔料の量を絵に持つ）・見え方
import { THREE, NOISE, fs, pass } from '../../assets/cine/core.js';
import { GLSL, film } from './pigment.js';
const V2 = (x = 0, y = 0) => new THREE.Vector2(x, y), V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), V4 = () => new THREE.Vector4();
// 5本の大きさ（幅・長さ）：親指→小指
export const SIZE = [[1.40, 2.36], [1.15, 2.60], [1.22, 2.86], [1.14, 2.66], [.92, 2.16]];

// ───────── 形 ─────────  爪の輪かく（右半分）→ 左右対称。kind = 先の形
const bz = (p, a, b, q, n, o) => { for (let i = 1; i <= n; i++) { const t = i / n, s = 1 - t; o.push([s * s * s * p[0] + 3 * s * s * t * a[0] + 3 * s * t * t * b[0] + t * t * t * q[0], s * s * s * p[1] + 3 * s * s * t * a[1] + 3 * s * t * t * b[1] + t * t * t * q[1]]); } };
const TIP = {
  round: o => { bz([1, .5], [1, .64], [1, .74], [.95, .82], 24, o); bz([.95, .82], [.86, .95], [.46, 1], [0, 1], 40, o); },
  oval: o => { bz([1, .5], [1, .74], [.60, 1], [0, 1], 60, o); },
  almond: o => { bz([1, .5], [.99, .72], [.62, .9], [.3, .975], 44, o); bz([.3, .975], [.2, .995], [.1, 1], [0, 1], 18, o); },
  square: o => { bz([1, .5], [1, .65], [.985, .8], [.97, .925], 26, o); bz([.97, .925], [.96, .975], [.93, .985], [.84, .988], 16, o); bz([.84, .988], [.5, 1], [.25, 1], [0, 1], 22, o); },
  ballerina: o => { bz([1, .5], [.97, .66], [.74, .84], [.6, .95], 34, o); bz([.6, .95], [.565, .982], [.54, .993], [.47, .995], 14, o); bz([.47, .995], [.3, 1], [.15, 1], [0, 1], 16, o); },
};
const HALF = 76, RI = 26, RB = 9;
function outline(kind, W, L) {
  const o = [[0, 0]]; bz([0, 0], [.5, 0], [.86, .055], [.945, .2], 34, o); bz([.945, .2], [.985, .29], [1, .38], [1, .5], 24, o); TIP[kind](o);
  const p = o.map(v => [v[0] * W, v[1] * L]), d = [0]; for (let i = 1; i < p.length; i++) d.push(d[i - 1] + Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1])); const T = d[d.length - 1], r = []; let j = 1;
  for (let i = 0; i <= HALF; i++) { const s = T * i / HALF; while (j < d.length - 1 && d[j] < s) j++; const k = (s - d[j - 1]) / Math.max(1e-9, d[j] - d[j - 1]); r.push([p[j - 1][0] + (p[j][0] - p[j - 1][0]) * k, p[j - 1][1] + (p[j][1] - p[j - 1][1]) * k]); }
  const f = r.concat(r.slice(1, -1).reverse().map(v => [-v[0], v[1]])), n = f.length; return f.map((v, i) => { let a = f[(i + n - 1) % n], b = f[(i + 1) % n]; const a2 = f[(i + n - 2) % n], b2 = f[(i + 2) % n]; const tx = (b[0] - a[0]) * 2 + (b2[0] - a2[0]), ty = (b[1] - a[1]) * 2 + (b2[1] - a2[1]), l = Math.hypot(tx, ty) || 1; return [v[0], v[1], ty / l, -tx / l]; });
}
const N = HALF * 2, RINGS = 1 + RI + RB + 3;   // 中心・内側・ふちの丸み・裏
// 面の高さ：横の丸み（Cカーブ）と、たての反り
export function height(x, y, W, L) { const r = W * 1.2, k = .2 * L / (.6 * L * .6 * L), y0 = .42 * L; const s = Math.sqrt(Math.max(1e-6, r * r - x * x)); return { z: s - r - k * (y - y0) * (y - y0) + .12 * L * .2, dx: -x / s, dy: -2 * k * (y - y0) }; }
export function shapeData(kind, [w, L]) {
  const W = w / 2, O = outline(kind, W, L), P = new Float32Array(N * RINGS * 3), M = new Float32Array(N * RINGS * 3), U = new Float32Array(N * RINGS * 2), cy = L * .46, rb = .075, th = .05; let q = 0;
  for (let j = 0; j < RINGS; j++) for (let i = 0; i < N; i++) {
    const o = O[i], ix = o[0] - o[2] * rb, iy = o[1] - o[3] * rb; let x, y, dz = 0, a = 0, back = 0;
    if (j <= RI) { const s = Math.max(1e-4, Math.pow(j / RI, .9)); x = ix * s; y = cy + (iy - cy) * s; } else if (j <= RI + RB) { a = (j - RI) / RB * Math.PI / 2; x = ix + o[2] * rb * Math.sin(a); y = iy + o[3] * rb * Math.sin(a); dz = -rb * (1 - Math.cos(a)); } else { const k = j - RI - RB; a = Math.PI / 2; back = 1; const e = [0, .03, .4][k - 1]; x = o[0] - o[2] * e * Math.min(1, W); y = o[1] - o[3] * e; dz = -rb - th * [1, 1.35, 1.35][k - 1]; }
    const h = height(x, y, W, L), nl = Math.hypot(h.dx, h.dy, 1); let nx = -h.dx / nl, ny = -h.dy / nl, nz = 1 / nl;
    if (a > 0) { const d = o[2] * nx + o[3] * ny; let tx = o[2] - nx * d, ty = o[3] - ny * d, tz = -nz * d; const tl = Math.hypot(tx, ty, tz) || 1, c = Math.cos(a), s = Math.sin(a); nx = nx * c + tx / tl * s; ny = ny * c + ty / tl * s; nz = nz * c + tz / tl * s; } if (back && j === RINGS - 1) { nx = 0; ny = 0; nz = -1; }
    const n0 = 1 / nl; P[q * 3] = x + (-h.dx * n0) * dz; P[q * 3 + 1] = y + (-h.dy * n0) * dz; P[q * 3 + 2] = h.z + n0 * dz; M[q * 3] = nx; M[q * 3 + 1] = ny; M[q * 3 + 2] = nz; U[q * 2] = Math.min(1, Math.max(0, x / w + .5)); U[q * 2 + 1] = Math.min(1, Math.max(0, y / L)); q++;
  } return { P, M, U };
}
const INDEX = (() => { const I = []; for (let j = 0; j < RINGS - 1; j++) for (let i = 0; i < N; i++) { const a = j * N + i, b = j * N + (i + 1) % N, c = a + N, d = b + N; I.push(a, c, b, b, c, d); } return I; })();

// ───────── 塗り：5本分の絵。R=根もとの色の量 G=まん中 B=先 A=ふれた跡 ─────────
const HD = `${NOISE}uniform sampler2D t;uniform vec2 sz[5];
int col;vec2 loc(){float x=vUv.x*5.;col=int(min(floor(x),4.));return vec2((fract(x)-.02)/.96,vUv.y);}vec2 at(vec2 l){return vec2((float(col)+.02+.96*clamp(l.x,0.,1.))/5.,clamp(l.y,.002,.998));}`;
const AUTO = `${HD}uniform float dir,blur,coats,rev,edge,k,fr[5],midp,two;
float E(float g,float b){float B=max(blur,.004);if(edge>.5)return clamp((g-b)/B+.5,0.,1.);return .5+.5*tanh((g-b)/B*2.7);}
void main(){vec2 l=loc();vec2 s=sz[col],p=vec2((l.x-.5)*s.x,(l.y-.5)*s.y);float fc=float(col),g;
if(dir<.5)g=l.y;else if(dir<1.5)g=l.x;else if(dir<2.5)g=.5+p.x*.34+p.y*.26;else if(dir<3.5)g=1.06-length(vec2(p.x/s.x,(p.y+.06*s.y)/s.y*.86))*1.95;else g=(fc+l.x)/5.;
if(rev>.5)g=1.-g;vec3 A=vec3(0.);
for(int i=0;i<4;i++){float fi=float(i),c=clamp(coats-fi,0.,1.);if(c<=0.)continue;float st=fbm2(vec2(l.x*26.+fi*17.3+fc*7.1,l.y*1.3+fi*3.)),mo=fbm2(p*7.+fi*9.7+fc*4.3),rg=1./pow(max(coats,1.),1.5),d=((st-.48)*.24+(mo-.48)*.20)*rg*(edge>.5?.0:1.);
float q=g+d,a=E(q,.5-midp*.5),b=E(q,.5+midp*.5);A+=c*(.36+(.34*(st-.48)+.24*(mo-.48))*rg)*(two>.5?vec3(1.-E(q,.5),0.,E(q,.5)):vec3(1.-a,a*(1.-b),a*b));}
vec4 o=texture2D(t,vUv);float n=fbm2(vec2(l.x*30.+fc*3.,1.));float m=k*smoothstep(-.02,.13,fr[col]-l.y+(n-.5)*.09);gl_FragColor=vec4(mix(o.rgb,A,m),o.a);}`;
const DAB = `${HD}uniform float c;uniform vec2 a,b;uniform float r,flow,sd;uniform vec3 e;
void main(){vec2 l=loc();vec4 o=texture2D(t,vUv);if(abs(float(col)-c)>.5){gl_FragColor=o;return;}vec2 s=sz[col],p=l*s,A=a*s,B=b*s,q=B-A;float h=clamp(dot(p-A,q)/max(dot(q,q),1e-6),0.,1.),d=length(p-A-q*h);float n=fbm2(p*13.+sd);float w=flow*exp(-d*d/(r*r)*2.4)*(.55+.9*n);vec3 v=o.rgb+e*w;float T=v.r+v.g+v.b;v*=min(1.,1.25/max(T,1e-4));gl_FragColor=vec4(v,o.a);}`;
const SOFT = `${HD}uniform float c,r,R,k,ax;uniform vec2 a,b;
void main(){vec2 l=loc();vec4 o=texture2D(t,vUv);if(c>-.5&&abs(float(col)-c)>.5){gl_FragColor=o;return;}vec2 s=sz[col],p=l*s,A=a*s,B=b*s,q=B-A;float h=clamp(dot(p-A,q)/max(dot(q,q),1e-6),0.,1.),d=length(p-A-q*h);float m=c<-.5?k:k*exp(-d*d/(R*R)*2.);vec4 u=vec4(0.);float W=0.;vec2 dv=(ax<.5?vec2(1.,0.):vec2(0.,1.))/s;for(int i=-6;i<=6;i++){float x=float(i)/6.,w=exp(-x*x*3.2);u+=texture2D(t,at(l+dv*x*r))*w;W+=w;}gl_FragColor=mix(o,u/W,m);}`;
// 1本の柄を、ほかの爪へ広げる
const COPY = `${HD}uniform float src,fr,on[5];void main(){vec2 l=loc();vec4 o=texture2D(t,vUv);vec4 s=texture2D(t,vec2((src+.02+.96*clamp(l.x,0.,1.))/5.,clamp(l.y,.002,.998)));gl_FragColor=mix(o,s,on[col]*smoothstep(-.06,.06,fr-l.y));}`;
const FILL = `uniform vec4 v;void main(){gl_FragColor=v;}`;
export class Paint {
  constructor(r) { this.r = r; const mk = () => new THREE.WebGLRenderTarget(1600, 512, { type: THREE.HalfFloatType, depthBuffer: false, generateMipmaps: false }); this.a = mk(); this.b = mk(); const sz = { value: SIZE.map(s => V2(...s)) }; this.tex = { value: this.a.texture };
    this.mA = fs(AUTO, { t: null, sz, dir: 0, blur: .4, coats: 3, rev: 0, edge: 0, k: 1, fr: { value: [9, 9, 9, 9, 9] }, midp: .34, two: 0 }); this.mD = fs(DAB, { t: null, sz, c: 0, a: V2(), b: V2(), r: .3, flow: .1, sd: 0, e: V3() }); this.mS = fs(SOFT, { t: null, sz, c: -1, r: .1, R: .4, k: 1, ax: 0, a: V2(), b: V2() }); this.mC = fs(COPY, { t: null, sz, src: 0, fr: 0, on: { value: [0, 0, 0, 0, 0] } }); this.mF = fs(FILL, { v: V4() }); this.clear(); }
  _go(m) { const r = this.r, o = r.getRenderTarget(); if (m.uniforms.t) m.uniforms.t.value = this.a.texture; pass(r, m, this.b); [this.a, this.b] = [this.b, this.a]; this.tex.value = this.a.texture; r.setRenderTarget(o); }
  auto(p, k = 1, fr = null) { const u = this.mA.uniforms; for (const n of ['dir', 'blur', 'coats', 'rev', 'edge', 'midp', 'two']) if (p[n] != null) u[n].value = p[n]; u.k.value = k; u.fr.value = fr || [9, 9, 9, 9, 9]; this._go(this.mA); }
  dab(c, a, b, r, e, flow) { const u = this.mD.uniforms; u.c.value = c; u.a.value.set(...a); u.b.value.set(...b); u.r.value = r; u.e.value.set(...e); u.flow.value = flow; u.sd.value = Math.random() * 50; this._go(this.mD); }
  soft(c, a, b, R, r, k = 1) { const u = this.mS.uniforms; u.c.value = c; u.a.value.set(...a); u.b.value.set(...b); u.R.value = R; u.r.value = r; u.k.value = k; for (const x of [0, 1]) { u.ax.value = x; this._go(this.mS); } }
  copy(src, on, fr) { const u = this.mC.uniforms; u.src.value = src; u.on.value = on; u.fr.value = fr; this._go(this.mC); }
  clear() { for (let i = 0; i < 2; i++) this._go(this.mF); }
}

// ───────── 光と背景（爪・床・背景で同じものを使う） ─────────
export const LIGHT = `uniform vec3 eA,eB,eC,eT;uniform float eR,lamp;
float bx(vec3 d,vec3 c,vec3 x,vec3 y,vec2 h,float s){float k=dot(d,c);if(k<.02)return 0.;vec2 q=abs(vec2(dot(d,x),dot(d,y))/k)/h;vec2 e=vec2(s)/h*.55+.02;return smoothstep(1.+e.x,1.-e.x,q.x)*smoothstep(1.+e.y,1.-e.y,q.y)*smoothstep(.02,.2,k);}
// まわりの光：左の大きな面・右の細い面・上の面・色のついた奥の光。面の中も端へ向かってなめらかに暗くする
vec3 room(vec3 d,float s){float c=cos(eR),n=sin(eR);d=vec3(c*d.x+n*d.z,d.y,-n*d.x+c*d.z);float y=d.y;vec3 a=mix(eC*.62,eT*.66,smoothstep(-.7,.75,y));a+=eA*.30*exp(-pow(max(0.,1.-dot(d,normalize(vec3(-.9,.1,-.35)))),1.)*2.4)+eB*.34*exp(-max(0.,1.-dot(d,normalize(vec3(.9,.0,-.4))))*2.2);
vec3 c1=normalize(vec3(-.90,.20,.40)),x1=normalize(cross(vec3(0.,1.,0.),c1)),y1=cross(c1,x1);float k1=max(dot(d,c1),.05),u1=dot(d,x1)/k1,v1=dot(d,y1)/k1;a+=vec3(1.,.985,.97)*17.*pow(clamp(.5-u1/.60,0.,1.),1.7)*(.35+.65*smoothstep(-1.1,.7,v1))*bx(d,c1,x1,y1,vec2(.30,1.25),s);
vec3 c2=normalize(vec3(.95,.16,.30)),x2=normalize(cross(vec3(0.,1.,0.),c2)),y2=cross(c2,x2);float v2=dot(d,y2)/max(dot(d,c2),.05);a+=mix(vec3(1.),eB,.30)*9.*smoothstep(-1.2,.9,v2)*bx(d,c2,x2,y2,vec2(.060,1.1),s*.8);
vec3 c3=normalize(vec3(.10,.90,.42)),x3=normalize(cross(vec3(0.,0.,1.),c3)),y3=cross(c3,x3);float v3=dot(d,vec3(0.,0.,1.));a+=vec3(1.,.99,1.)*11.*pow(clamp(1.-(v3-.02)/.72,0.,1.),2.2)*bx(d,c3,x3,y3,vec2(.62,.46),s*1.6+.10);return a*(1.-.82*lamp);}`;
const VS = `varying vec3 vP,vN,vL,vCl,vT,vB,vLn;varying vec2 vUv;uniform float mir;uniform float id;
void main(){vUv=uv;vL=position;vLn=normal;mat3 m=mat3(modelMatrix);vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=normalize(m*normal);vT=m[0];vB=m[1];vec3 cp=cameraPosition;if(mir<0.){vP.y*=-1.;vN.y*=-1.;vT.y*=-1.;vB.y*=-1.;cp.y*=-1.;}vCl=cp-vP;gl_Position=projectionMatrix*viewMatrix*w;}`;
const FS = `precision highp float;varying vec3 vP,vN,vL,vCl,vT,vB,vLn;varying vec2 vUv;uniform float mir,id,op,time;
uniform sampler2D tS,tF;uniform vec4 Ka[3],Kb[3],Sa[3],Sb[3];uniform vec3 C[3];uniform vec4 mixW;uniform vec2 sz;
uniform float top,matte,mag,aur,d0,d1,lam,wet,sheer,hi;uniform vec3 mm,mp,ma,mtint,ltint;uniform float mline,mlive;uniform vec3 L1,L2,L3;
${NOISE}${GLSL}${LIGHT}
float enc1(float v){return v<=.0031308?v*12.92:1.055*pow(v,1./2.4)-.055;}float dec1(float v){return v<=.04045?v/12.92:pow((v+.055)/1.055,2.4);}
vec4 amt(vec2 u){return texture2D(tS,vec2((id+.02+.96*clamp(u.x,0.,1.))/5.,clamp(u.y,.002,.998)));}
vec3 gelCol(vec3 a){vec4 K1=vec4(0.),K2=K1,S1=K1,S2=K1;for(int i=0;i<3;i++){float w=i==0?a.x:i==1?a.y:a.z;K1+=Ka[i]*w;K2+=Kb[i]*w;S1+=Sa[i]*w;S2+=Sb[i]*w;}return max(WA*km4(K1,S1,BSA)+WB*km4(K2,S2,BSB),vec3(0.));}
vec3 body(vec3 a){vec3 r=vec3(0.);if(mixW.x>.001)r+=mixW.x*gelCol(a);if(mixW.x<.999){float T=a.x+a.y+a.z;vec3 t=a/max(T,1e-4);vec3 l=t.x*C[0]+t.y*C[1]+t.z*C[2],s,e;s=t.x*pow(C[0],vec3(1./2.2))+t.y*pow(C[1],vec3(1./2.2))+t.z*pow(C[2],vec3(1./2.2));s=pow(s,vec3(2.2));e=max(fromLab(t.x*toLab(C[0])+t.y*toLab(C[1])+t.z*toLab(C[2])),vec3(0.));vec3 q=(mixW.y*l+mixW.z*s+mixW.w*e)/max(1.-mixW.x,1e-3);vec3 b=WA*BSA+WB*BSB;r+=(1.-mixW.x)*mix(b,q,1.-exp(-T*5.));}return r;}
vec3 filmC(float d,float c){return texture2D(tF,vec2((d-80.)/720.,clamp(c,.02,.98))).rgb;}
float hexd(vec2 p){p=abs(p);return max(dot(p,vec2(.866,.5)),p.y);}
// ラメ：六角のうすい板。1枚ずつ向きがちがう
vec4 lame(vec2 p,float sc,float den,vec3 V,vec3 N,vec3 T,vec3 B,float sd){vec2 q=p*sc,i=floor(q),f=fract(q)-.5;float h=h12(i+sd*17.),h2=h12(i*1.7+sd*31.+5.),h3=h12(i*2.3+sd*7.+11.),h4=h12(i*.7+sd*3.+23.);if(h>den)return vec4(0.);f-=vec2(h2-.5,h3-.5)*.3;float an=h4*6.283,c=cos(an),s=sin(an);f=mat2(c,s,-s,c)*f;float r=mix(.16,.34,h3),aa=fwidth(q.x)+fwidth(q.y);float m=smoothstep(r+aa*.5,r-aa*.5,hexd(f));if(m<=0.)return vec4(0.);
vec3 n=normalize(N+T*(h2-.5)*.62+B*(h4-.5)*.62);vec3 R=reflect(-V,n);vec3 e=room(R,.03)*.5;float gl=0.;gl+=pow(max(dot(n,normalize(V+L1)),0.),700.)*26.;gl+=pow(max(dot(n,normalize(V+L2)),0.),700.)*20.;gl+=pow(max(dot(n,normalize(V+L3)),0.),500.)*14.;vec3 ho=.62+.38*cos(6.283*(h3*.55+dot(n,V)*1.4+vec3(0.,.33,.67)));return vec4(ltint*mix(vec3(1.),ho,.5)*(e+gl+.10),m*mix(.75,1.,h));}
void main(){vec3 V=normalize(vCl),N=normalize(vN);float fade=1.;if(mir<0.){fade=op*exp(-max(vP.y,0.)*.85);if(fade<.004)discard;}
vec3 T=normalize(vT-N*dot(vT,N)),B=normalize(vB-N*dot(vB,N));vec3 vl=vec3(dot(V,normalize(vT)),dot(V,normalize(vB)),dot(V,normalize(cross(vT,vB))*(mir<0.?-1.:1.)));
bool backf=dot(N,V)<0.&&vLn.z<-.5;if(backf){vec3 b=vec3(.80,.70,.66)*(.35+.4*eT);gl_FragColor=vec4(b*fade,fade);return;}
float NV=clamp(dot(N,V),.001,1.);vec3 vt=refract(-V,N,1./1.5);vec2 off=vec2(dot(vt,T),dot(vt,B))/max(.35,-dot(vt,N));
vec4 am=amt(vUv+off*.012/sz);vec3 al=body(am.rgb);float tot=am.r+am.g+am.b;
float gl=smoothstep(0.,.16,top*1.2-vUv.y)*(1.-matte);
// 明るさ（面にあたる光）
float k1=dot(N,L1),k2=dot(N,L2);vec3 E=mix(eC*.42+.56,eT*.45+.58,N.y*.5+.5)*.80;E+=vec3(1.,.985,.96)*.60*smoothstep(-.5,.9,k1)*max(k1*.6+.4,0.)+mix(vec3(1.),eB,.35)*.26*max(k2*.7+.3,0.);E+=.10*eA;
E=mix(E,E*.24+vec3(.34,.16,1.25)*(.35+.65*max(N.y*.5+.5,0.)),lamp);
vec3 c=al*E;
// 透ける色は、ふちで光が回りこんで、少しあざやかになる
float rim=pow(1.-NV,2.2);c+=al*al*sheer*(.55*rim+.18*vUv.y)*(eT+.25)*1.1*(1.-lamp*.7);
// マグネット：平たい粒は、磁力の線にそって並ぶ。線と「光と目のまん中の向き」が直角の所だけ光る
if(mag>.002){vec3 q=vL+vec3(off*.05,-.03),r=q-mp;if(mline>.5)r-=ma*dot(r,ma);float d2=dot(r,r),d=sqrt(d2);vec3 u=r/d;vec3 Bf=mline>.5?(2.*dot(mm,u)*u-mm)/d2:(3.*dot(mm,u)*u-mm)/(d2*d);float bs=length(Bf);vec3 bh=Bf/max(bs,1e-5);float A=1.-exp(-bs*2.6);
mat3 tl=mat3(normalize(vT),normalize(vB),normalize(cross(vT,vB))*(mir<0.?-1.:1.));float s=0.;vec3 h1=normalize(V+L1)*tl,h2=normalize(V+L2)*tl,h3=normalize(V+normalize(vec3(.05,.75,.75)))*tl;vec3 dh=vec3(dot(h1,bh),dot(h2,bh),dot(h3,bh));dh*=dh;s+=dot(exp(-dh/.022),vec3(.62,.35,.80))+dot(exp(-dh/.16),vec3(.42,.24,.52));
vec2 gp=vL.xy+off*.05;float f1=n2(gp*88.),f2=n2(gp*170.+7.),f3=h12(floor(gp*120.)+3.);float sp=.42+.75*f1*f2*2.+smoothstep(.965,1.,f3)*2.6*s;float I=mix(.16,s*.62,A)*sp;c=mix(c,c*.62,mag*.7)+mag*mtint*I*1.02*(1.-lamp*.6);}
// オーロラ：うすい膜。厚さと見る角度で、強まる色が変わる
if(aur>.002){vec3 R=reflect(-V,normalize(N+T*(n2(vL.xy*2.1+3.)-.5)*.10+B*(n2(vL.xy*1.7+9.)-.5)*.10));float dd=d0+d1*(vUv.y-.5)+70.*(fbm2(vL.xy*.9+id*3.)-.5);vec3 f=filmC(dd,NV);f=mix(vec3(dot(f,vec3(.33))),f,1.35);f=max(f,0.);vec3 e=room(R,.75);float k=pow(max(dot(N,normalize(V+L1)),0.),26.)*2.6+pow(max(dot(N,normalize(V+L2)),0.),20.)*1.5;c=mix(c,c*(1.-f*1.05),aur*.9)+aur*f*(e*.66+k*.55+.50*eT)*(1.-lamp*.6);}
// ラメ：先へ行くほど数が多い
if(lam>.002){float g=clamp((am.b*1.15+am.g*.28)/max(tot,.2),0.,1.);g=mix(g,vUv.y,.35);float de=lam*pow(g,1.6);vec2 p=vL.xy;vec4 a=lame(p+off*.045,30.,de*.95,V,N,T,B,1.),b=lame(p+off*.03,17.,de*.62,V,N,T,B,2.),d=lame(p+off*.018,9.,de*.34,V,N,T,B,3.);c=mix(c,a.rgb,a.a*.9);c=mix(c,b.rgb,b.a);c=mix(c,d.rgb,d.a);}
// つや：表面のとうめいな層
float s=mix(.62,.035,gl),F=.04+.96*pow(1.-NV,5.);F=min(F,.7);vec3 R=reflect(-V,N);vec3 e=room(R,s);if(lamp>.01){float ph=atan(R.y,R.x)*7.,zz=R.z*6.;vec2 q=vec2(ph,zz);q.x+=mod(floor(q.y),2.)*.5;vec2 f=fract(q)-.5;e+=lamp*vec3(.42,.2,1.6)*(26.*exp(-dot(f,f)*46.)+1.2)*smoothstep(-.15,.2,R.y);}
c=c*(1.-F*mix(.5,1.,gl))+e*F*mix(.42,1.,gl);c+=wet*al*.06;c+=hi*vec3(1.)*.05*rim;
if(mir<0.)c=mix(c,c*(.85+.15*eT),.6);gl_FragColor=vec4(c*(mir<0.?fade:1.),fade);}`;
// ───────── 指先の形の台（磁器のような、すべすべの置き物） ─────────
const FV = `varying vec3 vP,vN,vL,vC;uniform float mir;void main(){vL=position;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=normalize(mat3(modelMatrix)*normal);vC=cameraPosition;if(mir<0.){vP.y*=-1.;vN.y*=-1.;vC.y*=-1.;}gl_Position=projectionMatrix*viewMatrix*w;}`;
const FF = `precision highp float;varying vec3 vP,vN,vL,vC;uniform float mir,op,dk,fy;uniform vec2 sz;uniform vec3 L1,L2,skin,glowC;${LIGHT}
void main(){vec3 N=normalize(vN),V=normalize(vC-vP);float NV=clamp(dot(N,V),.001,1.),fade=1.;float mist=smoothstep(.02,1.55,vP.y-fy+vL.z*.10);mist*=mist*(3.-2.*mist);fade=mist;if(mir<0.)fade*=op*exp(-max(vP.y,0.)*.85);if(fade<.004)discard;
vec3 E=mix(eC*.42+.40,eT*.42+.56,N.y*.5+.5)*.74+vec3(1.,.985,.96)*.52*smoothstep(-.6,1.,dot(N,L1))*max(dot(N,L1)*.6+.4,0.)+mix(vec3(1.),eB,.5)*.24*max(dot(N,L2)*.7+.3,0.);E=mix(E,E*.24+vec3(.34,.16,1.2)*(.4+.5*N.y),lamp);
vec2 q=vec2(vL.x/(sz.x*.5),(vL.y-sz.y*.45)/(sz.y*.47));float d=length(q)-1.,oc=exp(-d*d*42.)*step(-.9,vL.z)*smoothstep(-.2,.5,N.z);vec3 b=skin*mix(vec3(1.),glowC*.55+.45,.30*oc+.20*(1.-NV));
vec3 c=b*E;c+=glowC*.10*exp(-max(d,0.)*5.)*smoothstep(-.2,.5,N.z);float F=.035+.7*pow(1.-NV,4.);c=c*(1.-F)+room(reflect(-V,N),1.1)*F*mix(.55,.22,dk);gl_FragColor=vec4(c*fade,fade);}`;
export function fingerGeo([w, L], down = 2.4) { const W = w / 2, A = 84, H = 96, P = [], I = [], top = L * .72, rx0 = W * 1.215, rz0 = W * 1.10; const prof = y => { const e = clampN((y - L * .22) / (top - L * .22)), cap = Math.sqrt(Math.max(0, 1 - Math.pow(e, 2.5))); const j = Math.exp(-Math.pow((y + L * .42) / (L * .20), 2)); return { rx: rx0 * (1 + .05 * smoothN(-L * .1, -L * .9, y)) * cap, rz: rz0 * (1 + .05 * smoothN(-L * .1, -L * .9, y)) * Math.pow(cap, .8) }; };
  for (let j = 0; j <= H; j++) { const k = j / H, y = k < .45 ? -down + (down + 0) * (k / .45) : top * Math.sin((k - .45) / .55 * Math.PI / 2), { rx, rz } = prof(y), hz = height(0, y, W, L).z, zf = (y > 0 ? hz : lerpN(hz, .0, smoothN(0, -L * .45, y))) - .085 + .085 * Math.exp(-Math.pow((y + .20) / .22, 2)), zc = Math.min(zf, .05) - rz; for (let i = 0; i < A; i++) { const a = i / A * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), n = 2.05; P.push(Math.sign(c) * Math.pow(Math.abs(c), 2 / n) * rx, y, zc + Math.sign(s) * Math.pow(Math.abs(s), 2 / n) * rz); } }
  for (let j = 0; j < H; j++) for (let i = 0; i < A; i++) { const a = j * A + i, b = j * A + (i + 1) % A, c = a + A, d = b + A; I.push(a, c, b, b, c, d); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); g.boundingSphere = new THREE.Sphere(V3(0, 0, 0), 5); return g; }
const clampN = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x)), lerpN = (a, b, t) => a + (b - a) * t, smoothN = (a, b, x) => { const t = clampN((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export function filmTex() { const w = 256, h = 32, d = new Float32Array(w * h * 4); for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) { const c = film(80 + 720 * (i + .5) / w, Math.max(.03, (j + .5) / h)); d.set([c[0], c[1], c[2], 1], (j * w + i) * 4); } const H = new Uint16Array(d.length); for (let i = 0; i < d.length; i++) H[i] = THREE.DataUtils.toHalfFloat(Math.max(-60, Math.min(60, d[i]))); const t = new THREE.DataTexture(H, w, h, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; }
export class Nails {
  constructor(c, paint, U) {
    this.c = c; this.list = []; const v4s = () => ({ value: [V4(), V4(), V4()] });
    this.U = { ...U, tS: paint.tex, tF: { value: filmTex() }, Ka: v4s(), Kb: v4s(), Sa: v4s(), Sb: v4s(), C: { value: [V3(), V3(), V3()] }, mixW: { value: new THREE.Vector4(1, 0, 0, 0) }, top: { value: 1 }, matte: { value: 0 }, mag: { value: 0 }, aur: { value: 0 }, d0: { value: 300 }, d1: { value: 160 }, lam: { value: 0 }, wet: { value: 0 }, sheer: { value: 0 }, hi: { value: 0 }, mm: { value: V3(0, 1, 0) }, mp: { value: V3(0, 1.3, .7) }, ma: { value: V3(1, 0, 0) }, mtint: { value: V3(1, 1, 1) }, ltint: { value: V3(1, 1, 1) }, mline: { value: 1 }, mlive: { value: 0 }, op: { value: .34 }, time: { value: 0 } };
    this.data = {}; SIZE.forEach((s, i) => { const d = shapeData('oval', s), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(d.P.slice(), 3)); g.setAttribute('normal', new THREE.BufferAttribute(d.M.slice(), 3)); g.setAttribute('uv', new THREE.BufferAttribute(d.U.slice(), 2)); g.setIndex(INDEX); g.boundingSphere = new THREE.Sphere(V3(0, s[1] / 2, 0), 3);
      const mk = mir => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: { ...this.U, id: { value: i }, mir: { value: mir }, sz: { value: V2(...s) }, hi: { value: 0 } }, side: THREE.DoubleSide, toneMapped: false, ...(mir < 0 ? { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor } : {}) });
      const grp = new THREE.Group(), m = new THREE.Mesh(g, mk(1)), root = new THREE.Group(); grp.add(m); root.add(grp); c.scene.add(root); const mg = new THREE.Group(); mg.scale.y = -1; c.scene.add(mg); const m2 = new THREE.Mesh(g, mk(-1)); m2.renderOrder = -5; m2.matrixAutoUpdate = false; mg.add(m2); m.frustumCulled = m2.frustumCulled = false; this.list.push({ i, root, grp, m, m2, g, s, mir: mg }); });
    this.FU = { ...U, op: this.U.op, dk: { value: 0 }, skin: { value: V3(.93, .87, .84) }, glowC: { value: V3(1, .8, .8) } };
    for (const n of this.list) { const g = fingerGeo(n.s), mk = mir => new THREE.ShaderMaterial({ vertexShader: FV, fragmentShader: FF, uniforms: { ...this.FU, fy: n.fy = n.fy || { value: 0 }, mir: { value: mir }, sz: { value: V2(...n.s) } }, side: THREE.FrontSide, toneMapped: false, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor }); n.f = new THREE.Mesh(g, mk(1)); n.f.renderOrder = -3; n.grp.add(n.f); n.f2 = new THREE.Mesh(g, mk(-1)); n.f2.matrixAutoUpdate = false; n.f2.renderOrder = -6; n.mir.add(n.f2); n.f.frustumCulled = n.f2.frustumCulled = false; }
    this.kind = 'oval';
  }
  _d(k, i) { return (this.data[k] ||= [])[i] ||= shapeData(k, SIZE[i]); }
  shape(k, dur = .7) { if (k === this.kind && dur) return; this.kind = k; this.stop?.(); const A = this.list.map(n => ({ P: n.g.attributes.position.array.slice(), M: n.g.attributes.normal.array.slice(), U: n.g.attributes.uv.array.slice() })), f = t => this.list.forEach((n, i) => { const D = this._d(k, i), a = n.g.attributes; for (const [q, x] of [['position', 'P'], ['normal', 'M'], ['uv', 'U']]) { const o = a[q].array, s = A[i][x], e = D[x]; for (let j = 0; j < o.length; j++) o[j] = s[j] + (e[j] - s[j]) * t; a[q].needsUpdate = true; } }); if (!dur) f(1); else this.stop = this.c.tween(dur, f); }
  sync() { for (const n of this.list) { n.m.updateWorldMatrix(true, false); n.m2.matrix.copy(n.m.matrixWorld); n.f2.matrix.copy(n.f.matrixWorld); } }
}
