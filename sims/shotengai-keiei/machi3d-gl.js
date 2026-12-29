// まちの3D：シェーダー。日の光と影（深さの絵 uSh）・街の灯り（真上から見た光の絵 uLm）・1軒ずつの状態（uVis：高さ／窓の灯り／店の灯り／ひかり）
import { THREE, T } from './hito3d-geo.js';
import { K } from './machi3d-kit.js';
import { BX, LW, PZ, AX } from './machi3d-plan.js';
import { V3, V4, u, PRE, TONE, mix2 } from './hito3d-dai.js';
const f = x => { const s = String(+(+x).toFixed(4)); return /[.e]/.test(s) ? s : s + '.'; };
export const NP = 48;
export const addU = U => Object.assign(U, { uTex: u(null), uE: u(null), uVis: u(null), uLm: u(null), uSh: u(null), uSM: u(new THREE.Matrix4()), uSr: u(1 / 2048), uSun: u(V3(-.78, .4, .42)), uSC: u(V3(3, 1.5, .7)), uSky: u(V3()), uSk2: u(V3()), uGnd: u(V3()), uBg: u(V3()), uNi: u(V4(.6, 1, 1, 0)), uSn: u(0), uLf: u([V4(), V4(), V4(), V4()]), uRo: u(V4(0, 0, 0, 0)), uLp: u(V4(0, 0, 0, 0)), uGr: u(V3(1, 1, 1)), uPt: u(null), uN: u(2), uCs: u(1), uSt: u(V4(0, 0, 0, 0)), uTr: u(V4(0, 0, 0, 0)), uHi: u(V4(0, 0, 0, 0)), uMk: u(0), uRv: u(0), uRk: u(V4(0, 0, 0, 0)), uFar: u(1) });
const BXS = `const vec2 B0=vec2(${f(BX.x0)},${f(BX.z0)}),B1=vec2(${f(BX.x1)},${f(BX.z1)});`;
const VIS = `uniform sampler2D uVis;vec4 vis(int n){return texelFetch(uVis,ivec2(n&63,n>>6),0);}\n`;
export const LIT = TONE + BXS + `uniform vec3 uCam,uSun,uSC,uSky,uSk2,uGnd,uBg;uniform vec4 uNi;uniform float uSn,uT;uniform sampler2DArray uTex;uniform sampler2D uLm;uniform highp sampler2DShadow uSh;uniform mat4 uSM;uniform float uSr;
float shad(vec3 p,vec3 N){vec3 q=(uSM*vec4(p+N*.035+uSun*.03,1.)).xyz;if(q.z>=1.||max(abs(q.x-.5),abs(q.y-.5))>.499)return 1.;
#ifdef LITE
 return textureLod(uSh,q,0.);
#else
 float a=ign(gl_FragCoord.xy)*6.2832,s=0.;for(int i=0;i<5;i++){float g=a+float(i)*2.39996,r=(.45+float(i)*.42)*uSr;s+=textureLod(uSh,vec3(q.xy+vec2(cos(g),sin(g))*r,q.z),0.);}return s*.2;
#endif
}
vec3 lmap(vec2 p){return textureLod(uLm,(p-B0)/(B1-B0),0.).rgb;}
vec3 sky(vec3 d){float h=clamp(d.y,0.,1.);vec3 c=mix(uSk2,uSky,pow(h,.55));float s=max(dot(d,uSun),0.);return c*1.25+uSC*(.10*pow(s,6.)+.5*pow(s,60.));}
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 alb,float ro,float me,out float sh){sh=1.;float nl=dot(N,uSun);if(nl>0.)sh=shad(P,N);float up=N.y*.5+.5;vec3 d=mix(uGnd,mix(uSk2*.55,uSky,.6),up)*(.62+.38*smoothstep(0.,1.6,P.y+.35*N.y))+uSC*max(nl,0.)*sh;d+=uSC*vec3(.10,.085,.07)*max(-N.y*.3+.35,0.)*.6;
 vec3 l=lmap(P.xz+N.xz*.42);d+=l*uNi.z*(.40+.60*max(N.y,0.)+.45*(1.-abs(N.y)))*exp(-max(P.y-.1,0.)*.85);vec3 c=alb*(1.-me)*d;
 if(ro<.6||me>.2){vec3 R=reflect(-V,N),f0=mix(vec3(.04),alb,me);float F=pow(1.-clamp(dot(N,V),0.,1.),5.);vec3 k=f0+(max(vec3(1.-ro),f0)-f0)*F;c+=mix(sky(R),d*.6,ro)*k*(.35+.65*sh);vec3 H=normalize(uSun+V);float a=max(ro*ro,.03),n=max(dot(N,H),0.),z=n*n*(a*a-1.)+1.;c+=uSC*max(nl,0.)*sh*k*min(a*a/(3.14*z*z),7.)*.25;}return c;}
vec3 haze(vec3 c,vec3 P){float k=smoothstep(4.,-34.,P.z)*.16*step(abs(P.x),34.);return mix(c,mix(uSk2,uSky,.4)*.8,k);}
`;
const VST = PRE + `in vec3 position;in vec4 aN,aC,aM,aG;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform float uT;uniform vec4 uRo;` + VIS + `invariant gl_Position;out vec3 vP,vN,vC;out vec2 vU;out vec4 vM,vS;out vec3 vK;
void main(){int k=int(aM.w*255.+.5),n=int(aG.x+.5)+int(aG.y+.5)*256;vec4 s=n>0?vis(n):vec4(1.);vec3 p=position;if(s.r<.004){gl_Position=vec4(0.,0.,-9.,1.);return;}
 if(n==60||n==61)p.y=mix(1.2,p.y,s.r)+(1.-s.r)*(5.*(1.-s.r));else if(n>0)p.y=(p.y+.02)*s.r-.02;
 vP=p;vN=aN.xyz;vU=uv;vC=pow(aC.rgb,vec3(2.2));vK=vec3(aC.w*255.,float(k),aG.w/255.);vM=vec4(aM.x,aM.y,aN.w*.03,aM.z*4.);vS=vec4(float(n),s.g,s.b,s.a);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FST = PRE + LIT + VIS + `uniform sampler2D uE;uniform vec4 uRo,uLp;uniform vec3 uGr;in vec3 vP,vN,vC;in vec2 vU;in vec4 vM,vS;in vec3 vK;layout(location=0) out vec4 oC;
