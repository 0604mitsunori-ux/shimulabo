// 美容室の3D：シェーダー（全部で12種類）
//  1 物  2 床と道（うっすら映りこむ床・ぬれた路面）  3 ガラス  4 人といす（髪のつやの帯もここ）  5 空  6 にじみ・花びら  7・8 影  9 すみの影(AO)  10 光のにじみと色の仕上げ
//  11 鏡（奥の壁の鏡は全部同じ面なので、折り返した場所から1回描いた絵を、全部の鏡で使う）  12 「3か月後」の物（鏡の中だけに、点々のすけ方でにじみ出る）
// 影をつける光は1つだけ。昼＝窓からの日ざし、夕方と夜＝天井の白い明かり（足もとのやわらかい影）。
import { THREE, T } from './salon3d-geo.js';
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), V4 = (x = 0, y = 0, z = 0, w = 0) => new THREE.Vector4(x, y, z, w), u = value => ({ value });
export const uniforms = () => ({
  uTime: u(0), uWind: u(1), uCam: u(V3()), uTex: u(null), uAux: u(null), uSh: u(null), uSM: u(new THREE.Matrix4()), uKey: u(V4(0, 1, 0, 0)), uKeyC: u(V3()), uSR: u(V4(.002, .03, 1, .5)),
  uSky: u(V3()), uGnd: u(V3()), uWarm: u(V3()), uAcc: u(V3()), uSpill: u(V3()), uSgn: u(V3()), uCool: u(V3()), uInn: u(V3()), uE: u(Array.from({ length: 8 }, () => V3())), uFog: u(V4()), uExp: u(1), uOut: u(1), uSnow: u(0), uDirt: u(0), uWet: u(0), uFl: u(V4(.2, 1.6, 1, 0)), uLeaf: u(V3(.2, .4, .1)), uLeafK: u(1),
  uRef: u(null), uMir: u(1), uRM: u(new THREE.Matrix4()), uPose: u(null), uFx: u(null), uSk0: u(V3()), uSk1: u(V3()), uSk2: u(V3()), uSunD: u(V4(0, 1, 0, .999)), uSunC: u(V3()), uCl: u(V4(1, 1, 1, .5)), uStar: u(0), uGrade: u(V4(0, 0, 0, 1)),
  uMT: u(null), uMM: u(new THREE.Matrix4()), uMV: u(V4(0, 0, 1, 1)), uMK: u(V4()), uMo: u(V4()), uGo: u(1), uGh: u(1), uAk: u(.25),
});

const PRE = `precision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;precision highp sampler2DShadow;\n`;
export const TONE = `
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
vec3 tone(vec3 c){c*=uExp;float x=min(c.r,min(c.g,c.b)),o=x<.08?x-6.25*x*x:.04;c-=o*.92;float p=max(c.r,max(c.g,c.b));if(p>.74){float d=.26,n=1.-d*d/(p+d-.74);c*=n/p;c=mix(c,vec3(n),1.-1./(.13*(p-n)+1.));}
 float l=dot(c,vec3(.3,.6,.1));c=mix(vec3(l),c,uGrade.w);c+=uGrade.rgb*(1.-l)*(1.-l);c=pow(clamp(c,0.,1.),vec3(.4545));return mix(c,c*c*(3.-2.*c),.16);}
`;
const COM = PRE + `
uniform vec3 uCam,uKeyC,uSky,uGnd,uWarm,uAcc,uSpill,uSgn,uCool,uInn;uniform vec4 uKey,uSR,uFog,uGrade,uMo;uniform mat4 uSM;uniform float uTime,uExp,uOut,uSnow,uDirt,uWet;
uniform sampler2DArray uTex,uAux;out vec4 oC;
#ifndef LITE
uniform sampler2DShadow uSh;
#endif` + TONE + `
#ifdef LITE
float shadow(vec3 p){return uSR.z;}
#else
float shadow(vec3 p){if(uSR.x<=0.)return uSR.z;vec4 s=uSM*vec4(p,1.);if(s.w<=.05)return 1.;vec3 q=s.xyz/s.w;vec2 e=abs(q.xy-.5);float m=max(e.x,e.y);if(m>.498||q.z>=1.)return 1.;
 float a=ign(gl_FragCoord.xy)*6.2832,k=0.;for(int i=0;i<8;i++){float f=(float(i)+.5)*.125,g=a+float(i)*2.39996;k+=textureLod(uSh,vec3(q.xy+vec2(cos(g),sin(g))*sqrt(f)*uSR.x,q.z),0.);}
 return mix(1.,k*.125,smoothstep(.498,.46,m));}
#endif
vec4 fin(vec3 c,float a){if(uOut<.5)return vec4(min(c,vec3(40.)),a);return vec4((tone(c)+(ign(gl_FragCoord.xy+3.)-.5)/200.)*a,a);}
vec3 fog(vec3 c,vec3 P){float d=length(P-uCam);return mix(c,uFog.rgb,1.-exp(-d*d*uFog.a*uFog.a));}
vec3 envm(vec3 R,float ro,float inn){return textureLod(uAux,vec3(vec2(R.x,-R.y)/(1.+abs(R.z))*.5+.5,inn>.5?${T.envI}.:${T.envO}.),ro*6.4).rgb*4.2;}
// inn=1 部屋の中。ish=天井の明かりの影の濃さ
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 alb,float ro,float me,vec3 bl,float ao,float inn){
 if(uMo.w>0.&&inn>.5)bl+=uMo.rgb*(.46+1.30*max(dot(N,vec3(-.153,.357,.921)),0.))*(1.-.52*clamp(-P.z/7.,0.,1.))*ao;
 vec3 amb=mix(uGnd,uSky,N.y*.5+.5)*ao;float nl=dot(N,uKey.xyz),sh=1.;vec3 kc=vec3(0.);
 if(uKey.w<.5){if(nl>0.){sh=shadow(P+N*uSR.y);kc=uKeyC*sh*nl;}amb+=uInn*inn*(.35+.65*ao);}else if(N.y>-.35){sh=shadow(P+N*uSR.y);bl*=mix(1.,sh,uSR.w*(.40+.60*max(N.y,0.)));}
 vec3 f0=mix(vec3(.04),alb,me);float nv=clamp(dot(N,V),0.,1.);vec3 F=f0+(max(vec3(1.-ro),f0)-f0)*pow(1.-nv,5.);
#ifdef LITE
 vec3 env=vec3(1.15);
#else
 vec3 env=envm(reflect(-V,N),ro,inn);
#endif
 vec3 H=normalize(uKey.xyz+V);float nh=max(dot(N,H),0.),a=max(ro*ro,.03),q=nh*nh*(a*a-1.)+1.;
 return alb*(1.-me)*(bl+amb+kc)+env*(bl*.9+amb)*F+kc*F*min(a*a/(3.14*q*q),18.)*.5;}
`;

