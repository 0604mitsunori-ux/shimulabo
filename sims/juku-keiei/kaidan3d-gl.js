// 学年の階段：GPUの共通部品（光の計算・仕上げ・人・灯り・石段のシェーダー）
import * as THREE from '../../assets/three/three.module.js';
export { THREE };
export const HS = .80, DS = 1.30, KS = .0105, LS0 = -(HS + DS), LSL = 28.6, LMX = 19.6;   // 段の高さ・奥ゆき・曲がり、光の地図のはじまりと長さ・横はば
export const Zr = i => -i * DS, Sr = i => i * (HS + DS);
export const NOISE = `precision highp float;precision highp int;precision highp sampler2D;
float h1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
uniform sampler2D uNz;
float n2(vec2 x){return texture(uNz,x*.0625).r;}
float fb(vec2 p){return texture(uNz,p*.0625).g;}
float sat(float x){return clamp(x,0.,1.);}
`;
// 模様の絵をつくる（512×512。16マスでくり返す）
const LAT = (n, sd) => { const a = new Float32Array(n * n); let s = sd * 7919 + 13; for (let i = 0; i < n * n; i++) { s = (s * 1664525 + 1013904223) % 4294967296; a[i] = s / 4294967296; } return a; };
let L16; // 絵の R と同じ模様を、計算でも出せるように（家を置く所を、地面の絵とそろえる）
export const noise16 = (x, y) => { const a = L16 ||= LAT(16, 1), i = Math.floor(x), j = Math.floor(y), s = t => t * t * (3 - 2 * t), u = s(x - i), v = s(y - j), m = q => (q % 16 + 16) % 16, g = (p, q) => a[m(q) * 16 + m(p)]; return (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v; };
export function noiseTex() {
  const S = 512, L = LAT, lay = (n, sd) => { const a = L(n, sd), o = new Float32Array(S * S), k = n / S; for (let y = 0; y < S; y++) { const Y = y * k, j = Math.floor(Y), v = Y - j, w = v * v * (3 - 2 * v), r0 = j % n * n, r1 = (j + 1) % n * n; for (let x = 0; x < S; x++) { const X = x * k, i = Math.floor(X), u = X - i, q = u * u * (3 - 2 * u), i1 = (i + 1) % n; o[y * S + x] = (a[r0 + i] * (1 - q) + a[r0 + i1] * q) * (1 - w) + (a[r1 + i] * (1 - q) + a[r1 + i1] * q) * w; } } return o; };
  const A = lay(16, 1), B = lay(32, 2), C = lay(64, 3), E = lay(128, 4), H = lay(16, 5), d = new Uint8Array(S * S * 2); for (let i = 0; i < S * S; i++) { d[i * 2] = A[i] * 255; d[i * 2 + 1] = (H[i] * .5 + B[i] * .27 + C[i] * .15 + E[i] * .08) * 255; }
  const t = new THREE.DataTexture(d, S, S, THREE.RGFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = 4; t.unpackAlignment = 1; t.needsUpdate = true; return t;
}
// 場面の光（どのシェーダーも、同じ月と空を使う）
export const LIT = `uniform vec3 uMd,uMc,uAt,uAb;uniform vec4 uGl[2];uniform vec3 uGc;uniform sampler2D uLM;uniform float uT;
vec3 amb(vec3 n){return mix(uAb,uAt,n.y*.5+.5)*(1.+.25*n.z);}
vec3 moonl(vec3 n,float w){return uMc*max(0.,(dot(n,uMd)+w)/(1.+w));}
vec3 globes(vec3 p,vec3 n,float w){vec3 s=vec3(0);for(int i=0;i<2;i++){vec3 d=uGl[i].xyz-p;float q=dot(d,d);s+=uGc*uGl[i].w*max(0.,(dot(n,d)/sqrt(q)+w)/(1.+w))/(q*.9+.18);}return s;}
`;
/* ── 仕上げ：光のにじみ・色 ── */
export const TRIVS = `out vec2 vU;void main(){vU=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}`;
const DOWNFS = `precision highp float;uniform sampler2D uI;uniform vec4 uD;in vec2 vU;out vec4 o; // uD: 1マス, しきい値, 最初か
vec3 g(vec2 p){vec3 c=texture(uI,p).rgb;if(uD.w>.5){c=min(max(c,vec3(0)),vec3(18.));float m=max(c.r,max(c.g,c.b));c*=max(m-uD.z,0.)/max(m,1e-3);}return c;}
void main(){vec2 d=uD.xy;o=vec4((g(vU+d*vec2(-1,-1))+g(vU+d*vec2(1,-1))+g(vU+d*vec2(-1,1))+g(vU+d*vec2(1,1)))*.25,1.);}`;
const UPFS = `precision highp float;uniform sampler2D uI,uJ;uniform vec4 uD;in vec2 vU;out vec4 o;
void main(){vec2 d=uD.xy;vec3 c=texture(uI,vU).rgb*4.+(texture(uI,vU+vec2(d.x,0)).rgb+texture(uI,vU-vec2(d.x,0)).rgb+texture(uI,vU+vec2(0,d.y)).rgb+texture(uI,vU-vec2(0,d.y)).rgb)*2.+texture(uI,vU+d).rgb+texture(uI,vU-d).rgb+texture(uI,vU+vec2(d.x,-d.y)).rgb+texture(uI,vU+vec2(-d.x,d.y)).rgb;o=vec4(c/16.*uD.z+texture(uJ,vU).rgb,1.);}`;
const POSTFS = NOISE + `uniform sampler2D uI,uB;uniform vec4 uK;uniform float uT,uFd,uTr;in vec2 vU;out vec4 o; // uK: 明るさ, にじみ, まわりの暗さ, 粒
vec3 tm(vec3 x){x*=.92;return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec4 s=texture(uI,vU);float a=1.-sat(s.a);vec3 c=max(s.rgb,vec3(0));vec3 b=texture(uB,vU).rgb*uK.y;vec2 q=vU-.5;float v=1.-uK.z*dot(q,q)*2.;c=c*uK.x*v;b*=uK.x;
 if(uTr>.5){vec3 t=sqrt(tm(c)),g=sqrt(tm(b));t=t+g*(1.-t);float A=max(a,max(g.r,max(g.g,g.b)));o=vec4(min(t,vec3(A)),A)*uFd;return;}
 c+=b;float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,1.08);c=mix(c*vec3(.94,.985,1.10),c*vec3(1.03,1.,.95),sat(l*2.2));c=pow(tm(max(c,0.)),vec3(1./2.2));c+=(h2(gl_FragCoord.xy+fract(uT)*61.)-.5)*uK.w;o=vec4(c*uFd,1.);}`;
/* 重ね方：アルファには「まだ見えている背景の割合」を入れる（最初は1。物があれば0になる）。背景なしでも、ふちがきれいに抜ける。add=光を足す。pre=色はもう、すけ具合をかけてある */
export function blend(m, transparent = false, add = false, pre = false) { const T = THREE; m.blending = T.CustomBlending; m.blendEquation = T.AddEquation; m.blendSrc = transparent && !pre && !add ? T.SrcAlphaFactor : T.OneFactor; m.blendDst = add ? T.OneFactor : transparent ? T.OneMinusSrcAlphaFactor : T.ZeroFactor; m.blendSrcAlpha = T.ZeroFactor; m.blendDstAlpha = add ? T.OneFactor : transparent ? T.OneMinusSrcAlphaFactor : T.ZeroFactor; m.transparent = transparent; return m; }
export const sm3 = o => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, ...o });
export const un = o => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, { value: v }]));
export class Quad { constructor() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.m = new THREE.Mesh(g); this.m.frustumCulled = false; this.s = new THREE.Scene(); this.s.matrixAutoUpdate = false; this.s.add(this.m); this.c = new THREE.Camera(); } draw(r, mat, t) { this.m.material = mat; r.setRenderTarget(t); r.render(this.s, this.c); } }
export class Post {
  constructor(r, lite) {
    this.r = r; this.lite = lite; const T = THREE, h = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false, stencilBuffer: false }; this.q = new Quad(); this.n = lite ? 3 : 5;
    const gl = r.getContext(), small = !!gl.getExtension('EXT_color_buffer_float') && (gl.getInternalformatParameter(gl.RENDERBUFFER, gl.R11F_G11F_B10F, gl.SAMPLES)?.[0] || 0) >= 4, s = small ? { ...h, format: 'RGB', internalFormat: 'R11F_G11F_B10F' } : h; this.mk = a => new T.WebGLRenderTarget(8, 8, { ...(a ? h : s), depthBuffer: true, samples: lite ? 0 : this.sm }); this.sm = 4; this.hdr = this.hN = this.mk(0); this.hA = small ? null : this.hN; this.dn = Array.from({ length: this.n }, () => new T.WebGLRenderTarget(4, 4, s)); this.up = Array.from({ length: this.n - 1 }, () => new T.WebGLRenderTarget(4, 4, s));
    const V4 = (...a) => new T.Vector4(...a), o = { vertexShader: TRIVS, depthTest: false, depthWrite: false, blending: T.NoBlending };
    this.mD = sm3({ ...o, fragmentShader: DOWNFS, uniforms: un({ uI: null, uD: V4() }) }); this.mU = sm3({ ...o, fragmentShader: UPFS, uniforms: un({ uI: null, uJ: null, uD: V4() }) }); this.mP = sm3({ ...o, fragmentShader: POSTFS, uniforms: un({ uI: null, uB: null, uK: V4(1, .1, .3, .02), uT: 0, uFd: 1, uTr: 0 }) }); this.P = this.mP.uniforms;
  }
  // ふちのなめらかさ（MSAA）。画面が細かい時は4、重い時は2
  ms(n) { if (this.lite || n === this.sm) return; this.sm = n; for (const t of [this.hN, this.hA]) if (t) { t.samples = n; t.dispose(); } }
  // 背景なし（すける）の時だけ、アルファのある入れ物を使う
  alpha(on) { const t = on ? (this.hA ||= this.mk(1)) : this.hN; if (t !== this.hdr) { this.hdr = t; if (this.w) t.setSize(this.w, this.h); } }
  size(w, h) { if (w === this.w && h === this.h) return; this.w = w; this.h = h; this.hdr.setSize(w, h); let a = w, b = h; this.dn.forEach((t, i) => { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); t.setSize(a, b); this.up[i]?.setSize(a, b); }); }
  draw(scene, cam, out = null) {
    const r = this.r, q = this.q, D = this.mD.uniforms, U = this.mU.uniforms; r.setRenderTarget(this.hdr); r.setClearColor(0, 1); r.clear(); r.render(scene, cam);
    let s = this.hdr; this.dn.forEach((t, i) => { D.uI.value = s.texture; D.uD.value.set(.5 / t.width, .5 / t.height, .80, i ? 0 : 1); q.draw(r, this.mD, t); s = t; });
    for (let i = this.n - 2; i >= 0; i--) { U.uI.value = s.texture; U.uJ.value = this.dn[i].texture; U.uD.value.set(1 / s.width, 1 / s.height, 1.0, 0); q.draw(r, this.mU, this.up[i]); s = this.up[i]; }
    this.P.uI.value = this.hdr.texture; this.P.uB.value = s.texture; q.draw(r, this.mP, out);
  }
  dispose() { for (const t of [this.hN, this.hA, ...this.dn, ...this.up]) t?.dispose(); for (const m of [this.mD, this.mU, this.mP]) m.dispose(); this.q.m.geometry.dispose(); }
}
/* 光の地図：石段を1枚に広げた絵に、灯り1つずつの明かりを足していく。アルファ＝人のかげ（かけ算） */
const f = v => v.toFixed(4);
export const LMVS = `precision highp float;in vec4 iA,iB;out vec3 vL;out vec4 vC;out vec2 vS; // iA: 灯りの場所(x,y,z), 強さ  iB: 色, 体のうしろの向き(1で手前を向く)
void main(){float r=floor((-iA.z+.30)/${f(DS)}),s0=(r-1.62)*${f(HS + DS)},s1=(r+2.0)*${f(HS + DS)};vec2 q=position.xy*.5+.5;float x=iA.x+position.x*2.9,s=mix(s0,s1,q.y);vS=vec2(x,s);vL=iA.xyz;vC=vec4(iB.rgb*iA.w,iB.w);
 gl_Position=vec4(x/${f(LMX / 2)},(s-(${f(LS0)}))/${f(LSL)}*2.-1.,0.,1.);if(iA.w<.0005)gl_Position=vec4(2.,2.,2.,1.);}`;
