// 家の火事 3D：立体の炎と煙（光が進む線にそって、少しずつ足し算する）と、火の明かり・こげあと
import { THREE, V3, clamp, lerp, pass, rng } from '../../assets/cine/core.js';
import { surf } from '../../assets/cine/mats.js';
export const PI = Math.PI, TAU = PI * 2, H = Math.hypot;
// 家の部屋の場所（m）。K台所 L居間 H階段・2階ろうか B寝室。0〜3 の番号は、計算の部屋と同じ順
export const ZN = ['K', 'L', 'H', 'B'], ZB = { K: [0, 3.6, 0, 2.4, 0], L: [3.6, 8.4, 0, 2.4, 0], H: [8.4, 12, 0, 5, 1], B: [3.6, 8.4, 2.6, 5, 0] }, DZ = 2.7;
export const T = { t: { value: 0 } };
// くり返せる立体の雑音（64×64×64）
export function noise3(n = 64) {
  const r = rng(7), d = new Uint8Array(n * n * n * 2), L = [4, 8, 16, 32].map(f => ({ f, a: [0, 1].map(() => { const q = new Float32Array(f * f * f); for (let i = 0; i < q.length; i++) q[i] = r(); return q; }) })), W = [.5, .27, .15, .08], S = t => t * t * (3 - 2 * t);
  const tb = L.map(({ f }) => Array.from({ length: n }, (_, i) => { const x = i / n * f, a = Math.floor(x); return [a % f, (a + 1) % f, S(x - a)]; }));
  let o = 0; for (let z = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) for (let c = 0; c < 2; c++) { let s = 0; for (let k = c ? 1 : 0; k < 4; k++) { const { f, a } = L[k], q = a[c], X = tb[k][x], Y = tb[k][y], Z = tb[k][z], g = (i, j, l) => q[i + f * (j + f * l)]; const e = (j, l) => { const p = g(X[0], j, l); return p + (g(X[1], j, l) - p) * X[2]; }, m = l => { const p = e(Y[0], l); return p + (e(Y[1], l) - p) * Y[2]; }, p = m(Z[0]); s += (p + (m(Z[1]) - p) * Z[2]) * (c ? W[k] * 2 : W[k]); } d[o++] = clamp((s - .5) * 1.7 + .5) * 255; }
  const t = new THREE.Data3DTexture(d, n, n, n); t.format = THREE.RGFormat; t.type = THREE.UnsignedByteType; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.RepeatWrapping; t.unpackAlignment = 1; t.needsUpdate = true; return t;
}
// ───── 火の明かり：3つまで。ドアが開いていれば、となりの部屋へもれる。こげあとも、ここで色をつける ─────
const V4 = (a = 0, b = 0, c = 0, d = 0) => new THREE.Vector4(a, b, c, d);
export const FL = { fL: { value: [V4(), V4(), V4()] }, fC: { value: [V3(1, .5, .2), V3(1, .5, .2), V3(1, .5, .2)] }, fDo: { value: V3(1, 1, 1) }, fBu: { value: [0, 0, 0, 0] }, fOr: { value: [V3(1, 1, 1), V3(6, .3, 1), V3(9, 0, 2), V3(6, 3, 1)] }, fT: T.t, fLa: { value: V4(7.6, 3.55, .5, 0) } };
const VIS = `float bx(float x,float a,float b){return smoothstep(a-.12,a+.12,x)*smoothstep(b+.12,b-.12,x);}
float fvis(vec3 a,vec3 b){float v=1.;
if((a.x-3.6)*(b.x-3.6)<0.&&min(a.y,b.y)<2.5){vec3 h=mix(a,b,(3.6-a.x)/(b.x-a.x));v*=h.y>2.5?0.:fDo.x*bx(h.z,1.7,2.5)*smoothstep(2.15,1.9,h.y);}
if((a.x-8.4)*(b.x-8.4)<0.){vec3 h=mix(a,b,(8.4-a.x)/(b.x-a.x));v*=h.y<2.5?fDo.y*bx(h.z,1.85,2.65)*smoothstep(2.15,1.9,h.y):fDo.z*bx(h.z,1.75,2.55)*smoothstep(4.75,4.5,h.y);}
if((a.y-2.5)*(b.y-2.5)<0.){float hx=mix(a.x,b.x,(2.5-a.y)/(b.y-a.y));if(hx<9.1)v=0.;}
if(b.y<-.012)v*=.12;if(b.z>2.74)v*=.30;if(b.x>12.1||b.x<-.1)v*=.25;return v;}`;
export function hearth(m, tag = '', burn = 1) {
  const pre = m.onBeforeCompile, key = m.customProgramCacheKey?.() || '';
  m.onBeforeCompile = (s, r) => {
    pre?.call(m, s, r); Object.assign(s.uniforms, FL); s.vertexShader = 'varying vec3 vFw;\n' + s.vertexShader.replace('#include <project_vertex>', '#include <project_vertex>\n{vec4 fw=vec4(transformed,1.);\n#ifdef USE_INSTANCING\nfw=instanceMatrix*fw;\n#endif\nvFw=(modelMatrix*fw).xyz;}');
    s.fragmentShader = `varying vec3 vFw;uniform vec4 fL[3],fLa;uniform vec3 fC[3],fDo,fOr[4];uniform float fBu[4],fT;float fEd;${VIS}
float fn1(vec3 p){return sin(p.x*3.1+sin(p.y*2.7+p.z*1.9)*1.3)*.5+sin(p.y*6.3+sin(p.x*7.1+p.z*5.)*1.1)*.28+sin(p.z*13.+p.x*11.+sin(p.y*17.))*.14;}\n` + s.fragmentShader.replace('#include <color_fragment>', `#include <color_fragment>
{fEd=0.;int z=vFw.x>8.4?2:vFw.y>2.5?3:vFw.x<3.6?0:1;float b=fBu[z];if(b>.004&&vFw.y>-.015&&${burn ? 'true' : 'false'}&&vFw.z<2.9&&vFw.z>-.02&&vFw.x>0.&&vFw.x<12.&&(z!=2||b>0.)){vec3 o=fOr[z],q=vFw-o;q.y=q.y>0.?q.y*.55:q.y*1.5;float d=length(q)+fn1(vFw*1.4)*.38,R=pow(b,1.25)*5.6,k=smoothstep(R,R-.75,d);fEd=smoothstep(R+.02,R-.12,d)*smoothstep(R-.62,R-.2,d);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.020,.016,.013)*(1.+.8*fn1(vFw*6.)),k*.93);}}`).replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\ntotalEmissiveRadiance+=vec3(1.,.20,.02)*fEd*max(fL[0].w,max(fL[1].w,fL[2].w))*.05*(.6+.4*sin(fT*3.+vFw.x*9.+vFw.y*7.));').replace('#include <lights_fragment_begin>', `#include <lights_fragment_begin>
for(int i=0;i<3;i++){if(fL[i].w<=0.)continue;vec3 a=fL[i].xyz-vFw;float v=fvis(fL[i].xyz,vFw);if(v<=0.)continue;IncidentLight dl;dl.visible=true;dl.direction=normalize((viewMatrix*vec4(a,0.)).xyz);dl.color=fC[i]*fL[i].w*v/(.35+dot(a,a));RE_Direct(dl,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);
reflectedLight.indirectDiffuse+=fC[i]*fL[i].w*v*.05/(1.2+dot(a,a)*.35)*BRDF_Lambert(material.diffuseColor)*3.1416;}
if(fLa.w>0.){vec3 a=fLa.xyz-vFw;float v=fvis(fLa.xyz,vFw);IncidentLight dl;dl.visible=true;dl.direction=normalize((viewMatrix*vec4(a,0.)).xyz);dl.color=vec3(1.,.70,.40)*fLa.w*v/(.2+dot(a,a));RE_Direct(dl,geometryPosition,geometryNormal,geometryViewDir,geometryClearcoatNormal,material,reflectedLight);}`);
  }; m.customProgramCacheKey = () => key + 'kjh' + tag + burn; return m;
}
// 材質（色は頂点に入れる）。fire=1 なら、火の明かりとこげあとつき
export function mats(fire = 1) {
  const F = fire ? hearth : m => m, S = o => new THREE.MeshStandardMaterial({ vertexColors: true, ...o }), P = o => new THREE.MeshPhysicalMaterial({ vertexColors: true, ...o }), M = {};
  M.matte = F(S({ roughness: .66 }), 's'); M.lac = F(P({ roughness: .30, clearcoat: .9, clearcoatRoughness: .10 }), 'p'); M.steel = F(S({ roughness: .30, metalness: .9, envMapIntensity: 1.3 }), 's'); M.wood = F(surf('wood', { vc: true, scale: 1.0, bump: .3, rough: .46, clearcoat: .35, clearcoatRoughness: .3 })); M.floor = F(surf('wood', { vc: true, scale: .8, bump: .22, rough: .38, clearcoat: .5, clearcoatRoughness: .22 })); M.cloth = F(surf('fabric', { vc: true, scale: 2.4, bump: .8, rough: .94, side: THREE.DoubleSide })); M.wall = F(surf('plaster', { vc: true, scale: .55, bump: .14, rough: .88, rv: .1 })); M.stone = F(surf('concrete', { vc: true, scale: .8, bump: .35, rough: .85 })); M.tile = F(surf('tile', { vc: true, scale: .9, bump: .5, rough: .3, clearcoat: .5, clearcoatRoughness: .2 })); M.leaf = F(surf('leaf', { vc: true, scale: 1.5, bump: .7, rough: .7, side: THREE.DoubleSide })); M.roof = F(surf('roof', { vc: true, scale: .55, bump: 1.1, rough: .6 })); M.rug = F(surf('knit', { vc: true, scale: 1.6, bump: 1.1, rough: .96 })); M.grass = F(surf('grass', { vc: true, scale: .5, bump: 1, rough: .95, world: true }));
  M.futon = F(surf('fabric', { color: 0x7f8ee0, scale: 2.4, bump: .8, rough: .94, side: THREE.DoubleSide }));
  M.glass = P({ roughness: .03, transparent: true, opacity: .16, clearcoat: 1, clearcoatRoughness: .02, envMapIntensity: 1.4, depthWrite: false, side: THREE.DoubleSide }); M.glow = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }); return M;
}
// ───── 炎と煙の立体の絵 ─────
const COM = `precision highp sampler3D;uniform sampler3D tN;uniform sampler2D tZ;uniform vec2 nf;uniform vec3 cp;uniform mat4 iv;uniform float t,jt;uniform vec3 B0,B1;varying vec2 vUv;
float lz(float z){z=z*2.-1.;return 2.*nf.x*nf.y/(nf.y+nf.x-z*(nf.y-nf.x));}
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
bool ray(out vec3 rd,out float t0,out float t1){vec4 f=iv*vec4(vUv*2.-1.,1.,1.);rd=f.xyz/f.w-cp;float L=length(rd);rd/=L;vec3 d=1./(rd+vec3(1e-6)),a=(B0-cp)*d,b=(B1-cp)*d,lo=min(a,b),hi=max(a,b);t0=max(max(lo.x,lo.y),max(lo.z,.02));t1=min(hi.x,min(hi.y,hi.z));
vec4 q=iv*vec4(vUv*2.-1.,-1.,1.);vec3 n0=q.xyz/q.w-cp;float cz=nf.x/length(n0);float zz=lz(texture2D(tZ,vUv).x)/cz;t1=min(t1,zz);return t1>t0;}`;
const HOUSE = `uniform vec4 zS[4],fA[3],fB[3],fX[3],dJ[3],eX;uniform vec4 fL[3];uniform vec3 fC[3],fDo,amb;uniform float thin,fk;${VIS}
int zone(vec3 p){return p.x>8.4?(p.z>1.?2:-1):p.y>2.5?(p.x>3.6?3:-1):p.x<3.6?0:1;}
// 1つの炎：fA=(場所x,もとの高さ,場所z,半径) fB=(炎の高さ,部屋全体,明るさ,部屋) fX=(部屋の左,右,天井,天井にそって広がる長さ)
float flame(int i,vec3 p){vec4 A=fA[i],B=fB[i],X=fX[i];vec3 q=p-A.xyz;float fr=clamp(.42/A.w,.34,2.6),h=q.y/B.x,sp=1.3+.9*sqrt(B.x);vec3 np=vec3(q.x,q.y*.62-t*sp*fk,q.z)*fr+float(i)*.37;float n=texture(tN,np).r,m=texture(tN,np*2.3+.4).g,o=-1.;
vec2 sw=vec2(texture(tN,vec3(q.y*.35-t*.55*fk,t*.10,.3)*fr).r-.5,texture(tN,vec3(q.y*.33-t*.5*fk,t*.12,.7)*fr).r-.5)*A.w*1.6*clamp(h,0.,1.);
if(q.y>-.12&&h<1.35){float hh=max(h,0.),w=A.w*(1.05-.68*hh)*(.55+.45*smoothstep(-.05,.16,h)),r=length(q.xz+sw)/w;o=1.05-r*r*.95-hh*hh*.72+(n-.5)*(1.1+1.9*hh)+(m-.5)*(.5+.7*hh);o*=smoothstep(-.12,.02,h);}
if(X.w>.02){float c=X.z-p.y,d=length(q.xz);vec3 np2=vec3(p.x*.8,p.y*1.6,p.z*.8)*.55+vec3(-sign(q.x)*t*.42*fk,0.,t*.13);float k=texture(tN,np2).r,k2=texture(tN,np2*2.4).g,th=.42*(1.-d/X.w*.75);o=max(o,(1.-c/max(th,.02))*.7*step(0.,c)*smoothstep(X.w,X.w*.5,d)+(k-.52)*1.7+(k2-.5)*.7-smoothstep(X.w*.6,X.w,d)*.9);}
if(B.y>0.){vec3 np3=vec3(p.x*.42,p.y*.30-t*.95*fk,p.z*.42);float k=texture(tN,np3).r,k2=texture(tN,np3*2.2+.2).g,hy=(p.y-A.y+.3)/2.4;o=max(o,(k-.60+B.y*.16+.05*hy)*2.9+(k2-.5)*1.25-smoothstep(.55,0.,B.y)*1.2);}
return o;}
void med(vec3 p,out float s,out vec3 e,out vec3 li){s=0.;e=vec3(0.);li=vec3(0.);int z=zone(p);if(z<0)return;vec4 Z=zS[z];
float n=texture(tN,p*vec3(.21,.30,.21)+vec3(t*.016,-t*.010,t*.009)).r,n2=texture(tN,p*vec3(.62,.80,.62)+vec3(-t*.02,-t*.05,.3)).g;float y=p.y+(n-.5)*.42+(n2-.5)*.16;
s=Z.y*smoothstep(Z.x-.09,Z.x+.17,y)*(.45+1.1*n2)*(1.-thin*.72);e+=vec3(1.,.17,.015)*Z.z*smoothstep(Z.x-.1,Z.x+.3,y)*(.04+5.*n*n*n2*n2);
for(int i=0;i<3;i++){vec4 D=dJ[i];if(D.x<=0.)continue;float wx=i==0?3.6:8.4,tp=i==2?4.6:2.,zc=i==0?2.1:i==1?2.25:2.15,a=(p.x-wx)*D.y;if(a<-.15||a>1.9)continue;bool up=i!=0&&D.y>0.;float k;if(up){float cx=a-.42-.10*sin(p.y*1.7+t*.6),r=length(vec2(cx,(p.z-zc)*.8)),w=.20+.12*max(0.,p.y-tp);k=a<.42?smoothstep(.20,.0,abs(p.y-(tp-.12+a*a*1.6)))*bx(p.z,zc-.4,zc+.4):0.;k=max(k,smoothstep(w,w*.2,r)*step(tp-.25,p.y));k*=step(tp-.6,p.y);}else k=smoothstep(.22,.02,abs(p.y-(tp-.10+a*.22)))*bx(p.z,zc-.4,zc+.4)*smoothstep(1.6,.3,a);float q=texture(tN,p*vec3(.7,.5,.7)-vec3(up?0.:t*.35*D.y,up?t*.55:0.,0.)).g;s+=k*D.x*(.15+1.6*q*q)*(1.-thin*.5);}
for(int i=0;i<3;i++){if(fB[i].z<=0.||int(fB[i].w+.5)!=z)continue;vec4 A=fA[i];vec3 q=p-A.xyz;float f=flame(i,p);if(f>0.){float x=clamp(f*1.25,0.,1.25);e+=vec3(1.,.125+.36*x*x,.010+.105*x*x*x*x)*x*(.45+1.15*x)*fB[i].z;s+=x*1.35;}
float rr=length(q.xz);s*=mix(1.,.45,smoothstep(A.w*2.4,A.w*1.1,rr)*smoothstep(fB[i].x*1.35,fB[i].x*.8,q.y)*step(-.2,q.y)*step(f,0.));float w=A.w*.55+.06+max(q.y,0.)*.15,pl=exp(-rr*rr/(w*w))*step(0.,q.y);if(q.y>0.&&pl>.01){float v=texture(tN,vec3(q.x,q.y*.6-t*.85*fk,q.z)*.8+.5).g;s+=pl*fX[i].x*(.2+1.8*v*v)*smoothstep(fB[i].x*.35,fB[i].x*.9+.1,q.y)*(1.-thin*.6);}}
if(eX.w>0.){vec3 q=(p-eX.xyz)*vec3(.8,1.1,1.);float v=texture(tN,p*.9+vec3(t*.4,-t*.1,0.)).g,k=smoothstep(1.25,.15,length(q)+(v-.5)*.9);s+=k*eX.w*3.2;li+=vec3(.55,.57,.60)*k*eX.w;}
if(s>.002){li+=amb*(.55+.45*smoothstep(0.,2.6,p.z));for(int i=0;i<3;i++){if(fL[i].w<=0.)continue;vec3 a=fL[i].xyz-p;float d2=dot(a,a),v=fvis(fL[i].xyz,p);li+=fC[i]*fL[i].w*v*.014/(.5+d2)*exp(-sqrt(d2)*min(s,1.2)*.5);}}}
float near(vec3 p){float d=9.;for(int i=0;i<3;i++){if(fB[i].z<=0.)continue;if(fB[i].y>0.||fX[i].w>.4){if(int(fB[i].w+.5)==zone(p))return 0.;}vec3 q=p-fA[i].xyz;q.y-=clamp(q.y,0.,fB[i].x*1.2);d=min(d,length(q)-fA[i].w*1.35);}return d;}
void main(){vec3 rd;float a,b;if(!ray(rd,a,b)){gl_FragColor=vec4(0.);return;}float bd=(b-a)/float(NB),j=fract(ign(gl_FragCoord.xy)+jt),x=a+j*min(bd,.09),Tr=1.,hm=clamp(fA[0].w*.24,.014,.07);bd=clamp(bd,.05,.22);vec3 C=vec3(0.);
for(int i=0;i<STEPS;i++){if(x>=b)break;vec3 p=cp+rd*x;float h=clamp(near(p)*.8,hm,bd);h=min(h,b-x+.001);float s;vec3 e,li;med(p,s,e,li);float k=1.-exp(-s*h);C+=Tr*(k*li+e*h*5.8);Tr*=1.-k;if(Tr<.015)break;x+=h;}
gl_FragColor=vec4(min(C,vec3(18.)),1.-Tr);}`;
// ③の家：煙の下の高さは、どこでも床から同じ（床は階段で下がる）
export const FY = `float fy(float x){return x<4.4?2.6:x<7.4?2.6*(7.4-x)/3.:0.;}`;
const ESC = `uniform float zb,cs,ey;uniform vec4 lp[3];uniform vec3 amb,dl;${FY}
void med(vec3 p,out float s,out vec3 li){float f=fy(p.x),n=texture(tN,p*vec3(.20,.34,.26)+vec3(t*.020,-t*.008,t*.01)).r,n2=texture(tN,p*vec3(.62,.8,.62)+vec3(-t*.03,-t*.03,.3)).g,y=p.y-f+(n-.5)*.24+(n2-.5)*.10;s=cs*smoothstep(zb-.05,zb+.09,y)*mix(.55+.9*n2,1.,ey*.6)*step(p.y-f,2.4);li=amb;for(int i=0;i<3;i++){vec3 a=lp[i].xyz-p;float d2=dot(a,a);li+=vec3(1.,.86,.64)*lp[i].w*.10/(.10+d2)*exp(-sqrt(d2)*cs*.8);}vec3 a=vec3(11.6,1.1,.7)-p;li+=dl*.05/(.4+dot(a,a));}
void main(){vec3 rd;float a,b;if(!ray(rd,a,b)){gl_FragColor=vec4(0.);return;}float j=fract(ign(gl_FragCoord.xy)+jt),Tr=1.,pr=a,L=b-a;vec3 C=vec3(0.);for(int i=0;i<STEPS;i++){float u=(float(i)+1.)/float(STEPS),x1=a+L*mix(u,u*u,ey),h=x1-pr;vec3 p=cp+rd*(pr+h*j);float s;vec3 li;med(p,s,li);float k=1.-exp(-s*h);C+=Tr*k*li;Tr*=1.-k;pr=x1;if(Tr<.012)break;}
gl_FragColor=vec4(C,1.-Tr);}`;
export class Volume {
  constructor(c, scene, kind, box, u) {
    this.c = c; this.scene = scene; this.kind = kind; this.on = true; Volume.N ||= noise3(); this.ok = c.r.capabilities.isWebGL2;
    this.U = { tN: { value: Volume.N }, tZ: { value: null }, nf: { value: new THREE.Vector2() }, cp: { value: V3() }, iv: { value: new THREE.Matrix4() }, t: T.t, jt: { value: 0 }, B0: { value: V3(...box[0]) }, B1: { value: V3(...box[1]) }, ...u };
    this.sm = new THREE.MeshBasicMaterial({ colorWrite: false, side: THREE.DoubleSide }); this.mk(c.q);
    this.cm = new THREE.ShaderMaterial({ uniforms: { tS: { value: null }, px: { value: new THREE.Vector2() } }, vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: 'uniform sampler2D tS;uniform vec2 px;varying vec2 vUv;void main(){vec4 s=texture2D(tS,vUv)*.36;s+=(texture2D(tS,vUv+px*vec2(.75,.25))+texture2D(tS,vUv+px*vec2(-.25,.75))+texture2D(tS,vUv+px*vec2(-.75,-.25))+texture2D(tS,vUv+px*vec2(.25,-.75)))*.16;gl_FragColor=s;}', transparent: true, depthTest: false, depthWrite: false, toneMapped: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute([-1, -1, 0, 3, -1, 0, -1, 3, 0], 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute([0, 0, 2, 0, 0, 2], 2)); const q = this.q = new THREE.Mesh(g, this.cm); q.frustumCulled = false; q.renderOrder = 60; q.layers.set(1); q.castShadow = q.receiveShadow = false; scene.add(q); (c.pre ||= []).push((r, cam) => this.draw(r, cam));
  }
  mk(q) { this.lv = q; const s = [18, 26, 40, 56][q], n = [10, 16, 24, 32][q]; this.m?.dispose(); this.m = new THREE.ShaderMaterial({ uniforms: this.U, vertexShader: 'varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}', fragmentShader: `#define STEPS ${s + (this.kind === 'house' ? 14 : -6)}\n#define NB ${n}\n${COM}\n${this.kind === 'house' ? HOUSE : ESC}`, depthTest: false, depthWrite: false, toneMapped: false }); }
  size() { const c = this.c, k = [.34, .42, .5, .56][c.q], w = Math.max(2, Math.round(c.w * k)), h = Math.max(2, Math.round(c.h * k)); if (this.w === w && this.h === h) return; this.w = w; this.h = h; this.dp?.depthTexture?.dispose(); this.dp?.dispose(); this.rt?.dispose(); this.dp = new THREE.WebGLRenderTarget(w, h, { depthBuffer: true, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); this.dp.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType); this.rt = new THREE.WebGLRenderTarget(w, h, { type: c.half ? THREE.HalfFloatType : THREE.UnsignedByteType, depthBuffer: false }); this.cm.uniforms.tS.value = this.rt.texture; this.cm.uniforms.px.value.set(1 / w, 1 / h); this.U.tZ.value = this.dp.depthTexture; }
  draw(r, cam) {
    const c = this.c; if (c.scene !== this.scene) return; cam.layers.enable(1); this.q.visible = this.ok && this.on; if (!this.q.visible) return; if (this.lv !== c.q) this.mk(c.q); this.size(); const U = this.U, s = this.scene, au = r.shadowMap.autoUpdate, bg = s.background; cam.updateMatrixWorld(); U.cp.value.setFromMatrixPosition(cam.matrixWorld); U.iv.value.copy(cam.projectionMatrix).invert().premultiply(cam.matrixWorld); U.nf.value.set(cam.near, cam.far); U.jt.value = c.q >= 2 ? (this.k = ((this.k || 0) + .6180339) % 1) * .35 : 0;
    r.shadowMap.autoUpdate = false; s.overrideMaterial = this.sm; cam.layers.set(0); r.setRenderTarget(this.dp); r.clear(); r.render(s, cam); s.overrideMaterial = null; cam.layers.set(0); cam.layers.enable(1); s.background = bg; r.shadowMap.autoUpdate = au; pass(r, this.m, this.rt);
  }
}
// ───── 火の粉 ─────
export class Sparks { constructor(B) { this.B = B; this.L = []; this.r = rng(3); } add(x, y, z, n, v = 1, box) { for (let i = 0; i < n && this.L.length < 130; i++) this.L.push({ x, y, z, u: (this.r() - .5) * 1.6 * v, v: (.8 + this.r() * 2.2) * v, w: (this.r() - .5) * 1.4 * v, a: 0, l: .7 + this.r() * .9, box }); } step(dt, t) { this.L = this.L.filter(p => { p.a += dt; p.x += p.u * dt + Math.sin(t * 7 + p.l * 40) * .3 * dt; p.y += p.v * dt; p.z += p.w * dt; p.v -= .9 * dt; const b = p.box; if (b) { if (p.y > b[3] - .05) { p.y = b[3] - .05; p.v = 0; } p.x = clamp(p.x, b[0] + .06, b[1] - .06); p.z = clamp(p.z, b[4] + .06, 2.9); } const k = 1 - p.a / p.l; if (k <= 0) return false; this.B.add(p.x, p.y, p.z, .012 + .016 * k, 5 * k, 1.9 * k, .35 * k, 1); return true; }); } }
export { lerp };
