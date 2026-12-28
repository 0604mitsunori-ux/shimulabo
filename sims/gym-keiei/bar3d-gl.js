// バーベルの3D：材質（2026-12-27 担当B）
//  重り……ゴムと色つきの鉄。もり上がった字・ふちのたて書き・チョークの手形  棒……クローム。ローレット・しなり
//  台と体育館……先に焼いた光＋上からの大きな灯り＋うしろの光（青とライム）＋判定の灯り  光のすじ・粉・火の粉は、できた絵の上に重ねる
import { THREE, LIT, LIB, u, V3, V4 } from './bar3d-core.js';
import { SKY_BAR } from './bar3d-tex.js';
export const NP = 20;
const TX = `
#define TA(q,l) texture(uT,vec3(q,l))
#define TN(q,l) texture(uNr,vec3(q,l))
`, OUT = `gl_Position=vec4(3.,3.,3.,1.);return;`;
export const LIME = 'vec3(.565,.905,.040)';
// 棒の曲がり：x の所の高さと、かたむき  uBd: まん中の高さ, しなりの深さ, half, Xc²  uBw: ゆれ（左右の波）
export const BEND = `uniform vec4 uBd,uBw;
vec2 bend(float x){float a=abs(x),h=uBd.z,f,d;if(a<h){f=a*a/uBd.w;d=2.*a/uBd.w;}else{f=(h*h+2.*h*(a-h))/uBd.w;d=2.*h/uBd.w;}float w=uBw.x*sin(x/h*3.6+uBw.y),e=uBw.x*3.6/h*cos(x/h*3.6+uBw.y);return vec2(uBd.x-uBd.y*f+w,-uBd.y*d*sign(x)+e);}
`;
// 直接の光：上の大きな灯り（影つき）・うしろの2つ・判定の灯り
export const DIRL = `uniform vec3 uKd,uKc,uRd[2],uRc[2],uLp,uLc;uniform vec4 uKp;
float spot(vec3 P){vec2 q=(P.xz-uKd.xz*(P.y/uKd.y)-uKp.xy)/uKp.zw;return smoothstep(1.28,.62,length(q))*.985+.015;}
void li(vec3 N,vec3 V,vec3 L,vec3 c,vec3 f0,float ro,float w,inout vec3 D,inout vec3 S){float nl=dot(N,L);D+=c*max((nl+w)/((1.+w)*(1.+w)),0.);if(nl<=0.)return;vec3 H=normalize(V+L);float nh=max(dot(N,H),0.),nv=max(dot(N,V),.03),a=max(ro*ro,.010),a2=a*a,d=nh*nh*(a2-1.)+1.,k=a*.5;S+=c*nl*min(a2/(PI*d*d)*.25/((nl*(1.-k)+k)*(nv*(1.-k)+k)),30.)*(f0+(1.-f0)*pow(1.-max(dot(V,H),0.),5.));}
void dirs(vec3 P,vec3 N,vec3 V,vec3 f0,float ro,float w,float sh,float rim,out vec3 D,out vec3 S){D=S=vec3(0.);li(N,V,uKd,uKc*spot(P)*sh,f0,ro,w,D,S);li(N,V,uRd[0],uRc[0]*rim,f0,ro,w,D,S);li(N,V,uRd[1],uRc[1]*rim,f0,ro,w,D,S);
 if(uLc.r+uLc.g+uLc.b>.001){vec3 l=uLp-P;float q=dot(l,l);li(N,V,l*inversesqrt(q),uLc*(14./(q+5.)),f0,ro,w,D,S);}}
`;
/* ── 重り ── */
const PU = `uniform vec4 uPa[${NP}],uPb[${NP}],uPc[${NP}];`;
const V_PL = `in vec4 aA,aB;in float aT,iI;uniform mat4 viewMatrix,projectionMatrix;` + PU + BEND + `
out vec3 vP,vN;out vec4 vQ,vK;flat out ivec2 vI;
vec2 r2(vec2 p,float a){float c=cos(a),s=sin(a);return vec2(c*p.x-s*p.y,s*p.x+c*p.y);}
void main(){int i=int(iI+.5);vec4 A=uPa[i],B=uPb[i];if(B.w<.5){${OUT}}float sg=A.x<0.?-1.:1.,R=B.x,T=B.y,rs=min(1.,R/1.5),r=aA.z*R+aA.w*(aA.z>.5?rs:1.),x=sg*(aB.x*T+aB.y*min(1.,T/.32));vec2 b=bend(A.x);float ph=atan(b.y)+A.z;vec2 cs=r2(aA.xy,A.w);vec3 p=vec3(x,r*cs.x,r*cs.y),n=vec3(sg*aB.w,aB.z*cs.x,aB.z*cs.y);p.xy=r2(p.xy,ph);n.xy=r2(n.xy,ph);vP=p+vec3(A.x,b.x+A.y,0.);vN=n;
 vQ=vec4(aA.y*r,aA.x*r,x,r/R);vK=vec4(aB.x*2.,aT,atan(aA.y,aA.x),r);vI=ivec2(i,0);gl_Position=projectionMatrix*(viewMatrix*vec4(vP,1.));}`;
