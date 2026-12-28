// お膳の3D：材質（2026-12-27 担当K）
//  料理と器……先に焼いた光（皿ごとの、やわらかい影・すけて通る光）＋障子や行灯の映りこみ＋ぬれた膜
//  お膳……ろいろ漆。障子の格子と、皿がさかさに映る。季節の蒔絵。皿を下げたあとの、ぬれた輪とくもり
//  畳……い草の目。お膳の影  湯気と、固形燃料の火は、できた絵の上に重ねる
import { THREE, LIT, LIB, u, V3, V4 } from './choba3d-core.js';
import { SKY_ZEN } from './zen3d-tex.js';
export const ND = 20, YT = -.44; // 皿の番号の数, 畳の高さ
const HD = `in vec3 position;in vec4 aN,aC,aM,aI;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;
#define AI (aI*255.)
uniform vec4 uDs[${ND}],uDr[${ND}];uniform float uSea; // uDs: 場所x,y,z, 大きさ(マイナス＝動いている)  uDr: かたむき(前後,左右), 見えている割合, 量
vec2 r2(vec2 p,float a){float c=cos(a),s=sin(a);return vec2(c*p.x-s*p.y,s*p.x+c*p.y);}
bool cut(){float x=AI.z;vec4 R=uDr[int(AI.x+.5)];return R.z<.02||(x>.5&&x<4.5&&abs(x-1.-uSea)>.5)||(x>99.5&&(x-100.)*.01>R.w);}
vec3 plc(vec3 p,inout vec3 n){int k=int(AI.x+.5);vec4 D=uDs[k],R=uDr[k];p*=abs(D.w);p.yz=r2(p.yz,R.x);n.yz=r2(n.yz,R.x);p.xy=r2(p.xy,R.y);n.xy=r2(n.xy,R.y);return p+D.xyz;}
`;
const TX = `
#define TA(q,l) texture(uT,vec3(q,l))
#define TN(q,l) texture(uNr,vec3(q,l))
`;
const OUT = `gl_Position=vec4(3.,3.,3.,1.);return;`;
/* ── 料理と器 ── */
const V_FOOD = LIB + HD + `uniform sampler2D uVL,uVS;uniform sampler2DArray uEnv;uniform vec4 uPal[12];uniform float uFi;out vec3 vP,vN;out vec2 vU;out vec4 vC,vM,vL,vS,vI;out float vB,vA,vF;
void main(){if(cut()){${OUT}}int k=int(AI.x+.5);vec3 n=aN.xyz,p=plc(position,n);vP=p;vN=n;vU=uv;vC=aC;vM=aM;vB=aN.w;vI=AI;vF=uDr[k].z;vA=uDs[k].w<0.?1.:0.;float x=AI.z;if(x>9.5&&x<21.5)vC.rgb*=uPal[int(x-9.5)].rgb;
 vec4 e=textureLod(uEnv,vec3(octE(vec3(0.,1.,0.)),7.),0.);e.a=(k==5||k==11)?uFi:0.;ivec2 q=ivec2(gl_VertexID&511,gl_VertexID>>9);vL=texelFetch(uVL,q,0)*e;vS=texelFetch(uVS,q,0)*e;gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.));}`;
