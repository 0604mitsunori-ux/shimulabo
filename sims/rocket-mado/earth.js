// ロケットの窓：地球（海・陸・雲・街明かり・空気の層）を、高さ数十mから400kmまで1つの計算で描く
// 画面の1点ごとに「目線が地球のどこに当たるか」を球の式で求め、そこを塗る。空気の色は先に小さな表（LUT）へ計算しておく
import { THREE, V3, NOISE, fs, pass, noiseTex, clamp, lerp } from '../../assets/cine/core.js';
import { sunThrough, skyColor } from '../../assets/cine/sky.js';
export const R = 6360, EXT = 2400, D2R = Math.PI / 180;
export const SITE = { lat: 30.4, lon: 130.97 };                       // 発射場（日本の南の島のあたり・想像）
const C0 = { lat: 33, lon: 136 };                                     // 地図のまんなか
const basis = (lat, lon) => { const a = lat * D2R, o = lon * D2R, up = V3(Math.cos(a) * Math.cos(o), Math.sin(a), -Math.cos(a) * Math.sin(o)), e = V3(-Math.sin(o), 0, -Math.cos(o)), s = V3().crossVectors(e, up); return { e, up, s }; };   // e=東 up=上 s=南
const B0 = basis(C0.lat, C0.lon);
export function toMap(lat, lon) { const u = basis(lat, lon).up, x = u.dot(B0.e), z = u.dot(B0.s), y = u.dot(B0.up), r = Math.hypot(x, z), k = r > 1e-9 ? Math.atan2(r, y) / r * R : R; return [x * k, z * k]; }
// 発射場から、方角 brg（度・北=0）へ dist km 進んだ場所
export function travel(lat, lon, brg, dist) { const a = dist / R, p = lat * D2R, b = brg * D2R, la = Math.asin(Math.sin(p) * Math.cos(a) + Math.cos(p) * Math.sin(a) * Math.cos(b)); return { lat: la / D2R, lon: lon + Math.atan2(Math.sin(b) * Math.sin(a) * Math.cos(p), Math.cos(a) - Math.sin(p) * Math.sin(la)) / D2R }; }
// 太陽の向き（その場所の 東・上・南）。noonLon=いま太陽がまっすぐ上にある経度。春分のころ（太陽は赤道の真上）とする
export function sunAt(lat, lon, noonLon, decl = 0) { const s = basis(decl, noonLon).up, b = basis(lat, lon); return V3(s.dot(b.e), s.dot(b.up), s.dot(b.s)); }
export const horizonKm = h => Math.sqrt(h * (2 * R + h)), dip = h => Math.acos(R / (R + h));

const ATM = `const float RG=6360.,RA=6460.;const vec3 BR=vec3(5.802e-3,13.558e-3,33.1e-3),OZ=vec3(.65e-3,1.881e-3,.085e-3);
float hit(vec3 o,vec3 d,float r){float b=dot(o,d),c=dot(o,o)-r*r,h=b*b-c;return h<0.?-1.:-b+sqrt(h);}
float hitN(vec3 o,vec3 d,float r){float b=dot(o,d),c=dot(o,o)-r*r,h=b*b-c;if(h<0.)return -1.;h=sqrt(h);return -b-h;}
vec3 dens(float h){return vec3(exp(-h/8.),exp(-h/1.2),max(0.,1.-abs(h-25.)/15.));}
vec3 ext(vec3 o,float tu){return exp(-(BR*o.x+vec3(4.44e-3*tu)*o.y+OZ*o.z));}
vec3 toSun(vec3 p,vec3 s,float tu){if(hitN(p,s,RG-2.)>0.)return vec3(0.);float L=hit(p,s,RA);vec3 o=vec3(0.);float a=0.;for(int i=0;i<8;i++){float b=float(i+1)/8.;b*=b;float m=(a+b)*.5*L,w=(b-a)*L;o+=dens(length(p+s*m)-RG)*w;a=b;}return ext(o,tu);}
`;
// 空気の表：a=緑の光がどれだけ通りぬけるか
const LUTF = `uniform vec3 s;uniform float alt,tu,hor;${ATM}
vec4 scat(vec3 o,vec3 d,vec3 s){float t0=0.;if(length(o)>RA){t0=hitN(o,d,RA);if(t0<0.)return vec4(0.,0.,0.,1.);}
float t1=hit(o,d,RA),g=hitN(o,d,RG);bool gr=g>0.;if(gr)t1=g;if(t1<=t0)return vec4(0.,0.,0.,1.);float L=t1-t0;vec3 od=vec3(0.),R=vec3(0.),M=vec3(0.),S=vec3(0.);float a=0.;bool out_=length(o)>RG+45.;
for(int i=0;i<40;i++){float b=float(i+1)/40.;if(gr){if(out_)b=1.-(1.-b)*(1.-b);else b=mix(b,b*b*(3.-2.*b),.6);}else if(!out_)b*=b;else{b=.5+.5*sign(b-.5)*pow(abs(b*2.-1.),1.5);}
float m=t0+(a+b)*.5*L,w=(b-a)*L;vec3 p=o+d*m,k=dens(length(p)-RG)*w;vec3 oh=od+k*.5;od+=k;vec3 T=ext(oh,tu),q=toSun(p,s,tu)*T;R+=q*k.x;M+=q*k.y;float sv=smoothstep(-.18,.35,dot(normalize(p),s));S+=T*(BR*k.x+vec3(3.996e-3*tu)*k.y)*sv*sv*vec3(.55,.72,1.);a=b;}
float c=dot(d,s),gg=.8;float pr=.0596831*(1.+c*c),pm=.0795775*(1.-gg*gg)/pow(1.+gg*gg-2.*gg*c,1.5);return vec4((R*BR*pr+M*3.996e-3*tu*pm)*20.+S*.62,ext(od,tu).g);}
void main(){float az=vUv.x*3.14159265,v=(vUv.y-.5)*2.,e=hor+sign(v)*v*v*1.5708;vec3 d=vec3(cos(az)*cos(e),sin(e),sin(az)*cos(e)),sv=vec3(sqrt(max(0.,1.-s.y*s.y)),s.y,0.);gl_FragColor=scat(vec3(0.,RG+alt,0.),d,sv);}`;