const WIND = `vec3 wind(vec3 p,float w,int k,float t,float s){if((k&16)!=0){float a=sin(t*1.6+p.x*2.1+p.y*.7)+.55*sin(t*2.7+p.x*5.1);p.z+=w*w*s*(.055*a+.02);p.x+=w*w*s*.018*sin(t*1.2+p.x*.7);}else if((k&128)!=0)p+=w*s*.035*vec3(sin(t*1.2+p.y*2.3+p.x),.6*sin(t*1.9+p.x*3.1),cos(t*1.4+p.z*2.7));return p;}\n`;
const VW = PRE + `in vec3 position;in vec4 aN,aC,aM,aL;in vec2 uv;uniform mat4 modelMatrix,viewMatrix,projectionMatrix,uRM,uMM;uniform float uTime,uWind;uniform vec3 uE[8],uLeaf;
out vec3 vP,vU;centroid out vec3 vN,vC,vE,vF;centroid out vec4 vM,vL;out vec4 vR;` + WIND + `void main(){int k=int(aM.w*255.+.5),g=k&7;vec4 p=modelMatrix*vec4(position,1.);p.xyz=wind(p.xyz,aN.w,k,uTime,uWind);vP=p.xyz;vN=mat3(modelMatrix)*aN.xyz;vU=vec3(uv,floor(aC.w*255.+.5));vC=pow(aC.rgb,vec3(2.2));bool lf=(k&128)!=0;if(lf)vC*=uLeaf;
 vE=g==0?vec3(0.):uE[g]*aM.z*4.;vM=vec4(aM.x,aM.y,(k&64)!=0?max(aN.w,0.)*.02:0.,(k&8)!=0?1.:0.);vL=vec4(aL.rgb*aL.rgb*4.,aL.a);vF=vec3((k&32)!=0?1.:0.,g==4?1.:0.,lf?aM.z:0.);
#ifdef GROUND
 vR=uRM*vec4(p.xyz,1.);
#elif defined(MIRROR)
 vR=uMM*vec4(p.xyz,1.);
#else
 vR=vec4(0.);
#endif
 gl_Position=projectionMatrix*viewMatrix*p;}`;
const BLT = `vec3 bake(vec4 L,float inn){return inn>.5?uWarm*L.r+uAcc*L.g:uSpill*L.r+uSgn*L.g+uCool*L.b;}\n`;
const BMP = `
#ifndef LITE
 {vec3 dx=dFdx(vP),dy=dFdy(vP),a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a),hx=dFdx(t.a),hy=dFdy(t.a);vec3 g=sign(de)*(hx*a+hy*b);N=normalize((abs(de)+1e-9)*N-BK*g);}
#endif
`;

