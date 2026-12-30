// のぼる（noboru.js）の部品：シェーダー（模様・店と通り・地面・家・灯り・空・地球・雲・線・下絵を焼く物）
import { PRE, TONE } from '/sims/shotengai-keiei/hito3d-dai.js';
import { WARP, RIVG } from './noboru-num.js';
export const TX = { flat: 0, ita: 1, kabe: 2, tetu: 3, nuno: 4, asph: 5, tile: 6, leaf: 7, roof: 8, skin: 9, noise: 10 }, NTX = 11, E = 40;   // E＝看板などの絵（1枚の大きな絵 uE）
const F = 'layout(location=0) out vec4 oC;', MV = 'uniform mat4 viewMatrix,projectionMatrix;';
export const VQ = PRE + 'in vec3 position;out vec2 vV;void main(){vV=position.xy*.5+.5;gl_Position=vec4(position.xy,0.,1.);}';
const H = 'float h2(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}\n';

// ---- くり返しの切れ目が出ない模様（GPUで1回だけ焼く）。rgb 色 a でこぼこの高さ
// むら（ノイズ）は、どの模様も同じ1つの式で足し、足しかた（細かさ・強さ）だけを表 moyo() で変える＝シェーダーが短く、用意が早い
export const PT = PRE + `in vec2 vV;uniform int uL;uniform vec4 uN[12],uW[12],uZ;${F}` + H + `
float vn(vec2 u,vec2 n,float s){vec2 p=u*n,i=floor(p),f=fract(p);f=f*f*(3.-2.*f);vec4 a=mod(vec4(i,i+1.),n.xyxy)+s;return mix(mix(h2(a.xy),h2(a.zy),f.x),mix(h2(a.xw),h2(a.zw),f.x),f.y);}
void main(){vec2 u=vV;vec4 s=vec4(0.);for(int i=0;i<12;i++){vec4 n=uN[i];if(n.x<.5)break;s+=uW[i]*(vn(u,n.xy,n.z)-.5);}float z=smoothstep(uZ.z,uZ.w,vn(u,uZ.xy,9.)),v=.9+s.x,h=.5+s.y;vec3 t=vec3(1.);vec4 c;
 if(uL==1){float l=.5+.5*sin((u.y+s.x)*94.248),p=l*l*l*.34+s.y+.26;v=1.05-p*.62;t=vec3(1.,.98-.05*l,.95-.10*l);h=.70-p*.55;}
 else if(uL==2){v-=z*.10*smoothstep(0.,.6,u.y)*smoothstep(1.,.92,u.y);t=vec3(1.,.99,.97);}
 else if(uL==4){float a=.5+.5*sin(u.x*804.25)*sin(u.y*804.25);v+=a*.05;h+=a*.25-.1;}
 else if(uL==5)v-=.05;
 else if(uL==6){vec2 q=u*vec2(8.,16.);float r=floor(q.y);q.x+=mod(r,2.)*.5;vec2 i=vec2(mod(floor(q.x),8.),r),f=fract(q),e=min(f,1.-f)*vec2(1.,.5);float j=smoothstep(.012,.05,min(e.x,e.y)),k=h2(i+5.);v=(.74+k*.24+s.x)*mix(.42,1.,j);t=vec3(1.+.05*(k-.5),1.,.97+.06*(.5-k));h=j*.75+s.y;}
 else if(uL==7){float x=abs(u.x-.5)*2.,m=1.-smoothstep(.0,.05,x),q=fract(u.y*7.-x*1.6);v+=m*.5-.05+smoothstep(.10,.0,abs(q-.05))*.20*(1.-x*.5);t=vec3(1.+m*.12,1.,.90+m*.2);h-=m*.3;}
 else if(uL==8){vec2 q=u*vec2(8.,6.),i=floor(q),f=fract(q);float a=sin(f.x*3.1416),d=smoothstep(.0,.10,f.y)*smoothstep(.0,.05,f.x);v=(.45+.42*a)*mix(.35,1.,d)*(.78+h2(i+2.)*.36)+s.x;h=a*.6*d+f.y*.25;}
 else if(uL==9)v+=z*.10+.03;
 c=uL==0?vec4(1.,1.,1.,.5):uL==10?.5+s:vec4(v*t,h);oC=clamp(c,0.,1.);}`;
// むらの表：[細かさ 横,たて, 色, 高さ, (3つめ, 4つめ)]。fb＝だんだん細かくなる4だん
export function moyo(l) {
  const fb = (n, ...w) => [1, 2, 4, 8].map(k => [n * k, n * k, ...w.map(v => v / 2 / k)]), T = [[], [[3, 5, .10], [6, 16, .03], [12, 256, 0, .26], [5, 90, 0, .26]], [[200, 200, .10, .3], ...fb(4, .30, .10), ...fb(24, 0, .5)], [[10, 160, .10, .25], ...fb(5, .16)], [...fb(8, .18, .10), ...fb(16, 0, .4)], [[180, 180, .30, .6], [90, 90, .16, .4], ...fb(3, .30)], [...fb(24, .20), [128, 128, 0, .22]], [...fb(8, .30), ...fb(10, 0, .9)], [[160, 160, .05]], [...fb(6, .24), [40, 40, 0, .6]], [...fb(4, 1), ...fb(8, 0, 1).slice(0, 3), [32, 32, 0, 0, .5], [64, 64, 0, 0, .5], ...fb(3, 0, 0, 0, 1).slice(0, 3)]][l], N = new Float32Array(48), W = new Float32Array(48);
  T.forEach((a, i) => { N.set([a[0], a[1], l * 7 + i * 13 + 1], i * 4); W.set(a.slice(2), i * 4); }); return [N, W, l === 2 ? [18, 2, .55, .9] : [60, 60, .80, .92]];
}