// 立体の雑音（くり返せる）。r=もこもこ g=こまかい b=さらにこまかい
const VOL = `uniform float z;
float hs(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
vec3 h3(vec3 p){return vec3(hs(p),hs(p+17.3),hs(p+41.7));}
float vn(vec3 x,float p){vec3 i=floor(x),f=fract(x);f=f*f*f*(f*(f*6.-15.)+10.);
#define H(a,b,c) hs(mod(i+vec3(a,b,c),p))
return mix(mix(mix(H(0,0,0),H(1,0,0),f.x),mix(H(0,1,0),H(1,1,0),f.x),f.y),mix(mix(H(0,0,1),H(1,0,1),f.x),mix(H(0,1,1),H(1,1,1),f.x),f.y),f.z);}
float wo(vec3 x,float p){vec3 i=floor(x),f=fract(x);float m=1.;for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)for(int c=-1;c<=1;c++){vec3 g=vec3(a,b,c);vec3 r=g+h3(mod(i+g,p))-f;m=min(m,dot(r,r));}return 1.-sqrt(m);}
void main(){vec3 u=vec3(vUv,z);float pf=vn(u*4.,4.)*.5+vn(u*8.,8.)*.28+vn(u*16.,16.)*.15+vn(u*32.,32.)*.07;float w1=wo(u*4.,4.)*.6+wo(u*8.,8.)*.28+wo(u*16.,16.)*.12;float w2=wo(u*8.,8.)*.55+wo(u*16.,16.)*.3+wo(u*32.,32.)*.15;gl_FragColor=vec4(clamp(pf*.45+w1*.62-.08,0.,1.),w2,vn(u*24.,24.)*.6+vn(u*48.,48.)*.4,1.);}`;

// 雲の天気図：広い範囲を1回だけ計算しておく。r=こさ gb=かたむき（光の当たり方に使う）
const WX = `uniform vec2 ce,jp;uniform float ex,px;${NOISE}float rg(vec2 p){float a=.5,s=0.;for(int i=0;i<4;i++){float n=1.-abs(n2(p)*2.-1.);s+=a*n*n;p=mat2(1.6,1.2,-1.2,1.6)*p+5.1;a*=.5;}return s;}
float W(vec2 q){vec2 u=vec2(fbm2(q/760.+3.),fbm2(q/760.+19.))-.48;vec2 p=q+u*760.;float w=fbm2(p/900.+7.);float fr=rg(vec2(p.x*.8+p.y*.6,(p.y*.8-p.x*.6)*2.1)/1500.+2.);float m=smoothstep(.22,.76,fbm2((q+u*200.)/118.)),k=rg(q/58.+w*2.),f=smoothstep(.22,.76,fbm2(mat2(.8,.6,-.6,.8)*(q+u*90.)/27.+9.));w=smoothstep(.18,.80,w);float c=w*.60+fr*.30+(m-.5)*.44+(f-.5)*.34+(k-.42)*.26*smoothstep(.75,.35,w)+.20;vec2 j=q-jp;c-=.15*exp(-dot(j,j)/(620.*620.));return c;}
void main(){vec2 q=ce+(vUv-.5)*2.*ex*vec2(1.,-1.);float e=2.*ex*px,a=W(q),b=W(q+vec2(e*1.5,0.)),c=W(q+vec2(0.,e*1.5));gl_FragColor=vec4(a,(b-a)/(e*1.5),(c-a)/(e*1.5),1.);}`;
const DET = `uniform sampler2D t;float f(vec2 u){vec4 a=texture2D(t,u);return a.g*.6+a.a*.4;}void main(){float e=1./512.;float a=f(vUv);gl_FragColor=vec4(a,f(vUv+vec2(e,0.))-f(vUv-vec2(e,0.)),f(vUv+vec2(0.,e))-f(vUv-vec2(0.,e)),1.);}`;
const COPY = `uniform sampler2D t;void main(){gl_FragColor=texture2D(t,vUv);}`;
const GRAD = `uniform sampler2D t;uniform float px;float f(vec2 u){float r=max(texture2D(t,u).g,0.);r=pow(r+1e-6,1.6667);return r;}void main(){float a=(f(vUv+vec2(px,0.))-f(vUv-vec2(px,0.)))*.5,b=(f(vUv-vec2(0.,px))-f(vUv+vec2(0.,px)))*.5;vec4 m=texture2D(t,vUv);gl_FragColor=vec4(f(vUv),clamp(a*3.+.5,0.,1.),clamp(b*3.+.5,0.,1.),m.b*m.b);}`;

