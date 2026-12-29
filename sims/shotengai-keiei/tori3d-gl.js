// 通りの3D：シェーダー
// 光の考え方：
//  日の光＝点から日の向きへ線をのばし、①向かいの建物にかくれるか ②かまぼこ形の屋根のどの板を通るか、を式で出す。板の色は「屋根の絵」（uGo。rgb＝板の色、a＝日をそのまま通す割合。穴は1）を読む。
//   だから、色のついた影が、床にも、シャッターにも、人の肩にも、同じように落ちる。空気の中の光のすじも、同じ絵を読む。
//  屋根の裏のあかるさ・床からの照り返し・両はしの門と広場の空は、通りの形から式で出す（amb）。店からこぼれる灯り（shopL）と街灯（lampL）は、店ごと・灯りごとの強さの表（uLt）を読む。
//  物と人の影＝日の向きの深さの絵（uSh。カメラのまわりだけ）。床のうつりこみ＝床の下から見た絵（uRf）
import { THREE, T, K } from './tori3d-geo.js';
export const V2 = (x = 0, y = 0) => new THREE.Vector2(x, y), V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), V4 = (x = 0, y = 0, z = 0, w = 0) => new THREE.Vector4(x, y, z, w), u = value => ({ value });
export const uniforms = () => ({
  uT: u(0), uCam: u(V3()), uTex: u(null), uNm: u(null), uGd: u(null), uLt: u(null), uGo: u(null), uSh: u(null), uSM: u(new THREE.Matrix4()), uSR: u(V4(0, .03, 1, 6)), uKey: u(V3(.6, .7, .3)), uKeyC: u(V3()),
  uRoE: u(V3(1, 1, 1)), uSkE: u(V3(1, 1, 1)), uFlE: u(V3(.4, .4, .4)), uGaE: u(V3(1, 1, 1)), uNiE: u(V3()), uLmC: u(V3()), uSk0: u(V3()), uSk1: u(V3()), uSk2: u(V3()), uSunC: u(V3()), uCl: u(V4(1, 1, 1, .5)), uStar: u(0),
  uFog: u(V4()), uExp: u(1), uGrade: u(V4(0, 0, 0, 1)), uOut: u(1), uMr: u(0), uWet: u(V4()), uRain: u(V4()), uRf: u(null), uRs: u(null), uRFM: u(new THREE.Matrix4()), uAge: u(V4(.5, 0, 0, 0)), uTile: u(V4()), uFar: u(V4(1, 0, 0, 0)), uWind: u(1), uSp: u(1),
});
export const PRE = `precision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;precision highp sampler2DShadow;\n`;
export const TONE = `
#ifndef HITO
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
#endif
vec3 tone(vec3 c){c*=uExp;float x=min(c.r,min(c.g,c.b)),o=x<.08?x-6.25*x*x:.04;c-=o*.55;float p=max(c.r,max(c.g,c.b));if(p>.68){float d=.32,n=1.-d*d/(p+d-.68);c*=n/p;c=mix(c,vec3(n),1.-1./(.10*(p-n)+1.));}
 float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,uGrade.w);c+=uGrade.rgb*(1.-l)*(1.-l);c=pow(clamp(c,0.,1.),vec3(.4545));return mix(c,c*c*(3.-2.*c),.30);}
`;
// 通りの光（床・店・シャッター・人・空気が、同じ物を使う）
export const STREET = `
uniform vec3 uKey,uKeyC,uRoE,uSkE,uFlE,uGaE,uNiE,uLmC,uSk0,uSk1,uSk2,uSunC;uniform float uSp;uniform vec4 uSR,uFog,uGrade,uWet,uRain,uAge;uniform mat4 uSM;uniform float uExp,uOut,uMr;uniform sampler2D uGo,uLt;
#ifndef LITE
uniform sampler2DShadow uSh;
#endif
const float VC=5.1375,VR=3.3625,LN=116.;` + TONE + `
vec4 lt(int i,int r){return texelFetch(uLt,ivec2(i,r),0);}
int lotI(float x){x=x<54.?x/5.4:x<62.?-1.:(x-8.)/5.4;return x<0.||x>=20.?-1:int(x);}
vec4 gobo(float x,float z,float l){return textureLod(uGo,vec2(x/LN,z/6.5+.5),l);}
// 屋根がある所か（0〜1）
float under(float x){float a=smoothstep(-.6,.6,x)*smoothstep(116.6,115.4,x)*(1.-smoothstep(53.6,54.6,x)*smoothstep(62.4,61.4,x));return a*(1.-smoothstep(.90,1.,gobo(x,0.,6.).a));}
// 日の光が、建物と屋根を通って、どんな色でとどくか。t＝屋根までの長さ
vec3 sunT(vec3 P,float bl,out float t){
 vec3 L=uKey;t=9.;if(uKeyC.r+uKeyC.g+uKeyC.b<.004||L.y<.012)return vec3(0.);
 float py=P.y-VC,a=L.y*L.y+L.z*L.z,b=py*L.y+P.z*L.z,c=py*py+P.z*P.z-VR*VR,d=b*b-a*c;t=max(0.,(-b+sqrt(max(d,0.)))/a);if(d<0.)t=max(0.,(7.-P.y)/L.y);
 float xr=P.x+L.x*t,zr=P.z+L.z*t,in0=step(abs(P.z),3.6);
 float lz=abs(L.z)<1e-3?1e-3:L.z,sg=sign(lz),t3=(sg*3.02-P.z)/lz,yb=P.y+L.y*t3,x3=P.x+L.x*t3,k=1.;
 if(t3>.0){int i=lotI(x3);float H=x3<0.||x3>LN?0.:i<0?0.:lt(i+(sg>0.?20:0),1).w;vec4 g=gobo(clamp(xr,.5,115.5),0.,5.);float rf=(xr>0.&&xr<54.||xr>62.&&xr<LN)&&g.a<.93?1.:0.;H=mix(H,min(H,6.),rf);float w=.05+.02*t3;k=smoothstep(H-w,H+w,yb);}
 if(P.z*sg<-3.05&&P.y<3.){float t4=(-sg*3.02-P.z)/lz,y4=P.y+L.y*t4;k*=smoothstep(2.52,2.40,y4);}   // 店の中：入口の高さまで
 if(k<=0.)return vec3(0.);
 float sk=1.-.69*clamp((uKeyC.r/max(uKeyC.b,.01)-2.6)*.4,0.,1.)*clamp((uKeyC.r-4.)*.25,0.,1.);   // 夕日は低くて強い。屋根のない所（門の前・広場）は、もやを通った分だけ弱い
 if(P.y>8.6)return vec3(k*sk);
 float gx=xr<=0.||xr>=LN||(xr>54.&&xr<62.)?1.:0.;vec4 g=gobo(xr,clamp(zr,-3.2,3.2),clamp(log2(1.+t*.30)+bl,0.,7.));return k*mix(g.rgb*g.a,vec3(sk),gx);
}
float shadow(vec3 p){
#ifdef LITE
 return 1.;
#else
 if(uSR.x<=0.)return 1.;vec3 q=(uSM*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);float o=smoothstep(.44,.495,max(e.x,e.y));if(o>=1.||q.z>=1.)return 1.;if(uMr>.5)return mix(textureLod(uSh,q,0.),1.,o);
 float a=ign(gl_FragCoord.xy)*6.2832,k=0.;for(int i=0;i<8;i++){if(float(i)>=uSR.w)break;float f=(float(i)+.5)/uSR.w,g=a+float(i)*2.39996;k+=textureLod(uSh,vec3(q.xy+vec2(cos(g),sin(g))*sqrt(f)*uSR.x,q.z),0.);}return mix(k/uSR.w,1.,o);
#endif
}
vec3 skyc(vec3 R){float h=max(R.y,0.);vec3 c=mix(uSk1,uSk0,pow(h,.55));float s=max(0.,dot(normalize(vec3(R.x,0.,R.z)+1e-4),normalize(vec3(uKey.x,0.,uKey.z)+1e-4)));c+=uSk2*(.75*exp(-h*14.)+.25*exp(-h*4.))*(.2+.8*s*s);return c;}
// 屋根の裏の、ならした明るさ
vec3 roofL(float x,float l){vec4 g=gobo(clamp(x,.8,115.2),0.,l);return mix(uRoE*g.rgb,uSkE,smoothstep(.90,1.,g.a));}
float gap(float x,float w){float a=max(-x,0.),b=max(x-LN,0.);float d0=x<0.?0.:x,d1=x>LN?0.:LN-x,d2=max(abs(x-58.)-4.,0.);return clamp(1./(1.+d0*d0/w)+1./(1.+d1*d1/w)+1./(1.+d2*d2/w),0.,1.);}
// まわりから来る、やわらかい光
vec3 amb(vec3 P,vec3 N){
 float y=clamp(P.y,0.,5.9),h=7.4-y,z=clamp(P.z,-2.95,2.95),dl=3.02+z,dr=3.02-z,w=N.z>0.?dr:dl;vec3 Lr=roofL(P.x,5.6),Lf=uFlE,Lw=(Lr*.42+Lf*.8)*.38+uNiE;
 float up=.5*(dl/sqrt(dl*dl+h*h)+dr/sqrt(dr*dr+h*h)),sd=.5*(1.-h/sqrt(h*h+w*w)),dn=.5*(dl/sqrt(dl*dl+y*y+.02)+dr/sqrt(dr*dr+y*y+.02)),sf=.5*(1.-y/sqrt(y*y+w*w));vec3 n=N*N;
 float gp=gap(P.x,60.);vec3 E=n.y*(N.y>0.?Lr*up+Lw*(1.-up):Lf*dn+Lw*(1.-dn))+n.z*(Lr*sd+Lf*sf+Lw*(1.-sd-sf))+n.x*(Lr*.26+Lf*.26+Lw*.48);
 float gd=N.x<0.?1./(1.+P.x*P.x/90.)+(P.x>58.?1./(1.+(P.x-58.)*(P.x-58.)/40.):0.):1./(1.+(LN-P.x)*(LN-P.x)/90.)+(P.x<58.?1./(1.+(58.-P.x)*(58.-P.x)/40.):0.);
 E+=uGaE*(n.x*gd*.55+gp*(.10+.30*max(N.y,0.)+.10*n.z));if(P.y>6.4)E=mix(E,uSkE*(.55+.45*N.y)+uFlE*.2,smoothstep(6.4,7.6,P.y));return E+uNiE;
}
// 街灯（いちばん近い6本）
float lampX(int k){return float(k)*10.8+(k>=5?8.:0.);}
vec3 lampL(vec3 P,vec3 N,float wrap){if(uLmC.r+uLmC.b<.002)return vec3(0.);vec3 E=vec3(0.);float kf=(P.x<57.?P.x:P.x-8.)/10.8;int k0=int(floor(kf));for(int j=0;j<2;j++){int k=k0+j;if(k<0||k>9)continue;for(int s=0;s<2;s++){float I=lt(k*2+s,4).x;if(I<.004)continue;vec3 D=vec3(lampX(k),4.28,s==0?-2.05:2.05)-P;float d2=dot(D,D);float dl=sqrt(d2);E+=I*max(dot(N,D)/dl*(1.-wrap)+wrap,0.)*mix(.34,1.25,smoothstep(.30,.97,D.y/dl))/(d2*.85+4.6)*smoothstep(190.,60.,d2);}}return E*uLmC;}
// 店の灯りが、通りにこぼれる（横に長い窓の光。左右3軒ずつ）
vec3 shopL(vec3 P,vec3 N){if(uSp<.01)return vec3(0.);vec3 E=vec3(0.);float xx=P.x<54.?P.x/5.4:P.x<62.?10.+(P.x-58.)*.02:(P.x-8.)/5.4;int c=int(floor(xx));for(int s=0;s<2;s++){float zs=s==0?-3.:3.,d=max((s==0?1.:-1.)*(P.z-zs),0.)+.14;vec3 D=normalize(vec3(0.,clamp(1.25-P.y,-9.,.7),zs*1.02-P.z));float nd=max(dot(N,D)*.78+.22,0.);if(nd<=.001)continue;float v=2.3/(2.0+d+max(P.y-2.4,0.)*1.6)*nd,d2=d*d;for(int j=-1;j<=1;j++){int i=c+j;if(i<0||i>19)continue;vec3 q=lt(i+s*20,1).rgb;float x0=float(i)*5.4+(i>=10?8.:0.)+.25-P.x,x1=x0+4.9;E+=q*(x1*inversesqrt(x1*x1+d2)-x0*inversesqrt(x0*x0+d2))*.45*v;}}return E;}
// 通りの箱にうつる明るさ（ガラス・鉄・ぬれた所）
vec3 env(vec3 P,vec3 R,float ro){vec3 r=R+vec3(R.x<0.?-1e-4:1e-4,R.y<0.?-1e-4:1e-4,R.z<0.?-1e-4:1e-4);float ty=((r.y>0.?7.3:0.)-P.y)/r.y,tz=((r.z>0.?3.:-3.)-clamp(P.z,-2.99,2.99))/r.z,tx=((r.x>0.?LN+1.:-1.)-P.x)/r.x,t=max(.02,min(ty,min(tz,tx)));vec3 Q=P+R*t;float l=2.+ro*5.;
 if(tx<=ty&&tx<=tz)return skyc(vec3(R.x,abs(R.y)+.06,R.z))*.8;
 if(ty<=tz){if(R.y>0.){vec4 g=gobo(clamp(Q.x,.5,115.5),clamp(Q.z,-3.,3.),l);if(Q.x<0.||Q.x>LN||(Q.x>54.&&Q.x<62.))return skyc(R);return mix(uRoE*g.rgb,skyc(R),smoothstep(.90,1.,g.a))+uLmC*.007;}int f=lotI(Q.x);return uFlE+uLmC*.010+(f<0?vec3(0.):(lt(f,1).rgb+lt(f+20,1).rgb)*.10);}
 int i=lotI(Q.x);if(i<0)return skyc(vec3(R.x,abs(R.y)+.1,R.z))*.7;int q=i+(R.z>0.?20:0);float b=.10+ro*t*.4,sh=smoothstep(2.6+b,2.6-b,Q.y)*smoothstep(.1-b,.1+b,Q.y),fx=fract((Q.x-(i>=10?8.:0.))/5.4),wn=smoothstep(3.9-b,3.9+b,Q.y)*smoothstep(5.3+b,5.3-b,Q.y)*smoothstep(.14-b*.2,.14+b*.2,fx)*smoothstep(.86+b*.2,.86-b*.2,fx);vec3 w=(uRoE*.22+uFlE*.35+uNiE)*vec3(.62,.58,.50);w+=uLmC*.016*smoothstep(.2,4.2,Q.y)*smoothstep(7.5,5.,Q.y);return w*(1.-.5*wn)+lt(q,1).rgb*sh*.8+lt(q,2).rgb*wn*lt(q,0).y*.7;}
vec4 fin(vec3 c,float a){if(uOut<.5)return vec4(min(c,vec3(40.)),a);return vec4((tone(c)+(ign(gl_FragCoord.xy+3.)-.5)/200.)*a,a);}
vec3 fog(vec3 c,vec3 P){float d=distance(P,uCam);return mix(c,uFog.rgb,1.-exp(-max(d-4.,0.)*uFog.a));}
`;
export const COM = PRE + `uniform vec3 uCam;uniform float uT;uniform sampler2DArray uTex;layout(location=0) out vec4 oC;\n` + STREET + `
vec3 gE;
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 alb,float ro,float me,float ao){
 float t;vec3 Q=P+N*.03,E=(amb(Q,N)*1.05+lampL(Q,N,.12)+shopL(Q,N))*ao,kc=vec3(0.);float nl=dot(N,uKey);if(nl>0.){vec3 s=sunT(Q,0.,t);if(s.r+s.g+s.b>.001)kc=uKeyC*s*shadow(P+N*uSR.y)*nl;}
 vec3 c=alb*(1.-me)*(E+kc);gE=E*.42;if(uMr>.5)return c+alb*me*E*.8;
 vec3 f0=mix(vec3(.04),alb,me);float nv=clamp(dot(N,V),0.,1.);vec3 F=f0+(max(vec3(1.-ro),f0)-f0)*pow(1.-nv,5.),e=gE;
 if(ro<.62||me>.3){gE=env(P+N*.02,reflect(-V,N),ro);e=mix(gE,e,ro*ro*.75)*mix(.5,1.,ao);}
 float a=max(ro*ro,.03);vec3 H=normalize(uKey+V);float nh=max(dot(N,H),0.),q=nh*nh*(a*a-1.)+1.;c+=e*F*(1.-.55*ro)+kc*F*min(a*a/(3.14*q*q),12.)*.5;return c;}
`;
const BMP = (h, k) => `
#ifndef LITE
 if(uMr<.5){vec3 dx=dFdx(vP),dy=dFdy(vP),a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a),hx=dFdx(${h}),hy=dFdy(${h});vec3 g=sign(de)*(hx*a+hy*b);vec3 N1=normalize((abs(de)+1e-9)*N-${k}*g);N=normalize(mix(N,N1,clamp(1.7-length(dx+dy)*26.,0.,1.)));}
#endif
`;
const H2 = `float h2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}\n`;
// ---- 店・建物・道の物。aG.x=番号（店・灯り・部品）、aG.y=ふさがれ具合、aG.z/w=使い道いろいろ、aM.w=印
const VW = PRE + `in vec3 position;in vec4 aN,aC,aM,aG;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform sampler2D uLt;uniform float uT,uWind;uniform vec4 uAge;
out vec3 vP;out vec2 vU;flat out ivec3 vK;out vec3 vN,vC;out vec4 vM;out vec3 vG;
vec3 qr(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
void main(){int k=int(aM.w*255.+.5),id=int(aG.x+.5);vec3 p=position,n=aN.xyz;float e=aM.z*4.;vec3 g=vec3(aG.y/255.,aG.z/255.,aG.w/255.);
 if(id>=100&&id<140){id-=100;float o=texelFetch(uLt,ivec2(id,0),0).z;if(o<.30){gl_Position=vec4(0.,0.,-9.,1.);return;}p.z+=sign(p.z)*(1.-smoothstep(.30,.92,o))*1.5;}   // 店の外に出す物：シャッターが開くと、店の中からすべり出る
 if(k==${K.SWAY}){float w=g.y,s=uT*1.7+p.x*2.1+p.z*1.7;vec2 d=vec2(sin(s)+.5*sin(s*2.3+1.),cos(s*.8+p.x)+.4*sin(s*1.9))*.045*w*uWind;p.xz+=d;p.y+=.012*w*sin(s*1.3);n=normalize(n+vec3(d.x*3.,0.,d.y*3.));}
 else if(k==${K.CUT}){p.xz+=g.y*.03*uWind*vec2(sin(uT*.9+p.x*3.+p.y*2.),cos(uT*.7+p.z*3.));}
 else if(k==${K.MOVE}){vec4 a=texelFetch(uLt,ivec2(id,5),0),q=texelFetch(uLt,ivec2(id,6),0);if(a.w<.5){gl_Position=vec4(0.,0.,-9.,1.);return;}p=qr(q,p)+a.xyz;n=qr(q,n);}
 else if(k==${K.BONE}){float b=texelFetch(uLt,ivec2(id,3),0).w;if(b>=.995){gl_Position=vec4(0.,0.,-9.,1.);return;}p.y+=b*b*9.;p.x+=b*b*2.*sin(float(id)*2.);}
 vP=p;vN=n;vU=uv;vC=pow(aC.rgb,vec3(2.2));vK=ivec3(int(aC.w*255.+.5),k,id);vM=vec4(aM.x,aM.y,aN.w*.03,e);vG=g;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const IN = `in vec3 vP;in vec2 vU;flat in ivec3 vK;in vec3 vN,vC;in vec4 vM;in vec3 vG;\n`;
const FW = COM + IN + H2 + `uniform sampler2D uNm,uGd;uniform vec4 uFar;
void main(){int k=vK.y;vec2 gx=dFdx(vU),gy=dFdy(vU);vec4 t;
#ifndef HA
 if(vK.x==255||k==${K.SIGN}||k==${K.NEON})t=textureGrad(uNm,vU,gx,gy);else if(vK.x==254||k==${K.TANA}||k==${K.MADO})t=textureGrad(uGd,vU,gx,gy);else
#endif
 t=textureGrad(uTex,vec3(vU,float(vK.x)),gx,gy);if(vK.x==${T.noise})t.rgb=vec3((t.r+t.g)*.5);float al=1.;   // むらの絵は、明るさだけを使う（色のまだらにしない）
#ifdef HA
#ifdef LITE
 if(t.a<.45)discard;
#else
 al=clamp((t.a-.42)/max(fwidth(t.a),.0001)+.5,0.,1.);if(al<.02)discard;t.a=.5;
#endif
#endif
 vec3 V=uCam-vP;float d=length(V);V/=d;vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;float ro=vM.x,me=vM.y,ht=t.a,ao=vG.x,e=vM.w;vec3 alb=t.rgb*vC;
#ifndef HA
 if(k==${K.TUBE}){vec4 a=lt(vK.z,0);vec3 c=(vK.x>=254?t.rgb*vC*1.25:vC)*(lt(vK.z,7).rgb*a.x*e*1.6+.03);if(me>.5){float nv=abs(dot(N,V)),y=vP.y*34.,w=fwidth(y),q=clamp(1.35-w*1.7,0.,1.);c=c*(.30+.80*nv*nv)*mix(.86,smoothstep(.02,.30,abs(fract(y)-.5))*.52+.48,q)+vC*uSkE*.05;float m=max(c.r,max(c.g,c.b));c*=min(1.,1.05/max(m,.01)*(.72+.28*min(m,2.)*.5));}oC=fin(fog(c,vP),1.);return;}
 if(uRain.y>.01&&N.y>.25)alb=mix(alb,vec3(.78,.82,.88),uRain.y*smoothstep(.25,.6,N.y)*max(step(6.7,vP.y),1.-under(vP.x))*(k==${K.FAR}?.92:smoothstep(.25,.5,t.g+.2)));
 if(k==${K.FAR}){vec3 E=uSkE*(.42+.38*N.y)+uFlE*.10+uGaE*.10;vec3 c=alb*(E+uKeyC*max(dot(N,uKey),0.)*.55+uNiE*1.5)+vC*t.rgb*e*uFar.y;float f=1.-exp(-max(d-20.,0.)*uFar.z);oC=fin(mix(c,mix(uSk1,skyc(-V),.5)*uFar.x,f),1.);return;}
#endif
 vec4 z=textureLod(uTex,vec3(vec2(vP.x+vP.z*.83,abs(N.y)>.6?vP.z-vP.x*.31:vP.y)*.19,${T.noise}.),clamp(log2(d*.25),0.,6.));
#ifdef HA
 alb*=.88+.24*z.r;vec3 c=lit(vP,N,V,alb,max(ro,.7),0.,ao);if(uMr<.5)c+=alb*vec3(1.05,1.,.8)*amb(vP,-N)*.42;oC=fin(fog(c,vP),1.);oC.a=al;
#else
 bool sg=k==${K.SIGN}||k==${K.NEON},rm=k==${K.ROOM}||k==${K.TANA},md=k==${K.MADO},lm=k==${K.LAMP},wt=k==${K.WATER};
 float di=vG.z*smoothstep(.46,.80,z.r*.6+z.a*.4)*(1.-me*.5);   // 古さ（aG.w）
 if(!sg&&!rm&&!md){alb*=mix(.88+.24*z.r,1.,.35);alb=mix(alb,alb*vec3(.52,.46,.38)+vec3(.012,.008,.004),di*.85);ro=mix(ro,.95,di*.5);}
 vec4 a0=lm||wt||k==${K.STEAM}?vec4(0.):lt(min(vK.z,39),0);float I=0.;
 bool pn=lm&&me>.5;if(pn){me=0.;I=lt(vK.z,4).x;}else if(lm){I=lt(vK.z,4).x;alb=vec3(.78,.80,.76);ro=.25;ao=1.;}   // pn＝灯りの入った看板（門）
 if(k==${K.POLE}){float s=fract(vU.y*1.6+vU.x+uT*.16*step(.4,a0.x));alb=s<.27?vec3(.72,.03,.03):s>.5&&s<.77?vec3(.02,.12,.50):vec3(.86);ro=.18;}
 if(rm)alb*=mix(1.,ao,.8)*(1.-.25*vG.z);
 ` + BMP('ht', 'vM.z') + `
 if(wt)N=normalize(vec3((textureLod(uTex,vec3(vP.xz*.9+uT*.05,${T.noise}.),1.).r-.5)*.35,1.,(textureLod(uTex,vec3(vP.zx*.9-uT*.04,${T.noise}.),1.).g-.5)*.35));if(md)N=normalize(N+vec3((z.r-.5)*.03,(z.g-.5)*.03,0.));
 // 日の光（1回だけ）
 vec3 Q=vP+N*.03,s=vec3(0.),E,c;float tt,nl=dot(N,uKey),di0=max(abs(vP.z)-3.,0.);if(nl>0.&&!md&&!(rm&&di0>3.)){s=sunT(Q,0.,tt);if(s.r+s.g+s.b>.001)s*=uKeyC*shadow(vP+N*uSR.y)*nl;}
 if(rm){   // 店の中：蛍光灯の下。奥ほど、外の光がとどかない
  float fz=max(sign(-vP.z)*N.z,0.),up=.42+.38*N.y+.32*fz,f=mix(1.,.62,smoothstep(.5,4.,di0))*mix(.72,1.,smoothstep(.2,2.3,vP.y)),op=max(a0.z,.06);
  E=lt(vK.z,7).rgb*a0.x*up*f*1.25+(uFlE*.55+uRoE*.16+uGaE*.05+uNiE)*exp(-di0*.62)*op*(.55+.45*fz+.25*N.y)+s*op+uNiE*.3;c=alb*E;if(e>0.)c+=alb*e*a0.x;if(me>.3)c+=E*alb*.5;oC=fin(fog(c,vP),1.);return;}
 E=(amb(Q,N)*1.05+lampL(Q,N,.12)+shopL(Q,N))*ao;
 float nv=clamp(dot(N,V),0.,1.);vec3 ev=E*.42;if(uMr<.5&&(ro<.62||me>.3||md))ev=env(vP+N*.02,reflect(-V,N),md?.05:ro);
 if(md){   // 2階の窓：昼はカーテンが暗く見えて、ガラスに屋根がうつる。夜は、部屋の灯りで光る
  vec4 w=lt(vK.z,2);float on=a0.y*vG.y*4.,fl=1.+w.w*(.30*sin(uT*7.+sin(uT*3.1)*2.)*step(.2,fract(uT*.37)));vec3 q=t.rgb;c=q*E*.5+q*q*w.rgb*on*fl*.40*(.45+.7*t.a);c=mix(c,ev,uMr>.5?0.:clamp((.05+.95*pow(1.-nv,5.))*1.5,0.,.85));oC=fin(fog(c,vP),1.);return;}
 c=alb*(1.-me)*(E+s);if(uMr>.5)c+=alb*me*E*.8;else{vec3 f0=mix(vec3(.04),alb,me),F=f0+(max(vec3(1.-ro),f0)-f0)*pow(1.-nv,5.);float a=max(ro*ro,.03);vec3 H=normalize(uKey+V);float nh=max(dot(N,H),0.),q=nh*nh*(a*a-1.)+1.;c+=mix(ev,E*.42,ro*ro*.75)*mix(.5,1.,ao)*F*(1.-.55*ro)+s*F*min(a*a/(3.14*q*q),12.)*.5;}
 if(pn)c+=alb*I*dot(uLmC,vec3(.031));else if(lm)c=c*(1.-.5*min(I,1.))+uLmC*I*.15*(.55+.45*nv)*vC;
 else if(k==${K.POLE})c=c*.8+alb*(.16+1.1*a0.x*uFar.y);
 else if(k==${K.SIGN})c+=alb*lt(vK.z,7).rgb*a0.w*.10;
 else if(k==${K.NEON})c=c*(1.-.45*min(a0.w,1.))+t.rgb*t.rgb*vC*a0.w*e*(.85+.15*z.r);
 else if(wt)c=mix(c*.8,ev,clamp((.03+.97*pow(1.-nv,5.))*1.3,0.,1.));
 else if(e>0.)c+=alb*e*(k==${K.STEAM}?1.:a0.x);
 {float m=max(c.r,max(c.g,c.b)),a1=max(alb.r,max(alb.g,alb.b)),s1=1.-min(alb.r,min(alb.g,alb.b))/max(a1,.02);if(m>.9&&me<.5)c*=mix(1.,(.9+(m-.9)/(1.+(m-.9)*1.6))/m,max(smoothstep(.35,.75,s1),lm||k==${K.SIGN}?.8:0.));}
 oC=fin(fog(c,vP),1.);
#endif
}`;
// ---- ガラス：うすい色と、ふちほど強い映りこみ
const FL = COM + IN + `void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;vec4 z=textureLod(uTex,vec3(vec2(vP.x+vP.z,vP.y)*.35,${T.noise}.),0.);vec3 n=normalize(N+vec3(z.r-.5,z.g-.5,0.)*.016);float nv=clamp(dot(n,V),0.,1.),F=.045+.955*pow(1.-nv,5.);vec3 R=reflect(-V,n);vec3 c=env(vP+N*.02,R,.03)*F*1.05;float t;vec3 s=sunT(vP+N*.02,1.,t);c+=uKeyC*s*.006+amb(vP,N)*(.006+.012*smoothstep(.5,.9,z.b));float a=clamp(F*.8+vM.x*.12,0.,.9);vec3 o=fog(c+vC*vM.w*amb(vP,N),vP);if(uOut<.5)oC=vec4(min(o,vec3(40.)),a);else oC=vec4(tone(o)*.9,a);}`;
// ---- シャッター：板（スラット）が巻き取られて上がる。1枚ずつ、塗り・さび・昔の店の名前のあとがちがう
//  iA=[中心x, 店の顔のz, はば, 店の番号] iB=[絵の左,上,右,下（uNm2）] iC=[塗りの色rgb, さび] iD=[あせ, 絵の濃さ, 種, 高さ]
const VSH = PRE + `in vec3 position;in vec4 iA,iB,iC,iD;uniform mat4 viewMatrix,projectionMatrix;uniform sampler2D uLt;uniform float uT;out vec3 vP;out vec2 vS,vU;flat out vec4 vA,vI,vD;flat out float vO;flat out int vL;
void main(){int id=int(iA.w+.5);vec4 a=texelFetch(uLt,ivec2(id,0),0);float H=iD.w,o=clamp(a.z,0.,1.),yb=o*H,sd=iA.y<0.?1.:-1.;vec2 q=position.xy+vec2(.5,0.);float y=mix(yb,H,q.y);vec3 p=vec3(iA.x+(q.x-.5)*iA.z*sd,y,iA.y);if(o>.985)p.y=-50.;float jt=step(.001,o)*step(o,.98)*sin(uT*47.+float(id))*.0;p.z+=jt;vP=p;vS=vec2((q.x-.5)*iA.z,y-yb);vU=vec2(mix(iB.x,iB.z,q.x),mix(iB.w,iB.y,(y-yb)/H));vA=iA;vI=iC;vD=iD;vO=o;vL=id;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FSH = COM + H2 + `uniform sampler2D uNs;in vec3 vP;in vec2 vS,vU;flat in vec4 vA,vI,vD;flat in float vO;flat in int vL;
void main(){float sd=vA.y<0.?1.:-1.;vec3 V=uCam-vP;float d=length(V);V/=d;const float pt=.078;float v=vS.y/pt,w=fract(v),id=floor(v),px=max(fwidth(v),1e-4),det=clamp(1.3-px*2.2,0.,1.);
 // 1枚の板の丸み：上のほうがふくらみ、つぎ目がへこむ
 float ny=mix(0.,cos(clamp((w-.06)/.88,0.,1.)*3.14159)*-.62,det),gr=mix(.90,smoothstep(-px*.4,.10+px*.8,w)*smoothstep(1.+px*.4,.94-px*.8,w)*.75+.25,det);float wob=(textureLod(uTex,vec3(vec2(vS.x*.35,id*.37+vD.z),${T.noise}.),1.).r-.5);vec3 N=normalize(vec3(wob*.10*sd,-ny+wob*.10,sd));
 vec2 q=vec2(vS.x+vD.z*7.,vS.y);vec4 z=texture(uTex,vec3(q*.34,${T.noise}.)),z2=texture(uTex,vec3(q*vec2(1.7,.30)+.37,${T.noise}.)),z3=texture(uTex,vec3(q*1.9,${T.noise}.));
 vec4 g=texture(uNs,vU);float old=vI.a,fade=vD.x;vec3 base=pow(vI.rgb,vec3(2.2));
 vec3 alb=mix(base,mix(vec3(dot(base,vec3(.35,.5,.15))),vec3(.62,.60,.54),.35),fade*(.35+.5*smoothstep(.3,.7,z.b)));alb*=.86+.26*z.r;alb*=1.-.10*h2(vec2(id,vD.z*31.));   // 色あせ
 {vec3 gc=g.rgb/max(g.a,.01);alb=mix(alb,gc*gc*(.92+.16*z.r),g.a*vD.y);}   // 店の名前・はり紙・絵
 float low=smoothstep(.75,.0,vS.y),rs=smoothstep(.60-.30*old,.72-.24*old,z.g*.55+z2.r*.40+low*.30*old-.06+.10*(1.-gr)),sp=smoothstep(.74,.80,z3.a*.72+z.b*.34+old*.14-.10)*old;rs=clamp(max(rs*step(.12,old),sp*.8),0.,1.)*smoothstep(.10,.40,old);
 float st=smoothstep(.52,.85,z2.g*.6+z2.b*.4)*old*.55;alb=mix(alb,alb*vec3(.66,.52,.38),st);vec3 rc=mix(vec3(.20,.062,.020),vec3(.34,.13,.045),z3.r)*(.7+.6*z.a);alb=mix(alb,rc,rs*.92);
 float dirt=smoothstep(.5,.0,vS.y)*.30*(.4+.6*z.r);alb*=1.-dirt;alb*=mix(1.,gr,.80);
 float y0=vS.y;float bar=smoothstep(.095,.085,y0);if(bar>0.){alb=mix(alb,mix(vec3(.30,.31,.30),rc,old*.5*z3.r),bar);N=normalize(mix(N,vec3(0.,y0<.02?-.8:.0,sd),bar));}
 float lk=smoothstep(.055,.045,length((vec2(vS.x,y0)-vec2(0.,.36))*vec2(1.,1.35)));if(lk>0.){alb=mix(alb,vec3(.42,.42,.40)*(1.-.6*smoothstep(.018,.012,length(vec2(vS.x,y0)-vec2(0.,.36)))),lk);}
 // のき（看板）の下の影と、両わきのレールの影
 float ao=mix(.42,1.,smoothstep(0.,.75,2.62-vP.y))*mix(.62,1.,smoothstep(0.,.16,vA.z*.5-abs(vS.x)))*mix(.70,1.,smoothstep(.0,.22,vP.y));
 float ro=mix(.38,.61,max(rs,fade*.6));vec3 c=lit(vP,N,V,alb,ro,.0,ao);if(uMr<.5){float nv=clamp(dot(N,V),0.,1.);c+=gE*(1.-rs)*(.05+.22*pow(1.-nv,4.))*ao;}
 oC=fin(fog(c,vP),1.);}`;
// ---- 床：30cmのタイル。まん中に、ひし形のかざり。古い床は、すりへり・しみ・つぎはぎ。ぬれると、深くうつる
const VF = PRE + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const FF = COM + H2 + `in vec3 vP;uniform vec4 uTile;uniform mat4 uRFM;
#ifndef LITE
uniform sampler2D uRf,uRs;
#endif
float box(vec2 p,vec2 w){vec2 a=abs(fract(p-.5)-.5);vec2 q=smoothstep(w,vec2(0.),a);return max(q.x,q.y);}
void main(){vec3 V=uCam-vP;float d=length(V);V/=d;vec2 p=vP.xz;vec2 fw=fwidth(p);float px=max(fw.x,fw.y);vec4 z=texture(uTex,vec3(p*.11,${T.noise}.)),z2=texture(uTex,vec3(p*.62+.3,${T.noise}.)),as=texture(uTex,vec3(p*.45,${T.asphalt}.));
 float in0=smoothstep(-.02,.02,p.x)*smoothstep(116.02,115.98,p.x)*smoothstep(3.02,2.98,abs(p.y)),plz=smoothstep(54.-.02,54.02,p.x)*smoothstep(62.02,61.98,p.x);float nw=uTile.x;
 // タイルの模様
 vec2 q=p/.3,id=floor(q),f=fract(q);float a0=mod(id.x+id.y,2.);vec3 cA=mix(vec3(.600,.545,.420),vec3(.70,.68,.60),nw),cB=mix(vec3(.500,.470,.385),vec3(.60,.62,.57),nw),mint=mix(vec3(.300,.470,.400),vec3(.30,.60,.52),nw),sky=mix(vec3(.110,.330,.440),vec3(.05,.36,.56),nw),shu=mix(vec3(.500,.130,.070),vec3(.66,.12,.06),nw);
 float ph=abs(fract((id.x+.5)/18.)-.5)*18.,dm=ph+abs(id.y+.5)*1.55,az=abs(p.y);vec3 c=mix(cA,cB,a0);float r0=h2(id);
 if(plz<.5){if(dm<2.4)c=shu;else if(dm<4.6)c=mix(sky,sky*1.25,a0);else if(dm<6.4)c=mint;if(az>2.1&&az<2.4)c=mint*.95;else if(az>=2.4)c=cB*.80;}
 else{vec2 w=p-vec2(58.,0.);float rr=length((floor(w/.3)+.5)*.3);c=mod(floor(rr/.6),2.)<.5?cA:rr<1.4?shu:rr<2.8?sky:mint;if(rr>4.2)c=mix(cA,cB,a0);}
 float far=smoothstep(.07,.22,px);c=mix(c*(.88+.24*r0),c,far*.6);float gw=.018+px*1.2/.3*.35,gt=max(smoothstep(.5-gw,.5,abs(f.x-.5)),smoothstep(.5-gw,.5,abs(f.y-.5)))*(1.-smoothstep(.05,.20,px));
 float gh=.020+px*8.,gb=max(smoothstep(.5-gh,.5,abs(f.x-.5)),smoothstep(.5-gh,.5,abs(f.y-.5)))*(1.-smoothstep(.03,.10,px)),ht=-gb*.0022;c=mix(c,vec3(.20,.18,.15),gt*.62);
 // すりへり・しみ・ひび・つぎはぎ
 float old=1.-nw*.85,wear=smoothstep(2.3,.6,az)*.5+z.g*.5;c=mix(c,mix(vec3(dot(c,vec3(.35,.5,.15))),vec3(.50,.47,.41),.6),old*.42*wear);c*=mix(1.,.74+.42*z.r,old*.8);c*=1.-old*.30*smoothstep(.62,.80,z2.g*.6+z.a*.4);
 {float k=h2(floor(p/vec2(3.6,1.5))+3.);vec2 e=abs(fract(p/vec2(3.6,1.5))-.5);if(k>.90&&old>.5&&plz<.5&&az<2.1){float m=smoothstep(.5,.485,max(e.x,e.y));c=mix(c,vec3(.36,.345,.32)*(.8+.4*z2.r),m);gt*=1.-m;ht*=1.-m;}}
 {vec2 b=fract(p*vec2(1.1,1.3))-.5;float g0=h2(floor(p*vec2(1.1,1.3))+9.);c*=1.-old*.42*step(.62,g0)*smoothstep(.030,.018,length(b-(vec2(h2(vec2(g0,1.)),h2(vec2(g0,2.)))-.5)*.7));}
 // みぞのふた・マンホール
 {float g1=smoothstep(.01,.0,abs(az-2.76)-.09);if(g1>0.){float s=smoothstep(.30,.5,abs(fract(p.x/.045)-.5));s=mix(s,.55,smoothstep(.01,.03,px));c=mix(c,vec3(.13,.13,.125)*(.35+.9*s),g1);ht-=g1*(1.-s)*.004;}
 vec2 mc=vec2(floor(p.x/27.)*27.+15.7,.95);float rr=length(p-mc);if(rr<.34&&p.x<112.){vec2 w=p-mc;float an=atan(w.y,w.x),pt=smoothstep(.0,.25,sin(an*8.)*sin(rr*60.))*smoothstep(.30,.28,rr)+smoothstep(.31,.32,rr);c=mix(vec3(.10,.10,.095),vec3(.24,.24,.22),mix(pt,.5,smoothstep(.005,.03,px)));ht=pt*.003;gt=0.;}}
 // 道の外（門の外・よこの道）
 if(in0<.5&&plz<.5||abs(p.y)>3.02){c=as.rgb*vec3(.32,.325,.33);ht=as.a*.004;float ln=0.;if(plz>.5){ln=smoothstep(.09,.07,abs(abs(p.x-58.)-2.6))*step(3.4,abs(p.y));}else{vec2 w=vec2(p.x<0.?-p.x:p.x-116.,p.y);ln=step(1.2,w.x)*step(w.x,3.6)*smoothstep(.25,.23,abs(fract(p.y/.95)-.5));}c=mix(c,vec3(.62)*(.6+.5*z2.r),ln*.75);gt=0.;}
 // ぬれ：雨（門のそば・広場・雨もりの所は深い）、朝の水まき
 float gp=gap(p.x,9.),op=1.-under(p.x),wt=uWet.x*clamp(.62+gp*.9+op,0.,1.),mz=uWet.y*smoothstep(.40,.62,z.b*.55+z2.r*.25+.30*smoothstep(.8,2.4,az))*in0,w=max(wt*smoothstep(.10,.55,.42+z.r*.55),mz*.85);float pud=max(uWet.x*clamp(op*1.1+gp*.6+.62,0.,1.)*smoothstep(.50,.60,z.b*.6+z.g*.4+.14*op),mz*smoothstep(.60,.72,z.r*.6+z2.g*.35));for(int i=0;i<3;i++){vec3 b=lt(24+i,4).xyz;if(b.z>0.)pud=max(pud,smoothstep(.75,.35,length((p-b.xy)*vec2(1.,1.2))+(z2.r-.5)*.5)*b.z);}
 if(uRain.y>.01){float sn=uRain.y*max(1.-in0,plz)*smoothstep(.12,.50,z.g*.7+z2.r*.3+.18)*(1.-.45*smoothstep(1.6,.4,az)*smoothstep(.35,.7,z2.b));c=mix(c,vec3(.76,.80,.86)*(.92+.12*z2.r),sn);w*=1.-sn;pud*=1.-sn;gt*=1.-sn;}
 c*=mix(1.,.48,w);c=mix(c,c*.62,pud*.7);
 vec3 N=vec3(0.,1.,0.);if(uMr<.5&&d<26.){vec3 dx=dFdx(vP),dy=dFdy(vP);vec3 a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a),h=ht*(1.-pud),hx=dFdx(h),hy=dFdy(h);vec3 g=sign(de)*(hx*a+hy*b);N=normalize(mix(N,normalize((abs(de)+1e-9)*N-g*4.),clamp(1.5-px*30.,0.,1.)));}
 // 雨の輪
 if(uRain.x>.01){float rn=uRain.x*clamp(op+gp*.55,0.,1.);if(rn>.05&&px<.03)for(int i=0;i<2;i++){vec2 g=p*(2.2+float(i)*1.3)+float(i)*3.7,c0=floor(g);float h=h2(c0+floor(uT*1.3+h2(c0)*7.)*.13),a=fract(uT*1.3+h2(c0)*7.);vec2 e=fract(g)-.5-(vec2(h,h2(c0+5.))-.5)*.5;float r=length(e);N.xz+=normalize(e+1e-4)*sin((r-a*.45)*60.)*smoothstep(.09,.0,abs(r-a*.45))*(1.-a)*.30*rn;}N=normalize(N);}
 float ro=mix(mix(.46,.30,nw),.10,max(w*.75,pud));float t;vec3 E=amb(vP,N)*1.05+lampL(vP,N,.06)+shopL(vP,N);vec3 s=sunT(vP+vec3(0.,.02,0.),0.,t);vec3 kc=vec3(0.);if(s.r+s.g+s.b>.001)kc=uKeyC*s*max(dot(N,uKey),0.)*shadow(vP+vec3(0.,.02,0.));
 float edge=mix(.62,1.,smoothstep(0.,.55,3.02-az))*1.;if(in0<.5)edge=1.;vec3 o=c*(E*edge+kc);
#ifndef LITE
 if(uMr<.5){vec4 q4=uRFM*vec4(vP+vec3(N.x,0.,N.z)*.55,1.);vec2 uv=q4.xy/q4.w;vec3 m=mix(textureLod(uRf,uv,0.).rgb,textureLod(uRs,uv,mix(2.2,0.,pud)).rgb,max(pud,w*.45));float nv=clamp(dot(N,V),0.,1.),F=(mix(.040,.075,max(w,pud))+.96*pow(1.-nv,mix(4.6,3.3,max(w*.8,pud)))),g=mix(mix(.34,.58,nw)*(1.-gt*.7)*(.55+.55*z2.b),1.05,max(w*.7,pud));F*=g;o=o*(1.-F*.8)+m*F;}
#else
 {float nv=clamp(dot(N,V),0.,1.),F=.04+.96*pow(1.-nv,5.);o=mix(o,env(vP+N*.02,reflect(-V,N),ro),F*mix(.3,.9,max(w,pud)));}
#endif
 {vec3 H=normalize(uKey+V);float a=ro*ro,nh=max(dot(N,H),0.),q0=nh*nh*(a*a-1.)+1.;o+=kc*min(a*a/(3.14*q0*q0),10.)*.05;}
 oC=fin(fog(o,vP),1.);}`;
// ---- かさ：雨や雪の日に、屋根のない所を歩く人がさす。iP=場所と向き iQ=色と開きぐあい。aK=[布0/ぼう1, 明るさ]
const VK = PRE + `in vec3 position,normal;in vec2 aK;in vec4 iP,iQ;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP,vN,vC;out float vT;
void main(){float o=iQ.a;vec3 p=position,n=normal;if(aK.x<.5){p.xz*=mix(.10,1.,o);p.y=mix(p.y*3.,p.y,o);}float c=cos(iP.w),s=sin(iP.w);p=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s)+iP.xyz;n=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);vP=p;vN=n;vC=aK.x>.5?vec3(.10,.095,.09):pow(iQ.rgb,vec3(2.2))*aK.y;vT=1.-aK.x;gl_Position=o<.02?vec4(0.,0.,-9.,1.):projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FK = COM + `in vec3 vP,vN,vC;in float vT;void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);if(dot(N,V)<0.)N=-N;vec3 c=lit(vP,N,V,vC,.45,0.,1.);if(uMr<.5)c+=vC*vT*amb(vP,-N)*.30;oC=fin(fog(c,vP),1.);}`;
// ---- 屋根の波板：下から見ると、日をためて光る。板ごとの色・よごれ・雨だれ・穴。aG.x=たての番号（0〜39）
const VR = PRE + `in vec3 position;in vec4 aB;uniform mat4 viewMatrix,projectionMatrix;uniform sampler2D uLt;uniform float uT;out vec3 vP,vN;out vec2 vQ;flat out vec4 vB;
void main(){int id=int(aB.x+.5);vec4 b=texelFetch(uLt,ivec2(id,3),0);vec3 p=position;float r=length(vec2(p.y-5.1375,p.z));vN=vec3(0.,-(p.y-5.1375)/r,-p.z/r);float l=b.z;if(l>=.995||b.x<.01&&l<=0.){gl_Position=vec4(0.,0.,-9.,1.);return;}
 vQ=vec2(p.x,p.z);if(l>0.){float s=aB.y,c=aB.z,a=l*l,side=sign(p.z+.001);p.y+=a*11.+a*sin(s*9.+uT*2.)*.5;p.x+=a*(3.+s*3.);p.z+=a*side*2.4;float an=l*1.1*(s-.3);vec2 q=vec2(p.x-c,p.y-7.);p.x=c+q.x*cos(an)-q.y*sin(an);p.y=7.+q.x*sin(an)+q.y*cos(an);}vP=p;vB=vec4(b.xyz,aB.w);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FR = COM + H2 + `in vec3 vP,vN;in vec2 vQ;flat in vec4 vB;uniform vec4 uFar;
void main(){vec3 V=uCam-vP;float d=length(V);V/=d;vec4 g=textureLod(uGo,vec2(vQ.x/LN,vQ.y/6.5+.5),max(0.,log2(fwidth(vQ.x)*17.6+fwidth(vQ.y)*8.)));if(g.a>.97&&vB.z<=0.)discard;vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;
 float px=fwidth(vQ.x),w=vQ.x/.076,wv=sin(w*6.2832),k=clamp(1.2-px*22.,0.,1.);vec4 z=texture(uTex,vec3(vQ*vec2(.23,.31),${T.noise}.)),z2=texture(uTex,vec3(vQ*vec2(.9,.16)+.4,${T.noise}.));
 vec3 pc=g.rgb,L=uKey;float fs=pow(max(dot(-V,L),0.),5.);   // 日のほうを見ると、すけて明るい
 vec3 c=pc*uRoE*(1.+k*.13*wv+(z.r-.5)*.22);c+=pc*uKeyC*(.045+.20*fs)*(1.+k*.22*sin(w*6.2832+1.2));
 float ar=length(vec2(vP.z,0.))/3.25;c*=mix(1.05,.72,ar*ar);   // のきに近いほど、暗い
 c+=pc*(lampL(vP,vec3(0.,-1.,0.),.35)*.16+uNiE*.7);
 if(uRain.x>.01){vec2 q=vQ*vec2(3.1,2.7),i=floor(q);float h=h2(i+floor(uT*2.2+h2(i)*5.)*.17),a=fract(uT*2.2+h2(i)*5.);float r=length(fract(q)-.5-(vec2(h,h2(i+2.))-.5)*.6);c*=1.-uRain.x*.60*smoothstep(.17,.05,r)*(1.-a)*clamp(1.4-px*18.,0.,1.);float rv=smoothstep(.62,.8,textureLod(uTex,vec3(vec2(vQ.x*.9,vQ.y*.10-uT*.25*sign(vQ.y)),${T.noise}.),1.).g);c*=1.-.36*rv*uRain.x;}
 if(uRain.y>.01)c*=mix(1.,.30+.35*z.g,uRain.y*smoothstep(1.,.35,ar+(z.r-.5)*.5)*.8);   // 雪がのる
 
#ifdef LITE
 if(uFar.w>0.&&ign(gl_FragCoord.xy)>1.-uFar.w)discard;
#endif
 oC=fin(fog(c,vP),1.);oC.a=1.-uFar.w;}`;
// ---- 屋根の絵を作る：たて2048（116m）×よこ128（6.5m）
const VO = PRE + `in vec3 position;out vec2 vV;void main(){vV=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}`;
const FG = PRE + `uniform sampler2D uLt;uniform sampler2DArray uTex;uniform vec4 uAge;in vec2 vV;layout(location=0) out vec4 oC;` + H2 + `
void main(){float x=vV.x*116.,z=(vV.y-.5)*6.5;if(x>54.&&x<62.){oC=vec4(1.);return;}float u=x<54.?x:x-8.;int b=int(clamp(floor(u/2.7),0.,39.));float fx=fract(u/2.7),cy=(z/6.5+.5)*8.,iy=floor(cy),fy=fract(cy);vec4 s=texelFetch(uLt,ivec2(b,3),0);
 vec4 no=texture(uTex,vec3(vec2(x,z)*vec2(.13,.17),${T.noise}.)),n2=texture(uTex,vec3(vec2(x*.8,z*.12)+.3,${T.noise}.));
 // 色板のならび：青・黄・朱が、ななめに並んで、交わる
 float m=mod(float(b),8.),k=0.;vec3 c=vec3(.93,.95,.90);float dir=.30;float a1=mod(m,8.),a2=mod(7.-m,8.);if(iy==a1)k=1.;if(iy==a2)k=mod(floor(float(b)/8.),2.)<.5?2.:3.;if(k==1.){c=vec3(.055,.40,.88);dir=.95;}else if(k==2.){c=vec3(1.,.66,.045);dir=.90;}else if(k==3.){c=vec3(.98,.17,.05);dir=.95;}
 float nw=s.y,ag=uAge.x*(1.-nw);if(nw>.5&&k==0.){c=vec3(.94,.98,1.);dir=.42;}
 // 古さ：日やけ・こけ・雨だれ。われた板・ぬけた板
 c=mix(c,c*vec3(.86,.80,.60),ag*(.35+.5*no.r));float st=smoothstep(.45,.85,n2.g*.6+no.b*.4);c*=1.-ag*.55*st;dir*=1.-ag*.45*st;float ed=smoothstep(.30,.0,min(fy,1.-fy));c*=1.-ag*.28*ed*no.g;
 float h=h2(vec2(float(b)*1.7,iy*3.1));float hole=step(1.-.035*max(0.,ag*2.4-.9),h);
 if(hole>.5){float e=min(min(fx,1.-fx)*2.7,min(fy,1.-fy)*.81);float cr=smoothstep(.02,.14,e-(no.a-.5)*.30);dir=mix(dir,1.,cr);c=mix(c,vec3(1.),cr);}
 else if(h2(vec2(float(b)*2.3+4.,iy*1.9))<.05*ag*(k<.5?1.:0.)){c=vec3(.08,.20,.42);dir=.10;}   // 青いシートのつぎあて
 // 骨の影：たてのアーチ（2.7mごと）と、よこの桟
 float bar=min(abs(fx),abs(1.-fx))*2.7,mj=mod(float(b)+step(.5,fx),4.)<.5?.13:.045,pb=min(fy,1.-fy)*.81;float sh=max(smoothstep(mj+.03,mj,bar),smoothstep(.045,.022,pb));float bn=1.-s.w;dir*=1.-sh*.90*bn;c*=1.-sh*.35*bn;
 float pr=s.x;oC=mix(vec4(1.),vec4(c,clamp(dir,0.,.88+.12*hole)),pr);}`;
// ---- 空
const VS = PRE + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=p.xyww;}`;
const FS = COM + H2 + `uniform vec4 uCl;uniform float uStar;in vec3 vD;
void main(){vec3 d=normalize(vD);vec3 c=skyc(d);float s=max(dot(d,uKey),0.);c+=uSunC*(smoothstep(.9994,.9997,s)+.10*pow(s,300.)+.05*pow(s,40.));if(uStar>.01&&d.y>.02){vec2 q=vec2(atan(d.x,-d.z),d.y)*70.,i=floor(q),f=fract(q)-.5;float h=h2(i);if(h>.93)c+=uStar*smoothstep(.10,.0,length(f-(vec2(h2(i+3.),h2(i+7.))-.5)*.6))*(h-.93)*9.;}
 vec2 q=d.xz/(max(d.y,0.)+.18)*.10+vec2(uT*.0012,0.);vec4 n=texture(uTex,vec3(q,${T.noise}.)),n2=texture(uTex,vec3(q*2.3+.3,${T.noise}.));float cv=smoothstep(uCl.a,uCl.a+.25,n.r*.65+n2.g*.35)*smoothstep(0.,.12,d.y);c=mix(c,uCl.rgb*(.6+.6*n2.r)+uSk2*.5*exp(-max(d.y,0.)*5.)*(.4+.6*s),cv*.8);oC=fin(c,1.);}`;
// ---- 小さな板（ほこり・湯気・雨・雪・お金・花びら・丸い影）。iP 場所と回り iS 大きさ・絵の番号・足し算の割合 iC 色
const VX = PRE + `in vec3 position;in vec4 iP,iS,iC;uniform mat4 viewMatrix,projectionMatrix;out vec2 vU;out vec4 vC;out float vA;out vec3 vP;flat out int vK;
void main(){vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),u=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);float c=cos(iP.w),s=sin(iP.w),cell=iS.z;if(cell>31.5){cell-=32.;r=vec3(1.,0.,0.);u=vec3(0.,0.,-1.);}else if(cell>15.5){cell-=16.;u=vec3(0.,1.,0.);r=normalize(vec3(r.x,0.,r.z));c=1.;s=0.;}
 vec2 q0=position.xy*iS.xy,q=vec2(q0.x*c-q0.y*s,q0.x*s+q0.y*c);vP=iP.xyz+r*q.x+u*q.y;vU=position.xy*2.;vK=int(cell+.5);vC=iC;vA=iS.w;gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}`;
// 0 やわらかな玉 1 つぶ 2 星 3 お金 4 輪 5 丸い影（かけ算） 6 雨 7 雪 8 紙・花びら 9 ハート 10 湯気 11 はんこ
const FX = COM + `in vec2 vU;in vec4 vC;in float vA;in vec3 vP;flat in int vK;
void main(){float d=length(vU),a=0.;vec3 c=vC.rgb;if(vK==0)a=pow(max(1.-d,0.),2.2);else if(vK==1)a=exp(-d*d*9.)+.25*max(1.-d,0.);else if(vK==2){float g=atan(vU.y,vU.x),q=mix(.46,1.,pow(abs(cos(g*2.5+.785)),1.6));a=smoothstep(q,q-.12,d)*.9+.4*pow(max(1.-d,0.),2.);}
 else if(vK==3){a=smoothstep(1.,.92,d);float rim=smoothstep(.78,.84,d),ho=smoothstep(.27,.22,d);c*=(1.+.5*rim)*(.75+.5*(vU.y*.5+.5));c*=1.-.5*smoothstep(.34,.30,d);a*=1.-ho;}
 else if(vK==4)a=smoothstep(.18,.0,abs(d-.82))*.8;else if(vK==5)a=pow(max(1.-d,0.),1.3);else if(vK==6)a=smoothstep(1.,.2,abs(vU.x))*(1.-abs(vU.y))*.7;else if(vK==7)a=smoothstep(1.,.3,d);else if(vK==8)a=smoothstep(1.,.85,length(vU*vec2(1.,1.25)));
 else if(vK==9){vec2 q=vU*1.25;q.y=q.y*.95+.18-abs(q.x)*.62;a=smoothstep(1.,.90,length(q)*1.12);}
 else if(vK==10){vec4 n=textureLod(uTex,vec3(vU*.16+vec2(vC.a*7.+vP.x*.3,-uT*.10),${T.noise}.),0.);a=pow(max(1.-d,0.),1.4)*smoothstep(.25,.75,n.r*.7+n.g*.4);}
 else{float r=smoothstep(.10,.05,abs(d-.86))+smoothstep(.92,.88,max(abs(vU.x*1.5),abs(vU.y*3.)))*.0;a=max(r,smoothstep(.62,.56,max(abs(vU.x),abs(vU.y)*1.4))*(.75+.25*step(.3,fract(vU.x*3.))));}
 a*=vC.a;if(a<.004)discard;if(vA<.5&&vK!=5){vec3 N=normalize(uCam-vP);c*=vK==10?(amb(vP,N)+uKeyC*sunT(vP,2.,d)*.25+lampL(vP,N,.6)*.8+shopL(vP,N)):vec3(amb(vP,N)+lampL(vP,N,.5)+shopL(vP,N)+.02);}if(uOut<.5)oC=vec4(c*a,a*(1.-vA));else oC=vec4(tone(c)*a,a*(1.-vA));}`;
// ---- 影の絵
const VD = PRE + `in vec3 position;in vec4 aM,aG,aC;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform sampler2D uLt;out vec2 vU;flat out ivec2 vK;void main(){int k=int(aM.w*255.+.5),id=int(aG.x+.5);vec3 p=position;if(id>=100&&id<140){id-=100;float o=texelFetch(uLt,ivec2(id,0),0).z;if(o<.30){gl_Position=vec4(0.,0.,-9.,1.);return;}p.z+=sign(p.z)*(1.-smoothstep(.30,.92,o))*1.5;}vU=uv;vK=ivec2(int(aC.w*255.+.5),k);if(k==${K.MOVE}||k==${K.BONE}||k==${K.TUBE}||k==${K.FAR}){gl_Position=vec4(0.,0.,-9.,1.);return;}gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FD = PRE + `uniform sampler2DArray uTex;in vec2 vU;flat in ivec2 vK;layout(location=0) out vec4 oC;void main(){
#ifdef HA
 if(texture(uTex,vec3(vU,float(vK.x))).a<.45)discard;
#endif
 oC=vec4(1.);}`;
// ---- 空気：目の前から奥へ、何か所かで「日が当たっているか・何色か」を調べて足す（半分の大きさ）
const FV = COM + `uniform sampler2D tZ;uniform vec4 uPj,uMs;uniform vec2 uPc;uniform mat4 uIV;in vec2 vV;
void main(){float z=textureLod(tZ,vV,0.).x*2.-1.;z=2.*uPj.z*uPj.w/(uPj.w+uPj.z-z*(uPj.w-uPj.z));vec3 rd=(uIV*vec4((vV*2.-1.-uPc)*uPj.xy,-1.,0.)).xyz;float L=length(rd),far=min(z*L,uMs.w);rd/=L;float s0=.8,j=ign(gl_FragCoord.xy),a=s0,T1=1.;vec3 S=vec3(0.);const int N=14;float sg=max(dot(rd,uKey),0.),ph=.40+1.1*pow(sg,3.)+1.2*pow(sg,14.);
 for(int i=0;i<N;i++){float f=(float(i)+1.)/float(N),b=mix(s0,far,f*(.35+.65*f)),dt=b-a;vec3 P=uCam+rd*mix(a,b,j);a=b;if(abs(P.z)>3.05&&P.x>0.&&P.x<54.||P.y>8.2)continue;float n=textureLod(uTex,vec3(P.xz*.05+vec2(uT*.004,P.y*.10),${T.noise}.),0.).r;float d=uMs.x*(.6+.8*n);float t;vec3 c=uRoE*gap(P.x,200.)*.10+uRoE*.05+(lampL(P,normalize(vec3(0.,1.,0.)),.8)+shopL(P,vec3(0.,1.,0.))*.4)*uMs.z;
#ifndef LITE
  if(uMs.y>0.){vec3 s=sunT(P,.8,t);if(s.r+s.g+s.b>.002)c+=uKeyC*s*ph*uMs.y;}
#endif
  float w=1.-exp(-d*dt);S+=T1*w*c;T1*=1.-w;}
 oC=vec4(S,T1);}`;
// ---- 仕上げ：すみの影とぼかし／光のにじみ・空気の重ね・ピントのぼけ・色
const FA = PRE + `uniform sampler2D tA,tZ;uniform vec4 uPj;uniform vec2 uPx,uPc;uniform int uMode;in vec2 vV;layout(location=0) out vec4 oC;
float lz(vec2 u){float z=textureLod(tZ,u,0.).x*2.-1.;return 2.*uPj.z*uPj.w/(uPj.w+uPj.z-z*(uPj.w-uPj.z));}vec3 P(vec2 u){float z=lz(u);return vec3((u*2.-1.-uPc)*uPj.xy*z,-z);}
void main(){if(uMode==0){vec3 p=P(vV);if(-p.z>60.){oC=vec4(1.);return;}vec3 a=P(vV+vec2(uPx.x,0.))-p,b=p-P(vV-vec2(uPx.x,0.)),c=P(vV+vec2(0.,uPx.y))-p,d=p-P(vV-vec2(0.,uPx.y)),n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d));
 float R=clamp(-p.z*.05,.20,.85),an=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.283,o=0.;vec2 r=R/(-p.z)/uPj.xy*.5;r=min(r,vec2(.10));
 for(int i=0;i<10;i++){float f=(float(i)+.5)/10.,g=an+float(i)*2.39996;vec3 q=P(vV+vec2(cos(g),sin(g))*sqrt(f)*r)-p;float l=length(q);o+=max(0.,dot(n,q)/(l+1e-3)-.09)*smoothstep(R*1.7,R*.2,l);}oC=vec4(clamp(1.-o/10.*2.5,0.,1.));}
 else{float z=lz(vV),s=0.,w=0.;vec2 d=uMode==1?vec2(uPx.x,0.):vec2(0.,uPx.y);for(int i=-3;i<=3;i++){vec2 u=vV+d*float(i);float k=exp(-float(i*i)*.16)*exp(-abs(lz(u)-z)/(z*.012+.02));s+=textureLod(tA,u,0.).x*k;w+=k;}oC=vec4(s/w);}}`;
const FB = PRE + `uniform sampler2D tA,tB,tC,tZ,tV;uniform vec4 uPj,uFo,uGrade,uVg;uniform vec2 uPx,uPv;uniform int uMode;uniform float uK,uExp,uAo,uVo,uGn;in vec2 vV;layout(location=0) out vec4 oC;` + TONE + `
float zz(vec2 u){float z=textureLod(tZ,u,0.).x*2.-1.;return 2.*uPj.z*uPj.w/(uPj.w+uPj.z-z*(uPj.w-uPj.z));}
float ao4(float z){float a=0.,w=1e-4;for(int i=0;i<4;i++){vec2 u=vV+(vec2(float(i&1),float(i>>1))*2.-1.)*uPx;float k=1./(abs(zz(u)-z)/(z*.006)+.06);a+=textureLod(tC,u,0.).x*k;w+=k;}return a/w;}
vec3 s(vec2 o,float l){vec3 c=textureLod(tA,vV+o*uPx,l).rgb;return (c.r>=0.&&c.g>=0.&&c.b>=0.)?min(c,vec3(30.)):vec3(0.);}
float lm(vec2 o){float l=dot(textureLod(tA,vV+o*uPx,0.).rgb,vec3(.3,.6,.1))*uExp;return l/(1.+l);}
vec3 tw(vec2 o){vec3 c=s(o,0.);return c/(1.+dot(c,vec3(.3,.6,.1))*uExp);}
vec3 aa(){float a=lm(vec2(-1.)),b=lm(vec2(1.,-1.)),c=lm(vec2(-1.,1.)),d=lm(vec2(1.)),m=lm(vec2(0.)),lo=min(m,min(min(a,b),min(c,d))),hi=max(m,max(max(a,b),max(c,d)));if(hi-lo<max(.022,hi*.075))return s(vec2(0.),0.);
 vec2 D=vec2(c+d-a-b,a+c-b-d);D=clamp(D/(min(abs(D.x),abs(D.y))+max((a+b+c+d)*.03,.0078)),-7.,7.);vec3 A=.5*(tw(D*-.1667)+tw(D*.1667)),B=A*.5+.25*(tw(D*-.5)+tw(D*.5));float l=dot(B,vec3(.3,.6,.1))*uExp;if(l<lo||l>hi)B=A;return B/max(.02,1.-dot(B,vec3(.3,.6,.1))*uExp);}
vec4 veil(float z){vec4 s=vec4(0.);float w=1e-4;for(int i=0;i<9;i++){vec2 o=vec2(float(i%3)-1.,float(i/3)-1.),u=vV+o*uPv*1.15;float k=exp(-dot(o,o)*.35)/(abs(zz(u)-z)/(z*.05+.2)+.25);s+=textureLod(tV,u,0.)*k;w+=k;}return s/w;}
void main(){if(uMode==0){vec3 c=(s(vec2(-.5,-.5),0.)+s(vec2(.5,-.5),0.)+s(vec2(-.5,.5),0.)+s(vec2(.5,.5),0.))*.125+(s(vec2(-1.),0.)+s(vec2(1.,-1.),0.)+s(vec2(-1.,1.),0.)+s(vec2(1.),0.))*.125;if(uK>0.){c*=uExp;float m=max(c.r,max(c.g,c.b));c*=smoothstep(uVg.x,uVg.y,m);c/=1.+m*.10;}oC=vec4(c,1.);}
 else if(uMode==1){vec3 c=s(vec2(0.),0.)*4.+(s(vec2(-1.,0.),0.)+s(vec2(1.,0.),0.)+s(vec2(0.,1.),0.)+s(vec2(0.,-1.),0.))*2.+s(vec2(-1.),0.)+s(vec2(1.,-1.),0.)+s(vec2(-1.,1.),0.)+s(vec2(1.),0.);oC=vec4(c/16.*uK,1.);}
 else{vec3 c=aa();float z=zz(vV);
 float co=max(1.-smoothstep(uFo.x,uFo.y,z),smoothstep(uFo.z,uFo.w,z)*.8)*uK;if(co>.03){float r=co*3.4,h=r*.5;vec3 b=s(vec2(r,r*.4),0.)+s(vec2(-r*.4,r),0.)+s(vec2(-r,-r*.4),0.)+s(vec2(r*.4,-r),0.)+s(vec2(h*.6,h),0.)+s(vec2(-h,h*.6),0.)+s(vec2(-h*.6,-h),0.)+s(vec2(h,-h*.6),0.)+c;c=mix(c,b/9.,min(1.,co*2.2));}
 if(uAo>0.){float a=ao4(z),m=dot(c,vec3(.333))*uExp;a=mix(1.,a,uAo*(1.-smoothstep(1.2,3.,m)));c*=a;}
 if(uVo>.5){vec4 v=veil(z);c=c*v.a+v.rgb;}
 c+=textureLod(tB,vV,0.).rgb*uVg.w/max(uExp,.01);vec2 q=vV-.5;c*=1.-uVg.x*smoothstep(uVg.y,uVg.z,dot(q,q)*2.);
 vec3 o=tone(c);float g=fract(sin(dot(gl_FragCoord.xy+fract(uGn)*97.,vec2(12.9898,78.233)))*43758.5453)-.5;oC=vec4(o+g*.014*(1.-.6*dot(o,vec3(.333))),1.);}}`;
// 床の映りこみ：近いほど大きく、たてに長くぼかす
const FQ = PRE + `uniform sampler2D tA;uniform vec2 uDr;uniform vec4 uQ;uniform float uL;in vec2 vV;layout(location=0) out vec4 oC;
void main(){float d=uQ.z/max(uQ.x+(vV.y*2.-1.)*uQ.y,.02),s=uQ.w*mix(.080,.020,clamp(d*.06,0.,1.)),w=0.;vec3 c=vec3(0.);for(int i=-6;i<=6;i++){float o=float(i)/6.,g=exp(-o*o*2.);c+=g*textureLod(tA,vV+uDr*o*s,uL).rgb;w+=g;}oC=vec4(c/w,1.);}`;
export function materials(U, lite) {
  const raw = (vertexShader, fragmentShader, o = {}, un = U) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader, fragmentShader, uniforms: un, toneMapped: false, fog: false, lights: false, ...o, defines: { ...(lite ? { LITE: 1 } : {}), ...(o.defines || {}) } });
  const mixd = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation, depthWrite: false }, D = THREE.DoubleSide, po = { side: D, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 3 }, np = { depthTest: false, depthWrite: false };
  const S = { tZ: u(null), uPj: u(V4()), uPc: u(V2()) }, us = { ...U, uNs: u(null) };
  const pb = () => ({ tA: u(null), tB: u(null), tC: u(null), tZ: S.tZ, tV: u(null), uPj: S.uPj, uFo: u(V4(0, 0, 60, 90)), uVg: u(V4(.4, .25, 1, .5)), uPx: u(V2()), uPv: u(V2()), uMode: u(0), uK: u(1), uAo: u(1), uVo: u(0), uExp: U.uExp, uGrade: U.uGrade, uGn: u(0) });
  return { S, raw, mixd, us,
    world: raw(VW, FW, { side: D }), leaf: raw(VW, FW, { side: D, alphaToCoverage: !lite, defines: { HA: 1 } }), glass: raw(VW, FL, { ...mixd, side: D }), shut: raw(VSH, FSH, { side: D }, us), floor: raw(VF, FF), roof: raw(VR, FR, { side: D, alphaToCoverage: !lite }), sky: raw(VS, FS, { side: THREE.BackSide, depthWrite: false }), kasa: raw(VK, FK, { side: D }), fx: raw(VX, FX, { ...mixd, side: D }),
    dWorld: raw(VD, FD, po), dLeaf: raw(VD, FD, { ...po, defines: { HA: 1 } }), gobo: raw(VO, FG, np), veil: raw(VO, FV, np, { ...U, ...S, uMs: u(V4(.02, 1, .5, 60)), uIV: u(new THREE.Matrix4()) }),
    pF: raw(VO, FQ, np, { tA: u(null), uDr: u(V2()), uQ: u(V4()), uL: u(0) }), pA: raw(VO, FA, np, { tA: u(null), tZ: S.tZ, uPj: S.uPj, uPc: S.uPc, uPx: u(V2()), uMode: u(0) }), pB: raw(VO, FB, np, pb()), pUp: raw(VO, FB, { ...np, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation }, pb()),
  };
}
