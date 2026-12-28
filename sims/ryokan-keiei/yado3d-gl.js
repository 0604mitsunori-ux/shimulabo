// 宿の3D：シェーダー
//  物（木・瓦・石・雪）／障子の窓（和紙のすけ方・さんの影・中の人の影）／ガラス／水（鏡の絵＋波・雨の輪・泡）／木の葉／空／湯けむり／霧と光のすじ／小さな板／影／仕上げ
// 光の考え方：客室の灯り・提灯・行灯・街灯は「灯りの箱」（uLv 色・uLd 来る向き）にまとめ、壁も雪も葉も湯けむりも人も、みんな同じ箱を読む。窓が1つ消えると、軒下も地面も湯けむりも、そこだけ暗くなる。
import { THREE, T, K } from './yado3d-geo.js';
export const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), V4 = (x = 0, y = 0, z = 0, w = 0) => new THREE.Vector4(x, y, z, w), u = value => ({ value });
export const uniforms = () => ({
  uTime: u(0), uWind: u(1), uCam: u(V3()), uTex: u(null), uWv: u(null), uN3: u(null), uLf: u(null), uSh: u(null), uSM: u(new THREE.Matrix4()), uKey: u(V4(0, 1, 0, 0)), uKeyC: u(V3()), uSR: u(V4(.0016, .04, 1, 0)),
  uSky: u(V3()), uGnd: u(V3()), uLv: u(null), uLd: u(null), uL0: u(V3()), uLi: u(V3(1, 1, 1)), uLK: u(V4(1, 1, 1, 1)), uRm: u(null), uFog: u(V4()), uFg: u(V4(0, 3, 0, 0)), uExp: u(1), uOut: u(1), uSnow: u(0), uWet: u(0), uAge: u(.4), uInn: u(V3()), uGrs: u(V3(.4, .6, .25)),
  uRef: u(null), uRM: u(new THREE.Matrix4()), uPl: u(V4(-1.4, 0, 1, 0)), uWt: u(V4(.02, .05, .06, 1)), uWa: u(V4(1, .3, 0, 0)), uRain: u(0), uMr: u(0), uSn: u(8), uSk0: u(V3()), uSk1: u(V3()), uSk2: u(V3()), uSunD: u(V4(0, 1, 0, .999)), uSunC: u(V3()), uCl: u(V4(1, 1, 1, .5)), uStar: u(0), uCu: u(V4()), uLm: u(1), uGrade: u(V4(0, 0, 0, 1)), uAk: u(.25), uPth: u(V4(0, 2, 4, 1)), uPet: u(V4()), uPeb: u(V4()),
  uPal: u(Array.from({ length: 48 }, () => V4())), uAt: u(new THREE.Vector2(4, 4)), uFwd: u(V4(0, 0, -1, 40)), uNor: u(new THREE.Vector2(1, 1.02)), uFire: u(V4()), uFx: u(null), uPose: u(null), uPp: u(null),
});
const PRE = `precision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;precision highp sampler2DShadow;precision highp sampler3D;\n`;
export const TONE = `
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
vec3 tone(vec3 c){c*=uExp;float x=min(c.r,min(c.g,c.b)),o=x<.08?x-6.25*x*x:.04;c-=o*.70;float p=max(c.r,max(c.g,c.b));if(p>.66){float d=.34,n=1.-d*d/(p+d-.66);c*=n/p;c=mix(c,vec3(n),1.-1./(.11*(p-n)+1.));}
 float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,uGrade.w);c+=uGrade.rgb*(1.-l)*(1.-l);c=pow(clamp(c,0.,1.),vec3(.4545));return mix(c,c*c*(3.-2.*c),.16);}
`;
const COM = PRE + `
uniform vec3 uCam,uKeyC,uSky,uGnd,uL0,uLi,uInn,uGrs,uSk0,uSk1,uSk2,uSunC;uniform vec4 uKey,uSR,uFog,uFg,uGrade,uLK,uPl,uSunD;uniform mat4 uSM;uniform float uTime,uExp,uOut,uSnow,uWet,uAge,uRain,uLm,uMr,uSn;
uniform sampler2DArray uTex;uniform sampler3D uLv,uLd;out vec4 oC;
#ifndef LITE
uniform sampler2DShadow uSh;
#endif` + TONE + `
#ifdef LITE
float shadow(vec3 p){return uSR.z;}
#else
float shadow(vec3 p){if(uSR.x<=0.)return uSR.z;vec3 q=(uSM*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);float m=max(e.x,e.y);if(m>.498||q.z>=1.)return 1.;if(uMr>.5)return textureLod(uSh,q,0.);   // 水の鏡の中は、軽く描く
 float a=ign(gl_FragCoord.xy)*6.2832,k=0.;for(int i=0;i<8;i++){if(float(i)>=uSn)break;float f=(float(i)+.5)/uSn,g=a+float(i)*2.39996;k+=textureLod(uSh,vec3(q.xy+vec2(cos(g),sin(g))*sqrt(f)*uSR.x,q.z),0.);}return mix(1.,k/uSn,smoothstep(.498,.46,m));}
#endif
float shad1(vec3 p){
#ifdef LITE
 return uSR.z;
#else
 if(uSR.x<=0.)return uSR.z;vec3 q=(uSM*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);if(max(e.x,e.y)>.498||q.z>=1.)return 1.;return textureLod(uSh,q,0.);
#endif
}
struct LV{vec3 c,d;float s;};
LV vol(vec3 P){vec3 q=(P-uL0)*uLi,e=min(smoothstep(vec3(0.),vec3(.05),q),smoothstep(vec3(1.),vec3(.95),q));float k=e.x*e.z*min(1.,e.y+step(q.y,.5));if(k<=0.)return LV(vec3(0.),vec3(0.),1.);vec4 a=textureLod(uLv,q,0.);return LV(a.rgb*a.rgb*4.*uLK.rgb*k,textureLod(uLd,q,0.).xyz*2.008-1.004,mix(1.,a.a,k));}
vec3 irr(LV v,vec3 N){float l=length(v.d);return v.c*(mix(.60,max(dot(N,v.d)/max(l,.001)*.80+.20,0.)*1.42,clamp(l,0.,1.))+.07);}
vec3 skyc(vec3 R){float h=max(R.y,0.);vec3 c=mix(uSk1,uSk0,pow(h,.46))+uSk2*exp(-h*15.)*(.35+.65*max(0.,dot(normalize(R.xz+1e-4),normalize(uSunD.xz+1e-4))));return mix(uGnd,c,smoothstep(-.12,.10,R.y));}
vec4 fin(vec3 c,float a){if(uOut<.5)return vec4(min(c,vec3(40.)),a);return vec4((tone(c)+(ign(gl_FragCoord.xy+3.)-.5)/200.)*a,a);}
// 遠くほど空気の色に。低い所ほど濃い。日のある方は明るい
vec3 fog(vec3 c,vec3 P){vec3 q=P-uCam;float d=length(q),h=exp(-max(P.y-uFg.x,0.)/uFg.y)*uFg.z,k=1.-exp(-(d*d*uFog.a*uFog.a+max(d-18.,0.)*h));float s=max(dot(q/d,uSunD.xyz),0.);return mix(c,uFog.rgb+uSunC*(pow(s,10.)*uFg.w),k);}
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 alb,float ro,float me,float ao){
 LV v=vol(P+N*.30);vec3 bl=irr(v,N)*(.4+.6*ao),amb=mix(uGnd,uSky,N.y*.5+.5)*ao*mix(v.s*v.s,1.,.10);float nl=dot(N,uKey.xyz);vec3 kc=vec3(0.);if(nl>0.)kc=uKeyC*shadow(P+N*uSR.y)*nl;
 vec3 f0=mix(vec3(.04),alb,me);float nv=clamp(dot(N,V),0.,1.);vec3 F=f0+(max(vec3(1.-ro),f0)-f0)*pow(1.-nv,5.);vec3 R=reflect(-V,N);
#ifdef LITE
 vec3 env=uSky*.6;
#else
 vec3 env=mix(skyc(R),mix(uGnd,uSky,R.y*.5+.5),ro*ro)*(.15+.85*v.s)*ao;
#endif
 float a=max(ro*ro,.04);vec3 H=normalize(uKey.xyz+V);float nh=max(dot(N,H),0.),q=nh*nh*(a*a-1.)+1.;vec3 sp=kc*F*min(a*a/(3.14*q*q),16.)*.6;
 {float l=length(v.d);vec3 L=v.d/max(l,.001);H=normalize(L+V);nh=max(dot(N,H),0.);q=nh*nh*(a*a-1.)+1.;sp+=v.c*max(dot(N,L),0.)*l*F*min(a*a/(3.14*q*q),10.)*.8;}
 return alb*(1.-me)*(bl+amb+kc)+env*F+sp;}
`;
const BMP = `
#ifndef LITE
 if(uMr<.5){vec3 dx=dFdx(vP),dy=dFdy(vP),a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a),hx=dFdx(HT),hy=dFdy(HT);vec3 g=sign(de)*(hx*a+hy*b);N=normalize((abs(de)+1e-9)*N-BK*g);}
#endif
`;
// 雪が積もる所の色
const SNW = `vec3 z3=texture(uTex,vec3(vP.xz*.23,${T.snow}.)).rgb;`;