const F_PL = LIT + TX + SKY_BAR + DIRL + PU + `in vec3 vP,vN;in vec4 vQ,vK;flat in ivec2 vI;uniform sampler2D uFa,uRi;uniform vec4 uSe; // uSe: えらんだ時に、ほかを暗くする量, 粉のこさ
void main(){vec4 A=uPa[vI.x],B=uPb[vI.x],C=uPc[vI.x];float sg=A.x<0.?-1.:1.,R=B.x,T=B.y,cell=C.w;vec3 N=normalize(vN),V=normalize(uCam-vP);bool hub=vK.y>.5,face=abs(N.x)>.55||vQ.w<.9;float big=vI.x<10?1.:0.;
 vec2 uv=face?vQ.xy*.62+vec2(cell*.37,sg*.21):vec2(vK.z*R*.62,vQ.z*.62+cell*.31);vec4 t,n;if(hub){vec2 h=vec2(vK.z*.9549,vK.w*1.7);t=TA(h,3.);n=TN(h,3.);}else{t=TA(uv,1.);n=TN(uv,1.);}
 vec3 col=C.rgb,al=(hub?vec3(.66,.68,.71):col)*lin(t.rgb*t.rgb);float ro=clamp((hub?.55:big>.5?.98:.62)*n.z*2.*.5+.05,.06,1.),me=hub?1.:0.,co=hub?0.:big>.5?.10:.42;vec2 bn=(n.xy*2.-1.)*(hub?.35:big>.5?.55:.30);
 vec3 X=vec3(sg*sign(N.x*sg),0.,0.),T1,B1;if(face){T1=vec3(0.,0.,1.);B1=vec3(0.,1.,0.);}else{T1=normalize(cross(vec3(1.,0.,0.),N));B1=vec3(1.,0.,0.);}
 // 面の字：外からも内からも、まっすぐ読める向き
 float ink=0.;vec3 em=vec3(0.);if(face&&!hub&&vQ.w<.99){float fs=sign(vK.x);vec2 q=vec2(-sg*fs*vQ.x,vQ.y)/R/2.22;if(max(abs(q.x),abs(q.y))<.498){vec2 c=vec2(mod(cell,4.),floor(cell/4.));vec2 w=(c+vec2(q.x+.5,.5-q.y))/vec2(4.,3.);float a=texture(uFa,w).a;ink=smoothstep(.32,.62,a);float e=.0016;vec2 g=vec2(texture(uFa,w+vec2(e,0.)).a-texture(uFa,w-vec2(e,0.)).a,texture(uFa,w-vec2(0.,e)).a-texture(uFa,w+vec2(0.,e)).a);bn+=vec2(-sg*fs*g.x,g.y)*-.85;}}
 // ふちの字（たて書き）：手前から見て、まっすぐ
 if(!face&&!hub){float w=min(T*.80,.50),a=vK.z-1.5708;vec2 q=vec2(vQ.z/w+.5,.5+a*R/(8.*w));if(q.x>0.&&q.x<1.&&q.y>0.&&q.y<1.&&abs(a)<1.35){float f=fwidth(q.x);float k=texture(uRi,vec2((cell+q.x)/10.,q.y)).a;ink=max(ink,smoothstep(.30,.60,k)*smoothstep(.16,.09,f));}}
 float wh=step(.55,min(col.r,min(col.g,col.b)));vec3 ic=mix(vec3(.90,.91,.90),vec3(.035,.04,.05),wh);al=mix(al,ic*(.80+.25*t.r),ink*.96);ro=mix(ro,.62,ink);
 // 角のすれ・チョーク
 float ed=smoothstep(.955,.99,vQ.w)*(face?1.:smoothstep(.5,.0,abs(abs(vK.x)-1.)*T*8.));al=mix(al,al*1.25+.02,ed*.35*(1.-me)*t.r);vec2 cu=face?vQ.xy*.78+vec2(cell*.43+sg*.17,cell*.29):vec2(vK.z*R*.78,vQ.z*.78+cell*.23);vec4 ch=TA(cu,9.);float cm=ch.a*uSe.y*(hub?.25:face?.40+.45*smoothstep(.5,.15,vQ.w):.62);cm*=mix(1.,.35,wh);al=mix(al,vec3(.86,.88,.90),cm);ro=mix(ro,.92,cm);me*=1.-cm;co*=1.-cm;
 vec3 M=normalize(N+T1*bn.x+B1*bn.y);float ao=n.w*.35+.65;if(face&&big>.5)ao*=mix(.62,1.,smoothstep(.0,.035,min(abs(vQ.w-.365),abs(vQ.w-.84))+(vQ.w<.345||vQ.w>.86?1.:0.)));if(hub)ao*=mix(.45,1.,smoothstep(.2,.34,vK.w));ao*=sao(vP);{float g=vP.y-uKp.y*0.+2.14;ao*=mix(.45,1.,smoothstep(0.,1.1,g));}
 float sh=shadow(vP,N),sp=spot(vP);vec3 f0=mix(vec3(.04),al,me),D,S;dirs(vP,M,V,f0,ro,.0,sh,ao*(face?.42:1.),D,S);vec4 e=envR(M,1.);D+=(uG[0]*e.r+uG[1]*sat(.55-.55*M.y)*.20*sp+uG[2]*e.b*.22+uG[3]*e.a*.25)*ao;float nv=max(dot(M,V),.02);vec3 r=reflect(-V,M);S+=grp(envR(r,ro)*vec4(1.,.35+.65*sh,1.,1.))*spe(f0,ro,nv)*spo(ao,nv,ro);
 if(co>.01){vec3 q=normalize(mix(N,M,.35));float c1=max(dot(q,V),.02);vec3 F=spe(vec3(.04),.16,c1);S+=grp(envR(reflect(-V,q),.16)*vec4(1.,.35+.65*sh,1.,1.))*F*co*ao;}
 vec3 c=al*(1.-me)*D+S;float dim=mix(1.,.34,uSe.x*(1.-B.z));c*=dim;
 if(B.z>.01){float l=face?smoothstep(.012,.004,abs(vQ.w-.972)):smoothstep(.10,.02,min(abs(vK.x-1.),abs(vK.x+1.))*T);c+=${LIME}*(l*1.55+.035)*B.z;}
 oC=fin(c,1.);}`;
