// 湯樋：色の計算（木・石・朱の樋／流れる湯／落ちる湯／湯ぶねの湯／湯けむり／しぶき・花びら・雪・蛍／葉／空と山）
import { THREE, Core, COM, PRE } from './toi3d-core.js';
import { D } from './toi3d-set.js';
const f = (n, k = 4) => { const s = (+n).toFixed(k); return s; };
export const CON = `
const float ZA=${f(D.A0)},ZM=${f(D.A1)},ZB=${f(D.B0)},ZE=${f(D.B1)},YA=${f(D.YA0)},YM=${f(D.YA1)},YB=${f(D.YB0)},YE=${f(D.YB1)},WH=${f(D.H)},TXI=${f(D.TX - .115)},TZA=${f(D.TZ0 + .115)},TZB=${f(D.TZ1 - .115)},TF=${f(D.TF)},TYM=${f(D.TY - .10)};
uniform int uN6;uniform vec4 uL0[6],uL1[6],uL2[6],uL3[6];uniform vec3 uCol[6];uniform vec4 uTub;uniform float uTime2;
float lx(int i,float z){vec4 a=uL0[i];return z<ZM?mix(a.x,a.y,(z-ZA)/(ZM-ZA)):mix(a.y,a.z,(z-ZM)/(ZE-ZM));}
float ly(float z){return z<(ZM+ZB)*.5?mix(YA,YM,(z-ZA)/(ZM-ZA)):mix(YB,YE,(z-ZB)/(ZE-ZB));}
// 上の樋（0）か下の樋（1）か。2つは z が少し重なるので、高さでも分ける
float lob(vec3 p){return p.z>ZM+.03||(p.z>ZB-.03&&p.y<3.38)?1.:0.;}
float lyb(float z,float b){return b<.5?mix(YA,YM,(z-ZA)/(ZM-ZA)):mix(YB,YE,(z-ZB)/(ZE-ZB));}
float ssp(float a,float b,float v){v=clamp((v-a)/(b-a),0.,1.);return v*v*(3.-2.*v);}
float gz(float z){return ${D.ST.map(([z, h]) => `${f(h)}*ssp(${f(z + .1)},${f(z - .1)},z)`).join('+')};}
// 朱の樋の道（上から見た形）。t 0〜1
vec2 chute(int i,float t){vec4 a=uL0[i],b=uL1[i],c=uL3[i];float xl=lx(i,ZM)-a.w,q=1.-t;vec2 A=vec2(lx(i,ZM-.95)-a.w+b.y*.5+.03,ZM-.95),B=vec2(xl+b.y*.5+.02,ZM-.20),C=vec2(xl-c.x*.35,ZM+.18),E=vec2(xl-c.x,ZM+.62+c.y*.4);return A*q*q*q+B*3.*q*q*t+C*3.*q*t*t+E*t*t*t;}
vec2 chuteT(int i,float t){return normalize(chute(i,t+.02)-chute(i,t-.02));}
float chuteY(float t){return mix(YM+.30,YM-.36,t)+.02;}
// よその桶 b 番目の真ん中（x,z）と、ふちの高さ、半径
vec4 oke(int i,float b){vec4 c=uL3[i];vec2 e=chute(i,1.);float r=c.y*(1.-.07*b);return vec4(e.x-(.10+.16*b)*c.z,chuteY(1.)-.30-b*(.30+c.y*.42),e.y+c.y*.72+b*c.y*2.12,r);}
`;
export const LK = `int li(vec4 a){return int(a.x*127.+.5);}int lg(vec4 a){return int(a.z*127.+.5);}`;

// 頂点シェーダー用の光（湯けむり・しぶき・花びらは、粒ごとに1回だけ計算する）
export const COMV = PRE + `
uniform vec3 uCam,uKey,uKeyC,uSky,uGnd;uniform mat4 uSM;uniform float uTime,uExp,uOut,uSnow;uniform vec4 uLp[NL];uniform vec3 uLc[NL];uniform int uNl;
vec3 lampD(vec3 P){vec3 D=vec3(0.);for(int i=0;i<uNl;i++){vec3 l=uLp[i].xyz-P;float d2=dot(l,l),r=uLp[i].w,at=max(0.,1.-d2/(r*r));D+=uLc[i]*at*at/(.35+d2)*(.62+.38*l.y*inversesqrt(d2));}return D;}
`;

// ---- 動かない物（木・石・紙・布・字）。LANE＝樋
const SOL_V = PRE + CON + LK + `in vec3 position;in vec4 aN,aC,aM;in vec2 uv;
#ifdef LANE
in vec4 aL;
#endif
uniform mat4 viewMatrix,projectionMatrix;uniform float uTime,uSnow;out vec3 vP,vN;out vec2 vT;out vec4 vC,vQ;flat out vec4 vM;
void main(){vec3 p=position,n=aN.xyz;vec2 t=uv;vQ=vec4(0.,1.,-1.,-1.);vC=aC;vM=aM*255.;float hide=0.;
#ifdef LANE
 int i=li(aL),g=lg(aL);float sd=aL.y;vec4 a=uL0[i],b=uL1[i],c=uL3[i];float od=aL.w,op=b.w,k=clamp((op-od*.74)/.26,0.,1.),dr=(1.-k)*(1.-k);vQ.w=float(i);
 if(g<4||g==9){float lat=sd*a.w+p.x;p.x=lx(i,p.z)+lat;if(g==1||g==9)t.x+=sd*a.w;float lo=lob(position);vQ.xyz=vec3(lat,p.y-lyb(p.z,lo),1.+lo*.25);if(g==2)hide=step(.004,b.y);if(g==3)hide=step(b.y,.004);}
 else if(g==4){float tt=p.z;vec2 q=chute(i,tt),T=chuteT(i,tt),L=vec2(-T.y,T.x);if(L.x>0.)L=-L;float w=b.y*.5+.022;float yy=p.y;q-=L*(sd*w+p.x);p=vec3(q.x,chuteY(tt)+yy,q.y);n=normalize(vec3(-L.x*n.x,n.y,-L.y*n.x));vQ.xyz=vec3(sd*w,yy,2.);hide=step(b.y,.004);t.x=sd*w;}
 else if(g>=5&&g<=7){vec4 o=oke(i,(aM.w*255.));float ht=.30+c.y*.42;hide=max(step(b.y,.004),step(c.w,(aM.w*255.)+.5));if(g==5){p=vec3(o.x+p.x*o.w,o.y-(1.-p.y)*ht,o.z+p.z*o.w);n=normalize(vec3(n.x,n.y*.6,n.z));t*=o.w;vQ.xyz=vec3(0.,p.y-o.y,3.);}
  else if(g==6){float y1=o.y-ht,y0=gz(o.z)-.15;p=vec3(o.x+p.x*o.w*.94,p.y>.99?y1-(1.07-p.y):mix(y0,y1-.02,p.y),o.z+p.z*o.w*.94);t*=.5;}
  else{float s=max(o.w*1.36,.40);p=vec3(o.x+p.x*s,o.y-ht*.10-(1.-p.y)*s*1.04,o.z+o.w+.075+p.z);n=normalize(n);hide=max(hide,step(.5,abs(c.w-1.-(aM.w*255.))));}}
 else if(g==8){float u=smoothstep(.0,.30,op);p.y+=u*3.4;hide=step(.98,u);}
 if(g!=8&&g!=10){p.y+=dr*1.4;hide=max(hide,step(k,0.));}else if(g==10)hide=step(op,.25);
#endif
#ifdef CLOTH
 {int i=li(aL);float op=clamp((uL1[i].w-.12)/.32,0.,1.),v=aN.w,s=aL.y*127.;p.y=mix(6.60,p.y,op);float tt=uTime*1.15+position.x*1.3+s*.004;float w=sin(tt*1.7)*.5+sin(tt*.71+position.x*2.1)*.6;float A=v*v*(.075+.05*sin(uTime*.23+position.x*.4));p.z+=A*(w+.7)+sin(position.x*13.+tt*2.3)*.016*v+.10*v*v*(1.-op);p.x+=v*.012*sin(tt*1.3+2.);n=normalize(vec3(-cos(position.x*13.+tt*2.3)*.20*v-.10*sin(tt),.12*A,1.));hide=step(op,0.);vQ=vec4(0.,1.,-1.,float(i));}
#endif
 if(int((aM.x*255.)+.5)==14){p.y-=(1.-clamp(uSnow,0.,1.))*max(aN.w,0.)*.5+.012;hide=step(uSnow,.02);}
 vP=p;vN=n;vT=t;gl_Position=hide>.5?vec4(3.,3.,3.,1.):projectionMatrix*viewMatrix*vec4(p,1.);}`;
