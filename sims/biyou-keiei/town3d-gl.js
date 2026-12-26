// 美容室の街：シェーダー（全部で8種類）
//  1 建物・木・美容室  2 地面と川と台の断面  3 車・電車  4 人  5 うしろの机と壁  6 にじみ・記号・名札  7 影を作る絵  8 仕上げ（にじみ・ミニチュアのぼけ・色）
import { THREE } from './town3d-geo.js';
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), V4 = (x = 0, y = 0, z = 0, w = 0) => new THREE.Vector4(x, y, z, w), u = value => ({ value });
export const uniforms = () => ({
  uTime: u(0), uYB: u(1), uCam: u(V3()), uFwd: u(V4(0, 0, -1, 60)), uTex: u(null), uSign: u(null), uName: u(null), uPhone: u(null), uFx: u(null), uG: u(null), uGM: u(null), uGQ: u(null), uLMt: u(null), uLot: u(null), uSh: u(null), uRef: u(null), uGK: u(1),
  uKey: u(V3(0, 1, 0)), uKeyC: u(V3()), uSky: u(V3()), uGnd: u(V3()), uSM: u(new THREE.Matrix4()), uSR: u(V4(.0008, .05, 1, 1)), uE0: u(V3(.5, .7, 1)), uE1: u(V3(.9, .95, 1)),
  uLit: u(V4(0, 0, 0, 0)), uWin: u(1), uLamp: u(0), uSgnE: u(0), uTE: u(0), uLeaf: u(Array.from({ length: 6 }, () => V4(.2, .4, .1, 1))), uGr: u(V3(.3, .4, .1)), uFld: u(V4(.3, .4, .1, 0)), uPet: u(V4(1, .7, .8, 0)), uSnow: u(0), uWet: u(0),
  uFog: u(V4(.7, .8, .9, .004)), uExp: u(1), uOut: u(1), uGrade: u(V4(0, 0, 0, 1)), uMap: u(0), uDim: u(V4(0, .1, .14, .26)), uCl: u(V4(0, 0, .25, 0)), uRM: u(new THREE.Matrix4()), uMir: u(0), uDof: u(V4(60, .5, 0, 0)), uWind: u(1), uFocus: u(V4(0, 0, 0, 0)),
  uB0: u(V3()), uB1: u(V3()), uB2: u(V3()), uB3: u(V3()), uBS: u(V4(24, 19, -2.9, .5)), uGc: u(V4(0, 0, 0, 0)),
});
const PRE = `precision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;precision highp sampler2DShadow;\n`;
const COM = PRE + `
uniform vec3 uCam,uKey,uKeyC,uSky,uGnd,uE0,uE1;uniform vec4 uFwd,uSR,uFog,uGrade,uCl,uDof;uniform mat4 uSM;uniform float uTime,uExp,uOut,uSnow,uWet;uniform sampler2DArray uTex;out vec4 oC;
#ifndef LITE
uniform sampler2DShadow uSh;
#else
uniform sampler2D uSh;
#endif
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
float h21(vec2 p){p=fract(p*vec2(.1031,.1130));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x*31.7);}
#ifdef LITE
float shadow(vec3 p){vec4 s=uSM*vec4(p,1.);if(uSR.x<=0.||s.z>=1.||s.z<=0.)return 1.;return texture(uSh,s.xy).r+.0006>s.z?1.:0.;}
#else
float shadow(vec3 p){vec4 s=uSM*vec4(p,1.);if(uSR.x<=0.||s.z>=1.||s.z<=0.)return 1.;vec3 q=s.xyz;float a=ign(gl_FragCoord.xy)*6.2832,c=cos(a),d=sin(a),r=uSR.x;vec2 u=vec2(c,d)*r,v=vec2(-d,c)*r;
 return (textureLod(uSh,vec3(q.xy+u,q.z),0.)+textureLod(uSh,vec3(q.xy-u,q.z),0.)+textureLod(uSh,vec3(q.xy+v*.6,q.z),0.)+textureLod(uSh,vec3(q.xy-v*.6,q.z),0.)+textureLod(uSh,vec3(q.xy+(u+v)*.2,q.z),0.))*.2;}
#endif
vec3 tone(vec3 x){x*=uExp;x=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*x;vec3 a=x*(x+.0245786)-.000090537,b=x*(.983729*x+.432951)+.238081;x=clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b),0.,1.);
 float l=dot(x,vec3(.3,.6,.1));x=mix(vec3(l),x,uGrade.w);x+=uGrade.rgb*(1.-l)*(1.-l);return pow(max(x,0.),vec3(.4545));}
float coc(vec3 P){float z=dot(P-uCam,uFwd.xyz);return clamp(abs(1.-uDof.x/max(z,.1))*uDof.y-uDof.z,0.,1.);}
vec4 fin(vec3 c,vec3 P){if(uOut<.5)return vec4(min(c,vec3(30.)),coc(P));return vec4(tone(c)+(ign(gl_FragCoord.xy+3.)-.5)/200.,1.);}
vec3 fog(vec3 c,vec3 P){float d=length(P-uCam);return mix(c,uFog.rgb,uFog.a*smoothstep(uFwd.w*.9,uFwd.w*1.75,d));}
vec3 env(vec3 R,float ro){float h=R.y*.5+.5;vec3 c=mix(uE1,uE0,smoothstep(.02,.75,R.y));c=mix(uGnd*.7,c,smoothstep(-.12-ro*.4,.08+ro*.4,R.y));return c;}
// 雲の影
float cloud(vec3 P){vec2 q=P.xz*.021+uCl.xy;float n=textureLod(uTex,vec3(q,15.),2.).r;return 1.-uCl.z*smoothstep(.46,.66,n);}
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 alb,float ro,float f,vec3 bl,float ao,float wrap){
 vec3 amb=mix(uGnd,uSky,N.y*.5+.5)*ao;float nl=dot(N,uKey),sh=0.;if(nl>-wrap)sh=shadow(P+N*uSR.y*(1.+.6*(1.-max(nl,0.))));float w=clamp((nl+wrap)/(1.+wrap),0.,1.);vec3 kc=uKeyC*(sh*w*cloud(P));
 float nv=clamp(dot(N,V),0.,1.),F=f+(max(1.-ro,f)-f)*pow(1.-nv,5.);vec3 H=normalize(uKey+V);float nh=max(dot(N,H),0.),a=max(ro*ro,.02),q=nh*nh*(a*a-1.)+1.;
 return alb*(amb+kc+bl)+env(reflect(-V,N),ro)*F*(.35+.65*ao)+uKeyC*sh*F*min(a*a/(3.14*q*q),24.)*.6*max(nl,0.);}
`;