const F_FOOD = LIT + TX + SKY_ZEN + `uniform float uFi;in vec3 vP,vN;in vec2 vU;in vec4 vC,vM,vL,vS,vI;in float vB,vA,vF;
#if !defined(LITE)&&!defined(MIR)
#define HQ
#endif
void main(){
#ifdef FD
 if(vF<.98&&ign(gl_FragCoord.xy+5.588*mod(uFr,64.))>vF)discard;
#endif
 vec3 N=normalize(vN),V=normalize(uCam-vP);float ly=floor(vC.a*255.+.5),e=floor(vI.y+.5);vec4 t=TA(vU,ly),n=TN(vU,ly);vec3 vc=lin(vC.rgb),al=vc*lin(t.rgb*t.rgb);float ro=clamp(n.z*vM.r*2.,.035,1.),me=vM.g,co=vM.b,ss=vM.a;
 vec3 T=N;
#ifdef HQ
 T=nmp(N,vP,vU,(n.xy*2.-1.)*vB*2.);
#endif
 if(e>.5&&e<1.5){vec2 q=vP.xz*3.1+uTm*.05;float a=n2(q),b=n2(q+vec2(.12,0.)),c=n2(q+vec2(0.,.12));T=N=normalize(N+vec3(a-b,0.,a-c)*.085);} // 汁の面：ゆらぎ
 float sh=shadow(vP,N);vec4 L=vL,S=vS;float vis=sat(L.r*3.2),ao=sat(vis*1.1);L.g*=mix(.45,1.,sh);S.g*=mix(.55,1.,sh);
#ifdef HQ
 {vec4 a=envR(T,1.),b=envR(N,1.);L*=mix(vec4(1.),clamp(a/(b+.01),0.,2.2),.9);}
#endif
 float cv=mix(1.,n.w,sat(vB*1.2));vec3 E=grp(L);float ml=lum(E)/max(lum(uG[0]*.32+uG[1]*.6+uG[2]*.4),.01);E*=cv;E*=mix(vec3(1.),pow(al+.02,vec3(.22)),sat(1.-ao)*.8);          // くぼみは、まわりの色をもらう
 vec3 tr=grp(S);vec3 D=al*(1.-me)*(E*(1.-ss*.42)+tr*ss*1.25*mix(vec3(1.),al/max(lum(al),.02),.35));
 float nv=abs(dot(T,V))+1e-3,so=spo(ao,nv,ro)*mix(.6,1.,sh);vec3 f0=mix(vec3(.04),al,me),R=reflect(-V,T);vec3 sp=grp(envR(R,ro))*spe(f0,ro,nv)*so*mix(1.,cv,.7);
#ifdef HQ
 if(co>.01){vec3 M=normalize(mix(N,T,.5));float c1=abs(dot(M,V))+1e-3,rc=.05+.10*(1.-co);vec3 F=spe(vec3(.045),rc,c1);sp=sp*(1.-F*co)+grp(envR(reflect(-V,M),rc))*F*co*spo(ao,c1,rc)*mix(.55,1.,sh);D*=1.-F*co*.8;}   // ぬれた膜
#endif
 vec3 c=D+sp;
#ifdef HQ
 if(e>.5&&e<1.5){SB=1.6;vec3 F=spe(vec3(.05),.05,nv);vec4 k=sky(normalize(R+vec3(0.,1e-3,0.)));k.g*=.55;c=D*mix(.80,1.,smoothstep(.02,.10,ss))+grp(k)*F*mix(.45,1.,ao);}
#endif
 if(e>.5&&e<1.5){vec2 q=vP.xz*13.,i=floor(q),f=fract(q)-.5;vec2 o=(vec2(h2(i+3.),h2(i+9.))-.5)*.6;float r=.10+.26*h2(i+17.),d=length(f-o)/r,k=step(.45,h2(i+31.));k*=smoothstep(.02,.30,ss);c+=(al*E*.22+grp(envR(R,.3))*.02)*k*smoothstep(1.,.80,d)+sp*k*smoothstep(.16,.0,abs(d-.90))*.6;}  // 油のたま
 else if(e>1.5&&e<2.5){vec3 q=refract(-V,T,.68);float c1=abs(dot(T,V));vec3 F=spe(vec3(.045),.05,c1);c=grp(envR(reflect(-V,T),.05))*F*mix(.5,1.,ao)+(grp(envR(q,.10))*.50+grp(envR(-V,.35))*.16)*al*(1.-F)*mix(.35,1.,ao)+al*E*.045+uG[1]*pow(1.-c1,3.)*.30*al;}   // ガラス
 else if(e>5.5&&e<6.5){c=c*.30+vec3(.02,.085,.21)*(.25+.75*uFi);}
 else if(e>4.5&&e<5.5){vec3 q=refract(-V,N,.76);c=D*.35+al*grp(envR(q,.5))*1.15*(.45+.55*vis)+sp+al*pow(1.-abs(dot(N,V)),2.)*tr*.6;}               // すき通る玉
 oC=fin(c,uRQ.w>.5?1.:max(vA,vF<.98?1.:0.));}`;
