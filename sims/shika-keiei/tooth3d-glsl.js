// 歯の3Dの絵の計算（シェーダー）。歯の形は「表面までの距離」を3Dの表に焼いておき、光線をたどって描く
export const VS = `#version 300 es
void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0.,1.);}`;
const H = `#version 300 es
precision highp float;precision highp int;precision highp sampler3D;precision highp sampler2D;out vec4 o;
float sat(float x){return clamp(x,0.,1.);}
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float smax(float a,float b,float k){return -smin(-a,-b,k);}
float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
const vec3 LO=vec3(-.85,-1.6,-.85),SZ=vec3(1.7,2.6,1.7);
`;
/* ── 歯の形を表に焼く。左半分＝奥歯、右半分＝前歯。r=外の面 g=象牙質 b=神経 a=むら ── */
export const BAKE = H + `
uniform vec3 uN;uniform float uZ;
float se(vec2 p,vec2 r,float n){p=abs(p)/r;return (pow(pow(p.x,n)+pow(p.y,n),1./n)-1.)*min(r.x,r.y);}
float cap(vec3 p,vec3 a,vec3 b,float r,float s){vec3 q=p-a,d=b-a;float h=sat(dot(q,d)/dot(d,d));return length(q-d*h)-mix(r,s,h);}
float cu(vec2 d){return (sqrt(dot(d,d)+.012)-.109)*.70;}
float occ(vec2 q){float k=.05,h=.735-cu(q-vec2(-.25,.27));h=smax(h,.705-cu(q-vec2(.09,.30)),k);h=smax(h,.63-cu(q-vec2(.37,.14)),k);h=smax(h,.76-cu(q-vec2(-.25,-.27)),k);return smax(h,.73-cu(q-vec2(.20,-.28)),k);}
float g1(float x,float w){return exp(-x*x/(w*w));}
float mol(vec3 p){float y=p.y;vec2 q=p.xz;
 float w=mix(.435,.545,smoothstep(0.,.42,y))-.075*smoothstep(.45,.80,y),d=mix(.415,.525,smoothstep(0.,.30,y))-.125*smoothstep(.34,.80,y),s=se(q,vec2(w,d),2.7);
 s+=(.034*g1(q.x+.085,.04)*smoothstep(0.,.3,q.y)+.026*g1(q.x-.255,.034)*smoothstep(0.,.3,q.y)+.030*g1(q.x+.02,.04)*smoothstep(0.,-.3,q.y))*smoothstep(.08,.50,y);
 float c=smax(smax(s,(y-occ(q))*.78,.12),-y-.02,.05);
 float t=sat(-y/1.36),e=pow(max(1.-t*t*t*t,.0),.5);
 float a=smax(se(q-vec2(-.225-.15*t+.13*t*t,0.),max(vec2(mix(.215,.095,t),mix(.40,.17,t))*e,.02),2.2),-y-1.36,.06);t=sat(-y/1.27);e=pow(max(1.-t*t*t*t,.0),.5);
 float b=smax(se(q-vec2(.235+.10*t+.06*t*t,0.),max(vec2(mix(.205,.09,t),mix(.355,.14,t))*e,.02),2.2),-y-1.27,.06),k=smax(se(q,vec2(.428,.40),2.5),-y-.27,.12);
 return smin(c,smax(smin(min(a,b),k,.17),y-.10,.05),.07);}
float inc(vec3 p){float y=p.y,t=sat(y/.92),w=mix(.272,.405,smoothstep(-.02,.66,y))-.02*smoothstep(.7,.95,y),lb=.250+.060*smoothstep(-.05,.30,y)-.200*t*t,li=mix(.265,-.040,smoothstep(.08,.82,y)),zc=(lb-li)*.5,dz=(lb+li)*.5;
 float s=se(vec2(p.x,p.z-zc),vec2(w,dz),mix(2.1,2.9,t));s+=.012*(g1(p.x-.13,.05)+g1(p.x+.13,.05))*smoothstep(.0,.1,p.z-zc)*smoothstep(.25,.7,y);
 s=smax(s,(y-.92+.10*pow(abs(p.x)/w,4.))*.9,.07);t=sat(-y/1.28);float e=pow(max(1.-t*t*t*t,0.),.5),r=se(vec2(p.x,p.z),max(vec2(mix(.272,.105,t),mix(.262,.10,t))*e,.02),2.1);r=smax(r,-y-1.28,.06);return y>0.?s:smin(r,s+max(-y,0.)*2.,.03);}
float A(vec3 p,bool f){return f?inc(p):mol(p);}
void main(){vec3 u=vec3(gl_FragCoord.xy,uZ+.5)/uN;bool f=u.x>.5;u.x=fract(u.x*2.);vec3 p=LO+u*SZ;float e=.012,d=A(p,f);vec3 g=vec3(A(p+vec3(e,0,0),f),A(p+vec3(0,e,0),f),A(p+vec3(0,0,e),f))-d;d/=clamp(length(g)/e,.55,2.5);
 float den=d+mix(.012,f?.075:.125,smoothstep(0.,.36,p.y)),pu;
 if(f){pu=cap(p,vec3(0,.42,.05),vec3(0,-1.17,0),.075,.022);}
 else{vec3 q=(p-vec3(0,.09,0))/vec3(.235,.120,.20);pu=(length(q)-1.)*.14;vec3 m=vec3(abs(p.x),p.y,abs(p.z));pu=smin(pu,cap(m,vec3(.13,.11,.11),vec3(.175,.36,.165),.06,.014),.06);
  pu=smin(pu,min(cap(p,vec3(-.165,.04,0),vec3(-.268,-.62,0),.062,.042),cap(p,vec3(-.268,-.62,0),vec3(-.250,-1.27,0),.042,.018)),.07);pu=smin(pu,min(cap(p,vec3(.175,.04,0),vec3(.292,-.62,0),.062,.042),cap(p,vec3(.292,-.62,0),vec3(.380,-1.18,0),.042,.018)),.07);}
 float n=vn(p*6.3+9.)*.6+vn(p*13.1)*.27+vn(p*27.)*.13;o=vec4(d,den,pu,n);}`;
