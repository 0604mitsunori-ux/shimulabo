// 福引の質感：あめ色の木・真ちゅう・赤いフェルト・つやの玉（となりの玉・箱・受け皿が、本当に映りこむ）・アクリル板・紙・ちょうちんの灯り
import { THREE } from '/sims/shotengai-keiei/hito3d-geo.js';
import { V3, V4, u, PRE as PRE0, TONE, mix2 } from '/sims/shotengai-keiei/hito3d-dai.js';
import { D } from './fukubiki-tama.js';
const PRE = PRE0 + 'precision highp samplerCube;\n', f = x => { const s = String(+(+x).toFixed(5)); return /[.e]/.test(s) ? s : s + '.'; };
export const NP = 9;   // 動く部品の数：0=止まった物 1=箱 2=机の手前のへり 3・4=ちょうちん 5=台 6=鐘 7=受け皿 8=札
export const addU = U => Object.assign(U, {
  uL: u(V3(-.46, .74, .62).normalize()), uKC: u(V3(3.3, 2.62, 1.78)), uRL: u(V3(.72, .34, -.62).normalize()), uRC: u(V3(1.5, .62, .20)), uAm: u(V4(0, 1.2, 1, 1)), uEnv: u(null), uSh: u(null), uSM: u(new THREE.Matrix4()), uSr: u(.002), uNz: u(null), uBo: u(null), uBr: u(V4(-2.9, -1.3, 1 / 7.4, 1 / 7.4)),
  uW: u(null), uAt: u(null), uPa: u(Array.from({ length: NP }, () => new THREE.Matrix4())), uNb: u(null), uMk: u(null), uPal: u(Array.from({ length: 7 }, () => V3())), uMc: u(Array.from({ length: 7 }, () => V3())), uWd: u([V4(), V4()]), uKm: u(V4(1.36, 3.4, .06, 5)), uCh: u(null), uLn: u(Array.from({ length: 7 }, () => V4(0, 0, 1, 0))), uAk: u(1), uCf: u(V4(-1, 0, 0, 0)), uYa: u(V4(0, 0, 0, 0)), uTx: u(V4(-2, -1, 1e5, 2e5)), uBk: u(V4(0, 0, 0, 0)) });