const V_SHF = HD + `void main(){vec3 n=vec3(0.);vec3 p=plc(position,n);if(cut()||uDr[int(AI.x+.5)].z<.5||AI.w>.5){${OUT}}gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.));}`;
const V_SHZ = `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uZp;void main(){vec3 p=position+uZp.xyz;gl_Position=uZp.w<.5?vec4(3.,3.,3.,1.):projectionMatrix*(viewMatrix*vec4(p,1.));}`;
const F_SH = `out vec4 o;void main(){o=vec4(1.);}`;
/* ── 皿の足もとの暗さ・ぬれた輪 ── */
const FT = `uniform vec4 uDs[${ND}],uDr[${ND}],uFt[${ND}],uRg[${ND}],uRc[${ND}]; // uFt: 丸1四角0, 半分の幅, 奥ゆき, 高さ  uRg: ぬれ, くもり, 乱れの種  uRc: 輪の場所x,z, 半分の幅, 奥ゆき
float sdF(vec2 d,vec4 F,float s){return F.x>.5?length(d)-F.y*s:length(max(abs(d)-(F.yz*s-.06),0.))+min(max(abs(d.x)-F.y*s+.06,abs(d.y)-F.z*s+.06),0.)-.06;}
float foot(vec2 p){float a=1.;for(int i=1;i<int(uSn.z);i++){vec4 R=uDr[i];if(R.z<.02)continue;vec4 D=uDs[i],F=uFt[i];float s=abs(D.w),h=max(D.y,0.),e=max(sdF(p-D.xz,F,s),0.);float k=exp(-h*2.6)*R.z;a*=1.-k*(.62*exp(-e*9./(1.+h*5.))+.26*exp(-e*2.4/(1.+F.w*.8)));}return a;}
`;
/* ── お膳 ── */
const V_ZEN = `in vec3 position;in vec4 aN,aC,aM,aI;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uZp;out vec3 vP,vN,vQ;out vec2 vU;out vec4 vC,vM;out float vE;void main(){vQ=position;vP=position+uZp.xyz;vN=aN.xyz;vU=uv;vC=aC;vM=aM;vE=aI.y*255.;gl_Position=uZp.w<.5?vec4(3.,3.,3.,1.):projectionMatrix*(viewMatrix*vec4(vP,1.));}`;
const F_ZEN = LIT + TX + FT + SKY_ZEN + `in vec3 vP,vN,vQ;in vec2 vU;in vec4 vC,vM;in float vE;uniform sampler2D uMa,uMn;uniform vec4 uZs,uFx[2];uniform float uZm;float lz=0.;
float wet(vec2 p,out float fg){float h=0.;fg=0.;for(int i=1;i<int(uSn.z);i++){vec4 r=uRg[i];if(r.x+r.y<.004)continue;vec4 K=uRc[i];vec2 d=p-K.xy;float s=sdF(d,vec4(uFt[i].x,K.zw,0.),1.);if(s>.20)continue;lz=1.;float z=r.z*7.3,a=uFt[i].x>.5?atan(d.y,d.x)*2.6:(d.x+d.y)*3.,w=n2(vec2(a+z,z)),w2=n2(vec2(a*3.7+z,z+4.)),br=smoothstep(.18,.50,w*.75+w2*.35);float wd=.012+.026*w*w2,e=abs(s+.016*(w2-.5));float o=(1.-smoothstep(0.,wd,e))*br;
  vec2 cl=d*13.+z,ci=floor(cl),cf=fract(cl)-.5;vec2 co=(vec2(h2(ci+1.),h2(ci+7.))-.5)*.5;float k=h2(ci+13.),cr=.08+.24*k*k*k;float dp=sqrt(max(0.,1.-dot(cf-co,cf-co)/(cr*cr)))*step(.74,h2(ci+23.))*smoothstep(.15,.03,abs(s));o=max(o*o*(3.-2.*o),dp);h=max(h,o*r.x);fg=max(fg,r.y*(.55+.45*n2(d*7.+z))*smoothstep(-.02,-.07,s));}return h;}
// uZs: 半分の幅, 奥ゆき, 蒔絵の大きさ  uFx: 火の場所x,z, 強さ
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP);bool fl=vE>8.5;vec4 t=TA(vU,6.),n=TN(vU,6.);vec3 al=lin(vC.rgb)*lin(t.rgb*t.rgb);float ro=.035,me=0.,ao=1.,fog=0.,film=0.,gold=0.;vec3 T=N;vec2 xz=vQ.xz;
 if(fl){N=T=vec3(0.,1.,0.);ao=foot(vP.xz);
  // 蒔絵：右奥と左手前のすみに合わせる
  vec2 g=vec2(xz.x,-xz.y),c=sign(g.x/uZs.x+g.y/uZs.y+.0001)*uZs.xy;vec2 q=(g-c)/uZs.z+sign(c.x)*vec2(1.6,1.);vec2 k=q/vec2(3.2,2.)+.5;if(all(greaterThan(k,vec2(.001)))&&all(lessThan(k,vec2(.999)))){gold=texture(uMa,k).a;vec4 mn=texture(uMn,k);T=normalize(vec3((mn.x*2.-1.)*.55,1.,-(mn.y*2.-1.)*.55));T=normalize(mix(N,T,sat(gold*2.)));}
#ifndef LITE
  T=normalize(T+vec3(n.x*2.-1.,0.,1.-n.y*2.)*.010);
  const float e=.0035;vec3 H=vec3(0.);for(int j=0;j<3;j++){float fo,h=wet(vP.xz+vec2(j==1?e:0.,j==2?e:0.),fo);H+=h*vec3(j==0,j==1,j==2);if(j==0){fog=fo;if(h+fo<.001&&lz<.5)break;}}if(lz>.5){film=H.x;vec2 G=H.yz-H.x;T=normalize(mix(T,N,film)+vec3(-G.x,0.,-G.y)*(.0085/e));}
#else
  for(int i=1;i<${ND - 1};i++){vec4 q=uRg[i];if(q.x<.01)continue;vec4 K=uRc[i];vec2 d=vP.xz-K.xy;float s=sdF(d,vec4(uFt[i].x,K.zw,0.),1.);if(abs(s)>.08)continue;float a=uFt[i].x>.5?atan(d.y,d.x)*2.6:(d.x+d.y)*3.;film=max(film,q.x*smoothstep(.034,.010,abs(s+.010))*smoothstep(.22,.42,n2(vec2(a+q.z*7.3,q.z))));}   // GPUなしの絵でも、ぬれた輪だけは残す
#endif
 }
 float nv=max(dot(T,V),.02);vec3 R=reflect(-V,T);if(R.y<0.&&fl)R.y=-R.y;float sh=shadow(vP,N);vec3 gc=vec3(1.,.70,.30);al=mix(al,gc*.92,gold*.95);me=gold*.95;ro=mix(ro,.26,gold);vec3 r;
#ifdef LITE
 r=grp(envR(R,max(ro,.10)));
#else
 vec4 rf=vec4(0.);if(fl){vec4 h=uRM*vec4(vP,1.);vec2 s=h.xy/h.w+(T.xz-N.xz)*vec2(.10,-.14);float lv=.35+fog*4.5+gold*2.6;rf=textureLod(uRef,s,lv);}
 SB=2.6;vec3 q=normalize(R+(vec3(ign(gl_FragCoord.xy+5.588238*mod(uFr,64.)),0.,ign(gl_FragCoord.yx+17.+5.588238*mod(uFr+31.,64.)))-vec3(.5,0.,.5))*(gold*.30+fog*.8));vec4 sk=fl||ro<.2?mix(sky(q),envR(R,.45),sat(gold*.6+fog*1.2)):envR(R,ro);sk.g*=.74;r=grp(sk*vec4(1.,mix(.55,1.,sh),1.,1.))*(1.-rf.a)*mix(1.,ao,.55)+rf.rgb;
#endif
 vec3 F=spe(mix(vec3(.046),al,me),max(ro,.05),nv);vec4 e=envR(T,1.);e.g*=mix(.35,1.,sh);e.a=0.;vec3 c=al*(1.-me)*grp(e)*ao+r*F*(fl?1.:mix(.5,1.,sh));c+=fog*grp(e)*.030*ao;c+=film*grp(envR(R,.12))*.045;
#ifdef LITE
 c+=film*(grp(vec4(.10,.22,.10,0.))*.55+.02);
#endif

 if(fl)for(int i=0;i<2;i++){vec4 f=uFx[i];if(f.z>0.){vec2 d=(vP.xz-f.xy)*vec2(1.5,1.);c+=vec3(1.,.42,.10)*f.z*(.050*exp(-dot(d,d)*7.)+.010*exp(-dot(d,d)*1.2));}}
 oC=fin(c,uZm);}`;