const V_PS = `in vec4 aA,aB;in float iI;uniform mat4 viewMatrix,projectionMatrix;` + PU + BEND + `void main(){int i=int(iI+.5);vec4 A=uPa[i],B=uPb[i];if(B.w<.5){${OUT}}float sg=A.x<0.?-1.:1.,r=aA.z*B.x+aA.w,x=sg*aB.x*B.y;vec2 b=bend(A.x);float ph=atan(b.y)+A.z,c=cos(ph),s=sin(ph);vec3 p=vec3(x,r*aA.x,r*aA.y);p.xy=vec2(c*p.x-s*p.y,s*p.x+c*p.y);gl_Position=projectionMatrix*(viewMatrix*vec4(p+vec3(A.x,b.x+A.y,0.),1.));}`;
export const F_SH = `out vec4 o;void main(){o=vec4(1.);}`;
/* ── 棒 ── */
const V_BR = `in vec4 aA,aB;in float aT;uniform mat4 viewMatrix,projectionMatrix;` + BEND + `out vec3 vP,vN;out vec4 vK;
void main(){float x=aA.z*uBd.z+aA.w;vec2 b=bend(x);float ph=atan(b.y),c=cos(ph),s=sin(ph);vec3 p=vec3(0.,aB.x*aA.x,aB.x*aA.y),n=vec3(aB.z,aB.y*aA.x,aB.y*aA.y);p.xy=vec2(-s*p.y,c*p.y);n.xy=vec2(c*n.x-s*n.y,s*n.x+c*n.y);vP=p+vec3(x,b.x,0.);vN=n;vK=vec4(aT,x,aB.w,aA.w);gl_Position=projectionMatrix*(viewMatrix*vec4(vP,1.));}`;
const F_BR = LIT + TX + SKY_BAR + DIRL + `in vec3 vP,vN;in vec4 vK;uniform vec4 uSe;uniform float uHalf;
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP);float ax=abs(vK.y),tg=vK.z;float kn=0.;if(tg<.5){float d=min(ax-.62,uHalf-.14-ax);d=min(d,abs(ax-uHalf*.70)-.035);kn=max(smoothstep(0.,.012,d),smoothstep(.0,.012,.30-ax));}
 vec4 k=TA(vec2(vK.x*2.,vK.y*3.03),4.),kn4=TN(vec2(vK.x*2.,vK.y*3.03),4.),t=TA(vec2(vK.x,vK.y*.7),3.),n=TN(vec2(vK.x,vK.y*.7),3.);vec3 T=normalize(cross(vec3(1.,0.,0.),N)),B=vec3(1.,0.,0.);vec2 b=mix((n.xy*2.-1.)*.10,(kn4.xy*2.-1.)*1.05,kn);
 if(tg>.5&&tg<1.5){float g=abs(fract(vK.w*9.)-.5);b.y+=smoothstep(.10,.0,g)*.28*sign(fract(vK.w*9.)-.5);}vec3 M=normalize(N+T*b.x+B*b.y);vec3 al=vec3(.80,.815,.835)*mix(1.,lin(k.rgb*k.rgb).r,kn)*(tg>1.5&&tg<2.5?vec3(.93,.92,.90):vec3(1.));float ro=mix(.10+.12*n.z,.34,kn),me=1.,ao=mix(1.,kn4.w,kn)*sao(vP);
 vec4 ch=TA(vec2(vK.x*.66,vK.y*.60+.2),9.);float cm=sat(ch.a*1.5)*uSe.y*(tg<.5?mix(.30,.95,kn):.35);al=mix(al,vec3(.86,.88,.90),cm);ro=mix(ro,.9,cm);me*=1.-cm*.9;
 float sh=shadow(vP,N);vec3 f0=mix(vec3(.04),al,me),D,S;dirs(vP,M,V,f0,max(ro,.16),0.,sh,1.,D,S);vec4 e=envR(M,1.);D+=(uG[0]*e.r+uG[1]*sat(.55-.55*M.y)*.24+uG[3]*e.a*.25)*ao;float nv=max(dot(M,V),.02);vec3 r=reflect(-V,M);vec4 s;
#ifdef LITE
 s=envR(r,max(ro,.12));
#else
 if(kn<.5&&cm<.3&&tg<2.6){SB=1.6;s=mix(sky(r),envR(r,ro),smoothstep(.10,.26,ro));}else s=envR(r,ro);
#endif
 s.g*=.35+.65*sh;S+=grp(s)*spe(f0,ro,nv)*mix(ao,1.,.3);vec3 c=al*(1.-me)*D+S;oC=fin(c*mix(1.,.55,uSe.x),1.);}`;