const LIT = TONE + `uniform vec3 uCam,uL,uKC,uRL,uRC;uniform vec4 uAm,uBr;uniform float uT,uSr,uAk;uniform samplerCube uEnv;uniform highp sampler2DShadow uSh;uniform mat4 uSM;uniform sampler2D uNz,uBo;
float shad(vec3 p,vec3 N){vec3 q=(uSM*vec4(p+N*.014+uL*.004,1.)).xyz;if(q.z>=1.||max(abs(q.x-.5),abs(q.y-.5))>.497)return 1.;
#ifdef LITE
 return textureLod(uSh,q,0.);
#else
 float a=ign(gl_FragCoord.xy)*6.2832,c=cos(a),d=sin(a),s=0.;mat2 m=mat2(c,d,-d,c)*uSr;s=textureLod(uSh,vec3(q.xy+m*vec2(.92,.18),q.z),0.)+textureLod(uSh,vec3(q.xy+m*vec2(-.18,.92),q.z),0.)+textureLod(uSh,vec3(q.xy+m*vec2(-.92,-.18),q.z),0.)+textureLod(uSh,vec3(q.xy+m*vec2(.18,-.92),q.z),0.);if(s<.01||s>3.99)return s*.25;
 s+=textureLod(uSh,vec3(q.xy+m*vec2(.35,.42),q.z),0.)+textureLod(uSh,vec3(q.xy+m*vec2(-.42,.35),q.z),0.)+textureLod(uSh,vec3(q.xy+m*vec2(-.35,-.42),q.z),0.)+textureLod(uSh,vec3(q.xy+m*vec2(.42,-.35),q.z),0.);return s*.125;
#endif
}
float fall(vec3 P){vec2 d=(P.xz-uAm.xy)*vec2(.80,.86);return .26+.74*smoothstep(6.6,1.2,length(d));}
vec3 amb(vec3 n){return textureLod(uEnv,n,5.).rgb*uAm.z;}
vec3 env(vec3 r,float ro){return textureLod(uEnv,r,ro*6.5).rgb*uAm.w;}
float ggx(float nh,float ro){float a=max(ro*ro,.004),z=nh*nh*(a*a-1.)+1.;return a*a/(3.1416*z*z);}
float blob(vec2 p){vec2 q=(p-uBr.xy)*uBr.zw;return max(abs(q.x-.5),abs(q.y-.5))<.499?textureLod(uBo,q,0.).r:1.;}
vec3 shade(vec3 P,vec3 N,vec3 Nc,vec3 V,vec3 alb,float ro,float me,float co,float oc,float bo){float nl=dot(N,uL),sh=nl>0.?shad(P,N):0.,g=fall(P);nl=max(nl,0.);
 vec3 d=amb(N)*oc*bo*mix(.5,1.,g)+uKC*nl*sh*g*mix(1.,bo,.35)+uRC*max(dot(N,uRL)*.75+.25,0.)*oc*bo,c=alb*(1.-me)*d,H=normalize(uL+V);
 if(me>0.){vec3 R=reflect(-V,N);float nv=clamp(dot(N,V),0.,1.);vec3 F=alb+(1.-alb)*pow(1.-nv,5.);c+=me*F*(env(R,ro)*oc*bo+uKC*g*sh*min(ggx(max(dot(N,H),0.),ro),16.)*nl*.25+uRC*min(ggx(max(dot(N,normalize(uRL+V)),0.),ro+.12),6.)*.25*oc+alb*(amb(N)*.42*oc+uKC*nl*sh*g*.20));}
 if(co>0.){float nv=clamp(dot(Nc,V),0.,1.),F=(.04+.96*pow(1.-nv,5.))*co;vec3 R=reflect(-V,Nc);c=c*(1.-F)+F*env(R,ro)*oc*bo+uKC*g*sh*F*min(ggx(max(dot(Nc,H),0.),ro),70.)*max(dot(Nc,uL),0.)*.25;}return c;}
`;
// ---- 木・金具・布など（1つの形にまとめて描く。動く部品は uPa の行列で）
const VM = PRE + `in vec3 position;in vec4 aN,aC,aM,aG;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix,uPa[${NP}];invariant gl_Position;out vec3 vP,vN,vC,vL;out vec2 vU;out vec4 vM;flat out ivec3 vT;
void main(){int k=int(aM.w*255.+.5);vec4 p=uPa[k]*vec4(position,1.);vP=p.xyz;vL=position;vN=mat3(uPa[k])*aN.xyz;vU=uv;vC=pow(aC.rgb,vec3(2.2));vM=vec4(aM.x,aM.y,aM.z*4.,1.-aG.z/255.);vT=ivec3(int(aC.w*255.+.5),k,int(aG.x+.5));gl_Position=projectionMatrix*viewMatrix*p;}`;
const HD = `in vec3 vP,vN,vC,vL;in vec2 vU;in vec4 vM;flat in ivec3 vT;layout(location=0) out vec4 oC;
float sq(float x,float w){w=max(w,1e-4);float a=x-.5*w,b=x+.5*w;return clamp(((floor(b)*.5+min(fract(b),.5))-(floor(a)*.5+min(fract(a),.5)))/w,0.,1.);}
#define ZN(S,K,O) textureGrad(uNz,vL.S*(K)+(O),Lx.S*(K),Ly.S*(K))
`;
const FM = PRE + LIT + `uniform sampler2D uW,uAt;` + HD + `
void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 Nc=N,alb=vC,em=vec3(0.),Lx=dFdx(vL),Ly=dFdy(vL),px=dFdx(vP),py=dFdy(vP);vec2 Ux=dFdx(vU),Uy=dFdy(vU);float ro=vM.x,me=vM.y,oc=vM.w,co=0.,bo=1.,h=0.,hk=0.;int t=vT.x;float id=float(vT.z);
 if(t==1||t==7){   // 木：木目の色・こまかなすじ・うるしのつや
  bool f=t==7;vec2 q=(f?vL.xy*.62:vU)+vec2(id*.377,id*.613);vec4 w=textureGrad(uW,q,f?Lx.xy*.62:Ux,f?Ly.xy*.62:Uy),nz=ZN(xy,.55,id*.13);alb=vC*mix(vec3(.36,.23,.14),vec3(1.10,1.05,1.),w.r)*(.86+.28*w.g)*(.88+.24*nz.r);h=w.b;hk=.0032;co=step(ro,.6)*(.75+.5*w.a);ro=max(.07,ro+(w.a-.5)*.10+(nz.g-.5)*.08);
  if(f){float m=textureGrad(uAt,vU,Ux,Uy).r;alb=mix(alb,vec3(.60,.030,.014)*(.8+.4*w.g),m*.96);ro=mix(ro,.22,m);}
  if(vT.z>=60&&vT.z<100&&vT.y==1)em=vC*vec3(.52,.27,.10)*(.45+.55*smoothstep(1.1,.1,length(vL.xy-vec2(.25,${f(D.HY - .35)}))));}
 else if(t==2){   // 赤いフェルト：毛なみのむらと、壁ぎわのかげ
  vec4 a=ZN(xz,1.15,0.),b=ZN(xz,4.1,.3);alb*=(.62+.44*a.g+.34*(b.b-.5)+.24*(a.r-.5));alb.gb+=vec2(.010,.006)*a.b;N=normalize(N+vec3(a.r-.5,0.,a.a-.5)*.55+vec3(b.r-.5,0.,b.g-.5)*.30);float wa=min(${f(D.TX)}-abs(vL.x),min(vL.z-(${f(D.T0)}),${f(D.T1)}-vL.z));if(vN.y>.5)oc*=.40+.60*smoothstep(-.02,.30,wa);float r=1.-clamp(dot(N,V),0.,1.);em=vC*pow(r,2.6)*1.1*(uKC*.22+amb(N));bo=blob(vP.xz);}
 else if(t==3){vec4 a=ZN(xy,.55,id*.13);ro=clamp(ro+(a.r-.5)*.22,.10,.7);alb*=mix(vec3(.62,.52,.40),vec3(1.),smoothstep(.18,.52,a.g));}
 else if(t==8){   // ちょうちん：中の灯りが、紙をすける
  float a=fract(vU.x+.5),y=vU.y,rb=.5+.5*cos(y*6.2832*11.);vec2 k2=vec2(3.1,1.45),d=vec2(a-.5,y-.5)*k2+.5,g1=vec2(fract(Ux.x+.5)-.5,Ux.y)*k2*.25,g2=vec2(fract(Uy.x+.5)-.5,Uy.y)*k2*.25;float m=vT.z>0&&d.x>.01&&d.x<.99&&d.y>.01&&d.y<.99?textureGrad(uAt,mix(vec2(.5,.75),vec2(.75,1.),d),g1,g2).r:0.;float nv=clamp(dot(N,V),0.,1.),g=.30+1.05*pow(nv,1.3);g*=mix(.55,1.,smoothstep(0.,.22,y)*smoothstep(1.,.78,y));vec3 k=vC*(1.-.93*m);float fl=.94+.06*sin(uT*7.+id*2.)*sin(uT*3.1+id);
  em=k*g*(.74+.26*rb)*vM.z*uAk*fl+vec3(1.,.42,.12)*vC.r*pow(nv,5.)*.55*vM.z*uAk*(1.-m);alb=k*.35;ro=.7;}
 else if(t==6){alb*=.92+.12*ZN(xz,8.,0.).b;if(vT.z>0){float m=textureGrad(uAt,vU,Ux,Uy).r;alb=mix(alb,vec3(.62,.05,.03),m*.9);}bo=blob(vP.xz);}
 else if(ro<.45){co=1.;ro=clamp(ro+(ZN(xy,4.,0.).r-.5)*.10,.05,.5);}
 if(vP.y<.22&&t!=2&&t!=6)bo=mix(blob(vP.xz),1.,smoothstep(.0,.22,vP.y));
 {float hx=dFdx(h),hy=dFdy(h);if(hk>0.){vec3 a=cross(py,N),b=cross(N,px);float de=dot(px,a);N=normalize((abs(de)+1e-9)*N-hk*sign(de)*(hx*a+hy*b));}}
 vec3 c=shade(vP,N,Nc,V,alb,ro,me,co,oc,bo)+em;oC=fin(c,1.);}`;