/* ── 光と材質（どの絵も同じ） ── */
const COM = H + `
uniform sampler3D uV;uniform vec2 uR;uniform vec4 uS;uniform vec3 uCam,uX,uY,uZ,uHT;uniform float uT,uP,uF;uniform vec4 uA[12],uB[12],uC[12];
vec4 vol(vec3 p,float s){vec3 q=(p-LO)/SZ,c=clamp(q,uHT,1.-uHT);vec4 t=textureLod(uV,vec3((c.x+s)*.5,c.yz),0.);t.xyz+=length((q-c)*SZ);return t;}
float tri(float x){return abs(fract(x)-.5)*4.-1.;}
float cap(vec3 p,vec3 a,vec3 b,float r,float s){vec3 q=p-a,d=b-a;float h=sat(dot(q,d)/dot(d,d));return length(q-d*h)-mix(r,s,h);}
float ss(float a,float b){return smoothstep(a,b,uP);}
const vec3 K1=vec3(-.507,.612,.607),K2=vec3(.905,.135,.403),K3=vec3(.40,.42,-.814);
vec3 mA,mE,mC;float mR,mF,mS,mM;   // 色・光る色・透けた時の色・ざらつき・反射・やわらかさ・金属
void M(vec3 a,float r,float f,float s,vec3 c){mA=a;mR=r;mF=f;mS=s;mC=c;mE=vec3(0);mM=0.;}
void enamel(vec3 p,float th){float e=exp(-max(th,0.)*11.);M(mix(vec3(.90,.885,.84),vec3(.86,.735,.52),e*.8),.13,.05,.75,vec3(1.,.90,.74));mA=mix(mA,vec3(.74,.80,.85),smoothstep(.105,.150,th)*.35);mA*=.965+.05*vn(p*vec3(5.,16.,5.));}
void dentin(vec3 p){float l=.5+.5*sin(atan(p.x,p.y-.1)*95.+vn(p*9.)*3.);M(mix(vec3(.84,.65,.37),vec3(.90,.73,.46),l*.55+.45*vn(p*14.)),.42,.04,.6,vec3(1.,.72,.42));}
void pulpM(vec3 p,float hot){float v=smoothstep(.10,.0,abs(vn(p*vec3(13.,5.,13.))-.5));M(mix(vec3(.88,.36,.33),vec3(.62,.10,.14),v*.75),.24,.05,.8,vec3(1.,.35,.25));mE=vec3(1.,.13,.08)*hot;}
void gum(vec3 p,float r){float s=vn(p*38.)*.5+vn(p*17.)*.5;M(mix(vec3(.86,.39,.37),vec3(.66,.13,.15),r)*(.90+.16*s),.23,.045,.9,vec3(1.,.36,.26));}
void bone(vec3 p,float d){float c=abs(vn(p*15.)-.5)*1.5+abs(vn(p*29.+4.)-.5)*.9,h=smoothstep(.17,.36,c)*smoothstep(.030,.10,d);M(mix(vec3(.94,.865,.71),vec3(.70,.43,.31),h),.55,.035,.5,vec3(1.,.75,.5));mA*=1.-.22*h;}
void metal(vec3 c,float r){M(c,r,.6,0.,c);mM=1.;}
float map(vec3 p);
vec3 nor(vec3 p){vec3 n=vec3(0);for(int i=min(0,int(uT));i<4;i++){vec3 e=.5773*(2.*vec3(float(((i+3)>>1)&1),float((i>>1)&1),float(i&1))-1.);n+=e*map(p+e*.0105);}return normalize(n);}
float win(vec3 d,vec3 n,vec2 s,float b){float k=dot(d,n);vec3 u=normalize(cross(n,vec3(0,1,0))),v=cross(u,n);vec2 q=abs(vec2(dot(d,u),dot(d,v))/max(k,.02));q=smoothstep(s+b,s-b,q);return k>0.?q.x*q.y:0.;}
vec3 env(vec3 d,float r){float b=.025+r*1.1,g=1./(1.+r*r*22.);vec3 c=mix(vec3(.010,.022,.028),vec3(.075,.135,.150),smoothstep(-.6-r,.9+r,d.y));c+=win(d,K1,vec2(.50,.34),b)*vec3(1.,.965,.90)*4.4*g;c+=win(d,K2,vec2(.12,.95),b)*vec3(.62,.93,1.)*2.4*g;c+=win(d,K3,vec2(.9,.22),b)*vec3(.35,1.,.86)*2.6*g;return c;}
float shd(vec3 p){float t=.03,r=1.;for(int i=min(0,int(uT));i<15;i++){float d=map(p+K1*t);r=min(r,7.*d/t);t+=clamp(d,.03,.16);if(r<.02||t>2.2)break;}return sat(r);}
vec3 lit(vec3 p,vec3 n,vec3 v){vec3 a=mA,em=mE,sc=mC;float ro=mR,f0=mF,sf=mS,me=mM,o1=0.,w=1.;for(int i=min(0,int(uT))+1;i<5;i++){float h=.045*float(i);o1+=(h-map(p+n*h))*w;w*=.7;}float ao=sat(1.-2.1*o1),s=shd(p+n*.02),nl=dot(n,K1),nv=sat(dot(n,v));
 vec3 df=mix(vec3(max(nl,0.)*s),mix(sc,vec3(1),.35+.65*max(nl,0.))*sat((nl+.5)/1.5)*mix(s,1.,.30),sf);
 vec3 L=df*vec3(.82,.77,.69)+sat(dot(n,K2)*.6+.4)*vec3(.050,.088,.100)*(.4+.6*ao)+pow(sat(dot(n,K3)*.7+.3),2.)*vec3(.06,.24,.21)+mix(vec3(.022,.018,.018),vec3(.060,.082,.090),n.y*.5+.5)*ao;
 vec3 r=reflect(-v,n),e=env(r,ro)*mix(ao,1.,.35)*mix(1.,s*.6+.4,step(0.,dot(r,K1)));float fr=pow(1.-nv,5.)*(1.-ro*.6);
 e=mix(e,e*1.7+vec3(.085,.105,.115)*(1.2+r.y)*ao,me);vec3 c=a*L*(1.-me)*mix(.55,1.,ao)+e*mix(vec3(f0+(1.-f0)*fr),a*(1.+fr*2.),me);return c+em;}
vec3 back(vec2 u){float r=length(u*vec2(.80,1.)-vec2(0,.10));vec3 c=mix(vec3(.020,.060,.066),vec3(.0020,.0050,.0085),smoothstep(.0,1.45,r));float a=u.x*.9+(u.y-1.9)*-.55;c+=vec3(.050,.115,.120)*exp(-a*a*9./(1.+2.2*max(1.4-u.y,0.)))*smoothstep(-1.2,1.3,u.y)*.30;return c;}
vec2 hitb(vec3 o1,vec3 d,vec3 a,vec3 b){vec3 i=1./d,s=(a-o1)*i,t=(b-o1)*i,n=min(s,t),f=max(s,t);return vec2(max(max(n.x,n.y),n.z),min(min(f.x,f.y),f.z));}
`;
/* ── 奥歯の模型：歯3本・歯ぐき・骨。前をけずって、中を見せる ── */
const SPEC = `
#ifndef ZG
#define ZG .17
#endif
#ifndef ZT
#define ZT 9.
#endif
#ifndef DROP
#define DROP 0.
#endif
#ifndef RC
#define RC 1.04
#endif
#ifndef BDROP
#define BDROP DROP
#endif
float gG,gB,gC,gN,gX,gY;vec4 vC,vN;
float rid(vec3 p){vec2 q=abs(vec2(p.z,p.y+RC))-vec2(.60+.030*cos(p.x*5.9),RC-.18)+.30;return length(max(q,0.))+min(max(q.x,q.y),0.)-.30;}
void base(vec3 p){vC=vol(p,0.);bool L=p.x<0.;float s=L?.90:.97;vec3 q=(p-(L?vec3(-1.040,-.015,0.):vec3(1.078,-.02,-.01)))/s;if(L)q.x=-q.x;vN=vol(q,0.);gN=vN.x*s;float dt=min(vC.x,gN);
#ifdef NOTOOTH
 dt=gN;vC.x=9.;
#endif
 float ax=abs(p.x),up=smoothstep(-1.25,-.45,p.y),pa=exp(-pow((ax-.55)/.17,2.));
#ifdef NOTOOTH
 pa*=.35;
#endif
 gG=smax(rid(p-vec3(0,(.12*pa+.105*smoothstep(.22,.03,dt)-.05*smoothstep(.035,.0,dt)-(DROP))*up,0)),ax-1.62,.10);gB=smax(rid(p-vec3(0,(-.15+.08*pa-(BDROP))*up,0))+.105,ax-1.53,.10);
 gG=max(gG,p.z-(ZG));gC=max(vC.x,p.z-(ZT));gX=9.;gY=9.;}
void body(vec3 p,float red){                                 // 歯ぐき・骨・骨と歯のあいだの膜
 float dt=min(vC.x,gN);bool cut=p.z>(ZG)-.004;if(cut&&gB<0.){if(dt<.030)M(vec3(.74,.30,.27),.4,.04,.6,vec3(1.,.4,.3));else bone(p,-gB);}else{gum(p,red);if(cut)mA=mix(mA,vec3(.93,.56,.50),.45);}}
void toothM(vec3 p,vec4 v,float hot){bool cut=p.z>(ZT)-.004;if(cut){if(v.z<0.)pulpM(p,hot);else if(v.y<0.)dentin(p);else enamel(p,.12);if(cut&&v.z>=0.&&v.y>=0.){mA*=vec3(.97,1.,1.03);mS=.5;}}else if(p.y>.0-.02*sin(p.x*9.))enamel(p,v.y);else M(mix(vec3(.88,.76,.55),vec3(.80,.64,.42),vn(p*11.)),.40,.04,.6,vec3(1.,.8,.5));}
void nbM(vec3 p){vec4 v=vN;if(p.y>-.015)enamel(p,v.y);else M(mix(vec3(.88,.76,.55),vec3(.80,.64,.42),vn(p*11.)),.40,.04,.6,vec3(1.,.8,.5));}
#define BA vec3(-1.68,-1.95,-.72)
`;
const KINDS = {
  healthy: ['SPEC', `#define ZG 9.
#define RC .70
`, `#define BB vec3(1.68,.84,.72)
float map(vec3 p){base(p);return min(min(gG,gC),gN)*.88;}
vec3 surf(vec3 p){if(gG<min(gC,gN))body(p,0.);else if(gC<gN)toothM(p,vC,0.);else nbM(p);return vec3(0);}`],
  caries: ['SPEC', `#define ZT .0
#define ZG .0
`, `#define BB vec3(1.68,.84,.72)
float cv(vec3 p){float k=vC.y<0.?.82:1.35;return (length((p-vec3(.02,.67-.10*uP,0.))*vec3(k,1.,1.55))-mix(.03,.41,uP)+(vC.w-.5)*.20)*.62;}
float map(vec3 p){base(p);gX=cv(p);gC=max(gC,-gX);return min(min(gG,gC),gN)*.86;}
vec3 surf(vec3 p){if(gG<min(gC,gN))body(p,0.);else if(gC<gN){toothM(p,vC,ss(.55,1.)*(.35+.25*sin(uT*5.)));float b=exp(-max(gX,0.)*13.)*step(0.,vC.z);mA=mix(mA,mix(vec3(.30,.155,.055),vec3(.075,.040,.022),exp(-max(gX,0.)*42.)),b);mR=mix(mR,.55,b);}else nbM(p);return vec3(0);}`],
  filling: ['SPEC', `#define ZT .0
#define ZG .0
`, `#define BB vec3(1.68,1.75,.72)
float map(vec3 p){base(p);vec3 q=abs(p-vec3(.02,.80,0))-vec3(.24-.05*(.9-p.y),.40,.30)+.07;float c=length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-.07,l=mix(.44,.82,ss(.05,.85));gX=max(max(c+.004,p.y-l),vC.x);gX=max(gX,p.z-(ZT));gC=max(gC,-c);
 gY=cap(p,vec3(.10,1.02+.5*ss(.88,1.),.16),vec3(.42,1.72+.5*ss(.88,1.),.42),.085,.085);return min(min(min(gG,gC),gN),min(gX,gY))*.86;}
vec3 surf(vec3 p){float bl=ss(.10,.2)*(1.-ss(.84,.92))*(.6+.4*sin(uT*3.));if(gX<min(gC,min(gN,min(gG,gY)))){M(vec3(.94,.925,.88),.12,.05,.8,vec3(1.,.95,.85));mA*=.96+.05*step(.5,fract(p.y*11.));mE=vec3(.05,.35,1.)*bl*.9;}else if(gY<min(gG,min(gC,gN))){M(vec3(.10,.12,.14),.2,.05,0.,vec3(1));mE=vec3(.10,.45,1.)*bl*smoothstep(1.12,1.0,p.y)*7.;}else if(gG<min(gC,gN))body(p,0.);else if(gC<gN)toothM(p,vC,0.);else nbM(p);mE+=vec3(.03,.18,.55)*bl*exp(-length(p-vec3(.05,.72,.1))*4.);return vec3(0);}`],
  crown: ['SPEC', ``, `#define BB vec3(1.68,1.95,.72)
float up(){return (1.-ss(.25,.78))*1.02;}
float map(vec3 p){base(p);float pr=max(max(vC.y+.030,p.y-.47),p.y<.03?vC.x+.008:-9.);gC=smax(pr,-9.,.01);float u=up();vec3 q=p-vec3(0,u,0);float a=u*.16;q.xy=mat2(cos(a),-sin(a),sin(a),cos(a))*q.xy;vec4 w=vol(q,0.);gX=smax(smax(w.x,-(w.y-.004),.012),.045-q.y,.02);gX=max(gX,-max(w.y,q.y-.52));gY=w.y;return min(min(min(gG,gC),gN),gX)*.84;}
vec3 surf(vec3 p){if(gX<min(gG,min(gC,gN))){enamel(p,.12);mA=vec3(.945,.935,.905);mR=.075;mF=.065;float k=ss(.74,.80)*(1.-ss(.84,.99));mE=vec3(.5,.95,.9)*k*pow(sat(1.-abs(p.y-.1-1.1*ss(.76,.96))*6.),2.);}else if(gG<min(gC,gN))body(p,0.);else if(gC<gN){if(p.y>.0){dentin(p);mR=.30;}else toothM(p,vC,0.);}else nbM(p);return vec3(0);}`],
  silver: ['SPEC', ``, `#define BB vec3(1.68,1.95,.72)
float up(){return (1.-ss(.25,.78))*1.02;}
float map(vec3 p){base(p);float pr=max(max(vC.y+.030,p.y-.47),p.y<.03?vC.x+.008:-9.);gC=smax(pr,-9.,.01);float u=up();vec3 q=p-vec3(0,u,0);float a=u*.16;q.xy=mat2(cos(a),-sin(a),sin(a),cos(a))*q.xy;vec4 w=vol(q,0.);gX=smax(smax(w.x,-(w.y-.004),.012),.045-q.y,.02);gX=max(gX,-max(w.y,q.y-.52));return min(min(min(gG,gC),gN),gX)*.84;}
vec3 surf(vec3 p){if(gX<min(gG,min(gC,gN))){metal(vec3(.80,.81,.80),.15);mE=vec3(.5,.95,.9)*ss(.74,.80)*(1.-ss(.84,.99))*pow(sat(1.-abs(p.y-.1-1.1*ss(.76,.96))*6.),2.);}else if(gG<min(gC,gN))body(p,0.);else if(gC<gN){if(p.y>.0){dentin(p);mR=.30;}else toothM(p,vC,0.);}else nbM(p);return vec3(0);}`],
  root: ['SPEC', `#define ZT .0
#define ZG .0
`, `#define BB vec3(1.68,1.9,.72)
float dep(){return mix(.75,-1.35,ss(.14,.52));}
float map(vec3 p){base(p);float ac=max(cap(p,vec3(0,.05,0),vec3(0,1.1,0),.145,.19),.02-p.y);float em=max(min(vC.z,ac),dep()-p.y);gC=max(gC,-em);float gp=mix(-1.35,.16,ss(.58,.80));gX=max(max(max(vC.z+.003,p.y-gp),p.z-(ZT)),vC.x);float rs=mix(.10,.80,ss(.84,.96));gX=min(gX,max(max(max(max(ac+.004,p.y-rs),.13-p.y),p.z-(ZT)),vC.x+.002));
 float y=dep()+1.27,k=ss(.10,.14)*(1.-ss(.52,.57));vec3 q=p-vec3(0,max(y,0.)+(1.-k)*1.2,0);gY=min(min(cap(q,vec3(-.250,-1.25,.0),vec3(-.268,-.62,.0),.010,.018),cap(q,vec3(-.268,-.62,0),vec3(-.10,.60,.0),.018,.026)),max(length(vec2(q.x+.075,q.z))-.075,abs(q.y-.78)-.17));gY=max(gY,k>.01?-9.:9.);return min(min(min(gG,gC),gN),min(gX,gY))*.84;}
vec3 surf(vec3 p){if(gY<min(gX,min(gC,min(gG,gN)))){float t=max(dep()+1.27,0.);if(p.y-t>.60){M(vec3(.98,.76,.12),.25,.05,.3,vec3(1));}else metal(vec3(.80,.83,.86)*(.75+.25*step(.5,fract(p.y*16.+atan(p.z,p.x)*.32))),.22);}else if(gX<min(gC,min(gG,gN))){if(p.y<.17)M(vec3(.95,.45,.30),.33,.05,.6,vec3(1.,.5,.3));else{M(vec3(.94,.92,.87),.14,.05,.8,vec3(1));}}else if(gG<min(gC,gN))body(p,0.);else if(gC<gN){toothM(p,vC,(1.-ss(.14,.50))*(.45+.35*sin(uT*5.)));if(vC.z<.012&&p.z<(ZT)-.004){dentin(p);mA*=.55;}}else nbM(p);return vec3(0);}`],
  implant: ['SPEC', `#define ZG .0
#define NOTOOTH
`, `#define BB vec3(1.68,2.2,.72)
float map(vec3 p){base(p);float a=1.-ss(.03,.42),b=1.-ss(.46,.64),c=1.-ss(.68,.92);vec3 q=p-vec3(0,-.20+a*1.55,0);float t=sat(-q.y/1.05),r=mix(.185,.120,t*t),h=abs(fract(q.y*8.4-atan(q.z,q.x)/6.2832-a*13.)-.5)*2.,s=(length(q.xz)-r-.044*smoothstep(.20,.80,h)*smoothstep(.03,.10,t))*.72;s=smax(s,max(q.y,-q.y-1.05),.03);gX=min(s,9.);
 vec3 k=p-vec3(0,-.20+b*1.45,0);float ab=smax(length(k.xz)-mix(.165,.115,smoothstep(.12,.55,k.y))-.03*smoothstep(.10,.0,abs(k.y-.13)),abs(k.y-.30)-.31,.03);gY=b>.995?9.:ab;vec4 w=vol(p-vec3(0,c*1.35,0),0.);vC=w;vC.x=smax(w.x,-(p.y-c*1.35)-.03,.05);gC=c>.995?9.:vC.x;
 float ho=max(length(p.xz)-.20,-1.27-p.y);gG=max(gG,-ho);return min(min(min(gG,gC),gN),min(gX,gY))*.82;}
vec3 surf(vec3 p){if(gX<min(gY,min(gC,min(gG,gN))))metal(vec3(.70,.735,.77),.27);else if(gY<min(gC,min(gG,gN)))metal(vec3(.93,.80,.52),.20);else if(gC<min(gG,gN)){enamel(p,.12);mA=vec3(.94,.93,.90);mR=.09;}else if(gG<gN){bool cut=p.z>-.004;if(cut&&gB<0.)bone(p,-gB);else{gum(p,0.);if(cut)mA=mix(mA,vec3(.93,.56,.50),.45);}}else nbM(p);return vec3(0);}`],
  scaling: ['SPEC', `#define ZG 9.
#define RC .70
`, `#define BB vec3(1.68,1.5,1.4)
float fx(){return mix(-1.55,1.65,ss(.10,.86));}
float map(vec3 p){base(p);float dt=min(vC.x,gN),n=min(vC.x,gN)==gN?vN.w:vC.w;gX=(dt-.050*smoothstep(.13,.0,abs(p.y-.115-.05*sin(p.x*7.)))*smoothstep(.16,.50,n+.12)*smoothstep(-.06,.10,p.x-fx()))*.8;vec3 a=vec3(fx(),.17+.03*sin(uT*3.),.57);float v=.006*sin(uT*70.);a.x+=v;gY=min(cap(p,a,a+vec3(.10,.17,.10),.012,.022),cap(p,a+vec3(.10,.17,.10),a+vec3(.48,.86,.62),.024,.085));return min(min(min(gG,gC),gN),min(gX,gY))*.84;}
vec3 surf(vec3 p){float dt=min(vC.x,gN);if(gY<min(gX,min(gG,dt)))metal(vec3(.80,.83,.87),.16);else if(gG<min(gX,dt)){body(p,.45*smoothstep(-.1,.2,p.x-fx()));}else{bool t=gX<dt-.004;if(gC<gN)toothM(p,vC,0.);else nbM(p);if(t){M(mix(vec3(.80,.63,.30),vec3(.50,.33,.13),vn(p*21.)),.62,.03,.3,vec3(1.,.8,.4));}else{float s=exp(-pow((p.x-fx()+.10)*7.,2.));mE+=vec3(.45,.75,.75)*s*.16*step(0.,p.y);}}return vec3(0);}`],
  perio: ['SPEC', `#define DROP (.40*uP+.05*uP*sin(p.x*3.+1.))
#define BDROP (.62*uP+.10*uP*sin(p.x*4.1))
`, `#define BB vec3(1.68,.84,.72)
float map(vec3 p){base(p);float dt=min(vC.x,gN),n=gN<vC.x?vN.w:vC.w;gX=(dt-.045*uP*smoothstep(.20,.0,abs(p.y+.14*uP-.05))*smoothstep(.16,.50,n+.1))*.8;return min(min(min(gG,gC),gN),gX)*.84;}
vec3 surf(vec3 p){float dt=min(vC.x,gN);if(gG<min(gX,dt)){body(p,uP);}else{bool t=gX<dt-.004;if(gC<gN)toothM(p,vC,0.);else nbM(p);if(t)M(mix(vec3(.82,.68,.36),vec3(.46,.32,.14),vn(p*21.)),.62,.03,.3,vec3(1.,.8,.4));}return vec3(0);}`],
  /* ── 題名：ひびの入った、大きな歯 ── */
  crack: ['', ``, `#define BA vec3(-.98,-1.52,-.86)
#define BB vec3(.98,1.22,.86)
vec4 vC;float gC,gX,gF,gO,gT;
float ck(vec3 p){float z=p.y*1.45+p.z*.62;return p.x-.085*tri(z*.9+.1)-.042*tri(z*2.3+.37)-.016*tri(z*5.9+p.z*2.)-.10*(p.y-.3)+.02;}
float map(vec3 p){gT=mix(.80,-1.30,smoothstep(0.,1.,uP));gF=ck(p);gO=(.012+.075*uP)*smoothstep(gT,.95,p.y)*step(.001,uP);vec3 q=p;q.x-=sign(gF)*gO;vC=vol(q,0.);gC=max(vC.x,(gO-abs(gF))*.72);
 gX=9.;for(int i=0;i<6;i++){float k=float(i),a=k*2.4+.6;vec3 c=vec3(.03+.34*sin(a)*(.5+.5*fract(k*.37)),.76+.10*fract(k*.61)+uP*(.06+.17*fract(k*.77))+.018*sin(uT*.7+k*2.),.22*cos(a*1.3));vec3 r=p-c;float t=uT*(.22+.1*fract(k*.3))+k;r.xz=mat2(cos(t),-sin(t),sin(t),cos(t))*r.xz;r.xy=mat2(cos(k+t*.6),-sin(k+t*.6),sin(k+t*.6),cos(k+t*.6))*r.xy;float s=(.018+.046*fract(k*.53+.2)*fract(k*.53+.2)+.008*fract(k*.7))*smoothstep(.10,.55,uP)+.0001;vec3 b=abs(r);gX=min(gX,max(max(b.x-s,b.y-s*.62),max(b.z-s*.8,(b.x+b.y*1.3+b.z-s*1.55)*.55)));}
 return min(gC,gX)*.80;}
vec3 surf(vec3 p){float e=abs(gF)-gO;if(gX<gC){enamel(p,.12);mE=vec3(1.,.30,.16)*.10;return vec3(0);}bool in_=e<.012&&vC.x<-.010&&p.y>gT-.05;if(in_){float d=-vC.x;if(vC.y>0.)enamel(p,.05);else dentin(p);mR=.5;mE=vec3(1.,.235,.105)*(1.2+6.*smoothstep(.02,.34,d))*(.86+.14*sin(uT*1.7));return vec3(0);}
 if(p.y>-.015*sin(p.x*9.))enamel(p,vC.y);else{M(mix(vec3(.87,.75,.54),vec3(.77,.60,.38),vn(p*vec3(9.,3.,9.))),.34,.045,.7,vec3(1.,.8,.5));}
 float on=smoothstep(gT-.02,gT+.25,p.y)*step(.001,uP);mE+=vec3(1.,.27,.12)*on*(.55*exp(-max(e,0.)*26.)+.16*exp(-max(e,0.)*7.));
 float l=0.;for(int i=0;i<5;i++){float k=float(i),s=fract(k*.5)>.2?1.:-1.,x=gF*s;float yy=.50-k*.215+x*(.55-.30*fract(k*.7))*(fract(k*.33)>.3?1.:-.7)+.030*tri(x*4.+k*.3)+.012*tri(x*11.+k);l=max(l,smoothstep(.0085,.0015,abs(p.y-yy)*.9)*step(0.,x)*smoothstep(.16+.40*uP*fract(k*.41+.4),.05,x)*smoothstep(gT,gT+.3,p.y));}
 mA=mix(mA,vec3(.34,.20,.13),l*.85*ss(.05,.4));mE+=vec3(1.,.25,.1)*l*.10*uP;return vec3(0);}`],
};
/* ── 歯ならび（前から見た形） ── */
const ARCH = `
vec4 T1;float dT,dS;int i1,i2,i3;
vec4 th(vec3 p,int i){vec4 a=uA[i],b=uB[i],c=uC[i];vec3 q=p-vec3(a.x,b.w,a.y);float k=cos(a.z),s=sin(a.z);q.xz=mat2(k,s,-s,k)*q.xz;k=cos(b.z);s=sin(b.z);q.xy=mat2(k,-s,s,k)*q.xy;q/=c.xyz;float ty=b.x;if(ty>1.5){q.y+=abs(q.x)*.42*smoothstep(.25,.9,q.y);ty=1.;}vec4 v=vol(q,ty);v.xyz*=min(c.x,min(c.y,c.z));return v;}
void near(vec3 p){float a=99.,b=99.,c=99.;i1=0;i2=1;i3=2;for(int i=0;i<12;i++){vec2 d=p.xz-uA[i].xy;float q=dot(d,d);if(q<a){c=b;i3=i2;b=a;i2=i1;a=q;i1=i;}else if(q<b){c=b;i3=i2;b=q;i2=i;}else if(q<c){c=q;i3=i;}}}
float teeth(vec3 p){vec4 a=th(p,i1),b=th(p,i2);T1=a.x<b.x?a:b;return max(smin(a.x,b.x,.004),-p.y-.20);}
float band(vec3 p){vec2 r=vec2(1.40,1.95),q=vec2(p.x,p.z+.75);float a=length(q/r),b=length(q/(r*r));return length(vec2(a*(a-1.)/max(b,.001),max(-.06-p.z,0.)));}
float papi(vec3 p){vec2 a=uA[i1].xy,b=uA[i2].xy,d=b-a;float h=dot(p.xz-a,d)/max(dot(d,d),.0001);return smoothstep(.22,.50,h);}
`;
Object.assign(KINDS, {
  whitening: ['ARCH', ``, `#define BA vec3(-1.75,-1.0,-.60)
#define BB vec3(1.75,1.0,1.62)
float gG;
float map(vec3 p){p.y=-p.y;near(p);dT=teeth(p);float b=band(p),lf=.075*papi(p)+.055*smoothstep(.12,.01,dT);vec2 q=abs(vec2(b+.013*papi(p)*smoothstep(.05,-.25,p.y),p.y+.36-lf*.5))-vec2(.245,.33+lf*.5)+.17;gG=length(max(q,0.))+min(max(q.x,q.y),0.)-.17;return min(dT,gG)*.80;}
vec3 surf(vec3 p){vec3 q=vec3(p.x,-p.y,p.z);if(gG<dT)gum(p,0.);else{enamel(p,T1.y*1.6);float x=sat((ss(.08,.92)*3.9-1.95-p.x)*2.4);mA=mix(mix(vec3(.80,.685,.44),vec3(.72,.57,.32),smoothstep(.30,.0,q.y)),mix(vec3(.955,.955,.94),vec3(.93,.90,.84),smoothstep(.20,.0,q.y)),x);mR=mix(.24,.09,x);float l=exp(-pow((p.x-ss(.08,.92)*3.9+1.95)*4.2,2.))*step(.001,uP)*(1.-ss(.92,.97));mE=vec3(.16,.50,1.)*l*.9;}return vec3(0);}`],
  aligner: ['ARCH', `#define SHELL
`, `#define BA vec3(-1.75,-1.45,-.60)
#define BB vec3(1.75,1.0,1.68)
float gG;
float map(vec3 p){p.y=-p.y;near(p);dT=teeth(p);float b=band(p),lf=.075*papi(p)+.055*smoothstep(.12,.01,dT);vec2 q=abs(vec2(b+.013*papi(p)*smoothstep(.05,-.25,p.y),p.y+.36-lf*.5))-vec2(.245,.33+lf*.5)+.17;gG=length(max(q,0.))+min(max(q.x,q.y),0.)-.17;return min(dT,gG)*.80;}
float shell(vec3 p){float u=(1.-ss(.02,.22))*.62;p.y=-(p.y+u);near(p);float d=smin(smin(th(p,i1).x,th(p,i2).x,.13),th(p,i3).x,.13);return smax(d-.034,.040-p.y,.02)*.80;}
vec3 surf(vec3 p){if(gG<dT)gum(p,0.);else{enamel(p,T1.y*1.6);mA=mix(mA,vec3(.93,.91,.86),.5);}return vec3(0);}`],
  denture: ['ARCH', ``, `#define BA vec3(-1.75,-1.15,-.60)
#define BB vec3(1.75,1.75,1.62)
float gG,gD;
float map(vec3 p){near(p);float b=band(p);vec2 q=abs(vec2(b,p.y+.80+.03*sin(p.x*5.)))-vec2(.27,.42)+.24;gG=length(max(q,0.))+min(max(q.x,q.y),0.)-.24;float u=(1.-ss(.12,.72))*.95;vec3 r=p-vec3(0,u,0);dT=teeth(r);float lf=.06*papi(r)+.05*smoothstep(.12,.01,dT);q=abs(vec2(b,r.y+.27-lf*.5))-vec2(.295,.27+lf*.5)+.17;gD=length(max(q,0.))+min(max(q.x,q.y),0.)-.17;vec2 g=abs(vec2(b,r.y+.80))-vec2(.262,.42)+.24;gD=smax(gD,-(length(max(g,0.))+min(max(g.x,g.y),0.)-.24-.012),.02);return min(min(dT,gG),gD)*.80;}
vec3 surf(vec3 p){if(gG<min(dT,gD))gum(p,.12);else if(gD<dT){gum(p,0.);mA=vec3(.93,.44,.44)*(.95+.08*vn(p*26.));mR=.11;mF=.06;mS=.6;}else{enamel(p,T1.y*1.6);mA=mix(mA,vec3(.94,.92,.86),.6);mR=.10;}return vec3(0);}`],
});
export const KS = Object.keys(KINDS);
export function frag(k) {
  const [b, d, m] = KINDS[k]; return COM.replace('precision highp float;', `precision highp float;\n#define K_${k}\n`) + d + (b === 'SPEC' ? SPEC : b === 'ARCH' ? ARCH : '') + m + `
void main(){vec2 u=(gl_FragCoord.xy*2.-uR)/uR.y*uS.z-uS.xy*uS.z;vec3 rd=normalize(uX*u.x*uF+uY*u.y*uF+uZ),c=back(u);vec2 b=hitb(uCam,rd,BA,BB);
#ifdef K_crack
 c+=vec3(.55,.13,.055)*uP*exp(-dot(u-vec2(0,.12),u-vec2(0,.12))*3.2)*.20;
 for(int i=0;i<3;i++){float k=float(i);vec2 q=u*(5.+k*3.)+vec2(k*3.7+uT*.02,uT*(.05+.03*k));vec2 g=floor(q);float r=h3(vec3(g,k+3.));vec2 f=fract(q)-.5-(vec2(h3(vec3(g,k+9.)),r)-.5)*.6;c+=vec3(.55,.85,.80)*smoothstep(.07,.0,length(f))*step(.72,r)*(.10+.10*sin(uT*(.4+r)+r*40.));}
#endif
 float gl=0.;if(b.y>max(b.x,0.)){float t=max(b.x,0.)+.002;float d=1.;bool h=false;for(int i=min(0,int(uT));i<96;i++){vec3 p=uCam+rd*t;d=map(p);if(d<.0009*t){h=true;break;}t+=d;
#ifdef K_crack
  gl+=exp(-max(abs(gF)-gO,0.)*16.)*exp(-abs(vC.x)*9.)*min(d,.1)*smoothstep(gT,gT+.35,p.y);
#endif
  if(t>b.y)break;}
 if(h){for(int i=min(0,int(uT));i<3;i++)t+=map(uCam+rd*t);vec3 p=uCam+rd*t,n=nor(p);map(p);surf(p);c=lit(p,n,-rd);}
#ifdef SHELL
 float s=max(b.x,0.)+.002;bool k=false;for(int i=min(0,int(uT));i<72;i++){float e=shell(uCam+rd*s);if(e<.0022*s){k=true;break;}s+=e;if(s>b.y||(h&&s>t))break;}
 if(k){for(int i=min(0,int(uT));i<2;i++)s+=shell(uCam+rd*s);vec3 p=uCam+rd*s,n=vec3(0);for(int i=min(0,int(uT));i<4;i++){vec3 e=.5773*(2.*vec3(float(((i+3)>>1)&1),float((i>>1)&1),float(i&1))-1.);n+=e*shell(p+e*.0105);}n=normalize(n);float f=.05+.95*pow(1.-sat(dot(n,-rd)),3.);c=c*mix(vec3(.90,.98,1.),vec3(.55,.80,.88),f)+env(reflect(rd,n),.16)*(f*.55+.09)+vec3(.05,.14,.16)*f;}
#endif
 }
#ifdef K_crack
 c+=vec3(1.,.26,.10)*gl*uP*.9;
#endif
 o=vec4(c,1.);}`;
}
/* ── 仕上げ：にじみ・ふちのなめらかさ・色 ── */
export const POST = H + `
uniform sampler2D uI;uniform vec2 uR,uW;uniform float uFd,uT,uBl;
vec3 T(vec2 p){vec3 c=texture(uI,p).rgb*1.04;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);return c;}
float L(vec3 c){return dot(c,vec3(.299,.587,.114));}
void main(){vec2 u=gl_FragCoord.xy/uW,e=1./uR;vec3 m=T(u);float a=L(T(u+vec2(-e.x,-e.y)*.5)),b=L(T(u+vec2(e.x,-e.y)*.5)),c=L(T(u+vec2(-e.x,e.y)*.5)),d=L(T(u+vec2(e.x,e.y)*.5)),k=L(m),lo=min(k,min(min(a,b),min(c,d))),hi=max(k,max(max(a,b),max(c,d)));
 vec2 q=vec2((c+d)-(a+b),(a+c)-(b+d));float r=max((a+b+c+d)*.03,.004);q=clamp(q/(min(abs(q.x),abs(q.y))+r),-6.,6.)*e;vec3 A=.5*(T(u+q*(1./3.-.5))+T(u+q*(2./3.-.5))),B=A*.5+.25*(T(u-q*.5)+T(u+q*.5));float l=L(B);vec3 x=(l<lo||l>hi)?A:B;
 vec3 g=vec3(0);if(uBl>.5){for(int i=2;i<6;i++){float s=exp2(float(i))*.75;vec2 w=e*s;g+=max((textureLod(uI,u+vec2(w.x,w.y*.4),float(i)).rgb+textureLod(uI,u+vec2(-w.x*.4,w.y),float(i)).rgb+textureLod(uI,u+vec2(-w.x,-w.y*.4),float(i)).rgb+textureLod(uI,u+vec2(w.x*.4,-w.y),float(i)).rgb)*.25-.55,0.);}x+=g*.085*(1.-x*.6);}
 x=pow(max(x,0.),vec3(.4545));vec2 v=u-.5;x*=1.-dot(v,v)*.55;x+=(fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))-.5)/160.;o=vec4(x*uFd,1.);}`;