/* ── 畳 ── */
const V_TAT = `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*(viewMatrix*vec4(position,1.));}`;
const F_TAT = LIT + TX + `in vec3 vP;uniform vec4 uZs,uZp,uTa; // uTa: 明るさ, 置きあとの濃さ
float rrd(vec2 p,vec2 h,float r){vec2 q=abs(p)-h+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
void main(){vec3 N=vec3(0.,1.,0.),V=normalize(uCam-vP);vec2 p=vP.xz-vec2(.35,-.2);
 // 畳のへり：奥に横1本、右に縦1本
 float hz=p.y+4.35,hx=p.x-5.6,fz=smoothstep(.34,.33,abs(hz)),fx=smoothstep(.34,.33,abs(hx))*step(.33,-hz*-1.);float he=max(fz,step(0.,hz)*fx);bool sd=hz<0.;vec2 uvv=(sd?p.yx:p.xy)*.62;vec4 t=TA(uvv,12.),n=TN(uvv,12.);vec3 al=lin(t.rgb*t.rgb)*vec3(.95,.93,.86);float ro=.55,ao=mix(.45,1.,n.w);vec2 b=(n.xy*2.-1.);b=sd?b.yx:b;
 al*=.86+.28*n2(p*.7)+.10*(n2(p*3.1)-.5);
 if(he>.01){vec2 q=fz>.5?vec2(p.x,hz):vec2(p.y,hx);vec2 g=vec2(fract(q.x*1.55)-.5,q.y*1.55);float d=length(g*vec2(1.,1.)),k=smoothstep(.02,-.02,abs(d-.25)-.035)+smoothstep(.02,-.02,abs(d-.12)-.022)+smoothstep(.16,.14,length(vec2(abs(g.x)-.5,g.y))*1.0)*.7;vec3 hc=mix(vec3(.010,.022,.019),vec3(.16,.115,.040),sat(k)*.75)*(.75+.35*n2(q*vec2(90.,60.)));al=mix(al,hc,he);ao=mix(ao,.9,he);b*=1.-he;ro=.7;float ed=smoothstep(.0,.06,abs(abs(fz>.5?hz:hx)-.335));ao*=mix(.55,1.,ed);}
 vec3 T=normalize(vec3(b.x*.9,1.,-b.y*.9));float sh=shadow(vP,N);vec4 e=envR(T,1.);
 // 障子の明かりは、奥の左から。遠いほど弱い
 vec2 w=vP.xz-vec2(-3.6,-9.5);float at=1./(1.+dot(w,w)*.010);e.g*=at*1.5*mix(.30,1.,sh);vec2 wr=vP.xz-vec2(7.5,-3.5);e.b*=.45+1.5/(1.+dot(wr,wr)*.09);e.r*=.8;
 {vec2 q=vec2(vP.x-vP.z*.62+.9,vP.z*1.12-.15),g=q/vec2(1.62,1.30);vec2 f=.5-abs(fract(g)-.5);float k=smoothstep(.0,.13,f.x-.015)*smoothstep(.0,.16,f.y-.018);vec2 b=abs(q-vec2(-.4,.25))-vec2(4.05,2.60);k*=smoothstep(.55,-.35,max(b.x,b.y));e.g+=k*sh*mix(.34,.95,uTa.z);e.r*=mix(1.,.72,uTa.z);e.b*=mix(1.,.62,uTa.z);}
 float d=rrd(vP.xz-uZp.xz,uZs.xy+.09,.28);float z=uZp.w>.5?exp(-max(uZp.y,0.)*1.1):0.;ao*=1.-z*(d<0.?.93:.66*exp(-d*1.5)+.20*exp(-d*.5));
 // 下げたあとの、うっすら残る跡
 float d0=rrd(vP.xz,uZs.xy+.09,.28),mk=uTa.y*(smoothstep(.10,.0,abs(d0+.05))*.30+smoothstep(.02,-.1,d0)*.06);{vec2 a=abs(vP.xz)-vec2(uZs.x*.80,uZs.y*.93);mk+=uTa.y*.34*smoothstep(.05,-.03,max(abs(a.x)-.26,abs(a.y)-.06));}al*=1.-mk;
 float nv=max(dot(T,V),.03);vec3 c=al*grp(e)*ao*uTa.x+grp(envR(reflect(-V,T),ro)*vec4(1.,at*mix(.4,1.,sh),1.,0.))*spe(vec3(.045),ro,nv)*ao*(1.-he*.7)*uTa.x;c*=smoothstep(-15.,-5.,vP.z)*.85+.15;
 oC=fin(c,0.);}`;
