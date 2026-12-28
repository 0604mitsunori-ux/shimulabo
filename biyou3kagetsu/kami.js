// 髪の3D（特設ページだけの、小さな描画の部品。WebGL2だけで動く）。髪は1本ずつ「カメラを向く細い帯」。つやは、白い帯と、髪の色がついた帯の2本
const { sin, cos, tan, min, max, abs, sqrt, PI, hypot, floor, round, exp } = Math, TAU = PI * 2, GA = PI * (3 - sqrt(5));
export const cl = (x, a = 0, b = 1) => min(b, max(a, x)), sm = (a, b, x) => { x = cl((x - a) / (b - a)); return x * x * (3 - 2 * x); }, mix = (a, b, t) => a + (b - a) * t;
export const rng = (s = 1) => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const lin = h => { const n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255].map(v => { v /= 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }); };
const fr = x => x - Math.floor(x), h1 = p => { p = fr(p * .1031); p *= p + 33.33; p *= p + p; return fr(p); };
/* 手前から描くと、かくれる髪の色ぬりがはぶける：k(番号) が大きい順にならべる */
const front = (A, B, n, k) => { const o = Array.from({ length: n }, (_, i) => i), z = o.map(k), P = new Float32Array(n * 4), Q = new Float32Array(n * 4); o.sort((a, b) => z[b] - z[a]); o.forEach((i, j) => { for (let q = 0; q < 4; q++) { P[j * 4 + q] = A[i * 4 + q]; Q[j * 4 + q] = B[i * 4 + q]; } }); return [P, Q]; };
const NOISE = `
float sat(float x){return clamp(x,0.,1.);}
float h1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float n1(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h1(i),h1(i+1.),f)*2.-1.;}
float n2(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float ez(float a,float b,float x){x=clamp((x-a)/(b-a),0.,1.);return x*x*(3.-2.*x);}
`;
const VLIB = `#version 300 es
precision highp float;precision highp int;precision highp sampler2D;
uniform vec2 uRes;uniform mat4 uVP;uniform vec3 uEye;uniform float uT,uPy,uMinW;
layout(location=0) in vec2 aP;out vec3 vP,vT,vC,vN;out vec4 vX,vS;out float vE;
${NOISE}
void hide(){gl_Position=vec4(3.,3.,3.,1.);vP=vT=vC=vN=vec3(0);vX=vS=vec4(0);vE=0.;}
void rib(vec3 P,vec3 T,float w){
 vec4 c=uVP*vec4(P,1.),d=uVP*vec4(P+T*.01,1.);vec2 t=(d.xy/d.w-c.xy/c.w)*uRes;float l=length(t);t=l>1e-5?t/l:vec2(0.,1.);
 float px=w*uRes.y*.5*uPy/c.w,u=w>0.?max(px,uMinW):0.;vX.x=aP.y;vX.y=min(px/u,1.);vX.z=u;c.xy+=vec2(-t.y,t.x)*aP.y*u*2./uRes*c.w;gl_Position=c;vP=P;vT=T;}
`;
// vX: 横の位置, すけ, 太さ(px), 種　vS: 影, まわりの暗さ, つや, 帯のずれ　vE: 足す光
const FRAG = `#version 300 es
precision highp float;
uniform vec3 uEye,uL[3],uLc[3],uAt,uAb;uniform vec4 uG;uniform float uExp;uniform sampler2D uNz;in vec3 vP,vT,vC,vN;in vec4 vX,vS;in float vE;out vec4 o;
float sat(float x){return clamp(x,0.,1.);}
float gs(float b,float x){float q=x/b;return exp(-.5*q*q)/(2.5066*b);}
vec3 tm(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){
 vec3 T=normalize(vT),V=normalize(uEye-vP),c=max(vC,vec3(.0015)),S=vec3(0);
 float fw=sat((vX.z-.75)*.9),fb=fw>.01?(texture(uNz,vec2(vX.x*(1.1+.42*vX.z)+vX.w*97.,vP.y*7.+vX.w*31.)/64.).r-.5)*fw:0.;c*=1.+fb*1.1;
 float gl=vS.z,ao=vS.y,sr=dot(T,V),cr=sqrt(max(1.-sr*sr,1e-4)),lum=dot(c,vec3(.3,.59,.11));vec3 Vp=(V-sr*T)/cr,ch0=min(c/max(lum,.004),3.),c1=sqrt(c),ts=c*(1.35-.35*c1),t2=c1*(1.18-.18*c1),df=c*(1.6-.6*c1),nn=normalize(mix(Vp,vN,.62)),sp=mix(vec3(1.),min(ch0,2.),.30);
 float bR=mix(.34,.055,gl),bT=mix(.42,.092,gl),gr=.25+.75*gl,k=vS.x,ak=mix(ao,1.,.35),nq=uG.x*gr*(1.+fb*2.4+fb*fb*3.),x,si,ci,cp,w;
#define LT(i) si=dot(T,uL[i]);ci=sqrt(max(1.-si*si,1e-4));cp=clamp(dot((uL[i]-si*T)/ci,Vp),-1.,1.);x=si+sr+vS.w+fb*.10;w=sat((dot(nn,uL[i])+.55)/1.55);
 LT(0) {float ch=sqrt(.5+.5*cp),q=1.-sqrt(sat(.5+.5*dot(V,uL[0]))),q2=q*q;S+=k*uLc[0]*(sp*(nq*gs(bR*(.45+.75*ch),x+.13)*ch*(.0465+.9535*q2*q2*q))+uG.z*gs(bT,x-.20)*exp(5.*cp-5.)*(.45+.55*gl)*ts+uG.y*gs(bT*.8,x-.05)*exp(-3.65*cp-3.98)*mix(ao,1.,.25)*t2+uG.w*w*w*df);}
 LT(1) {float ch=sqrt(.5+.5*cp);S+=ak*uLc[1]*(sp*(nq*gs(bR*(.45+.75*ch),x+.13)*ch*.10)+uG.z*gs(bT,x-.20)*exp(5.*cp-5.)*(.45+.55*gl)*ts+uG.y*gs(bT*.8,x-.05)*exp(-3.65*cp-3.98)*t2+uG.w*w*w*df);}
 LT(2) {float ch=sqrt(.5+.5*cp);S+=ak*uLc[2]*(sp*(nq*gs(bR*(.45+.75*ch),x+.13)*ch*.10)+uG.z*gs(bT,x-.20)*exp(5.*cp-5.)*(.45+.55*gl)*ts+uG.w*w*w*df);}
 S+=c*mix(uAb,uAt,vN.y*.5+.5)*ao*1.3;S*=mix(1.,.50+.50*sqrt(max(1.-vX.x*vX.x,0.)),sat((vX.z-.9)*.8));
 S+=c*vE*2.+vec3(1.,.62,.30)*vE*.25;o=vec4(pow(tm(S*uExp),vec3(1./2.2)),1.);}
`;
const nz = (x, y, z) => { const l = hypot(x, y, z); return [x / l, y / l, z / l]; };
const LIGHT = { uL: [...nz(-.50, .72, .72), ...nz(.80, .22, -.62), ...nz(-.80, .30, -.60)], uLc: [2.05, 1.92, 1.78, 2.7, 1.55, .92, .80, .85, 1.35], uAt: [.20, .17, .19], uAb: [.09, .05, .06], uG: [1.35, .22, .50, .10], uExp: 1.25 };
const mul = (a, b) => { const o = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; };
/* o: { vs, n, seg, at:{名前:[要素数, Float32Array]}, uni, msaa } 。draw(値) で1枚描く */
export class Kami {
  constructor(cv, o) {
    this.cv = cv; this.o = o; this.ok = false; const g = this.g = cv.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: true, depth: true, stencil: false, powerPreference: 'high-performance' }); if (!g) return;
    cv.addEventListener('webglcontextlost', e => { e.preventDefault(); this.ok = false; });
    this.U = { ...LIGHT, uMinW: .55, ...o.uni }; this.P = this.prog(VLIB + o.vs, FRAG); if (!this.P) return; const S = o.seg, p = []; for (let i = 0; i <= S; i++) for (const s of [-1, 1]) p.push(i / S, s); this.va = g.createVertexArray(); g.bindVertexArray(this.va); this.buf(0, 2, new Float32Array(p), 0); this.nv = p.length / 2;
    for (const [k, [z, d]] of Object.entries(o.at)) { const l = g.getAttribLocation(this.P.p, k); if (l >= 0) this.buf(l, z, d, 1); } this.n = o.n; g.enable(g.DEPTH_TEST); g.clearColor(0, 0, 0, 0); { const R = rng(8), z = new Uint8Array(4096).map(() => R() * 256), t = g.createTexture(); g.activeTexture(g.TEXTURE7); g.bindTexture(g.TEXTURE_2D, t); g.pixelStorei(g.UNPACK_ALIGNMENT, 1); g.texImage2D(g.TEXTURE_2D, 0, g.R8, 64, 64, 0, g.RED, g.UNSIGNED_BYTE, z); g.texParameteri(g.TEXTURE_2D, g.TEXTURE_MIN_FILTER, g.LINEAR); this.U.uNz = 7; } this.ok = true; this.cam({});
  }
  buf(l, z, d, div) { const g = this.g; g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, d, g.STATIC_DRAW); g.enableVertexAttribArray(l); g.vertexAttribPointer(l, z, g.FLOAT, false, 0, 0); g.vertexAttribDivisor(l, div); }
  prog(v, f) { const g = this.g, p = g.createProgram(); for (const [t, s] of [[g.VERTEX_SHADER, v], [g.FRAGMENT_SHADER, f]]) { const h = g.createShader(t); g.shaderSource(h, s); g.compileShader(h); g.attachShader(p, h); if (globalThis.KAMI_DEBUG && !g.getShaderParameter(h, g.COMPILE_STATUS)) console.error('髪のシェーダー ' + g.getShaderInfoLog(h)); } g.linkProgram(p); if (!g.getProgramParameter(p, g.LINK_STATUS)) { console.error('髪の3D', g.getProgramInfoLog(p)); return null; } const u = {}, n = g.getProgramParameter(p, g.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = g.getActiveUniform(p, i), k = a.name.replace('[0]', ''); u[k] = [g.getUniformLocation(p, a.name), a.type, a.size]; } return { p, u }; }
  /* 画面の高さ＝2 になる奥ゆき0の面を、まっすぐ見る。up で上下へ、tilt で見おろす角度 */
  cam({ d = 5, x = 0, y = 0, tilt = 0 }) { this.C = { d, x, y, tilt }; const a = this.a || 1.5, f = d, n = .1, F = 40, pr = new Float32Array([f / a, 0, 0, 0, 0, f, 0, 0, 0, 0, (F + n) / (n - F), -1, 0, 0, 2 * F * n / (n - F), 0]), c = cos(tilt), s = sin(tilt), vw = new Float32Array([1, 0, 0, 0, 0, c, -s, 0, 0, s, c, 0, -x, -y * c, y * s - d, 1]); this.vp = mul(pr, vw); this.py = f; this.eye = [x, y - s * d, c * d]; }
  size(w, h, dp) { const W = max(2, round(w * dp)), H = max(2, round(h * dp)); this.w = w; this.h = h; this.a = w / h; this.dp = dp; if (this.cv.width !== W || this.cv.height !== H) { this.cv.width = W; this.cv.height = H; } this.cam(this.C || {}); }
  /* 場面の点 → 画面の位置（px） */
  at(x, y, z = 0) { const m = this.vp, c = i => m[i] * x + m[4 + i] * y + m[8 + i] * z + m[12 + i], w = c(3); return [(c(0) / w * .5 + .5) * this.w, (.5 - c(1) / w * .5) * this.h, w]; }
  tex(k, w, h, d, unit = 0) { const g = this.g, t = (this.tx ||= {})[k] ||= g.createTexture(); g.activeTexture(g.TEXTURE0 + unit); g.bindTexture(g.TEXTURE_2D, t); g.texImage2D(g.TEXTURE_2D, 0, g.RGBA32F, w, h, 0, g.RGBA, g.FLOAT, d); for (const q of [g.TEXTURE_MIN_FILTER, g.TEXTURE_MAG_FILTER]) g.texParameteri(g.TEXTURE_2D, q, g.NEAREST); for (const q of [g.TEXTURE_WRAP_S, g.TEXTURE_WRAP_T]) g.texParameteri(g.TEXTURE_2D, q, g.CLAMP_TO_EDGE); this.U[k] = unit; }
  draw(v = {}) {
    const g = this.g; if (!this.ok || g.isContextLost()) return; Object.assign(this.U, v); g.viewport(0, 0, this.cv.width, this.cv.height); g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT); g.useProgram(this.P.p); g.bindVertexArray(this.va); const U = { ...this.U, uRes: [this.cv.width, this.cv.height], uVP: this.vp, uEye: this.eye, uPy: this.py };
    for (const k in this.P.u) { const [l, t] = this.P.u[k], x = U[k]; if (x === undefined) continue; t === g.FLOAT ? (x.length ? g.uniform1fv(l, x) : g.uniform1f(l, x)) : t === g.FLOAT_VEC2 ? g.uniform2fv(l, x) : t === g.FLOAT_VEC3 ? g.uniform3fv(l, x) : t === g.FLOAT_VEC4 ? g.uniform4fv(l, x) : t === g.FLOAT_MAT4 ? g.uniformMatrix4fv(l, false, x) : g.uniform1i(l, x); }
    g.drawArraysInstanced(g.TRIANGLE_STRIP, 0, this.nv, this.n);
  }
  free() { this.ok = false; this.g?.getExtension('WEBGL_lose_context')?.loseContext(); }
}

