// 塾の街：シェーダー（全部で9種類）
//  1 建物・木・塾  2 地面と川  3 車・電車・看板  4 人  5 うしろの夜空と遠くの地面  6 にじみ・記号・名札  7 影を作る絵  8 仕上げ（にじみ・ぼけ・色）  9 窓の灯り（子ども／卒業した子）
import { THREE } from './town3d-geo.js';
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), V4 = (x = 0, y = 0, z = 0, w = 0) => new THREE.Vector4(x, y, z, w), u = value => ({ value });
export const uniforms = () => ({
  uTime: u(0), uCam: u(V3()), uFwd: u(V4(0, 0, -1, 60)), uTex: u(null), uSign: u(null), uName: u(null), uPhone: u(null), uFx: u(null), uG: u(null), uGM: u(null), uGQ: u(null), uLMt: u(null), uLot: u(null), uSh: u(null), uRef: u(null), uGK: u(1),
  uKey: u(V3(0, 1, 0)), uKeyC: u(V3()), uSky: u(V3()), uGnd: u(V3()), uSM: u(new THREE.Matrix4()), uSR: u(V4(.0008, .05, 1, 1)), uE0: u(V3(.5, .7, 1)), uE1: u(V3(.9, .95, 1)),
  uLit: u(V4(0, 0, 0, 0)), uWin: u(1), uLamp: u(0), uSgnE: u(0), uTE: u(0), uLeaf: u(Array.from({ length: 6 }, () => V4(.2, .4, .1, 1))), uGr: u(V3(.3, .4, .1)), uFld: u(V4(.3, .4, .1, 0)), uPet: u(V4(1, .7, .8, 0)), uSnow: u(0), uWet: u(0),
  uFog: u(V4(.7, .8, .9, .004)), uExp: u(1), uOut: u(1), uGrade: u(V4(0, 0, 0, 1)), uMap: u(0), uDim: u(V4(0, .1, .14, .26)), uCl: u(V4(0, 0, .25, 0)), uRM: u(new THREE.Matrix4()), uMir: u(0), uDof: u(V4(60, .5, 0, 0)), uWind: u(1), uFocus: u(V4(0, 0, 0, 0)),
  uB0: u(V3()), uB1: u(V3()), uB2: u(V3()), uB3: u(V3()), uBS: u(V4(0, 1, .5, .001)), uHs: u(V4(0, 1, .001, 0)), uFar: u(V4(1, 0, 1, 0)), uFrom: u(V3()), uQ: u(0),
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

// ---- 建物・木・塾。敷地ごとの出し入れ（uLot）と季節の葉
export const LOT0 = 234, NS = 22;   // 店の番号の始まりと、店の数（自分＋21軒）
const LOT = `uniform sampler2D uLot;uniform vec4 uLeaf[6];uniform float uTime,uWind;
vec3 place(vec3 p,vec3 n,int k,vec2 uv,float id,float od,float rd,out vec4 L){L=texelFetch(uLot,ivec2(int(id+.5),0),0);float g=L.x;
 if(k==20){vec4 f=uLeaf[int(uv.y+.5)];p-=n*uv.x*(1.-f.a);float w=uTime*1.3+position.x*.7+position.z*.9;p.xz+=vec2(sin(w),cos(w*.83))*.014*uWind*smoothstep(.4,1.8,p.y);}
 if(k==35)p.y=uv.y-(uv.y-p.y)*L.z*L.z*(3.-2.*L.z);
 if(id>${LOT0 - .5}){float q=clamp(g*1.55-abs(od)*.55,0.,1.),e=1.-pow(1.-q,3.),b=e+sin(q*3.1416)*.10*(1.-q);if(q<=0.)p=vec3(0.,-60.,0.);else if(od>0.)p.y+=(1.-b)*(3.+4.*od);else p.y*=max(b,.001);}
 else if(id>.5&&g<.999){if(g<.01)p=vec3(0.,-60.,0.);else p.y=min(p.y,p.y*g);}return p;}\n`;
const VW = PRE + `in vec3 position;in vec4 aN,aC,aM;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP,vN;out vec4 vC,vL;out vec2 vU;out vec4 vM;` + LOT + `
void main(){int k=int(aM.x+.5);vec3 n=normalize(aN.xyz);vec4 L;vec3 p=place(position,n,k,uv,aM.z,aN.w,aM.w,L);vP=p;vN=n;vU=uv;vC=vec4(pow(aC.rgb,vec3(2.2)),aC.a);if(k==20)vC.rgb=uLeaf[int(uv.y+.5)].rgb*(.80+.40*aC.r);vL=L;vM=aM;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FACE = `uniform sampler2D uSign,uName,uLMt,uPhone;uniform vec4 uLit,uFld,uDim;uniform float uWin,uLamp,uSgnE,uTE,uMap,uQ;
const float SC[16]=float[16](.35,.25,.25,.25,.25,.25,.25,.25,.25,.62,.52,.32,.62,.52,.71,.2);
vec3 lamp(vec3 P,vec3 N){vec4 l=textureLod(uLMt,(P.xz+N.xz*.34)/vec2(48.,38.)+.5,0.);vec2 q=abs(P.xz)-vec2(24.,19.);float h=max(P.y-.75,0.);return l.rgb*l.rgb*4.*uLamp*exp(-h*1.05)*(.62+.38*abs(N.y))*smoothstep(.9,0.,max(q.x,q.y));}
// 面の種類ごとの色。返り値＝でき上がりの色
vec3 face(int k,vec3 P,vec3 N,vec3 V,vec3 col,vec2 U,float ao,float e,float rd,vec4 L){
 vec3 alb=col,em=vec3(0.);float ro=.86,f=.035,wr=0.,cl=L.z;bool cn=false;
 if(k<16){vec4 t=texture(uTex,vec3(U*SC[k]+(k<9?vec2(floor(rd*3.99),floor(rd*15.9))*.25:vec2(rd*7.)),float(k)));alb*=t.r*1.25;
  if(k>0&&k<9){vec2 c=floor(U);float px=max(fwidth(U.x),fwidth(U.y)),h=h21(c+rd*91.7+float(k)*3.1),h2=fract(h*17.3+rd),on=k==6?uLit.w:k==1?uLit.x:(k==2||k==7||k==8)?uLit.y:uLit.z;on*=k==5?.8:1.;float g=t.g,z=mix(step(h,on),on,smoothstep(.45,1.3,px))*(1.-cl);
   vec3 gc=mix(vec3(.030,.042,.055),vec3(.46,.44,.40),t.b*.85);alb=mix(alb,gc,g);ro=mix(ro,.10,g*(1.-t.b*.55));f=mix(f,k==5?.14:.075,g*(1.-t.b*.5));
   vec3 w=k==3||k==4||k==5?mix(vec3(.92,.97,1.),vec3(1.,.84,.58),step(.72,h2)):k==6?mix(vec3(1.,.93,.80),vec3(.90,.98,1.),step(.6,h2)):mix(vec3(1.,.66,.32),mix(vec3(1.,.84,.60),vec3(.74,.86,1.),step(.86,h2)),step(.45,h2));em=w*t.a*z*uWin*(k==6?2.1:.55+.9*h2)*(1.-t.b*.35)*g;}
  else if(k==14){ro=.16;f=.09*t.g+.02;}else if(k==9)ro=.62,f=.045;else if(k==10)ro=.52,f=.05;}
 else if(k==20){vec4 q=texture(uTex,vec3(P.xz*.72+P.y*vec2(.61,-.83),15.));alb*=.52+.40*q.g+.62*smoothstep(.30,.70,q.b);N=normalize(N+(q.bga-.5)*vec3(1.3,.9,1.3));wr=.45;ro=.9;}
 else if(k==21){alb=texture(uSign,U).rgb*(1.-cl*.6);em=alb*e*uSgnE*(1.-cl);alb*=1.-.86*uQ;em*=1.-.55*uQ;ro=.5;}
 else if(k==24){vec3 q=texture(uName,U).rgb;alb=mix(q*(.30+.42*q),vec3(.42),cl*.8)*(1.-.62*uQ);em=q*e*uSgnE*.85*(1.-cl);ro=.45;}
 else if(k==22){bool sg=vM.z>301.5;em=col*(e*uLamp*1.6+(sg?.32:0.))*(1.-cl);alb=col*(sg?.44:.8);ro=sg?.55:.4;}
 else if(k==25){alb=mix(col,vec3(.36,.35,.37),cl);ro=mix(.17,.7,cl);f=.06;wr=.38;float nv=clamp(dot(N,V),0.,1.);em=col*(uTE*(.42+.62*nv)*(1.-cl)*min(e,1.)+.02);cn=true;}
 else if(k==27){vec3 R=reflect(-V,N),H=normalize(uKey+V);float b=smoothstep(.10,.34,R.y)*.45+smoothstep(.58,.80,R.y)*.95-smoothstep(-.05,-.5,R.y)*.22;col=mix(col,vec3(.30),cl*.8);em=col*(env(R,.2)*(.62+b)+uKeyC*(pow(max(dot(N,H),0.),70.)*1.5+.05)*(1.-cl*.7)+uTE*(.34+.5*max(R.y,0.))*(1.-cl));alb=col*.20;ro=.38;f=.04;}
 else if(k==28){em=col*e*(.30+1.05*uLamp)*(1.-cl);alb=col*mix(.62,.34,cl);ro=.72;}
 else if(k==35){float s=fract(P.y*17.);alb=vec3(.60,.59,.61)*(.70+.42*smoothstep(.1,.5,s)*smoothstep(1.,.8,s));ro=.5;}
 else if(k==29){float a=abs(U.y),z=fract(U.x/3.4)-.5,sd=mod(floor(U.x/3.4),2.)<1.?1.:-1.;vec2 q=vec2(z*3.4,(U.y-sd*.8)*e);float g=exp(-dot(q,q)*1.7);alb=mix(vec3(.080,.086,.104),vec3(.26),smoothstep(.90,.93,a)*.45)*(.86+.28*texture(uTex,vec3(P.xz*.09,15.)).r);em=alb*vec3(1.,.74,.46)*g*3.6*uLamp;ro=.6;}
 else if(k==36){float nv=clamp(dot(N,V),0.,1.);em=col*e*(.42+1.9*pow(nv,5.)+.55*pow(1.-nv,2.5))*(.25+uLamp)*(1.-cl);alb=mix(col*.5,vec3(.30,.32,.36),cl);ro=.12;f=.08;}
 else if(k==37){em=texture(uPhone,U).rgb*1.16;alb=vec3(.01);ro=.12;f=.03;}
 else if(k==26){alb=vec3(.05,.19,.24);ro=.08;f=.10;N=normalize(N+vec3(sin(P.x*9.+uTime*1.1),0.,cos(P.z*8.+uTime*.9))*.035);}
 else if(k==23){float n=texture(uTex,vec3(P.xz*vec2(.9,.3),15.)).b;alb=mix(col,uFld.rgb,uFld.a)*(.72+.5*n);}
 if(k!=22&&k!=14){float s=uSnow*smoothstep(.45,.72,N.y+(texture(uTex,vec3(P.xz*.33,15.)).g-.5)*.5)*(k==25?.5:k==29?.30:1.);alb=mix(alb,vec3(.84,.89,.96),s);ro=mix(ro,.8,s);em*=1.-s*.8;}
 bool cli=vM.z>${LOT0 - .5};if(uMap>.002&&!cli){vec3 q=k==20?vec3(.050,.17,.17):k==22||k==21?vec3(.20,.26,.42):vec3(.105,.145,.285);alb=mix(alb,q*1.5,uMap*.92);f*=1.-.7*uMap;em*=1.-uMap;}
 vec3 bl=lamp(P,N),c=lit(P,N,V,alb,ro,f,bl,ao,wr);if(k==20)c+=alb*uKeyC*max(dot(-N,uKey),0.)*.10*ao;c+=em;c+=L.w*vec3(1.,.60,.42)*(.10+.9*pow(1.-clamp(dot(N,V),0.,1.),2.));
 float dq=uDim.x*(cli?smoothstep(.95,.35,L.y):1.);if(dq>.002){float l=dot(c,vec3(.3,.6,.1));c=mix(c,uDim.yzw*(l*1.15+.012),dq);}return c;}\n`;
const FW = COM + `in vec3 vP,vN;in vec4 vC,vL;in vec2 vU;in vec4 vM;` + FACE + `
void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);vec4 m=floor(vM+.5);oC=fin(fog(face(int(m.x),vP,N,V,vC.rgb,vU,vC.a,m.y/63.75*vL.y,m.w/255.,vL),vP),vP);}`;

// ---- 車・電車・自転車・看板など：同じ面の描き方で、置き場所だけ別
const VI = PRE + `in vec3 position;in vec4 aN,aC,aM;in vec2 uv;in vec4 iA,iB;uniform float uTime;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP,vN;out vec4 vC,vL;out vec2 vU;out vec4 vM;
vec3 hx(float v){return pow(vec3(floor(v/65536.),mod(floor(v/256.),256.),mod(v,256.))/255.,vec3(2.2));}
void main(){float c=cos(iA.w),s=sin(iA.w),cp=cos(iB.x),sp=sin(iB.x);vec3 p=position,n=normalize(aN.xyz);
 p*=iB.y;p=vec3(p.x,p.y*cp+p.z*sp,p.z*cp-p.y*sp);n=vec3(n.x,n.y*cp+n.z*sp,n.z*cp-n.y*sp);p=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s)+iA.xyz;n=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);
 vP=p;vN=n;vU=uv;vC=vec4(pow(aC.rgb,vec3(2.2)),aC.a);if(aM.w>250.)vC.rgb*=hx(iB.z);else if(aM.z>1.5&&aM.x>24.5)vC.rgb*=mix(vec3(.70,.76,.92),vec3(1.),smoothstep(.62,.98,iB.w));float mw=iB.w>2.5?1.:iB.w;vL=vec4(1.,aM.z>1.5?mw:1.,aM.z>1.5?1.-smoothstep(0.,.5,mw):0.,0.);vM=vec4(aM.xy,aM.z>1.5?302.:301.,floor(fract(iB.z*.137)*255.));gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);if(iB.w>2.5)gl_Position.z=gl_Position.w*(-.999+.02*(gl_Position.z/gl_Position.w+1.));}`;
const FI = COM + `in vec3 vP,vN;in vec4 vC,vL;in vec2 vU;in vec4 vM;` + FACE + `
void main(){if(vM.z<301.5&&(abs(vP.x)>46.||abs(vP.z)>42.))discard;vec3 V=normalize(uCam-vP),N=normalize(vN);vec4 m=floor(vM+.5);int k=int(m.x);vec3 c=face(k,vP,N,V,vC.rgb,vU,vC.a,m.y/63.75*vL.y,m.w/255.,vL);if(uDim.x>.002&&m.z<301.5){float l=dot(c,vec3(.3,.6,.1));c=mix(c,uDim.yzw*(l*1.3+.012),uDim.x*.8);}oC=fin(m.z>301.5?mix(c,fog(c,vP),.3):fog(c,vP),vP);}`;

// ---- 人：1人＝体の部品をその場でふる。aB＝部品の番号・色の番号
const VP = PRE + `in vec3 position,normal;in vec2 aB;in vec4 iA,iB,iC;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP,vN,vC;out vec2 vF;
vec3 hx(float v){return pow(vec3(floor(v/65536.),mod(floor(v/256.),256.),mod(v,256.))/255.,vec3(2.2));}
void rx(inout vec3 p,inout vec3 n,float a,vec3 o){float c=cos(a),s=sin(a);p-=o;p=vec3(p.x,p.y*c-p.z*s,p.y*s+p.z*c)+o;n=vec3(n.x,n.y*c-n.z*s,n.y*s+n.z*c);}
void rz(inout vec3 p,inout vec3 n,float a,vec3 o){float c=cos(a),s=sin(a);p-=o;p=vec3(p.x*c-p.y*s,p.x*s+p.y*c,p.z)+o;n=vec3(n.x*c-n.y*s,n.x*s+n.y*c,n.z);}
void main(){int b=int(aB.x+.5),q=int(aB.y+.5),it=int(iC.w+.5);vec3 p=position,n=normal;float ph=iB.x,w=iB.y,mo=iB.w,sd=p.x<0.?-1.:1.;bool hide=(b==8&&(it&1)==0)||(b==9&&(it&2)==0)||(b==10&&(it&4)==0)||(b==11&&(it&8)==0)||(b==12&&(it&16)==0)||(b==13&&(it&32)==0);
 bool rd=mo>2.5;float sw=sin(ph)*w;if(rd&&(b==4||b==6)){float q=ph+(sd>0.?3.1416:0.);if(b==6)rx(p,n,1.48+.34*sin(q+.5),vec3(0.,.24,0.));rx(p,n,-1.-.26*sin(q),vec3(0.,.47,0.));}else if(b==4||b==6){float a=sd*sw*.62;if(b==6)rx(p,n,max(0.,-sd*cos(ph))*w*.95,vec3(0.,.24,0.));rx(p,n,-a,vec3(0.,.47,0.));}
 if(b==2||b==3||b==9){float a=-sd*sw*.60;if(b==9||(b==3&&(it&2)!=0))a=-1.25;if(b==3&&(it&1)!=0&&(it&2)==0)a=-1.15;if(mo>1.5&&b<4)a=rd?-1.01:-2.6+.25*sin(ph*3.+sd);rx(p,n,a,vec3(0.,.80,0.));if(b<4&&!rd)rz(p,n,sd*.10,vec3(sd*.11,.80,0.));}if(rd&&(b<4||b==11))rx(p,n,.22,vec3(0.,.47,0.));if(rd)p.z-=.13;
 if(b==1&&(it&2)!=0)rx(p,n,.38,vec3(0.,.86,0.));if(!rd)p.y+=abs(cos(ph))*.022*w;float k=iB.z;p*=k;if((it&64)!=0){p.xz*=1.18;p.y*=.94;}if(hide)p=vec3(0.,-90.,0.);
 float c=cos(iA.w),s=sin(iA.w);p=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s)+iA.xyz;n=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);vP=p;vN=n;vF=vec2(float(q)+((it&128)!=0?32.:0.),position.y);
 float sk=fract(iC.y*.0137);vC=q==0?mix(vec3(.80,.52,.36),vec3(.62,.36,.22),sk*.6):q==1?hx(iC.x):q==2?hx(iC.y):q==3?hx(iC.z):q==4?vec3(.030,.030,.036):q==5?hx(iC.x)*.55:q==6?vec3(.02,.03,.05):vec3(.86,.88,.90);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FP = COM + `uniform sampler2D uLMt;uniform float uLamp;uniform vec4 uDim;uniform float uMap;in vec3 vP,vN,vC;in vec2 vF;
void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;vec4 l=textureLod(uLMt,vP.xz/vec2(48.,38.)+.5,0.);vec3 bl=l.rgb*l.rgb*4.*uLamp*(.5+.5*max(N.y,0.));float nv=clamp(dot(N,V),0.,1.);
 vec3 c=lit(vP,N,V,vC,.8,.03,bl,(.45+.55*l.a)*(.62+.38*N.y),.15);c+=vC*(uSky*.35+uKeyC*.10+vec3(.03))*pow(1.-nv,2.2);bool br=vF.x>24.;float pt=br?vF.x-32.:vF.x;if(pt>5.5&&pt<6.5)c+=vec3(.5,.8,1.)*(.35+uLamp*.8);if(br)c+=vC*vec3(.5,.36,.26)*(.35+.9*pow(1.-nv,2.));if(uDim.x>.002&&!br){float q=dot(c,vec3(.3,.6,.1));c=mix(c,mix(uDim.yzw*(q*2.+.02),c,.42),uDim.x);}oC=fin(fog(c,vP),vP);}`;

