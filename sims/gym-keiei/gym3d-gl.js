// ジムの3D：シェーダー
// 光の考え方：天井の灯り・窓の空・幽霊の光は「灯りの箱」（uLv 色・uLd 来る向き）にまとめ、床も鉄も人も同じ箱を読む。
//  物や人の下の影＝真上から見た深さの絵（uTo）、朝日・夕日の影＝日の向きの深さの絵（uSh）。
//  鉄やガラスにうつる物＝部屋の箱（uB0〜uB1）に光線を当てて、天井の灯りの図（uCe）と窓の空を読む。床＝床の下から見た絵（uRf）。鏡＝ほんとうに部屋をもう1度描いた絵（uRq）
import { THREE, T, K } from './gym3d-geo.js';
export const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), V4 = (x = 0, y = 0, z = 0, w = 0) => new THREE.Vector4(x, y, z, w), u = value => ({ value });
export const uniforms = () => ({
  uT: u(0), uCam: u(V3()), uTex: u(null), uRm: u(null), uLv: u(null), uLd: u(null), uL0: u(V3()), uLi: u(V3(1, 1, 1)), uSh: u(null), uSM: u(new THREE.Matrix4()), uKey: u(V3(-.8, .4, 0)), uKeyC: u(V3()), uSR: u(V4(0, .04, 1, 6)),
  uTo: u(null), uTM: u(new THREE.Matrix4()), uTR: u(V4(.01, .04, 1, 1)), uB0: u(V4()), uB1: u(V4()), uWn: u(V4(0, 1, 0, 1)), uWm: u(V4(2, .06, 1, 0)), uCe: u(null), uCk: u(V4(1, 1, 1, 0)), uEc: u(V3()), uEf: u(V3()), uEw: u(V3()),
  uSky: u(V3()), uGnd: u(V3()), uSk0: u(V3()), uSk1: u(V3()), uSk2: u(V3()), uSunC: u(V3()), uFog: u(V4()), uExp: u(1), uGrade: u(V4(0, 0, 0, 1)), uOut: u(1), uMr: u(0), uDirt: u(.2), uRf: u(null), uRFM: u(new THREE.Matrix4()), uRq: u(null), uRQM: u(new THREE.Matrix4()), uFl: u(V4(.5, 1, 0, 0)),
  uOs: u(V3()), uOg: u(V3()), uOk: u(V3()), uWl: u(V4(.4, 1, 0, 0)), uOf: u(V4()), uCl: u(V4(1, 1, 1, .5)), uStar: u(0), uRide: u(V4()), uWet: u(0), uGh: u(1),
});
export const PRE = `precision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;precision highp sampler2DShadow;precision highp sampler3D;\n`;
export const TONE = `
#ifndef HITO
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
#endif
vec3 tone(vec3 c){c*=uExp;float x=min(c.r,min(c.g,c.b)),o=x<.08?x-6.25*x*x:.04;c-=o*.60;float p=max(c.r,max(c.g,c.b));if(p>.66){float d=.34,n=1.-d*d/(p+d-.66);c*=n/p;c=mix(c,vec3(n),1.-1./(.11*(p-n)+1.));}
 float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,uGrade.w);c+=uGrade.rgb*(1.-l)*(1.-l);c=pow(clamp(c,0.,1.),vec3(.4545));return mix(c,c*c*(3.-2.*c),.34);}
`;
// 部屋の光（床・鉄・人・もやが、同じ物を使う）
export const ROOM = `
uniform vec3 uKey,uKeyC,uSky,uGnd,uL0,uLi,uEc,uEf,uEw,uSk0,uSk1,uSk2,uSunC;uniform vec4 uSR,uTR,uB0,uB1,uWn,uWm,uCk,uFog,uGrade;uniform mat4 uSM,uTM;uniform float uExp,uOut,uMr;
uniform sampler3D uLv,uLd;uniform sampler2D uCe;
#ifndef LITE
uniform sampler2DShadow uSh,uTo;
#endif` + TONE + `
// 日の影
float shadow(vec3 p){
#ifdef LITE
 return uSR.z;
#else
 if(uSR.x<=0.)return uSR.z;vec3 q=(uSM*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);if(max(e.x,e.y)>.498||q.z>=1.)return 1.;if(uMr>1.5)return textureLod(uSh,q,0.);
 float a=ign(gl_FragCoord.xy)*6.2832,k=0.;for(int i=0;i<8;i++){if(float(i)>=uSR.w)break;float f=(float(i)+.5)/uSR.w,g=a+float(i)*2.39996;k+=textureLod(uSh,vec3(q.xy+vec2(cos(g),sin(g))*sqrt(f)*uSR.x,q.z),0.);}return k/uSR.w;
#endif
}
float shad1(vec3 p){
#ifdef LITE
 return uSR.z;
#else
 if(uSR.x<=0.)return uSR.z;vec3 q=(uSM*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);if(max(e.x,e.y)>.498||q.z>=1.)return 1.;return textureLod(uSh,q,0.);
#endif
}
// 真上の灯りが、物や人でどれだけかくれるか（近くは濃く、まわりはやわらかく）
float topo(vec3 p){
#ifdef LITE
 return 1.;
#else
 vec3 q=(uTM*vec4(p,1.)).xyz;vec2 e=abs(q.xy-.5);if(max(e.x,e.y)>.497||q.z>=1.||uTR.z<.5)return 1.;if(uMr>1.5)return textureLod(uTo,q,0.);
 float a=ign(gl_FragCoord.yx+7.)*6.2832,k=0.,w=0.;vec2 s=uTR.xy;for(int i=0;i<9;i++){float f=(float(i)+.5)/9.,g=a+float(i)*2.39996,r=mix(.05,.62,f*f),m=1.;k+=m*textureLod(uTo,vec3(q.xy+vec2(cos(g),sin(g))*r*s,q.z),0.);w+=m;}return k/w;
#endif
}
struct LV{vec3 c,d;};
LV vol(vec3 P){vec3 q=clamp((P-uL0)*uLi,.004,.996);vec4 a=textureLod(uLv,q,0.);return LV(a.rgb*a.rgb*6.,textureLod(uLd,q,0.).xyz*2.008-1.004);}
vec3 irr(LV v,vec3 N){float l=length(v.d);return v.c*(mix(.55,max(dot(N,v.d)/max(l,.001)*.82+.18,0.)*1.40,clamp(l,0.,1.))+.05);}
vec3 skyc(vec3 R){float h=max(R.y,0.);vec3 c=mix(uSk1,uSk0,pow(h,.50));float s=max(0.,dot(normalize(vec3(R.x,0.,R.z)+1e-4),normalize(vec3(uKey.x,0.,uKey.z)+1e-4)));float g1=.75*exp(-h*19.),g2=.42*exp(-h*7.);c+=(uSk2*g1+vec3(.62,.95,.62)*uSk2.g*g2)*(.25+.75*s*s);return c;}
vec3 ceilc(vec2 q,float l){vec2 k=(q-uB0.xz)/(uB1.xz-uB0.xz);return textureLod(uCe,k,l).rgb*uCk.rgb*uCk.a+uEc;}
// 窓：わくと、外の空
vec3 winc(vec3 Q,vec3 R,float b){float m=smoothstep(uWn.x-b,uWn.x+b,Q.z)*smoothstep(uWn.y+b,uWn.y-b,Q.z)*smoothstep(uWn.z-b,uWn.z+b,Q.y)*smoothstep(uWn.w+b,uWn.w-b,Q.y),g=abs(fract((Q.z-uWn.x)/uWm.x)-.5)*uWm.x;m*=smoothstep(uWm.x*.5-uWm.y*.5+b,uWm.x*.5-uWm.y*.5-b,g);vec3 r=normalize(vec3(R.x,R.y*.8+.10,R.z));return mix(uEw,skyc(r)*uWm.z,m);}
// 部屋の箱にうつる明るさ
vec3 renv(vec3 P,vec3 R,float ro){vec3 iR=1./(R+vec3(R.x<0.?-1e-4:1e-4,R.y<0.?-1e-4:1e-4,R.z<0.?-1e-4:1e-4)),t3=max((uB0.xyz-P)*iR,(uB1.xyz-P)*iR);float t=max(.01,min(t3.x,min(t3.y,t3.z)));vec3 Q=P+R*t;float b=.02+ro*t*.45,l=log2(1.+ro*t*uCe_K);vec3 c;
 if(t3.y<=t3.x&&t3.y<=t3.z)c=R.y>0.?ceilc(Q.xz,l):uEf*vol(vec3(Q.x,.3,Q.z)).c;
 else if(t3.x<=t3.z){if(R.x<0.)c=winc(Q,R,b);else{vec3 r=vec3(-R.x,R.yz);float h=r.y>.02?(uB1.y-Q.y)/r.y:1e3;vec2 e=Q.xz+r.xz*h;c=h<12.&&e.x>uB0.x?ceilc(e,l+1.)*.8:uEw;}}
 else c=uEw*(.35+1.2*vol(Q-vec3(0.,0.,sign(R.z)*.4)).c);return c;}
vec4 fin(vec3 c,float a){if(uOut<.5)return vec4(min(c,vec3(40.)),a);return vec4((tone(c)+(ign(gl_FragCoord.xy+3.)-.5)/200.)*a,a);}
vec3 fog(vec3 c,vec3 P){float d=distance(P,uCam);return mix(c,uFog.rgb,1.-exp(-d*uFog.a));}
`.replace('uCe_K', '9.');
export const COM = PRE + `uniform vec3 uCam;uniform float uT;uniform sampler2DArray uTex;layout(location=0) out vec4 oC;\n` + ROOM + `
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 alb,float ro,float me,float ao,out float tp){
 LV v=vol(P+N*.20);tp=topo(P+N*.035+vec3(0.,.012,0.));float up=clamp(N.y*.5+.72,0.,1.);vec3 bl=irr(v,N)*mix(1.,mix(.16,1.,tp),up),amb=mix(uGnd,uSky,N.y*.5+.5)*mix(.35,1.,tp)*ao;float nl=dot(N,uKey);vec3 kc=vec3(0.);if(nl>0.&&uSR.z>0.)kc=uKeyC*shadow(P+N*uSR.y)*nl;
 vec3 f0=mix(vec3(.04),alb,me);float nv=clamp(dot(N,V),0.,1.);vec3 F=f0+(max(vec3(1.-ro),f0)-f0)*pow(1.-nv,5.),R=reflect(-V,N);
 vec3 env=uMr>1.5?uEw:mix(renv(P,R,ro),v.c*.30,ro*ro*.7)*mix(.45,1.,tp)*ao;
 float a=max(ro*ro,.03);vec3 H=normalize(uKey+V);float nh=max(dot(N,H),0.),q=nh*nh*(a*a-1.)+1.;vec3 sp=kc*F*min(a*a/(3.14*q*q),14.)*.6;
 {float l=length(v.d);vec3 L=v.d/max(l,.001);H=normalize(L+V);nh=max(dot(N,H),0.);a=max(a,.12);q=nh*nh*(a*a-1.)+1.;sp+=v.c*max(dot(N,L),0.)*l*F*min(a*a/(3.14*q*q),6.)*.55*mix(.3,1.,tp);}
 return alb*(1.-me)*(bl+amb+kc)+env*F+sp;}
`;
const BMP = (h, k) => `
#ifndef LITE
 if(uMr<.5){vec3 dx=dFdx(vP),dy=dFdy(vP),a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a),hx=dFdx(${h}),hy=dFdy(${h});vec3 g=sign(de)*(hx*a+hy*b);vec3 N1=normalize((abs(de)+1e-9)*N-${k}*g);N=normalize(mix(N,N1,clamp(1.7-length(dx+dy)*26.,0.,1.)));}
#endif
`;
// ---- 部屋の物。aG.x=番号（灯りの列・動く部品）、aM.w=印
const MOVE = `vec3 qr(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
bool move(int k,int id,float ph,inout vec3 p,inout vec3 n){if(k!=${K.MOV})return true;vec4 a=texelFetch(uRm,ivec2(id,1),0);if(a.w<.5)return false;if(ph>.5){vec4 q=texelFetch(uRm,ivec2(id,2),0);p=qr(q,p)+a.xyz;n=qr(q,n);}return true;}\n`;
const VW = PRE + `in vec3 position;in vec4 aN,aC,aM,aG;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform sampler2D uRm;uniform float uT;
out vec3 vP;out vec2 vU;flat out ivec2 vK;out vec3 vN,vC;out vec4 vM;out vec3 vG;` + MOVE + `void main(){int k=int(aM.w*255.+.5),id=int(aG.x+.5);vec3 p=position,n=aN.xyz;if(!move(k,id,aG.w/255.,p,n)){gl_Position=vec4(0.,0.,-9.,1.);return;}
 vec2 q=uv;if(k==${K.BELT})q.x-=texelFetch(uRm,ivec2(id,3),0).x;if(k==${K.CUT})p.xz+=aG.z/255.*.02*vec2(sin(uT*.9+p.x*3.+p.y*2.),cos(uT*.7+p.z*3.));float e=aM.z*4.;if(k==${K.LAMP}||k==${K.ACC}||k==${K.SCR}||k==${K.SIGN}||k==${K.WASH})e*=texelFetch(uRm,ivec2(id,0),0).x;
 vP=p;vN=n;vU=q;vC=pow(aC.rgb,vec3(2.2));vK=ivec2(int(aC.w*255.+.5),k);vM=vec4(aM.x,aM.y,aN.w*.03,e);vG=vec3(aG.y/255.,aG.z/255.,aG.w/255.);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const IN = `in vec3 vP;in vec2 vU;flat in ivec2 vK;in vec3 vN,vC;in vec4 vM;in vec3 vG;\n`;
const FW = COM + IN + `uniform float uDirt;uniform vec4 uFl;uniform mat4 uRFM;
#ifndef LITE
uniform sampler2D uRf;
#endif
#ifdef SIGN
uniform sampler2D uNm;
#endif
void main(){int k=vK.y;
#ifdef SIGN
 vec4 t=texture(uNm,vU);t.a=.5;
#else
 vec4 t=texture(uTex,vec3(vU,float(vK.x)));
#endif
 float al=1.;if(k==${K.CUT}){
#ifdef LITE
 if(t.a<.45)discard;
#else
 al=clamp((t.a-.42)/max(fwidth(t.a),.0001)+.5,0.,1.);if(al<.02)discard;t.a=.5;
#endif
 }
 vec3 V=uCam-vP;float d=length(V);V/=d;vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;float ro=vM.x,me=vM.y,ht=t.a;vec3 alb=t.rgb*vC;
 if(k==${K.LAMP}||k==${K.ACC}){float e=uMr>1.5?min(vM.w,1.5):vM.w,f=abs(dot(N,V));oC=fin(fog(vC*(e*(.55+.45*f)+.02)+vC*vol(vP).c*.02,vP),1.);return;}
 vec4 z=texture(uTex,vec3(vec2(vP.x+vP.z*.83,abs(N.y)>.6?vP.z-vP.x*.31:vP.y)*.13,${T.noise}.));
 // 古さ・よごれ：すみとつぎ目に、うすく
 float di=uDirt*smoothstep(.46,.80,z.r*.6+z.a*.4)*(1.-me*.6);alb*=mix(.90+.20*z.r,1.,.35);alb=mix(alb,alb*vec3(.50,.45,.38)+vec3(.010,.008,.005),di*.8);ro=mix(ro,.95,di*.5);
 if(k==${K.WALL}){float p=smoothstep(.62,.66,z.g*.62+z.a*.22+vG.y*.42-.10),st=smoothstep(.55,.9,z.b*.5+z.r*.5+.25*(1.-vP.y/3.));alb=mix(alb*mix(vec3(1.),vec3(.80,.70,.52),st*.7),vec3(.42,.38,.33)*(.8+.4*z.a),p);ht=mix(ht,ht-1.2,p);}   // はがれた壁紙
 if(k==${K.FLOOR}){float w=smoothstep(.45,.75,z.b*.6+z.a*.4);ro=clamp(mix(ro,ro*.78,w)+(t.a-.5)*.10,.05,1.);if(vK.x==${T.gomu}){vec2 g=abs(fract(vP.xz)-.5),q=floor(vP.xz);float sm=max(g.x,g.y),fw=max(fwidth(vP.x),fwidth(vP.z)),se=smoothstep(.4985-fw*1.5,.4985,sm)*clamp(1.4-fw*40.,0.,1.),hq=fract(sin(dot(q,vec2(12.98,78.23)))*43758.5);alb*=(.90+.20*hq)*(1.-.55*se);ht-=se*1.5;float fl=smoothstep(.70,.95,t.g);alb*=mix(vec3(1.),z.a>.56?vec3(.85,1.35,.30):vec3(.95,1.02,1.10),fl);}}
 ` + BMP('ht', 'vM.z') + `
 float tp;vec3 c=lit(vP,N,V,alb,ro,me,1.,tp);
#ifndef LITE
 if(k==${K.FLOOR}&&uMr<.5){vec4 q=uRFM*vec4(vP+vec3(N.x,0.,N.z)*.10,1.);vec3 m=textureLod(uRf,q.xy/q.w,0.).rgb;
  float nv=clamp(dot(vec3(0.,1.,0.),V),0.,1.),F=(.045+.955*pow(1.-nv,4.2))*uFl.y*(1.-di*.6)*(.80+.30*z.g);c=alb*0.+c*(1.-F*.6)+m*F;}
#endif
  /* 色のこい物に日が当たった時、灯りのように光らないように */ if(me<.5&&k!=${K.FLOOR}){float m=max(c.r,max(c.g,c.b)),a1=max(alb.r,max(alb.g,alb.b)),s1=1.-min(alb.r,min(alb.g,alb.b))/max(a1,.02);if(m>.6)c*=mix(1.,(.6+(m-.6)/(1.+(m-.6)*2.4))/m,smoothstep(.35,.75,s1));}
 float e=vM.w;if(k==${K.WASH}){vec3 n0=normalize(vN);if(abs(n0.y)<.5&&vP.y<uB1.y+.1){float u=abs(n0.z)>.5?vP.x:vP.z,X=(fract(u/1.66)-.5)*1.66,Y=max(uB1.y+.06-vP.y,.02),q=X*X+Y*Y+.085,r=sqrt(q),bm=smoothstep(.70,.985,Y/r);c+=alb*vec3(1.,.84,.62)*(e*bm*.29/(q*r)+e*.010*Y)*(.75+.5*clamp(dot(N,vec3(0.,1.,0.))*2.+.5,0.,1.));}e=0.;}if(e>0.)c+=alb*e;
#ifdef SIGN
 if(k==${K.SIGN})c=t.rgb*vC*(vM.w*(1.+t.b*0.))+c*.25;if(k==${K.SCR})c=t.rgb*vC*vM.w+c*.18;
#endif
 oC=fin(fog(c,vP),1.);oC.a=al;}`;
// ---- 鏡：部屋をもう1度描いた絵を、その場所にはる。板のつぎ目・ふちの面取り・うすいくもり
const FM = COM + IN + `uniform sampler2D uRq;uniform mat4 uRQM;uniform float uDirt;uniform vec4 uMn;
void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);float z=(vP.z-uMn.x)/uMn.y,f=fract(z),e=min(f,1.-f)*uMn.y,by=min(vP.y-uMn.z,uMn.w-vP.y),b=min(e,by);float id=floor(z);vec4 q=uRQM*vec4(vP,1.);vec2 r=q.xy/q.w;r+=(vec2(fract(sin(id*12.98)*43758.5),fract(sin(id*78.2)*1375.5))-.5)*.0022;float bv=smoothstep(.022,.012,b);r+=bv*vec2(f<.5?1.:-1.,0.)*.012;
 vec3 c=textureLod(uRq,r,0.).rgb*vec3(.90,.935,.925);vec4 n=texture(uTex,vec3(vP.zy*.31,${T.noise}.)),n2=texture(uTex,vec3(vP.zy*vec2(1.3,.45),${T.noise}.));LV v=vol(vP-vec3(.3,0.,0.));float sm=(.010+.05*uDirt)*smoothstep(.45,.85,n.r*.6+n2.g*.4)*(1.-smoothstep(.6,2.,vP.y)*.7);c+=v.c*sm;c*=mix(1.,1.22,bv);c=mix(c,v.c*.05+vec3(.004),smoothstep(.0045,.002,e));c+=v.c*.10*smoothstep(.0045,.002,by);