/* ── 表紙：髪のカーテン ── */
const DRAPEVS = `
uniform vec4 uD;uniform vec3 uHc[3];uniform float uO,uEx,uWd,uWi[10];uniform vec2 uM; // uD: 画面の横÷縦, 右の幕の左はし, 左の幕の右はし, 下はし
in vec4 aI,aR; // aI: 右左(1/-1), 横の位置0..1, 房の番号, 房の中の位置  aR: 乱数
float wind(float s){float x=clamp(s,0.,1.)*9.;int i=int(min(floor(x),8.));return mix(uWi[i],uWi[i+1],x-float(i));}
vec3 at(float s){
 float sd=aI.x,q=aI.y,lk=aI.z,y=1.16-s*(1.16-uD.w)*(1.-.10*aR.w*step(-1.05,uD.w)),op=ez(0.,1.,uO*1.42-s*.30-.12*h1(lk*3.7));
 float x0=sd*q*(uD.x+.14),x1=sd>0.?mix(uD.y,uD.x+.10,q):-mix(uD.z,uD.x+.10,q),x=mix(x0,x1,op);
 // 房ごとの、ゆるい波（下へ行くほど大きい）
 float p1=h1(lk*7.13)*6.283,p2=h1(lk*2.31)*6.283,g=smoothstep(.02,.55,s),am=mix(.012,.055,op)*(.6+.8*h1(lk*5.5))*g,k=mix(3.4,5.2,h1(lk*1.9)),th=s*k*2.+p1+.16*sin(uT*.5+p2);
 float r=(.020+.030*h1(lk*9.1))*mix(1.,.72,g)*(1.-.5*smoothstep(.86,1.,s)),a=aI.w*6.283+s*3.+p2;vec2 o=r*sqrt(aR.x)*vec2(cos(a),sin(a));
 vec3 P=vec3(x+am*sin(th)+o.x,y,(h1(lk*4.4)-.5)*.34+am*1.2*cos(th)+o.y);
 P.x+=(n1(s*4.+aR.y*90.)*.010+n1(s*9.+aR.z*70.)*.004)*g;P.x+=.012*sin(uT*.62+lk*.7-s*2.6)*g;
 float w=wind(s),nr=exp(-pow(abs(P.x-uM.x)/.42,2.))*.8+.2;P.x+=w*nr*(.55+.45*aR.x)*smoothstep(0.,.35,s);P.z+=abs(w)*.3*nr*aR.y;
 P.x+=sd*uEx*(1.15+.35*s*s+.2*aR.x);return P;}
void main(){
 float s=aP.x,e=.006;vec3 A=at(s-e),C=at(s+e),P=(A+C)*.5,T=normalize(C-A);float lk=aI.z,v=aR.x-.5,z=sat((P.z+.22)/.44);
 vec3 c=uHc[int(mod(lk*3.+aI.w*2.,3.))];c*=exp(v*.7)*vec3(1.+(aR.y-.5)*.2,1.,1.-(aR.y-.5)*.2);if(aR.w<.05)c*=2.;
 vC=c;vN=normalize(vec3(sin(aI.w*6.283+s*3.)*.6,.12,.35+z));float ao=mix(.10,1.,z*z)*mix(.35,1.,sqrt(aR.x));vS=vec4(ao,ao,.94,(aR.z-.5)*.10+n1(s*5.+lk)*.05);vX.w=aR.w;vE=0.;
 rib(P,T,uWd*(.7+.6*aR.y)*(1.-.75*smoothstep(.9,1.,s)));}
`;
export class Drape {
  constructor(cv, lite) {
    const n = lite ? 2200 : 3800, R = rng(11), I = new Float32Array(n * 4), Q = new Float32Array(n * 4), NL = lite ? 34 : 54; for (let i = 0; i < n; i++) { const l = i % (NL * 2), sd = l < NL ? 1 : -1, j = l % NL; I.set([sd, (j + .5 + (R() - .5) * .5) / NL, l + 1, R()], i * 4); Q.set([R(), R(), R(), R()], i * 4); }
    const [I2, Q2] = front(I, Q, n, i => h1(I[i * 4 + 2] * 4.4) * .34 + .03 * Math.sin(I[i * 4 + 3] * TAU));
    this.k = new Kami(cv, { vs: DRAPEVS, n, seg: lite ? 36 : 42, at: { aI: [4, I2], aR: [4, Q2] }, uni: { uHc: [...lin('#43204a'), ...lin('#5a2844'), ...lin('#2a1330')], uLc: [1.05, .98, 1.22, .5, .35, .34, 1.75, .98, .6], uL: [...nz(-.35, .80, .66), ...nz(.85, .10, -.5), ...nz(-.92, -.12, -.42)], uExp: .42, uG: [1.8, .12, .6, .025], uWd: lite ? .0043 : .0037 } }); this.ok = this.k.ok; this.W = new Float32Array(10); this.V = new Float32Array(10); this.m = [9, 0]; this.o = 0;
  }
  size(w, h, d) { this.k.size(w, h, d); const a = this.k.a, sp = a < 1; this.D = sp ? [a, a * .30, a * .96, -1.25] : [a, a * .42, a * .93, -1.25]; }
  /* マウスや指のいきおいを、上から下へ伝わる波にする */
  push(x, y, vx) { this.m = [x, y]; const j = (1.16 - y) / 2.4 * 9; for (let i = 0; i < 10; i++) this.V[i] += vx * exp(-((i - j) ** 2) / 3.2); }
  step(dt) { const W = this.W, V = this.V; for (let q = 0; q < 2; q++) { const h = dt / 2; for (let i = 1; i < 10; i++) { const l = (W[i - 1] + (W[i + 1] ?? W[i])) / 2 - W[i]; V[i] += (l * 90 - W[i] * 14 - V[i] * 2.6) * h; } for (let i = 1; i < 10; i++) W[i] = cl(W[i] + V[i] * h, -.5, .5); } }
  draw(t, o, ex) { this.k.draw({ uT: t, uD: this.D, uO: o, uEx: ex, uWi: this.W, uM: this.m }); }
}

