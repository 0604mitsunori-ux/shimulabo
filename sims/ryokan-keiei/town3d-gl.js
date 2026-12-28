// 温泉街：色の計算（宿・地面・川と海・木・人・湯けむり・光の玉・灯りの地図・空）。灯りは数が多いので、上から見た「灯りの地図」に先に焼いて、どの面もそれを1回読むだけにする
import { THREE, Core, COM, PRE } from './toi3d-core.js';
import { STM_F, SHD, BUMP } from './toi3d-gl.js';

// 面の種類
export const K = { plain: 0, wood: 1, hino: 2, log: 3, rock: 4, conc: 5, pave: 6, shingle: 7, tile: 8, win: 9, paper: 10, lacq: 11, metal: 12, plas: 13, cloth: 14, sign: 15, glass: 16, copper: 17, bath: 18, neon: 19, bark: 20, skirt: 21, ghost: 22, tag: 23 };
// 出し入れの印（aN.w）：.2＝開いている時だけ .4＝閉じた時だけ .6＝新しい宿だけ .8＝にぎわいのある時だけ
export const FL = { open: .2, shut: .4, neu: .6, fes: .8 };
export const NI = 16; // 宿の数（0＝自分）

const UNI = `uniform sampler2D uLM,uGM;uniform vec4 uBx,uI0[${NI}],uI1[${NI}];uniform float uNight,uWet,uFes,uOth,uPros,uDim,uOld;uniform vec3 uLw;
vec2 bx(vec2 p){return (p-uBx.xy)*uBx.zw;}\n`;
const LMP = `
// 灯りの地図：rgb＝光、a＝光×高さ。面の向いているほうを、すこしずらして読む（通りに向いた壁は明るく、裏は暗い）
#ifdef MDL
vec3 lmp(vec3 P,vec3 N){return uLw*(.55+.45*max(N.y*-.4+N.z*.6,0.));}
#else
vec3 lmp(vec3 P,vec3 N){vec4 t=textureLod(uLM,bx(P.xz+N.xz*.75),0.);float l=dot(t.rgb,vec3(.3,.6,.1)),d=P.y-t.a/max(l,1e-4);return t.rgb/(1.+d*d*.16)*(1.-.93*clamp(N.y*1.3,0.,1.)*smoothstep(.0,.7,d));}
#endif
`;
const TC = COM + UNI + LMP + `
vec3 lin(vec3 c){return c*c*(c*.305306+.682171)+c*.012523;}
vec3 shadeT(vec3 P,vec3 N,vec3 V,vec3 alb,float ro,float f,float ao,float wr){
 vec3 amb=mix(uGnd,uSky,N.y*.5+.5)*ao;float nl=dot(N,uKey),w=clamp((nl+wr)/(1.+wr),0.,1.),sh=0.;if(w>0.)sh=shadow(P+N*uSR.y*(1.+.8*(1.-max(nl,0.))));vec3 D=lmp(P,N)*(.40+.60*ao);
 float nv=clamp(dot(N,V),0.,1.),F=f+(max(1.-ro,f)-f)*pow(1.-nv,5.);vec3 H=normalize(uKey+V);float nh=max(dot(N,H),0.),a=max(ro*ro,.015),q=nh*nh*(a*a-1.)+1.;
 return alb*(amb+uKeyC*sh*w+D)+env(reflect(-V,N),ro)*F*ao*(1.-ro*.6)+D*F*(1.-ro)*1.6+uKeyC*sh*F*min(a*a/(3.14159*q*q),24.)*max(nl,0.);}
float ln(float x,float w,float f){return 1.-smoothstep(w,w+f*1.4,abs(x));}
float h1(float x){return fract(sin(x*127.1)*43758.5453);}\n`;

// ---- 宿・家・小物
const STATE = `
// 宿ごとの様子：x＝灯っている部屋の割合 y＝閉じている z＝建ちぐあい w＝光らせる
vec4 stt(int id){vec4 r=vec4(1.,0.,1.,0.);if(id<${NI})r=uI0[id];else if(id<100){float on=clamp(uOth-float(id-16),0.,1.);r=vec4(.72*on,1.-on,1.,0.);}else if(id<130){float on=step(float(id-100)*.05,uPros+.001);r=vec4(on,1.-on,1.,0.);}return r;}\n`;
const SOL_V = PRE + UNI + STATE + `in vec3 position;in vec4 aN,aC,aM;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix,modelMatrix;uniform float uTime,uSnow;out vec3 vP,vN;out vec2 vT;out vec4 vC;flat out vec4 vM,vS;
void main(){vec3 p=position,n=aN.xyz;vec4 m=aM*255.;int k=int(m.x+.5),id=int(m.z+.5);vec4 S=stt(id);float hide=0.,w=aN.w;
 if(w>.1){int f=int(w*5.+.5);if(f==1)hide=step(.5,S.y);else if(f==2)hide=step(S.y,.5);else if(f==3)hide=id<${NI}?step(uI1[id].x,.5):1.;else hide=step(uFes,.5);}
 if(id<${NI}&&S.z<.999){p.y-=(1.-S.z)*uI1[id].y;hide=max(hide,step(S.z,.001));}
 if(k==${K.tile}||k==${K.shingle}||k==${K.copper})p.y+=uSnow*.075*step(.3,n.y);else if(k==${K.skirt}){p.y+=uSnow*.085*m.w/255.;hide=max(hide,step(uSnow,.02));}
 else if(k==${K.cloth}){float v=m.w/255.;p+=vec3(n.x,0.,n.z)*v*v*.05*(sin(uTime*2.1+position.x*3.+position.z*2.)+.5*sin(uTime*1.3+position.x*7.));}
#ifdef MDL
 p=(modelMatrix*vec4(p,1.)).xyz;n=normalize(mat3(modelMatrix)*n);
#endif
 vP=p;vN=n;vT=uv;vC=aC;vM=m;vS=S;gl_Position=hide>.5?vec4(3.,3.,3.,1.):projectionMatrix*viewMatrix*vec4(p,1.);}`;