// 物
const FW = COM + BLT + `uniform float uLeafK,uGh,uAk;in vec3 vP,vU;centroid in vec3 vN,vC,vE,vF;centroid in vec4 vM,vL;in vec4 vR;
void main(){
#ifdef GHOST
#ifdef LITE
 float gk=1.;if(ign(gl_FragCoord.xy+17.)>=uGh)discard;
#else
 float gk=uGh<.99?uGh+(ign(gl_FragCoord.xy+17.)-.5)*uAk:1.;if(gk<.10)discard;
#endif
#endif
 vec4 t=texture(uTex,vec3(vU.xy,floor(vU.z+.5)));float al=1.;if(vF.x>.5){if(vF.z>uLeafK)discard;
#ifdef LITE
 if(t.a<.45)discard;
#else
 al=clamp((t.a-.42)/max(fwidth(t.a),.0001)+.5,0.,1.);if(al<.02)discard;
#endif
 }
 vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;float inn=1.-vM.w;
 vec4 z=texture(uAux,vec3(vec2(vP.x+vP.z*.83,abs(N.y)>.6?vP.z-vP.x*.31:vP.y)*.17,${T.noise}.));
 vec3 alb=t.rgb*vC*mix(.84+.32*z.r,.975+.05*z.r,inn);float ro=vM.x,me=vM.y;` + BMP.replace('BK', 'vM.z') + `
 if(vM.z>0.)ro=mix(max(ro,.80),ro,smoothstep(.15,.6,t.a));
 float di=uDirt*smoothstep(.46,.76,z.r*.55+z.a*.45+(1.-vL.a)*.12)*mix(1.,.75,inn);alb*=mix(vec3(1.),vec3(.46,.38,.27),di*.85);ro=mix(ro,.92,di*.6);me*=1.-di*.5;
 float sn=uSnow*vM.w*smoothstep(.34,.60,N.y*.86+z.g*.34-.12);alb=mix(alb,vec3(.78,.84,.93),sn);ro=mix(ro,.85,sn);me*=1.-sn;
 vec3 c=lit(vP,N,V,alb,ro,me,bake(vL,inn),vL.a,inn);
#ifdef GHOST
 {float f=max(dot(N,vec3(.24,.45,-.86)),0.),r=pow(1.-clamp(dot(N,V),0.,1.),2.6)*clamp(N.y*.8+.55,0.,1.);c+=uMo.rgb*alb*(.85*f*f+1.7*r)*(.35+.65*vL.a);}
#endif
 c+=vE*t.rgb*vC*mix(1.,t.a,vF.y)*(1.-sn*.8);
 oC=fin(fog(c,vP),1.);oC.a=al;
#ifdef GHOST
 oC.a*=min(gk,1.);
#endif
}`;

// ガラス：うすい色＋ふちほど強い映りこみ。ざらつき(vM.x)が大きい所はすりガラス
const FL = COM + BLT + `in vec3 vP,vU;centroid in vec3 vN,vC,vE,vF;centroid in vec4 vM,vL;in vec4 vR;
void main(){vec4 t=texture(uTex,vec3(vU.xy,floor(vU.z+.5)));vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;float inn=1.-vM.w,fr=smoothstep(.2,.9,vM.x);
 float nv=clamp(dot(N,V),0.,1.),F=.045+.955*pow(1.-nv,5.);vec3 R=reflect(-V,N);
#ifdef LITE
 vec3 env=vec3(.8);
#else
 vec3 env=envm(R,.06+fr*.6,inn);
#endif
 vec3 bl=bake(vL,inn),amb=mix(uGnd,uSky,N.y*.5+.5)*max(vL.a,.35)+uInn*inn*.6;float s=pow(max(dot(R,uKey.xyz),0.),260.)*(1.-uKey.w);
 float fk=fr*(.42+.30*t.a);vec3 c=env*(bl*.5+amb)*F*1.5+uKeyC*s*2.5+vC*(bl+amb+uKeyC*.10*(1.-uKey.w))*fk*.85+vE*t.rgb*vC*.6;float a=clamp(F*.8+.03+fk+(1.-dot(vC,vec3(.333)))*.10,0.,1.);
 c+=vC*(bl+amb)*.02;oC=fin(fog(c,vP),1.);oC=uOut<.5?vec4(oC.rgb,a):vec4(oC.rgb*min(1.,a*1.6),a);}`;

// 鏡。折り返した場所から描いた絵を、鏡の面の上の場所で読む。vU.x=1 はふち（ななめに削ってあるので、像が少しずれて光る）。uMK.x=「3か月後」の強さ
const FM = COM + `uniform sampler2D uMT;uniform vec4 uMV,uMK;in vec3 vP,vU;centroid in vec3 vN,vC,vE,vF;centroid in vec4 vM,vL;in vec4 vR;
vec3 mt(vec2 r){vec3 c=textureLod(uMT,clamp(r,uMV.xy,uMV.zw),0.).rgb;return (c.r>=0.&&c.g>=0.&&c.b>=0.)?min(c,vec3(30.)):vec3(0.);}
void main(){vec2 r=vR.xy/vR.w+vN.xy*.045*vU.x;float m=uMK.x;vec3 c=mt(r);if(m>.004&&m<.996){vec2 d=uMK.yz*1.15;c=(c*2.+mt(r+vec2(d.x,0.))+mt(r-vec2(d.x,0.))+mt(r+vec2(0.,d.y))+mt(r-vec2(0.,d.y))+(mt(r+d)+mt(r-d)+mt(r+vec2(d.x,-d.y))+mt(r+vec2(-d.x,d.y)))*.75)/9.;}
 c*=vec3(.925,.955,.950);float l=dot(c,vec3(.3,.6,.1));c=mix(c,l*vec3(.80,.94,1.18),m*.52);vec3 V=normalize(uCam-vP);if(vU.x>.5){float q=.5+.5*dot(normalize(vN),normalize(vec3(.35,.75,.55)));c=c*(1.06+.30*q)+(uWarm*.05+uInn*.06+uMo.rgb*.0)*q*q*(uOut>.5?.4:1.);}
 else c+=(uWarm*.010+uInn*.020)*(1.-m*.7)*(uOut>.5?.4:1.);
 oC=uOut>.5?vec4(c,1.):vec4(min(c,vec3(40.)),1.);}`;