const V_BS = `in vec4 aA,aB;uniform mat4 viewMatrix,projectionMatrix;` + BEND + `void main(){float x=aA.z*uBd.z+aA.w;vec2 b=bend(x);gl_Position=projectionMatrix*(viewMatrix*vec4(x,b.x+aB.x*aA.x,aB.x*aA.y,1.));}`;
/* ── 台・体育館・止め金 ── */
const V_SET = LIB + `in vec3 position;in vec4 aN,aC,aM,aI;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;uniform float uHalf;uniform vec4 uCl;uniform sampler2D uVL;` + BEND + `
#ifdef COL
in float iS;
#endif
out vec3 vP,vN;out vec2 vU;out vec4 vC,vM,vL,vI;out float vB;
void main(){vec3 p=position,n=aN.xyz;vI=aI*255.;
#ifdef COL
 if(uCl.y<.02){${OUT}}float X=uHalf+uCl.x;vec2 b=bend(X*iS);float ph=atan(b.y),c=cos(ph),s=sin(ph);p.x*=iS;n.x*=iS;p.xy=vec2(c*p.x-s*p.y,s*p.x+c*p.y);n.xy=vec2(c*n.x-s*n.y,s*n.x+c*n.y);p+=vec3(X*iS,b.x,0.);vL=vec4(.55,.2,.1,.2);
#else
 float z=vI.z;if(z>49.5)p.x=(z-100.)/50.*(uHalf+.10);else if(z>1.5)p.x-=uHalf;else if(z>.5)p.x+=uHalf;ivec2 q=ivec2(gl_VertexID&511,gl_VertexID>>9);vL=texelFetch(uVL,q,0);
#endif
 vP=p;vN=n;vU=uv;vC=aC;vM=aM;vB=aN.w;gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.));}`;
