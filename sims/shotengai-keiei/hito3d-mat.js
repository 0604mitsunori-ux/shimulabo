// 商店街の3D：人のシェーダー。骨の向きを1枚の絵（uPose）で受けとって、全員を1回で描く。顔は「はだ・しわ・ほお・目・口・まゆ」を、ここで重ねる。
// 灯りの計算は、使う場面ごとに差しかえられる（light:{ glsl, uniforms }）。glsl には、下の LIGHT0 と同じ名前の関数（hLight・hEnv・hOut）を書く
import { THREE } from './hito3d-geo.js';
import { LAY, META, NC, B, PALC, PAL, PSC } from './hito3d-def.js';
const V3 = (...a) => new THREE.Vector3(...a), F1 = x => { const s = String(+(+x).toFixed(4)); return /[.e]/.test(s) ? s : s + '.'; };
export const PRE = 'precision highp float;precision highp int;precision highp sampler2D;precision highp sampler3D;precision highp sampler2DArray;precision highp sampler2DShadow;\n';
export const LIGHT0 = {
  glsl: `uniform vec3 uHKey,uHKeyC,uHSky,uHGnd;uniform vec4 uHFog;
  // P=場所 N=面の向き V=目の方向 → d=あたる光（拡散。ぜんぶの灯りの合計） k=いちばん強い灯りの向き kc=その色
  void hLight(vec3 P,vec3 N,vec3 V,out vec3 d,out vec3 k,out vec3 kc){k=normalize(uHKey);kc=uHKeyC;d=mix(uHGnd,uHSky,.5+.5*N.y)+uHKeyC*max(dot(N,k),0.);}
  // R の向きに見える、まわりの明るさ（鉄のうつりこみ）
  vec3 hEnv(vec3 P,vec3 R,float ro){return mix(uHGnd,uHSky,smoothstep(-.3,.5,R.y))+uHKeyC*pow(max(dot(R,normalize(uHKey)),0.),mix(90.,6.,ro))*.8;}
  // さいごの仕上げ（もや）
  vec3 hOut(vec3 c,vec3 P){float f=1.-exp(-distance(P,uCam)*uHFog.w);return mix(c,uHFog.rgb,f);}\n`,
  uniforms: () => ({ uHKey: { value: V3(.45, .75, .60) }, uHKeyC: { value: V3(1.35, 1.25, 1.10) }, uHSky: { value: V3(.60, .66, .74) }, uHGnd: { value: V3(.30, .27, .24) }, uHFog: { value: new THREE.Vector4(.6, .7, .8, 0) } })
};
const POSE = `uniform sampler2D uPose;int gRow;vec4 tx(int i){return texelFetch(uPose,ivec2(i,gRow),0);}
bool pose(vec3 q,vec3 m,out vec3 p,out vec3 n,out vec3 up,out vec4 X){gRow=int(aQ.w+.5)+int(aQ.x+.5)*256;X=tx(${META});up=vec3(0.,1.,0.);if(X.x<.004){p=vec3(0.,-90.,0.);n=up;return false;}
 int i=int(aB.x+.5)*3,j=int(aB.y+.5)*3;mat3x4 M=mat3x4(tx(i),tx(i+1),tx(i+2));if(i!=j){float w=aB.z/255.;M=M*w+mat3x4(tx(j),tx(j+1),tx(j+2))*(1.-w);}p=vec4(q,1.)*M;n=vec4(m,0.)*M;up=vec4(0.,1.,0.,0.)*M;return true;}\n`;
