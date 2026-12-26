// 髪の3D：頭の髪のシェーダー。1本ぶんの点（位置・ゆれやすさ・まわりの暗さ）を絵の表から読み、カメラを向く細い帯にする
import { THREE, VLIB, NOISE } from './hair3d-gl.js';
/* 光の計算。白い帯（表面）と色のついた帯（中を通った光）は画素で、ほかは点で計算して軽くする */
const LOBE = `
float gs(float b,float x){return exp(-.5*x*x/(b*b))/(2.5066*b);}
struct Lb{float x,cp,ch,cd,k;};
Lb lb(vec3 T,vec3 V,vec3 L){Lb r;float sr=dot(T,V),cr=sqrt(max(1.-sr*sr,1e-4)),si=dot(T,L),ci=sqrt(max(1.-si*si,1e-4));vec3 Vp=(V-sr*T)/cr;r.cp=clamp(dot((L-si*T)/ci,Vp),-1.,1.);r.ch=sqrt(.5+.5*r.cp);r.cd=sqrt(max(.5+.5*(cr*ci+sr*si),.06));r.x=si+sr;r.k=ci;return r;}
`;
export const WIGVS = VLIB + LOBE + `
uniform highp sampler2D tA,tB,tC;uniform ivec2 uKP;uniform vec4 uF1,uC1,uF2,uC2,uS,uY,uWd,uLt,uG,uMa,uMb,uGr,uCr,uEc,uK2,uK3;uniform vec3 uCa,uCb,uAt,uAb;uniform vec4 uL[4];uniform vec3 uLc[4];uniform float uT,uW,uPart,uTm;uniform int uCp;
in vec4 aI,aR,aQ;in float aId;out vec3 vD; // aI: 向き, 外がわ度, 房の中での離れ, 長さ  aR: 乱数  aQ: 切る位置, 切れる時刻, 区分け, 順番
ivec2 IO;float g1,g2;
vec3 rd(sampler2D t,float x,out vec2 q){int k=min(int(x),uKP.x-2);float f=x-float(k);vec4 a=texelFetch(t,IO+ivec2(k,0),0),b=texelFetch(t,IO+ivec2(k+1,0),0);q=mix(vec2(floor(a.w)/31.,fract(a.w)),vec2(floor(b.w)/31.,fract(b.w)),f);return mix(a.xyz,b.xyz,f);}
float fro(vec4 F,vec4 C,float u,float y){float d=dot(C,vec4(u,(1.15-y)/2.8,aQ.w,aR.x)),x=(F.x-d)/max(F.y,1e-3);if(F.z>.5){if(x<=0.)return 0.;return 1.-exp(-3.4*x)*cos(6.5*x*(.8+.4*aR.y));}return smoothstep(0.,1.,x);}
vec3 pos(float u,out vec2 q){float x=u*float(uKP.x-1);vec2 a;vec3 P=rd(tA,x,q);float y=P.y;g1=fro(uF1,uC1,u,y);g2=fro(uF2,uC2,u,y);
 if(uS.z>.5){int s=int(aQ.z+.5);g2=s==0?uLt.x:s==1?uLt.y:s==2?uLt.z:s==3?uLt.w:0.;if(uPart>.5)g2=uTm>=aQ.y?0.:step(aQ.z,3.5);}
 if(uS.x>.5&&abs(g1)>.001){P=mix(P,rd(tB,x,a),g1);q=mix(q,a,sat(g1));}
 if(uS.y>.5&&abs(g2)>.001){P=mix(P,rd(tC,x,a),g2);q=mix(q,a,sat(g2));}
 return P;}
vec3 mv(vec3 p,float w){float a=uY.x-uY.y*w-uY.z*w*w,c=cos(a),s=sin(a);p.xz+=w*uWd.x*vec2(sin(uT*1.1+aI.x*3.+p.y*2.1)+.5*sin(uT*2.3+aI.x*7.+p.y),cos(uT*.9+aI.x*2.+p.y*1.7));p.y+=w*uWd.y;return vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);}
vec3 rot(vec3 v,vec3 k,float a){float c=cos(a),s=sin(a);return v*c+cross(k,v)*s+k*dot(k,v)*(1.-c);}
vec3 lvl(float l){ // 脱色：黒→こげ茶→赤茶→オレンジ→黄→うすい金
 vec3 c=vec3(.0085,.0055,.0050);c=mix(c,vec3(.050,.016,.0078),smoothstep(0.,1.,l));c=mix(c,vec3(.200,.052,.014),smoothstep(1.,2.,l));c=mix(c,vec3(.470,.175,.036),smoothstep(2.,3.,l));c=mix(c,vec3(.560,.290,.075),smoothstep(3.,4.,l));c=mix(c,vec3(.610,.395,.150),smoothstep(4.,5.,l));return mix(c,vec3(.640,.460,.225),smoothstep(5.,6.,l));}
void main(){
 int i=int(aId+.5);IO=ivec2((i%uKP.y)*uKP.x,i/uKP.y);float u=position.x,e=.6/float(uKP.x-1);vec2 q,q2;vX.w=aR.w;
 float c1=uK3.y>.5&&aQ.w>0.&&aQ.w<.995&&uTm>=uK3.x?aQ.w:1.,t2=uTm-aQ.y,cu=t2>=0.?min(aQ.x,c1):c1,u0,u1;if(uPart<.5)u*=cu;else{u0=cu;u1=t2>=0.?c1:1.;if(u0>u1-.004){hide();return;}u=mix(u0,u1,u);}
 vec3 A=pos(max(u-e,0.),q),C=pos(min(u+e,1.),q2);if(uCp>1&&uPart<.5){int ci=gl_InstanceID%uCp;if(ci>0){float s1=float(ci)*17.3+aR.x*91.;vec3 of=(vec3(h1(s1),h1(s1+3.7),h1(s1+8.1))-.5)*.058,nn=normalize(A-vec3(0.,.25,-.08));of-=nn*dot(of,nn)*.8;A+=of;C+=of+(vec3(h1(s1+1.),h1(s1+5.),h1(s1+9.))-.5)*.010;}}A=mv(A,q.x);C=mv(C,q2.x);q=(q+q2)*.5;vec3 P=(A+C)*.5,T=C-A;float tl=length(T);if(tl<1e-6){hide();return;}T/=tl;if(u<e)P=mix(A,P,u/e);if(u>1.-e)P=mix(C,P,(1.-u)/e);
 float fd=1.,tp=position.x;
 if(uPart>.5){float t=t2>=0.?t2:uTm-uK3.x;fd=1.-smoothstep(uK2.x,uK2.x+.7,t+aR.x*.4);if(fd<=.001){hide();return;}vec2 w;vec3 M=pos((u0+u1)*.5,w);M=mv(M,w.x);float lk=h1(floor(aI.x*5.5)*3.1+7.),l2=h1(floor(aI.x*5.5)*5.7+2.),e2=smoothstep(.12,1.,t);vec3 ax=normalize(vec3(cos(lk*20.),(aR.z-.5)*.5,sin(lk*20.))+vec3(aR.y-.5,0.,aR.w-.5)*.8),d=P-M;float an=e2*((l2-.5)*uK2.y*.55+(aR.x-.5)*uK2.y*.45*t);d=rot(d,ax,an);T=rot(T,ax,an);float k=.14+.16*lk+.26*aR.x*aR.x,D=(k*7.5)*(t-k*(1.-exp(-t/k)));
  M.y-=D;vec3 od=normalize(vec3(M.x,0.,M.z)+.001);M+=od*uK2.z*(1.-exp(-t*2.4))*(.4+aR.y)+vec3(sin(t*3.+aR.z*20.),0.,cos(t*2.6+aR.w*17.))*.05*min(t,1.);P=M+d;q=vec2(1.,.9);}
 float w=uW*(.80+.40*aR.y)*mix(1.,uK2.w,smoothstep(.80,1.,tp))*mix(.72,1.,smoothstep(0.,.05,u))*sqrt(fd);
#ifdef DEPTH
 ribbon(P,T,position.y,w*2.2);
#else
 // 色
 float cg=uS.w>.5?g2:g1,hu=aR.y-.5,v=aR.x-.5;cg=sat(cg);vec3 c=mix(uCa,uCb,cg);
 if(uGr.w>.5){float l=uGr.x-uGr.y*u+uGr.z*(aR.z-.5)+.35*sin(aI.x*5.);c=lvl(clamp(l,0.,6.));}
 else if(uGr.x+uGr.y>0.){float k=fract(aR.w*7.31+aR.z*3.17);vec3 wh=vec3(.44,.425,.41)*(.75+.5*aR.x);float gw=k<uGr.x?mix(1.,k<uGr.y?1.:0.,cg):0.;c=mix(c,wh,gw);}
 c*=exp(v*mix(uMa.y,uMb.y,cg))*vec3(1.+hu*.16,1.,1.-hu*.20);c*=mix(mix(uMa.z,uMb.z,cg),mix(uMa.w,uMb.w,cg),smoothstep(0.,1.,u));
 float cm=uCr.w*sat(g1)*(1.-sat(g2)),gl=mix(uMa.x,uMb.x,cg)*(aR.w>.96?.7:1.);c=mix(c,uCr.rgb*(.8+.3*aR.x),cm);gl=mix(gl,.62,cm);
 // 光
 vec3 V=normalize(cameraPosition-P),N=normalize(vec3(P.x,(P.y-.25)*.55,P.z+.0)+vec3(0,0,.001));float ao=q.y*mix(.35,1.,smoothstep(0.,.16,u*aI.w)),sh=shade(P,aR.z);if(uPart>.5){sh=1.;ao=1.;}ao=mix(ao,1.,.06);if(aQ.w<0.){float nb=-aQ.w*sat(uLt.x)*smoothstep(-.25,.10,P.y)*(1.-smoothstep(1.02,1.22,P.y));sh*=1.-.80*nb;ao*=1.-.72*nb;gl*=1.-.35*nb;}
 c=max(c,vec3(.0015));float lum=dot(c,vec3(.3,.59,.11));vec3 S=vec3(0);float bT=mix(.42,.105,gl),bR=mix(.34,.075,gl);vec3 Vp=normalize(V-dot(T,V)*T),tn=min(pow(c/max(lum,.004),vec3(.7)),2.);
 for(int j=0;j<4;j++){vec3 L=uL[j].xyz;Lb r=lb(T,V,L);float k=j==0?sh:j==3?ao*smoothstep(-.35,.45,dot(N,L)):mix(ao,1.,.15)*smoothstep(-.35,.45,dot(N,L));vec3 s=vec3(0);float x=r.x+(aR.z-.5)*.08;
  if(j>0){float fr=.0465+.9535*pow(1.-sqrt(sat(.5+.5*dot(V,L))),5.);s+=mix(vec3(1.),tn,.38)*(j==3?.45:1.)*uG.x*gs(bR*(.45+.75*r.ch),x+.13)*r.ch*fr*(.25+.75*gl);s+=uG.z*gs(bT,x-.20)*exp(5.*r.cp-5.)*pow(c,vec3(.62/r.cd))*(.45+.55*gl);}
  s+=uG.y*gs(bT*.9,x-.05)*exp(-3.65*r.cp-3.98)*pow(c,vec3(.36/r.cd))*mix(ao,1.,.25);
  float dw=sat((dot(normalize(mix(Vp,N,.66)),L)+.50)/1.50);s+=uG.w*pow(c,vec3(.74))*pow(c/max(lum,.004),vec3(.45*(1.-k)))*dw*dw*mix(1.,1.35,1.-gl);S+=s*uLc[j]*k;}
 S+=c*mix(uAb,uAt,N.y*.5+.5)*ao*(1.6-.4*gl);
 vD=S;vC=c;vN=N;vT=T;vP=P;vS=vec4(sh*mix(.35,1.,ao),ao,gl,(aR.z-.5)*.07+n1(u*aI.w*2.3+aI.x*5.)*.030);vH=vec3(ao);vE=vec4(uEc.rgb*(4.*sat(g1)*(1.-sat(g1))*uEc.w)*(.4+.6*aR.x),u);
 ribbon(P,T,position.y,w);vX.y*=smoothstep(0.,.3,fd);
#endif
}`;
export const WIGFS = NOISE + LOBE + `
uniform vec4 uL[4];uniform vec3 uLc[4];uniform vec4 uG;uniform float uEnc;
in vec3 vP,vT,vC,vD,vN,vH;in vec4 vS,vX,vE;out vec4 o;
void main(){float al=vX.y;if(al<.02)discard;vec3 T=normalize(vT),V=normalize(cameraPosition-vP),c=max(vC,vec3(.0015));float gl=vS.z,fw=sat((vX.z-.75)*.9),fb=n2(vec2(vX.x*(1.1+.42*vX.z)+vX.w*97.,vE.w*7.+vX.w*31.))-.5,lum=dot(c,vec3(.3,.59,.11));
 vec3 S=vD*(1.+fb*.9*fw),tn=mix(vec3(1.),min(pow(c/max(lum,.004),vec3(.7)),2.),.38);float bR=mix(.34,.050,gl),bT=mix(.42,.085,gl);
 {int i=0;vec3 L=uL[i].xyz;Lb r=lb(T,V,L);float x=r.x+vS.w+fb*.10*fw,fr=.0465+.9535*pow(1.-sqrt(sat(.5+.5*dot(V,L))),5.),fc=smoothstep(-.30,.30,dot(vN,L));
  S+=(tn*(uG.x*gs(bR*(.45+.75*r.ch),x+.13)*r.ch*fr*(.25+.75*gl)*(1.+(fb*2.4+fb*fb*3.)*fw))+uG.z*gs(bT,x-.20)*exp(5.*r.cp-5.)*pow(c,vec3(.62/r.cd))*(.45+.55*gl))*uLc[i]*(i==0?vS.x:vS.y)*fc;}
 S*=mix(1.,.50+.50*sqrt(max(1.-vX.x*vX.x,0.)),sat((vX.z-.9)*.8));S+=vE.rgb;float m=max(S.r,max(S.g,S.b));o=vec4(S/(1.+m*uEnc),al);}
`;