const F_SET = LIT + TX + SKY_BAR + DIRL + `in vec3 vP,vN;in vec2 vU;in vec4 vC,vM,vL,vI;in float vB;uniform sampler2D uLe;uniform vec4 uLa[3],uMt,uSe,uLd;uniform float uHalf; // uLa: 判定の灯りの色と強さ  uMt: 重りの左右の範囲・浮いた高さ・近さ  uLd: 電光板の明るさ, いま点いた時の光
float ln(float d,float w){float f=fwidth(d)*.75+.0005;return smoothstep(w+f,w-f,abs(d));}
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP);int e=int(vI.y+.5);float ly=floor(vC.a*255.+.5);vec2 uv=vU;bool tp=abs(N.y)>.5;if(e==1)uv=tp?vec2(vP.x,-vP.z)/1.6:vec2(vP.x,-vP.y+vP.z*.3)/1.6;else if(e==9)uv=vec2(vP.x,-vP.y)/2.;
 vec4 t=TA(uv,ly),n=TN(uv,ly);vec3 al=lin(vC.rgb)*lin(t.rgb*t.rgb);float ro=clamp(n.z*vM.r*2.,.05,1.),me=vM.g,ao=mix(1.,n.w,sat(vB*1.2));vec3 M=N,em=vec3(0.);vec4 L=vL;float rim=.55*sat(L.r*1.6),cv=1.;
#if !defined(LITE)&&!defined(MIR)
 M=nmp(N,vP,uv,(n.xy*2.-1.)*vB*1.6);
#endif
 if(e==3){float g=.86+.14*sin(vP.x*46.);oC=fin(${LIME}*(3.1*g+uLd.y*1.4),0.);return;}
 if(e==5){vec2 q=vec2(fract(vU.x),1.-vU.y);float c=n2(vec2(vU.x*2.3,vU.y*3.)+uTm*.01);vec3 s=mix(vec3(.30,.42,.62),vec3(.040,.095,.235),smoothstep(.0,.9,q.y));s=mix(s,vec3(.62,.44,.36),smoothstep(.35,.0,q.y)*.35);s*=.80+.5*c;oC=fin(s*1.25,0.);return;}
 if(e==8){oC=fin(vec3(.30,.36,.42)*.7,0.);return;}
 if(e==4){vec2 q=vU,d=vec2(147.,30.),g=q*d,f=fract(g)-.5;float px=fwidth(g.x);float a=texture(uLe,(floor(g)+.5)/d).a,b=texture(uLe,q).a;float dot1=smoothstep(.46,.30,length(f)),k=smoothstep(.75,.38,px);float on=mix(b,smoothstep(.30,.60,a)*dot1*1.5,k);vec3 of=vec3(.010,.013,.012)+vec3(.012,.018,.012)*dot1*k;vec3 lt=vU.x<.335?vec3(.80,.88,.92)*.95:${LIME}*1.35;float nv=max(dot(N,V),.02);vec3 c=of+lt*on*(1.45*uLd.x+uLd.y*1.2)+grp(envR(reflect(-V,N),.12))*spe(vec3(.04),.12,nv)*.6;oC=fin(c*mix(1.,.6,uSe.x),0.);return;}
 if(e==1){float z=vP.z;vec4 ch=TA(vP.xz*.62+vec2(.13,.4),9.);float k=ch.a*(.14+.52*smoothstep(.75,.05,abs(z-.05)))*(tp?1.:.25)*uSe.y;al=mix(al,vec3(.84,.86,.88),k);ro=mix(ro,.9,k);if(tp){float w=fwidth(z);float a=smoothstep(.030+w,.030,abs(z-1.02));al=mix(al,vec3(.42,.60,.03),a*.85*(.6+.4*t.r));}
  // 立っている人たちの足もとは、うす暗い
  float g=smoothstep(.10,-.35,z)*smoothstep(uHalf+.1,uHalf-.5,abs(vP.x));ao*=mix(1.,.62,g);}
 if(e==9){float s=min(abs(fract(vP.x/1.4+.5)-.5)*1.4,9.);al*=mix(.45,1.,smoothstep(.006,.018,s));float bz=length(vec2(abs(abs(fract(vP.x/1.4+.5)-.5)*1.4-.07),abs(abs(vP.y+1.30)-.80)));if(bz<.028){me=1.;al=vec3(.45);ro=.3;}em+=${LIME}*al*(.95*exp(-max(-.24-vP.y,0.)*3.4)+.08)*(1.+uLd.y);}
 if(e==7){vec2 q=vec2(abs(vP.x)-uMt.x,vP.z);float dx=max(max(-q.x,abs(vP.x)-uMt.y),0.),h=max(uMt.z,0.),r=length(vec2(dx,max(abs(q.y)-.10-h*.4,0.)));ao*=1.-uMt.w*(.80*exp(-r*(3.4/(1.+h*3.)))/(1.+h*2.2)+.30*exp(-r*.9)/(1.+h));vec4 ch=TA(vP.xz*.5,9.);al=mix(al,vec3(.8),ch.a*.09*uSe.y);}
 vec4 rf=vec4(0.);if(e==2){ // コートの線
  vec2 p=vP.xz-vec2(0.,1.2);vec2 a=abs(p);float w=ln(a.x-14.,.05)*step(a.y,9.)+ln(a.y-9.,.05)*step(a.x,14.)+ln(p.x,.05)*step(a.y,9.)+ln(length(p)-3.6,.05);float r=ln(length(p-vec2(sign(p.x)*14.,0.))-6.7,.05)*step(a.x,14.),b=ln(a.y-2.45,.05)*step(8.2,a.x)*step(a.x,14.)+ln(a.x-8.2,.05)*step(a.y,2.45),g=ln(a.x-11.,.04)*step(a.y,6.)+ln(a.y-6.,.04)*step(a.x,11.);al=mix(al,vec3(.72,.74,.74),sat(w)*.85);al=mix(al,vec3(.60,.30,.05),sat(r)*.8);al=mix(al,vec3(.10,.28,.55),sat(b)*.8);al=mix(al,vec3(.06,.36,.20),sat(g)*.8);al*=.92;
#if !defined(MIR)
  vec4 h=uRM*vec4(vP,1.);
#ifndef LITE
  rf=textureLod(uRef,h.xy/h.w+(M.xz-N.xz)*vec2(.035,-.06),1.1+ro*2.2);
#endif
#endif
 }
 float s0=sao(vP);ao*=s0;float sh=shadow(vP,N),sp=spot(vP);vec3 f0=mix(vec3(e==2?.05:.04),al,me),D,S;dirs(vP,M,V,f0,ro,0.,sh,rim*s0,D,S);float ld=mix(1.,s0,.6);D+=(uG[0]*L.r*(.75+.25*M.y)+uG[1]*L.g+${LIME}*L.b*(1.1+uLd.y))*ao+uLc*L.a*.0;float nv=max(dot(M,V),.02);
 if(e==6){int i=int(vI.x+.5);vec4 q=uLa[i];float rr=length(vP.xy-vec2(float(i-1)*1.18,uLp.y))/.43,co=1.-smoothstep(.0,1.,rr);vec3 r0=reflect(-V,N);vec3 gl=grp(envR(r0,.08))*spe(vec3(.05),.08,max(dot(N,V),.02))*1.6;float rg=.5+.5*cos(rr*40.);vec3 bs=vec3(.030,.034,.040)*(.6+.4*rg)+gl;vec3 on=q.rgb*q.a*(.85+.95*co*co+.18*rg);oC=fin(bs+on,0.);return;}
 vec3 r=reflect(-V,M),F=spe(f0,ro,nv);vec4 ev=envR(r,ro)*vec4(sat(L.r*1.5),mix(.12,1.,sp)*(.3+.7*sh),sat(L.r*1.5),1.);if(e==1&&tp){vec3 q=normalize(mix(N,M,.4));float c1=max(dot(q,V),.02);S+=grp(envR(reflect(-V,q),.24)*vec4(.7,.10+.35*sh,.9,1.))*spe(vec3(.045),.24,c1)*spo(ao,c1,.24);}
 if(e==2){S+=(grp(ev)*(1.-rf.a)*ao+rf.rgb)*spe(vec3(.05),.18,nv)*1.25;}else S+=grp(ev)*F*spo(ao,nv,ro);
 vec3 c=al*(1.-me)*D+S+em;c*=mix(1.,.45,uSe.x);oC=fin(c,0.);}`;