const HEAD = PRE + 'in vec3 position,normal;in vec2 uv;in vec4 aB,aQ;uniform mat4 viewMatrix,projectionMatrix;' + POSE;
const PV = Object.values(PALC), COL = `const vec3 PC[${PV.length}]=vec3[${PV.length}](${PV.map(c => `vec3(${c.map(F1).join(',')})`).join(',')});const float PSC[13]=float[13](${PSC.map(F1).join(',')});
vec3 hx(float v){return pow(vec3(floor(v/65536.),mod(floor(v/256.),256.),mod(v,256.))/255.,vec3(2.2));}
float sl(int s){return tx(${META + 3}+(s>>2))[s&3];}
vec3 pc(int s){return s<${NC}?hx(sl(s)):PC[s-${NC}];}\n`;
const HATF = [9, 1.18, 1.30, 1.24, 1.02, 1.30, 1.24, 0], HATS = [9, 1.42, 1.30, 1.40, 1.58, 1.30, 1.52, 0], VP = HEAD + COL + `const float HF[8]=float[8](${HATF.map(F1).join(',')}),HS[8]=float[8](${HATS.map(F1).join(',')});
// ぼうしの下の髪を、頭にそわせる。h=ぼうしの種類（7=はちまき）
vec3 tuck(vec3 q,int h){vec3 c=vec3(0.,1.616,.007),r=(q-c)/vec3(.1195,.150,.1335);float l=length(r);if(l<1.01)return q;float p=acos(clamp(r.y/l,-1.,1.)),ca=r.z/max(1e-4,length(r.xz)),k;if(h==7){float b=1.10-.16*ca;k=1.-smoothstep(.05,.17,abs(p-b));}else{float L=h==4?mix(HS[4],HF[4],smoothstep(-.2,.9,ca))+.30*max(0.,-ca):mix(HS[h],HF[h],max(0.,ca));k=1.-smoothstep(L-.10,L+.05,p);}return c+(q-c)*mix(1.,min(l,1.035)/l,k);}
invariant gl_Position;out vec3 vP,vU,vN,vC,vH,vD;out vec4 vQ,vB,vE;
void main(){vec3 p,n,h;vec4 X;vP=vU=vN=vC=vH=vD=vec3(0.);vQ=vB=vE=vec4(0.);gRow=int(aQ.w+.5)+int(aQ.x+.5)*256;int ht=int(sl(26)+.5),hs=int(aB.w+.5);vec3 q0=position;if(ht>0&&(hs==1||hs==12||hs==14||hs==7&&aB.x>1.5&&aB.x<2.5))q0=tuck(q0,ht);if(!pose(q0,normal,p,n,h,X)){gl_Position=vec4(0.,0.,-9.,1.);return;}
 int s=int(aB.w+.5),ly=int(aQ.z+.5);vec4 f=tx(${META + 1}),e=tx(${META + 2});vec3 c=pc(s),d=pc(15);float la=${LAY.white}.;vec2 q=uv;vH=h;
 if(ly==4){if(e.x>.5&&s!=10&&(e.y<.5||(e.y<1.5?(s==2||s==11||s==5):s==3))){la=${LAY.pat0 - 1}.+e.x;q=uv*PSC[int(e.x+.5)];}else ly=1;}else if(ly==7){float k=sl(22);if(k>.5){la=${LAY.pat0 - 1}.+k;q=uv*PSC[int(k+.5)];ly=4;d=pc(23);}else ly=1;}
 if(ly==1){la=${LAY.cloth}.;q=uv*5.;}else if(ly==2)la=${LAY.hair}.;else if(ly==3){la=${LAY.siwa}.+floor(f.z+.5);q=clamp(uv,.008,.992);vH=vec3(f.x,f.y,f.w);d=pc(25);vE=vec4(e.z,e.w,X.y,X.z);}else if(ly==5){int m=int(sl(21)+.5);q=(vec2(float(m&3),float(m>>2))+clamp(uv,.03,.97))*.25;la=${LAY.mark}.;d=pc(20);}else if(ly==6){la=${LAY.knit}.;q=uv*5.;}
 vP=p;vN=n;vU=vec3(q,la);vC=c;vD=d;vQ=vec4(float(ly),s==0||s==8||s==${PAL.baby}?1.:s==${PAL.steel}||s==${PAL.kin}?2.:0.,s==${PAL.scr}?1.:0.,X.x);vB=vec4(uv,tx(${META + 10}).w,aQ.y/255.);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FP = L => PRE + `uniform vec3 uCam;uniform float uT;uniform sampler2DArray uPp;in vec3 vP,vU,vN,vC,vH,vD;in vec4 vQ,vB,vE;layout(location=0) out vec4 oC;float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
${L}
vec3 face(vec3 a,vec2 f,vec4 w,vec2 gx,vec2 gy){a=mix(a,a*vec3(1.04,.62,.54),w.g*vH.z);a*=1.-w.b*vec3(.26,.40,.44);a=mix(a,mix(a,vD,.45)*vec3(.80,.86,.92),w.a*vE.w);a=mix(a,a*vec3(.50,.35,.29),w.r);
 float dy=f.y-.4375;if(abs(dy)<.155){float k=mod(vH.x+.25,3.);vec4 t=textureGrad(uPp,vec3(f.x,dy+(floor(k)+.5)/3.,floor((vH.x+.25)/3.)),gx*.7,gy*.7);a=mix(a,t.rgb*t.rgb,t.a);}
 dy=f.y-.71875;if(abs(dy)<.118){float k=mod(vH.y+.25,4.);vec4 t=textureGrad(uPp,vec3(f.x,dy+(floor(k)+.5)/4.,${LAY.mouth}.+floor((vH.y+.25)/4.)),gx*.7,gy*.7);a=mix(a,t.rgb*t.rgb,t.a);}
 vec2 b=vec2((abs(f.x-.5)-.166)*128.,(f.y-.4375)*128.+15.4+vE.x);float o=smoothstep(-1.,9.5,b.x),yc=.030*b.x*b.x+vE.y*(b.x-1.)*.34-1.,th=vE.z*mix(1.,.30,o)*smoothstep(-10.,-6.5,b.x),aa=max(.45,length(gy)*128.*.8);a=mix(a,vD,(1.-smoothstep(th-aa*.5,th+aa,abs(b.y-yc)))*(1.-smoothstep(8.2,10.4,b.x))*smoothstep(-9.6,-7.4,b.x)*.90);return a;}
