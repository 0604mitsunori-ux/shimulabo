// ジムの3D：人のシェーダー。骨の向きを1枚の絵（uPose）で受けとって、全員を1回で描く。「ふつうの人（色のうすい人も）」と「幽霊」の2つの材料。
// 灯りの計算は、使う場面ごとに差しかえられる（light:{ glsl, uniforms }）。glsl には、下の LIGHT0 と同じ名前の関数を書く
import { THREE } from './gym3d-geo.js';
import { LAY } from './gym3d-hito-def.js';
const V3 = (...a) => new THREE.Vector3(...a);
export const PRE = 'precision highp float;precision highp int;precision highp sampler2D;precision highp sampler3D;precision highp sampler2DArray;precision highp sampler2DShadow;\n';
export const LIGHT0 = {
  glsl: `uniform vec3 uHKey,uHKeyC,uHSky,uHGnd;uniform vec4 uHFog;
  // P=場所 N=面の向き V=目の方向 → d=あたる光（拡散。ぜんぶの灯りの合計） k=いちばん強い灯りの向き kc=その色
  void hLight(vec3 P,vec3 N,vec3 V,out vec3 d,out vec3 k,out vec3 kc){k=normalize(uHKey);kc=uHKeyC;d=mix(uHGnd,uHSky,.5+.5*N.y)+uHKeyC*max(dot(N,k),0.);}
  // R の向きに見える、まわりの明るさ（鉄のうつりこみ）
  vec3 hEnv(vec3 P,vec3 R,float ro){return mix(uHGnd,uHSky,smoothstep(-.3,.5,R.y))+uHKeyC*pow(max(dot(R,normalize(uHKey)),0.),mix(90.,6.,ro))*.8;}
  // さいごの仕上げ（もや）
  vec3 hOut(vec3 c,vec3 P){float f=1.-exp(-distance(P,uCam)*uHFog.w);return mix(c,uHFog.rgb,f);}\n`,
  uniforms: () => ({ uHKey: { value: V3(.4, .8, .45) }, uHKeyC: { value: V3(1.6, 1.45, 1.25) }, uHSky: { value: V3(.55, .62, .72) }, uHGnd: { value: V3(.26, .24, .22) }, uHFog: { value: new THREE.Vector4(.6, .7, .8, 0) } })
};
const POSE = `uniform sampler2D uPose;int gRow;vec4 tx(int i){return texelFetch(uPose,ivec2(i,gRow),0);}
bool pose(vec3 q,vec3 m,out vec3 p,out vec3 n,out vec3 up,out vec4 X){gRow=int(aQ.w+.5)+int(aQ.x+.5)*256;X=tx(88);up=vec3(0.,1.,0.);if(X.x<.004){p=vec3(0.,-90.,0.);n=up;return false;}
 int i=int(aB.x+.5)*3,j=int(aB.y+.5)*3;mat3x4 M=mat3x4(tx(i),tx(i+1),tx(i+2));if(i!=j){float w=aB.z/255.;M=M*w+mat3x4(tx(j),tx(j+1),tx(j+2))*(1.-w);}p=vec4(q,1.)*M;n=vec4(m,0.)*M;up=vec4(0.,1.,0.,0.)*M;return true;}\n`;
