// お店の3D：シェーダー（全部で7種類）
//  1 物（床・壁・家具・街）  2 地面（ぬれた路面の照り返し）  3 人  4 空  5 にじみ・湯気・花びら  6・7 影を作るための物と人
// 影をつける光は1つだけ。昼＝太陽、夕方と夜＝店の奥の明かり（客や列の影が、通りへ長くのびる）。
import { THREE } from './shop3d-geo.js';
const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z), V4 = (x = 0, y = 0, z = 0, w = 0) => new THREE.Vector4(x, y, z, w), u = value => ({ value });
export const uniforms = () => ({
  uTime: u(0), uWind: u(1), uCam: u(V3()), uTex: u(null), uAux: u(null), uSh: u(null), uSM: u(new THREE.Matrix4()), uKey: u(V4(0, 1, 0, 0)), uKeyC: u(V3()), uSR: u(V4(.002, .03, 1, .07)),
  uSky: u(V3()), uGnd: u(V3()), uWarm: u(V3()), uSgn: u(V3()), uCool: u(V3()), uE: u(Array.from({ length: 8 }, () => V3())), uFog: u(V4()), uExp: u(1), uOut: u(1), uSnow: u(0), uDirt: u(0), uWet: u(1), uLeaf: u(V3(.2, .4, .1)), uLeafK: u(1),
  uRef: u(null), uMir: u(1), uRM: u(new THREE.Matrix4()), uPose: u(null), uBase: u(0), uFx: u(null), uSk0: u(V3()), uSk1: u(V3()), uSk2: u(V3()), uSunD: u(V4(0, 1, 0, .999)), uSunC: u(V3()), uCl: u(V4(1, 1, 1, .5)), uStar: u(0), uGrade: u(V4(0, 0, 0, 1)),
});

const PRE = `precision highp float;precision highp int;precision highp sampler2D;precision highp sampler2DArray;precision highp sampler2DShadow;\n`;
const COM = PRE + `
uniform vec3 uCam,uKeyC,uSky,uGnd,uWarm,uSgn,uCool;uniform vec4 uKey,uSR,uFog,uGrade;uniform mat4 uSM;uniform float uTime,uExp,uOut,uSnow,uDirt,uWet;
uniform sampler2DArray uTex,uAux;out vec4 oC;
#ifndef LITE
uniform sampler2DShadow uSh;
#endif
float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
#ifdef LITE
float shadow(vec3 p){return .62;}
#else
float shadow(vec3 p){if(uSR.x<=0.)return .62;vec4 s=uSM*vec4(p,1.);if(s.w<=.05)return uSR.z;vec3 q=s.xyz/s.w;vec2 e=abs(q.xy-.5);float m=max(e.x,e.y);if(m>.498||q.z>=1.)return uSR.z;
 float a=ign(gl_FragCoord.xy)*6.2832,c=cos(a),d=sin(a),r=uSR.x;vec2 u=vec2(c,d)*r,v=vec2(-d,c)*r;
 float k=textureLod(uSh,vec3(q.xy+u,q.z),0.)+textureLod(uSh,vec3(q.xy-u,q.z),0.)+textureLod(uSh,vec3(q.xy+v*.62,q.z),0.)+textureLod(uSh,vec3(q.xy-v*.62,q.z),0.)+textureLod(uSh,vec3(q.xy+(u+v)*.24,q.z),0.);
 return mix(uSR.z,k*.2,smoothstep(.498,.45,m));}
#endif
vec3 tone(vec3 x){x*=uExp;x=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*x;vec3 a=x*(x+.0245786)-.000090537,b=x*(.983729*x+.432951)+.238081;x=clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b),0.,1.);
 float l=dot(x,vec3(.3,.6,.1));x=mix(vec3(l),x,uGrade.w);x+=uGrade.rgb*(1.-l)*(1.-l);return pow(max(x,0.),vec3(.4545));}
vec4 fin(vec3 c,float a){if(uOut<.5)return vec4(min(c*(1.+1.3*max(c.r,max(c.g,c.b))),vec3(24.)),a);return vec4((tone(c)+(ign(gl_FragCoord.xy+3.)-.5)/200.)*a,a);}
vec3 fog(vec3 c,vec3 P){float d=length(P-uCam);return mix(c,uFog.rgb,1.-exp(-d*d*uFog.a*uFog.a));}
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 alb,float ro,float me,vec3 bl,float ao){
 vec3 amb=mix(uGnd,uSky,N.y*.5+.5)*ao,kv=uKey.xyz-P*uKey.w;float d2=dot(kv,kv);vec3 K=kv*inversesqrt(d2);float nl=dot(N,K),sh=0.;if(nl>0.)sh=shadow(P+N*uSR.y);
 vec3 kc=uKeyC*(mix(1.,mix(.22,1.,smoothstep(1.5,5.4,sqrt(d2)))/(1.+d2*uSR.w),uKey.w)*sh*max(nl,0.)),f0=mix(vec3(.04),alb,me);float nv=clamp(dot(N,V),0.,1.);vec3 F=f0+(max(vec3(1.-ro),f0)-f0)*pow(1.-nv,5.);
#ifdef LITE
 vec3 env=vec3(1.15);
#else
 vec3 R=reflect(-V,N),env=textureLod(uAux,vec3(vec2(R.x,-R.y)/(1.+abs(R.z))*.5+.5,18.),ro*6.2).rgb*4.2;
#endif
 vec3 H=normalize(K+V);float nh=max(dot(N,H),0.),a=max(ro*ro,.03),q=nh*nh*(a*a-1.)+1.;
 return alb*(1.-me)*(bl+amb+kc)+env*(bl*.85+amb)*F+kc*F*min(a*a/(3.14*q*q),18.)*.5;}
`;