/* ── 三つ編み：上＝これまで、下＝いま。ひとすじ（細い髪の5本組）が、お客さん1人 ── */
const BRAIDVS = `
uniform sampler2D uTab;uniform vec4 uB,uCut;uniform vec3 uBC[3];uniform float uNow,uSpan,uSb,uK,uF0,uBk,uPr,uSc,uSg,uTh,uDim[3],uWi[10]; // uB: 編み目の中心x, 編んでいる所の高さ, 下の毛束の長さ, 毛束の間かく  uCut: 切ってからの秒, 残る, ついて行く, 向き
in vec4 aI,aR; // aI: だれの束(0,1,2), 何人め, 5本組の何本め, 運命の順番0..1  aR: 乱数
const float TN=480.;
void tab(float m,out vec4 A,out vec4 B){float x=clamp(m,0.,118.)*4.,i=min(floor(x),TN-2.),f=min(x-i,1.);int j=int(i);A=mix(texelFetch(uTab,ivec2(j,0),0),texelFetch(uTab,ivec2(j+1,0),0),f);vec4 b0=texelFetch(uTab,ivec2(j,1),0),b1=texelFetch(uTab,ivec2(j+1,1),0);B=mix(b0,b1,f);if(b0.y>1.&&b1.y<1.)B=b0;if(m<0.){A.x=m*A.z;A.y+=m*uF0;}}
float wind(float y){float x=clamp((1.-y)*.5,0.,1.)*9.;int i=int(min(floor(x),8.));return mix(uWi[i],uWi[i+1],x-float(i));}
float gQ,gR,gAo,gV,gE,gF;vec2 gq; // 束の中の位置など（色ぬりに使う）
vec2 cen(int b,float ph,float rm){float a=ph+float(b)*2.0944;return vec2(1.04*sin(a),.60*sin(2.*a))*rm;}
float cnt(vec4 N,int b){return b==0?N.x:b==1?N.y:N.z;}
vec3 at(float s){
 int b=int(aI.x);float i=aI.y;vec4 A,N,A1,N1;vec3 P;float ang=i*2.39996+aR.w*.25,rd=sqrt(i+.5),mE=uNow-uBk;vec2 w5=vec2(cos(aI.z*2.3+i),sin(aI.z*2.3+i))*(.30+.50*aR.x);tab(uNow,A1,N1);gE=0.;gF=1.;gAo=1.;
 if(s<uSb){
  float m=mE-(1.-s/uSb)*uSpan;tab(m,A,N);float y=uB.y+(A1.x-A.x),rm=uK*(sqrt(N.x)+sqrt(N.y)+sqrt(N.z))/2.2;vec2 c=cen(b,A.y,rm);
  float n=cnt(N,b),R=uK*sqrt(max(n,.01)),tw=A.y*.55+float(b);vec2 q=(vec2(cos(ang+tw),sin(ang+tw))*rd+w5)*uK*vec2(1.06,.92);
  q+=vec2(n1(y*7.+aR.y*90.),n1(y*6.+aR.z*90.))*(.003+.008*step(.95,aR.x))*smoothstep(0.,.02,R);
  P=vec3(uB.x+c.x+q.x,y,c.y+q.y);gQ=length(q)/max(R,.01);gR=R;gq=q/max(R,.01);gV=smoothstep(i-.6,i+.6,n);
  // ほかの束が手前にあると、暗くなる
  float ao=1.;for(int k=0;k<3;k++){if(k==b)continue;float nk=cnt(N,k);if(nk<.5)continue;vec2 o=cen(k,A.y,rm);float rk=uK*sqrt(nk);ao*=1.-.80*smoothstep(rk*1.25,rk*.25,abs(P.x-uB.x-o.x))*smoothstep(-.2*rk,rk*.9,o.y-(c.y+q.y));}gAo=ao;return P;}
 // 編んでいない毛束。ほどけると、はじまりの高さが上がり、長くなる
 float u=(s-uSb)/(1.-uSb);bool ct=b==1&&uCut.x>0.;tab(mE,A,N);if(ct)N1.y=uCut.w;float rm=uK*(sqrt(N.x)+sqrt(N.y)+sqrt(N.z))/2.2,n=cnt(N1,b),R=uK*sqrt(max(n,.01)),dy=A1.x-A.x,full=uB.z+dy,uc=dy/full;
 float len=full*(1.-.13*aR.w*aR.w*(1.-uc))*(.94+.10*h1(floor(i/9.)*3.1)),y=uB.y+dy-u*len,g=smoothstep(0.,.62,u),pa=A.y+uPr*u*full*(1.-.45*u);
 vec2 c=mix(cen(b,pa,rm),vec2(0),g)+vec2(cos(pa*1.3),.5*sin(pa*1.1))*rm*.16*smoothstep(.02,.25,uc)*(1.-u);float X=(b==0?-1.:b==1?1.:0.)*uB.w;
 float tw=pa*.55+float(b);vec2 q=(vec2(cos(ang+tw),sin(ang+tw))*rd+w5)*uK*vec2(1.06,.92)*(1.+.14*u)*(1.-.40*smoothstep(.78,1.,u)*(1.-.5*aR.x));
 float k9=floor(rd*1.4)+floor(ang*.9);q+=vec2(sin(u*4.2+k9*1.9),cos(u*3.7+k9*2.7))*.010*g*(R/.12);q+=vec2(n1(u*2.4+aR.y*90.),n1(u*2.+aR.z*70.))*.006*(1.+3.*step(.95,aR.x))*g;q*=1.+.35*smoothstep(0.,.3,uc)*g;
 float sw=sin(uT*.8+float(b)*1.7-u*2.)*.012*g+wind(y)*g*(.5+.4*float(b==1));
 P=vec3(uB.x+c.x+X*g+q.x+sw*u*1.4,y,c.y+q.y);gQ=length(q)/max(R,.01);gR=R;gq=q/max(R,.01);gV=smoothstep(i-.6,i+.6,n);
 if(ct&&u>=uc){ // 切られた束：残る人は、となりへ。ついて行く人は、ひとつの束になって出ていく。ほかは、落ちて消える
  float t=uCut.x,f=aI.w,v=(u-uc)/(1.-uc);
  if(f<uCut.y){float k=ez(.7,2.1,t-.4*aR.x);vec3 Z=vec3(uB.x-uB.w*g+mix(cen(0,pa,rm).x,0.,g)+q.x*.6+.05,y,.15+q.y*.4);P=mix(P,Z,k);P.z+=.3*k*(1.-k);gE=.35*(1.-smoothstep(2.4,4.2,t))*k;}
  else if(f<uCut.z){float d=.55+.10*aR.y,z=max(t-d,0.),x=.36*pow(z,1.7),L=v*uB.z*(1.-.10*aR.w*aR.w),th=1.42*ez(0.,1.7,t-d-v*.45)+(.42*sin(v*4.6-t*2.7)+.10*sin(v*9.-t*4.+aR.x*2.))*ez(.2,1.4,t-d);float k=ez(0.,1.2,t-d);vec2 hd=vec2(uB.x+X*smoothstep(0.,.62,uc)+c.x*(1.-g),uB.y+dy-uc*full);
   vec3 S=vec3(hd.x+(X*(g-smoothstep(0.,.62,uc)))*(1.-k)+q.x*(1.-.25*k)+sw*u*1.4*(1.-k),hd.y+q.y*.5*k,c.y+q.y);P=S+vec3(x-sin(th)*L,.24*x+.05*k-cos(th)*L,.10*cos(v*4.-t*2.2)*k);gE=k*(.06+.42*pow(.5+.5*sin(v*9.-t*5.+aR.x*4.),8.));gF=1.-smoothstep(4.8,5.8,t);}
  else{float d=.10*aR.x,z=max(t-d,0.),vv=2.4+1.4*aR.y,fall=vv*(z-.42*(1.-exp(-z/.42)));P.y-=fall;P.x+=(aR.z-.35)*.34*ez(0.,1.2,z)+sin(u*3.+z*3.+aR.w*6.)*.05*ez(0.,.8,z);P.z+=(aR.y-.5)*.3*ez(0.,1.,z);gF=1.-smoothstep(.9,1.9,z+aR.w*.3);}
 }
 return P;}
void main(){
 float s=aP.x,e=.0035;int b=int(aI.x);float s2=s>.995?s-e:s+e;vec3 C=at(s2),P=at(s),T=(C-P)*sign(s2-s);if(gF<=.01){hide();return;}if(length(T)<1e-6)T=vec3(0.,-1.,0.);T=normalize(T);
 float dw=h1(aI.y*1.37+aI.x*77.);vec3 c=uBC[b]*exp((dw-.5)*.75+(aR.x-.5)*.35)*vec3(1.+(aR.y-.5)*.22,1.,1.-(aR.y-.5)*.24);if(aR.w<.06)c*=1.8;
 float dim=uDim[b]*gF,rim=mix(.16,1.,pow(min(gQ,1.),1.6));vC=c*mix(.35,1.,dim);vN=normalize(vec3(gq.x,.16,gq.y)+vec3(0,0,.001));vS=vec4(rim*gAo*dim*mix(.45,1.,sat(.5+gq.y*.6-gq.x*.3)),rim*gAo*dim,.93,(aR.z-.5)*.09+n1(P.y*6.+aI.y)*.03);vX.w=aR.w;vE=gE*dim;
 float w=uK*uTh*(.70+.6*aR.y)*step(.02,gV)*gV*sqrt(gF)*(s>uSb?1.-.7*smoothstep(.88,1.,(s-uSb)/(1.-uSb)):1.);
 if(b==1&&uCut.x>0.&&abs(s-uSc)<1.05*uSg)w=0.;rib(P,T,w);}
`;
export class Braid {
  /* rows: 月ごとの [あなた, 小林, そのほか]。cut: 切られる月 */
  constructor(cv, rows, cut, lite) {
    const J = lite ? 4 : 7, R = rng(5), mx = [0, 1, 2].map(b => max(...rows.map(r => r[b])) + 2), I = [], Q = [], f = Array.from({ length: mx[1] }, (_, i) => i); for (let i = f.length - 1; i > 0; i--) { const j = floor(R() * (i + 1)); [f[i], f[j]] = [f[j], f[i]]; } this.rows = rows; this.cut = cut;
    for (let b = 0; b < 3; b++) for (let i = 0; i < mx[b]; i++) for (let j = 0; j < J; j++) { I.push(b, i, j, b === 1 ? (f[i] + .5) / rows[cut - 1][1] : 0); Q.push(R(), R(), R(), R()); }
    const [I2, Q2] = front(I, Q, Q.length / 4, i => I[i * 4 + 1]);
    this.k = new Kami(cv, { vs: BRAIDVS, n: Q.length / 4, seg: this.sg = lite ? 80 : 110, at: { aI: [4, I2], aR: [4, Q2] }, uni: { uBC: [...lin('#4c2450'), ...lin('#a8461f'), ...lin('#a78a5e')], uLc: [1.35, 1.24, 1.16, 1.5, .85, .55, .48, .46, .70], uExp: .66, uG: [1.7, .16, .6, .035], uDim: [1, 1, 1], uK: .0098, uTh: lite ? .46 : .34 } }); this.ok = this.k.ok; if (!this.ok) return;
    this.W = new Float32Array(10); this.V = new Float32Array(10); this.table();
  }
  table() { // 0.25か月ごと：縦の位置・編み目の角度・はやさ・ほぐれ／人数
    const N = 480, d = new Float32Array(N * 8), rw = this.rows, c = this.cut, K = this.K || .0098, val = (m, b) => { const L = rw.length - 1; if (m >= c - 1 && m < c) return rw[c - 1][b]; const i = min(L, floor(m)), j = min(L, i + 1); return mix(rw[i][b], rw[j][b], m - i); }; let y = 0, ph = .4; const RM = 3.4 * sqrt(176) / 2.2; this.Y = []; this.F = [];
    for (let i = 0; i < N; i++) { const m = i / 4, n = [0, 1, 2].map(b => val(m, b)), rm = (sqrt(n[0]) + sqrt(n[1]) + sqrt(n[2])) / 2.2, v = .088 * (.30 + .70 * cl(rm / (RM * .82))); const lo = sm(c, c + 5, m); d.set([y, ph, v, lo * .8], i * 4); d.set([...n, 0], (N + i) * 4); this.Y.push(y); this.F.push(TAU / (5.7 * K * rm)); if (!i) { this.v0 = v; this.f0 = v * TAU / (5.7 * K * rm); } const dy = v * .25; y += dy; ph += TAU * dy / (5.7 * K * rm); }
    this.k.tex('uTab', N, 2, d, 0);
  }
  y(m) { if (m < 0) return m * this.v0; const x = cl(m, 0, 118) * 4, i = min(478, floor(x)); return mix(this.Y[i], this.Y[i + 1], x - i); }
  size(w, h, d) { this.k.size(w, h, d); }
  place(x, y, len, gap) { this.b = [x, y, len, gap]; }
  push(y, vx) { const j = (1 - y) / 2 * 9; for (let i = 0; i < 10; i++) this.V[i] += vx * exp(-((i - j) ** 2) / 4); }
  step(dt) { const W = this.W, V = this.V; for (let i = 0; i < 10; i++) { V[i] += (-W[i] * 26 - V[i] * 3.2) * dt; W[i] = cl(W[i] + V[i] * dt, -.35, .35); } }
  /* now: 何か月め（はさみのあとは、切られた月で止める） / o.cut: 切ってからの秒 / o.back: ほどけた月数 / o.dim: 束ごとの明るさ */
  draw(t, now, o = {}) {
    const bk = o.back || 0, mE = now - bk, ye = this.y(mE), dy = this.y(now) - ye, top = this.k.C.y + 1.12 - this.b[1] - dy; let sp = 1; while (sp < 160 && ye - this.y(mE - sp) < top) sp += .5; const L = max(top, .1) + dy + this.b[2], sb = cl(max(top, .1) / L, .2, .8), p = x => { x = cl(x, .3, 119) * 4; return this.F[floor(x)]; };
    this.k.draw({ uT: t, uNow: now, uSpan: sp, uSb: sb, uB: this.b, uBk: bk, uPr: p(mE), uSc: sb + dy / (dy + this.b[2]) * (1 - sb), uSg: 1 / this.sg, uCut: [o.cut || 0, 14 / 229, 94 / 229, 229], uDim: o.dim || [1, 1, 1], uWi: this.W, uK: this.K || .0098, uF0: this.f0 });
  }
  tail(b) { const [x, y, l, g] = this.b; return this.k.at(x + (b - 1) * g, y - l * .8, 0); }
}

