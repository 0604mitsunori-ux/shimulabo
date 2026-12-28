// 帳場の3D：材質（2026-12-27 担当K）
//  物……先に焼いた光（4つの組）＋まわりの景色の映りこみ  台……けやきの一枚板。鍵の灯りが映る  壁……鍵の板。鍵の影と、アクリルを通った光のすじ
//  鍵……60本でも描くのは2回  アクリル……箱の中で光がはね返る道すじを、1点ずつたどる  宿帳……筆の字と、めくれる紙  窓の外……四季
import { THREE, LIT, u, V2, V3, V4 } from './choba3d-core.js';
// 光の絵（1枚）の中の、台と壁の場所：x0, z0(y0), 幅, 奥ゆき(高さ)
export const LMC = { x: -15, z: -4.4, w: 30, d: 9.6, n: 128 }, LMW = { x: -15, y: -3.4, w: 30, h: 15, n: 224 }, ZB = -9;
const f = v => Number.isInteger(v) ? v + '.' : String(v);
const HD = `in vec3 position;in vec4 aN,aC,aM,aI;in vec2 uv;uniform mat4 viewMatrix,projectionMatrix;
#define AI (aI*255.)
vec2 r2(vec2 p,float a){float c=cos(a),s=sin(a);return vec2(c*p.x-s*p.y,s*p.x+c*p.y);}
`;
// 台と壁の光を読む
const LM = `uniform sampler2D uVL;uniform vec4 uLr; // uLr: 台の行の始まり, 壁の行の始まり, 全部の行
float ux(float x){float a=abs(x);return .5+sign(x)*(min(a,13.)*.0330769+max(a-13.,0.)*.00538462);}
vec4 lC(vec2 p){vec2 q=(p-vec2(${f(LMC.x)},${f(LMC.z)}))/vec2(${f(LMC.w)},${f(LMC.d)});return texture(uVL,vec2(clamp(ux(p.x),.001,.999),(uLr.x+clamp(q.y*${f(LMC.n)},.5,${LMC.n}.-.5))/uLr.z));}
vec4 lW(vec2 p){vec2 q=(p-vec2(${f(LMW.x)},${f(LMW.y)}))/vec2(${f(LMW.w)},${f(LMW.h)});return texture(uVL,vec2(clamp(ux(p.x),.001,.999),(uLr.y+clamp(q.y*${f(LMW.n)},.5,${LMW.n}.-.5))/uLr.z));}
`;
const TX = `
#ifdef LITE
#define TA(q,l) texture(uT,vec3(q,l))
#define TN(q,l) texture(uNr,vec3(q,l))
#else
#define TA(q,l) texture(uT,vec3(q,l))
#define TN(q,l) texture(uNr,vec3(q,l))
#endif
uniform vec4 uCh[9]; // 通り道の色（0＝鍵のまま、7＝休み、8＝くすんだ灰）
`;
/* ── 物 ── */
const V_OBJ = HD + `uniform sampler2D uVL;uniform vec4 uMv[8];uniform vec3 uPv[8];uniform float uSea;out vec3 vP,vN;out vec2 vU;out vec4 vC,vM,vL;out vec4 vI;out float vB,vA;
void main(){vec3 p=position,n=aN.xyz;int k=int(AI.x+.5);vA=0.;vI=AI;vU=uv;vC=aC;vM=aM;vB=aN.w;vL=texelFetch(uVL,ivec2(gl_VertexID&511,gl_VertexID>>9),0);
 if(k>=10&&k<14&&abs(uSea+10.-AI.x)>.5){gl_Position=vec4(3.,3.,3.,1.);return;}
 if(k>0&&k<8){vec4 m=uMv[k];vec3 o=uPv[k];p-=o;p.xy=r2(p.xy,m.w);n.xy=r2(n.xy,m.w);p+=o+m.xyz;vA=step(1e-4,abs(m.x)+abs(m.y)+abs(m.z)+abs(m.w));if(m.y>90.){gl_Position=vec4(3.,3.,3.,1.);return;}}
 vP=p;vN=n;gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.));}`;