const WIND = `vec3 wind(vec3 p,float w,int k,float t,float s){if((k&16)!=0){float a=sin(t*1.6+p.x*2.1+p.y*.7)+.55*sin(t*2.7+p.x*5.1);p.z+=w*w*s*(.055*a+.02);p.x+=w*w*s*.018*sin(t*1.2+p.x*.7);}else if((k&128)!=0)p+=w*s*.035*vec3(sin(t*1.2+p.y*2.3+p.x),.6*sin(t*1.9+p.x*3.1),cos(t*1.4+p.z*2.7));return p;}\n`;
const VW = PRE + `in vec3 position;in vec4 aN,aC,aM,aL;in vec2 uv;uniform mat4 modelMatrix,viewMatrix,projectionMatrix,uRM;uniform float uTime,uWind;uniform vec3 uE[8],uLeaf;
out vec3 vP,vN,vU,vC,vE,vF;out vec4 vM,vL,vR;` + WIND + `void main(){int k=int(aM.w*255.+.5),g=k&7;vec4 p=modelMatrix*vec4(position,1.);p.xyz=wind(p.xyz,aN.w,k,uTime,uWind);vP=p.xyz;vN=mat3(modelMatrix)*aN.xyz;vU=vec3(uv,floor(aC.w*255.+.5));vC=pow(aC.rgb,vec3(2.2));bool lf=(k&128)!=0;if(lf)vC*=uLeaf;
 vE=g==0?vec3(0.):uE[g]*aM.z*4.;vM=vec4(aM.x,aM.y,(k&64)!=0?max(aN.w,0.)*.02:0.,(k&8)!=0?1.:0.);vL=vec4(aL.rgb*aL.rgb*4.,aL.a);vF=vec3((k&32)!=0?1.:0.,g==4?1.:0.,lf?aM.z:0.);
#ifdef GROUND
 vR=uRM*vec4(p.xyz,1.);
#else
 vR=vec4(0.);
#endif
 gl_Position=projectionMatrix*viewMatrix*p;}`;

// 物
const FW = COM + `uniform float uAlpha,uLeafK;in vec3 vP,vN,vU,vC,vE,vF;in vec4 vM,vL,vR;
void main(){vec4 t=texture(uTex,vec3(vU.xy,floor(vU.z+.5)));if(vF.x>.5&&(t.a<.45||vF.z>uLeafK))discard;
 vec3 V=uCam-vP;V=normalize(V);vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;
 vec4 z=texture(uAux,vec3(vec2(vP.x+vP.z*.83,abs(N.y)>.6?vP.z-vP.x*.31:vP.y)*.17,19.));
 vec3 alb=t.rgb*vC*(.84+.32*z.r);float ro=vM.x,me=vM.y;
#ifndef LITE
 {vec3 dx=dFdx(vP),dy=dFdy(vP),a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a),hx=dFdx(t.a),hy=dFdy(t.a);vec3 g=sign(de)*(hx*a+hy*b);N=normalize((abs(de)+1e-9)*N-vM.z*g);}
#endif
 if(vM.z>0.)ro=mix(max(ro,.82),ro,smoothstep(.15,.6,t.a));
 float di=uDirt*smoothstep(.46,.76,z.r*.55+z.a*.45+(1.-vL.a)*.12);alb*=mix(vec3(1.),vec3(.40,.31,.20),di*.9);ro=mix(ro,.92,di*.7);me*=1.-di*.5;
 float sn=uSnow*vM.w*smoothstep(.34,.60,N.y*.86+z.g*.34-.12);alb=mix(alb,vec3(.78,.84,.93),sn);ro=mix(ro,.85,sn);me*=1.-sn;
 vec3 bl=uWarm*vL.r+uSgn*vL.g+uCool*vL.b,c=lit(vP,N,V,alb,ro,me,bl,vL.a);
 c+=vE*t.rgb*vC*mix(1.,t.a,vF.y)*(1.-sn*.8);
 oC=fin(fog(c,vP),uAlpha);}`;