// ---- 物
const WIND = `uniform float uWind;uniform vec2 uNor;vec3 sway(vec3 p,float w,float ph){float a=sin(uTime*1.7+p.x*1.6+ph*6.)+.5*sin(uTime*2.9+p.x*3.7+ph*9.);p.z+=w*w*uWind*(.07*a+.05);p.x+=w*w*uWind*.03*sin(uTime*1.3+p.x);return p;}
vec3 warp(vec3 p,int k,float w,float ph){if(k==${K.SWAY})return sway(p,w,ph);if(k==${K.NOREN}){p=sway(p,w*uNor.x,ph);p.y+=(1.-uNor.x)*w*uNor.y;return p;}if(k==${K.KOI}){float t=uTime,g=min(uWind,1.6);p.y+=w*w*(-1.2*max(0.,.70-g)+.42*g*sin(t*2.3+ph*6.-w*5.5));p.z+=w*g*.60*sin(t*1.7+ph*9.-w*4.2);return p;}if(k==${K.MOVE}){float q=abs(fract(uTime/26.+ph)*2.-1.);p.x+=(smoothstep(.10,.90,q)-.5)*w*15.94;}return p;}
`;
const VW = PRE + `in vec3 position;in vec4 aN,aC,aM,aG;in vec2 uv;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform sampler2D uRm;uniform float uTime,uSnow;
out vec3 vP;out vec2 vU;flat out ivec3 vK;centroid out vec3 vN,vC;centroid out vec4 vM;out vec4 vG;` + WIND + `void main(){int k=int(aM.w*255.+.5),id=int(aG.x+.5);vec3 p=position;float w=aG.z/255.,ph=aG.w/255.;vec4 rm=texelFetch(uRm,ivec2(id,0),0);
 if(k==${K.SWAY}||k>=${K.KOI})p=warp(p,k,w,ph);else if(k==${K.SNOW})p.y-=(1.-uSnow)*w*ph;else if(k==${K.SLIDE})p.x+=(ph>.5?1.:-1.)*w*2.*rm.z;else if(k==${K.AMADO}){float q=(1.-texelFetch(uRm,ivec2(id,2),0).x)*w*2.;if(ph>.75)p.y+=q;else p.x+=ph>.25?q:-q;}
 p=(modelMatrix*vec4(p,1.)).xyz;vP=p;vN=mat3(modelMatrix)*aN.xyz;vU=uv;vC=pow(aC.rgb,vec3(2.2));vK=ivec3(int(aC.w*255.+.5),k,int(aG.w+.5));vM=vec4(aM.x,aM.y,aN.w*.03,aM.z*4.*rm.x);vG=vec4(aG.y/255.,w,rm.y,rm.w);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const IN = `in vec3 vP;in vec2 vU;flat in ivec3 vK;centroid in vec3 vN,vC;centroid in vec4 vM;in vec4 vG;\n`;
// ぬれた地面に映る灯り：反射した光の行き先（宿の正面）を、鏡の絵からさがす
const REFL = `uniform sampler2D uRef;uniform mat4 uRM;
vec3 wetRef(vec3 P,vec3 R,float sp,float l){float z=min(R.z,-.02),t=clamp((uPl.y-P.z)/z,0.,60.);vec3 Q=P+R*t;Q.y=max(Q.y,uPl.x+.02);if(uPl.w>.5){vec3 v=normalize(uCam-P);Q=P+(R-vec3(-v.x,v.y,-v.z))*1.5;Q.y=.1;}   // 近づいた時は、地面を鏡にした絵を使う
 vec4 q=uRM*vec4(Q,1.);vec2 r=q.xy/max(q.w,.01);float j=ign(gl_FragCoord.xy)-.5;vec3 c=vec3(0.);for(int i=0;i<4;i++)c+=textureLod(uRef,r+vec2(0.,(float(i)-1.5+j)*sp),l).rgb;return c*.25*smoothstep(1.02,.94,max(abs(r.x*2.-1.),abs(r.y*2.-1.)));}
