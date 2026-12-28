// バーベルの3D：小さな会員たち（2026-12-27 担当B）
// 1つの形を、骨の位置を書いた絵（uBn）で動かす。人ごとの色・顔・すがた（通っている／遠のいた／幽霊／消える）は uCo に書く。だから何十人いても、描く回数は少ない
import { THREE, Geo, sin, cos, PI, TAU, min, max, abs, hypot, atan2, smooth, clamp, ns } from './bar3d-geo.js';
import { LIT, LIB, u } from './bar3d-core.js';
import { SKY_BAR } from './bar3d-tex.js';
import { DIRL, LIME, F_SH } from './bar3d-gl.js';
export const BN = 13, CW = 9, UA = .225, FA = .25, TH = .25, SN = .235;
// 色の場所：0 はだ 1 上着 2 ズボン 3 くつ 4 かみ 5 ひざから下 6 うで 7 白（底・くつ下） 8 会員カード 9 はちまき・タオル
const S = { skin: 0, top: 1, pan: 2, shoe: 3, hair: 4, low: 5, arm: 6, white: 7, card: 8, band: 9 };
const SHX = .150, SHY = .925, HX = .078;
/* ── 形（うでを横にひろげた立ちすがた） ── */
function body(lod) {
  const g = new Geo(3000); g.lo = lod ? .52 : 1; const w = (b, c = 0, k = 0) => { g.wb = [b, c, k]; }; const V = g.v.bind(g); g.wb = [0, 0, 0]; let wf = null; g.v = (x, y, z, a, b, c, uu, vv) => { const i = V(x, y, z, a, b, c, uu, vv), q = wf ? wf(x, y, z) : g.wb, k = i * 4; g.G[k] = q[0]; g.G[k + 1] = q[1]; g.G[k + 2] = clamp(q[2]) * 255; g.G[k + 3] = g.fl || 0; return i; }; const m = (s, c = 0xffffff, r = .8) => g.m(s, c, { r, b: 0 }), part = (f, fn) => { wf = f; fn(); wf = null; };
  // 頭（あごをすこし細く）・耳・首
  m(S.skin); w(2); g.fl = 1; g.sph(0, 1.205, .012, .198, .212, .203, lod > 1 ? 14 : lod ? 17 : 20, lod > 1 ? 9 : lod ? 12 : 14, 0, PI, (x, y, z) => 1 - .10 * smooth(-.15, -1, y) * (.6 + .4 * abs(x)) + .025 * smooth(.1, -.5, y) * smooth(.2, .9, z)); g.fl = 0; if (!lod) for (const s of [-1, 1]) g.sph(s * .197, 1.185, -.005, .024, .045, .034, 7, 5); part((x, y) => [1, 2, smooth(.95, 1.05, y)], () => g.lat(0, .93, 0, [[.066, 0], [.058, .05], [.060, .12]], lod ? 14 : 10));
  // 上着：すそ→胸→肩
  part((x, y) => { const k = smooth(.57, .72, y); return [0, 1, k]; }, () => { m(S.top); g.loft([[0, .485, 0, .152, 0, 0, 0, 0, .112, 2.3], [0, .515, 0, .150, 0, 0, 0, 0, .112, 2.3], [0, .62, .004, .138, 0, 0, 0, 0, .104, 2.3], [0, .74, .008, .152, 0, 0, 0, 0, .112, 2.4], [0, .86, .004, .164, 0, 0, 0, 0, .112, 2.5], [0, .935, -.004, .138, 0, 0, 0, 0, .092, 2.3], [0, .972, -.006, .078, 0, 0, 0, 0, .072, 2.1], [0, .978, -.006, .060, 0, 0, 0, 0, .058, 2.0]].filter((_, i) => !lod || ![1, 7].includes(i)), lod > 1 ? 12 : 16, { cap: 1 }); });
  // うで（左右）：そで・ひじから先・手
  for (const s of [1, -1]) {
    const A = s > 0 ? 3 : 5, B = A + 1; part(x => { x = abs(x); return x < SHX + .06 ? [1, A, smooth(SHX - .075, SHX + .05, x)] : [A, B, smooth(.375 - .045, .375 + .045, x)]; }, () => { m(S.top); g.tub([[s * .085, .915, 0], [s * .16, .922, 0], [s * .24, .925, 0], [s * .335, .925, 0]], k => k < .3 ? .062 : .060 - .003 * k, lod > 1 ? 3 : lod ? 4 : 6, lod > 1 ? 9 : lod ? 12 : 9); m(S.arm); g.tub([[s * .30, .925, 0], [s * .40, .925, 0], [s * .50, .925, 0], [s * .59, .925, 0]], k => .043 - .011 * k, lod > 1 ? 2 : lod ? 4 : 6, lod > 1 ? 9 : lod ? 12 : 8); });
    w(B); m(S.skin); g.sup(s * .625, .925, .004, .046, .040, .040, 2.6, lod > 1 ? 8 : lod ? 12 : 10, lod > 1 ? 5 : lod ? 8 : 7); if (!lod) g.sph(s * .608, .917, .038, .020, .017, .026, 7, 5);
  }
  // こし・足
  part((x, y) => [0, 1, 0], () => { m(S.pan); g.loft([[0, .462, 0, .126, 0, 0, 0, 0, .100, 2.3], [0, .52, 0, .140, 0, 0, 0, 0, .106, 2.3], [0, .60, 0, .132, 0, 0, 0, 0, .098, 2.3]], lod > 1 ? 10 : 14, { cap: 1 }); });
  for (const s of [1, -1]) {
    const A = s > 0 ? 7 : 10, B = A + 1, C = A + 2, X = s * HX; part((x, y) => y > .40 ? [0, A, smooth(.56, .47, y)] : [A, B, smooth(.345, .255, y)], () => { m(S.pan); g.tub([[X, .53, 0], [X, .46, 0], [X, .38, .002], [X, .305, .002]], k => .083 - .014 * k, lod > 1 ? 3 : lod ? 4 : 6, lod > 1 ? 9 : lod ? 13 : 10); m(S.low); g.tub([[X, .345, .002], [X, .27, .002], [X, .20, -.006], [X, .125, -.004], [X, .062, 0]], k => .056 - .008 * k + .008 * sin(k * PI) * .8, lod > 1 ? 4 : lod ? 4 : 8, lod > 1 ? 9 : lod ? 12 : 9); });
    w(C); m(S.shoe); g.pad(X, .018, .034, .092, .078, .196, .036, lod ? 1 : 2, (x, y, z) => [x * (1 - .18 * max(0, z) / .1), y - max(0, z) * .16 * (y > 0 ? 1 : 0), z]); if (lod < 2) { m(S.white); g.pad(X, 0, .034, .100, .024, .206, .010, 1); }
  }
  if (lod === 1) { hairOn(g, 0, w); w(1); m(S.card); g.pad(.0, .665, .125, .118, .078, .010, .004, 1); m(S.band); g.tub([[-.052, .965, .02], [-.045, .86, .112], [-.012, .745, .130]], .0055, 4, 8, { straight: true }); g.tub([[.052, .965, .02], [.045, .86, .112], [.012, .745, .130]], .0055, 4, 8, { straight: true }); }
  delete g.v; return g.build();
}
// かみ：頭より少し大きい球。生えぎわより下は、頭の中にかくす
const HS = [
  { f: .40, s: .02, b: -.42, r: 1.075, t: .05, z: 5 }, { f: .34, s: -.72, b: -.80, r: 1.13, t: .02, z: 3 }, { f: .46, s: -.02, b: -.30, r: 1.07, t: .015, z: 2, tail: 1 }, { f: .48, s: .0, b: -.28, r: 1.07, t: .015, z: 2, bun: 1 }, { f: .66, s: -.04, b: -.40, r: 1.045, t: .02, z: 4 }, { f: .30, s: -.30, b: -.55, r: 1.20, t: .11, z: 9 }];