export const LMFS = `precision highp float;in vec3 vL;in vec4 vC;in vec2 vS;out vec4 o;
void main(){float k=floor(vS.y/${f(HS + DS)}),l=vS.y-k*${f(HS + DS)};bool rs=l<${f(HS)};vec3 p=rs?vec3(vS.x,(k-1.)*${f(HS)}+l,-k*${f(DS)}):vec3(vS.x,k*${f(HS)},-k*${f(DS)}-(l-${f(HS)})),n=rs?vec3(0,0,1):vec3(0,1,0);
 vec3 d=vL-p;float q=dot(d,d),e=max(dot(n,d),0.)/sqrt(q)/(q+.10);float dz=d.z,b=mix(1.,smoothstep(.62,-.10,dz)*.94+.06,vC.w);e*=b;float w=1.-smoothstep(1.9,2.85,abs(d.x));
 vec2 a=vec2(p.x-vL.x,p.z-(vL.z-.26));float ao=rs?0.:exp(-(a.x*a.x*22.+a.y*a.y*26.))*.62*step(abs(p.y-vL.y+.20),.42);if(rs){float t=vL.y-.17-p.y;ao=exp(-a.x*a.x*34.)*smoothstep(.42,.05,t)*step(-.02,t)*step(abs(p.z-vL.z+.25),.4)*.55;}
 o=vec4(vC.rgb*e*w,1.-ao*vC.w);}`;