const F_OBJ = LIT + TX + `in vec3 vP,vN;in vec2 vU;in vec4 vC,vM,vL;in vec4 vI;in float vB,vA;uniform sampler2D uDk,uCa;uniform vec4 uScr;
void main(){vec3 N=normalize(vN),V=uCam-vP;V/=length(V);float ly=floor(vC.a*255.+.5),e=floor(vI.y+.5),x=floor(vI.z+.5);vec4 t=x>.5&&x<3.5?vec4(1.):TA(vU,ly),n=x>.5&&x<3.5?vec4(.5,.5,.5,1.):TN(vU,ly);vec3 al=lin(vC.rgb)*lin(t.rgb*t.rgb);float ro=clamp(n.z*vM.r*2.,.03,1.),me=vM.g,co=vM.b;
 if(x>.5&&x<1.5){vec4 k=texture(uDk,vU);if(k.a<.5)discard;al=lin(k.rgb);}else if(x>1.5&&x<2.5){al=lin(texture(uCa,vU).rgb);}
 vec3 T=N;
#ifndef LITE
 if(x<.5||x>3.5)T=nmp(N,vP,vU,(n.xy*2.-1.)*vB*2.);
#endif
 vec4 L=vL;float ao=sat(L.r*1.15),nv=abs(dot(T,V))+1e-3;ao*=mix(1.,n.w,vB);vec3 E=grp(L)*mix(1.,n.w,vB*.6);
 vec3 D=al*(1.-me)*E;D+=al*grp(envR(-V,1.)*vM.a)*.25;                                            // うすい花びら・紙は、うしろの光がすける
 vec3 f0=mix(vec3(.04),al,me),R=reflect(-V,T),S=grp(envR(R,ro))*spe(f0,ro,nv)*spo(ao,nv,ro);
#ifndef LITE
 if(co>.01){float c1=abs(dot(N,V))+1e-3;vec3 F=spe(vec3(.04),.06,c1);S=S*(1.-F*co)+grp(envR(reflect(-V,normalize(mix(N,T,.25))),.06))*F*co*spo(ao,c1,.06);D*=1.-F*co;}
#endif
 vec3 c=D+S;
 if(e>200.5&&e<201.5){float h=vU.y;vec3 p=lin(t.rgb*t.rgb);vec2 gq=vec2((vU.x-.5)*1.25,(h-.40)*1.05);float g=exp(-dot(gq,gq)*5.5);c=p*uG[1]*mix(vec3(.34,.25,.17),vec3(1.70,1.66,1.60),g)+D*.3;} // 行灯の紙
 else if(e>201.5&&e<202.5)c=uG[2]*(uRQ.w>.5?.7:2.6)*vec3(1.,.97,.92);                                            // 鍵の板の、細長い灯り
 else if(e>202.5&&e<203.5){vec4 k=texture(uCa,vU);c=lin(k.rgb)*uScr.x+S;}                          // 予約の画面
 oC=fin(c,vA);}`;
