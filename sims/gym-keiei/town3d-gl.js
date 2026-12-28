// ジムの街：色の計算（建物と地面・川・木・人・車・輪の光・もや・空と遠くの街・合図の光・名札・灯りの地図）。灯りは数が多いので、上から見た「灯りの地図」に先に焼いて、どの面もそれを1回読むだけにする
import { THREE, Core, COM, PRE } from './rokka3d-core.js';
// 面の種類
export const K = { plain: 0, side: 1, tile: 2, mroof: 3, conc: 4, asph: 5, pave: 6, soil: 7, grass: 8, win: 9, fac: 10, curt: 11, store: 12, gym: 13, sign: 14, neon: 15, metal: 16, paint: 17, wood: 18, pool: 19, leaf: 20, solar: 21, brick: 22, field: 23, bal: 24, corr: 25, arc: 26, paddy: 27, glass: 28, water: 29, cloth: 30, zebra: 31 };
// 出し入れの印（aN.w）：.2＝開いている時だけ .4＝閉じた時だけ .6＝新しい店だけ
export const FL = { open: .2, shut: .4, neu: .6 }, GID = 2000; // ジムの番号は 2000 から2つずつ
const UNI = `uniform sampler2D uLM,uNz;uniform vec4 uBx,uMe,uRg,uMi,uRv[12];uniform vec3 uMC,uLw;uniform float uNight,uWin,uShop,uDim,uLeaf;
vec2 bx(vec2 p){return (p-uBx.xy)*uBx.zw;}
vec3 memC(float k){return k<1.5?vec3(.62,.93,.045):k<2.5?vec3(1.,.47,.07):vec3(.50,.93,1.);}
float memF(float k,float id){return k<2.5?1.:.62+.38*sin(uTime*(1.1+.5*fract(id*.37))+id*1.7);}\n`;
const LMP = `
// 灯りの地図：rgb＝光、a＝光×高さ。面の向いているほうを、すこしずらして読む
vec3 lmp(vec3 P,vec3 N){vec4 t=textureLod(uLM,bx(P.xz+N.xz*.55),0.);float l=dot(t.rgb,vec3(.3,.6,.1)),d=P.y-t.a/max(l,1e-4);return t.rgb/(1.+d*d*.55)*(1.-.94*clamp(N.y*1.3,0.,1.)*smoothstep(.0,.5,d));}
// 低くたまる、朝のもや
vec3 mist(vec3 c,vec3 P){float d=length(P-uCam),k=uMi.x*exp(-max(P.y+.2,0.)*uMi.y)*smoothstep(uMi.z,uMi.w,d);k*=.55+.9*textureLod(uNz,P.xz*.011+vec2(uTime*.0011,0.),0.).r;return mix(c,uMC,clamp(k,0.,.85));}
vec3 air(vec3 c,vec3 P){return haze(mist(c,P),P);}
`;
const TC = COM + UNI + LMP + `
vec3 lin(vec3 c){return c*c*(c*.305306+.682171)+c*.012523;}
vec3 shadeT(vec3 P,vec3 N,vec3 V,vec3 alb,float ro,float f,float ao,float wr){
 vec3 amb=mix(uGnd,uSky,N.y*.5+.5)*ao;float nl=dot(N,uKey),w=clamp((nl+wr)/(1.+wr),0.,1.),sh=0.;if(w>0.)sh=shadow(P+N*uSR.y*(1.+.8*(1.-max(nl,0.))));vec3 D=lmp(P,N)*(.45+.55*ao);
 float nv=clamp(dot(N,V),0.,1.),F=f+(max(1.-ro,f)-f)*pow(1.-nv,5.);vec3 H=normalize(uKey+V);float nh=max(dot(N,H),0.),a=max(ro*ro,.015),q=nh*nh*(a*a-1.)+1.;
 return alb*(amb+uKeyC*sh*w+D)+env(reflect(-V,N),ro)*F*ao*(1.-ro*.6)+D*F*(1.-ro)*1.6+uKeyC*sh*F*min(a*a/(3.14159*q*q),24.)*max(nl,0.);}
float ln(float x,float w,float f){return 1.-smoothstep(w,w+f*1.4,abs(x));}
float h1(float x){return fract(sin(x*127.1)*43758.5453);}
// 通える輪：地面にも屋根にも、上から光で描く
vec3 rings(vec3 P,float ny,inout vec3 c){vec3 e=vec3(0.);float d=length(P.xz-uMe.xy),w=fwidth(d)*.8+.002,g=.22+.78*ny,a=d-uMe.z,b=d-uMe.w;vec3 L=vec3(.60,.93,.035);
 if(uRg.x>.004){e+=L*uRg.x*g*((1.-smoothstep(.11,.11+w,abs(a)))*1.5+exp(-abs(a)*1.25)*.26+step(a,0.)*(.012+.075*exp(a*.42)));float sw=fract(uTime*.11)*uMe.z*1.0;e+=L*uRg.x*g*exp(-abs(d-sw)*2.2)*.10*(1.-sw/uMe.z);}
 if(uRg.y>.004){float an=atan(P.x-uMe.x,P.z-uMe.y),ds=smoothstep(.30,.27,abs(fract(an*12.732+uTime*.05)-.5));e+=L*uRg.y*g*((1.-smoothstep(.09,.09+w,abs(b)))*ds*.95+exp(-abs(b)*1.5)*.085);}
 c*=mix(1.,.60,uRg.w*smoothstep(-.2,.8,b));c*=1.+.22*uRg.x*step(a,0.)*smoothstep(0.,-1.5,a);
 if(uRg.z>.01&&ny>.4){float fl=smoothstep(.72,.95,ny),hu=(P.x+P.z)*.50,hs=clamp((abs(fract(hu)-.5)-.27)/max(fwidth(hu)*1.5,.05)+.5,0.,1.);for(int i=0;i<12;i++){vec4 q=uRv[i];if(q.w<.01)continue;float f=length(P.xz-q.xy)-q.z,k=q.w*uRg.z;vec3 C=vec3(.30,.52,1.);e+=C*k*((1.-smoothstep(.05,.05+w,abs(f)))*.50*(.15+.85*fl)+exp(-abs(f)*2.2)*.06);if(f<0.&&a<0.){e+=vec3(1.,.46,.18)*k*(hs*.115*fl+.014);}}}
 return e;}\n`;
export const PATH = `uniform highp sampler2D uPth;vec3 pat(int r,float s){float f=clamp(s,0.,.9999)*125.;int i=int(f);return mix(texelFetch(uPth,ivec2(i+1,r),0).xyz,texelFetch(uPth,ivec2(i+2,r),0).xyz,fract(f));}\n`;

// ---- 建物・地面・小物。番号ごとの様子は uSt（x 会員の種類 y 光の強さ z 建ちぐあい／ジムは x 光らせる y 閉じている z 建ちぐあい w 光の量）
const SOL_V = PRE + `in vec3 position;in vec4 aN,aC,aM;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform highp sampler2D uSt;uniform float uTime,uSnow;out vec3 vP,vN;out vec2 vT;out vec4 vC;flat out vec4 vM,vS;
void main(){vec3 p=position,n=aN.xyz;vec4 m=aM*255.;int k=int(m.x+.5),id=int(m.z+.5)+int(m.w+.5)*256;vec4 S=texelFetch(uSt,ivec2(id&63,id>>6),0);float hide=step(S.z,.002),w=aN.w,sl=0.;
 if(id>=${GID}){vec4 T=texelFetch(uSt,ivec2((id+1)&63,(id+1)>>6),0);sl=T.y;if(w>.1){int f=int(w*5.+.5);if(f==1)hide=max(hide,step(.5,S.y));else if(f==2)hide=max(hide,step(S.y,.5));else hide=max(hide,step(T.x,.5));}}
 p.y=p.y*S.z;if((k==${K.tile}||k==${K.mroof})&&n.y>.2)p.y+=uSnow*.045;if(k==${K.cloth}){float v=uv.y;p+=vec3(n.x,0.,n.z)*v*(1.-v)*.12*sin(uTime*1.7+p.x*3.+p.z*2.);}
 vP=p;vN=n;vT=uv;vC=aC;vM=vec4(m.x,m.y/63.75,float(id),sl);vS=S;gl_Position=hide>.5?vec4(3.,3.,3.,1.):projectionMatrix*viewMatrix*vec4(p,1.);}`;