// 地面：昼はかわいた道、夕方と夜は雨上がり。店の明かりが路面にたてにのびて映る
const FG = COM + `uniform sampler2D uRef;uniform float uMir;in vec3 vP,vN,vU,vC,vE,vF;in vec4 vM,vL,vR;
void main(){vec4 t=texture(uTex,vec3(vU.xy,floor(vU.z+.5)));vec4 z=texture(uAux,vec3(vP.xz*.071,19.)),y=texture(uAux,vec3(vP.zx*.31+.37,19.));
 vec3 V=uCam-vP;float d=length(V);V/=d;vec3 N=normalize(vN);float pud=smoothstep(.50,.585,z.r*.62+z.g*.22+y.g*.16+(1.-t.a)*.05)*uWet,dp=uWet*(.62+.38*y.r);
 vec3 alb=t.rgb*vC*(.80+.40*z.g);alb*=mix(1.,.46,dp);float ro=mix(vM.x,.30,dp*.8);
#ifndef LITE
 {vec3 dx=dFdx(vP),dy=dFdy(vP),a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a),hx=dFdx(t.a),hy=dFdy(t.a);vec3 g=sign(de)*(hx*a+hy*b);N=normalize((abs(de)+1e-9)*N-vM.z*(1.-pud*.94)*g);}
#endif
 alb*=mix(1.,.72,uDirt*smoothstep(.5,.7,y.r));float sn=uSnow*smoothstep(.30,.52,z.g*.5+y.r*.5+vF.z*.35)*vM.w;alb=mix(alb,vec3(.74,.80,.90),sn);ro=mix(ro,.9,sn);
 vec3 bl=uWarm*vL.r+uSgn*vL.g+uCool*vL.b,c=lit(vP,N,V,alb,ro,0.,bl,vL.a);
#ifndef LITE
 if(dp>.004&&uMir>.5){vec2 r=vR.xy/vR.w;float nv=clamp(V.y,0.,1.),rg=1.-pud,j=ign(gl_FragCoord.xy)-.5,sp=mix(.006,.052,rg),l=mix(.6,3.3,rg);r+=vec2(y.b-.5,y.a-.5)*mix(.004,.020,rg)+N.xz*mix(.004,.05,rg);
 vec3 q=(textureLod(uRef,r+vec2(0.,(j-1.5)*sp),l).rgb*.7+textureLod(uRef,r+vec2(0.,(j-.5)*sp),l).rgb*1.2+textureLod(uRef,r+vec2(0.,(j+.5)*sp),l).rgb*1.2+textureLod(uRef,r+vec2(0.,(j+1.5)*sp),l).rgb*.9)*.25;
 float F=min(.90,(.10+1.10*pow(1.-nv,2.5))*dp*mix(.74,1.,pud))*(1.-sn);c=mix(c*(1.-.35*F),q*1.12,F);}
#endif
 c+=vE*t.rgb*vC;oC=fin(fog(c,vP),1.);}`;

