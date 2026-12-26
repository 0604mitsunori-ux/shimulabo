// 髪の3D：光の計算（シェーダー）と、仕上げの絵。髪は1本ずつ「カメラを向く細い帯」。
// つや＝白い帯（表面の反射）と、髪の色がついた帯（中を通ってもどる光）の2本。うしろからの光は、すけて見える
import * as THREE from '../../assets/three/three.module.js';
export { THREE };
export const ENC = .35;   // 明るい所をちぢめて重ね描きの平均をとる（光る髪のふちをなめらかに）
export const NOISE = `precision highp sampler2D;
float h1(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float n1(float x){float i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(h1(i),h1(i+1.),f)*2.-1.;}
float n2(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y);}
float sat(float x){return clamp(x,0.,1.);}
`;
/* ── 髪の帯：頂点側の共通部分 ── */
export const VLIB = NOISE + `
uniform vec2 uRes;uniform float uMinW;uniform mat4 uSM;uniform sampler2D uST;uniform vec4 uSK; // uSK: 影の濃さ, 奥ゆき(遠-近), 1マス, 使うか
out vec3 vP,vT,vC,vN,vH;out vec4 vS,vX,vE;   // vX: 横の位置, すけ, 太さ(px), 種  vE: 光, 根もとからの位置
void ribbon(vec3 P,vec3 T,float side,float w){
 vec4 c=projectionMatrix*viewMatrix*vec4(P,1.),d=projectionMatrix*viewMatrix*vec4(P+T*.012,1.);
 vec2 t=(d.xy/d.w-c.xy/c.w)*uRes;float l=length(t);t=l>1e-5?t/l:vec2(0.,1.);
 float px=w*uRes.y*.5*projectionMatrix[1][1]/c.w,u=max(px,uMinW);
 vX=vec4(side,pow(sat(px/u),.6),u,vX.w);c.xy+=vec2(-t.y,t.x)*side*u*2./uRes*c.w;gl_Position=c;}
void hide(){gl_Position=vec4(3.,3.,3.,1.);vX=vE=vS=vec4(0);vP=vT=vC=vN=vH=vec3(0);}
float up4(vec4 v){return dot(v,(255./256.)/vec4(16777216.,65536.,256.,1.));}
float shade(vec3 P,float j){ // 髪の中を光が進むほど暗くなる影
 if(uSK.w<.5)return 1.;vec3 q=(uSM*vec4(P,1.)).xyz;if(q.x<.004||q.y<.004||q.x>.996||q.y>.996)return 1.;
 float a=j*6.283,r=uSK.z*1.7,s=0.;for(int i=0;i<4;i++){vec2 o=vec2(cos(a),sin(a))*r*(.6+.35*float(i));a+=1.9;float d=(q.z-up4(texture(uST,q.xy+o)))*uSK.y-.012;s+=exp(-max(d,0.)*uSK.x);}return s*.25;}
`;
/* ── 髪の色と光：画素側 ── */
export const HAIRFS = NOISE + `
uniform vec4 uL[4];uniform vec3 uLc[4],uAt,uAb;uniform vec4 uG;uniform float uEnc;
in vec3 vP,vT,vC,vN,vH;in vec4 vS,vX,vE;out vec4 o;   // vH: うしろの光2つと上の光が、どれだけ届くか  vS: 影, まわりの暗さ, つや(0..1), 帯のずれ  vX: 横の位置, すけ, 太さ(px)
float gs(float b,float x){return exp(-.5*x*x/(b*b))/(2.5066*b);}
void main(){
 float al=vX.y;if(al<.02)discard;
 vec3 T=normalize(vT),V=normalize(cameraPosition-vP),c=max(vC,vec3(.0015)),S=vec3(0);
 float fb=n2(vec2(vX.x*(1.1+.42*vX.z)+vX.w*97.,vE.w*5.+vX.w*31.))-.5,fw=sat((vX.z-.75)*.9);c*=1.+fb*1.1*fw;   // 1本の中の、細い筋
 float gl=vS.z,sh=vS.x,ao=vS.y,sr=dot(T,V),cr=sqrt(max(1.-sr*sr,1e-4)),lum=dot(c,vec3(.3,.59,.11));vec3 Vp=(V-sr*T)/cr;
 float bR=mix(.34,.052,gl),bT=mix(.42,.088,gl);
 for(int i=0;i<4;i++){
  vec3 L=uL[i].w>0.?normalize(vec3(uL[i].x,uL[i].y-vP.y,uL[i].z-vP.z)):uL[i].xyz;float k=i==0?sh:i==1?vH.x:i==2?vH.y:vH.z,si=dot(T,L),ci=sqrt(max(1.-si*si,1e-4)),cp=clamp(dot((L-si*T)/ci,Vp),-1.,1.),ch=sqrt(.5+.5*cp),cd=sqrt(max(.5+.5*(cr*ci+sr*si),.06)),x=si+sr+vS.w+fb*.10*fw;
  float fr=.0465+.9535*pow(1.-sqrt(sat(.5+.5*dot(V,L))),5.);
  vec3 q=mix(vec3(1.),min(pow(c/max(lum,.004),vec3(.7)),2.),.38)*(uG.x*gs(bR*(.45+.75*ch),x+.13)*ch*fr*(.25+.75*gl)*(1.+(fb*2.4+fb*fb*3.)*fw));                              // 白い帯
  q+=uG.z*gs(bT,x-.20)*exp(5.*cp-5.)*pow(c,vec3(.62/cd))*(.45+.55*gl);                          // 色のついた帯
  q+=uG.y*gs(bT*.8,x-.05)*exp(-3.65*cp-3.98)*pow(c,vec3(.36/cd))*mix(ao,1.,.25);                // すけた光
  float w=sat((dot(normalize(mix(Vp,vN,.62)),L)+.55)/1.55);
  q+=uG.w*pow(c,vec3(.74))*pow(c/max(lum,.004),vec3(.45*(1.-k)))*w*w*mix(1.,1.35,1.-gl);                 // 髪の中で何度もはねた光
  S+=q*uLc[i]*k;}
 S+=c*mix(uAb,uAt,vN.y*.5+.5)*ao*(1.6-.4*gl);
 S*=mix(1.,.50+.50*sqrt(max(1.-vX.x*vX.x,0.)),sat((vX.z-.9)*.8));                               // 太く見える時は、丸みを付ける
 S+=vE.rgb;float m=max(S.r,max(S.g,S.b));o=vec4(S/(1.+m*uEnc),al);}
`;
export const DEPTHFS = `
#include <packing>
in vec4 vX;out vec4 o;void main(){if(vX.y<.02)discard;o=packDepthToRGBA(gl_FragCoord.z);}`;
/* ── 毛束：ぶら下がった髪・切れて落ちる髪・流れていく髪 ── */
export const BUNDLEVS = VLIB + `
uniform vec4 uB0[8],uB1[8],uB2[8],uQ1[8],uQ2[8],uZ1[8],uZ2[8];uniform vec3 uBC[8],uCamP;uniform vec4 uGo[4],uF,uPi;uniform float uT,uE,uW,uPart,uMir,uGoL,uGlow;
in vec4 aI,aO,aR,aS;   // aI:束,番号,房の位相,長さ  aO:断面の位置,房の中心へ  aR:乱数  aS:状態,始まりの時刻,切る位置,おくれ
float J(float z,float v){float x=z*z*.25*v;return 1.-x*(1.-x*.25*(1.-x*.11111*(1.-x*.0625*(1.-x*.04*(1.-x*.027778*(1.-x*.020408*(1.-x*.015625)))))));} // 鎖の揺れ方（ベッセルの式）
int B;float RD;
vec2 sway(float s,bool z){float v=1.-min(s,1.04);vec4 a=z?uZ1[B]:uQ1[B],b=z?uZ2[B]:uQ2[B];return a.xy*J(2.405,v)+a.zw*J(5.520,v)+b.xy*J(8.654,v);}
vec3 hang(float s,bool z){
 vec4 b0=uB0[B],b1=uB1[B];vec2 c=aO.xy;float ph=b1.w+aI.z,e=smoothstep(.30,1.,s);
 c+=aO.zw*(.30*smoothstep(.02,.35,s)+.42*e);                                                    // 毛先ほど、房にまとまる
 c*=mix(vec2(1.42,.50),vec2(1.,.84),smoothstep(0.,.26,s))*mix(.74,1.,smoothstep(0.,.18,s))*(1.+.16*sin(3.14*s)*smoothstep(0.,.3,s))*(1.-.20*e*e);
 float a=b1.x*smoothstep(.03,.6,s);c+=a*vec2(sin(b1.y*s+ph*.17+b1.w),.7*cos(b1.y*s*.93+ph*.22));
 float th=s*b1.y*2.05+ph*2.4,q=b1.z*smoothstep(.22,.85,s);c+=q*vec2(cos(th),sin(th));
 float fz=aR.w>.955?3.6:1.;c+=fz*vec2(n1(s*3.1+aR.x*91.),n1(s*2.7+aR.y*77.))*(.007+.030*s*s)*(.5+aR.z)*uB2[B].z;
 c+=vec2(sin(uT*.9+ph+s*2.6),cos(uT*.77+ph*1.7+s*2.2))*.010*s*s;                                // 房ごとに、すこしずれて揺れる
 vec2 m=sway(s,z);return vec3(b0.x+c.x+m.x,b0.y-s*b0.w*aI.w+.10*dot(m,m)*s,b0.z+c.y+m.y);}
vec3 bez(float t){float u=1.-t;return uGo[0].xyz*u*u*u+uGo[1].xyz*3.*u*u*t+uGo[2].xyz*3.*u*t*t+uGo[3].xyz*t*t*t;}
vec3 flow(float w){float a=aR.y*6.283+w*1.75+uE*.55,r=(.030+.115*smoothstep(0.,2.4,w)+.05*sin(w*1.9-uE*2.2))*sqrt(aR.z+.03),u=w/uGoL;
 return bez(min(u,1.4))+vec3(.10*cos(a),cos(a),sin(a)*.9)*r+vec3(0.,.13*sin(w*1.55-uE*1.9)+.05*sin(w*3.3-uE*3.+aR.x*2.2),.10*cos(w*1.3-uE*1.5))*smoothstep(0.,1.2,w);}
vec3 at(float u){
 float md=aS.x,s=mix(aS.z,1.,u),t=max(uE-aS.y,0.);vec3 O=vec3(0);
 if(uPart>.5){vec3 P=hang(u*aS.z,true);float k=max(t-.10-.30*aR.x,0.);P.y-=k*k*4.6;P.xz+=(vec2(aR.y,aR.z)-.5)*k*.7;O=P;}
 else if(md<1.5){float g=1.;if(md>.5){g=1.-sat(uE-aS.y);g=1.-g*g*g;}O=hang(u*g,false);}
 else if(md<3.5){                                                                                     // 落ちる
  vec3 P=hang(s,true);float vt=(md<2.5?2.0:2.9)+2.2*aR.x,k=vt/8.6,D=vt*(t-k*(1.-exp(-t/k)));P.y-=D;
  float q=smoothstep(.10,1.15,t);vec2 d=vec2(cos(aR.y*6.283),sin(aR.y*6.283));
  P.xz+=d*q*(.10+.52*aR.z)*(.55+.45*u)*uPi.w;P.xz+=vec2(sin(t*3.1+aR.w*21.+u*2.4),cos(t*2.7+aR.x*19.+u*2.1))*.075*q*(1.-.35*u);
  P.x+=sin(u*3.14+aR.w*6.)*.16*q*(aR.z-.5);
  float F=uF.x+.008+.055*aR.w*aR.z*aR.z,dy=P.y-F,h=.075,y=.5*(dy+sqrt(dy*dy+h*h)),ov=.5*(-dy+sqrt(dy*dy+h*h));P.y=F+y-.02;
  float k2=(aR.z>.5?1.:-1.)*mix(1.1,3.2,aR.x),a0=aR.w*6.283+aR.y*3.;P.xz+=vec2(sin(a0+k2*ov)-sin(a0),(cos(a0)-cos(a0+k2*ov))*.8)/k2;O=P;}
 else{ // 流れていく：切り口から、するすると引き出される
 float d=max(t-aS.w,0.),D=6.4*(d-.42*(1.-exp(-d/.42))),l=(1.-aS.z)*uB0[B].w,w=D-u*l,f=smoothstep(0.,.9,t);vec3 H=vec3(0),Q=vec3(0);
 vec3 o0=vec3((aR.y-.5)*.16,-.07-.05*sin(t*1.7+aR.x*6.),(aR.z-.3)*.20)*f;float ww=.34;
 if(w<ww)H=hang(aS.z+max(-w,0.)/uB0[B].w,true)+o0;if(w>-ww)Q=flow(max(w,0.));
 float m=smoothstep(-ww,ww,w);O=w<=-ww?H:w>=ww?Q:mix(H,Q,m);}
 return O;}
float thru(vec2 q,float q2,vec2 l,float R){float b=dot(q,l);return exp(-(sqrt(b*b+q2)-b)*R*uSK.x);}   // 束の中を、光がどれだけ通るか
void main(){
 B=int(aI.x+.5);float u=position.x,md=aS.x,e=.012;if((uPart>.5&&(md<2.5||md>4.5))||aI.w<=0.){hide();return;}
 vec3 A=at(max(u-e,0.)),C=at(min(u+e,1.)),P=(A+C)*.5,T=C-A;float tl=length(T);if(tl<1e-6){hide();return;}T/=tl;if(u<.001)P=A;if(u>.999)P=C;
 float R=max(uB2[B].w,.02),rh=length(aO.xy)/R,t=max(uE-aS.y,0.),fd=1.,gw=0.,s=md>1.5?mix(aS.z,1.,u):u;
 if(uPart>.5){fd=1.-smoothstep(.55,1.05,t+aR.x*.2);s=u*aS.z;}
 else if(md>1.5&&md<2.5)fd=1.-smoothstep(.7,1.5,t+aR.x*.3);
 else if(md>2.5&&md<3.5)fd=1.-smoothstep(1.7,2.9,t+aR.x*.7);
 else if(md>3.5){gw=smoothstep(.05,.75,t);fd=1.-smoothstep(uGoL*.96,uGoL*1.02,6.4*(max(t-aS.w,0.)-.42)-u*uB0[B].w);}
 if(fd<=.001){hide();return;}
 // 色：1本ずつ少しちがう。根もとは濃く、毛先は明るい
 vec3 c=uBC[B];float v=aR.x-.5,hu=aR.y-.5;c*=exp(v*.62)*vec3(1.+hu*.20,1.,1.-hu*.24);c*=mix(.62,1.22,smoothstep(0.,.95,s));if(aR.w<.10)c*=1.75;
 vec3 nrm=normalize(vec3(aO.x/R,.18,aO.y/R)+vec3(aO.zw/R*-.8,0.).xzy+vec3(0,0,.001));
 // 束の中での暗さ（計算で求める）と、はさみなどの影
 float Rt=max(R,.135);vec2 q=aO.xy/R*mix(.7,1.,smoothstep(0.,.10,s));float q2=1.-min(dot(q,q),1.),ls=length(aO.zw)/max(uB2[B].x,.01);
 float sp=md>1.5?smoothstep(.05,.8,t):0.,spk=md>3.5?1.:.55,sf=mix(thru(q,q2,vec2(-.575,.818),Rt),1.,sp*.55*spk),ao=mix(mix(.22,1.,pow(rh,1.4))*mix(1.,.58,sat(ls)),1.,sp*.40)*mix(.22,1.,smoothstep(0.,.13,s));
 float sd=uMir>.5?1.:shade(P,aR.z);sf*=mix(.12,1.,sd);
 float dim=uB2[B].y;vH=mix(vec3(thru(q,q2,vec2(.79,-.613),Rt),thru(q,q2,vec2(-.80,-.60),Rt),ao),vec3(1.),sp*.35*spk)*dim*mix(.35,1.,smoothstep(0.,.12,s));vS=vec4(sf*dim,ao*dim,mix(.92,.80,s)*(aR.w>.955?.6:1.),(aR.z-.5)*.10+n1(s*7.+aI.z*9.)*.030);
 vC=c;vN=nrm;vT=T;vP=P;float nw=md>.5&&md<1.5?1.-smoothstep(.5,2.4,t):0.;
 vec3 gold=vec3(1.,.60,.26);vC=mix(vC,vec3(.78,.44,.15),gw*.85);vX.w=aR.w;vE.w=s;vE.rgb=gold*(gw*(.05+.85*pow(.5+.5*sin(u*16.+aR.x*9.-t*9.),6.))*uGlow+nw*.20)*(.45+.55*aR.x)*dim;
 if(uPi.z>0.&&md>1.5&&uPart<.5)vE.rgb+=vec3(1.,.93,.84)*uPi.z*exp(-u*u*900.)*3.;                      // 切った瞬間、切り口が光る
 if(uMir>.5){P.y=2.*uF.x-P.y;T.y=-T.y;fd*=smoothstep(uF.y,0.,uF.x-P.y);vC*=.8;vE.rgb*=.7;}
 float w=uW*(.82+.36*aR.y)*mix(1.,.30,smoothstep(.72,1.,s))*mix(.75,1.,smoothstep(0.,.05,s));if(md>3.5)w*=mix(1.,.50,gw);
 ribbon(P,uMir>.5?T:T,position.y,w*sqrt(fd));vX.y*=smoothstep(0.,.35,fd);}
`;
/* ── 背景：暗い美容室（ぼけた鏡の明かり）と、上からの光 ── */
export const BACKFS = NOISE + `
uniform sampler2D uTex;uniform vec2 uAsp;uniform vec4 uBk,uSp;uniform vec3 uBa,uBb,uPar;uniform float uEnc,uT;in vec2 vU;out vec4 o; // uBk: 明かりの強さ, 床の線, 全体, 光の帯  uSp: 光の中心x,y,半径,強さ
void main(){vec2 u=vU,q=u;float hz=uBk.y,fl=0.;if(q.y<hz){fl=sat((hz-q.y)*3.);q.y=2.*hz-q.y;}
 vec2 p=vec2(u.x*uAsp.x,u.y);vec3 c=mix(uBb,uBa,smoothstep(-.2,1.,1.-length((u-vec2(.5,.58))*vec2(1.05,1.0))*1.25));
 vec2 t=(q-.5)*uAsp/max(uAsp.x,uAsp.y*1.7778)*vec2(1.,1.7778)+.5+uPar.xy;vec3 b=texture(uTex,t).rgb;b*=b;c+=b*uBk.x*mix(1.,.22*exp(-fl*1.6),step(.0001,fl))*smoothstep(.0,.16,abs(u.y-hz)+.02);
 float d=length((u-uSp.xy)*vec2(uAsp.x/uAsp.y,1.))/uSp.z;c+=vec3(.36,.17,.20)*uSp.w*exp(-d*d*2.2);
 float a=(u.x-uSp.x)*uAsp.x/uAsp.y,w=.10+.34*(1.1-u.y),be=exp(-a*a/(w*w))*smoothstep(-.15,1.05,u.y)*(.8+.2*n2(vec2(a*7.,uT*.12+u.y)));c+=vec3(.60,.34,.26)*be*uBk.w*step(hz,u.y);
 c*=uBk.z;c+=(h2(gl_FragCoord.xy)-.5)*.004;float m=max(c.r,max(c.g,c.b));o=vec4(max(c,0.)/(1.+m*uEnc),1.);}
`;
/* ── 仕上げ：光のにじみ・色 ── */
export const TRIVS = `out vec2 vU;void main(){vU=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}`;
export const DOWNFS = `uniform sampler2D uI;uniform vec4 uD;uniform float uEnc;in vec2 vU;out vec4 o; // uD: 1マス, しきい値, 最初か
vec3 g(vec2 p){vec3 c=texture(uI,p).rgb;if(uD.w>.5){float m=max(c.r,max(c.g,c.b));c/=max(1.-m*uEnc,.04);c=min(c,vec3(14.));m=max(c.r,max(c.g,c.b));c*=max(m-uD.z,0.)/max(m,1e-3);}return c;}
void main(){vec2 d=uD.xy;o=vec4((g(vU+d*vec2(-1,-1))+g(vU+d*vec2(1,-1))+g(vU+d*vec2(-1,1))+g(vU+d*vec2(1,1)))*.25,1.);}`;
export const UPFS = `uniform sampler2D uI,uJ;uniform vec4 uD;in vec2 vU;out vec4 o;
void main(){vec2 d=uD.xy;vec3 c=texture(uI,vU).rgb*4.+(texture(uI,vU+vec2(d.x,0)).rgb+texture(uI,vU-vec2(d.x,0)).rgb+texture(uI,vU+vec2(0,d.y)).rgb+texture(uI,vU-vec2(0,d.y)).rgb)*2.+texture(uI,vU+d).rgb+texture(uI,vU-d).rgb+texture(uI,vU+vec2(d.x,-d.y)).rgb+texture(uI,vU+vec2(-d.x,d.y)).rgb;o=vec4(c/16.*uD.z+texture(uJ,vU).rgb,1.);}`;
export const POSTFS = NOISE + `
uniform sampler2D uI,uB;uniform vec4 uK,uFl;uniform float uEnc,uT,uFd,uTr;in vec2 vU;out vec4 o; // uK: 明るさ, にじみ, まわりの暗さ, 粒  uFl: 白い光(x,y,強さ), 暗転
vec3 tm(vec3 x){x*=.92;return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){vec4 s=texture(uI,vU);float a=1.-sat(s.a);vec3 c=s.rgb/max(a,.004);if(a<.004)c=vec3(0);float m=max(c.r,max(c.g,c.b));c/=max(1.-m*uEnc,.03);vec3 b=texture(uB,vU).rgb*uK.y;
 vec2 q=vU-.5;float v=1.-uK.z*dot(q,q)*2.;c=c*uK.x*v*uFl.w;b*=uK.x;
 if(uTr>.5){vec3 t=sqrt(tm(c))*a;vec3 g=sqrt(tm(b));t=t+g*(1.-t);o=vec4(t,max(a,max(g.r,max(g.g,g.b))))*uFd;return;}
 c+=b;vec3 l=vec3(dot(c,vec3(.3,.59,.11)));c=mix(l,c,1.06);c=pow(tm(max(c,0.)),vec3(1./2.2));c+=(h2(gl_FragCoord.xy+fract(uT)*61.)-.5)*uK.w;o=vec4(c*uFd,1.);}`;
