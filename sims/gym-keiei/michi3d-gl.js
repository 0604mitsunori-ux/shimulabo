// 続く道の3D：材質（2026-12-27 担当B）。朝日は奥から（逆光）。草や旗や花は、うしろからの光がすけて光る
import { THREE, LIT, LIB, u, V3, V4 } from './bar3d-core.js';
import { SKYC, BC } from './michi3d-tex.js';
export const LIME = 'vec3(.565,.905,.040)';
const TX = `
#define TA(q,l) texture(uT,vec3(q,l))
#define TN(q,l) texture(uNr,vec3(q,l))
`;
// 朝日と、もや。人（gym3d-hito）にも同じ式を渡す
export const SUNL = `uniform vec3 uSc,uFw,uFc,uL0;uniform vec4 uFg; // uSc 日の色 uL0 日の向き uFw/uFc もやの色（日の側／反対側） uFg こさ, 低い所のもや, 0, 霜
vec3 fog(vec3 c,vec3 P){vec3 v=P-uCam;float d=length(v);v/=d;float m=pow(sat(dot(normalize(v.xz),normalize(uL0.xz))*.5+.5),6.),f=1.-exp(-pow(d*uFg.x,1.35)),lo=(1.-exp(-d*.022))*uFg.y*exp(-max(P.y+2.6,0.)*.55);f=sat(f+lo*(1.-f));return mix(c,mix(uFc,uFw,m)*(1.+.35*pow(sat(dot(v,uL0)),24.)),f);}
float cloudS(vec3 P){return 1.;}
`;
const WIND = `uniform float uTm;uniform vec4 uWi;vec2 wind(vec2 p,float ph){float a=sin(dot(p,vec2(.55,.32))-uTm*1.7),b=sin(dot(p,vec2(1.9,-1.1))+uTm*3.1+ph*6.);return vec2(.85,.30)*(.35+.55*a+.22*b)*uWi.x;}
`;
/* ── 地面 ── */
const V_LD = `in vec3 position,aN;in vec4 aD;uniform mat4 viewMatrix,projectionMatrix;uniform float uKx;out vec3 vP,vN;out vec4 vD;void main(){vec3 p=position;p.x*=uKx;vP=p;vN=normalize(vec3(aN.x/uKx,aN.y,aN.z));vD=aD;gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.));}`;
const F_LD = LIT + TX + SUNL + `in vec3 vP,vN;in vec4 vD;uniform vec3 uGa,uGb,uGc;uniform vec4 uSe,uPkP,uBb;uniform float uKx; // uGa/uGb/uGc 草の色（こい・うすい・枯れ） uSe 雪, 霜, 花びら, 乾き uPkP えらんだ門 x,z,強さ,大きさ
float seg(vec2 p,vec2 a,vec2 b,float w){vec2 q=p-a,d=b-a;float h=sat(dot(q,d)/dot(d,d));return length(q-d*h)-w;}
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP);float ds=distance(uCam,vP),d=abs(vD.x);vec2 w=vec2(vP.x/uKx,vP.z);
 vec4 g0=TA(w*.36,1.),g1=TA(w*.083+.3,1.),n=TN(w*.36,1.);float blot=n2(w*.33)*.6+n2(w*.9+4.)*.4,mow=.5+.5*sin(vD.x*2.2+sin(vD.y*.3)*.6);
 vec3 al=mix(uGa,uGb,sat(blot*1.35-.12+(g1.r-.6)*.7))*(.55+.75*lin(g0.rgb*g0.rgb).g);al=mix(al,uGc,sat(g0.a*.75*uSe.w+smoothstep(.62,.85,blot)*uSe.w*.8));float ro=.95,ao=n.w;vec2 bn=(n.xy*2.-1.)*.55;
 // 道
 float pa=0.;vec4 s0=vec4(.5),sn=vec4(.5,.5,.5,1.);vec2 su=vD.xy*.40,sx=dFdx(su),sy=dFdy(su);if(d<1.72){float e=${'1.18'}+(n2(w*2.3)-.5)*.34+(n2(w*8.)-.5)*.14;pa=smoothstep(e+.10,e-.10,d);s0=textureGrad(uT,vec3(su,2.),sx,sy);sn=textureGrad(uNr,vec3(su,2.),sx,sy);vec3 so=lin(s0.rgb*s0.rgb)*vec3(.86,.72,.55)*1.02;so*=1.-.20*smoothstep(.16,.0,abs(d-.46))*n2(vec2(vD.y*.7,2.));so=mix(so,uGa*1.1,smoothstep(.62,.80,n2(w*3.1+9.))*smoothstep(.65,1.1,d)*.7);al=mix(al,so,pa);bn=mix(bn,(sn.xy*2.-1.)*.8,pa);ao=mix(ao,sn.w,pa);}
 // 野球場
 {vec2 q=w-uBb.xy;float c=cos(-.35),s=sin(-.35);q=vec2(c*q.x+s*q.y,-s*q.x+c*q.y);float r=length(q-vec2(0.,1.2));if(r<11.){float z=5.0,f=fwidth(q.x)+fwidth(q.y);vec2 h=vec2(0.,4.6);float an=atan(q.x-h.x,h.y-q.y),R=length(q-h);float dirt=smoothstep(8.4+.2,8.4-.2,R)*smoothstep(.86,.83,abs(an));vec2 k=q-vec2(0.,.55);float dm=abs(k.x)+abs(k.y);dirt*=1.-smoothstep(3.05,2.95,dm);dirt=max(dirt,smoothstep(1.5,1.4,R));dirt=max(dirt,smoothstep(.75,.65,length(q-vec2(0.,.75))));vec3 di=vec3(.36,.20,.10)*(.75+.5*g0.g);al=mix(al,uGb*(.72+.22*step(.5,fract((q.x+q.y)*.32))),smoothstep(11.,10.4,r)*(1.-uSe.w*.6)*.75);al=mix(al,di,dirt*.95);float l=min(seg(q,h,h+vec2(-7.2,-7.2),.05),seg(q,h,h+vec2(7.2,-7.2),.05));al=mix(al,vec3(.82),smoothstep(f*.7,-f*.3,l-.02));for(int i=0;i<4;i++){vec2 b=i==0?vec2(0.,4.5):i==1?vec2(4.05,.55):i==2?vec2(0.,-3.5):vec2(-4.05,.55);al=mix(al,vec3(.9),smoothstep(.02+f*.5,-.02,max(abs(q.x-b.x),abs(q.y-b.y))-.17));}ao=mix(ao,1.,dirt);bn*=1.-dirt*.7;}}
 // 岸：ぬれた砂と石
 float sh1=smoothstep(-2.3,-2.62,vP.y)*step(-6.,vD.z);al=mix(al,vec3(.26,.22,.17)*(.7+.5*g1.g),sh1);ro=mix(ro,.45,sh1*.8);
 // 花びら・落ち葉・霜・雪
 {float p=h2(floor(w*13.));vec2 f=fract(w*13.)-.5;float k=step(1.-.22*uSe.z,p)*smoothstep(.42,.25,length(f*vec2(1.,1.5)))*smoothstep(26.,12.,ds);al=mix(al,uGc*0.+(uSe.w>.3?vec3(.62,.26,.05):vec3(.95,.66,.70)),k*.9);}
 float fr=uSe.y*(.55+.45*g0.g)*(1.-pa*.55);al=mix(al,vec3(.62,.69,.78),fr*(.16+.50*smoothstep(.55,.95,g0.g)));float sn1=uSe.x*smoothstep(.25,.75,N.y+.25*(g0.g-.5));sn1*=1.-pa*.38*smoothstep(.75,.2,d)*(.6+.4*s0.g);al=mix(al,vec3(.88,.91,.96),sn1);bn*=1.-.6*sn1;ao=mix(ao,1.,.7*sn1);
 vec3 M=normalize(N+vec3(bn.x,0.,bn.y));
#ifndef LITE
 M=normalize(mix(M,N,smoothstep(14.,40.,ds)));
#endif
 float sh=shadow(vP,N),so1=sao(vP);ao*=so1;float nl=dot(M,uL0);vec3 D=uSc*max((nl+.22)/1.49,0.)*sh*mix(1.,1.35,1.-pa);vec4 e4=envR(M,1.);D+=grp(e4)*ao;D+=uSc*(1.-pa)*sh*uGb*.55*pow(sat(dot(-V,uL0)),3.);
 float nv=max(dot(M,V),.03);vec3 c=al*D+(grp(envR(reflect(-V,M),ro))*ao+uSc*sh*.12)*spe(vec3(.035),ro,nv)*(pa>.5?1.:.55);{vec3 h=normalize(V+uL0);c+=uSc*sh*pow(max(dot(M,h),0.),24.)*(.035+.12*uSe.y*(1.-pa)+.20*sh1)*(.4+g0.g);}
 {float r=length(w-uPkP.xy)/uPkP.w;float k=uPkP.z*(smoothstep(.07,.0,abs(r-2.15))*1.5+.22*smoothstep(2.15,.4,r));c+=${LIME}*k*(.8+.2*sin(uTm*2.4));}
 oC=fin(fog(c,vP),0.);}`;