// ---- 建物・木・美容室。敷地ごとの出し入れ（uLot）と季節の葉
export const LOT0 = 234, NS = 22;   // 店の番号の始まりと、店の数（自分＋21軒）
const LOT = `uniform sampler2D uLot;uniform vec4 uLeaf[6];uniform float uTime,uWind;
vec3 place(vec3 p,vec3 n,int k,vec2 uv,float id,float od,float rd,out vec4 L){L=texelFetch(uLot,ivec2(int(id+.5),0),0);float g=L.x;
 if(k==20){vec4 f=uLeaf[int(uv.y+.5)];p-=n*uv.x*(1.-f.a);float w=uTime*1.3+position.x*.7+position.z*.9;p.xz+=vec2(sin(w),cos(w*.83))*.014*uWind*smoothstep(.4,1.8,p.y);}
 if(k==35)p.y=uv.y-(uv.y-p.y)*L.z*L.z*(3.-2.*L.z);
 if(id>${LOT0 - .5}){float q=clamp(g*1.55-abs(od)*.55,0.,1.),e=1.-pow(1.-q,3.),b=e+sin(q*3.1416)*.10*(1.-q);if(q<=0.)p=vec3(0.,-60.,0.);else if(od>0.)p.y+=(1.-b)*(3.+4.*od);else p.y*=max(b,.001);}
 else if(id>.5&&g<.999){if(g<.01)p=vec3(0.,-60.,0.);else p.y=min(p.y,p.y*g);}return p;}\n`;