const BUMP = `
// 模様を読む。x,y の変わり方（gx,gy）は、枝分かれの前に計算しておく
vec4 tx(sampler2DArray t,vec2 q,float L,vec2 a,vec2 b){return textureGrad(t,vec3(q,L),a,b);}
vec3 bump(vec3 N,vec3 dx,vec3 dy,vec2 ux,vec2 uy,vec2 n){vec3 a=cross(dy,N),b=cross(N,dx),T=a*ux.x+b*uy.x,B=a*ux.y+b*uy.y;float m=inversesqrt(max(max(dot(T,T),dot(B,B)),1e-14));return normalize(N+(T*n.x+B*n.y)*m);}
vec4 nz4(vec2 p){return textureLod(uTex,vec3(p,8.),2.);}\n`;
const SOL_F = COM + CON + `uniform highp sampler2DArray uTex,uNrm;uniform sampler2D uSg,uTg;uniform float uWet,uNight,uDim;in vec3 vP,vN;in vec2 vT;in vec4 vC,vQ;flat in vec4 vM;` + BUMP + `
vec3 lin(vec3 c){return c*c*(c*.305306+.682171)+c*.012523;}
void main(){vec3 P=vP,V=normalize(uCam-P),N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 G=N,Px=dFdx(P),Py=dFdy(P);vec2 Tx=dFdx(vT),Ty=dFdy(vT);
#ifdef TUB
 const int k=2;
#else
 int k=int(vM.x+.5);
#endif
 vec3 a=vC.rgb;float ao=vC.a,ro=.85,F=.035,ns=1.,wr=0.,hg=.5,L=-1.;vec3 em=vec3(0.);vec2 sc=vec2(1.);
 if(k==1){L=0.;sc=vec2(1.9,.5);ns=.75;ro=.80;}else if(k==2){L=1.;sc=vec2(1.3,.42);ns=.42;ro=.62;}else if(k==3){L=2.;sc=vec2(2.2,.55);ns=.9;}else if(k==17){L=2.;sc=vec2(1.6,.5);ns=1.5;}else if(k==4){L=3.;sc=vec2(.62);ns=1.25;ro=.9;}else if(k==5){L=4.;sc=vec2(.52);ro=.95;}else if(k==6){L=5.;sc=vec2(.42);ro=.86;}else if(k==7){L=7.;ns=1.2;ro=.92;}else if(k==14){L=11.;sc=vec2(1.1);ns=.45;ro=.7;}
 vec4 z4=nz4(P.xz*.11+P.y*.05),y4=nz4(P.xz*.8+P.y*.3);float nz=z4.x;vec2 q=vT*sc,qx=Tx*sc,qy=Ty*sc;
 vec4 t0=texture(uTex,vec3(q,max(L,0.))),n0=texture(uNrm,vec3(q,max(L,0.)));
 if(L>=0.){vec4 t=t0,n=n0;
#ifndef LANE
  if(k==5){float m=smoothstep(-.35,.35,(4.3-abs(P.x))+(nz-.5)*3.4)*smoothstep(2.6,2.9,P.z)*smoothstep(-.4,.5,5.6-P.z+(nz-.5)*3.);if(m>.01){vec2 r=P.xz*.42;vec4 t2=tx(uTex,r,5.,Px.xz*.42,Py.xz*.42);float b=clamp((m-.5)*3.+.5+(t2.a-t.a)*1.2*step(m,.99),0.,1.);t=mix(t,t2,b);n=mix(n,tx(uNrm,r,5.,Px.xz*.42,Py.xz*.42),b);ro=mix(ro,.84,b);}}
#endif
  a*=t.rgb;hg=t.a;ao*=n.z;N=bump(N,Px,Py,qx,qy,(n.xy*2.-1.)*ns);}
 a=lin(a);if(L>=0.&&k!=14)a*=.80+.42*nz;
 // 苔：石と屋根の上のほう
 if(k==4||k==7||k==3){float m=smoothstep(.52,.70,nz4(P.xz*.35+P.y*.23).x+(G.y-.72)*.42+(hg-.5)*.30)*(k==4?.92:k==7?.55:.35);vec3 mo=mix(vec3(.030,.052,.012),vec3(.105,.140,.030),hg);a=mix(a,mo,m*.85);}
 // 字の札・暖簾・行灯の紙・ぬりもの・金物
 if(k==8||k==9){vec4 t=tx(uTex,vT.yx*vec2(3.1,2.),1.,Tx.yx*vec2(3.1,2.),Ty.yx*vec2(3.1,2.)),s=k==8?textureGrad(uTg,vT,Tx,Ty):textureGrad(uSg,vT,Tx,Ty);vec3 bg=lin(t.rgb*vec3(1.,.96,.90));
#ifdef LANE
  if(vQ.z<-.5&&abs(G.y)>.02)bg=uCol[int(vQ.w+.5)]*.55;
#endif
  a=mix(bg,lin(s.rgb/max(s.a,.01)),s.a);ro=.6;
#ifdef LANE
  if(vQ.z<-.5)a*=mix(1.,.50,uNight);
#endif
 }
 else if(k==15){vec4 s=textureGrad(uSg,vT,Tx,Ty),t=tx(uTex,vT*vec2(14.,7.),10.,Tx*vec2(14.,7.),Ty*vec2(14.,7.));a=lin(s.rgb)*(.55+.6*t.r);ro=.95;F=.02;wr=.35;em=a*uNight*(vec3(1.,.60,.28)*.9*smoothstep(4.9,6.5,P.y)+.05);}
 else if(k==10){a=lin(vec3(.98,.93,.82));float e=vM.y/63.75;em=vec3(1.,.55,.20)*e*mix(.10,1.7,uNight)*(.82+.18*y4.y);ro=.9;}
 else if(k==11){ro=.22;F=.045;
#ifdef LANE
  int i=int(vQ.w+.5);a=uCol[i];if(vM.w>1.5)a*=.86;a*=.86+.28*nz4(vT*vec2(1.4,.6)).y;
#endif
 }else if(k==12){a=lin(vC.rgb)*.7;ro=.38;F=.5;}
#ifdef LANE
 // 樋：湯の当たる所はぬれて光り、水ぎわに湯の花がつく。手数料がぬけた分の底は、かわいて白い
 if(vQ.z>.9&&vQ.z<1.3&&k<=2){int i=int(vQ.w+.5);vec4 b=uL1[i],c=uL2[i];float hw=uL0[i].w,h=vQ.y,fl=smoothstep(.02,.10,c.x);bool lo=vQ.z>1.1;float lf=-hw+(lo?b.y+.03:0.),dp=b.z;float inn=step(abs(vQ.x),hw+.002)*step(-.01,h),nw=nz4(vec2(P.x*.9,P.z*.55)).y-.5,x=vQ.x-lf+nw*.10;
  float wet=inn*fl*smoothstep(-.05,.03,x)*smoothstep(dp+.10,dp+.02,h+nw*.05);a*=mix(1.,.50,wet);ro=mix(ro,.22,wet);
  float cr=inn*smoothstep(.10,.0,abs(h-dp-.012)+nw*.05)*step(.02,h)*smoothstep(-.06,.02,x);if(lo&&b.y>.004){float bare=smoothstep(.03,-.05,x)*step(h,.03);a=mix(a,mix(a,vec3(dot(a,vec3(.35,.5,.15)))*vec3(1.12,1.02,.90),.55)*1.9,bare);ao=mix(ao,max(ao,.8),bare);cr=max(cr,bare*(smoothstep(.085,.0,abs(x+.03))*.95+smoothstep(.035,.0,abs(x+.13+nw*.10))*.62));}
  cr=max(cr,smoothstep(.030,.0,abs(h-WH))*.35*step(.2,h));cr*=.35+.65*smoothstep(-.25,.15,nw);if(cr>.02){vec2 r=vec2(vQ.x+h,P.z)*1.7,rx=vec2(Px.x+Px.y,Px.z)*1.7,ry=vec2(Py.x+Py.y,Py.z)*1.7;vec4 t=tx(uTex,r,6.,rx,ry),n=tx(uNrm,r,6.,rx,ry);float m=smoothstep(.45,.75,cr+(t.a-.5)*.7);a=mix(a,lin(t.rgb)*.92,m);ro=mix(ro,.55,m);N=normalize(mix(N,bump(G,Px,Py,rx,ry,(n.xy*2.-1.)*1.3),m));}
  // すみの暗さ
  ao*=mix(1.,.55,inn*smoothstep(.10,.0,hw-abs(vQ.x))*smoothstep(.14,.0,h));}
#else
#ifdef TUB
 // 湯ぶね：水ぎわと、ふちの外にも湯の花。からの時は、かわいて、ひびが入る
 if(k==2){vec3 d=abs(vec3(P.x,0.,P.z-(TZA+TZB)*.5));float in1=step(d.x,TXI+.004)*step(d.z,(TZB-TZA)*.5+.004)*step(P.y,.985);float lv=uTub.x,nw=nz4(vec2(P.x+P.z,P.y)*.8).y-.5,cr=0.;if(in1>.5){float wet=smoothstep(lv+.10,lv+.01,P.y+nw*.09)*uTub.z;a*=mix(1.,.55,wet);ro=mix(ro,.25,wet);cr=smoothstep(.085,.0,abs(P.y-lv-.02)+nw*.05)*uTub.z+.75*smoothstep(.05,.0,abs(P.y-TYM+.02)+nw*.05);if(P.y<TF+.01){cr=.42*smoothstep(.56,.72,y4.x);vec2 cu=P.xz*vec2(.55,.21)+.1+(y4.xy-.5)*.07;vec4 c1=textureGrad(uTex,vec3(cu,8.),Px.xz*vec2(.55,.21),Py.xz*vec2(.55,.21)),c2=textureGrad(uTex,vec3(cu*2.3+.37,8.),Px.xz*vec2(1.27,.48),Py.xz*vec2(1.27,.48));float ck=max(1.-smoothstep(.04,.17,c1.w),(1.-smoothstep(.0,.12,c2.w))*.7*smoothstep(.40,.6,y4.y))*uTub.w,li=(smoothstep(.06,.18,c1.w)-smoothstep(.18,.36,c1.w))*uTub.w;a=mix(a,vec3(dot(a,vec3(.35,.5,.15)))*vec3(1.12,1.,.84)*1.18,uTub.w*.62);a*=1.+li*.28;float sp=0.;for(int i=0;i<uN6;i++){float on=step(.98,uL2[i].x)*step(uL2[i].y,.5)*step(.6,uL1[i].w);vec2 e=vec2(max(abs(P.x-uL0[i].z)-uL0[i].w*.8,0.),(P.z-ZE-.62)*.75);sp=max(sp,on*smoothstep(.62,.18,length(e)+(y4.x-.5)*.5));}sp*=uTub.w;a=mix(a,a*.05,ck*(1.-sp*.4));a*=mix(1.,.34,sp);ro=mix(ro,.07,sp);N=normalize(mix(N,G,sp*.7));cr*=1.-sp;{vec2 u=vec2(P.x*1.3,P.z*.8-uTime*.45);vec4 w=textureGrad(uTex,vec3(u,9.),Px.xz*vec2(1.3,.8)*1.6,Py.xz*vec2(1.3,.8)*1.6);float fo=smoothstep(.62,1.15,sp*(.30+.9*w.g+.7*w.b));a=mix(a,vec3(.72,.80,.79),fo*.6);}}ao*=.62+.38*smoothstep(0.,.8,P.y);}
  else if(abs(G.y)<.4)cr=.55*smoothstep(.55,.72,nz4(vec2(P.x*.9+P.z*.9,P.y*.10)).x)*smoothstep(.2,.95,P.y)*step(.05,d.z-(TZB-TZA)*.5+.12);
  if(cr>.02){float fl=step(.7,G.y);vec2 r=mix(vec2(P.x+P.z,P.y),P.xz,fl)*1.5,rx=mix(vec2(Px.x+Px.z,Px.y),Px.xz,fl)*1.5,ry=mix(vec2(Py.x+Py.z,Py.y),Py.xz,fl)*1.5;vec4 t=tx(uTex,r,6.,rx,ry);a=mix(a,lin(t.rgb)*.9,smoothstep(.5,.88,cr+(t.a-.5)*.6)*.85);}}
#endif
 // ぬれた石畳
 if(k==4||k==5||k==6){float e=max(abs(P.x)-3.1,max(P.z-3.0,-.6-P.z)),d=max(e,0.);float wt=smoothstep(1.7,.1,d+(nz-.5)*1.6)*step(P.y,.6),ch=smoothstep(.75,.2,abs(P.z-3.32))*step(P.y,.2);wt=max(max(wt,ch),uWet);wt*=mix(1.,.55,smoothstep(.4,.8,hg));a*=mix(1.,.50,wt);ro=mix(ro,.24,wt);N=normalize(mix(N,G,wt*.45));F=mix(F,.05,wt);}
#endif
 // 雪：上を向いた所。湯の近くはとける
 if(uSnow>.01&&k!=14&&k!=10&&k!=8&&k!=9&&k!=15){float rf=step(-10.2,P.z)*step(P.z,-8.05)*step(abs(P.x),4.95)*step(P.y,7.68),hot=0.;
#ifdef LANE
  hot=vQ.z>.9&&vQ.z<1.3?step(abs(vQ.x),uL0[int(vQ.w+.5)].w+.01):vQ.z>1.5?1.:0.;
#else
  hot=smoothstep(.5,-.2,max(abs(P.x)-3.0,max(P.z-3.6,-.5-P.z)))*step(P.y,.6);
#endif
  float s=uSnow*(1.-rf)*(1.-hot)*smoothstep(.52,.72,G.y+(N.y-G.y)*.4+(hg-.5)*.22+(nz-.5)*.25);if(s>.01){vec4 t=tx(uTex,P.xz*.9,11.,Px.xz*.9,Py.xz*.9);a=mix(a,lin(t.rgb),s);ro=mix(ro,.72,s);N=normalize(mix(N,G,s*.8));ao=mix(ao,max(ao,.85),s);wr=mix(wr,.35,s);}}
 if(k==14)wr=.35;
#if defined(LANE)||defined(CLOTH)
 float hi=uL2[int(vQ.w+.5)].w;
#else
 float hi=0.;
#endif
 vec3 c=shade(P,N,V,a,ro,F,ao,wr)+em;
#if defined(LANE)||defined(CLOTH)
 if(hi>.01&&(k==11||k==8)){c+=(k==11?a:vec3(1.,.72,.38)*.35)*hi*.55*(vM.w<1.5?1.:.3);}
 c*=mix(1.,.50,uDim*(1.-hi)*step(-.5,vQ.w));
#endif
 oC=fin(haze(c,P));}`;
