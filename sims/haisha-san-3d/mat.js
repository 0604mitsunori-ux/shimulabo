// 歯医者さん3D：歯・歯ぐき・断面・レントゲンの質感
import { THREE, NOISE, clamp, lerp, smooth } from '../../assets/cine/core.js';
import * as T from './teeth.js';
const D2 = THREE.DoubleSide, G3 = h => { const c = new THREE.Color(h); return `vec3(${c.r.toFixed(4)},${c.g.toFixed(4)},${c.b.toFixed(4)})`; };
export const HW = .72, HN = 256, SB = [-2.1, -2.2, 4.0, 3.2];
// ── むし歯の広がり（JS と GLSL で同じ式）。s=0〜4
export const front = s => ({ e: .16, a1: .035 + .055 * Math.min(s, 2) + .11 * Math.max(s - 2, 0), dm: s < 1 ? .02 + .10 * s : s < 2 ? lerp(.12, .37, s - 1) : lerp(.37, .80, Math.min(s - 2, 1)), a2: s < 1 ? 0 : lerp(.04, .22, Math.min(s - 1, 1)) + .15 * Math.max(s - 2, 0) });
export function decay(x, d, z, s) { if (s <= 0) return 0; const f = front(s), r = Math.hypot((x - .02) * .92, z * 1.12), u = (d - f.e) / (f.dm - f.e), R1 = f.a1 * (1.15 - .35 * clamp(d / f.e)), R2 = u > -.25 ? f.a2 * Math.sqrt(Math.max(0, 1 - Math.max(u, 0) ** 2)) * smooth(-.25, .0, u) : 0, R = Math.max(d < f.e ? R1 : 0, s > 1 ? R2 : 0); return smooth(.045, -.035, r - R) * smooth(f.dm + .035, f.dm - .03, d); }
const DEC = `uniform vec4 uF;uniform float uS;
float dec(vec3 q,float d){if(uS<=.02)return 0.;float n=(n3(q*8.+3.)-.5)*.11+(n3(q*24.)-.5)*.045;float r=length((q.xz-vec2(.02,0.))*vec2(.92,1.12))+n;float u=(d-uF.x)/(uF.z-uF.x);float a=uF.y*(1.15-.35*clamp(d/uF.x,0.,1.))*step(d,uF.x);float b=u>-.25&&uS>1.?uF.w*sqrt(max(0.,1.-max(u,0.)*max(u,0.)))*smoothstep(-.25,0.,u):0.;return smoothstep(.045,-.035,r-max(a,b))*smoothstep(uF.z+.035,uF.z-.03,d+n*.5)*smoothstep(0.,.3,uS);}
vec3 decC(vec3 q,float a){float n=n3(q*30.)*.6+n3(q*70.)*.4;return mix(mix(${G3('#b27a3c')},${G3('#6b3d18')},smoothstep(.2,.8,a)),${G3('#26130a')},smoothstep(.50,1.05,a*.70+n*.45)*.92);}
`;
const HGL = `uniform sampler2D uD,uH;
vec2 huv(vec2 p){return p/${(HW * 2).toFixed(3)}+.5;}
float TT(vec2 p){vec2 h=huv(p);vec4 d=texture2D(uD,h);return texture2D(uH,h).r-d.r+max(d.g,0.);}
`;
const uni = () => ({ uD: { value: null }, uH: { value: null }, uF: { value: new THREE.Vector4(.16, .1, .3, .2) }, uS: { value: 0 }, uCut: { value: 0 }, uBlue: { value: new THREE.Vector4(0, 1, 0, 0) }, uK: { value: new THREE.Vector4(0, 1, 0, 0) }, uP: { value: new THREE.Vector4(0, 0, 0, 0) }, uQ: { value: new THREE.Vector4(0, 0, 0, 0) }, uT: { value: 0 }, uV: { value: 1 } });
// uK: x=つめ物の種類(0樹脂 1かぶせ物) y=固まりぐあい z=根の薬 w=白くにごった初期むし歯  uP: x=かみ合わせの印 y=乾き z=フッ化物の膜 w=ぬれ
export const U = uni();
export const setStage = s => { const f = front(s); U.uS.value = s; U.uF.value.set(f.e, f.a1, f.dm, f.a2); };

// ── 歯（hero=けずれる主役）
export function toothMat(hero, cut) {
  const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .34, clearcoat: 1, clearcoatRoughness: .05, ior: 1.6, specularIntensity: 1, side: cut ? D2 : THREE.FrontSide, envMapIntensity: 1 }); const HU = { uCut: { value: +!!cut } };
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, HU); s.vertexShader = `attribute vec3 aT;attribute float aI;varying vec3 vP,vA;varying float vI;varying mat3 vM;varying vec3 vW;\n${hero ? HGL : ''}` + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\nvA=aT;vI=aI;${hero ? 'if(position.y>-.05)transformed.y=min(transformed.y,TT(position.xz));' : ''}vP=transformed;vM=normalMatrix;vW=(modelMatrix*vec4(transformed,1.)).xyz;`);
    s.fragmentShader = `varying vec3 vP,vA;varying float vI;varying mat3 vM;varying vec3 vW;uniform float uCut,uT,uV;uniform vec4 uBlue,uK,uP,uQ;float gR,gC,gT;vec3 gE;\n${NOISE}${hero ? HGL + DEC : ''}` + s.fragmentShader.replace('#include <map_fragment>', `