const VW = PRE + `in vec3 position;in vec4 aN,aC,aM;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP,vN;out vec4 vC,vL;out vec2 vU;out vec4 vM;` + LOT + `
void main(){int k=int(aM.x+.5);vec3 n=normalize(aN.xyz);vec4 L;vec3 p=place(position,n,k,uv,aM.z,aN.w,aM.w,L);vP=p;vN=n;vU=uv;vC=vec4(pow(aC.rgb,vec3(2.2)),aC.a);if(k==20)vC.rgb=uLeaf[int(uv.y+.5)].rgb*(.80+.40*aC.r);vL=L;vM=aM;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FACE = `uniform sampler2D uSign,uName,uLMt,uPhone;uniform vec4 uLit,uFld,uDim;uniform float uWin,uLamp,uSgnE,uTE,uMap;
const float SC[16]=float[16](.35,.25,.25,.25,.25,.25,.25,.25,.25,.62,.52,.32,.62,.52,.71,.2);
vec3 lamp(vec3 P,vec3 N){vec4 l=textureLod(uLMt,(P.xz+N.xz*.34)/vec2(48.,38.)+.5,0.);float h=max(P.y-.75,0.);return l.rgb*l.rgb*4.*uLamp*exp(-h*1.05)*(.62+.38*abs(N.y));}
// 面の種類ごとの色。返り値＝でき上がりの色
vec3 face(int k,vec3 P,vec3 N,vec3 V,vec3 col,vec2 U,float ao,float e,float rd,vec4 L){
 vec3 alb=col,em=vec3(0.);float ro=.86,f=.035,wr=0.,cl=L.z;bool cn=false;
 if(k<16){vec4 t=texture(uTex,vec3(U*SC[k]+(k<9?vec2(floor(rd*3.99),floor(rd*15.9))*.25:vec2(rd*7.)),float(k)));alb*=t.r*1.25;
  if(k>0&&k<9){vec2 c=floor(U);float px=max(fwidth(U.x),fwidth(U.y)),h=h21(c+rd*91.7+float(k)*3.1),h2=fract(h*17.3+rd),on=k==6?uLit.w:k==1?uLit.x:(k==2||k==7||k==8)?uLit.y:uLit.z;on*=k==5?.8:1.;float g=t.g,z=mix(step(h,on),on,smoothstep(.45,1.3,px))*(1.-cl);
   vec3 gc=mix(vec3(.030,.042,.055),vec3(.46,.44,.40),t.b*.85);alb=mix(alb,gc,g);ro=mix(ro,.10,g*(1.-t.b*.55));f=mix(f,k==5?.14:.075,g*(1.-t.b*.5));
   vec3 w=k==3||k==4||k==5?mix(vec3(.92,.97,1.),vec3(1.,.84,.58),step(.72,h2)):k==6?mix(vec3(1.,.93,.80),vec3(.90,.98,1.),step(.6,h2)):mix(vec3(1.,.66,.32),mix(vec3(1.,.84,.60),vec3(.74,.86,1.),step(.86,h2)),step(.45,h2));em=w*t.a*z*uWin*(k==6?2.1:.55+.9*h2)*(1.-t.b*.35)*g;}
  else if(k==14){ro=.16;f=.09*t.g+.02;}else if(k==9)ro=.62,f=.045;else if(k==10)ro=.52,f=.05;}
 else if(k==20){vec4 q=texture(uTex,vec3(P.xz*.72+P.y*vec2(.61,-.83),15.));alb*=.52+.40*q.g+.62*smoothstep(.30,.70,q.b);N=normalize(N+(q.bga-.5)*vec3(1.3,.9,1.3));wr=.45;ro=.9;}
 else if(k==21){alb=texture(uSign,U).rgb*(1.-cl*.6);em=alb*e*uSgnE*(1.-cl);ro=.5;}
 else if(k==24){vec3 q=texture(uName,U).rgb;alb=mix(q*(.30+.42*q),vec3(.42),cl*.8);em=q*e*uSgnE*.85*(1.-cl);ro=.45;}
 else if(k==22){bool sg=vM.z>301.5;em=col*(e*uLamp*1.6+(sg?.32:0.))*(1.-cl);alb=col*(sg?.44:.8);ro=sg?.55:.4;}
 else if(k==25){alb=mix(col,vec3(.36,.35,.37),cl);ro=mix(.17,.7,cl);f=.06;wr=.38;float nv=clamp(dot(N,V),0.,1.);em=col*(uTE*(.42+.62*nv)*(1.-cl)*min(e,1.)+.02);cn=true;}
 else if(k==27){vec3 R=reflect(-V,N),H=normalize(uKey+V);float b=smoothstep(.10,.34,R.y)*.45+smoothstep(.58,.80,R.y)*.95-smoothstep(-.05,-.5,R.y)*.22;col=mix(col,vec3(.30),cl*.8);em=col*(env(R,.2)*(.62+b)+uKeyC*(pow(max(dot(N,H),0.),70.)*1.5+.05)*(1.-cl*.7)+uTE*(.34+.5*max(R.y,0.))*(1.-cl));alb=col*.20;ro=.38;f=.04;}
 else if(k==28){em=col*e*(.30+1.05*uLamp)*(1.-cl);alb=col*mix(.62,.34,cl);ro=.72;}
 else if(k==29){vec2 q=U-vec2(.5,.40);float d=length(q/vec2(.30,.34)),dd=length((U-vec2(.5,.02))/vec2(.55,.34));vec3 g=mix(vec3(.46,.44,.48),vec3(.98,.95,.92),smoothstep(-.1,1.,U.y));g+=.35*smoothstep(.09,.0,abs(U.x*.9+U.y*.55-.98));if(e>.5){g=mix(g,vec3(.16,.13,.18),smoothstep(1.,.94,dd));g=mix(g,col,smoothstep(1.30,1.22,length((U-vec2(.5,.44))/vec2(.30,.33))));g=mix(g,vec3(.80,.52,.38),smoothstep(.98,.90,d)*step(U.y,.60));}em=g*(.42+.92*uLamp)*(1.-cl);alb=g*.35;ro=.08;f=.10;}
 else if(k==35){float s=fract(P.y*17.);alb=vec3(.60,.59,.61)*(.70+.42*smoothstep(.1,.5,s)*smoothstep(1.,.8,s));ro=.5;}
 else if(k==36){float s=fract(U.x+U.y*1.7-uTime*.28);alb=s<.25?vec3(.78,.05,.07):s<.5?vec3(.92):s<.75?vec3(.05,.14,.52):vec3(.92);em=alb*(.16+1.0*uLamp)*(1.-cl);ro=.18;f=.06;}
 else if(k==37){em=texture(uPhone,U).rgb*1.16;alb=vec3(.01);ro=.12;f=.03;}
 else if(k==38){vec3 dx=dFdx(P),dy=dFdy(P),T=dx*dFdy(U.x)-dy*dFdx(U.x);T=dot(T,T)>1e-16?normalize(T):vec3(0.,0.,1.);vec4 n=texture(uTex,vec3(U.x*.42+rd*7.,U.y*.035,15.)),m=texture(uTex,vec3(U.x*1.3,U.y*.09+rd,15.));float s=clamp((n.g*.55+m.b*.45-.28)*2.3,0.,1.);vec3 H=normalize(uKey+V);float q=dot(T,H)+(s-.5)*.34+(U.y-.36)*1.5,b=q+.42;alb=col*(.30+.95*s);ro=.8;f=.01;wr=.2;em=(uKeyC*.22+uSky*.30)*(vec3(1.,.93,.86)*pow(max(1.-q*q,0.),46.)*.62*(.12+1.3*s)+mix(col,vec3(dot(col,vec3(.34))),.35)*pow(max(1.-b*b,0.),16.)*.8*s)*ao;}
 else if(k==26){alb=vec3(.05,.19,.24);ro=.08;f=.10;N=normalize(N+vec3(sin(P.x*9.+uTime*1.1),0.,cos(P.z*8.+uTime*.9))*.035);}
 else if(k==23){float n=texture(uTex,vec3(P.xz*vec2(.9,.3),15.)).b;alb=mix(col,uFld.rgb,uFld.a)*(.72+.5*n);}
 if(k!=22&&k!=14){float s=uSnow*smoothstep(.45,.72,N.y+(texture(uTex,vec3(P.xz*.33,15.)).g-.5)*.5)*(k==25?.5:1.);alb=mix(alb,vec3(.84,.89,.96),s);ro=mix(ro,.8,s);em*=1.-s*.8;}
 bool cli=vM.z>${LOT0 - .5};if(uMap>.002&&!cli){vec3 q=k==20?vec3(.50,.66,.42):k==22||k==21?vec3(.70,.70,.68):vec3(.66,.645,.615);alb=mix(alb,q,uMap*.92);f*=1.-.7*uMap;em*=1.-uMap;}
 vec3 bl=lamp(P,N),c=lit(P,N,V,alb,ro,f,bl,ao,wr);if(k==20)c+=alb*uKeyC*max(dot(-N,uKey),0.)*.10*ao;c+=em;c+=L.w*vec3(1.,.60,.42)*(.10+.9*pow(1.-clamp(dot(N,V),0.,1.),2.));
 float dq=uDim.x*(cli?smoothstep(.95,.35,L.y):1.);if(dq>.002){float l=dot(c,vec3(.3,.6,.1));c=mix(c,uDim.yzw*(l*1.15+.012),dq);}return c;}\n`;
const FW = COM + `in vec3 vP,vN;in vec4 vC,vL;in vec2 vU;in vec4 vM;` + FACE + `
void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);vec4 m=floor(vM+.5);oC=fin(fog(face(int(m.x),vP,N,V,vC.rgb,vU,vC.a,m.y/63.75*vL.y,m.w/255.,vL),vP),vP);}`;

// ---- 車・電車・はね橋など：同じ面の描き方で、置き場所だけ別
const VI = PRE + `in vec3 position;in vec4 aN,aC,aM;in vec2 uv;in vec4 iA,iB;uniform float uTime;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP,vN;out vec4 vC,vL;out vec2 vU;out vec4 vM;
vec3 hx(float v){return pow(vec3(floor(v/65536.),mod(floor(v/256.),256.),mod(v,256.))/255.,vec3(2.2));}
void main(){float c=cos(iA.w),s=sin(iA.w),cp=cos(iB.x),sp=sin(iB.x);vec3 p=position,n=normalize(aN.xyz);
 // はさみ：ときどき、チョキチョキと動く（aN.w＝左右の刃）
 if(aM.z>1.5&&abs(aN.w)>.5){float u=fract(uTime*.12+iA.x*.173+iA.z*.31),a=-sign(aN.w)*(.19+.15*smoothstep(0.,.03,u)*smoothstep(.26,.22,u)*sin(u*110.)),ca=cos(a),sa=sin(a);p.xy=vec2(p.x*ca-p.y*sa,p.x*sa+p.y*ca);n.xy=vec2(n.x*ca-n.y*sa,n.x*sa+n.y*ca);}
 p*=iB.y;p=vec3(p.x,p.y*cp+p.z*sp,p.z*cp-p.y*sp);n=vec3(n.x,n.y*cp+n.z*sp,n.z*cp-n.y*sp);p=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s)+iA.xyz;n=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);
 vP=p;vN=n;vU=uv;vC=vec4(pow(aC.rgb,vec3(2.2)),aC.a);if(aM.w>250.)vC.rgb*=hx(iB.z);else if(aM.z>1.5&&aM.w>198.&&aM.w<202.)vC.rgb=mix(vC.rgb,vec3(.60,.35,.10),step(2.5,iB.w));else if(aM.z>1.5&&aM.x>24.5)vC.rgb*=mix(vec3(.90,.80,.62),vec3(1.),smoothstep(.62,.98,iB.w));float mw=iB.w>2.5?1.:iB.w;vL=vec4(1.,aM.z>1.5?mw:1.,aM.z>1.5?1.-smoothstep(0.,.5,mw):0.,0.);vM=vec4(aM.xy,aM.z>1.5?302.:301.,floor(fract(iB.z*.137)*255.));gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);if(iB.w>2.5)gl_Position.z=gl_Position.w*(-.999+.02*(gl_Position.z/gl_Position.w+1.));}`;
const FI = COM + `in vec3 vP,vN;in vec4 vC,vL;in vec2 vU;in vec4 vM;` + FACE + `
void main(){if(vM.z<301.5&&(abs(vP.x)>24.02||abs(vP.z)>19.02))discard;vec3 V=normalize(uCam-vP),N=normalize(vN);vec4 m=floor(vM+.5);int k=int(m.x);vec3 c=face(k,vP,N,V,vC.rgb,vU,vC.a,m.y/63.75*vL.y,m.w/255.,vL);if(uDim.x>.002&&(m.z<301.5||vP.y<-1.3)){float l=dot(c,vec3(.3,.6,.1));c=mix(c,uDim.yzw*(l*1.3+.012),uDim.x*.8);}oC=fin(m.z>301.5?mix(c,fog(c,vP),.3):fog(c,vP),vP);}`;

// ---- 人：1人＝体の部品をその場でふる。aB＝部品の番号・色の番号
const VP = PRE + `in vec3 position,normal;in vec2 aB;in vec4 iA,iB,iC;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP,vN,vC;out vec2 vF;
vec3 hx(float v){return pow(vec3(floor(v/65536.),mod(floor(v/256.),256.),mod(v,256.))/255.,vec3(2.2));}
void rx(inout vec3 p,inout vec3 n,float a,vec3 o){float c=cos(a),s=sin(a);p-=o;p=vec3(p.x,p.y*c-p.z*s,p.y*s+p.z*c)+o;n=vec3(n.x,n.y*c-n.z*s,n.y*s+n.z*c);}
void rz(inout vec3 p,inout vec3 n,float a,vec3 o){float c=cos(a),s=sin(a);p-=o;p=vec3(p.x*c-p.y*s,p.x*s+p.y*c,p.z)+o;n=vec3(n.x*c-n.y*s,n.x*s+n.y*c,n.z);}
void main(){int b=int(aB.x+.5),q=int(aB.y+.5),it=int(iC.w+.5);vec3 p=position,n=normal;float ph=iB.x,w=iB.y,mo=iB.w,sd=p.x<0.?-1.:1.;bool hide=(b==8&&(it&1)==0)||(b==9&&(it&2)==0)||(b==10&&(it&4)==0)||(b==11&&(it&8)==0)||(b==12&&(it&16)==0)||(b==13&&(it&32)==0);
 float sw=sin(ph)*w;if(b==4||b==6){float a=sd*sw*.62;if(b==6)rx(p,n,max(0.,-sd*cos(ph))*w*.95,vec3(0.,.24,0.));rx(p,n,-a,vec3(0.,.47,0.));}
 if(b==2||b==3||b==9){float a=-sd*sw*.60;if(b==9||(b==3&&(it&2)!=0))a=-1.25;if(b==3&&(it&1)!=0&&(it&2)==0)a=-1.15;if(mo>1.5&&b<4)a=-2.6+.25*sin(ph*3.+sd);rx(p,n,a,vec3(0.,.80,0.));if(b<4)rz(p,n,sd*.10,vec3(sd*.11,.80,0.));}
 if(b==1&&(it&2)!=0)rx(p,n,.38,vec3(0.,.86,0.));p.y+=abs(cos(ph))*.022*w;float k=iB.z;p*=k;if((it&64)!=0){p.xz*=1.18;p.y*=.94;}if(hide)p=vec3(0.,-90.,0.);
 float c=cos(iA.w),s=sin(iA.w);p=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s)+iA.xyz;n=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);vP=p;vN=n;vF=vec2(float(q)+((it&128)!=0?32.:0.),position.y);
 float sk=fract(iC.y*.0137);vC=q==0?mix(vec3(.80,.52,.36),vec3(.62,.36,.22),sk*.6):q==1?hx(iC.x):q==2?hx(iC.y):q==3?hx(iC.z):q==4?vec3(.030,.030,.036):q==5?hx(iC.x)*.55:q==6?vec3(.02,.03,.05):vec3(.86,.88,.90);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FP = COM + `uniform sampler2D uLMt;uniform float uLamp;uniform vec4 uDim;uniform float uMap;in vec3 vP,vN,vC;in vec2 vF;
void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;vec4 l=textureLod(uLMt,vP.xz/vec2(48.,38.)+.5,0.);vec3 bl=l.rgb*l.rgb*4.*uLamp*(.5+.5*max(N.y,0.));float nv=clamp(dot(N,V),0.,1.);
 vec3 c=lit(vP,N,V,vC,.8,.03,bl,(.45+.55*l.a)*(.62+.38*N.y),.15);c+=vC*(uSky*.35+uKeyC*.10+vec3(.03))*pow(1.-nv,2.2);bool br=vF.x>24.;float pt=br?vF.x-32.:vF.x;if(pt>5.5&&pt<6.5)c+=vec3(.5,.8,1.)*(.35+uLamp*.8);if(br)c+=vC*vec3(.5,.36,.26)*(.35+.9*pow(1.-nv,2.));if(uDim.x>.002&&!br){float q=dot(c,vec3(.3,.6,.1));c=mix(c,mix(uDim.yzw*(q*2.+.02),c,.42),uDim.x);}oC=fin(fog(c,vP),vP);}`;