// 街の灯りの多さ 0〜1。uCy=[にぎやかな広さm, はずれm, こさ, -]（人口から）。まん中の通りのまわりは、いつもある
export const DN = `uniform vec4 uCy;float rn(vec2 p){return length(p)*(1.+.22*sin(p.x*.0011+1.3)*sin(p.y*.0014+.7)+.12*sin(p.x*.0031)*sin(p.y*.0027+2.));}float dn(vec2 p){float r=rn(p);return max(uCy.z*smoothstep(uCy.y,uCy.x,r),smoothstep(520.,260.,r));}\n`;
// 街の下地の色（地面 FG と 地球 FE で同じ。つなぎ目を出さない）
const MACHI = 'vec3(.062,.036,.020)';
// ---- みんなで使う光。uFq=[もや, 夜0〜1, 通りの光の強さ, 1pxの角度] uYo=[八百屋のx, z, 効く広さ, 強さ]
export const CM = `uniform vec3 uCam,uAm0,uAm1,uAm2,uDc,uDd,uFg,uBc;uniform vec4 uFq,uYo,uBu[5];uniform float uT;uniform sampler2D uLM;
vec3 amb(vec3 N){return N.y>0.?mix(uAm1,uAm0,N.y):mix(uAm1,uAm2,-N.y);}
vec3 lmp(vec2 p){vec3 c=textureLod(uLM,vec2(p.x/400.+.5,p.y/80.+.5),0.).rgb;return c*c*uFq.z;}
float yo(vec3 P){return uYo.w*smoothstep(uYo.z,uYo.z*.55,distance(P.xz,uYo.xy));}
/* 八百屋の電球5つ。wr=光のまわりこみ */
void bulb(vec3 P,vec3 N,vec3 V,float ro,float wr,out vec3 d,out vec3 s){float D=0.,S=0.,al=max(ro*ro,.012),a2=al*al;for(int i=0;i<5;i++){vec3 L=uBu[i].xyz-P;float r2=dot(L,L);L*=inversesqrt(r2);float a=uBu[i].w/(.10+r2)*smoothstep(-.30,.22,L.y),nl=dot(N,L);D+=a*max((nl+wr)/(1.+wr),0.);vec3 h=normalize(L+V);float nh=max(dot(N,h),0.),q=nh*nh*(a2-1.)+1.;S+=a*max(nl,0.)*a2/(q*q);}d=D*uBc;s=S*uBc*.30;}
vec3 haze(vec3 c,float d){return mix(uFg,c,exp(-d*uFq.x));}\n`;
// 人にあたる光（hito3d.js に渡す）
export const HL = `uniform vec3 uAm0,uAm1,uAm2,uDc,uDd,uFg,uBc;uniform vec4 uFq,uYo,uBu[5];uniform sampler2D uLM;` + CM.slice(CM.indexOf('vec3 amb')) + `
void hLight(vec3 P,vec3 N,vec3 V,out vec3 d,out vec3 k,out vec3 kc){d=amb(N)*.9+uDc*max(dot(N,uDd),0.);vec3 l=lmp(P.xz+N.xz*.9);float w=yo(P);d+=l*(.42+.30*N.y*N.y);k=normalize(vec3(P.x*.0,2.2,P.z<0.?-1.:1.));kc=l*.8;
 if(w>0.){vec3 a,s;bulb(P,N,V,.5,.25,a,s);d+=a*w*.80;vec3 L=uBu[2].xyz-P;L.x*=.35;k=normalize(L+vec3(0.,.001,0.));kc=mix(kc,a*1.4+uBc*uBu[2].w*.5/(.4+dot(L,L)),w);}}
vec3 hEnv(vec3 P,vec3 R,float ro){return amb(R)*1.2+lmp(P.xz+R.xz*2.5)*smoothstep(.8,-.1,R.y)*.8+uBc*yo(P)*smoothstep(.0,-.8,R.z)*smoothstep(.75,.2,abs(R.y))*1.2;}
vec3 hOut(vec3 c,vec3 P){return haze(c,distance(P,uCam));}\n`;

// ---- 店・通りの物。aC.a＝模様の番号、aM＝[ざらつき, 金属, 光る強さ, しるし]、aG＝[ゆれる組, -, ゆれの重さ, ずれ]
//  しるし：1 葉（光がすける） 2 くだもの・野菜（中で光がまわる） 4 布の日よけ（下の灯りがすける） 5 窓 6 ガラス 7 電球 8 ビニール
export const VM = PRE + MV + `in vec3 position;in vec4 aN,aC,aM,aG;in vec2 uv;uniform float uT,uMir;out vec3 vP,vN,vC;out vec2 vU;out vec3 vM;flat out ivec2 vK;out float vB;
void main(){vec3 p=position;int g=int(aG.x+.5);if(g>0){float w=aG.z/255.,f=aG.w/255.*6.283,t=uT;if(g==1){p.x+=w*.12*(sin(t*1.7+f)+.4*sin(t*2.9+f*2.));p.z+=w*.09*sin(t*1.3+f*1.7);}else if(g==2){p.z+=w*.10*(sin(t*1.9+f+position.x*3.)+.5*sin(t*3.7+position.x*7.+f));}else if(g==3){float a=sin(t*2.6+f-w*4.)*.6+sin(t*1.1+f);p.x+=w*.16*a;p.z+=w*.10*sin(t*3.1+f-w*5.);}}
 vP=p;vN=aN.xyz;vB=aN.w;vU=uv;vC=aC.rgb*aC.rgb*(.25+.75*aC.rgb);vM=aM.xyz;vK=ivec2(int(aC.a*255.+.5),int(aM.a*255.+.5));vec4 v=viewMatrix*vec4(p.x,p.y*uMir,p.z,1.);gl_Position=projectionMatrix*v;}`;
export const FM = PRE + `uniform sampler2DArray uTx;uniform sampler2D uE;in vec3 vP,vN,vC;in vec2 vU;in vec3 vM;flat in ivec2 vK;in float vB;${F}` + TONE + CM + `
void main(){vec2 gx=dFdx(vU),gy=dFdy(vU);int ly=vK.x,kd=vK.y;vec4 t;vec3 al;float h=.5;if(ly>=${E}){t=textureGrad(uE,vU,gx,gy);al=t.rgb*t.rgb*(.25+.75*t.rgb)*vC;}else{t=textureGrad(uTx,vec3(vU,float(ly)),gx,gy);al=vC*t.rgb;h=t.a;}
 vec3 N=normalize(vN),V=uCam-vP;float ds=length(V);V/=ds;if(kd!=4&&dot(N,V)<-.25&&kd!=1)N=-N;
 if(vB>.01&&ds<34.){vec3 dx=dFdx(vP),dy=dFdy(vP),a=cross(dy,N),b=cross(N,dx);float de=dot(dx,a);N=normalize((abs(de)+1e-9)*N-sign(de)*(dFdx(h)*a+dFdy(h)*b)*vB*.03);}
 float ro=clamp(vM.x+(.5-h)*vB*.5,.05,1.),nv=max(dot(N,V),0.),w=yo(vP);vec3 d=amb(N)+uDc*max(dot(N,uDd),0.),s=vec3(0.),R=reflect(-V,N);
 float up=exp(-max(vP.y-3.1,0.)*.40);vec3 l=lmp(vP.xz+N.xz*1.1)*up;d+=l*(.50+.26*N.y-.12*abs(N.x));s+=l*pow(max(R.y*.6+.5,0.),4.)*(1.-ro)*.35;
 if(w>0.){vec3 a,q;bulb(vP,N,V,ro,kd==1||kd==4?.55:kd==2?.32:.12,a,q);d+=a*w;s+=q*w;if(kd==1||kd==4){vec3 b;bulb(vP,-N,V,1.,.5,b,q);d+=b*w*(kd==4?.42:.34)*vec3(1.,.96,.70);}}
 vec3 c;if(kd==2){vec3 a2=al*al*1.5;c=al*d+a2*(d*.28)+al*vec3(.9,.45,.25)*d*pow(1.-nv,2.5)*.35;}else c=al*d*(1.-vM.y*.7);
 float fr=pow(1.-nv,5.);vec3 f0=mix(vec3(.045),al,vM.y),ev=amb(R)*(R.y>0.?1.:.6)+l*.5+uBc*w*smoothstep(1.,-.2,R.z)*smoothstep(.8,.0,abs(R.y-.2))*.10;c+=(f0+(1.-f0)*fr)*(s+ev*(1.-ro)*(1.-ro)*1.2);
 float e=vM.z*4.;if(kd==5){vec2 q=vU;c=al*d*.3+al*e;c+=(.05+.6*fr)*ev;}else if(kd==7)c=vec3(1.,.80,.50)*e*7.;else if(e>0.)c+=al*e;
 oC=fin(haze(c,ds),1.);}`;