void main(){
#ifdef FADE
 if(ign(gl_FragCoord.xy)>=vQ.w)discard;
#endif
 int ly=int(vQ.x+.5),kd=int(vQ.y+.5);vec2 gx=dFdx(vU.xy),gy=dFdy(vU.xy);vec4 t=texture(uPp,vU);float ro=vB.w,ht=t.a;vec3 alb=vC;
 if(ly==3)alb=face(vC,vU.xy,t,gx,gy);else if(ly==2){float lw=smoothstep(.12,.55,dot(vC,vec3(.33)));alb=vC*mix(t.rgb,vec3(1.),lw*.35)*mix(mix(.76,.90,lw),mix(1.10,1.03,lw),ro);}else if(ly==4){alb=mix(vC,vD,t.r);alb=mix(alb,vec3(.78,.77,.74),t.g);alb*=.70+.38*t.b;}else if(ly==5)alb=mix(vC*.97,vD,smoothstep(.25,.75,t.r));else if(ly==1||ly==6)alb=vC*t.rgb;
 vec3 V=normalize(uCam-vP),N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 N0=N;float gq=1.-smoothstep(.22,.95,length(fwidth(N)));
#ifndef LITE
 if(ly==1||ly==4||ly==6||ly==5){vec4 fq=texture(uPp,vec3(vB.xy*1.35+vB.zz*3.,${LAY.fold}.));float fk=ly==6?.15:ro>.6?1.:.28,fo=fq.a*fk,h=(ly==5?.5:ht)*.0011;vec2 fg=(fq.xy-.50196)*(255./900.*128.*1.35*.0085)*fk;vec3 dx=dFdx(vP),dy=dFdy(vP),a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a),h1=dFdx(h)+dot(fg,dFdx(vB.xy)),h2=dFdy(h)+dot(fg,dFdy(vB.xy));vec3 g=sign(de)*(h1*a+h2*b);N=normalize((abs(de)+1e-9)*N-g);N=normalize(mix(N0,N,clamp(1.6-length(dx+dy)*60.,0.,1.)));alb*=.90+.16*fo;}
#endif
 float nv=clamp(dot(N,V),0.,1.);vec3 d,k,kc;hLight(vP,N,V,d,k,kc);vec3 H=normalize(k+V);float nh=max(dot(N,H),0.),nl=dot(N,k);vec3 c=alb*d;
 if(kd==2){vec3 R=reflect(-V,N);c=alb*(hEnv(vP,R,ro)*1.15+d*.12)+kc*pow(nh,mix(160.,20.,ro))*.5;}
 else if(kd==1){float lu=dot(d,vec3(.33));c+=alb*vec3(.30,.10,.05)*lu*.17*(1.-nv*.5);c+=alb*kc*vec3(.24,.08,.04)*smoothstep(-.35,.10,nl)*(1.-smoothstep(.05,.45,nl))*.45;c+=kc*(pow(nh,16.)*.026+pow(nh,70.)*.020)+d*pow(1.-nv,4.)*.07;}
 else if(ly==2){vec3 U=normalize(vH),T=U-N*dot(U,N);T/=max(length(T),.12);vec3 L1=normalize(k+vec3(0.,.6,0.)),h1=normalize(L1+V);float j=(t.a-.5)*.46,a1=dot(normalize(T+N*(.10+j)),h1),a2=dot(normalize(T+N*(-.16+j*1.3)),h1),g1=pow(max(1.-a1*a1,0.),46.)*smoothstep(-.25,.35,dot(N,L1)),g2=pow(max(1.-a2*a2,0.),16.)*smoothstep(-.2,.5,dot(N,L1));vec3 s=d+kc*.4;c+=s*(g1*(.04+.30*alb)*gq+g2*alb*.55*(.35+.65*gq));}
 else{float sh=1.-ro;c+=kc*pow(nh,mix(8.,60.,sh))*sh*sh*.30+hEnv(vP,reflect(-V,N),ro)*pow(1.-nv,4.)*sh*.22;c+=(alb*.7+.015)*d*pow(1.-nv,3.)*.50;}
 {float m=max(c.r,max(c.g,c.b));if(m>1.1)c*=(1.1+(m-1.1)/(1.+(m-1.1)*1.1))/m;}
 c+=vC*vQ.z*1.1;oC=vec4(hOut(c,vP),1.);
