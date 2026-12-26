// マルプーと暮らす：3Dの背景を描く（土台は「担任、はじめました。」と同じ）（はね返りの光は前もって計算ずみ／日なたと影はその場で計算）
import * as THREE from '../../assets/three/three.module.js';
import { Geo, rng, MAT } from './geo.js';
import { SCENES } from './scenes.js';
import { drawDecals, redraw, leafTex } from './decals.js';
export const probes = [];
export { THREE, SCENES };
const V = new URL(import.meta.url).search, here = u => new URL(u + V, import.meta.url).href;
const lin = h => { const c = new THREE.Color(h); return new THREE.Vector3(c.r, c.g, c.b); };

const NOI = `
float h12(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float n2(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h12(i),h12(i+vec2(1,0)),f.x),mix(h12(i+vec2(0,1)),h12(i+vec2(1,1)),f.x),f.y);}
float f2(vec2 p){return n2(p)*.5+n2(p*2.03+7.1)*.25+n2(p*4.1+3.7)*.125+n2(p*8.3+1.9)*.0625;}
`;
const SHADOW = `
#ifdef NOSUN
uniform vec4 shK;varying vec4 vS;float shade(vec3 n,vec3 s){return 0.;}
#else
uniform highp sampler2DShadow tSh;uniform vec4 shK;varying vec4 vS;
float shade(vec3 n,vec3 s){if(shK.x<.5)return 1.;vec3 q=vS.xyz;if(q.x<.002||q.x>.998||q.y<.002||q.y>.998||q.z>1.)return shK.w;
 float a=h12(gl_FragCoord.xy)*6.283,c=cos(a),d=sin(a),r=shK.y;mat2 m=mat2(c,d,-d,c);float o=0.;
 o+=texture(tSh,vec3(q.xy+m*vec2(.95,.1)*r,q.z));o+=texture(tSh,vec3(q.xy+m*vec2(-.45,.75)*r,q.z));o+=texture(tSh,vec3(q.xy+m*vec2(-.3,-.62)*r,q.z));o+=texture(tSh,vec3(q.xy+m*vec2(.28,-.12)*r*.7,q.z));
 #ifdef HQ
 o+=texture(tSh,vec3(q.xy+m*vec2(.55,.8)*r,q.z));o+=texture(tSh,vec3(q.xy+m*vec2(-.95,-.05)*r,q.z));o+=texture(tSh,vec3(q.xy+m*vec2(.35,-.92)*r,q.z));o+=texture(tSh,vec3(q.xy+m*vec2(-.1,.3)*r*.6,q.z));return o*.125;
 #else
 return o*.25;
 #endif
}
#endif
`;
const DOGS = `
#ifndef NOSUN
uniform highp sampler2DShadow tSd;
#endif
uniform mat4 sdM;uniform float sdK;uniform vec4 bl[24];uniform int bn;
float dogS(vec3 p,vec3 n){
 #ifndef NOSUN
 if(sdK>.5){vec3 q=(sdM*vec4(p+n*.004,1.)).xyz;if(q.x>.002&&q.x<.998&&q.y>.002&&q.y<.998&&q.z<1.){float a=h12(gl_FragCoord.xy+3.)*6.283,c=cos(a),d=sin(a);mat2 m=mat2(c,d,-d,c);float e=.0042,o=0.;o+=texture(tSd,vec3(q.xy+m*vec2(.95,.1)*e,q.z));o+=texture(tSd,vec3(q.xy+m*vec2(-.45,.75)*e,q.z));o+=texture(tSd,vec3(q.xy+m*vec2(-.3,-.62)*e,q.z));o+=texture(tSd,vec3(q.xy+m*vec2(.28,-.12)*e,q.z));return o*.25;}}
 #endif
 return 1.;}
float dogO(vec3 p,vec3 n){float o=1.;for(int i=0;i<24;i++){if(i>=bn)break;vec3 d=bl[i].xyz-p;float l=dot(d,d)+1e-5,r=bl[i].w;if(l>r*r*60.)continue;o*=1.-min(.90,max(dot(n,d)/sqrt(l),0.)*r*r/l*1.15);}return o;}
`;
const FOG = `uniform vec4 fog;vec3 mist(vec3 c,float d){float f=1.-exp(-d*fog.w);return mix(c,fog.rgb,f*f*(3.-2.*f)*.92);}`;

