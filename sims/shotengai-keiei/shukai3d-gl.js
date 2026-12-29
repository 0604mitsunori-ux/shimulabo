// 総会の3D：シェーダー。灯りは、天井の蛍光灯6つ（長い管）を式で計算する。人の体も、床も、パイプいすの鉄も、同じ灯りを読む
//  物と人の下の影＝真上から見た深さの絵（uTo）。鉄・床・窓のうつりこみ＝部屋の箱に光線を当てて、天井の管を読む
import { THREE, T } from './hito3d-geo.js';
import { K, R, LAMPS } from './shukai3d-room.js';
import { V3, V4, u, PRE, TONE, mix2 } from './hito3d-dai.js';
const f = x => { const s = String(+(+x).toFixed(4)); return /[.e]/.test(s) ? s : s + '.'; };
export const addU = U => Object.assign(U, {
  uTex: u(null), uE: u(null), uLa: u(LAMPS.map(([x, z]) => V4(x, R.h - .11, z, 2.2))), uLv: u(null), uLm: u(2.2), uLc: u(V3(1, .985, .90)), uA0: u(V3()), uA1: u(V3()), uCe: u(V3()), uWa: u(V3()), uFl: u(V3()), uWi: u(V3()), uSun: u(V3(-.8, .3, .2)), uSC: u(V3()),
  uTo: u(null), uTM: u(new THREE.Matrix4()), uTR: u(V4(1, 1, 1, 0)), uSk0: u(V3()), uSk1: u(V3()), uOa: u(V3()), uRg: u(V3()), uNi: u(1), uBox: u(0), uSei: u(0), uYk: u(0), uFn: u(0), uHa: u(new THREE.Vector2()), uBe: u(0),
});
const NAMES = ['uLv', 'uLm', 'uLc', 'uA0', 'uA1', 'uCe', 'uWa', 'uFl', 'uWi', 'uSun', 'uSC', 'uTo', 'uTM', 'uTR', 'uExp', 'uOut', 'uGrade'];
export const ROOM = `uniform sampler3D uLv;uniform float uLm;uniform vec3 uLc,uA0,uA1,uCe,uWa,uFl,uWi,uSun,uSC;uniform vec4 uTR;uniform mat4 uTM;
#ifndef LITE
uniform sampler2DShadow uTo;
#endif
#ifndef TP
#define TP 7
#endif
const vec3 B0=vec3(${f(R.x0)},0.,${f(R.z0)}),B1=vec3(${f(R.x1)},${f(R.h)},${f(R.z1)});
` + TONE + `
// 真上の灯りが、物や人でどれだけかくれるか
float topo(vec3 p,float R0){
#ifdef LITE
 return 1.;
#else
 vec3 q=(uTM*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);if(max(e.x,e.y)>.497||q.z>=1.||uTR.z<.5)return 1.;
 float a=ign(gl_FragCoord.yx+7.)*6.2832,k=0.;for(int i=0;i<TP;i++){float f=(float(i)+.5)/float(TP),g=a+float(i)*2.39996,r=mix(.04,R0,f);k+=textureLod(uTo,vec3(q.xy+vec2(cos(g),sin(g))*r*uTR.xy,q.z),0.);}return k/float(TP);
#endif
}
// 天井の管（6つ）からの光（部屋の中の24×11×30か所で、先に計算してある）。D=光のかたより（強さつき）
vec3 lamps(vec3 P,vec3 N,out vec3 D){vec4 q=textureLod(uLv,clamp((P-B0)/(B1-B0),0.,1.)*vec3(23./24.,10./11.,29./30.)+vec3(.5/24.,.5/11.,.5/30.),0.)*uLm;D=q.xyz;return uLc*max(dot(N,D)*.88+q.w*.12,0.);}
// 左の窓3つの、外の明るさ
vec3 wind(vec3 P,vec3 N){if(uWi.g<.06)return uWi*.12;float s=0.;for(int i=0;i<3;i++){vec3 L=vec3(B0.x-.05,1.48,-1.75+2.3*float(i))-P;float r=dot(L,L)+.3;L/=sqrt(r);s+=max(-L.x,0.)*max(dot(N,L)*.8+.2,0.)/r;}return uWi*s;}
float win(vec2 q,float b){float s=0.;for(int i=0;i<3;i++){float c=-1.75+2.3*float(i),d=abs(q.x-c);s+=smoothstep(1.0+b,1.0-b,d)*smoothstep(0.,.03+b,d-.02+b*.7);}return s*smoothstep(.95-b,.95+b,q.y)*smoothstep(2.0+b,2.0-b,q.y);}
// 窓から、ななめに入る日
float sunp(vec3 P){if(uSC.r<=0.||uSun.x>-.02)return 0.;float t=(B0.x-P.x)/uSun.x;vec3 Q=P+uSun*t;return win(Q.zy,.012+t*.012);}
vec3 ceilc(vec2 q,float b){vec2 d=vec2(abs(abs(q.x)-1.75),q.y-.75);d.y=abs(d.y-3.1*clamp(floor(d.y/3.1+.5),-1.,1.));float m=smoothstep(.095+b,.095-b*.95,d.x)*smoothstep(.64+b,.64-b,d.y)*(.095/(.095+b*.50))*(.64/(.64+b*.25));return uCe+uLc*(uLm*4.6*m);}
// 部屋の箱の、その向きに見える明るさ
vec3 renv(vec3 P,vec3 D,float ro){vec3 iR=1./(D+vec3(D.x<0.?-1e-4:1e-4,D.y<0.?-1e-4:1e-4,D.z<0.?-1e-4:1e-4)),t3=max((B0-P)*iR,(B1-P)*iR);float t=max(.01,min(t3.x,min(t3.y,t3.z)));vec3 Q=P+D*t;float b=.012+ro*t*.42;
 if(t3.y<=t3.x&&t3.y<=t3.z){if(D.y>0.)return ceilc(Q.xz,b);float w=min(min(Q.x-B0.x,B1.x-Q.x),min(Q.z-B0.z,B1.z-Q.z));return uFl*(.55+.45*smoothstep(0.,1.2,w));}
 float h=smoothstep(.88-b,.88+b,Q.y);vec3 c=mix(uFl*.55,uWa*(.72+.28*smoothstep(2.8,1.6,Q.y)),h);if(t3.x<=t3.z&&D.x<0.){float m=win(Q.zy,b);c=mix(c,uWi*.55+vec3(.012,.016,.022),m*.9);}return c;}
vec4 fin2(vec3 c,float a){return fin(c,a);}
`;
const COM = PRE + 'uniform vec3 uCam;uniform float uT;uniform sampler2DArray uTex;uniform sampler2D uE;layout(location=0) out vec4 oC;\n' + ROOM + `
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 alb,float ro,float me,float sg,out float tp){vec3 D;vec3 l=lamps(P,N,D);tp=topo(P+N*.03+vec3(0.,.012,0.),mix(.36,.16,sg));float up=clamp(N.y*.5+.70,0.,1.),lo=mix(1.,.10+.90*tp,up);
 vec3 q=min(P-B0,B1-P);float ed=(.55+.45*smoothstep(0.,.55,q.x+step(.6,abs(N.x))))*(.55+.45*smoothstep(0.,.55,q.z+step(.6,abs(N.z))))*(.62+.38*smoothstep(0.,.45,P.y+step(.6,abs(N.y))));
 vec3 amb=mix(uA1,uA0,N.y*.5+.5)*ed*mix(.42,1.,tp),d=l*lo*mix(.80,1.,ed)+amb+wind(P,N)*mix(.55,1.,tp);float sn=sunp(P)*max(dot(N,uSun),0.);d+=uSC*sn;
 vec3 f0=mix(vec3(.04),alb,me);float nv=clamp(dot(N,V),0.,1.);vec3 F=f0+(max(vec3(1.-ro),f0)-f0)*pow(1.-nv,5.),c=alb*(1.-me)*d;
 if(ro<.62||me>.3){vec3 R=reflect(-V,N);c+=renv(P,R,ro)*F*mix(.30,1.,tp)*(1.-ro*.35)*mix(.7,1.,ed);}
 {float L=length(D);vec3 k=D/max(L,1e-3),H=normalize(k+V);float a=max(ro*ro,.10),n=max(dot(N,H),0.),z=n*n*(a*a-1.)+1.;c+=uLc*L*max(dot(N,k),0.)*F*min(a*a/(3.14*z*z),5.)*.22*lo;}
 return c;}
`;
// 動く部品：時計の針・扇風機・やかんのふた・ベル
const MOVE = `
vec3 rot(vec3 p,vec3 c,vec3 a,float g){p-=c;float s=sin(g),k=cos(g);return c+p*k+cross(a,p)*s+a*dot(a,p)*(1.-k);}
bool mv(int k,int id,inout vec3 p,inout vec3 n){
 if(k==${K.HARI}){float a=id==0?uHa.x:uHa.y;vec3 l=vec3(-p.x,p.y,${f(R.z1)}-p.z);l=vec3(l.x*cos(a)+l.y*sin(a),-l.x*sin(a)+l.y*cos(a),l.z+(id==0?.076:.082));p=vec3(-(l.x+.10),l.y+1.60,${f(R.z1)}-l.z);}
 else if(k==${K.FAN}){vec3 A=vec3(-cos(.25),-sin(.25),0.),C=vec3(${f(R.x1 - .28)},2.28,1.95);p=rot(p,C,A,uFn);n=rot(n+C,C,A,uFn)-C;}
 else if(k==${K.YAK}){if(id==1){float w=uYk*(.5+.5*sin(uT*31.))*(.6+.4*sin(uT*47.));p.y+=.012*w;p.x+=.004*uYk*sin(uT*53.);}p.xz+=.0012*uYk*vec2(sin(uT*61.),cos(uT*57.));}
 else if(k==${K.BELL}){p.x+=.0025*uBe*sin(uT*70.);}
 else if(k==${K.BOX}&&uBox<.5)return false;return true;}\n`;