/* ── 石段 ── */
export const STVS = `in vec4 aA;uniform float uW,uXa,uBn;uniform vec2 uLb;uniform float uKi[11],uBl[11];out vec3 vP,vN;out vec4 vA; // aA: 種類, 段, 光の地図の場所s, かげ
void main(){vec3 p=position;float m=aA.x;int r=int(aA.y+1.5);float k=uKi[clamp(r,0,10)];if(m<.5)p.x*=uW*.5;else if(m<1.5)p.x+=uXa;else if(m<2.5)p.x=uW*.5*sign(p.x)+(p.x-sign(p.x));else if(m<3.5){p.x=-uW*.5+.16+p.x*uLb.x*k;p.y=aA.y*${f(HS)}+p.y*uLb.y*k;p.z=-aA.y*${f(DS)}+p.z;}else{p.x=uXa+sign(p.x)*(.66+(abs(p.x)-1.)*max(0.,uBl[clamp(r,0,10)]-.66));p.y=aA.y*${f(HS)}+p.y*uBn;}
 p.z+=${f(KS)}*p.x*p.x;vP=p;vN=normal;vA=aA;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);if(m>3.5&&(uBn<.02||uBl[clamp(r,0,10)]<.7))gl_Position=vec4(2.,2.,2.,1.);}`;