// 床と道。中の床＝ワックスのかかった床のうっすらした映りこみ、外＝夕方と夜は雨上がり
const FG = COM + BLT + `uniform sampler2D uRef;uniform float uMir;uniform vec4 uFl;in vec3 vP,vU;centroid in vec3 vN,vC,vE,vF;centroid in vec4 vM,vL;in vec4 vR;
void main(){vec4 t=texture(uTex,vec3(vU.xy,floor(vU.z+.5)));vec4 z=texture(uAux,vec3(vP.xz*.071,${T.noise}.)),y=texture(uAux,vec3(vP.zx*.31+.37,${T.noise}.));float inn=1.-vM.w;
 vec3 V=uCam-vP;float d=length(V);V/=d;vec3 N=normalize(vN);float wt=uWet*vM.w*(abs(vU.z-${T.grass}.)<.5?.16:1.),pud=smoothstep(.535,.64,z.r*.46+z.g*.22+y.g*.32+(1.-t.a)*.05)*wt,dp=wt*(.62+.38*y.r);
 vec3 alb=t.rgb*vC*mix(.82+.36*z.g,.95+.10*z.g,inn);alb*=mix(1.,.46,dp);float ro=mix(vM.x,.30,dp*.8);` + BMP.replace('BK', 'vM.z*(1.-pud*.94)') + `
 alb*=mix(1.,.70,uDirt*smoothstep(.48,.72,y.r*.6+z.b*.4));float sn=uSnow*smoothstep(.30,.52,z.g*.5+y.r*.5+vF.z*.35)*vM.w;alb=mix(alb,vec3(.74,.80,.90),sn);ro=mix(ro,.9,sn);
 vec3 c=lit(vP,N,V,alb,ro,0.,bake(vL,inn),vL.a,inn);
#ifndef LITE
 float nv=clamp(V.y,0.,1.);
 if(inn>.5&&uMir>.5&&uFl.x>0.){vec2 r=vR.xy/vR.w;float j=ign(gl_FragCoord.xy)-.5,l=uFl.y;r+=N.xz*.03+vec2(y.b-.5,y.a-.5)*.004;
 vec3 q=(textureLod(uRef,r+vec2(0.,(j-1.)*.010*l),l).rgb+textureLod(uRef,r+vec2(.004*l*j,(j+1.)*.010*l),l+.4).rgb+textureLod(uRef,r+vec2(-.003*l,j*.022*l),l+1.2).rgb)*.3333;
 float F=uFl.x*(.32+.68*t.a)*(.34+2.2*pow(1.-nv,2.4))*(1.-uDirt*.6);F=min(F,.62);c=mix(c*(1.-.25*F),q*1.05,F);}
 if(dp>.004&&uMir>.5&&uFl.w<.5){vec2 r=vR.xy/vR.w;float rg=1.-pud,j=ign(gl_FragCoord.xy)-.5,sp=mix(.006,.052,rg),l=mix(.6,3.3,rg);r+=vec2(y.b-.5,y.a-.5)*mix(.004,.020,rg)+N.xz*mix(.004,.05,rg);
 vec3 q=(textureLod(uRef,r+vec2(0.,(j-1.5)*sp),l).rgb*.7+textureLod(uRef,r+vec2(0.,(j-.5)*sp),l).rgb*1.2+textureLod(uRef,r+vec2(0.,(j+.5)*sp),l).rgb*1.2+textureLod(uRef,r+vec2(0.,(j+1.5)*sp),l).rgb*.9)*.25;
 float F=min(.80,(.10+1.0*pow(1.-nv,2.3))*dp*mix(.70,.90,pud))*(1.-sn);c=mix(c*(1.-.35*F),q*1.10,F);}
#endif
 c+=vE*t.rgb*vC;oC=fin(fog(c,vP),1.);}`;

// 人といす：骨の向きを絵（uPose）に入れて送る。1行＝1人（いす1つ）
export const TX = 56;   // 1行の画素数。骨16本×3 ＋ 48:部品の印と出方 49・50:明るさと向き 51〜53:色12個 54:顔・灯り・部品の印のつづき 55:色4個のつづき（番号32〜35）
const POSE = `uniform sampler2D uPose;vec4 tx(int i){return texelFetch(uPose,ivec2(i,int(aQ.w+.5)),0);}
bool pose(vec3 q,vec3 m,vec4 aB,vec4 aQ,out vec3 p,out vec3 n,out vec3 up){vec4 X=tx(48);int a=int(aQ.x+.5);up=vec3(0.,1.,0.);if(X.y<.01||(a>0&&((int(a<24?X.x:a<48?X.z:tx(54).z)>>(a%24))&1)==0)){p=vec3(0.,-60.,0.);n=vec3(0.,1.,0.);return false;}
 int i=int(aB.x+.5)*3,j=int(aB.y+.5)*3;mat3x4 M=mat3x4(tx(i),tx(i+1),tx(i+2));if(i!=j){float w=aB.z/255.;M=M*w+mat3x4(tx(j),tx(j+1),tx(j+2))*(1.-w);}p=vec4(q,1.)*M;n=vec4(m,0.)*M;up=vec4(0.,1.,0.,0.)*M;return true;}\n`;