// 影の絵：形だけ
const SHD = PRE + `out vec4 oC;void main(){oC=vec4(1.);}`;

// ---- 湯の共通
const WAT = `uniform highp sampler2DArray uTex,uNrm;uniform vec3 uWA,uWS;uniform float uGlow,uDim;
vec3 lin(vec3 c){return c*c*(c*.305306+.682171)+c*.012523;}
float gW(float a){return a*a*(3.-2.*a);}
// 湯そのものの明るさ（中でちらばる光）
vec3 body(vec3 P,float sh){vec3 D_,S_;lamps(P,vec3(0.,1.,0.),normalize(uCam-P),.4,.6,D_,S_);return uWS*(mix(uGnd,uSky,.85)+uKeyC*sh*.55+D_*.62+uGlow);}\n`;
// 樋を流れる湯
const FLO_V = PRE + CON + LK + `in vec3 position;in vec4 aL;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP,vN,vF;out vec4 vW,vE;flat out ivec2 vI;
// vW＝(左のふちから, 右のふちまで, 道のりm, 深さ)  vE＝(道のりの全体での位置, 落ちてくる所からの遠さ, 終わりまで, はば)
void main(){int i=li(aL),g=lg(aL);vec4 a=uL0[i],b=uL1[i],c=uL2[i],e=uL3[i];float u=position.x,t=position.z,hide=step(b.w,.6);vec3 p;float dp=b.z;vN=vec3(0.,1.,0.);vI=ivec2(i,g);
 if(g==0){float z=mix(ZA-.55,ZM+.015,t);float zz=max(z,ZA);float l=-a.w+.012+step(.004,b.y)*(b.y+.045)*smoothstep(ZM-1.0,ZM-.80,z),r=a.w-.012,x=mix(l,r,u*.5+.5);dp*=1.-.42*smoothstep(ZM-.55,ZM,z);p=vec3(lx(i,zz)+x,mix(YA,YM,(z-ZA)/(ZM-ZA))+dp,z);vW=vec4(x-l,r-x,(z-ZA)*1.05,dp);vE=vec4((z-ZA)/(ZE-ZA)*.96,9.,ZM-z,r-l);vF=normalize(vec3((a.y-a.x)/(ZM-ZA),(YM-YA)/(ZM-ZA),1.));vN=normalize(vec3(0.,1.,-(YM-YA)/(ZM-ZA)));}
 else if(g==1){float z=mix(ZB+.05,ZE+.015,t);float l=-a.w+.012+step(.004,b.y)*(b.y+.035),r=a.w-.012,x=mix(l,r,u*.5+.5);dp*=(1.-.42*smoothstep(ZE-.6,ZE,z));p=vec3(lx(i,z)+x,mix(YB,YE,(z-ZB)/(ZE-ZB))+dp,z);vW=vec4(x-l,r-x,(z-ZA)*1.05+1.,dp);vE=vec4((z-ZA)/(ZE-ZA)*.96+.01,(z-ZM-.42),ZE-z,r-l);vF=normalize(vec3((a.z-a.y)/(ZE-ZM),(YE-YB)/(ZE-ZB),1.));vN=normalize(vec3(0.,1.,-(YE-YB)/(ZE-ZB)));}
 else if(g==4){vec2 q=chute(i,t),T=chuteT(i,t),L=vec2(-T.y,T.x);if(L.x>0.)L=-L;float w=b.y*.5+.01,x=u*w;q-=L*x;dp=min(.10,.04+b.y*.16);p=vec3(q.x,chuteY(t)+dp,q.y);vW=vec4(x+w,w-x,t*1.9+3.,dp);vE=vec4(.42+t*.06,9.,(1.-t)*1.9,w*2.);vF=normalize(vec3(T.x,-.32,T.y));hide=max(hide,step(b.y,.004));}
 else{vec4 o=oke(i,position.y);float ht=.30+e.y*.42,fl=clamp(c.z-position.y,0.,1.),r=o.w*mix(.80,.925,fl);p=vec3(o.x+position.x*r,o.y-ht*(1.-mix(.12,.955,fl)),o.z+position.z*r);vW=vec4(position.x*r,position.z*r,r,ht*fl*.9+.02);vE=vec4(.5,position.y,fl,r);vF=vec3(0.);hide=max(max(hide,step(b.y,.004)),max(step(e.w,position.y+.5),step(fl,.004)));}
 vP=p;gl_Position=hide>.5?vec4(3.,3.,3.,1.):projectionMatrix*viewMatrix*vec4(p,1.);}`;