// 地面のうつりこみ用の、かるい絵
export const FR = PRE + `uniform sampler2DArray uTx;uniform sampler2D uE;in vec3 vP,vN,vC;in vec2 vU;in vec3 vM;flat in ivec2 vK;in float vB;${F}` + CM + `
void main(){vec3 al=vK.x>=${E}?texture(uE,vU).rgb:vec3(.9);al*=al*vC;vec3 N=normalize(vN),d=amb(N)+lmp(vP.xz+N.xz)*.5;float w=yo(vP),e=vM.z*4.;if(w>0.){vec3 a,s;bulb(vP,N,N,1.,.35,a,s);d+=a*w;}vec3 c=al*d+al*e;if(vK.y==7)c=vec3(1.,.80,.50)*e*11.;oC=vec4(min(c,vec3(30.)),1.);}`;

// ---- 地面（店先のぬれた道 → 街 → 地図）。G0・G1・G2＝光と地の明るさを焼いた地図（640m・5.12km・20.5km四方）
export const VG = PRE + MV + 'in vec3 position;out vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}';
export const FG = PRE + `uniform sampler2DArray uTx;uniform sampler2D uG0,uG1,uG2,uRf;uniform vec4 uRs,uPp[5];uniform float uFd,uGm,uGn,uMa;in vec3 vP;${F}` + TONE + CM + RIVG + DN + `
void main(){vec2 p=vP.xz;vec3 V=uCam-vP;float ds=length(V),px=ds*uFq.w;V/=ds;float r=max(abs(p.x),abs(p.y));vec4 g=texture(uG2,p/20480.+.5),b=texture(uG1,p/5120.+.5),a=texture(uG0,p/640.+.5);float k1=smoothstep(2540.,2300.,r)*uGn,k0=smoothstep(318.,280.,r)*uGm;g=mix(mix(g,b,k1),a,k0);
 float dd=dn(p),rd=smoothstep(.15,.24,g.a)*(1.-k1);vec3 li=g.rgb*g.rgb*4.*mix(dd,1.,k0);float al=g.a,nr=smoothstep(.9,.06,px);vec4 n=texture(uTx,vec3(p*.23,5.)),m=texture(uTx,vec3(p*.021,10.)),m2=texture(uTx,vec3(p*.0031,10.));al*=mix(1.,.62+.56*n.r,nr)*(.80+.4*m.r);li*=mix(1.,.55+.60*n.r,nr);li=li*uMa+(1.-k1)*dd*(${MACHI}*(.10+2.6*m2.r*m2.r*m.g)+vec3(.105,.130,.180)*(.30+1.5*smoothstep(.40,.72,m.b))*rd);
 vec3 N=vec3(0.,1.,0.),alb=al*vec3(.92,.97,1.05),c=vec3(0.);vec3 lm=texture(uLM,vec2(p.x/400.+.5,p.y/80.+.5)).rgb;lm*=lm*uFq.z;float rv=riv(p),st=smoothstep(3.02,2.98,abs(p.y))*smoothstep(168.,167.5,abs(p.x));
 float wet=.0,ro=.8;vec4 q=vec4(1.);if(abs(p.y)<21.&&abs(p.x)<171.){/* 通りの石だたみ */
  q=texture(uTx,vec3(p*vec2(.5,.5),6.));float bd=smoothstep(.02,.0,abs(abs(p.y)-2.55)-.09),ce=step(abs(p.y),1.02),di=abs(fract(p.x/6.+.5)-.5)*6.+abs(p.y),ro2=smoothstep(1.02,.98,di)-smoothstep(.72,.68,di);
  vec3 s0=mix(vec3(.23,.215,.21),vec3(.30,.255,.225),ce);s0=mix(s0,vec3(.40,.30,.23),ro2*.8);s0=mix(s0,vec3(.34,.33,.32),bd);s0*=q.rgb*1.12*mix(1.,.80+.4*m.g,.8);alb=mix(alb,s0,st);al=mix(al,.25,st);
  float pd=smoothstep(.50,.62,m.a*.6+m2.g*.2+texture(uTx,vec3(p*.09,10.)).r*.30);wet=st*mix(.42,1.,pd)*smoothstep(.25,.02,px)+(1.-st)*.12;alb*=mix(1.,.62,wet);ro=mix(.55,.08,pd*st);N=normalize(vec3((n.a-.5)*.10,1.,(q.a-.5)*.10)*vec3(1.-pd*st*.92,1.,1.-pd*st*.92));}
 vec3 d=amb(N)+uDc*max(uDd.y,0.);c=alb*d+li+alb*lm*1.25;
 if(rv<30.){float w=smoothstep(3.,-3.,rv)*(1.-smoothstep(.17,.21,g.a)),f=pow(1.-V.y,3.)*.6+.06;vec2 o=normalize(V.xz+1e-5)*-vec2(60.,60.);vec3 rf=texture(uG1,(p+o)/5120.+.5,3.).rgb,sk=mix(uAm1,uAm0,.4);float rp=texture(uTx,vec3(p*.011+uT*.004,10.)).b*.6+texture(uTx,vec3(p*.0041-uT*.002,10.)).b*.6;c=mix(c,vec3(.004,.010,.018)*uAm0*20.+sk*f*(.5+rp*.5)+rf*rf*1.6*smoothstep(.45,.85,rp),w);c+=(smoothstep(12.,2.,rv)-w)*vec3(.004,.006,.006);}
 float yk=yo(vP);if(yk>0.){vec3 a3,s3;bulb(vP,N,V,max(ro,.22),.05,a3,s3);float sh=1.;vec2 y=p-uYo.xy;
  for(int i=0;i<5;i++){vec4 h=uPp[i];if(h.z<=0.)continue;for(int j=0;j<3;j++){vec3 L=uBu[j*2].xyz;vec2 e=L.xz-p,o=h.xy-p;float k=clamp(dot(o,e)/dot(e,e),0.,1.),z=L.y*k,q2=length(o-e*k),rr=h.w*mix(1.,.55,smoothstep(1.05,1.62,z/h.z));sh-=.31*smoothstep(rr+.05+.16*k,rr-.05-.05*k,q2)*smoothstep(h.z*1.03,h.z*.96,z)*step(.001,k);}}
  float ty=smoothstep(1.20,1.62,y.y)+smoothstep(1.72,2.0,abs(y.x-.0))*.0;ty=mix(ty,1.,smoothstep(1.28,1.55,y.x)*.85);c+=alb*a3*yk*max(sh,0.)*mix(.10,1.,ty)*1.35;c+=s3*yk*.10*wet*max(sh,0.)*ty;}
 float fr=.03+.97*pow(1.-max(dot(N,V),0.),5.);if(uRs.z>0.&&st+wet>0.){vec2 u=gl_FragCoord.xy*uRs.xy+N.xz*vec2(.20,.55);vec3 f=textureLod(uRf,u,mix(3.6,.4,smoothstep(.45,.10,ro))).rgb*.65+textureLod(uRf,u+vec2(0.,-.012),4.).rgb*.35;c=mix(c,f,clamp(fr*1.7+.045,0.,.9)*wet*uRs.z);}else c+=wet*(lm*.10+amb(vec3(0.,1.,0.))*fr);
 float A=uFd*(1.-smoothstep(8200.,10200.,length(p)))*(1.-uCy.w*smoothstep(uCy.y*.72,uCy.y*1.06,rn(p)+(m2.g-.5)*uCy.y*.12));c=haze(c,ds);oC=fin(uOut<.5?c*A:c,A);}`;