float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float bx(vec2 p,vec4 r,vec2 w){vec2 a=smoothstep(r.xy-w,r.xy+w,p)*smoothstep(r.zw+w,r.zw-w,p);return a.x*a.y;}
float lot(float x){return x<0.?(x+${f(AX)})/${f(LW)}:10.+(x-${f(PZ)})/${f(LW)};}
void main(){int k=int(vK.y+.5),ly=int(vK.x+.5);vec3 V=normalize(uCam-vP),N=normalize(vN);if(dot(N,V)<0.&&!gl_FrontFacing)N=-N;vec4 t=vec4(1.,1.,1.,.5);float ro=vM.x,me=vM.y,e=vM.w,sh;vec3 em=vec3(0.),alb;
 if(k==${K.SIGN}){vec4 s=texture(uE,vU);alb=pow(s.rgb,vec3(2.2));float g=mix(.12,1.,vS.z);alb*=mix(.45,1.,vS.z);vec3 c=lit(vP,N,V,alb,.6,0.,sh)+alb*e*uNi.y*g*.24;oC=fin(haze(c,vP),1.);return;}
 if(ly>0)t=texture(uTex,vec3(vU,float(ly)));alb=vC*t.rgb;float ht=t.a;vec4 z=texture(uTex,vec3(vP.xz*.21+vP.y*.13,${f(T.noise)}));vec2 fw=fwidth(vU)*.75+1e-4;
 if(k==${K.WIN}||k==${K.MAN}||k==${K.OFF}||k==${K.SCH}){   // 窓のあるかべ。uv は窓の数
  vec2 c=floor(vU),q=fract(vU);float r=h1(c+.5),r2=h1(c+7.3),m=0.,fr=0.;alb=vC*(texture(uTex,vec3(vU*.4,${f(T.kabe)})).rgb);vec4 b=k==${K.WIN}?vec4(.24,.26,.76,.74):k==${K.MAN}?vec4(.14,.16,.86,.80):k==${K.OFF}?vec4(.05,.28,.95,.80):vec4(.08,.30,.92,.82);if(k==${K.WIN}){if(r2>.80)b=vec4(.34,.42,.66,.74);if(r2<.16)b=vec4(0.);}
  m=b.z>0.?bx(q,b,fw):0.;fr=b.z>0.?bx(q,b+vec4(-.05,-.05,.05,.05),fw)-m:0.;float ml=smoothstep(.022+fw.x,.022,abs(q.x-(b.x+b.z)*.5));if(k==${K.OFF})ml=max(ml,smoothstep(.02+fw.x,.02,abs(q.x-.27))+smoothstep(.02+fw.x,.02,abs(q.x-.73)));m*=1.-ml*.8;alb*=1.-.14*smoothstep(.10,.0,q.y)*step(.5,1.-fw.y);alb=mix(alb,vec3(.80,.80,.78),fr*.75);
  if(k==${K.MAN}){float rl=smoothstep(.36+fw.y,.36,q.y)*step(.5,N.z+.3);alb=mix(alb,vC*1.05,rl*.9);m*=1.-rl*.85;}
  float on=step(r,uNi.x*(k==${K.SCH}?.25:k==${K.OFF}?.75:1.)*vS.y);vec3 w=mix(vec3(1.,.66,.32),r2>.72?vec3(.86,.95,1.):vec3(1.,.76,.44),.6);float cu=.70+.30*smoothstep(.1,.45,abs(q.x-.5));vec3 c0=lit(vP,N,V,alb,.92,0.,sh);
  if(uSn>0.)c0=mix(c0,vec3(.9,.95,1.)*(uSky*.8+uSC*.2*sh),uSn*smoothstep(.93,1.,q.y)*.0);vec3 R=reflect(-V,N);vec3 gl=vec3(.018,.026,.036)+sky(normalize(R+vec3(0.,.15,0.)))*(.10+.5*pow(1.-clamp(dot(N,V),0.,1.),4.))*mix(.5,1.,sh);gl=mix(gl,w*(1.15+.9*fract(r*31.))*uNi.w*cu,on);oC=fin(haze(mix(c0,gl,clamp(m,0.,1.)),vP),1.);return;}
 if(k==${K.SHOP}){   // 店の口：開いていれば明るいガラスと品物、閉まっていればミントのシャッター
  float o=vS.z,n=vS.x;float ln=.5+.5*sin(vU.y*62.8*1.6);vec3 mi=mix(vec3(.33,.62,.53),vec3(.20,.42,.36),h1(vec2(n,3.)));mi=h1(vec2(n,9.))<.25?vec3(.42,.48,.52):mi;vec3 a=mi*(.72+.28*ln)*(.9+.2*z.g);float g=bx(vU,vec4(.05,.02,.95,.92),fw);vec3 gd=mix(vec3(1.,.86,.62),.5+.5*cos(6.28*(h1(floor(vU*vec2(9.,4.))+n)+vec3(0.,.33,.67))),step(vU.y,.55)*.55);vec3 c=lit(vP,N,V,mix(vC,a,g*(1.-o)),.8,0.,sh);c=mix(c,gd*(.5+1.1*uNi.y),g*o*.9);oC=fin(c,1.);return;}
 if(k==${K.VAULT}){   // 乳白の波板に、青・黄・朱の色板。下の店の灯りが、すけて見える
  float x=vU.x,a=vU.y,lx=lot(x),g=0.,g2=0.;for(int i=-1;i<=1;i++){float li=floor(lx)+float(i);if(li<0.||li>19.||(li<10.)!=(x<0.))continue;float w=lx-li-.5;w=exp(-w*w*2.6);int n=int(li);g+=w*(vis(n+1).b*(.55+.45*smoothstep(.2,.8,a))+vis(n+21).b*(.55+.45*smoothstep(.8,.2,a)));}g*=.62;float lp=uLp.x;g2=smoothstep(lp+.8,lp-.8,lx);
  vec2 q=vec2(x/.28,a*8.),c=floor(q),d=fract(q);float r=h1(c+3.7),r1=h1(c+11.);vec2 w=fwidth(q)*.7;float li=1.-bx(d,vec4(.05,.06,.95,.94),w)*(1.-clamp(max(w.x,w.y)-.4,0.,1.));vec3 mk=vec3(.80,.86,.82);vec3 pn=r<.055?vec3(.18,.52,.80):r<.10?vec3(.95,.70,.16):r<.14?vec3(.85,.28,.16):mk;float ol=uRo.x;float st=smoothstep(.40,.75,z.r*.6+z.b*.5)*ol;pn=mix(pn,pn*vec3(.62,.60,.48),st*.75);float br=step(1.-.045*ol,r1);pn=mix(pn,vec3(.06,.10,.14),br);float bl=ol*step(.962,h1(floor(q/vec2(3.,2.))+5.));pn=mix(pn,vec3(.06,.28,.72),bl);
  float mv=0.;for(int i=0;i<5;i++){float fi=float(i),px=(fract(h1(vec2(fi,2.))+uT*.012*(.6+fi*.18)*(i%2==0?1.:-1.))-.5)*${f(AX * 2)};float dz=a-(.32+.09*fi);float ex=(x-px)*4.5;mv+=exp(-ex*ex-dz*dz*70.);}
  vec3 cc=lit(vP,N,V,pn*.56*(1.-.45*li),.35,0.,sh);vec3 gw=(vec3(1.35,.86,.38)*g*g*(1.7+uLp.y)+vec3(.42,.52,.58)*g2*.26)*uNi.y*pn*(1.-.55*li)*(1.-.45*clamp(mv,0.,1.)*g)*(1.-br*.4)*(1.-bl*.8);cc+=gw;cc+=vec3(1.,.8,.4)*vS.w*.6;if(uSn>0.)cc=mix(cc,vec3(.86,.92,1.)*(uSky+uSC*max(dot(N,uSun),0.)*sh*.5),uSn*smoothstep(.55,.85,N.y+(z.g-.5)*.5));oC=fin(cc,1.);return;}
 if(k==${K.WATER}){vec2 p=vP.xz;vec4 a=texture(uTex,vec3(p*.10+vec2(uT*.010,uT*.022),${f(T.noise)})),b=texture(uTex,vec3(p*vec2(.23,.16)-vec2(uT*.016,-uT*.03),${f(T.noise)}));N=normalize(vec3((a.r+b.b-1.)*.42,1.,(a.g+b.r-1.)*.42));vec3 R=reflect(-V,N);R.y=abs(R.y);float F=.04+.96*pow(1.-clamp(dot(N,V),0.,1.),5.);sh=shad(vP,vec3(0.,1.,0.));vec3 c=vC*(uSky*.45+uSC*.14*sh)+sky(R)*(F*1.4+.16)*mix(.75,1.,sh);vec3 H=normalize(uSun+V);c+=uSC*pow(max(dot(N,H),0.),240.)*3.*sh;vec3 l=vec3(0.);for(int i=0;i<4;i++)l+=lmap(p+vec2(.9+N.x*2.2,-float(i)*.8+N.z*3.));c+=l*.16*uNi.z*(.4+a.r);oC=fin(haze(c,vP),1.);return;}
 if(k==${K.LAMP}||k==${K.GLS}||k==${K.BULB}||k==${K.BLINK}){float on=k==${K.BLINK}?step(.5,fract(uT*.9+vK.z*.5))*uTR2():mix(.10,1.,vS.z);vec3 c=lit(vP,N,V,alb,.5,0.,sh);if(k==${K.GLS}){float g=.62+.38*step(.12,fract(vP.x*2.7+vP.z*2.7));vec3 q=mix(vec3(1.),.6+.4*cos(6.28*(h1(floor(vP.xy*vec2(5.,7.)))+vec3(0.,.33,.67))),.35*smoothstep(.45,.2,vP.y));c=mix(alb*.10*uSky,alb*q*g*e*(.30+.90*uNi.y),on);}else c+=alb*e*on*(k==${K.BLINK}?1.:uNi.y)*.8;oC=fin(haze(c,vP),1.);return;}
 if(k==${K.TABLE}){float r=length(vP.xz*vec2(.8,1.));vec4 w=texture(uTex,vec3(vP.xz*vec2(.035,.10),${f(T.ita)}));vec3 a=vC*w.rgb*(.75+.5*z.r);vec2 o=vP.xz-uSun.xz/uSun.y*(-2.9);vec2 q=max(abs(o-vec2(0.,-.5))-vec2(34.4,26.),0.);float s0=smoothstep(0.,3.,length(q));vec2 y=vP.xz*mat2(.94,-.34,.34,.94)+vec2(6.,-4.);float wx=smoothstep(.4,2.2,abs(fract(y.x/17.)-.5)*17.)*smoothstep(-52.,-44.,y.y)*smoothstep(46.,38.,y.y),wz=smoothstep(.4,1.8,abs(fract(y.y/21.)-.5)*21.);float su=wx*wz*s0;vec2 q2=max(abs(vP.xz-vec2(0.,-.5))-vec2(34.4,26.),0.);float ao=.35+.65*smoothstep(0.,5.,length(q2));vec3 c=a*(uSky*.42*ao+uGnd*.35*ao+uSC*uSun.y*su*.55);vec3 R=reflect(-V,vec3(0.,1.,0.));c+=sky(R)*.028*ao;c=mix(c,uBg,smoothstep(38.,92.,r));oC=fin(c,1.);return;}
 if(k==${K.FRAME}){float g=smoothstep(.25,.8,z.r);alb=vC*mix(vec3(1.),t.rgb,.9)*(.85+.25*g);}
 else if(k==${K.ROAD}){alb*=.90+.22*z.g;alb=mix(alb,alb*.72,smoothstep(.55,.8,z.r)*.5);float w=smoothstep(.62,.80,z.b*.5+z.r*.6);ro=mix(.93,.42,w*uNi.w*.0);}
 else if(k==${K.GRD}){vec4 q=texture(uTex,vec3(vP.xz*.05,${f(T.noise)}));alb*=(.82+.36*z.r)*(.88+.24*q.g);if(vC.g>vC.r*1.04)alb*=uGr;}
 else if(k==${K.RAIL}){float s=fract(vP.z/.30),b=step(.45,s)*step(abs(abs(vP.x+22.)-.55),.30);alb=mix(alb*(.7+.6*t.g),vec3(.20,.16,.13),b*.85);}
 else if(k==${K.FLOOR}){vec2 q=vP.xz/vec2(.56,.36);float a=step(.5,fract((floor(q.x)+floor(q.y))*.5)),b=step(.62,abs(vP.z)/.72);alb=mix(vec3(.62,.38,.24),vec3(.80,.66,.48),a)*mix(1.,.72,b)*(.8+.3*z.r);ro=.55;}
 else if(k==${K.LEAF}){alb*=uGr*(.75+.5*z.r);}
 else if(k==${K.ROOF}){alb*=.80+.40*z.b;alb=mix(alb,alb*vec3(.80,.84,.70),smoothstep(.55,.8,z.r)*.5);}
#ifndef LITE
 if(vM.z>.0001){float w=max(fw.x,fw.y);vec3 dx=dFdx(vP),dy=dFdy(vP),a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a),hx=dFdx(ht),hy=dFdy(ht);vec3 g=sign(de)*(hx*a+hy*b);N=normalize(mix(N,normalize((abs(de)+1e-9)*N-vM.z*g),clamp(1.4-w*22.,0.,1.)));}