/* ── 草 ── */
const V_GR = LIB + WIND + `in vec3 position;in vec2 uv;in vec4 aP,aQ;uniform mat4 viewMatrix,projectionMatrix;uniform float uKx;uniform vec4 uGr1;out vec3 vP;out vec4 vC;void main(){float a=aQ.x,c=cos(a),s=sin(a);vec3 p=position;p.y*=uGr1.x;p.xz*=uGr1.y;p=vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z)*aP.w;float t=uv.x;vec3 o=vec3(aP.x*uKx,aP.yz);p.xz+=wind(o.xz,aQ.y)*t*t*aP.w*.55;vP=o+p;vC=vec4(t,aQ.y,uv.y,aQ.z);gl_Position=projectionMatrix*(viewMatrix*vec4(vP,1.));}`;
const F_GR = LIT + SUNL + `in vec3 vP;in vec4 vC;uniform vec3 uGa,uGb,uGc;uniform vec4 uSe;uniform float uKx;void main(){vec3 V=normalize(uCam-vP);float t=vC.x;vec2 w=vec2(vP.x/uKx,vP.z);float bl=n2(w*.33)*.6+n2(w*.9+4.)*.4;vec3 al=mix(uGa,uGb,sat(bl*1.35-.12+.35*(vC.y-.5)+t*.30));al=mix(al,uGc,sat((step(.72,fract(vC.y*7.+vC.z))*.8+smoothstep(.62,.85,bl)*.8)*uSe.w));al=mix(al,vec3(.76,.83,.92),uSe.y*smoothstep(.25,.9,t)*.75);al=mix(al,vec3(.90,.93,.98),uSe.x*smoothstep(.35,.8,t)*.85);
 float sh=shadow(vP+vec3(0.,.05,0.),vec3(0.,1.,0.)),ao=mix(.30,1.,t)*mix(1.,sao(vP),.6);vec3 N=normalize(vec3((vC.z-.5)*.8,1.,(fract(vC.y*9.)-.5)*.8));vec4 e=envR(N,1.);float tr=pow(sat(dot(-V,uL0)),2.5);vec3 D=grp(e)*ao+uSc*sh*(.40+.34*t);vec3 c=al*D+uSc*sh*al*(uGb*.6+.45)*tr*t*2.1;c+=uSc*sh*(.05+.25*uSe.y)*pow(t,3.)*tr;oC=fin(fog(c,vP),1.);}`;
