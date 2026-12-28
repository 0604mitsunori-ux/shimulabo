// バーベルと続く道の3D：描く仕組み（2026-12-27 担当B。旅館版 choba3d-core.js の写しに、すき間の影・重ねの深さ・字の層を足した）
// 1コマの順：影の絵 → 台・お膳に映る絵 → 本番 → コマ重ね（止まっている間に、だんだんきれいになる） → ピントのぼけ → 湯気や光 → にじみ → 色の仕上げ
// 重い端末では q が上がって、軽くなる。GPUなし（lite）では、変わった時だけ描く。
import { THREE, clamp, min, max, round, sqrt, abs } from './bar3d-geo.js';
export { THREE };
export const u = value => ({ value }), V2 = (x = 0, y = 0) => new THREE.Vector2(x, y), V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), V4 = (x = 0, y = 0, z = 0, w = 0) => new THREE.Vector4(x, y, z, w);
export const PRE = `precision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;
#define PI 3.14159265
`;
export const ENV_N = 8;   // まわりの景色の絵：ざらつき8段
export const LIB = PRE + `
float sat(float x){return clamp(x,0.,1.);}vec3 sat3(vec3 x){return clamp(x,0.,1.);}
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
float h1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float n2(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float lum(vec3 c){return dot(c,vec3(.3,.59,.11));}
vec3 lin(vec3 c){return c*c*(.8*c+.2);}
// 向き ←→ 正方形の地図（八面体）
#define GUT .02
vec2 octE(vec3 d){d/=abs(d.x)+abs(d.y)+abs(d.z);vec2 p=d.y>=0.?d.xz:(1.-abs(d.zx))*vec2(d.x>=0.?1.:-1.,d.z>=0.?1.:-1.);return p*(.5-GUT)+.5;}
vec3 octD(vec2 q){vec2 p=(q-.5)/(.5-GUT);if(abs(p.x)>1.)p=vec2(sign(p.x)*(2.-abs(p.x)),-p.y);if(abs(p.y)>1.)p=vec2(-p.x,sign(p.y)*(2.-abs(p.y)));vec3 d=vec3(p.x,1.-abs(p.x)-abs(p.y),p.y);if(d.y<0.)d.xz=(1.-abs(d.zx))*vec2(d.x>=0.?1.:-1.,d.z>=0.?1.:-1.);return normalize(d);}
`;
export const TONE = `uniform vec4 uTn,uGr; // uTn: 明るさ, 黒のしまり, 色のこさ, 周辺の暗さ  uGr: 暗い所の色(rgb)
vec3 tone(vec3 c){c=max(c*uTn.x,0.);float l=dot(c,vec3(.25,.6,.15));c=max(mix(vec3(l),c,uTn.z),0.);
 float p=max(c.r,max(c.g,c.b));c=mix(c,vec3(p),smoothstep(1.2,9.,p)*.55);                      // とても明るい所は、白へ近づく
 vec3 x=c*.86;x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);x=pow(clamp(x,0.,1.),vec3(1./2.2));
 l=dot(x,vec3(.3,.6,.1));x+=uGr.rgb*(1.-l)*(1.-l)*(1.-l);return clamp(mix(x,x*x*(3.-2.*x),uTn.y),0.,1.);}
`;
/* 光の4つの組（uG）・影・まわりの映りこみ */
export const LIT = LIB + `
uniform vec3 uCam,uG[4];uniform sampler2DArray uT,uNr,uEnv;uniform sampler2D uSh,uRef;uniform vec4 uSn;uniform mat4 uSM,uRM;uniform vec4 uSQ,uRQ,uPx;uniform float uFr,uTm; // uSQ: 光の大きさ, ずらし, 影の濃さ, 深さの幅  uRQ: 映りこみの強さ, ぼけ, 面の高さ, 0=本番 1=映る絵
` + TONE + `
vec3 grp(vec4 e){return uG[0]*e.r+uG[1]*e.g+uG[2]*e.b+uG[3]*e.a;}
vec4 envR(vec3 R,float ro){vec2 p=octE(R);float l=sat(ro)*${ENV_N - 1}.,i=floor(l);
#ifdef LITE
 return textureLod(uEnv,vec3(p,floor(l+.5)),0.);
#else
 return mix(textureLod(uEnv,vec3(p,i),0.),textureLod(uEnv,vec3(p,min(i+1.,${ENV_N - 1}.)),0.),l-i);
#endif
}
vec3 spe(vec3 f0,float ro,float nv){vec4 r=ro*vec4(-1.,-.0275,-.572,.022)+vec4(1.,.0425,1.04,-.04);float a=min(r.x*r.x,exp2(-9.28*nv))*r.x+r.y;vec2 q=vec2(-1.04,1.04)*a+r.zw;return f0*q.x+q.y;}
float spo(float ao,float nv,float ro){return sat(pow(nv+ao,exp2(-16.*ro-1.))-1.+ao);}
vec3 nmp(vec3 N,vec3 P,vec2 uv,vec2 n){vec3 a=cross(dFdy(P),N),b=cross(N,dFdx(P));vec2 s=dFdx(uv),t=dFdy(uv);vec3 T=a*s.x+b*t.x,B=a*s.y+b*t.y;float m=inversesqrt(max(dot(T,T),dot(B,B))+1e-24);return normalize(T*(n.x*m)+B*(n.y*m)+N);}
// 大きな光の、やわらかい影（近いほど、くっきり）
float shadow(vec3 P,vec3 N){if(uSQ.z<=0.)return 1.;vec3 q=(uSM*vec4(P+N*uSQ.y,1.)).xyz;vec2 e=abs(q.xy-.5);if(max(e.x,e.y)>.497||q.z>=1.)return 1.;
#if defined(LITE)||defined(MIR)
 float s=0.;for(int i=0;i<4;i++){vec2 o=(vec2(float(i&1),float(i>>1))-.5)*uSQ.x*.012;s+=step(q.z,textureLod(uSh,q.xy+o,0.).r+.004);}return mix(1.,s*.25,uSQ.z);
#else
 float a=ign(gl_FragCoord.xy+5.588238*mod(uFr,64.))*6.2832,zb=0.,nb=0.;for(int i=0;i<int(uSn.x);i++){float f=sqrt((float(i)+.5)/uSn.x),g=a+float(i)*2.39996;float d=textureLod(uSh,q.xy+vec2(cos(g),sin(g))*f*uSQ.x*.16,0.).r;if(d<q.z-.0015){zb+=d;nb+=1.;}}
 if(nb<.5)return 1.;float r=clamp((q.z-zb/nb)*uSQ.x,uSQ.w,uSQ.x*.22),s=0.;for(int i=0;i<int(uSn.y);i++){float f=sqrt((float(i)+.5)/uSn.y),g=a+1.7+float(i)*2.39996;s+=step(q.z-.0012-r*.35*f,textureLod(uSh,q.xy+vec2(cos(g),sin(g))*f*r,0.).r);}
 return mix(1.,s/uSn.y,uSQ.z);
#endif
}
#ifndef LITE
uniform sampler2D uZ;uniform vec4 uOv; // 重ね描き：先に描いた絵の深さと比べる
bool hid(){return gl_FragCoord.z>texelFetch(uZ,min(ivec2(gl_FragCoord.xy*uOv.xy),ivec2(uPx.xy)-1),0).r;}
float zed(){return texelFetch(uZ,min(ivec2(gl_FragCoord.xy*uOv.xy),ivec2(uPx.xy)-1),0).r;}
#endif
uniform sampler2D uAO;uniform mat4 uVO;uniform float uAk;   // 前のコマで計算した、すき間の影（置いた物の足もと・人と人の間）
float sao(vec3 P){
#if defined(LITE)||defined(MIR)
 return 1.;
#else
 if(uAk<=0.||uRQ.w>.5)return 1.;vec4 h=uVO*vec4(P,1.);vec2 q=h.xy/h.w*.5+.5;if(q.x<0.||q.y<0.||q.x>1.||q.y>1.)return 1.;vec2 s=vec2(textureSize(uAO,0)),g=q*s-.5;ivec2 b=ivec2(floor(g)),hi=ivec2(s)-1;vec2 f=g-vec2(b);float a=2e-3,w=2e-3;for(int i=0;i<4;i++){ivec2 o=ivec2(i&1,i>>1);vec2 t=texelFetch(uAO,clamp(b+o,ivec2(0),hi),0).rg;float k=((o.x==1?f.x:1.-f.x)*(o.y==1?f.y:1.-f.y)+.02)*exp(-abs(t.g-h.w)*22./h.w*4.);a+=t.r*k;w+=k;}return mix(1.,a/w,uAk);
#endif
}
layout(location=0) out vec4 oC;
vec4 fin(vec3 c,float a){
#ifdef LITE
 return vec4(tone(c),a);
#else
 return vec4(min(c,vec3(80.)),a);
#endif
}
`;
export const TRI = `in vec3 position;out vec2 vU;void main(){vU=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}`;
const cold = () => globalThis.COLD3D ? `\n#define K${Math.floor(Math.random() * 1e9)}\n` : '';   // 確認用：シェーダーのためおきを使わせない（はじめて開く人と同じ速さを測る）
export const raw = (vs, fs, uniforms, o = {}) => { const c = cold(); return new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: (vs.startsWith('precision') ? vs : PRE + vs) + c, fragmentShader: (fs.startsWith('precision') ? fs : PRE + fs) + c, uniforms, ...o }); };
// いまの場所から t を見る向きにする（three の lookAt は、自動の更新を切ると1回前の場所を使ってしまう）
const face = (c, t, m = new THREE.Matrix4()) => { c.quaternion.setFromRotationMatrix(m.lookAt(c.position, t, c.up)); };
/* 1枚の三角形で画面いっぱいに描く */
export class Quad {
  constructor() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.m = new THREE.Mesh(g); this.m.frustumCulled = false; this.s = new THREE.Scene(); this.s.matrixWorldAutoUpdate = false; this.s.add(this.m); this.c = new THREE.Camera(); }
  draw(r, mat, t, layer) { this.m.material = mat; r.setRenderTarget(t, layer); r.render(this.s, this.c); }
  dispose() { this.m.geometry.dispose(); }
}
const NOB = { depthTest: false, depthWrite: false, blending: THREE.NoBlending };