if(uCut>.5&&vP.z>0.)discard;gE=vec3(0.);gC=1.;gR=.34;
float t=vA.x,gv=clamp(vA.y,0.,1.);float mo=fbm2(vP.xy*3.1+vI*17.),fi=n2(vec2(vP.x*7.+vI*9.,vP.y*70.));
vec3 en=mix(${G3('#e2c694')},${G3('#efe5cf')},smoothstep(-.05,.42,t+mo*.16-.08));en=mix(en,${G3('#f6f0e2')},smoothstep(.35,.75,t)*.65);
en=mix(en,${G3('#dde2e2')},vA.z*.40*(.75+.5*n2(vec2(vP.x*16.+vI*5.,1.))));en*=.965+.05*(mo-.5)+.018*(fi-.5);en*=mix(vec3(1.),vec3(1.02,.985,.93),fract(vI*7.3)*.7);
vec3 ce=mix(${G3('#d9b87c')},${G3('#c79f62')},mo);en=mix(en,ce,smoothstep(.0,-.05,t));gR=mix(gR,.62,smoothstep(0.,-.05,t));
float gs=smoothstep(.10,.75,gv);en*=1.-.30*gs;en=mix(en,${G3('#a87a42')},gs*gs*.42*(.5+n2(vP.xz*14.)));
gT=smoothstep(.0,.14,t);
${hero ? `vec2 hq=huv(vP.xz);vec4 DD=texture2D(uD,hq),HH=texture2D(uH,hq);DD.g=max(DD.g,-.05);float Fg=DD.g;DD.g=max(DD.g,0.);float Ty=HH.r-DD.r+DD.g;float up=smoothstep(.02,.006,Ty-vP.y);float ca=up*smoothstep(.003,.010,DD.r);float fl=smoothstep(-.002,.012,Fg)*step(.0001,DD.r)*up;float dp=HH.r-vP.y;
float dc=dec(vec3(vP.x,HH.r*0.+vP.y,vP.z),dp)*step(-.02,vP.y)*(1.-uQ.x);if(uQ.y>0.&&n3(vP*14.)*.98<uQ.y-.01)discard;
{float ch=smoothstep(.20,.06,length(vP.xz-vec2(.02,0.))+(n3(vP*11.)-.5)*.12)*uK.w*step(.3,vP.y);en=mix(en,${G3('#fbf8f2')},ch*.85);gR=mix(gR,.62,ch);}
{float sf=dec(vec3(vP.x,vP.y,vP.z),.02)*step(.3,vP.y);en=mix(en,decC(vP,sf),sf*smoothstep(.1,1.1,uS)*(1.-ca));float ha=smoothstep(.0,.6,uS-.9)*smoothstep(uF.w+.10,uF.w-.04,length(vP.xz-vec2(.02,0.)))*step(.3,vP.y)*(1.-sf);en=mix(en,en*vec3(.78,.72,.68),ha*.55*(1.-uK.x));}
vec3 cu=mix(${G3('#f3ecdd')},${G3('#e3bd78')},smoothstep(.012,-.012,vP.y-HH.g));cu*=.90+.16*n2(vP.xz*60.)+.06*(n3(vP*vec3(9.,60.,9.))-.5);cu=mix(cu,${G3('#b32a22')},smoothstep(.01,-.01,vP.y-HH.b));
cu=mix(cu,decC(vP,dc),smoothstep(.12,.6,dc));float dv=smoothstep(0.,.34,DD.r-DD.g);
vec3 re=mix(${G3('#f0e2bf')},${G3('#f1e8d5')},uK.y);re=mix(re,mix(${G3('#f4efe4')},${G3('#e9e4da')},smoothstep(.5,.75,t)*.4),uK.x);re*=1.-.22*gs*step(DD.r-DD.g,.012);
vec3 cc=mix(cu,re,fl);en=mix(en,cc,ca);float wt=uP.w;gR=mix(gR,mix(mix(.58,.30,wt),mix(.16,.26,uK.y)+.30*DD.b,fl),ca);gC=mix(gC,mix(mix(.12,.9,wt),1.-.75*DD.b,fl),ca);en*=mix(1.,mix(.40,1.,exp(-4.2*max(0.,DD.r-DD.g))),ca*.85);gT=mix(gT,1.,ca);
{float e=smoothstep(.0,.02,abs(DD.r-DD.g-.0))*0.;float pm=uP.x*DD.a*step(.35,vP.y);en=mix(en,${G3('#1f4fae')},pm*.85);gC=mix(gC,.3,pm);}
en=mix(en,mix(en,vec3(.80,.92,.95),.35),uP.z*.5*step(.2,t));gR=mix(gR,.12,uP.z*step(.2,t));` : ''}
en*=mix(.52,1.,gT);diffuseColor.rgb=en;`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(gR+.10*(mo-.5),.05,1.);').replace('#include <normal_fragment_maps>', `
{vec3 g=vec3(n3(vP*17.+1.3)-n3(vP*17.+vec3(.35,0.,0.)+1.3),(n2(vec2(vP.x*5.,vP.y*46.+vI*9.))-n2(vec2(vP.x*5.,vP.y*46.+.5+vI*9.)))*.22,n3(vP*17.+4.)-n3(vP*17.+vec3(0.,0.,.35)+4.));normal=normalize(normal+vM*g*.055);
${hero ? `if(up*smoothstep(.0,.02,vA.x-.35)>.0){float e=.0042;vec2 q=vP.xz;float hx=TT(q+vec2(e,0.))-TT(q-vec2(e,0.)),hz=TT(q+vec2(0.,e))-TT(q-vec2(0.,e));vec3 k=normalize(vec3(-hx,2.*e,-hz));float w=max(ca,smoothstep(.45,.75,k.y)*up*smoothstep(.35,.5,vA.x)*.85);k=normalize(k+vec3(n3(vP*46.)-.5,0.,n3(vP*46.+7.)-.5)*.16*ca*(1.-fl));normal=normalize(mix(normal,normalize(vM*k),w));}` : ''}}`).replace('#include <clearcoat_normal_fragment_maps>', `#include <clearcoat_normal_fragment_maps>
{vec3 g=vec3(n3(vW*6.)-n3(vW*6.+vec3(.3,0.,0.)),n3(vW*6.+5.)-n3(vW*6.+vec3(5.,5.3,5.)),n3(vW*6.+9.)-n3(vW*6.+vec3(9.,9.,9.3)));clearcoatNormal=normalize(mix(normal,clearcoatNormal,.35)+vM*g*.09);}`).replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat=clamp(gC,0.,1.);').replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
{float nv=clamp(dot(normal,geometryViewDir),0.,1.);vec3 sc=diffuseColor.rgb*vec3(1.,.90,.76);reflectedLight.indirectDiffuse+=sc*(.050+.09*pow(1.-nv,2.))*uV;float bd=length(vP-uBlue.xyz);totalEmissiveRadiance+=vec3(.05,.24,1.)*uBlue.w*(exp(-bd*3.4)*1.6+exp(-bd*bd*26.)*2.2);}`);
  }; m.customProgramCacheKey = () => 'tooth' + +!!hero + +!!cut; m.userData.cut = HU.uCut; return m;
}
export function heroDepth(cut, plain) { const m = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking }); m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = (plain ? '' : HGL) + 'varying float vZ;\n' + s.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>\nvZ=position.z;${plain ? '' : 'if(position.y>-.05)transformed.y=min(transformed.y,TT(position.xz));'}`); if (cut) s.fragmentShader = 'varying float vZ;\n' + s.fragmentShader.replace('void main() {', 'void main() {\nif(vZ>0.)discard;'); }; m.customProgramCacheKey = () => 'td' + +!!cut + +!!plain; return m; }

// ── 歯ぐき（ぬれた、少し透ける）
export function gumMat(o = {}) {
  const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .5, clearcoat: 1, clearcoatRoughness: .10, side: o.cut ? D2 : THREE.FrontSide });
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U); s.vertexShader = 'attribute vec3 aT;varying vec3 vP,vA;varying mat3 vM;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvA=aT;vP=position;vM=normalMatrix;');
    s.fragmentShader = `varying vec3 vP,vA;varying mat3 vM;uniform vec4 uBlue;uniform float uV;float gS;\n${NOISE}