export const STFS = NOISE + LIT + `uniform float uOp[11],uAim[11];uniform vec4 uSea;uniform vec3 uFog;uniform float uW,uLx;in vec3 vP,vN;in vec4 vA;out vec4 o;
void main(){int r=clamp(int(vA.y+1.5),0,10);float op=uOp[r],aim=uAim[r],m=vA.x;vec3 n=normalize(vN);float up=smoothstep(.55,.95,n.y);vec3 V=normalize(cameraPosition-vP);
 vec2 q=up>.5?vec2(vP.x,vP.z):vec2(vP.x,vP.y);float row=floor(vA.y+.01);
 // 石の1つ1つ。段ごとに、つぎ目をずらす
 float bw=1.55,bx=vP.x/bw+h1(row+3.)*3.7,ib=floor(bx),fx=(bx-ib)*bw,jo=1.-smoothstep(.006,.030,min(fx,bw-fx)),tone=h2(vec2(ib,row+17.));float g=fb(q*2.3+row*5.),g2=n2(q*21.),g3=n2(q*58.);
 vec3 c=mix(vec3(.205,.225,.275),vec3(.330,.340,.375),tone*.55+g*.45);c*=.80+.28*g2+.10*g3;c=mix(c,vec3(.17,.215,.19),smoothstep(.60,.86,g)*.40*(1.-up*.5));
 if(m>.5&&m<1.5)c*=1.12;if(m>1.5&&m<2.5){c*=.75;}
 float ao=vA.w;vec2 uv=vec2(vP.x/${f(LMX)}+.5,(vA.z-(${f(LS0)}))/${f(LSL)});vec4 L=texture(uLM,uv);ao*=mix(1.,L.a,step(m,1.5));
 if(m>2.5&&m<3.5){c=vec3(.075,.052,.038)*(.8+.5*n2(vec2(q.x*3.,q.y*46.)));}
 if(m>3.5){c=vec3(.27,.165,.090)*(.75+.5*n2(vec2(vP.x*2.2,vP.z*44.+vP.y*44.)));}
 // 季節：雪・花びら・落ち葉が、段のすみに
 if(m<1.5&&up>.3){float ed=smoothstep(.45,.0,abs(fract(-vP.z/${f(DS)}+.001*0.)-1.+.02)),sn=fb(q*1.7+9.);c=mix(c,vec3(.82,.88,.98),uSea.w*smoothstep(.50,.66,sn+ed*.32)*.92);vec2 cq=q*7.,ic=floor(cq);float hh=h2(ic+row*7.);vec2 pc=fract(cq)-.5-(vec2(h1(hh*91.),h1(hh*57.))-.5)*.6;float pr=length(pc*mat2(cos(hh*40.),-sin(hh*40.),sin(hh*40.),cos(hh*40.))*vec2(1.,1.7)),den=.035+.50*smoothstep(.55,.74,sn+ed*.26);if(hh<den){float a=smoothstep(.24,.16,pr)*smoothstep(1.3,.4,length(fwidth(cq)));c=mix(c,vec3(.93,.60,.70),a*uSea.x*.9);c=mix(c,mix(vec3(.72,.30,.08),vec3(.80,.52,.12),h1(hh*13.)),a*uSea.z*.85);}}
 c*=1.-.55*jo*step(m,.5);float sh=1.;vec3 l=amb(n)*ao*.80+moonl(n,.05)*mix(.50,.30,1.-ao)*sh+L.rgb*1.12+globes(vP,n,.1)*.55;
 // 段の角に、月が当たる
 float ed=smoothstep(.35,.8,n.y)*smoothstep(.985,.75,n.y);l+=uMc*ed*.85;
 vec3 e=c*l;float H=normalize(V+uMd).y;e+=uMc*pow(max(dot(n,normalize(V+uMd)),0.),26.)*.16*(.4+g2)*up;
 vec3 gh=mix(uFog*.42,c*l*.30,.45)+uMc*ed*.055;e=mix(gh,e,mix(.10,1.,op));
 e+=aim*(vec3(1.,.70,.34)*(ed*1.5+up*.0)+vec3(1.,.66,.30)*.055*(1.-up)*smoothstep(.0,${f(HS)},fract((vP.y+20.*${f(HS)})/${f(HS)}-.001)*${f(HS)})*step(m,.5));
 if(m>2.5&&m<3.5&&vA.w>2.){vec2 h=vec2(fract(vP.x*3.),vP.y);float pw=.80+.20*n2(vec2(vP.x*9.,vP.y*60.));e=mix(vec3(.050,.058,.082),vec3(1.28,.86,.44)*pw,op);}
 float fd=smoothstep(-2.9,-1.0,vP.y-max(0.,-vP.z-1.)*.0);e=mix(uFog*.55,e,m>1.5&&m<2.5?smoothstep(0.,1.,vA.w):fd);
 o=vec4(e,1.);}`;