const VS = `
attribute vec3 col,bk;attribute float mt,em,gp;uniform mat4 shM;uniform float bkS,gv[12];
varying vec3 vP,vN,vC,vB;varying vec2 vU;varying float vE,vD;varying vec4 vS;flat varying int vM;
void main(){vP=position;vN=normal;vC=col;vB=bk;vU=uv;vE=em;vM=int(mt+.5);vS=shM*vec4(position+normal*.02,1.);vec4 m=viewMatrix*vec4(position,1.);vD=length(m.xyz);gl_Position=gv[int(gp+.5)]>.5?projectionMatrix*m:vec4(9.,9.,9.,1.);}`;
const FS = `
varying vec3 vP,vN,vC,vB;varying vec2 vU;varying float vE,vD;flat varying int vM;
uniform sampler2D tA,tR;uniform vec3 sunD,sunC,skyC,horC;uniform float bkS,refl,time;uniform vec2 res;uniform vec3 fil;
${NOI}${SHADOW}${DOGS}${FOG}
float ln(float x,float w){float f=fwidth(x)+1e-5;return 1.-smoothstep(w,w+f,abs(x));}
void main(){
 vec3 N=normalize(vN),Vw=normalize(cameraPosition-vP);if(refl<-.5&&vP.y<.02)discard;if(gl_FrontFacing==(refl<-.5))N=-N;
 vec3 a=pow(vC,vec3(2.2));float gl=0.,sp=0.,rough=.0;vec2 p=abs(N.y)>.6?vP.xz:(abs(N.x)>.6?vP.zy:vP.xy);float far=smoothstep(26.,6.,vD);
 if(vM==1||vM==12){float w=vM==1?.092:.062;vec2 q=vM==1?vP.xz:vP.xz;float r=floor(q.x/w),o=h12(vec2(r,3.));float s=floor(q.y/1.3+o*7.);float t=h12(vec2(r,s));
  float g=f2(vec2(q.x*70.,q.y*2.2+t*40.));a*=mix(1.,.80+.36*t,.75)*mix(1.,.80+.42*g,far);float e=min(abs(fract(q.x/w)-.0),1.-fract(q.x/w));a*=1.-.42*far*(1.-smoothstep(0.,.05+fwidth(q.x/w),e));float f=fract(q.y/1.3+o*7.);a*=1.-.38*far*(1.-smoothstep(0.,.004,min(f,1.-f)));
  gl=vM==1?.34:.62;rough=(g-.5)*.012+(t-.5)*.004;
  if(vM==12){vec2 c=vec2(abs(q.x),q.y);float L=0.;L=max(L,ln(c.x-6.4,.03)*step(-11.,c.y)*step(c.y,9.));L=max(L,ln(c.y+11.,.03)*step(c.x,6.4));L=max(L,ln(c.y+1.,.03)*step(c.x,6.4));L=max(L,ln(length(vec2(q.x,q.y+1.))-1.8,.03));
   vec2 k=vec2(abs(c.x-4.3),q.y+9.9);L=max(L,ln(k.x-1.7,.028)*step(-1.1,k.y)*step(k.y,4.2));L=max(L,ln(k.y-4.2,.028)*step(k.x,1.7));L=max(L,ln(length(k-vec2(0.,4.2))-1.7,.028)*step(4.2,k.y));a=mix(a,vec3(.92,.93,.9),L*.9);
   float B=max(ln(c.x-4.9,.028)*step(-9.6,q.y)*step(q.y,6.),ln(abs(q.y+1.8)-6.,.028)*step(c.x,4.9));a=mix(a,vec3(.75,.12,.10),B*.8);}
 }else if(vM==2){float g=f2(vec2(vU.x*3.,vU.y*46.)+floor(vP.xz*2.)*3.7);a*=mix(1.,.74+.52*g,far*.8+.2);gl=.07;sp=.12;}
 else if(vM==3){a*=.82+.34*n2(p*90.)*far+.16*f2(p*.8);}
 else if(vM==4){float g=f2(p*.35),h=n2(p*vec2(38.,22.)),k=n2(p*7.);a*=vec3(.74,.80,.62)+vec3(.5,.42,.42)*g+(.55*(h-.5)+.3*(k-.5))*far;a=mix(a,a*vec3(1.25,1.1,.7),smoothstep(.45,.7,f2(p*.13+4.)));}
 else if(vM==5){float s=f2(p*.7),q=n2(p*24.);a*=.80+.30*s+.12*(q-.5)*far;if(abs(N.y)>.6){vec2 t=abs(fract(p/2.)-.5);a*=1.-.35*(1.-smoothstep(0.,.006+fwidth(p.x)*.5,.5-max(t.x,t.y)));a*=1.-.25*smoothstep(.52,.75,f2(p*.33+9.));gl=.10*smoothstep(.55,.75,f2(p*.33+9.));}}
 else if(vM==6){vec2 q=p/.3,i=floor(q),f=abs(fract(q)-.5);float e=.5-max(f.x,f.y);a*=.90+.16*h12(i);a*=1.-.40*(1.-smoothstep(.006,.016+fwidth(q.x),e));gl=.30;rough=(h12(i)-.5)*.004;}
 else if(vM==7){a*=.92+.14*n2(vU*vec2(60.,8.));}
 else if(vM==9){a*=.93+.10*f2(p*3.);a=mix(a,a*vec3(.86,.93,1.06),.5);float s=h12(floor(vP.xz*140.)+floor(Vw.xy*18.));sp=step(.9965,s)*far*9.*step(vD,9.);}
 else if(vM==10){if(abs(N.y)>.6){vec2 q=p/vec2(.21,.105);q.x+=.5*mod(floor(q.y),2.);vec2 i=floor(q),f=fract(q);float e=min(min(f.x,1.-f.x)*2.,min(f.y,1.-f.y));float t=h12(i);a*=mix(1.,.76+.44*t,far);a=mix(a,a*vec3(1.08,.90,.84),step(.72,t)*far);a*=1.-.42*far*(1.-smoothstep(.02,.08+fwidth(q.y),e));a*=.88+.24*f2(p*.6);gl=.05;}
  else{vec2 q=p/vec2(.215,.072);q.x+=.5*mod(floor(q.y),2.);vec2 i=floor(q),f=fract(q);float e=min(min(f.x,1.-f.x)*3.,min(f.y,1.-f.y));float t=h12(i);a*=mix(1.,.74+.5*t,far);a=mix(vec3(.55,.52,.47),a,mix(1.,smoothstep(.06,.12+fwidth(q.y),e),far*.9));}}
 else if(vM==11){a*=.78+.34*f2(p*.9)+(.24*(n2(p*31.)-.5)+.16*(n2(p*9.)-.5))*far;}
 else if(vM==13){float x=vU.x*26.,i=floor(x+.35*sin(vU.x*9.)),f=fract(x+.35*sin(vU.x*9.));float t=h12(vec2(i,floor(vU.x/50.)+3.)),h=.70+.28*h12(vec2(i,9.)),y=vU.y/.30;vec3 c=.5+.5*cos(6.283*(vec3(.02,.33,.62)*1.+t*3.1));c=mix(vec3(dot(c,vec3(.33))),c,.55)*(.25+.55*h12(vec2(i,5.)));c=pow(c,vec3(1.6));if(t>.72)c=vec3(.62,.55,.42)*(.6+.5*t);
  float in_=step(y,h)*step(.03,t);float bd=smoothstep(0.,.10,f)*smoothstep(1.,.90,f);c*=.35+.65*bd;float b=ln(y-.18,.012)+ln(y-h*.80,.010);c=mix(c,vec3(.75,.62,.30),b*.6*bd);a=mix(vec3(.018,.012,.008),c,in_);}
 else if(vM==14){vec4 t=texture2D(tA,vU);a=pow(t.rgb,vec3(2.2));}
 else if(vM==8){sp=.9;gl=.16;}
 else if(vM==17){sp=1.1;gl=.30;}
 else if(vM==20){float r=sin(p.x*9.+f2(p*1.3)*9.+p.y*22.);a*=.86+.10*f2(p*2.1)+(.05*r+.22*(n2(p*160.)-.5)+.12*(n2(p*34.)-.5))*far;float wt=smoothstep(.66,.86,vU.x);a*=1.-.42*wt;gl=.5*wt;}
 else if(vM==21){vec2 q=p*62.;float h=n2(q)*.6+n2(q*2.3+7.)*.4;a*=mix(1.,.66+.52*h,far)*(.93+.12*n2(p*5.));}
 else if(vM==22){vec2 q=vU*vec2(150.,150.);vec2 i=floor(q),f=fract(q)-.5;float o=mod(i.x+i.y,2.);float e=o>.5?f.x:f.y,l=o>.5?f.y:f.x,fd=1.-smoothstep(.12,.6,max(fwidth(q.x),fwidth(q.y)));a*=mix(1.,(.80+.26*(1.-4.*e*e))*(1.-.30*smoothstep(.30,.5,abs(l))),fd);a*=.92+.16*n2(vU*vec2(26.,140.))*far+.05*(n2(vU*9.)-.5);}
 else if(vM==23){a*=.95+.08*n2(vU*vec2(90.,90.));}
 else if(vM==18){float f=f2(vP.xy*5.+vP.z*4.);a=mix(a,vec3(.35,.42,.16),smoothstep(.46,.52,f));sp=.4;gl=.15;}
 float s=shade(N,sunD)*dogS(vP,N),d=max(dot(N,sunD),0.);vec3 sk=vB*vB*bkS*dogO(vP,N);sk+=fil*(.35+.65*smoothstep(0.,.10,dot(sk,vec3(.33))))*(.82+.18*N.y);vec3 L=sk+sunC*s*d;
 if(vM==16||vM==7||vM==23)L+=sunC*s*max(-dot(N,sunD),0.)*(vM==16?.55:vM==23?.8:.42);

 if(vM==19){vec2 q=vP.xz;float t=time;vec2 g=vec2(0.);float A=.055;vec2 k=vec2(.3,1.);float fq=.9;for(int i=0;i<5;i++){float ph=dot(q,k)*fq+t*(.9+.35*float(i));g+=k*cos(ph)*A;k=mat2(.8,-.6,.6,.8)*k;fq*=1.7;A*=.72;}g+=(vec2(n2(q*5.+t*.9),n2(q*5.-t*.8+9.))-.5)*.22*far;float dist=smoothstep(60.,4.,vD);N=normalize(vec3(-g.x*dist,1.,-g.y*dist-.02));
  float dp=vU.y;float fr=.02+.98*pow(1.-max(dot(N,Vw),0.),5.);vec3 R=reflect(-Vw,N);R.y=abs(R.y);vec3 sk=mix(horC,skyC,pow(clamp(R.y,0.,1.),.55))*.62;vec3 deep=a*(skyC*.55+sunC*.12);vec3 sh=pow(vec3(.36,.72,.70),vec3(2.2))*(sunC*.30+skyC*.6);vec3 c=mix(mix(sh,deep,smoothstep(0.,14.,dp)),sk,min(fr,.75));
  vec3 H=normalize(Vw+sunD);c+=sunC*pow(max(dot(N,H),0.),220.)*2.6;float n=f2(q*1.6+vec2(t*.12,t*.05)),wv=fract(dp*.16+t*.085+n*.22);float fo=smoothstep(.80,.97,wv)*smoothstep(1.,.985,wv)*smoothstep(17.,3.,dp);float ed=.55+.5*sin(t*.53)+n*.8;fo=max(fo,smoothstep(ed+.5,ed+.05,dp));fo*=.55+.6*n2(q*13.+t*.6);c=mix(c,vec3(.92)*(skyC*.4+horC*.35+sunC*.28),clamp(fo,0.,.95));gl_FragColor=vec4(mist(c,vD),vD*.01);return;}
 vec3 c=a*L;float fr=pow(1.-max(dot(N,Vw),0.),5.);
 if(refl>.5&&N.y>.9&&(vM==1||vM==12||vM==6)&&vP.y<.02){vec2 u=gl_FragCoord.xy/res+vec2(rough,rough*2.);vec3 r=texture2D(tR,u).rgb*.4+texture2D(tR,u+vec2(.0025,.008)).rgb*.3+texture2D(tR,u-vec2(.0025,.008)).rgb*.3;c+=r*(gl*.16+gl*1.3*fr);}
 else if(gl>0.){vec3 R=reflect(-Vw,N);vec3 e=mix(horC,skyC,clamp(R.y*1.4,0.,1.))*.5;float o=clamp(dot(sk,vec3(.6)),0.,1.);c+=e*o*(gl*.12+gl*fr);}
 if(sp>0.){vec3 H=normalize(Vw+sunD);c+=sunC*s*pow(max(dot(N,H),0.),vM==9?6.:70.)*sp*.28;}
 c+=a*vE*(vM==14?1.4:1.);
 gl_FragColor=vec4(mist(c,vD),vD*.01);}`;

