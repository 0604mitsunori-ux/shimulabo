// ロッカーの壁：光と材質。窓からの光（わくの形に切れる）・天井の線の灯り・とびらごとの小さな灯り・懐中電灯・映りこみ
import { THREE, COM, PRE, Core, un, V3, V4 } from './rokka3d-core.js';
import { K, S } from './rokka3d-set.js';
import { T, uvA } from './rokka3d-tex.js';
const f = n => { const s = String(+n.toFixed(5)); return /[.e]/.test(s) ? s : s + '.'; }, v4 = a => `vec4(${a.map(f).join(',')})`;
export const GH = [.50, .86, .80], LED = { reg: [.52, .92, .035], far: [1.0, .34, .03], ghost: [.30, .62, .95], free: [0, 0, 0] };

export const COMR = COM + `uniform highp sampler2DArray uTex,uNrm;uniform sampler2D uGl,uSg,uNz;uniform vec4 uWl,uGs,uWn,uWm,uBm,uBq;uniform vec3 uCe,uSp,uWc,uLed,uOp,uBs;
// 窓からの光：窓とわくの形に切りとる。uWn＝(窓のx, 下, 上, 横の桟) uWm＝(手前, 奥, たての桟, 天井)
float gobo(vec3 P){float t=(uWn.x-P.x)/min(uKey.x,-.05);if(t<0.)return 0.;vec2 q=P.yz+uKey.yz*t;float s=.012+.026*t,k=.03/(.03+s*.7);return smoothstep(uWn.y-s,uWn.y+s,q.x)*smoothstep(uWn.z+s,uWn.z-s,q.x)*smoothstep(uWm.x-s,uWm.x+s,q.y)*smoothstep(uWm.y+s,uWm.y-s,q.y)*(1.-k*smoothstep(.030+s,.0,abs(q.x-uWn.w)))*(1.-k*smoothstep(.030+s,.0,abs(q.y-uWm.z)));}
// 部屋の映りこみ：天井の線・向かいのガラスの灯り・窓
vec3 rm(vec3 P,vec3 R,float ro){float q=ro*ro*1.1+.010;vec3 c=mix(uE2,uE1,smoothstep(-.6,.5,R.y));
 if(R.y>.03){float t=(uWm.w-P.y)/R.y,w=.05+q*t,z=(P.z+R.z*t-1.7)/w;c+=uCe*exp(-z*z)*(.05/w)*8.*smoothstep(26.,6.,t);}
 if(R.z>.05){float t=(4.4-P.z)/R.z;vec2 Q=P.xy+R.xy*t;float w=.05+q*t*.8,d=abs(fract(Q.x/1.45+.31)-.5)*1.45/w,e=(Q.y-2.55)/w;c+=uOp*(.05/w)*(exp(-d*d)*smoothstep(.15,.5,Q.y)*smoothstep(2.7,2.3,Q.y)*GB+exp(-e*e)*.8);}
 if(R.x<-.03){float t=(uWn.x-P.x)/R.x,w=.03+q*t;vec2 Q=P.yz+R.yz*t;c+=uWc*smoothstep(uWn.y-w,uWn.y+w,Q.x)*smoothstep(uWn.z+w,uWn.z-w,Q.x)*smoothstep(uWm.x-w,uWm.x+w,Q.y)*smoothstep(uWm.y+w,uWm.y-w,Q.y);}
 return c;}
// 懐中電灯の明るさ（壁の上のまるい光）
float bmk(vec2 p){vec2 e=(p-uBm.xy)/uBm.zw;float r=length(e);return (smoothstep(1.04,.80,r)*.42+exp(-r*r*3.4)*.95+.10*smoothstep(.13,0.,abs(r-.84))+.13*exp(-r*r*.45))*uBq.x;}
vec3 lit(vec3 P,vec3 N,vec3 V,vec3 al,float ro,float f,float ao,float mt,vec3 ex){vec2 g=(P.xy-uWl.xy)/(uWl.zw-uWl.xy);vec3 gl=textureLod(uGl,clamp(g*uGs.xy+uGs.zw,.01,.99),0.).rgb*exp(-max(P.z-.05,0.)*1.0);
 vec3 D=mix(uGnd,uSky,N.y*.5+.5)*ao+gl*(.30+.55*max(-N.z,0.)+.20*N.y*N.y)*ao+ex,Sp=vec3(0.),F0=mix(vec3(f),al,mt);float nv=clamp(dot(N,V),0.,1.),a=max(ro*ro,.02),a2=a*a,la=.4+.6*ao;
 float nl=dot(N,uKey);if(nl>0.){float s=gobo(P);if(s>.002){s*=shadow(P+N*uSR.y);vec3 c=uKeyC*s*nl*(1.-.45*uBq.w*step(KW,.45));D+=c*la*KW;vec3 H=normalize(uKey+V);float h=max(dot(N,H),0.),q=h*h*(a2-1.)+1.;Sp+=c*min(a2/(3.14159*q*q),18.);}}
 vec3 l=vec3(0.,uWm.w-.05-P.y,1.7-P.z);float i=inversesqrt(dot(l,l));l*=i;D+=uCe*max((dot(N,l)+.15)/1.15,0.)*i*la;
 // 天井の小さなあかり：壁に、山の形の光をならべる
 {float X=(floor(P.x/1.34+.5))*1.34;vec3 s=vec3(X-P.x,uWm.w-.05-P.y,.66-P.z);float d2=dot(s,s);s*=inversesqrt(d2);float k=smoothstep(.80,.985,s.y*.972+s.z*.235)*smoothstep(.67,.25,abs(X-P.x))*3.4/(d2+.7);if(k>.001){float n=max((dot(N,s)+.12)/1.12,0.);vec3 c=uSp*k*(1.-.6*uBq.w*step(DW,.5));D+=c*n*la*DW;vec3 H=normalize(s+V);float h=max(dot(N,H),0.),q=h*h*(a2-1.)+1.;Sp+=c*n*min(a2/(3.14159*q*q),16.);}}
 {vec3 h=vec3(0.,uWl.w+.045-P.y,.085-P.z);float d2=dot(h,h),x=smoothstep(uWl.x-.1,uWl.x+.1,P.x)*smoothstep(uWl.z+.1,uWl.z-.1,P.x);D+=uLed*x*max(dot(N,h)*inversesqrt(d2)+.35,0.)*.020/(d2+.012)*step(P.y,uWl.w+.06);}
 if(uBq.x>.002){vec3 b=uBs-P;vec2 p=uBs.xy+(P.xy-uBs.xy)*(uBs.z/max(uBs.z-P.z,.05));b=normalize(b);float n=max(dot(N,b),0.);if(n>0.){vec3 c=vec3(1.,.93,.78)*bmk(p)*n;D+=c*la;vec3 H=normalize(b+V);float h=max(dot(N,H),0.),q=h*h*(a2-1.)+1.;Sp+=c*min(a2/(3.14159*q*q),14.)*.5;}}
 vec3 F=F0+(max(vec3(1.-ro),F0)-F0)*pow(1.-nv,5.);return al*(1.-.78*mt)*D+rm(P,reflect(-V,N),ro)*F*(.25+.75*ao)+Sp*F;}
`;
// ---- ロッカーの1つ1つの様子（uSt：1行＝1つ、横に6こ）
const CELL = `uniform highp sampler2D uSt;uniform vec4 uCw,uDr;in float iI;
vec4 st(int k){return texelFetch(uSt,ivec2(k,int(iI+.5)),0);}
vec3 hin(vec3 p,float a){float c=cos(a),s=sin(a);vec2 d=p.xz-uDr.xy;return vec3(uDr.x+c*d.x-s*d.y,p.y,uDr.y+s*d.x+c*d.y);}
vec3 hid(vec3 n,float a){float c=cos(a),s=sin(a);return vec3(c*n.x-s*n.z,n.y,s*n.x+c*n.z);}\n`;
const BOD_V = PRE + `uniform mat4 viewMatrix,projectionMatrix;uniform float uTime;uniform int uMo;uniform vec4 uOf,uOk;` + CELL + `in vec3 position;in vec4 aN,aC,aM;in vec2 uv;
out vec3 vP,vN,vQ,vC;out vec2 vU;out float vO;flat out vec4 vA,vB,vG,vD,vE,vH;flat out vec2 vT;flat out int vK;
void main(){vec4 a=st(0),b=st(1),c=st(2),d=st(3),e=st(4),h=st(5);vec3 p=position,n=aN.xyz;float id=aM.z*255.,an=a.w+c.z;vT=vec2(1.,0.);bool dr=id>.5&&uMo!=3;
 if(uMo==1){float t=(fract(a.z*77.7)-.5)*.34;vec2 o=uOf.xy;p.xy=o+mat2(cos(t),sin(t),-sin(t),cos(t))*(p.xy-o)*max(c.y,.0001);p.x+=(fract(a.z*31.3)-.5)*.10*uCw.x;p.y+=(1.-c.y)*.3*uCw.y;}
 if(uMo==2){float k=id<1.5?h.x:h.y,t=(.10+.10*an)*sin(uTime*1.9+a.z*40.);p.xy=mat2(cos(t),sin(t),-sin(t),cos(t))*p.xy;p=p*max(k,.0001)*(id<1.5?1.5:1.)+(id<1.5?uOk.xyz:uOf.xyz);if(id<1.5)dr=false;}
 if(uMo==3)p*=step(abs(id-(h.z>2.5?1.:h.z)),.2);
 if(dr){p=hin(p,an);n=hid(n,an);vT=vec2(cos(an),sin(an));}
 vQ=p;p.xy+=a.xy;vP=p;vN=n;vC=aC.rgb;vO=aC.a;vU=uv;vA=a;vB=b;vG=c;vD=d;vE=e;vH=h;vK=int(aM.x*255.+.5);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const [px, py, pw, ph] = uvA('paper');
const BOD_F = PRE + '#define DW .42\n#define KW .42\n#define GB 7.\n' + COMR.slice(PRE.length) + `uniform vec4 uCw,uDr,uLm;in vec3 vP,vN,vQ,vC;in vec2 vU;in float vO;flat in vec4 vA,vB,vG,vD,vE,vH;flat in vec2 vT;flat in int vK;
const vec3 TI[6]=vec3[6](vec3(.90,.95,1.),vec3(1.,.97,.92),vec3(.76,.83,.90),vec3(.86,.93,.90),vec3(.70,.74,.79),vec3(1.04,1.03,1.02));
const vec3 CO[8]=vec3[8](vec3(.42,.72,.04),vec3(.80,.16,.09),vec3(.06,.18,.52),vec3(.82,.52,.07),vec3(.70,.70,.68),vec3(.04,.36,.36),vec3(.72,.26,.36),vec3(.07,.08,.10));
// くもの巣：かどからの広がり（p＝かどからの距離）
float web(vec2 p,float w){float r=length(p),a=atan(p.y,p.x)/1.5708*5.,s=abs(fract(a)-.5),g=1.-.13*(1.-4.*s*s);float sp=(.5-s)*.314*r,rr=r/g*20.,rg=abs(fract(rr)-.5)/20.;float k=smoothstep(w,.0,sp)*1.+smoothstep(w,.0,rg)*step(.6,rr);return clamp(k,0.,1.)*smoothstep(.40,.26,r);}
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP),al=vC,ex=vec3(0.),em=vec3(0.);float ro=.45,fz=.045,ao=vO,mt=0.,du=vG.x,sd=vA.z;vec2 gx=dFdx(vU),gy=dFdy(vU);vec3 lc=vB.rgb;
 float fk=1.-vB.a*(.16+.14*sin(uTime*1.7+sd*40.)+.34*step(.97,h21(vec2(floor(uTime*8.),floor(sd*911.)))));lc*=fk;vec3 ti=TI[int(vD.z+.5)];
 {vec3 l=vec3(clamp(vQ.x,-uLm.z,uLm.z)-vQ.x,uLm.x-vQ.y,uLm.y-vQ.z);float d2=dot(l,l)/(uCw.y*uCw.y);l=normalize(l);ex=lc*(.20/(d2+.055)+.46)*max((dot(N,l)+.38)/1.38,0.);ex+=lc*uBq.w*(.26+.34*max(N.z,0.));}
 float nz=texture(uNz,vU*.8+sd*vec2(7.,3.)).x;
 if(vK==${K.door}){float L=floor(vD.y+.5);vec4 t=textureGrad(uTex,vec3(vU,L),gx,gy),m=textureGrad(uNrm,vec3(vU,L),gx,gy);al=t.rgb*t.rgb*ti;mt=t.a;ro=m.w;ao*=min(m.z*1.2,1.);
  vec2 n=(m.xy*2.-1.)*1.15+(vec2(fract(sd*13.7),fract(sd*29.3))-.5)*.030;N=normalize(N+vec3(vT.x,0.,vT.y)*n.x+vec3(0.,n.y,0.));
  vec2 q=(vU-vec2(.238,.678))/vec2(.524,.154);if(vD.x>-.5&&q.x>.04&&q.x<.96&&q.y>0.&&q.y<1.){float x=(q.x-.04)/.92*4.,k=floor(x);int num=int(vD.x+.5),dv=k<.5?1000:k<1.5?100:k<2.5?10:1;float dg=float((num/dv)%10);vec2 s=vec2(64./1024.,80./1024.);vec2 k2=vec2(4.*s.x/.524/.92,-s.y/.154);float a=textureGrad(uSg,vec2((dg+clamp(fract(x),.02,.98))*s.x,(1.-q.y)*s.y),gx*k2,gy*k2).a;if(sd>.95&&k>2.5)a*=.30;al=mix(al,vec3(.035,.042,.05),a*mix(.94,.62,step(.8,fract(sd*7.7))));}
  // ほこり
  float n2=texture(uNz,vU*vec2(2.6,3.1)+sd*3.).w,dm=smoothstep(.10,.80,du*1.30-(nz-.5)*1.2-.10+.25*(1.-m.z));al=mix(al,vec3(.36,.37,.355)*(.72+.56*n2),dm*.78);ro=mix(ro,.96,dm);mt*=1.-dm;fz*=1.-.8*dm;
  if(du>.3){vec2 c=vec2((1.-vU.x)*uCw.x/uCw.y,1.-vU.y);float w=max(.0042,length(vec2(length(gx),length(gy)))*.7),wb=web(c+.02,w)*smoothstep(.3,.6,du);al=mix(al,vec3(.72,.76,.78),wb*.62*.0042/w*min(w/.0042,2.));}
  // 取っ手の下の、手のあと（よく来る人は、つやつや）
  ro=mix(ro,ro*.62,(1.-dm)*smoothstep(.0,.5,vB.g-vB.r*.2));}
 else if(vK==${K.frame}){al=vec3(.062,.067,.075);ro=.42;float dm=du*smoothstep(.35,.7,nz+.15);al=mix(al,vec3(.25,.26,.25),dm*.5);ro=mix(ro,.95,dm);em+=uLed*vG.w*2.2;ex*=.8;}
 else if(vK==${K.edge}){al=.42*ti;ro=.35;}
 else if(vK==${K.back}||vK==${K.in}){vec4 t=textureGrad(uTex,vec3(vU,${f(T.back)}),gx,gy),m=textureGrad(uNrm,vec3(vU,${f(T.back)}),gx,gy);al=t.rgb*t.rgb*.9;ro=m.w;ao*=m.z;if(vK==${K.in}){float dp=clamp(-vQ.z/uCw.z,0.,1.);ex*=.10*(1.-dp);vec3 w=vec3(1.,.66,.34)*vE.z,l=vec3(0.,uLm.x*.86,-uCw.z*.30)-vQ;float d2=dot(l,l)/(uCw.w*uCw.w);ex+=w*(.55*max(dot(N,normalize(l))+.2,0.)/(d2+.10)+.12);em+=vec3(.30,.66,.72)*vE.w*(.10+.55*dp)*ao*(.85+.15*sin(uTime*1.3+sd*20.));ao*=.55+.45*(1.-dp);}else{ex*=.35;ex+=vec3(1.,.66,.34)*vE.z*.25;}}
 else if(vK==${K.lens}){al=vec3(.20,.21,.22);ro=.25;{float w=1.-abs(vQ.x)/uLm.z;em=lc*(3.2+2.2*smoothstep(0.,.5,w))+dot(lc,vec3(.3,.6,.1))*.8;}ex=vec3(0.);}
 else if(vK==${K.metal}){mt=1.;ro=.30;float dm=du*.7;mt-=dm;ro+=dm*.6;al*=1.-.3*dm;}
 else if(vK==${K.paper}){vec4 t=textureLod(uSg,vec2(${f(px)}+vU.x*${f(pw)},${f(py)}+(1.-vU.y)*${f(ph)}),max(0.,log2(max(length(gx),length(gy))*180.)));al=t.rgb*t.rgb*.92;ro=.9;if(!gl_FrontFacing){N=-N;al=vec3(.72);}ex=lc*.45+vec3(.05);}
 else if(vK==${K.tape}){al=vec3(.78,.70,.46);ro=.35;}
 else if(vK==${K.tag}){al=vec3(.78,.80,.81);ro=.35;}
 else if(vK==${K.charm}){al=CO[int(fract(sd*57.3)*7.99)];ro=.32;}
 else if(vK==${K.cloth}){vec3 q=CO[int(fract(sd*91.7)*7.99)];al=vC*q;if(vH.z>2.5)al=vec3(.20,.21,.20);ro=.85;ex=ex*.25+vec3(1.,.72,.42)*vE.z*.8;}
 else if(vK==${K.sole}){al=vC*.8;if(vH.z>2.5)al*=.5;ex=ex*.25+vec3(1.,.72,.42)*vE.z*.8;}
 else if(vK==${K.dark}){al=vec3(.02);ro=.5;}
 if(!gl_FrontFacing&&vK!=${K.paper})N=-N;
 oC=fin(lit(vP,N,V,al,ro,fz,ao,mt,ex)+em);}`;

// ---- ろうかと、中身の物
const SET_V = PRE + `uniform mat4 viewMatrix,projectionMatrix;in vec3 position;in vec4 aN,aC,aM;in vec2 uv;out vec3 vP,vN,vC;out vec2 vU;out float vO,vE;flat out int vK;void main(){vP=position;vN=aN.xyz;vC=aC.rgb*aC.rgb*(aC.rgb*.305306+.682171)+aC.rgb*.012523;vO=aC.a;vE=aM.y*4.;vK=int(aM.x*255.+.5);vU=uv;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`;
const SET_F = PRE + '#define DW 1.\n#define KW 1.\n#define GB 1.\n' + COMR.slice(PRE.length) + `uniform vec4 uHp,uW0,uW1,uW2;uniform vec3 uW3;uniform vec2 uWs;in vec3 vP,vN,vC;in vec2 vU;in float vO,vE;flat in int vK;
// 窓の外：空・星・家のかげ・電柱と電線・街灯。u＝窓の中の場所（0〜1）、as＝たて÷よこ
vec3 view(vec2 u,float as,vec2 par){vec2 p=vec2(u.x,u.y*as)+par;float H=as*.40,k,fx,h;vec3 c=mix(uW1.rgb,uW0.rgb,smoothstep(H-.15,H+as*.50,p.y));c+=uW2.rgb*exp(-pow(length((p-vec2(.72,H+.02))*vec2(1.,1.5))/.62,2.));
 {vec2 q=p*26.,i=floor(q);float s=h21(i);c+=vec3(.7,.8,1.)*uW0.a*.42*step(.955,s)*smoothstep(.20,.04,length(fract(q)-.5))*smoothstep(H+.3,H+1.,p.y);}
 for(int j=0;j<3;j++){float f=float(j),s=mix(3.4,1.5,f*.5);k=floor(p.x*s+f*5.37+.2);fx=fract(p.x*s+f*5.37+.2);float r1=h21(vec2(k,f*3.+1.));h=H*(1.02-.24*f)+.20*(r1-.4)*(1.+f*.3)+max(0.,.5-abs(fx-.5))*.36/s*2.*step(.35,h21(vec2(k,f+8.)));if(p.y<h){c=mix(uW1.rgb*.30+uW0.rgb*.20,uW1.rgb*.05+uW0.rgb*.09+vec3(.002,.003,.005),(f+1.)/3.);vec2 q=vec2(fx*4.,p.y*(9.-f*2.2)),i=floor(q);q=fract(q);float on=step(.74,h21(i+k*7.+f*31.))*smoothstep(.20,.28,q.x)*smoothstep(.80,.72,q.x)*smoothstep(.22,.30,q.y)*smoothstep(.82,.74,q.y)*step(p.y,h-.10);c+=mix(vec3(1.,.66,.30),vec3(.75,.9,1.),step(.8,r1))*on*uW0.a*.95;}}
 float w=1.-smoothstep(.0,.012,abs(p.y-(H+as*.235+.30*(p.x-.55)*(p.x-.55))))+1.-smoothstep(.0,.010,abs(p.y-(H+as*.205+.36*(p.x-.6)*(p.x-.6))));w=max(w,smoothstep(.026,.016,abs(p.x-.20))*step(p.y,H+as*.30));w=max(w,smoothstep(.014,.006,abs(p.y-H-as*.27))*step(abs(p.x-.20),.11));c=mix(c,uW1.rgb*.05+vec3(.003,.004,.006),clamp(w,0.,1.));
 {vec2 q=p-vec2(.80,H*.86);float d=length(q);c=mix(c,vec3(.01),smoothstep(.014,.008,abs(q.x))*step(q.y,0.));c+=vec3(1.,.72,.40)*uW0.a*(1.6*smoothstep(.045,.02,d)+.38*exp(-d*d*16.));}
 for(int j=0;j<2;j++){float s=j<1?1.:1.7;vec2 q=vec2(p.x*s+sin(uTime*.5+p.y*2.)*.10*uW2.a,p.y*s+uTime*(.16+.05*float(j)))*6.5,i=floor(q);vec2 r=vec2(h21(i),h21(i+19.));c=mix(c,uW3*(uW1.r+uW1.g+uW1.b+.35)*.5,smoothstep(.14,.05,length(fract(q)-.2-r*.6))*step(.50,r.x)*uW1.a);}
 return c;}
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP),al=vC,ex=vec3(0.),em=vec3(0.);float ro=.6,fz=.045,ao=vO,mt=0.;vec2 gx=dFdx(vU),gy=dFdy(vU);if(!gl_FrontFacing)N=-N;
 if(vK==${S.sky}){bool bk=vE>.5;vec3 c=view(vU,bk?uWs.x:uWs.y,bk?vec2((uCam.x-uWl.x)*.035,0.):vec2(uCam.z*.02,0.));float g=pow(1.-max(dot(N,V),0.),3.);oC=fin(c+rm(vP,reflect(-V,N),.05)*(.03+.4*g));return;}
 if(vK==${S.lit}){oC=fin(al*vE*(uBq.y*.85+.15));return;}
 if(vK==${S.neon}){float a=texture(uSg,vU).a;vec4 m=textureGrad(uNrm,vec3(vP.xy*1.4,${f(T.wood)}),gx,gy);vec4 t=texture(uTex,vec3(vP.xy*vec2(1.1,1.3),${f(T.wood)}));vec3 c=lit(vP,N,V,t.rgb*t.rgb,.45,.04,1.,0.,vec3(0.));vec2 o=vec2(.006,.006);float g=(texture(uSg,vU+o).a+texture(uSg,vU-o).a+texture(uSg,vU+o.yx*vec2(-1.,1.)).a+texture(uSg,vU-o.yx*vec2(-1.,1.)).a)*.25;oC=fin(mix(c*(1.+al*g*1.2),al*vE*(uBq.y*.8+.2),a));return;}
 if(vK==${S.wall}||vK==${S.wood}||vK==${S.steel}){float L=vK==${S.wall}?${f(T.wall)}:vK==${S.wood}?${f(T.wood)}:${f(T.back)};vec2 u=vK==${S.wood}?vU*vec2(1.3,1.1):vU;vec4 t=texture(uTex,vec3(u,L)),m=texture(uNrm,vec3(u,L));al*=t.rgb*t.rgb;ro=m.w;ao*=m.z*1.15;vec2 n=m.xy*2.-1.;vec3 T=abs(N.y)>.8?vec3(1.,0.,0.):normalize(cross(vec3(0.,1.,0.),N)),B=cross(N,T);N=normalize(N+(T*n.x+B*n.y)*.9);if(vK==${S.wall}){ao*=.35+.65*smoothstep(-.05,.5,vP.y);}}
 else if(vK==${S.leaf}){float r=abs(vU.x-.5)*2.;al*=(.75+.5*vU.y+.25*smoothstep(.12,.0,r))*2.1;ro=.30;ex=max(dot(-N,uKey),0.)*gobo(vP)*uKeyC*vec3(.6,.9,.2)*.5;ao*=.55+.45*vU.y;}
 else if(vK==${S.gloss})ro=.28;else if(vK==${S.metal}){mt=1.;ro=.26;al=max(al,vec3(.4));}
 else if(vK==${S.gold}){mt=1.;ro=.24;al=vec3(.80,.50,.14);}
 else if(vK==${S.goldp}){vec4 t=texture(uSg,vU);if(t.a<.5)discard;al=t.rgb*t.rgb;mt=1.;ro=.28;}
 else if(vK==${S.pic}){vec4 t=texture(uSg,vU);if(t.a<.35)discard;al=t.rgb*t.rgb*(t.rgb*.3053+.6822)+t.rgb*.0125;ro=.5;}
 else if(vK==${S.decal}){vec4 t=texture(uSg,vU);if(t.a<.04)discard;vec4 b=texture(uTex,vec3(vU*2.,${f(T.back)}));al=mix(b.rgb*b.rgb*.7,t.rgb*t.rgb*.62,t.a);ro=mix(.4,.95,t.a);}
 else if(vK==${S.glass}){float nv=max(dot(N,V),0.);vec3 R=refract(-V,N,.72);vec3 b=rm(vP,normalize(R+vec3(0.,.1,0.)),.35);oC=fin(vec3(.10,.30,.52)*(b*1.4+uSky*1.1+gobo(vP)*uKeyC*.35+uCe*.12)+rm(vP,reflect(-V,N),.08)*(.05+.7*pow(1.-nv,4.)));return;}
 else if(vK==${S.cloth}){float w=texture(uNz,vU*vec2(9.,9.)).w,w2=texture(uNz,vU*2.3+.3).y;al*=.80+.34*w;ro=.95;fz=.02;N=normalize(N+(vec3(w,w2,texture(uNz,vU*9.+.37).w)-.5)*.42);}
 // 開けたロッカーの中の、あたたかい灯り
 if(uHp.w>.001){vec3 l=uHp.xyz-vP;float d2=dot(l,l)/(uDof2*uDof2);ex+=vec3(1.,.68,.36)*uHp.w*(max(dot(N,normalize(l))+.25,0.)/1.25*.60/(d2+.12)+.16);}
 oC=fin(lit(vP,N,V,al,ro,fz,ao,mt,ex)+em);}`.replace('uniform vec4 uHp', 'uniform float uDof2;uniform vec4 uHp');

// ---- 床：つやのある黒いゴム。壁の灯りが映る
const FLO_F = PRE + '#define DW 1.\n#define KW 1.\n#define GB 1.\n' + COMR.slice(PRE.length) + `uniform sampler2D uRef;uniform mat4 uRM;in vec3 vP,vN,vC;in vec2 vU;in float vO,vE;flat in int vK;
void main(){vec3 V=normalize(uCam-vP),N=vec3(0.,1.,0.);vec2 u=vP.xz*.62;vec4 t=texture(uTex,vec3(u,${f(T.floor)})),m=texture(uNrm,vec3(u,${f(T.floor)}));vec3 al=t.rgb*t.rgb;float ro=m.w;vec2 n=m.xy*2.-1.;N=normalize(vec3(n.x*.35,1.,-n.y*.35));
 // ライムの線
 float li=smoothstep(.034,.030,abs(vP.z-.60));al=mix(al,vec3(.40,.66,.03)*(.75+.4*t.r),li*.92);
 vec4 q=uRM*vec4(vP,1.);vec2 s=q.xy/q.w+n*.010;float nv=max(dot(N,V),0.),F=.045+.60*pow(1.-nv,4.2),b=(ro-.25)*4.;vec3 rf=textureLod(uRef,clamp(s,.002,.998),.6+b*2.0).rgb*.70+textureLod(uRef,clamp(s,.002,.998),3.4).rgb*.40;
 vec2 g=vec2((vP.x-uWl.x)/(uWl.z-uWl.x),.10);vec3 gl=textureLod(uGl,clamp(g*uGs.xy+uGs.zw,.01,.99),0.).rgb*(.55/(1.+vP.z*2.2))*smoothstep(-.02,.10,vP.z);
 float ao=smoothstep(-.06,.16,vP.z)*.75+.25;vec3 c=lit(vP,N,V,al,.6,.0,ao,0.,gl*.9);
 oC=fin(c+rf*F*2.3);}`;

// ---- 幽霊。色がもどると、ふつうの人の色になる
const GHO_V = PRE + `uniform mat4 viewMatrix,projectionMatrix;uniform float uTime;uniform vec4 uGp,uGq,uBq;` + CELL + `in vec3 position;in vec4 aN,aM;in vec2 uv;out vec3 vP,vN,vL;out vec2 vU;flat out vec4 vA,vE,vH;flat out int vK;
void main(){vec4 a=st(0),e=st(4),h=st(5);float id=aM.z*255.,sd=a.z,k=e.x,s=uGp.w*(1.+.26*uBq.w);vec3 p=position,n=aN.xyz;float hs=fract(sd*23.7);bool on=id<.5||(id<1.5&&hs<.22)||(id>1.5&&id<2.5&&hs>.22&&hs<.42)||(id>2.5&&id<3.5&&hs>.42&&hs<.70)||(id>3.5&&fract(sd*61.3)<.26);if(!on)p=vec3(0.,0.,0.);vL=position;
 float br=sin(uTime*1.4+sd*50.),lz=-.30*k+.05*br+h.w*.10*sin(uTime*17.),ly=.10+.22*sin(uTime*.5+sd*20.)*step(h.w,.3);
 {float c=cos(ly),q=sin(ly);p.xz=vec2(c*p.x+q*p.z,-q*p.x+c*p.z);n.xz=vec2(c*n.x+q*n.z,-q*n.x+c*n.z);}{float c=cos(lz),q=sin(lz);p.xy=vec2(c*p.x-q*p.y,q*p.x+c*p.y);n.xy=vec2(c*n.x-q*n.y,q*n.x+c*n.y);}
 vec3 o=mix(uGq.xyz,uGp.xyz,k);o.y+=.035*uCw.w*br*k+h.w*.05*uCw.w;p=p*s*(.80+.20*k)+o;p.xy+=a.xy;vP=p;vN=n;vU=uv;vA=a;vE=e;vH=h;vK=int(aM.x*255.+.5);gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const [cx, cy, cw, ch] = uvA('card');
const GHO_F = PRE + '#define DW .6\n#define KW .5\n#define GB 1.\n' + COMR.slice(PRE.length) + `uniform float uEz;in vec3 vP,vN,vL;in vec2 vU;flat in vec4 vA,vE,vH;flat in int vK;
float arc(vec2 p,float r,float w,float up){float d=abs(length(p)-r);return smoothstep(w,w*.45,d)*smoothstep(-.10,.10,p.y*up/r-.12);}
void main(){vec3 N=normalize(vN),V=normalize(uCam-vP);if(!gl_FrontFacing)N=-N;float nv=clamp(dot(N,V),0.,1.),fr=pow(1.-nv,1.7),c=vE.y,sd=vA.z;
 vec3 sk=mix(vec3(.80,.50,.34),vec3(.58,.33,.20),smoothstep(.7,1.,fract(sd*17.3))),hr=fract(sd*7.9)<.45?vec3(.030,.022,.020):fract(sd*7.9)<.72?vec3(.12,.055,.028):fract(sd*7.9)<.86?vec3(.30,.29,.29):vec3(.22,.10,.04);int ci=int(fract(sd*33.1)*5.99);vec3 cl=ci==0?vec3(.42,.72,.04):ci==1?vec3(.85,.22,.12):ci==2?vec3(.05,.22,.60):ci==3?vec3(.88,.60,.10):ci==4?vec3(.06,.42,.42):vec3(.62,.62,.66);
 vec3 b=vK==0||vK==3?sk:vK==1?hr:vK==2?cl:vK==4||vK==6?vec3(.95):vec3(.04);float dk=0.;vec3 dc=vec3(.03,.10,.12);
 if(vK==4){vec4 t=texture(uSg,vec2(${f(cx)}+${f(cw)}*vU.x,${f(cy)}+${f(ch)}*(1.-vU.y)));b=t.rgb*t.rgb;}
 // 顔：うつむきかげんのまゆ・ねむい目か、にっこりの目・小さな口・ほっぺ
 if(vK==0&&vL.z>0.){vec2 p=vL.xy;float z=uEz,w=.050*z,op=max(vH.w,c);for(int i=0;i<2;i++){float s=i<1?-1.:1.;vec2 e=p-vec2(s*.37,.0);float m=0.;if(op>.5){float bl=step(.04,fract(uTime*.23+sd*9.));m=smoothstep(.155*z,.120*z,length(e*vec2(1.,mix(3.5,.80,bl))));float hi=smoothstep(.055*z,.030*z,length(e-vec2(.045,.055)*z))*bl;m*=1.-hi;}else{float sl=step(.5,fract(sd*41.));m=arc(e+vec2(0.,sl>.5?-.05:.10),.165*z,w,sl>.5?-1.:1.);}
   vec2 q=p-vec2(s*.38,.34+.05*vH.w);float ca=.94,sa=.34*s;q=vec2(ca*q.x+sa*q.y,-sa*q.x+ca*q.y);m=max(m,smoothstep(w*.85,w*.35,length(q-vec2(clamp(q.x,-.12,.12),0.)))*(.85-.35*c));dk=max(dk,m);
   vec2 ch=(p-vec2(s*.60,-.24))/vec2(.17,.11);b=mix(b,vec3(.95,.42,.36),exp(-dot(ch,ch))*.75);}
  float mo=vH.w>.5&&c<.5?smoothstep(.085*z,.055*z,length(p-vec2(0.,-.36))):arc(p-vec2(0.,-.25),.13*z,w*.85,-1.);dk=max(dk,mo);}
 // うすく光る幽霊の色
 vec3 g=vec3(${GH.map(f).join(',')});vec3 q=mix(g*(vK==1?.62:vK==2?.80:1.),b,vK==4||vK==6?.75:vK==0?.24:.16);vec3 gc=q*(.62+1.15*fr+.30*max(N.y,0.)+.12*nv)*uBq.z*(1.+1.1*uBq.w);float ga=vK==4||vK==6?.97:mix(.78,1.,fr);if(uBq.x>.01){vec2 p2=uBs.xy+(vP.xy-uBs.xy)*(uBs.z/(uBs.z-vP.z));gc+=q*bmk(p2)*.35;}
 vec3 cc=lit(vP,N,V,b,vK==1?.45:.7,.04,1.,0.,b*0.+vec3(.55,.50,.42)*.9);
 vec3 o=mix(gc,cc,c);o=mix(o,mix(dc,vec3(.02,.014,.012),c),dk*.92);float al=max(mix(ga,1.,c),dk*.95);al*=smoothstep(mix(-3.1,-4.0,c),mix(-1.3,-3.0,c),vL.y)*smoothstep(0.,.12,vE.x+c);if(al<.01)discard;oC=vec4(fin(o).rgb*al,al);}`;

// ---- 光のつぶ・鍵・ほこり。形：0 まるい光 1 鍵 2 ほこりのけむり 3 きらめき 4 音の輪 5 紙・カード 6 ハート
const SPR_V = PRE + `uniform mat4 viewMatrix,projectionMatrix;in vec3 position;in vec4 iP,iS,iC;out vec2 vU;flat out vec4 vC;flat out float vS;void main(){float c=cos(iP.w),s=sin(iP.w);vec2 q=position.xy;vU=q*2.;q=vec2(c*q.x-s*q.y,s*q.x+c*q.y)*iS.xy;vec4 p=viewMatrix*vec4(iP.xyz,1.);p.xy+=q;p.z+=iS.z;vC=iC;vS=iS.w;gl_Position=projectionMatrix*p;}`;
const SPR_F = PRE + `uniform float uOut;uniform sampler2D uNz;in vec2 vU;flat in vec4 vC;flat in float vS;out vec4 oC;
float bx(vec2 p,vec2 b,float r){vec2 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,q.y),0.)-r;}
void main(){float r=length(vU),a=0.,op=0.;int k=int(vS+.5);vec3 c=vC.rgb;if(k==0){a=exp(-r*r*5.)-.0067;}
 else if(k==1){vec2 p=vU;float d=abs(length(p-vec2(0.,.52))-.27)-.095;d=min(d,bx(p-vec2(0.,-.22),vec2(.075,.52),.03));d=min(d,bx(p-vec2(.15,-.56),vec2(.13,.06),.02));d=min(d,bx(p-vec2(.13,-.34),vec2(.10,.05),.02));a=smoothstep(.03,-.03,d);op=a;a=max(a,exp(-max(d,0.)*9.)*.28);c=mix(c,vec3(1.),.35*smoothstep(.0,-.09,d));}
 else if(k==2){float n=texture(uNz,vU*.35+vC.xy*3.).x;a=smoothstep(1.,.1,r+(n-.5)*.9)*.55;op=a;}
 else if(k==3){vec2 q=abs(vU);a=exp(-r*r*9.)*.7+exp(-q.x*14.)*exp(-q.y*3.4)+exp(-q.y*14.)*exp(-q.x*3.4);a*=smoothstep(1.,.6,r);}
 else if(k==4){a=smoothstep(.13,.0,abs(r-.80))*smoothstep(.25,.75,abs(vU.x));}
 else if(k==5){float d=bx(vU,vec2(.92,.62),.08);a=smoothstep(.03,-.03,d);op=a;c=mix(c,vec3(.5,.85,.04),step(.28,vU.y)*a);}
 else{vec2 p=vec2(abs(vU.x),vU.y+.15);float d=length(p-vec2(.38,.32))-.42;d=min(d,max(dot(p-vec2(0.,-.55),normalize(vec2(1.,-.95))),p.y-.35));a=smoothstep(.05,-.05,d);op=a*.8;}
 a*=vC.a;op*=vC.a;if(uOut>.5)c=c/(c+.6)*1.2;oC=vec4(c*a,max(op,0.));}`;
// ---- 宙にうくほこり（窓の光と、懐中電灯の中だけ光る）
const MOT_V = (PRE + '#define DW 1.\n#define KW 1.\n#define GB 1.\n' + COMR.slice(PRE.length)).replace('out vec4 oC;', '').replace(/gl_FragCoord/g, 'gl_Position') + `uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uMv;in vec3 position;in vec4 iE;out vec2 vU;flat out vec4 vC;void main(){float T=uTime;vec3 p=vec3(mix(uMv.x,uMv.y,fract(iE.x+T*.006*(iE.w-.3))),mix(.1,3.3,fract(iE.y+T*.008*(iE.z-.6))),mix(.08,2.3,iE.z));p.xy+=.06*vec2(sin(T*.4+iE.w*40.),cos(T*.33+iE.x*40.));float k=gobo(p)*uMv.z;vec3 c=uKeyC*k;if(uBq.x>.01){vec2 q=uBs.xy+(p.xy-uBs.xy)*(uBs.z/max(uBs.z-p.z,.1));c+=vec3(1.,.93,.78)*bmk(q)*1.1*step(p.z,uBs.z-.1);}float a=max(max(c.r,c.g),c.b);vec4 q=viewMatrix*vec4(p,1.);q.xy+=position.xy*(.007+.010*iE.w)*step(.004,a);vU=position.xy*2.;vC=vec4(c,1.);gl_Position=projectionMatrix*q;}`;
const MOT_F = PRE + `in vec2 vU;flat in vec4 vC;out vec4 oC;void main(){float r=dot(vU,vU);float a=exp(-r*4.)-.018;if(a<=0.)discard;oC=vec4(vC.rgb*a*.9,0.);}`;
// ---- 光のすじ：窓からの光と、懐中電灯の円すい
const CON_V = PRE + `uniform mat4 viewMatrix,projectionMatrix;uniform vec4 uBm;uniform vec3 uBs,uCam;in vec3 position;out vec3 vP;out vec2 vU;out float vR;void main(){float a=position.x*6.28318,t=position.y;vec3 e=vec3(uBm.xy+vec2(cos(a),sin(a))*uBm.zw*.92,0.),s=uBs+vec3(cos(a),sin(a),0.)*.05;vec3 p=mix(s,e,t),ax=normalize(vec3(uBm.xy,0.)-uBs),d=normalize(e-s);vec3 n=normalize(vec3(cos(a)/uBm.z,sin(a)/uBm.w,0.));n=normalize(n-d*dot(n,d));vP=p;vU=vec2(position.x,t);vR=abs(dot(n,normalize(uCam-p)));gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`;
const CON_F = PRE + `uniform vec4 uBq;uniform float uTime;uniform sampler2D uNz;in vec3 vP;in vec2 vU;in float vR;out vec4 oC;void main(){float n=texture(uNz,vP.xy*.35+vec2(uTime*.02,vP.z*.3)).x;float a=pow(vR,2.2)*(.35+.9*n)*mix(.9,.12,pow(vU.y,.6))*smoothstep(0.,.05,vU.y)*uBq.x*.34;oC=vec4(vec3(1.,.93,.78)*a,0.);}`;
const SHD = PRE + `out vec4 oC;void main(){oC=vec4(1.);}`, SHS_V = PRE + `uniform mat4 viewMatrix,projectionMatrix;in vec3 position;in vec4 aM;void main(){gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);if(int(aM.x*255.+.5)==${S.sky})gl_Position=vec4(9.,9.,9.,1.);}`;

export function mats(v) {
  const U = v.U, A = Core.ADD, r = (a, b, o, x) => v._raw(a, b, o || {}, x ? { ...U, ...x } : U), D = { side: THREE.DoubleSide }, so = { colorWrite: false, side: THREE.DoubleSide, polygonOffset: true, polygonOffsetFactor: 1.6, polygonOffsetUnits: 2 }, mo = (i, of) => ({ uMo: un(i), uOf: of || un(V4()) }), P = mo(1), H = mo(2), I = mo(3), B = mo(0);
  return { offP: P.uOf, offH: H.uOf, body: r(BOD_V, BOD_F, {}, B), paper: r(BOD_V, BOD_F, D, P), hang: r(BOD_V, BOD_F, {}, H), inner: r(BOD_V, BOD_F, {}, I), sBody: r(BOD_V, SHD, so, B), sPaper: r(BOD_V, SHD, so, P), sHang: r(BOD_V, SHD, so, H), sSet: r(SHS_V, SHD, so), set: r(SET_V, SET_F, D), item: r(SET_V, SET_F, D), floor: r(SET_V, FLO_F, {}), ghost: r(GHO_V, GHO_F, { ...A, depthWrite: true }), spr: r(SPR_V, SPR_F, { ...A, side: THREE.DoubleSide }), mote: r(MOT_V, MOT_F, { ...A, depthTest: true }), cone: r(CON_V, CON_F, { ...A, side: THREE.DoubleSide, depthTest: false }) };
}