`;
const TINT = `vec3 tint(float w){return mix(vec3(1.,.56,.23),vec3(1.,.82,.60),w);}\n`;
const FW = COM + REFL + TINT + IN + `
#ifdef SIGN
uniform sampler2DArray uNm;
#endif
uniform vec4 uPth;
void main(){int k=vK.y;
#ifdef SIGN
 vec4 t=texture(uNm,vec3(vU,0.));t.a=.5;
#else
 vec4 t=texture(uTex,vec3(vU,float(vK.x)));
#endif
 float al=1.;if(k==${K.CUT}){
#ifdef LITE
 if(t.a<.45)discard;
#else
 al=clamp((t.a-.42)/max(fwidth(t.a),.0001)+.5,0.,1.);if(al<.02)discard;
#endif
 }
 vec3 V=uCam-vP;float d=length(V);V/=d;vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;float up=abs(N.y);
 vec4 z=texture(uTex,vec3(vec2(vP.x+vP.z*.83,up>.6?vP.z-vP.x*.31:vP.y)*.13,${T.noise}.)),y=texture(uTex,vec3(vec2(vP.x*1.3+vP.z,up>.6?vP.z:vP.y*.28)*.61+.3,${T.noise}.));
 float ht=t.a;vec3 alb=t.rgb;if(vK.x==${T.grass}||k==${K.FAR})alb*=uGrs*2.1;if(k==${K.WET}){vec4 t2=texture(uTex,vec3(vP.xz*.31,float(vK.z)));if(vK.z==${T.grass})t2.rgb*=uGrs*2.1/max(vC,vec3(.05));float m=smoothstep(-.16,.16,vG.y-.5+(z.r-.5)*.9+(t2.a-t.a)*.22+(vG.y-.5)*1.1);alb=mix(alb,t2.rgb*vec3(1.02,1.02,1.),m);ht=mix(t.a,t2.a,m);}
 alb*=vC;
#ifndef LITE
 if(uMr>.5&&k!=${K.ROOM}){float sn=0.;if(uSnow>.01&&k!=${K.SWAY}&&k<10)sn=clamp(uSnow*1.25,0.,1.)*vG.x*smoothstep(.40,.60,N.y*.95+(k==${K.WET}?.24:0.));alb=mix(alb,vec3(.80,.86,.94),sn);LV v=vol(vP+N*.30);float nl=dot(N,uKey.xyz);vec3 c=alb*(irr(v,N)+mix(uGnd,uSky,N.y*.5+.5)*mix(v.s*v.s,1.,.10)+(nl>0.?uKeyC*nl*shad1(vP+N*uSR.y):vec3(0.)));float e=vM.w;if(e>0.){vec3 g=tint(vG.z);if(k==${K.PAPER})c=c*.35+vC*g*e*uLK.a*.85;else c+=alb*g*e*uLK.a;}oC=fin(fog(c,vP),1.);oC.a=al;return;}   // 水の鏡の中：細かい模様・ぬれ・古さをはぶく
#endif
 float ro=vM.x,me=vM.y,fr0=1.;if(k==${K.FAR}){vec4 w=texture(uTex,vec3(vec2(vP.x+vP.z*.6,vP.y*1.6-vP.z*.4)*.0125,${T.noise}.)),w2=texture(uTex,vec3(vec2(vP.x-vP.z*.4,vP.y*1.3)*.041+.4,${T.noise}.));fr0=smoothstep(.36,.62,w.r*.50+w.g*.22+w2.r*.28);alb*=mix(.60,1.22,fr0);}
 if(k==${K.ROOM}){vec3 c=alb*(vM.w*tint(vG.z)*uLK.a+uInn);oC=fin(fog(c,vP),al);oC.a=al;return;}
 // 古さ：しみ・雨だれ・苔・色あせ
 float di=uAge*smoothstep(.50,.80,z.r*.62+z.a*.34+y.g*.16);alb*=mix(.86+.28*z.r,1.,.35);alb*=mix(vec3(1.),vec3(.52,.47,.40),di*.75);if(vK.x==${T.kawara}||vK.x==${T.ishi}||vK.x==${T.rock}){float ms=smoothstep(.56,.74,z.g*.7+y.r*.35)*smoothstep(-.1,.5,N.y)*(vK.x==${T.kawara}?uAge*.85:.62);alb=mix(alb,vec3(.060,.082,.026)*(.6+.8*y.b),ms);ro=mix(ro,.96,ms);}
 ro=mix(ro,.94,di*.6);` + BMP.replaceAll('HT', 'ht').replace('BK', 'vM.z') + `
 // 水ぎわと雨でぬれた所
 float sn=0.,wt=max(uWet*vG.x*smoothstep(-.2,.6,N.y+.25),smoothstep(.34,.05,vP.y-uPl.x+(z.b-.5)*.3)*uPl.z);wt*=1.-me;float pud=k==${K.WET}?smoothstep(.52,.66,z.g*.5+y.g*.3+(1.-ht)*.24)*uWet:0.;
 if(uSnow>.01&&k!=${K.SWAY}&&k<10){vec3 G=normalize(vN);float lm=mix(N.y,G.y*sign(dot(G,N)+1e-4),.86)*.95+(z.g-.5)*.42+(y.r-.5)*.20+(t.a-.5)*.16+(k==${K.WET}?.24-uPth.w*max(smoothstep(uPth.y+.5,uPth.y-.5,abs(vP.x-uPth.x)+(z.b-.5)*1.4)*step(-.5,vP.z)*step(vP.z,6.1),.8*smoothstep(1.0,.35,abs(vP.z-uPth.z)+(z.g-.5)*1.3)):0.);sn=clamp(uSnow*1.25,0.,1.)*vG.x*smoothstep(.36,.62,lm);if(k==${K.FAR})sn*=mix(.22,1.,fr0);}
 alb*=mix(1.,.44,wt*.9);ro=mix(ro,.22,wt*.75);if(sn>0.){alb=mix(alb,vec3(.80,.86,.94),sn);ro=mix(ro,.78,sn);me*=1.-sn;N=normalize(mix(N,normalize(vN*sign(dot(vN,N)+1e-4)),sn*.8));}
 vec3 c=lit(vP,N,V,alb,ro,me,1.);
#ifndef LITE
 if((k==${K.WET}||vK.x==${T.pave}&&N.y>.6)&&uWet>.02&&uMr<.5){float q=(1.-sn)*uWet*(k==${K.WET}?1.:vG.x*.85);vec3 n2=normalize(mix(N,vec3(0.,1.,0.),.35+.6*pud)),R=reflect(-V,n2);R.y=abs(R.y);float F=(.05+.95*pow(1.-clamp(dot(n2,V),0.,1.),4.))*q*mix(.55,1.,pud);c=mix(c,wetRef(vP,R,mix(.035,.006,pud),mix(2.6,.6,pud))*1.25,clamp(F*1.5,0.,.85));}
#endif
 float e=vM.w;if(e>0.){vec3 g=tint(vG.z);if(k==${K.PAPER}){float f=clamp(dot(N,V),0.,1.),h=abs(vU.y-.44);if(h>.6)h=.12;
#ifdef SIGN
 g*=(.50+.62*f)*mix(vec3(.10,.035,.012),vec3(.86),smoothstep(.15,.75,t.r));   // 提灯の字は、灯りの中でも墨のまま読める
#else
 g*=(.55+.75*f)*(1.18-1.15*h*h*2.2)*mix(1.,t.r,.6);
#endif
 c=c*.35+vC*g*e*uLK.a;}else c+=alb*g*e*uLK.a;}
 oC=fin(fog(c,vP),1.);oC.a=al;}`;

// ---- 雪のかぶさり（屋根・手すり・灯籠・岩の上の、厚みのある雪）
const FSN = COM + IN + `void main(){if(uSnow<.02)discard;vec3 V=normalize(uCam-vP),N=normalize(vN);vec4 t=texture(uTex,vec3(vP.xz*.42+vP.y*.2,${T.snow}.)),s=texture(uTex,vec3(vP.xz*1.7,${T.snow}.));float ht=t.a+s.a*.35;` + BMP.replaceAll('HT', 'ht').replace('BK', '.055') + `
 vec3 c=lit(vP,N,V,vec3(.84,.885,.95),.72,0.,1.);LV v=vol(vP-N*.25);c+=vec3(.30,.36,.46)*(uSky*.16)+v.c*vec3(.9,.72,.55)*.10;
#ifndef LITE
 float g=fract(sin(dot(floor(vP.xz*60.)+floor(vP.y*60.),vec2(12.99,78.23)))*43758.5);c+=step(.9965,g)*(uKeyC+v.c)*.9*step(.0,dot(N,V)-.1);   // 雪の粒の光
#endif
 oC=fin(fog(c,vP),1.);}`;

// ---- 障子の窓。vU=窓の中の場所（0〜1）、aM.x=さんの数（横）、aM.y=（たて）、id=部屋。rm x 灯り y 色 z あき w 人影
const VJ = PRE + `in vec3 position;in vec4 aN,aC,aM,aG;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform sampler2D uRm;
out vec3 vP;out vec2 vU;centroid out vec3 vN;flat out vec4 vA,vB;flat out vec4 vS;out float vL;void main(){int id=int(aG.x+.5);vec4 a=texelFetch(uRm,ivec2(id,0),0),b=texelFetch(uRm,ivec2(id,1),0);vec3 p=position;float w=aG.z/255.;p.x+=(aG.w>127.?1.:-1.)*w*2.*(abs(aG.w-127.5)<40.?max(a.z-1.,0.):a.z);vP=p;vN=aN.xyz;vU=uv;vA=a;vB=b;vS=vec4(floor(aM.x*255.+.5),floor(aM.y*255.+.5),aC.rg*8.);vL=p.x;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FJ = COM + `in vec3 vP;in vec2 vU;centroid in vec3 vN;flat in vec4 vA,vB,vS;in float vL;
float cap(vec2 p,vec2 a,vec2 b,float r){p-=a;b-=a;return length(p-b*clamp(dot(p,b)/dot(b,b),0.,1.))-r;}
float un(float a,float b,float k){float h=clamp(.5+.5*(b-a)/k,0.,1.);return mix(b,a,h)-k*h*(1.-h);}
// 中の人の影（浴衣）。p＝足もとからの長さ(m)。1 座ってお茶 2 立って歩く 3 子ども 4 ふとんを敷く人 5 窓辺でのびをする人
float man(vec2 p,int k,float t){float d;if(k==2){float s=sin(t*3.2),b=.012*abs(s);p.y-=b;d=cap(p,vec2(-.06+.07*s,.05),vec2(-.03,.75),.085);d=min(d,cap(p,vec2(.06-.07*s,.05),vec2(.03,.75),.085));d=un(d,cap(p,vec2(0.,.72),vec2(0.,1.24),.17),.12);d=un(d,cap(p,vec2(.03,1.26),vec2(.12+.05*s,.86),.075),.06);d=min(d,cap(p,vec2(.12+.05*s,1.0),vec2(.12+.05*s,.84),.10));}
 else if(k==3){float j=abs(sin(t*4.));p.y-=.16*j;d=un(cap(p,vec2(0.,.10),vec2(0.,.62),.13),cap(p,vec2(-.02,.62),vec2(-.27,.80+.12*j),.045),.05);d=un(d,cap(p,vec2(.02,.62),vec2(.27,.82+.10*j),.045),.05);return un(d,length(p-vec2(0.,.90))-.125,.04);}
 else if(k==4){float s=.5+.5*sin(t*1.1);d=cap(p,vec2(-.15,.06),vec2(-.10,.62),.11);d=un(d,cap(p,vec2(-.08,.70),vec2(.36,.92-.10*s),.155),.12);d=un(d,cap(p,vec2(.34,.86),vec2(.52,.42-.12*s),.055),.06);return un(d,length(p-vec2(.52,1.0-.12*s))-.115,.04);}
 else{float s=k==5?1.:smoothstep(.55,.95,sin(t*.7));d=cap(p,vec2(-.22,.10),vec2(.26,.10),.12);d=un(d,cap(p,vec2(0.,.18),vec2(0.,.60),.165),.12);vec2 h=k==5?vec2(.24,1.12):mix(vec2(.34,.46),vec2(.12,.74),s);d=un(d,cap(p,vec2(.10,.62),mix(vec2(.10,.62),h,.55)+vec2(.10,-.10),.060),.05);d=un(d,cap(p,mix(vec2(.10,.62),h,.55)+vec2(.10,-.10),h,.045),.04);p.y+=.42;p.y-=0.;return un(d,length(p-vec2(.02,1.28))-.112,.04);}
 d=un(d,length(p-vec2(.02,1.50))-.112,.035);return min(d,length(p-vec2(-.05,1.60))-.06);}
void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;vec2 g=vU*vS.xy,w=fwidth(g)*.75+.012,f=abs(fract(g-.5)-.5);vec4 z=texture(uTex,vec3(vP.xy*.9+vB.x*7.,${T.noise}.)),y=texture(uTex,vec3(vP.xy*vec2(3.1,.9),${T.noise}.));
 vec2 th=vec2(.030)*vS.xy/vS.zw*1.2;float ln=max(smoothstep(th.x+w.x,max(th.x-w.x,0.),f.x)*min(1.,2.4*th.x/w.x+.3),smoothstep(th.y+w.y,max(th.y-w.y,0.),f.y)*min(1.,2.4*th.y/w.y+.3));
 float ed=min(min(vU.x*vS.z,(1.-vU.x)*vS.z),min(vU.y*vS.w,(1.-vU.y)*vS.w)),fr=smoothstep(.055,.035,ed);
 float fib=.94+.10*(z.r-.5)+.10*(y.g-.5);LV v=vol(vP+N*.35);vec3 am=mix(uGnd,uSky,.55)*(.25+.75*v.s)+irr(v,N)*.7+uKeyC*max(dot(N,uKey.xyz),0.)*shadow(vP+N*.06);
 vec3 pap=vec3(.80,.755,.66)*mix(1.,.80,uAge*z.a),wood=vec3(.085,.050,.026);vec3 c=mix(pap*fib,wood,max(ln*.42,fr))*am;c+=pap*fib*(1.-ln*.50)*(1.-fr)*uInn*.95;
 float l=vA.x;if(l>.003){vec2 q=vec2(vL-vB.z,vP.y-vB.w);float r=length((q-vec2(0.,1.62))*vec2(.62,.86)),gl=.20+.80*exp(-r*r*.80)+.42*exp(-r*r*5.);
  int k=int(vA.w+.5);float s=0.;if(k>0){float tt=uTime+vB.x*37.;vec2 m=q;float so=.055;if(k==2){float p=fract(uTime*.055+vB.x),x=(p<.5?p*4.-1.:3.-p*4.)*1.25;m.x-=x;if(p>=.5)m.x=-m.x;}else{m.x-=(vB.y-.5)*1.1;if(vB.x>.5)m.x=-m.x;}
   s=smoothstep(so,-so*.6,man(m,k,tt));if(k==1){vec2 n=q;n.x+=(vB.y-.5)*1.1-.1;if(vB.x<=.5)n.x=n.x;n.x=-n.x;s=max(s,smoothstep(so,-so*.6,man(n-vec2(.62,0.),1,tt+9.))*step(.35,vB.y));s=max(s,smoothstep(.05,-.02,cap(q,vec2(-.55,.36),vec2(.55,.36),.03)));}}
  vec3 hot=mix(vec3(1.,.60,.25),vec3(1.,.36,.085),clamp(r*.62,0.,1.));hot=mix(hot,vec3(1.,.80,.56),vA.y*.6);vec3 e=hot*gl*fib*(1.-s*.80)*l;e*=1.-ln*.70;e=mix(e,e*vec3(.10,.07,.05),fr);c+=e*uLK.a*.86;}
 oC=fin(fog(c,vP),1.);}`;

// ---- ガラス：うすい色と、ふちほど強い映りこみ
const FL = COM + REFL + IN + `void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;float nv=clamp(dot(N,V),0.,1.),F=.05+.95*pow(1.-nv,5.);vec3 R=reflect(-V,normalize(N+vec3(sin(vP.x*2.1+vP.y)*.006,cos(vP.x*1.3)*.006,0.)));LV v=vol(vP+N*.4);vec3 e=skyc(R)*(.25+.75*v.s);
 float s=pow(max(dot(R,uKey.xyz),0.),300.);vec3 c=e*F*1.3+uKeyC*s*3.+vC*(irr(v,N)+uSky*.5)*.05;float a=clamp(F+.05,0.,1.);if(vM.w>0.)c+=vC*vM.w*uLK.a*vec3(1.,.72,.42);c=fog(c,vP);oC=uOut<.5?vec4(c,a):vec4(tone(c)*a*1.2,a);}`;

// ---- 水：鏡の絵を、波でゆらして、たてにのばす
const VA = PRE + `in vec3 position;in vec4 aQ;uniform mat4 viewMatrix,projectionMatrix,uRM;out vec3 vP;out vec4 vR,vQ;void main(){vP=position;vQ=aQ;vR=uRM*vec4(position,1.);gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
// uWa x=波の大きさ y=流れの速さ z=流れの向き（ラジアン） w=にごり湯の割合  aQ x=岸からの近さ(泡) y=浅さ z=にごり湯
const FA0 = COM + `uniform sampler2D uRef,uWv;uniform vec4 uWt,uWa,uPet,uPeb;in vec3 vP;in vec4 vR,vQ;
// 水に浮かぶ花びら（花いかだ）と、もみじ。1枚ずつの形。s＝細かさ、dn＝こみぐあい。返す値＝明るさ・色のまざり・見える濃さ
vec3 hana(vec2 p,vec2 w,float s,float dn,float r0){float cr=cos(r0),sr=sin(r0);vec2 q=mat2(cr,sr,-sr,cr)*p*s,i=floor(q),f=fract(q)-.5,h=fract(sin(vec2(dot(i,vec2(127.1,311.7)),dot(i,vec2(269.5,183.3))))*43758.5453),g=fract(h*vec2(57.31,83.17)+h.yx*13.7);f-=(h-.5)*.46;float a=g.x*6.283-r0,ca=cos(a),sa=sin(a);f=vec2(f.x*ca-f.y*sa,f.x*sa+f.y*ca);
 float e=uPeb.w<.5?length(f*vec2(1.,1.65))-.25:length(f)-(.13+.23*pow(abs(cos(atan(f.y,f.x)*2.5)),1.4)),k=clamp(max(w.x,w.y)*s,.02,2.);float al=smoothstep(k*.75+.03,-k*.55-.03,e)*smoothstep(dn+.04,dn-.04,g.y);return vec3(mix(.74+.40*h.y,.92,smoothstep(.3,.9,k)),g.x,mix(al,dn*.34,smoothstep(.26,.80,k)));}
vec2 ring(vec2 p,float s,float k){p*=s;vec2 o=vec2(0.);vec2 i=floor(p),f=fract(p);for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++){vec2 n=vec2(a,b),h=fract(sin(vec2(dot(i+n,vec2(127.1,311.7)),dot(i+n,vec2(269.5,183.3)))+k)*43758.5453);float t=fract(uTime*.85+h.x*7.);vec2 d=n+h*.8+.1-f;float l=length(d),r=t*.85,w=(l-r)*16.;if(h.y<uRain)o+=d/(l+.01)*sin(w*2.2)*exp(-w*w*.5)*(1.-t);}return o;}
void main(){vec3 V=uCam-vP;float d=length(V);V/=d;float cs=cos(uWa.z),sn=sin(uWa.z);vec2 fl=vec2(cs,sn),p=vP.xz,a=vec2(dot(p,fl),dot(p,vec2(-sn,cs)));float t=uTime*uWa.y,on=vQ.z;vec2 st=mix(vec2(.10,.17),vec2(.30,.30),on);
 vec4 w1=texture(uWv,a*st+vec2(-t*.10,t*.012)),w2=texture(uWv,a*st*2.3+vec2(-t*.19,.4-t*.02)),w3=texture(uWv,a*st*5.1+vec2(-t*.33,.1));vec2 n=(w1.xy-.5)*1.0+(w2.xy-.5)*.62+(w3.zw-.5)*.42;n=vec2(n.x*cs-n.y*sn,n.x*sn+n.y*cs);float amp=uWa.x*(1.+1.6*vQ.x*uWa.y);n*=amp;
#ifndef LITE
 if(uRain>.01)n+=(ring(p,1.25,0.)+ring(p,2.3,5.)*.7)*.32;
#endif
 float fd=1./(1.+d*.030);vec3 N=normalize(vec3(-n.x*fd,1.,-n.y*fd));float nv=clamp(dot(N,V),0.,1.),F=.03+.97*pow(1.-nv,4.2);F=max(F,uWt.a);
 vec2 r=vR.xy/vR.w;float nr=min(1.,14./d+.22);vec2 of=vec2(n.x*.026,n.y*.150)*nr;float j=ign(gl_FragCoord.xy+floor(mod(uTime*40.,64.))*5.588)-.5,ln=(.018+.070*min(uWa.x,1.2))*(.35+.65*nr);vec3 q=vec3(0.);
#ifdef LITE
 q=skyc(reflect(-V,N));{vec3 R=reflect(-V,normalize(vec3(N.x*.55,1.,N.z*1.5)));float k=clamp((uPl.y-vP.z)/min(R.z,-.03),0.,70.);vec3 Q=vP+R*k;Q.y=max(Q.y,uPl.x+.4);LV a=vol(vec3(Q.xy,uPl.y-1.6)),b=vol(vec3(Q.xy,uPl.y+.35));q=mix(q,mix(uGnd,uSky,.5)*.30,clamp(1.25-1.4*a.s,0.,.9));q+=b.c*.44;}   // 軽い描き方でも、宿の形と窓の灯りを水に落とす
#else
 {float W=0.,ld=max(log2(ln*.31*float(textureSize(uRef,0).y)+.01)-.15-1.05*smoothstep(.30,.55,uWa.x),.5);for(int i=0;i<9;i++){float f=(float(i)-4.+j)*.31,k=exp(-f*f*1.1);q+=textureLod(uRef,clamp(r+of*(1.+f*.25)+vec2(n.x*.008*f,f*ln),.002,.998),ld+uWa.x*abs(f)*.8).rgb*k;W+=k;}q/=W;}q=mix(q,skyc(normalize(reflect(-V,N)+vec3(0.,.02,0.))),max(on,vQ.w));
#endif
 LV v=vol(vP+vec3(0.,.4,0.));vec3 lt=mix(uGnd,uSky,.8)*(.3+.7*v.s)+v.c*.55+uKeyC*max(uKey.y,0.)*.5*shadow(vP+vec3(0.,.05,0.));vec3 dp=mix(uWt.rgb,uWt.rgb*2.2+vec3(.02,.03,.025),vQ.y*(1.-on));dp=mix(dp,vec3(.46,.58,.52),on);
 float fr=mix(1.,.42,on);vec3 c=mix(dp*lt,q,F*fr);{vec3 b=max(q-vec3(.22),0.);c+=b*F*fr*1.15*(1.-on);}   // 灯りの柱は、ほかの映りこみより明るく残す
vec3 H=normalize(uKey.xyz+V);c+=uKeyC*pow(max(dot(N,H),0.),340.)*5.*shadow(vP+vec3(0.,.05,0.));
 vec4 z=texture(uTex,vec3(a*vec2(.16,.42)+vec2(-t*.055,0.),${T.noise}.)),y=texture(uTex,vec3(a*vec2(.55,.9)+vec2(-t*.16,.3),${T.noise}.));float fm=smoothstep(.62,.92,vQ.x*.75+z.r*.35+y.g*.30-.12)*min(1.,uWa.y*1.2)*(1.-on);c=mix(c,vec3(.80,.86,.88)*lt,fm*.62);
 if(uPet.a>.01&&on<.5&&vQ.w<.5){vec2 q=a-vec2(t*.26,0.),w=fwidth(a);float m=smoothstep(.50,.70,texture(uTex,vec3(q*vec2(.030,.085),${T.noise}.)).r*.64+texture(uTex,vec3(q*vec2(.10,.27)+.37,${T.noise}.)).g*.36);m=max(m,smoothstep(.15,.7,vQ.x)*(.25+.75*z.r));float dn=uPet.a*(.055+.94*m*m);vec2 qn=q+n*.03;vec3 e=hana(qn,w,4.6,dn*.9,.62),f=hana(qn+3.7,w,7.3,dn,-.41),h=hana(qn+9.1,w,10.4,dn,1.13);float al=1.-(1.-e.z)*(1.-f.z)*(1.-h.z);if(f.z>e.z)e=f;if(h.z>e.z)e=h;c=mix(c,mix(uPet.rgb,uPeb.rgb,e.y)*e.x*lt*1.12,al*.93);}   // 花いかだ・流れるもみじ
 if(vQ.w>.5){float az=max(dot(normalize(-V.xz),normalize(uSunD.xz)),0.);vec4 g1=texture(uWv,vP.xz*vec2(.010,.034)+vec2(uTime*.006,uTime*.011)),g2=texture(uWv,vP.xz*vec2(.026,.090)-vec2(uTime*.009,0.));c+=uSunC*(pow(az,160.)*.16+pow(az,1400.)*.30)*smoothstep(.42,.74,g1.x*.55+g2.w*.45);}   // 海にのびる日と月の道
 oC=fin(fog(c,vP),1.);}`;

// ---- 木の葉（1枚の板に、葉が何枚も）。iA 場所と大きさ iB 板の向き(四元数) iC 種類・ばらつき・かげ・ゆれ iN 木ぜんたいの丸みの向き
const LEAFV = `in vec3 position;in vec4 iA,iB,iC,iN;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform vec4 uPal[48];uniform vec2 uAt;uniform float uTime,uWind,uSnow;
vec3 rot(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
bool leafy(out vec3 P,out vec2 U,out vec4 A,out vec4 B){int s=int(iC.x*255.+.5);A=uPal[s*2];B=uPal[s*2+1];float r=fract(iC.y*7.31+iC.z*3.7);if(r>A.a)return false;
 float ph=iC.y*40.,w=iC.w;vec3 q=vec3(position.xy*iA.w,0.);q=rot(iB,q);P=iA.xyz+q;float t=uTime;float g=.6+.4*sin(t*.37+iA.x*.11);P+=uWind*w*g*vec3(.055*sin(t*1.3+iA.x*.6+iA.y*.5)+.030*sin(t*2.9+ph),.030*sin(t*2.1+ph*1.7),.050*sin(t*1.1+iA.z*.7+iA.y*.4)+.026*cos(t*2.6+ph));
 float c=floor(B.a+.01);if(B.a-c>.3&&fract(iC.y*3.3+iC.z*9.1)<(B.a-c))c+=1.;U=(vec2(mod(c,uAt.x),floor(c/uAt.x+.001))+vec2(position.x+.5,.5-position.y))/uAt;P=(modelMatrix*vec4(P,1.)).xyz;return true;}
`;
const VL = PRE + LEAFV + `out vec3 vP;out vec2 vU;centroid out vec3 vN,vF;flat out vec4 vA,vB;flat out vec4 vI;void main(){vec3 p;vec2 q;vec4 a,b;if(!leafy(p,q,a,b)){gl_Position=vec4(0.,0.,-9.,1.);vP=vec3(0.);vU=vec2(0.);vN=vF=vec3(0.,1.,0.);vA=vB=vI=vec4(0.);return;}vP=p;vU=q;vN=iN.xyz;vF=rot(iB,vec3(0.,0.,1.));vA=a;vB=b;vI=vec4(iC.y,iC.z,iN.w,iC.x*255.);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FLF = COM + `uniform sampler2D uLf;in vec3 vP;in vec2 vU;centroid in vec3 vN,vF;flat in vec4 vA,vB,vI;
void main(){vec4 t=texture(uLf,vU);
#ifdef LITE
 if(t.a<.45)discard;float al=1.;
#else
 float al=clamp((t.a-.5)/max(fwidth(t.a),.0001)+.5,0.,1.);if(al<.04)discard;
#endif
 vec3 V=normalize(uCam-vP),F=normalize(vF);if(dot(F,V)<0.)F=-F;vec3 S=normalize(vN),N=normalize(S*1.15+F*.75);float m=clamp(t.g*.85+(vI.x-.5)*.75+.08,0.,1.);vec3 alb=mix(vA.rgb,vB.rgb,m)*(.42+.75*t.r)*(.80+.40*fract(vI.x*13.7))*uLm;float wd=step(.45,t.b);
 if(wd>.5)alb=mix(vec3(.060,.042,.030),vec3(.80,.86,.94),step(.8,t.b)*min(1.,uSnow*1.6));else if(uSnow>.02){float s=smoothstep(.35,.75,S.y*.62+t.r*.42+(vI.x-.5)*.5)*uSnow;alb=mix(alb,vec3(.80,.86,.94),s*.92);}
 float ao=vI.y;LV v=vol(vP+S*.2);float sh=shadow(vP+S*.10),nl=dot(N,uKey.xyz),wr=max(nl*.72+.28,0.),bk=max(dot(-V,uKey.xyz),0.),tr=pow(bk,3.)*1.35+max(-nl,0.)*.55;
 vec3 am=mix(uGnd,uSky,N.y*.5+.5)*(.35+.65*v.s)*ao;vec3 E=irr(v,N)+irr(v,-N)*.62;float sp=pow(max(dot(reflect(-V,F),uKey.xyz),0.),14.)*.10;
 vec3 c=alb*(am+uKeyC*sh*(wr*(.45+.55*ao)+tr*(1.-wd)*vec3(1.05,.95,.6))+E*(.55+.45*ao))+uKeyC*sh*sp*ao;oC=fin(fog(c,vP),1.);oC.a=al;}`;

// ---- 遠くの山はだと、斜面の木（板）
const VT = PRE + `in vec3 position;in vec4 iA,iB;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uPal[48];uniform float uSnow;out vec3 vP;out vec2 vU;flat out vec4 vA,vB,vI;out float vY;out vec2 vQ;void main(){int s=int(iB.x+.5);vQ=position.xy*2.;vA=uPal[s*2];vB=uPal[s*2+1];vec3 r=normalize(vec3(viewMatrix[0][0],0.,viewMatrix[2][0]));float w=iA.w*(iB.z>.5?1.:-1.);vP=iA.xyz+r*position.x*w+vec3(0.,(position.y+.5)*iA.w,0.);float c=floor(vB.a+.01);if(vA.a<.35&&c>1.5&&c<3.5)c=4.;vU=(vec2(mod(c,4.),floor(c/4.+.001))+vec2(position.x+.5,.5-position.y))*vec2(.25,.5);vI=iB;vY=position.y+.5;gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}`;
const FT = COM + `uniform sampler2D uLf;in vec3 vP;in vec2 vU;flat in vec4 vA,vB,vI;in float vY;in vec2 vQ;void main(){vec4 t=texture(uLf,vU);
#ifdef LITE
 if(t.a<.45)discard;float al=1.;
#else
 float al=clamp((t.a-.5)/max(fwidth(t.a),.0001)+.5,0.,1.);if(al<.04)discard;
#endif
 float m=clamp(t.g*.42+vI.y*.72-.06,0.,1.);vec3 alb=mix(vA.rgb,vB.rgb,m)*(.34+.86*t.r)*uLm;if(t.b>.45)alb=mix(vec3(.10,.078,.060),vec3(.80,.86,.94),step(.8,t.b)*max(uSnow,.6));float up=clamp((t.r-.42)*1.7+vY*.25,0.,1.);alb=mix(alb,vec3(.78,.85,.94),uSnow*smoothstep(.22,.70,up+(vI.y-.5)*.3));
 vec3 F=normalize(vec3(uCam.x-vP.x,0.,uCam.z-vP.z)),X=vec3(F.z,0.,-F.x),N=normalize(X*(vQ.x*.70+(t.r-.45)*-.5)+vec3(0.,vQ.y*.55+.38+(t.r-.45)*1.3,0.)+F*(.66+t.r*.3));float nl=dot(N,uKey.xyz),wr=max(nl*.70+.30,0.),dp=(.30+.70*smoothstep(-.05,.62,vY))*(.55+.75*t.r),rim=smoothstep(.35,1.,length(vQ*vec2(1.,.9)))*max(-dot(F,uKey.xyz)*.8+.25,0.)*step(0.,vQ.y+.4);
 vec3 c=alb*(mix(uGnd,uSky,N.y*.5+.5)*dp*1.15+uKeyC*(wr*wr*dp*.85+rim*.55*t.r));LV v=vol(vP);c+=alb*v.c*.6;oC=fin(fog(c,vP),1.);oC.a=al;}`;

// ---- 空
const VS = PRE + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=p.xyww;}`;
const FS = COM + `uniform vec4 uCl,uCu;uniform float uStar;uniform sampler3D uN3;in vec3 vD;
float h2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
float cn(vec2 q){return texture(uN3,vec3(q,uTime*.0012)).r*.55+texture(uN3,vec3(q*2.3+.3,uTime*.002)).r*.28+texture(uN3,vec3(q*5.1+.7,.5)).r*.17;}
// わき立つ雲（入道雲・わた雲）。a＝方位と高さ。返り値が正なら雲の中
float cb(vec2 p){float a=abs(texture(uN3,vec3(p,.11)).r*2.-1.),b=abs(texture(uN3,vec3(p*2.3+.3,.37)).r*2.-1.),e=abs(texture(uN3,vec3(p*5.3+.6,.63)).r*2.-1.),f=texture(uN3,vec3(p*13.+.2,.81)).r-.5;return .62-a*1.05-b*.62-e*.34+f*.16;}
float cuq(vec2 a){float t=smoothstep(.41,.63,texture(uN3,vec3(a.x*.21+uCu.w,.31,.5)).r*.68+texture(uN3,vec3(a.x*.57+uCu.w,.77,.2)).r*.32);float tp=mix(uCu.z-.06,uCu.y,t);return min(tp-a.y,(a.y-uCu.z)*2.4+uCu.x*.35)+cb(vec2(a.x*1.15+uCu.w+uTime*.0005,a.y*1.45))*uCu.x;}
void main(){vec3 d=normalize(vD);float h=max(d.y,0.);vec3 c=mix(uSk1,uSk0,pow(h,.46));float s=dot(d,uSunD.xyz);c+=uSk2*exp(-h*15.)*(.32+.68*max(0.,dot(normalize(d.xz+1e-4),normalize(uSunD.xz+1e-4))));
 if(uStar>.01){vec2 p=vec2(atan(d.x,-d.z)*60.,d.y*78.);vec2 i=floor(p),f=fract(p)-.5;float r=h2(i);vec2 o=(vec2(h2(i+7.),h2(i+13.))-.5)*.7;float tw=.7+.3*sin(uTime*(1.+r*3.)+r*50.);float b=step(.90,r);c+=uStar*b*tw*smoothstep(.12,.0,length(f-o))*(.3+1.6*pow(fract(r*91.7),4.))*mix(vec3(.75,.85,1.2),vec3(1.2,1.,.8),fract(r*17.))*smoothstep(.03,.3,h);}
 float dk=smoothstep(uSunD.w,uSunD.w+(1.-uSunD.w)*.10,s);vec2 mq=vec2(dot(d,normalize(cross(uSunD.xyz,vec3(0.,1.,0.)))),d.y-uSunD.y)*60.;float mr=mix(1.,.80+.24*texture(uN3,vec3(mq*.10,.2)).r-.20*smoothstep(.5,.62,texture(uN3,vec3(mq*.045+.4,.7)).r),min(1.,uStar*2.));
 c+=uSunC*(dk*mr+.13*pow(max(s,0.),420.)+.05*pow(max(s,0.),60.)+.02*pow(max(s,0.),8.));
 vec2 q=d.xz/(d.y+.16)*.16+vec2(uTime*.0009,0.);float n=cn(q),n2=cn(q+uSunD.xz*.035),cv=smoothstep(uCl.a,uCl.a+.22,n)*smoothstep(.0,.14,d.y);float li=clamp((n-n2)*5.+.5,0.,1.);vec3 cc=uCl.rgb*(.42+.85*li)+uSunC*(.04+.10*li)*pow(max(s,0.),6.)+uSk2*.46*exp(-h*8.5)*li*li;c=mix(c,cc,cv*.86);
 if(uCu.x>.004){vec2 a=vec2(atan(d.x,-d.z),d.y),e=normalize(vec2(clamp(atan(uSunD.x,-uSunD.z)-a.x,-1.2,1.2),clamp(uSunD.y+.25-a.y,.12,.8)));float q0=cuq(a);if(q0>0.){float q1=cuq(a+e*.014),q2=cuq(a+e*.040),l=clamp(.42+(q0-q1)*17.+(q0-q2)*9.-smoothstep(.0,.10,q0)*.10,0.,1.);l*=mix(.62,1.,smoothstep(uCu.z,uCu.y,a.y));vec3 ls=uCl.rgb+uSk2*.40*exp(-h*4.)+uSunC*.012,sh=uSk1*.52+uCl.rgb*.26,k=mix(sh,ls,l*l*(3.-2.*l));c=mix(c,k,smoothstep(0.,.0065,q0)*.97);}}
 c=mix(c,uFog.rgb,exp(-h*26.)*min(1.,uFog.a*70.));oC=fin(c,1.);}`;

// ---- 湯けむり（半分の大きさの絵に描く。奥の物にぶつかる所は、すっと消える）。iP 場所とはば iS 高さ・細かさ・種・濃さ
const VM = PRE + `in vec3 position;in vec4 iP,iS;uniform mat4 viewMatrix,projectionMatrix;uniform float uTime,uWind;out vec3 vP;out vec4 vI;out vec2 vV;out float vZ;void main(){float y=position.y+.5;vec3 r=normalize(vec3(viewMatrix[0][0],0.,viewMatrix[2][0]));float ln=uWind*(.10+.05*sin(uTime*.23+iS.z*9.))*iS.x*y*y,sw=sin(uTime*.5+iS.z*6.+y*3.)*.05*iS.x*y;vP=iP.xyz+r*(position.x*iP.w*(.62+.75*y)+ln+sw)+vec3(0.,y*iS.x,0.);vV=vec2(position.x+.5,y);vI=iS;vec4 e=viewMatrix*vec4(vP,1.);vZ=-e.z;gl_Position=projectionMatrix*e;}`;
const FM = COM + `uniform sampler3D uN3;uniform sampler2D tZ;uniform vec4 uPj;uniform vec2 uPx;in vec3 vP;in vec4 vI;in vec2 vV;in float vZ;
void main(){float z=textureLod(tZ,gl_FragCoord.xy*uPx,0.).x*2.-1.;z=2.*uPj.z*uPj.w/(uPj.w+uPj.z-z*(uPj.w-uPj.z));float sf=smoothstep(0.,1.3,z-vZ);if(sf<=0.)discard;
 float t=uTime,sd=vI.z*17.;vec2 p=vec2((vV.x-.5)*1.3,vV.y*vI.x*.36)*vI.y;vec3 q=vec3(p.x+sd,p.y-t*.115,sd+t*.022);float a=texture(uN3,q*.36).r,b=texture(uN3,q*.36+vec3(.31,.12,.07)).r;q.xy+=(vec2(a,b)-.5)*1.25;float n=texture(uN3,q*.52).r*.60+texture(uN3,q*1.25+vec3(0.,-t*.05,.3)).r*.40;
 float x=abs(vV.x-.5)*2.,y=vV.y,sh=(1.-smoothstep(.10,1.,x))*smoothstep(0.,.07,y)*pow(1.-y,1.15),d=smoothstep(.26,.74,n+sh*.66-.34)*sqrt(sh);d*=vI.w*sf;d=1.-exp(-d*1.5);if(d<.003)discard;
 LV v=vol(vP);vec3 Vw=normalize(vP-uCam);float s=max(dot(Vw,uKey.xyz),0.),k=max(shad1(vP),.38);vec3 c=(mix(uGnd,uSky,.62)*(.55+.45*v.s)+v.c*.62*(.7+.6*n)+uKeyC*k*(.26+1.1*pow(s,6.)))*(.82+.36*n);oC=vec4(fog(c,vP)*d,d);}`;
// ---- 霧と光のすじ：目の前から奥へ、何か所かで「日が当たっているか」「灯りがあるか」を調べて足す（半分の大きさ）
const VO = PRE + `in vec3 position;out vec2 vV;void main(){vV=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}`;
const FV = COM + `uniform sampler3D uN3;uniform sampler2D tZ;uniform vec4 uPj,uMs,uMt;uniform mat4 uIV;in vec2 vV;
// uMs x=全体の濃さ y=地面の霧の濃さ z=霧の高さ w=遠さの上限 uMt x=光のすじの強さ y=灯りのにじみ
void main(){float z=textureLod(tZ,vV,0.).x*2.-1.;z=2.*uPj.z*uPj.w/(uPj.w+uPj.z-z*(uPj.w-uPj.z));vec3 rd=(uIV*vec4((vV*2.-1.)*uPj.xy,-1.,0.)).xyz;float L=length(rd),far=min(z*L,uMs.w);rd/=L;float s0=uPj.z*2.,j=ign(gl_FragCoord.xy);vec3 S=vec3(0.);float T=1.;const int N=16;float sg=max(dot(rd,uKey.xyz),0.),ph=.15+.50*pow(sg,4.)+.95*pow(sg,24.);float a=s0,bm=1.;if(uMt.z>.01){vec3 A1=normalize(cross(uKey.xyz,vec3(0.,1.,0.))),A2=cross(A1,uKey.xyz);vec2 ga=vec2(dot(rd,A1),dot(rd,A2));float an=atan(ga.y,ga.x)*.15915;bm=mix(1.,smoothstep(.34,.68,textureLod(uN3,vec3(an*9.,uTime*.0032,.5),0.).r*.46+textureLod(uN3,vec3(an*23.+.1,uTime*.006,.2),0.).r*.34+textureLod(uN3,vec3(an*51.+.4,uTime*.008,.7),0.).r*.20)*1.65+.30,uMt.z*smoothstep(.02,.16,length(ga)));}   // 日の方から、扇のようにひろがる光のすじ
 vec3 U1=normalize(cross(uKey.xyz,vec3(0.,1.,0.))),U2=cross(U1,uKey.xyz);
 for(int i=0;i<N;i++){float f=(float(i)+1.)/float(N),b=mix(s0,far,f*(.35+.65*f)),dt=b-a;vec3 P=uCam+rd*mix(a,b,j);a=b;vec3 q=vec3(P.x*.034+uTime*.0055,P.y*.075,P.z*.034+uTime*.002);float n=textureLod(uN3,q,0.).r*.66+textureLod(uN3,q*2.7+.2,0.).r*.34;float d=uMs.x+uMs.y*exp(-max(P.y-uPl.x,0.)/uMs.z)*smoothstep(.34,.72,n)*2.;float e=d*dt;if(e<1e-5)continue;
  LV v=vol(P);float k=shad1(P);if(uMt.z>.01){vec2 g=vec2(dot(P,U1),dot(P,U2));float m=textureLod(uN3,vec3(g*vec2(.052,.030),uTime*.0022),0.).r;k*=mix(1.,smoothstep(.36,.62,m)*1.6+.15,uMt.z*.55)*bm;}   // 木や雲のすきまを通った光のすじ
  vec3 c=mix(uGnd,uSky,.6)*(.4+.6*v.s)*.75+uKeyC*k*ph*uMt.x+v.c*uMt.y;float w=1.-exp(-e);S+=T*w*c;T*=1.-w;}
 oC=vec4(S,T);}`;

// ---- 小さな板（雪・雨・花びら・落ち葉・蛍・花火・にじみ・お金）
const VX = PRE + `in vec3 position;in vec4 iP,iS,iC;uniform mat4 viewMatrix,projectionMatrix;out vec2 vU;out vec4 vC;out float vA;out vec3 vP;
void main(){vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),u=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);float c=cos(iP.w),s=sin(iP.w),cell=iS.z;if(cell>47.5){cell-=48.;float a=iP.w;r=vec3(cos(a),.35*sin(a*2.3),sin(a));u=normalize(cross(r,vec3(sin(a*1.7),.9,cos(a*1.3))));c=1.;s=0.;}else if(cell>31.5){cell-=32.;r=vec3(1.,0.,0.);u=vec3(0.,0.,-1.);}else if(cell>15.5){cell-=16.;u=normalize(vec3(s*.6,1.,0.));r=normalize(vec3(r.x,0.,r.z));c=1.;s=0.;}
 vec2 q0=position.xy*iS.xy,q=vec2(q0.x*c-q0.y*s,q0.x*s+q0.y*c);vP=iP.xyz+r*q.x+u*q.y;vU=(vec2(mod(cell,4.),floor(cell/4.+.01))+vec2(position.x,-position.y)*.98+.5)*.25;vC=iC;vA=iS.w;gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}`;
// vA：0〜1 足し算の光の割合。2＝まわりの光を受ける物（雪・花びら・葉）
const FX = COM + `uniform sampler2D uFx;in vec2 vU;in vec4 vC;in float vA;in vec3 vP;void main(){vec4 t=texture(uFx,vU);float a=t.a*vC.a;if(a<.003)discard;vec3 c=t.rgb*vC.rgb;float ad=vA;if(ad>1.5){ad=0.;LV v=vol(vP);c*=mix(uGnd,uSky,.62)*1.05+v.c*1.1+uKeyC*.42;}if(uOut<.5)oC=vec4(c*a,a*(1.-ad));else oC=vec4(tone(c)*a,a*(1.-ad));}`;

// ---- 影を作る絵に描くとき
const VD = PRE + `in vec3 position;in vec4 aN,aC,aM,aG;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform sampler2D uRm;uniform float uTime,uSnow;out vec2 vU;flat out ivec2 vK;` + WIND + `void main(){int k=int(aM.w*255.+.5);vec3 p=position;float w=aG.z/255.,ph=aG.w/255.;if(k==${K.SWAY}||k>=${K.KOI})p=warp(p,k,w,ph);else if(k==${K.SNOW})p.y-=(1.-uSnow)*w*ph;else if(k==${K.AMADO}){float q=(1.-texelFetch(uRm,ivec2(int(aG.x+.5),2),0).x)*w*2.;if(ph>.75)p.y+=q;else p.x+=ph>.25?q:-q;}vU=uv;vK=ivec2(int(aC.w*255.+.5),k);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FD = PRE + `uniform sampler2DArray uTex;in vec2 vU;flat in ivec2 vK;out vec4 oC;void main(){if(vK.y==${K.CUT}&&texture(uTex,vec3(vU,float(vK.x))).a<.45)discard;oC=vec4(1.);}`;
const VDL = PRE + LEAFV + `out vec2 vU;void main(){vec3 p;vec2 q;vec4 a,b;if(!leafy(p,q,a,b)){gl_Position=vec4(0.,0.,-9.,1.);vU=vec2(0.);return;}vU=q;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FDL = PRE + `uniform sampler2D uLf;in vec2 vU;out vec4 oC;void main(){if(texture(uLf,vU).a<.45)discard;oC=vec4(1.);}`;

// ---- 仕上げ：すみの影とぼかし／光のにじみ・霧の重ね・ピントのぼけ・色
const FA = PRE + `uniform sampler2D tA,tZ;uniform vec4 uPj;uniform vec2 uPx;uniform int uMode;in vec2 vV;out vec4 oC;
float lz(vec2 u){float z=textureLod(tZ,u,0.).x*2.-1.;return 2.*uPj.z*uPj.w/(uPj.w+uPj.z-z*(uPj.w-uPj.z));}vec3 P(vec2 u){float z=lz(u);return vec3((u*2.-1.)*uPj.xy*z,-z);}
void main(){if(uMode==0){vec3 p=P(vV);if(-p.z>130.){oC=vec4(1.);return;}vec3 a=P(vV+vec2(uPx.x,0.))-p,b=p-P(vV-vec2(uPx.x,0.)),c=P(vV+vec2(0.,uPx.y))-p,d=p-P(vV-vec2(0.,uPx.y)),n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d));
 float R=clamp(-p.z*.026,.35,1.3),an=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.283,o=0.;vec2 r=R/(-p.z)/uPj.xy*.5;r=min(r,vec2(.09));
 for(int i=0;i<10;i++){float f=(float(i)+.5)/10.,g=an+float(i)*2.39996;vec3 q=P(vV+vec2(cos(g),sin(g))*sqrt(f)*r)-p;float l=length(q);o+=max(0.,dot(n,q)/(l+1e-3)-.10)*smoothstep(R*1.7,R*.2,l);}oC=vec4(clamp(1.-o/10.*2.3,0.,1.));}
 else{float z=lz(vV),s=0.,w=0.;vec2 d=uMode==1?vec2(uPx.x,0.):vec2(0.,uPx.y);for(int i=-3;i<=3;i++){vec2 u=vV+d*float(i);float k=exp(-float(i*i)*.16)*exp(-abs(lz(u)-z)/(z*.012+.02));s+=textureLod(tA,u,0.).x*k;w+=k;}oC=vec4(s/w);}}`;
const FB = PRE + `uniform sampler2D tA,tB,tC,tZ,tV;uniform vec4 uPj,uFo,uGrade,uVg;uniform vec2 uPx,uPv;uniform int uMode;uniform float uK,uExp,uAo,uVo;in vec2 vV;out vec4 oC;` + TONE + `
float zz(vec2 u){float z=textureLod(tZ,u,0.).x*2.-1.;return 2.*uPj.z*uPj.w/(uPj.w+uPj.z-z*(uPj.w-uPj.z));}
float ao4(float z){float a=0.,w=1e-4;for(int i=0;i<4;i++){vec2 u=vV+(vec2(float(i&1),float(i>>1))*2.-1.)*uPx;float k=1./(abs(zz(u)-z)/(z*.006)+.06);a+=textureLod(tC,u,0.).x*k;w+=k;}return a/w;}
vec3 s(vec2 o,float l){vec3 c=textureLod(tA,vV+o*uPx,l).rgb;return (c.r>=0.&&c.g>=0.&&c.b>=0.)?min(c,vec3(30.)):vec3(0.);}
float lm(vec2 o){float l=dot(textureLod(tA,vV+o*uPx,0.).rgb,vec3(.3,.6,.1))*uExp;return l/(1.+l);}
vec3 tw(vec2 o){vec3 c=s(o,0.);return c/(1.+dot(c,vec3(.3,.6,.1))*uExp);}
vec3 aa(){float a=lm(vec2(-1.)),b=lm(vec2(1.,-1.)),c=lm(vec2(-1.,1.)),d=lm(vec2(1.)),m=lm(vec2(0.)),lo=min(m,min(min(a,b),min(c,d))),hi=max(m,max(max(a,b),max(c,d)));if(hi-lo<max(.022,hi*.075))return s(vec2(0.),0.);
 vec2 D=vec2(c+d-a-b,a+c-b-d);D=clamp(D/(min(abs(D.x),abs(D.y))+max((a+b+c+d)*.03,.0078)),-7.,7.);vec3 A=.5*(tw(D*-.1667)+tw(D*.1667)),B=A*.5+.25*(tw(D*-.5)+tw(D*.5));float l=dot(B,vec3(.3,.6,.1))*uExp;if(l<lo||l>hi)B=A;return B/max(.02,1.-dot(B,vec3(.3,.6,.1))*uExp);}