/* ── 人 ── */
export const PV_ = `in vec4 aP,aB,aQ;in vec3 aN;uniform sampler2D uBt,uIt,uCt;out vec4 vA,vB,vD,vC;flat out int vI; // 小さな三角形が多いので、色の計算へわたす値は、4つにつめる（1人ずつの値は、色の計算の中で、番号から読む）
vec4 I(int c,int r){return texelFetch(uIt,ivec2(c,r),0);}
void main(){int id=int(aP.w+.5);vec3 p=aP.xyz/14000.;float fl=aQ.w,kd=mod(fl,32.);vec4 e=I(3,id);bool sit=fract(e.w*.1)*10.>.5;
 int a=int(aB.x)*3,b=int(aB.y)*3;float w=aB.z/255.;vec4 q=vec4(p,1.);vec4 a0=texelFetch(uBt,ivec2(a,id),0),a1=texelFetch(uBt,ivec2(a+1,id),0),a2=texelFetch(uBt,ivec2(a+2,id),0),b0=texelFetch(uBt,ivec2(b,id),0),b1=texelFetch(uBt,ivec2(b+1,id),0),b2=texelFetch(uBt,ivec2(b+2,id),0);
 vec4 m0=mix(b0,a0,w),m1=mix(b1,a1,w),m2=mix(b2,a2,w);vec3 P=vec3(dot(m0,q),dot(m1,q),dot(m2,q));vA=vec4(P,aQ.x/255.);vB=vec4(normalize(vec3(dot(m0.xyz,aN),dot(m1.xyz,aN),dot(m2.xyz,aN))+1e-6),aQ.y/255.);vD=vec4(p,aQ.z/255.);
 vec3 C=texelFetch(uCt,ivec2(int(aB.w),id),0).rgb;vC=vec4(C*C,kd);vI=id;
 gl_Position=projectionMatrix*viewMatrix*vec4(P,1.);float fg=floor(fl/32.),fm=floor(e.w*.1);if((fg>.5&&fg<1.5&&(!sit||fm>2.5))||(fg>1.5&&fg<2.5&&sit)||(fg>2.5&&(!sit||fm<2.5))||I(2,id).z<.004)gl_Position=vec4(2.,2.,2.,1.);}`;