const HEAD = PRE + 'in vec3 position,normal;in vec2 uv;in vec4 aB,aQ;uniform mat4 viewMatrix,projectionMatrix;' + POSE;
const COL = `const vec3 PC[20]=vec3[20](vec3(.80,.80,.78),vec3(.60,.62,.64),vec3(.022,.023,.026),vec3(.76,.76,.74),vec3(.84,.83,.80),vec3(.565,.88,.036),vec3(.040,.041,.043),vec3(.68,.019,.047),vec3(.0137,.1144,.521),vec3(.888,.473,.003),vec3(.0273,.342,.078),vec3(.571,.323,.125),vec3(.35,.6,.9),vec3(.30,.31,.32),vec3(.56,.57,.58),vec3(.16,.085,.045),vec3(.80,.25,.04),vec3(.25,.50,.62),vec3(.80,.35,.40),vec3(.03,.045,.09));
vec3 hx(float v){return pow(vec3(floor(v/65536.),mod(floor(v/256.),256.),mod(v,256.))/255.,vec3(2.2));}
vec3 pc(int s){return s<16?hx(tx(91+(s>>2))[s&3]):PC[s-16];}\n`;
const VP = HEAD + COL + `invariant gl_Position;out vec3 vP,vU,vN,vC,vH,vD;out vec4 vQ,vG,vB;out vec3 vS;
void main(){vec3 p,n,h;vec4 X;vP=vU=vN=vC=vH=vD=vec3(0.);vQ=vG=vB=vec4(0.);vS=vec3(0.);if(!pose(position,normal,p,n,h,X)){gl_Position=vec4(0.,0.,-9.,1.);return;}
 int s=int(aB.w+.5),ly=int(aQ.z+.5);vec4 a=tx(89),e=tx(90);vec3 c=pc(s);float la=${LAY.white}.;vec2 q=uv;
 if(ly==4){bool on=e.z>.5&&(e.w<.5||(e.w<1.5?(s==2||s==11):(s==3||s==10)));if(on){la=${LAY.pat0 - 1}.+e.z;q=uv*2.2;}else ly=1;}if(ly==1){la=${LAY.cloth}.;q=uv*5.;}else if(ly==2)la=${LAY.hair}.;else if(ly==3){la=floor(X.z+.5);q=clamp(uv,.008,.992);}else if(ly==5){la=${LAY.card}.;q=clamp(uv,.008,.992);}else if(ly==6){la=${LAY.knit}.;q=uv*5.;}
 vP=p;vN=n;vH=h;vU=vec3(q,la);vC=c;vD=pc(15);vQ=vec4(float(ly),s==0||s==8?1.:0.,s==17?1.:0.,s==28?1.:s==21?.35*X.w:0.);vG=vec4(a.y,a.w,a.z,a.x);vB=vec4(uv,tx(95).y,X.y);vS=vec3(aQ.y/255.,X.x,e.y);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FH = PRE + `uniform vec3 uCam;uniform float uT;uniform sampler2DArray uPp;in vec3 vP,vU,vN,vC,vH,vD;in vec4 vQ,vG,vB;in vec3 vS;layout(location=0) out vec4 oC;float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
// 色と幽霊の境目の高さ（色は足もとから上へ もどり、頭から下へ ぬける）
float swp(){return (1.-vG.x)*1.36-.18-(vP.y-vB.z)/max(vB.w,.1)+.030*sin(vP.x*19.+vG.z*9.)+.024*sin(vP.z*23.+vP.y*11.);}\n`;
const FP = L => FH + L + `
void main(){if(vS.y<.99&&ign(gl_FragCoord.xy+floor(uT*7.)*3.7)>=vS.y)discard;float sw=0.;if(vG.x>.004){float q=swp();if(q<0.)discard;sw=exp(-q*13.)*smoothstep(0.,.07,vG.x);}int ly=int(vQ.x+.5);vec4 t=texture(uPp,vU,ly==3?-.9:0.);float ro=vS.x,me=vQ.z,ht=t.a,sk=vQ.y;bool hr=ly==2,fc=ly==3;vec3 alb=vC;
 if(fc)alb=mix(vC,t.rgb,t.a);else if(hr)alb=vC*t.rgb*mix(.62,1.18,ro);else if(ly==4){alb=mix(vC,vD,t.r);alb=mix(alb,vec3(.78,.77,.74),t.g);alb*=.70+.38*t.b;}else if(ly==5)alb=t.rgb*t.rgb;else if(ly==1||ly==6)alb=vC*t.rgb;
 vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 N0=N;
#ifndef LITE
 if(ly==1||ly==4||ly==6){float fo=texture(uPp,vec3(vB.xy*1.35+vG.zz*3.,29.)).a*(ly==6?.15:ro>.7?1.:.28);vec3 dx=dFdx(vP),dy=dFdy(vP),a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a),h=ht*.0011+fo*.0085,h1=dFdx(h),h2=dFdy(h);vec3 g=sign(de)*(h1*a+h2*b);N=normalize((abs(de)+1e-9)*N-g);N=normalize(mix(N0,N,clamp(1.6-length(dx+dy)*60.,0.,1.)));alb*=.90+.16*fo;}