// 決まった色（12〜）
export const PAL = { white: 12, steel: 13, dark: 14, cloth: 15, foam: 16, plum: 17, rubber: 18, red: 19, brass: 20, wood: 21, led: 22, scr: 23, lamp: 24, pink: 25, yellow: 26, brown: 27, grey: 28, lgrey: 29, foil: 30, navy: 31 };
const VP = PRE + `in vec3 position,normal;in vec2 uv;in vec4 aB,aQ;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 uE[8];out vec3 vP,vU;centroid out vec3 vN,vC,vW,vE;centroid out vec4 vL,vS,vT;` + POSE + `
const vec3 PC[20]=vec3[20](vec3(.83,.82,.80),vec3(.62,.63,.65),vec3(.022,.020,.026),vec3(.84,.83,.81),vec3(.92,.94,.96),vec3(.104,.019,.089),vec3(.070,.062,.080),vec3(.58,.05,.06),vec3(.78,.55,.26),vec3(.55,.36,.20),vec3(1.,.62,.28),vec3(.9,.95,1.),vec3(1.,.90,.74),vec3(.86,.38,.45),vec3(.93,.66,.09),vec3(.30,.12,.05),vec3(.32,.31,.33),vec3(.60,.59,.60),vec3(.37,.40,.44),vec3(.028,.035,.085));
vec3 hx(float v){return pow(vec3(floor(v/65536.),mod(floor(v/256.),256.),mod(v,256.))/255.,vec3(2.2));}
void main(){vec3 p,n,h;pose(position,normal,aB,aQ,p,n,h);vP=p;vN=n;vU=vec3(uv,aQ.z);int s=int(aB.w+.5);vec3 c=s<12?hx(tx(51+(s>>2))[s&3]):s>31?hx(tx(55)[s-32]):PC[s-12];vec4 g=tx(54);if(int(aQ.z+.5)==${T.face}){vU=vec3((vec2(mod(g.x,2.),floor(mod(g.x,4.)*.5+.001))+clamp(uv,.012,.988))*.5,aQ.z+floor(g.x*.25+.001));}else if(int(aQ.z+.5)==${T.leather})vU.xy*=5.;
 vC=c;vL=tx(49);vW=tx(50).xyz;vT=vec4(h,0.);vE=s==22?uE[7]*2.4*c:s==23?uE[6]*1.25:s==24?c*g.y*9.:vec3(0.);vS=vec4(aQ.y/255.,s==0||s==8?1.:0.,tx(48).y,s==13||s==20||s==30?1.:0.);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FP = COM + `uniform vec4 uRoom;uniform float uGo,uAk;in vec3 vP,vU;centroid in vec3 vN,vC,vW,vE;centroid in vec4 vL,vS,vT;
void main(){float fd=vS.z*uGo,cv=1.;
#ifdef A2C
 if(fd<.99){cv=fd+(ign(gl_FragCoord.xy)-.5)*uAk;if(cv<.10)discard;}
#else
 if(fd<.99&&ign(gl_FragCoord.xy)>=fd)discard;
#endif
 float ly=floor(vU.z+.5);vec4 t=texture(uTex,vec3(vU.xy,ly));bool fc=ly>=${T.face}.,hr=ly==${T.hair}.;vec3 alb=fc?mix(vC,t.rgb,t.a):t.rgb*vC*(hr?mix(.60,1.16,vS.x):1.),V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;float inn=vP.x>uRoom.x&&vP.x<uRoom.y&&vP.z>uRoom.z&&vP.z<uRoom.w?1.:0.;
#ifndef LITE
 if(!fc&&!hr&&ly>0.){vec3 dx=dFdx(vP),dy=dFdy(vP),a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a),hx=dFdx(t.a),hy=dFdy(t.a);vec3 g=sign(de)*(hx*a+hy*b);N=normalize((abs(de)+1e-9)*N-(ly==${T.leather}.?.00016:.0042)*g);}