const SOL_F = TC + `uniform highp sampler2DArray uTex,uNrm;uniform sampler2D uSg;in vec3 vP,vN;in vec2 vT;in vec4 vC;flat in vec4 vM,vS;` + BUMP + `
void main(){vec3 P=vP,V=normalize(uCam-P),N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 G=N,Px=dFdx(P),Py=dFdy(P);vec2 Tx=dFdx(vT),Ty=dFdy(vT),fw=abs(Tx)+abs(Ty);int k=int(vM.x+.5);vec3 a=vC.rgb,em=vec3(0.);float ao=vC.a,ro=.85,F=.03,wr=0.,L=-1.,ns=.6,hg=.5,e=vM.y/63.75;vec2 sc=vec2(1.);
 if(k==1){L=0.;sc=vec2(.95,.30);ns=.5;}else if(k==2){L=1.;sc=vec2(.8,.28);ro=.65;ns=.35;}else if(k==3||k==20){L=2.;sc=vec2(1.4,.42);}else if(k==4){L=3.;sc=vec2(.40);ns=1.;ro=.9;}else if(k==6){L=5.;sc=vec2(.44);ns=1.3;ro=.86;}else if(k==7){L=7.;sc=vec2(.46);ns=1.2;ro=.92;}
 vec2 q=vT*sc,qx=Tx*sc,qy=Ty*sc;float LL=max(L,0.);vec4 t0=texture(uTex,vec3(q,LL)),n0=texture(uNrm,vec3(q,LL)),z=textureLod(uTex,vec3(P.xz*.13+vec2(P.y*.07,-P.y*.09),8.),1.);
 if(L>=0.){a*=t0.rgb*1.12;hg=t0.a;ao*=n0.z;N=bump(N,Px,Py,qx,qy,(n0.xy*2.-1.)*ns);}
 a=lin(a);
 if(k==8){ // かわら：たての丸みと、横の段
  float r=vT.x/.19,fd=clamp(1.5-fw.x/.19*2.4,0.,1.),c=cos(r*6.2832),y=fract(vT.y/.27),fy=clamp(1.5-fw.y/.27*2.4,0.,1.);float id=h1(floor(r)+floor(vT.y/.27)*17.3);a*=.80+.30*z.x+(.22*id-.11)*fd*fy;a*=mix(1.,.62+.42*(c*.5+.5),fd);a*=1.-.42*smoothstep(.80,.99,y)*fy;N=bump(G,Px,Py,Tx,Ty,vec2(sin(r*6.2832)*.62*fd,-.18*fy*smoothstep(.55,1.,y)));ro=.42;F=.05;float mo=smoothstep(.55,.72,z.y+.10*(1.-fd));a=mix(a,vec3(.055,.075,.022),mo*.35);
 }else if(k==17){float r=vT.x/.52,s=abs(fract(r)-.5),f=fw.x/.52;a*=.78+.45*z.x;a*=1.-.35*(1.-smoothstep(.02,.03+f,s));N=bump(G,Px,Py,Tx,Ty,vec2((smoothstep(.0,.05,s)*smoothstep(.12,.05,s))*sign(fract(r)-.5)*.6*clamp(1.3-f*3.,0.,1.),0.));ro=.5;F=.06;}
 else if(k==5){vec4 s=textureLod(uTex,vec3(vT*vec2(.60,.085)+.3,8.),0.);a*=.86+.26*z.x;a*=1.-.34*smoothstep(.50,.78,s.x)-.10*s.w;ro=.9;}
 else if(k==13){vec4 s=textureLod(uTex,vec3(vT*vec2(.5,.10),8.),1.);a*=.92+.14*z.x;a*=1.-.16*smoothstep(.55,.8,s.x);ro=.92;}
 else if(k==9){ // 窓。uv.x＝ますの数、uv.y＝0〜1。rd＝0 障子 1 ガラス 2 店さき 3 大広間
  float ty=floor(vM.w/64.),pi=floor(vT.x),occ=vS.x;vec2 u=vec2(vT.x-pi,vT.y);float rm=floor(pi*.5),h=h1(rm*7.13+vM.w*1.77+vM.z*3.31+floor(P.y*1.7)*5.9),on=smoothstep(h-.03,h+.03,occ),h2=h1(h*91.7);vec3 wc=mix(vec3(1.,.47,.15),vec3(1.,.70,.36),h2);vec2 c=vec2((vT.x-(rm*2.+1.))*.5,u.y-.62);float gl=.50+.85*exp(-dot(c,c)*3.2),fx=min(fw.x,1.),fy=min(fw.y,1.),fr=max(max(ln(u.x,.055,fx),ln(1.-u.x,.055,fx)),max(ln(u.y,.045,fy),ln(1.-u.y,.05,fy)));
  if(ty<.5){float ks=clamp(1.35-fx*7.,0.,1.),bd=1.-smoothstep(.20,.20+fy*1.4+.002,u.y),la=max(max(ln(u.x-.35,.012,fx),ln(u.x-.65,.012,fx)),max(ln(u.y-.40,.010,fy),max(ln(u.y-.58,.010,fy),ln(u.y-.76,.010,fy))))*ks;fr=max(fr,la);vec3 wd=a*.55;a=mix(vec3(.60,.55,.45)*mix(1.,.55,uNight),wd,max(fr,bd));em=wc*on*gl*(1.-fr*.86)*(1.-bd*.93);ro=.9;}
  else if(ty<1.5){vec3 wd=a*.7;float cu=smoothstep(.30,.36,abs(u.x-.5))*step(.3,h2);a=mix(vec3(.022,.030,.036),wd,fr);em=mix(wc,vec3(1.,.80,.56),.45)*on*(1.-fr)*(gl*(.55+.45*smoothstep(.0,.5,u.y))+cu*.35);ro=mix(.10,.7,max(fr,on*.6));F=.05;}
  else if(ty<2.5){vec2 g=vec2(vT.x*3.,u.y*3.4),gi=floor(g),gf=fract(g);float hh=h1(gi.x*3.7+gi.y*17.1+vM.z);vec3 gd=mix(vec3(1.,.62,.28),mix(vec3(1.,.28,.16),mix(vec3(.45,.85,.65),vec3(1.,.90,.70),step(.5,fract(hh*5.))),step(.4,fract(hh*3.))),.55);float it=step(u.y,.62)*smoothstep(.0,.12,gf.x)*smoothstep(1.,.88,gf.x)*step(gf.y,.45+.4*hh);a=mix(vec3(.03,.028,.026),a*.6,fr);on=smoothstep(.45,.55,occ);em=on*(1.-fr)*(vec3(1.,.66,.34)*(.40+.75*u.y)*mix(1.,.45,it)+gd*it*.42);ro=.18;}
  else{on=smoothstep(.25,.30,occ);a=mix(vec3(.03),a*.7,fr);em=vec3(1.,.66,.32)*on*(1.-fr)*(.75+.55*exp(-abs(fract(vT.x*.5)-.5)*5.)*smoothstep(.2,.9,u.y));ro=.2;}
  em*=mix(.10,1.55,uNight)*max(e,.25)*(1.+.25*vS.w);if(uNight<.5)a*=1.-on*.0;}
 else if(k==22){float pi=floor(vT.x),h=h1(pi*3.7+vM.w*2.3+floor(P.y*1.7)*7.1),h2=h1(h*57.3);vec2 u=vec2(vT.x-pi,vT.y);float fx=min(fw.x,1.),fy=min(fw.y,1.),fr=max(max(ln(u.x,.05,fx),ln(1.-u.x,.05,fx)),max(ln(u.y,.045,fy),ln(1.-u.y,.05,fy)));vec4 cr=textureLod(uTex,vec3(vec2(pi*.37+u.x*.32,floor(P.y*1.7)*.29+u.y*.3),8.),0.);float old=smoothstep(.02,.25,vS.x),hole=smoothstep(.50,.56,cr.x+(h-.5)*.45),on=smoothstep(h-.03,h+.03,vS.x);vec3 dk=mix(vec3(.030,.036,.040)+.05*cr.w*h2,vec3(.004,.004,.005),hole);dk=mix(dk,vec3(.16,.14,.11)*(.6+.6*cr.y),step(.80,h2));a=mix(mix(dk,vec3(.022,.030,.036),old),a*.7,fr);em=mix(vec3(1.,.55,.22),vec3(1.,.74,.42),h2)*on*(1.-fr)*(.55+.55*u.y)*mix(.10,1.55,uNight);ro=mix(.5,.12,(1.-hole)*(1.-fr));F=.05;}
 else if(k==10){float on=vM.z<${NI}.?(1.-vS.y)*smoothstep(.0,.2,vS.x+.2):1.-vS.y;a=lin(vC.rgb);em=a*vec3(1.,.72,.46)*e*mix(.10,1.55,uNight)*on;a*=.75;ro=.9;}
 else if(k==11){ro=.28;F=.05;a*=.9+.2*z.y;}else if(k==12){a*=.7;ro=.38;F=.45;}
 else if(k==14){vec4 s=textureGrad(uSg,vT,Tx,Ty);a=mix(a,lin(s.rgb/max(s.a,.01)),s.a);ro=.95;F=.02;wr=.45;em=a*uNight*.22*(1.-vS.y);}
 else if(k==15||k==23){vec4 s=textureGrad(uSg,vT,Tx,Ty);vec3 bg=a;a=mix(bg,lin(s.rgb/max(s.a,.01)),s.a);ro=.6;em=a*e*mix(.05,1.,uNight)*(1.-vS.y);}
 else if(k==16){a=vec3(.02,.028,.032);ro=.08;F=.06;}
 else if(k==18){vec2 n=textureLod(uNrm,vec3(P.xz*.5+uTime*.03,9.),0.).xy*2.-1.;N=normalize(vec3(n.x*.3,1.,n.y*.3));a=lin(vec3(.52,.76,.72))*(.5+.5*z.x);ro=.12;F=.04;em=a*.05*uNight;}
 else if(k==19){em=a*e*mix(.12,1.,uNight)*(1.-vS.y);a*=.4;}
 else if(k==21){a=vec3(.80,.87,.94);wr=.35;ro=.7;}
 // 苔
 if(k==4||k==6||k==7){float m=smoothstep(.50,.72,z.y+(G.y-.6)*.30+(hg-.5)*.25);a=mix(a,mix(vec3(.030,.050,.012),vec3(.10,.13,.03),hg),m*.6);}
 // 閉じた宿は、色があせて暗い
 a=mix(a,vec3(dot(a,vec3(.3,.5,.2)))*vec3(.92,.96,1.)*.72,vS.y*step(vM.z,${NI}.-.5)*.6);
 if(uSnow>.01&&k!=9&&k!=10&&k!=14&&k!=19&&k!=18){float s=uSnow*smoothstep(.42,.70,G.y+(hg-.5)*.18+(z.x-.5)*.22);a=mix(a,vec3(.80,.87,.94)*(.93+.12*z.x),s);ro=mix(ro,.75,s);N=normalize(mix(N,G,s*.85));ao=mix(ao,max(ao,.85),s);wr=mix(wr,.35,s);}
 vec3 c=shadeT(P,N,V,a,ro,F,ao,wr)+em;
 c*=mix(1.,.42,uDim*(1.-vS.w)*step(vM.z,${NI}.-.5));c+=vS.w*a*vec3(1.,.70,.40)*(.10+.25*uNight);
 oC=fin(haze(c,P));}`;