// ---- 家（1つ14三角を、ならべて描く）。iA=[x,z,向き,形] iB=[はば,おく,高さ,たね]
export const VI = PRE + MV + `in vec3 position;in vec4 iA,iB;uniform vec3 uCam;uniform vec4 uHd;uniform sampler2D uG0,uG1;out vec3 vP,vG;out vec4 vW;flat out vec4 vS;` + DN + `
void main(){int k=int(iA.w+.5);vec3 q=position;float hh=iB.z,rf=k<2?(k==0?min(iB.y,9.)*.27:min(iB.x,iB.y)*.24):0.;float r=distance(iA.xy,uCam.xz),fd=k>4&&k<9?uHd.w:uHd.z*(1.-smoothstep(uHd.x,uHd.y,length(iA.xy)));if(k<5||k>8)fd*=step(iB.w,dn(iA.xy)*1.05);vec2 e=q.xz;float y=min(q.y,1.)*hh;
 if(k==9){float s=q.y<.5?.55:q.y<1.5?1.:.35;e=q.xz*s*iB.x;y=(q.y<.5?.12:q.y<1.5?.62:1.)*hh;}else{float ov=q.y>.5&&k<2?1.07:1.;if(q.y>1.5){e.y=0.;if(k==1)e.x*=.42;y+=rf;}e*=iB.xy*ov;}
 y*=fd;float c=cos(iA.z),s=sin(iA.z);vec3 p=vec3(iA.x+e.x*c+e.y*s,y,iA.y-e.x*s+e.y*c);vP=p-uCam;vW=vec4(e,y,fd);vS=vec4(iB.w,float(k),hh,iB.x);vec3 a=textureLod(uG0,iA.xy/640.+.5,4.5).rgb,b=textureLod(uG1,iA.xy/5120.+.5,1.5).rgb;a=max(abs(iA.x),abs(iA.y))<300.?a:b;vG=a*a*4.;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);if(fd<.004)gl_Position=vec4(0.,0.,-9.,1.);}`;
export const FI = PRE + `uniform float uMa;uniform sampler2DArray uTx;in vec3 vP,vG;in vec4 vW;flat in vec4 vS;${F}` + TONE + CM + H + `
void main(){vec3 N=normalize(cross(dFdx(vP),dFdy(vP)));if(dot(N,vP)>0.)N=-N;float ds=length(vP),px=ds*uFq.w;int k=int(vS.y+.5);float sd=vS.x;vec3 al,c=vec3(0.),em=vec3(0.);vec3 P=vP+uCam;vec3 lm=abs(P.x)<196.&&abs(P.z)<39.?lmp(P.xz+N.xz*1.5):vec3(0.);
 float s1=fract(sd*7.31),s2=fract(sd*13.7);if(k==9){al=mix(vec3(.035,.060,.030),vec3(.055,.060,.026),s1)*(.5+.5*clamp(vW.z/vS.z,0.,1.));}
 else if(N.y>.35){al=k<2?(s1<.42?vec3(.10,.112,.13):s1<.62?vec3(.14,.115,.10):s1<.76?vec3(.17,.095,.075):s1<.9?vec3(.085,.10,.11):vec3(.10,.13,.12)):mix(vec3(.16,.165,.17),vec3(.23,.225,.21),s1);if(k<2){al*=.86+.22*step(.5,fract(vW.y*1.9))*smoothstep(.30,.08,px);}else{vec2 e=abs(vW.xy);al*=1.-.35*smoothstep(.24,.05,px)*step(.86,fract(e.x*.21+s2));if(k==3&&s2>.4){float u=length((vW.xy-vec2(s1-.5,s2-.5)*3.)/vec2(1.2,.9));al=mix(al,vec3(.30),smoothstep(1.1,.9,u)*.6);}}}
 else{al=k<2?mix(vec3(.30,.27,.23),mix(vec3(.36,.35,.33),vec3(.20,.17,.15),step(.7,s2)),s1):mix(vec3(.34,.33,.31),vec3(.22,.24,.26),s1);
  /* 窓：階ごと・部屋ごとに、灯りのあるなし */ float ax=abs(dFdx(vW.x))+abs(dFdy(vW.x)),ay=abs(dFdx(vW.y))+abs(dFdy(vW.y)),u=ax>ay?vW.x:vW.y+37.;float fh=k<2?2.75:3.1,cw=k<2?2.9:k==4?3.2:2.1,fl=floor(vW.z/fh),cx=floor(u/cw+.5);vec2 f=vec2(fract(u/cw+.5)-.5,fract(vW.z/fh));float r=h2(vec2(cx*3.+sd*91.,fl*7.+sd*37.)),on=step(k<2?.80:k==4?.62:.72,r),w=.5*(k<2?.44:k==4?.62:.80),aa=clamp(px/cw,.01,.5),ab=clamp(px/fh,.01,.5);
  float mk=smoothstep(w*.5+aa,w*.5-aa,abs(f.x)*.5*1.)*smoothstep(.27-ab,.27+ab,f.y)*smoothstep(.76+ab,.76-ab,f.y)*step(vW.z,vS.z-.2);float r2=fract(r*57.);vec3 wc=r2<.62?vec3(1.,.66,.32):r2<.84?vec3(1.,.86,.66):vec3(.72,.88,1.);al=mix(al,vec3(.03,.04,.05),mk*.8);em=wc*mk*on*(.55+.9*fract(r*31.))*mix(.35,1.,uFq.y);if(k>2&&fl<.5&&s2>.35)em+=wc*.7*smoothstep(.1,.2,f.y)*smoothstep(.95,.8,f.y);
  if(k==5){al=vec3(.3);em=vec3(.80,.92,1.)*.9*smoothstep(3.4,1.5,vW.z);}else if(k==6){float b=smoothstep(1.3-px,1.3+px,vW.z)*smoothstep(2.6+px,2.6-px,vW.z);al=mix(vec3(.5,.52,.54),vec3(.10,.42,.22),step(abs(vW.z-.8),.3));em=vec3(1.,.93,.76)*b*2.6*(.55+.45*step(.16,abs(fract(u*.32)-.5)));}
  else if(k==7){al=vec3(.42,.43,.45);float e=smoothstep(.4,1.,vW.z)*smoothstep(5.2,4.,vW.z),g=step(.30,fract(u/46.+sd))*step(fract(u/46.+sd),.62)*smoothstep(vS.z-6.,vS.z-5.6,vW.z)*smoothstep(vS.z-1.4,vS.z-1.8,vW.z);em=vec3(.90,.95,1.)*e*1.1+mix(vec3(1.,.22,.18),vec3(.25,.75,1.),step(.4,s1))*g*2.4+vec3(.5,.6,.75)*exp(-vW.z*.12)*.35;}else if(k==8){al=vec3(.3);em=vec3(1.,.30,.22)*2.4*smoothstep(vS.z*.62,vS.z*.66,vW.z);}}
 vec3 d=amb(N)+uDc*max(dot(N,uDd),0.);float lo=exp(-max(vW.z,0.)*.34);d+=vG*(N.y>.35?.10:lo*2.4)+lm*(N.y>.35?.10:.62)*exp(-max(vW.z-2.5,0.)*.30);c=al*d+em*uMa;oC=fin(haze(c,ds),1.);}`;