const V_SS = `in vec3 position;in vec4 aI;uniform mat4 viewMatrix,projectionMatrix;uniform float uHalf;void main(){vec3 p=position;float z=aI.z*255.,e=aI.y*255.;if(e>1.5&&e<2.5){${OUT}}if(z>49.5)p.x=(z-100.)/50.*(uHalf+.10);else if(z>1.5)p.x-=uHalf;else if(z>.5)p.x+=uHalf;if(p.z<-7.||p.y>4.){${OUT}}gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.));}`;
/* ── 光のすじ・ちり・粉・火の粉 ── */
const V_BM = `in vec3 position;in vec4 aE,aF;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 uCam;uniform float uHalf;out vec2 vQ;out vec4 vK;out vec3 vP; // aE: 上のx,y,z, 太さ aF: 下のx(half の割合),y,z, 太さ
void main(){vec3 a=aE.xyz,b=vec3(aF.x*uHalf,aF.yz);vec3 d=normalize(b-a),v=normalize(uCam-mix(a,b,.5)),s=normalize(cross(d,v));float t=position.y*.5+.5,w=mix(aE.w,aF.w,t);vP=mix(a,b,t)+s*position.x*w*1.5;vQ=vec2(position.x*1.5,t);vK=vec4(aE.x,aF.w,0.,0.);gl_Position=projectionMatrix*(viewMatrix*vec4(vP,1.));}`;
const F_BM = LIT + `uniform vec3 uKc;in vec2 vQ;in vec4 vK;in vec3 vP;uniform vec4 uBe;void main(){float x=vQ.x,y=vQ.y;float a=exp(-x*x*2.6)*smoothstep(1.5,1.1,abs(x))*smoothstep(.0,.05,y)*pow(1.-y,1.25);vec3 p=vP*.55+vec3(uTm*.05,-uTm*.03,uTm*.02);float n=n2(p.xy+p.z*3.)*.6+n2(p.xy*2.3-p.z*2.+7.)*.4;a*=.45+1.1*n*n;float ed=1.;
#ifndef LITE
 float z=zed();ed=smoothstep(0.,.0025,z-gl_FragCoord.z);
#endif
 vec3 c=uKc*uBe.x*a*ed;oC=vec4(fin(c,1.).rgb,1.);}`;