export const NH = HS.length;
function hairOn(g, k, w) {
  const h = HS[k]; w(2); g.m(S.hair, 0xffffff, { r: .55, b: 0 }); g.fl = 0; g.sph(0, 1.212, .006, .203, .214, .207, 24, 15, 0, PI, (x, y, z) => { const a = abs(atan2(x, z)) / PI, ln = a < .5 ? h.f + (h.s - h.f) * smooth(.18, .5, a) : h.s + (h.b - h.s) * smooth(.5, .85, a), zg = .07 * sin(atan2(x, z) * 13 + 1) * (a < .4 ? 1 : .3), e = smooth(ln - .07 + zg, ln + .05 + zg, y); return (.90 + (h.r - .90) * e) * (1 + h.t * e * (ns(x * h.z + k * 3, y * h.z, z * h.z) * .9 + (y > .6 ? .4 : 0))); });
  if (h.tail) { g.tub([[0, 1.33, -.17], [0, 1.36, -.25], [0, 1.26, -.31], [0, 1.10, -.30], [.01, .98, -.27]], t => .022 + .046 * sin(min(1, t * 1.35 + .08) * PI * .78), 8, 8, { cap: true }); g.m(S.band, 0xffffff, { r: .7, b: 0 }); g.tor(0, 1.345, -.205, .030, .012, 12, 6, 'z'); g.m(S.hair, 0xffffff, { r: .55, b: 0 }); } if (h.bun) { g.sph(0, 1.445, -.075, .078, .072, .078, 12, 9, 0, PI, (x, y, z) => 1 + .06 * sin(atan2(x, z) * 5 + y * 6)); }
}
const hair = k => { const g = new Geo(1600), V = g.v.bind(g); g.v = (x, y, z, a, b, c, p, q) => { const i = V(x, y, z, a, b, c, p, q), j = i * 4; g.G[j] = 2; g.G[j + 1] = 0; g.G[j + 2] = 0; g.G[j + 3] = 0; return i; }; hairOn(g, k, () => { }); if (k === 0) { g.m(S.band, 0xffffff, { r: .8, b: 0 }); g.fl = 0; g.push(0, 1.275, .004, 0, -.10); g.lat(0, 0, 0, [[.206, -.020], [.2135, -.016], [.2135, .016], [.204, .020]], 22, { ang: .9, sz: 1.03 }); g.pop(); } delete g.v; return g.build(); };
/* ── 材質 ── */
const V_M = `in vec3 position;in vec4 aN,aC,aI;in float iR;uniform mat4 viewMatrix,projectionMatrix;uniform highp sampler2D uBn,uCo;
vec3 tp(int b,int r,vec3 p){vec4 a=texelFetch(uBn,ivec2(b*3,r),0),c=texelFetch(uBn,ivec2(b*3+1,r),0),d=texelFetch(uBn,ivec2(b*3+2,r),0);return vec3(dot(a.xyz,p)+a.w,dot(c.xyz,p)+c.w,dot(d.xyz,p)+d.w);}
vec3 tn(int b,int r,vec3 p){vec4 a=texelFetch(uBn,ivec2(b*3,r),0),c=texelFetch(uBn,ivec2(b*3+1,r),0),d=texelFetch(uBn,ivec2(b*3+2,r),0);return vec3(dot(a.xyz,p),dot(c.xyz,p),dot(d.xyz,p));}
#define CO(k) texelFetch(uCo,ivec2(k,r),0)
`;
const V_MEN = LIB + V_M + `out vec3 vP,vN,vR;out vec4 vF;flat out ivec4 vS;
void main(){int r=int(iR+.5),sl=int(aC.a*255.+.5),a=int(aI.x*255.+.5),b=int(aI.y*255.+.5);vec4 st=CO(6);
#ifdef GHO
 if(st.z>.985){gl_Position=vec4(3.,3.,3.,1.);return;}
#else
 if(sl==8||(sl==9&&LODG>0)||(sl==9&&CO(8).z<.5)){gl_Position=vec4(3.,3.,3.,1.);return;}
#endif
 vec3 p=position,n=aN.xyz;float ft=CO(5).w;float in1=sl==1?.030*ft:sl==2?.018*ft:sl==5?.013*CO(2).w+.008*ft:sl==6?.016*CO(3).w+.004*ft:0.;p+=n*in1;float w=aI.z;vec3 q=tp(a,r,p),m=tn(a,r,n);if(w>.003){q=mix(q,tp(b,r,p),w);m=mix(m,tn(b,r,n),w);}
 vP=q;vN=m;vR=position;vF=vec4((position.x)/.182,(position.y-1.188)/.182,aI.w*255.,position.z);vS=ivec4(r,sl,a,0);gl_Position=projectionMatrix*(viewMatrix*vec4(q,1.));}`;
