// お膳の3D：模様（2026-12-27 担当K）。料理・器・畳・蒔絵を、GPUでその場で計算して描く。外の画像は使わない
export const Z = { flat: 0, maguro: 1, salmon: 2, tai: 3, koromo: 4, glaze: 5, lacq: 6, iron: 7, beef: 8, wood: 9, towel: 10, washi: 11, igusa: 12, leaf: 13, skin: 14, custard: 15, take: 16, ai: 17, yaki: 18, clay: 19, ichigo: 20 }, ZN = 21;
// 組1：刺身・肉・魚・衣・たまご
export const G_FOOD = `
float sin2(float x){return sin(x*6.28318);}
void pat(vec2 u,inout Q q){
 if(uK==0){ // まぐろ：赤身。うすい筋が、ゆるく曲がって通る
  float w=(pn(u*2.+.3,2.)-.5)*.22+(pn(u*vec2(5.,4.)+.6,vec2(5.,4.))-.5)*.05;float r=(u.x+u.y+w)*7.,f=fract(r)-.5,i=mod(floor(r),7.);float ln1=ln(f,.075+.05*hp(vec2(i,1.),vec2(7.)))*(.35+.65*hp(vec2(i,4.),vec2(7.)));float a=pf(u*3.,3.),fb=pn((u.x+u.y)*vec2(120.,0.)+vec2(0.,u.y*14.)+w*60.,vec2(120.,14.));
  q.c=mix(vec3(.565,.085,.095),vec3(.715,.185,.165),a*.8+fb*.25);q.c=mix(q.c,vec3(.92,.62,.57),ln1*.62*(.6+.6*a));q.h=-ln1*.25+fb*.12+a*.2;q.r=.30+.08*fb;}
 else if(uK==1){ // サーモン：白い脂の筋
  float w=(pn(u*2.+.1,2.)-.5)*.13+(pn(u*vec2(4.,3.)+.4,vec2(4.,3.))-.5)*.05;float r=(u.x+w+.07*sin2(u.y))*10.,f=fract(r)-.5,i=mod(floor(r),10.);float wd=.035+.075*hp(vec2(i,1.),vec2(10.)),l=ss(wd+.15,wd-.03,abs(f))*(.55+.45*hp(vec2(i,4.),vec2(10.)));float a=pf(u*4.,4.),fb=pn(vec2(u.x*90.+w*50.,u.y*10.),vec2(90.,10.));
  q.c=mix(vec3(.955,.47,.28),vec3(.905,.375,.205),a);q.c=mix(q.c,vec3(1.,.82,.70),l*.74);q.c*=.95+.1*fb;q.h=l*.18+fb*.10;q.r=.26;}
 else if(uK==2){ // 鯛：すき通る白身
  float w=(pn(u*2.+.7,2.)-.5)*.25;float r=(u.x+u.y*0.+w)*8.,f=fract(r)-.5;float l=ln(f,.16),fb=pn(vec2(u.x*110.+w*60.,u.y*9.),vec2(110.,9.)),a=pf(u*3.,3.);q.c=mix(vec3(.955,.915,.885),vec3(.985,.965,.95),l*.8+fb*.2);q.c=mix(q.c,vec3(.93,.80,.77),ss(.58,.75,a)*.45);q.h=l*.15+fb*.10;q.r=.24;}
 else if(uK==3){ // 天ぷらの衣：つぶつぶ・気泡・こげ
  vec3 a=vo(u*10.,vec2(10.)),b=vo(u*24.+.5,vec2(24.));float c=pf(u*5.,5.),d=pf(u*20.,20.);float bl=ss(.62,.05,a.x)*(.4+.6*a.z)+ss(.6,.1,b.x)*.45*b.z;float ho=ss(.12,.05,b.x)*step(.80,b.z);q.h=bl*.8+d*.5-ho*.7;float t=sat(c*.95+d*.35-.30+bl*.18);q.c=mix(vec3(.955,.83,.57),vec3(.83,.585,.275),t);q.c=mix(q.c,vec3(.67,.40,.155),ss(.66,.92,t+d*.12)*.75);q.c=mix(q.c,vec3(1.,.93,.74),ss(.62,.95,bl)*.35);q.c*=1.-ho*.35;q.r=.42+.12*d;q.a=.72+.28*sat(q.h);}
 else if(uK==4){ // 牛：こんがり焼けた面と、さし
  float a=pf(u*4.,4.),w=(pn(u*3.,3.)-.5)*.3;float r1=1.-abs(pn(u*vec2(7.,11.)+w*4.,vec2(7.,11.))*2.-1.),r2=1.-abs(pn(u*vec2(16.,20.)+w*6.+.4,vec2(16.,20.))*2.-1.);float fat=ss(.86,.985,r1)*.9+ss(.90,.99,r2)*.55;float s=pf(u*9.+2.,9.);q.c=mix(vec3(.56,.335,.235),vec3(.37,.205,.125),ss(.28,.70,a));q.c=mix(q.c,vec3(.90,.74,.58),sat(fat)*(.8-.5*ss(.4,.8,a)));q.c=mix(q.c,vec3(.17,.090,.050),ss(.56,.78,s)*.65);q.h=s*.7-fat*.15+a*.3;q.r=.26+.16*s;}
 else if(uK==5){ // 鯛の皮：うろこと、焼き目
  vec2 g=u*vec2(26.,30.);float rw=floor(g.y);g.x+=mod(rw,2.)*.5;vec2 n=floor(g),f=fract(g)-vec2(.5,.0);float d=length(f*vec2(1.05,.9)),sc=ss(.62,.50,d),ed=ln(d-.55,.07);float a=pf(u*3.,3.),b=pf(u*8.+3.,8.),h=hp(vec2(mod(n.x,26.),mod(n.y,30.)),vec2(26.,30.));q.c=mix(vec3(.93,.50,.32),vec3(.985,.78,.55),a*.9+h*.22);q.c=mix(q.c,vec3(.75,.32,.18),ed*.45);float ch=ss(.57,.78,b*.7+a*.35);q.c=mix(q.c,vec3(.30,.135,.07),ch*.80);q.h=sc*.35+h*.2+b*.4;q.r=.32+.2*ch;q.a=.9+.1*sc;}
 else if(uK==6){ // いちご：1枚で1つぶ（u＝まわり, v＝先からへたまで）。つぶは、くぼみの中
  vec2 g=vec2(u.x*13.,pow(u.y,.86)*12.);float rw=floor(g.y);g.x+=mod(rw,2.)*.5+.16*sin(rw*3.1);vec2 n=floor(g),f=fract(g)-.5;f+=(vec2(hp(vec2(mod(n.x,13.),n.y),vec2(13.,99.)),hp(vec2(mod(n.x,13.),n.y+40.),vec2(13.,99.)))-.5)*.24;float d=length(f*vec2(1.,.86)),k=ss(.40,.10,d),s=ss(.150,.095,length(f*vec2(1.75,.92))),a=pf(u*vec2(6.,6.),6.),hl=ss(.86,1.,u.y+a*.05);
  q.c=mix(vec3(.80,.045,.055),vec3(.90,.135,.09),a*.9+.1*(1.-k));q.c*=1.-k*.24;q.c=mix(q.c,vec3(.985,.80,.68),hl*.78);q.c=mix(q.c,mix(vec3(.96,.78,.34),vec3(.80,.52,.20),hp(vec2(mod(n.x,13.),n.y+9.),vec2(13.,99.))),s);q.h=-k*.85+s*.55+a*.12;q.r=.19+.18*s;q.a=1.-k*.18;}
 else { // 茶碗蒸し：なめらかで、小さなす
  vec3 v=vo(u*30.,vec2(30.));float p=ss(.16,.06,v.x)*step(.90,v.z),a=pf(u*4.,4.);q.c=mix(vec3(.985,.885,.60),vec3(.965,.835,.50),a)*(1.-p*.12);q.h=-p*.4+a*.25;q.r=.16;}
}`;
// 組2：器・木・布・畳・葉
export const G_WARE = `
float sc2(vec2 u,float P,float seed,float w){vec2 g=u*P,n=floor(g),f=fract(g)-.5;float an=hp(n+seed,vec2(P))*6.283,o=(hp(n+seed+5.,vec2(P))-.5)*.5;vec2 d=vec2(cos(an),sin(an));float c=dot(f,vec2(-d.y,d.x))+o,l=dot(f,d);return ss(w,0.,abs(c))*ss(.5,.25,abs(l))*step(.45,hp(n+seed+11.,vec2(P)));}
void pat(vec2 u,inout Q q){
 if(uK==0){q.c=vec3(1.);q.r=.5;}
 else if(uK==1){ // うわぐすり：とろりとした、むらと貫入
  vec3 v=vo(u*8.+pf(u*8.,8.)*.7,vec2(8.));float c=ss(.045,.0,v.y-v.x),a=pf(u*3.,3.),b=pf(u*38.,38.);q.c=vec3(1.)*(.90+.18*a)*(1.-c*.055)*(1.-ss(.72,.84,b)*.12);q.h=a*.9-c*.08+b*.05;q.r=.42+.16*a;}
 else if(uK==2){float a=pf(u*3.,3.),s=0.;for(int i=0;i<3;i++)s+=sc2(u+a*.02,7.+float(i)*7.,float(i)*7.+3.,.007);q.c=vec3(1.)*(.95+.08*a);q.h=-s*.3;q.r=.42+.18*a+s*.2;q.m=s;}
 else if(uK==3){ // 鋳物：小さなつぶ（あられ）と、さびた黒
  vec3 v=vo(u*34.,vec2(34.));float a=pf(u*4.,4.),d=pf(u*60.,60.);q.c=vec3(1.)*(.74+.45*a)*(.85+.25*d);q.h=ss(.42,.05,v.x)*.6+d*.3;q.r=.46+.18*d;}
 else if(uK==4){ // 檜：舟・下駄
  vec2 p=u;float w=(pn(p*vec2(1.,2.)+.3,vec2(1.,2.))-.5)*.20+(pn(p*vec2(3.,5.),vec2(3.,5.))-.5)*.03;float r=(p.y+w)*16.,f=fract(r),a=hp(vec2(mod(floor(r),16.),5.),vec2(16.,99.));float late=ss(.50,.92,f)*ss(1.,.96,f),gr=pn(p*vec2(6.,300.),vec2(6.,300.))*.6+pn(p*vec2(13.,620.),vec2(13.,620.))*.4;q.c=mix(vec3(.90,.765,.575),vec3(.745,.555,.36),late*(.35+.5*a))*(.90+.16*gr);q.h=gr*.3-late*.15;q.r=.50+.12*gr;}
 else if(uK==5){ // おしぼり：パイルの輪
  vec2 g=u*vec2(46.);float rw=floor(g.y);g.x+=mod(rw,2.)*.5;vec2 n=floor(g),f=fract(g)-.5;float h=hp(vec2(mod(n.x,46.),mod(n.y,46.)),vec2(46.)),d=length((f+vec2(h-.5,hp(n.yx+3.,vec2(46.))-.5)*.4)*vec2(1.,1.25));float b=ss(.55,.1,d);q.c=vec3(.95,.945,.93)*(.70+.34*b)*(.94+.08*h);q.h=b;q.r=.95;q.a=.55+.45*b;}
 else if(uK==6){ // 和紙：繊維
  float f=0.;for(int i=0;i<5;i++){float k=float(i),P=4.+k*3.;vec2 g=u*P,n=floor(g),r=fract(g)-.5;float an=hp(n+k*13.,vec2(P))*6.28,cv=(hp(n+k*17.,vec2(P))-.5)*2.2;vec2 d=vec2(cos(an),sin(an));float l=dot(r,d),c=dot(r,vec2(-d.y,d.x))+cv*l*l;f+=ss(.016,.003,abs(c))*ss(.42,.2,abs(l))*(.35+.65*hp(n+k*23.,vec2(P)));}float m=pf(u*7.,7.),e=pf(u*60.,60.);q.c=vec3(.955,.935,.895)*(.93+.09*m)*(.97+.05*e)+f*.03;q.h=f*.4+e*.4+m*.4;q.r=.88;}
 else if(uK==7){ // 畳：い草の目
  float N=64.,y=u.y*N,i=floor(y),f=fract(y),h=hp(vec2(i,2.),vec2(N)),g=hp(vec2(i,7.),vec2(N));float wv=u.x*10.+mod(i,2.)*.5,k=abs(fract(wv)-.5)*2.;float r=sqrt(max(0.,1.-pow(f*2.-1.,2.)));float dm=ss(.0,.35,k);float fb=pn(vec2(u.x*26.+h*9.,y*3.),vec2(26.,N*3.));q.c=mix(vec3(.80,.775,.59),vec3(.70,.68,.495),h)*(.80+.26*fb)*(.66+.40*r);q.c=mix(q.c,vec3(.66,.52,.30),ss(.90,.98,g)*.6);q.c*=.80+.20*dm;q.h=r*(.45+.55*dm);q.r=.62+.12*fb;q.a=.55+.45*r*(.6+.4*dm);}
 else if(uK==8){ // 葉（しそ・もみじ・笹）：葉脈
  float x=abs(u.x-.5)*2.,v=u.y;float mid=ln(u.x-.5,.014),k=fract((v*1.15-x*.42)*7.),sd=ln(k-.5,.055)*ss(1.,.55,x),fn=vo(u*22.,vec2(22.)).y-vo(u*22.,vec2(22.)).x;float a=pf(u*4.,4.);q.c=vec3(1.)*(.70+.48*a);q.c=mix(q.c,q.c*vec3(1.35,1.28,1.05),sat(mid+sd*.7));q.c*=.86+.18*ss(.0,.10,fn);q.h=-(mid+sd)*.6+ss(.0,.12,fn)*.35+a*.3;q.r=.40+.12*a;}
 else if(uK==9){ // 竹かご：たて・よこ
  vec2 g=u*8.,n=floor(g),f=fract(g)-.5;float ck=mod(n.x+n.y,2.);vec2 p=ck>.5?f:f.yx;float ac=abs(p.y),al=abs(p.x);float s=ss(.47,.40,ac),h=sqrt(max(0.,.25-p.x*p.x*.7))*1.3,cy=sqrt(max(0.,1.-pow(ac/.47,4.)));float fb=pn((ck>.5?u:u.yx)*vec2(20.,260.),vec2(20.,260.)),v=hp(ck>.5?vec2(n.y,1.):vec2(n.x,5.),vec2(8.));q.c=mix(vec3(.80,.655,.415),vec3(.66,.495,.27),v)*(.80+.30*fb)*(.45+.55*s);q.h=s*h*cy;q.r=.46;q.a=.35+.65*s*sat(h*2.);}
 else if(uK==10){ // 染付：青海波
  vec2 g=u*vec2(8.,16.);float best=0.,c=0.;for(int j=1;j>=-1;j--){float ry=floor(g.y)+float(j);float ox=mod(ry,2.)*.5;vec2 p=vec2(g.x-ox-floor(g.x-ox)-.5,(g.y-ry)*.5);float d=length(p);if(d<.5&&p.y>-.02){best=1.;c=max(ln(d-.47,.028),max(ln(d-.33,.026),ln(d-.19,.026)));}}float a=pf(u*5.,5.);q.c=mix(vec3(.955,.955,.945),vec3(.13,.235,.50),sat(c)*(.75+.35*a));q.r=.42+.1*a;q.h=a*.4;q.m=c;}
 else if(uK==11){ // 照り焼き：つやのある、こげ茶のたれ
  float a=pf(u*3.,3.),w=(pn(u*2.,2.)-.5)*.35;float fl=fract((u.x*.6+u.y*.0+w)*7.*1.6667*.6)-.5;float l=ln(fl,.07),b=pf(u*11.,11.);q.c=mix(vec3(.90,.60,.26),vec3(.66,.33,.105),ss(.25,.75,a+b*.25-.1));q.c=mix(q.c,vec3(.23,.095,.035),ss(.58,.80,a*.6+b*.55)*.8);q.c*=1.-l*.35;q.h=b*.6-l*.7+a*.4;q.r=.24+.12*b;}
 else { // 土もの：ろくろ目と、鉄の点
  float a=pf(u*4.,4.),d=pf(u*50.,50.),t=sin2(u.y*9.+pn(u*2.,2.)*.6)*.5+.5;float sp=ss(.78,.86,pn(u*70.,70.));q.c=vec3(1.)*(.80+.30*a)*(.92+.12*d);q.c=mix(q.c,vec3(.25,.16,.10),sp*.5);q.h=t*.35+d*.4;q.r=.55+.12*d;}
}`.replace(/sin2/g, 'sn2').replace('void pat', 'float sn2(float x){return sin(x*6.28318);}\nvoid pat');
/* お膳の蒔絵：uK＝季節。u は右向き、v は奥向き（0〜1）。印（m）＝金の濃さ */
export const G_MAKIE = `
float seg(vec2 p,vec2 a,vec2 b){vec2 q=p-a,d=b-a;return length(q-d*sat(dot(q,d)/dot(d,d)));}
float sakura(vec2 p,float r,float a){float an=atan(p.y,p.x)+a,k=6.28318/5.,t=mod(an+k*.5,k)-k*.5,l=length(p)/r;float e=.62+.38*cos(t*2.6)-.16*ss(.12,.0,abs(t));float s=ss(e+.06,e-.06,l);float ln1=ss(.045,.0,abs(t)*l)*ss(.75,.2,l)*.5;float c=ss(.16,.10,l);return sat(s*(.50+.5*l)-ln1*.4+c*.6);}
float momiji(vec2 p,float r,float a){float c0=cos(a),s0=sin(a);p=vec2(c0*p.x-s0*p.y,s0*p.x+c0*p.y)/r;float an=atan(p.x,p.y),l=length(p),m=0.;for(int i=-3;i<=3;i++){float k=float(i),t=an-k*.72;t=mod(t+3.14159,6.28318)-3.14159;float len=1.-.17*abs(k)*(.7+.2*abs(k)),w=.17*(1.-l/len);m=max(m,ss(.02,-.02,abs(t)*l-w)*step(l,len));}float v=ss(.03,.0,abs(fract(an/.72+.5)-.5)*l)*.35;return sat(m*(.55+.55*l)-v*m);}
void pat(vec2 u,inout Q q){vec2 p=(u-.5)*vec2(3.2,2.);float g=0.,nz=pf(u*vec2(16.,10.),vec2(16.,10.));
 // 水の流れ（どの季節にも、うすく）
 float s=0.;for(int i=0;i<5;i++){float k=float(i),x=p.x;float y=-.62+k*.052+.16*sin(x*1.25+.6)+.05*sin(x*2.9+k*.35)+x*.16;float e=ss(-1.7,-1.1,x)*ss(.95-k*.16,.2,x);s=max(s,ln(p.y-y,.0052)*e);y=.70-k*.05-.12*sin(x*1.3+2.)-.04*sin(x*3.1+k*.4);e=ss(1.65,1.2,x)*ss(-.2+k*.14,.55,x);s=max(s,ln(p.y-y,.0052)*e);}
 if(uK==0){float b=1e3;vec2 a=vec2(1.62,.98);vec2 c=vec2(1.18,.80),d=vec2(.72,.86),e=vec2(.34,.74);b=min(b,seg(p,a,c)-.013);b=min(b,seg(p,c,d)-.009);b=min(b,seg(p,d,e)-.006);b=min(b,seg(p,c,vec2(1.02,.50))-.006);g=ss(.004,-.004,b)*.8;for(int i=0;i<13;i++){float k=float(i);vec2 o=i<8?vec2(1.42-k*.155,.86+.10*sin(k*2.3)-.02*k*.2):vec2(1.18-(k-8.)*.06,.66-(k-8.)*.09);g=max(g,sakura(p-o,.060+.028*h1(k+2.),k*1.3));}for(int i=0;i<16;i++){float k=float(i);vec2 o=vec2(-1.5+2.6*h1(k+20.),-.80+.42*h1(k+40.)+.12);vec2 r=p-o;float a2=h1(k+60.)*6.28,cc=cos(a2),sn=sin(a2);r=vec2(cc*r.x-sn*r.y,sn*r.x+cc*r.y);g=max(g,ss(.004,-.004,length(r*vec2(1.7,1.))-.026-r.y*.3)*.8);}s*=.45;}
 else if(uK==1){s*=1.15;for(int i=0;i<6;i++){float k=float(i);vec2 o=i<3?vec2(1.20-k*.34,.62+.12*sin(k*2.)):vec2(-1.30+(k-3.)*.36,-.58+.08*sin(k*2.6));vec2 r=p-o;for(int j=0;j<3;j++){float a2=.5+float(j)*2.1+k,cc=cos(a2),sn=sin(a2);vec2 t=vec2(cc*r.x-sn*r.y,sn*r.x+cc*r.y);float l=ss(.004,-.004,length(vec2(t.x*3.4,t.y-.075))-.075);g=max(g,l*(.55+.4*ss(.006,.0,abs(t.x))));}}for(int i=0;i<9;i++){float k=float(i);vec2 o=vec2(1.55-1.5*h1(k+3.),.88-.42*h1(k+8.));g=max(g,ln(length(p-o)-.018-.02*h1(k),.004)*.8);}}
 else if(uK==2){for(int i=0;i<15;i++){float k=float(i);vec2 o=i<8?vec2(1.45-1.25*h1(k+3.),.86-.42*h1(k+9.)):vec2(-1.48+1.5*h1(k+5.),-.84+.34*h1(k+11.));g=max(g,momiji(p-o,.085+.05*h1(k+1.),h1(k+15.)*6.28));}s*=.9;}
 else{for(int i=0;i<9;i++){float k=float(i);vec2 o=i<5?vec2(1.42-k*.28,.76-.16*sin(k*2.2)-.03*k):vec2(-1.40+(k-5.)*.32,-.70+.10*sin(k*2.1));vec2 r=p-o;float R=.085+.045*h1(k+2.),l=length(r)/R,an=atan(r.y,r.x);float yk=ln(l-(.92+.07*cos(an*6.)),.045);float t=abs(fract(an/6.28318*6.+.5)-.5)/6.*6.28318*l;float br=ss(.05,.02,t)*step(l,.74)+ln(abs(l-.45)-t*1.1,.05)*step(t,.17)*step(l,.62);g=max(g,sat(yk+br)*.9);}for(int i=0;i<26;i++){float k=float(i);vec2 o=vec2(-1.5+3.*h1(k+30.),-.85+1.7*h1(k+50.));if(abs(o.y)<.36)continue;g=max(g,ss(.004,-.004,length(p-o)-.007-.007*h1(k))*.7);}s*=.5;}
 g=max(g,s*.75);g*=.72+.5*nz;float dust=step(.9982,h2(floor(u*vec2(1500.,940.))))*ss(.30,.9,max(abs(p.x)/1.6,abs(p.y)))*.34;g=max(g,dust);q.c=vec3(.5);q.m=sat(g);q.h=sat(g)*.5;q.r=.5;}`;