float vor(vec3 x){vec3 i=floor(x),f=fract(x);float a=9.;for(int k=-1;k<=1;k++)for(int j=-1;j<=1;j++)for(int l=-1;l<=1;l++){vec3 o=vec3(l,j,k);vec3 q=o+vec3(h13(i+o),h13(i+o+31.),h13(i+o+67.))-f;a=min(a,dot(q,q));}return sqrt(a);}
float ves(vec3 p){float a=abs(n3(p*vec3(2.6,1.5,2.6)+n3(p*5.)*.7)-.5),b=abs(n3(p*vec3(5.5,3.,5.5)+8.)-.5);return smoothstep(.022,.0,a)*.8+smoothstep(.018,.0,b)*.5;}
` + s.fragmentShader.replace('#include <map_fragment>', `
float dt=vA.x,yy=vA.y;float w=fbm3(vP*2.3),w2=n3(vP*7.);float mu=smoothstep(-.50,-.86,yy+(w-.5)*.34);
vec3 gc=mix(${G3('#d2776e')},${G3('#c4625b')},smoothstep(.35,.7,w));gc=mix(gc,${G3('#dd8f86')},smoothstep(.13,.02,dt)*.55);gc=mix(gc,${G3('#a63a35')},mu*.85);gc=mix(gc,${G3('#8e1f22')},ves(vP)*(.10+.5*mu));gc*=.95+.12*(w2-.5);
gc*=mix(.42,1.,smoothstep(-.03,.035,dt));gS=(1.-mu)*smoothstep(.05,.14,dt);diffuseColor.rgb=gc;`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(.46+.18*(w2-.5)-.12*mu,.1,1.);').replace('#include <normal_fragment_maps>', `
{float e=.02;vec3 b=vP;float s0=vor(b*15.),k=.30*gS;vec3 g=vec3(vor((b+vec3(e,0.,0.))*15.)-s0,vor((b+vec3(0.,e,0.))*15.)-s0,vor((b+vec3(0.,0.,e))*15.)-s0)*k;float f0=n3(b*5.);g+=vec3(n3((b+vec3(.05,0.,0.))*5.)-f0,n3((b+vec3(0.,.05,0.))*5.)-f0,n3((b+vec3(0.,0.,.05))*5.)-f0)*.55;normal=normalize(normal-vM*g*.8);}`).replace('#include <clearcoat_normal_fragment_maps>', '#include <clearcoat_normal_fragment_maps>\nclearcoatNormal=normalize(mix(clearcoatNormal,normal,.62));').replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
{float nv=clamp(dot(normal,geometryViewDir),0.,1.);reflectedLight.indirectDiffuse+=(vec3(.115,.020,.014)*(.5+1.1*pow(1.-nv,1.6))+diffuseColor.rgb*.05)*smoothstep(-.03,.06,vA.x)*uV;float bd=length(vP-uBlue.xyz)*${o.arch ? '0.+9.' : '1.'};totalEmissiveRadiance+=vec3(.10,.10,.75)*uBlue.w*exp(-bd*3.);}`);
  }; m.customProgramCacheKey = () => 'gum' + +!!o.arch + +!!o.cut; return m;
}