const F_MEN = LIT + `
#define TN(q,l) texture(uNr,vec3(q,l))
` + SKY_BAR + DIRL + `in vec3 vP,vN,vR;in vec4 vF;flat in ivec4 vS;uniform highp sampler2D uCo;uniform sampler2D uFx;uniform vec4 uSe;
#define CO(k) texelFetch(uCo,ivec2(k,r),0)
vec4 face(int c){vec2 q=vec2(vF.x,-vF.y)*.5+.5;return texture(uFx,(vec2(float(c%4),float(c/4))+clamp(q,.01,.99))*.25);}
void main(){int r=vS.x,sl=vS.y;vec4 st=CO(6),mi=CO(8);vec3 N=normalize(vN),V=normalize(uCam-vP);vec4 c0=CO(0),c1=CO(1);vec3 al=sl==0?c0.rgb:sl==1?c1.rgb:sl==2?CO(2).rgb:sl==3?CO(3).rgb:sl==4?CO(4).rgb:sl==5?CO(5).rgb:sl==6?CO(7).rgb:sl==9?vec3(.93,.94,.92):vec3(.86,.87,.88);
 float wr=sl==0?.30:.16,ro=sl==0?.52:sl==4?.46:sl==3?.45:.86,ao=1.;
 if(sl==1){int pt=int(c1.w+.5);float y=vR.y,x=abs(vR.x);vec3 b2=lum(al)>.35?vec3(.05,.06,.07):vec3(.86,.88,.86);float k=0.;if(pt==1)k=step(.55,fract(y*15.))*step(x,.17);else if(pt==2)k=smoothstep(.128,.133,x)*step(x,.17)*step(y,.90);else if(pt==3)k=smoothstep(.862,.868,y)*step(x,.36);else if(pt==4)k=smoothstep(.040,.036,length(vec2(vR.x,y-.80)))*step(0.,vR.z);else if(pt==5)k=smoothstep(.012,.008,abs(x-.0))*step(0.,vR.z);al=mix(al,b2,k*.92);
  float fo=n2(vec2(vR.x*22.+float(r),y*15.))*.6+n2(vec2(vR.x*9.,y*34.+float(r)))*.4;ao*=.80+.28*fo;N=normalize(N+(fo-.5)*vec3(.22,.12,.0));}
 if(sl==2||sl==5){float fo=n2(vec2(vR.x*18.+float(r),vR.y*26.));ao*=.84+.22*fo;if(sl==2)ao*=mix(.72,1.,smoothstep(.0,.05,abs(vR.x)+max(0.,vR.y-.5)*.6));}
 if(sl==4){float s=n2(vec2(atan(vR.x,vR.z)*16.,vR.y*7.+float(r)));al*=.72+.56*s;N=normalize(N+(s-.5)*.35);}
 if(sl==0&&vF.z>.5&&vF.w>.02&&max(abs(vF.x),abs(vF.y))<1.){vec4 f=face(int(c0.w+.5)),g=mi.w>.5?face(12):vec4(0.);float fr=smoothstep(.02,.09,vF.w);al=mix(al,al*vec3(1.02,.62,.55)+vec3(.10,.0,.0),f.g*.62*fr);al=mix(al,vec3(.040,.022,.018),max(f.r,g.r)*fr);al=mix(al,vec3(.95),max(f.b,g.b*.9)*fr);ro=mix(ro,.22,f.r*fr);}
 if(sl==0){float un=smoothstep(1.06,.98,vR.y)*step(abs(vR.x),.13);ao*=mix(1.,.55,un);}
 // 遠のいた人：あざやかさ4割・少し青白い
 al=mix(al,vec3(lum(al))*vec3(.90,1.0,1.10)*.92+.02,st.x);
 float h=vP.y-mi.x,cr=mix(.34,1.,smoothstep(.10,.98,h));ao*=mix(cr,1.,mi.y)*sao(vP);float sh=shadow(vP,N);vec3 f0=vec3(sl==4?.055:.04),D,S;dirs(vP,N,V,f0,ro,wr,sh,mix(.25,1.,smoothstep(.2,1.,h)),D,S);vec4 e=envR(N,1.);D+=(uG[0]*e.r*1.15+uG[1]*sat(.55-.55*N.y)*.20*spot(vP)+uG[2]*e.b*.25+uG[3]*e.a*.3)*ao;if(sl==0)D*=vec3(1.07,.985,.93);float nv=max(dot(N,V),.02);
 S+=grp(envR(reflect(-V,N),ro)*vec4(1.,.25+.6*sh,1.,1.))*spe(f0,ro,nv)*ao;if(sl==1||sl==2)D+=pow(1.-nv,3.)*(uG[0]*.35+uKc*.05*sh)*ao;
 vec3 c=al*D+S;c=mix(c,vec3(.42,.95,.86)*1.4,st.w);oC=fin(c*mix(1.,.62,uSe.x),1.);}`;