/* まわりの景色（つやに映る物）：奥左の大きな障子・右奥の行灯・手前のやわらかい照り返し */
export const SKY_ZEN = `
float SB=1.;
float bx(vec2 p,vec2 c,vec2 h,float s){s*=SB;vec2 d=abs(p-c)-h;return smoothstep(s,-s,max(d.x,d.y));}
float kumi(vec2 q,vec2 n){vec2 f=abs(fract(q*n)-.5);return smoothstep(.5,.5-.045*SB,f.x)*smoothstep(.5,.5-.045*SB,f.y);}
vec4 sky(vec3 d){vec4 o=vec4(0.);float y=d.y;
 // R：部屋の、うす明かり（天井の板）
 float a=mix(.16,.42,smoothstep(-.3,.9,y));if(y>.15){vec2 c=d.xz/y;a*=.80+.30*smoothstep(.02,.05,abs(fract(c.x*.8)-.5));}o.r=y<-.02?.05:a;
 // G：障子。奥に2枚、左に1枚
 if(d.z<-.04){vec2 q=d.xy/-d.z;float rt=q.x>0.?.17:1.;q.x=-abs(q.x);vec2 l=(q-vec2(-1.42,.16))/vec2(1.36,1.16);float m=bx(q,vec2(-.74,.74),vec2(.68,.58),.012);float k=kumi(l,vec2(6.,5.));k*=smoothstep(.002,.022*SB,abs(l.x-.5));o.g+=7.6*rt*m*mix(.10,1.,k)*(.72+.40*smoothstep(.0,1.3,q.y));o.g+=.30*rt*smoothstep(2.6,.4,length(q-vec2(-.7,.7)));}
 if(d.x<-.05){vec2 q=vec2(d.z,d.y)/-d.x;vec2 l=(q-vec2(-.52,.20))/vec2(1.0,1.0);float m=bx(q,vec2(-.02,.72),vec2(.50,.50),.015);o.g+=3.1*m*mix(.10,1.,kumi(l,vec2(4.,5.)));}
 // B：右奥の行灯と、手前の天井のやわらかい灯り
 {vec3 g=normalize(vec3(.88,.30,-.46));vec3 s=normalize(cross(vec3(0.,1.,0.),g)),t=cross(g,s);if(dot(d,g)>0.){vec2 q=vec2(dot(d,s),dot(d,t))/dot(d,g);o.b+=5.2*bx(q,vec2(0.),vec2(.12,.20),.015)+.45*exp(-dot(q,q)*3.5);}}
 if(d.z>.02&&y>0.){vec2 q=d.xy/d.z;o.b+=1.25*exp(-dot((q-vec2(.15,1.25))*vec2(.9,1.2),(q-vec2(.15,1.25))*vec2(.9,1.2))*1.1);o.r+=.22*exp(-dot(q-vec2(0.,.5),q-vec2(0.,.5))*.8);}
 if(y>.3){vec2 q=d.xz/y;o.b+=1.5*bx(q,vec2(.25,.62),vec2(.30,.16),.12);}
 // A：下からの火あかり
 o.a+=.5*smoothstep(.1,-.6,y)+.06;return o;}
`;