#endif
 float nv=clamp(dot(N,V),0.,1.);vec3 d,k,kc;hLight(vP,N,V,d,k,kc);vec3 H=normalize(k+V);float nh=max(dot(N,H),0.),nl=dot(N,k);vec3 c=alb*d;
 if(me>.5){vec3 R=reflect(-V,N);c=alb*(hEnv(vP,R,ro)*1.15+d*.12)+kc*pow(nh,mix(160.,20.,ro))*.5;}
 else if(sk>.5){float lu=dot(d,vec3(.33));c+=alb*vec3(.42,.10,.05)*lu*.20*(1.-nv*.5);c+=alb*kc*vec3(.34,.09,.04)*smoothstep(-.35,.10,nl)*(1.-smoothstep(.05,.45,nl))*.5;c+=kc*(pow(nh,14.)*.040+pow(nh,70.)*(.03+.34*vS.z))+d*pow(1.-nv,4.)*.10;}
 else if(hr){vec3 U=normalize(vH),T=U-N*dot(U,N);T/=max(length(T),.12);vec3 L1=normalize(k+vec3(0.,.6,0.)),h1=normalize(L1+V);float j=(t.a-.5)*.46,a1=dot(normalize(T+N*(.10+j)),h1),a2=dot(normalize(T+N*(-.16+j*1.3)),h1),g1=pow(max(1.-a1*a1,0.),46.)*smoothstep(-.25,.35,dot(N,L1)),g2=pow(max(1.-a2*a2,0.),16.)*smoothstep(-.2,.5,dot(N,L1));vec3 s=d+kc*.4;c+=s*(g1*(.09+.36*alb)+g2*alb*.8);}
 else{float sh=1.-ro;c+=kc*pow(nh,mix(8.,60.,sh))*sh*sh*.55+hEnv(vP,reflect(-V,N),ro)*pow(1.-nv,4.)*sh*.35;c+=(alb*.7+.015)*d*pow(1.-nv,3.)*.55;}
 {float m=max(c.r,max(c.g,c.b));if(m>1.1)c*=(1.1+(m-1.1)/(1.+(m-1.1)*1.1))/m;}
 if(vG.w>.001){float l=dot(c,vec3(.30,.58,.12));c=mix(c,vec3(l)*vec3(.95,1.04,1.17)*1.24+.014,.64*vG.w);}
 c+=vC*vQ.w*(fc?0.:1.1);if(sw>.001)c=mix(c,vec3(.80,1.55,.42),min(1.,sw*1.1));oC=vec4(hOut(c,vP),1.);
#ifdef SRGB
 oC.rgb=pow(clamp((oC.rgb*(2.51*oC.rgb+.03))/(oC.rgb*(2.43*oC.rgb+.59)+.14),0.,1.),vec3(1./2.2));