/* ── 影（鍵の板の前の物だけ） ── */
const KV = `in vec4 iP,iA,iB;uniform float uKz; // iP: x, y, 大きさ, 番号  iA: 種類, 鍵がある, 札がある, 灰色  iB: ゆれ(左右), ゆれ(前後), 札のゆれ, 名札の大きさ
vec3 kP(vec3 p,float k,inout vec3 n,out float fd){fd=1.;if(k<.5){p*=iB.w/iP.z;p.y+=.0;}else{bool ky=k<1.5;fd=ky?iA.y:iA.z;float o=1.-fd,a=ky?iB.x:iB.z,b=iB.y*(ky?1.:.6);p.yz=r2(p.yz,b);n.yz=r2(n.yz,b);p.xy=r2(p.xy,a);n.xy=r2(n.xy,a);p.y+=o*o*.55;p.z+=o*.75;}return vec3(iP.xy,uKz)+p*iP.z;}
`;
const V_SHK = HD + KV + `out float vF;void main(){vec3 n=vec3(0.);float fd;vec3 p=kP(position,AI.x,n,fd);vF=fd;gl_Position=fd<.02?vec4(3.,3.,3.,1.):projectionMatrix*(viewMatrix*vec4(p,1.));}`;
const F_SHK = `in float vF;out vec4 o;void main(){if(vF<.5)discard;o=vec4(1.);}`;
/* ── 鍵の金物・名札・売れた札 ── */
const V_KEY = HD + KV + `out vec3 vP,vN,vQ;out vec2 vU;out vec4 vC,vM;out vec4 vI,vK;out float vB,vF;
void main(){vec3 n=aN.xyz;float fd;vec3 p=kP(position,AI.x,n,fd);vF=fd;vP=p;vN=n;vQ=position;vU=uv;vC=aC;vM=aM;vB=aN.w;vI=vec4(AI.xyz,iP.w);vK=iA;gl_Position=fd<.02?vec4(3.,3.,3.,1.):projectionMatrix*(viewMatrix*vec4(p,1.));}`;
const F_KEY = LIT + LM + TX + `in vec3 vP,vN,vQ;in vec2 vU;in vec4 vC,vM;in vec4 vI,vK;in float vB,vF;uniform sampler2D uNm;uniform vec4 uAc;
void main(){if(vF<.98&&ign(gl_FragCoord.xy+5.588*mod(uFr,64.))>vF)discard;vec3 N=normalize(vN),V=normalize(uCam-vP);float ly=floor(vC.a*255.+.5),pt=vI.x,id=floor(vI.w+.5);vec2 q=vU+vec2(h1(id+3.),h1(id+7.))*3.;vec4 t=TA(q,ly),n=TN(q,ly);vec3 al=lin(vC.rgb)*lin(t.rgb*t.rgb);float ro=clamp(n.z*vM.r*2.,.04,1.),me=vM.g,mv=vF<.98?1.:0.;
 vec3 T=N;
#ifndef LITE
 T=nmp(N,vP,vU,(n.xy*2.-1.)*vB*2.);
#endif
 if(pt<.5&&me<.5){al*=.88+.24*h1(id+1.);if(N.z>.7){float nw=uAc.z>30.?.285:.215;vec2 g=(vQ.xy-vec2(0.,.45))/vec2(nw)*.5+.5;if(all(greaterThan(g,vec2(0.)))&&all(lessThan(g,vec2(1.)))){vec2 c=vec2(mod(id,10.),floor(id/10.));float a=texture(uNm,(c+vec2(g.x,1.-g.y))*102./1024.).a;al=mix(al,vec3(.012,.009,.008),a*.94);}}}   // 部屋の名（墨）
 if(pt>1.5&&me<.5){int k=int(vK.x+.5);vec3 pc=uCh[k].rgb;float wr=smoothstep(.40,.64,t.r)*.5+smoothstep(.2,.9,max(abs(vQ.x)/.31,abs(vQ.y+1.)/.70))*.25*t.g;if(k==7)pc*=1.7;if(k==6)pc*=vec3(.80,.73,.60);al=mix(pc*(.42+.36*t.g),pc*.22+al*.16,sat(wr-.30)*.8);ro=.55;
  if(abs(N.z)>.7){vec2 g=vec2(vQ.x*sign(N.z),vQ.y+1.02)/vec2(.30,.30)*.5+.5;if(all(greaterThan(g,vec2(0.)))&&all(lessThan(g,vec2(1.)))){float a=texture(uNm,vec2((float(k-1)+g.x)*128.,672.+(1.-g.y)*128.)/1024.).a;al=mix(al,k==6?vec3(.02,.014,.012):vec3(.86,.80,.68),a*.92);}}}
 vec4 lb=lW(vP.xy);vec4 e=envR(T,1.),e0=envR(vec3(0.,0.,1.),1.);vec4 L=lb*mix(vec4(1.),clamp(e/(e0+.02),0.,2.4),.85);float sh=shadow(vP,N);L.b*=mix(.34,1.,sh);
 if(pt>1.5&&me<.5){vec3 lt=grp(L);lt/=max(lum(lt),.001);al*=mix(vec3(1.),1./max(lt,vec3(.25)),.82);}   // 札の色は、灯りの赤みにひっぱられないように
 float nv=abs(dot(T,V))+1e-3;vec3 f0=mix(vec3(.04),al,me),R=reflect(-V,T);vec3 S=grp(envR(R,ro)*vec4(1.,1.,mix(.5,1.,sh),1.))*spe(f0,ro,nv)*(.35+.65*sat(lb.r*1.2));vec3 c=al*(1.-me)*grp(L)*n.w+S;
 oC=fin(c,mv);}`;