export const PF_ = NOISE + LIT + `uniform vec3 uFog;uniform float uPx;uniform sampler2D uIt;in vec4 vA,vB,vD,vC;flat in int vI;out vec4 o;
float aa(float d){float w=fwidth(d);return 1.-smoothstep(-w,w,d);} // 0より小さい所が中
float el(vec2 p,vec2 r){float k=length(p/r);return (k-1.)*min(r.x,r.y);}
void main(){vec3 vP=vA.xyz,vO=vD.xyz;vec4 vQ=vec4(vA.w,vB.w,vD.w,vC.w),vL=texelFetch(uIt,ivec2(0,vI),0),vE=texelFetch(uIt,ivec2(1,vI),0),vG=texelFetch(uIt,ivec2(2,vI),0),vK=vec4(texelFetch(uIt,ivec2(3,vI),0).xyz,vG.z);vG=vec4(textureLod(uLM,vec2(vG.x/${f(LMX)}+.5,(vG.y-(${f(LS0)}))/${f(LSL)}),0.).rgb,vG.w);
 vec3 c=vC.rgb,n=normalize(vB.xyz);if(!gl_FrontFacing)n=-n;vec3 V=normalize(cameraPosition-vP);int k=int(vQ.w+.5);float wr=.18,sp=0.,gl=18.,sk=0.;
 if(k==1||k==2){sk=1.;wr=.42;}
 if(k==2){vec2 f=(vQ.xy-.5)/3.7;float X=abs(f.x),op=vK.x,sm=vK.y;vec2 e=vec2(X-.0445,f.y+.012);
  float ch=aa(el(vec2(X-.068,f.y+.043),vec2(.020,.013)));c=mix(c,vec3(.93,.36,.30),ch*.42);
  vec3 ink=vec3(.040,.022,.022);float ey=aa(el(e,vec2(.0112,.0185*max(op,.05))));float cl=aa(abs(e.y+.004+e.x*e.x*7.5)-.0021)*step(abs(e.x),.0150);c=mix(c,ink,mix(cl,ey,smoothstep(.15,.35,op)));
  c=mix(c,vec3(1.),aa(el(e-vec2(.0036*sign(f.x)*1.,.0070),vec2(.0033,.0040)))*step(.35,op)*.95);
  c=mix(c,vC.rgb*vec3(.42,.27,.24),aa(abs(f.y-.0215+(X-.046)*(X-.046)*9.)-.0017)*step(abs(X-.046),.0150)*.8);
  float my=f.y+.0625-f.x*f.x*30.*sm;c=mix(c,vec3(.42,.095,.085),aa(abs(my)-.0017)*step(X,.0165)*.9);c*=1.-.05*aa(el(vec2(f.x,f.y+.040),vec2(.007,.004)));}
 if(k==3){float s=n2(vec2(vQ.x*150.,vQ.y*3.));c*=.80+.42*s;float a=dot(n,vec3(0,1,0));sp=.10;gl=14.;c+=vC.rgb*pow(sat(1.-abs(a-.52)*2.6),2.)*.55;}
 if(k==4){sp=.10;gl=34.;}
 if(k==5){vec2 q=vO.xy*22.+vO.z*9.;vec2 g=abs(fract(q)-.5);c*=.78+.34*step(.30,g.x)+.0;c*=.80+.30*step(.30,g.y);c=mix(c,vec3(.75,.70,.62),(step(.465,g.x)+step(.465,g.y))*.35);}
 if(k==6){float s=fract((vO.y+vO.x*.0)*17.);c=mix(c,vec3(.86,.85,.80),smoothstep(.46,.52,s)*smoothstep(1.,.95,s));}
 if(k==7){sp=.9;gl=22.;}
 if(k==8){float s=sin(vO.y*330.)*sin((atan(vO.x,vO.z)+floor(vO.y*52.)*.5)*34.);c*=.92+.13*s;wr=.30;}
 if(k==9){c*=.93+.07*step(.32,fract(vO.y*64.));}
 if(k==10){float l=smoothstep(.72,.75,vQ.y)*smoothstep(.82,.79,vQ.y)+smoothstep(.87,.90,vQ.y)*smoothstep(.965,.945,vQ.y);c=mix(c,vec3(.88),l*.95);}
 float ao=vQ.z;vec3 d=vL.xyz-vP;float q=dot(d,d),dl=sqrt(q),nl=dot(n,d)/dl;vec3 w=vE.rgb*vL.w;
 vec3 l=amb(n)*ao+moonl(n,wr*.5)*mix(.5,1.,ao);l+=w*max(0.,(nl+wr)/(1.+wr))/(q*13.+.66)*mix(.55,1.,ao);l+=vG.rgb*(.42+.40*sat(-n.y*.55+n.z*.75))*ao;l+=globes(vP,n,.2)*.55;
 vec3 e=c*l;if(sk>.5)e+=c*vec3(1.,.30,.14)*w*exp(-q*150.)*.55;
 float fr=1.-sat(dot(n,V));e+=uMc*(.10+c*.55)*pow(fr,2.6)*(.30+.70*sat(n.y*.7+.45))*mix(.4,1.,ao)*.95;                                     // 月のふちどり
 vec3 hv=normalize(V+uMd);e+=uMc*sp*pow(sat(dot(n,hv)),gl)*.5;e+=w*sp*pow(sat(dot(n,normalize(V+d/dl))),gl)*.8/(q*13.+.60);if(k==7)e+=c*(amb(reflect(-V,n))*2.+w*.05);
 {float L=dot(e,vec3(.3,.59,.11));e=mix(e,vec3(L)*vec3(1.08,1.,.86),smoothstep(.25,1.6,L)*.42);e/=1.+max(0.,L-.55)*.55;}
 // うすくなる（光にとける・暗がりへ消える）
 float fd=vK.w,gw=vG.w;if(fd<.995){float z=n2(vO.xy*38.+vO.z*31.)*.6+n2(vO.xy*90.)*.4;if(gw>.01){float s=fd*1.18-.09;if(z>s)discard;e+=vE.rgb*smoothstep(.16,.0,s-z)*7.*gw;e=mix(e,vE.rgb*3.2,(1.-fd)*.65*gw);}else{if(z>fd*1.4)discard;e*=fd;}}
 else e+=vE.rgb*gw*(.35+fr*1.6);
 o=vec4(e,1.);}`;