const FLO_F = COM + CON + WAT + `uniform vec3 uCrA;in vec3 vP,vN,vF;in vec4 vW,vE;flat in ivec2 vI;
void main(){int i=vI.x,g=vI.y;vec4 b=uL1[i],c=uL2[i];vec3 P=vP,V=normalize(uCam-P),N;float s=vW.z,dp=vW.w,ed,foam=0.,fr=vE.x,am=c.x;vec2 q;vec3 bot;float ti=uTime;
 if(g<5){if(fr>c.x*1.02||fr<c.y)discard;ed=min(vW.x,vW.y);float w=vE.w;
  float sp=mix(.75,1.55,smoothstep(0.,min(.24,w*.45),ed))*(g==4?.9:1.);q=vec2(vW.x+float(i)*1.37,s);
  // 流れる模様：2つの位相をまぜて、横の速さのちがいで伸びきらないようにする
  float T=ti*.8,p1=fract(T),p2=fract(T+.5),k=abs(p1*2.-1.);float d=sp*1.25;vec2 a1=vec2(q.x*1.05,q.y*.50-d*p1*.5+floor(T)*.37),a2=vec2(q.x*1.05+.43,q.y*.50-d*p2*.5+floor(T+.5)*.37+.5);
  vec4 t1=mix(texture(uTex,vec3(a1,9.)),texture(uTex,vec3(a2,9.)),k);vec2 n1=mix(texture(uNrm,vec3(a1,9.)).xy,texture(uNrm,vec3(a2,9.)).xy,k)*2.-1.;
#ifndef LITE
  vec2 b1=vec2(q.x*2.7,q.y*1.15-d*p1*1.15+floor(T)*.61),b2=vec2(q.x*2.7+.21,q.y*1.15-d*p2*1.15+floor(T+.5)*.61+.5);n1=n1*.85+(mix(texture(uNrm,vec3(b1,9.)).xy,texture(uNrm,vec3(b2,9.)).xy,k)*2.-1.)*.6;
#endif
  // ふちに寄る波と、斜めの波
  float sw=sin((q.x*1.6+s*2.2-ti*2.6)*3.4)*.5+sin((-q.x*1.9+s*2.0-ti*2.4)*4.3)*.4;n1+=vec2(sw*.10,sw*.12);n1.x+=.55*(smoothstep(.07,0.,vW.y)-smoothstep(.07,0.,vW.x));float en=smoothstep(.35,0.,vE.z);n1.y-=en*.5;
  vec3 S=normalize(cross(vN,vF));N=normalize(vN+S*n1.x*.55+vF*n1.y*.45);
  // 底の板（ゆらいで見える）
  vec2 r=n1*dp*.9;vec3 wd=lin(texture(uTex,vec3(vec2((vW.x+r.x)*(i==5?1.3:1.9),(s+r.y)*.5),i==5?1.:0.)).rgb)*(i==5?.62:.50);if(g==4)wd=uCol[i]*.42;
  float ca=t1.r;bot=wd;vec2 l1=vec2(q.x*1.35,q.y*.135-ti*.135*1.35),l2=vec2(q.x*2.9+.37,q.y*.21-ti*.21*1.62);float st=textureLod(uTex,vec3(l1,9.),.0).b*.58+texture(uTex,vec3(l2,9.)).b*.42;
  float Lw0=w*2.1+.30,wb=(t1.a-.5)*.16,u=vW.x/max(w,.01),d1=abs(fract(s/Lw0+u*.5+wb)-.5),d2=abs(fract(s/Lw0-u*.5+.5-wb)-.5),wv=(smoothstep(.15,.0,d1)+smoothstep(.15,.0,d2))*smoothstep(.10,.30,w);N=normalize(N+vF*(smoothstep(.0,.13,d1)*smoothstep(.3,.13,d1)+smoothstep(.0,.13,d2)*smoothstep(.3,.13,d2))*.30*smoothstep(.10,.30,w));
  float land=exp(-max(vE.y-.0,0.)*2.1)*step(vE.y,8.)*smoothstep(-.5,-.05,vE.y+.22);foam=land*1.15;foam+=smoothstep(.055,.0,ed+(t1.a-.5)*.05)*.50;foam+=en*.34;foam+=smoothstep(.0,.06,c.x*1.02-fr<.03?.05:0.)*.8;foam+=smoothstep(.56,.78,st)*.42+wv*.26;
  float fm=mix(t1.g,texture(uTex,vec3(vec2(q.x*2.1,q.y*1.0-d*p1*1.0),9.)).g,.5);foam=smoothstep(.30,.95,foam*(.55+.9*fm)+fm*.18-.06);N=normalize(N+S*(st-.5)*.9);
  vec3 Lw=mix(uGnd,uSky,.9)+uKeyC*shadow(P)*.8;vec3 D_,S_;lamps(P,N,V,.13,.45,D_,S_);float sh=0.;
  bot*=(Lw+D_)*(.55+1.5*ca*smoothstep(.0,.06,dp));float pl=dp*(1.15+.5*(1.-V.y));vec3 tr=exp(-uWA*pl*6.);vec3 bo=uWS*(Lw*.8+D_*.75+uGlow);vec3 cl=bot*tr*1.25+bo*(1.-exp(-pl*vec3(2.7,4.7,4.4)*(.55+.95*st)));cl*=.58+.72*st+.30*wv;
  float nv=clamp(dot(N,V),0.,1.),Fr=.02+.98*pow(1.-nv,5.);vec3 R=reflect(-V,N);cl=mix(cl,env(R,.08),clamp(Fr*1.2+.05,0.,1.));vec3 H=normalize(uKey+V);cl+=uKeyC*pow(max(dot(N,H),0.),120.)*3.2*(1.-foam);cl+=S_*(.05+Fr)*2.6*(1.-foam*.7);
  vec3 fo=vec3(.86,.93,.92)*(Lw*.72+D_*.85+uGlow*.5);cl=mix(cl,fo,foam*.82);cl*=mix(1.,.52,uDim*(1.-c.w));cl+=c.w*(cl*.25+uWS*(.25+1.1*smoothstep(.30,.0,abs(fract(fr*1.1-ti*.42)-.5)))*(dot(Lw+D_,vec3(.17))+.07));oC=fin(haze(cl,P));return;}
 // 桶の中の湯
 float r=length(vW.xy),R0=vW.z;vec2 c0=vec2(0.,-R0*.55),e0=vW.xy-c0;float re=length(e0),A0=exp(-re*3.2/R0*.55);vec2 dr=e0/max(re,1e-3);float ph=re*44.-ti*13.+float(i)*2.+vE.y;vec2 n2=texture(uNrm,vec3(vW.xy*1.5+vec2(ti*.05,-ti*.04)+vE.y*.3,9.)).xy*2.-1.,nn=dr*cos(ph)*A0*.34+n2*.20;N=normalize(vec3(nn.x,1.,nn.y));vec3 Lw=mix(uGnd,uSky,.9)+uKeyC*shadow(P)*.8,D_,S_;lamps(P,N,V,.12,.45,D_,S_);float rr=r/R0;
 vec3 T=refract(-V,N,.75);float wall=(R0-dot(vW.xy,normalize(T.xz+1e-4)))/max(length(T.xz),.05),m=min(dp/max(-T.y,.1),max(wall,.0));float hy=m*-T.y;vec3 wd=vec3(.42,.27,.15)*(.55+.45*step(.04,fract((atan(vW.y+T.z*m,vW.x+T.x*m)/6.2832)*17.)))*(1.-.35*smoothstep(0.,dp,hy));vec3 tr=exp(-uWA*m*2.2);float ca=texture(uTex,vec3(vW.xy*1.1+nn*.12+ti*.03,9.)).r;
 vec3 cl=wd*(Lw+D_)*tr*(.55+ca*1.2)+uWS*(Lw*.8+D_*.75+uGlow)*(1.-exp(-m*vec3(1.7,2.9,2.7)));float Fr=.02+.98*pow(1.-clamp(dot(N,V),0.,1.),5.);cl=mix(cl,env(reflect(-V,N),.06),clamp(Fr*1.3+.05,0.,1.));cl+=S_*(.05+Fr)*2.4;cl+=uKeyC*pow(max(dot(N,normalize(uKey+V)),0.),200.)*5.;
 float fm=texture(uTex,vec3(vW.xy*2.6+dr*(-ti*.10),9.)).g,fo=(smoothstep(.62*R0,.05*R0,re)*1.15+smoothstep(.90,1.,rr)*.55)*(.25+1.3*fm);fo=smoothstep(.30,.95,fo);cl=mix(cl,vec3(.86,.93,.92)*(Lw*.72+D_*.85),fo*.85);cl*=mix(1.,.52,uDim*(1.-c.w));oC=fin(haze(cl,P));}`;