// ---- 机の布と、紅白の幕（画面のほとんどを占めるので、軽く）
const FT = PRE + LIT + `uniform vec4 uTx;` + HD + `
void main(){vec3 V=normalize(uCam-vP),N=normalize(vN),alb,em=vec3(0.),Lx=dFdx(vL),Ly=dFdy(vL);vec2 q=vP.xz/.36,w=vec2(fwidth(q.x),fwidth(q.y));int t=vT.x;float ro=.6,bo=1.,me=0.;
 if(t==4){   // 空色のギンガム
  float a=sq(q.x+.25,w.x),b=sq(q.y+.1,w.y),n=(a+b)*.46;vec4 k=ZN(xz,6.3,0.),y=ZN(xz,.15,.4);float g=max(1.-smoothstep(uTx.x,uTx.y,gl_FragCoord.x),smoothstep(uTx.z,uTx.w,gl_FragCoord.y));n=mix(n,.43,g*.80);alb=mix(vec3(.86,.83,.74),vec3(.055,.325,.52),n);alb=mix(alb,alb*.75+vec3(.20,.17,.10),g*.5);alb*=.90+.20*k.b;N=normalize(N+vec3(y.r-.5,0.,y.g-.5)*.30);bo=blob(vP.xz)*(.45+.55*smoothstep(-.10,.42,max(max(abs(vP.x)-.88,vP.z-1.13),-.6-vP.z)));}
 else if(t==5){float s=sq(vL.x/.92+.25,fwidth(vL.x)/.92);alb=mix(vec3(.86,.82,.72),vec3(.56,.022,.014),s)*(.88+.24*ZN(xy,5.,0.).b);alb*=.42+.58*smoothstep(-2.4,-.05,vL.y);em=alb*.05;}
 else{alb=vC;ro=vM.x;me=vM.y;}
 vec3 c=shade(vP,N,N,V,alb,ro,me,0.,vM.w,bo)+em;oC=fin(c,1.);}`;