const V_GRS = WIND + `in vec3 position;in vec2 uv;in vec4 aP,aQ;uniform mat4 viewMatrix,projectionMatrix;uniform float uKx;void main(){float a=aQ.x,c=cos(a),s=sin(a);vec3 p=vec3(c*position.x+s*position.z,position.y,-s*position.x+c*position.z)*aP.w;p.xz+=wind(vec2(aP.x*uKx,aP.z),aQ.y)*uv.y*0.;gl_Position=projectionMatrix*(viewMatrix*vec4(vec3(aP.x*uKx,aP.yz)+p,1.));}`;
export const F_SH = `out vec4 o;void main(){o=vec4(1.);}`;
/* ── 花（菜の花・ひまわり・すすき） ── */
const V_FL = LIB + WIND + `in vec3 position;in vec2 uv;in vec4 aP,aQ;uniform mat4 viewMatrix,projectionMatrix;uniform float uKx,uFk;out vec3 vP;out vec4 vC;void main(){float a=aQ.x,c=cos(a),s=sin(a);vec3 p=uFk*vec3(c*position.x+s*position.z,position.y,-s*position.x+c*position.z)*aP.w;vec3 o=vec3(aP.x*uKx,aP.yz);float t=sat(position.y);p.xz+=wind(o.xz,aQ.y)*t*t*.16;vP=o+p;vC=vec4(uv,aQ.y,position.y);gl_Position=projectionMatrix*(viewMatrix*vec4(vP,1.));}`;
const F_FL = LIT + SUNL + `in vec3 vP;in vec4 vC;uniform vec3 uFa[3];uniform vec4 uSe;void main(){vec3 V=normalize(uCam-vP),N=normalize(cross(dFdx(vP),dFdy(vP)));if(dot(N,V)<0.)N=-N;int k=int(vC.x+.5);vec3 al=uFa[k]*(.75+.5*fract(vC.z*7.))*(k==1?.75+.45*vC.y:1.);float sh=shadow(vP,N),tr=pow(sat(dot(-V,uL0)),2.),nl=dot(N,uL0),ao=mix(.45,1.,sat(vC.w*1.6));vec3 D=grp(envR(N,1.))*ao+uSc*sh*max(nl,0.);vec3 c=al*D+al*uSc*sh*(k==2?.2:k==1?uFa[1].b>.3?.42:1.05:.8)*(.35+tr*1.3)*(nl<0.?1.:.4);oC=fin(fog(c,vP),1.);}`;
/* ── 葉・桜 ── */
const V_LF = LIB + WIND + `in vec3 position;in vec2 uv;in vec4 aP,aQ;uniform mat4 viewMatrix,projectionMatrix;uniform float uKx;uniform vec4 uLf;out vec3 vP,vN;out vec4 vC;void main(){if(aQ.y>uLf.x){gl_Position=vec4(3.,3.,3.,1.);return;}float a=aQ.x,b=aQ.y*40.,c=cos(a),s=sin(a),d=cos(b),e=sin(b);vec3 p=position;p=vec3(p.x,d*p.y-e*p.z,e*p.y+d*p.z);p=vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z)*aP.w*uLf.y;vec3 o=vec3(aP.x*uKx,aP.yz);vec2 w=wind(o.xz,aQ.y);o.xz+=w*.06*aQ.w;o.y+=w.x*.02;p.xy+=w.xy*.10*position.xy*aP.w;vP=o+p;vN=normalize(p+1e-4);vC=vec4(uv.x,aQ.y/max(uLf.x,.01),aQ.z,uv.y);gl_Position=projectionMatrix*(viewMatrix*vec4(vP,1.));}`;
const F_LF = LIT + SUNL + `in vec3 vP,vN;in vec4 vC;uniform vec3 uLa,uLb;uniform vec4 uSe;void main(){vec3 V=normalize(uCam-vP),N=normalize(mix(vN,vec3(0.,1.,0.),.35));vec3 al=mix(uLa,uLb,sat(fract(vC.y*17.)*.75+vC.x*.35));float sh=mix(.35,1.,shadow(vP,uL0)),tr=pow(sat(dot(-V,uL0)*.5+.5),4.),ao=mix(.55,1.,sat((vC.z-.35)*1.8));al=mix(al,vec3(.90,.93,.98),uSe.x*smoothstep(.2,.7,N.y)*.9);vec3 D=grp(envR(N,1.))*ao+uSc*sh*max(dot(N,uL0),0.)*.8;vec3 c=al*D+al*uSc*sh*tr*1.05;oC=fin(fog(c,vP),1.);}`;
const V_LFS = `in vec3 position;in vec4 aP,aQ;uniform mat4 viewMatrix,projectionMatrix;uniform float uKx;uniform vec4 uLf;void main(){if(aQ.y>uLf.x){gl_Position=vec4(3.,3.,3.,1.);return;}float a=aQ.x,b=aQ.y*40.,c=cos(a),s=sin(a),d=cos(b),e=sin(b);vec3 p=position;p=vec3(p.x,d*p.y-e*p.z,e*p.y+d*p.z);p=vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z)*aP.w*uLf.y;gl_Position=projectionMatrix*(viewMatrix*vec4(vec3(aP.x*uKx,aP.yz)+p,1.));}`;
/* ── 門・木の幹・家・橋・建物・電車 ── GATE：6つならべる TRAIN：すべらせる */
const V_ST = LIB + WIND + `in vec3 position;in vec4 aN,aC,aM,aI;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform float uKx;
#if defined(GATE)||defined(NOTE)
in vec4 aP,aQ;
#endif
#ifdef TRAIN
uniform vec4 uTr[2];
#endif
out vec3 vP,vN;out vec2 vU;out vec4 vC,vM,vI;out float vB,vG;void main(){vec3 p=position,n=aN.xyz;vI=aI*255.;vG=-1.;
#if defined(GATE)||defined(NOTE)
 if(aP.w<.01){gl_Position=vec4(3.,3.,3.,1.);return;}if(vI.y>1.5&&vI.y<2.5){float a=wind(vec2(aP.x*3.+vI.z,aP.z),vI.z*.1).x;p.z+=uv.y*(.05+a*.09);p.x+=uv.y*a*.03;}
 p*=aP.w;float c=aQ.x,s=aQ.y;p=vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z)+vec3(aP.x*uKx,aP.yz);n=vec3(c*n.x+s*n.z,n.y,-s*n.x+c*n.z);vG=aQ.z;
#elif defined(TRAIN)
 float c=uTr[1].x,s=uTr[1].y;p.x+=uTr[0].w;p=vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z)+uTr[0].xyz;n=vec3(c*n.x+s*n.z,n.y,-s*n.x+c*n.z);p.x*=uKx;
#else
 p.x*=uKx;
#endif
 vP=p;vN=n;vU=uv;vC=aC;vM=aM;vB=aN.w;gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.));}`;