/* ── 仕上げの絵 ── */
const F_TAA = LIB + `uniform sampler2D uC,uH,uZ;uniform mat4 uRe;uniform vec4 uJ,uS,uF;in vec2 vU;out vec4 o; // uJ: ずらし, 止まっている, 重ねた数  uS: 描く大きさ, 細さ, はじめて  uF: ピントの距離, ぼけの強さ, 近, 遠
vec3 Y(vec3 c){return vec3(dot(c,vec3(.25,.5,.25)),dot(c,vec3(.5,0.,-.5)),dot(c,vec3(-.25,.5,-.25)));}vec3 iY(vec3 c){return vec3(c.x+c.y-c.z,c.x+c.z,c.x-c.y-c.z);}
float ld(float z){return uF.z*uF.w/(uF.w-z*(uF.w-uF.z));}
vec4 cat(vec2 v){vec2 r=vec2(textureSize(uH,0)),p=v*r,c=floor(p-.5)+.5,f=p-c,a=f*(-.5+f*(1.-.5*f)),b=1.+f*f*(-2.5+1.5*f),d=f*(.5+f*(2.-1.5*f)),e=f*f*(-.5+.5*f),g=b+d,h=d/g;vec2 p0=(c-1.)/r,p3=(c+2.)/r,q=(c+h)/r;
 vec4 s=textureLod(uH,vec2(q.x,p0.y),0.)*(g.x*a.y)+textureLod(uH,vec2(p0.x,q.y),0.)*(a.x*g.y)+textureLod(uH,q,0.)*(g.x*g.y)+textureLod(uH,vec2(p3.x,q.y),0.)*(e.x*g.y)+textureLod(uH,vec2(q.x,p3.y),0.)*(g.x*e.y);float w=g.x*a.y+a.x*g.y+g.x*g.y+e.x*g.y+g.x*e.y;return vec4(max(s.rgb/w,0.),s.a/w);}
void main(){vec2 q=vU*uS.xy-.5+uJ.xy;ivec2 c=ivec2(floor(q+.5)),hi=ivec2(uS.xy)-1;vec3 s=vec3(0.),a=vec3(0.),b=vec3(0.);float w=0.,ma=0.,z=1.;
 for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ivec2 t=clamp(c+ivec2(x,y),ivec2(0),hi);vec4 v=texelFetch(uC,t,0);vec2 d=vec2(t)-q;float k=exp(-uS.z*dot(d,d))/(1.+max(v.r,max(v.g,v.b))*.5);s+=v.rgb*k;w+=k;vec3 e=Y(v.rgb);a+=e;b+=e*e;ma=max(ma,v.a);z=min(z,texelFetch(uZ,t,0).r);}
 s/=w;float zd=ld(texelFetch(uZ,clamp(c,ivec2(0),hi),0).r),co=clamp((zd-uF.x)/zd*uF.y,-1.,1.);if(uS.w>.5){o=vec4(s,co);return;}
 float n=uJ.w;vec4 h;if(uJ.z>.5)h=texelFetch(uH,ivec2(gl_FragCoord.xy),0);else{vec4 r=uRe*vec4(vU*2.-1.,z*2.-1.,1.);vec2 v=r.xy/r.w*.5+.5;if(v.x<0.||v.y<0.||v.x>1.||v.y>1.)n=0.;h=cat(v);}
 if(uJ.z<.9||ma>.01){vec3 m=a/9.,sd=sqrt(max(b/9.-m*m,0.))*1.25+.0004+m.x*.01,y=Y(h.rgb),e=abs((y-m)/sd);float k=max(e.x,max(e.y,e.z));if(k>1.)y=m+(y-m)/k;h.rgb=mix(h.rgb,max(iY(y),0.),uJ.z>.9?min(1.,ma*2.):1.);}
 float al=max(1./(n+1.),min(ma,1.)*.34);o=vec4(mix(h.rgb,s,al),mix(h.a,co,al));}`;