const MAIN = `precision highp float;precision highp sampler3D;
uniform sampler2D tL,tMap,tG,tSite,tN,tE,tW,tD;uniform vec3 wc;uniform sampler3D t3;
uniform mat3 V,M;uniform vec2 tn,q0,qs;uniform vec4 win;uniform vec3 sun,sunC;uniform float h,hor,time,asp,pix,star,ngt,cov,disc,air,site,lit,moonK;uniform vec4 bump;uniform vec2 wind;
${ATM}${NOISE}
const float PI=3.14159265;
vec4 lut(vec3 d,float side){float e=asin(clamp(d.y,-1.,1.))-hor;float v=.5+.5*sign(e)*sqrt(min(abs(e)/1.5708,1.));v=side>0.?max(v,.5016):min(v,.4984);vec2 a=normalize(d.xz+1e-6),b=normalize(sun.xz+1e-6);return texture2D(tL,vec2(acos(clamp(dot(a,b),-1.,1.))/PI,v));}
vec3 sunG(float mu,float r){return texture2D(tE,vec2(sqrt(clamp((mu+.25)/1.25,0.,1.)),r)).rgb;}
// 球の式：高さHの球の面までの距離（近い方・遠い方）
float gB;vec2 shell(float H){float c=(h-H)*(2.*RG+h+H),q=gB*gB-c;if(q<0.)return vec2(-1.);q=sqrt(q);float f=-gB+q;return vec2(gB<0.?c/max(f,1e-6):-gB-q,f);}
float hAt(float t){float r=RG+h,x=(2.*gB*t+t*t)/r;return h+x*.5-x*x/(8.*r);}
vec2 toQ(vec3 d,float t,float H){vec2 a=q0+vec2(M[0][0]*d.x+M[2][0]*d.z,M[0][2]*d.x+M[2][2]*d.z)*t;if(t<30.)return a;vec3 n=M*normalize(d*t+vec3(0.,RG+h,0.));float r=length(n.xz);vec2 b=n.xz*atan(r,n.y)/max(r,1e-6)*RG;return mix(a,b,smoothstep(30.,70.,t));}
vec3 dec(vec3 m){float x=m.r*2.-1.;return vec3(sign(x)*pow(abs(x),1.6667)*60.,pow(m.g,1.6667),m.b*m.b);}
// ── 雲：広い天気のむら → もこもこ
float weather(vec2 q){return 0.;}
vec3 wx(vec2 q){return texture2D(tW,(q+wind*time-wc.xy)*vec2(1.,-1.)/wc.z*.5+.5).rgb;}
float cumu(vec2 q,float w,float lod){float c=wx(q).r+cov-1.;vec2 z=q-bump.xy;c=max(c-(1.-smoothstep(5.,24.,length(q-qs)))*bump.w,bump.z*exp(-dot(z,z)/5.)*1.25-.42);return c;}
float cden(vec3 p3,vec2 q,float H,float w,float foot,bool hi){float x=(H-1.15)/2.9;if(x<0.||x>1.)return 0.;float c=cumu(q,w,0.);float top=.16+.95*clamp(c*1.5,0.,1.);float k=c-.02-pow(x/top,1.6)*.30;if(k<=-.12)return 0.;
if(foot<2.6){vec3 u=vec3(q.x+wind.x*time,H*1.15,q.y);float n=texture(t3,u/11.3).r;k+=(n-.52)*.62*(1.-smoothstep(1.2,2.6,foot));if(hi&&foot<.35){float e=texture(t3,u/2.7+n*.15).g;k-=(1.-e)*.17*(1.-smoothstep(.12,.35,foot));}}
return smoothstep(0.,.16,k)*smoothstep(0.,.05,x);}
vec4 clouds(vec3 d,float tG,float dith,out float tc){tc=1e5;float a,b;const float H0=1.15,H1=4.05;vec2 s1=shell(H1),s0=shell(H0);
if(h>H1){if(s1.x<0.)return vec4(0.);a=s1.x;b=s0.x>0.?s0.x:s1.y;}else if(h<H0){a=s0.y;b=s1.y;if(tG<1e5)return vec4(0.);}else{a=0.;b=s0.x>0.?s0.x:s1.y;}
if(a>1200.&&h<20.)return vec4(0.);float L=min(b-a,h<8.?34.:60.);float w=0.;
vec3 col=vec3(0.);float T=1.,W=0.,D=0.;float n=float(NS);vec3 up=normalize(d*a+vec3(0.,RG+h,0.));float mu=dot(up,sun);vec3 sc=sunG(mu+.035,.875)*3.6,am=sunG(mu,.375)*1.5+sunG(mu,.625)*.5+vec3(.010,.0145,.026)*moonK;float cs=dot(d,sun);float ph=.72+.9*pow(max(cs,0.),6.)+.32*pow(max(-cs,0.),2.);
vec2 sh=vec2(M[0][0]*sun.x+M[2][0]*sun.z,M[0][2]*sun.x+M[2][2]*sun.z);
for(int i=0;i<NS;i++){float x=(float(i)+dith)/n;x=mix(x,x*x,L>12.?.55:h<4.2&&h>1.?.75:0.);float x2=(float(i)+1.+dith)/n;x2=mix(x2,x2*x2,L>12.?.55:h<4.2&&h>1.?.75:0.);float t=a+x*L,dt=(x2-x)*L;if(t>tG)break;float H=hAt(t);vec2 q=toQ(d,t,H);float foot=t*pix;
float k=cden(d*t,q,H,w,foot,true);if(k>.003){float l=0.;float s=.22+foot*.6;for(int j=0;j<3;j++){float H2=H+sun.y*s;l+=cden(d*t,q+sh*s,H2,w,foot+s*.3,false)*s;s*=2.1;}
float be=max(exp(-l*2.3),.30*exp(-l*.42));float hh=clamp((H-H0)/(H1-H0),0.,1.);vec3 c=sc*be*ph*(1.-.42*exp(-k*4.))+am*(.42+.75*hh);float al=1.-exp(-k*dt*4.2);if(foot>.8)al=max(al,k*.45);col+=T*al*c;D+=T*al*t;W+=T*al;T*=1.-al;if(T<.02)break;}}
if(W<.001)return vec4(0.);tc=D/W;return vec4(col,1.-T);}
vec4 clouds2(vec3 d,float tG,out float tc){tc=1e5;float a=shell(2.6).x;if(a<0.)return vec4(0.);tc=a;vec2 q=toQ(d,a,2.6);float foot=a*pix/max(sqrt(-d.y),.2);vec3 w=wx(q);float df=1.-smoothstep(4.,12.,foot);vec3 de=vec3(.5,0.,0.);if(df>0.){vec2 dq=q+wind*time+w.gb*160.;vec3 d1=texture2D(tD,mat2(.8,-.6,.6,.8)*dq/23.).rgb,d2=texture2D(tD,mat2(.28,.96,-.96,.28)*dq/41.+.3).rgb;de=vec3(d1.r*.5+d2.r*.5,vec2(.8*d1.g-.6*d1.b,.6*d1.g+.8*d1.b)*.6+vec2(.28*d2.g+.96*d2.b,-.96*d2.g+.28*d2.b)*.6);}float hk=smoothstep(45.,140.,h);float c=w.r+cov-1.+(de.r-.5)*mix(.26,.20,hk)*df;if(c<-.05)return vec4(0.);vec3 n=normalize(d*a+vec3(0.,RG+h,0.));float mu=dot(n,sun);vec2 sh=vec2(M[0][0]*sun.x+M[2][0]*sun.z,M[0][2]*sun.x+M[2][2]*sun.z);float sl=max(length(sh),.05);vec2 s=sh/sl;float low=smoothstep(.75,.05,mu);
vec2 gd=de.gb*df;float rel=-dot(w.gb,s)*(5.+mix(11.,2.,hk)*low)-dot(gd,s)*(1.6-mix(-2.4,.9,hk)*low);float li=clamp(.72+rel,.12,1.25);float thin=smoothstep(-.02,.30,c);float al=smoothstep(-.03,.10,c)*(.42+.58*smoothstep(.0,.26,c));
vec3 sc=sunG(mu+.03+.045*hk,.875)*(.22+.78*smoothstep(-.05,.30,mu))*mix(1.,smoothstep(-.055,.05,mu),hk),am=sunG(mu,.375)*1.2+sunG(mu,.625)*.35+vec3(.010,.0145,.026)*moonK;sc=mix(sc,dot(sc,vec3(.3,.6,.1))*mix(vec3(1.),vec3(1.10,.98,.88),hk),mix(.25,.78,hk)*low);return vec4((sc*2.5*li*(.55+.45*thin)+am*.80)*al,al);}
float hgt(vec2 q,float e,float foot){float r=texture2D(tN,mat2(.9,.44,-.44,.9)*q/53.).b*(1.-smoothstep(1.5,5.,foot))+.40*texture2D(tN,mat2(.5,-.87,.87,.5)*q/12.7+.3).b*(1.-smoothstep(.15,.7,foot));return e*(1.+r*1.5);}
vec3 ground(vec3 d,float t,vec4 A,out float shd){vec3 n=normalize(d*t+vec3(0.,RG+h,0.));vec2 q=toQ(d,t,0.);float nv=max(-dot(d,n),.001),foot=t*pix/max(sqrt(nv),.12);float mu=dot(n,sun);
vec2 uv=vec2(q.x,-q.y)/4800.+.5;vec3 m=vec3(-60.,0.,0.);if(abs(uv.x-.5)<.4995&&abs(uv.y-.5)<.4995)m=dec(texture2D(tMap,uv).rgb);
vec2 z=q-qs;float wS=(1.-smoothstep(33.,39.,max(abs(z.x),abs(z.y))))*(1.-smoothstep(1.2,3.,foot));float town=0.;if(wS>0.){vec3 b=texture2D(tSite,vec2(z.x,-z.y)/80.+.5).rgb;float x=b.r*2.-1.;float s2=sign(x)*pow(abs(x),1.6667)*6.;m.x=mix(m.x,s2,wS);m.y=mix(m.y,pow(b.g,1.43)*.16,wS);town=b.b*wS;m.z=mix(m.z,b.b*.7,wS);}
float s=m.x;vec4 n1=texture2D(tN,q/19.);if(foot<3.)s+=(n1.r-.5)*2.6*(1.-wS)*(1.-smoothstep(.8,3.,foot));if(foot<.5)s+=(texture2D(tN,q/2.9).r-.5)*.34*(1.-smoothstep(.15,.5,foot));if(foot<.06)s+=(texture2D(tN,q/.37).r-.5)*.035;
float land=smoothstep(-1.,1.,s/max(foot*.8,.0025));vec2 sh=vec2(M[0][0]*sun.x+M[2][0]*sun.z,M[0][2]*sun.x+M[2][2]*sun.z);
float hk=smoothstep(45.,140.,h);vec3 sc=sunG(mu,.125)*3.2,am=sunG(mu,.375)*1.0+sunG(mu,.625)*.55,hz=sunG(mu,.625);sc=mix(sc,dot(sc,vec3(.3,.6,.1))*vec3(1.08,.99,.88),.6*hk*smoothstep(.40,.04,mu));vec2 qc=q+sh*min(2.2/max(sun.y,.12),14.);float cs_=cumu(qc,0.,0.);shd=1.-.78*smoothstep(-.04,.16,cs_);sc*=shd;
vec3 col=vec3(0.);
if(land<1.){float near=1.-smoothstep(.02,.22,foot);float wd=texture2D(tN,q/160.+.2).r;float sg=mix(.010,.034,wd*wd)*(.75+.5*n1.g);vec3 nn=n;if(near>0.){vec2 a1=texture2D(tN,mat2(.77,.64,-.64,.77)*q/2.3+vec2(time*.004,time*.0021)).rg-.5,a2=texture2D(tN,mat2(.31,-.95,.95,.31)*q/.47-vec2(time*.011,-time*.006)).ag-.5,a3=texture2D(tN,q/.09+vec2(time*.03,time*.017)).ga-.5;vec2 a4=texture2D(tN,mat2(.45,.89,-.89,.45)*q/.026-vec2(time*.05,time*.021)).ag-.5;vec2 g=(a1*.10*(1.-smoothstep(.04,.16,foot))*smoothstep(.0008,.008,foot)+a2*(.05+.15*smoothstep(.0006,.006,foot))*(1.-smoothstep(.01,.06,foot))+a3*.26*(1.-smoothstep(.0015,.012,foot))+a4*.22*(1.-smoothstep(.0004,.003,foot)))*near;nn=normalize(n+vec3(g.x,0.,g.y));sg=mix(sg,.0055,near*.75);}
float cv=max(dot(-d,nn),0.);float F=.02+.98*pow(1.-max(cv,.0),5.)/(1.+3.*sg*30.*(1.-cv)*(1.-near*.6));vec3 rd=reflect(d,nn);float ru=max(dot(rd,n),0.);vec3 sk=mix(hz,sunG(mu,.375),pow(ru,.45));
vec3 H=normalize(sun-d);float nh=max(dot(nn,H),1e-3),tt=(1.-nh*nh)/(nh*nh);float Dg=exp(-tt/sg)/(PI*sg*nh*nh*nh*nh);float Fh=.02+.98*pow(1.-max(dot(H,-d),0.),5.);float gl=Fh*Dg/(4.*max(cv,.09));vec3 glc=sunG(mu,.125)*min(gl*7.,34.)*smoothstep(-.02,.02,mu)*shd;
float sha=exp(min(s,0.)*1.5)*(.4+.6*wS+.3*n1.r);vec3 wl=mix(vec3(.0035,.0125,.030),vec3(.012,.115,.120),sha*.85);wl*=1.+.35*(texture2D(tN,q/410.).g-.5);col=wl*(sc*max(mu,0.)+am*1.4+vec3(.010,.0145,.026)*moonK*3.)+sk*F+glc;
if(foot<.09){float fo=smoothstep(-.11,-.004,s)*smoothstep(.45,.75,texture2D(tN,q/.21+vec2(time*.006,0.)).r+.35*sin(s*110.+time*.8)*.5+.12);col=mix(col,(sc*max(mu,0.)+am)*.55,fo*(1.-smoothstep(.03,.09,foot)));}}
if(land>0.){float e=m.y;vec2 g=vec2(0.);if(foot<2.5){float ee=.55+foot*.5;float h0=hgt(q,e,foot);g=vec2(h0-hgt(q+vec2(ee,0.),e,foot),h0-hgt(q+vec2(0.,ee),e,foot))/ee*1.9*(1.-smoothstep(1.2,2.5,foot));}if(abs(uv.x-.5)<.498)g-=(texture2D(tG,uv).gb-.5)*2.6*(1.-wS);
vec3 nn=normalize(n+vec3(M[0][0]*g.x+M[0][2]*g.y,0.,M[2][0]*g.x+M[2][2]*g.y)*.85);
vec4 v1=texture2D(tN,q/88.+.7),v2=mix(texture2D(tN,mat2(.7,.71,-.71,.7)*q/9.1),n1,smoothstep(.1,.5,foot));float pl=1.-smoothstep(.015,.13,e*(.6+v1.g));vec3 fo=mix(vec3(.022,.052,.016),vec3(.050,.082,.024),v2.g)*(.7+.6*v1.r);vec3 fa=mix(mix(vec3(.075,.098,.034),vec3(.135,.120,.058),v1.g),mix(vec3(.050,.082,.032),vec3(.094,.098,.052),v1.g),hk);
if(foot<.22){vec2 c=mat2(.92,.39,-.39,.92)*q/.27;c+=(v2.rg-.5)*.9;vec2 ci=floor(c),cf=abs(fract(c)-.5);float r=h12(ci),r2=h12(ci+31.);vec3 k=r<.34?vec3(.030,.058,.016):r<.6?vec3(.070,.088,.024):r<.82?vec3(.104,.082,.045):vec3(.045,.070,.030);k*=.8+.4*r2;float ed=smoothstep(.5,.46,max(cf.x,cf.y));k=mix(vec3(.10,.095,.08),k,ed);if(r2>.72)k=fo;fa=mix(fa,k,1.-smoothstep(.07,.22,foot));}
vec3 al=mix(fo,fa,pl*(.35+.65*smoothstep(.35,.6,v2.r+.25*v1.g)));al=mix(al,vec3(.085,.075,.06),smoothstep(.42,.8,e)*.7);al=mix(al,vec3(.55,.58,.62),smoothstep(.62,.86,e+.12*(v2.b-.4)));
if(foot<.05){float nk=1.-smoothstep(.006,.05,foot);vec4 g1=texture2D(tN,mat2(.6,.8,-.8,.6)*q/.31),g2=texture2D(tN,q/.047);vec4 g3=texture2D(tN,mat2(.3,.95,-.95,.3)*q/.0136),g4=texture2D(tN,mat2(.88,.47,-.47,.88)*q/.0043);float n3=1.-smoothstep(.004,.02,foot),n4=1.-smoothstep(.0012,.006,foot);vec3 gc=mix(vec3(.066,.094,.030),vec3(.132,.124,.058),smoothstep(.35,.75,g1.r*.6+g2.g*.4));gc=mix(gc,vec3(.150,.118,.074),smoothstep(.60,.78,g2.r*.65+g1.a*.35)*.75);gc*=mix(1.,.55+.9*g3.r,n3)*mix(1.,.60+.8*g4.g,n4);gc=mix(gc,vec3(.028,.046,.016),smoothstep(.58,.74,g3.b)*.7*n3);gc=mix(gc,vec3(.060,.090,.030),smoothstep(.55,.8,g1.g));al=mix(al,gc*(.7+.6*g2.a),nk*.9);}float ur=smoothstep(.10,.62,m.z);vec3 uc=vec3(.105,.104,.108);if(foot<.12){vec2 c=q/.055;uc*=.6+.9*h12(floor(c));}al=mix(al,uc,ur*.85);al=mix(vec3(.30,.26,.19),al,smoothstep(.0,.045+foot*.6,s));
vec3 L=al*(sc*max(dot(nn,sun),0.)*(mu>-.02?1.:0.)+am+vec3(.010,.0145,.026)*moonK);
float nt=1.-smoothstep(-.10,.02,mu);if(nt>0.&&lit>0.){float ct=m.z;float pt;if(foot<.5){float sz=foot<.03?.022:foot<.1?.07:.24;vec2 c=q/sz,f=fract(c)-.5;float r=h12(floor(c)),lk=smoothstep(.34,.0,length(f-(vec2(h12(floor(c)+5.),h12(floor(c)+9.))-.5)*.5));pt=lk*step(1.-clamp(ct*1.1+.012*pl,0.,.8),r)*(1.+3.*h12(floor(c)+2.))*2.4;pt=mix(pt,ct*ct*1.9,smoothstep(.25,.5,foot));}else{vec4 w=texture2D(tN,q/23.);float net=smoothstep(.50,.85,texture2D(tN,mat2(.8,.6,-.6,.8)*q/71.).b),sp=smoothstep(.60,.84,texture2D(tN,mat2(.4,.92,-.92,.4)*q/37.).a);pt=(pow(ct,1.55)*(.30+2.6*w.a*w.g+1.3*net)+.085*pl*sp*(.25+net)+.05*sp*step(.03,ct))*1.75;}vec3 lc=mix(vec3(1.,.50,.17),vec3(1.,.80,.52),clamp(h12(floor(q/9.))*.55+ct*.4,0.,1.));L+=lc*pt*nt*lit*1.35;}
col=mix(col,L,land);}
return col;}
vec3 stars(vec3 d){vec3 c=vec3(0.);for(int k=0;k<2;k++){float S=k==0?150.:290.;vec3 q=d*S,i=floor(q),f=fract(q)-.5;float hh=h13(i+float(k)*17.);if(hh>.984){float b=pow((hh-.984)/.016,5.)*6.+.35;vec3 o=(vec3(h13(i+3.1),h13(i+5.7),h13(i+9.2))-.5)*.6;float r=length(f-o);c+=b*smoothstep(.10+S*pix*.6,0.,r)*mix(vec3(1.,.8,.62),vec3(.68,.82,1.),h13(i+7.7));}}
vec3 a=normalize(vec3(.35,.72,-.6));float g=dot(d,a);float m=exp(-g*g*15.);float n=fbm3(d*4.2),u=fbm3(d*10.5+3.);c+=vec3(.045,.052,.078)*m*smoothstep(.3,.85,n)*(.35+1.2*u)+vec3(.05,.032,.022)*m*m*smoothstep(.45,.8,u);return c;}
float hzK;void main(){hzK=1.;vec2 p=vUv*2.-1.;if(win.z>0.){vec2 w=(p-win.xy)*vec2(asp,1.);if(dot(w,w)>win.z*win.z){gl_FragColor=vec4(0.);return;}}
vec3 d=normalize(V*vec3(p*tn,-1.));gB=(RG+h)*d.y;vec2 sg=shell(0.);bool gr=gB<0.&&sg.x>0.;float tG=gr?sg.x:1e6;vec4 A=lut(d,gr?-1.:1.);vec3 col;float dith=fract(52.9829189*fract(dot(floor(gl_FragCoord.xy),vec2(.06711056,.00583715))));
if(gr){float sh;vec3 g=ground(d,tG,A,sh);vec3 T=pow(vec3(max(A.a,1e-4)),vec3(.46,1.,2.15));float gz=tG/max(shell(0.).y*.5+tG*.5,1.);hzK=mix(1.,mix(.40,1.,gz*gz*gz),smoothstep(12.,70.,h));col=g*T+A.rgb*(.55+.45*sh)*hzK;}
else{col=A.rgb;float tr=A.a;float ha=d.y<0.?(RG+h)*sqrt(max(0.,1.-d.y*d.y))-RG:h;if(star>0.)col+=stars(M*d)*star*tr*tr*smoothstep(-.5,2.5,ha<h?ha*.05:3.);
if(h>40.&&d.y<0.){float g1=exp(-pow((ha-94.)/3.2,2.)),g2=exp(-pow((ha-93.)/13.,2.));col+=(vec3(.10,.24,.09)*g1+vec3(.045,.07,.045)*g2)*ngt*.10;}
float m=dot(d,sun);if(m>.9985&&disc>0.){float r=acos(clamp(m,-1.,1.));vec3 o=vec3(0.,RG+h,0.),od=vec3(0.);float t0=max(0.,h>100.?hitN(o,d,RA):0.),t1=hit(o,d,RA);if(t1>t0&&t1>0.){for(int i=0;i<20;i++){float x=(float(i)+.5)/20.;x=h>45.?x:x*x;float dx=(h>45.?1.:2.*(float(i)+.5)/20.)/20.;od+=dens(length(o+d*(t0+(t1-t0)*x))-RG)*dx*(t1-t0);}}vec3 T=ext(od,1.1);col+=T*disc*(smoothstep(.00492,.00440,r)*(1.-.35*pow(r/.0047,2.))*260.+3.4*exp(-r*330.)+.55*exp(-r*95.));}}
float ci=0.;if(air>0.){float cH=10.6;vec2 s=shell(cH);float t=h>cH?s.x:s.y;if(t>0.&&t<tG&&t<900.){vec2 q=toQ(d,t,cH);float fo=t*pix;vec2 u=mat2(.86,.5,-.5,.86)*(q+wind*time);vec2 wv=texture2D(tN,u/520.).rg;float f=texture2D(tN,vec2(u.x/150.,u.y/46.)+wv*.5).r*.62+texture2D(tN,vec2(u.x/44.,u.y/11.)+wv).g*.4;ci=smoothstep(.56,.92,f+(wv.r-.5)*.8)*.5*air*smoothstep(.05,1.2,abs(h-cH));ci*=1.-smoothstep(500.,900.,t);}}
if(ci>0.&&h<10.6){vec3 cc=sunG(max(sun.y,-.2)+.05,.875)*(.9+1.6*pow(max(dot(d,sun),0.),8.))+sunG(sun.y,.375)*.8;col=mix(col,cc*mix(.55,1.,A.a)+A.rgb*.3,ci*smoothstep(0.,.12,d.y));}
float tc;vec4 c;float mixC=smoothstep(26.,46.,h);if(mixC<1.)c=clouds(d,tG,dith,tc);if(mixC>0.){float t2;vec4 c2=clouds2(d,tG,t2);if(mixC>=1.){c=c2;tc=t2;}else{c=mix(c,c2,mixC);tc=min(tc,t2);}}if(c.a>0.){vec3 T=pow(vec3(max(A.a,1e-4)),vec3(.46,1.,2.15));float far=1.-exp(-tc*.022);float k=h<20.?mix(far,1.,smoothstep(9.,20.,h)):1.;vec3 cc=c.rgb*mix(vec3(1.),T,k)+A.rgb*c.a*k*hzK*(gr||h>4.?.80:.75);if(h<5.){float fd=1.-exp(-tc*.030);cc=mix(cc,A.rgb*c.a,fd*.65);}col=cc+col*(1.-c.a);}
if(ci>0.&&h>=10.6){vec3 cc=sunG(max(sun.y,-.2)+.05,.875)*1.5+sunG(sun.y,.375)*.8;col=mix(col,cc*mix(1.,A.a,.6)+A.rgb*.6,ci*.75);}
gl_FragColor=vec4(max(col,0.),1.);}`;