// ---- 玉
const VB = PRE + `in vec3 position,normal;in vec4 iA,iQ,iC;uniform mat4 viewMatrix,projectionMatrix;invariant gl_Position;out vec3 vP,vN,vL;flat out vec4 vA,vI;
vec3 rq(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
void main(){vec3 p=rq(iQ,position)*iA.w+iA.xyz;vP=p;vN=rq(iQ,normal);vL=position;vA=iA;vI=iC;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);if(iA.w<.001)gl_Position=vec4(0.,0.,-9.,1.);}`;
const FB = PRE + LIT + `uniform sampler2D uNb,uMk,uW;uniform vec3 uPal[7],uMc[7];uniform vec4 uWd[2],uKm;in vec3 vP,vN,vL;flat in vec4 vA,vI;layout(location=0) out vec4 oC;const float RR=${f(D.R * D.R)};
vec3 yukaC(vec2 q){if(abs(q.x)<${f(D.TX)}&&q.y>${f(D.T0)}&&q.y<${f(D.T1)})return vec3(.46,.020,.014);if(abs(q.x)<uKm.w*.5&&q.y>uKm.x&&q.y<uKm.x+uKm.z)return vec3(.82,.74,.57);return vec3(.40,.54,.60);}
vec3 WL=vec3(.62,.36,.15);
// はねかえった先の色。箱の中なら、まわる八角の板とうしろ板。外なら、受け皿・紙・机
vec3 sekai(vec3 P,vec3 R){vec3 e=env(R,.05),c=e;if(vI.y>.5){vec3 o=P-vec3(0.,${f(D.HY)},0.);float t=50.;for(int i=0;i<4;i++){vec4 w=uWd[i>>1];vec2 d=(i&1)==0?w.xy:w.zw;float s=dot(R.xy,d);t=min(t,(${f(D.A)}-sign(s)*dot(o.xy,d))/max(abs(s),1e-4));}float z=(${f(D.ZH)}-sign(R.z)*o.z)/max(abs(R.z),1e-4);if(z<t){vec3 h=o+R*z;if(R.z<=0.)c=WL*(.34+.9*smoothstep(.75,-.35,h.y+h.x*.25));}else{vec3 h=o+R*t;c=WL*(.20+.34*(h.z/${f(D.ZH)}*.5+.5));}}
 else if(R.y<0.){float t=(P.y-.09)/max(-R.y,1e-3);vec2 q=P.xz+R.xz*t;c=yukaC(q)*(amb(vec3(0.,1.,0.))+uKC*uL.y*.62)*fall(vec3(q.x,0.,q.y));c=mix(c,e,smoothstep(1.6,6.,t));}return c;}
void main(){vec3 V=normalize(uCam-vP);int y=int(vI.x+.5);vec3 alb=uPal[y];float ro=vI.z;
#ifdef HALF
 vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;bool cut=vN.y*0.+vL.y>-.001&&dot(vL.xz,vL.xz)<.9999;if(cut){float r=length(vL.xz+vec2(.13,.05)),g=.5+.5*sin(r*46.+sin(atan(vL.z,vL.x)*3.)*.6);vec4 w=texture(uW,vL.xz*.45);alb=mix(vec3(.50,.27,.10),vec3(.86,.62,.36),g*.55+w.g*.45);alb=mix(alb,uPal[y],smoothstep(.93,.96,length(vL.xz)));ro=.62;float cr=abs(vL.x*.35+vL.z*.93-.12-.10*sin(vL.x*9.))-.012;alb*=.55+.45*smoothstep(0.,.025,cr);}
#else
 vec3 N=normalize(vP-vA.xyz),n=normalize(vL);vec2 m=n.xy*vec2(sign(n.z),1.)/.64*.5+.5;vec2 gx=dFdx(m)/vec2(8.,1.),gy=dFdy(m)/vec2(8.,1.);float az=abs(n.z);if(az>.755){float k=textureGrad(uMk,vec2((float(y)+clamp(m.x,.01,.99))/8.,clamp(m.y,.01,.99)),gx,gy).r;alb=mix(alb,uMc[y],k*smoothstep(.755,.775,az));}
#endif
 alb*=.95+.10*texture(uNz,vL.xy*.8+vI.w*.21).r;vec3 R=reflect(-V,N),cb=vec3(0.);float ao=1.,tb=99.;
#ifndef LITE
 ivec2 q=ivec2(0,int(vI.w+.5));for(int i=0;i<12;i++){q.x=i;vec4 b=texelFetch(uNb,q,0);if(b.w<-.5)break;vec3 d=b.xyz-vP;float l2=dot(d,d);ao*=1.-clamp(dot(N,d)*inversesqrt(l2),0.,1.)*min(RR/l2,1.)*.92;float s=dot(R,d),h=s*s-l2+RR;if(h>0.&&s>0.){float t=s-sqrt(h);if(t<tb&&t>1e-3){tb=t;vec3 n2=(vP+R*t-b.xyz)*${f(1 / D.R)};cb=uPal[int(b.w+.5)]*(amb(n2)*.75+uKC*max(dot(n2,uL),0.)*.50);}}}
#endif
 float in_=vI.y,g=mix(fall(vP),1.,in_),nl=dot(N,uL),sh=nl>-.05?shad(vP,N):0.,w=max(nl*.94+.06,0.);float oc=mix(1.,.52+.48*smoothstep(-.35,.36,vP.z)+.12*N.z,in_);
 float lo=clamp(.5-.5*N.y,0.,1.);vec3 am=amb(N);if(in_<.5){float hh=max(vP.y-.08,0.);vec3 fl=yukaC(vP.xz)*(uKC*uL.y*.45+amb(vec3(0.,1.,0.)))*.55;am=mix(am,fl,lo*exp(-hh*2.6));ao*=mix(1.,.35+.65*smoothstep(0.,.17,hh),lo*lo);}else am=mix(am,WL*.55,.35);
 vec3 c=alb*(am*oc*ao+uKC*w*sh*g*mix(1.,ao,.25)+uRC*max(dot(N,uRL)*.7+.3,0.)*(1.-in_*.85)*ao);c+=alb*alb*uKC*.05*g*ao;
 float nv=clamp(dot(N,V),0.,1.),F=.05+.95*pow(1.-nv,5.);if(ro>.5)F*=.35;vec3 H=normalize(uL+V);vec3 rf;float Fr=F;if(tb<98.){Fr=min(F,.24);rf=cb;}else rf=sekai(vP,R)*mix(1.,ao,.6);
 c=c*(1.-Fr)+rf*Fr*1.15+uKC*g*sh*F*min(ggx(max(dot(N,H),0.),ro),90.)*max(nl,0.)*.25;c+=alb*vA.w*0.;oC=fin(c,1.);}`;