// ---- 地面。GM＝R 石畳 G 土の道 B 家のまわりの暗さ A 岩のまわりのあわ（水の所）
const GRD_V = PRE + `in vec3 position,normal;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP,vN;void main(){vP=position;vN=normal;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const GRD_F = TC + `uniform highp sampler2DArray uTex,uNrm;uniform vec3 uGr[4];in vec3 vP,vN;` + BUMP + `
void main(){vec3 P=vP,V=normalize(uCam-P),G=normalize(vN),N=G,Px=dFdx(P),Py=dFdy(P);vec4 g=texture(uGM,bx(P.xz)),z=textureLod(uTex,vec3(P.xz*.047,8.),0.),z2=textureLod(uTex,vec3(P.xz*.31,8.),0.);
 vec2 q=P.xz*.34,r=P.xz*.62;vec4 t=texture(uTex,vec3(q,4.)),n=texture(uNrm,vec3(q,4.)),t2=texture(uTex,vec3(r,5.)),n2=texture(uNrm,vec3(r,5.));
 float pv=smoothstep(.35,.65,g.r+(t2.a-.5)*.35),ea=smoothstep(.30,.70,g.g+(z2.w-.5)*.5)*(1.-pv);
 // 土と、草・落ち葉（季節の色）。平らな町なかは土が多く、山は草が多い
 float hl=min(smoothstep(.35,2.2,P.y)+smoothstep(.95,.80,G.y),1.),tk=t.a;t.a=mix(.5,t.a,mix(.38,1.,hl));t.rgb=mix(vec3(dot(t.rgb,vec3(.33))),t.rgb,mix(.5,1.,hl));float gk=smoothstep(.34,.86,z.y+(z2.w-.5)*.34+(t.a-.5)*.25+hl*.55-(1.-g.b)*.35-.24*(1.-min(hl,1.)));vec3 so=lin(vec3(.52,.46,.39))*(.50+.70*t.a+.28*z2.w)*(.90+.18*z2.x)*(.94+.12*z.x),gr=mix(uGr[0],uGr[1],clamp(z2.w*.7+t.a*.6-.2,0.,1.))*(.45+.85*t.a)*mix(1.,.62,smoothstep(1.2,4.5,P.y));vec3 a=mix(so,gr,gk*.88);a=mix(a,lin(t.rgb)*1.05,.22*(1.-ea)+.20*hl);a=mix(a,lin(vec3(.42,.35,.28))*(.65+.7*z2.w),ea*.85);
 a=mix(a,lin(t2.rgb)*vec3(1.02,1.,.96)*1.02,pv);float hg=mix(t.a,t2.a,pv),ro=mix(.95,.72,pv),ao=mix(n.z,n2.z,pv)*mix(.30,1.,g.b);N=bump(G,Px,Py,mix(Px.xz*.34,Px.xz*.62,pv),mix(Py.xz*.34,Py.xz*.62,pv),mix((n.xy*2.-1.)*.8,(n2.xy*2.-1.)*1.1,pv));
 float wt=max(uWet,.35*uNight)*pv*(1.-hg*.6);a*=1.-.35*wt;ro=mix(ro,.24,wt);
 if(uSnow>.01){float s=uSnow*smoothstep(.36,.66,G.y+(hg-.5)*.16+(z2.x-.5)*.25)*(1.-pv*smoothstep(.45,.95,g.r+(z2.y-.5)*.9)*.80)*(1.-ea*.35);a=mix(a,vec3(.80,.87,.95)*(.92+.14*z2.x),s);ro=mix(ro,.7,s);N=normalize(mix(N,G,s*.75));ao=mix(ao,max(ao,mix(.45,1.,g.b)),s);}
 vec3 c=shadeT(P,N,V,a,ro,mix(.02,.045,pv),ao,uSnow*.25);oC=fin(haze(c,P));}`;

// 沖の海の色（空の絵と、水面の両方で使う）
const SEA_G = `vec3 seaC(float az,float e0,vec4 sn,vec3 sc0,float nz){vec3 sc=mix(uE1*.55+uFog.rgb*.4,uE0*.8+uFog.rgb*.25,smoothstep(0.,-.12,e0));return sc+sc0*exp(-abs(az-sn.x)*9.)*.30*sn.w*(.4+.6*nz);}\n`;
// ---- 水：川・海・湖。vF＝(流れの向き x,z, 岸からの遠さ, 流れにそった長さ)、vL＝横の位置
const WTR_V = PRE + `in vec3 position;in vec4 aF;in float aL;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP;out vec4 vF;out float vL;void main(){vP=position;vF=aF;vL=aL;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const WTR_F = TC + `uniform highp sampler2DArray uTex,uNrm;uniform sampler2D uRef;uniform mat4 uRM;uniform vec4 uWk;uniform int uN6;uniform vec3 uWA,uWS;in vec3 vP;in vec4 vF;in float vL;
uniform vec4 uSun;uniform vec3 uSC;uniform float uSea;
${SEA_G}vec2 nn(vec2 q){return texture(uNrm,vec3(q,9.)).xy*2.-1.;}
void main(){vec3 P=vP,V=normalize(uCam-P);vec2 F=normalize(vF.xy+1e-5),X=vec2(-F.y,F.x);float d=vF.z,s=vF.w,t=uTime;vec4 g=texture(uGM,bx(P.xz));vec2 n;float fo=0.,st=0.;
 if(uWk.x>.5){ // 流れる川
  float v=uWk.y*mix(.55,1.,smoothstep(0.,1.6,d));vec2 q=vec2(vL,s);vec2 a=q*vec2(.55,.26)-vec2(0.,t*v*.26),b=q*vec2(1.25,.52)-vec2(.3,t*v*.52*1.18);vec4 t1=texture(uTex,vec3(a,9.)),t2=texture(uTex,vec3(b,9.));vec2 m=nn(a)*.62+nn(b)*.5;st=t1.b*.55+t2.b*.45;n=X*m.x+F*m.y*.8;
  float wk=g.a;fo=smoothstep(.52,.95,(wk*1.25+.34*smoothstep(.45,.0,d))*(.45+.95*t2.g)+.55*wk*smoothstep(.55,.75,st)+smoothstep(.70,.86,st)*.45*uWk.y);
 }else{vec2 q=P.xz;n=nn(q*.10+vec2(t*.010,t*.006))*.50+nn(q*.27+vec2(-t*.020,t*.015))*.42+nn(q*.71+vec2(t*.05,-t*.03))*.26;vec4 t2=texture(uTex,vec3(q*.35+vec2(t*.02,0.),9.));st=t2.b;float w=fract(d*.16+t*.060+(t2.a-.5)*.35);fo=uWk.z*(smoothstep(.30,.0,d+(t2.g-.5)*.4)*.9+smoothstep(.10,.0,abs(w-.5))*smoothstep(4.2,.4,d)*.55*t2.g*2.);fo=smoothstep(.30,.9,fo+g.a*.7*t2.g);}
 float A=uWk.w;vec3 N=normalize(vec3(n.x*A,1.,n.y*A));
 // 底：浅い所は石が見える
 float dp=uWk.x>.5?smoothstep(.0,1.7,d):smoothstep(.0,5.,d);vec3 bd=lin(textureLod(uTex,uWk.x>.5?vec3(P.xz*1.35+n*.09,5.):vec3(P.xz*.45+n*.05,4.),1.8).rgb)*(.55+.75*textureLod(uTex,vec3(P.xz*.23,8.),0.).x);float sh=shadow(P);vec3 lg=mix(uGnd,uSky,.9)+uKeyC*sh*.85,D=lmp(P+vec3(0.,.5,0.),vec3(0.,1.,0.));
 float pl=(.10+dp*1.15)*(1.+.6*(1.-V.y));vec3 c=bd*(lg+D)*exp(-uWA*pl*2.4)+uWS*(lg*.62+D*.55)*(1.-exp(-uWA.bgr*pl*vec3(1.1,1.5,1.3)))*(.75+.5*st);
 // 映りこみ：たてに長くのびる
 vec4 rp=uRM*vec4(P,1.);vec2 u=rp.xy/rp.w;float ig=ign(gl_FragCoord.xy)-.5;vec2 k=vec2(n.x*mix(.030,.013,uNight),n.y*.085)*A*2.2;vec3 rf=vec3(0.),sk=vec3(0.);
 for(int i=0;i<uN6;i++){float f=(float(i)+.5+ig*.14)/6.-.5;vec2 w=u+k*(1.+f*.6)+vec2(k.x*.3*f,f*uGrade.w*.075);w=1.-abs(1.-abs(w));rf+=min(textureLod(uRef,w,mix(1.7,2.1,uNight)+1.5*smoothstep(.10,.0,w.y)).rgb,vec3(6.));if(uNight>.4){vec2 z=u+vec2(k.x*.9+n.x*.012*f,k.y*.6+(f+ig*.03)*.30);z=1.-abs(1.-abs(z));sk+=max(min(textureLod(uRef,z,3.8).rgb,vec3(5.))-.16,0.)*(1.-abs(f)*1.7);}}rf=rf/6.+sk*.36*uNight;
#ifdef LITE
 rf=pow(rf,vec3(2.2))/max(uExp,.1);
#endif
 { // 夕方：足もとの水に、空の青と看板の赤がまだらに出ないように、色をおさえる
  float du=smoothstep(.3,.7,uNight)*(1.-smoothstep(.85,1.,uNight));rf=mix(rf,vec3(dot(rf,vec3(.32,.50,.18)))*vec3(1.06,.97,1.04),du*(uWk.x>.5?.12+.62*smoothstep(.26,.56,V.y):.16+.50*smoothstep(.14,.42,V.y)));}
 float nv=clamp(dot(N,V),0.,1.),Fr=.02+.98*pow(1.-nv,5.);Fr=clamp(Fr*mix(1.15,2.2,uNight)+mix(.02,.30,uNight),0.,.95);c=mix(c,rf,Fr*(1.-fo*.8));c+=uKeyC*sh*pow(max(dot(N,normalize(uKey+V)),0.),260.)*4.*(1.-fo);
 fo*=.35+.95*textureLod(uTex,vec3(P.xz*1.7+n*.2,9.),0.).g;c=mix(c,vec3(.80,.88,.88)*(lg*mix(.80,.42,uNight)+D*.9),clamp(fo,0.,1.)*.62);if(uSnow>.5)c*=.94;c=haze(c,P);if(uSea>.5){vec3 q=P-uCam;float l=length(q),e=asin(q.y/l),az=atan(q.x,-q.z);c=mix(c,seaC(az,e,uSun,uSC,textureLod(uTex,vec3(az*14.,e*90.-t*.05,8.),0.).y),smoothstep(55.,190.,l));}oC=fin(c);}`;

// ---- 木：先に描いておいた絵（色と向き）を、カメラに向けた板にはる
const TRE_V = PRE + `in vec3 position;in vec4 iA,iB;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 uCam;uniform vec4 uFwd,uTc[4];uniform float uTime,uShd;uniform vec3 uKey;out vec3 vP;out vec2 vU;flat out vec4 vG;flat out vec3 vR,vF2;
void main(){int ty=int(iB.x+.5);float cl=uTc[ty/4][ty%4];if(cl<0.){gl_Position=vec4(3.,3.,3.,1.);return;}vec3 f=uShd>.5?normalize(vec3(uKey.x,0.,uKey.z)+1e-4):normalize(vec3(uCam.x-iA.x,0.,uCam.z-iA.z));vec3 R=vec3(f.z,0.,-f.x),U=normalize(vec3(0.,1.,0.)-f*(uShd>.5?0.:.22));float h=iA.w;vec2 e=vec2(position.x*step(.5,fract(iB.y*13.))*2.-position.x,position.y);float sw=e.y*e.y*.035*h*(sin(uTime*.9+iA.x*.35+iA.z*.2)+.4*sin(uTime*2.3+iB.y*30.));vec3 p=iA.xyz+R*(e.x*h+sw)+U*(e.y-.03)*h;vP=p+f*h*.12;vU=(vec2(mod(cl,8.),floor(cl/8.))+vec2(position.x+.5,position.y)*vec2(.99)+.005)*vec2(.125,.25);vG=vec4(iB.y,iB.z,position.x<0.?-1.:1.,step(.5,fract(iB.y*13.))*2.-1.);vR=R;vF2=f;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const TRE_F = TC + `uniform sampler2D uTa,uTn;uniform vec3 uTA[8],uTB[8];in vec3 vP;in vec2 vU;flat in vec4 vG;flat in vec3 vR,vF2;
void main(){vec4 t=texture(uTa,vU);float a=t.a;
#ifdef LITE
 if(a<.42)discard;
#else
 a=clamp((a-.40)/max(fwidth(t.a),.05)+.5,0.,1.);if(a<.05)discard;
#endif
 t.rgb/=max(t.a,.03);vec4 n=texture(uTn,vU);vec3 m=n.xyz/max(n.a,.03)*2.-1.;vec3 N=normalize(vR*m.x*vG.w+vec3(0.,1.,0.)*(m.y+.12)+vF2*m.z);int g=int(vG.y+.5);vec3 c=mix(uTA[g],uTB[g],clamp(t.g*.55+fract(vG.x*7.7)*.75-.15,0.,1.))*(.22+.95*t.r)*(.80+.4*fract(vG.x*3.3));c=mix(c,vec3(.075,.055,.042)*(.5+t.r),smoothstep(.45,.85,t.b));vec3 V=normalize(uCam-vP);float ao=.35+.65*t.r,nl=dot(N,uKey),sh=shadow(vP+uKey*.35),tr=pow(max(dot(-V,uKey),0.),3.);
 float s=uSnow*smoothstep(.30,.80,N.y+(t.r-.5)*.9+.10*fract(vG.x*5.1))*.88;c=mix(c,vec3(.78,.85,.93),s);vec3 k=c*(mix(uGnd,uSky,N.y*.5+.5)*ao+uKeyC*sh*(max(nl*.72+.28,0.)+tr*.9)+lmp(vP,N*.6)*(.55+.45*t.r));k+=mix(uGnd,uSky,N.y*.5+.5)*(.020+.085*pow(1.-clamp(dot(N,V),0.,1.),3.))*ao*(1.-s);
#ifdef LITE
 oC=fin(haze(k,vP));
#else
 oC=vec4(fin(haze(k,vP)).rgb,a);
#endif
}`;
const TRE_S = PRE + `uniform sampler2D uTa;in vec2 vU;out vec4 oC;void main(){if(texture(uTa,vU).a<.42)discard;oC=vec4(1.);}`;
// 木の絵を先に描く：枝（形）と葉（札）。uPs＝0 色 1 向き
const IMW_V = PRE + `in vec3 position;in vec4 aN,aC;uniform mat4 viewMatrix,projectionMatrix;out vec3 vN;out float vB;void main(){vN=(viewMatrix*vec4(aN.xyz,0.)).xyz;vB=aC.r*.9+.15*position.y*.1;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const IMW_F = PRE + `in vec3 vN;in float vB;uniform float uPs;out vec4 oC;void main(){vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;oC=uPs<.5?vec4(vB,.4,1.,1.):vec4(n*.5+.5,1.);}`;
const IML_V = PRE + `in vec3 position;in vec4 iA,iB,iT,iN;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uCn;out vec3 vN;out vec2 vU;flat out vec2 vG;
void main(){float k=iB.z;if(k>uCn.y){gl_Position=vec4(3.,3.,3.,1.);return;}float cl=uCn.x+(uCn.z>.5?floor(fract(k*7.3)*1.999):0.);vec3 T=normalize(iT.xyz),U=normalize(abs(T.y)<.95?vec3(0.,1.,0.)-T*T.y:vec3(1.,0.,0.)-T*T.x),X=normalize(cross(U,T));float c=cos(iB.x),s=sin(iB.x);vec3 X2=X*c+U*s,U2=U*c-X*s;vec3 p=iA.xyz+(X2*position.x+U2*(position.y-.5))*iA.w*uCn.w;vN=(viewMatrix*vec4(normalize(iN.xyz+T*.3),0.)).xyz;vU=(vec2(mod(cl,4.),floor(cl/4.))+vec2(position.x+.5,1.-position.y)*.98+.01)*.25;vG=vec2(k,.30+.70*iT.w*iT.w);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const IML_F = PRE + `uniform sampler2D uLf;uniform float uPs;in vec3 vN;in vec2 vU;flat in vec2 vG;out vec4 oC;void main(){vec4 t=texture(uLf,vU);if(t.a<.40)discard;t.rgb/=t.a;vec3 n=normalize(vN);if(n.z<0.)n.z*=-.5;n=normalize(n);oC=uPs<.5?vec4(clamp((.26+.92*t.r)*vG.y*(.66+.36*n.y),0.,1.),clamp(t.g*.6+vG.x*.4,0.,1.),smoothstep(.55,.9,t.b),1.):vec4(n*.5+.5,1.);}`;
const CPY_F = PRE + `uniform sampler2D uA;in vec2 vU;out vec4 oC;void main(){oC=texture(uA,vU);}`;

// ---- 草・植えこみ・つた（葉の札）
const LEF_V = PRE + UNI + STATE + `in vec3 position;in vec4 iA,iB,iT,iN;uniform mat4 viewMatrix,projectionMatrix;uniform float uTime;uniform vec4 uLN[2],uLD[2];out vec3 vP,vN;out vec2 vU;flat out vec4 vG;
void main(){int g=int(iB.y+.5);float k=iB.z,w=iB.w;bool up=w<.5;float hide=step(uLD[g/4][g%4],k);if(w>.7)hide=max(hide,step(uI1[int(iN.w*127.+.5)].z,k));if(hide>.5){gl_Position=vec4(3.,3.,3.,1.);return;}float cl=uLN[g/4][g%4];if(cl<6.)cl+=floor(fract(k*7.3)*1.999);vec3 T=normalize(iT.xyz),U=up?normalize(vec3(sin(k*40.)*.3,1.,cos(k*30.)*.2)):normalize(abs(T.y)<.95?vec3(0.,1.,0.)-T*T.y:vec3(1.,0.,0.)-T*T.x),X=normalize(cross(U,T));float c=cos(iB.x),s=sin(iB.x);vec3 X2=up?X:X*c+U*s,U2=up?U:U*c-X*s;vec3 p=iA.xyz+(X2*position.x+U2*(up?position.y:position.y-.5))*iA.w;p.x+=(up?position.y:.4)*iA.w*.06*sin(uTime*1.4+iA.x+k*6.);vP=p;vN=normalize(iN.xyz+T*.3);vU=(vec2(mod(cl,4.),floor(cl/4.))+vec2(position.x+.5,1.-position.y)*.98+.01)*.25;vG=vec4(float(g),k,.4+.6*iT.w,0.);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const LEF_F = TC + `uniform sampler2D uLf;uniform vec3 uLA[8],uLB[8];in vec3 vP,vN;in vec2 vU;flat in vec4 vG;
void main(){vec4 t=texture(uLf,vU);float a=t.a;
#ifdef LITE
 if(a<.45)discard;
#else
 a=clamp((a-.42)/max(fwidth(t.a),.03)+.5,0.,1.);if(a<.05)discard;
#endif
 t.rgb/=max(t.a,.02);int g=int(vG.x+.5);vec3 c=mix(uLA[g],uLB[g],clamp(t.g*.75+vG.y*.4-.08,0.,1.))*(.35+.75*t.r)*vG.z;c=mix(c,vec3(.06,.04,.028),smoothstep(.55,.9,t.b));vec3 N=normalize(vN),V=normalize(uCam-vP);float s=uSnow*smoothstep(.2,.7,N.y)*.8;c=mix(c,vec3(.78,.85,.93),s);float nl=dot(N,uKey);vec3 k=c*(mix(uGnd,uSky,N.y*.5+.5)+uKeyC*shadow(vP+uKey*.2)*max(nl*.7+.3,0.)+lmp(vP,N*.5));
#ifdef LITE
 oC=fin(haze(k,vP));
#else
 oC=vec4(fin(haze(k,vP)).rgb,a);
#endif
}`;

// ---- 人：道の線（絵に入れた点の列）にそって歩く。aM.x＝体の部分
const MAN_V = PRE + UNI + `in vec3 position;in vec4 aN,aM;in vec4 iA,iB,iC;uniform mat4 viewMatrix,projectionMatrix;uniform highp sampler2D uPth;uniform float uTime,uCrowd,uCool,uSnow;uniform vec3 uYk[8];out vec3 vP,vN,vK;flat out vec2 vE;
void main(){int k=int(aM.x*255.+.5);if(iB.z>uCrowd){gl_Position=vec4(3.,3.,3.,1.);return;}vec3 p=position,n=aN.xyz,o;float yw,ph=0.,hide=0.;if(iC.w>-9.){o=iC.xyz;yw=iC.w;if(iB.w>.5){if(p.y<.42&&k!=1&&k!=0&&k!=10){float f=clamp((.42-p.y)/.42,0.,1.);p=vec3(p.x,.30-max(f-.55,0.)*.62,.06+min(f,.55)*.62);}else p.y-=.12;}}
 else{int r=int(iA.x+.5);vec4 h=texelFetch(uPth,ivec2(0,r),0);float f=fract(iA.y+uTime*iA.z/max(h.x,1.))*125.;int i=int(f);vec3 a=texelFetch(uPth,ivec2(i+1,r),0).xyz,b=texelFetch(uPth,ivec2(i+2,r),0).xyz;vec3 d=b-a;yw=atan(d.x,d.z);o=mix(a,b,fract(f))+normalize(vec3(-d.z,0.,d.x)+1e-5)*iA.w;ph=uTime*iA.z*9.+iB.x*40.;float e=f/125.;hide=step(.988,e)+step(e,.012);p*=.35+.65*smoothstep(.012,.035,min(e,1.-e));float sw=sin(ph);if(k==4)p.z+=sw*.10,p.y+=max(cos(ph),0.)*.035;if(k==5)p.z-=sw*.10,p.y+=max(-cos(ph),0.)*.035;if(k==2&&p.y<.3)p.z+=sw*.03*sign(p.x);p.y+=abs(cos(ph))*.012;p.x+=sin(ph)*.008;}
 float ty=fract(iB.x*7.7);if(k==10)hide=max(hide,step(.52,ty));if(k==6||k==7)hide=max(hide,max(step(.34,fract(iB.x*13.1)),step(uNight,.5)));if(k==8)hide=max(hide,step(uSnow*.8,fract(iB.x*5.3)));if(k==9)hide=max(hide,step(uCool,fract(iB.x*3.9)));
 float c=cos(yw),s=sin(yw),z=iB.y;p=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s)*z;n=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);vP=o+p;vN=n;int q=int(fract(iB.x*3.3)*7.99);vec3 y=uYk[q],y2=uYk[(q+3)%8];vE=vec2(0.);
 vK=k==0?vec3(.62,.40,.28):k==1||k==10?mix(vec3(.018,.014,.013),vec3(.30,.29,.28),step(.86,fract(iB.x*21.))):k==2?y:k==3?y2*.9+.03:k<=5?vec3(.10,.06,.04):k==6?vec3(.06,.04,.03):k==7?vec3(1.,.62,.28):k==8?mix(vec3(.50,.05,.04),vec3(.85,.82,.74),step(.5,ty)):mix(vec3(.028,.040,.075),vec3(.12,.05,.035),step(.5,fract(iB.x*17.)));if(k==7)vE.x=4.6*uNight;else vE.y=uNight;gl_Position=hide>.5?vec4(3.,3.,3.,1.):projectionMatrix*viewMatrix*vec4(vP,1.);}`;
const MAN_F = TC + `in vec3 vP,vN,vK;flat in vec2 vE;void main(){vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 c=vK*(mix(uGnd,uSky,N.y*.5+.5)*1.1+uKeyC*shadow(vP+uKey*.1)*max(dot(N,uKey)*.8+.2,0.)+lmp(vP,N)*(1.05+.55*vE.y)+vec3(.075,.060,.050)*vE.y)+vK*vE.x;oC=fin(haze(c,vP));}`;

// ---- 湯けむり。iA＝もとの場所と種類、iE＝(番号, 位相, 寿命, 大きさ)、iF＝(のぼる速さ, 濃さ, 散らばり, 宿の番号)
const STM_V = PRE + UNI + `uniform vec3 uCam,uKey,uKeyC,uSky,uGnd;uniform float uTime2;in vec3 position;in vec4 iA,iE,iF;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uSt,uWnd;out vec2 vU;out vec3 vK,vA,vB;out vec4 vZ;flat out vec2 vC;
void main(){float ty=iA.w,sd=iE.x,lf=iE.z,T=uTime2/lf+iE.y,k=fract(T),cy=floor(T);vec4 r=fract(sin(vec4(sd*91.7+cy*17.3,sd*37.1+cy*5.7,sd*53.3+cy*29.1,sd*11.9+cy*41.7))*43758.55);float sz=iE.w,op=iF.y,sp=iF.z;vec3 o=iA.xyz+vec3((r.x-.5)*sp,0.,(r.y-.5)*sp);if(ty>.5&&ty<1.5)op*=uWnd.w;if(iF.w<15.5)op*=uI0[int(iF.w+.5)].z*(1.-uI0[int(iF.w+.5)].y);
 float h=iF.x*lf*(k*.75+.25*k*k);vec3 w=vec3(uWnd.x+.25*sin(uTime2*.23+iA.x*.2),0.,uWnd.z);o+=vec3(0.,h,0.)+w*(k*k*lf*.40)+vec3(sin(k*5.+sd*60.),0.,cos(k*4.+sd*31.))*.10*k*sz;float s=sz*(.38+1.25*sqrt(k));op*=smoothstep(0.,.14,k)*pow(1.-k,1.3)*uSt.x;if(op<.002){gl_Position=vec4(3.,3.,3.,1.);return;}
 float an=(r.z-.5)*2.2+(k-.5)*(r.w-.5)*1.2,ca=cos(an),sa=sin(an);vec2 e=position.xy*s*vec2(1.,ty>.5&&ty<1.5?.5:1.15);vec2 e2=ty>.5&&ty<1.5?e:vec2(e.x*ca-e.y*sa,e.x*sa+e.y*ca);if(ty>.5&&ty<1.5){ca=1.;sa=0.;}vec4 q=viewMatrix*vec4(o,1.);q.xyz+=vec3(e2,0.);gl_Position=projectionMatrix*q;vZ=vec4(-q.z,s*.5,op,0.);
 vec3 kl=(viewMatrix*vec4(uKey,0.)).xyz;kl.xy=vec2(kl.x*ca+kl.y*sa,-kl.x*sa+kl.y*ca);vA=uKeyC*uSt.y;vC=vec2(floor(fract(sd*7.7)*4.),0.);vK=kl;vU=position.xy;vec4 lt=textureLod(uLM,bx(o.xz),1.5);float ly=lt.a/max(dot(lt.rgb,vec3(.3,.6,.1)),1e-4);vB=uSky*.75+uGnd*.25+lt.rgb*uSt.z/(1.+(o.y-ly)*(o.y-ly)*.045);}`;

// ---- 光の玉・柱・輪・しずく（いろいろな合図を、1回で描く）。iP＝場所と回す角 iS＝(横,たて,向き,形) iC＝色と濃さ
const SPR_V = PRE + `in vec3 position;in vec4 iP,iS,iC;uniform mat4 viewMatrix,projectionMatrix;out vec2 vU;out vec4 vC;flat out float vT;
void main(){vec2 e=position.xy;float c=cos(iP.w),s=sin(iP.w);vec4 q;if(iS.z>1.5){vec2 f=vec2(e.x*c-e.y*s,e.x*s+e.y*c)*iS.xy;q=viewMatrix*vec4(iP.x+f.x,iP.y,iP.z+f.y,1.);}else if(iS.z>.5){q=viewMatrix*vec4(iP.x,iP.y+(e.y+.5)*iS.y,iP.z,1.);q.x+=e.x*iS.x;}else{vec2 f=e*iS.xy;q=viewMatrix*vec4(iP.xyz,1.);q.xy+=vec2(f.x*c-f.y*s,f.x*s+f.y*c);}vU=e*2.;vC=iC;vT=iS.w;gl_Position=projectionMatrix*q;}`;
const SPR_F = COM + `in vec2 vU;in vec4 vC;flat in float vT;void main(){int k=int(vT+.5);float r=length(vU),a=0.,b=0.;vec3 c=vC.rgb;
 if(k==0){a=exp(-r*r*5.)*smoothstep(1.,.7,r);}
 else if(k==1){float x=abs(vU.x),y=vU.y*.5+.5;a=(exp(-x*x*14.)*.55+exp(-x*x*140.)*.9)*(1.-y)*smoothstep(0.,.03,y)*(.85+.15*sin(y*26.-uTime*3.));}
 else if(k==2){a=smoothstep(.12,.0,abs(r-.84))*.9+smoothstep(.84,.0,r)*.10;a*=step(r,1.);}
 else if(k==3){vec2 q=abs(vU);a=exp(-r*r*26.)*1.2+exp(-q.x*30.)*exp(-q.y*4.)+exp(-q.y*30.)*exp(-q.x*4.);a*=smoothstep(1.,.6,r);}
 else if(k==4){vec2 q=vU;q.y=q.y*.72-.16;float w=.46*(1.-smoothstep(-.4,.8,q.y))+.02,d=q.y<-.15?length(vec2(q.x,q.y+.15))-.46:abs(q.x)-w*(1.-(q.y+.15)*.9);a=smoothstep(.06,-.02,d)*step(q.y,.62);float hl=smoothstep(.22,.05,length(q-vec2(-.15,.02)));c=c*(.55+.6*smoothstep(-.7,.5,q.y))+hl*vec3(1.,.8,.7)*1.4;b=a*vC.a;}
 else if(k==5){a=smoothstep(1.,.86,max(abs(vU.x),abs(vU.y)));b=a*vC.a;}
 else{a=smoothstep(1.,.75,r)*.9;b=a*vC.a;}
 a*=vC.a;if(a<.003)discard;vec4 z=fin(c*(uOut<.5?1.:1.)*max(1.,1.));oC=uOut<.5?vec4(z.rgb*a,b):vec4(z.rgb*a,max(b,a*.35));}`;

// ---- 灯りの地図を焼く。iP＝(x,y,z,届く半径) iQ＝(強さ, 色の番号, 宿の番号, 種類 0 いつも 1 窓 2 祭り)
const LMB_V = PRE + UNI + STATE + `in vec3 position;in vec4 iP,iQ;uniform float uLk;out vec2 vU;flat out vec4 vC;
void main(){vec4 S=stt(int(iQ.z+.5));int f=int(iQ.w+.5);float a=iQ.x*(f==1?S.x:f==2?uFes:(1.-S.y))*S.z*uLk*(1.+.35*S.w);if(a<.001){gl_Position=vec4(3.,3.,3.,1.);return;}vec3 c=iQ.y<.5?vec3(1.,.50,.19):iQ.y<1.5?vec3(1.,.68,.38):iQ.y<2.5?vec3(.86,.92,1.):vec3(1.,.30,.16);vC=vec4(c*a,iP.y);vU=position.xy*2.;gl_Position=vec4(bx(iP.xz+position.xy*2.*iP.w)*2.-1.,0.,1.);}`;
const LMB_F = PRE + `in vec2 vU;flat in vec4 vC;out vec4 oC;void main(){float d=dot(vU,vU);if(d>1.)discard;float w=(1.-d)*(1.-d)/(1.+9.*d);vec3 c=vC.rgb*w;oC=vec4(c,dot(c,vec3(.3,.6,.1))*vC.w);}`;

// ---- 花びら・もみじ・雪・蛍（カメラのまわりの箱の中を、くり返し落ちる）
const PTL_V = PRE + UNI + LMP + `uniform vec3 uCam,uKeyC,uSky;uniform vec4 uFwd,uPt;uniform float uTime;uniform vec3 uP1,uP2;in vec3 position;in vec4 iE;uniform mat4 viewMatrix,projectionMatrix;out vec2 vU;out vec4 vC;flat out float vT;
void main(){int k=int(uPt.x+.5);float sd=iE.x;vT=uPt.x;if(k==0||iE.y>uPt.y){gl_Position=vec4(3.,3.,3.,1.);return;}float D=uFwd.w;vec3 T=uCam+uFwd.xyz*D*.62,B=vec3(D*1.15,D*.62,D*1.0),o;float s,a=1.,rt=0.;
 if(k==4){o=vec3(iE.z*30.-15.,0.,iE.w*46.-30.);float t=uTime*.17+sd*50.;o+=vec3(sin(t*1.3)*2.+sin(t*2.9+2.)*.6,0.,cos(t*1.1)*2.+sin(t*2.3)*.5);o.y=.3+1.3*(sin(t*.9+sd*9.)*.5+.5);a=smoothstep(.05,.9,sin(uTime*1.4+sd*70.));s=.24;}
 else{float fs=k==3?1.5:k==2?1.25:.95;vec3 u=vec3(iE.z,iE.w-uTime*fs/B.y*(.75+.5*sd),fract(sd*17.31));float t=uTime*(.7+sd)+sd*40.;u.x+=uTime*uPt.z*.02+.010*sin(t*.7);vec3 q=fract(u-T/B+.5)-.5;o=T+q*B;o.x+=.5*sin(t*1.1);o.z+=.35*cos(t*.9);a=smoothstep(.5,.42,max(abs(q.x),max(abs(q.y),abs(q.z))))*smoothstep(.0,.5,o.y+.4);s=uPt.w*(.7+.6*fract(sd*5.7))*(D/46.*.55+.45);rt=t*1.3;}
 vec4 q=viewMatrix*vec4(o,1.);vec2 e=position.xy*2.,f=e;if(k!=3&&k!=4){float c=cos(rt),d=sin(rt);f=vec2(e.x*c-e.y*d,(e.x*d+e.y*c)*(.42+.58*abs(sin(rt*.83+sd*9.))));}q.xy+=f*s;gl_Position=projectionMatrix*q;vU=e;vec3 al=mix(uP1,uP2,fract(sd*9.7));vC=k==4?vec4(vec3(.75,1.,.22)*3.4*a,a):vec4(al*(uSky*.9+uKeyC*.6+lmp(o,vec3(0.,0.,0.))*.8),a*smoothstep(1.5,6.,-q.z));}`;
const PTL_F = COM + `uniform sampler2D uLf;in vec2 vU;in vec4 vC;flat in float vT;void main(){int k=int(vT+.5);float a;vec3 c=vC.rgb;if(k==3){a=smoothstep(1.,.1,dot(vU,vU))*.92;}else if(k==4){float d=length(vU);a=(exp(-d*d*9.)*.42+exp(-d*d*150.))*step(d,1.);vec4 z=fin(c*a);oC=vec4(uOut<.5?c*a:z.rgb*a,a*.15*vC.a);return;}else{float cl=k==1?13.:k==2?12.:14.;vec2 q=vU*.5+.5,b=vec2(mod(cl,4.),floor(cl/4.));vec4 t=texture(uLf,(b+vec2(q.x,1.-q.y))*.25,-.6);a=smoothstep(.35,.65,t.a);c*=.55+.6*t.r;}a*=vC.a;if(a<.01)discard;vec4 z=fin(c);oC=vec4(z.rgb*a,a);}`;

// ---- 花火：夏の夜。iE＝(何発目, 向き, 高さの向き, ばらつき)
const HNB_V = PRE + `in vec3 position;in vec4 iE;uniform mat4 viewMatrix,projectionMatrix;uniform float uTime;uniform vec4 uHb;out vec2 vU;out vec4 vC;
void main(){float b=iE.x,T=uTime/4.6+b*.29,cy=floor(T),t=fract(T)*4.6;vec4 r=fract(sin(vec4(b*91.7+cy*17.3,b*37.1+cy*5.7,b*53.3+cy*29.1,b*11.9+cy*41.7))*43758.55);vec3 C=vec3(uHb.x+(r.x-.5)*uHb.w,uHb.y+(r.y-.5)*5.,uHb.z);float s=.26;vec3 o;vec4 c;vec3 h=r.z<.25?vec3(1.,.30,.16):r.z<.5?vec3(1.,.72,.26):r.z<.75?vec3(.35,.85,1.):vec3(.95,.45,.85);
 if(t<1.1){float k=t/1.1;o=mix(vec3(C.x-1.5,C.y-15.,C.z),C,1.-(1.-k)*(1.-k));if(iE.w>.06){gl_Position=vec4(3.,3.,3.,1.);return;}c=vec4(1.,.75,.40,1.)*1.3;s=.20;}
 else{float q=t-1.1,R=(4.6+r.w*2.)*(1.-exp(-q*2.3));float ph=iE.y*6.2832,y=iE.z*2.-1.,w=sqrt(1.-y*y);R*=iE.w<.35?.55:1.;o=C+vec3(cos(ph)*w,y,sin(ph)*w)*R*(.96+.08*iE.w)-vec3(0.,q*q*.55,0.);float f=smoothstep(3.1,.9,q)*(.55+.45*sin(q*40.+iE.w*90.)*smoothstep(1.2,2.2,q));c=vec4(mix(h,vec3(1.,.9,.7),iE.w<.35?.75:.0)*3.2*f*(1.+5.*exp(-q*7.)),f);}
 vec4 q=viewMatrix*vec4(o,1.);q.xy+=position.xy*2.*s;gl_Position=projectionMatrix*q;vU=position.xy*2.;vC=c;}`;
const HNB_F = COM + `in vec2 vU;in vec4 vC;void main(){float d=length(vU),a=exp(-d*d*14.)+exp(-d*d*4.)*.18;a*=smoothstep(1.,.8,d);if(a<.004)discard;vec4 z=fin(vC.rgb*a);oC=vec4(z.rgb*(uOut<.5?1.:a),0.);}`;

// ---- 空。uSea＝1 なら、地平の下は海
const SKY_V = PRE + `in vec3 position;uniform mat4 uIV;out vec3 vD;void main(){vec4 q=uIV*vec4(position.xy,1.,1.);vD=q.xyz/q.w;gl_Position=vec4(position.xy,1.,1.);}`;
const SKY_F = COM + `uniform highp sampler2DArray uTex;uniform vec4 uSun,uSk,uMt;uniform vec3 uSC,uM1,uM2,uCl;uniform float uSea,uNight;in vec3 vD;
${SEA_G}float nx(vec2 p,int c){return textureLod(uTex,vec3(p,8.),0.)[c];}
float rid(float a,float f,float o){vec2 p=vec2(a*f*.10+o*.37,o*.213);return (nx(p,0)-.5)*2.4+(nx(p*vec2(3.7,1.)+.3,0)-.5)*.65;}
void main(){vec3 d=normalize(vD-uCam);float el=asin(clamp(d.y,-1.,1.))+uSk.x,az=atan(d.x,-d.z);vec3 c=mix(uE1,uE0,smoothstep(-.02,.46,el));c=mix(uE2,c,smoothstep(-.30,.02,el));vec2 s=vec2(az-uSun.x,el-uSun.y);float r=length(s);c+=uSC*(exp(-r*r*18.)*.22+exp(-r*7.)*.30)*uSun.w;
 vec2 q=vec2(az*1.1+uTime*.0015,el*3.2);float cl=nx(q*.42,0)*.72+nx(q*1.3+.3,1)*.28;cl=smoothstep(.50,.80,cl+uSk.y)*smoothstep(-.05,.18,el);c=mix(c,uCl+uSC*exp(-r*3.)*.25*uSun.w,cl*.8);
 if(uSk.z>.01){vec2 g=vec2(az,el)*70.;vec2 i=floor(g),f=fract(g)-.5;float h=h21(i);vec2 o=vec2(h21(i+3.1),h21(i+7.7))-.5;float hb=fract(h*91.),st=smoothstep(.05+.11*hb*hb,.0,length(f-o*.85))*step(.84,h);c+=mix(vec3(.75,.85,1.),vec3(1.,.90,.78),fract(h*37.))*st*(.10+1.1*hb*hb)*(.7+.3*sin(uTime*(1.+h*2.)+h*90.))*uSk.z*smoothstep(-.02,.2,el)*(1.-cl);float md=smoothstep(uSun.z,uSun.z*.95,r);float cr=.82+.30*(nx(s/uSun.z*.35+.5,0)-.5);c=mix(c,uSC*cr*1.5,md*(1.-cl*.6));}
 for(int i=0;i<4;i++){float k=float(i)/3.,h=mix(uMt.x,uMt.y,k)+rid(az,mix(1.4,3.2,k),float(i)*13.7+uMt.z)*mix(uMt.w,uMt.w*.65,k);float tr=nx(vec2(az*mix(9.,5.,k),float(i)*.37),1)*mix(.006,.022,k);float e=smoothstep(.0025,-.0025,el-h-tr);vec3 m=mix(uM1,uM2,k);m*=.70+.60*nx(vec2(az*2.2,el*3.4)*mix(1.,2.,k),1);m=mix(m,vec3(.75,.82,.92)*dot(uE1,vec3(.45))+m,uSnow*.55*smoothstep(h-.09,h,el)*(1.-k*.4));float mi=smoothstep(h-.02,h-.20,el)*mix(.72,.60,k);m=mix(m,uFog.rgb*1.05,mi);c=mix(c,m,e);}
 if(uSea>.5){float e0=el-uSk.x,w=smoothstep(.0015,-.0015,e0);c=mix(c,seaC(az,e0,uSun,uSC,nx(vec2(az*14.,e0*90.-uTime*.05),1)),w);
  // 沖の漁火
  if(uNight>.3){float x=az*26.,i=floor(x),h=fract(sin(i*91.7)*43758.5);float o=length(vec2((fract(x)-.5)*.042,(e0-.0035)*1.1));float l=step(.72,h)*step(abs(az),.62);c+=vec3(1.,.86,.62)*l*(exp(-o*o*90000.)*3.+exp(-o*160.)*.10)*uNight;c+=vec3(1.,.80,.5)*l*w*exp(-abs(fract(x)-.5)*22.)*exp(e0*26.)*.22*uNight;}}
 oC=fin(c);}`;

// ---- 名札・番付の字（最後に、そのまま重ねる）。iP＝(左,上,はば,高さ)px iU＝絵の場所 iC＝(濃さ,明るさ,種類,0)
const LAB_V = PRE + `in vec3 position;in vec4 iP,iU,iC;uniform vec4 uPx;out vec2 vU,vQ;out vec4 vC;void main(){vec2 e=position.xy+.5;vec2 p=iP.xy+vec2(e.x,1.-e.y)*iP.zw;vU=iU.xy+vec2(e.x,1.-e.y)*iU.zw;vQ=e;vC=iC;gl_Position=vec4(p.x*uPx.x-1.,1.-p.y*uPx.y,0.,1.);}`;
const LAB_F = PRE + `uniform sampler2D uLb;in vec2 vU,vQ;in vec4 vC;out vec4 oC;void main(){vec4 t=texture(uLb,vU);if(vC.z>.5){float a=smoothstep(0.,.5,min(vQ.x,1.-vQ.x))*vC.x;oC=vec4(vec3(1.,.80,.50)*a*.9,a*.9);return;}t.rgb*=vC.y;oC=t*vC.x;}`;

export function materials(v) {
  const m = (a, b, o) => v._raw(a, b, o), ADD = Core.ADD, S = { side: THREE.DoubleSide }, off = { polygonOffset: true, polygonOffsetFactor: 1.5, polygonOffsetUnits: 2 }, G = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, depthWrite: false, depthTest: false };
  return {
    sol: m(SOL_V, SOL_F, S), grd: m(GRD_V, GRD_F, {}), wtr: m(WTR_V, WTR_F, S), tre: m(TRE_V, TRE_F, { ...S, alphaToCoverage: !v.lite }), lef: m(LEF_V, LEF_F, { ...S, alphaToCoverage: !v.lite }), man: m(MAN_V, MAN_F, S), sky: m(SKY_V, SKY_F, { depthWrite: false, depthFunc: THREE.LessEqualDepth }),
    spr: m(SPR_V, SPR_F, { ...ADD }), ptl: m(PTL_V, PTL_F, { ...ADD }), hnb: m(HNB_V, HNB_F, { ...ADD }), stm: m(STM_V, STM_F, { ...ADD, depthTest: !!v.lite, depthWrite: false }), lab: m(LAB_V, LAB_F, { ...ADD, depthTest: false }), lmb: m(LMB_V, LMB_F, { ...G }),
    mdl: v._raw(SOL_V, SOL_F, { ...S, defines: { MDL: 1 } }), brd: v._raw(SOL_V, SOL_F, { ...S, defines: { MDL: 1 } }, v.UB), sSol: m(SOL_V, SHD, { ...S, ...off }), sTre: m(TRE_V, TRE_S, { ...S, ...off }),
    imw: m(IMW_V, IMW_F, S), iml: m(IML_V, IML_F, S), cpy: m(PRE + `in vec3 position;out vec2 vU;void main(){vU=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}`, CPY_F, { depthTest: false, depthWrite: false }),
  };
}