// 葉・花びらのあつまり（小さな板をたくさん）
const LVS = `
attribute vec3 o,nn;attribute vec4 q;attribute float ti;uniform mat4 shM;uniform float time,wind;varying vec2 vU;varying vec3 vN,vP;varying float vA,vT,vD;varying vec4 vS;
void main(){vec3 c=o;float w=sin(time*1.1+c.x*.7+c.z*.5)*.5+sin(time*2.3+c.x*1.9+c.y)*.25;c.x+=w*.035*wind;c.y+=w*.012*wind;
 vec3 f=normalize(mix(nn,normalize(cameraPosition-c),.55)),r=normalize(cross(vec3(0,1,0),f)),u=cross(f,r);float a=q.y+w*.05*wind,C=cos(a),S=sin(a);vec2 k=position.xy*q.x;k=vec2(k.x*C-k.y*S,k.x*S+k.y*C);
 vec3 p=c+r*k.x+u*k.y;p-=f*dot(position.xy,position.xy)*q.x*.22;vP=p;vN=nn;vA=q.z;vT=ti;vU=(position.xy+.5)*.5+vec2(mod(q.w,2.),floor(q.w*.5))*.5;vS=shM*vec4(p+nn*.05,1.);vec4 m=viewMatrix*vec4(p,1.);vD=length(m.xyz);gl_Position=projectionMatrix*m;}`;
const LFS = `
varying vec2 vU;varying vec3 vN,vP;varying float vA,vT,vD;uniform sampler2D tL;uniform vec3 c0,c1,sunD,sunC,ambU,ambD;uniform float tr;${NOI}${SHADOW}${FOG}
void main(){vec4 t=texture2D(tL,vU);float al=(t.a-.42)/max(fwidth(t.a),1e-3)+.5;
 #ifdef DEPTH
 if(t.a<.42)discard;gl_FragColor=vec4(1.);
 #else
 if(al<.05)discard;vec3 a=mix(c0,c1,clamp(vT*.75+t.g*.4-.08,0.,1.))*(.62+.5*t.r);a=mix(a,a*vec3(1.1,.62,.68),t.b*tr);vec3 N=normalize(vN),V=normalize(cameraPosition-vP);float s=shade(N,sunD),d=clamp(dot(N,sunD)*.62+.38,0.,1.);float b=pow(clamp(dot(-V,sunD)*.5+.5,0.,1.),3.);
 vec3 L=mix(ambD,ambU,N.y*.5+.5)*vA+sunC*s*(d*.72+b*.75)*mix(.55,1.,vA);vec3 c=a*L;gl_FragColor=vec4(mist(c,vD),vD*.01);
 #endif
}`;
const KIND = { sakura: { c0: '#ff94b8', c1: '#ffe0ea', n: 20, s: .52, t: 'sakura', tr: .35 }, green: { c0: '#3f7d33', c1: '#a9d05a', n: 17, s: .56, t: 'leaf', tr: 0 }, autumn: { c0: '#b4552a', c1: '#f2b84b', n: 17, s: .54, t: 'leaf', tr: 0 }, grassy: { c0: '#4f8f38', c1: '#a6d062', n: 62, s: .21, t: 'grass', tr: 0 } };

// 空中を舞うもの。すべて頂点の計算だけで動く
const FXV = `attribute vec4 s;uniform float time,ar,sz,far;uniform vec3 box,org,vel;varying vec2 vU;varying vec4 vC;varying float vK;
${NOI}
mat3 rx(float a){float c=cos(a),s=sin(a);return mat3(1,0,0,0,c,s,0,-s,c);}mat3 ry(float a){float c=cos(a),s=sin(a);return mat3(c,0,-s,0,1,0,s,0,c);}mat3 rz(float a){float c=cos(a),s=sin(a);return mat3(c,s,0,-s,c,0,0,0,1);}
void main(){vU=position.xy;vK=s.w;float t=time;
 #ifdef BURST
 float T=5.2,k=floor(s.x*7.),ph=t/T+k*.143,cy=floor(ph),u=fract(ph)*T;vec2 h=vec2(h12(vec2(k,cy)),h12(vec2(cy,k+9.)));vec3 c=vec3((h.x-.5)*34.,19.+h.y*8.,-42.-h.x*8.);float up=smoothstep(0.,1.1,u);float a=s.y*6.2832,b=acos(2.*s.z-1.),R=(5.5+h.y*3.)*(.86+.14*s.w);float e=max(u-1.1,0.);float g=1.-exp(-e*2.3);vec3 p;float br;
 if(e<=0.){p=vec3(c.x+sin(u*20.)*.1,mix(4.,c.y,up)-s.w*.7,c.z);br=(1.-s.w)*.7*step(s.y,.12);}else{p=c+vec3(sin(b)*cos(a),cos(b),sin(b)*sin(a))*R*g-vec3(0,1.,0)*e*e*.42;br=exp(-e*1.05)*(1.-smoothstep(2.6,4.,e))*(.7+.3*sin(t*30.*(.5+s.w)+s.y*90.)*smoothstep(1.,2.,e));}
 vec3 hu=.55+.45*cos(6.283*(h.x*2.+vec3(0,.33,.67)));vC=vec4(mix(hu,vec3(1,.9,.7),.25)*7.,br);vec4 m=viewMatrix*vec4(p,1.);m.xy+=position.xy*.11*(1.+s.w*.6);gl_Position=projectionMatrix*m;
 #else
 vec3 q=s.xyz*box;q+=vel*t*(.65+.7*s.w);
  #ifdef FLAKE
  q.x+=sin(t*(.6+s.w)+s.y*40.)*.35;q.z+=cos(t*(.5+s.w)+s.x*40.)*.25;
  #endif
 q=mod(q,box)-box*.5+org;vec4 m=viewMatrix*vec4(q,1.);float d=-m.z;
  #ifdef CARD
  mat3 R=ry(t*(1.2+s.w*2.)+s.x*50.)*rx(t*(1.6+s.y)+s.z*30.)*rz(s.w*30.);vec3 k=R*vec3(position.xy*vec2(1.,.82)*sz*(.7+.6*s.w),position.x*position.x*sz*.35);m=viewMatrix*vec4(q+k,1.);vC=vec4(vec3(.62+.5*abs(R[2].y)+.35*max(R[2].x,0.)),1.);
  #elif defined(RAIN)
  m=viewMatrix*vec4(q+vec3(.03,1.,0.)*position.y*sz,1.);m.x+=position.x*.012;vC=vec4(vec3(1.),.42);
  #else
  float z=sz*(.5+s.w);m.xy+=position.xy*z;vC=vec4(1.);
  vC.a=.35+.65*abs(sin(t*(.4+s.w)+s.x*30.));
  #endif
 vC.a*=smoothstep(.25,.9,d)*(1.-smoothstep(far*.7,far,d));gl_Position=projectionMatrix*m;
 #endif
}`;
const FXF = `varying vec2 vU;varying vec4 vC;varying float vK;uniform vec3 c0,c1;uniform float gain;
void main(){vec2 p=vU*2.;float r=length(p),a;vec3 c=mix(c0,c1,vK);
 #ifdef CARD
  #ifdef LEAF
  a=1.-smoothstep(.0,.12,abs(p.y)-.42*(1.-p.x*p.x)*step(abs(p.x),1.));
  #else
  float n=atan(p.y,p.x);float R=.92-.30*pow(abs(sin(n*.5)),2.)-.26*exp(-pow(n/.22,2.));a=1.-smoothstep(R-.08,R,r);c=mix(c,c*vec3(1.,.78,.84),smoothstep(-.2,-1.,p.x)*.6);
  #endif
 #elif defined(NOTE)
  float hd=1.-smoothstep(.0,.06,length((p-vec2(-.25,-.55))*vec2(1.,1.35))-.28);float st=step(abs(p.x-.0),.045)*step(-.55,p.y)*step(p.y,.75);float fl=step(0.,p.x)*step(abs(p.y-.62+p.x*.55),.13)*step(p.x,.5);a=max(hd,max(st,fl));
 #elif defined(RAIN)
  a=(1.-abs(p.x))*(1.-abs(p.y));
 #else
  a=pow(max(1.-r,0.),1.6);
 #endif
 gl_FragColor=vec4(c*vC.rgb*gain,a*vC.a);if(gl_FragColor.a<.01)discard;}`;