#endif
 float sn=uSn*smoothstep(.42,.78,N.y+(z.g-.5)*.45)*(k==${K.FRAME}||k==${K.TABLE}||k==${K.NEON}?0.:k==${K.ROAD}||k==${K.LINE}?.16+.55*smoothstep(.50,.66,z.r):k==${K.CAR}?.5:k==${K.GRD}?.55+.35*z.g:.92)*step(abs(vP.x),${f(BX.x1 + .05)})*step(abs(vP.z+.5),${f((BX.z1 - BX.z0) / 2 + .05)});alb=mix(alb,vec3(.80,.85,.93)/(1.+uNi.z*.9),sn);ro=mix(ro,.9,sn);
 vec3 c=lit(vP,N,V,alb,ro,me*(1.-sn),sh);c+=alb*vS.w*vec3(1.,.8,.45)*.8;if(k==${K.CAR}&&N.y<.9)c+=0.;oC=fin(haze(c,vP),1.);}`;
// ---- 動くもの（木・車・電車・人・コイン）
const VSI = PRE + `in vec3 position;in vec4 aN,aC,aM,aG;in vec2 uv;in vec4 iA,iB;uniform mat4 viewMatrix,projectionMatrix;uniform float uT,uN,uCs,uFar;uniform vec4 uLf[4],uTr,uSt;uniform highp sampler2D uPt;` + VIS + `invariant gl_Position;out vec3 vP,vN,vC;out vec2 vU;out vec4 vM,vS;out vec3 vK;
vec3 rgb(float c){float r=floor(c/65536.),g=floor((c-r*65536.)/256.);return pow(vec3(r,g,c-r*65536.-g*256.)/255.,vec3(2.2));}
vec3 pt(float r,float k){float h=clamp(k,0.,.9999)*${NP - 1}.;int i=int(h);ivec2 q=ivec2(i,int(r+.5));return mix(texelFetch(uPt,q,0).xyz,texelFetch(uPt,q+ivec2(1,0),0).xyz,h-float(i));}
void ry(inout vec3 p,float a){float s=sin(a),c=cos(a);p.xz=vec2(p.x*c+p.z*s,-p.x*s+p.z*c);}
void main(){int k=int(aM.w*255.+.5);vec3 p=position,n=aN.xyz;vC=pow(aC.rgb,vec3(2.2));vS=vec4(0.,1.,1.,0.);float w=aG.z/255.,ph=aG.w/255.;
#ifdef TREE
 int kd=int(iB.x+.5);vec4 lf=uLf[kd];float a=iB.y,s=iA.w;vec4 q=iB.z>.5?vis(int(iB.z+.5)):vec4(1.);s*=q.r;if(s<.02){gl_Position=vec4(0.,0.,-9.,1.);return;}
 if(k==${K.LEAF}){if(lf.a<.05){gl_Position=vec4(0.,0.,-9.,1.);return;}vC=lf.rgb*(.78+.44*iB.w)*(.72+.46*w);vec3 ce=vec3(0.,.78,0.);float b=sin(position.x*23.+iB.w*40.)*sin(position.y*27.+3.)*sin(position.z*25.+iB.w*9.);p+=n*b*.055;p=mix(ce,p,mix(.72,1.,lf.a));}
 ry(p,a);ry(n,a);p*=s;p.xz+=vec2(sin(uT*1.1+iA.x*.6),cos(uT*.9+iA.z*.7))*.010*p.y*p.y;p+=iA.xyz;
#endif
#ifdef CAR
 float L=iA.z,s=fract(iB.x+uT*iB.y/L)*L,sc=smoothstep(0.,.7,s)*smoothstep(L,L-.7,s);int d=int(iA.w+.5);if(d>1)s=L-s;float a=d==1?0.:d==3?3.14159:d==0?1.5708:-1.5708;if(sc<.02){gl_Position=vec4(0.,0.,-9.,1.);return;}
 if(ph>.5&&iB.w>0.)vC=rgb(iB.w);p*=sc*.94;ry(p,a);ry(n,a);vec3 c=d==1||d==3?vec3(iA.x+(d==1?iB.z:-iB.z),0.,iA.y+s):vec3(iA.x+s,0.,iA.y+(d==0?-iB.z:iB.z));c.y=.008+.075*smoothstep(-27.0,-27.4,c.x);p+=c;
#endif
#ifdef TRAIN
 float z=iA.y>.5?uTr.y:uTr.x;z+=iA.z;float o=smoothstep(${f(BX.z0 + .4)},${f(BX.z0 + 1.0)},z-1.32)*smoothstep(${f(BX.z1 - .4)},${f(BX.z1 - 1.0)},z+1.32);p.z+=z;if(p.z<${f(BX.z0 + .9)}||p.z>${f(BX.z1 - .9)}){p.z=clamp(p.z,${f(BX.z0 + .9)},${f(BX.z1 - .9)});if(z-1.4>${f(BX.z1 - .9)}||z+1.4<${f(BX.z0 + .9)}){gl_Position=vec4(0.,0.,-9.,1.);return;}}p.x+=iA.x;p.y+=.02;
#endif
#ifdef MAN
 float g=iB.w,t=fract(iA.y+uT*iA.z),kk=iA.w>0.?t:1.-t;vec3 c=pt(iA.x,kk),e=pt(iA.x,kk+.012)-pt(iA.x,kk-.012);if(iA.w<0.)e=-e;float a=atan(e.x,e.z),sc=smoothstep(0.,.02,t)*smoothstep(1.,.98,t)*(g>1.5?uSt.z:1.);if(sc<.02){gl_Position=vec4(0.,0.,-9.,1.);return;}
 float wk=uT*8.+iA.y*60.,sw=w>.9?sin(wk):w>.4?-sin(wk):0.;if(w>.4){float y=.14-p.y;p.z+=y*sw*.55;p.y+=max(0.,-cos(wk+(w>.9?0.:3.14)))*.02*step(.05,y);}p.y+=abs(sin(wk))*.008;if(iB.y>.5&&w<.1){p.z+=max(p.y-.12,0.)*.16;}
 if(ph>.9)vC=rgb(iB.x);else if(ph>.5&&ph<.8)vC=iB.y>.5?vec3(.55,.55,.56):vC;ry(p,a);ry(n,a);vec2 sd=normalize(vec2(e.z,-e.x)+1e-5)*abs(iA.w)*sign(iA.w);p*=sc;p+=c;p.xz+=sd;p.y-=.14;vS=vec4(smoothstep(1.3,3.,uSt.z)*step(1.5,g)*.55,0.,0.,0.);
#endif
#ifdef COIN
 float sd=iA.w,kq=(uN-iA.y)/iA.z;vec3 c;float sc=1.,gl=0.;vec3 up=vec3(0.,1.,0.);float sp=uT*3.+sd*40.;
#ifdef STREAM
 float t=fract(uT*iA.z+iA.y);kq=t;sc=smoothstep(0.,.03,t)*smoothstep(1.,.985,t)*uSt.x*step(sd,uSt.y);if(sc<.02){gl_Position=vec4(0.,0.,-9.,1.);return;}c=pt(iA.x,t);vec3 e=pt(iA.x,t+.01)-pt(iA.x,t-.01);c.xz+=normalize(vec2(e.z,-e.x)+1e-5)*(fract(sd*17.3)-.5)*.75;c.y+=.12+.10*abs(sin(t*90.+sd*30.));gl=1.;
#else
 sc=uSt.w;if(kq<=0.||sc<.02){gl_Position=vec4(0.,0.,-9.,1.);return;}
 if(kq<1.){float q=clamp(kq/.84,0.,1.);q=mix(q,q*q*(3.-2.*q),.4);vec3 a=pt(iA.x,q),e=pt(iA.x,q+.01)-pt(iA.x,q-.01);a.xz+=normalize(vec2(e.z,-e.x)+1e-5)*(fract(sd*17.3)-.5)*.9;a.y+=.12+.16*abs(sin(q*60.+sd*30.));float g=clamp((kq-.84)/.16,0.,1.);c=mix(a,iB.xyz,g);c.y+=sin(g*3.1416)*(1.1+sd);sc*=smoothstep(0.,.05,kq)*mix(1.15,1.,g);gl=1.-g*.6;up=normalize(mix(vec3(0.,1.,0.),vec3(sin(sd*50.)*.5,1.,cos(sd*50.)*.5),g));sc*=mix(1.+.5*(uCs-1.)*2.,1.,g);}
 else{c=iB.xyz;float a=(kq-1.)*iA.z*9.;c.y+=.12*abs(sin(a*5.))*exp(-a*3.);up=normalize(vec3(sin(sd*90.)*.42,1.,cos(sd*70.)*.42));}
#endif
 vC=vec3(1.,.66,.20);float R=.28*uCs*sc;
#ifdef HALO
 vec4 v=viewMatrix*vec4(c,1.);v.xy+=position.xy*R*(3.0-.75*gl);v.z+=.2;vU=position.xy;vS=vec4(gl*mix(1.,1.35,clamp((uCs-1.)*2.5,0.,1.)),sd,iB.w,sc);gl_Position=projectionMatrix*v;return;
#endif
 if(kq<1.){float s=sin(sp),d=cos(sp);p=vec3(p.x*d+p.y*s,p.z,p.y*d-p.x*s);n=vec3(n.x*d+n.y*s,n.z,n.y*d-n.x*s);}else{vec3 x=normalize(cross(vec3(0.,0.,1.),up)),z=cross(x,up);p=x*p.x+up*p.y+z*p.z;n=x*n.x+up*n.y+z*n.z;}p=p*R+c;vS=vec4(0.,sd,iB.w,gl*mix(.34,1.,uFar));
#endif
 vP=p;vN=n;vU=uv;vK=vec3(aC.w*255.,float(k),ph);vM=vec4(aM.x,aM.y,aN.w*.03,aM.z*4.);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FSI = PRE + LIT + `uniform vec3 uGr;in vec3 vP,vN,vC;in vec2 vU;in vec4 vM,vS;in vec3 vK;layout(location=0) out vec4 oC;void main(){int k=int(vK.y+.5),ly=int(vK.x+.5);vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 alb=vC;float ro=vM.x,me=vM.y,sh;
#ifdef TREE
 vec4 t=texture(uTex,vec3(vU,float(ly)));alb*=t.rgb;if(k==${K.LEAF}){N=normalize(N+vec3(0.,.35,0.)+(t.rgb-.7)*.6);ro=.95;}float sn=uSn*smoothstep(.25,.7,N.y);alb=mix(alb,vec3(.80,.85,.93)/(1.+uNi.z*.9),sn);vec3 c=lit(vP,N,V,alb,ro,0.,sh);if(k==${K.LEAF})c+=alb*uSC*.16*max(dot(V,-uSun)*.5+.5,0.)*sh;
#elif defined(COIN)
 vec3 g1=mix(vec3(.60,.27,.03),vec3(1.,.63,.15),smoothstep(-.1,.85,N.y));if(vS.z<.5)g1=mix(g1,vec3(1.,.10,.03),vS.w*.9);vec3 c=lit(vP,N,V,g1,.32,.55,sh);c+=g1*mix(.24*(.30+.70*max(N.y,0.)),(vS.z<.5?2.0:2.3)*(.6+.4*max(N.y,0.)),vS.w);c*=.74+.46*fract(vS.y*91.7);
#else
 float sn=uSn*.5*smoothstep(.5,.9,N.y);alb=mix(alb,vec3(.80,.85,.93)/(1.+uNi.z*.9),sn);vec3 c=lit(vP,N,V,alb,ro,me,sh);if(k==${K.LAMP}||k==${K.GLS})c=alb*vM.w*(.15+.85*uNi.y)+c*.3;
#ifdef MAN
 c+=alb*vS.x;
#endif

#endif
 oC=fin(haze(c,vP),1.);}`;
const FHA = PRE + TONE + `uniform vec4 uNi;in vec2 vU;in vec4 vS;layout(location=0) out vec4 oC;void main(){float d=length(vU),a=pow(max(1.-d,0.),2.2);vec3 c=mix(vS.z<.5?vec3(1.,.13,.05):vec3(1.,.46,.09),vS.z<.5?vec3(1.,.40,.22):vec3(1.,.80,.42),a)*a*(.012+(vS.z<.5?.95:.50)*vS.x)*vS.w*(.55+.45*uNi.y);if(uOut<.5)oC=vec4(c,0.);else oC=vec4(pow(c,vec3(.6))*.6,0.);}`;
// 光の絵（真上から）。iA=[x,z,広がり,番号] iB=[色, 強さ]
const VLM = PRE + BXS + `in vec3 position;in vec4 iA,iB;` + VIS + `out vec2 vU;out vec3 vC;void main(){int n=int(iA.w+.5);vec4 s=n>0?vis(n):vec4(1.);vU=position.xy;vC=iB.rgb*iB.a*s.b*s.r;vec2 p=(iA.xy+position.xy*iA.z-B0)/(B1-B0)*2.-1.;gl_Position=vec4(p,0.,1.);}`;
const FLM = PRE + `in vec2 vU;in vec3 vC;layout(location=0) out vec4 oC;void main(){float d=dot(vU,vU),a=max(1.-d,0.);oC=vec4(vC*(a*a*.55+.9*a*a*exp(-d*7.)),1.);}`;
// 光の輪・光の柱・きらめき・けむり。iA=[x,y,z,大きさ] iB=[色, 強さ] iC=[種, 高さ, 位相, 0]
const VFX = PRE + `in vec3 position;in vec4 iA,iB,iC;uniform mat4 viewMatrix,projectionMatrix;out vec2 vU;out vec4 vC;flat out int vT;void main(){vT=int(iC.x+.5);vU=position.xy;vC=iB;vec3 p=iA.xyz;vec4 v;if(vT==0){p.xz+=position.xy*iA.w;v=viewMatrix*vec4(p,1.);}else if(vT==1){p.y+=(position.y*.5+.5)*iC.y;v=viewMatrix*vec4(p,1.);v.x+=position.x*iA.w;}else{v=viewMatrix*vec4(p,1.);v.xy+=position.xy*iA.w;}gl_Position=projectionMatrix*v;if(iB.a<.004)gl_Position=vec4(0.,0.,-9.,1.);}`;
const FFX = PRE + `uniform float uOut;in vec2 vU;in vec4 vC;flat in int vT;layout(location=0) out vec4 oC;void main(){float d=length(vU),a=0.;if(vT==0){a=exp(-(d-.86)*(d-.86)*169.)+.16*smoothstep(1.,.2,d);}else if(vT==1){float h=vU.y*.5+.5;a=pow(max(1.-abs(vU.x),0.),1.6)*pow(max(1.-h,0.),1.3)*smoothstep(0.,.04,h);}else if(vT==2){a=pow(max(1.-d,0.),3.)+max(0.,1.-abs(vU.x)*14.)*max(0.,1.-abs(vU.y))*.8+max(0.,1.-abs(vU.y)*14.)*max(0.,1.-abs(vU.x))*.8;}else a=pow(max(1.-d*d,0.),2.);vec3 c=vC.rgb*a*vC.a;oC=vec4(uOut<.5?c:pow(max(c,vec3(0.)),vec3(.6))*.7,0.);}`;
// 光の川：道を流れる、さいふの合計。太さと明るさ＝流れるお金の量。aF=[行き先までの道のり, 横 −1〜1, 強さ, 行き先]
const VRV = PRE + `in vec3 position;in vec4 aF;uniform mat4 viewMatrix,projectionMatrix;out vec4 vF;void main(){vF=aF;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const FRV = PRE + `uniform float uOut,uT,uRv;uniform vec4 uRk;in vec4 vF;layout(location=0) out vec4 oC;void main(){float s=max(1.-abs(vF.y),0.),q=s*s*(3.-2.*s),w=fract(vF.x*.30+uT*.42+vF.w*.37),w2=fract(vF.x*.30+uT*.42+vF.w*.37+.5);float d=exp(-w*3.6)+.6*exp(-w2*5.);vec3 k0=vF.w<.5?vec3(1.,.16,.07):vec3(1.,.42,.06),k1=vF.w<.5?vec3(1.,.42,.22):vec3(1.,.70,.24);vec3 c=mix(k0,k1,q*clamp(vF.z,0.,1.))*q*(.24+1.0*d*q)*vF.z*uRv;if(uRk.x>.01){float n=1.-step(abs(vF.w-uRk.y),.5);vec3 b=c.r*mix(vec3(.16,.62,1.),vec3(.75,.95,1.),q*d)*n;c=mix(c,vF.w<.5?c*1.4:b,uRk.x);}oC=vec4(uOut<.5?c:pow(max(c,vec3(0.)),vec3(.6))*.6,0.);}`;
// 札と数字（仕上げのあとに、画面の上へ）。iA=[x,y,はば,高さ]（px） iB=[絵の場所の番号, うすさ, 大きさ, 0]
const VLB = PRE + `in vec3 position;in vec4 iA,iB,iC;uniform vec2 uPxl;out vec2 vU;out float vA;void main(){vec2 q=position.xy*.5+.5;vU=mix(iC.xy,iC.zw,q);vA=iB.y;vec2 p=iA.xy+position.xy*.5*iA.zw*iB.z;gl_Position=vec4(p.x/uPxl.x*2.-1.,1.-p.y/uPxl.y*2.,0.,1.);if(iB.y<.01)gl_Position=vec4(0.,0.,-9.,1.);}`;
const FLB = PRE + `uniform sampler2D uL;in vec2 vU;in float vA;layout(location=0) out vec4 oC;void main(){vec4 t=texture(uL,vU);oC=t*vA;}`;
const FN = PRE + 'layout(location=0) out vec4 oC;void main(){oC=vec4(1.);}';
export function mats(D) {
  const { U, raw } = D, m = {}, st = FST.replace('uTR2()', 'uTb').replace('uniform vec3 uGr;', 'uniform vec3 uGr;uniform float uTb;'); U.uTb = u(0); m.town = raw(VST, st, { side: THREE.DoubleSide }); const I = (d, q = {}) => raw(VSI, FSI, { defines: { [d]: 1, ...(q.defines || {}) }, side: THREE.DoubleSide }); m.tree = I('TREE'); m.car = I('CAR'); m.train = I('TRAIN'); m.man = I('MAN'); m.coin = I('COIN'); m.stream = I('COIN', { defines: { STREAM: 1 } });
  const add = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation, depthWrite: false, side: THREE.DoubleSide }; m.halo = raw(VSI, FHA, { ...add, defines: { COIN: 1, HALO: 1 } }); m.halo2 = raw(VSI, FHA, { ...add, defines: { COIN: 1, HALO: 1, STREAM: 1 } });
  m.fx = raw(VFX, FFX, add); m.river = raw(VRV, FRV, add); m.lm = raw(VLM, FLM, { ...add, depthTest: false }); D.uL = u(null); D.uPxl = u(new THREE.Vector2(1, 1)); m.lab = raw(VLB, FLB, { ...mix2, depthTest: false, side: THREE.DoubleSide }, { uL: D.uL, uPxl: D.uPxl });
  const dp = { colorWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 4 }; m.dT = raw(VST, FN, dp); m.dI = raw(VSI, FN, { ...dp, defines: { TREE: 1 } }); return m;
}