/* ── 湯気 ── */
const V_YU = `in vec3 position;in vec4 aE,aF;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 uCam;uniform vec4 uDs[${ND}],uDr[${ND}],uYu[${ND}];out vec2 vQ;out vec4 vK;out float vZ; // aE: 皿, ずれx, 高さ, ずれz  aF: 幅, 高さ, 種, 強さ
void main(){int k=int(aE.x+.5);vec4 D=uDs[k];float s=abs(D.w),a=uYu[k].x*aF.w;if(a<.004||uDr[k].z<.1){${OUT}}vec3 c=D.xyz+aE.yzw*s;vec3 v=normalize(vec3(uCam.x-c.x,0.,uCam.z-c.z)),r=vec3(v.z,0.,-v.x);vec2 q=position.xy;vec3 p=c+r*q.x*aF.x*s+vec3(0.,1.,0.)*(q.y*.5+.5)*aF.y*s-v*(q.y*.5+.5)*.12;vQ=vec2(q.x,q.y*.5+.5);vK=vec4(aF.z,a,aF.x/aF.y,0.);vec4 g=projectionMatrix*(viewMatrix*vec4(p,1.));gl_Position=g;vZ=g.z/g.w*.5+.5;}`;
const F_YU = LIT + `in vec2 vQ;in vec4 vK;in float vZ;
float fb(vec2 p){return n2(p)*.52+n2(p*2.03+7.)*.28+n2(p*4.1+3.)*.20;}
void main(){float t=uTm*.42+vK.x*9.;vec2 q=vQ;float y=q.y;vec2 w=vec2(n2(vec2(q.x*.9+vK.x*7.,y*1.5-t*.55)),n2(vec2(q.x*.9+5.,y*1.5-t*.5+vK.x*3.)))-.5;float x=q.x+w.x*(.25+1.25*y);float wd=mix(.26,.66,pow(y,.75));float m=exp(-x*x/(wd*wd)*2.4)*smoothstep(0.,.16,y)*pow(1.-y,1.5)*smoothstep(1.,.72,abs(q.x));vec2 p=vec2(x*1.35,y*1.55/vK.z*.55-t*.75)+w*.9+vK.x*13.;float d=fb(p),r=1.-abs(fb(p*.85+w*1.4+11.)*2.-1.);float a=(.30*smoothstep(.22,.78,d)+.85*smoothstep(.50,1.02,d*.45+r*.62))*m*vK.y*.95;
#ifndef LITE
 float z=zed();a*=smoothstep(-.0002,.0016,z-vZ);
#endif
 if(a<.003)discard;vec3 c=uG[1]*.62+uG[2]*.26+uG[0]*.5;oC=vec4(fin(c,1.).rgb,min(a,.8));}`;