// ---- 地面と川。aM.x: 30 地面 32 川の水 33 護岸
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
  if(uFocus.w>.001){float d=length(vP.xz-uFocus.xy),r=uFocus.z;c+=vec3(1.,.70,.30)*uFocus.w*(smoothstep(.10,.0,abs(d-r))*.9+.10*smoothstep(r,0.,d));}}
 else if(k==33){vec4 n=texture(uTex,vec3(vU*vec2(.31,1.2),11.));c=lit(vP,N,V,vC.rgb*n.r*1.25,.8,.03,bl*.5,vC.a,0.);}
 else{float t=uTime;vec2 q=vP.xz;vec4 a=texture(uTex,vec3(q*vec2(.30,.14)+vec2(.013,-.045)*t,15.)),b=texture(uTex,vec3(q*vec2(.62,.34)+vec2(-.02,-.08)*t+.4,15.));vec2 d=(a.ba+b.gb-1.)*.5;N=normalize(vec3(d.x*.24,1.,d.y*.24));float nv=clamp(dot(N,V),0.,1.),F=.03+.97*pow(1.-nv,4.2);
  float ed=vU.x;vec3 body=mix(vec3(.030,.145,.170),vec3(.075,.235,.225),smoothstep(.25,.0,ed)+.25*a.r);vec3 R=reflect(-V,N),e=env(R,.05);
#ifndef LITE
  if(uMir>.01)e=mix(e,refl(d*vec2(.045,.09),.6),uMir);
#endif
  float sh=shadow(vP+vec3(0.,.05,0.));c=body*(uSky*.9+uKeyC*.30*sh*max(uKey.y,0.)+bl*.6);c=mix(c,e,clamp(F*1.35+.10,0.,1.));vec3 H=normalize(uKey+V);c+=uKeyC*sh*pow(max(dot(N,H),0.),420.)*3.5;float fo=smoothstep(.055,.0,ed-.03*b.r)*.35+smoothstep(.70,.80,a.g*.5+b.b*.5)*.07;c+=fo*(uSky*.7+uKeyC*.25*sh+bl*.5);
  float pe=uPet.a*smoothstep(.60,.72,texture(uTex,vec3(q*vec2(.55,.22)+vec2(0.,-.03)*t,15.)).g*.55+b.a*.35+(.18-ed)*.9);c=mix(c,uPet.rgb*(uSky+uKeyC*.35*sh+bl),pe*.8);if(uMap>.002)c=mix(c,vec3(.06,.20,.42)*(uSky*.9+uKeyC*.3),uMap*.9);}
 if(uDim.x>.002){float q=dot(c,vec3(.3,.6,.1));c=mix(c,uDim.yzw*(q*1.05+.010),uDim.x);}
 oC=fin(fog(c,vP),vP);}`;

// ---- うしろ：夜空（星・細い月・山かげ）と、街のずっと外の地面。uB0 天頂 uB1 地平 uB3 地平の明かり。uBS＝(遠くの明かり, 星, 月の向き, 1画素の角度)
const VB = PRE + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vD;void main(){vec2 q=position.xy;vD=transpose(mat3(viewMatrix))*vec3(q.x/projectionMatrix[0][0]+projectionMatrix[2][0]/projectionMatrix[0][0],q.y/projectionMatrix[1][1]+projectionMatrix[2][1]/projectionMatrix[1][1],-1.);gl_Position=vec4(q,.99999,1.);}`;
const FB = COM + `uniform vec3 uB0,uB1,uB2,uB3;uniform vec4 uBS,uDim;in vec3 vD;
float n21(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1.,0.)),f.x),mix(h21(i+vec2(0.,1.)),h21(i+vec2(1.,1.)),f.x),f.y);}
void main(){vec3 D=normalize(vD),c;float h=D.y,az=atan(D.x,-D.z),pa=max(uBS.w,.0004);vec3 hz=uB1+uB3;
 float m1=.010+.040*n21(vec2(az*2.3+4.,1.5))+.013*n21(vec2(az*7.+1.,2.5))+.004*n21(vec2(az*31.,8.5)),m2=.003+.022*n21(vec2(az*4.1+9.,5.5))+.010*n21(vec2(az*13.+3.,7.5))+.004*n21(vec2(az*47.,3.5));
 if(h>=0.){c=mix(uB1,uB0,pow(clamp(h*1.75,0.,1.),.62))+uB3*exp(-h*11.);
  // 雲：うすく、街の明かりを下から受ける
  float cl=n21(vec2(az*3.+uTime*.004,h*16.))*.6+n21(vec2(az*7.-uTime*.006,h*34.+3.))*.4;c+=(uB1*.55+uB3*.5)*smoothstep(.52,.90,cl)*smoothstep(.02,.10,h)*smoothstep(.55,.16,h);
  if(uBS.y>.01){float mw=dot(D,vec3(.5636,.3074,.7667))+.10*n21(vec2(az*5.,h*9.))-.05;c+=vec3(.38,.46,.72)*uBS.y*exp(-mw*mw*90.)*(.25+.95*n21(vec2(az*21.+3.,h*26.)))*.050*smoothstep(.02,.16,h);for(int i=0;i<2;i++){float g=i==0?34.:66.;vec2 q=vec2(az*g,h*g*1.06),id=floor(q),f=fract(q)-.5;float r=h21(id+11.+float(i)*37.);if(r>(i==0?.46:.34)){vec2 o=(vec2(h21(id+3.),h21(id+5.7))-.5)*.76;float d=length((f-o)/vec2(g,g*1.06)),b=pow(fract(r*7.31),3.5)*(i==0?1.:.25),s=pa*(.70+1.05*b);c+=mix(vec3(.72,.84,1.),vec3(1.,.90,.74),step(.8,fract(r*31.)))*uBS.y*(.16+2.1*b)*smoothstep(s*1.8,s*.35,d)*smoothstep(m1,m1+.10,h)*(1.-.75*smoothstep(.50,.8,cl))*(.80+.20*sin(uTime*(1.2+r*2.6)+r*61.));}}
   vec3 md=normalize(vec3(sin(uBS.z)*.9908,.135,-cos(uBS.z)*.9908)),rx=normalize(cross(md,vec3(0.,1.,0.))),uy=cross(rx,md);vec2 q=vec2(dot(D,rx),dot(D,uy));float dm=length(q),R=.0170,e=pa*.9;if(dot(D,md)>0.){float dk=smoothstep(R-e,R+e,length(q-vec2(-.0072,.0050))),li=smoothstep(R+e,R-e,dm);c+=vec3(1.,.94,.78)*uBS.y*(li*(dk*1.9+.035)+.055*exp(-dm*22.)+.10*exp(-dm*75.));}}
  c=mix(c,mix(uB1*.46+uB0*.2,hz,.20),smoothstep(m1+pa,m1-pa,h));c=mix(c,mix(uB1*.28,hz,.13),smoothstep(m2+pa,m2-pa,h));}
 else{float t=-uCam.y/min(h,-1e-4);vec3 P=uCam+D*t;float w=smoothstep(900.,60.,t);c=vec3(.074,.090,.116)*(uSky+uGnd*.2+uKeyC*max(uKey.y,0.));c*=.62+.50*n21(P.xz*.17)*w+.34*n21(P.xz*.61)*w;{vec2 g=P.xz/vec2(1.9,1.65)+.21,id=floor(g),f=abs(fract(g)-.5);float r=h21(id+7.),pw=smoothstep(150.,40.,t);c*=1.+pw*(.80*r-.36);c=mix(c,c*vec3(.72,1.24,.78),pw*step(.62,fract(r*9.7))*.85);c*=1.-.38*pw*smoothstep(.45,.49,max(f.x,f.y));c=mix(c,vec3(.84,.89,.96)*(uSky+uGnd*.2+uKeyC*max(uKey.y,0.))*(.52+.30*n21(P.xz*.61)-.16*pw*smoothstep(.45,.49,max(f.x,f.y))),uSnow*.92);}
  vec2 q=abs(fract(P.xz/vec2(6.2,5.1)+.17)-.5)*vec2(6.2,5.1);float rd=max(smoothstep(.62,.40,q.x),smoothstep(.62,.40,q.y)),zz=smoothstep(.9,.2,min(q.x,q.y));c+=vec3(1.,.55,.20)*uBS.x*(.010*zz+.030*rd*(.4+.6*n21(P.xz*.8)))*w*max(smoothstep(45.,48.,abs(P.x)),smoothstep(41.,44.,abs(P.z)));
  float d=length(P-uCam);c=mix(c,uFog.rgb,uFog.a*smoothstep(uFwd.w*.9,uFwd.w*1.75,d));c=mix(c,mix(uB1*.28,hz,.13),1.-exp(-max(t-70.,0.)*.0065));}
 if(uDim.x>.002)c=mix(c,uDim.yzw*(.40+dot(c,vec3(.3,.6,.1))*1.4),min(uDim.x*1.05,1.));if(uOut<.5)oC=vec4(c,.75*min(uDof.y,1.)*smoothstep(.05,-.12,h));else oC=vec4(tone(c)+(ign(gl_FragCoord.xy)-.5)/180.,1.);}`;