#ifdef LITE
 oC=vec4(c,1.);
#else
 oC=fin(fog(c,vP),1.);
#endif
}`;
// ---- ガラス：うすい色と、ふちほど強い映りこみ。部屋の灯りがうつる
const FL = COM + IN + `void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;float nv=clamp(dot(N,V),0.,1.),F=.05+.95*pow(1.-nv,5.);vec3 R=reflect(-V,N);vec4 z=texture(uTex,vec3(vec2(vP.x+vP.z,vP.y)*.4,${T.noise}.));vec3 c=renv(vP+N*.02,R,.03)*F*1.1+vol(vP+N*.2).c*(.006+.012*smoothstep(.5,.9,z.r))*vC;float a=clamp(F*.85+vM.x*.10,0.,.92);vec3 o=c+vC*vM.w;if(uOut<.5)oC=vec4(min(fog(o,vP),vec3(40.)),a);else oC=vec4(tone(o)*.9,a);}`;
// ---- 窓の外の物（部屋の灯りは受けない）
const VO2 = PRE + `in vec3 position;in vec4 aN,aC,aM,aG;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uRide;uniform float uT;out vec3 vP;out vec2 vU;flat out ivec2 vK;out vec3 vN,vC;out vec4 vM;out vec3 vG;void main(){int k=int(aM.w*255.+.5);vec3 p=position;if(k==${K.RIDE}){int g=int(aG.x+.5);p.z+=g==0?uRide.x:g==1?uRide.y:g==2?uRide.z:uRide.w;}vP=p;vN=aN.xyz;vU=uv;vC=pow(aC.rgb,vec3(2.2));vK=ivec2(int(aC.w*255.+.5),k);vM=vec4(aM.x,aM.y,aN.w*.03,aM.z*4.);vG=vec3(aG.y,aG.z,aG.w)/255.;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FO = COM + IN + `uniform vec3 uOs,uOg,uOk;uniform vec4 uWl,uOf;uniform float uWet;
float h2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){vec4 t=texture(uTex,vec3(vU,float(vK.x)));vec3 V=uCam-vP;float d=length(V);V/=d;vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 alb=t.rgb*vC;vec3 li=mix(uOg,uOs,N.y*.5+.5)+uOk*max(dot(N,uKey),0.);vec3 R=reflect(-V,N);float F=.04+.96*pow(1.-clamp(dot(N,V),0.,1.),5.);vec3 c=alb*li;float e=vM.w;
 if(vK.y==${K.WINL}){vec2 g=vU,i=floor(g),f=fract(g);float of=step(.55,vG.z),px=max(fwidth(g.x),fwidth(g.y)),e1=.02+px*.7,x0=mix(.16,.03,of),in1=smoothstep(x0-e1,x0+e1,f.x)*smoothstep(1.-x0+e1,1.-x0-e1,f.x)*smoothstep(.24-e1,.24+e1,f.y)*smoothstep(.80+e1,.80-e1,f.y),h=h2(vec2(mix(i.x,floor(i.x/3.),of),i.y)+vG.z*57.),h3=h2(i*1.7+3.+vG.z*31.),h4=h2(i*2.3+9.);float on=step(h,uWl.x);vec3 w=mix(mix(vec3(1.,.50,.17),vec3(1.,.72,.38),h4),mix(vec3(1.,.82,.55),vec3(.70,.90,1.),step(.72,h4)),max(of*.9,step(.86,h3)))*1.75;float bl=step(f.y,.24+.56*h4*step(.45,h3)),fy=(f.y-.24)/.56;w*=(.22+.85*h3)*mix(1.15,.45,fy)*mix(1.,.62,bl)*(1.-.75*smoothstep(.035+px,.02,abs(f.x-.5))*(1.-of));w*=1.-.6*step(.72,fy)*step(.3,fract(f.x*3.+h4*7.))*(1.-of);{float sx=floor(f.x*9.),s1=.10+.34*h2(vec2(sx,i.y+i.x*7.))*step(.35,h2(vec2(sx+i.x*9.,3.+i.y))),nr=smoothstep(.030,.008,px);w*=mix(1.,.16,step(fy,s1)*nr);w*=mix(1.,.55+.95*smoothstep(.05,.02,abs(fy-.84))*step(.12,abs(f.x-.5)),nr*of);}vec3 gl=skyc(normalize(vec3(R.x,abs(R.y)+.1,R.z)))*(.34+.8*F)*(.75+.5*h3);c=mix(c,gl*.8+w*on*uWl.y,in1);}
 else if(e>0.)c+=vC*t.rgb*e*uWl.y;
 if(N.y>.8&&uWet>.02){c=mix(c,skyc(normalize(vec3(R.x,abs(R.y)+.05,R.z)))*.7,clamp(F*uWet*1.4,0.,.8));}
 c+=vec3(.050,.030,.016)*uWl.y*exp(-max(vP.y+4.7,0.)*.16)*smoothstep(4.,26.,d);c=mix(c,uOf.rgb,1.-exp(-max(d-6.,0.)*uOf.a));oC=fin(c,1.);}`;
// ---- 空
const VS = PRE + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=p.xyww;}`;
const FS = COM + `uniform vec4 uCl;uniform float uStar;in vec3 vD;float h2(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}
void main(){vec3 d=normalize(vD);vec3 c=skyc(d);float s=max(dot(d,uKey),0.);c+=uSunC*(smoothstep(.9994,.9997,s)+.10*pow(s,300.)+.05*pow(s,40.));if(uStar>.01&&d.y>.02){vec2 q=vec2(atan(d.x,-d.z),d.y)*70.,i=floor(q),f=fract(q)-.5;float h=h2(i);if(h>.93)c+=uStar*smoothstep(.10,.0,length(f-(vec2(h2(i+3.),h2(i+7.))-.5)*.6))*(h-.93)*9.;}
 vec2 q=d.xz/(max(d.y,0.)+.18)*.10+vec2(uT*.0012,0.);vec4 n=texture(uTex,vec3(q,${T.noise}.)),n2=texture(uTex,vec3(q*2.3+.3,${T.noise}.));float cv=smoothstep(uCl.a,uCl.a+.25,n.r*.65+n2.g*.35)*smoothstep(0.,.12,d.y);c=mix(c,uCl.rgb*(.6+.6*n2.r)+uSk2*.5*exp(-max(d.y,0.)*5.)*(.4+.6*s),cv*.75);oC=fin(c,1.);}`;
// ---- 小さな板（光の玉・星・お金・ほこり・雨・雪）。iP 場所と回り iS 大きさ・絵の番号・足し算の割合 iC 色
const VX = PRE + `in vec3 position;in vec4 iP,iS,iC;uniform mat4 viewMatrix,projectionMatrix;out vec2 vU;out vec4 vC;out float vA;out vec3 vP;flat out int vK;
void main(){vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),u=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);float c=cos(iP.w),s=sin(iP.w),cell=iS.z;if(cell>31.5){cell-=32.;r=vec3(1.,0.,0.);u=vec3(0.,0.,-1.);}else if(cell>15.5){cell-=16.;u=vec3(0.,1.,0.);r=normalize(vec3(r.x,0.,r.z));c=1.;s=0.;}
 vec2 q0=position.xy*iS.xy,q=vec2(q0.x*c-q0.y*s,q0.x*s+q0.y*c);vP=iP.xyz+r*q.x+u*q.y;vU=position.xy*2.;vK=int(cell+.5);vC=iC;vA=iS.w;gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.);}`;
// 0 やわらかな玉 1 つぶ 2 星 3 お金 4 輪 5 床の光だまり 6 雨 7 雪 8 紙ふぶき 9 音のしるし
const FX = COM + `in vec2 vU;in vec4 vC;in float vA;in vec3 vP;flat in int vK;
void main(){float d=length(vU),a=0.;vec3 c=vC.rgb;if(vK==0)a=pow(max(1.-d,0.),2.2);else if(vK==1)a=exp(-d*d*9.)+.25*max(1.-d,0.);else if(vK==2){float g=atan(vU.y,vU.x),q=mix(.46,1.,pow(abs(cos(g*2.5+.785)),1.6));a=smoothstep(q,q-.12,d)*.9+.4*pow(max(1.-d,0.),2.);}
 else if(vK==3){a=smoothstep(1.,.92,d);float rim=smoothstep(.80,.86,d);vec2 q=vU;float y=max(smoothstep(.09,.05,abs(q.x))*step(q.y,.12)*step(-.55,q.y),max(smoothstep(.08,.04,abs(q.y+.05)),smoothstep(.08,.04,abs(q.y+.27)))*step(abs(q.x),.34));y=max(y,smoothstep(.10,.05,abs(abs(q.x)-(q.y-.12)*.75))*step(.10,q.y)*step(q.y,.60));c*=mix(1.,.45,y*.9)*(1.+.5*rim)*(.75+.5*(vU.y*.5+.5));}
 else if(vK==4)a=smoothstep(.18,.0,abs(d-.82))*.8;else if(vK==5)a=pow(max(1.-d,0.),1.6);else if(vK==6)a=smoothstep(1.,.2,abs(vU.x))*(1.-abs(vU.y))*.7;else if(vK==7)a=smoothstep(1.,.3,d);else if(vK==8){a=step(max(abs(vU.x),abs(vU.y)),.95);}
 else{float n=smoothstep(.30,.24,length((vU-vec2(-.25,-.55))*vec2(.8,1.1)));n=max(n,step(abs(vU.x+.02),.05)*step(-.55,vU.y)*step(vU.y,.7));n=max(n,step(abs(vU.y-.62+vU.x*.35),.10)*step(-.03,vU.x)*step(vU.x,.55));a=n;}
 a*=vC.a;if(a<.004)discard;if(vA<.5&&vK>5)c*=vol(vP).c*.8+uSky*1.2+.12;if(uOut<.5)oC=vec4(c*a,a*(1.-vA));else oC=vec4(tone(c)*a,a*(1.-vA));}`;
// ---- 影の絵
const VD = PRE + `in vec3 position;in vec4 aN,aC,aM,aG;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform sampler2D uRm;out vec2 vU;flat out ivec2 vK;` + MOVE + `void main(){int k=int(aM.w*255.+.5);vec3 p=position,n=aN.xyz;vU=uv;vK=ivec2(int(aC.w*255.+.5),k);if(!move(k,int(aG.x+.5),aG.w/255.,p,n)){gl_Position=vec4(0.,0.,-9.,1.);return;}gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FD = PRE + `uniform sampler2DArray uTex;in vec2 vU;flat in ivec2 vK;layout(location=0) out vec4 oC;void main(){if(vK.y==${K.CUT}&&texture(uTex,vec3(vU,float(vK.x))).a<.45)discard;oC=vec4(1.);}`;
// ---- 空気：目の前から奥へ、何か所かで「日が当たっているか」「灯りがあるか」を調べて足す（半分の大きさ）
const VO = PRE + `in vec3 position;out vec2 vV;void main(){vV=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}`;
const FV = COM + `uniform sampler2D tZ;uniform vec4 uPj,uMs;uniform vec2 uPc;uniform mat4 uIV;in vec2 vV;
void main(){float z=textureLod(tZ,vV,0.).x*2.-1.;z=2.*uPj.z*uPj.w/(uPj.w+uPj.z-z*(uPj.w-uPj.z));vec3 rd=(uIV*vec4((vV*2.-1.-uPc)*uPj.xy,-1.,0.)).xyz;float L=length(rd),far=min(z*L,uMs.w);rd/=L;float s0=.3,j=ign(gl_FragCoord.xy),a=s0,T=1.;vec3 S=vec3(0.);const int N=14;float sg=max(dot(rd,uKey),0.),ph=.35+.9*pow(sg,3.);vec3 U1=normalize(cross(uKey,vec3(0.,1.,0.))),U2=cross(U1,uKey);
 for(int i=0;i<N;i++){float f=(float(i)+1.)/float(N),b=mix(s0,far,f*(.45+.55*f)),dt=b-a;vec3 P=uCam+rd*mix(a,b,j);a=b;if(P.x<uB0.x+.02||P.x>uB1.x||P.y>uB1.y)continue;float n=textureLod(uTex,vec3(P.xz*.06+vec2(uT*.004,P.y*.11),${T.noise}.),0.).r;float d=uMs.x*(.6+.8*n);LV v=vol(P);vec3 c=v.c*uMs.z+uSky*.4;if(uSR.z>0.){float k=shad1(P);vec2 g=vec2(dot(P,U1),dot(P,U2));float m=textureLod(uTex,vec3(g*vec2(.21,.05)+.3,${T.noise}.),0.).g;c+=uKeyC*k*ph*uMs.y*mix(.5,1.5,m);}float w=1.-exp(-d*dt);S+=T*w*c;T*=1.-w;}
 oC=vec4(S,T);}`;
// ---- 仕上げ：すみの影とぼかし／光のにじみ・空気の重ね・ピントのぼけ・色
const FA = PRE + `uniform sampler2D tA,tZ;uniform vec4 uPj;uniform vec2 uPx,uPc;uniform int uMode;in vec2 vV;layout(location=0) out vec4 oC;
float lz(vec2 u){float z=textureLod(tZ,u,0.).x*2.-1.;return 2.*uPj.z*uPj.w/(uPj.w+uPj.z-z*(uPj.w-uPj.z));}vec3 P(vec2 u){float z=lz(u);return vec3((u*2.-1.-uPc)*uPj.xy*z,-z);}
void main(){if(uMode==0){vec3 p=P(vV);if(-p.z>60.){oC=vec4(1.);return;}vec3 a=P(vV+vec2(uPx.x,0.))-p,b=p-P(vV-vec2(uPx.x,0.)),c=P(vV+vec2(0.,uPx.y))-p,d=p-P(vV-vec2(0.,uPx.y)),n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d));
 float R=clamp(-p.z*.05,.22,.75),an=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.283,o=0.;vec2 r=R/(-p.z)/uPj.xy*.5;r=min(r,vec2(.10));
 for(int i=0;i<11;i++){float f=(float(i)+.5)/11.,g=an+float(i)*2.39996;vec3 q=P(vV+vec2(cos(g),sin(g))*sqrt(f)*r)-p;float l=length(q);o+=max(0.,dot(n,q)/(l+1e-3)-.09)*smoothstep(R*1.7,R*.2,l);}oC=vec4(clamp(1.-o/11.*2.6,0.,1.));}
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
 vec3 o=tone(c);float g=fract(sin(dot(gl_FragCoord.xy+fract(uGn)*97.,vec2(12.9898,78.233)))*43758.5453)-.5;oC=vec4(o+g*.016*(1.-.6*dot(o,vec3(.333))),1.);}}`;
// 床の映りこみ：近いほど大きく、たてに長くぼかす（ゴムの床のにぶい照り）
const FG = PRE + `uniform sampler2D tA;uniform vec2 uDr;uniform vec4 uQ;uniform float uL;in vec2 vV;layout(location=0) out vec4 oC;
void main(){float d=uQ.z/max(uQ.x+(vV.y*2.-1.)*uQ.y,.02),s=uQ.w*mix(.080,.024,clamp(d*.07,0.,1.)),w=0.;vec3 c=vec3(0.);for(int i=-6;i<=6;i++){float o=float(i)/6.,g=exp(-o*o*2.);c+=g*textureLod(tA,vV+uDr*o*s,uL).rgb;w+=g;}oC=vec4(c/w,1.);}`;
export function materials(U, lite) {
  const raw = (vertexShader, fragmentShader, o = {}, un = U) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader, fragmentShader, uniforms: un, toneMapped: false, fog: false, lights: false, ...o, defines: { ...(lite ? { LITE: 1 } : {}), ...(o.defines || {}) } });
  const mixd = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation, depthWrite: false }, D = THREE.DoubleSide, po = { side: D, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 3 }, np = { depthTest: false, depthWrite: false }, V2 = () => new THREE.Vector2();
  const sg = { ...U, uNm: u(null) }, mr = { ...U, uMn: u(V4(0, 1.25, .3, 2.6)) }, S = { tZ: u(null), uPj: u(V4()), uPc: u(new THREE.Vector2()) };
  const pb = () => ({ tA: u(null), tB: u(null), tC: u(null), tZ: S.tZ, tV: u(null), uPj: S.uPj, uFo: u(V4(0, 0, 60, 90)), uVg: u(V4(.4, .25, 1, .5)), uPx: u(V2()), uPv: u(V2()), uMode: u(0), uK: u(1), uAo: u(1), uVo: u(0), uExp: U.uExp, uGrade: U.uGrade, uGn: u(0) });
  return { sg, mr, S, raw, mixd,
    world: raw(VW, FW), dbl: raw(VW, FW, { side: D, alphaToCoverage: !lite }), sign: raw(VW, FW, { side: D, defines: { SIGN: 1 } }, sg), mirror: raw(VW, FM, {}, mr), glass: raw(VW, FL, { ...mixd, side: D }), out: raw(VO2, FO), sky: raw(VS, FS, { side: THREE.BackSide, depthWrite: false }), fx: raw(VX, FX, { ...mixd, side: D }),
    dWorld: raw(VD, FD, po), veil: raw(VO, FV, np, { ...U, ...S, uMs: u(V4(.02, 1, .5, 40)), uIV: u(new THREE.Matrix4()) }),
    pF: raw(VO, FG, np, { tA: u(null), uDr: u(V2()), uQ: u(V4()), uL: u(0) }), pA: raw(VO, FA, np, { tA: u(null), tZ: S.tZ, uPj: S.uPj, uPc: S.uPc, uPx: u(V2()), uMode: u(0) }), pB: raw(VO, FB, np, pb()), pUp: raw(VO, FB, { ...np, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation }, pb()),
  };
}
// 人（gym3d-hito）に、同じ部屋の光を当てるための差しこみ
export const hitoLight = U => ({
  glsl: '#define HITO 1\n' + ROOM + `
void hLight(vec3 P,vec3 N,vec3 V,out vec3 d,out vec3 k,out vec3 kc){LV v=vol(P+N*.10);float tp=topo(P+vec3(0.,.10,0.)+N*.05),l=length(v.d);vec3 L=v.d/max(l,.001);float sn=uSR.z>0.?shadow(P+N*.04):0.;vec3 sc=uKeyC*sn;d=irr(v,N)*mix(.45,1.,tp)+mix(uGnd,uSky,N.y*.5+.5)+sc*max(dot(N,uKey),0.);vec3 vc=v.c*l*mix(.4,1.,tp);if(dot(sc,vec3(1.))>dot(vc,vec3(1.))){k=uKey;kc=sc;}else{k=L;kc=vc;}
 // 肌だけ：夕日や夜明けの青で、顔の色がにごらないように、光の色みを少しおさえる
 if(vQ.y>.5){float q=dot(d,vec3(.30,.58,.12)),r=dot(kc,vec3(.30,.58,.12));d=mix(d,vec3(q)*vec3(1.05,1.,.95),.45)*1.08;kc=mix(kc,vec3(r),.45);}}
vec3 hEnv(vec3 P,vec3 R,float ro){return renv(P,R,ro);}
vec3 hOut(vec3 c,vec3 P){c=fog(c,P);return uOut<.5?min(c,vec3(40.)):tone(c);}\n`,
  uniforms: () => Object.fromEntries(['uKey', 'uKeyC', 'uSky', 'uGnd', 'uL0', 'uLi', 'uEc', 'uEf', 'uEw', 'uSk0', 'uSk1', 'uSk2', 'uSunC', 'uSR', 'uTR', 'uB0', 'uB1', 'uWn', 'uWm', 'uCk', 'uFog', 'uGrade', 'uSM', 'uTM', 'uExp', 'uOut', 'uMr', 'uLv', 'uLd', 'uCe', 'uSh', 'uTo'].map(n => [n, U[n]])),
});