const SOL_F = TC + `uniform sampler2D uSg;uniform vec4 uPl;in vec3 vP,vN;in vec2 vT;in vec4 vC;flat in vec4 vM,vS;
void main(){vec3 P=vP,V=normalize(uCam-P),N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 G=N;vec2 fw=max(fwidth(vT),1e-5);int k=int(vM.x+.5);vec3 a=lin(vC.rgb),em=vec3(0.);float ao=vC.a,ro=.85,F=.03,e=vM.y,id=vM.z,gm=step(${GID}.-.5,id),cl=gm*vS.y;
 vec4 z=texture(uNz,P.xz*.045+vec2(P.y*.05,-P.y*.07)),z2=texture(uNz,(abs(G.y)>.5?P.xz:abs(G.x)>.5?P.zy:P.xy)*.42);
 if(k==0){a*=.90+.20*z2.r;}
 else if(k==1){float y=vT.y/.085,f=clamp(1.4-fw.y/.085*2.2,0.,1.),q=fract(y);a*=1.-.24*smoothstep(.80,.97,q)*f;a*=.93+.14*z.r;a*=1.-.10*smoothstep(.55,.85,z2.b);}
 else if(k==2){float r=vT.y/.135,c=vT.x/.17,f=clamp(1.5-fw.y/.135*2.2,0.,1.),q=fract(r),i=h1(floor(r)*7.3+floor(c+.5*mod(floor(r),2.))*3.1);a*=.80+.30*z.r+(i-.5)*.24*f;a*=1.-.38*smoothstep(.74,.98,q)*f;N=normalize(N+vec3(0.,-.12*f*smoothstep(.6,1.,q),0.));ro=.62;F=.045;}
 else if(k==3){float c=vT.x/.20,f=clamp(1.5-fw.x/.20*2.2,0.,1.),s=abs(fract(c)-.5);a*=.86+.24*z.r;a*=1.-.30*(1.-smoothstep(.03,.10,s))*f;ro=.46;F=.07;}
 else if(k==4){a*=.80+.34*z.r;a*=1.-.16*smoothstep(.5,.85,z2.b);ro=.9;}
 else if(k==5){a*=.74+.36*z.r+.16*z2.g;a*=1.-.18*smoothstep(.62,.9,z.b);ro=mix(.88,.56,uNight*.7);F=.04;}
 else if(k==6){vec2 q=vT/.22,g=abs(fract(q)-.5);float f=clamp(1.5-max(fw.x,fw.y)/.22*2.4,0.,1.),i=h21(floor(q));a*=.88+.18*z.r+(i-.5)*.14*f;a*=1.-.24*smoothstep(.42,.49,max(g.x,g.y))*f;ro=.8;}
 else if(k==7){a*=.66+.52*z.r;a=mix(a,a*vec3(.72,.95,.55),smoothstep(.45,.75,z.b)*(1.-uSnow));a*=.86+.28*z2.g;ro=.95;}
 else if(k==8){float s=z.r*.6+z2.g*.55;a=mix(uGr0,uGr1,clamp(s*1.2-.12,0.,1.))*(.74+.42*z2.b);ro=.95;}
 else if(k==9||k==10){ // 窓。10＝壁のある窓のならび
  vec2 i=floor(vT),u=vT-i;float h=h1(i.x*7.13+i.y*5.91+id*3.31),h2=h1(h*91.7),fx=min(fw.x,1.),fy=min(fw.y,1.),fr;vec3 fc=k==9?vec3(.30,.31,.32):a;
  if(k==9)fr=max(max(ln(u.x,.06,fx),ln(1.-u.x,.06,fx)),max(max(ln(u.y,.07,fy),ln(1.-u.y,.07,fy)),ln(u.x-.5,.03,fx)));
  else{fr=1.-(smoothstep(.13-fx,.13+fx,u.x)*smoothstep(.87+fx,.87-fx,u.x)*smoothstep(.26-fy,.26+fy,u.y)*smoothstep(.84+fy,.84-fy,u.y));fc*=.86+.24*z.r;}
  float me=step(.5,vS.x)*(1.-gm),on=step(1.-uWin,h);vec3 wc=mix(vec3(1.,.62,.30),vec3(.86,.93,1.),step(.62,h2));if(gm>.5){on=(1.-cl)*step(.12,h);wc=vec3(1.,.90,.72);}
  if(me>.5){wc=memC(vS.x);on=vS.y*memF(vS.x,id)*(vS.x>2.5?.95:1.25)*(k==10?step(.45,h2):1.);}
  float cu=smoothstep(.62,.66,u.y+(h2-.5)*.5)*step(.5,h);a=mix(mix(vec3(.016,.024,.036),vec3(.16,.17,.18),cu*.55),fc,fr);em=wc*on*(1.-fr)*(.55+.60*u.y)*mix(.12,1.65,uNight)*mix(1.,1.45,me);ro=mix(.10,.85,fr);F=mix(.07,.03,fr);}
 else if(k==11){vec2 i=floor(vT),u=vT-i;float h=h1(i.x*3.1+i.y*17.7+id),fx=min(fw.x,1.),fy=min(fw.y,1.),fr=max(max(ln(u.x,.04,fx),ln(1.-u.x,.04,fx)),max(ln(u.y,.05,fy),ln(1.-u.y,.05,fy)));float on=step(1.-uWin*1.6,h);vec3 g=mix(vec3(.018,.040,.060),a*.10,.4);N=normalize(N+vec3(h1(h*3.)-.5,h1(h*7.)-.5,h1(h*5.)-.5)*.020);a=mix(g,vec3(.20,.22,.24),fr);em=mix(vec3(1.,.80,.55),vec3(.80,.92,1.),step(.4,h))*on*(1.-fr)*.62*mix(.12,1.4,uNight);ro=mix(.06,.6,fr);F=.10;}
 else if(k==12){ // 店さき。e>2＝朝も夜も開いている
  vec2 g=vec2(vT.x*2.6,vT.y*3.6),i=floor(g),q=fract(g);float h=h1(i.x*3.7+i.y*17.1+id),fx=min(fw.x,1.),fr=max(max(ln(fract(vT.x),.035,fx),ln(1.-fract(vT.x),.035,fx)),max(ln(vT.y,.05,fw.y),ln(1.-vT.y,.06,fw.y))),it=step(vT.y,.60)*smoothstep(.0,.14,q.x)*smoothstep(1.,.86,q.x)*step(q.y,.35+.5*h),on=e>2.?1.:uShop*(gm>.5?1.-cl:1.);vec3 gd=mix(vec3(.95,.55,.25),mix(vec3(.35,.70,.95),vec3(.85,.95,.60),step(.6,fract(h*5.))),step(.35,fract(h*3.)));vec3 lc=e>2.?vec3(.86,.95,1.):vec3(1.,.82,.58);
  float sh=1.-on;vec2 s=vT*vec2(1.,14.);a=mix(mix(vec3(.02,.026,.03),lin(vec3(.52,.54,.56))*(.75+.25*smoothstep(.3,.5,abs(fract(s.y)-.5))),sh*step(e,2.)),vec3(.20),fr);em=on*(1.-fr)*(lc*(.36+.62*vT.y)*mix(1.,.40,it)+gd*it*.34)*mix(.25,1.85,uNight);ro=mix(.12,.8,sh);F=.05;}
 else if(k==13){ // ジムのガラス：中に部屋がある。奥の壁・床・天井の灯りと、運動する人の影が、見る向きでずれる
  vec3 T=normalize(vec3(G.z,1e-5,-G.x));float px=dot(P,T),fr=max(max(ln(fract(vT.x),.028,min(fw.x,1.)),ln(1.-fract(vT.x),.028,min(fw.x,1.))),max(ln(vT.y,.035,fw.y),ln(1.-vT.y,.045,fw.y))),on=1.-cl;vec2 sz=vec2((abs(dFdx(px))+abs(dFdy(px)))/max(abs(dFdx(vT.x))+abs(dFdy(vT.x)),1e-5),(abs(dFdx(P.y))+abs(dFdy(P.y)))/max(abs(dFdx(vT.y))+abs(dFdy(vT.y)),1e-5));
  vec3 rd=vec3(-dot(V,T)/max(sz.x,.05),-V.y/max(sz.y,.05),max(dot(V,G),.14));float tb=.46/rd.z,ty=rd.y<0.?vT.y/max(-rd.y,1e-3):(1.-vT.y)/max(rd.y,1e-3),t=min(tb,ty),dz=rd.z*t/.46;vec2 h=vT+rd.xy*t;vec3 wc=mix(vec3(1.),a/max(max(a.r,max(a.g,a.b)),.02),.45),ic;
  if(tb<ty)ic=wc*(.62+.30*h.y)*(1.-.28*smoothstep(.10,.06,abs(fract(h.x*.5)-.5)))+a*smoothstep(.030,.020,abs(h.y-.66))*.55;else if(rd.y<0.)ic=wc*(.34+.26*dz)*(1.-.22*step(.5,fract(h.x*.5+.25)))+wc*.30*smoothstep(.30,.42,abs(fract(dz*2.+.25)-.5));else ic=wc*(.55+1.5*smoothstep(.22,.16,abs(fract(dz*2.)-.5)));
  float as=clamp(sz.x/max(sz.y,.05),.3,3.)*.914,ld=clamp(log2(max((abs(dFdx(vT.x))+abs(dFdy(vT.x)))*as*128.,1e-3)),0.,3.),ma=0.;for(int j=0;j<2;j++){vec2 q=vT+rd.xy*((j==0?.30:.09)/rd.z);float tx=q.x*as+float(1-j)*.31,ci=floor(tx*2.),hh=h1(ci*3.7+float(j)*11.+id),u2=step(.55,fract(hh*7.)),y=q.y*117.-abs(sin(uTime*mix(6.,1.7,u2)+hh*6.))*mix(1.8,2.6,u2);if(y<-1.||y>67.||hh<(j==0?.40:.22))continue;vec4 s=textureLod(uSg,uPl.xy+vec2(fract(tx),(mix(70.,152.,u2)-y)/160.)*uPl.zw,ld);ma=max(ma,(1.-smoothstep(.44,.80,s.g/max(s.a,.01)))*(j==0?.50:.92));}
  a=mix(vec3(.02,.026,.03),vec3(.09,.10,.10),fr);em=ic*(1.-ma*.88)*on*(1.-fr)*1.12*mix(.28,1.75,uNight)*e;ro=.10;F=.06;}
 else if(k==14){vec4 s=texture(uSg,vT);vec3 t=lin(s.rgb/max(s.a,.01));a=mix(t*.25,t,s.a);ro=.55;em=a*e*mix(.06,1.,uNight)*(1.-cl)*(gm>.5?1.:1.);a*=mix(1.,.5,cl);}
 else if(k==15){em=a*e*mix(.16,1.,uNight)*(1.-cl);a*=.35;}
 else if(k==16){a*=.7+.2*z2.r;ro=.38;F=.42;}
 else if(k==17){a*=.70+.36*z2.r;a=mix(a,vec3(.05),smoothstep(.60,.86,z2.b)*.45);ro=.75;}
 else if(k==18){float s=texture(uNz,vT*vec2(1.7,.22)).g;a*=.62+.62*s;ro=.8;}
 else if(k==19){vec2 q=(texture(uNz,P.xz*.35+uTime*.02).rb+texture(uNz,P.xz*.71-uTime*.027).br-1.);N=normalize(vec3(q.x*.5,1.,q.y*.5));float ca=pow(1.-abs(q.x+q.y),5.);a=vec3(.02,.20,.26);em=vec3(.05,.55,.70)*(.45+.55*ca)*mix(.35,1.1,uNight)*(1.-cl);ro=.06;F=.05;}
 else if(k==20){float s=z2.r*.5+z2.g*.6;a*=.50+.85*s;N=normalize(N+(z2.rgb-.5)*.9);ro=.95;if(uSnow<.5)a+=a*pow(1.-abs(dot(N,V)),3.)*.4;}
 else if(k==21){vec2 q=vT/vec2(.16,.13),g=abs(fract(q)-.5);float f=clamp(1.5-max(fw.x/.16,fw.y/.13)*2.4,0.,1.);a=mix(vec3(.010,.018,.045),vec3(.20,.22,.25),smoothstep(.43,.49,max(g.x,g.y))*f);ro=.10;F=.09;}
 else if(k==22){vec2 q=vec2(vT.x/.13,vT.y/.055);q.x+=.5*mod(floor(q.y),2.);float f=clamp(1.5-max(fw.x/.13,fw.y/.055)*2.4,0.,1.);vec2 g=abs(fract(q)-.5);a*=.86+.2*z.r+(h21(floor(q))-.5)*.26*f;a=mix(a,a*.55+.05,max(smoothstep(.42,.49,g.x),smoothstep(.36,.48,g.y))*f*.7);}
 else if(k==23){a*=.82+.26*z.r+.10*z2.g;ro=.96;}
 else if(k==24){a*=.55+.75*z2.g;float s=fract(vT.x/.30),f=clamp(1.5-fw.x/.30*2.4,0.,1.);a=mix(a,vec3(.12,.11,.10),smoothstep(.30,.36,s)*smoothstep(.72,.66,s)*step(abs(vT.y-.5),.36)*f*.75);ro=.95;}
 else if(k==25){float c=cos(vT.x/.11*6.2832),f=clamp(1.4-fw.x/.11*2.4,0.,1.);a*=.86+.20*z.r;a*=1.-.20*(1.-c)*.5*f;a=mix(a,vec3(.12,.05,.025),smoothstep(.72,.95,z2.b)*.5);ro=.6;F=.05;}
 else if(k==26){float s=abs(fract(vT.x)-.5),f=min(fw.x,1.),r=smoothstep(.45-f,.47+f,s)+smoothstep(.44,.49,abs(fract(vT.y*4.)-.5));vec3 g=vec3(.10,.14,.17)*(.7+.6*z.r);a=mix(g,vec3(.62,.64,.65),clamp(r,0.,1.)*.85);em=vec3(1.,.86,.66)*(1.-clamp(r,0.,1.)*.75)*(.10+.42*mix(.35,1.,uShop))*mix(.02,1.,uNight);ro=.22;F=.06;}
 else if(k==27){float r=abs(fract(vT.x/.34)-.5),f=clamp(1.5-fw.x/.34*2.4,0.,1.);vec3 g=mix(uGr0,uGr1,z2.g);a=mix(a*(.6+.6*z.r),g,smoothstep(.30,.12,r)*f*uLeaf+(1.-f)*.4*uLeaf);ro=.95;}
 else if(k==28){a=vec3(.05,.07,.08);ro=.08;F=.08;}
 else if(k==30){ro=.95;}
 else if(k==31){float s=abs(fract(vT.x)-.5),f=clamp(fw.x,.001,1.),w=mix(smoothstep(.25-f,.25+f,s),.5,clamp(f*1.8-.7,0.,1.));a*=.74+.36*z.r+.16*z2.g;a*=1.-.18*smoothstep(.62,.9,z.b);a=mix(a,vec3(.72,.74,.73)*(.70+.36*z2.r),w*(1.-.45*smoothstep(.60,.86,z2.b)));ro=.72;F=.04;}
 if(uSnow>.01&&k!=9&&k!=14&&k!=15&&k!=19&&k!=26){float s=uSnow*smoothstep(.45,.72,G.y+(z2.g-.5)*.30+(z.r-.5)*.25)*(k==5||k==31?.30*smoothstep(.35,.7,z.b+z2.r*.3):k==17?.2:1.);a=mix(a,vec3(.78,.85,.93)*(.92+.14*z.r),s);ro=mix(ro,.7,s);ao=mix(ao,max(ao,.8),s);em*=1.-.4*s;}
 a=mix(a,vec3(dot(a,vec3(.3,.5,.2)))*vec3(.92,.96,1.)*.66,cl*.65);
 vec3 c=shadeT(P,N,V,a,ro,F,ao,0.);vec3 r=rings(P,max(G.y,0.),c);c+=r*(.35+1.3*min(dot(a,vec3(.4)),.6))+em;
 c*=mix(1.,.46,uDim*(1.-gm*vS.x));c+=gm*vS.x*a*vec3(.55,.70,.35)*(.10+.25*uNight);
 oC=fin(air(c,P));}`;