const VS = PRE + `in vec3 position;in vec4 aN,aC,aM,aG;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform float uT,uFn,uYk,uBe,uBox;uniform vec2 uHa;
#ifdef INST
in vec4 aI;in vec4 aJ;
#endif
invariant gl_Position;out vec3 vP,vN,vC,vG;out vec2 vU;out vec4 vM;out vec2 vK;` + MOVE + `void main(){int k=int(aM.w*255.+.5);vec3 p=position,n=aN.xyz;vC=pow(aC.rgb,vec3(2.2));vG=vec3(aG.x,aG.z/255.,aG.w/255.);
#ifdef INST
 if(aI.w<.5){gl_Position=vec4(0.,0.,-9.,1.);return;}{float a=aJ.x;p.yz=vec2(p.y*cos(a)-p.z*sin(a),p.y*sin(a)+p.z*cos(a));p.y+=aJ.y;n.yz=vec2(n.y*cos(a)-n.z*sin(a),n.y*sin(a)+n.z*cos(a));float b=aI.z,s=sin(b),c=cos(b);p=vec3(p.x*c+p.z*s+aI.x,p.y,-p.x*s+p.z*c+aI.y);n=vec3(n.x*c+n.z*s,n.y,-n.x*s+n.z*c);if(aM.y<.3)vC*=mix(vec3(1.),vec3(aJ.z,aJ.z*.5+.5,aJ.w),.9);}
#else
 if(!mv(k,int(aG.x+.5),p,n)){gl_Position=vec4(0.,0.,-9.,1.);return;}
#endif
 vP=p;vN=n;vU=uv;vK=vec2(aC.w*255.,float(k));vM=vec4(aM.x,aM.y,aN.w*.03,aM.z*4.);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FS = COM + `uniform vec4 uLa[6];uniform vec3 uSk0,uSk1,uOa,uRg;uniform float uNi,uSei;in vec3 vP,vN,vC,vG;in vec2 vU;in vec4 vM;in vec2 vK;