/* ── アクリルの棒 ── */
export const BAR = { w: .50, h: 1.46, d: .27, y: -1.20, z: .29 };
const V_ACR = HD + KV + `uniform vec3 uCam;out vec3 vP,vN,vQ,vD,vX,vY,vZ;out vec4 vI;out float vF;
void main(){vec3 n=aN.xyz;float fd;vec3 p=kP(position,1.,n,fd);vF=fd;vP=p;vN=aN.xyz;vQ=position-vec3(0.,${f(BAR.y)},${f(BAR.z)});vec3 x=vec3(1.,0.,0.),y=vec3(0.,1.,0.),z=vec3(0.,0.,1.);float g;x.yz=r2(x.yz,iB.y);x.xy=r2(x.xy,iB.x);y.yz=r2(y.yz,iB.y);y.xy=r2(y.xy,iB.x);z.yz=r2(z.yz,iB.y);z.xy=r2(z.xy,iB.x);vX=x;vY=y;vZ=z;vec3 d=p-uCam;vD=vec3(dot(d,x),dot(d,y),dot(d,z));vI=vec4(iP.w,iA.w,iP.z,iA.y);gl_Position=fd<.02?vec4(3.,3.,3.,1.):projectionMatrix*(viewMatrix*vec4(p,1.));}`;
const F_ACR = LIT + LM + TX + `in vec3 vP,vN,vQ,vD,vX,vY,vZ;in vec4 vI;in float vF;uniform sampler2D uNm;uniform vec4 uAc; // uAc: 光りかた, 字の明るさ, 部屋の数(字の大きさ), 灰色の時の明るさ
const vec3 H=vec3(${f(BAR.w / 2)},${f(BAR.h / 2)},${f(BAR.d / 2)});const float IOR=1.49;
float fr(float c,float e){float g=e*e-1.+c*c;if(g<=0.)return 1.;g=sqrt(g);float a=(g-c)/(g+c),b=(c*(g+c)-1.)/(c*(g-c)+1.);return .5*a*a*(1.+b*b);}
vec3 W(vec3 d){return vX*d.x+vY*d.y+vZ*d.z;}
float txt(vec2 p){float w=uAc.z>30.?.235:.19,cy=uAc.z>30.?.42:.40;vec2 g=(p-vec2(0.,cy))/vec2(w)*.5+.5;if(any(lessThan(g,vec2(0.)))||any(greaterThan(g,vec2(1.))))return 0.;float id=floor(vI.x+.5);vec2 c=vec2(mod(id,10.),floor(id/10.));return texture(uNm,(c+vec2(g.x,1.-g.y))*102./1024.).a;}
// 箱から出た光が見る物：うしろの板か、部屋の景色
vec3 seen(vec3 q,vec3 d,float r){vec3 w=W(d),z=vec3(0.);
 if(w.z<-.06){vec3 P=vP+W(q-vQ)*vI.z;float t=(${f(ZB)}-P.z)/w.z;vec3 h=P+w*t;vec2 s=h.xy;float pl=floor(s.x/1.15);vec3 a=lin(pow(TA(vec2(s.x*.42+h1(pl)*7.,s.y*.20+h1(pl+9.)*5.),1.).rgb,vec3(2.)));vec4 L=lW(s);z=a*grp(L)*1.15+grp(envR(w,.55)*vec4(0.,0.,.030,0.));}
 else z=grp(envR(w,r)*vec4(1.,.8,1.,1.));return z;}
void main(){if(vF<.98&&ign(gl_FragCoord.xy+5.588*mod(uFr,64.))>vF)discard;vec3 N=normalize(vN),rd=normalize(vD);vec2 su=(abs(N.z)>.5?vQ.xy:abs(N.x)>.5?vQ.zy:vQ.xz)*.62+h1(floor(vI.x+.5))*vec2(3.1,5.7);vec4 sn=TN(su,10.);float sc=TA(su,10.).a;vec3 n=N;
#ifndef LITE
 n=normalize(N+(vec3(sn.x,sn.y,0.)*2.-vec3(1.,1.,0.))*.05);
#endif
 float ci=max(dot(-rd,n),.02),F=fr(ci,IOR);vec3 c=grp(envR(W(reflect(rd,n)),.05+sc*.25))*F;vec3 tr=vec3(1.),r=refract(rd,n,1./IOR),p=clamp(vQ,-H*.999,H*.999),ac=vec3(0.);
#ifdef LITE
 const int NB=2;
#else
 int NB=uRQ.w>.5?2:5;
#endif
 for(int i=0;i<NB;i++){vec3 s=vec3(r.x<0.?-1.:1.,r.y<0.?-1.:1.,r.z<0.?-1.:1.),t3=(s*H-p)/(r+s*1e-5);float t=min(t3.x,min(t3.y,t3.z));vec3 q=p+r*t,fn=t==t3.x?vec3(s.x,0.,0.):t==t3.y?vec3(0.,s.y,0.):vec3(0.,0.,s.z);tr*=exp(-vec3(.42,.070,.115)*t);
  if(fn.z<-.5){float a=txt(q.xy);vec4 L=lW(vP.xy);ac+=tr*a*(grp(L)*.62+uG[2]*.10)*uAc.y;tr*=1.-a*.93;}                                    // 裏からほった字（白い絵の具）
  vec3 e=abs(q)/H;float bv=max(min(max(e.x,e.y),max(e.y,e.z)),min(e.x,e.z));float bz=smoothstep(.90,.985,(e.x+e.y+e.z-min(e.x,min(e.y,e.z)))*.5);vec3 bn=normalize(fn+s*bz*.9*(vec3(1.)-abs(fn)));  // 角を落とした所で、光が曲がる
  float co=max(dot(r,bn),0.),f1=fr(co,1./IOR);vec3 o=refract(r,-bn,IOR);if(dot(o,o)>.1)ac+=tr*(1.-f1)*seen(q,o,.08);tr*=dot(o,o)>.1?f1:1.;r=reflect(r,bn);p=clamp(q-fn*1e-3,-H*.999,H*.999);if(max(tr.r,max(tr.g,tr.b))<.02)break;}
 ac+=tr*(uG[2]*.05+uG[0]*.05)*vec3(.7,1.,.95);ac+=sc*sc*(uG[2]*.16+uG[1]*.05);
 // 上から入った灯りが、棒の中を通って、角から出てくる
 vec3 ed=abs(vQ)/H;float eg=smoothstep(.72,1.,max(min(ed.x,ed.y),max(min(ed.x,ed.z),min(ed.y,ed.z))));float tp=smoothstep(-1.1,1.,vQ.y/H.y);float hb=exp(-pow((vQ.y/H.y+.86)*5.,2.))*.35;vec3 gl=(uG[2]*vec3(.66,1.04,1.20)+vec3(.05,.10,.11))*(eg*(.34+1.30*tp+hb)+.030+.075*tp)*uAc.x;
 c+=ac*(1.-F)+gl;float g=vI.y;vec3 gc=vec3(dot(c,vec3(.3,.55,.15)));c=mix(c,(min(gc,vec3(.5))*.34+uG[0]*.02)*vec3(.92,.95,1.),g*.93);
 oC=fin(c,vF<.98?1.:0.);}`;