/* ── 固形燃料の火 ── */
const V_HI = `in vec3 position;in vec4 aE,aF;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 uCam;uniform vec4 uDs[${ND}],uDr[${ND}];uniform float uFi;out vec2 vQ;out float vS;out float vZ;
void main(){int k=int(aE.x+.5);vec4 D=uDs[k];float s=abs(D.w);if(uFi<.02||uDr[k].z<.5){${OUT}}vec3 c=D.xyz+aE.yzw*s;vec3 v=normalize(vec3(uCam.x-c.x,0.,uCam.z-c.z)),r=vec3(v.z,0.,-v.x);vec2 q=position.xy;vec3 p=c+r*q.x*aF.x*s+vec3(0.,1.,0.)*(q.y*.5+.5)*aF.y*s*(.4+.6*uFi);vQ=vec2(q.x,q.y*.5+.5);vS=aF.z;vec4 g=projectionMatrix*(viewMatrix*vec4(p,1.));gl_Position=g;vZ=g.z/g.w*.5+.5;}`;
const F_HI = LIT + `in vec2 vQ;in float vS;in float vZ;uniform float uFi;void main(){
#ifndef LITE
 if(vZ>zed()+.0004)discard;
#endif
 float t=uTm*2.3+vS*7.,y=vQ.y,s1=(n2(vec2(y*2.1-t*1.5,vS*9.))-.5)*.62*y,s2=(n2(vec2(y*4.6-t*2.6,vS*5.+3.))-.5)*.30*y,x=vQ.x+s1+s2;float a=0.,b=0.;
 float h=.84+.16*n2(vec2(t*1.2,vS*3.)),v=y/h,k=step(v,1.);v=min(v,1.);float w=1.02*pow(v+.012,.40)*pow(1.-v,.82);a=smoothstep(1.06,.30,abs(x)/max(w,1e-3))*k;b=smoothstep(1.,.0,length(vec2(x/.30,(v-.33)/.40)))*k;
 for(int i=0;i<2;i++){float j=float(i)*2.-1.,g=.52+.22*n2(vec2(t*1.7+j*4.,vS+j)),q=clamp(y/g,0.,1.),z=.55*pow(q+.02,.40)*pow(1.-q,.85);a=max(a,smoothstep(1.05,.25,abs(x-j*.34*(1.-q*.7))/max(z,1e-3))*step(y,g)*.8);}
 a*=smoothstep(0.,.045,y);float bs=exp(-y*13.);vec3 c=(vec3(1.,.33,.045)*1.05*a+vec3(1.,.60,.17)*1.7*b+vec3(1.,.84,.46)*1.2*b*b)*(1.-bs*.8)+vec3(.05,.15,.75)*.9*a*bs;oC=vec4(fin(c*uFi,1.).rgb,1.);}`;