// ---- 街の灯りの点（街灯・窓）と、動く車。aK=[色, たね, 大きさ, 速さ]。uMv=1 の時は position=[道の番地, はじめの場所, たて横]
export const VT = PRE + MV + `in vec3 position;in vec4 aK;uniform vec3 uCam;uniform float uT,uMv,uNr;uniform vec4 uTn,uFq;out vec3 vC;out float vR;` + WARP + DN + `
void main(){vec3 p=position;float sz=aK.z*2.55,k=aK.x*255.,v=1.;vec3 c=k<.5?vec3(1.,.60,.26):k<1.5?vec3(1.,.82,.56):k<2.5?vec3(.80,.92,1.):vec3(1.,.10,.06);
 if(uMv>.5){float sp=aK.w*60.-30.,L=9600.,s=mod(position.y+sp*uT,L)-L*.5;vec2 w=position.z>.5?vec2(s,position.x):vec2(position.x,s),q=warp(w);p=vec3(q.x,1.2,q.y);vec2 d=warp(w+(position.z>.5?vec2(sign(sp)*3.,0.):vec2(0.,sign(sp)*3.)))-q;float f=dot(normalize(d),normalize(uCam.xz-q));c=mix(vec3(1.,.13,.07),vec3(1.,.95,.86),smoothstep(-.35,.35,f+.12));v=smoothstep(4700.,4100.,abs(s))*dn(q);}else v=step(aK.y,dn(p.xz)+.02);
 vec4 e=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*e;float px=max(-e.z,.1)*uFq.w,r=uTn.x*sz/px,m=uTn.y;float g=r<m?pow(r/m,uTn.z):1.;r=clamp(r,m,uTn.w);float tw=k>2.5&&uMv<.5?step(.45,fract(uT*.7+aK.y)):1.+.10*sin(uT*(1.5+aK.y*3.)+aK.y*60.);float r2=fract(aK.y*37.7),nr=uMv>.5?1.:smoothstep(uNr*.7,uNr,max(abs(p.x)-150.,abs(p.z)*8.))*smoothstep(1950.,1450.,max(abs(p.x),abs(p.z)))*mix(1.,.22+2.1*r2*r2,smoothstep(420.,1500.,-e.z));vR=r;vC=c*g*tw*v*nr*(.5+sz*.6);gl_PointSize=r*5.;if(nr*v*g<.004)gl_Position=vec4(0.,0.,-9.,1.);}`;
// 街ぜんぶの灯りの粒：区画（iA=[u0,u1,v0,v1] iB=[たて横, 道の本数, 種類, たね]）ごとに、同じ乱数の点（position=乱数4つ）を、道の列にそろえて散らす。uFn=[1区画の点の数, うすさ, まん中（近くの街灯がある所）でのうすさ]
export const VF = PRE + MV + `in vec4 position,iA,iB;uniform vec3 uCam;uniform float uT;uniform vec4 uTn,uFq,uFn;out vec3 vC;out float vR;` + WARP + RIVG + DN + `
void main(){vec4 r=fract(position+iB.w*vec4(1.,.618,.414,.732));float al=step(.5,iB.x),ed=step(.90,r.w);vec2 A=mix(iA.xy,iA.zw,al),B=mix(iA.zw,iA.xy,al);float t=r.y*iB.y,f=fract(t),a=mix(A.x,A.y,r.x),b=mix(B.x+(B.y-B.x)/iB.y*(floor(t)+(f<.42?0.:f<.71?.24:.76)),f<.5?B.x-7.:B.y+7.,ed);vec2 w=warp(mix(vec2(a,b),vec2(b,a),al));
 float d=dn(w)*(iB.z>.95?.12:1.),q=fract(r.z*57.31),c=fract(r.w*31.7),fa=clamp((uFn.x-float(gl_VertexID))/(uFn.x*.25),0.,1.)*mix(uFn.z,1.,smoothstep(1450.,1950.,max(abs(w.x),abs(w.y))));vec4 e=viewMatrix*vec4(w.x,4.,w.y,1.);gl_Position=projectionMatrix*e;float sz=.45+1.5*pow(q,6.)+ed*.35,px=max(-e.z,.1)*uFq.w,R=uTn.x*sz/px,m=uTn.y,g=R<m?pow(R/m,uTn.z):1.;R=clamp(R,m,uTn.w);
 vC=(c<.44?vec3(.80,.92,1.):c<.72?vec3(1.,.60,.26):vec3(1.,.82,.56))*g*fa*uFn.y*(.35+sz*.75)*(1.+.12*sin(uT*(1.+r.x*3.)+r.y*60.));vR=R;gl_PointSize=R*5.;if(r.z>d||riv(w)<14.||g*fa*uFn.y<.003)gl_Position=vec4(0.,0.,-9.,1.);}`;
export const FT = PRE + `uniform float uAl;in vec3 vC;in float vR;${F}` + TONE + `void main(){float d=length(gl_PointCoord-.5)*5.;float a=smoothstep(1.35,.55,d)+.10*max(0.,1.-d/2.5)*max(0.,1.-d/2.5);if(a<.003)discard;vec3 c=vC*a*uAl;oC=uOut<.5?vec4(c*2.4,0.):vec4(c,0.);}`;