const F_ST = LIT + TX + SUNL + `in vec3 vP,vN;in vec2 vU;in vec4 vC,vM,vI;in float vB,vG;uniform vec4 uSe,uPk,uTrC;void main(){vec3 N=normalize(vN),V=normalize(uCam-vP);int e=int(vI.y+.5);float ly=floor(vC.a*255.+.5);vec4 t=TA(vU,ly),n=TN(vU,ly);vec3 al=lin(vC.rgb)*lin(t.rgb*t.rgb);float ro=clamp(n.z*vM.r*2.,.05,1.),me=vM.g,ao=mix(1.,n.w,sat(vB*1.2));vec3 M=N,em=vec3(0.);
#if !defined(LITE)&&!defined(MIR)
 M=nmp(N,vP,vU,(n.xy*2.-1.)*vB*1.4);
#endif
 float wrap=0.,tl=0.;if(e==2){wrap=.4;tl=.9;if(dot(N,V)<0.){N=-N;M=-M;}}
 if(e==5){vec2 g=vU*vec2(5.2,4.4);if(abs(N.y)<.5){vec2 f=abs(fract(g)-.5),id=floor(g);float w=smoothstep(.34,.30,f.x)*smoothstep(.32,.28,f.y),r=h2(id+floor(vC.rb*37.));al=mix(al,vec3(.05,.065,.085),w*.85);em+=vec3(1.,.62,.26)*w*step(.80,r)*(.55+.9*fract(r*31.));ro=mix(ro,.2,w);}}
 if(e==6||e==7){al*=mix(vec3(1.),uSe.w>.3?vec3(1.5,.95,.5):vec3(1.),.7);wrap=.4;}
 if(e==9){em+=vec3(1.,.82,.52)*1.15;al=vec3(.05);}
 float up=smoothstep(.35,.8,N.y);al=mix(al,vec3(.88,.91,.96),uSe.x*up);al=mix(al,vec3(.78,.84,.92),uSe.y*up*.45);
 float s0=sao(vP),sh=tl>0.?shadow(vP+uL0*.2,vec3(0.)):shadow(vP,N);ao*=s0;if(vP.y<1.2&&vG>=0.)ao*=mix(.6,1.,smoothstep(-.05,.35,vP.y));vec3 f0=mix(vec3(.04),al,me);float nl=dot(M,uL0);vec3 D=uSc*max((nl+wrap)/((1.+wrap)*(1.+wrap)),0.)*sh+grp(envR(M,1.))*ao;if(tl>0.)D+=uSc*sh*tl*max(-nl,0.);float nv=max(dot(M,V),.03);vec3 r=reflect(-V,M),S=grp(envR(r,ro))*spe(f0,ro,nv)*spo(ao,nv,ro);{vec3 h=normalize(V+uL0);float a=max(ro*ro,.02),nh=max(dot(M,h),0.),q=nh*nh*(a*a-1.)+1.;S+=uSc*sh*max(nl,0.)*min(a*a/(PI*q*q)*.25,12.)*f0*1.5;}
 // ふちの光（逆光）
 float ri=pow(1.-nv,3.)*sat(dot(-V,uL0)*.6+.4);vec3 c=al*(1.-me)*D+S+em+uSc*sh*ri*(al*.6+.06)*1.1*step(e==5?1.:0.,.5);
 if(vG>=0.&&abs(vG-uPk.x)<.5)c+=${LIME}*uPk.y*(.10+.85*ri+.22*al);
 oC=fin(fog(c,vP),e==2||uTrC.x>.5?1.:0.);}`;