// ---- アクリル板（箱といっしょに回る）
const VA = PRE + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix,uPa[${NP}];out vec3 vP,vN,vL;void main(){vec4 p=uPa[1]*vec4(position,1.);vP=p.xyz;vL=position;vN=mat3(uPa[1])*vec3(0.,0.,1.);gl_Position=projectionMatrix*viewMatrix*p;}`;
const FA = PRE + LIT + `in vec3 vP,vN,vL;layout(location=0) out vec4 oC;void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);float nv=clamp(dot(N,V),0.,1.),F=.045+.955*pow(1.-nv,5.);vec3 R=reflect(-V,N),c=env(R,.04)*F*1.5;
 vec2 p=vL.xy-vec2(0.,${f(D.HY)});float e=0.;for(int i=0;i<4;i++){float a=float(i)*.785398;e=max(e,abs(p.x*cos(a)+p.y*sin(a)));}
 float s=dot(vP.xy-vec2(0.,${f(D.HY)}),vec2(.83,.56))+uCam.x*.10,b=smoothstep(.24,.27,s)*smoothstep(.62,.57,s)*.105+smoothstep(.70,.715,s)*smoothstep(.79,.775,s)*.085;b*=.65+.35*smoothstep(-.9,.9,vP.y-${f(D.HY)});vec4 z=texture(uNz,vL.xy*.9);float sc=smoothstep(.66,.74,z.b)*smoothstep(.5,.9,length(p))*.010;
 c+=uKC*(b+sc)*.55+uKC*.09*smoothstep(.945,.965,e);float a=.030+b*.55;if(uOut<.5)oC=vec4(c,a);else oC=vec4(pow(max(c*uExp,vec3(0.)),vec3(.4545))*.75,a);}`;
// ---- 紙：くるくる巻いた紙がほどけて、丸の印刷があらわれる。uKm=[はじまりのz, 長さ, ほどけた長さ, はば]
const VK = PRE + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uKm;invariant gl_Position;out vec3 vP,vN;out vec2 vU;out float vF;const float ri=.044,ta=.0052;
void main(){float s=position.y*uKm.y,g=uKm.z,x=position.x*uKm.w,z,y;vec3 n=vec3(0.,1.,0.);float Ro=sqrt(ri*ri+max(uKm.y-g,0.)*ta/3.14159);vF=0.;if(s<=g){z=uKm.x+s;y=.007+.004*sin(x*2.3+z*1.7)*smoothstep(0.,.5,s);}else{float l=s-g,r=sqrt(max(Ro*Ro-l*ta/3.14159,ri*ri*.6)),a=6.28318*(Ro-r)/ta;z=uKm.x+g+r*sin(a);y=.007+Ro-r*cos(a);n=vec3(0.,cos(a),-sin(a));vF=1.;}
 vP=vec3(x,y,z);vN=n;vU=vec2(position.x+.5,position.y);gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}`;
const FK = PRE + LIT + `uniform sampler2D uCh;in vec3 vP,vN;in vec2 vU;in float vF;layout(location=0) out vec4 oC;void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);bool ur=dot(N,V)<0.;vec3 alb=texture(uCh,vec2(vU.x,1.-vU.y)).rgb;alb*=alb*(.35*alb+.65);if(ur){N=-N;alb=vec3(.84,.76,.60);float b=min(abs(vU.x-.20),abs(vU.x-.80)),w=fwidth(vU.x);alb=mix(alb,vec3(.60,.03,.02),smoothstep(.0065+w,.0065,b));}
 vec4 a=texture(uNz,vP.xz*5.1),b=texture(uNz,vP.xz*.35);alb*=.95+.08*a.b;N=normalize(N+vec3(b.r-.5,0.,b.g-.5)*.10*(1.-vF));float bo=vF>.01?1.:blob(vP.xz);vec3 c=shade(vP,N,N,V,alb,.55,0.,.18,ur?.75:1.,bo);oC=fin(c,1.);}`;
// ---- うしろの黄色い幕と、夜
const VH = PRE + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const FH = PRE + TONE + `uniform vec4 uLn[7],uBk;uniform float uAk;uniform sampler2D uNz;in vec3 vP;layout(location=0) out vec4 oC;void main(){vec2 p=vP.xy;float q=p.x+.10*sin(p.y*.7+p.x*.4),fo=.5+.5*sin(q*2.1+.8*sin(q*.63+1.));fo=mix(fo,fo*fo*(3.-2.*fo),.5);
 vec3 c=mix(vec3(1.02,.46,.012),vec3(1.06,.66,.055),smoothstep(-2.0,3.4,p.y));c*=.84+.20*fo;float k=1.42;vec3 g=vec3(0.);if(p.y>uBk.w)for(int i=0;i<7;i++){vec2 d=p-uLn[i].xy;float z=uLn[i].z,e=exp(-dot(d,d)/(z*z*5.5))*smoothstep(uBk.w,uBk.w+1.5,p.y);g+=e*(uLn[i].w<.5?vec3(1.,.34,.10):vec3(1.,.72,.30));}
 c*=k+g*.75*uAk;c+=g*vec3(.10,.035,.006)*uAk;float t=uBk.x+.07*sin(p.x*1.3+.6)+.03*sin(p.x*4.1);vec3 n=mix(vec3(.040,.052,.135),vec3(.012,.018,.062),smoothstep(t,t+2.2,p.y))+g*vec3(.20,.07,.02)*uAk;float h=smoothstep(-.16,.14,p.y-t);float rp=smoothstep(.235,.055,abs(p.y-t+.03)),st=smoothstep(.34,.66,abs(fract(p.x*1.4+p.y*1.4)*2.-1.));c=mix(c,n,h);c=mix(c,mix(vec3(.88,.80,.66),vec3(.62,.035,.02),st)*(.8+g.x*.5),rp);
 c*=mix(1.,.80,smoothstep(4.5,11.,abs(p.x-uBk.y)))*(.80+.20*smoothstep(-1.9,.4,p.y));c*=uBk.z;oC=fin(c,1.);}`;