// ---- 商店街の線（近くでは長さのある線、遠くでは1つの点）。iP=場所 iD=[向き, 長さ, たね, 消える順]
export const VS = PRE + MV + `in vec3 position,iP,iQ;in vec4 iD;uniform vec3 uCam,uGp;uniform vec2 uRz;uniform vec4 uSl,uFq,uKs,uWv;uniform float uT,uMq;out vec2 vq;out vec3 vC;flat out vec4 vL;
void main(){float gp=iD.y<0.?uGp.z:dot(iP.xz,iP.xz)<1.?uGp.x:uGp.y;vec3 c=iP+iQ*uMq;if(gp<.002){gl_Position=vec4(0.,0.,-9.,1.);vq=vec2(0.);vC=vec3(0.);vL=vec4(0.);return;}
 vec3 nm=normalize(c+vec3(0.,6371000.,0.)),to=uCam-c;float ds=length(to),px=ds*uFq.w,r0=length(iP);vec3 ax=vec3(cos(iD.x),0.,-sin(iD.x));ax=normalize(ax-nm*dot(ax,nm));float hl=abs(iD.y)*.5;mat4 M=projectionMatrix*viewMatrix;vec4 A=M*vec4(c-ax*hl,1.),B=M*vec4(c+ax*hl,1.);vec2 a=A.xy/A.w*uRz*.5,b=B.xy/B.w*uRz*.5,d=b-a;float L=length(d);vec2 u=L>.01?d/L:vec2(1.,0.),v=vec2(-u.y,u.x);
 float far=smoothstep(18000.,160000.,ds),w=max(uSl.x*.5/px,uSl.y),h=w*2.+uSl.z,o=iD.y<0.||uMq>.5?iD.w:9.;
 /* 街から外へ、波のように灯る */ float wv=iD.y<0.?smoothstep(0.,1.,(uWv.z-r0)/uWv.w):smoothstep(0.,1.,(uWv.x-r0)/uWv.y),fr=1.+1.6*smoothstep(0.,.35,wv)*smoothstep(1.,.45,wv);
 /* 消える：ちらついてから、冷たい小さな点に */ float on=1.,cold=0.;if(o<uKs.z&&uKs.x>o){float k=clamp((uKs.x-o)/uKs.y,0.,1.),n=fract(sin(floor(uT*17.)*12.9+iD.z*78.2)*43758.5);on=k<1.?mix(1.,step(.55,n),smoothstep(0.,.25,k))*(1.+1.4*smoothstep(.0,.08,k)*smoothstep(.22,.1,k)):0.;cold=smoothstep(.7,1.,k);}
 float tw=1.+.24*sin(uT*(.8+iD.z*2.2)+iD.z*90.)*far,hz=step(0.,dot(nm,to)),q3=fract(iD.z*3.3);vC=(mix(vec3(1.,.56,.17),vec3(1.,.80,.50),fract(iD.z*7.7))*mix(1.,.55+.95*q3*q3,far)*tw*on*fr+vec3(.10,.19,.36)*cold*.50)*wv*hz*uSl.w*gp;
 vec2 q=vec2(position.x*(L*.5+h),position.y*h);vq=q;vL=vec4(L*.5,w,h,iD.z*99.);vec2 s=(a+b)*.5+u*q.x+v*q.y;gl_Position=vec4(s/uRz*2.,0.,1.);if(A.w<=0.||B.w<=0.||dot(vC,vec3(1.))<.002)gl_Position=vec4(0.,0.,-9.,1.);}`;
export const FS = PRE + `in vec2 vq;in vec3 vC;flat in vec4 vL;${F}` + TONE + H + `void main(){float d=length(vec2(max(abs(vq.x)-vL.x,0.),vq.y)),a=smoothstep(vL.y+.75,vL.y-.75,d),g=max(0.,1.-d/vL.z);g*=g;float bd=smoothstep(26.,60.,vL.x),n=h2(vec2(floor((vq.x+vL.x)/3.4),vL.w)),b=mix(1.,.45+1.0*n*n,bd);vec3 c=vC*(a*b*1.15+g*g*.30);c+=vec3(1.,.95,.85)*dot(vC,vec3(.3))*a*b*smoothstep(vL.y,0.,d)*.55;oC=vec4(c,0.);}`;

// ---- 寸法線・わく（ひかる細い線）。iA=[x0,y0,z0,のび0〜1] iB=[x1,y1,z1,番号]
export const VL = PRE + MV + `in vec3 position;in vec4 iA,iB;uniform vec2 uRz;uniform float uLa[8];out vec2 vq;flat out vec4 vL;void main(){int k=int(iB.w+.5);float al=uLa[k];vec3 m=mix(iA.xyz,iB.xyz,.5);float g=iA.w>.5?smoothstep(0.,.7,al):1.;mat4 M=projectionMatrix*viewMatrix;vec4 A=M*vec4(mix(m,iA.xyz,g),1.),B=M*vec4(mix(m,iB.xyz,g),1.);vec2 a=A.xy/A.w*uRz*.5,b=B.xy/B.w*uRz*.5,d=b-a;float L=length(d);vec2 u=L>.01?d/L:vec2(1.,0.),v=vec2(-u.y,u.x),q=vec2(position.x*(L*.5+9.),position.y*9.);vq=q;vL=vec4(L*.5,smoothstep(.1,.9,al),0.,0.);vec2 s=(a+b)*.5+u*q.x+v*q.y;gl_Position=vec4(s/uRz*2.,0.,1.);if(A.w<=.0||B.w<=.0||al<.01)gl_Position=vec4(0.,0.,-9.,1.);}`;
export const FL = PRE + `uniform vec2 uRz;uniform vec3 uLc;in vec2 vq;flat in vec4 vL;${F}` + TONE + `void main(){float d=length(vec2(max(abs(vq.x)-vL.x,0.),vq.y)),w=max(1.1,uRz.y/760.),a=smoothstep(w+.8,w-.6,d),g=max(0.,1.-d/9.);vec3 c=uLc*(a+g*g*.16)*vL.y;oC=uOut<.5?vec4(c/max(uExp,.05),a*vL.y*.85):vec4(c,a*vL.y);}`;

// ---- 空（夕ぐれ → 夜）。店先の段だけ
export const VK = PRE + 'in vec3 position;uniform vec3 uRx,uRy,uRo;out vec3 vD;void main(){vD=uRo+uRx*position.x+uRy*position.y;gl_Position=vec4(position.xy,1.,1.);}';
export const FK = PRE + `uniform vec3 uFg;uniform vec4 uFq;uniform float uT;uniform sampler2DArray uTx;in vec3 vD;${F}` + TONE + H + `
void main(){vec3 d=normalize(vD);float y=max(d.y,0.),n=uFq.y,az=d.x*.75-d.z*.10;vec3 z=mix(vec3(.050,.100,.240),vec3(.006,.012,.036),n),m=mix(vec3(.24,.20,.34),vec3(.016,.028,.070),n),o=mix(vec3(1.15,.46,.20),vec3(.060,.055,.080),n);vec3 c=mix(m,z,smoothstep(.05,.62,y));c=mix(c,o,exp(-y*mix(6.5,9.,n))*(.55+.45*smoothstep(.6,-.9,az)));
 vec2 q=d.xz/(d.y+.16);float a=texture(uTx,vec3(q*.050+vec2(uT*.0006,0.),10.)).r,b=texture(uTx,vec3(q*vec2(.13,.21)+a*.2,10.)).g,k=smoothstep(.50,.78,a*.62+b*.46)*smoothstep(.02,.16,y);vec3 cc=mix(vec3(.62,.27,.25),vec3(.11,.11,.20),smoothstep(.08,.55,y));c=mix(c,mix(cc,vec3(.018,.024,.050),n),k*.72);
 vec2 s=d.xz/(d.y+.35)*90.,i=floor(s);float h=h2(i);if(h>.982){vec2 f=fract(s)-.5-vec2(h2(i+7.)-.5,h2(i+3.)-.5)*.6;c+=vec3(.85,.92,1.)*exp(-dot(f,f)*90.)*(h-.98)*50.*smoothstep(.10,.45,y)*(1.-k)*(.25+.75*n)*(.8+.2*sin(uT*2.+h*900.));}
 oC=fin(c,1.);}`;