/* ── 台（けやき） ── */
const V_FLAT = HD + `out vec3 vP,vN;out vec2 vU;out vec4 vI;void main(){vP=position;vN=aN.xyz;vU=uv;vI=AI;gl_Position=projectionMatrix*(viewMatrix*vec4(position,1.));}`;
const F_DAI = LIT + LM + TX + `in vec3 vP,vN;in vec2 vU;uniform sampler2D uKa,uKn;uniform vec4 uRi[3]; // uRi: 輪の光（呼び鈴・電話） x,z,半径,強さ
void main(){vec3 N=vec3(0.,1.,0.),V=normalize(uCam-vP);vec2 q=(vP.xz-vec2(-13.,-4.2))/vec2(26.,9.);q.x=1.-abs(1.-abs(q.x));vec4 t=texture(uKa,q),n=texture(uKn,q);vec4 k1=TA(vP.xz*vec2(.23,.62)+.3,11.),k2=TA(vP.xz*vec2(.61,1.9)+.7,2.);vec3 al=lin(t.rgb*t.rgb)*(.55+3.4*k1.g*k1.g*k1.g)*(.35+.95*k2.g*k2.g);vec2 b=(n.xy*2.-1.);vec3 T=normalize(vec3(b.x*.55,1.,-b.y*.55));vec4 L=lC(vP.xz);float ch=t.a-.5;al*=1.+ch*(.75*V.x*2.+.42);   // 杢：見る向きで、しま模様の明るさが変わる
 float nv=max(dot(T,V),.02),ro=.07+n.z*.34;vec3 F=spe(vec3(.043),ro,nv);vec4 h=uRM*vec4(vP,1.);vec2 s=h.xy/h.w;float lv=log2(1.+ro*ro*uPx.y*.30);vec2 of=vec2(b.x,b.y*1.6)*.010+(vec2(ign(gl_FragCoord.xy),ign(gl_FragCoord.yx+31.))-.5)*.0;vec3 r;
#ifdef LITE
 r=grp(envR(reflect(-V,N),.25))*.6;
#else
 r=textureLod(uRef,s+of,lv).rgb;vec2 px=1./vec2(textureSize(uRef,0))*exp2(lv);r=(r*2.+textureLod(uRef,s+of+vec2(0.,px.y*1.3),lv+.6).rgb+textureLod(uRef,s+of-vec2(0.,px.y*1.3),lv+.6).rgb)*.25;
#endif
 vec3 c=al*grp(L)*mix(.75,1.,n.w)+r*F*uRQ.x*(.55+.45*sat(L.r*1.3));for(int i=0;i<3;i++){vec4 k=uRi[i];if(k.w>0.){float d=length(vP.xz-k.xy);c+=k.w*exp(-pow((d-k.z)*5.,2.))*(uG[1]*.35+uG[2]*.12)*(al*3.+.05);}}
 oC=fin(c,0.);}`;