export class Earth {
  constructor(c, dir) {
    this.c = c; const r = c.r, HF = c.half ? THREE.HalfFloatType : THREE.UnsignedByteType; this.h = .05; this.pos = { ...SITE }; this.noon = SITE.lon; this.k = 1;
    this.lut = new THREE.WebGLRenderTarget(160, 320, { type: HF, depthBuffer: false }); this.mL = fs(LUTF, { s: V3(), alt: 0, tu: 1.1, hor: 0 });
    // 地面に当たる光の表（太陽の高さごと）：下から 0=地面の日光 1=真上の空 2=地平線の空 3=雲に当たる日光
    const n = 128, d = new Float32Array(n * 4 * 4); for (let i = 0; i < n; i++) { const mu = Math.pow(i / (n - 1), 2) * 1.25 - .25, m = Math.min(.9999, mu), s = V3(Math.sqrt(1 - m * m), m, 0), a = sunThrough(s, .02, 1.1), z = skyColor(V3(0, 1, 0), s, 0, 1.1), y = skyColor(V3(.1, .12, .985).normalize(), s, 0, 1.1), w = sunThrough(s, 2.6, 1.1); [[a, Math.max(m, 0) > 0 ? 1 : .6], [z, 1.35], [y, 1], [w, 1]].forEach(([v, k], j) => { const o = (j * n + i) * 4; d[o] = v.x * k; d[o + 1] = v.y * k; d[o + 2] = v.z * k; d[o + 3] = 1; }); }
    const hf = new Uint16Array(d.length); for (let i = 0; i < d.length; i++) hf[i] = THREE.DataUtils.toHalfFloat(d[i]); const tE = this.tE = new THREE.DataTexture(hf, n, 4, THREE.RGBAFormat, THREE.HalfFloatType); tE.minFilter = tE.magFilter = THREE.LinearFilter; tE.needsUpdate = true;
    // 立体の雑音
    const Z = c.q >= 2 ? 96 : 64, v3 = this.v3 = new THREE.WebGL3DRenderTarget(Z, Z, Z, { depthBuffer: false }); v3.texture.type = THREE.UnsignedByteType; v3.texture.format = THREE.RGBAFormat; v3.texture.minFilter = THREE.LinearMipmapLinearFilter; v3.texture.magFilter = THREE.LinearFilter; v3.texture.wrapS = v3.texture.wrapT = v3.texture.wrapR = THREE.RepeatWrapping; v3.texture.generateMipmaps = false;
    const mv = fs(VOL, { z: 0 }), ac = r.autoClear; r.autoClear = false; for (let i = 0; i < Z; i++) { mv.uniforms.z.value = (i + .5) / Z; qp(r, mv, v3, i); } r.setRenderTarget(null); { const g = r.getContext(), p = r.properties.get(v3.texture); r.state.bindTexture(g.TEXTURE_3D, p.__webglTexture); g.generateMipmap(g.TEXTURE_3D); r.state.unbindTexture(); } r.autoClear = ac; mv.dispose();
    const blank = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); blank.needsUpdate = true; const U = this.u = { tL: this.lut.texture, tMap: blank, tG: blank, tSite: blank, tN: this.nz(r), tW: null, tD: null, wc: V3(0, 0, 1), tE, t3: v3.texture, V: new THREE.Matrix3(), M: new THREE.Matrix3(), tn: new THREE.Vector2(), q0: new THREE.Vector2(), qs: new THREE.Vector2(...toMap(SITE.lat, SITE.lon)), win: new THREE.Vector4(), sun: V3(0, 1, 0), sunC: V3(1, 1, 1), h: .05, hor: 0, time: 0, asp: 1, pix: .001, star: 0, ngt: 0, cov: .5, disc: 1, air: 1, site: 1, lit: 1, moonK: 1, bump: new THREE.Vector4(0, 0, 0, .3), wind: new THREE.Vector2(.004, .0015) };
    this.mats = {}; this._U = Object.fromEntries(Object.entries(U).map(([k, v]) => [k, { value: v }])); this.u = new Proxy(this._U, { get: (o, k) => o[k].value, set: (o, k, v) => (o[k].value = v, true) });
    const ld = new THREE.TextureLoader(), L = f => new Promise((ok, ng) => ld.load(new URL(f, import.meta.url).href, t => { t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; ok(t); }, undefined, ng)); this.ready = Promise.all([L('map.webp'), L('site.webp')]).then(([a, b]) => { this.u.tMap = a; this.u.tSite = b; const g = this.tex(2048, false), m = fs(GRAD, { t: a, px: 1 / 2048 }); pass(r, m, g); r.setRenderTarget(null); m.dispose(); this.u.tG = g.texture; });
    const dt = this.tex(512, true, HF), md = fs(DET, { t: this.u.tN }); pass(r, md, dt); md.dispose(); this.u.tD = dt.texture; this.wn = [1024, 1280, 1536, 2048][c.q]; this.wt = this.tex(this.wn, false, HF); this.wm = fs(WX, { ce: new THREE.Vector2(), jp: new THREE.Vector2(...toMap(34.8, 135.5)), ex: 2600, px: 1 / this.wn }); this.u.tW = this.wt.texture; r.setRenderTarget(null);
    // 画面いっぱいの板：先に描いた絵を、いちばん奥に貼る
    this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: this.qu = { t: { value: null } }, vertexShader: 'varying vec2 u;void main(){u=position.xy*.5+.5;gl_Position=vec4(position.xy,1.,1.);}', fragmentShader: 'varying vec2 u;uniform sampler2D t;void main(){gl_FragColor=vec4(texture2D(t,u).rgb,1.);}', depthWrite: false, depthFunc: THREE.LessEqualDepth, toneMapped: false })); this.quad.frustumCulled = false; this.quad.renderOrder = 5; c.scene.add(this.quad);
    this.q = new THREE.Quaternion(); (c.pre ||= []).push((r, cam) => this.draw(r, cam)); this._m4 = new THREE.Matrix4(); this._l = { h: -1, s: V3() };
  }
  tex(n, rep, type = THREE.UnsignedByteType) { return new THREE.WebGLRenderTarget(n, n, { type, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, depthBuffer: false, ...(rep ? { wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping } : {}) }); }
  nz(r) { const t = this.tex(512, true), m = fs(COPY, { t: noiseTex(r) }); pass(r, m, t); r.setRenderTarget(null); m.dispose(); return t.texture; }
  // 天気図は、船が大きく動いたときだけ描き直す
  wxAt(r, x, z) { const w = this.u.wc; if (w.z > 1 && Math.hypot(x - w.x, z - w.y) < 900) return; w.set(x, z, 2600); this.wm.uniforms.ce.value.set(x, z); pass(r, this.wm, this.wt); }
  mat(q) { return this.mats[q] ||= fs(MAIN, this._U, { defines: { NS: [9, 15, 22, 30][q] } }); }
  // 場所・高さ・太陽。lat lon h(km) noon=太陽が真上にある経度
  place(lat, lon, h, noon) { this.pos.lat = lat; this.pos.lon = lon; this.h = Math.max(h, .012); this.noon = noon; const b = basis(lat, lon), u = this.u; u.M.set(b.e.dot(B0.e), b.up.dot(B0.e), b.s.dot(B0.e), b.e.dot(B0.up), b.up.dot(B0.up), b.s.dot(B0.up), b.e.dot(B0.s), b.up.dot(B0.s), b.s.dot(B0.s)); const q = toMap(lat, lon); u.q0.set(q[0], q[1]); u.sun.copy(sunAt(lat, lon, noon)); u.h = this.h; u.hor = -dip(this.h); }
  // 船の向き：q は「その場所の東・上・南」→「船の中の向き」
  draw(r, cam) {
    const c = this.c, u = this.u; if (this.off) return; const s = [.42, .55, .7, .85][c.q] * this.k, w = Math.max(2, Math.round(c.w * s)), h = Math.max(2, Math.round(c.h * s)); if (!this.rt || this.rt.width !== w || this.rt.height !== h) { this.rt?.dispose(); this.rt = new THREE.WebGLRenderTarget(w, h, { type: c.half ? THREE.HalfFloatType : THREE.UnsignedByteType, depthBuffer: false }); this.qu.t.value = this.rt.texture; }
    const ac = r.autoClear; r.autoClear = false; this.wxAt(r, u.q0.x, u.q0.y); const l = this._l; if (Math.abs(l.h - this.h) > this.h * .002 || l.s.distanceToSquared(u.sun) > 1e-6) { l.h = this.h; l.s.copy(u.sun); const L = this.mL.uniforms; L.s.value.copy(u.sun); L.alt.value = this.h; L.hor.value = u.hor; pass(r, this.mL, this.lut); }
    const f = Math.tan(cam.fov * Math.PI / 360); u.tn.set(f * cam.aspect, f); u.asp = cam.aspect; u.pix = 2 * f / h; u.time = c.t; const m = this._m4.makeRotationFromQuaternion(this.q.clone().invert()).multiply(new THREE.Matrix4().extractRotation(cam.matrixWorld)); u.V.setFromMatrix4(m); pass(r, this.mat(c.q), this.rt); r.autoClear = ac;
  }
}
const tri = new THREE.Mesh((() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); g.setAttribute('uv', new THREE.BufferAttribute(new Float32Array([0, 0, 2, 0, 0, 2]), 2)); return g; })()), ts = new THREE.Scene(), tc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); tri.frustumCulled = false; ts.add(tri);
function qp(r, m, rt, layer) { tri.material = m; r.setRenderTarget(rt, layer); r.render(ts, tc); }