const SHD = PRE + `out vec4 oC;void main(){oC=vec4(1.);}`;

// ---- 川
const WTR_V = PRE + `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const WTR_F = TC + `uniform sampler2D uRef;uniform mat4 uRM;uniform int uN6;uniform vec3 uWS;in vec3 vP;
void main(){vec3 P=vP,V=normalize(uCam-P);vec2 q=P.xz;float t=uTime;vec2 n=(texture(uNz,q*vec2(.10,.055)-vec2(0.,t*.010)).rb-.5)*.55+(texture(uNz,q*vec2(.31,.17)+vec2(t*.006,-t*.030)).br-.5)*.55+(texture(uNz,q*vec2(.9,.6)-vec2(t*.02,t*.07)).gr-.5)*.25;vec3 N=normalize(vec3(n.x*.55,1.,n.y*.55));vec4 rp=uRM*vec4(P,1.);vec2 u=rp.xy/rp.w;vec3 rf=vec3(0.);for(int i=0;i<uN6;i++){float f=(float(i)+.5+(ign(gl_FragCoord.xy)-.5)*.5)/6.-.5;vec2 w=u+vec2(n.x*.040,n.y*.10+f*.085);w=1.-abs(1.-abs(w));rf+=min(textureLod(uRef,w,1.6).rgb,vec3(6.));}rf/=6.;
#ifdef LITE
 rf=pow(rf,vec3(2.2))/max(uExp,.1);
#endif
 float nv=clamp(dot(N,V),0.,1.),Fr=clamp(.05+1.3*pow(1.-nv,3.2),0.,.92),sh=shadow(P);vec3 c=uWS*(uSky*.8+uKeyC*sh*.5+lmp(P+vec3(0.,.6,0.),vec3(0.))*.6);c=mix(c,rf,Fr);c+=uKeyC*sh*pow(max(dot(N,normalize(uKey+V)),0.),180.)*2.5;vec3 r=rings(P,1.,c);c+=r*.20;oC=fin(air(c,P));}`;

// ---- 木：幹とこんもりした葉のかたまり。冬の落葉樹は、すきまだらけにして枝に見せる。iA＝(x,y,z,大きさ) iB＝(種類,ばらつき,向き,0)
const TRE_V = PRE + `in vec3 position;in vec4 aN,aM;in vec4 iA,iB;uniform mat4 viewMatrix,projectionMatrix;uniform highp sampler2D uSt;uniform float uTime;uniform vec4 uTL;out vec3 vP,vN,vO;flat out vec4 vG;
void main(){int id=int(iB.w+.5);float sz=iA.w*texelFetch(uSt,ivec2(id&63,id>>6),0).z;if(sz<.01){gl_Position=vec4(3.,3.,3.,1.);return;}float c=cos(iB.z),s=sin(iB.z);int k=int(iB.x+.5);vec3 p=position,n=aN.xyz;float lf=step(.5,aM.x*255.);/*SH*/if(k==3){p.xz*=lf>.5?(1.02-p.y*.78)*1.05:1.;p.y*=1.35;}else if(k==4){p.y=(p.y-.34)*.62;p.xz*=1.15;}p.x*=.86+.3*fract(iB.y*7.);vO=p;p=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);n=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);p.xz+=p.y*p.y*.02*sin(uTime*.9+iA.x*.4+iA.z*.2);p=iA.xyz+p*sz;vP=p;vN=n;vG=vec4(iB.x,iB.y,lf,sz);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const TRE_F = TC + `uniform vec3 uTA[5],uTB[5];uniform vec4 uTL;in vec3 vP,vN,vO;flat in vec4 vG;
void main(){int k=int(vG.x+.5);vec3 P=vP,N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 V=normalize(uCam-P);vec4 z=texture(uNz,vO.xy*.55+vG.y),z2=texture(uNz,vO.zy*.55+vG.y*3.);float lm=mix(z.g,z2.g,step(abs(N.z),abs(N.x))),al=1.,cv=k<2?uTL[k]:1.;vec3 c;
 if(vG.z>.5){float h=(z.b+z2.b)*.5;al=smoothstep(-.05,.10,cv-h*1.02+.02);
  if(cv<.5){ // 葉の落ちた木：幹の上から、外へ上へ、分かれながらのびる細い枝
   vec3 d=vO-vec3(0.,.36,0.);float a=atan(d.z,d.x)*.15915+vG.y+(h-.5)*.16,rr=length(d.xz)+.012,w=length(fwidth(vO))+1e-4,g=0.;for(int i=0;i<2;i++){float n=i==0?9.:21.,hw=i==0?.013:.0075,t=abs(fract(a*n+float(i)*.37+(z.r-.5)*.8)-.5)/n*6.2832*rr;g=max(g,smoothstep(hw+w,hw-w*.3,t)*min(1.,.22+hw*2./w)*(i==0?1.:smoothstep(.16,.34,d.y+(z2.b-.5)*.2)));}al=max(al*smoothstep(.16,.32,cv),g*smoothstep(1.04,.74,vO.y+(z2.b-.5)*.34));}
#ifdef LITE
  if(al<fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))))discard;
#endif
  if(al<.05)discard;N=normalize(N+(z.rgb-.5)*1.3+(z2.brg-.5)*.7);c=mix(uTA[k],uTB[k],clamp(lm*.9+fract(vG.y*7.7)*.6-.25,0.,1.))*(.34+.95*lm)*(.50+.62*smoothstep(.25,1.05,vO.y));c=mix(vec3(.050,.040,.034),c,smoothstep(.10,.45,cv));}else c=vec3(.055,.042,.034)*(.6+.8*lm);
 float s=uSnow*smoothstep(.15,.7,N.y+(lm-.5)*.8)*.85;c=mix(c,vec3(.78,.85,.93),s);float nl=dot(N,uKey),tr=pow(max(dot(-V,uKey),0.),3.);vec3 q=c*(mix(uGnd,uSky,N.y*.5+.5)*(.45+.55*smoothstep(.2,1.,vO.y))+uKeyC*shadow(P+uKey*.3)*(max(nl*.75+.25,0.)+tr*.8)+lmp(P,N*.5)*.9);vec3 r=rings(P,.6,q);q+=r*(.20+1.2*c);q*=mix(1.,.46,uDim);
#ifdef LITE
 oC=fin(air(q,P));
#else
 oC=vec4(fin(air(q,P)).rgb,al);
#endif
}`;

