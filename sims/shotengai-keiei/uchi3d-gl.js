// シャッターの向こう：光と材質。物は1つの材質で描く（面の種類＝aM.x。NTより小さい数は模様の番号）
//  先に焼いた光8組×色 ＋ 屋根の色板を通った日の光（影の絵つき） ＋ 部屋ごとの映りこみ
import { THREE, COM, PRE, Core, un, V3, V4 } from './uchi3d-core.js';
import { TX, NT, TS } from './uchi3d-tex.js';
import { uvA } from './uchi3d-e.js';
export const K = { dec: 40, lit: 41, tv: 42, lamp: 43, slat: 44, panel: 45, leaf: 46, sign: 47, fur: 48, water: 49, glow: 50, ghost: 51, cut: 52 };
export const NP = 56;   // 動く部分の数
// 部分の番号：1 シャッター 2 その下の棒 3・4 カーテン 5 猫のしっぽ… 10〜 わけの物・直す時に動く物 WL 開く壁 R 右どなり
export const P = { SH: 1, SB: 2, CL: 3, CR: 4, A: 10, WL: 54, R: 55 };
// 家の寸法（m）。x＝正面から見て右、y＝上、z＝道のほう。正面の壁が z=0
export const H = { W: 2.7, D: 8.2, F1: .36, C1: 2.60, F2: 2.86, C2: 5.14, ZS: -4.6, ZK: -5.95, ZT: -4.2, ZB: -5.95, YD: -10.1, ST: 3.0 };
export const f = n => { const s = String(+(+n).toFixed(5)); return /[.e]/.test(s) ? s : s + '.'; };
const [sx0, sy0, sx1, sy1] = uvA('shut');
// 光の色（uG0〜7）：0 模型を見る灯り（右から） 1 空 2 茶の間の灯り 3 店の灯り 4 台所の灯り 5 シャッターの口からの光 6 2階の奥・屋根うら 7 通りの街灯
export const LIT = COM + `uniform highp sampler2DArray uTex,uNrm;uniform sampler2D uAt,uNz;uniform vec3 uG[8],uRl[6],uRc[6],uRa[6];uniform vec4 uAr,uPl[2];uniform vec3 uPq[2];
// 通りの屋根：乳白の波板に、青・黄・朱の色板。光の来るほうへたどって、どの板を通ったかを見る
vec3 pan(vec2 p){vec2 i=floor(p/vec2(.90,1.0));float r=h21(i*vec2(3.7,7.1)+11.3);vec3 c=vec3(.74,.76,.72);if(r>.80)c=vec3(.16,.50,.86);else if(r>.62)c=vec3(1.05,.74,.14);else if(r>.46)c=vec3(.98,.30,.17);return c;}
vec3 gobo(vec3 P){if(uKey.y<.05)return vec3(1.);float t=(7.3-P.y)/uKey.y;vec2 q=P.xz+uKey.xz*t;if(t<0.||q.y<-.05||q.y>6.1)return vec3(1.);float s=.03+.012*t;vec2 e=abs(fract(q/vec2(.90,1.0)+.5)-.5)*vec2(.90,1.0);float b=smoothstep(.02,.02+s,e.x)*.7+.3;b*=smoothstep(.03,.03+s,e.y)*.75+.25;float w=abs(fract(q.x/2.7+.5)-.5)*2.7;b*=smoothstep(.05,.05+s,w);return pan(q)*b*.80;}
int room(vec3 P){return P.z>-.05||P.z<-${f(H.D + 1.15)}?5:P.y>${f(H.C2 + .1)}?4:P.y>${f(H.F2 - .1)}?(P.z>${f(H.ZT)}?0:3):(P.z>${f(H.ZS)}?1:2);}
// 動く物・人にあたる、部屋の光（焼いた光と同じ明るさになるように）
vec3 dyn(vec3 P,vec3 N){int r=room(P);vec3 l=uRl[r]-P;float d2=dot(l,l);l*=inversesqrt(d2);vec3 c=uRa[r]*(.62+.38*N.y)+uRc[r]*max(dot(N,l)*.72+.28,0.)/(d2+.30);if(r<5)c+=uG[0]*max(N.x*.55+.45,0.)*.62+uG[5]*(r==1?max(N.z*.6+.4,0.)*smoothstep(-5.5,.3,P.z)*.5:0.);else c+=uG[0]*max(N.x*.5+.5,0.)*.7;return c;}
vec3 pls(vec3 P,vec3 N){vec3 c=vec3(0.);for(int i=0;i<2;i++){vec3 l=uPl[i].xyz-P;float d2=dot(l,l),r=uPl[i].w,a=max(0.,1.-d2/(r*r));if(a>0.){c+=uPq[i]*a*a*max(dot(N,l)*inversesqrt(d2)*.7+.3,0.)/(d2+.12);}}return c;}
// 映りこみ
vec3 refl(vec3 P,vec3 R,float ro){int r=room(P);float q=ro*ro*.9+.02;vec3 c=vec3(0.);if(r==5){c=mix(uGnd,uSky,smoothstep(-.3,.5,R.y))*1.1;if(R.y>.03&&P.y<6.2){float t=(7.2-P.y)/R.y;vec2 h=P.xz+R.xz*t;float w=smoothstep(-.4-q*t,.2+q*t,h.y)*smoothstep(6.6+q*t,6.-q*t,h.y);vec3 g=mix(pan(h),vec3(.60,.58,.50),smoothstep(.02,.35,ro));c=mix(c,g*uSky*1.7+g*uKeyC*.10,w);}c+=uG[0]*.35*max(R.x,0.);}else{
 c=uRa[r]*(.9+.7*R.y);vec3 l=uRl[r]-P;float d=length(l);l/=d;float a=max(ro*ro,.03),n=max(dot(R,l),0.);c+=uRc[r]*exp(-(1.-n)*2.2/(a*a*.6+.004))*.22/(a+.12)/(d*.5+.5);
 if(R.z>.02&&(r==0||r==1)){float t=-P.z/R.z;vec2 h=P.xy+R.xy*t;float w=.03+q*t;vec4 b=r==0?vec4(-1.9,3.72,1.5,4.92):vec4(-2.3,0.,2.3,2.3*max(uAr.x,.02));float k=smoothstep(b.x-w,b.x+w,h.x)*smoothstep(b.z+w,b.z-w,h.x)*smoothstep(b.y-w,b.y+w,h.y)*smoothstep(b.w+w,b.w-w,h.y);c+=(r==0?uSky*1.5:uG[5]*1.2)*k;}
 c+=uG[0]*(.55*max(R.x,0.)+.12);}return c;}
vec3 nmp(vec3 N,vec3 P,vec2 uv,vec2 n){vec3 a=cross(dFdy(P),N),b=cross(N,dFdx(P));vec2 s=dFdx(uv),t=dFdy(uv);vec3 T=a*s.x+b*t.x,B=a*s.y+b*t.y;float m=inversesqrt(max(dot(T,T),dot(B,B))+1e-20);return normalize(T*(n.x*m)+B*(n.y*m)+N);}
// E＝その場所にとどく光（焼いた光など）。al 色 ro ざらつき f 正面の反射 mt 金物
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 al,vec3 E,float ro,float f,float ao,float mt){vec3 F0=mix(vec3(f),al,mt),Sp=vec3(0.);float nv=clamp(dot(N,V),0.,1.),nl=dot(N,uKey),a=max(ro*ro,.03),a2=a*a;
 if(nl>0.&&uKeyC.r>.002){float s=shadow(P+N*(uSR.y*(1.4-nl*.8)));if(s>.002){vec3 c=uKeyC*s*nl*gobo(P);E+=c;vec3 H=normalize(uKey+V);float h=max(dot(N,H),0.),q=h*h*(a2-1.)+1.;Sp+=c*min(a2/(3.14159*q*q),12.);}}
 E+=pls(P,N);vec3 F=F0+(max(vec3(1.-ro),F0)-F0)*pow(1.-nv,5.);return al*(1.-.85*mt)*E+refl(P,reflect(-V,N),ro)*F*(.15+.85*ao)*(1.-ro*.45)+Sp*F;}
`;
const VTX = `uniform sampler2D uLA,uLB;uniform vec4 uPt[${NP * 2}],uSh1;uniform float uCt;
vec2 r2(vec2 p,float a){float c=cos(a),s=sin(a);return vec2(c*p.x+s*p.y,-s*p.x+c*p.y);}
// 動く部分。1 シャッター 2 シャッターの下の棒 3・4 カーテン 5〜 場所・向き・大きさ
float part(inout vec3 p,inout vec3 n,int id){if(id==0)return 0.;
 if(id==1||id==2){float y=p.y+uSh1.x,t=${f(2.32)};if(id==1&&y>t)p.z=-.18;p.y=min(y,t);p.z+=uSh1.y*sin(p.x*4.+uSh1.z*40.)*step(p.y,2.2);return 0.;}
 if(id==3||id==4){float e=id==3?-1.96:1.56,k=id==3?1.:-1.,ct=min(uCt,1.),o=ct*(id==3?1.:mix(.35,1.,clamp((uCt-1.)*4.,0.,1.)))*.70,x=(p.x-e)*k;p.x=e+k*x*(1.-o);p.z+=sin(x*46.)*(.012+.020*o)+ct*.02*sin(uTime*3.+p.y*4.);n=normalize(vec3(-cos(x*46.)*(.55+.9*o)*k,0.,n.z));return 0.;}
 vec4 a=uPt[id*2],b=uPt[id*2+1];p=(p-b.xyz)*b.w;p.xz=r2(p.xz,a.w);n.xz=r2(n.xz,a.w);p+=b.xyz+a.xyz;return id==${P.R}?0.:id==${P.WL}?clamp(abs(a.w)*2.,0.,1.):step(.004,abs(a.x)+abs(a.y)+abs(a.z)+abs(a.w)+abs(b.w-1.));}
`;
const HSE_V = PRE + `uniform mat4 viewMatrix,projectionMatrix;uniform float uTime;` + VTX + `in vec3 position;in vec4 aN,aC,aM;in vec2 uv;out vec3 vP,vN,vC,vQ;out vec2 vU;out float vO,vE,vR,vM;out vec4 vA,vB;flat out int vK;flat out int vI;
void main(){vec3 p=position,n=aN.xyz;int id=int(aM.z*255.+.5);vM=part(p,n,id);vP=p;vN=n;vQ=position;vU=uv;vC=aC.rgb*aC.rgb*(aC.rgb*.305306+.682171)+aC.rgb*.012523;vO=aC.a;vE=aM.y*4.;vR=floor(floor(aM.w*255.+.5)*.5)/127.;vK=int(aM.x*255.+.5);vI=id;ivec2 q=ivec2(gl_VertexID&511,gl_VertexID>>9);vA=texelFetch(uLA,q,0);vB=texelFetch(uLB,q,0);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const HSE_F = LIT + `uniform vec4 uWx;uniform float uLv;in vec3 vP,vN,vC,vQ;in vec2 vU;in float vO,vE,vR,vM;in vec4 vA,vB;flat in int vK,vI;
const float TS[${NT}]=float[${NT}](${TS.map(f).join(',')});
vec3 grp(){return uG[0]*vA.x+uG[1]*vA.y+uG[2]*vA.z+uG[3]*vA.w+uG[4]*vB.x+uG[5]*vB.y+uG[6]*vB.z+uG[7]*vB.w;}
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP),al=vC,em=vec3(0.);if(!gl_FrontFacing)N=-N;vec3 N0=N;float ro=.6,fz=.04,ao=vO,mt=0.;int k=vK;
 if(k==${K.lit}){oC=fin(al*vE);return;}
 if(k<${NT}){float s=TS[k];vec2 u=vU/s;vec4 t=texture(uTex,vec3(u,float(k))),m=texture(uNrm,vec3(u,float(k)));al*=t.rgb*t.rgb*1.613;ro=m.w;ao*=mix(1.,m.z,.92);mt=t.a;N=nmp(N,vP,u,(m.xy*2.-1.)*(k==${TX.kawara}?1.5:k==${TX.atile}||k==${TX.conc}?.7:1.));if(k==${TX.cloth}||k==${TX.kasuri}||k==${TX.tatami})fz=.02;}
 else if(k==${K.dec}||k==${K.sign}){vec4 t=texture(uAt,vU);al*=t.rgb*t.rgb*(t.rgb*.3053+.6822)+t.rgb*.0125;ro=.55;if(k==${K.sign})em=al*uG[7]*vE*.8;}
 else if(k==${K.tv}){vec4 t=texture(uAt,vU);em=t.rgb*t.rgb*vE*uLv*(.92+.08*sin(uTime*7.+sin(uTime*3.1)*2.));al=vec3(.02);ro=.12;}
 else if(k==${K.lamp}){vec3 c=vE<1.5?uG[2]:vE<2.5?uG[3]:uG[4];em=al*(c*.34+uSky*.02);ro=.6;}
 else if(k==${K.slat}){float y=vU.y/.075,fy=fract(y);vec4 a=texture(uNz,vec2(vU.x*.31,vU.y*.23)),b=texture(uNz,vec2(vU.x*1.1+.3,vU.y*.30));N=normalize(N+vec3((a.x-.5)*.16,(fy-.42)*.95+(b.y-.5)*.10,0.));float gr=smoothstep(.10,.0,fy)+smoothstep(.93,1.,fy);ao*=1.-.62*gr;al*=(.86+.26*a.y)*(1.-.10*uWx.x);
  vec2 q=(vU-vec2(-1.95,.42))/vec2(3.9,1.62);if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.){vec4 t=texture(uAt,vec2(mix(${f(sx0)},${f(sx1)},q.x),mix(${f(sy1)},${f(sy0)},q.y)));al=mix(al,t.rgb*t.rgb,t.a*(.90-.42*uWx.x*smoothstep(.45,.75,b.x)));}
  float dr=smoothstep(.45,.0,vU.y)*(.5+.7*b.x),ru=smoothstep(.62,.80,a.x*.55+b.y*.35+.30*smoothstep(.5,.0,vU.y))*uWx.x+smoothstep(.72,.95,texture(uNz,vec2(vU.x*1.7,.21)).x)*smoothstep(.2,.7,texture(uNz,vec2(vU.x*3.1,vU.y*.2)).y)*.45*uWx.x;al=mix(al,vec3(.30,.27,.22)*al*1.6,clamp(dr*uWx.x,0.,1.)*.7);al=mix(al,vec3(.36,.17,.075)*(.6+.8*b.w),clamp(ru,0.,1.)*.62);ro=mix(.42,.85,clamp(ru+dr,0.,1.));mt=.25*(1.-clamp(ru+dr*.6,0.,1.));}
 else if(k==${K.panel}){vec3 g=pan(vP.xz+vec2(.0,.0));float w=.80+.20*cos(vU.x*6.2832/.075),dt=texture(uNz,vP.xz*.21).x;vec3 L=uSky*1.35+uKeyC*.36+uG[7]*.10;em=g*L*w*(.72+.42*dt);al=g*.35;ro=.35;}
 else if(k==${K.leaf}){al*=.72+.5*vU.y;ro=.42;em=max(dot(-N,uKey),0.)*uKeyC*gobo(vP)*al*vec3(.6,.9,.2)*.35*shadow(vP);}
 else if(k==${K.fur}){float w=texture(uNz,vU*vec2(7.,2.4)).w,s=texture(uNz,vU*1.6).x;al*=.72+.5*w;N=normalize(N+(vec3(w,texture(uNz,vU*6.+.3).w,s)-.5)*.5);ro=1.;fz=.0;ao*=.75+.4*w;}
 else if(k==${K.glow}){oC=fin(al*vE*(.5+.5*uLv));return;}
 else if(k==${K.cut}){vec4 t=texture(uTex,vec3(vU/${f(TS[TX.ply])},${f(TX.ply)})),m=texture(uNrm,vec3(vU/${f(TS[TX.ply])},${f(TX.ply)}));al*=t.rgb*t.rgb*1.9;ro=.75;ao*=m.z;}
 if(vR>.001)ro=clamp(vR*(k<${NT}?.55+.75*ro:1.),.04,1.);ro=clamp(ro,.05,1.);
 int r=room(vP-N0*.05);vec3 E=mix(grp(),dyn(vP,N0),vM);
 // でこぼこにあたる光の向き：部屋の灯りと、見ている側から
 {vec3 l=normalize(uRl[r]-vP);vec3 d=N-N0;E*=clamp(1.+dot(d,l)*.75+dot(d,V)*.35+dot(d,vec3(0.,1.,0.))*(r==5?.8:.2),.25,1.9);}
 E=(E+uRa[r]*(vM>.5?0.:.34+.10*N.y))*ao;
 oC=fin(lit(vP,N,V,al,E,ro,fz,ao,mt)+em);}`;
const SHD_V = PRE + `uniform mat4 viewMatrix,projectionMatrix;uniform float uTime;` + VTX + `in vec3 position;in vec4 aM;void main(){vec3 p=position,n=vec3(0.,0.,1.);int id=int(aM.z*255.+.5),k=int(aM.x*255.+.5);part(p,n,id);gl_Position=k==${K.panel}?vec4(3.,3.,3.,1.):projectionMatrix*viewMatrix*vec4(p,1.);}`;
const SHD_F = PRE + `out vec4 oC;void main(){oC=vec4(1.);}`;
// 後ろの景色と、模型を置いた台。大きな三角1つで描く
const BG_V = PRE + `in vec3 position;out vec2 vU;void main(){vU=position.xy;gl_Position=vec4(position.xy,.99999,1.);}`;
const BG_F = LIT + `uniform vec3 uBg[4];uniform vec4 uBx,uCr,uCu,uPr;in vec2 vU;
void main(){vec3 F=uFwd.xyz,R=normalize(cross(F,vec3(0.,1.,0.))),U=cross(R,F),d=normalize(F+R*vU.x*uPr.z+U*vU.y*uPr.w);float h=d.y;vec3 c=mix(uBg[1],uBg[0],smoothstep(-.02,.55,h));c+=uBg[3]*exp(-pow(length((vU-vec2(-.35,.25))*vec2(.9,.8)),2.)*1.6);
 float yT=uBx.w;if(h<-.001){float t=(yT-uCam.y)/h;vec3 P=uCam+d*t;vec2 q=abs(P.xz-uBx.xy)-vec2(uBx.z,uCr.x)+.3;float s=length(max(q,0.))+min(max(q.x,q.y),0.)-.3;float sh=1.-.62*exp(-max(s,0.)*1.1)-.28*smoothstep(.35,.0,s);vec4 n=texture(uTex,vec3(P.xz*.32,${f(TX.plank)}));vec3 w=uBg[2]*(.70+.45*n.rgb*n.rgb*1.6);w*=sh;float g=pow(1.-min(-h*1.6,1.),3.);w=mix(w,c,.04+.26*g);c=mix(w,c,smoothstep(22.,64.,t+length(P.xz-uBx.xy)*.9));}
 oC=fin(c);}`;
// 窓のガラス・ほこり・光のすじ・つぶ（重ねて描く）
const GLS_V = PRE + `uniform mat4 viewMatrix,projectionMatrix;uniform float uTime;` + VTX + `in vec3 position;in vec4 aN,aC,aM;in vec2 uv;out vec3 vP,vN;out vec4 vC;out vec2 vU;out float vE;flat out int vK;void main(){vec3 p=position,n=aN.xyz;part(p,n,int(aM.z*255.+.5));vP=p;vN=n;vC=aC;vU=uv;vE=aM.y*4.;vK=int(aM.x*255.+.5);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const DEP = `
#ifndef LITE
uniform sampler2D uDp;uniform vec4 uPr,uPx;float lz(float d){return uPr.x*uPr.y/(uPr.y-d*(uPr.y-uPr.x));}float vis(float s){return smoothstep(-.004,s,lz(texture(uDp,gl_FragCoord.xy/uPx.zw).r)-lz(gl_FragCoord.z));}
#else
float vis(float s){return 1.;}
#endif
`;
const GLS_F = LIT + DEP + `uniform vec4 uGk;in vec3 vP,vN;in vec4 vC;in vec2 vU;in float vE;flat in int vK;
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP);
 if(vK==0){float nv=abs(dot(N,V));if(dot(N,V)<0.)N=-N;float F=.04+.8*pow(1.-nv,5.);vec3 c=refl(vP+N*.06,reflect(-V,N),.05)*F;vec3 t=vC.rgb*vC.rgb;oC=vec4(min(c+t*dyn(vP+N*.06,N)*.05,vec3(6.)),clamp(F+vC.a*.35,0.,1.));}
 else if(vK==1){float a=smoothstep(0.,.18,vU.x)*smoothstep(1.,.82,vU.x)*pow(1.-vU.y,1.4)*smoothstep(0.,.06,vU.y);float n=.75+.5*texture(uNz,vU*vec2(.9,.35)+vec2(uTime*.006,uTime*.003)).x;vec3 c=vE<.5?uSky*.5+uKeyC*.12:uG[5]*.5;oC=vec4(c*a*n*vC.a*uGk.x,0.);}oC*=vis(vK==0?.008:.25);
 #ifdef LITE
 oC.rgb=pow(max(oC.rgb,0.),vec3(.4545))*.8;
 #endif
}`;
const SPR_V = PRE + `uniform mat4 viewMatrix,projectionMatrix;in vec3 position;in vec4 iP,iS,iC;out vec2 vU;out vec4 vC;flat out float vS;void main(){vU=position.xy*2.;vC=iC;vS=iS.w;vec4 c=viewMatrix*vec4(iP.xyz,1.);float a=iP.w,co=cos(a),si=sin(a);vec2 q=position.xy*iS.xy;c.xy+=mat2(co,si,-si,co)*q;gl_Position=projectionMatrix*c;}`;
const SPR_F = LIT + DEP + `in vec2 vU;in vec4 vC;flat in float vS;float hrt(vec2 p){p=p*1.15+vec2(0.,.15);p.x=abs(p.x);float a=p.x*p.x+p.y*p.y-.42;return a*a*a-p.x*p.x*p.y*p.y*p.y*1.2;}
void main(){float r=length(vU),a=0.;int k=int(vS+.5);if(k==0)a=exp(-r*r*4.)-.018;else if(k==1)a=smoothstep(1.,.7,r)*(.55+.45*smoothstep(-.2,.9,length(vU-vec2(-.3,.3))));else if(k==2){float w=abs(r-.80);a=smoothstep(.09,.02,w);}else if(k==3)a=smoothstep(.06,.0,abs(vU.x*vU.y))*exp(-r*r*3.);else if(k==4)a=smoothstep(.02,-.02,hrt(vU));else if(k==5)a=smoothstep(.12,.06,abs(vU.x))*smoothstep(1.,.75,abs(vU.y));else if(k==6)a=smoothstep(1.,.2,r)*.6;a=clamp(a,0.,1.)*vC.a*vis(k==6||k==0?.12:.02);oC=vec4(vC.rgb*a,k==0||k==3?0.:a);
 #ifdef LITE
 oC=vec4(vC.rgb*a,a);
 #endif
}`;
// tr＝式の字を差しかえる道具（時計屋が、ふりこ・針・人形の動きを足すのに使う）
export function mats(v, tr = s => s) {
  const T = THREE, r = (a, b, o) => v._raw(tr(a), tr(b), o), Z = Core.ADD; return {
    house: r(HSE_V, HSE_F), shadow: r(SHD_V, SHD_F, { side: T.DoubleSide, colorWrite: false }), bg: r(BG_V, BG_F, { depthWrite: false, depthTest: true, depthFunc: T.LessEqualDepth }),
    glass: r(GLS_V, GLS_F, { ...Z, side: T.DoubleSide }), spr: r(SPR_V, SPR_F, { ...Z, side: T.DoubleSide })
  };
}
export const uniforms = v => { const a = (n, F) => un(Array.from({ length: n }, F)), one = un(null); return { uNrm: un(null), uNz: un(null), uAt: un(null), uLA: un(null), uLB: un(null), uG: a(8, () => V3()), uRl: a(6, () => V3()), uRc: a(6, () => V3()), uRa: a(6, () => V3()), uPl: a(2, () => V4(0, -50, 0, 1)), uPq: a(2, () => V3()), uPt: a(NP * 2, (_, i) => V4(0, 0, 0, i & 1)), uSh1: un(V4()), uCt: un(.0), uAr: un(V4(.0, 0, 0, 0)), uWx: un(V4(.5, 0, 0, 0)), uLv: un(1), uBg: a(4, () => V3()), uBx: un(V4()), uCr: un(V4()), uCu: un(V4()), uGk: un(V4(1, 0, 0, 0)) }; };