const V_DU = `in vec3 position;in vec4 aE;uniform mat4 viewMatrix,projectionMatrix;uniform vec3 uCam;uniform float uTm,uHalf;uniform vec4 uPx;out vec2 vQ;out float vA,vZ;
void main(){float s=aE.w;vec3 c=aE.xyz;float t=uTm*(.030+.05*fract(s*7.3));c.y=mod(c.y-t+sin(uTm*.3+s*40.)*.1,8.)-2.;c.x=c.x*(uHalf+3.4)+sin(uTm*.21+s*60.)*.35;c.z+=cos(uTm*.17+s*33.)*.3;vec4 g=projectionMatrix*(viewMatrix*vec4(c,1.));float r=.006+.012*fract(s*31.7);float px=max(r*projectionMatrix[1][1]/g.w,1.1*uPx.w*1.);vA=min(1.,r*projectionMatrix[1][1]/g.w/px)*(.35+.65*fract(s*17.))*(.55+.45*sin(uTm*(.8+s*2.)+s*80.));g.xy+=position.xy*px*vec2(uPx.y/uPx.x,1.)*g.w;vQ=position.xy;vZ=g.z/g.w*.5+.5;gl_Position=g;}`;
const F_DU = LIT + `uniform vec3 uKc;in vec2 vQ;in float vA,vZ;uniform vec4 uBe;void main(){
#ifndef LITE
 if(vZ>zed())discard;
#endif
 float a=smoothstep(1.,.1,length(vQ))*vA;oC=vec4(fin(uKc*a*.42*uBe.y,1.).rgb,1.);}`;
// 粉のけむり・火の粉（CPU で動かした粒）：aE: 場所, 大きさ aF: こさ, 種, 種類（0 けむり 1 光の粒 2 粉の粒）, 色
const V_PF = `in vec3 position;in vec4 aE,aF;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uPx;out vec2 vQ;out vec4 vK;out vec3 vP;out float vZ;
void main(){if(aF.x<.003){${OUT}}vec4 v=viewMatrix*vec4(aE.xyz,1.);float a=aF.z<.5?aF.y*6.28:0.,c=cos(a),s=sin(a);vec2 q=vec2(c*position.x-s*position.y,s*position.x+c*position.y);v.xy+=q*aE.w;vP=aE.xyz+vec3(q*aE.w,0.);vec4 g=projectionMatrix*v;gl_Position=g;vZ=g.z/g.w*.5+.5;vQ=position.xy;vK=aF;}`;
const F_PF = LIT + DIRL + `in vec2 vQ;in vec4 vK;in vec3 vP;in float vZ;void main(){float r=length(vQ);if(r>1.)discard;float fd=1.;
#ifndef LITE
 fd=smoothstep(-.0004,.0022,zed()-vZ);
#endif
 if(vK.z<.5){float n=n2(vQ*1.6+vK.y*31.+uTm*.12)*.6+n2(vQ*3.7+vK.y*17.-uTm*.1)*.4;float a=smoothstep(1.,.0,r)*smoothstep(.22,.80,n+.35*(1.-r))*vK.x*fd;vec3 c=uKc*spot(vP)*.34*(.75+.5*(vQ.y*.5+.5))+uG[0]*.24+uRc[1]*.12+uLc*.05;oC=vec4(fin(c,1.).rgb*a,a);}
 else if(vK.z<1.5){float a=exp(-r*r*7.)*1.6+exp(-r*r*40.)*3.;vec3 c=mix(vec3(.42,1.,.86),${LIME}*1.3,vK.w);oC=vec4(fin(c*a*vK.x*fd*smoothstep(1.,.7,r),1.).rgb,0.);}
 else{float a=smoothstep(1.,.2,r)*vK.x*fd;vec3 c=uKc*spot(vP)*.36+uG[0]*.3;oC=vec4(fin(c,1.).rgb*a,a);}}`;