// ---- 地球（海・陸・空気の光・星）。長さは地球の半径＝1。uEc＝手もとの向き → 地球の座標
export const FE = PRE + `uniform vec3 uRo2,uMo,uSn;uniform mat3 uEc;uniform float uCc,uLt,uT;uniform vec4 uLb,uSp;uniform sampler2D uLn,uLw;uniform sampler2DArray uTx;in vec3 vD;${F}` + TONE + H + `
float nz(vec2 p){return texture(uTx,vec3(p,10.)).r;}
void main(){vec3 d=normalize(vD),o=uRo2;float b=dot(o,d),q=b*b-uCc;vec3 c=vec3(0.);vec3 nr=normalize(o-d*b);float hh=(length(o-d*b)-1.)*6371.;
 float sn=dot(normalize(nr+d*.35),uSn),dw=smoothstep(.10,.95,sn);
 if(b<0.&&q>0.){float t=uCc/(-b+sqrt(q));vec3 n=normalize(o+d*t),e=uEc*n;float nv=max(-dot(n,d),0.),la=asin(clamp(e.z,-1.,1.))*57.29578,lo=atan(e.y,e.x)*57.29578;vec2 u=vec2((lo-uLb.x)/(uLb.y-uLb.x),(la-uLb.z)/(uLb.w-uLb.z)),g=vec2(lo*.8,la);
  float fz=(nz(g*.9)-.5)*.5+(nz(g*3.1)-.5)*.32+(nz(g*11.)-.5)*.16;vec4 L=texture(uLn,u),W=texture(uLw,u);float ld=smoothstep(.40,.60,L.r+fz*.26*smoothstep(.02,.4,L.r)*smoothstep(.98,.6,L.r)),in1=step(abs(u.x-.5),.5)*step(abs(u.y-.5),.5);ld*=in1;
  vec2 tx=1./vec2(textureSize(uLn,0));float hx=texture(uLn,u+vec2(tx.x*1.5,0.)).b-texture(uLn,u-vec2(tx.x*1.5,0.)).b,hy=texture(uLn,u+vec2(0.,tx.y*1.5)).b-texture(uLn,u-vec2(0.,tx.y*1.5)).b;float rg=(nz(g*1.7+3.)-.5)*L.b,sl=clamp((-hx*.8+hy*.7)*4.2+rg*.9,-1.,1.);
  /* 海：月の光の道と、浅い所のほのかな青 */ vec3 hv=normalize(uMo-d);float gl=pow(max(dot(n,hv),0.),42.),wv=.75+.5*(nz(g*.37+uT*.0004)-.5)*2.;vec3 sea=vec3(.0042,.0105,.0265)*(.9+.35*nz(g*.12))+vec3(.030,.050,.088)*gl*wv+vec3(.004,.020,.032)*W.r*in1;
  vec3 lan=vec3(.0165,.0245,.0310)*(.82+.8*L.b)+vec3(.026,.036,.052)*sl*(.35+L.b);lan=max(lan,vec3(.004,.007,.012));c=mix(sea,lan,ld);
  float cs=exp(-abs(L.r-.5)*9.)*in1;c+=vec3(.020,.054,.080)*cs*.72*(1.-ld*.4);
  /* 街の灯りのにじみ */ float gw=W.g*in1;c+=(vec3(1.,.47,.15)*gw*gw*.20+vec3(1.,.42,.12)*L.g*in1*.075)*uLt*(.25+.75*ld);
   if(uSp.x>0.){vec2 k0=vec2(lo*cos(la*.0174533),la)*111.2;float ds=t*6371.,dz=smoothstep(.20,.95,gw*.5+L.g*.8)*ld,n1=nz(k0*.34),n2=nz(k0*2.1+.3);c+=${MACHI}*(.10+2.6*n1*n1*n2)*dz*uSp.x;for(int i=0;i<2;i++){float ce=uSp.y*(i==0?1.:2.);vec2 k=k0/ce,j=floor(k);float h=h2(j+float(i)*17.);if(h<dz*.92){vec2 f=fract(k)-.5-(vec2(h2(j+5.),h2(j+9.))-.5)*.75;float p=max(ds*uSp.w/ce,.02),s=h2(j+3.),r=length(f);c+=mix(vec3(1.,.60,.27),vec3(.86,.92,1.),step(.62,h2(j+1.)))*smoothstep(p*(.9+.7*s),p*.25,r)*(.25+1.4*s*s*s)*(i==0?1.-uSp.z:uSp.z)*uSp.x*mix(.95,.34,smoothstep(14.,48.,ds));}}}
  /* うすい雲 */ vec2 w=g*.055;float w1=nz(w+vec2(uT*.00022,.0)),w2=nz(w*2.7+w1*.35),w3=nz(w*8.1+w2*.2),cl=smoothstep(.50,.82,w1*.55+w2*.34+w3*.20)*(1.-.80*smoothstep(.05,.35,W.r*in1));c=mix(c,vec3(.034,.050,.078)*(.55+.9*w3)+vec3(1.,.5,.2)*gw*.05*uLt,cl*.62*(1.-.9*uSp.x));
  float f=pow(1.-nv,3.2);c=c*(1.-f*.7)+vec3(.018,.060,.165)*f*1.15+vec3(.42,.20,.10)*f*f*dw*.75;c+=vec3(.004,.010,.024)*(1.-nv);
  }
 else{float h=max(hh,0.);/* 地平の空気の光 */ c=vec3(.030,.105,.290)*exp(-h/34.)*1.35+vec3(.006,.022,.075)*exp(-h/150.);c+=vec3(.085,.110,.050)*exp(-pow((h-96.)/11.,2.))*(.50+.35*sin(nr.x*9.+nr.z*5.+uT*.05));c+=(vec3(1.35,.52,.16)*exp(-h/16.)+vec3(.50,.26,.22)*exp(-h/60.)+vec3(.10,.12,.24)*exp(-h/190.))*dw;
  float sv=smoothstep(30.,170.,h);vec3 a=abs(d);vec2 s=a.x>a.y&&a.x>a.z?d.yz/d.x:a.y>a.z?d.xz/d.y:d.xy/d.z;for(int i=0;i<2;i++){vec2 g=s*(i==0?150.:62.)+float(i)*31.,j=floor(g);float r=h2(j+float(i)*9.);if(r>.90){vec2 f=fract(g)-.5-(vec2(h2(j+7.),h2(j+3.))-.5)*.7;float m=pow((r-.90)*10.,6.);c+=mix(vec3(.75,.86,1.),vec3(1.,.88,.72),h2(j+1.))*exp(-dot(f,f)*(i==0?70.:210.))*(.10+1.5*m)*sv*(.85+.15*sin(uT*(1.+r*3.)+r*700.));}}
  float mw=nz(d.xy*.55+d.z*.4),ml=dot(d,normalize(vec3(.50,.62,-.60)));c+=vec3(.012,.016,.028)*exp(-ml*ml*22.)*mw*mw*3.*sv;}
 oC=fin(c,1.);}`;