const V_STS = LIB + `in vec3 position;in vec4 aI;uniform mat4 viewMatrix,projectionMatrix;uniform float uKx;
#if defined(GATE)||defined(NOTE)
in vec4 aP,aQ;
#endif
void main(){vec3 p=position;
#if defined(GATE)||defined(NOTE)
 p*=aP.w;p=vec3(aQ.x*p.x+aQ.y*p.z,p.y,-aQ.y*p.x+aQ.x*p.z)+vec3(aP.x*uKx,aP.yz);
#else
 p.x*=uKx;
#endif
 gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.));}`;
/* ── 門の旗 ── */
const V_BN = LIB + WIND + `in vec3 position;in vec2 uv;in vec4 aP,aQ;uniform mat4 viewMatrix,projectionMatrix;uniform float uKx;out vec3 vP,vN;out vec2 vU;out float vI;void main(){vec3 p=position;float k=uv.y*(1.-uv.y*.35),x=position.x*2.6-uTm*2.1+aQ.z*2.,a=(sin(x)*.030+sin(x*2.3+1.)*.012)*(.35+uWi.x),b=(cos(x)*.078+cos(x*2.3+1.)*.072)*(.35+uWi.x);p.z+=a*sat(k*1.6)+sin(uv.y*3.14)*.045+.022*sin(uv.x*62.8)*exp(-uv.y*7.)*.5;vec3 n=normalize(vec3(-b*sat(k*1.6)-.32*cos(uv.x*62.8)*exp(-uv.y*7.),.14*cos(uv.y*3.14),1.));p*=aP.w;float c=aQ.x,s=aQ.y;vP=vec3(c*p.x+s*p.z,p.y,-s*p.x+c*p.z)+vec3(aP.x*uKx,aP.yz);vN=vec3(c*n.x+s*n.z,n.y,-s*n.x+c*n.z);vU=uv;vI=aQ.z;gl_Position=projectionMatrix*(viewMatrix*vec4(vP,1.));}`;
const F_BN = LIT + TX + SUNL + `in vec3 vP,vN;in vec2 vU;in float vI;uniform sampler2D uBt;uniform vec4 uPk,uNs[2],uSe; // uNs: 人数の札の出ぐあい
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP);float bk=dot(N,V)<0.?1.:0.;if(bk>.5)N=-N;vec4 t=TA(vU*vec2(4.2,1.),4.);int i=int(vI+.5);vec2 c=vec2(mod(vI+.5,2.),floor((vI+.5)*.5));c.x=float(i-(i/2)*2);c.y=float(i/2);float ns1=uNs[i/4][i-(i/4)*4];vec2 q=vU;vec2 w=(c+clamp(q,.004,.996))/vec2(${BC[0]}.,${BC[1]}.);float a=texture(uBt,w).a;float num=step(.695,q.x);if(num>.5){vec2 p=vec2(.845,.5)+(q-vec2(.845,.5))/max(ns1,.05);a=p.x>.70&&p.x<1.&&p.y>0.&&p.y<1.?texture(uBt,(c+clamp(p,.004,.996))/vec2(2.,3.)).a*step(.05,ns1):0.;}
 float pk=abs(vI-uPk.x)<.5?uPk.y:0.;vec3 cl=vec3(.74,.725,.68),al=cl;float px=smoothstep(.700,.704,q.x);al=mix(al,${LIME}*1.05,px);vec2 ed=min(q,1.-q)*vec2(4.27,1.);float hem=smoothstep(.060,.052,min(ed.x,ed.y));al*=1.-.16*hem*step(.5,fract((ed.x<ed.y?q.y*1.:q.x*4.27)*22.))*smoothstep(.040,.046,min(ed.x,ed.y));float brk=.86+.14*n2(q*vec2(190.,30.));al*=lin(t.rgb*t.rgb)*1.10;al=mix(al,vec3(.006,.008,.011),a*(.90+.10*brk));
 float s0=sao(vP),sh=shadow(vP+uL0*.34,vec3(0.)),nl=dot(N,uL0);vec3 D=grp(envR(N,1.))*mix(1.,s0,.7)+uSc*sh*(max(nl,0.)+max(-nl,0.)*.34*(1.-a*.95));D+=vec3(.16,.17,.19);vec3 r=al*D;r+=uSc*sh*pow(1.-max(dot(N,V),0.),4.)*.12*al;r+=${LIME}*pk*(.10+1.1*hem);oC=fin(mix(r,fog(r,vP),.55),1.);}`;