/* ── 毛の生えた日本地図：ひとすじ＝美容室5軒（スマホは10軒）。くしでとかせる ── */
const NIHONVS = `
uniform vec3 uRc[9];uniform vec4 uTr[10],uMe;uniform float uTa[10],uGrow,uHt,uMd;
in vec4 aI,aR; // aI: 地図の位置x,y, 地方の番号, 長さ
vec2 gL;
vec3 at(float s){vec2 p=aI.xy;float me=uMe.w*exp(-dot(p-uMe.xy,p-uMe.xy)/(uMe.z*uMe.z)),h=uHt*aI.w*(.62+.7*aR.x)*(1.+1.1*me)*ez(0.,1.,uGrow*1.7-aR.y*.7);
 vec2 l=vec2(.20+.34*n1(p.x*3.+uT*.32)+.14*sin(p.x*7.-uT*1.1+p.y*4.),.22+.26*n1(p.y*3.4-uT*.24+9.))+(aR.zw-.5)*.5;
 for(int i=0;i<10;i++){vec2 d=p-uTr[i].xy;l+=uTr[i].zw*uTa[i]*exp(-dot(d,d)/.0085);}gL=l;
 float m=length(l),a=1.5*(1.-exp(-m*1.05))+1e-3;vec2 d=l/max(m,1e-4);return vec3(p+d*h*(1.-cos(a*s))/a,h*sin(a*s)/a);}
void main(){float s=aP.x,e=.02;vec3 A=at(max(s-e,0.)),C=at(min(s+e,1.)),P=(A+C)*.5,T=normalize(C-A+vec3(0,0,1e-5));int r=int(aI.z);
 float me=uMe.w*exp(-dot(aI.xy-uMe.xy,aI.xy-uMe.xy)/(uMe.z*uMe.z*.6));vec3 c=uRc[r]*exp((aR.x-.5)*.6)*vec3(1.+(aR.z-.5)*.2,1.,1.-(aR.z-.5)*.2);c=mix(c,vec3(.86,.36,.05),me*.85);
 vC=c*mix(1.,.55,uMd*(1.-me));vN=normalize(vec3(gL*.5,1.));float ao=mix(.22,1.,pow(s,.8));vS=vec4(ao,ao,.86,(aR.y-.5)*.25);vX.w=aR.w;vE=me*.35;rib(P,T,.0021*(.75+.5*aR.y)*(1.-.72*s)*step(.001,uGrow));}
`;
export class Nihon {
  /* pt: [x, y, 地方, 本数, 広がり] の並び（場面の座標） */
  constructor(cv, lite) { this.cv = cv; this.lite = lite; this.tr = new Float32Array(40); this.ta = new Float32Array(10); this.ti = 0; this.me = [0, 0, .06, 0]; this.md = 0; this.lx = null; }
  set(pt, w, h, dp) {
    const R = rng(3), I = [], Q = []; let e = 0; for (const [x, y, g, n, r] of pt) { e += n; const k = floor(e); e -= k; for (let i = 0; i < k; i++) { const a = R() * TAU, q = r * sqrt(-Math.log(1 - R() * .93)) * .8; I.push(x + cos(a) * q, y + sin(a) * q, g, .72 + .5 * min(1, n / (r * r * 90000 + 1))); Q.push(R(), R(), R(), R()); } } this.n = I.length / 4;
    this.k?.free(); if (this.k) { const c = this.cv.cloneNode(); this.cv.replaceWith(c); this.cv = c; }
    this.k = new Kami(this.cv, { vs: NIHONVS, n: this.n, seg: this.lite ? 5 : 7, at: { aI: [4, new Float32Array(I)], aR: [4, new Float32Array(Q)] }, uni: { uRc: ['#878c96', '#3b2a2a', '#5b2a55', '#a5596a', '#b4552d', '#b99467', '#7c7a4d', '#8d4a3c', '#8d4a3c'].flatMap(lin), uLc: [1.5, 1.42, 1.32, .9, .6, .42, .55, .55, .72], uAt: [.40, .36, .36], uAb: [.26, .22, .22], uExp: .80, uG: [1.2, .2, .5, .20], uHt: .115, uMinW: .7 } }); this.ok = this.k.ok; this.k.size(w, h, dp); this.k.cam({ d: 5, y: 0, tilt: .52 }); return this.n;
  }
  /* 画面の点（px）→ 地図の上の点 */
  un(px, py) { const m = this.k.vp, X = px / this.k.w * 2 - 1, Y = 1 - py / this.k.h * 2, a = m[0] - X * m[3], b = m[4] - X * m[7], c = X * m[15] - m[12], d = m[1] - Y * m[3], e = m[5] - Y * m[7], f = Y * m[15] - m[13], D = a * e - b * d; return [(c * e - b * f) / D, (a * f - c * d) / D]; }
  comb(px, py) { const [x, y] = this.un(px, py), l = this.lx; if (!l) { this.lx = [x, y]; return; } const dx = x - l[0], dy = y - l[1], d = hypot(dx, dy); if (d < .035) return; const i = this.ti = (this.ti + 1) % 10; this.tr.set([x, y, dx / d * 1.9, dy / d * 1.9], i * 4); this.ta[i] = 1; this.lx = [x, y]; }
  step(dt) { for (let i = 0; i < 10; i++) this.ta[i] = max(0, this.ta[i] - dt * .42); }
  draw(t, grow) { const a = this.ta.map(x => sm(0, .75, x)); this.k.draw({ uT: t, uGrow: grow, uTr: this.tr, uTa: a, uMe: this.me, uMd: this.md }); }
}