// ---- ふわっとした物：遠くのちょうちん・電球のぼけ。iA=[場所,大きさ] iB=[種類,色,明るさ,ずれ]
const VS = PRE + `in vec3 position;in vec4 iA,iB;uniform mat4 viewMatrix,projectionMatrix;uniform float uT;out vec2 vU;flat out vec4 vB;void main(){vU=position.xy;vB=iB;vec3 p=iA.xyz;if(iB.x<.5)p.x+=sin(uT*.9+iB.w)*.05;vec4 v=viewMatrix*vec4(p,1.);v.xy+=position.xy*iA.w*(iB.x<.5?vec2(1.,1.25):vec2(1.));gl_Position=projectionMatrix*v;}`;
const FS = PRE + `uniform float uOut,uT,uAk,uExp;in vec2 vU;flat in vec4 vB;layout(location=0) out vec4 oC;vec3 iro(float k){return k<.5?vec3(1.,.13,.045):k<1.5?vec3(1.,.62,.22):k<2.5?vec3(1.,.36,.08):k<3.5?vec3(.16,.62,.95):vec3(1.,.86,.55);}
void main(){vec3 c;float a;float fl=.93+.07*sin(uT*(3.+vB.w)+vB.w*7.);if(vB.x<.5){vec2 p=vU*vec2(1.42,1.50);float r=length(vec2(p.x,p.y*(1.+.10*p.y*p.y)));a=smoothstep(1.30,.70,r);a*=a*(3.-2.*a);float rb=1.;vec3 k=iro(vB.y);float w=pow(max(1.-r*r*.62,0.),.9);c=k*(.35+1.5*w)*rb+vec3(1.,.55,.22)*w*w*.9;float cap=smoothstep(.09,-.05,abs(abs(vU.y)-.68)-.05)*smoothstep(.46,.18,abs(vU.x))*.85;c=mix(c,vec3(.02,.015,.012),cap);a=max(a,cap);c*=vB.z*uAk*fl*a;c+=k*exp(-dot(vU,vU)*2.2)*.0;}
 else{float r=length(vU);a=smoothstep(1.,.78,r)*(.66+.34*smoothstep(.45,.92,r));c=iro(vB.y)*a*vB.z*uAk*fl;a=0.;}
 if(uOut<.5)oC=vec4(c,a);else oC=vec4(pow(max(c*uExp,vec3(0.)),vec3(.4545))*(a>0.?1.:.6),a);}`;
// ---- のぼり（風にゆれる）。iA=[場所,大きさ] iB=[色rgb,ずれ]
const VN = PRE + `in vec3 position;in vec2 uv;in vec4 iA,iB;uniform mat4 viewMatrix,projectionMatrix;uniform float uT;out vec3 vN;out vec2 vU;flat out vec4 vB;void main(){vec3 p=position;float a=p.x+.5,t=uT*1.5+iB.w,w=sin(t+p.y*1.9+a*2.6)*.10*a+sin(t*1.7+p.y*3.1)*.04*a;p.z+=w;float dx=.10*(sin(t+p.y*1.9+a*2.6)+a*2.6*cos(t+p.y*1.9+a*2.6));vN=normalize(vec3(-dx,0.,1.));vU=uv;vB=iB;gl_Position=projectionMatrix*viewMatrix*vec4(p*iA.w+iA.xyz,1.);}`;
const FN = PRE + TONE + `uniform sampler2D uAt;uniform vec3 uL;uniform float uAk;in vec3 vN;in vec2 vU;flat in vec4 vB;layout(location=0) out vec4 oC;void main(){vec2 d=abs(vU-.5)-.5;float al=smoothstep(.055,-.055,d.x)*smoothstep(.018,-.018,d.y),m=texture(uAt,clamp(vec2(vU.x*.25,vU.y*.75),.001,.749)).r*step(d.x,0.);vec3 c=mix(vB.rgb,vec3(.95,.90,.80),m);float l=.50+.42*max(dot(normalize(vN),normalize(vec3(-.55,.3,.8))),0.);c*=l*1.12;c+=vB.rgb*.10;c*=uAk;if(uOut<.5)oC=vec4(c*al,al);else oC=vec4(fin(c,1.).rgb*al,al);}`;
// ---- 三角旗の列。iA=[場所,大きさ（ひもは長さの半分）] iB=[色(9=ひも), ずれ, かたむき, 0]
const VF = PRE + `in vec3 position;in vec4 iA,iB;uniform mat4 viewMatrix,projectionMatrix;uniform float uT;out vec3 vC;out float vS;vec3 iro(float k){return k<.5?vec3(.66,.045,.020):k<1.5?vec3(.90,.85,.74):k<2.5?vec3(.035,.33,.55):k<3.5?vec3(.90,.85,.74):vec3(.045,.32,.17);}
void main(){vec3 p=position;float t=uT*1.7+iB.y,c=cos(iB.z),s=sin(iB.z);if(iB.x>8.){p=vec3(p.x*2.*iA.w,(p.y+.5)*.018,0.);vC=vec3(.70,.62,.48);vS=.7;}else{float w=sin(t+p.y*2.)*.5+sin(t*1.9+p.y*4.)*.2,d=-p.y;p.z=w*.30*d;p.x+=w*.06*d;p*=iA.w;vC=iro(iB.x);vS=.70+.30*w*d;}p.xy=mat2(c,s,-s,c)*p.xy;p.y+=sin(uT*.8+iA.x*.6)*.03;gl_Position=projectionMatrix*viewMatrix*vec4(p+iA.xyz,1.);}`;
const FF = PRE + TONE + `uniform float uAk;in vec3 vC;in float vS;layout(location=0) out vec4 oC;void main(){oC=fin(vC*vS*1.25*uAk,1.);}`;
// ---- 紙吹雪。iA=[はじめの場所, 着く時刻] iB=[はじめの速さ, 種] iC=[色, 大きさ]
const VC = PRE + `in vec3 position;in vec4 iA,iB,iC;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uCf;out vec3 vN;flat out vec3 vC;const float kd=2.1,vt=1.5;
void main(){float t=uCf.x-iB.w*.16,tg=iA.w;if(t<=0.||uCf.x<0.){gl_Position=vec4(0.,0.,-9.,1.);return;}float g=min(t,tg),e=(1.-exp(-kd*g))/kd;vec3 c=iA.xyz+iB.xyz*e;c.y=iA.y+(iB.y+vt)*e-vt*g;float s=fract(iB.w*57.3);c.x+=sin(g*3.+s*20.)*.10*smoothstep(.3,1.2,g);c.z+=cos(g*2.6+s*31.)*.08*smoothstep(.3,1.2,g);float land=smoothstep(tg-.05,tg+.02,t),a=(g*(5.+7.*s)+s*40.),b=g*(3.+5.*fract(s*7.))+s*17.;
 vec3 p=vec3(position.x,position.y*1.45,0.)*iC.w;float ca=cos(a),sa=sin(a),cb=cos(b),sb=sin(b);vec3 q=vec3(p.x*cb,p.y*ca+p.x*sb*sa,p.y*sa-p.x*sb*ca),n=vec3(sb,-cb*sa,cb*ca);vec3 q2=vec3(p.x*cb-p.y*sb,.0,p.x*sb+p.y*cb);q=mix(q,q2,land);n=mix(n,vec3(0.,1.,0.),land);float k=1.-smoothstep(uCf.y,uCf.y+1.6,t-tg+s*.8);c.y=max(c.y,.018+s*.006);q*=k;vN=n;vC=pow(iC.rgb,vec3(2.2));gl_Position=projectionMatrix*viewMatrix*vec4(c+q,1.);}`.replace('iC.rgb', 'iro(iC.x)').replace('void main(){', `vec3 iro(float k){return k<.5?vec3(.86,.26,.16):k<1.5?vec3(.19,.63,.78):k<2.5?vec3(.96,.74,.22):k<3.5?vec3(.97,.94,.87):k<4.5?vec3(.24,.62,.38):vec3(.93,.56,.62);}void main(){`);