/* ── 水 ── */
const V_WT = `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;out vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*(viewMatrix*vec4(position,1.));}`;
const F_WT = LIT + SUNL + SKYC + `in vec3 vP;uniform vec4 uSe;float wv(vec2 p){float t=uTm;return n2(p*vec2(.55,1.5)+vec2(t*.22,t*.35))*.55+n2(p*vec2(1.5,4.1)-vec2(t*.31,-t*.52))*.30+n2(p*vec2(3.9,9.)+vec2(t*.6,t*.3))*.15;}
void main(){vec3 V=normalize(uCam-vP);float ds=distance(uCam,vP),e=.05+ds*.0016;vec2 p=vP.xz;float h=wv(p),hx=wv(p+vec2(e,0.)),hz=wv(p+vec2(0.,e));float am=mix(.105,.040,smoothstep(40.,130.,ds));vec3 N=normalize(vec3(-(hx-h)/e*am,1.,-(hz-h)/e*am));vec3 R=reflect(-V,N);R.y=abs(R.y);vec3 sk=skyc(normalize(R+vec3(0.,.02,0.)),0.);float nv=max(dot(N,V),.02),F=.03+.97*pow(1.-nv,5.);vec3 dp=vec3(.045,.085,.095)*(uG[0]*.5+uSc*.12);
#ifndef LITE
 vec4 q=uRM*vec4(vP,1.);vec4 rf=textureLod(uRef,q.xy/q.w+N.xz*vec2(.10,.16),1.2);sk=sk*(1.-rf.a)+rf.rgb;
#endif
 vec3 c=mix(dp,sk,F*.94);vec3 H=normalize(V+uSd);float nh=max(dot(N,H),0.);float sp=pow(nh,900.)*9.+pow(nh,160.)*.9;c+=uSc*sp*uSk.z*F*1.6;float tw=step(.965,h2(floor(p*vec2(2.6,1.15))+floor(uTm*3.+h2(floor(p*2.6))*9.)))*pow(sat(dot(normalize(R.xz),normalize(uSd.xz))),40.);c+=uSc*tw*uSk.z*2.2;oC=fin(fog(c,vP),1.);}`;
/* ── 空 ── */
const V_SK = `in vec3 position;uniform mat4 uIvp;out vec3 vR;uniform vec3 uCam;void main(){vec4 a=uIvp*vec4(position.xy,1.,1.);vR=a.xyz/a.w-uCam;gl_Position=vec4(position.xy,.999995,1.);}`;
const F_SK = LIT + SKYC + `in vec3 vR;void main(){vec3 d=normalize(vR);oC=fin(skyc(d,1.),0.);}`;
/* ── 重ね：日のまわりのにじみ・光のすじ／花びら・雪・ちり・白い息 ── */
const V_GL = `in vec3 position;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 uCam,uSd;uniform vec4 uPx;out vec2 vQ;void main(){vec4 g=projectionMatrix*vec4(mat3(viewMatrix)*uSd,0.);if(g.w<=0.){gl_Position=vec4(3.,3.,3.,1.);return;}vQ=position.xy*.72;gl_Position=vec4(g.xy/g.w+position.xy*vec2(uPx.y/uPx.x,1.)*1.08,0.,1.);}`;
const F_GL = LIT + `in vec2 vQ;uniform vec3 uFw;uniform vec4 uGw;void main(){float r=length(vQ);if(r>.72)discard;float s=pow(1.-r,2.2);float o=1.;
#ifndef LITE
 o=.55+.45*step(.9999,zed());
#endif
 vec3 c=uFw*(max(s*s-.0037,0.)*.085+exp(-r*r*44.)*.30)*uGw.x*o;
#ifdef LITE
 c*=.20;
#endif
 oC=vec4(fin(c,1.).rgb,1.);}`;