#endif
 float k=dot(N,vW),w=.42+.85*max(0.,(k+.4)/1.4),nv=clamp(dot(N,V),0.,1.),rim=pow(1.-nv,2.8)*(.35+.65*clamp(.5-.8*dot(V,vW),0.,1.));
 vec3 s=inn>.5?uWarm*vL.r+uAcc*vL.g:uSpill*vL.r+uSgn*vL.g,bl=s*w+uCool*vL.b*(.6+.5*N.y)*(1.-inn);float ao=vL.a*(.74+.26*N.y);
 vec3 c=lit(vP,N,V,alb,hr?.58:vS.x,vS.w,bl,ao,inn);c+=s*(alb*.8+.02)*rim*(hr?.35:1.-vS.w)+alb*vec3(.55,.12,.06)*(s+uInn*inn+uSky*.3*(1.-inn))*vS.y*.15*(1.-abs(k));
 // 髪のつや：毛の流れに直角な、2本の光の帯（白い帯と、髪の色の帯）。模様のすじで帯がぎざぎざになる
 if(hr){vec3 U=normalize(vT.xyz),T=U-N*dot(U,N);T/=max(length(T),.12);vec3 L1=normalize(vec3(.12,.95,.42)+vW*.35),h1=normalize(L1+V),h2=normalize(vec3(-.25,.55,.95)+V);float j=(t.a-.5)*.46,a1=dot(normalize(T+N*(.10+j)),h1),a2=dot(normalize(T+N*(-.16+j*1.3)),h1),a3=dot(normalize(T+N*(.02+j)),h2);
  float g1=pow(max(1.-a1*a1,0.),46.)*smoothstep(-.25,.35,dot(N,L1)),g2=pow(max(1.-a2*a2,0.),16.)*smoothstep(-.2,.5,dot(N,L1)),g3=pow(max(1.-a3*a3,0.),30.)*smoothstep(-.1,.5,N.z);vec3 q=s*(.55+.45*vL.a)+(uInn*inn+uSky*.45*(1.-inn))*.8+uMo.rgb*uMo.w;c+=q*(g1*(.20+.45*alb)+g2*alb*.95)+(uInn*inn+uKeyC*.10*(1.-uKey.w)+uMo.rgb*uMo.w)*g3*(.10+.35*alb);}
 c+=vE*mix(vec3(1.),t.rgb,ly==${T.screen}.?1.:0.);
 oC=fin(fog(c,vP),1.);oC.a=min(cv,1.);}`;

// 空：色のうつり変わり・雲・星・月
const VS = PRE + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=p.xyww;}`;
const FS = COM + `uniform vec3 uSk0,uSk1,uSk2,uSunC;uniform vec4 uSunD,uCl;uniform float uStar;in vec3 vD;
void main(){vec3 d=normalize(vD);float h=max(d.y,0.);vec3 c=mix(uSk1,uSk0,pow(h,.46));float s=dot(d,uSunD.xyz);c+=uSk2*exp(-h*5.5)*(.45+.55*max(0.,dot(normalize(d.xz+1e-4),normalize(uSunD.xz+1e-4))));
 vec2 q=d.xz/(d.y+.13)*.052+uTime*.0007;float n=textureLod(uAux,vec3(q,${T.noise}.),0.).r*.66+textureLod(uAux,vec3(q*2.9+.3,${T.noise}.),0.).g*.34,cl=smoothstep(uCl.a,uCl.a+.30,n)*smoothstep(.015,.16,d.y);
 vec3 cc=uCl.rgb*(.62+.5*smoothstep(uCl.a+.42,uCl.a,n))+uSunC*.10*pow(max(s,0.),6.);
 vec3 g=d*110.,i=floor(g);float r=fract(sin(dot(i,vec3(12.9898,78.233,37.719)))*43758.5453);c+=uStar*step(.984,r)*smoothstep(.34,.0,length(fract(g)-.5))*(.4+fract(r*91.7))*smoothstep(.06,.4,h);
 c+=uSunC*(smoothstep(uSunD.w,uSunD.w+.00035,s)+.16*pow(max(s,0.),220.)+.035*pow(max(s,0.),24.));c=mix(c,cc,cl*.82);oC=fin(c,1.);}`;

// にじみ・湯気・花びら・お金…（1枚の板をたくさん）
const VX = PRE + `in vec3 position;in vec4 iP,iS,iC;uniform mat4 viewMatrix,projectionMatrix;out vec2 vU;out vec4 vC;out float vA;
void main(){vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),u=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);float c=cos(iP.w),s=sin(iP.w),cell=iS.z;if(cell>31.5){cell-=32.;r=vec3(1.,0.,0.);u=vec3(0.,0.,-1.);}else if(cell>15.5){cell-=16.;u=vec3(0.,1.,0.);r=normalize(vec3(r.x,0.,r.z));}
 float bi=0.;if(cell<.5){bi=iP.w;c=1.;s=0.;}
 vec2 q=vec2(position.x*c-position.y*s,position.x*s+position.y*c)*iS.xy;vec3 p=iP.xyz+r*q.x+u*q.y;vU=(vec2(mod(cell,4.),floor(cell/4.+.01))+vec2(position.x,-position.y)*.98+.5)*.25;vC=iC;vA=iS.w;vec4 e=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*e;if(bi>0.){e.z=min(e.z+bi,-.3);vec4 b=projectionMatrix*e;gl_Position.z=b.z/b.w*gl_Position.w;}}`;
const FX = COM + `uniform sampler2D uFx;in vec2 vU;in vec4 vC;in float vA;void main(){vec4 t=texture(uFx,vU);float a=t.a*vC.a;if(a<.002)discard;vec3 c=t.rgb*vC.rgb;if(uOut<.5)oC=vec4(c*a,a*(1.-vA));else oC=vec4(tone(c)*a,a*(1.-vA));}`;