// ---- 落ちる湯
const FAL_V = PRE + CON + LK + `in vec3 position;in vec4 aL;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform float uTime;uniform vec4 uDr;out vec3 vP,vN;out vec4 vA;out vec2 vG;flat out ivec2 vI;
void main(){int i=li(aL),g=lg(aL);vec4 a=uL0[i],b=uL1[i],c=uL2[i],e=uL3[i];float u=position.x,t=position.z,hide=step(b.w,.6),w,vx,h,am=1.;vec3 o,d;vN=vec3(0.,0.,1.);vI=ivec2(i,g);float dp=b.z*.58;
 if(g==0||g==1){float z=g==0?ZM:ZE,l=-a.w+.012+step(.004,b.y)*(b.y+(g==0?.045:.035)),r=a.w-.012;float x=mix(l,r,u*.5+.5);w=r-l;x-=(x-(l+r)*.5)*.10*t;float sl=g==0?(a.y-a.x)/(ZM-ZA):(a.z-a.y)/(ZE-ZM);vx=g==0?1.05:1.25;h=g==0?YM+dp-(mix(YB,YE,(ZM+.42-ZB)/(ZE-ZB))+b.z*.8):YE+dp-uTub.x;float T=sqrt(2.*h/9.8)*1.12;o=vec3(lx(i,z)+x+sl*vx*T*t,g==0?YM+dp:YE+dp,z+vx*T*t);float vy=(g==0?.30:.30)*vx*0.;o.y-=h*(t*t*.86+t*.14);hide=max(hide,step(c.x*1.02,g==0?.50:.985));hide=max(hide,step(g==0?.50:.99,c.y));vN=normalize(vec3(0.,.35*(1.-t),1.));am=c.x;}
 else if(g==2){vec4 k=oke(i,0.);vec2 q=chute(i,1.),T=chuteT(i,1.),L=vec2(-T.y,T.x);if(L.x>0.)L=-L;w=b.y*.92;float y0=chuteY(1.)+.035,y1=k.y-(.30+e.y*.42)*(1.-mix(.12,.955,clamp(c.z,0.,1.)));h=y0-y1;q-=L*u*w*.5*(1.-.25*t);q+=T*.55*sqrt(max(h,.02)*2./9.8)*t;o=vec3(q.x,y0-h*(t*t*.86+t*.14),q.y);vN=normalize(vec3(T.x,.3,T.y));hide=max(hide,max(step(b.y,.004),step(c.x,.47)));}
 else if(g==3){float n=position.y;vec4 k=oke(i,n),m=oke(i,n+1.);float ht=.30+e.y*.42,f1=clamp(c.z-n,0.,1.),f2=clamp(c.z-n-1.,0.,1.);vec2 A=vec2(k.x,k.z),B=vec2(m.x,m.z),T=normalize(B-A),L=vec2(-T.y,T.x);w=clamp(b.y*.8,.05,.26);float y0=k.y+.012,y1=m.y-ht*(1.-mix(.12,.955,f2));h=y0-y1;vec2 q=A+T*k.w*.93+L*u*w*.5*(1.-.3*t)+T*.36*sqrt(max(h,.02)*2./9.8)*t;o=vec3(q.x,y0-h*(t*t*.9+t*.1),q.y);vN=normalize(vec3(T.x,.3,T.y));hide=max(max(hide,step(b.y,.004)),max(step(e.w,n+1.5),step(f1,.985)));}
 else{w=uDr.x*2.;float an=u*1.5708;h=uDr.w;vec3 q=vec3(uDr.y+sin(an)*uDr.x*(1.-.2*t),${f(D.SP[1] - .03)}-uDr.x*.25+cos(an)*uDr.x*.55*(1.-t*.4),${f(D.TZ1 + .335)});float T=sqrt(2.*h/9.8);q.z+=(.55+uDr.z*.9)*T*t+cos(an)*uDr.x*.5*t;q.y-=h*t*t;o=q;vN=normalize(vec3(sin(an),.3,cos(an)));hide=step(uDr.x,.012);}
 vP=o;vA=vec4(u*w*.5,t*max(h,.05),t,w);vG=vec2(h,am);gl_Position=hide>.5?vec4(3.,3.,3.,1.):projectionMatrix*viewMatrix*vec4(o,1.);}`;
const FAL_F = COM + CON + WAT + `in vec3 vP,vN;in vec4 vA;in vec2 vG;flat in ivec2 vI;
void main(){int i=vI.x,g=vI.y;vec3 P=vP,V=normalize(uCam-P),N=normalize(vN);float t=vA.z,w=vA.w,e=min(vA.x+w*.5,w*.5-vA.x);float y=vA.y,sp=uTime*(1.5+1.2*t);vec4 z=textureLod(uTex,vec3(vA.x*.22+float(i)*.31,y*.30-sp*.26,8.),1.5);vec2 q=vec2((vA.x+(z.x-.5)*.30*t+(z.y-.5)*.10)*(.78+.30*z.y)+float(i)*.77+float(g)*.31,y*.36-sp*.40);vec4 s=texture(uTex,vec3(q,9.)),s2=texture(uTex,vec3(q*vec2(2.1,1.7)+.3-vec2(0.,uTime*.12),9.));float st=s.b*.50+s2.b*.30+z.x*.22+.01;vec2 n=texture(uNrm,vec3(q,9.)).xy*2.-1.;N=normalize(N+vec3(n.x*.9,n.y*.35,0.));
 float a=mix(.80,.52,t)+(st-.5)*1.5;a*=smoothstep(0.,.022+.03*t,e+(s.a-.5)*.05*t);a=clamp(a,0.,.97);a*=1.-smoothstep(.62,1.,t)*smoothstep(.62,.36,s2.b*.6+z.y*.5)*.75;a=mix(.92,a,smoothstep(0.,.16,t));float wh=smoothstep(.50,.80,st+t*.20)*.70+smoothstep(.55,1.,t)*.35*s2.g+smoothstep(.05,0.,e)*.20;
 vec3 Lw=mix(uGnd,uSky,.62)+uKeyC*(.35+.65*max(dot(N,uKey),0.))*shadow(P),D_,S_;lamps(P,N,V,.22,.7,D_,S_);float bk=pow(max(dot(-V,uKey),0.),3.);vec3 c=uWS*(Lw*1.05+D_*.95+uGlow*1.25+uKeyC*bk*1.6);c=mix(c,vec3(.88,.95,.94)*(Lw*.95+D_*.95+uKeyC*bk*1.2+uGlow*.5),clamp(wh,0.,1.));float F=.02+.98*pow(1.-clamp(dot(N,V),0.,1.),5.);c+=env(reflect(-V,N),.2)*F*.7+S_*.16;c+=uKeyC*pow(max(dot(N,normalize(uKey+V)),0.),60.)*.8;if(g<4){c*=mix(1.,.52,uDim*(1.-uL2[i].w));}
 vec4 k=fin(haze(c,P));oC=vec4(k.rgb*a,a);}`;