const V_PT = `in vec3 position;in vec4 aE;uniform mat4 viewMatrix,projectionMatrix;uniform float uTm;uniform vec4 uPt,uPx;uniform vec3 uPb;out vec2 vQ;out vec3 vK;out float vZ;out vec3 vP; // uPt: 種類（1 花びら 2 雪 3 ちり・綿毛 4 落ち葉）, 数, 速さ, 大きさ
void main(){float s=aE.w,k=uPt.x;if(s>uPt.y){gl_Position=vec4(3.,3.,3.,1.);return;}float s1=fract(s*77.7),t=uTm*uPt.z*(.7+.6*s1);vec3 b=vec3(15.,8.,24.),c=aE.xyz*b;c+=vec3(t*(k==3.?.25:.75)+sin(uTm*.9+s*50.)*.35,-t*(k==3.?.05:.62),sin(uTm*.6+s*90.)*.3+t*.12);c=mod(c,b)-b*vec3(.5,0.,.5)+uPb;vec4 g=viewMatrix*vec4(c,1.);float a=uTm*(1.+2.*s1)+s*60.,ca=cos(a),sa=sin(a),fl=k==2.||k==3.?1.:.35+.65*abs(sin(uTm*2.3*(.6+s1)+s*30.));vec2 q=position.xy*vec2(1.,k==2.||k==3.?1.:.62*fl);q=vec2(ca*q.x-sa*q.y,sa*q.x+ca*q.y);float r=uPt.w*(.6+.8*fract(s*31.));vec4 h=projectionMatrix*g;float px=1.2*uPx.w*h.w/projectionMatrix[1][1];float al=min(1.,r/px);r=max(r,px);g.xy+=q*r;vP=c;gl_Position=projectionMatrix*g;vQ=position.xy;vK=vec3(k,s1,al*smoothstep(60.,34.,-g.z)*smoothstep(1.,3.,-g.z));vZ=gl_Position.z/gl_Position.w*.5+.5;}`;
const F_PT = LIT + SUNL + `in vec2 vQ;in vec3 vK,vP;in float vZ;uniform vec3 uPc;void main(){float r=length(vQ);if(r>1.)discard;
#ifndef LITE
 if(vZ>zed())discard;
#endif
 float a=vK.z,k=vK.x;if(k<1.5||k>3.5)a*=smoothstep(1.,.86,r+.25*smoothstep(.3,1.,vQ.x)*(1.-abs(vQ.y)));else a*=smoothstep(1.,k>2.5?.05:.35,r);vec3 c=uPc*(uG[0]*.55+uSc*.55*(.6+.6*vK.y));if(k>2.5&&k<3.5){a*=.55;c=uSc*.9;}oC=vec4(fin(c,1.).rgb*a,a*(k>2.5&&k<3.5?.2:1.));}`;
const V_PF = `in vec3 position;in vec4 aE,aF;uniform mat4 viewMatrix,projectionMatrix;out vec2 vQ;out vec4 vK;out float vZ;void main(){if(aF.x<.003){gl_Position=vec4(3.,3.,3.,1.);return;}vec4 v=viewMatrix*vec4(aE.xyz,1.);v.xy+=position.xy*aE.w;gl_Position=projectionMatrix*v;vZ=gl_Position.z/gl_Position.w*.5+.5;vQ=position.xy;vK=aF;}`;
const F_PF = LIT + SUNL + `in vec2 vQ;in vec4 vK;in float vZ;void main(){float r=length(vQ);if(r>1.)discard;float fd=1.;
#ifndef LITE
 fd=smoothstep(-.00002,.0004,zed()-vZ);
#endif
 float n=n2(vQ*1.7+vK.y*31.+uTm*.2)*.6+n2(vQ*3.7+vK.y*17.)*.4,a=smoothstep(1.,.0,r)*smoothstep(.15,.8,n+.4*(1.-r))*vK.x*fd;vec3 c=vK.z>.5?vec3(.62,.50,.36)*(uG[0]*.6+uSc*.5):(uG[0]*.7+uSc*.55);oC=vec4(fin(c,1.).rgb*a,a);}`;
/* ── 鳥の列：朝の空を、ときどき横ぎる ── uBd: すすんだ長さ, 出ている（1）, 0, 0 */
const V_BD = `precision highp float;in vec3 position;uniform mat4 viewMatrix,projectionMatrix;uniform float uTm,uKx;uniform vec4 uBd;out vec3 vP;void main(){float i=float(gl_InstanceID),s=mod(i,2.)*2.-1.,r=ceil(i*.5);vec3 c=vec3((-66.+uBd.x)*uKx,20.5+sin(uBd.x*.06)*1.3,-90.-uBd.x*.10)+vec3(-r*2.5-.4*sin(i*5.),sin(i*3.7+uTm*.6)*.45,s*r*1.6+sin(i*2.3)*.4);
 float f=sin(uTm*(6.2+fract(i*.37)*1.3)+i*2.1),x=abs(position.x),g=x>.6?sin(uTm*(6.2+fract(i*.37)*1.3)+i*2.1-.9):f;vec3 p=vec3(position.z,position.y+min(x,.5)*f*.95+max(x-.5,0.)*g*1.1,position.x*(1.-.22*abs(f)))*1.30;float a=.72,cs=cos(a),sn=sin(a);p=vec3(cs*p.x+sn*p.z,p.y,-sn*p.x+cs*p.z);vP=c+p;gl_Position=uBd.y<.5?vec4(3.,3.,3.,1.):projectionMatrix*(viewMatrix*vec4(vP,1.));}`;