/* ── いちばん上の字の札（画素で置く） ── aE: 左,上,幅,高さ（画素） aF: 絵の四角 */
const V_LB = `in vec3 position;in vec4 aE,aF;in vec4 aG;uniform vec4 uVp;out vec2 vT,vQ;out vec4 vG;out vec2 vS;void main(){vec2 q=position.xy*.5+.5;vec2 p=aE.xy+vec2(q.x,1.-q.y)*aE.zw;vT=mix(aF.xy,aF.zw,vec2(q.x,1.-q.y));vQ=vec2(q.x,1.-q.y)*aE.zw;vS=aE.zw;vG=aG;gl_Position=vec4(p/uVp.xy*vec2(2.,-2.)+vec2(-1.,1.),0.,1.);}`;
const F_LB = LIB + `uniform sampler2D uI;in vec2 vT,vQ,vS;in vec4 vG;out vec4 o;void main(){if(vG.x<0.){o=vec4(vG.yzw*-vG.x,-vG.x);return;}vec4 c=texture(uI,vT);o=c*vG.x;}`;
export function mats(v) {
  const U = v.U, T = THREE, arr = (n, f = V4) => Array.from({ length: n }, () => f()), S = v.C = { uPa: u(arr(NP)), uPb: u(arr(NP)), uPc: u(arr(NP)), uBd: u(V4(.2, .15, 4.6, 38)), uBw: u(V4()), uHalf: u(4.6), uCl: u(V4(4, 1, 0, 0)), uFa: u(null), uRi: u(null), uLe: u(null), uSe: u(V4(0, 1, 0, 0)), uLa: u(arr(3)), uMt: u(V4(5, 8, 0, 1)), uLd: u(V4(1, 0, 0, 0)), uBe: u(V4(.10, 1, 0, 0)), uKd: u(V3(-.30, .86, .42).normalize()), uKc: u(V3(3.2, 2.75, 2.2)), uKp: u(V4(0, -.4, 9, 5)), uRd: u([V3(-.62, .42, -.66).normalize(), V3(.66, .34, -.67).normalize()]), uRc: u([V3(.5, .8, 1.4), V3(.8, 1.3, .1)]), uLp: u(V3(0, 5.55, -2.3)), uLc: u(V3()), uVp: u(V4(1, 1, 0, 0)), uLbT: u(null) }, A = { ...U, ...S }, M = {}, NB = { blending: T.NoBlending }, D = T.DoubleSide;
  M.pl = v.mat(V_PL, F_PL, A, { side: D }); M.br = v.mat(V_BR, F_BR, A); M.set = v.mat(V_SET, F_SET, A); M.setR = v.mat(V_SET, F_SET, A, { defines: { MIR: 1 } }); M.plR = v.mat(V_PL, F_PL, A, { side: D, defines: { MIR: 1 } }); M.col = v.mat(V_SET, F_SET, A, { side: D, defines: { COL: 1 } }); M.pls = v.mat(V_PS, F_SH, A, { side: D, ...NB }); M.brs = v.mat(V_BS, F_SH, A, { side: D, ...NB }); M.sets = v.mat(V_SS, F_SH, A, { side: D, ...NB });
  const ad = { transparent: true, depthWrite: false, depthTest: !!v.lite, side: D }; M.beam = v.mat(V_BM, F_BM, A, { ...ad, blending: T.AdditiveBlending }); M.dust = v.mat(V_DU, F_DU, A, { ...ad, blending: T.AdditiveBlending }); M.puff = v.mat(V_PF, F_PF, A, { ...ad, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor });
  M.lab = v.mat(V_LB, F_LB, { uI: S.uLbT, uVp: S.uVp }, { transparent: true, depthWrite: false, depthTest: false, side: D, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor }); void LIB; return M;
}