// 半分の大きさの霧を、奥行きの近い所からもらって重ねる
vec4 veil(float z){vec4 s=vec4(0.);float w=1e-4;for(int i=0;i<9;i++){vec2 o=vec2(float(i%3)-1.,float(i/3)-1.),u=vV+o*uPv*1.15;float k=exp(-dot(o,o)*.35)/(abs(zz(u)-z)/(z*.05+.2)+.25);s+=textureLod(tV,u,0.)*k;w+=k;}return s/w;}
void main(){if(uMode==0){vec3 c=(s(vec2(-.5,-.5),0.)+s(vec2(.5,-.5),0.)+s(vec2(-.5,.5),0.)+s(vec2(.5,.5),0.))*.125+(s(vec2(-1.),0.)+s(vec2(1.,-1.),0.)+s(vec2(-1.,1.),0.)+s(vec2(1.),0.))*.125;if(uK>0.){c*=uExp;float m=max(c.r,max(c.g,c.b));c*=smoothstep(uVg.x,uVg.y,m);c/=1.+m*.06;}oC=vec4(c,1.);}
 else if(uMode==1){vec3 c=s(vec2(0.),0.)*4.+(s(vec2(-1.,0.),0.)+s(vec2(1.,0.),0.)+s(vec2(0.,1.),0.)+s(vec2(0.,-1.),0.))*2.+s(vec2(-1.),0.)+s(vec2(1.,-1.),0.)+s(vec2(-1.,1.),0.)+s(vec2(1.),0.);oC=vec4(c/16.*uK,1.);}
 else{vec3 c=aa();float z=zz(vV);
 float co=max(1.-smoothstep(uFo.x,uFo.y,z),smoothstep(uFo.z,uFo.w,z)*.8)*uK;if(co>.03){float r=co*3.4,h=r*.5;vec3 b=s(vec2(r,r*.4),0.)+s(vec2(-r*.4,r),0.)+s(vec2(-r,-r*.4),0.)+s(vec2(r*.4,-r),0.)+s(vec2(h*.6,h),0.)+s(vec2(-h,h*.6),0.)+s(vec2(-h*.6,-h),0.)+s(vec2(h,-h*.6),0.)+c;c=mix(c,b/9.,min(1.,co*2.2));}
 if(uAo>0.){float a=ao4(z),m=dot(c,vec3(.333))*uExp;a=mix(1.,a,uAo*(1.-smoothstep(1.2,3.,m)));c*=mix(vec3(a),vec3(1.),vec3(.10,.04,.0)*(1.-a));}
 if(uVo>.5){vec4 v=veil(z);c=c*v.a+v.rgb;}
 c+=textureLod(tB,vV,0.).rgb*uVg.w/max(uExp,.01);vec2 q=vV-.5;c*=1.-uVg.x*smoothstep(uVg.y,uVg.z,dot(q,q)*2.);
 oC=vec4(tone(c)+(ign(gl_FragCoord.xy+3.)-.5)/180.,1.);}}`;

export { COM, PRE, TINT, BMP };
export function materials(U, X, lite) {
  const raw = (vertexShader, fragmentShader, o = {}, un = U) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader, fragmentShader, uniforms: un, toneMapped: false, fog: false, lights: false, ...o, defines: { ...(lite ? { LITE: 1 } : {}), ...(o.defines || {}) } });
  const add = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation, depthWrite: false }, D = THREE.DoubleSide, po = { side: D, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 3 }, np = { depthTest: false, depthWrite: false }, V2 = () => new THREE.Vector2(), a2 = { side: D, alphaToCoverage: !lite };
  const far = { ...U, uLf: u(null) }, sg = { ...U, uNm: u(null) }, S = { tZ: u(null), uPj: u(V4()), uPx: u(V2()) };
  const pb = () => ({ tA: u(null), tB: u(null), tC: u(null), tZ: S.tZ, tV: u(null), uPj: S.uPj, uFo: u(V4(0, 0, 60, 90)), uVg: u(V4(.4, .25, 1, .5)), uPx: u(V2()), uPv: u(V2()), uMode: u(0), uK: u(1), uAo: u(1), uVo: u(0), uExp: U.uExp, uGrade: U.uGrade });
  return {
    far, sg, S, raw, add, world: raw(VW, FW), dbl: raw(VW, FW, a2), sign: raw(VW, FW, { ...a2, defines: { SIGN: 1 } }, sg), snow: raw(VW, FSN), shoji: raw(VJ, FJ, { side: D }), glass: raw(VW, FL, { ...add, side: D }), water: raw(VA, FA0), leaf: raw(VL, FLF, a2), tree: raw(VT, FT, a2, far), sky: raw(VS, FS, { side: THREE.BackSide, depthWrite: false }), fx: raw(VX, FX, { ...add, side: D }),
    dWorld: raw(VD, FD, po), dLeaf: raw(VDL, FDL, po), steam: raw(VM, FM, { ...add, ...np, side: D, blending: THREE.CustomBlending, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneMinusSrcAlphaFactor }, { ...U, ...S }), veil: raw(VO, FV, np, { ...U, ...S, uMs: u(V4(0, .01, 3, 90)), uMt: u(V4(1, 1, 0, 0)), uIV: u(new THREE.Matrix4()) }),
    pA: raw(VO, FA, np, { tA: u(null), tZ: S.tZ, uPj: S.uPj, uPx: u(V2()), uMode: u(0) }), pB: raw(VO, FB, np, pb()), pUp: raw(VO, FB, { ...np, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation }, pb()),
  };
}