const F_BD = LIT + SUNL + `in vec3 vP;void main(){oC=fin(mix(vec3(.030,.034,.045),fog(vec3(.030,.034,.045),vP),.62),1.);}`;
export const birdGeo = () => { const g = new THREE.InstancedBufferGeometry(), P = [], I = [], v = (x, y, z) => P.push(x, y, z) / 3 - 1; for (const s of [-1, 1]) { const a = v(0, 0, .16), b = v(0, 0, -.14), c = v(s * .5, .02, .17), d = v(s * .5, .02, -.10), e = v(s * 1.08, 0, -.08); I.push(a, b, c, c, b, d, c, d, e); } const n = v(0, .02, .42), l = v(0, .06, 0), m = v(0, -.05, 0), t = v(0, 0, -.44); I.push(n, l, m, m, l, t); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setIndex(I); g.instanceCount = 9; return g; };
export function mats(v) {
  const T = THREE, U = v.U, S = v.C = { uKx: u(1), uSc: u(V3(4.6, 2.9, 1.55)), uFw: u(V3(1.2, .66, .34)), uFc: u(V3(.42, .48, .62)), uL0: u(V3(.30, .235, -.92).normalize()), uFg: u(V4(.0115, .55, 0, 0)), uWi: u(V4(1, 0, 0, 0)), uGa: u(V3()), uGb: u(V3()), uGc: u(V3()), uSe: u(V4()), uPkP: u(V4(0, 0, 0, 1)), uBb: u(V4()), uGr1: u(V4(1, 1, 0, 0)), uFa: u([V3(), V3(), V3()]), uLf: u(V4(1, 1, 0, 0)), uLa: u(V3()), uLb: u(V3()), uFk: u(1), uPk: u(V4(-9, 0, 0, 0)), uTr: u([V4(), V4()]), uTrC: u(V4()), uBt: u(null), uNs: u([V4(1, 1, 1, 1), V4(1, 1, 1, 1)]), uS0: u(V3()), uS1: u(V3()), uS2: u(V3()), uS3: u(V3()), uSd: u(V3(.20, .085, -.97).normalize()), uSk: u(V4(0, 1, 1, 0)), uIvp: u(new T.Matrix4()), uGw: u(V4(1, 0, 0, 0)), uPt: u(V4(0, 0, 1, .03)), uPb: u(V3()), uBd: u(V4(0, 0, 0, 0)), uPc: u(V3(1, 1, 1)) }, A = { ...U, ...S }, D = T.DoubleSide, NB = { blending: T.NoBlending }, M = {}, mk = (a, b, o = {}) => v.mat(a, b, A, o);
  M.land = mk(V_LD, F_LD, { side: D }); M.grass = mk(V_GR, F_GR, { side: D }); M.flower = mk(V_FL, F_FL, { side: D }); M.leaf = mk(V_LF, F_LF, { side: D }); M.leafS = mk(V_LFS, F_SH, { side: D, ...NB }); M.flowS = mk(V_GRS, F_SH, { side: D, ...NB });
  M.mid = mk(V_ST, F_ST); M.far = mk(V_ST, F_ST); M.farR = mk(V_ST, F_ST, { side: D, defines: { MIR: 1 } }); M.gate = mk(V_ST, F_ST, { side: D, defines: { GATE: 1 } }); M.note = mk(V_ST, F_ST, { defines: { NOTE: 1 } }); M.train = v.mat(V_ST, F_ST, { ...A, uTrC: u(V4(1, 0, 0, 0)) }, { defines: { TRAIN: 1 } }); M.trainR = v.mat(V_ST, F_ST, { ...A, uTrC: u(V4(1, 0, 0, 0)) }, { side: D, defines: { TRAIN: 1, MIR: 1 } }); M.midS = mk(V_STS, F_SH, { side: D, ...NB }); M.gateS = mk(V_STS, F_SH, { side: D, defines: { GATE: 1 }, ...NB });
  M.ban = mk(V_BN, F_BN, { side: D }); M.water = mk(V_WT, F_WT, { side: D }); M.bird = mk(V_BD, F_BD, { side: D }); M.sky = mk(V_SK, F_SK, { side: D, depthWrite: false, depthFunc: T.LessEqualDepth });
  const ad = { transparent: true, depthWrite: false, depthTest: !!v.lite, side: D }, pm = { blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor }; M.glow = mk(V_GL, F_GL, { ...ad, depthTest: false, blending: T.AdditiveBlending }); M.fall = mk(V_PT, F_PT, { ...ad, ...pm }); M.puff = mk(V_PF, F_PF, { ...ad, ...pm }); return M;
}