// ---- 地面・川・台の断面。aM.x: 30 地面 31 断面の土 32 川の水 33 護岸 34 水の断面
const VG = PRE + `in vec3 position;in vec4 aN,aC,aM;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix,uRM;out vec3 vP,vN;out vec4 vC,vR;out vec2 vU;out float vK;void main(){vP=position;vN=aN.xyz;vU=uv;vC=vec4(pow(aC.rgb,vec3(2.2)),aC.a);vK=aM.x;vR=uRM*vec4(position,1.);gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const FG = COM + `uniform sampler2D uG,uGM,uGQ,uLMt,uRef;uniform vec3 uGr;uniform vec4 uPet,uDim,uFocus;uniform float uLamp,uMap,uMir,uGK;in vec3 vP,vN;in vec4 vC,vR;in vec2 vU;in float vK;
vec3 refl(vec2 o,float l){vec2 r=vR.xy/vR.w+o;return textureLod(uRef,r,l).rgb;}
void main(){int k=int(vK+.5);vec3 V=normalize(uCam-vP),N=normalize(vN);vec2 g=vP.xz/vec2(48.,38.)+.5;vec4 l=texture(uLMt,g);vec3 bl=l.rgb*l.rgb*4.*uLamp,c;
 if(k==30){vec4 n=texture(uTex,vec3(vP.xz*.09,15.)),n2=texture(uTex,vec3(vP.zx*.47+.31,15.));vec3 alb=texture(uG,vU).rgb;vec4 m=texture(uGM,g);alb*=.80+.40*n2.b;alb*=.86+.28*n.r;alb=mix(alb,uGr*(.55+.9*n2.b),m.g*.82);
  float pe=uPet.a*smoothstep(1.02,1.22,m.b*.72+n2.a*.62);alb=mix(alb,uPet.rgb,pe*.85);float sn=uSnow*smoothstep(.40,.62,n.g*.35+n2.r*.25+(1.-m.r)*.42);alb=mix(alb,vec3(.82,.87,.95),sn);
  float pud=smoothstep(.52,.62,n.b*.5+n2.r*.5)*m.r,w=uWet*(.30+.70*m.r)*(1.-sn);alb*=1.-.42*w;if(uMap>.002){vec3 q=texture(uGQ,g).rgb;alb=mix(alb,q*.80,uMap);w*=1.-uMap;}
  float ro=mix(.92,.42,w);c=lit(vP,N,V,alb,ro,.03,bl,l.a,0.);
#ifndef LITE
  if(w*uMir>.01){float nv=clamp(V.y,0.,1.),j=ign(gl_FragCoord.xy)-.5,sp=mix(.020,.006,pud);vec2 o=(n2.ba-.5)*mix(.018,.006,pud);vec3 q=(refl(o+vec2(0.,(j-1.)*sp),mix(2.6,.8,pud))+refl(o+vec2(0.,(j+.0)*sp),mix(2.6,.8,pud))*1.2+refl(o+vec2(0.,(j+1.)*sp),mix(2.6,.8,pud)))/3.2;c=mix(c,q,w*uMir*(.12+.75*pow(1.-nv,2.2))*mix(.62,1.,pud));}
#endif
  if(uFocus.w>.001){float d=length(vP.xz-uFocus.xy),r=uFocus.z;c+=vec3(1.,.62,.40)*uFocus.w*(smoothstep(.10,.0,abs(d-r))*.9+.10*smoothstep(r,0.,d));}}
 else if(k==31){vec3 a=texture(uG,vU).rgb;float d=smoothstep(-3.1,-1.6,vP.y);c=lit(vP,N,V,a*(.55+.55*d),.9,.02,vec3(0.),.55+.45*d,0.);c+=a*uGc.rgb*uGc.a;}
 else if(k==33){vec4 n=texture(uTex,vec3(vU*vec2(.31,1.2),11.));c=lit(vP,N,V,vC.rgb*n.r*1.25,.8,.03,bl*.5,vC.a,0.);}
 else if(k==34){float d=clamp((vP.y+.42)/-.62,0.,1.);c=mix(vec3(.10,.42,.50),vec3(.03,.13,.20),d)*(uSky*1.1+uKeyC*.22)+vec3(.35,.6,.65)*smoothstep(.05,0.,d)*uSky;}
 else{float t=uTime;vec2 q=vP.xz;vec4 a=texture(uTex,vec3(q*vec2(.30,.14)+vec2(.013,-.045)*t,15.)),b=texture(uTex,vec3(q*vec2(.62,.34)+vec2(-.02,-.08)*t+.4,15.));vec2 d=(a.ba+b.gb-1.)*.5;N=normalize(vec3(d.x*.24,1.,d.y*.24));float nv=clamp(dot(N,V),0.,1.),F=.03+.97*pow(1.-nv,4.2);
  float ed=vU.x;vec3 body=mix(vec3(.030,.145,.170),vec3(.075,.235,.225),smoothstep(.25,.0,ed)+.25*a.r);vec3 R=reflect(-V,N),e=env(R,.05);
#ifndef LITE
  if(uMir>.01)e=mix(e,refl(d*vec2(.045,.09),.6),uMir);
#endif
  float sh=shadow(vP+vec3(0.,.05,0.));c=body*(uSky*.9+uKeyC*.30*sh*max(uKey.y,0.)+bl*.6);c=mix(c,e,clamp(F*1.35+.10,0.,1.));vec3 H=normalize(uKey+V);c+=uKeyC*sh*pow(max(dot(N,H),0.),420.)*3.5;float fo=smoothstep(.055,.0,ed-.03*b.r)*.35+smoothstep(.70,.80,a.g*.5+b.b*.5)*.07;c+=fo*(uSky*.7+uKeyC*.25*sh+bl*.5);
  float pe=uPet.a*smoothstep(.60,.72,texture(uTex,vec3(q*vec2(.55,.22)+vec2(0.,-.03)*t,15.)).g*.55+b.a*.35+(.18-ed)*.9);c=mix(c,uPet.rgb*(uSky+uKeyC*.35*sh+bl),pe*.8);if(uMap>.002)c=mix(c,vec3(.36,.62,.84)*(uSky*.8+uKeyC*.3),uMap*.9);}
 if(uDim.x>.002){float q=dot(c,vec3(.3,.6,.1));c=mix(c,uDim.yzw*(q*1.05+.010),uDim.x);}
 oC=fin(fog(c,vP),vP);}`.replace('uniform vec4 uPet,uDim,uFocus;', 'uniform vec4 uPet,uDim,uFocus,uGc;');

// ---- うしろ：模型をのせた机と、ぼけた壁
const VB = PRE + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vD;void main(){vec2 q=position.xy;vD=transpose(mat3(viewMatrix))*vec3(q.x/projectionMatrix[0][0]+projectionMatrix[2][0]/projectionMatrix[0][0],q.y/projectionMatrix[1][1]+projectionMatrix[2][1]/projectionMatrix[1][1],-1.);gl_Position=vec4(q,.99999,1.);}`;
const FB = COM + `uniform vec3 uB0,uB1,uB2,uB3;uniform vec4 uBS,uDim;in vec3 vD;
void main(){vec3 D=normalize(vD),c;float h=D.y;vec3 w=mix(uB1,uB0,smoothstep(-.10,.55,h));float t=(uBS.z-uCam.y)/min(D.y,-1e-4);if(D.y<-1e-4&&t<4000.){vec3 P=uCam+D*t;vec2 q=abs(P.xz)-uBS.xy;float d=length(max(q,0.))+min(max(q.x,q.y),0.),r=length(P.xz*vec2(.8,1.));vec3 a=mix(uB2,uB1,smoothstep(26.,120.,r));
 float s=1.-uBS.w*(.62*exp(-max(d,0.)*.42)+.38*exp(-max(d,0.)*2.6));vec2 q2=abs(P.xz+normalize(uKey.xz+1e-4)*(-2.9)*(length(uKey.xz)/max(uKey.y,.2)))-uBS.xy;float d2=length(max(q2,0.))+min(max(q2.x,q2.y),0.);s*=1.-.36*uBS.w*smoothstep(1.4,-.8,d2);c=a*s+uB3*exp(-max(d,0.)*.17)*(.6+.4*smoothstep(0.,2.,d));c=mix(c,w,smoothstep(150.,420.,t));}else c=w;
 if(uDim.x>.002)c=mix(c,uDim.yzw*(.55+1.1*smoothstep(-.9,-.25,h)),min(uDim.x*1.1,1.));if(uOut<.5)oC=vec4(c,.75*min(uDof.y,1.));else oC=vec4(tone(c)+(ign(gl_FragCoord.xy)-.5)/180.,1.);}`;