// 影を作る絵に描くとき
const VD = PRE + `in vec3 position;in vec4 aN,aC,aM;in vec2 uv;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform float uTime,uWind;out vec3 vU;out vec2 vF;` + WIND + `void main(){int k=int(aM.w*255.+.5);vec4 p=modelMatrix*vec4(position,1.);p.xyz=wind(p.xyz,aN.w,k,uTime,uWind);vU=vec3(uv,floor(aC.w*255.+.5));vF=vec2((k&32)!=0?1.:0.,(k&128)!=0?aM.z:0.);gl_Position=projectionMatrix*viewMatrix*p;}`;
const FD = PRE + `uniform sampler2DArray uTex;uniform float uLeafK;in vec3 vU;in vec2 vF;out vec4 oC;void main(){if(vF.x>.5&&(texture(uTex,vec3(vU.xy,floor(vU.z+.5))).a<.45||vF.y>uLeafK))discard;oC=vec4(1.);}`;
const VQ = PRE + `in vec3 position,normal;in vec4 aB,aQ;uniform mat4 viewMatrix,projectionMatrix;out float vF;` + POSE + `void main(){vec3 p,n,h;pose(position,normal,aB,aQ,p,n,h);vF=tx(48).y;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FQ = PRE + `in float vF;out vec4 oC;void main(){if(vF<.5)discard;oC=vec4(1.);}`;

// 仕上げ：1=すみの影（奥行きの絵から）とそのぼかし 2=光のにじみ・ピントのぼけ・色
const VO = PRE + `in vec3 position;out vec2 vV;void main(){vV=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}`;
const FA = PRE + `uniform sampler2D tA,tZ;uniform vec4 uPj;uniform vec2 uPx;uniform int uMode;in vec2 vV;out vec4 oC;
float lz(vec2 u){float z=textureLod(tZ,u,0.).x*2.-1.;return 2.*uPj.z*uPj.w/(uPj.w+uPj.z-z*(uPj.w-uPj.z));}vec3 P(vec2 u){float z=lz(u);return vec3((u*2.-1.)*uPj.xy*z,-z);}
void main(){if(uMode==0){vec3 p=P(vV);if(-p.z>70.){oC=vec4(1.);return;}vec3 a=P(vV+vec2(uPx.x,0.))-p,b=p-P(vV-vec2(uPx.x,0.)),c=P(vV+vec2(0.,uPx.y))-p,d=p-P(vV-vec2(0.,uPx.y)),n=normalize(cross(abs(a.z)<abs(b.z)?a:b,abs(c.z)<abs(d.z)?c:d));
 float R=.42,an=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.283,o=0.;vec2 r=R/(-p.z)/uPj.xy*.5;r=min(r,vec2(.09));
 for(int i=0;i<11;i++){float f=(float(i)+.5)/11.,g=an+float(i)*2.39996;vec3 q=P(vV+vec2(cos(g),sin(g))*sqrt(f)*r)-p;float l=length(q);o+=max(0.,dot(n,q)/(l+1e-3)-.10)*smoothstep(R*1.7,R*.2,l);}oC=vec4(clamp(1.-o/11.*2.3,0.,1.));}
 else{float z=lz(vV),s=0.,w=0.;vec2 d=uMode==1?vec2(uPx.x,0.):vec2(0.,uPx.y);for(int i=-3;i<=3;i++){vec2 u=vV+d*float(i);float k=exp(-float(i*i)*.16)*exp(-abs(lz(u)-z)/(z*.012+.02));s+=textureLod(tA,u,0.).x*k;w+=k;}oC=vec4(s/w);}}`;
const FB = PRE + `uniform sampler2D tA,tB,tC,tZ;uniform vec4 uPj,uFo,uGrade,uVg;uniform vec2 uPx;uniform int uMode;uniform float uK,uExp,uAo;in vec2 vV;out vec4 oC;` + TONE + `
float zz(vec2 u){float z=textureLod(tZ,u,0.).x*2.-1.;return 2.*uPj.z*uPj.w/(uPj.w+uPj.z-z*(uPj.w-uPj.z));}
float ao4(float z){float a=0.,w=1e-4;for(int i=0;i<4;i++){vec2 u=vV+(vec2(float(i&1),float(i>>1))*2.-1.)*uPx;float k=1./(abs(zz(u)-z)/(z*.006)+.06);a+=textureLod(tC,u,0.).x*k;w+=k;}return a/w;}
vec3 s(vec2 o,float l){vec3 c=textureLod(tA,vV+o*uPx,l).rgb;return (c.r>=0.&&c.g>=0.&&c.b>=0.)?min(c,vec3(30.)):vec3(0.);}
float lm(vec2 o){float l=dot(textureLod(tA,vV+o*uPx,0.).rgb,vec3(.3,.6,.1))*uExp;return l/(1.+l);}
vec3 tw(vec2 o){vec3 c=s(o,0.);return c/(1.+dot(c,vec3(.3,.6,.1))*uExp);}
// 段々のふちをならす（明るさをおさえた色で見る）
vec3 aa(){float a=lm(vec2(-1.)),b=lm(vec2(1.,-1.)),c=lm(vec2(-1.,1.)),d=lm(vec2(1.)),m=lm(vec2(0.)),lo=min(m,min(min(a,b),min(c,d))),hi=max(m,max(max(a,b),max(c,d)));if(hi-lo<max(.022,hi*.075))return s(vec2(0.),0.);
 vec2 D=vec2(c+d-a-b,a+c-b-d);D=clamp(D/(min(abs(D.x),abs(D.y))+max((a+b+c+d)*.03,.0078)),-7.,7.);vec3 A=.5*(tw(D*-.1667)+tw(D*.1667)),B=A*.5+.25*(tw(D*-.5)+tw(D*.5));float l=dot(B,vec3(.3,.6,.1))*uExp;if(l<lo||l>hi)B=A;return B/max(.02,1.-dot(B,vec3(.3,.6,.1))*uExp);}