const F_HALF = LIB + `uniform sampler2D uI;in vec2 vU;out vec4 o;void main(){ivec2 p=ivec2(gl_FragCoord.xy)*2,hi=textureSize(uI,0)-1;vec4 s=vec4(0.);float w=0.,c=0.;for(int i=0;i<4;i++){vec4 v=texelFetch(uI,min(p+ivec2(i&1,i>>1),hi),0);float k=(.02+abs(v.a))/(1.+max(v.r,max(v.g,v.b))*.25);s+=vec4(v.rgb*k,0.);w+=k;c=abs(v.a)>abs(c)?v.a:c;}o=vec4(s.rgb/w,c);}`;
const F_DOF = LIB + `uniform sampler2D uI;uniform vec4 uD;in vec2 vU;out vec4 o; // uD: 半径(横,縦), 数
void main(){vec4 c=textureLod(uI,vU,0.);vec3 s=c.rgb;float w=1.,na=0.,r0=abs(c.a);int N=int(uD.z);for(int i=0;i<N;i++){float f=sqrt((float(i)+.6)/uD.z),g=float(i)*2.39996;vec4 v=textureLod(uI,vU+vec2(cos(g),sin(g))*f*uD.xy,0.);float r=abs(v.a);if(v.a>c.a)r=min(r,r0);float k=smoothstep(f-.08,f+.08,r);s+=mix(s/w,v.rgb,k);w+=1.;na+=v.a<-.03?k:0.;}
 o=vec4(s/w,max(r0,sat(na/uD.z*2.2)));}`;
const F_MIX = LIB + `uniform sampler2D uI,uB;uniform vec4 uD;in vec2 vU;out vec4 o;void main(){vec4 c=texture(uI,vU);if(uD.w<.5){o=vec4(c.rgb,1.);return;}vec2 d=.5/vec2(textureSize(uB,0));vec4 b=(texture(uB,vU+d*vec2(1.,1.))+texture(uB,vU+d*vec2(-1.,1.))+texture(uB,vU+d*vec2(1.,-1.))+texture(uB,vU+d*vec2(-1.,-1.)))*.25;float k=smoothstep(.05,.20,max(abs(c.a),b.a*.98-.02));o=vec4(mix(c.rgb,b.rgb,k),1.);}`;
const F_DN = LIB + `uniform sampler2D uI;uniform vec4 uD;in vec2 vU;out vec4 o;vec3 g(vec2 p){vec3 c=min(textureLod(uI,p,0.).rgb,vec3(30.));if(uD.w>.5){float m=max(c.r,max(c.g,c.b));c*=max(m-uD.z,0.)/max(m,1e-3);}return c;}
void main(){vec2 d=uD.xy;vec3 c=g(vU)*4.+g(vU+d*vec2(-1.,-1.))+g(vU+d*vec2(1.,-1.))+g(vU+d*vec2(-1.,1.))+g(vU+d*vec2(1.,1.));o=vec4(c*.125,1.);}`;
const F_UP = LIB + `uniform sampler2D uI,uJ;uniform vec4 uD;in vec2 vU;out vec4 o;void main(){vec2 d=uD.xy;vec3 c=texture(uI,vU).rgb*4.+(texture(uI,vU+vec2(d.x,0.)).rgb+texture(uI,vU-vec2(d.x,0.)).rgb+texture(uI,vU+vec2(0.,d.y)).rgb+texture(uI,vU-vec2(0.,d.y)).rgb)*2.+texture(uI,vU+d).rgb+texture(uI,vU-d).rgb+texture(uI,vU+vec2(d.x,-d.y)).rgb+texture(uI,vU+vec2(-d.x,d.y)).rgb;o=vec4(c/16.*uD.z+texture(uJ,vU).rgb,1.);}`;
const F_FIN = LIB + TONE + `uniform sampler2D uI,uB;uniform vec4 uK,uPx;uniform float uTm;in vec2 vU;out vec4 o; // uK: にじみ, 粒, くっきり, 出てくる(0〜1)
void main(){vec3 c;vec2 q=vU-.5;float v=1.-uTn.w*smoothstep(.10,.62,dot(q,q)*1.35);
#ifdef LITE
 c=texture(uI,vU).rgb;c*=mix(1.,v,.8);
#else
 c=texture(uI,vU).rgb;if(uK.z>0.){vec2 d=1./vec2(textureSize(uI,0));vec3 b=(texture(uI,vU+vec2(d.x,0.)).rgb+texture(uI,vU-vec2(d.x,0.)).rgb+texture(uI,vU+vec2(0.,d.y)).rgb+texture(uI,vU-vec2(0.,d.y)).rgb)*.25;vec3 e=c-b;c=max(c+clamp(e*uK.z,-c*.35-.004,c*.35+.004),0.);}
 c=c+(texture(uB,vU).rgb)*uK.x;c=tone(c*v);c+=(h2(gl_FragCoord.xy+fract(uTm*7.31)*97.)-.5)*uK.y;
#endif
 o=vec4(c*uK.w,1.);}`;

// すき間の影：深さの絵から、まわりにどれだけ物があるかを数える（半分の細かさ）→ 深さを見ながらぼかす
const F_AO = LIB + `uniform sampler2D uZ;uniform vec4 uAp,uAq;uniform float uAf;in vec2 vU;out vec4 o; // uAp: 1/P00,1/P11,P20,P21  uAq: 近,遠,広さ,画面の高さ×P11/2
float ld(float z){return uAq.x*uAq.y/(uAq.y-z*(uAq.y-uAq.x));}vec3 vp(ivec2 p,vec2 s){float z=ld(texelFetch(uZ,p,0).r);vec2 n=(vec2(p)+.5)/s*2.-1.;return vec3((n+uAp.zw)*uAp.xy*z,-z);}
void main(){ivec2 S=textureSize(uZ,0),hi=S-1,p=min(ivec2(gl_FragCoord.xy)*2,hi-1);vec2 s=vec2(S);float z0=texelFetch(uZ,p,0).r;if(z0>=.99999){o=vec4(1.,uAq.y,0.,1.);return;}vec3 P=vp(p,s),r=vp(min(p+ivec2(1,0),hi),s)-P,l=P-vp(max(p-ivec2(1,0),ivec2(0)),s),u=vp(min(p+ivec2(0,1),hi),s)-P,d=P-vp(max(p-ivec2(0,1),ivec2(0)),s);vec3 N=normalize(cross(abs(r.z)<abs(l.z)?r:l,abs(u.z)<abs(d.z)?u:d));
 float a=ign(gl_FragCoord.xy+5.588238*mod(uAf,64.))*6.2832,R=uAq.z,A=0.,pr=min(R*uAq.w/(-P.z),s.y*.16);for(int i=0;i<10;i++){float f=(float(i)+.6)/10.,g=a+float(i)*2.39996;ivec2 q=p+ivec2(vec2(cos(g),sin(g))*(f*f*pr+1.5));if(q.x<0||q.y<0||q.x>hi.x||q.y>hi.y)continue;vec3 v=vp(q,s)-P;float vv=dot(v,v);A+=max(dot(v,N)*inversesqrt(vv+1e-5)-.10,0.)*max(0.,1.-vv/(R*R));}
 o=vec4(1.-sat(A/10.*2.6),-P.z,0.,1.);}`;
const F_AOB = LIB + `uniform sampler2D uI;in vec2 vU;out vec4 o;void main(){ivec2 p=ivec2(gl_FragCoord.xy),hi=textureSize(uI,0)-1;vec2 c=texelFetch(uI,p,0).rg;float a=c.r,w=1.;for(int i=0;i<12;i++){float g=float(i)*2.39996,r=.9+float(i)*.30;ivec2 q=clamp(p+ivec2(round(vec2(cos(g),sin(g))*r)),ivec2(0),hi);vec2 t=texelFetch(uI,q,0).rg;float k=exp(-abs(t.g-c.g)/c.g*70.);a+=t.r*k;w+=k;}o=vec4(a/w,c.g,0.,1.);}`;