// ---- 板：0 いつも正面 1 たての柱（下が基準） 2 地面にねかせる（6＝台の外でも切らない） 3 画面の画素で大きさを決める（名札） 4 正面・下が基準
const VX = PRE + `in vec3 position;in vec4 iP,iS,iC,iU;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uPx;out vec2 vU,vQ;out vec4 vC;out float vA;
void main(){float m=floor(iS.z+.5),c=cos(iP.w),s=sin(iP.w);vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),u=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);vec2 q=position.xy;vU=mix(iU.xy,iU.zw,vec2(q.x+.5,q.y+.5));vQ=vec2(0.);vC=iC;vA=iS.w;
 if(m==5.){gl_Position=vec4((iP.xy+q*iS.xy)*uPx.xy,0.,1.);return;}
 if(m==3.){vec4 p=projectionMatrix*viewMatrix*vec4(iP.xyz,1.);p.xy+=vec2(q.x*iS.x+iP.w,q.y*iS.y)*uPx.xy*p.w;p.z=-p.w*.98;gl_Position=p;return;}
 if(m==2.||m==6.){vec2 a=vec2(q.x*iS.x,-q.y*iS.y),w=vec2(iP.x+a.x*c+a.y*s,iP.z-a.x*s+a.y*c);if(m==2.)vQ=w;gl_Position=projectionMatrix*viewMatrix*vec4(w.x,iP.y,w.y,1.);return;}
 if(m==1.){r=normalize(vec3(r.x,0.,r.z));u=vec3(0.,1.,0.);q.y+=.5;c=1.;s=0.;}if(m==4.)q.y+=.5;q*=iS.xy;q=vec2(q.x*c-q.y*s,q.x*s+q.y*c);gl_Position=projectionMatrix*viewMatrix*vec4(iP.xyz+r*q.x+u*q.y,1.);}`;