/* ── 壁と鍵の板 ── */
const F_WALL = LIT + LM + TX + `in vec3 vP,vN;in vec2 vU;in vec4 vI;uniform vec4 uBd,uCg,uCn,uSt[15];uniform float uCo;
void main(){vec3 V=normalize(uCam-vP),N=normalize(vN);vec2 p=vP.xy;vec3 al;vec4 t,n;float ro,ao=1.,k=vI.x;vec2 uvv;
 if(k>.5&&k<1.5){float w=1.15,i=floor(p.x/w),f0=fract(p.x/w)*w;uvv=vec2(p.x*.42+h1(i)*7.,p.y*.20+h1(i+9.)*5.);t=TA(uvv,1.);n=TN(uvv,1.);float d=min(f0,w-f0);al=lin(t.rgb*t.rgb)*(.66+.42*h1(i+4.));ao=smoothstep(-.012,.055,d);N=normalize(vec3((f0<w*.5?-1.:1.)*smoothstep(.06,.0,d)*.8,0.,1.));ro=n.z;}
 else if(k>1.5){uvv=p.yx*.25;t=TA(uvv,11.);n=TN(uvv,11.);float i=floor(p.x/2.3),f0=fract(p.x/2.3)*2.3,d=min(f0,2.3-f0);al=lin(t.rgb*t.rgb)*(.8+.4*h1(i));ao=smoothstep(-.01,.05,d);ro=n.z;}
 else{uvv=p*.24;t=TA(uvv,3.);n=TN(uvv,3.);al=lin(t.rgb*t.rgb);ro=.9;}
#ifndef LITE
 vec3 T=normalize(vec3(N.xy+(n.xy*2.-1.)*vec2(1.,1.)*.55,N.z));
#else
 vec3 T=N;
#endif
 vec4 L=lW(p);float sh=shadow(vP,vec3(0.,0.,1.));
 if(k>.5&&k<1.5){ // アクリルを通った灯り：うすい影の中に、明るいすじ
  vec2 g=vec2((p.x-uCg.x)/uCg.z+.5,(uCg.y-p.y)/uCg.w+.12);float lo=floor(g.y)>uCn.y-1.5?uCo:0.;g.x-=lo;vec2 ci=floor(g);if(ci.x>=0.&&ci.x<uCn.x&&ci.y>=0.&&ci.y<uCn.y){int id=int(ci.y*uCn.x+ci.x+.5);if(float(id)<uCn.z){float s=uSt[id>>2][id&3];vec2 q=(p-vec2(uCg.x+(ci.x+lo)*uCg.z,uCg.y-ci.y*uCg.w))/uCn.w-vec2(0.,-1.56);vec2 a=abs(q)-vec2(.25,.70);float o=max(a.x,a.y),m=smoothstep(.06,-.04,o);float wv=n2(q*vec2(7.,2.2)+float(id)*3.1);float cs=exp(-pow((abs(q.x)-.17)*13.,2.))*.85+exp(-pow((q.x+.02+wv*.10-.05)*15.,2.))*.7*wv+exp(-pow((q.y+.66)*9.,2.))*1.5*smoothstep(.30,.0,abs(q.x));sh*=mix(1.,.52+cs*1.25,m*s);L.b+=s*.15*exp(-dot(q*vec2(1.25,1.),q)*1.5);}}}
 L.b*=sh;L.rga*=mix(.72,1.,sh);vec4 e=envR(T,1.),e0=envR(vec3(0.,0.,1.),1.);L*=mix(vec4(1.),clamp(e/(e0+.02),0.,2.),.8);
 float nv=max(dot(T,V),.03);vec3 c=al*grp(L)*ao*n.w+grp(envR(reflect(-V,T),max(ro,.35)))*spe(vec3(.04),ro,nv)*ao*(k<.5?.25:.75)*sat(lum(vec3(L.r*1.3)));
 oC=fin(c,0.);}`;
/* ── 宿帳の紙 ── */
const V_PAGE = HD + `uniform sampler2D uVL;uniform float uTu;uniform vec4 uLr;out vec3 vP,vN;out vec2 vU;out float vW;out float vA;out vec4 vL;uniform vec4 uBk; // uBk: まん中x, z, 半分の幅, 紙の高さ
void main(){vec3 p=position,n=aN.xyz;vW=AI.x;vA=0.;if(AI.x>1.5){float s=-(p.x-uBk.x)/uBk.z,a=uTu*3.14159,cv=sin(a)*(.55-.35*uTu),h=0.,x=0.;/* めくれる紙：とじ目から先へ、少しずつ曲げて進む */float th=a+cv*.9,ds=s*uBk.z/14.;for(int i=0;i<14;i++){float k=(float(i)+.5)/14.*s;float t=th-cv*2.1*k;x-=cos(t)*ds;h+=sin(t)*ds;}float tn=th-cv*2.1*s;p.x=uBk.x+x;p.y=uBk.w+.035+max(h,0.)+(p.y-uBk.w)*0.;n=vec3(sin(tn),cos(tn),0.)*(AI.x>2.5?-1.:1.);p+=n*.002;vA=uTu>.001&&uTu<.999?1.:0.;if(uTu<.001||uTu>.999){gl_Position=vec4(3.,3.,3.,1.);return;}}
 vP=p;vN=n;vU=uv;vL=texelFetch(uVL,ivec2(gl_VertexID&511,(gl_VertexID>>9)+int(uLr.w+.5)),0);gl_Position=projectionMatrix*(viewMatrix*vec4(p,1.));}`;