// ---- 人：道の線（絵に入れた点の列）にそって動く。iA＝(道,位置,速さ,横のずれ) iB＝(ばらつき,たけ,出る順,しぐさ) iC＝その場にいる人の(x,y,z,向き)
// しぐさ：0 歩く 1 走る 2 自転車 3 犬のさんぽ 4 朝の体操 5 立つ。体の部分（aM.x）：0 はだ 1 かみ 2 上着 3 ズボン左 4 ズボン右 5 うで左 6 うで右 7 自転車 8 犬 9 くつ左 10 くつ右 11 ぼうし 12 新聞のかご
const MAN_V = PRE + UNI.replace('uTime', 'uTime') .replace('uniform sampler2D uLM', 'uniform float uTime;uniform sampler2D uLM') + PATH + `in vec3 position;in vec4 aN,aM;in vec4 iA,iB,iC;uniform mat4 viewMatrix,projectionMatrix;uniform float uCrowd;uniform vec3 uYk[8];out vec3 vP,vN,vK;flat out vec2 vE;
vec3 rx(vec3 p,float y,float a){float c=cos(a),s=sin(a);p.y-=y;return vec3(p.x,p.y*c-p.z*s+y,p.y*s+p.z*c);}
void main(){int k=int(aM.x*255.+.5),md=int(iB.w+.5);if(iB.z>uCrowd){gl_Position=vec4(3.,3.,3.,1.);return;}vec3 p=position,n=aN.xyz,o;float yw,ph,hide=0.,t=uTime;
 if(md>=4){o=iC.xyz;yw=iC.w;ph=t*2.4;if(md==4){float a=1.45+1.35*sin(t*1.9);if(k==5||k==6){float s=k==5?-1.:1.,y=.74,x=s*.105,c=cos(a*s),q=sin(a*s);vec2 r=vec2(p.x-x,p.y-y);p.xy=vec2(r.x*c-r.y*q+x,r.x*q+r.y*c+y);}p.y+=.02*abs(sin(t*1.9));}}
 else{int r=int(iA.x+.5);float len=max(texelFetch(uPth,ivec2(0,r),0).x,1.),f=fract(iA.y+t*iA.z/len),h=.25/len;vec3 a=pat(r,f-h),b=pat(r,f+h),d=b-a;yw=atan(d.x,d.z);o=pat(r,f)+normalize(vec3(-d.z,0.,d.x)+1e-5)*iA.w;ph=t*iA.z*(md==1?7.:11.)+iB.x*40.;hide=step(.985,f)+step(f,.015);float sw=sin(ph)*(md==1?.95:md==2?.0:.55);
  if(md==2){if(k==3||k==9)p=rx(p,.46,-1.05+.35*sin(ph*.6));if(k==4||k==10)p=rx(p,.46,-1.05-.35*sin(ph*.6));if(k==5||k==6)p=rx(p,.74,-1.0);if(k!=7&&k!=12)p.y+=.10;}
  else{if(k==3||k==9)p=rx(p,.46,sw);if(k==4||k==10)p=rx(p,.46,-sw);if(k==5)p=rx(p,.74,-sw*.8-(md==1?.9:0.));if(k==6)p=rx(p,.74,sw*.8-(md==1?.9:0.));p.y+=abs(cos(ph))*(md==1?.04:.015);}}
 if(k==7)hide=max(hide,md==2?0.:1.);if(k==12)hide=max(hide,md==2&&iB.x>.55?0.:1.);if(k==8)hide=max(hide,md==3?0.:1.);if(k==11)hide=max(hide,step(.30,fract(iB.x*13.1)));
 float c=cos(yw),s=sin(yw),zz=iB.y;p=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s)*zz;n=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);vP=o+p;vN=n;int q=int(fract(iB.x*3.3)*7.99);vec3 y=uYk[q],y2=uYk[(q+3)%8];float sk=fract(iB.x*21.);
 vK=k==0?mix(vec3(.62,.40,.28),vec3(.34,.20,.13),step(.8,sk)):k==1?mix(vec3(.020,.016,.014),mix(vec3(.12,.07,.04),vec3(.42,.42,.42),step(.90,sk)),step(.70,sk)):k==2||k==5||k==6?y:k<=4?mix(vec3(.030,.034,.045),y2*.5,step(.6,fract(iB.x*9.))):k==7?mix(vec3(.46,.50,.54),y2*1.1+.04,step(.5,fract(iB.x*5.))):k==8?mix(vec3(.45,.28,.14),vec3(.70,.66,.60),step(.5,sk)):k==11?y2:k==12?vec3(.62,.60,.54):vec3(.75);vE=vec2(0.,md==1||md==4?1.:0.);gl_Position=hide>.5?vec4(3.,3.,3.,1.):projectionMatrix*viewMatrix*vec4(vP,1.);}`;