// 幽霊：すきとおって、うっすら光る。足もとは消えている。床や鏡にはうつらない
const F_GHO = LIT + SKY_BAR + DIRL + `in vec3 vP,vN,vR;in vec4 vF;flat in ivec4 vS;uniform highp sampler2D uCo;uniform sampler2D uFx;uniform vec4 uSe;
#define CO(k) texelFetch(uCo,ivec2(k,r),0)
vec4 face(int c){vec2 q=vec2(vF.x,-vF.y)*.5+.5;return texture(uFx,(vec2(float(c%4),float(c/4))+clamp(q,.01,.99))*.25);}
void main(){
#ifndef LITE
 if(hid())discard;
#endif
#ifdef PRE1
 int r=vS.x;vec4 st=CO(6);if(vR.y<.20)discard;if(st.z>.001&&n2(vR.xy*15.+vR.z*9.+float(r))<st.z*1.15-.05)discard;oC=vec4(0.);
#else
 int r=vS.x,sl=vS.y;vec4 st=CO(6),c0=CO(0);vec3 N=normalize(vN),V=normalize(uCam-vP);float nv=sat(dot(N,V)),fr=pow(1.-nv,1.7);vec3 g=vec3(.52,.90,.83);float up=smoothstep(.12,.52,vR.y);
 float sh=.5+.5*dot(N,uKd);vec3 tint=sl==1?mix(g*.92,CO(1).rgb,.26):sl==4?mix(vec3(.16,.44,.44),CO(4).rgb,.10):sl==2?vec3(.24,.56,.55):g*1.06;vec3 c=tint*(.36+.50*sh)+g*fr*.80;float a=(.66+.32*fr)*up;
 if(sl==8){c=vec3(.88,1.,.92)*.95;a=.92;vec2 q=vec2(vR.x/.059,(vR.y-.704)/.039);c=mix(c,vec3(.10,.30,.30),smoothstep(.34,.28,length((q-vec2(-.52,.05))*vec2(1.5,1.)))*.75+step(abs(q.y-.25),.10)*step(abs(q.x-.30),.42)*.7+step(abs(q.y+.25),.08)*step(abs(q.x-.22),.34)*.6);}
 if(sl==9){a*=.6;}
 if(sl==0&&vF.z>.5&&vF.w>.02&&max(abs(vF.x),abs(vF.y))<1.){vec4 f=face(int(c0.w+.5));float k=smoothstep(.02,.09,vF.w);c=mix(c,vec3(1.,.55,.60)*.85,f.g*.45*k);c=mix(c,vec3(.03,.13,.15),f.r*.92*k);a=mix(a,.95,f.r*k);c=mix(c,vec3(1.),f.b*k);}
 a=mix(a,1.,st.w*.5);c+=g*st.w*1.8;if(st.z>.001){float q=n2(vR.xy*15.+vR.z*9.+float(r));c+=vec3(.7,1.,.75)*smoothstep(.16,.0,q-(st.z*1.15-.05))*2.2;a*=1.-st.z*.5;}
 a*=smoothstep(.02,.26,nv+(sl==8?1.:0.));oC=vec4(fin(c*mix(1.,.6,uSe.x),1.).rgb*a,a);
#endif
}`;
const V_MSH = V_M + `void main(){int r=int(iR+.5),sl=int(aC.a*255.+.5),a=int(aI.x*255.+.5),b=int(aI.y*255.+.5);if(sl>7){gl_Position=vec4(3.);gl_Position.w=1.;return;}vec3 p=position-aN.xyz*(sl==0||sl==6?.008:.020);vec3 q=tp(a,r,p);if(aI.z>.003)q=mix(q,tp(b,r,p),aI.z);gl_Position=projectionMatrix*(viewMatrix*vec4(q,1.));}`;
/* ── 小さな計算 ── */
const R3 = () => new Float32Array(9), rx = (o, a) => { const c = cos(a), s = sin(a); o[0] = 1; o[1] = 0; o[2] = 0; o[3] = 0; o[4] = c; o[5] = -s; o[6] = 0; o[7] = s; o[8] = c; return o; }, mul = (o, a, b) => { for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) o[i * 3 + j] = a[i * 3] * b[j] + a[i * 3 + 1] * b[3 + j] + a[i * 3 + 2] * b[6 + j]; return o; }, ap = (o, m, x, y, z) => { o[0] = m[0] * x + m[1] * y + m[2] * z; o[1] = m[3] * x + m[4] * y + m[5] * z; o[2] = m[6] * x + m[7] * y + m[8] * z; return o; };
// a を b へ、いちばん短く回す
const arc = (o, a, b) => { const vx = a[1] * b[2] - a[2] * b[1], vy = a[2] * b[0] - a[0] * b[2], vz = a[0] * b[1] - a[1] * b[0], c = max(-.9995, a[0] * b[0] + a[1] * b[1] + a[2] * b[2]), k = 1 / (1 + c); o[0] = c + vx * vx * k; o[1] = vx * vy * k - vz; o[2] = vx * vz * k + vy; o[3] = vy * vx * k + vz; o[4] = c + vy * vy * k; o[5] = vy * vz * k - vx; o[6] = vz * vx * k - vy; o[7] = vz * vy * k + vx; o[8] = c + vz * vz * k; return o; };
const E = [0, 0, 0], D1 = [0, 0, 0], D2 = [0, 0, 0], A0 = [0, 0, 0], ik = (s, t, a, b, px, py, pz) => { let x = t[0] - s[0], y = t[1] - s[1], z = t[2] - s[2]; const L = hypot(x, y, z) || 1e-5, l = clamp(L, abs(a - b) * 1.05 + .01, (a + b) * .9985); x /= L; y /= L; z /= L; const q = px * x + py * y + pz * z; px -= q * x; py -= q * y; pz -= q * z; const m = hypot(px, py, pz) || 1; px /= m; py /= m; pz /= m; const c = clamp((a * a + l * l - b * b) / (2 * a * l), -1, 1), n = Math.sqrt(1 - c * c); D1[0] = x * c + px * n; D1[1] = y * c + py * n; D1[2] = z * c + pz * n; E[0] = s[0] + D1[0] * a; E[1] = s[1] + D1[1] * a; E[2] = s[2] + D1[2] * a; D2[0] = s[0] + x * l - E[0]; D2[1] = s[1] + y * l - E[1]; D2[2] = s[2] + z * l - E[2]; const e = hypot(D2[0], D2[1], D2[2]) || 1; D2[0] /= e; D2[1] /= e; D2[2] /= e; };
const Rp = R3(), Rc = R3(), Rh = R3(), Q = R3(), Q2 = R3(), Ra = R3(), Rb = R3(), RI = rx(R3(), 0), v3 = [0, 0, 0], sj = [0, 0, 0], hj = [0, 0, 0], tg = [0, 0, 0];
const Rs = R3(), str = (m, k) => { if (k === 1) return m; Rs.set(m); Rs[0] *= k; Rs[3] *= k; Rs[6] *= k; return Rs; };
export class Men {
  constructor(v, N) {
    const T = THREE; this.v = v; this.N = N; this.B = new Float32Array(BN * 3 * 4 * N); this.C = new Float32Array(CW * 4 * N); const dt = (a, w) => { const t = new T.DataTexture(a, w, N, T.RGBAFormat, T.FloatType); t.minFilter = t.magFilter = T.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; return t; }; this.tB = dt(this.B, BN * 3); this.tC = dt(this.C, CW); this.U = { uBn: u(this.tB), uCo: u(this.tC), uFx: u(null) }; this.ms = [];
  }
  *build() { const L = this.v.lite; this.g0 = body(L ? 1 : 0); yield 1; this.g1 = body(1); yield 1; this.g2 = body(2); yield 1; this.gh = []; for (let k = 0; k < NH; k++) { this.gh.push(hair(k)); yield 1; } }
  mats(U) { const v = this.v, A = { ...U, ...this.U }, T = THREE, D = { LODG: 0 }; const M = this.M = { men: v.mat(V_MEN, F_MEN, A, { defines: D }), men1: v.mat(V_MEN, F_MEN, A, { defines: { LODG: 1 } }), menR: v.mat(V_MEN, F_MEN, A, { defines: { LODG: 1, MIR: 1 } }), gho0: v.mat(V_MEN, F_GHO, A, { defines: { LODG: 1, GHO: 1, PRE1: 1 }, blending: T.CustomBlending, blendSrc: T.ZeroFactor, blendDst: T.OneFactor, transparent: true, depthWrite: true, depthTest: true }), gho: v.mat(V_MEN, F_GHO, A, { defines: { LODG: 1, GHO: 1 }, transparent: true, depthWrite: false, depthTest: true, depthFunc: T.LessEqualDepth, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor }), msh: v.mat(V_MSH, F_SH, A, { blending: T.NoBlending, side: T.DoubleSide }) }; return M; }
  // 同じ形を、L に書いた番号の人だけ描く
  inst(g, m, cap = this.N) { const T = THREE, h = new T.InstancedBufferGeometry(); for (const k in g.attributes) h.setAttribute(k, g.attributes[k]); h.setIndex(g.index); const a = new T.InstancedBufferAttribute(new Float32Array(cap), 1); a.setUsage(T.DynamicDrawUsage); h.setAttribute('iR', a); h.instanceCount = 0; h.boundingSphere = new T.Sphere(new T.Vector3(), 1e4); const o = new T.Mesh(h, m); o.frustumCulled = false; o.matrixAutoUpdate = false; this.ms.push(o); return o; }
  put(o, L) { const a = o.geometry.attributes.iR; for (let i = 0; i < L.length; i++) a.array[i] = L[i]; a.needsUpdate = true; o.geometry.instanceCount = L.length; o.visible = L.length > 0; }
  col(i, k, r, g, b, a) { const j = (i * CW + k) * 4, C = this.C; if (r !== null) { C[j] = r; C[j + 1] = g; C[j + 2] = b; } if (a !== undefined) C[j + 3] = a; this.cd = 1; }
  flush() { this.tB.needsUpdate = true; if (this.cd) { this.tC.needsUpdate = true; this.cd = 0; } }
  _b(i, b, R, J, x, y, z, w) {   // 骨 b：もとの関節 J(x0,y0,z0) が、いま (x,y,z) にあって、向きが R
    const o = (i * BN * 3 + b * 3) * 4, B = this.B, s = w.s, c = w.c, n = w.n, tx = x - (R[0] * J[0] + R[1] * J[1] + R[2] * J[2]), ty = y - (R[3] * J[0] + R[4] * J[1] + R[5] * J[2]), tz = z - (R[6] * J[0] + R[7] * J[1] + R[8] * J[2]);
    for (let k = 0; k < 3; k++) { const X = R[k], Y = R[3 + k], Z = R[6 + k]; B[o + k] = (c * X + n * Z) * s; B[o + 4 + k] = Y * s; B[o + 8 + k] = (-n * X + c * Z) * s; } B[o + 3] = (c * tx + n * tz) * s + w.x; B[o + 7] = ty * s + w.y; B[o + 11] = (-n * tx + c * tz) * s + w.z;
  }
  /* 1人のすがた。w＝{x,y,z 足もと, yaw, s 大きさ, py こしの高さ, pz こしの前後, px, lean 前かがみ, tw ねじり, hp うなずき, hy 首, hz かしげ, L,R 手の行き先（世界）, ep ひじの向き[x,y,z], f 足のひらき, fz 左右の足の前後[左,右], fl 足の上がり[左,右], kn ひざのひらき} */
  pose(i, w) {
    w.c = cos(w.yaw || 0); w.n = sin(w.yaw || 0); const px = w.px || 0, py = w.py, pz = w.pz || 0; rx(Rp, w.lean * .62); rx(Rc, w.lean); if (w.tw) { const c = cos(w.tw), s = sin(w.tw); Q[0] = c; Q[1] = 0; Q[2] = s; Q[3] = 0; Q[4] = 1; Q[5] = 0; Q[6] = -s; Q[7] = 0; Q[8] = c; mul(Q2, Rc, Q); Rc.set(Q2); }
    this._b(i, 0, Rp, [0, .56, 0], px, py, pz, w); ap(v3, Rp, 0, .14, 0); const cx = px + v3[0], cy = py + v3[1], cz = pz + v3[2]; this._b(i, 1, Rc, [0, .70, 0], cx, cy, cz, w);
    ap(v3, Rc, 0, .285, 0); const hx = cx + v3[0], hy = cy + v3[1], hz = cz + v3[2]; rx(Q, w.hp || 0); { const c = cos(w.hy || 0), s = sin(w.hy || 0), a = w.hz || 0, d = cos(a), e = sin(a); Q2[0] = c * d; Q2[1] = -c * e; Q2[2] = s; Q2[3] = e; Q2[4] = d; Q2[5] = 0; Q2[6] = -s * d; Q2[7] = s * e; Q2[8] = c; mul(Rh, Q2, Q); } this._b(i, 2, Rh, [0, .985, 0], hx, hy, hz, w);
    for (let k = 0; k < 2; k++) {   // うで
      const s = k ? -1 : 1, b = k ? 5 : 3, T = k ? w.R : w.L; ap(sj, Rc, s * SHX, .225 + (w.up || 0) * .03, 0); sj[0] += cx; sj[1] += cy; sj[2] += cz; const X = (T[0] - w.x) / w.s, Y = (T[1] - w.y) / w.s, Z = (T[2] - w.z) / w.s; tg[0] = w.c * X - w.n * Z; tg[1] = Y; tg[2] = w.n * X + w.c * Z; const p = w.ep; const sk = w.sk || 1; ik(sj, tg, UA * sk, FA * sk, s * p[0], p[1], p[2]); ap(A0, Rc, s, 0, 0); arc(Q, A0, D1); mul(Ra, Q, Rc); this._b(i, b, str(Ra, sk), [s * SHX, SHY, 0], sj[0], sj[1], sj[2], w); ap(A0, Ra, s, 0, 0); arc(Q, A0, D2); mul(Rb, Q, Ra); this._b(i, b + 1, str(Rb, sk), [s * .375, SHY, 0], E[0], E[1], E[2], w);
    }
    for (let k = 0; k < 2; k++) {   // 足
      const s = k ? -1 : 1, b = k ? 10 : 7; ap(hj, Rp, s * HX, -.01, 0); hj[0] += px; hj[1] += py; hj[2] += pz; const fl = w.fl ? w.fl[k] : 0, fz = w.fz ? w.fz[k] : 0; tg[0] = s * w.f; tg[1] = .065 + fl; tg[2] = fz; ik(hj, tg, TH, SN, s * (w.kn ?? .35), 0, 1); A0[0] = -Rp[1]; A0[1] = -Rp[4]; A0[2] = -Rp[7]; arc(Q, A0, D1); mul(Ra, Q, Rp); this._b(i, b, Ra, [s * HX, .55, 0], hj[0], hj[1], hj[2], w); A0[0] = -Ra[1]; A0[1] = -Ra[4]; A0[2] = -Ra[7]; arc(Q, A0, D2); mul(Rb, Q, Ra); this._b(i, b + 1, Rb, [s * HX, .30, 0], E[0], E[1], E[2], w); rx(Q, (w.ft ? w.ft[k] : 0)); { const a = s * .22, c = cos(a), n = sin(a); Q2[0] = c; Q2[1] = 0; Q2[2] = n; Q2[3] = 0; Q2[4] = 1; Q2[5] = 0; Q2[6] = -n; Q2[7] = 0; Q2[8] = c; mul(Rh, Q2, Q); } this._b(i, b + 2, Rh, [s * HX, .065, 0], E[0] + D2[0] * SN, E[1] + D2[1] * SN, E[2] + D2[2] * SN, w);
    }
  }
  free() { this.tB.dispose(); this.tC.dispose(); }
}
void RI; void TAU; void LIME; void Rh;