export function mats(v) {
  const U = v.U, T = THREE, arr = (n, f = V4) => Array.from({ length: n }, () => f()); const S = v.C = { uDs: u(arr(ND)), uDr: u(arr(ND)), uFt: u(arr(ND)), uRg: u(arr(ND)), uRc: u(arr(ND)), uYu: u(arr(ND)), uPal: u(arr(12)), uSea: u(0), uFi: u(1), uFx: u(arr(2)), uZp: u(V4(0, 0, 0, 1)), uZs: u(V4(3.5, 2.2, 2.2, 0)), uZm: u(0), uMa: u(null), uMn: u(null), uTa: u(V4(1, 0, 0, 0)) }, A = { ...U, ...S }, M = {};
  const fo = d => v.mat(V_FOOD, F_FOOD, A, { side: T.DoubleSide, defines: d }); M.food = fo({}); M.foodR = fo({ FD: 1, MIR: 1 }); v.U.uSn.value.z = ND - 1; M.zen = v.mat(V_ZEN, F_ZEN, A); M.tat = v.mat(V_TAT, F_TAT, A); M.shf = v.mat(V_SHF, F_SH, A, { side: T.DoubleSide, blending: T.NoBlending }); M.shz = v.mat(V_SHZ, F_SH, A, { side: T.DoubleSide, blending: T.NoBlending }); M.yu = v.mat(V_YU, F_YU, A, { transparent: true, depthWrite: false, depthTest: !!v.lite, side: T.DoubleSide }); M.hi = v.mat(V_HI, F_HI, A, { transparent: true, depthWrite: false, depthTest: !!v.lite, side: T.DoubleSide, blending: T.AdditiveBlending }); void V3; return M;
}