// 人：骨の向きを絵（uPose）に入れて送る。1行＝1人
const POSE = `uniform sampler2D uPose;uniform int uBase;vec4 tx(int i){return texelFetch(uPose,ivec2(i,gl_InstanceID+uBase),0);}
bool pose(vec3 q,vec3 m,vec4 aB,vec4 aQ,out vec3 p,out vec3 n){vec4 X=tx(42);int a=int(aQ.x+.5);if(X.y<.01||(a>0&&((int(X.x)>>a)&1)==0)){p=vec3(0.,-60.,0.);n=vec3(0.,1.,0.);return false;}
 int i=int(aB.x+.5)*3,j=int(aB.y+.5)*3;mat3x4 M=mat3x4(tx(i),tx(i+1),tx(i+2));if(i!=j){float w=aB.z/255.;M=M*w+mat3x4(tx(j),tx(j+1),tx(j+2))*(1.-w);}p=vec4(q,1.)*M;n=vec4(m,0.)*M;return true;}\n`;
const VP = PRE + `in vec3 position,normal;in vec2 uv;in vec4 aB,aQ;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP,vN,vU,vC,vW;out vec4 vL,vS;` + POSE + `
vec3 hx(float v){return pow(vec3(floor(v/65536.),mod(floor(v/256.),256.),mod(v,256.))/255.,vec3(2.2));}
void main(){vec3 p,n;pose(position,normal,aB,aQ,p,n);vP=p;vN=n;vU=vec3(uv,aQ.z);int s=int(aB.w+.5);vec3 c;
 if(s<4)c=hx(tx(45)[s]);else if(s<8)c=hx(tx(46)[s-4]);else c=s==8?vec3(.80,.78,.74):s==9?vec3(.018,.012,.010):s==10?vec3(.34,.075,.055):s==11?vec3(.44,.030,.022):s==12?vec3(.30,.13,.045):s==13?vec3(.60,.61,.62):s==14?vec3(.02,.02,.024):vec3(1.);
 vC=c;vec4 l=tx(43);vL=l;vec4 w=tx(44);vW=w.xyz;vS=vec4(aQ.y/255.,s==0?1.:0.,tx(42).y,s==13?1.:0.);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FP = COM + `in vec3 vP,vN,vU,vC,vW;in vec4 vL,vS;
void main(){if(vS.z<.99&&ign(gl_FragCoord.xy)>=vS.z)discard;vec4 t=texture(uTex,vec3(vU.xy,floor(vU.z+.5)));vec3 alb=t.rgb*vC,V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;
 float k=dot(N,vW),w=.34+.95*max(0.,(k+.35)/1.35),nv=clamp(dot(N,V),0.,1.),rim=pow(1.-nv,2.6)*(.35+.65*clamp(.5-.8*dot(V,vW),0.,1.));
 vec3 s=uWarm*vL.r+uSgn*vL.g,bl=s*w+uCool*vL.b*(.6+.5*N.y);float ao=vL.a*(.72+.28*N.y);
 vec3 c=lit(vP,N,V,alb,vS.x,vS.w,bl,ao);c+=s*(alb*.95+.022)*rim*1.15+alb*vec3(.55,.12,.06)*s*vS.y*.16*(1.-abs(k));
 oC=fin(fog(c,vP),1.);}`;

// 空：色のうつり変わり・雲・星・月
const VS = PRE + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vD;void main(){vD=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=p.xyww;}`;
const FS = COM + `uniform vec3 uSk0,uSk1,uSk2,uSunC;uniform vec4 uSunD,uCl;uniform float uStar;in vec3 vD;
void main(){vec3 d=normalize(vD);float h=max(d.y,0.);vec3 c=mix(uSk1,uSk0,pow(h,.46));float s=dot(d,uSunD.xyz);c+=uSk2*exp(-h*5.5)*(.45+.55*max(0.,dot(normalize(d.xz+1e-4),normalize(uSunD.xz+1e-4))));
 vec2 q=d.xz/(d.y+.13)*.052+uTime*.0007;float n=textureLod(uAux,vec3(q,19.),0.).r*.66+textureLod(uAux,vec3(q*2.9+.3,19.),0.).g*.34,cl=smoothstep(uCl.a,uCl.a+.30,n)*smoothstep(.015,.16,d.y);
 vec3 cc=uCl.rgb*(.62+.5*smoothstep(uCl.a+.42,uCl.a,n))+uSunC*.10*pow(max(s,0.),6.);
 vec3 g=d*110.,i=floor(g);float r=fract(sin(dot(i,vec3(12.9898,78.233,37.719)))*43758.5453);c+=uStar*step(.984,r)*smoothstep(.34,.0,length(fract(g)-.5))*(.4+fract(r*91.7))*smoothstep(.06,.4,h);
 c+=uSunC*(smoothstep(uSunD.w,uSunD.w+.00035,s)+.16*pow(max(s,0.),220.)+.035*pow(max(s,0.),24.));c=mix(c,cc,cl*.82);oC=fin(c,1.);}`;