// ---- 湯ぶねの湯
const TUB_V = PRE + CON + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP;void main(){vP=vec3(position.x*TXI,uTub.x,mix(TZA,TZB,position.z));gl_Position=uTub.z<.01?vec4(3.,3.,3.,1.):projectionMatrix*viewMatrix*vec4(vP,1.);}`;
const TUB_F = COM + CON + WAT + `uniform sampler2D uRef;uniform mat4 uRM;uniform vec4 uDr;in vec3 vP;
void main(){vec3 P=vP,V=normalize(uCam-P);float ti=uTime;vec2 n=vec2(0.),x=P.xz;float fo=0.;
 vec2 a=texture(uNrm,vec3(x*.42+vec2(ti*.021,-ti*.017),9.)).xy*2.-1.,b=texture(uNrm,vec3(x*.93+vec2(-ti*.031,ti*.026)+.4,9.)).xy*2.-1.;n+=a*.10+b*.07;
 // 6本の湯が落ちる所から、輪がひろがる
 for(int i=0;i<uN6;i++){vec4 l1=uL1[i],l0=uL0[i],l2=uL2[i];float on=step(.98,l2.x)*step(l2.y,.5)*step(.6,l1.w);if(on<.5)continue;float lf=-l0.w+step(.004,l1.y)*(l1.y+.03),w=l0.w-lf;float h=YE+.1-uTub.x;vec2 c=vec2(l0.z+(lf+l0.w)*.5,ZE+1.25*sqrt(max(2.*h,.02)/9.8)*1.12);vec2 d=x-c;d.x-=clamp(d.x,-w*.40,w*.40);d+=(a-b)*.10;float r=length(d),A=(.10+.30*w)*exp(-r*(1.55-.4*min(w,1.)));vec2 dn=d/max(r,1e-3);float ph=r*17.-ti*8.5+float(i)*1.9+(a.x+b.y)*1.4;n+=dn*cos(ph)*A*.95+dn*cos(ph*.53+1.)*A*.55;fo+=smoothstep(.36+.16*w,.0,r)*.92+smoothstep(1.0,.2,r)*.20;}
 // 栓のうず
 {vec2 d=x-vec2(uDr.y,TZB-.30);float r=length(d),A=uDr.z*exp(-r*3.4)*step(.01,uTub.z);vec2 dn=d/max(r,1e-3);n+=dn*A*.9*smoothstep(0.,.1,r)+vec2(-dn.y,dn.x)*A*.5*sin(atan(d.y,d.x)*3.+r*26.+ti*5.);fo+=A*.35*smoothstep(.25,.0,abs(fract(atan(d.y,d.x)/6.2832*2.+r*2.2+ti*.7)-.5))*smoothstep(.04,.14,r);}
 float ed=min(min(TXI-abs(x.x),x.y-TZA),TZB-x.y);n*=smoothstep(0.,.05,ed)*.8+.2;vec3 N=normalize(vec3(-n.x,1.,-n.y));
 // 湯の中：底と壁の板まで光をのばして、見える所を決める
 vec3 R=refract(-V,N,.75);float dy=uTub.x-TF,t=dy/max(-R.y,.05),tx=(R.x>0.?TXI-x.x:x.x+TXI)/max(abs(R.x),1e-4),tz=(R.z>0.?TZB-x.y:x.y-TZA)/max(abs(R.z),1e-4),m=max(min(t,min(tx,tz)),0.);vec3 H=P+R*m;vec2 q=m==t?H.xz*vec2(1.3,.42):m==tx?vec2(H.y*1.3+.4,H.z*.42):vec2(H.y*1.3,H.x*.42);vec3 wd=lin(texture(uTex,vec3(q,1.)).rgb)*.72;if(m==t){float bd=(H.x+TXI)/(TXI*2.)*9.;wd*=.35+.65*smoothstep(0.,.05,min(fract(bd),1.-fract(bd)));}else wd*=.35+.65*smoothstep(0.,.04,min(fract((H.y-.06)/.295),1.-fract((H.y-.06)/.295)));
 float dd=uTub.x-H.y;vec2 cq=H.xz*.55+n*.1;float ca=min(texture(uTex,vec3(cq+vec2(ti*.02,ti*.013),9.)).r,texture(uTex,vec3(cq*1.13+vec2(-ti*.017,ti*.02)+.3,9.)).r)*2.2;float sh=shadow(P);vec3 D_,S_,D2,S2;lamps(P,N,V,.10,.3,D_,S_);vec3 Lw=mix(uGnd,uSky,.95)+uKeyC*sh*max(uKey.y,.2);
 vec3 tr=exp(-uWA*(m*1.15+dd*.5));vec3 bo=uWS*(Lw*.85+D_*.8+uGlow);vec3 c=wd*(Lw+D_*1.1+uGlow)*(.62+ca*1.25*exp(-dd*1.2)*smoothstep(.02,.42,dd))*tr+bo*(1.-exp(-(m+dd*.4+.10)*vec3(1.05,1.55,1.45)*uWA.x*.62));
 vec4 rp=uRM*vec4(P.x+n.x*.22,P.y,P.z+n.y*.34,1.);vec3 rf=textureLod(uRef,clamp(rp.xy/rp.w,vec2(.002),vec2(.998)),1.1).rgb;float nv=clamp(dot(N,V),0.,1.),F=.02+.98*pow(1.-nv,5.);
#ifdef LITE
 rf=pow(rf,vec3(2.2))/max(uExp,.1);
#endif
 c=mix(c,rf,clamp(F*1.35+.035,0.,1.));c+=S_*(.05+F)*1.9+uKeyC*sh*pow(max(dot(N,normalize(uKey+V)),0.),420.)*9.;
 vec2 fq=x*1.15+n*.25;float fm=texture(uTex,vec3(fq+vec2(0.,-ti*.05),9.)).g*.6+texture(uTex,vec3(fq*2.1+ti*.03,9.)).g*.5;fo+=smoothstep(.05,.0,ed)*.35;fo=smoothstep(.36,1.10,fo*(.22+1.35*fm)+fm*.10);c=mix(c,vec3(.88,.94,.93)*(Lw*.75+D_*.85+uGlow*.5),fo*.78);oC=fin(haze(c,P));}`;

// ---- 湯けむり。1つぶ＝いつもカメラを向く四角。絵の上半分＝右左上下からの明るさ、下半分＝濃さ
const STM_V = COMV + CON + `in vec3 position;in vec4 iE;in vec4 iF;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uSt,uWnd;out vec2 vU;out vec3 vK,vA,vB;out vec4 vZ;flat out vec2 vC;
void main(){float ty=iE.x,sp=iE.y,sd=iE.z,ph=iE.w;float lf=iF.x,T=uTime2/lf+ph,k=fract(T),cy=floor(T);vec4 r=fract(sin(vec4(sd*91.7+cy*17.3,sd*37.1+cy*5.7,sd*53.3+cy*29.1,sd*11.9+cy*41.7))*43758.55);vec3 o;float ls=1.,pw=1.,sz=iF.y,up=iF.z,op=iF.w;
 if(ty<5.5){int i=int(ty+.5);vec4 a=uL0[i],b=uL1[i],c=uL2[i];float z,f;if(sp<.40){z=mix(ZA+1.3,ZM,sp/.40);f=(z-ZA)/(ZE-ZA);o=vec3(lx(i,z)+(r.x-.5)*a.w*1.5,ly(z)+b.z+.05,z);}else if(sp<.52){z=ZM+.30+r.y*.25;f=.5;o=vec3(lx(i,z)+(r.x-.5)*a.w*1.7,ly(ZM+.45)+b.z+.10,z);sz*=1.25;op*=1.5;}else if(sp<.86){z=mix(ZB+.5,ZE,(sp-.52)/.34);f=(z-ZA)/(ZE-ZA);o=vec3(lx(i,z)+(r.x-.5)*a.w*1.5,ly(z)+b.z+.05,z);}else{z=ZE+.45+r.y*.4;f=.98;o=vec3(a.z+(r.x-.5)*a.w*2.2,uTub.x+.12,z);sz*=1.35;op*=1.45;}pw=step(f,c.x)*step(c.y,f)*step(.6,b.w)*(.32+.68*min(a.w/.55,1.));sz*=.62+.6*min(a.w/.5,1.);}
 else if(ty<6.5){o=vec3((r.x*2.-1.)*TXI*.95,uTub.x+.05,mix(TZA+.1,TZB-.1,r.y));pw=smoothstep(.0,.35,uTub.y)*uTub.z;}
 else if(ty<7.5){o=vec3((r.x*2.-1.)*5.2,mix(4.2,8.2,r.y),mix(-9.9,-12.5,r.z));}
 else if(ty<8.5){o=vec3((r.x*2.-1.)*9.,0.,mix(-11.,3.,r.y));o.y=gz(o.z)+.25+r.z*.6;pw=uWnd.w;ls=.22;}
 else{int i=int(sp*6.);float n=floor(r.w*uL3[i].w);vec4 b=oke(i,n);o=vec3(b.x+(r.x-.5)*b.w,b.y,b.z+(r.y-.5)*b.w);pw=step(.004,uL1[i].y)*step(.47,uL2[i].x)*step(n+.1,uL2[i].z);sz*=.6+uL3[i].y;}
 float h=up*lf*(k*.75+.25*k*k);vec3 w=vec3(uWnd.x+.35*sin(uTime2*.31+sd*40.),0.,uWnd.z+.25*cos(uTime2*.27+sd*23.));o+=vec3(0.,h,0.)+w*(k*k*lf*.42)+vec3(sin(k*5.+sd*60.)*.10,0.,cos(k*4.+sd*31.)*.08)*k;float s=sz*(.42+1.15*sqrt(k));op*=smoothstep(0.,.16,k)*pow(1.-k,1.35)*pw*uSt.x;if(op<.002){gl_Position=vec4(3.,3.,3.,1.);return;}
 float an=(r.z-.5)*2.2+(k-.5)*(r.w-.5)*1.2,ca=cos(an),sa=sin(an);vec2 e=position.xy*s;vec2 e2=vec2(e.x*ca-e.y*sa,e.x*sa+e.y*ca);vec4 q=viewMatrix*vec4(o,1.);q.xyz+=vec3(e2,0.);gl_Position=projectionMatrix*q;vZ=vec4(-q.z,s*.55,op,0.);
 vec3 kl=(viewMatrix*vec4(uKey,0.)).xyz;kl.xy=vec2(kl.x*ca+kl.y*sa,-kl.x*sa+kl.y*ca);float bk=max(-kl.z,0.);vA=uKeyC*uSt.y;vC=vec2(floor(fract(sd*7.7)*4.),bk);vK=kl;vU=position.xy;vB=uSky*.72+uGnd*.28+lampD(o)*uSt.z*ls+uSt.w*vec3(.32,.55,.52);}`;
const STM_F = PRE + `out vec4 oC;uniform sampler2D uPuf,uDp;uniform vec4 uPr,uPx;uniform float uOut;in vec2 vU;in vec3 vK,vA,vB;in vec4 vZ;flat in vec2 vC;
#ifdef LITE
uniform float uExp;uniform vec4 uGrade;
#endif
void main(){vec2 q=clamp(vU+.5,.01,.99);vec2 c=vec2((vC.x+q.x)*.25,q.y*.5);float a=texture(uPuf,c).r;if(a<.004)discard;vec4 L=texture(uPuf,c+vec2(0.,.5));float av=dot(L,vec4(.25));vec3 k=vK;float li=max(k.x,0.)*L.r+max(-k.x,0.)*L.g+max(k.y,0.)*L.b+max(-k.y,0.)*L.a+max(k.z,0.)*av*1.1+max(-k.z,0.)*(.25+1.3*(1.-a)*(1.-a));vec3 col=vB*(.62+.70*L.b+.20*av)+vA*li;a*=vZ.z;
#ifndef LITE
 float d=texture(uDp,gl_FragCoord.xy/uPx.zw).r;float z=uPr.x*uPr.y/(uPr.y-d*(uPr.y-uPr.x));a*=smoothstep(0.,vZ.y,z-vZ.x+.02);
#else
 col*=uExp;col=col/(col+.75)*1.1;col=pow(col,vec3(.4545));
#endif
 a*=smoothstep(.4,2.2,vZ.x);oC=vec4(col*a,a);}`;

// ---- しぶき・湯玉（落ちる所）／花びら・もみじ・雪・蛍
const DRP_V = COMV + CON + `in vec3 position;in vec4 iE;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uDr;out vec2 vU;out vec4 vC;
void main(){float ty=iE.x,sd=iE.z;int i=int(ty+.5);bool dr=ty>5.5;if(dr)i=0;vec4 a=uL0[i],b=uL1[i],c=uL2[i];float lf=.42+.30*fract(sd*7.3),T=uTime2/lf+iE.w,k=fract(T),cy=floor(T);vec4 r=fract(sin(vec4(sd*91.7+cy*17.3,sd*37.1+cy*5.7,sd*53.3+cy*29.1,sd*11.9+cy*41.7))*43758.55);float l=-a.w+step(.004,b.y)*(b.y+.04),w=a.w-l;vec3 o,v;float on=step(.6,b.w);
 if(dr){o=vec3(uDr.y+(r.x-.5)*uDr.x*2.,-.05,${f(D.TZ1 + .335)}+(.55+uDr.z*.9)*sqrt(2.*uDr.w/9.8)+(r.y-.5)*.1);v=vec3((r.x-.5)*1.4,1.1+r.z*1.1,(r.w-.3)*.9)*(.5+uDr.z);on=step(.012,uDr.x);}
 else if(iE.y<.5){float z=ZM+.40;o=vec3(lx(i,z)+l+w*r.x,ly(z)+b.z,z+r.y*.08);v=vec3((r.x-.5)*1.1,.9+r.z*1.2,.25+r.w*.9);on*=step(.52,c.x)*step(c.y,.5);}
 else{float h=YE+.1-uTub.x;o=vec3(a.z+l+w*r.x,uTub.x+.01,ZE+1.25*sqrt(2.*h/9.8)*1.12+(r.y-.5)*.12);v=vec3((r.x-.5)*1.5,1.1+r.z*1.7,-.3+r.w*1.5);on*=step(.98,c.x)*step(c.y,.5);}
 float am=dr?1.:smoothstep(0.,.5,w)*.8+.2;on*=step(fract(sd*3.1),am);float t=k*lf;o+=v*t-vec3(0.,4.9*t*t,0.);if(on<.5||k>.98){gl_Position=vec4(3.,3.,3.,1.);return;}float s=(.010+.022*r.w*r.w)*(1.-.4*k);vec4 q=viewMatrix*vec4(o,1.);vec3 vv=(viewMatrix*vec4(v-vec3(0.,9.8*t,0.),0.)).xyz;vec2 d=normalize(vv.xy+1e-4);float st=1.+length(vv.xy)*.34;vec2 e=position.xy*2.;q.xy+=(d*e.y*st+vec2(-d.y,d.x)*e.x)*s;gl_Position=projectionMatrix*q;vU=e;vC=vec4((uSky*1.9+uKeyC*1.3+lampD(o)*2.2+.02)*vec3(.86,.97,.95),.70*smoothstep(1.,.7,k));}`;
const DRP_F = COM + `in vec2 vU;in vec4 vC;void main(){float d=dot(vU,vU);if(d>1.)discard;float a=vC.a*smoothstep(1.,.25,d);vec3 c=vC.rgb*(.65+1.3*smoothstep(.35,.0,length(vU-vec2(-.3,.35))));vec4 k=fin(c);oC=vec4(k.rgb*a,a);}`;
// uPt＝(種類 1花びら 2もみじ 3雪 4蛍 5若葉, 量, 風, 大きさ)
const PTL_V = COMV + CON + `in vec3 position;in vec4 iE;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uPt;uniform vec3 uP1,uP2;out vec2 vU;out vec4 vC;flat out float vT;
void main(){int k=int(uPt.x+.5);float sd=iE.x;vT=uPt.x;if(k==0||iE.y>uPt.y){gl_Position=vec4(3.,3.,3.,1.);return;}vec3 B0=vec3(-8.,.0,-10.),B=vec3(16.,9.5,17.),o;float s,a=1.,rt;
 if(k==4){vec3 c=vec3(iE.z*2.-1.,0.,iE.w*2.-1.)*vec3(7.,0.,6.);c.z-=2.;float t=uTime*.21+sd*50.;o=c+vec3(sin(t*1.3)*.9+sin(t*2.9+2.)*.3,0.,cos(t*1.1)*.8+sin(t*2.3)*.3);o.y=max(gz(o.z),0.)+.55+.75*(sin(t*.9+sd*9.)*.5+.5)+iE.y*1.6;float p=sin(uTime*1.5+sd*70.);a=smoothstep(.05,.9,p);s=.16;rt=0.;}
 else{float fs=k==3?.62:k==2?.55:.42;vec3 u=vec3(iE.z,fract(iE.w-uTime*fs/B.y*(.75+.5*sd)),fract(sd*17.31));float t=uTime*(.8+sd)+sd*40.;u.x=fract(u.x+uTime*uPt.z*.030+.012*sin(t*.7));o=B0+u*B;o.x+=.34*sin(t*1.1);o.z+=.22*cos(t*.9);float g=o.z<-.3?gz(o.z):0.;a=smoothstep(g+.02,g+.25,o.y);s=uPt.w*(.7+.6*fract(sd*5.7));rt=t*1.3;}
 vec4 q=viewMatrix*vec4(o,1.);vec2 e=position.xy*2.;vec2 f=e;if(k!=3&&k!=4){float c=cos(rt),d=sin(rt);f=vec2(e.x*c-e.y*d,(e.x*d+e.y*c)*(.42+.58*abs(sin(rt*.83+sd*9.))));}q.xy+=f*s;gl_Position=projectionMatrix*q;vU=e;vec3 al=mix(uP1,uP2,fract(sd*9.7));vC=k==4?vec4(vec3(.75,1.,.22)*3.2*a,a):vec4(al*(uSky*.8+uKeyC*.7+lampD(o)),a*smoothstep(3.5,7.,-q.z));}`;
const PTL_F = COM + `uniform sampler2D uLf;in vec2 vU;in vec4 vC;flat in float vT;void main(){int k=int(vT+.5);float a;vec3 c=vC.rgb;if(k==3){float d=dot(vU,vU);a=smoothstep(1.,.1,d)*.92;}else if(k==4){float d=length(vU);a=(exp(-d*d*9.)*.42+exp(-d*d*150.))*step(d,1.);vec4 z=fin(c*a);oC=vec4(uOut<.5?c*a:z.rgb*a,a*.15*vC.a);return;}else{float cl=k==1?13.:k==2?12.:14.;vec2 q=vU*.5+.5;vec2 b=vec2(mod(cl,4.),floor(cl/4.));vec4 t=texture(uLf,(b+vec2(q.x,1.-q.y))*.25,-.6);a=smoothstep(.35,.65,t.a);c*=.55+.6*t.r;}a*=vC.a;if(a<.01)discard;vec4 z=fin(c);oC=vec4(z.rgb*a,a);}`;

// ---- 葉。uLA/uLB＝組（もみじ・桜・杉・みどり）の2色、uLD＝組ごとの量、uLN＝絵の番号
const LEF_V = PRE + CON + `in vec3 position;in vec4 iA,iB,iT,iN;uniform mat4 viewMatrix,projectionMatrix;uniform float uTime,uSway;uniform vec4 uLD[2],uLN[2],uClr,uFwd;uniform vec3 uCam;out vec3 vP,vN,vF;out vec2 vU;flat out vec4 vG;
void main(){int g=int(iB.y+.5);float dn=uLD[g/4][g%4],k=iB.z;if(k>=dn){gl_Position=vec4(3.,3.,3.,1.);return;}float cl=uLN[g/4][g%4];if(g<2)cl+=floor(fract(k*7.3)*1.999);vec3 T=normalize(iT.xyz),U,C=iA.xyz;bool up=iB.w>.5&&iB.w<1.5,ly=iB.w>1.5;
 if(up)U=normalize(vec3(sin(k*40.)*.35,1.,cos(k*30.)*.2));else U=normalize(abs(T.y)<.95?vec3(0.,1.,0.)-T*T.y:vec3(1.,0.,0.)-T*T.x);vec3 X=normalize(cross(U,T));float an=iB.x;
 if(iB.w>2.5){float t=uTime*(.10+.08*k)+k*40.;C.x+=.42*sin(t)+.10*sin(t*2.7);C.z=clamp(C.z+.24*cos(t*.8),TZA+.8,TZB-.08);C.x=clamp(C.x,-TXI+.08,TXI-.08);C.y=uTub.x+.012;an+=t*.7;if(uTub.z<.5){gl_Position=vec4(3.,3.,3.,1.);return;}}
 float c=cos(an),s=sin(an);vec3 X2=up?X:X*c+U*s,U2=up?U:U*c-X*s;float sz=iA.w;if(!ly){vec4 q=projectionMatrix*viewMatrix*vec4(C,1.);vec2 n=(q.xy/q.w-uClr.xy)/uClr.zw;float o=max(abs(n.x),abs(n.y))-iA.w*1.1/q.w/uClr.z*projectionMatrix[0][0]*.5;if(q.w<uFwd.w*1.02&&q.w>0.)sz*=smoothstep(.98,1.12,o);if(sz<.02){gl_Position=vec4(3.,3.,3.,1.);return;}}vec2 e=vec2(position.x,up?position.y:position.y-.5);vec3 p=C+X2*e.x*sz+U2*e.y*sz;float w=ly?0.:(up?position.y*.06:.045)*uSway;p+=vec3(sin(uTime*1.3+iA.x*1.1+iA.z*.7+k*3.),.35*sin(uTime*1.7+iA.z*1.3+k*5.),cos(uTime*1.1+iA.z+k*2.))*w*sz;vP=p;vN=normalize(iN.xyz+T*.35);vF=T;vU=(vec2(mod(cl,4.),floor(cl/4.))+vec2(position.x+.5,1.-position.y)*.98+.01)*.25;vG=vec4(float(g),k,.34+.66*iT.w*iT.w,0.);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const LEF_F = COM + `uniform sampler2D uLf;uniform vec3 uLA[8],uLB[8];in vec3 vP,vN,vF;in vec2 vU;flat in vec4 vG;
void main(){vec4 t=texture(uLf,vU);float a=t.a;
#ifdef LITE
 if(a<.45)discard;
#else
 a=clamp((a-.42)/max(fwidth(t.a),.02)+.5,0.,1.);if(a<.04)discard;
#endif
 t.rgb/=max(t.a,.02);int g=int(vG.x+.5);float oc=vG.z;vec3 c=mix(uLA[g],uLB[g],clamp(t.g*.75+vG.y*.4-.08,0.,1.))*(.30+.78*t.r)*mix(.62,1.,oc);c=mix(c,vec3(.060,.040,.028)*(.6+t.r),smoothstep(.55,.9,t.b));vec3 V=normalize(uCam-vP),N=normalize(vN);if(dot(N,V)<-.2)N=normalize(N+V*.6);float sh=shadow(vP+uKey*.12);vec3 D_,S_;lamps(vP,N,V,.7,.7,D_,S_);float nl=dot(N,uKey),tr=pow(max(dot(-V,uKey),0.),3.);vec3 am=mix(uGnd,uSky,N.y*.5+.5)*oc;vec3 k=c*(am+D_*1.05*mix(.6,1.,oc)+uKeyC*sh*(max(nl*.7+.3,0.)+tr*1.3+max(-nl,0.)*.35));
 float s=g>5?0.:uSnow*smoothstep(.35,.85,N.y+(t.r-.6)*.5)*(g==2?.85:.7);k=mix(k,vec3(.80,.87,.95)*(am+D_+uKeyC*sh*max(nl*.6+.4,0.)),s);k+=uKeyC*sh*pow(max(dot(N,normalize(uKey+V)),0.),18.)*.05;
#ifdef LITE
 oC=fin(haze(k,vP));
#else
 oC=vec4(fin(haze(k,vP)).rgb,a);
#endif
}`;
const LEF_S = PRE + `uniform sampler2D uLf;in vec2 vU;out vec4 oC;void main(){if(texture(uLf,vU).a<.45)discard;oC=vec4(1.);}`;

// ---- 空・月・星・遠い山。画面いっぱいの三角。いちばん奥に描く
const SKY_V = PRE + `in vec3 position;uniform mat4 uIV;out vec3 vD;void main(){vec4 q=uIV*vec4(position.xy,1.,1.);vD=q.xyz/q.w;gl_Position=vec4(position.xy,1.,1.);}`;
const SKY_F = COM + `uniform highp sampler2DArray uTex;uniform vec4 uSun,uSk,uMt;uniform vec3 uSC,uM1,uM2,uCl;in vec3 vD;
float nx(vec2 p,int c){return textureLod(uTex,vec3(p,8.),0.)[c];}
float rid(float a,float f,float o){vec2 p=vec2(a*f*.10+o*.37,o*.213);return (nx(p,0)-.5)*2.4+(nx(p*vec2(3.7,1.)+.3,0)-.5)*.65;}
void main(){vec3 d=normalize(vD-uCam);float el=asin(clamp(d.y,-1.,1.))+uSk.x,az=atan(d.x,-d.z);vec3 c=mix(uE1,uE0,smoothstep(-.02,.52,el));c=mix(uE2,c,smoothstep(-.30,.02,el));vec2 s=vec2(az-uSun.x,el-uSun.y);float r=length(s);c+=uSC*(exp(-r*r*18.)*.22+exp(-r*7.)*.30)*uSun.w;
 // 雲
 vec2 q=vec2(az*1.1+uTime*.0015,el*3.2);float cl=nx(q*.42,0)*.72+nx(q*1.3+.3,1)*.28;cl=smoothstep(.50,.80,cl+uSk.y)*smoothstep(-.05,.18,el);c=mix(c,uCl+uSC*exp(-r*3.)*.25*uSun.w,cl*.8);
 // 月と星
 if(uSk.z>.01){vec2 g=vec2(az,el)*70.;vec2 i=floor(g),f=fract(g)-.5;float h=h21(i);vec2 o=vec2(h21(i+3.1),h21(i+7.7))-.5;float st=smoothstep(.10,.0,length(f-o*.7))*step(.80,h);c+=vec3(.9,.95,1.)*st*(.25+.75*fract(h*91.))*(.7+.3*sin(uTime*(1.+h*2.)+h*90.))*uSk.z*smoothstep(-.02,.2,el)*(1.-cl);float md=smoothstep(uSun.z,uSun.z*.95,r);float cr=.82+.30*(nx(s/uSun.z*.35+.5,0)-.5);c=mix(c,uSC*cr*1.5,md*(1.-cl*.6));}
 // 山：遠いほど空の色にとける
 for(int i=0;i<4;i++){float k=float(i)/3.,h=mix(uMt.x,uMt.y,k)+rid(az,mix(1.4,3.2,k),float(i)*13.7+4.)*mix(.13,.085,k);float tr=nx(vec2(az*mix(9.,5.,k),float(i)*.37),1)*mix(.006,.030,k);float e=smoothstep(.0025,-.0025,el-h-tr);vec3 m=mix(uM1,uM2,k);m*=.70+.60*nx(vec2(az*2.2,el*3.4)*mix(1.,2.,k),1);m=mix(m,vec3(.75,.82,.92)*dot(uE1,vec3(.45))+m,uSnow*.55*smoothstep(h-.09,h,el)*(1.-k*.4));float mi=smoothstep(h-.02,h-.20,el)*mix(.72,.60,k);m=mix(m,uFog.rgb*1.05,mi);c=mix(c,m,e);}
 oC=fin(c);}`;

export function materials(v) {
  const m = (a, b, o) => v._raw(a, b, o), ADD = Core.ADD;
const S = { side: THREE.DoubleSide }, off = { polygonOffset: true, polygonOffsetFactor: 1.5, polygonOffsetUnits: 2 };
  return {
    land: m(SOL_V, SOL_F, {}), tubw: m(SOL_V, SOL_F, { defines: { TUB: 1 } }), lane: m(SOL_V, SOL_F, { ...S, defines: { LANE: 1 } }), noren: m(SOL_V.replace('#ifdef LANE\nin vec4 aL;\n#endif', 'in vec4 aL;'), SOL_F, { ...S, defines: { CLOTH: 1 } }),
    flow: m(FLO_V, FLO_F, S), fall: m(FAL_V, FAL_F, { ...S, ...ADD }), tub: m(TUB_V, TUB_F, S), steam: m(STM_V, STM_F, { ...ADD, depthTest: !!v.lite, depthWrite: false }), drops: m(DRP_V, DRP_F, { ...ADD }), petal: m(PTL_V, PTL_F, { ...ADD }),
    leaf: m(LEF_V, LEF_F, { ...S, alphaToCoverage: !v.lite }), sky: m(SKY_V, SKY_F, { depthWrite: false, depthFunc: THREE.LessEqualDepth }),
    sLand: m(SOL_V, SHD, { ...S, ...off }), sLane: m(SOL_V, SHD, { ...S, ...off, defines: { LANE: 1 } }), sNor: m(SOL_V.replace('#ifdef LANE\nin vec4 aL;\n#endif', 'in vec4 aL;'), SHD, { ...S, ...off, defines: { CLOTH: 1 } }), sLeaf: m(LEF_V, LEF_S, { ...S, ...off }),
  };
}
export { SKY_V, SKY_F, STM_F, SHD, BUMP };