/* ── 売上100円＝100本の髪 ── */
const HYAKUVS = `
uniform vec4 uH,uRw;uniform vec3 uGc[17];uniform float uC[17],uHv; // uH: 左, 間かく, 上, 長さ  uRw: 1段の本数, 段の間, －, －
in vec4 aI,aR; // aI: 何本目の髪か, 束の中の番号, なにに使うか, その中の順番
vec3 at(float s){float L=aI.x,row=floor(L/uRw.x),co=L-row*uRw.x,x=uH.x+(co+.5)*uH.y,a=aI.y*2.39996+L,r=uH.y*.40*sqrt((aI.y+.5)/uRw.z),y0=uH.z-row*uRw.y,k=h1(L*3.3);
 vec2 q=r*vec2(cos(a+s*1.5),sin(a+s*1.5))*(1.+.35*s)*(1.-.5*smoothstep(.85,1.,s));vec3 P=vec3(x+q.x+(.010*sin(s*5.+k*6.3)+.012*sin(uT*.8+L*.21-s*2.))*s,y0-s*uH.w*(.90+.10*k-.05*aR.x),q.y+.03*(k-.5));
 int g=int(aI.z);float t=uC[g]-aI.w*.028;if(t>0.&&s>.13){float z=max(t-.03*aR.x,0.),an=(k-.5)*2.2*ez(0.,.9,z);vec2 o=vec2(x,y0-uH.w*.5),d=P.xy-o;P.xy=o+vec2(d.x*cos(an)-d.y*sin(an),d.x*sin(an)+d.y*cos(an));P.y-=2.6*z*z;P.x+=(k-.5)*.35*z;}return P;}
void main(){float s=aP.x,e=.012;int g=int(aI.z);float t=uC[g]-aI.w*.028;vec3 A=at(max(s-e,0.)),C=at(min(s+e,1.)),P=(A+C)*.5,T=C-A;if(t>1.6&&s>.13+uH.w*0.+.06){hide();return;}T=normalize(T+vec3(0,1e-6,0));
 float a=aI.y*2.39996+aI.x;vec3 c=uGc[g]*exp((aR.x-.5)*.7);if(aI.x>99.5)c=vec3(.36,.37,.40)*exp((aR.x-.5)*.6);float dm=uHv<0.||int(uHv)==g?1.:.35;vC=c*dm;vN=vec3(cos(a),.1,sin(a));float ao=mix(.35,1.,sqrt((aI.y+.5)/uRw.z))*mix(.55,1.,smoothstep(0.,.12,s));vS=vec4(ao*dm,ao*dm,.92,(aR.y-.5)*.1+(h1(aI.x)-.5)*.16);vX.w=aR.z;vE=0.;
 float w=uRw.w*(.7+.6*aR.y)*(1.-.7*smoothstep(.9,1.,s));if(t>0.&&abs(s-.13)<.045)w=0.;rib(P,T,w);}
`;
export class Hyaku {
  constructor(cv, sizes, cols, lite) { const J = lite ? 16 : 26, R = rng(9), I = [], Q = [], N = Math.round(sizes.reduce((a, b) => a + b, 0)); let c = 0, g = 0, st = 0; for (let l = 0; l < N; l++) { while (g < sizes.length - 1 && l + .5 > c + sizes[g]) { c += sizes[g++]; st = l; } for (let j = 0; j < J; j++) { I.push(l, j, g, l - st); Q.push(R(), R(), R(), R()); } } this.N = N; this.J = J; this.t = new Float32Array(17).fill(-1);
    this.k = new Kami(cv, { vs: HYAKUVS, n: I.length / 4, seg: 26, at: { aI: [4, new Float32Array(I)], aR: [4, new Float32Array(Q)] }, uni: { uGc: Array.from({ length: 17 }, (_, i) => lin(cols[i % cols.length])).flat(), uLc: [1.05, .97, .88, .8, .5, .33, .34, .33, .46], uExp: .52, uG: [1.6, .14, .55, .03] } }); this.ok = this.k.ok; }
  /* len: 画面の高さのうち、髪に使う割合。mark(n): n本目の右はしの場所（px）と、髪の長さ */
  mark(n) { const r = Math.floor((n - .01) / this.per), x = this.uH[0] + (n - r * this.per) * this.sp, y = this.uH[2] - r * this.gap, p = this.k.at(x, y), q = this.k.at(x, y - this.uH[3]); return [p[0], p[1], q[1] - p[1]]; }
  size(w, h, d, per, len = 1) { this.k.size(w, h, d); const a = this.k.a, rows = Math.ceil(this.N / per); this.per = per; this.sp = 2 * a * .94 / per; this.gap = 1.9 * len / rows; this.uH = [-a * .94, this.sp, .93, this.gap * .86]; this.uRw = [per, this.gap, this.J, this.sp * .075]; }
  draw(t, dt, hv = -1) { for (let i = 0; i < 17; i++) if (this.t[i] >= 0) this.t[i] += dt; this.k.draw({ uT: t, uH: this.uH, uRw: this.uRw, uC: this.t, uHv: hv }); }
}