// にじみ・湯気・花びら・お金…（1枚の板をたくさん）
const VX = PRE + `in vec3 position;in vec4 iP,iS,iC;uniform mat4 viewMatrix,projectionMatrix;out vec2 vU;out vec4 vC;out float vA;
void main(){vec3 r=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]),u=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]);float c=cos(iP.w),s=sin(iP.w),cell=iS.z;if(cell>15.5){cell-=16.;u=vec3(0.,1.,0.);r=normalize(vec3(r.x,0.,r.z));}
 vec2 q=vec2(position.x*c-position.y*s,position.x*s+position.y*c)*iS.xy;vec3 p=iP.xyz+r*q.x+u*q.y;vU=(vec2(mod(cell,4.),floor(cell/4.+.01))+vec2(position.x,-position.y)*.98+.5)*.25;vC=iC;vA=iS.w;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FX = COM + `uniform sampler2D uFx;in vec2 vU;in vec4 vC;in float vA;void main(){vec4 t=texture(uFx,vU);float a=t.a*vC.a;if(a<.002)discard;vec3 c=t.rgb*vC.rgb;if(uOut<.5)oC=vec4(c*a,a*(1.-vA));else oC=vec4(tone(c)*a,a*(1.-vA));}`;

// 影を作る絵に描くとき
const VD = PRE + `in vec3 position;in vec4 aN,aC,aM;in vec2 uv;uniform mat4 modelMatrix,viewMatrix,projectionMatrix;uniform float uTime,uWind;out vec3 vU;out vec2 vF;` + WIND + `void main(){int k=int(aM.w*255.+.5);vec4 p=modelMatrix*vec4(position,1.);p.xyz=wind(p.xyz,aN.w,k,uTime,uWind);vU=vec3(uv,floor(aC.w*255.+.5));vF=vec2((k&32)!=0?1.:0.,(k&128)!=0?aM.z:0.);gl_Position=projectionMatrix*viewMatrix*p;}`;
const FD = PRE + `uniform sampler2DArray uTex;uniform float uLeafK;in vec3 vU;in vec2 vF;out vec4 oC;void main(){float a=texture(uTex,vec3(vU.xy,floor(vU.z+.5))).a;if(vF.x>.5&&(a<.45||vF.y>uLeafK))discard;oC=vec4(1.);}`;
const VQ = PRE + `in vec3 position,normal;in vec4 aB,aQ;uniform mat4 viewMatrix,projectionMatrix;out float vF;` + POSE + `void main(){vec3 p,n;pose(position,normal,aB,aQ,p,n);vF=tx(42).y;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FQ = PRE + `in float vF;out vec4 oC;void main(){if(vF<.5)discard;oC=vec4(1.);}`;

export function materials(U, nameTexture, lite) {
  const raw = (vertexShader, fragmentShader, o = {}, un = U) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader, fragmentShader, uniforms: un, toneMapped: false, fog: false, lights: false, ...o, defines: { ...(lite ? { LITE: 1 } : {}), ...(o.defines || {}) } });
  U.uAlpha = { value: 1 }; const add = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendEquation: THREE.AddEquation, depthWrite: false };
  return {
    world: raw(VW, FW), dbl: raw(VW, FW, { side: THREE.DoubleSide }), sign: raw(VW, FW, { side: THREE.DoubleSide }, { ...U, uTex: { value: nameTexture } }), glass: raw(VW, FW, { ...add, side: THREE.DoubleSide }, { ...U, uAlpha: { value: .16 } }),
    ground: raw(VW, FG, { defines: { GROUND: 1 } }), people: raw(VP, FP, { side: THREE.DoubleSide }), people2: raw(VP, FP, { side: THREE.DoubleSide }, { ...U, uBase: { value: 0 } }), people3: raw(VP, FP, { side: THREE.DoubleSide }, { ...U, uBase: { value: 0 } }), sky: raw(VS, FS, { side: THREE.BackSide, depthWrite: false }), fx: raw(VX, FX, { ...add, side: THREE.DoubleSide }),
    dWorld: raw(VD, FD, { side: THREE.DoubleSide, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 3 }), dPeople: raw(VQ, FQ, { side: THREE.DoubleSide, colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 3 }),
  };
}