// ---- 板：0 いつも正面 1 たての柱（下が基準） 2 地面にねかせる（6＝街の外でも切らない） 3 画面の画素で大きさを決める（名札） 4 正面・下が基準 7 遠くの街の灯り（画素の大きさ） 8 街の外の街灯のにじみ
const VX = PRE + `in vec3 position;in vec4 iP,iS,iC,iU;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uPx,uFar;uniform float uTime;out vec2 vU,vQ;out vec4 vC;out float vA;
void main(){float m=floor(iS.z+.5),c=cos(iP.w),s=sin(iP.w);vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),u=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);vec2 q=position.xy;vU=mix(iU.xy,iU.zw,vec2(q.x+.5,q.y+.5));vQ=vec2(0.);vC=iC;vA=iS.w;
 if(m>6.5){float tw=1.+.28*sin(uTime*(.9+iP.w*2.3)+iP.w*61.),l=dot(iC.rgb,vec3(.3,.6,.1));vC.rgb=mix(iC.rgb,vec3(.62,.80,1.15)*l,uFar.y)*(m<7.5?uFar.x*tw:uFar.z);vec4 p=projectionMatrix*viewMatrix*vec4(iP.xyz,1.);if(m<7.5)p.xy+=q*iS.xy*uPx.xy*p.w;else p.xy+=q*max(iS.xy*vec2(projectionMatrix[0][0],projectionMatrix[1][1]),uPx.xy*p.w*6.);if(vC.a*(vC.r+vC.g+vC.b)<.004)p=vec4(2.,2.,2.,1.);gl_Position=p;return;}
 if(m==5.){gl_Position=vec4((iP.xy+q*iS.xy)*uPx.xy,0.,1.);return;}
 if(m==3.){vec4 p=projectionMatrix*viewMatrix*vec4(iP.xyz,1.);p.xy+=vec2(q.x*iS.x+iP.w,q.y*iS.y)*uPx.xy*p.w;p.z=-p.w*.98;gl_Position=p;return;}
 if(m==2.||m==6.){vec2 a=vec2(q.x*iS.x,-q.y*iS.y),w=vec2(iP.x+a.x*c+a.y*s,iP.z-a.x*s+a.y*c);if(m==2.)vQ=w;gl_Position=projectionMatrix*viewMatrix*vec4(w.x,iP.y,w.y,1.);return;}
 if(m==1.){r=normalize(vec3(r.x,0.,r.z));u=vec3(0.,1.,0.);q.y+=.5;c=1.;s=0.;}if(m==4.)q.y+=.5;q*=iS.xy;q=vec2(q.x*c-q.y*s,q.x*s+q.y*c);gl_Position=projectionMatrix*viewMatrix*vec4(iP.xyz+r*q.x+u*q.y,1.);}`;