const HAL = (() => { const h = (i, b) => { let f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i = Math.floor(i / b); } return r; }; return Array.from({ length: 32 }, (_, i) => [h(i + 1, 2) - .5, h(i + 1, 3) - .5]); })();
// 重さの段階：画素の細かさ・ぼけの数・映りこみの細かさ
const QS = [{ s: 1, d: 34, r: .6 }, { s: .86, d: 28, r: .5 }, { s: .72, d: 22, r: .42 }, { s: .60, d: 16, r: .34 }, { s: .50, d: 10, r: .28 }];
export const br = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = () => { c.port1.close(); r(); }; c.port2.postMessage(0); });   // 画面へ、すぐ返す
const nap = t => new Promise(r => setTimeout(r, t));
export const DEAD = Symbol('dead');

export class View {
  constructor(el, { name = 'CHOBA3D', bg = '#1c1310', label = '' } = {}) {
    this.el = el; this.ok = true; this.nm = name; this.t = 0; this.q = 0; this.fn = 0; this.nH = 0; this.s = { ms: 0, fps: 0, first: 0, calls: 0, tris: 0, block: 0 }; this.go = false; this.vis = true; this.on = true; this.sf = { top: 0, bottom: 0, left: 0, right: 0 }; this.w = this.h = 0; this.T0 = performance.now(); this.mq = []; this.hold = 1200; this.dn = this.good = 0; this.fd = 0; this.yw = this.pt = 0; this.ty = this.tp = 0; this.busy = 0; this.lt = 0; this.redo = 3; this.booted = false; this.dead = 0; this.onpick = null; this.tm = {}; this.fonts = 0;
    if (getComputedStyle(el).position === 'static') el.style.position = 'relative'; const h = this.host = document.createElement('div'); h.style.cssText = `position:absolute;inset:0;overflow:hidden;touch-action:pan-y;cursor:grab;user-select:none;-webkit-user-select:none;background:${bg}`; h.setAttribute('role', 'img'); h.setAttribute('aria-label', label); const c = this.cv = document.createElement('canvas'); c.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;display:block'; h.append(c); el.append(h);
    this.touch = matchMedia('(pointer:coarse)').matches; this.calm = matchMedia('(prefers-reduced-motion:reduce)').matches; let g; const F = globalThis[name + '_STAGE'];
    try {
      if (globalThis[name + '_NOGL']) throw 0; g = c.getContext('webgl2', { antialias: false, alpha: false, depth: false, stencil: false, powerPreference: 'high-performance' }); if (!g) throw 0; const x = g.getExtension('WEBGL_debug_renderer_info'); this.gpu = String(x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : ''); const hf = g.getExtension('EXT_color_buffer_float') || g.getExtension('EXT_color_buffer_half_float'); g.getExtension('OES_texture_float_linear'); g.getExtension('EXT_float_blend');
      this.lite = F !== undefined ? F >= 5 : !hf || /basic render|swiftshader|llvmpipe|softpipe|software|\bwarp\b/i.test(this.gpu); this.hf = !!hf; if (F !== undefined && F < 5) { this.q = F; this.fix = 1; } this.rd = new THREE.WebGLRenderer({ canvas: c, context: g, antialias: false, alpha: false, depth: false, stencil: false });
    } catch { this.ok = false; h.remove(); this.ready = Promise.resolve(this); return; }
    const r = this.rd; this.gl = g; r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping; r.autoClear = false; r.info.autoReset = false; r.shadowMap.enabled = false; r.debug.checkShaderErrors = !!globalThis[name + '_DEBUG']; r.setPixelRatio(1); r.setClearColor(0, 0);
    c.addEventListener('webglcontextlost', e => { e.preventDefault(); if (!this.ok) return; this.dead = 1; this.flush?.(); }); c.addEventListener('webglcontextrestored', () => { if (!this.ok) return; const old = this.ready; this.booted = false; this.ready = (async () => { try { await Promise.race([old, nap(1500)]); } catch { } /* 前の組み立てが止まるのを待つ（二重に組み立てない） */ if (!this.ok) return this; this.dead = 0; this.fd = 0; r.setClearColor(0, 0); return this._go(); })(); });
    this.Q = new Quad(); this.cam = new THREE.PerspectiveCamera(30, 1, .5, 80); this.cam.matrixAutoUpdate = false; this.cam.layers.set(0); this.mc = new THREE.PerspectiveCamera(30, 1, .5, 80); this.mc.matrixAutoUpdate = false; this.mc.layers.set(1); this.sc = new THREE.Scene(); this.ss = new THREE.Scene(); this.so = new THREE.Scene(); for (const s of [this.sc, this.ss, this.so]) s.matrixAutoUpdate = false; this.lc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); this.lc.matrixAutoUpdate = false;
    this.U = { uCam: u(V3()), uG: u([V3(), V3(), V3(), V3()]), uT: u(null), uNr: u(null), uEnv: u(null), uSh: u(null), uRef: u(null), uSM: u(new THREE.Matrix4()), uRM: u(new THREE.Matrix4()), uSQ: u(V4(.1, .02, 1, .001)), uRQ: u(V4(1, 1, 0, 0)), uSn: u(V4(7, 11, 18, 0)), uPx: u(V4(1, 1, 1, 1)), uFr: u(0), uTm: u(0), uTn: u(V4(1, .15, 1.06, .45)), uGr: u(V4(.012, .006, .004, 0)), uZ: u(null), uVL: u(null), uVS: u(null), uCl: u(V4(.5, 80, 0, 0)), uOv: u(V4(1, 1, 0, 0)), uAO: u(null), uVO: u(new THREE.Matrix4()), uAk: u(0) }; this.ps = 1; this.aoR = .55; this.aoK = 1;
    this._targets(); this._input(); this.ro = new ResizeObserver(() => { this._size(); this._wake(1); }); this.ro.observe(el); document.addEventListener('visibilitychange', this.vc = () => { this.vis = !document.hidden; this.lt = 0; this._wake(1); }); if (globalThis.IntersectionObserver) { this.io = new IntersectionObserver(e => { const v = e[e.length - 1].isIntersecting; if (v !== this.on) { this.on = v; this.lt = 0; this._wake(1); } }, { rootMargin: '80px' }); this.io.observe(el); } this._size();
  }
  // LITE の印を付けた材質を作る
  mat(vs, fs, uniforms, o = {}) { const m = raw(vs, fs, uniforms, o); m.defines = { ...(o.defines || {}), ...(this.lite ? { LITE: 1 } : {}) }; return m; }
  _targets() {
    const T = THREE, r = this.rd, hf = { type: T.HalfFloatType, format: T.RGBAFormat, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false, stencilBuffer: false }, ld = { ...hf, type: T.UnsignedByteType }, L = this.lite; this.hfo = hf; const dt = (n, t = T.UnsignedIntType) => { const d = new T.DepthTexture(n, n, t); d.minFilter = d.magFilter = T.NearestFilter; return d; };
    this.rtC = new T.WebGLRenderTarget(8, 8, { ...(L ? ld : hf), depthBuffer: true, depthTexture: dt(8) }); this.U.uZ.value = this.rtC.depthTexture; const n = L ? 512 : this.touch ? 1024 : 2048; this.shT = new T.WebGLRenderTarget(n, n, { ...ld, depthBuffer: true, depthTexture: dt(n), minFilter: T.NearestFilter, magFilter: T.NearestFilter }); this.U.uSh.value = this.shT.depthTexture; this.rtR = new T.WebGLRenderTarget(8, 8, { ...(L ? ld : hf), depthBuffer: true, generateMipmaps: true, minFilter: T.LinearMipmapLinearFilter }); this.U.uRef.value = this.rtR.texture;
    const N = this.nb = 5; if (!L) { this.rtH = [0, 1].map(() => new T.WebGLRenderTarget(8, 8, hf)); this.rtF = new T.WebGLRenderTarget(8, 8, { ...hf, depthBuffer: true }); this.rtA = [0, 1].map(() => new T.WebGLRenderTarget(4, 4, { ...hf, minFilter: T.NearestFilter, magFilter: T.NearestFilter })); this.U.uAO.value = this.rtA[1].texture; this.rtD = [0, 1].map(() => new T.WebGLRenderTarget(4, 4, hf)); this.rtB = Array.from({ length: N }, () => new T.WebGLRenderTarget(4, 4, hf)); this.rtV = Array.from({ length: N - 1 }, () => new T.WebGLRenderTarget(4, 4, hf)); }
    const U = this.U, o = NOB, M = this.pm = {}; if (!L) { M.taa = this.mat(TRI, F_TAA, { uC: u(this.rtC.texture), uH: u(null), uZ: U.uZ, uRe: u(new T.Matrix4()), uJ: u(V4()), uS: u(V4()), uF: u(V4()) }, o); M.ao = this.mat(TRI, F_AO, { uZ: U.uZ, uAp: u(V4()), uAq: u(V4()), uAf: u(0) }, o); M.aob = this.mat(TRI, F_AOB, { uI: u(this.rtA[0].texture) }, o); M.half = this.mat(TRI, F_HALF, { uI: u(null) }, o); M.dof = this.mat(TRI, F_DOF, { uI: u(this.rtD[0].texture), uD: u(V4()) }, o); M.mix = this.mat(TRI, F_MIX, { uI: u(null), uB: u(this.rtD[1].texture), uD: u(V4(0, 0, 0, 1)) }, o); M.dn = this.mat(TRI, F_DN, { uI: u(null), uD: u(V4()) }, o); M.up = this.mat(TRI, F_UP, { uI: u(null), uJ: u(null), uD: u(V4()) }, o); }
    M.fin = this.mat(TRI, F_FIN, { uI: u(null), uB: u(L ? null : this.rtV[0].texture), uK: u(V4(.10, .016, .35, 1)), uTn: U.uTn, uGr: U.uGr, uPx: U.uPx, uTm: U.uTm }, o); this.foc = { d: 20, a: 0 }; void r;
  }
  /* ── 大きさ・さわる ── */
  _size(force) { const w = this.el.clientWidth, h = this.el.clientHeight; if (!w || !h || !this.ok) return; const ch = w !== this.w || h !== this.h; this.w = w; this.h = h; const d = min(devicePixelRatio || 1, 2), k = this.lite ? min(1, sqrt(210000 / (w * h))) : 1; this._res(w, h, this.lite ? k : min(d, sqrt(2.3e6 / (w * h)))); if (ch || force) this.resize?.(); }
  // k＝画面の細かさ。描く細かさは、さらに段階（q）で下がる
  _res(w, h, k) {
    const O = this.lite ? min(devicePixelRatio || 1, 1.5) : k, W = max(8, round(w * k)), H = max(8, round(h * k)), Q = QS[this.q], s = this.lite ? 1 : Q.s, RW = max(8, round(W * s)), RH = max(8, round(H * s)), cw = round(w * O), ch = round(h * O); this.W = W; this.H = H; this.RW = RW; this.RH = RH; if (this.cv.width !== cw || this.cv.height !== ch) this.rd.setSize(cw, ch, false);
    const set = (t, a, b) => { if (t.width !== a || t.height !== b) { t.setSize(a, b); return 1; } }; set(this.rtC, RW, RH); set(this.rtR, max(8, round(W * Q.r)), max(8, round(H * Q.r))); this.rfD = 1; if (!this.lite) { if (set(this.rtH[0], W, H) | set(this.rtH[1], W, H)) this.nH = 0; set(this.rtF, W, H); for (const t of this.rtA) set(t, max(4, RW >> 1), max(4, RH >> 1)); this.U.uAk.value = 0; for (const t of this.rtD) set(t, max(4, W >> 1), max(4, H >> 1)); let a = W, b = H; this.rtB.forEach((t, i) => { a = max(2, a >> 1); b = max(2, b >> 1); set(t, a, b); if (this.rtV[i]) set(this.rtV[i], a, b); }); } this.U.uPx.value.set(RW, RH, 1 / RW, 1 / RH); this.U.uOv.value.set(RW / W, RH / H, 0, 0); this.nH = 0;
  }
  _input() {
    const c = this.host; let d = null, mv = 0; const at = e => { const b = c.getBoundingClientRect(); return [(e.clientX - b.left) / b.width * 2 - 1, 1 - (e.clientY - b.top) / b.height * 2]; };
    c.addEventListener('pointerdown', e => { d = [e.clientX, e.clientY]; mv = 0; this.drag = 1; try { c.setPointerCapture(e.pointerId); } catch { } c.style.cursor = 'grabbing'; }); const up = e => { if (!d) return; d = null; this.drag = 0; c.style.cursor = 'grab'; if (e.type === 'pointerup' && mv < 8 && this.booted && this.pick) { const k = this.pick(...at(e)); if (k !== null && k !== undefined) this.onpick?.(k); } this._wake(); }; c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
    c.addEventListener('pointermove', e => { if (!d) return; const x = (e.clientX - d[0]) / max(this.w, 300), y = (e.clientY - d[1]) / max(this.h, 300); mv += abs(e.clientX - d[0]) + abs(e.clientY - d[1]); d = [e.clientX, e.clientY]; if (this.calm) return; this.ty = clamp(this.ty - x * 1.5, -1, 1); if (!this.touch) this.tp = clamp(this.tp + y * 1.3, -1, 1); this._wake(); });
  }
  /* ── 読みこみ：少しずつ ── */
  async _run(g, nm) { let t = performance.now(), q, i = 0; for (;;) { const a = performance.now(); q = g.next(); this._blk(a, (nm || 'run') + i++); if (q.done) break; if (q.value || performance.now() - t > 8) { await br(); if (this.dead || !this.ok) throw DEAD; t = performance.now(); } } return q.value; }
  _blk(a, n) { const d = performance.now() - a; if (d > this.s.block) this.s.block = d; if (d > 40) (this.blk ||= []).push([Math.round(a - this.T0), Math.round(d), n || '']); }
  async _br() { await br(); if (this.dead || !this.ok) throw DEAD; }
  // 組み立てを始める。画面が落ちて止まった時は、もどるのを待つ（だめにしない）。ほんとうに組み立てられない時だけ ok=false
  async _go() { try { await this._boot(); } catch (e) { if (e !== DEAD && !this.dead && !this.gl.isContextLost()) { console.error(e); this.ok = false; this.host.style.display = 'none'; } } return this; }
  // いちばん新しい組み立てが終わるまで待つ（画面が落ちて組み立てなおしている時も）
  async _rdy() { let r; do { r = this.ready; await r; } while (r !== this.ready); return !this.quit; }
  // 材質の組み立てを頼む。cp＝まだ終わっていない数（その間に材質を捨てると、three の待ち合わせがこわれる）
  _ca(s, c) { this.cp = (this.cp || 0) + 1; let p; try { p = this.rd.compileAsync(s, c); } catch (e) { this.cp--; throw e; } p.then(() => { this.cp--; }); return p; }
  // この機械で組み立てられない材質は、見えなくする。あとがけがだめな時と、3つをこえた時は、3Dをあきらめる
  _link(k, m) { const g = this.gl; if (g.isContextLost() || g.getProgramParameter(k.program, g.LINK_STATUS)) return; const n = Object.keys(this.pm).find(q => this.pm[q] === m); this.bad = (this.bad || 0) + 1; if (n || this.bad > 3) throw Error('3Dの材質を組み立てられません ' + (n || '')); m.visible = false; }
  // シェーダーの中身をたずねる：GPUの列が空いた直後に、つづけて（間にほかの仕事が入ると、その分まで待たされて止まる）
  async _ask(L, link) { const P = this.rd.properties; let t = -1e9; for (const m of L) { const k = P.get(m).currentProgram; if (!k || k._u) continue; if (performance.now() - t > 10) { await this._idle(); t = performance.now(); if (k._u) continue; } const a = performance.now(); this.gl.getProgramParameter(k.program, this.gl.LINK_STATUS); k.getUniforms(); k.getAttributes(); k._u = 1; this._blk(a, 'uni'); if (link) this._link(k, m); } }
  async _compile(L) { const q = []; for (const [s, c] of L) { await this._br(); const a = performance.now(); q.push(this._ca(s, c)); this._blk(a, 'compile'); } await Promise.all(q); await this._idle(); const S = new Set(); for (const [s] of L) s.traverse(o => { for (const m of [].concat(o.material || [])) S.add(m); }); await this._ask(S); }
  // GPUの仕事が終わるのを、画面を止めずに待つ（待たずにシェーダーの中身をたずねると、その間ずっと画面が止まる）
  async _idle() { const g = this.gl, s = g.fenceSync(g.SYNC_GPU_COMMANDS_COMPLETE, 0); if (!s) throw DEAD; g.flush(); for (let i = 0; i < 2400; i++) { await nap(4); if (this.dead || !this.ok) throw DEAD; if (g.getSyncParameter(s, g.SYNC_STATUS) === g.SIGNALED) break; } g.deleteSync(s); }
  // 材質をぜんぶ、はじめにまとめて組み立てる（組み立て中に描くと、その間ずっと画面が止まる。だから、描き始めるのは全部できてから）
  // いちどに組み立てる数は、機械の力に合わせて少なめに（全部いっぺんだと、そのあいだ画面を動かす力が残らない）
  async _pre(L) {
    const q = [...L], hc = navigator.hardwareConcurrency || 4, K = globalThis.PRE3D || clamp(hc - 2, 2, hc > 11 ? 7 : 5); const one = async () => { while (q.length) { const m = q.shift(), s = new THREE.Scene(), o = new THREE.Mesh(this.Q.m.geometry, m); o.frustumCulled = false; s.add(o); await this._br(); const a = performance.now(), p = this._ca(s, this.Q.c); this._blk(a, 'compile'); await p; if (globalThis.COLD3D) (this.pre ||= []).push([L.indexOf(m), Math.round(a - this.T0), Math.round(performance.now() - a)]); } }; await Promise.all(Array.from({ length: K }, one)); await this._idle();
    await this._ask(L, 1);
  }
  // 文字の絵を、1枚ずつGPUへ送る
  // 絵をGPUへ送る：前の絵を受けとり終わってから、つぎを送る（まとめて送ると、受けとるまで画面が止まる）
  async _up(L) { for (const t of L) { await this._idle(); const a = performance.now(); this.rd.initTexture(t); this._blk(a, 'tex'); } }
  // 部品を1つずつ先に描いて、温めておく（まとめて描くと、その間だけ画面が止まる）
  async _warm(sc, cam, rt) { const r = this.rd, L = sc.children.filter(o => o.isMesh || o.isPoints), v = sc.children.map(o => o.visible); for (const m of L) { if (!m.visible && !m.pre) continue; await this._br(); const a = performance.now(); sc.children.forEach(o => o.visible = o === m); r.setRenderTarget(rt); r.render(sc, cam); r.setRenderTarget(null); sc.children.forEach((o, i) => o.visible = v[i]); this._blk(a, (sc === this.ss ? 'warmS' : 'warm') + sc.children.indexOf(m)); } }
  // あとがけも1つずつ温めて、GPUの仕事がぜんぶ終わるのを待つ（終わる前に1コマ目を画面へ出すと、そこで止まる）
  async _warmPost() { await this._idle(); const M = this.pm, r = this.rd; for (const [m, t] of this.lite ? [] : [[M.ao, this.rtA[0]], [M.aob, this.rtA[1]], [M.taa, this.rtH[0]], [M.half, this.rtD[0]], [M.dof, this.rtD[1]], [M.mix, this.rtF], [M.dn, this.rtB[0]], [M.up, this.rtV[0]]]) { await this._br(); const a = performance.now(); this.Q.draw(r, m, t); r.setRenderTarget(null); this._blk(a, 'post'); await this._idle(); } this.nH = 0; await this._br(); }
  /* ── 動かす ── */
  start() { this.go = true; if (this.ok) { this._size(); this.lt = 0; this._wake(1); } return this; }
  stop() { this.go = false; cancelAnimationFrame(this.rq); clearTimeout(this.tq); this.rq = this.tq = 0; this.flush?.(); return this; }
  safe(o = {}) { this.sf = { top: 0, bottom: 0, left: 0, right: 0, ...(o || {}) }; if (this.ok) { this.resize?.(); this._wake(1); } return this; }
  stats() { return { w: this.RW, h: this.RH, q: this.lite ? 5 : this.q, lite: !!this.lite, gpu: this.gpu, ...this.s, tm: this.tm }; }
  dispose() { if (this.quit) return; this.quit = 1; this.halt?.(); if (!this.rd) return; this.stop(); this.ok = this.booted = false; this.dead = 1; this.ro?.disconnect(); this.io?.disconnect(); document.removeEventListener('visibilitychange', this.vc); this.host.remove(); let n = 0; const w = () => { if (this.cp > 0 && n++ < 200) setTimeout(w, 50); else this._end(); }; w(); }   // 材質の組み立てが残っている間は、捨てるのを待つ
  _end() { this.free?.(); for (const s of [this.sc, this.ss, this.so]) s.traverse(o => { o.geometry?.dispose(); for (const m of [].concat(o.material || [])) m.dispose(); }); for (const k in this.pm) this.pm[k]?.dispose(); for (const t of [this.rtC, this.shT, this.rtR, this.rtF, ...(this.rtA || []), ...(this.rtH || []), ...(this.rtD || []), ...(this.rtB || []), ...(this.rtV || [])]) { t?.depthTexture?.dispose(); t?.dispose(); } this.Q.dispose(); this.rd.dispose(); this.rd.forceContextLoss?.(); }
  _can() { return this.go && this.vis && this.on && this.ok && this.booted && !this.dead; }
  // GPUなし・動きを減らす設定では、変わった時だけ描く
  get still() { return this.lite || this.calm; }
  _wake(f) { if (f) { this.redo = this.lite ? 1 : 26; this.nH = min(this.nH, 6); this.cl = 9; } if (this._can() && !this.rq && !this.tq) { this.rq = requestAnimationFrame(t => this._tick(t)); } }
  _tick(now) {
    this.rq = this.tq = 0; if (!this._can()) return; let dt = this.lt ? clamp((now - this.lt) / 1000, 0, this.lite ? .25 : .08) : .016; if (this.lt && !this.lite) this._gov(now - this.lt); this.lt = now; this.t += dt; this.fn++; this.fd = this.still ? 1 : min(1, this.fd + dt * 1.8);
    const a = performance.now(), k = 1 - Math.exp(-dt * 7); if (!this.drag && !this.touch) { this.ty *= 1 - Math.min(1, dt * .5); this.tp *= 1 - Math.min(1, dt * .6); } else if (!this.drag) this.ty *= 1 - Math.min(1, dt * .5); this.yw += (this.ty - this.yw) * k; this.pt += (this.tp - this.pt) * k; { const b0 = performance.now(); this.busy = this.tick(dt) ? 1 : 0; if (this.fn < 5) this._blk(b0, 'tick' + this.fn); } { const b0 = performance.now(); this.frame(dt); if (this.fn < 5) this._blk(b0, 'frame' + this.fn); } this.s.cpu = (this.s.cpu || 0) * .9 + (performance.now() - a) * .1; if (this.redo > 0) this.redo--;
    if (!this.still || this.busy || this.redo > 0 || abs(this.ty - this.yw) > .002 || this.drag) { if (this.lite) this.tq = setTimeout(() => { this.tq = 0; this.rq = requestAnimationFrame(t => this._tick(t)); }, 12); else this.rq = requestAnimationFrame(t => this._tick(t)); } else this.lt = 0;
  }
  // 重さを見て、段階を上げ下げする
  _gov(m) { if (m > 400) return; this.s.ms = this.s.ms ? this.s.ms * .93 + m * .07 : m; this.s.fps = 1000 / this.s.ms; if (this.fix) return; if (this.hold > 0) { this.hold -= m; return; } if (this.mq.push(m) < 40) return; const a = this.mq.sort((x, y) => x - y)[20], q = this.q; this.mq = []; if (a > 24.5 && q < QS.length - 1) { this.q = min(QS.length - 1, q + (a > 48 ? 2 : 1)); this.dn++; this.good = 0; } else if (a < 17.4 && q > 0 && this.dn < 3 && ++this.good >= 6) { this.q--; this.good = 0; } if (q !== this.q) { this._size(); this.s.ms = 0; this.hold = 500; } }
  /* ── カメラ：p 目の場所 t 見る所 fov（文字などの重なる余白をよけた、まん中の四角で決める） ── */
  aspect() { const s = this.sf; return max(.2, (this.w - s.left - s.right) / max(40, this.h - s.top - s.bottom)); }
  setCam(p, t, fov, near = .5, far = 90) { const c = this.cam, s = this.sf, w = max(40, this.w - s.left - s.right), h = max(40, this.h - s.top - s.bottom); c.fov = fov; c.aspect = w / h; c.near = near; c.far = far; c.position.set(...p); c.up.set(0, 1, 0); face(c, V3(...t)); c.updateMatrix(); c.matrixWorld.copy(c.matrix); c.matrixWorldInverse.copy(c.matrix).invert(); c.setViewOffset(w, h, -s.left, -s.top, this.w, this.h); c.updateProjectionMatrix(); this.U.uCam.value.set(...p); }
  // 台・お膳の面（高さ y）に映る絵のためのカメラ
  _mirror(y, j) { const c = this.cam, m = this.mc, P = c.position, e = c.matrixWorld.elements, f = V3(-e[8], -e[9], -e[10]), up = V3(e[4], e[5], e[6]); m.position.set(P.x, 2 * y - P.y, P.z); f.y = -f.y; up.y = -up.y; m.up.copy(up); face(m, m.position.clone().add(f)); m.updateMatrix(); m.matrixWorld.copy(m.matrix); m.matrixWorldInverse.copy(m.matrix).invert(); m.projectionMatrix.copy(this.P0); m.projectionMatrixInverse.copy(this.P0).invert(); this.U.uRM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(m.projectionMatrix).multiply(m.matrixWorldInverse); if (j) { const e = m.projectionMatrix.elements; e[8] -= 2 * j[0] / this.rtR.width; e[9] -= 2 * j[1] / this.rtR.height; m.projectionMatrixInverse.copy(m.projectionMatrix).invert(); } this._clip(m, y + .003); }
  _clip(m, y) { const v = m.matrixWorldInverse.elements, e = m.projectionMatrix.elements, a = v[4], b = v[5], c = v[6], d = v[12] * a + v[13] * b + v[14] * c + y, C = [a, b, c, -d], q = [(Math.sign(a) + e[8]) / e[0], (Math.sign(b) + e[9]) / e[5], -1, (1 + e[10]) / e[14]], s = 2 / (C[0] * q[0] + C[1] * q[1] + C[2] * q[2] + C[3] * q[3]); e[2] = C[0] * s; e[6] = C[1] * s; e[10] = C[2] * s + 1; e[14] = C[3] * s; }
  // 影の光：d＝光の来る向き c＝まん中 r＝半径（横） ru＝縦
  sun(d, c, r, ru = r, dep = 30) { const l = V3(...d).normalize(), k = this.lc; k.left = -r; k.right = r; k.top = ru; k.bottom = -ru; k.near = 0; k.far = dep; k.position.set(c[0] + l.x * dep * .5, c[1] + l.y * dep * .5, c[2] + l.z * dep * .5); k.up.set(0, abs(l.y) > .95 ? 0 : 1, abs(l.y) > .95 ? -1 : 0); face(k, V3(c[0], c[1], c[2])); k.updateMatrix(); k.matrixWorld.copy(k.matrix); k.matrixWorldInverse.copy(k.matrix).invert(); k.updateProjectionMatrix(); this.U.uSM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(k.projectionMatrix).multiply(k.matrixWorldInverse); this.shD = 1; }
  /* ── 1コマ ── */
  frame(dt, force) {
    const r = this.rd, U = this.U, I = r.info, c = this.cam, L = this.lite; if (this.dead) return; I.reset(); U.uTm.value = this.t; const cam = c.matrixWorld.elements; void cam; this.P0 = (this.P0 || new THREE.Matrix4()).copy(c.projectionMatrix); const VP = (this.VP || (this.VP = new THREE.Matrix4())).multiplyMatrices(this.P0, c.matrixWorldInverse), key = VP.elements.map(v => +v.toFixed(5)).join(), move = key !== this.vk; this.vk = key; const st = !move && !this.busy && !force, NM = this.nMax || 48; this.idle = 0; U.uSn.value.x = st ? 7 : 5; U.uSn.value.y = st ? 11 : 7; if (!L && st && this.nH >= NM && !this.shD && !this.rfD && !this.redo) { this.idle = 1; if (this.so.children.some(o => o.visible) || this.fd < 1 || this.alive) { this._post(this.rtH[this.ha]); this._stat(I); } return; }
    const al = this.alt && this.busy && this.nH > 0 && !force ? this.fn & 1 : -1;   // 物が動いている間は、影と映りこみを1コマおきに
    if ((this.shD || (this.sb ?? this.busy)) && al !== 1) { r.setRenderTarget(this.shT); r.clear(true, true); r.render(this.ss, this.lc); this.shD = 0; }
    if (this.rf !== false && al !== 0 && (this.rfD || this.busy || move || (this.rfE && this.fn % 2 === 0) || (this.rfA && !L && st && this.nH < this.rfA && this.q < 3))) { this._mirror(U.uRQ.value.z, this.rfA && !L ? HAL[this.fn % 32] : null); const p = U.uCam.value.clone(), q = U.uRQ.value; U.uCam.value.copy(this.mc.position); q.w = 1; const rt = this.rtR; this.U.uRef.value = null; r.setRenderTarget(rt); r.clear(true, true); r.render(this.sc, this.mc); this.U.uRef.value = rt.texture; q.w = 0; U.uCam.value.copy(p); this.rfD = 0; }
    if (L) { r.setRenderTarget(this.rtC); r.clear(true, true); r.render(this.sc, c); if (this.so.children.some(o => o.visible)) { /* 軽い描き方では、湯気も同じ絵に重ねる */ r.render(this.so, c); } const F = this.pm.fin.uniforms; F.uI.value = this.rtC.texture; F.uK.value.w = this.fd; this.Q.draw(r, this.pm.fin, null); this.top?.(r); this._stat(I); return; }
    if (st) this.nH = min(this.nH, NM - 1); else this.nH = min(this.nH, 7); const j = HAL[this.fn % 32]; U.uFr.value = this.fn % 4096; const e = c.projectionMatrix.elements, ox = e[8], oy = e[9]; e[8] -= 2 * j[0] / this.RW; e[9] -= 2 * j[1] / this.RH; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    r.setRenderTarget(this.rtC); r.clear(true, true); r.render(this.sc, c); if (this.aoK && this.q < 4) { const M = this.pm; M.ao.uniforms.uAp.value.set(1 / e[0], 1 / e[5], e[8], e[9]); M.ao.uniforms.uAq.value.set(c.near, c.far, this.aoR, this.RH * e[5] / 2); M.ao.uniforms.uAf.value = this.fn; this.Q.draw(r, M.ao, this.rtA[0]); this.Q.draw(r, M.aob, this.rtA[1]); U.uVO.value.multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse); U.uAk.value = this.aoK; } else U.uAk.value = 0; e[8] = ox; e[9] = oy; c.projectionMatrixInverse.copy(c.projectionMatrix).invert();
    const T = this.pm.taa.uniforms, a = this.rtH[this.ha = (this.ha || 0) ^ 1], b = this.rtH[this.ha ^ 1], f = this.foc, S = this.RW / this.W; T.uC.value = this.rtC.texture; T.uH.value = b.texture; this.cl = st ? max(0, (this.cl || 0) - 1) : 9; T.uJ.value.set(j[0], j[1], st ? this.cl ? .75 : 1 : 0, this.nH); T.uS.value.set(this.RW, this.RH, S > .95 ? 3.2 : 2.4, this.nH ? 0 : 1); T.uF.value.set(f.d, f.a, c.near, c.far); T.uRe.value.copy(this.pVP || VP).multiply((this._iv ||= new THREE.Matrix4()).copy(VP).invert()); this.Q.draw(r, this.pm.taa, a); (this.pVP ||= new THREE.Matrix4()).copy(VP); this.nH++;
    this._post(a); this._stat(I);
  }
  _post(a) {
    const r = this.rd, M = this.pm, f = this.foc, N = QS[this.q].d, D = f.a > 0 && N; if (D) { M.half.uniforms.uI.value = a.texture; this.Q.draw(r, M.half, this.rtD[0]); const R = (f.r || .017) * this.H; M.dof.uniforms.uD.value.set(R / this.W, R / this.H, N, 0); this.Q.draw(r, M.dof, this.rtD[1]); }
    M.mix.uniforms.uI.value = a.texture; M.mix.uniforms.uD.value.w = D ? 1 : 0; this.Q.draw(r, M.mix, this.rtF); if (this.so.children.some(o => o.visible)) { r.setRenderTarget(this.rtF); r.clearDepth(); r.render(this.so, this.cam); }
    let s = this.rtF; this.rtB.forEach((t, i) => { M.dn.uniforms.uI.value = s.texture; M.dn.uniforms.uD.value.set(.5 / t.width, .5 / t.height, this.bth ?? .9, i ? 0 : 1); this.Q.draw(r, M.dn, t); s = t; }); for (let i = this.nb - 2; i >= 0; i--) { const m = M.up.uniforms; m.uI.value = s.texture; m.uJ.value = this.rtB[i].texture; m.uD.value.set(1 / s.width, 1 / s.height, 1, 0); this.Q.draw(r, M.up, this.rtV[i]); s = this.rtV[i]; }
    const F = M.fin.uniforms; F.uI.value = this.rtF.texture; F.uK.value.w = this.fd; this.Q.draw(r, M.fin, null); this.top?.(r);
  }
  _stat(I) { this.s.calls = I.render.calls; this.s.tris = I.render.triangles; if (!this.s.first) this.s.first = performance.now() - this.T0; }
  /* 1枚の絵にする */
  shot(w = 1200, h = 675, n = 26) {
    if (!this.booted || this.dead) return ''; const s = [this.w, this.h, this.fd, this.sf], k = min(1, w / 900); void k; this.w = w; this.h = h; this.fd = 1; this.sf = { top: 0, bottom: 0, left: 0, right: 0 }; const q = this.q; if (!this.lite) this.q = 0; this._res(w, h, 1); if (this.cv.width !== w) this.rd.setSize(w, h, false); this.resize?.(1); this.tick(0); this.shD = 1; const b = this.busy; this.busy = 0; for (let i = 0; i < (this.lite ? 1 : n); i++) { this.fn++; this.frame(0); }
    const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').drawImage(this.cv, 0, 0, w, h); this.busy = b;[this.w, this.h, this.fd, this.sf] = s; this.q = q; this._size(1); this.resize?.(1); this.tick(0); this.frame(0); this._wake(1); return c.toDataURL('image/jpeg', .92);
  }
  /* 画面の点（-1〜1）からの線 */
  ray(x, y) { const c = this.cam, a = V3(x, y, 0).applyMatrix4(c.projectionMatrixInverse).applyMatrix4(c.matrixWorld), o = c.position; return [[o.x, o.y, o.z], a.sub(o).normalize().toArray()]; }
  // 世界の点 → 画面（画素）
  px(p) { const v = V3(...p).applyMatrix4(this.cam.matrixWorldInverse).applyMatrix4(this.cam.projectionMatrix); return [(v.x * .5 + .5) * this.w, (.5 - v.y * .5) * this.h, v.z]; }
}
export { nap };