const SKYV = `varying vec3 vR;void main(){vR=position;vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*50.,1.);gl_Position=p.xyww;}`;
const SKYF = `varying vec3 vR;uniform sampler2D tK;uniform float gain,rot;uniform vec3 fogc;void main(){vec3 d=normalize(vR);float az=atan(d.x,-d.z)+rot,el=asin(clamp(d.y,-1.,1.));vec2 u=vec2(az/3.14159265+.5,(el+.14)/1.222);u.x=1.-abs(mod(u.x,2.)-1.);vec3 c=pow(texture2D(tK,clamp(u,.002,.998)).rgb,vec3(2.2));c=c/(1.06-c*.94)*gain;c=mix(fogc,c,smoothstep(-.10,.02,el));gl_FragColor=vec4(c,1.);}`;
const QV = `varying vec2 vU;void main(){vU=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const quad = new THREE.Mesh(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)).setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 2, 0, 0, 2]), 2))); quad.frustumCulled = false;
const qs = new THREE.Scene(), qc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); qs.add(quad);
const fsm = (f, u, o = {}) => new THREE.ShaderMaterial({ vertexShader: QV, fragmentShader: f, uniforms: u, depthTest: false, depthWrite: false, ...o });
const U = v => ({ value: v }), v2 = () => new THREE.Vector2(), v3 = (...a) => new THREE.Vector3(...a);
const KEEPA = { blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.SrcAlphaFactor, blendDst: THREE.OneMinusSrcAlphaFactor, blendSrcAlpha: THREE.ZeroFactor, blendDstAlpha: THREE.OneFactor, transparent: true, depthWrite: false };
const ADDA = { ...KEEPA, blendDst: THREE.OneFactor };

const TONE = `vec3 aces(vec3 v){v=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777)*v;vec3 a=v*(v+.0245786)-.000090537,b=v*(.983729*v+.432951)+.238081;return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b),0.,1.);}
vec3 toS(vec3 c){return mix(c*12.92,1.055*pow(max(c,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,c));}
vec3 grade(vec3 c,float ex){c*=ex*1.32;float l=dot(c,vec3(.2126,.7152,.0722));c=mix(vec3(l),c,1.16);c=aces(max(c,0.));c=toS(c);return mix(c,c*c*(3.-2.*c),.12);}`;

export class World {
  constructor(canvas, q = 2) {
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: false, stencil: false, alpha: false, powerPreference: 'high-performance' }); r.outputColorSpace = THREE.LinearSRGBColorSpace; r.toneMapping = THREE.NoToneMapping; r.autoClear = false; r.info.autoReset = false; r.setPixelRatio(1);
    try { const g = r.getContext(), e = g.getExtension('WEBGL_debug_renderer_info'); this.soft = !!e && /basic render|swiftshader|llvmpipe|software/i.test(g.getParameter(e.UNMASKED_RENDERER_WEBGL)); } catch (x) { } this.still = !!this.soft; if (this.soft) q = 0; this.half = !!(r.extensions.get('EXT_color_buffer_float') || r.extensions.get('EXT_color_buffer_half_float')); this.q = q; this.cache = new Map(); this.sky = {}; this.t = 0; this.cam = new THREE.PerspectiveCamera(50, 1, .05, 400); this.par = v2(); this.ptr = v2(); this.push = 0; this.zoom = 0; this.zoomT = 0; this.focus = 0; this.focusT = 0; this.fade = 1; this.fadeT = 0; this.shake = 0; this.flash = 0; this.over = []; this.fw = v3();
    this.down = fsm(`varying vec2 vU;uniform sampler2D t;uniform vec2 px;uniform float th;vec4 s(float x,float y){vec4 c=texture2D(t,vU+vec2(x,y)*px);c.rgb=(c.r>=0.&&c.g>=0.&&c.b>=0.)?min(c.rgb,vec3(18.)):vec3(0.);return c;}void main(){vec4 r=(s(-.75,-.75)+s(.75,-.75)+s(-.75,.75)+s(.75,.75))*.25;if(th>0.){float b=max(r.r,max(r.g,r.b));r.rgb*=smoothstep(th*.6,th*2.2,b);}gl_FragColor=r;}`, { t: U(null), px: U(v2()), th: U(0) });
    this.up = fsm(`varying vec2 vU;uniform sampler2D t;uniform vec2 px;uniform float k;
#define S(x,y) texture2D(t,vU+vec2(x,y)*px).rgb
void main(){vec3 r=S(0.,0.)*4.+(S(-1.,0.)+S(1.,0.)+S(0.,1.)+S(0.,-1.))*2.+S(-1.,-1.)+S(1.,-1.)+S(-1.,1.)+S(1.,1.);gl_FragColor=vec4(r/16.*k,1.);}`, { t: U(null), px: U(v2()), k: U(1) }, { blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, transparent: true });
    this.bok = fsm(`varying vec2 vU;uniform sampler2D t;uniform vec2 px;uniform float R,dn;void main(){vec4 c=texture2D(t,vU);float a0=smoothstep(dn,dn*3.2,c.a*100.)*R;vec3 s=c.rgb;float w=1.;for(int i=1;i<22;i++){float f=float(i),r=sqrt(f/21.),g=f*2.39996;vec2 o=vec2(cos(g),sin(g))*r*a0*px;vec4 q=texture2D(t,vU+o);float k=smoothstep(dn,dn*3.2,q.a*100.);k=max(k,.02);float l=dot(q.rgb,vec3(.33));k*=1.+min(l,4.)*.35;s+=q.rgb*k;w+=k;}gl_FragColor=vec4(s/w,smoothstep(.6,3.,a0));}`, { t: U(null), px: U(v2()), R: U(5), dn: U(3) });
    this.fin = fsm(`varying vec2 vU;uniform sampler2D tS,tD,tB;uniform float ex,time,bl,fade,foc,flash,asp;uniform vec3 tint,fcol;uniform vec4 sunP;${NOI}${TONE}
void main(){vec2 c=vU-.5;vec4 s=texture2D(tS,vU);vec4 d=texture2D(tD,vU);vec3 k=mix(s.rgb,d.rgb,d.a*foc);k=(k.r>=0.&&k.g>=0.&&k.b>=0.)?k:vec3(0.);vec3 b=texture2D(tB,vU).rgb;k+=b*bl;
 if(sunP.z>0.){vec2 q=(vU-sunP.xy)*vec2(asp,1.);float r=length(q);k+=tint*sunP.z*(.13*exp(-r*2.8)+.07*exp(-abs(q.y)*26.)*exp(-abs(q.x)*2.2));vec2 g=(vU-.5)+(sunP.xy-.5)*.55;g.x*=asp;float o=length(g);k+=vec3(.05,.028,.02)*sunP.z*smoothstep(.085,.075,o)*smoothstep(.02,.08,o);vec2 g2=(vU-.5)+(sunP.xy-.5)*1.05;g2.x*=asp;k+=vec3(.02,.03,.05)*sunP.z*smoothstep(.15,.14,length(g2));}
 k*=1.-dot(c,c)*.52;k=grade(k,ex);k=mix(k,fcol,flash);k=mix(k,fcol*0.+vec3(.07,.05,.09),fade);k+=(h12(gl_FragCoord.xy+fract(time)*91.)-.5)*.018;gl_FragColor=vec4(k,1.);}`, { tS: U(null), tD: U(null), tB: U(null), ex: U(1), time: U(0), bl: U(.5), fade: U(0), foc: U(0), flash: U(0), asp: U(1), tint: U(v3(1, .8, .6)), fcol: U(v3(1, 1, 1)), sunP: U(new THREE.Vector4()) });
    this.leafT = {}; this.dogs = []; this.props = []; this.bl = Array.from({ length: 24 }, () => new THREE.Vector4(0, -9, 0, .001)); this.bn = U(0); this.free = null; this.fp = v3(); this.ft = v3(); this.ds = new THREE.Scene();
  }
  pass(m, t) { quad.material = m; this.r.setRenderTarget(t); this.r.render(qs, qc); }
  setQ(q) { if (q === this.q) return; this.q = q; for (const s of this.cache.values()) this.defs(s); if (this.cw) this.resize(this.cw, this.ch); }
  defs(s) { for (const m of s.mats) { const d = { ...m.defines }; delete d.HQ; if (!(s.def.sc[0] > 0)) d.NOSUN = 1; if (this.q >= 2) d.HQ = 1; m.defines = d; m.needsUpdate = true; } }
  resize(cw, ch) {
    this.cw = cw; this.ch = ch; const dpr = window.devicePixelRatio || 1; let s = [Math.min(dpr, 1) * .75, Math.min(dpr, 1.25), Math.min(dpr, 1.75), Math.min(dpr, 2)][this.q]; const cap = [4.2e5, 9e5, 1.7e6, 3.2e6][this.q]; if (cw * ch * s * s > cap) s = Math.sqrt(cap / (cw * ch));
    const w = Math.max(2, Math.round(cw * s)), h = Math.max(2, Math.round(ch * s)); this.scale = s; this.w = w; this.h = h; this.r.setSize(w, h, false); (this.rts || []).forEach(t => t.dispose()); const type = this.half ? THREE.HalfFloatType : THREE.UnsignedByteType, mk = (a, b, o = {}) => new THREE.WebGLRenderTarget(Math.max(2, a), Math.max(2, b), { type, depthBuffer: false, ...o });
    this.rt = mk(w, h, { depthBuffer: true, samples: this.q >= 1 ? 4 : 0 }); this.d1 = mk(w >> 1, h >> 1); this.dof = mk(w >> 1, h >> 1); this.mips = []; let a = w >> 1, b = h >> 1; for (let i = 0; i < 5; i++) { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); this.mips.push(mk(a, b)); } this.ref = mk(w >> 1, h >> 1, { depthBuffer: true, samples: 0 }); this.rts = [this.rt, this.d1, this.dof, this.ref, ...this.mips]; this.fit();
  }
  fit() { const s = this.cur; if (!s) return; const a = this.cw / this.ch, f = (s.vw || s.def.cam).f, half = Math.tan(f * Math.PI / 360); let fv = f; if (s.vw?.fx) { this.fv = f; this.cam.aspect = a; if (a < 1) this.fv = Math.min(78, Math.atan(half * s.vw.fx / a) * 360 / Math.PI); return; } if (a < 1.25) { const hw = half * 1.25 * (a < 1 ? .52 + .48 * (a - .45) / .55 : 1); fv = Math.min(74, Math.atan(Math.max(half, hw / a)) * 360 / Math.PI); } this.fv = fv; this.cam.aspect = a; }
  gv0(def, on) { const a = new Float32Array(12); a[0] = 1; for (const k of on || def.on || []) a[k] = 1; return a; }
  // 組の出し入れ（影も描き直す）
  async groups(id, on) { const s = await this.load(id), v = this.gv0(s.def, on), o = s.mat.uniforms.gv.value; if (v.every((x, i) => x === o[i])) return; s.mat.uniforms.gv.value = v; this.sk = null; if (s.def.sc[0] > 0) { s.shRT?.dispose(); this.shadow(s, v3(...s.def.sun).normalize()); } }
  // 掲示物・黒板の描きかえ
  async paint(id, name, fn) { const s = await this.load(id); if (!s.dec) return; if (redraw(s.dec, name, fn)) { s.mat.uniforms.tA.value.needsUpdate = true; this.sk = null; } }
  view(v, cut) { const s = this.cur; if (!s) return; const c = (s.def.cams && s.def.cams[v]) || s.def.cam; s.vw = c; if (cut || !s.cv) { s.cv = { p: v3(...c.p), t: v3(...c.t), f: c.f }; } this.sk = null; this.fit(); }
  async tex(url) { return this.sky[url] ||= new THREE.TextureLoader().loadAsync(here(url)).then(t => { t.minFilter = THREE.LinearFilter; t.generateMipmaps = false; return t; }); }
  async load(id) { if (!this.cache.has(id)) this.cache.set(id, this.make(id)); const s = await this.cache.get(id); this.cache.set(id, s); return s; }
  async make(id) {
    const def = SCENES[id], g = new Geo(); def.build(g, id); await new Promise(r => setTimeout(r)); const nv = g.p.length / 3, bk = new Uint8Array(nv * 3); let bs = 1;
    const [raw, sky] = await Promise.all([fetch(here(`./bake/${id}.bin`)).then(r => r.ok ? r.arrayBuffer() : null).catch(() => null), this.tex(`./img/sky_${def.sky}.webp`)]);
    if (raw && new Uint32Array(raw, 4, 1)[0] === nv) { bs = new Float32Array(raw, 0, 1)[0]; const d = new Uint8Array(raw, 8); for (let c = 0; c < 3; c++) { let a = 0; for (let i = 0; i < nv; i++) { a = (a + d[c * nv + i]) & 255; bk[i * 3 + c] = a; } } } else { bk.fill(150); console.warn('光のデータが合いません', id); }
    const LB = []; for (let i = 0; i < nv; i++) if (g.n[i * 3 + 1] > .9 && g.p[i * 3 + 1] < .7 && g.p[i * 3 + 1] > -.05) { const w = [g.p[i * 3], g.p[i * 3 + 2]]; for (let c = 0; c < 3; c++) { const v = bk[i * 3 + c] / 255; w.push(v * v * bs * (def.ig || 1)); } LB.push(w); }
    // 見えないかたまりを外す
    const skip = g.px.map(p => [p[2], p[3]]), idx = []; let k = 0; for (let i = 0; i < g.i.length; i++) { while (k < skip.length && i >= skip[k][1]) k++; if (k < skip.length && i >= skip[k][0]) { i = skip[k][1] - 1; continue; } idx.push(g.i[i]); }
    const G = new THREE.BufferGeometry(), at = (n, a, s, z) => G.setAttribute(n, new THREE.BufferAttribute(a, s, z)); at('position', new Float32Array(g.p), 3); at('normal', new Int8Array(g.n.map(v => Math.round(v * 127))), 3, true); at('col', new Uint8Array(g.c), 3, true); at('mt', new Uint8Array(g.m), 1); at('em', new Float32Array(g.e), 1); at('gp', new Uint8Array(g.gp), 1); at('bk', bk, 3, true);
    const dec = g.decals.length ? drawDecals(g.decals, this.q >= 2 ? 2048 : 1024) : null, uv = new Float32Array(g.u); if (dec) for (let i = 0; i < nv; i++) if (g.m[i] === MAT.decal) { const q = Math.floor(uv[i * 2] / 2 + 1e-4), r = dec.rect[q]; uv[i * 2] = r[0] + (r[2] - r[0]) * (uv[i * 2] - q * 2); uv[i * 2 + 1] = 1 - (r[3] + (r[1] - r[3]) * uv[i * 2 + 1]); } at('uv', uv, 2); G.setIndex(new THREE.BufferAttribute(new Uint32Array(idx), 1)); G.computeBoundingSphere();
    let aTex = null; if (dec) { aTex = new THREE.CanvasTexture(dec.canvas); aTex.anisotropy = 4; aTex.colorSpace = THREE.NoColorSpace; }
    const amb = def.amb, V3 = (a, s = 1) => v3(a[0] * s, a[1] * s, a[2] * s), sun = V3(def.sun).normalize(), sunC = V3(def.sc), sunOn = def.sc[0] > 0, fog = def.fog ? new THREE.Vector4(...def.fog[0], def.fog[1]) : new THREE.Vector4(0, 0, 0, 0);
    const shU = { tSh: U(null), shM: U(new THREE.Matrix4()), shK: U(new THREE.Vector4(sunOn ? 1 : 0, .0011, 0, 1)), fog: U(fog) }, common = { ...shU, sunD: U(sun), sunC: U(sunC), time: U(0), tSd: U(null), sdM: U(new THREE.Matrix4()), sdK: U(0), bl: U(this.bl), bn: this.bn };
    const mat = new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: { ...common, tA: U(aTex), tR: U(null), skyC: U(V3(amb.zen, amb.k)), horC: U(V3(amb.hor, amb.k)), bkS: U(bs * (def.ig || 1)), gv: U(this.gv0(def)), fil: U(new THREE.Vector3(...(def.fill || [0, 0, 0]))), refl: U(0), res: U(v2()) }, side: THREE.DoubleSide }), mesh = new THREE.Mesh(G, mat); mesh.frustumCulled = false; mesh.matrixAutoUpdate = false; const sc = new THREE.Scene(); sc.matrixWorldAutoUpdate = false; sc.add(mesh);
    const S = { id, def, sc, mesh, mat, mats: [mat], upd: [], nv, common, fx: [], dec, LB, flb: def.fill || [0, 0, 0] };
    // 空
    const sm = new THREE.ShaderMaterial({ vertexShader: SKYV, fragmentShader: SKYF, uniforms: { tK: U(sky), gain: U(def.skyG ?? ({ night: 1.0, sunset: 1.25, snow: 1.0 }[def.sky] || 1.35) * (def.ig > 1.5 ? .72 : 1)), rot: U(def.rot || 0), fogc: U(def.fog ? V3(def.fog[0]) : V3(amb.hor, .8)) }, side: THREE.BackSide, depthWrite: false }), dome = new THREE.Mesh(new THREE.SphereGeometry(1, 40, 24), sm); dome.frustumCulled = false; dome.renderOrder = 5; sc.add(dome); S.skym = sm;
    // 葉
    const by = {}; for (const f of g.foliage) (by[f.kind] ||= []).push(f); S.leaf = [];
    for (const kd in by) { const K = KIND[kd], O = [], Nn = [], Q = [], Ti = [], bl = by[kd], qk = this.q >= 2 ? 1 : this.q === 1 ? .72 : .5; for (const f of bl) { const r = rng(f.seed + 5), n = Math.round(K.n * f.r * f.r * (kd === 'grassy' ? 3 : 2.6) * qk * (f.far ? .35 : 1)) + 6; for (let i = 0; i < n; i++) { const a = r() * 6.283, z = r() * 2 - 1, R = f.r * (.62 + .42 * Math.pow(r(), .6)), h = Math.sqrt(1 - z * z), x = [Math.cos(a) * h, z, Math.sin(a) * h], p = [f.x + x[0] * R, f.y + x[1] * R * f.sy, f.z + x[2] * R]; let dep = 0; if (!f.far) for (const b of bl) { const dx = p[0] - b.x, dy = (p[1] - b.y) / b.sy, dz = p[2] - b.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz); if (d < b.r) dep += (1 - d / b.r); } const low = Math.max(0, -x[1]) * .35; O.push(...p); const l = Math.hypot(x[0], x[1] + .35, x[2]); Nn.push(x[0] / l, (x[1] + .35) / l, x[2] / l); Q.push(K.s * (.7 + r() * .6) * (f.far ? 2.6 : 1) * (qk < 1 ? 1.15 : 1), kd === 'grassy' ? (r() - .5) * .9 : r() * 6.28, kd === 'grassy' ? .55 + .45 * Math.max(0, x[1]) : Math.max(.22, 1 - dep * .55 - low), r() * 4 | 0); Ti.push(r()); } }
      const L = new THREE.InstancedBufferGeometry(); L.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0]), 3)); L.setIndex([0, 1, 2, 0, 2, 3]); L.instanceCount = O.length / 3; const ia = (n, a, s) => L.setAttribute(n, new THREE.InstancedBufferAttribute(new Float32Array(a), s)); ia('o', O, 3); ia('nn', Nn, 3); ia('q', Q, 4); ia('ti', Ti, 1);
      const T = this.leafT[K.t] ||= leafTex(K.t), u = { ...common, tL: U(T), c0: U(lin(K.c0)), c1: U(lin(K.c1)), ambU: U(V3(amb.zen, amb.k * .75).add(V3(amb.hor, amb.k * .42))), ambD: U(V3(amb.gnd, amb.k * .8).add(V3(amb.hor, amb.k * .16))), tr: U(K.tr), wind: U(kd === 'grassy' ? .5 : 1) }; const lm = new THREE.ShaderMaterial({ vertexShader: LVS, fragmentShader: LFS, uniforms: u, side: THREE.DoubleSide, alphaToCoverage: false }), dm = new THREE.ShaderMaterial({ vertexShader: LVS, fragmentShader: LFS, uniforms: u, side: THREE.DoubleSide, defines: { DEPTH: 1 } }), m = new THREE.Mesh(L, lm); m.frustumCulled = false; m.userData = { lm, dm }; sc.add(m); S.leaf.push(m); S.mats.push(lm); }
    // 金あみ
    for (const n of g.nets || []) { const L = Math.hypot(n.b[0] - n.a[0], n.b[2] - n.a[2]), b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.BufferAttribute(new Float32Array([...n.a, ...n.b, n.b[0], n.b[1] + n.h, n.b[2], n.a[0], n.a[1] + n.h, n.a[2]]), 3)); b.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, L, 0, L, n.h, 0, n.h]), 2)); b.setIndex([0, 1, 2, 0, 2, 3]);
      const m = new THREE.Mesh(b, new THREE.ShaderMaterial({ side: THREE.DoubleSide, ...KEEPA, uniforms: { ...common, c: U(lin(n.c)), g: U(n.mesh), amb: U(V3(amb.hor, amb.k * .55)) }, vertexShader: `varying vec2 vU;varying float vD;void main(){vU=uv;vec4 m=viewMatrix*vec4(position,1.);vD=length(m.xyz);gl_Position=projectionMatrix*m;}`, fragmentShader: `varying vec2 vU;varying float vD;uniform vec3 c,amb,sunC;uniform float g;${FOG}void main(){vec2 q=vec2(vU.x+vU.y,vU.x-vU.y)/(g*1.4142);vec2 f=abs(fract(q)-.5),w=fwidth(q);float t=.0018/g*1.4;vec2 k=smoothstep(t+w,t-w*.2,.5-f);k*=min(vec2(1.),(t*2.)/max(w,vec2(1e-4))*.9+.12);float a=max(k.x,k.y);gl_FragColor=vec4(mist(c*(amb+sunC*.25),vD),a*.85);}` })); m.frustumCulled = false; m.renderOrder = 8; sc.add(m); }
    // とうめいな板
    for (const n of g.glass || []) { const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.BufferAttribute(new Float32Array([...n.a, ...n.b, n.b[0], n.b[1] + n.h, n.b[2], n.a[0], n.a[1] + n.h, n.a[2]]), 3)); b.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 1, 0, 1, 1, 0, 1]), 2)); b.setIndex([0, 1, 2, 0, 2, 3]); b.computeVertexNormals();
      const m = new THREE.Mesh(b, new THREE.ShaderMaterial({ side: THREE.DoubleSide, ...KEEPA, uniforms: { ...common, amb: U(V3(amb.hor, amb.k * .5)) }, vertexShader: `varying vec2 vU;varying vec3 vP,vN;void main(){vU=uv;vP=position;vN=normal;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`, fragmentShader: `varying vec2 vU;varying vec3 vP,vN;uniform vec3 amb,sunC;void main(){vec3 V=normalize(cameraPosition-vP);float f=pow(1.-abs(dot(V,normalize(vN))),4.);float st=smoothstep(.02,.0,abs(fract(vU.x*1.3+vU.y*.55)-.3)-.07)*.05+smoothstep(.02,.0,abs(fract(vU.x*1.3+vU.y*.55)-.47)-.02)*.05;float e=smoothstep(.985,1.,max(abs(vU.x*2.-1.),0.))*.25;gl_FragColor=vec4(amb*.9,clamp(.035+f*.5+st+e,0.,.8));}` })); m.frustumCulled = false; m.renderOrder = 8; sc.add(m); }
    // 窓からの光の筋
    if (def.shaft && g.wins?.length && this.q >= 1) { const p = [], q = [], ix = []; const D = sun.clone().negate(); for (const w of g.wins) { const N = 7; for (let i = 0; i < N; i++) { const u = (i + .5) / N, x = w.x, z = w.z0 + (w.z1 - w.z0) * u, L = Math.min(9, w.y1 / Math.max(.05, -D.y)), b = p.length / 3; for (const [y, l] of [[w.y0, 0], [w.y1, 0], [w.y1, 1], [w.y0, 1]]) { p.push(x + D.x * L * l, y + D.y * L * l, z + D.z * L * l); q.push(l, y === w.y0 ? 0 : 1, u + w.z0 * 7.3, L); } ix.push(b, b + 1, b + 2, b, b + 2, b + 3); } }
      const b = new THREE.BufferGeometry(); b.setAttribute('position', new THREE.BufferAttribute(new Float32Array(p), 3)); b.setAttribute('q', new THREE.BufferAttribute(new Float32Array(q), 4)); b.setIndex(ix); const m = new THREE.Mesh(b, new THREE.ShaderMaterial({ side: THREE.DoubleSide, ...ADDA, uniforms: { time: common.time, c: U(v3(def.shaft[0], def.shaft[1], def.shaft[2])), k: U(def.shaft[3]) }, vertexShader: `attribute vec4 q;varying vec4 vQ;varying vec3 vP;void main(){vQ=q;vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`, fragmentShader: `varying vec4 vQ;varying vec3 vP;uniform vec3 c;uniform float k,time;${NOI}void main(){float e=smoothstep(0.,.18,vQ.y)*smoothstep(1.,.82,vQ.y);float n=.55+.6*f2(vec2(vP.x*.7+time*.04,vP.y*.9+vQ.z*3.));float a=e*exp(-vQ.x*1.6)*smoothstep(0.,.05,vQ.x)*n*k*.055*smoothstep(.3,1.6,distance(vP,cameraPosition));gl_FragColor=vec4(c*2.2,a);}` })); m.frustumCulled = false; m.renderOrder = 9; sc.add(m); }
    // 舞うもの
    const cam = def.cam, mk = (n, o, defs) => { const L = new THREE.InstancedBufferGeometry(); L.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, -.5, 0, .5, -.5, 0, .5, .5, 0, -.5, .5, 0]), 3)); L.setIndex([0, 1, 2, 0, 2, 3]); L.instanceCount = Math.round(n * (this.q >= 2 ? 1 : .6)); const a = new Float32Array(n * 4); for (let i = 0; i < n * 4; i++) a[i] = Math.random(); L.setAttribute('s', new THREE.InstancedBufferAttribute(a, 4)); const m = new THREE.Mesh(L, new THREE.ShaderMaterial({ vertexShader: FXV, fragmentShader: FXF, side: THREE.DoubleSide, defines: defs || {}, ...(o.add ? ADDA : KEEPA), uniforms: { time: common.time, ar: U(1), sz: U(o.sz || .05), far: U(o.far || 16), box: U(v3(...(o.box || [8, 4, 10]))), org: U(v3(...(o.org || [cam.p[0], 2, cam.p[2] - 5]))), vel: U(v3(...(o.vel || [0, 0, 0]))), c0: U(lin(o.c0 || '#ffffff')), c1: U(lin(o.c1 || '#ffffff')), gain: U(o.gain || 1) } })); m.frustumCulled = false; m.renderOrder = 10; sc.add(m); S.fx.push(m); return m; };
    for (const f of def.fx || []) { const li = sunOn ? 1 : .4; if (f === 'petal') mk(170, { sz: .052, box: [12, 7, 14], org: [0, 3, cam.p[2] - 6.4], vel: [.55, -.62, .22], c0: '#ffc4d5', c1: '#fff0f4', gain: 1.5 * li }, { CARD: 1, FLAKE: 1 }); if (f === 'petal2') mk(260, { sz: .055, box: [14, 8, 16], org: [0, 3.4, cam.p[2] - 7], vel: [-.8, -.5, .3], c0: '#ffb7cc', c1: '#fff0f4', gain: 1.6 }, { CARD: 1, FLAKE: 1 }); if (f === 'rain') mk(300, { sz: .5, box: def.rainBox || [5, 7, 16], org: def.rainOrg || [cam.p[0] - 7, 1.5, 0], vel: [.4, -9.5, .1], c0: '#cfe0f0', c1: '#ffffff', gain: .75, far: 40 }, { RAIN: 1 }); if (f === 'flame') mk(34, { add: 1, sz: .62, box: [.5, 1.5, .5], org: def.fire || [0, .95, 0], vel: [0, 1.5, 0], c0: '#ff5a1c', c1: '#ffc04a', gain: 1.7, far: 60 }, { FLAKE: 1 }); if (f === 'leaf') mk(26, { sz: .07, box: [12, 7, 12], org: [0, 3, cam.p[2] - 6], vel: [.4, -.4, .1], c0: '#7fae3f', c1: '#d8e07a', gain: 1.4 }, { CARD: 1, FLAKE: 1, LEAF: 1 }); if (f === 'fall') mk(90, { sz: .085, box: [12, 7, 14], org: [0, 3, cam.p[2] - 6], vel: [.45, -.55, .12], c0: '#c8562c', c1: '#f2b84b', gain: 1.4 }, { CARD: 1, FLAKE: 1, LEAF: 1 }); if (f === 'dust') mk(110, { add: 1, sz: .011, box: [7, 3.2, 8], org: [cam.p[0] - 1.2, 1.7, cam.p[2] - 4], vel: [.03, -.012, .02], c0: '#ffd9a0', c1: '#fff3df', gain: def.dust ?? .8, far: 9 }, { FLAKE: 1 }); if (f === 'snow') mk(620, { sz: .045, box: [13, 8, 15], org: [0, 3.6, cam.p[2] - 6.6], vel: [.16, -.72, .05], c0: '#dfe8ff', c1: '#ffffff', gain: 1.15, far: 17 }, { FLAKE: 1 }); if (f === 'ember') mk(46, { add: 1, sz: .035, box: [11, 5, 12], org: [0, 2.6, cam.p[2] - 6], vel: [.05, .22, 0], c0: '#ff9a4a', c1: '#ffd9a0', gain: 3 }, { FLAKE: 1 }); if (f === 'note') mk(9, { sz: .22, box: [6, 3, 5], org: [0, 1.9, cam.p[2] - 5.5], vel: [.12, .16, 0], c0: '#ffd18a', c1: '#ff9db4', gain: 1.4 }, { FLAKE: 1, NOTE: 1 }); if (f === 'steam') mk(12, { sz: .55, box: [.5, 1.2, .5], org: [-2.6, 1.75, -2.3], vel: [.03, .28, 0], c0: '#ffffff', c1: '#ffffff', gain: .5, far: 20 }, { FLAKE: 1 }); if (f === 'firework') S.fire = mk(7 * 150, { add: 1, far: 200 }, { BURST: 1 }); }
    if (sunOn) this.shadow(S, sun); this.defs(S); const z = v3(...cam.t).sub(v3(...cam.p)); S.dir = z.normalize(); return S;
  }
  shadow(S, sun) {
    const out = !!S.def.out, n = this.q >= 2 ? 2048 : 1024, R = S.def.shR || (out ? 21 : 8), c = v3(...(S.def.shC || (out ? [0, 3, S.def.cam.p[2] - 15] : [0, 1.6, 0]))), cam = new THREE.OrthographicCamera(-R, R, R, -R, 1, 130); cam.position.copy(c).addScaledVector(sun, 60); cam.lookAt(c); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
    const rt = new THREE.WebGLRenderTarget(n, n, { depthBuffer: true, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false }); rt.depthTexture = new THREE.DepthTexture(n, n, THREE.UnsignedIntType); rt.depthTexture.compareFunction = THREE.LessEqualCompare; rt.depthTexture.minFilter = rt.depthTexture.magFilter = THREE.LinearFilter;
    const sc = new THREE.Scene(), m = new THREE.Mesh(S.mesh.geometry, new THREE.ShaderMaterial({ uniforms: { gv: S.mat.uniforms.gv }, vertexShader: `attribute float gp;uniform float gv[12];void main(){gl_Position=gv[int(gp+.5)]>.5?projectionMatrix*viewMatrix*vec4(position,1.):vec4(9.,9.,9.,1.);}`, fragmentShader: `void main(){gl_FragColor=vec4(1.);}`, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 3 })); m.frustumCulled = false; sc.add(m); const back = []; for (const l of S.leaf) { l.material = l.userData.dm; back.push(l); sc.add(l); }
    S.common.tSh.value = null; const dummy = this.dummy ||= (() => { const t = new THREE.DepthTexture(1, 1, THREE.UnsignedIntType); t.compareFunction = THREE.LessEqualCompare; return t; })(); void dummy; const keep = S.common.shK.value.x; this.r.setRenderTarget(rt); this.r.setClearColor(0xffffff, 1); this.r.clear(); this.r.render(sc, cam); this.r.setRenderTarget(null); S.common.shK.value.x = keep; for (const l of back) { l.material = l.userData.lm; S.sc.add(l); }
    S.common.tSh.value = rt.depthTexture; S.common.shM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(cam.projectionMatrix).multiply(cam.matrixWorldInverse); S.common.shK.value.y = (out ? .028 : .012) / R / 2 * 1.6; S.shRT = rt; m.material.dispose();
  }
  async go(id, { cut = false, view = '', on } = {}) { const s = await this.load(id); if (on) await this.groups(id, on); const same = this.cur === s; this.cur = s; if (!same) s.cv = null; this.view(view, !same); this.sk = null; if (same) return s; this.push = cut ? 0 : 1; this.par.set(0, 0); return s; }
  // その場所の、上からの光・下からの照り返し
  amb(x, z) { const s = this.cur, o = [0, 0, 0]; let w = 1e-6; for (const q of s.LB) { const d = (q[0] - x) ** 2 + (q[1] - z) ** 2; if (d > 1.7) continue; const k = 1 / (d + .12); w += k; for (let c = 0; c < 3; c++) o[c] += q[2 + c] * k; } const f = s.flb, a = s.def.dogK || 1, u = v3(...o.map((v, i) => (v / w + f[i] * .9) * a)); if (s.def.out) { const A = s.def.amb; u.lerp(v3(...[0, 1, 2].map(i => (A.zen[i] * .75 + A.hor[i] * .42) * A.k * [1.24, 1.02, .76][i])), .5); } const g = s.def.bounce || [.62, .52, .42], sc = s.common.sunC.value; return { u: u.clone().multiplyScalar(1.18), d: v3(u.x * g[0] + sc.x * .05, u.y * g[1] + sc.y * .05, u.z * g[2] + sc.z * .05), f: u.clone().multiplyScalar(.24) }; }
  addDog(d) { this.dogs.push(d); this.cur.sc.add(d.group); this.ds.add(d.shadowMesh); d.sc = this.cur; return d; }
  clearDogs() { for (const d of this.dogs) { d.shadowMesh.removeFromParent(); d.dispose(); } this.dogs = []; for (const p of this.props) p.removeFromParent(); this.props = []; }
  addProp(p) { this.props.push(p); this.cur.sc.add(p); return p; }
  dogPass(s) {
    let n = 0; for (const d of this.dogs) { if (!d.group.visible) continue; for (const b of d.blobs()) if (n < 24 - this.props.length) this.bl[n++].set(...b); } for (const p of this.props) if (p.visible && p.userData.blob && n < 24) { p.getWorldPosition(this.fw); this.bl[n++].set(this.fw.x, this.fw.y + (p.userData.by || 0), this.fw.z, p.userData.blob); } this.bn.value = n; const c = s.common; const vis = this.dogs.filter(d => d.group.visible);
    if (s.def.sc[0] > 0 && vis.length && this.q >= 1) { if (!this.dsRT) { const N = this.q >= 2 ? 1024 : 512, rt = this.dsRT = new THREE.WebGLRenderTarget(N, N, { depthBuffer: true, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false }); rt.depthTexture = new THREE.DepthTexture(N, N, THREE.UnsignedIntType); rt.depthTexture.compareFunction = THREE.LessEqualCompare; rt.depthTexture.minFilter = rt.depthTexture.magFilter = THREE.LinearFilter; this.dsC = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 30); }
      const m = v3(); let r = .62; for (const d of vis) m.add(d.pos); m.divideScalar(vis.length); for (const d of vis) r = Math.max(r, d.pos.distanceTo(m) + .5); m.y += .2; const k = this.dsC; k.left = k.bottom = -r; k.right = k.top = r; k.position.copy(m).addScaledVector(c.sunD.value, 12); k.lookAt(m); k.updateMatrixWorld(); k.updateProjectionMatrix(); for (const d of this.dogs) d.shadowMesh.visible = d.group.visible; const keep = c.sdK.value; c.tSd.value = null; for (const d of this.dogs) d.sh.tSd.value = null; this.r.setRenderTarget(this.dsRT); this.r.setClearColor(0xffffff, 1); this.r.clear(); this.r.render(this.ds, k); void keep; c.tSd.value = this.dsRT.depthTexture; c.sdM.value.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .4985, 0, 0, 0, 1).multiply(k.projectionMatrix).multiply(k.matrixWorldInverse); c.sdK.value = 1; } else { c.sdK.value = 0; if (!c.tSd.value) c.tSd.value = c.tSh.value; }
    for (const d of this.dogs) if (d.group.visible) { if (!d.am || d.am.distanceToSquared(d.pos) > .01 || d.amS !== s) { d.am = d.pos.clone(); d.amS = s; d.amb = this.amb(d.pos.x, d.pos.z); } d.light(s, d.amb); } for (const p of this.props) if (p.userData.light) { p.getWorldPosition(this.fw); p.userData.light(s, this.amb(this.fw.x, this.fw.z)); } }
  free_(keep) { for (const [k, s] of this.cache) if (!keep.includes(k) && s !== this.cur && s.sc) { s.sc.traverse(o => { o.geometry?.dispose(); }); s.mats.forEach(m => m.dispose()); s.mat.uniforms.tA.value?.dispose(); s.shRT?.dispose(); this.cache.delete(k); } }
  render(dt) {
    const s = this.cur; if (!s) return; const r = this.r, c = this.cam, e = (a, b, k) => a + (b - a) * (1 - Math.exp(-dt * k)); this.t += dt; const t = this.t; r.info.reset(); s.common.time.value = t; this.push = this.still ? 0 : Math.max(0, this.push - dt / 2.8); this.zoom = e(this.zoom, this.zoomT, 2.2); this.focus = e(this.focus, this.focusT, 2.6); this.fade = e(this.fade, this.fadeT, 5); this.shake = Math.max(0, this.shake - dt * 2.2); this.flash = Math.max(0, this.flash - dt * 1.6); this.par.x = e(this.par.x, this.ptr.x, 2.4); this.par.y = e(this.par.y, this.ptr.y, 2.4);
    const q0 = s.cv, vw = s.vw, ek = 1 - Math.exp(-dt * 2.6); q0.p.lerp(v3(...vw.p), this.still ? 1 : ek); q0.t.lerp(v3(...vw.t), this.still ? 1 : ek); s.dir = q0.t.clone().sub(q0.p).normalize(); const C = { p: q0.p.toArray(), t: q0.t.toArray() }, u = 1 - Math.pow(1 - this.push, 3) * 1, k = this.push > 0 ? Math.pow(this.push, 2.2) : 0; void u; const T = v3(...C.t), P = v3(...C.p), D = s.dir, R = v3(-D.z, 0, D.x); P.addScaledVector(D, -k * .9 + this.zoom * .55); P.addScaledVector(R, this.par.x * .22 + Math.sin(t * .23) * .05 + k * .5); P.y += this.par.y * .10 + Math.sin(t * .31) * .025 + k * .35; if (this.shake > 0) { P.x += Math.sin(t * 61) * .02 * this.shake; P.y += Math.sin(t * 73) * .02 * this.shake; } if (this.free) { const F = this.free, a = 1 - Math.exp(-dt * (F.k || 6)); if (F.cut) { this.fp.copy(F.p); this.ft.copy(F.t); F.cut = 0; } this.fp.lerp(F.p, a); this.ft.lerp(F.t, a); P.copy(this.fp); T.copy(this.ft); this.fv = F.f; this.zoom = 0; if (this.shake > 0) { P.x += Math.sin(t * 61) * .01 * this.shake; P.y += Math.sin(t * 73) * .01 * this.shake; } } c.position.copy(P); if (!this.free) T.addScaledVector(R, this.par.x * -.25); c.up.set(0, 1, 0); c.lookAt(T); this.fvn = this.fvn && !this.still ? this.fvn + (this.fv - this.fvn) * ek : this.fv; c.fov = this.fvn * (1 - this.zoom * .10); c.updateProjectionMatrix(); c.updateMatrixWorld();
    if (this.dogs.length) { const fr = this.frs ||= new THREE.Frustum(), sp = this.sph ||= new THREE.Sphere(), th = Math.tan(c.fov * Math.PI / 360); fr.setFromProjectionMatrix((this.pm ||= new THREE.Matrix4()).multiplyMatrices(c.projectionMatrix, c.matrixWorldInverse)); const L = this.dogs.map(d => { sp.center.copy(d.pos); sp.center.y += .22; sp.radius = .42; return [d, .42 * d.size * this.h / (2 * th * Math.max(.2, sp.center.distanceTo(c.position))), fr.intersectsSphere(sp)]; }), mx = Math.max(...L.map(x => x[2] ? x[1] : 0)); for (const [d, px, on] of L) d.lod(px, px === mx, on); }
    this.dogPass(s); if (s.def.follow) for (const f of s.fx) f.material.uniforms.org?.value.setZ(c.position.z + (s.def.fz || -4)); const mu = s.mat.uniforms; mu.res.value.set(this.w, this.h);
    // とても遅い端末：背景の3Dは場面ごとに1枚だけ描いて、使いまわす（人物と花びらは動く）
    const ex = s.def.ex || 1, sk = this.still ? s.id + this.w + 'x' + this.h : '', skip = sk && sk === this.sk && ++this.skn < 600; if (!skip) { this.sk = sk; this.skn = 0;
    if (!s.def.floor || this.q < 1) mu.refl.value = 0; else { const m = this.mc ||= new THREE.PerspectiveCamera(); m.copy(c, false); const F = new THREE.Matrix4().makeScale(1, -1, 1); m.matrixAutoUpdate = false; m.matrixWorld.copy(F).multiply(c.matrixWorld); m.matrixWorldInverse.copy(m.matrixWorld).invert(); m.matrixWorldAutoUpdate = false; m.projectionMatrix.copy(c.projectionMatrix); m.projectionMatrixInverse.copy(c.projectionMatrixInverse); mu.refl.value = -1; mu.tR.value = null; s.fx.forEach(f => f.visible = false); this.dogs.forEach(d => d.mirror(1)); r.setRenderTarget(this.ref); r.setClearColor(0, 1); r.clear(); r.render(s.sc, m); this.dogs.forEach(d => d.mirror(0)); s.fx.forEach(f => f.visible = true); mu.tR.value = this.ref.texture; mu.refl.value = 1; mu.res.value.set(this.w, this.h); }
    r.setRenderTarget(this.rt); r.setClearColor(0, 1); r.clear(); r.render(s.sc, c); this.down.uniforms.th.value = 0; const dn = (a, b, th) => { this.down.uniforms.t.value = a.texture; this.down.uniforms.px.value.set(1 / a.width, 1 / a.height); this.down.uniforms.th.value = th; this.pass(this.down, b); }; dn(this.rt, this.d1, 0);
    const bu = this.bok.uniforms; bu.t.value = this.d1.texture; bu.px.value.set(1 / this.d1.width, 1 / this.d1.height); bu.R.value = this.h / 2 * .0105; bu.dn.value = this.dn || 2.4; this.pass(this.bok, this.dof); dn(this.d1, this.mips[0], .85 / ex); for (let i = 1; i < 5; i++) dn(this.mips[i - 1], this.mips[i], 0); for (let i = 4; i > 0; i--) { const a = this.mips[i]; this.up.uniforms.t.value = a.texture; this.up.uniforms.px.value.set(1 / a.width, 1 / a.height); this.up.uniforms.k.value = .9; this.pass(this.up, this.mips[i - 1]); } }
    const f = this.fin.uniforms; f.tS.value = this.rt.texture; f.tD.value = this.dof.texture; f.tB.value = this.mips[0].texture; f.ex.value = ex; f.time.value = t; f.fade.value = this.fade; f.foc.value = this.focus; f.flash.value = this.flash; f.asp.value = this.w / this.h; f.bl.value = s.def.bloom ?? .24; const sp = v3(...s.def.sun).normalize().multiplyScalar(100).add(c.position).project(c); const vis = sp.z < 1 && s.def.sky === 'sunset' && !s.def.floor; f.sunP.value.set(sp.x * .5 + .5, sp.y * .5 + .5, vis ? Math.max(0, 1 - Math.max(0, Math.abs(sp.x) - 1) * 1.6) : 0, 0); this.pass(this.fin, null); for (const o of this.over) o(dt, t);
  }
}