float h1(float n){return fract(sin(n*12.9898)*43758.5453);}
float sg(vec2 p,vec2 a,vec2 b,float r){vec2 d=b-a,q=p-a;float h=clamp(dot(q,d)/dot(d,d),0.,1.);return length(q-d*h)-r*(1.-.25*h);}
// 正の字を、1画ずつ
float sei(vec2 q,float n){q.x*=8.;float i=floor(q.x),k=n-i*5.;q.x=fract(q.x);q=(q-.5)*vec2(1.,1.18);float j=h1(i+3.)-.5;q.x+=j*.05;q.y+=(h1(i+9.)-.5)*.06;float d=9.,w=.030;for(int s=0;s<5;s++){float g=clamp(k-float(s),0.,1.);if(g<=0.)break;vec2 a,b;if(s==0){a=vec2(-.31,.35);b=vec2(.31,.37);}else if(s==1){a=vec2(.02,.36);b=vec2(.01,-.35);}else if(s==2){a=vec2(.03,.03);b=vec2(.27,.045);}else if(s==3){a=vec2(-.22,.08);b=vec2(-.23,-.35);}else{a=vec2(-.36,-.36);b=vec2(.37,-.35);}d=min(d,sg(q,a,mix(a,b,g),w));}return d;}
void main(){int k=int(vK.y+.5),ly=int(vK.x+.5);vec3 V=uCam-vP;float d=length(V);V/=d;vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec4 t=vec4(1.,1.,1.,.5);
 if(k==${K.PIC})t=texture(uE,vU);else if(ly>0)t=texture(uTex,vec3(vU,float(ly)));vec3 alb=vC*(k==${K.PIC}?pow(t.rgb,vec3(2.2)):t.rgb);float ro=vM.x,me=vM.y,ht=t.a;
 if(k==${K.LAMP}){oC=fin(uLc*uLa[int(vG.x+.5)].w*(3.4+1.6*abs(dot(N,V))),1.);return;}
 if(k==${K.SKY}){float h=clamp((vP.y+4.)/30.,0.,1.);vec3 c=mix(uSk1,uSk0,pow(h,.6));vec4 z=texture(uTex,vec3(vP.zy*vec2(.018,.045),${T.noise}.));c*=.85+.4*smoothstep(.42,.75,z.r)*(1.-h);oC=fin(c,1.);return;}
 if(k==${K.ROOF}){float a=vU.x*22.,z=vU.y/1.5,e=min(abs(fract(a)-.5),abs(fract(z)-.5));vec4 n=texture(uTex,vec3(vP.zy*.12,${T.noise}.));float q=h1(floor(a)*7.+floor(z)*3.1),le=exp(-pow((fract(vP.z/6.+.2)-.5)*3.2,2.));vec3 c=uRg*(.30+1.0*le)*(.55+.45*n.r)*(.75+.25*q)*(.45+.55*smoothstep(-2.2,.4,vP.y+n.g*.8))+uOa*vC*(.30+.5*max(N.y,0.))*(.7+.4*n.b);c*=.55+.45*smoothstep(.06,.16,e*1.+.10);oC=fin(c,1.);return;}
 if(k==${K.WIN}){float on=step(t.b,.34+.16*h1(floor(vG.z*8.)))*uNi;vec3 g=mix(uSk1*.35,vec3(1.,.72,.40)*(1.0+1.2*fract(t.b*37.)),on),c=mix(vC*t.r*uOa*(.45+.55*max(N.x,0.)),g,step(.6,abs(N.x))*t.g);oC=fin(c,1.);return;}
 if(k==${K.OUT}){vec3 c=alb*(uOa*(.5+.5*max(N.y,0.))+uRg*(.10*max(-N.y,0.)+.55*step(.75,vM.x)*step(vM.x,.85)));oC=fin(c,1.);return;}
 vec4 z=texture(uTex,vec3(vec2(vP.x+vP.z*.83,abs(N.y)>.6?vP.z-vP.x*.31:vP.y)*.16,${T.noise}.));float sgm=0.,rf=0.;
 if(k==${K.FLOOR}){   // 古い板の床。1枚はば15cm、長さ1.8m。人の通る所は、つやが消えている
  float bx=vP.x/.152,i=floor(bx),o=h1(i)*1.8,L=(vP.z+o)/1.82,j=floor(L),q=h1(i*3.1+j*17.7);vec2 e=vec2(min(fract(bx),1.-fract(bx))*.152,min(fract(L),1.-fract(L))*1.82);vec2 w2=vec2(fwidth(vP.x),fwidth(vP.z))+1e-4;float se=1.-smoothstep(.0008,.0022+w2.x*.8,e.x)*smoothstep(.0008,.0022+w2.y*.8,e.y),fd=clamp(1.5-w2.x*60.,0.,1.);t=texture(uTex,vec3(vP.z*.55+q*7.,vP.x*1.6+i*.37,${T.ita}.));
  alb=vC*t.rgb*(.80+.36*q)*mix(vec3(1.),vec3(1.07,.96,.84),h1(q*91.));float wr=smoothstep(1.05,.25,abs(vP.x-.25))*smoothstep(4.8,3.,vP.z)*.7+.5*smoothstep(.55,.8,z.r);alb=mix(alb,alb*vec3(1.10,1.07,1.0)+.02,wr*.35);alb*=1.-.72*se*mix(.35,1.,fd);rf=clamp(.30+.22*wr+(t.a-.5)*.20+.10*q,.16,.8);ro=.72;ht=t.a-se*1.5;}
 else if(k==${K.CEIL}){float s=smoothstep(.58,.80,z.r*.6+z.g*.4);alb*=1.-.16*s;}
 else if(k==${K.WALL}){float s=smoothstep(.55,.85,z.r*.55+z.b*.45+.18*smoothstep(1.9,2.7,vP.y));alb*=mix(vec3(1.),vec3(.86,.80,.68),s*.7);}
 else if(me<.3&&k!=${K.PIC})alb*=.90+.20*z.r;
 if(k==${K.SEI}){float q=sei(vU,uSei),w=fwidth(vU.x)*8.+.004,a=smoothstep(w,-w*.3,q);alb=mix(vec3(.915,.93,.905),vC,a*(.80+.2*z.b));}
 if(k==${K.CLOTH}){sgm=1.;N=normalize(N+vec3(.35,.25,0.));}
#ifndef LITE
 if(vM.z>.0001){vec3 dx=dFdx(vP),dy=dFdy(vP),a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a),hx=dFdx(ht),hy=dFdy(ht);vec3 g=sign(de)*(hx*a+hy*b),N1=normalize((abs(de)+1e-9)*N-vM.z*.5*g);N=normalize(mix(N,N1,clamp(1.6-length(dx+dy)*45.,0.,1.)));}