/* 重ね方：アルファには「まだ見えている背景の割合」を入れる（最初は1。物があれば0になる）。背景なしでも、ふちがきれいに抜ける */
export function blend(m, transparent = false, add = false) { m.blending = THREE.CustomBlending; m.blendEquation = THREE.AddEquation; m.blendSrc = transparent ? THREE.SrcAlphaFactor : THREE.OneFactor; m.blendDst = add ? THREE.OneFactor : transparent ? THREE.OneMinusSrcAlphaFactor : THREE.ZeroFactor; m.blendSrcAlpha = THREE.ZeroFactor; m.blendDstAlpha = add ? THREE.OneFactor : transparent ? THREE.OneMinusSrcAlphaFactor : THREE.ZeroFactor; m.transparent = transparent; return m; }
/* 小物の材質：明るい所をちぢめて出す */
export function std(o, cls = THREE.MeshStandardMaterial, patch) { const m = new cls(o); m.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', '#include <opaque_fragment>\n float mx_=max(gl_FragColor.r,max(gl_FragColor.g,gl_FragColor.b));gl_FragColor.rgb/=1.+mx_*' + ENC.toFixed(3) + ';'); patch?.(s); }; if (patch) m.customProgramCacheKey = () => patch.key || patch.toString().slice(0, 80); return blend(m, !!o?.transparent); }
export const sm = o => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, ...o });
/* 1枚の三角形で画面いっぱいに描く */
export class Quad { constructor() { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); this.m = new THREE.Mesh(g); this.m.frustumCulled = false; this.s = new THREE.Scene(); this.s.matrixAutoUpdate = false; this.s.add(this.m); this.c = new THREE.Camera(); } draw(r, mat, t) { this.m.material = mat; r.setRenderTarget(t); r.render(this.s, this.c); } }
export class Post {
  constructor(r, lite) {
    this.r = r; this.lite = lite; const T = THREE, h = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter, depthBuffer: false, stencilBuffer: false }; this.q = new Quad(); this.n = lite ? 3 : 5;
    this.hdr = new T.WebGLRenderTarget(8, 8, { ...h, depthBuffer: true, samples: 4 }); this.dn = Array.from({ length: this.n }, () => new T.WebGLRenderTarget(4, 4, h)); this.up = Array.from({ length: this.n - 1 }, () => new T.WebGLRenderTarget(4, 4, h));
    const u = o => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, { value: v }])), V4 = (...a) => new T.Vector4(...a), o = { vertexShader: TRIVS, depthTest: false, depthWrite: false, blending: T.NoBlending };
    this.mD = sm({ ...o, fragmentShader: DOWNFS, uniforms: u({ uI: null, uD: V4(), uEnc: ENC }) }); this.mU = sm({ ...o, fragmentShader: UPFS, uniforms: u({ uI: null, uJ: null, uD: V4() }) }); this.mP = sm({ ...o, fragmentShader: POSTFS, uniforms: u({ uI: null, uB: null, uK: V4(1, .1, .3, .02), uFl: V4(0, 0, 0, 1), uEnc: ENC, uT: 0, uFd: 1, uTr: 0 }) }); this.P = this.mP.uniforms;
  }
  size(w, h) { if (w === this.w && h === this.h) return; this.w = w; this.h = h; this.hdr.setSize(w, h); let a = w, b = h; this.dn.forEach((t, i) => { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); t.setSize(a, b); this.up[i]?.setSize(a, b); }); }
  draw(scene, cam, out = null) {
    const r = this.r, q = this.q, D = this.mD.uniforms, U = this.mU.uniforms; r.setRenderTarget(this.hdr); r.setClearColor(0, 1); r.clear(); r.render(scene, cam);
    let s = this.hdr; this.dn.forEach((t, i) => { D.uI.value = s.texture; D.uD.value.set(.5 / t.width * 1.0, .5 / t.height * 1.0, .85, i ? 0 : 1); q.draw(r, this.mD, t); s = t; });
    for (let i = this.n - 2; i >= 0; i--) { U.uI.value = s.texture; U.uJ.value = this.dn[i].texture; U.uD.value.set(1 / s.width, 1 / s.height, 1.05, 0); q.draw(r, this.mU, this.up[i]); s = this.up[i]; }
    this.P.uI.value = this.hdr.texture; this.P.uB.value = s.texture; q.draw(r, this.mP, out);
  }
  dispose() { for (const t of [this.hdr, ...this.dn, ...this.up]) t.dispose(); for (const m of [this.mD, this.mU, this.mP]) m.dispose(); this.q.m.geometry.dispose(); }
}