const F_PAGE = LIT + LM + TX + `in vec3 vP,vN;in vec2 vU;in float vW;in float vA;in vec4 vL;uniform sampler2D uPa,uPb;uniform vec4 uWr,uLn[12],uCx;uniform float uTu; // uWr: 今の見開きの書けた行, つぎの見開きの書けた行, 消した行, 消し線の長さ  uLn: 行ごとの通り道（今24・つぎ24）
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP);bool nx=vW>2.5||(vW<.5&&uTu>.001)?true:false;if(vW>.5&&vW<1.5)nx=false;vec4 k=nx?texture(uPb,vU):texture(uPa,vU);vec4 w=TA(vU*vec2(2.2,1.5),4.);vec3 al=lin(vec3(.955,.915,.83))*(.80+.28*lin(w.rgb*w.rgb));
 float X=vU.x*1024.,hf=X>512.?0.:16.,dx=(1024.-126.)/24.,i=floor((1024.-92.+8.-hf-X)/dx),done=nx?uWr.y:uWr.x;float on=i<0.?1.:sat((done-i)*1.0*6.-vU.y*5.);bool hd=X>1024.-84.;if(!hd)k.rg*=mix(k.r>.0&&k.r<.16?1.:on,1.,k.r<.14?1.:0.);
 al=mix(al,vec3(.014,.012,.013),sat(k.r*1.15-.04)*.93);if(i>=0.&&i<24.){int id=int(i+.5)+(nx?24:0);int c=int(uLn[id>>2][id&3]+.5);al=mix(al,c==6?vec3(.36,.27,.14):uCh[c].rgb*1.1,sat(k.g*1.2)*on);if(!nx&&abs(i-uWr.z)<.1){float cx=1024.-92.+8.-hf-(i+.5)*dx;float r=length(vec2(1.));al=mix(al,lin(vec3(.80,.14,.09)),smoothstep(3.4,1.8,abs(X-cx+sin(vU.y*21.)*1.4))*step(vU.y,uWr.w*.86+.05)*step(.06,vU.y)*.92);}}
 vec4 L=vL;L*=vW>1.5?mix(.62,1.,sat(N.y*.5+.5)):1.;float sh=vW<1.5&&uTu>.001?1.-.45*exp(-abs(vP.x-uCx.x+uCx.y)*1.4)*uCx.z:1.;vec3 c=al*grp(L)*sh+al*grp(envR(-N,1.))*.10*(vW>1.5?1.:0.)+grp(envR(reflect(-V,N),.7))*spe(vec3(.04),.7,max(dot(N,V),.03))*.6;
 oC=fin(c,vA);}`;
/* ── 窓の外（四季）。とても遠いので、ぼけて見える ── */
const F_OUT = LIT + `in vec3 vP;in vec2 vU;uniform vec4 uSk[4],uWx;uniform float uSea; // uSk: 空の上, 空の下, 葉, 地面  uWx: 夜の深さ, 雪, 雨, 庭の灯り
void main(){vec2 p=vU*vec2(38.,36.);float y=vU.y;vec3 c=mix(uSk[1].rgb,uSk[0].rgb,smoothstep(.40,.95,y));float t=uTm*.12;
 float m1=.44+.10*n2(vec2(p.x*.10+3.,1.))+.03*n2(vec2(p.x*.5,2.));c=mix(c,mix(uSk[1].rgb,uSk[2].rgb*.35,.55),smoothstep(.012,-.012,y-m1));float m2=.35+.08*n2(vec2(p.x*.16+9.,1.))+.05*n2(vec2(p.x*.9,4.));c=mix(c,mix(uSk[1].rgb*.5,uSk[2].rgb*.22,.7),smoothstep(.012,-.012,y-m2));
 c=mix(c,uSk[3].rgb*(.6+.5*n2(p*vec2(.6,1.6))),smoothstep(.02,-.02,y-.235-.02*n2(vec2(p.x*.3,7.))));
 // 木：枝と、葉のかたまり
 for(int i=0;i<4;i++){float k=float(i),x=7.+k*7.6+h1(k)*3.;float tr=exp(-pow((p.x-x-sin(p.y*.4+k)*.4)*2.3,2.))*step(p.y,20.)*step(8.,p.y);c=mix(c,vec3(.010,.008,.008)+uSk[3].rgb*.05,tr*.85);}
 float a=n2(p*.42+vec2(sin(t)*.10,3.))*.6+n2(p*1.05+9.)*.3+n2(p*2.6+vec2(t*.4,1.))*.2;float cl=smoothstep(.50,.66,a*(.75+.5*smoothstep(.30,.72,y))*smoothstep(1.05,.70,y)+.06);vec3 lf=uSk[2].rgb*(.45+.95*n2(p*2.1+4.))*(.7+.6*y);lf+=uWx.w*vec3(1.,.55,.22)*.5*uSk[2].rgb*exp(-pow((y-.42)*5.,2.))*3.;c=mix(c,lf,cl*uSk[2].a);
 // 石どうろうの灯り
 vec2 q=p-vec2(22.5,10.6);c+=uWx.w*vec3(1.,.56,.20)*(exp(-dot(q,q)*3.4)*2.6+exp(-dot(q,q)*.10)*.20);q=p-vec2(12.2,9.2);c+=uWx.w*vec3(1.,.52,.20)*(exp(-dot(q,q)*4.4)*1.6+exp(-dot(q,q)*.16)*.11);
 oC=fin(max(c,0.),0.);}`;