const FX = COM + `uniform sampler2D uAt;in vec2 vU,vQ;in vec4 vC;in float vA;void main(){vec4 t=texture(uAt,vU);float a=t.a*vC.a;if(a<.003||abs(vQ.x)>24.||abs(vQ.y)>19.)discard;vec3 c=t.rgb*vC.rgb;if(uOut>1.5){oC=vec4(c>vec3(0.)?pow(c,vec3(.4545)):vec3(0.),1.)*a;}else if(uOut<.5)oC=vec4(c*a,a*(1.-vA));else oC=vec4(tone(c)*a,a*(1.-vA));}`.replace('c>vec3(0.)?pow(c,vec3(.4545)):vec3(0.)', 'pow(max(c,vec3(0.)),vec3(.4545))');

// ---- 糸：5本の束をよった縄（金3・あなたの店のプラム2）。aQ＝長さ・横の位置・種類・こさ
const VY = PRE + `in vec3 position;in vec4 aQ;uniform mat4 viewMatrix,projectionMatrix;out vec4 vQ;void main(){vQ=aQ;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const FY = COM + `uniform float uYB;in vec4 vQ;
void main(){float s=vQ.x,v=vQ.y,fw=fwidth(v);vec3 c=vec3(0.);float a=0.;
 if(vQ.z<.5){float r=v/.30,ph=s*2.3-uTime*.7,hb=-9.;if(abs(r)<1.12){for(int i=0;i<5;i++){float an=ph+float(i)*1.25664,y=sin(an)*.60,z=cos(an),d=(r-y)/.44;if(abs(d)<1.){float nz=sqrt(1.-d*d),h=z*.55+nz*.44;if(h>hb){hb=h;bool pl=i==1||i==3;vec3 b=pl?vec3(.60,.09,.44):vec3(1.,.58,.17);float hr=.76+.24*sin(d*15.+float(i)*2.1+sin(s*4.+float(i))*.8),df=.34+.66*clamp(d*.40+nz*.80,0.,1.),sp=pow(clamp(d*.38+nz*.925,0.,1.),16.),oc=smoothstep(-.9,.65,h);c=b*hr*df*(.30+.95*oc)+(pl?vec3(1.,.55,.86):vec3(1.,.92,.68))*sp*.75*oc;}}}
   if(hb>-8.)a=1.-smoothstep(1.02-fw*5.,1.02,abs(r));c*=a;}
  float pu=pow(.5+.5*cos(s*.75-uTime*2.6),16.);c+=vec3(1.,.72,.36)*pu*1.3*a;c+=vec3(1.,.50,.26)*(exp(-v*v*9.)-.0002)*(.26+.75*pu)*smoothstep(1.,.8,abs(v));}
 else{float w=.17;a=1.-smoothstep(w-fw*1.5,w+fw*.5,abs(v));float pu=pow(.5+.5*cos(s*2.4+uTime*5.),8.);c=vec3(1.,.70,.32)*a*(1.+pu*.9)+vec3(1.,.48,.26)*exp(-v*v*10.)*.20*smoothstep(1.,.7,abs(v))*(1.+pu);a*=.9;}
 c*=uYB;if(uOut<.5)oC=vec4(c*vQ.w,a*vQ.w);else oC=vec4(max(tone(c)-tone(vec3(0.))*(1.-a),0.)*vQ.w,a*vQ.w);}`;

// ---- 影を作る絵
const VD = PRE + `in vec3 position;in vec4 aN,aM;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;` + LOT + `void main(){vec4 L;vec3 p=place(position,normalize(aN.xyz),int(aM.x+.5),uv,aM.z,aN.w,aM.w,L);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FD = PRE + `out vec4 oC;void main(){oC=vec4(1.);}`;

// ---- 仕上げ：uM.x 0=ちぢめる 1=広げて重ねる 2=まとめ
const VF = PRE + `in vec3 position;out vec2 vU;void main(){vU=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}`;
const FF = COM + `uniform sampler2D uA,uB,uC;uniform vec4 uM,uPS;in vec2 vU;
vec4 s4(sampler2D t,vec2 d){return texture(t,vU+d*uPS.xy);}
void main(){int m=int(uM.x+.5);
 if(m==0){vec4 a=s4(uA,vec2(0.))*.125+(s4(uA,vec2(-1.,-1.))+s4(uA,vec2(1.,-1.))+s4(uA,vec2(-1.,1.))+s4(uA,vec2(1.,1.)))*.125+(s4(uA,vec2(-2.,0.))+s4(uA,vec2(2.,0.))+s4(uA,vec2(0.,-2.))+s4(uA,vec2(0.,2.)))*.0625+(s4(uA,vec2(-2.,-2.))+s4(uA,vec2(2.,-2.))+s4(uA,vec2(-2.,2.))+s4(uA,vec2(2.,2.)))*.03125;oC=uM.y>.5?vec4(min(a.rgb,vec3(uM.z)),a.a):a;return;}
 if(m==1){vec4 b=(s4(uB,vec2(0.))*4.+(s4(uB,vec2(-1.,0.))+s4(uB,vec2(1.,0.))+s4(uB,vec2(0.,-1.))+s4(uB,vec2(0.,1.)))*2.+s4(uB,vec2(-1.,-1.))+s4(uB,vec2(1.,-1.))+s4(uB,vec2(-1.,1.))+s4(uB,vec2(1.,1.)))/16.;oC=mix(texture(uA,vU),b,uM.y);return;}
 vec4 a=texture(uA,vU);vec3 c=a.rgb;float k=a.a*uM.y;if(k>.01){vec2 e=uPS.zw*k*3.4;vec3 b=c;float w=1.;for(int i=0;i<10;i++){float t=float(i)*2.39996+ign(gl_FragCoord.xy)*6.28,r=sqrt((float(i)+.5)/10.);vec4 q=texture(uA,vU+vec2(cos(t),sin(t))*r*e);float z=.12+q.a*uM.y;b+=q.rgb*z;w+=z;}c=mix(c,mix(b/w,texture(uB,vU).rgb,k*.55),smoothstep(0.,.35,k));}
 c=mix(c,texture(uC,vU).rgb,uM.z);vec2 v=(vU-.5)*vec2(1.,.92);c*=1.-uM.w*smoothstep(.30,.95,dot(v,v)*2.);oC=vec4(tone(c)+(ign(gl_FragCoord.xy+3.)-.5)/220.,1.);}`;

export function materials(U, lite) {
  const raw = (vertexShader, fragmentShader, o = {}, un = U) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader, fragmentShader, uniforms: un, toneMapped: false, fog: false, lights: false, ...o, defines: { ...(lite ? { LITE: 1 } : {}), ...(o.defines || {}) } });
  // 奥の「ぼけの量」を壊さないように、重ねる物は色だけ足す
  const add = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, depthWrite: false };
  const px = U.uPx = { value: new THREE.Vector4(.002, .002, 0, 0) };
  const post = { ...U, uA: { value: null }, uB: { value: null }, uC: { value: null }, uM: { value: new THREE.Vector4() }, uPS: { value: new THREE.Vector4() } };
  return {
    world: raw(VW, FW), inst: raw(VI, FI), people: raw(VP, FP, { side: THREE.DoubleSide }), ground: raw(VG, FG), back: raw(VB, FB, { depthWrite: false, depthTest: true, depthFunc: THREE.LessEqualDepth }),
    fx: raw(VX, FX, { ...add, side: THREE.DoubleSide }, { ...U, uAt: U.uFx, uPx: px }), top: raw(VX, FX, { ...add, side: THREE.DoubleSide, depthTest: false }, { ...U, uAt: U.uFx, uPx: px, uOut: { value: 2 } }), name: raw(VX, FX, { ...add, side: THREE.DoubleSide, depthTest: false }, { ...U, uAt: U.uName, uPx: px, uOut: { value: 2 } }),
    yarn: raw(VY, FY, { ...add, side: THREE.DoubleSide }), dWorld: raw(VD, FD, { side: THREE.DoubleSide, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.4, polygonOffsetUnits: 3 }), post: raw(VF, FF, { depthTest: false, depthWrite: false }, post),
  };
}