const MAN_F = TC + `in vec3 vP,vN,vK;flat in vec2 vE;void main(){vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 c=vK*(mix(uGnd,uSky,N.y*.5+.5)*1.25+uKeyC*shadow(vP+uKey*.1)*max(dot(N,uKey)*.8+.2,0.)+lmp(vP,N)*1.5+vec3(.10,.11,.12)*uNight);vec3 r=rings(vP,.5,c);c+=r*.4*vK;c*=mix(1.,.5,uDim);oC=fin(air(c,vP));}`;

// ---- 車・バス・トラック・電車。iA＝(道,位置,速さ,横のずれ) iB＝(種類,ばらつき,出る順,たけ)。aM.x＝形の種類×8＋部分（0 車体 1 窓 2 前の灯り 3 後ろの灯り 4 黒 5 帯）
const CAR_V = PRE + UNI.replace('uniform sampler2D uLM', 'uniform float uTime;uniform sampler2D uLM') + PATH + `in vec3 position;in vec4 aN,aM;in vec4 iA,iB;uniform mat4 viewMatrix,projectionMatrix;uniform float uTraf;out vec3 vP,vN,vK;flat out vec2 vE;
void main(){int q=int(aM.x*255.+.5),ty=q/8,k=q-ty*8;if(ty!=int(iB.x+.5)||iB.z>uTraf){gl_Position=vec4(3.,3.,3.,1.);return;}int r=int(iA.x+.5);float len=max(texelFetch(uPth,ivec2(0,r),0).x,1.),f=fract(iA.y+uTime*iA.z/len),h=(ty==3?.75:.42)/len;vec3 a=pat(r,f-h),b=pat(r,f+h),d=b-a,p=position,n=aN.xyz;float yw=atan(d.x,d.z),c=cos(yw),s=sin(yw);vec3 o=(a+b)*.5+normalize(vec3(-d.z,0.,d.x)+1e-5)*iA.w;p=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s)*iB.w;n=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);vP=o+p;vN=n;float hh=iB.y;
 vec3 bc=ty==0?(hh<.25?vec3(.72,.74,.76):hh<.45?vec3(.03,.035,.04):hh<.60?vec3(.30,.32,.35):hh<.72?vec3(.08,.16,.34):hh<.84?vec3(.42,.06,.05):vec3(.55,.50,.38)):ty==1?(hh<.6?vec3(.75,.77,.78):vec3(.10,.30,.42)):ty==2?vec3(.80,.80,.74):vec3(.62,.66,.68);
 vE=vec2(0.,float(k));vK=k==0?bc:k==1?vec3(.02,.03,.04):k==2?vec3(1.,.95,.82):k==3?vec3(1.,.08,.04):k==4?vec3(.02):ty==2?vec3(.05,.38,.40):vec3(.12,.42,.60);if(k==2)vE.x=2.6;if(k==3)vE.x=1.5;if(k==1&&ty>=2)vE.x=-1.;gl_Position=f>.992||f<.008?vec4(3.,3.,3.,1.):projectionMatrix*viewMatrix*vec4(vP,1.);}`;