const FX = COM + `uniform sampler2D uAt;in vec2 vU,vQ;in vec4 vC;in float vA;void main(){vec4 t=texture(uAt,vU);float a=t.a*vC.a;if(a<.003||abs(vQ.x)>24.||abs(vQ.y)>19.)discard;vec3 c=t.rgb*vC.rgb;if(uOut>1.5){oC=vec4(c>vec3(0.)?pow(c,vec3(.4545)):vec3(0.),1.)*a;}else if(uOut<.5)oC=vec4(c*a,a*(1.-vA));else oC=vec4(tone(c)*a,a*(1.-vA));}`.replace('c>vec3(0.)?pow(c,vec3(.4545)):vec3(0.)', 'pow(max(c,vec3(0.)),vec3(.4545))');

// ---- 窓の灯り：1人＝1つ。1つの灯りは板3まい（0 壁にそった窓・1 正面向きの電球とにじみ・2 地面の明かり）
//  iP＝窓の真ん中と壁の向き iW＝(幅, 高さ, 飛んでくる距離のもと, 明るさ) iS＝(つく時刻, 長さ, 消える時刻, 長さ) iC＝色（光の色そのまま）
//  uHs＝(時刻, 明るさ, 1画素の角度, 0 子ども／1〜 卒業した子（少ない時ほど大きく）)、uFrom＝飛びはじめる所（あなたの塾の窓）
const VH = PRE + `in vec3 position;in vec4 iP,iW,iS;in vec3 iC;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uHs;uniform vec3 uFrom,uCam;uniform float uTime;out vec2 vU;out vec3 vC;out vec4 vI;out vec2 vS;
void main(){int k=int(position.z+.5);float u=clamp((uHs.x-iS.x)/max(iS.y,.001),0.,1.),off=clamp((uHs.x-iS.z)/max(iS.w,.001),0.,1.);bool fl=iW.z>.5;float lit=fl?smoothstep(.94,1.,u):u*u*(3.-2.*u);
 // 消える時：電球が、2回またたいてから、しずかに暗くなる
 float fk=off>0.&&off<1.?1.-.55*step(.5,fract(off*5.))*step(off,.4):1.;lit*=(1.-smoothstep(.25,1.,off))*fk;float sd=fract(iP.x*7.13+iP.z*3.77),tw=1.+.055*sin(uTime*(1.1+sd*1.7)+sd*40.);
 vec3 n=vec3(sin(iP.w),0.,cos(iP.w)),r=vec3(n.z,0.,-n.x),p=iP.xyz;vC=iC*iW.w;vU=position.xy+.5;vS=vec2(iW.x/max(iW.y,.01),sd);vI=vec4(float(k),lit*tw,off,0.);
 if(k==0){p+=r*position.x*iW.x+vec3(0.,position.y*iW.y,0.)+n*.014;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);gl_Position.z-=.00035*gl_Position.w;if(lit<=0.&&off<=0.)gl_Position=vec4(2.,2.,2.,1.);}
 else if(k==1){float st=0.,cr=uHs.w>.5?.050:.085,cp=uHs.w>.5?1.6:3.3;vec2 ax=vec2(1.,0.);vec3 rr=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),uu=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);float s=uHs.w>.5?(.95+.50*iW.y)*uHs.w:1.10+.40*iW.y,sp=uHs.w>.5?20.*uHs.w:44.;if(uHs.w>.5){cr*=mix(1.,uHs.w,.6);cp*=mix(1.,uHs.w,.6);}
  if(fl&&u<1.){float e=u<.5?2.*u*u:1.-pow(-2.*u+2.,2.)*.5,e0=max(e-.045,0.);vec3 a=uFrom,b=mix(uFrom,iP.xyz,.40);b.y=max(uFrom.y,iP.y)+3.4+.30*length(iP.xz-uFrom.xz)+sd*2.6;p=mix(mix(a,b,e),mix(b,iP.xyz,e),e);vec3 dv=p-mix(mix(a,b,e0),mix(b,iP.xyz,e0),e0);vI.y=smoothstep(0.,.05,u)*1.35;s=1.25;sp=24.;cr=.085;cp=2.2;ax=vec2(dot(dv,rr),dot(dv,uu));float dl=length(ax);ax=dl>1e-4?ax/dl:vec2(1.,0.);float ss=max(s,length(p-uCam)*uHs.z*sp);st=clamp(dl/ss*1.5,.001,2.6);}
  else p+=n*.05;float d=length(p-uCam);s=max(s,d*uHs.z*sp);vS.x=max(cr,d*uHs.z*cp)/(s*.5);vI.w=st;vec2 l=vec2(position.x*(1.+st)-.5*st,position.y);vU=l+.5;l=l.x*ax+l.y*vec2(-ax.y,ax.x);p+=normalize(uCam-p)*(uHs.w>.5?.12:.42)+(rr*l.x+uu*l.y)*s;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);if(vI.y<=0.&&(off<=0.||uHs.w>.5))gl_Position=vec4(2.,2.,2.,1.);}
 else{float l=.55+.62*iP.y,w=iW.x*1.5+iP.y*.5+.25;p=vec3(iP.x,.030,iP.z)+n*(.06+l*(position.y+.5))+r*position.x*w;vI.y*=1./(.75+iP.y*1.1);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);if(vI.y<=0.||iP.y>2.4)gl_Position=vec4(2.,2.,2.,1.);}}`;