const FC = PRE + TONE + `uniform vec3 uL,uKC;in vec3 vN;flat in vec3 vC;layout(location=0) out vec4 oC;void main(){vec3 N=normalize(vN);float l=abs(dot(N,uL));oC=fin(vC*(uKC*(.20+.62*l)),1.);}`;
// ---- 「こっちへ回す」の矢じるし（まだ、さわっていない時だけ）。uYa=[うすさ, ずれ(角度), 0, 0]
const VY = PRE + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uYa;out vec2 vU;void main(){float a=position.x+uYa.y,r=position.y;vU=vec2(position.z,0.);vec3 p=vec3(cos(a)*r,${f(D.HY)}+sin(a)*r,.52);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FY = PRE + TONE + `uniform vec4 uYa;in vec2 vU;layout(location=0) out vec4 oC;void main(){float a=uYa.x;vec3 c=vU.x>.5?vec3(.62,.032,.016):vec3(.93,.87,.74);if(uOut<.5)oC=vec4(c*1.7*a,a);else oC=vec4(pow(c,vec3(.4545))*a,a);}`;
// ---- 玉の下のうす暗がり（真上から見た絵）
const VO = PRE + `in vec3 position;in vec4 iA;uniform vec4 uBr;out vec2 vU;flat out float vH;void main(){float r=${f(D.R)},y=iA.z>${f(D.T0)}&&iA.z<${f(D.T1)}&&abs(iA.x)<${f(D.TX)}?${f(D.F1)}+(${f(D.T1)}-iA.z)*${f((D.F0 - D.F1) / (D.T1 - D.T0))}:0.;vH=max(iA.y-y,r*.9);vU=position.xy*r*3.4;vec2 p=((iA.xz+vU)-uBr.xy)*uBr.zw*2.-1.;gl_Position=vec4(p,0.,1.);if(iA.w<.001||vH>1.4||iA.y<-.1)gl_Position=vec4(0.,0.,-9.,1.);}`;
const FO = PRE + `in vec2 vU;flat in float vH;layout(location=0) out vec4 oC;void main(){float r2=${f(D.R * D.R)},d=dot(vU,vU),q=d+vH*vH,o=r2*vH/(q*sqrt(q));o=min(o*1.05,.93)*smoothstep(${f((D.R * 3.4) ** 2)},${f((D.R * 2.0) ** 2)},d);oC=vec4(vec3(o),1.);}`;
// ---- はじめに1回だけ作る絵：木目・ざらざら・まわりの景色
const VQ = PRE + 'in vec3 position;out vec2 vV;void main(){vV=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}';
const HS = `float h1(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1.,0.)),f.x),mix(h1(i+vec2(0.,1.)),h1(i+1.),f.x),f.y);}
float pn(vec2 p,float n){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec2 a=mod(i,n),b=mod(i+1.,n);return mix(mix(h1(a),h1(vec2(b.x,a.y)),f.x),mix(h1(vec2(a.x,b.y)),h1(b),f.x),f.y);}`;
const FW = PRE + HS + `in vec2 vV;layout(location=0) out vec4 oC;void main(){vec2 p=vV;float x=p.x,y=p.y+.030*(vn(vec2(x*3.,y0(p)))-.5)+.010*(vn(p*vec2(9.,14.))-.5);float d=length(vec2((y-.46)*1.15,.035+.42*pow(x*.9+.12*vn(p*vec2(3.,4.)),1.4)))*15.+.55*vn(p*vec2(2.5,9.));float k=fract(d),n=floor(d),c=.45+.55*h1(vec2(n,3.));float ring=smoothstep(0.,.72,k)*(1.-smoothstep(.84,1.,k))*c;float fi=vn(vec2(x*9.,p.y*230.))*.6+vn(vec2(x*22.,p.y*460.+7.))*.4;float po=smoothstep(.70,.92,vn(vec2(x*46.,p.y*380.)))*smoothstep(.35,.7,k);float bl=vn(p*vec2(3.,6.)+4.)*.6+vn(p*vec2(8.,15.))*.4;
 float r=1.-ring*.72-po*.22-(fi-.5)*.16;r*=.88+.24*bl;oC=vec4(clamp(r,0.,1.),fi*.6+bl*.4,clamp(.62-ring*.28-po*.4+(fi-.5)*.35,0.,1.),bl*.6+fi*.4);}`.replace('y0(p)', 'p.y*5.');
const FZ = PRE + HS + `in vec2 vV;layout(location=0) out vec4 oC;void main(){vec2 p=vV;oC=vec4(pn(p*4.,4.)*.45+pn(p*8.+3.,8.)*.27+pn(p*16.+7.,16.)*.18+pn(p*32.,32.)*.10,pn(p*6.+1.,6.)*.5+pn(p*12.,12.)*.3+pn(p*24.,24.)*.2,pn(p*64.,64.)*.5+pn(p*128.+5.,128.)*.5,pn(p*32.+9.,32.)*.5+pn(p*64.+2.,64.)*.5);}`;
// まわりの景色：手前（＋z）は夜の通りとちょうちんの列、うしろは黄色い幕、下は机。玉・真ちゅう・アクリルに映る
const FE = PRE + HS + `uniform mat3 uFc;in vec2 vV;layout(location=0) out vec4 oC;float bx(vec2 p,vec2 c,vec2 h,float s){vec2 d=abs(p-c)-h;return smoothstep(s,-s,max(d.x,d.y));}
void main(){vec3 d=normalize(uFc*vec3(vV*2.-1.,1.));float y=d.y,b=smoothstep(-.10,.42,-d.z),az=atan(d.x,d.z),el=asin(clamp(y,-1.,1.));vec3 ye=mix(vec3(1.05,.52,.055),vec3(.42,.16,.02),smoothstep(-.1,.85,y)),ni=mix(vec3(.16,.105,.075),vec3(.030,.052,.120),smoothstep(-.12,.45,y));vec3 c=mix(ni,ye,b);c=mix(c,vec3(.045,.075,.17),smoothstep(.62,.95,y));
 /* 通りの店の灯り */ float w=bx(vec2(az,el),vec2(-.95,.10),vec2(.26,.11),.03)*1.9+bx(vec2(az,el),vec2(.50,.08),vec2(.20,.09),.03)*1.5+bx(vec2(az,el),vec2(1.12,.12),vec2(.17,.13),.03)*1.9+bx(vec2(az,el),vec2(-.22,.05),vec2(.14,.07),.03)*1.1;c+=vec3(1.,.70,.36)*w*(1.-b);
 /* 大きなやわらかい灯り（左上） */ c+=vec3(1.,.90,.72)*5.2*bx(vec2(az,el),vec2(-.78,.80),vec2(.36,.15),.05);c+=vec3(.55,.80,1.)*1.4*bx(vec2(az,el),vec2(1.5,.55),vec2(.20,.32),.10);
 /* ちょうちんの列 */ for(int i=0;i<9;i++){float a=-1.25+float(i)*.32,e=.50-.10*cos((a)*1.6);vec2 q=vec2(az-a,el-e)/vec2(.078,.098);float r=dot(q,q),k=smoothstep(1.15,.75,r);vec3 l=(i%3==1)?vec3(1.,.70,.32)*7.5:vec3(1.,.22,.07)*7.;c=mix(c,l*(.55+.6*max(1.-r,0.)),k);}
 c=mix(c,mix(vec3(.34,.33,.30),vec3(.20,.045,.030),smoothstep(-.55,-.95,y)),smoothstep(.0,-.10,y));oC=vec4(c,1.);}`;
const FNUL = PRE + 'layout(location=0) out vec4 oC;void main(){oC=vec4(1.);}';
export function mats(D3) {
  const { U, raw } = D3, m = {}, DS = { side: THREE.DoubleSide }, add = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation, depthWrite: false, side: THREE.DoubleSide };
  m.mono = raw(VM, FM, DS); m.nuno = raw(VM, FT, DS); m.tama = raw(VB, FB); m.half = raw(VB, FB, { defines: { HALF: 1 }, ...DS }); m.ita = raw(VA, FA, add); m.kami = raw(VK, FK, DS); m.maku = raw(VH, FH, { depthWrite: true }); m.awa = raw(VS, FS, add); m.nob = raw(VN, FN, add); m.hata = raw(VF, FF, DS); m.conf = raw(VC, FC, DS); m.ya = raw(VY, FY, { ...add, depthWrite: true });
  m.blob = raw(VO, FO, { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.ZeroFactor, blendDst: THREE.OneMinusSrcColorFactor, blendEquation: THREE.AddEquation, depthTest: false, depthWrite: false, side: THREE.DoubleSide });
  const dp = { colorWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1.4, polygonOffsetUnits: 3 }; m.dM = raw(VM, FNUL, dp); m.dB = raw(VB, FNUL, dp); m.dK = raw(VK, FNUL, dp);
  const np = { depthTest: false, depthWrite: false }; m.bW = raw(VQ, FW, np); m.bZ = raw(VQ, FZ, np); m.uFc = u(new THREE.Matrix3()); m.bE = raw(VQ, FE, np, { ...U, uFc: m.uFc }); return m;
}