#ifdef SRGB
 oC.rgb=pow(clamp((oC.rgb*(2.51*oC.rgb+.03))/(oC.rgb*(2.43*oC.rgb+.59)+.14),0.,1.),vec3(1./2.2));
#endif
}`;
const VD = HEAD + `out vec2 vZ;void main(){vec3 p,n,h;vec4 X;vZ=vec2(0.,1.);if(!pose(position,normal,p,n,h,X)||X.x<.4){gl_Position=vec4(0.,0.,-9.,1.);return;}gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);vZ=gl_Position.zw;}`;
// 足もとの、やわらかいかげ。1人に4枚（右足・左足・体・そばに置く物）
const VK = PRE + `in vec3 position;in float aI;uniform mat4 viewMatrix,projectionMatrix;uniform sampler2D uPose;uniform float uKy;out vec3 vK;int gRow;vec4 tx(int i){return texelFetch(uPose,ivec2(i,gRow),0);}vec3 bo(int b,vec3 q){int i=b*3;vec4 v=vec4(q,1.);return vec3(dot(tx(i),v),dot(tx(i+1),v),dot(tx(i+2),v));}
void main(){gRow=int(aI+.5);int k=int(position.z+.5);vec4 A=tx(${META}),F=tx(${META + 10});vK=vec3(0.);if(A.x<.01){gl_Position=vec4(0.,0.,-9.,1.);return;}vec3 c,a;vec2 r;float al;
 if(k<2){int b=k==0?${B.ftL}:${B.ftR};float s=k==0?-.088:.088;c=bo(b,vec3(s,0.,.052));a=bo(b,vec3(s,0.,.30))-c;float h=max(0.,c.y-F.y);r=vec2(.085,.165)*(1.+h*2.2);al=.74/(1.+h*22.);}
 else if(k==2){c=bo(${B.pel},vec3(0.,.80,0.));a=bo(${B.pel},vec3(0.,.80,.3))-c;float h=max(0.,c.y-F.y);r=vec2(.34,.30);al=.34*(1.+.8*smoothstep(.7,.2,h));}
 else{c=bo(${B.wld},vec3(0.,0.,0.));a=bo(${B.wld},vec3(0.,0.,1.))-c;r=vec2(.30,.40);al=c.y<-30.||c.y>F.y+.2?0.:.46;}
 a.y=0.;a=normalize(a+vec3(0.,0.,1e-5));vec3 b=vec3(a.z,0.,-a.x);vec2 q=position.xy;vec3 p=vec3(c.x,F.y+uKy+.0004*float(k),c.z)+b*q.x*r.x+a*q.y*r.y;vK=vec3(q,al*A.x);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);if(al<.004)gl_Position=vec4(0.,0.,-9.,1.);}`;
const FK = PRE + `uniform vec4 uKage;in vec3 vK;layout(location=0) out vec4 oC;void main(){float d=dot(vK.xy,vK.xy),a=max(0.,1.-d);a=a*a*vK.z*uKage.a;oC=vec4(uKage.rgb*a,a);}`;
// pose=骨の絵、arr=模様の重ね。light=灯りの差しかえ。srgb=true なら、そのまま画面に出せる色にして出す
export function hitoMats({ pose, arr, light = LIGHT0, lite = false, srgb = false, shared = {} }) {
  const U = { uPose: { value: pose }, uPp: { value: arr }, uCam: { value: V3() }, uT: { value: 0 }, uKage: { value: new THREE.Vector4(.02, .02, .03, 1) }, uKy: { value: .006 }, ...(typeof light.uniforms === 'function' ? light.uniforms() : light.uniforms), ...shared }, D = {}; if (lite) D.LITE = 1; if (srgb) D.SRGB = 1;
  const raw = (v, f, o = {}, d = D) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: v, fragmentShader: f, uniforms: U, defines: d, side: THREE.DoubleSide, ...o });
  return { U,
    body: raw(VP, FP(light.glsl)), usui: raw(VP, FP(light.glsl), {}, { ...D, FADE: 1 }),
    kage: raw(VK, FK, { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2 }),
    depth: raw(VD, PRE + 'layout(location=0) out vec4 oC;void main(){oC=vec4(1.);}', { colorWrite: false, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 3 }),
    packed: raw(VD, PRE + 'in vec2 vZ;layout(location=0) out vec4 oC;void main(){float d=.5*vZ.x/vZ.y+.5;vec4 r=vec4(fract(d*vec3(16777216.,65536.,256.)),d);r.yzw-=r.xyz*(1./256.);oC=r*(256./255.);}') };
}