/* ── 灯り（丸い電球）。1枚の板に、ガラスの玉・フィラメント・口金を描く ── */
export const LPVS = `in vec4 iA,iB;uniform float uPx,uMn;out vec2 vU;out vec4 vC;out float vF; // iA: 場所, 半径  iB: 色×強さ, 種類(0手に持つ電球 1飛ぶ光 2門の灯り 3尾)
void main(){vec4 p=viewMatrix*vec4(iA.xyz,1.);float px=iA.w*uPx/-p.z,mn=iB.w>2.5?uMn*.35:uMn,k=max(1.,mn/max(px,.0001));float ex=iB.w>.5&&iB.w<1.5?9.:iB.w>2.5?1.6:iB.w>1.5?5.:4.6;vU=position.xy*ex;vC=iB;vC.rgb*=min(1.,1.15/(k*k)+.35*step(iB.w,1.5));vF=px*k;p.xyz+=normalize(-p.xyz)*iA.w*(iB.w<.5?.35:.0);p.xy+=vU*iA.w*k;gl_Position=projectionMatrix*p;if(iA.w<.0001)gl_Position=vec4(2.,2.,2.,1.);}`;
export const LPFS = `precision highp float;uniform vec3 uMc;in vec2 vU;in vec4 vC;in float vF;out vec4 o;
float sg(vec2 p,vec2 a,vec2 b){vec2 q=p-a,d=b-a;return length(q-d*clamp(dot(q,d)/dot(d,d),0.,1.));}
void main(){float r=length(vU),w=1.2/max(vF,.5);vec3 c=vec3(0);float a=0.;vec3 g=vC.rgb;float gm=max(g.r,max(g.g,g.b));
 if(vC.w>2.5){float t=exp(-r*r*3.4);o=vec4(g*t,0.);if(t*gm<.002)discard;return;}
 if(vC.w>.5&&vC.w<1.5){float t=exp(-r*r*1.5)*2.4+.16/(1.+r*r*1.6)*smoothstep(9.,2.,r);o=vec4(g*t,0.);if(t*gm<.002)discard;return;}
 float in_=1.-smoothstep(1.-w,1.+w,r);
 if(vC.w<.5){ // 口金と、ガラスの首
  vec2 q=vU-vec2(0.,-1.18);float nk=max(abs(vU.x)-mix(.46,.70,smoothstep(-1.02,-.62,vU.y)),max(vU.y+.55,-vU.y-1.04));float cp=max(abs(q.x)-.42,abs(q.y)-.27)-.04;float kc=1.-smoothstep(-w,w,cp),kn=1.-smoothstep(-w,w,nk);
  vec3 br=vec3(.62,.42,.16)*(.35+.65*smoothstep(.5,-.2,abs(q.x+.12))+.18*sin(q.y*34.));c=mix(c,br*(g*.10+.10),kc);a=max(a,kc);c=mix(c,g*.55,kn*(1.-in_));a=max(a,kn);}
 float z=sqrt(max(0.,1.-min(r*r,1.)));vec2 p=vU;
 float fl=min(min(sg(p,vec2(-.34,-.62),vec2(-.24,.02)),sg(p,vec2(.34,-.62),vec2(.24,.02))),1.);vec2 zq=vec2(p.x,p.y-.06);float zz=abs(zq.x)<.25?abs(zq.y-.115*(abs(fract(zq.x*6.+.25)*2.-1.)*2.-1.)*1.)*.62:9.;
 float th=max(.030,.55*w),sup=smoothstep(th*1.7,th*.6,fl),wi=smoothstep(th*2.1,th*.5,zz);
 vec3 gls=g*(.34+.62*exp(-dot(p-vec2(0.,.05),p-vec2(0.,.05))*2.6)+.55*pow(1.-z,2.2));gls+=uMc*.55*smoothstep(.17,.05,length((p-vec2(-.42,.48))*vec2(1.,1.5)));
 float fine=smoothstep(3.5,9.,vF);gls=mix(g*(.75+1.5*exp(-r*r*2.4)),gls,fine);c=mix(c,gls,in_);c+=in_*fine*(g*6.5*wi+vec3(.10,.07,.05)*sup);a=max(a,in_*.93);
 float hl=max(0.,r-1.)*1.,ha=exp(-hl*1.5)*.20+.055/(1.+hl*hl*2.2);ha*=smoothstep(vC.w>1.5?5.:4.6,1.6,r)*(1.-in_);c+=g*ha*(1.-a*.6);o=vec4(c,a);if(a<.003&&ha*gm<.002)discard;}`;