// ---- 雲。1つずつの板。iA=[x,y,z,大きさ] iB=[絵の番号, 回し, たね, うすさ]
export const VC = PRE + MV + `in vec3 position;in vec4 iA,iB;uniform vec3 uCam,uRx,uRy;uniform float uCa,uT;out vec2 vU;out vec4 vC;void main(){vec3 c=iA.xyz;float ds=distance(c,uCam),s=iA.w,a=uCa*iB.w*smoothstep(.30*s,1.15*s,ds)*smoothstep(26.*s,9.*s,ds),r=iB.y,cs=cos(r),sn=sin(r);vec2 q=position.xy;vU=(vec2(mod(iB.x,2.),floor(iB.x/2.))+q*.49+.5)*.5;q=mat2(cs,sn,-sn,cs)*q;vec3 X=normalize(uRx),Y=normalize(uRy);vec3 p=c+(X*q.x+Y*q.y*.74)*s;vC=vec4(a,iB.z,cs,sn);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);if(a<.004)gl_Position=vec4(0.,0.,-9.,1.);}`;
export const FC = PRE + `uniform sampler2D uCl;uniform vec3 uCw,uCd;in vec2 vU;in vec4 vC;${F}` + TONE + `void main(){vec4 t=texture(uCl,vU);float a=t.a*vC.x;if(a<.003)discard;vec3 c=mix(vec3(.026,.036,.064),vec3(.20,.27,.40),t.r)+vec3(.22,.28,.38)*t.g*.8+uCw*(1.-t.r)*t.b;c*=uCd;oC=vec4(uOut<.5?c*a:tone(c)*a,a);}`;
// 雲の絵を焼く（2×2 の4種）。r 月の光のあたり g ふちの明るさ b 下からの街の光 a こさ
export const CB = PRE + `in vec2 vV;${F}` + H + `float v3(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
#define K(a,b,c) h2(i.xy+vec2(a,b)+(i.z+c)*vec2(37.,17.))
return mix(mix(mix(K(0.,0.,0.),K(1.,0.,0.),f.x),mix(K(0.,1.,0.),K(1.,1.,0.),f.x),f.y),mix(mix(K(0.,0.,1.),K(1.,0.,1.),f.x),mix(K(0.,1.,1.),K(1.,1.,1.),f.x),f.y),f.z);}
float fb(vec3 p){return v3(p)*.5+v3(p*2.1)*.26+v3(p*4.3)*.14+v3(p*8.7)*.08+v3(p*17.)*.04;}
float dn(vec3 p,float s){float r=length(p*vec3(1.,1.25,1.15));return clamp((fb(p*2.3+s*11.)*1.75-r*1.35-.12)*3.2,0.,1.)*smoothstep(1.,.72,r);}
void main(){vec2 c=floor(vV*2.),q=fract(vV*2.)*2.-1.;float s=c.x+c.y*2.+1.,T=1.,lt=0.,rm=0.,bl=0.;q*=1.06;vec3 L=normalize(vec3(-.45,.80,.42));for(int i=0;i<18;i++){vec3 p=vec3(q,1.-float(i)/9.+.05);float d=dn(p,s);if(d>.01){float sh=0.;for(int j=1;j<4;j++)sh+=dn(p+L*float(j)*.15,s);float l=exp(-sh*1.15),a=1.-exp(-d*.62);lt+=T*a*l;rm+=T*a*l*pow(T,1.5);bl+=T*a*smoothstep(.3,-.7,p.y);T*=1.-a;}}float A=1.-T;oC=vec4(lt/max(A,.02),rm*A,bl/max(A,.02),A*smoothstep(1.02,.80,max(abs(q.x),abs(q.y))));}`;

// ---- 下絵を焼く：道と屋根（iA,iB は家と同じ。uMd 0 道 1 屋根）→ 灯りの点 → 1枚に
export const VB = PRE + `in vec3 position;in vec4 iA,iB;uniform float uMd,uHf;out vec2 vq;flat out vec4 vS;void main(){vec2 p;vq=position.xy;if(uMd<.5){vec2 a=iA.xy,b=iA.zw,d=b-a;float L=max(length(d),.01);d/=L;p=(a+b)*.5+d*position.x*(L*.5+iB.x*.3)+vec2(-d.y,d.x)*position.y*iB.x*.5;vS=vec4(iB.y,-1.,0.,0.);}else{float c=cos(iA.z),s=sin(iA.z),k=iA.w;vec2 e=position.xy*.5*(k>8.5?vec2(iB.x):iB.xy*1.04);p=iA.xy+vec2(e.x*c+e.y*s,-e.x*s+e.y*c);vS=vec4(iB.w,k,iA.z,iB.z);}gl_Position=vec4(p/uHf,0.,1.);}`;
export const FB = PRE + `in vec2 vq;flat in vec4 vS;${F}void main(){float k=vS.y;if(k<-.5){oC=vec4(vec3(mix(.20,.26,vS.x)),1.);return;}float s=fract(vS.x*7.31);if(k>8.5){float r=length(vq);if(r>1.)discard;oC=vec4(vec3(.055+.03*(1.-r)),1.);return;}float g=k<1.5?(s<.42?.13:s<.76?.15:.12):.22+.10*s;if(k<1.5)g*=vq.y*cos(vS.z)>0.?.86:1.16;oC=vec4(vec3(g),1.);}`;
export const VP = PRE + `in vec3 position;in vec4 aK;uniform float uHf,uSz,uPw;uniform vec2 uGr;out vec3 vC;void main(){float k=aK.x*255.,z=aK.z*2.55;vC=(k<.5?vec3(1.,.58,.25):k<1.5?vec3(1.,.80,.54):k<2.5?vec3(.78,.90,1.):vec3(0.))*z*uPw;gl_Position=vec4(position.xz/uHf,0.,1.);gl_PointSize=uSz*(.6+.5*z);}`;
export const FP = PRE + `in vec3 vC;${F}void main(){float d=length(gl_PointCoord-.5)*2.,a=max(0.,1.-d);a=a*a*(.35+1.8*a*a);oC=vec4(vC*a,1.);}`;
export const FQ = PRE + `uniform sampler2D tA,tB;in vec2 vV;${F}void main(){vec4 a=texture(tA,vV),l=texture(tB,vV);vec3 c=l.rgb*(.25+a.r*3.2);oC=vec4(sqrt(clamp(c/4.,0.,1.)),a.r);}`;