const CAR_F = TC + `in vec3 vP,vN,vK;flat in vec2 vE;void main(){vec3 N=normalize(vN);if(!gl_FrontFacing)N=-N;vec3 V=normalize(uCam-vP);float g=step(.5,vE.y)*step(vE.y,1.5);vec3 c=shadeT(vP,N,V,vK,mix(.35,.08,g),.05,1.,0.);if(vE.x>0.)c+=vK*vE.x*mix(.10,1.,uNight);else if(vE.x<0.)c+=vec3(1.,.90,.70)*.95*mix(.05,1.,uNight);vec3 r=rings(vP,.5,c);c+=r*.3*vK;c*=mix(1.,.5,uDim);oC=fin(air(c,vP));}`;

// ---- 輪から立ちのぼる光のカーテン。iA＝(半径,高さ,濃さ,点線)
const RIB_V = PRE + `in vec3 position;in vec4 iA;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uMe;out vec3 vP;out vec2 vU;flat out vec4 vA;void main(){vec3 p=vec3(uMe.x+position.x*iA.x,.06+position.y*iA.y,uMe.y+position.z*iA.x);vP=p;vU=vec2(atan(position.x,position.z)*iA.x,position.y);vA=iA;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const RIB_F = COM + `uniform sampler2D uNz;in vec3 vP;in vec2 vU;flat in vec4 vA;void main(){float n=texture(uNz,vec2(vU.x*.045+uTime*.004,uTime*.012)).r,m=texture(uNz,vec2(vU.x*.21-uTime*.010,.3)).g,y=vU.y,w=max(fwidth(y)*1.25,.022),ds=vA.w>.5?smoothstep(.33,.27,abs(fract(vU.x/max(vA.x,.01)*12.732+uTime*.05)-.5)):1.;float cr=smoothstep(1.-w*2.2,1.-w*1.1,y)*ds,a=(y*y*(.10+.34*n)*(.55+.45*ds)+(1.-y)*(1.-y)*.16*(.4+m)+exp(-(1.-y)*9.)*.16*ds)*vA.z;vec4 z=fin(vec3(.60,.93,.045)*1.1),q=fin(vec3(.74,1.,.22)*2.3);float b=cr*min(vA.z*1.15,1.);if(a+b<.004)discard;oC=vec4(z.rgb*a+q.rgb*b,uOut<.5?b*.55:(a+b)*.5);}`;

// ---- 低いもや（うすい板を何枚も）。iA＝(x,y,z,大きさ) iB＝(ばらつき,濃さ,0,0)
const MST_V = PRE + `in vec3 position;in vec4 iA,iB;uniform mat4 viewMatrix,projectionMatrix;uniform float uTime;uniform vec4 uMi;out vec2 vU;out vec4 vZ;out vec3 vO;void main(){vec3 o=iA.xyz;o.x+=sin(uTime*.03+iB.x*40.)*3.;vec4 q=viewMatrix*vec4(o,1.);q.xy+=position.xy*vec2(1.,.30)*iA.w;gl_Position=projectionMatrix*q;vU=position.xy*2.;vZ=vec4(-q.z,iB.y*uMi.x,iB.x,0.);vO=o;}`;
const MST_F = COM + UNI + `uniform sampler2D uDp;uniform vec4 uPr,uPx;in vec2 vU;in vec4 vZ;in vec3 vO;void main(){float r=length(vU),n=texture(uNz,vU*.16+vec2(vZ.z*7.+uTime*.004,vZ.z*3.)).r,a=smoothstep(1.,.1,r)*smoothstep(.25,.85,n)*vZ.y;
#ifndef LITE
 float d=texture(uDp,gl_FragCoord.xy/uPx.zw).r,z=uPr.x*uPr.y/(uPr.y-d*(uPr.y-uPr.x));a*=smoothstep(0.,3.,z-vZ.x+.6);
#endif
 if(a<.004)discard;vec3 l=textureLod(uLM,bx(vO.xz),3.).rgb;vec4 z2=fin(uMC*1.05+l*.35);oC=vec4(z2.rgb*a,a);}`;

// ---- 光の玉・柱・輪など（いろいろな合図を、1回で描く）。iP＝場所と回す角 iS＝(横,たて,向き,形) iC＝色と濃さ
const SPR_V = PRE + `in vec3 position;in vec4 iP,iS,iC;uniform mat4 viewMatrix,projectionMatrix;out vec2 vU;out vec4 vC;flat out float vT;out float vY;
void main(){vec2 e=position.xy;float c=cos(iP.w),s=sin(iP.w);vec4 q;vY=9.;if(iS.z>1.5){vec2 g=e*iS.xy,f=vec2(g.x*c-g.y*s,g.x*s+g.y*c);q=viewMatrix*vec4(iP.x+f.x,iP.y,iP.z+f.y,1.);}else if(iS.z>.5){q=viewMatrix*vec4(iP.x,iP.y+(e.y+.5)*iS.y,iP.z,1.);q.x+=e.x*iS.x;}else{vec2 f=e*iS.xy;f=vec2(f.x*c-f.y*s,f.x*s+f.y*c);q=viewMatrix*vec4(iP.xyz,1.);q.xy+=f;vY=iP.y+f.x*viewMatrix[1][0]+f.y*viewMatrix[1][1];}vU=e*2.;vC=iC;vT=iS.w;gl_Position=projectionMatrix*q;}`;
const SPR_F = COM + `in vec2 vU;in vec4 vC;flat in float vT;in float vY;float rb(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
void main(){int k=int(vT+.5);float r=length(vU),a=0.,b=0.;vec3 c=vC.rgb;
 if(k==0){a=exp(-r*r*5.)*smoothstep(1.,.7,r);}
 else if(k==1){float x=abs(vU.x),y=vU.y*.5+.5;a=(exp(-x*x*14.)*.50+exp(-x*x*140.)*.9)*(1.-y)*smoothstep(0.,.03,y)*(.88+.12*sin(y*22.-uTime*3.));}
 else if(k==2){a=smoothstep(.12,.0,abs(r-.84))*.9+smoothstep(.84,.0,r)*.10;a*=step(r,1.);}
 else if(k==3){vec2 q=abs(vU);a=exp(-r*r*26.)*1.2+exp(-q.x*30.)*exp(-q.y*4.)+exp(-q.y*30.)*exp(-q.x*4.);a*=smoothstep(1.,.6,r);}
 else if(k==4){ // ほかのジム：ダンベルのピン
  vec2 q=vU*vec2(1.,1.);float d=length(q-vec2(0.,.22))-.60,w=fwidth(d);float t=max(abs(q.x)*1.25+(q.y+.10)*-.62-.36,-(q.y+.98));float pin=min(d,max(t,q.y-.1));a=smoothstep(w,-w,pin);vec2 g=q-vec2(0.,.22);float bl=min(rb(g,vec2(.36,.055),.02),min(min(rb(g-vec2(.25,0.),vec2(.06,.25),.03),rb(g+vec2(.25,0.),vec2(.06,.25),.03)),min(rb(g-vec2(.37,0.),vec2(.045,.16),.03),rb(g+vec2(.37,0.),vec2(.045,.16),.03))));float bb=smoothstep(w,-w,bl),rim=smoothstep(-.10,-.05,d)*a*step(-.4,q.y);c=mix(c*mix(.10,.24,q.y*.5+.5),c*1.25,max(bb,rim*.7));b=a*vC.a;}
 else if(k==5){a=smoothstep(1.,.86,max(abs(vU.x),abs(vU.y)));b=a*vC.a;}
 else if(k==6){a=smoothstep(1.,.75,r)*.9;b=a*vC.a;}
 else if(k==7){ // 会員の家のしるし：小さな光のつぶと、にじみ
  a=exp(-r*r*90.)*1.3+exp(-r*r*7.)*.26*smoothstep(1.,.6,r)*smoothstep(.02,.30,vY);}
 else if(k==8){ // 家の形のしるし（通える輪の灯り）
  vec2 q=vU*1.25;float d=max(abs(q.x)-.42,abs(q.y+.22)-.38),h=max(q.y-.62+abs(q.x)*.95,-q.y+.10);d=min(d,h);float w=fwidth(d);a=smoothstep(w,-w,d);c*=.75+.5*smoothstep(-.6,.6,q.y);a=max(a,exp(-r*r*5.)*.35);b=a*vC.a*.6;}
 a*=vC.a;if(a<.003)discard;vec4 z=fin(c);oC=uOut<.5?vec4(z.rgb*a,b):vec4(z.rgb*a,max(b,a*.35));}`;

// ---- 灯りの地図を焼く。iP＝(x,y,z,届く半径) iQ＝(強さ, 色の番号, 番号, 種類 0 街灯 1 店 2 いつも 3 ジム 4 会員の家)
const LMB_V = PRE + UNI.replace('uniform sampler2D uLM', 'uniform float uTime;uniform sampler2D uLM') + `in vec3 position;in vec4 iP,iQ;uniform float uLk;uniform vec2 uFl;uniform highp sampler2D uSt;out vec2 vU;flat out vec4 vC;
void main(){int id=int(iQ.z+.5),f=int(iQ.w+.5);vec4 S=texelFetch(uSt,ivec2(id&63,id>>6),0);float a=iQ.x*(f==5?(iQ.y>1.?uFl.x:uFl.y):uLk)*(f==1?uShop:f==3?(1.-S.y)*(1.+.5*S.x):f==4?step(.5,S.x)*S.y:1.)*S.z;if(a<.001){gl_Position=vec4(3.,3.,3.,1.);return;}int q=int(iQ.y+.5);vec3 c=f==4?memC(S.x):f==5&&q==0?vec3(.42,.70,1.):q==0?vec3(.80,.92,1.):q==1?vec3(1.,.60,.27):q==2?vec3(1.,.80,.55):q==3?vec3(.62,.93,.05):q==4?vec3(.62,.42,1.):q==5?vec3(.25,.80,1.):vec3(1.,.36,.20);vC=vec4(c*a,iP.y);vU=position.xy*2.;gl_Position=vec4(bx(iP.xz+position.xy*2.*iP.w)*2.-1.,0.,1.);}`;
const LMB_F = PRE + `in vec2 vU;flat in vec4 vC;out vec4 oC;void main(){float d=dot(vU,vU);if(d>1.)discard;float w=(1.-d)*(1.-d)/(1.+9.*d);vec3 c=vC.rgb*w;oC=vec4(c,dot(c,vec3(.3,.6,.1))*vC.w);}`;

// ---- 花びら・落ち葉・雪（カメラのまわりの箱の中を、くり返し落ちる）
const PTL_V = PRE + `uniform vec3 uCam,uKeyC,uSky;uniform vec4 uFwd,uPt;uniform float uTime;uniform vec3 uP1,uP2;in vec3 position;in vec4 iE;uniform mat4 viewMatrix,projectionMatrix;out vec2 vU;out vec4 vC;flat out float vT;
void main(){int k=int(uPt.x+.5);float sd=iE.x;vT=uPt.x;if(k==0||iE.y>uPt.y){gl_Position=vec4(3.,3.,3.,1.);return;}float D=uFwd.w;vec3 T=uCam+uFwd.xyz*D*.62,B=vec3(D*1.15,D*.62,D),o;float fs=k==3?1.6:k==2?1.25:.95;vec3 u=vec3(iE.z,iE.w-uTime*fs/B.y*(.75+.5*sd),fract(sd*17.31));float t=uTime*(.7+sd)+sd*40.;u.x+=uTime*uPt.z*.02+.010*sin(t*.7);vec3 q=fract(u-T/B+.5)-.5;o=T+q*B;o.x+=.5*sin(t*1.1);o.z+=.35*cos(t*.9);float a=smoothstep(.5,.42,max(abs(q.x),max(abs(q.y),abs(q.z))))*smoothstep(.0,.5,o.y+.4),s=uPt.w*(.7+.6*fract(sd*5.7))*(D/46.*.55+.45),rt=t*1.3;
 vec4 v=viewMatrix*vec4(o,1.);vec2 e=position.xy*2.,f=e;if(k!=3){float c=cos(rt),d=sin(rt);f=vec2(e.x*c-e.y*d,(e.x*d+e.y*c)*(.42+.58*abs(sin(rt*.83+sd*9.))));}v.xy+=f*s;gl_Position=projectionMatrix*v;vU=e;vC=vec4(mix(uP1,uP2,fract(sd*9.7))*(uSky*1.1+uKeyC*.6+.05),a*smoothstep(1.5,6.,-v.z));}`;
const PTL_F = COM + `in vec2 vU;in vec4 vC;flat in float vT;void main(){float a=vT>2.5?smoothstep(1.,.1,dot(vU,vU))*.92:smoothstep(1.,.85,length(vU*vec2(1.,1.7+.5*vU.x)));a*=vC.a;if(a<.01)discard;vec4 z=fin(vC.rgb);oC=vec4(z.rgb*a,a);}`;

// ---- 空と、街のむこうに続く遠くの街
const SKY_V = PRE + `in vec3 position;uniform mat4 uIV;out vec3 vD;void main(){vec4 q=uIV*vec4(position.xy,1.,1.);vD=q.xyz/q.w;gl_Position=vec4(position.xy,1.,1.);}`;
const SKY_F = COM + UNI + `uniform vec4 uSun,uSk;uniform vec3 uSC,uM1,uM2,uCl,uG0,uG1;in vec3 vD;
float nx(vec2 p,int c){return textureLod(uNz,p,0.)[c];}
float rid(float a,float f,float o){vec2 p=vec2(a*f*.10+o*.37,o*.213);return (nx(p,0)-.5)*1.3+(nx(p*vec2(4.3,1.)+.3,0)-.5)*.42;}
vec3 spot(vec2 q,float th,float s){vec2 g=abs(dFdx(q))+abs(dFdy(q)),i=floor(q),f=q-i;float h=h21(i+s),w=smoothstep(.62,.20,max(g.x,g.y));if(h<th||w<=0.)return vec3(0.);vec2 o=vec2(h21(i+3.1+s),h21(i+7.7+s))*.6+.2;mat2 J=mat2(dFdx(q),dFdy(q));if(abs(determinant(J))<1e-9)return vec3(0.);vec2 d=inverse(J)*(f-o);float r=dot(d,d),b=fract(h*91.);return (b<.45?vec3(.82,.92,1.):b<.93?vec3(1.,.66,.34):vec3(1.,.20,.12))*(exp(-r*.55)+.16*exp(-r*.06))*(.35+1.1*fract(h*37.))*w;}
void main(){vec3 d=normalize(vD-uCam);float el=asin(clamp(d.y,-1.,1.)),az=atan(d.x,-d.z),da=az-uSun.x,gl=exp(-da*da*1.1);vec3 c=mix(uE1,uE0,smoothstep(-.01,.36,el));c=mix(c,uSC,clamp(exp(-max(el,0.)*8.5)*(.22+.78*gl)*uSun.w,0.,1.));{float r=length(vec2(da,(el-uSun.y)*1.5));c+=uSC*(exp(-r*r*20.)*.35+exp(-r*6.)*.18)*uSun.w;float md=smoothstep(uSun.z,uSun.z*.9,length(vec2(da,el-uSun.y)));c+=uSC*md*uSk.w;}
 if(el>-.02){vec2 q=vec2(az*.42+uTime*.0004,el*2.6);float cl=nx(q*vec2(.55,1.),0)*.6+nx(q*vec2(1.7,3.1)+.3,0)*.4;cl=smoothstep(.50,.74,cl+uSk.y)*smoothstep(-.02,.06,el)*smoothstep(.55,.25,el);c=mix(c,mix(uCl,uSC*1.05,exp(-max(el,0.)*7.)*(.25+.75*gl)*uSun.w),cl*.72);
  if(uSk.x>.01){vec2 g=vec2(az,el)*64.,i=floor(g),f=fract(g)-.5;float h=h21(i);vec2 o=vec2(h21(i+3.1),h21(i+7.7))-.5;float hb=fract(h*91.),st=smoothstep(.05+.11*hb*hb,.0,length(f-o*.85))*step(.86,h);c+=vec3(.80,.88,1.)*st*(.10+hb*hb)*uSk.x*smoothstep(.03,.30,el)*(1.-cl)*(1.-.8*gl*uSun.w);}
  for(int i=0;i<3;i++){float k=float(i)/2.,h=mix(.026,.008,k)+rid(az,mix(1.5,3.4,k),float(i)*13.7)*mix(.040,.022,k);float e=smoothstep(.002,-.002,el-h);vec3 m=mix(uM1,uM2,k);m=mix(m,uFog.rgb,smoothstep(h,h-.05,el)*.55);m=mix(m,vec3(.62,.70,.80)*dot(uE1,vec3(.5))+m,uSnow*.4*smoothstep(h-.05,h,el));c=mix(c,m,e);}}
 if(d.y<0.){float t=-uCam.y/d.y;vec3 P=uCam+d*t;float D=length(P.xz-uCam.xz);vec2 q=P.xz;float g=nx(q*.0052,0),b=nx(q*.019,2),r=nx(q*.11,1);vec3 a=mix(uG0,uG1,clamp(b*.8+g*.5-.15,0.,1.))*(.6+.6*g);vec2 u=q/2.7,i=floor(u),f=abs(fract(u)-.5);float px=max(fwidth(u.x),fwidth(u.y)),h=h21(i);a=mix(a,a*mix(.55,1.75,h)*mix(vec3(1.),vec3(1.12,.98,.90),step(.6,h)),smoothstep(.36,.32,max(f.x,f.y))*smoothstep(.7,.2,px));vec3 am=uSky*.75+uKeyC*max(uKey.y,0.)*.8;vec3 o=a*am;if(uSnow>.5)o=mix(o,vec3(.7,.78,.88)*am,.6);
  vec3 L=spot(u/1.6,.50,1.)*.55+spot(u/4.2,.42,9.)*.8+spot(u/11.,.35,23.)*1.0+spot(u/30.,.30,41.)*1.1;o+=L*uNight*1.25;o*=mix(1.,.60,uRg.w);o*=mix(1.,.5,uDim);float k=1.-exp(-max(D-uFwd.w*.75,0.)*uFog.a*1.25);vec3 fc=mix(uFog.rgb,uSC*.55,gl*.16*uSun.w*smoothstep(90.,400.,D));o=mix(o,uMC,clamp(uMi.x*.75*smoothstep(uMi.z,uMi.w*1.3,D)*(.5+.9*nx(q*.008+uTime*.0008,0)),0.,.8));o=mix(o,fc,k);o+=L*uNight*.55*exp(-D*.0075)*k;c=mix(c,o,smoothstep(0.,-.004,d.y));}
 oC=fin(c);}`;

// ---- 名札の字（最後に、そのまま重ねる）。iP＝(左,上,はば,高さ)px iU＝絵の場所 iC＝(濃さ,明るさ,種類,0)
const LAB_V = PRE + `in vec3 position;in vec4 iP,iU,iC;uniform vec4 uPx;out vec2 vU,vQ;out vec4 vC;void main(){vec2 e=position.xy+.5;vec2 p=iP.xy+vec2(e.x,1.-e.y)*iP.zw;vU=iU.xy+vec2(e.x,1.-e.y)*iU.zw;vQ=e;vC=iC;gl_Position=vec4(p.x*uPx.x-1.,1.-p.y*uPx.y,0.,1.);}`;
const LAB_F = PRE + `uniform sampler2D uLb;in vec2 vU,vQ;in vec4 vC;out vec4 oC;void main(){vec4 t=texture(uLb,vU);if(vC.z>.5){float a=smoothstep(0.,.5,min(vQ.x,1.-vQ.x))*vC.x;oC=vec4((vC.z>1.5?vec3(.78,.95,.21):vec3(.80,.86,.92))*a*.9,a*.9);return;}t.rgb*=vC.y;oC=t*vC.x;}`;

export function materials(v) {
  const m = (a, b, o) => v._raw(a.replace('SOLG', ''), b, o), ADD = Core.ADD, S = { side: THREE.DoubleSide }, off = { polygonOffset: true, polygonOffsetFactor: 1.5, polygonOffsetUnits: 2 }, G = { transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, blendEquation: THREE.AddEquation, blendSrcAlpha: THREE.OneFactor, blendDstAlpha: THREE.OneFactor, depthWrite: false, depthTest: false };
  return {
    sol: m(SOL_V, SOL_F.replace('void main(){vec3 P=vP', 'uniform vec3 uGr0,uGr1;\nvoid main(){vec3 P=vP'), S), wtr: m(WTR_V, WTR_F, {}), tre: m(TRE_V, TRE_F, { alphaToCoverage: !v.lite }), man: m(MAN_V, MAN_F, S), car: m(CAR_V, CAR_F, S), sky: m(SKY_V, SKY_F, { depthWrite: false, depthFunc: THREE.LessEqualDepth }), rib: m(RIB_V, RIB_F, { ...ADD, ...S }),
    spr: m(SPR_V, SPR_F, { ...ADD }), ptl: m(PTL_V, PTL_F, { ...ADD }), mst: m(MST_V, MST_F, { ...ADD, depthTest: !!v.lite }), lab: m(LAB_V, LAB_F, { ...ADD, depthTest: false }), lmb: m(LMB_V, LMB_F, G), sSol: m(SOL_V, SHD, { ...S, ...off }), sTre: m(TRE_V.replace('/*SH*/', 'if(k<2&&lf>.5&&uTL[k]<.3){gl_Position=vec4(3.,3.,3.,1.);return;}'), SHD, { ...S, ...off }),
  };
}