// 雪・花びら・もみじ・雨：窓の外と内のあいだで、ゆっくり落ちる
const V_FALL = `in vec3 position;in vec4 aR;uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uFl,uFx;uniform float uTm;out vec2 vQ;out float vO;out float vR; // uFl: 種類(0花びら 1もみじ 2雪 3雨), 数の割合, 大きさ, はやさ
void main(){float t=uTm*uFl.w*(.7+.6*aR.z)+aR.y*31.;vec3 c=vec3(-20.+aR.x*15.,11.-mod(t,13.),-12.-aR.z*14.);c.x+=sin(t*.9+aR.w*9.)*.8*(uFl.x<2.5?1.:0.);vec2 s=position.xy;float a=t*1.6+aR.w*20.;if(uFl.x<1.5){s=mat2(cos(a),-sin(a),sin(a),cos(a))*s;s.x*=.35+.65*abs(cos(t*2.1+aR.w*7.));}if(uFl.x>2.5)s*=vec2(.07,3.2);c.xy+=s*uFl.z*(.7+.6*aR.w);vQ=position.xy;vR=aR.w;vO=step(aR.x*.0+fract(aR.w*7.7),uFl.y);gl_Position=vO<.5?vec4(3.,3.,3.,1.):projectionMatrix*(viewMatrix*vec4(c,1.));}`;
const F_FALL = LIT + `in vec2 vQ;in float vO;in float vR;uniform vec4 uFl,uFc;void main(){
#ifndef LITE
 if(hid())discard;
#endif
 float r=length(vQ),a;if(uFl.x<.5){vec2 q=vQ*vec2(1.5,1.);a=smoothstep(1.,.7,length(q)+.18*smoothstep(.2,.0,abs(q.x))*step(0.,q.y));}else if(uFl.x<1.5){float g=atan(vQ.x,vQ.y);a=smoothstep(.06,-.04,r-(.42+.5*pow(abs(cos(g*2.5)),2.2)*(.6+.4*cos(g))));}else a=smoothstep(1.,.15,r);oC=vec4(fin(uFc.rgb*(.7+.6*vR),1.).rgb,a*uFc.a);}`;

/* 材質をまとめて作る。v＝View */
export function mats(v) {
  const U = v.U, T = THREE, ch = Array.from({ length: 9 }, () => V4()), arr = (n, f = V4) => Array.from({ length: n }, () => f()); const S = v.C = {
    uLr: u(V4(0, 0, 1, 0)), uCh: u(ch), uMv: u(arr(8)), uPv: u(arr(8, V3)), uSea: u(0), uDk: u(null), uCa: u(null), uScr: u(V4(1)), uKz: u(ZB), uNm: u(null), uAc: u(V4(1, 1, 15, 1)), uKa: u(null), uKn: u(null), uRi: u(arr(3)), uBd: u(V4(-6.9, .35, 6.9, 8.95)), uCg: u(V4()), uCn: u(V4(5, 3, 15, 1)), uCo: u(0), uSt: u(arr(15)), uTu: u(0), uBk: u(V4()), uPa: u(null), uPb: u(null), uWr: u(V4(24, 0, -1, 0)), uLn: u(arr(12)), uCx: u(V4()), uSk: u(arr(4)), uWx: u(V4()), uFl: u(V4()), uFx: u(V4()), uFc: u(V4(1, 1, 1, 1))
  }, A = { ...U, ...S }, M = {};
  M.obj = v.mat(V_OBJ, F_OBJ, A); M.key = v.mat(V_KEY, F_KEY, A); M.acr = v.mat(V_ACR, F_ACR, A); M.dai = v.mat(V_FLAT, F_DAI, A); M.wall = v.mat(V_FLAT, F_WALL, A); M.page = v.mat(V_PAGE, F_PAGE, A, { side: T.DoubleSide }); M.out = v.mat(V_FLAT, F_OUT, A, { side: T.DoubleSide }); M.shk = v.mat(V_SHK, F_SHK, A, { side: T.DoubleSide, blending: T.NoBlending }); M.fall = v.mat(V_FALL, F_FALL, A, { transparent: true, depthWrite: false, depthTest: !!v.lite, side: T.DoubleSide });
  void V2; return M;
}