// ── 断面の計算（歯の外がわ・象牙質・神経・歯ぐき、それぞれまでの距離）
export function* bakeSection(pl, gumAt, W = 400, H = 320) {
  const N = W * H, F = [0, 1, 2, 3].map(() => new Float32Array(N)), px = SB[2] / W; let t0 = performance.now();
  for (let j = 0; j < H; j++) { const y = SB[1] + (j + .5) * SB[3] / H; for (let i = 0; i < W; i++) { const x = SB[0] + (i + .5) * px, n = j * W + i; let o = 9, d = 9, q = 9; for (const p of pl) { const lx = (x - p.x) * p.mx; if (Math.abs(lx) > p.S.w + .16) continue; const oo = T.outF(p.S, lx, y, 0); if (oo < o) o = oo; if (oo < .1) { d = Math.min(d, y > -.32 ? lerp(Math.min(T.denF(p.S, lx, y, 0), T.rootF(p.S, lx, y, 0)), oo, smooth(-.08, -.30, y)) : oo); q = Math.min(q, T.pulpF(p.S, lx, y, 0)); } } F[0][n] = Math.min(o, .4); F[1][n] = Math.min(d, .4); F[2][n] = Math.min(q, .4); F[3][n] = gumAt(x, y); } if (performance.now() - t0 > 24) { yield j / H; t0 = performance.now(); } }
  // 傾きでわって、ほんとうの距離に近づける
  const A = new Uint16Array(N * 4), hf = THREE.DataUtils.toHalfFloat; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const n = j * W + i; for (let c = 0; c < 4; c++) { const f = F[c], gx = (f[n + (i < W - 1 ? 1 : 0)] - f[n - (i ? 1 : 0)]) / (2 * px), gy = (f[n + (j < H - 1 ? W : 0)] - f[n - (j ? W : 0)]) / (2 * px), g = Math.hypot(gx, gy); A[n * 4 + c] = hf(clamp(f[n] / clamp(g, .45, 3), -.6, .6)); } }
  const tx = new THREE.DataTexture(A, W, H, THREE.RGBAFormat, THREE.HalfFloatType); tx.magFilter = tx.minFilter = THREE.LinearFilter; tx.needsUpdate = true; return tx;
}
export const SEC = { uSec: { value: null }, uAp: { value: [] }, uGm: { value: 1 } };
const SECG = `uniform sampler2D uSec;uniform vec4 uK,uP,uQ,uBlue;uniform vec3 uAp[6];uniform float uT,uGm;
float vo2(vec2 x,out float id){vec2 i=floor(x),f=fract(x);float a=9.,b=9.;for(int k=-1;k<=1;k++)for(int j=-1;j<=1;j++){vec2 o=vec2(j,k),q=o+vec2(h12(i+o),h12(i+o+37.))-f;float d=dot(q,q);if(d<a){b=a;a=d;id=h12(i+o+5.);}else if(d<b)b=d;}return sqrt(b)-sqrt(a);}
vec4 sS(vec2 p){return texture2D(uSec,(p-vec2(${SB[0].toFixed(2)},${SB[1].toFixed(2)}))/vec2(${SB[2].toFixed(2)},${SB[3].toFixed(2)}));}
float aa(float d,float w){return smoothstep(w,-w,d);}
// 断面の色。w=1ドットの大きさ、hi=つや、nn=でこぼこ、返り値a=0なら何もない
vec4 secC(vec2 p,float w,out float hi,out vec2 nn){
 vec4 s=sS(p);float o=s.r,d=s.g,q=s.b,g=s.a;hi=.5;nn=vec2(0.);float he=step(abs(p.x),.60)*step(-.05,p.y);float Hy=9.,Ty=9.,Cy=9.;vec4 DD=vec4(0.);float dj=-9.;
 if(he>.5){vec2 h=huv(vec2(p.x,0.));DD=texture2D(uD,h);vec4 HH=texture2D(uH,h);DD.g=max(DD.g,0.);Hy=HH.r;Cy=Hy-DD.r;Ty=Cy+DD.g;dj=HH.g;}
 if(uQ.y>0.&&abs(p.x)<.63&&n2(p*16.)*.98<uQ.y-.01){o=.5;he=0.;s.r=.5;}float cutA=max(o,p.y-Ty);vec3 c=vec3(0.);float al=0.;vec3 P3=vec3(p.x,p.y,0.);
 // 歯ぐきと骨
 float bt=-.17+.05*sin(p.x*5.)*0.-.02*n2(p*9.);float b=max(g+.13+.03*n2(p*6.),p.y-bt);b=max(b,.020-o);
 {float n=fbm2(p*7.);vec3 gm=mix(${G3('#d98278')},${G3('#b94e48')},smoothstep(.05,.18,-g+n*.06));gm=mix(gm,${G3('#e6a79d')},aa(-g-.022,.012)*.6);float fb=n2(vec2(p.x*46.+n*5.,p.y*8.));gm*=.90+.18*fb;c=gm;hi=.75;
  float id;vec2 bp=p*vec2(5.4,5.0)+vec2(n2(p*3.)*1.1,n2(p*3.+9.)*1.1);float v=vo2(bp,id),v2=0.;float i2;v2=vo2(bp*2.3+7.,i2);float dn=smoothstep(.10,.03,o)+smoothstep(-.12,-.02,b)+smoothstep(-.36,-.24,p.y)*0.;dn=clamp(dn,0.,1.);float wl=max(smoothstep(.16,.06,v),smoothstep(.13,.04,v2)*.75);wl=max(wl,dn);
  vec3 bo=mix(mix(${G3('#a8453a')},${G3('#c98456')},id),mix(${G3('#ead7b0')},${G3('#f3e6c8')},n),wl);bo*=.93+.12*n2(p*40.);nn+=vec2(dFdx(wl),dFdy(wl))*0.;float bk=aa(b,w*1.5);c=mix(c,bo,bk);hi=mix(hi,.35,bk);
  // 骨の中を通る神経と血管
  float cy=-1.72+.03*sin(p.x*1.7+.6);float cd=abs(p.y-cy)-.125;c=mix(c,mix(${G3('#f0dfb8')},${G3('#b5574a')},aa(cd+.018,w)),aa(cd,w)*bk);float L=0.;
  for(int k=0;k<3;k++){float yk=cy+(float(k)-1.)*.068+.012*sin(p.x*9.+float(k)*2.);float r=k==1?.040:.026;float e=abs(p.y-yk);vec3 cl=k==0?${G3('#3c5fb8')}:k==1?${G3('#f2cf55')}:${G3('#d8262b')};float sh=sqrt(max(0.,1.-e*e/(r*r)));float m=aa(e-r,w);c=mix(c,cl*(.45+.75*sh)+.25*pow(sh,18.),m);hi=mix(hi,.9,m);}
  for(int a=0;a<6;a++){vec3 A=uAp[a];if(A.z<.5||p.y<cy||p.y>A.y+.03)continue;float u=(p.y-cy)/(A.y-cy);for(int k=0;k<3;k++){float x0=A.x-(1.-u)*(1.-u)*.16*(A.x>0.?-1.:1.)+(float(k)-1.)*.019*(1.-.35*u)+.010*sin(p.y*22.+float(k)*2.1);float r=k==1?.011:.0075;float e=abs(p.x-x0);vec3 cl=k==0?${G3('#3c5fb8')}:k==1?${G3('#f2cf55')}:${G3('#d8262b')};float m=aa(e-r,w);c=mix(c,cl*(.55+.6*sqrt(max(0.,1.-e*e/(r*r)))),m);}}
  // 歯根膜
  float pd=aa(abs(o-.010)-.011,w)*smoothstep(-.02,-.10,p.y);vec3 pc=mix(${G3('#c2453c')},${G3('#e59a88')},step(.5,fract((p.y+p.x*sign(p.x)*.4)*34.)));c=mix(c,pc,pd);
  al=aa(g,w)*uGm;}
 // 歯
 if(o<w*1.5){float n=fbm2(p*6.);float dq=clamp(q/max(.02,q-d),0.,1.);
  vec2 e=vec2(.012,0.);vec2 gd=normalize(vec2(sS(p+e.xy).g-sS(p-e.xy).g,sS(p+e.yx).g-sS(p-e.yx).g)+1e-5);float ta=dot(p,vec2(-gd.y,gd.x));
  float tb=n2(vec2(ta*62.+n*2.,dq*3.));vec3 dt=mix(${G3('#e8c07a')},${G3('#f0d6a2')},smoothstep(.0,.9,dq));dt*=.90+.17*tb;dt=mix(dt,${G3('#d99f58')},smoothstep(.10,.0,q)*.55);
  float pr=n2(vec2(ta*88.+sin(d*90.)*.5,d*7.));float hb=.5+.5*sin(ta*34.+n*5.);vec3 en=mix(${G3('#eceeea')},${G3('#fbf9f3')},smoothstep(.10,.0,-o));en*=.92+.10*pr+.035*hb;en=mix(en,${G3('#f4e3bd')},smoothstep(.035,.0,d)*.55);
  vec3 ce=mix(${G3('#cfa763')},${G3('#dcbb7e')},n);float ec=aa(-d,w)*smoothstep(-.03,.0,p.y);vec3 tc=mix(dt,en,ec);float cm=aa(-o-.022,w*1.5)*smoothstep(-.01,-.06,p.y);tc=mix(tc,ce,cm);hi=mix(.42,.92,ec);
  // むし歯
  float dp=Hy-p.y;float dc=he>.5?dec(P3,dp)*(1.-uQ.x):0.;{float zz=he>.5&&uS>1.?smoothstep(uF.z+.17,uF.z,dp)*smoothstep(uF.w+.16,uF.w*.6,abs(p.x-.02))*(1.-ec)*(1.-uQ.x):0.;tc=mix(tc,${G3('#c98a4a')},zz*.45*(1.-uK.x));}tc=mix(tc,decC(P3,dc),smoothstep(.10,.65,dc));hi=mix(hi,.25,dc);{float ch=uK.w*smoothstep(.11,.0,dp)*smoothstep(.17,.04,abs(p.x-.02))*he;tc=mix(tc,vec3(.95,.94,.90),ch*.9);}
  // 神経
  float pu=aa(q,w);{float inf=he*smoothstep(2.55,3.,uS)*(1.-uK.z);vec3 pc=mix(${G3('#c9453f')},${G3('#e58b7d')},n2(p*18.));pc=mix(pc,${G3('#7a1a1c')},inf*.55);for(int k=0;k<3;k++){float r=k==1?.012:.0085;float x=q+.022+float(k)*.021;float e=abs(abs(x)-.0)+0.;float wv=.006*sin(p.y*26.+float(k)*2.);float m=aa(abs(x+wv)-r,w)*step(abs(p.x),2.5);vec3 cl=k==0?${G3('#e4272b')}:k==1?${G3('#f6d765')}:${G3('#4568c4')};pc=mix(pc,cl*(.75+.5*sqrt(max(0.,1.-(x+wv)*(x+wv)/(r*r)))),m*.9);}
   float gp=he>.5||abs(p.x)<.62?uK.z:0.;vec3 gt=mix(${G3('#e8896a')},${G3('#f0a184')},n2(vec2(p.x*70.,p.y*9.)));pc=mix(pc,gt,gp);tc=mix(tc,pc,pu);hi=mix(hi,.85,pu);float rim=smoothstep(.0,-.05,q)*0.+smoothstep(-.035,0.,q)*pu;tc*=1.-.35*rim*(1.-gp*.6);}
  // つめ物・かぶせ物
  if(he>.5){float fi=aa(Cy-p.y,w)*aa(p.y-Ty,w)*step(.004,DD.g);vec3 re=mix(${G3('#f3dfae')},${G3('#f6ecd4')},uK.y);re*=.97+.05*n2(p*90.);re=mix(re,mix(${G3('#f5f3ee')},${G3('#e8eef2')},smoothstep(.06,.0,-o)),uK.x);re=mix(re,${G3('#cfd4da')},uK.x*aa(d+.02,.006)*step(Cy+.02,p.y));tc=mix(tc,re,fi);hi=mix(hi,.95,fi);float bl=aa(abs(p.y-Cy)-.004,w)*step(.02,DD.g);tc=mix(tc,${G3('#e6b34e')},bl*.55*(1.-uK.x));}
  float in1=aa(cutA-.003,w);float under=aa(o-.003,w);c=mix(c,tc,under);al=max(al,under);if(he>.5)al*=mix(1.,in1,step(-.03,-max(o,-9.)));
 }
 return vec4(c,al);}
`;
// 断面のふた（ほんとうの光をあてる）
export function sectionMat() {
  const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .5, clearcoat: .6, clearcoatRoughness: .16, side: D2 });
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U, SEC); s.vertexShader = 'varying vec3 vP;varying mat3 vM;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvP=position;vM=normalMatrix;');
    s.fragmentShader = `varying vec3 vP;varying mat3 vM;uniform float uV;float gh;vec2 gn;\n${NOISE}${HGL}${DEC}${SECG}` + s.fragmentShader.replace('#include <map_fragment>', `float w=max(fwidth(vP.x),fwidth(vP.y))*.75;vec4 sc=secC(vP.xy,w,gh,gn);if(sc.a<.5)discard;diffuseColor.rgb=sc.rgb;`).replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(.72,.22,gh);').replace('#include <normal_fragment_maps>', `
{vec2 p=vP.xy;float e=.010;vec4 a=sS(p+vec2(e,0.)),b=sS(p-vec2(e,0.)),c=sS(p+vec2(0.,e)),d=sS(p-vec2(0.,e)),o=sS(p);vec2 gq=vec2(a.b-b.b,c.b-d.b)/(2.*e),gd=vec2(a.g-b.g,c.g-d.g)/(2.*e),go=vec2(a.r-b.r,c.r-d.r)/(2.*e);vec2 n=-gq*smoothstep(.045,.0,abs(o.b+.012))*.55*step(o.r,0.)-gd*smoothstep(.018,.0,abs(o.g))*.22-go*smoothstep(.016,.0,abs(o.r))*.35;n+=(vec2(n2(p*34.),n2(p*34.+9.))-.5)*.10;normal=normalize(normal+vM*vec3(n,0.));clearcoatNormal_=normal;}`.replace('clearcoatNormal_=normal;', '')).replace('#include <lights_physical_fragment>', '#include <lights_physical_fragment>\nmaterial.clearcoat=gh*.7;').replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
{reflectedLight.indirectDiffuse+=diffuseColor.rgb*.09*uV;float bd=length(vP-uBlue.xyz);totalEmissiveRadiance+=vec3(.05,.24,1.)*uBlue.w*(exp(-bd*3.2)*1.1+exp(-bd*bd*30.)*1.6);}`); };
  m.customProgramCacheKey = () => 'sec'; return m;
}
// 小窓：横から見た断面（自分で治すとき）
export const pipMat = () => new THREE.ShaderMaterial({ uniforms: { ...U, ...SEC, uR: { value: new THREE.Vector4(0, .1, .75, .75) }, uTp: { value: new THREE.Vector4(9, 9, .05, 0) } }, depthTest: false, depthWrite: false, toneMapped: false, vertexShader: 'varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `varying vec2 v;uniform vec4 uR,uTp;${NOISE}${HGL}${DEC}${SECG}void main(){vec2 p=uR.xy+(v-.5)*2.*uR.zw;float h;vec2 n;vec4 s=secC(p,fwidth(p.x)*.8,h,n);vec3 bg=mix(vec3(.030,.055,.075),vec3(.075,.12,.15),v.y);vec3 c=mix(bg,s.rgb*1.05,s.a);if(uTp.w>.5){float b=max(abs(p.x-uTp.x)-uTp.z,uTp.y-p.y);float e=length(max(vec2(abs(p.x-uTp.x)-uTp.z+.02,uTp.y+.02-p.y),0.))-.02;float m=smoothstep(.006,-.006,min(b,e));c=mix(c,vec3(.75,.80,.86)*(.55+.6*(1.-abs(p.x-uTp.x)/uTp.z)),m*step(uTp.y,p.y));}c+=vec3(.05,.24,1.)*uBlue.w*exp(-length(p-uBlue.xy)*4.);c=mix(c*12.92,1.055*pow(max(c,0.),vec3(1./2.4))-.055,step(.0031308,c));gl_FragColor=vec4(c,1.);}` });

// ── 切り口のはし（骨と歯ぐき）
export function endMat() { const m = new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: .6, clearcoat: .3, side: D2 }); m.onBeforeCompile = s => { s.vertexShader = 'attribute float aE;varying float vE;varying vec3 vP;\n' + s.vertexShader.replace('#include <begin_vertex>', '#include <begin_vertex>\nvE=aE;vP=position;'); s.fragmentShader = `varying float vE;varying vec3 vP;\n${NOISE}${VO2}` + s.fragmentShader.replace('#include <map_fragment>', `float id;vec2 bp=vP.zy*vec2(5.4,5.)+vec2(n2(vP.zy*3.),n2(vP.zy*3.+9.))*1.1;float v=vo2(bp,id);float n=fbm2(vP.zy*7.);vec3 g=mix(${G3('#d98278')},${G3('#b94e48')},smoothstep(.05,.18,vE+n*.06));float wl=max(smoothstep(.16,.06,v),smoothstep(.36,.27,vE));vec3 b=mix(mix(${G3('#a8453a')},${G3('#c98456')},id),mix(${G3('#ead7b0')},${G3('#f3e6c8')},n),wl);diffuseColor.rgb=mix(g,b,smoothstep(.17,.19,vE+(n-.5)*.03)*smoothstep(-.14,-.18,vP.y));`); }; return m; }
// ── レントゲン：厚みを足し合わせて、影絵にする
export function* bakeXray(pl, W = 210, H = 168) {
  const A = new Uint16Array(W * H * 4), hf = THREE.DataUtils.toHalfFloat, dz = .075; let t0 = performance.now(); for (let j = 0; j < H; j++) { const y = SB[1] + (j + .5) * SB[3] / H; for (let i = 0; i < W; i++) { const x = SB[0] + (i + .5) * SB[2] / W; let en = 0, de = 0, pu = 0; for (const p of pl) { const lx = x - p.x; if (Math.abs(lx) > p.S.w + .05 || y > p.S.h + .02 || y < -1.5) continue; for (let z = -.5625; z < .6; z += dz) { const co = clamp(.5 - T.outF(p.S, lx, y, z) / dz); if (!co) continue; const ce = y > -.08 ? clamp(.5 + T.denF(p.S, lx, y, z) / dz) * smooth(-.07, .02, y) : 0, cp = ce < 1 ? clamp(.5 - T.pulpF(p.S, lx, y, z) / dz) * (1 - ce) : 0; en += co * ce * dz; pu += co * cp * dz; de += co * (1 - ce - cp) * dz; } } let o = 9; for (const p of pl) { const lx = x - p.x; if (Math.abs(lx) < p.S.w + .5) o = Math.min(o, T.outF(p.S, lx, y, 0)); } const n = (j * W + i) * 4; A[n] = hf(en); A[n + 1] = hf(de); A[n + 2] = hf(pu); A[n + 3] = hf(Math.min(o, .5)); } if (performance.now() - t0 > 24) { yield j / H; t0 = performance.now(); } }
  const t = new THREE.DataTexture(A, W, H, THREE.RGBAFormat, THREE.HalfFloatType); t.magFilter = t.minFilter = THREE.LinearFilter; t.needsUpdate = true; return t;
}
export const XR = { uX: { value: null }, uOn: { value: 1 } };
export const xrayGL = `uniform sampler2D uX;uniform vec4 uK,uQ;
vec4 xS(vec2 p){vec2 q=(p-vec2(${SB[0].toFixed(2)},${SB[1].toFixed(2)}))/vec2(${SB[2].toFixed(2)},${SB[3].toFixed(2)});vec2 e=vec2(.0032,.004);return (texture2D(uX,q)*2.+texture2D(uX,q+e)+texture2D(uX,q-e)+texture2D(uX,q+vec2(e.x,-e.y))+texture2D(uX,q-vec2(e.x,-e.y)))/6.;}
float xray(vec2 p){vec4 s=xS(p);float o=s.a,m=s.r*1.42+s.g*.62-s.b*.35;float bt=smoothstep(-.17,-.30,p.y+.02*n2(p*8.));float tr=0.;{vec2 q=p*vec2(7.,6.)+n2(p*4.)*1.4;float a=abs(n2(q)-.5),b=abs(n2(q*2.1+7.)-.5);tr=smoothstep(.14,.0,a)*.6+smoothstep(.12,.0,b)*.4;}
 float bo=bt*(.27+.24*tr+.05*n2(p*30.));bo+=smoothstep(.045,.022,o)*smoothstep(.006,.018,o)*bt*.34;bo*=mix(1.,.55,smoothstep(.0,-.05,o));bo-=smoothstep(.016,.002,abs(o-.006))*bt*.16;float cy=-1.72+.03*sin(p.x*1.7+.6);bo-=bt*.17*smoothstep(.13,.10,abs(p.y-cy));bo+=bt*.16*smoothstep(.03,.0,abs(abs(p.y-cy)-.13));m+=bo;
 float gm=smoothstep(.24,.0,p.y-.02)*.05;m+=gm;
 if(abs(p.x)<.60&&p.y>-.35){float Hy=texture2D(uH,huv(vec2(p.x,0.))).r,dp=Hy-p.y;float w=0.,dc=0.,ca=0.,fi=0.;for(int i=0;i<9;i++){float z=(float(i)-4.)*.085;vec2 h=huv(vec2(p.x,z));vec4 D=texture2D(uD,h);float H=texture2D(uH,h).r;float T=H-D.r;if(p.y<H){ca+=smoothstep(-.01,.01,p.y-T)*.085;fi+=smoothstep(-.01,.01,p.y-T)*smoothstep(.01,-.01,p.y-T-max(D.g,0.))*.085;dc+=dec(vec3(p.x,p.y,z),H-p.y)*(1.-uQ.x)*.085*step(p.y,T);}}m-=ca*.95+dc*1.02;m+=fi*mix(1.75,3.4,uK.x);float gp=uK.z*s.b*9.;m+=gp;}
 return 1.-exp(-1.22*max(m,0.));}
`;
const VO2 = `float vo2(vec2 x,out float id){vec2 i=floor(x),f=fract(x);float a=9.,b=9.;for(int k=-1;k<=1;k++)for(int j=-1;j<=1;j++){vec2 o=vec2(j,k),q=o+vec2(h12(i+o),h12(i+o+37.))-f;float d=dot(q,q);if(d<a){b=a;a=d;id=h12(i+o+5.);}else if(d<b)b=d;}return sqrt(b)-sqrt(a);}\n`;
export const xrayMat = flat => new THREE.ShaderMaterial({ uniforms: { ...U, ...XR, uN: { value: 0 } }, toneMapped: false, vertexShader: `varying vec3 w;varying vec2 v;void main(){v=uv;w=${flat ? 'vec3(position.xy,0.)' : '(modelMatrix*vec4(position,1.)).xyz'};gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`, fragmentShader: `varying vec3 w;varying vec2 v;uniform float uOn,uT;${NOISE}${HGL}${DEC}${xrayGL}void main(){vec2 p=${flat ? `(v-.5)*vec2(3.7,2.3)+vec2(-.05,-.35)` : 'w.xy+(w.xy-cameraPosition.xy)/(cameraPosition.z-w.z)*w.z'};float x=xray(p);x=pow(x,1.55)*1.16;vec3 c=mix(vec3(.012,.020,.026),vec3(.86,.95,1.),x)*1.02;c+=(h12(gl_FragCoord.xy+fract(uT)*61.)-.5)*.016;vec2 q=abs(v-.5)*2.;c*=1.-.35*pow(max(q.x,q.y),8.);float sc=smoothstep(.02,.0,abs(v.y-fract(uT*.16)))*.05;c+=vec3(.3,.8,.9)*sc;gl_FragColor=vec4(mix(vec3(.01),c,uOn),1.);}` });