void main(){if(uMode==0){vec3 c=(s(vec2(-.5,-.5),uK)+s(vec2(.5,-.5),uK)+s(vec2(-.5,.5),uK)+s(vec2(.5,.5),uK))*.125+(s(vec2(-1.),uK)+s(vec2(1.,-1.),uK)+s(vec2(-1.,1.),uK)+s(vec2(1.),uK))*.125;if(uK>0.){c*=uExp;float m=max(c.r,max(c.g,c.b));c*=smoothstep(.92,2.2,m);c/=1.+m*.06;}oC=vec4(c,1.);}
 else if(uMode==1){vec3 c=s(vec2(0.),0.)*4.+(s(vec2(-1.,0.),0.)+s(vec2(1.,0.),0.)+s(vec2(0.,1.),0.)+s(vec2(0.,-1.),0.))*2.+s(vec2(-1.),0.)+s(vec2(1.,-1.),0.)+s(vec2(-1.,1.),0.)+s(vec2(1.),0.);oC=vec4(c/16.*uK,1.);}
 else{vec3 c=aa();float z=textureLod(tZ,vV,0.).x*2.-1.;z=2.*uPj.z*uPj.w/(uPj.w+uPj.z-z*(uPj.w-uPj.z));
 float co=max(1.-smoothstep(uFo.x,uFo.y,z),smoothstep(uFo.z,uFo.w,z)*.8)*uK;if(co>.03){float r=co*2.6,l=co*1.5;vec3 b=s(vec2(r,r*.4),l)+s(vec2(-r*.4,r),l)+s(vec2(-r,-r*.4),l)+s(vec2(r*.4,-r),l)+s(vec2(0.),l);c=mix(c,b*.2,min(1.,co*2.2));}
 if(uAo>0.){float a=ao4(z),m=dot(c,vec3(.333))*uExp;a=mix(1.,a,uAo*(1.-smoothstep(1.2,3.,m)));c*=mix(vec3(a),vec3(1.),vec3(.10,.03,.0)*(1.-a));}
 c+=textureLod(tB,vV,0.).rgb*uVg.w/max(uExp,.01);vec2 q=vV-.5;c*=1.-uVg.x*smoothstep(uVg.y,uVg.z,dot(q,q)*2.);
 oC=vec4(tone(c)+(ign(gl_FragCoord.xy+3.)-.5)/180.,1.);}}`;

export function materials(U, nameTexture, lite) {
  const raw = (vertexShader, fragmentShader, o = {}, un = U) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader, fragmentShader, uniforms: un, toneMapped: false, fog: false, lights: false, ...o, defines: { ...(lite ? { LITE: 1 } : {}), ...(o.defines || {}) } });
  const add = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation, depthWrite: false }, D = THREE.DoubleSide, po = { side: D, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 3 }, np = { depthTest: false, depthWrite: false }; U.uRoom = u(V4());
  return {
    world: raw(VW, FW), dbl: raw(VW, FW, { side: D, alphaToCoverage: !lite }), sign: raw(VW, FW, { side: D, alphaToCoverage: !lite }, { ...U, uTex: { value: nameTexture } }), glass: raw(VW, FL, { ...add, side: D }),
    ground: raw(VW, FG, { defines: { GROUND: 1 } }), mirror: raw(VW, FM, { defines: { MIRROR: 1 } }), ghost: raw(VW, FW, { side: D, alphaToCoverage: !lite, defines: { GHOST: 1 } }), rig: raw(VP, FP, { side: D }), rigA: raw(VP, FP, { side: D, alphaToCoverage: !lite, defines: lite ? {} : { A2C: 1 } }), sky: raw(VS, FS, { side: THREE.BackSide, depthWrite: false }), fx: raw(VX, FX, { ...add, side: D }),
    dWorld: raw(VD, FD, po), dRig: raw(VQ, FQ, po),
    pA: raw(VO, FA, np, { tA: u(null), tZ: u(null), uPj: u(V4()), uPx: u(new THREE.Vector2()), uMode: u(0) }), pB: raw(VO, FB, np, { tA: u(null), tB: u(null), tC: u(null), tZ: u(null), uPj: u(V4()), uFo: u(V4(0, 0, 60, 90)), uVg: u(V4(.4, .25, 1, .5)), uPx: u(new THREE.Vector2()), uMode: u(0), uK: u(1), uAo: u(1), uExp: U.uExp, uGrade: U.uGrade }),
    pUp: raw(VO, FB, { ...np, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation }, { tA: u(null), tB: u(null), tC: u(null), tZ: u(null), uPj: u(V4()), uFo: u(V4(0, 0, 60, 90)), uVg: u(V4()), uPx: u(new THREE.Vector2()), uMode: u(1), uK: u(1), uAo: u(0), uExp: U.uExp, uGrade: U.uGrade }),
  };
}