#endif
}`;
// 幽霊：足もとは消える。ふちが光り、顔・髪・服は、あわい濃淡でわかる
const GA = `float ga(out float h){h=(vP.y-vB.z)/max(vB.w,.1);float a=vS.y*smoothstep(.26,.86,h+.035*sin(vP.x*9.+uT*1.3+vG.z*9.));if(vG.x<.996)a*=1.-smoothstep(-.09,.02,swp());if(vG.y>0.){float n=texture(uPp,vec3(vP.xy*.8+vP.zz*.35+vG.zz,29.)).a*.75+texture(uPp,vec3(vP.zy*2.7+vG.zz,29.)).a*.35,k=vG.y*1.5-.25*(1.-h*.55);a*=smoothstep(k-.10,k+.10,n);}return a;}\n`;
const FG = L => FH + L + GA + `uniform float uGl;
void main(){float h,a=ga(h);if(a<.02)discard;int ly=int(vQ.x+.5);vec4 t=texture(uPp,vU);vec3 alb=vC;if(ly==3)alb=mix(vC,t.rgb,t.a);else if(ly==2)alb=vC*t.rgb*mix(.5,1.2,vS.x);else if(ly==5)alb=t.rgb;else if(ly==4)alb=mix(vC,vD,t.r);
 vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;float nv=abs(dot(N,V)),fr=pow(1.-nv,2.),lu=sqrt(dot(alb,vec3(.30,.58,.12)));vec3 G=vec3(.521,.855,.791);
 float li=.66+.34*dot(N,normalize(vec3(.25,.85,.35)));vec3 c=G*li*(.46+.80*lu);c=mix(c,c*(.62+.8*alb),.30);if(ly==3)c=mix(c,vec3(.015,.10,.105),(1.-smoothstep(.16,.56,lu))*.95);if(ly==5)c=mix(c,alb*alb*1.1,.82);
 c+=G*fr*1.15;c*=1.+.06*sin(vP.y*9.-uT*1.4+vG.z*20.);float ed=0.;if(vG.y>0.){float h2;vec4 q=vec4(0.);ed=(1.-smoothstep(.2,.9,a/max(vG.x,.01)))*smoothstep(0.,.1,vG.y);c+=vec3(.75,1.,.55)*ed*1.6;}
 float al=a*mix(.27,.88,fr);if(ly==3)al=a*.80;if(ly==5)al=min(1.,a*1.2);oC=vec4(hOut(c*uGl,vP)*al,al*.92);
#ifdef SRGB
 oC.rgb=pow(clamp(oC.rgb,0.,1.),vec3(1./2.2));
#endif
}`;
const FGZ = L => FH + L + GA + `void main(){float h,a=ga(h);if(a<.02)discard;oC=vec4(0.);}`;
const VD = HEAD + `out vec2 vZ;void main(){vec3 p,n,h;vec4 X;vZ=vec2(0.,1.);if(!pose(position,normal,p,n,h,X)||X.x*(1.-tx(89).y)<.4){gl_Position=vec4(0.,0.,-9.,1.);return;}gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);vZ=gl_Position.zw;}`;
// rig=骨の絵、arr=模様の重ね。light=灯りの差しかえ。srgb=true なら、そのまま画面に出せる色にして出す
export function hitoMats({ pose, arr, light = LIGHT0, lite = false, srgb = false, shared = {} }) {
  const U = { uPose: { value: pose }, uPp: { value: arr }, uCam: { value: V3() }, uT: { value: 0 }, uGl: { value: 1 }, ...(typeof light.uniforms === 'function' ? light.uniforms() : light.uniforms), ...shared }, D = {}; if (lite) D.LITE = 1; if (srgb) D.SRGB = 1;
  const raw = (v, f, o = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: v, fragmentShader: f, uniforms: U, defines: D, side: THREE.DoubleSide, ...o });
  return { U,
    body: raw(VP, FP(light.glsl)),
    ghost: raw(VP, FG(light.glsl), { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor }),
    ghostZ: raw(VP, FGZ(light.glsl), { colorWrite: false, polygonOffset: true, polygonOffsetFactor: .6, polygonOffsetUnits: 1 }),
    depth: raw(VD, PRE + 'layout(location=0) out vec4 oC;void main(){oC=vec4(1.);}', { colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 3 }),
    packed: raw(VD, PRE + 'in vec2 vZ;layout(location=0) out vec4 oC;void main(){float d=.5*vZ.x/vZ.y+.5;vec4 r=vec4(fract(d*vec3(16777216.,65536.,256.)),d);r.yzw-=r.xyz*(1./256.);oC=r*(256./255.);}') };
}