#endif
 float tp;vec3 c=lit(vP,N,V,alb,ro,me,sgm,tp);if(k==${K.CLOTH})c+=alb*(uWi*.10+uSC*.10*max(-uSun.x,0.))*smoothstep(.0,.5,win(vP.zy,.2));
 if(k==${K.FLOOR}){vec3 R0=reflect(-V,normalize(mix(N,vec3(0.,1.,0.),.90)));float nv=clamp(V.y,0.,1.),F=.03+.55*pow(1.-nv,4.);vec3 e=renv(vP,R0,rf*.16);c=c*(1.-F*.5)+e*F*(.10+.90*tp)*(1.-.45*rf);}
 oC=fin(c,1.);}`;
const FG = COM + `uniform vec3 uSk1;in vec3 vP,vN,vC,vG;in vec2 vU;in vec4 vM;in vec2 vK;void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;float nv=clamp(dot(N,V),0.,1.),F=.06+.94*pow(1.-nv,5.);vec4 z=texture(uTex,vec3(vec2(vP.z,vP.y)*.6,${T.noise}.));vec3 c=renv(vP+N*.02,reflect(-V,N),.012)*F*1.2+uWa*.018*smoothstep(.45,.8,z.r)+uWi*.02;float a=clamp(F+.05,0.,.9);if(uOut<.5)oC=vec4(min(c,vec3(30.)),a);else oC=vec4(tone(c)*.8,a);}`;
const FN = PRE + 'layout(location=0) out vec4 oC;void main(){oC=vec4(1.);}';
// 絵の板（ギイ・ゆげ・ベルの線・ZZ）。aS=[横,たて,大きさ,うすさ] aT=[絵の番号, 回転]
const VB = PRE + 'in vec3 position,aP;in vec4 aS;in vec2 aT;uniform mat4 viewMatrix,projectionMatrix;out vec3 vQ;out vec2 vU;void main(){vec4 v=viewMatrix*vec4(aP,1.);vec2 q=position.xy;float c=cos(aT.y),s=sin(aT.y);q=vec2(q.x*c-q.y*s,q.x*s+q.y*c);v.xy+=q*aS.xy*aS.z;v.z+=.25;vU=position.xy*.5+.5;vQ=vec3(aT.x,aS.w,0.);gl_Position=projectionMatrix*v;if(aS.w<.004)gl_Position=vec4(0.,0.,-9.,1.);}';
const FB = PRE + TONE + `uniform sampler2D uSp;in vec3 vQ;in vec2 vU;layout(location=0) out vec4 oC;void main(){vec2 u=vec2((mod(vQ.x,4.)+vU.x)*.25,(floor(vQ.x/4.)+1.-vU.y)*.25);vec4 t=texture(uSp,u);float a=t.a*vQ.y;if(a<.004)discard;vec3 c=pow(t.rgb/max(t.a,.01),vec3(2.2))*1.05;oC=uOut<.5?vec4(c*a,a):vec4(tone(c)*a,a);}`;
export const mats = D => {
  const { U, raw } = D, m = {}; m.room = raw(VS, FS, { side: THREE.DoubleSide }); m.isu = raw(VS, FS, { defines: { INST: 1 }, side: THREE.DoubleSide }); m.glass = raw(VS, FG, { ...mix2, side: THREE.DoubleSide });
  D.uSp = u(null); m.ita = raw(VB, FB, { ...mix2, depthTest: true }, { ...U, uSp: D.uSp }); return m;
};
export const VSD = inst => PRE + `in vec3 position;in vec4 aM,aG;uniform mat4 viewMatrix,projectionMatrix;uniform float uT,uFn,uYk,uBe,uBox;uniform vec2 uHa;
#ifdef INST
in vec4 aI;in vec4 aJ;
#endif
` + MOVE + `void main(){int k=int(aM.w*255.+.5);vec3 p=position,n=vec3(0.,1.,0.);if(k==${K.OUT}||k==${K.WIN}||k==${K.ROOF}||k==${K.SKY}||k==${K.CEIL}||k==${K.LAMP}){gl_Position=vec4(0.,0.,-9.,1.);return;}
#ifdef INST
 if(aI.w<.5){gl_Position=vec4(0.,0.,-9.,1.);return;}float a=aJ.x;p.yz=vec2(p.y*cos(a)-p.z*sin(a),p.y*sin(a)+p.z*cos(a));p.y+=aJ.y;float b=aI.z,s=sin(b),c=cos(b);p=vec3(p.x*c+p.z*s+aI.x,p.y,-p.x*s+p.z*c+aI.y);
#else
 if(!mv(k,int(aG.x+.5),p,n)){gl_Position=vec4(0.,0.,-9.,1.);return;}
#endif
 gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
export const depthMat = (D, inst) => D.raw(VSD(inst), FN, { colorWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1.5, polygonOffsetUnits: 3, ...(inst ? { defines: { INST: 1 } } : {}) });
// 人（hito3d）に、同じ部屋の灯りを当てる
export const hitoLight = U => ({
  glsl: '#define HITO 1\n#define TP 5\n' + ROOM + `
void hLight(vec3 P,vec3 N,vec3 V,out vec3 d,out vec3 k,out vec3 kc){vec3 D;vec3 l=lamps(P,N,D);float tp=topo(P+vec3(0.,.09,0.)+N*.05,.20),L=length(D);k=D/max(L,1e-3);vec3 q=min(P-B0,B1-P);float ed=smoothstep(-.1,.6,min(q.x,q.z)+.2)*(.45+.55*smoothstep(0.,.9,P.y));
 d=l*mix(.34,1.,tp)+mix(uA1,uA0,N.y*.5+.5)*mix(.55,1.,ed)*mix(.6,1.,tp)+wind(P,N);kc=uLc*L*mix(.35,1.,tp);float sn=sunp(P);if(sn>0.){d+=uSC*sn*max(dot(N,uSun),0.);if(uSC.r*sn>kc.r){k=uSun;kc=uSC*sn;}}
 if(vQ.y>.5){float g=dot(d,vec3(.30,.58,.12)),r=dot(kc,vec3(.30,.58,.12));d=mix(d,vec3(g)*vec3(1.03,1.,.96),.72)*1.16+vec3(.030,.026,.022)*uLm;kc=mix(kc,vec3(r),.5);}}
vec3 hEnv(vec3 P,vec3 D,float ro){return ro>.5?mix(uFl,uCe,D.y*.5+.5)*1.2:renv(P,D,ro);}
vec3 hOut(vec3 c,vec3 P){return uOut<.5?min(c,vec3(40.)):tone(c);}\n`,
  uniforms: () => Object.fromEntries(NAMES.map(n => [n, U[n]])),
});

export function lampVol() { const [X, Y, Z] = [24, 11, 30], d = new Uint16Array(X * Y * Z * 4), h = THREE.DataUtils.toHalfFloat, W = [1, .97, 1.02, .95, .88, 1]; let o = 0; for (let k = 0; k < Z; k++) for (let j = 0; j < Y; j++) for (let i = 0; i < X; i++) { const x = R.x0 + (R.x1 - R.x0) * i / (X - 1), y = R.h * j / (Y - 1), z = R.z0 + (R.z1 - R.z0) * k / (Z - 1), D = [0, 0, 0]; let s = 0; LAMPS.forEach(([lx, lz], n) => { for (let q = -2; q <= 2; q++) { const a = lx - x, b = R.h - .11 - y, c = lz + q * .26 - z, r2 = a * a + b * b + c * c + .10, r = Math.sqrt(r2), e = W[n] * .2 * (.16 + .84 * Math.max(b / r, 0)) / r2; s += e; D[0] += a / r * e; D[1] += b / r * e; D[2] += c / r * e; } }); d[o++] = h(D[0]); d[o++] = h(D[1]); d[o++] = h(D[2]); d[o++] = h(s); }
  const t = new THREE.Data3DTexture(d, X, Y, Z); t.format = THREE.RGBAFormat; t.type = THREE.HalfFloatType; t.minFilter = t.magFilter = THREE.LinearFilter; t.wrapS = t.wrapT = t.wrapR = THREE.ClampToEdgeWrapping; t.unpackAlignment = 4; t.needsUpdate = true; return t; }