const FH = COM + `uniform vec4 uHs;in vec2 vU;in vec3 vC;in vec4 vI;in vec2 vS;
void main(){int k=int(vI.x+.5);float L=vI.y*uHs.y;vec3 c;float a=0.;
 if(k==0){vec2 q=vU,g=smoothstep(vec2(0.),vec2(.05,.05),q)*smoothstep(vec2(1.),vec2(.95,.95),q);float in1=g.x*g.y,mu=smoothstep(.022,.040,abs(q.x-.5));vec2 b=vec2((q.x-.5)*vS.x,q.y-.56);float r=length(b),cd=smoothstep(.022,.010,abs(b.x))*step(.10,b.y),bu=smoothstep(.165,.125,r),fi=smoothstep(.035,.012,abs(b.y+.01+.030*sin(b.x*90.)))*step(abs(b.x),.060);
  vec3 room=vC*(.22+.62*exp(-r*r*5.5)+.18*q.y);room*=1.-.55*cd;room=mix(room,vC*(1.25+.9*smoothstep(.16,.0,r)),bu);room+=vC*fi*1.4;c=room*L*mix(.35,1.,mu);
  // 消えた窓：つめたいガラスに、電球のかげだけ
  float dk=1.-clamp(L*1.6,0.,1.);vec3 gl=vec3(.030,.044,.080)+vec3(.030,.040,.062)*smoothstep(.02,.0,abs(r-.145))+vec3(.03,.04,.06)*smoothstep(.75,.2,abs(q.x*.8+q.y*.5-.7));c+=gl*dk*mix(.6,1.,mu);a=in1;c*=in1;c+=vec3(.045,.050,.066)*(1.-in1);a=1.;}
 else if(k==1){vec2 q=(vU-.5)*2.;float r=length(q),rc=vS.x,tl=0.;if(vI.w>0.&&q.x<0.){float t=clamp(-q.x/(1.+2.*vI.w),0.,1.);tl=(1.-t)*(1.-t)*exp(-q.y*q.y*(26.+90.*t))*.85;}if(r>1.&&tl<.004)discard;float co=smoothstep(rc*1.35,rc*.55,r),k1=max(1.-r,0.),ha=exp(-r*r*10.)*.30*step(r,1.)+exp(-r*4.4)*.26*k1,gi=uHs.w>.5?(exp(-abs(q.x)*40.)*exp(-abs(q.y)*5.)+exp(-abs(q.y)*40.)*exp(-abs(q.x)*5.))*.20*k1:0.;c=(vC*(ha*(uHs.w>.5?1.:1.35)+gi+tl)+mix(vC,vec3(1.,.93,.78)*max(vC.r,.5),.55)*co*1.6)*L;
  // へった子ども：消えた電球のかげ（つめたい青の輪）
  float gh=vI.z*(1.-clamp(L*3.,0.,1.))*uHs.y;if(gh>.01){float w=r/(rc*1.55);c+=vec3(.13,.24,.52)*(smoothstep(.50,.82,w)*smoothstep(1.22,.94,w)+.16*smoothstep(1.,.7,w))*gh;}}
 else{vec2 q=vec2((vU.x-.5)*2.,vU.y);float e=exp(-q.x*q.x*3.2)*smoothstep(0.,.16,q.y)*pow(max(1.-q.y,0.),1.6);c=vC*e*.20*L;}
 if(uOut<.5)oC=vec4(min(c,vec3(24.)),a);else oC=vec4(max(tone(c)-(a>0.?vec3(0.):tone(vec3(0.))),0.),a);}`;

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
    hoshi: raw(VH, FH, { ...add, side: THREE.DoubleSide }), dWorld: raw(VD, FD, { side: THREE.DoubleSide, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.4, polygonOffsetUnits: 3 }), post: raw(VF, FF, { depthTest: false, depthWrite: false }, post),
  };
}
