// 帳場の3D：模様と文字（2026-12-27 担当K）。外の画像は使わず、GPUと canvas で、その場で描く
import { THREE, rng, min, max, floor, PI, TAU } from './choba3d-geo.js';
// 模様の番号
export const C = { flat: 0, sugi: 1, hinoki: 2, juraku: 3, washi: 4, brass: 5, lacq: 6, cloth: 7, glaze: 8, bake: 9, scr: 10, kuro: 11 }, CN = 12;
const WOOD = `
// 木目：年輪を、板で切った形
vec4 ring(vec2 p,float seed,float f,float wv){float w=(pf(p*vec2(1.,.5)+seed,64.)-.5)*wv+(pn(p*vec2(.5,.25)+seed*3.,64.)-.5)*wv*2.2;float r=(p.y+w)*f;float i=floor(r),q=fract(r);float a=h1(i+seed*7.);return vec4(q,a,i,w);}
`;
// 組1：木・壁・紙
export const G_WOOD = WOOD + `void pat(vec2 u,inout Q q){
 if(uK==0){q.c=vec3(1.);q.r=.5;}
 else if(uK==1){ // 杉の板：まっすぐな細かい目（たて）。古びた黒茶
  vec2 p=u.yx;float w=(pn(p*vec2(1.,3.)+.3,vec2(1.,3.))-.5)*.10+(pn(p*vec2(2.,5.)+.7,vec2(2.,5.))-.5)*.030+(pn(p*vec2(5.,16.),vec2(5.,16.))-.5)*.006;float r=(p.y+w)*34.,f=fract(r),i=mod(floor(r),34.);float a=hp(vec2(i,3.),vec2(34.,99.)),wd=.45+.40*hp(vec2(i,8.),vec2(34.,99.));float late=ss(wd-.30,wd+.18,f)*ss(1.,.93,f);
  float gr=pn(p*vec2(7.,520.),vec2(7.,520.))*.6+pn(p*vec2(16.,900.),vec2(16.,900.))*.4,st=pf(p*vec2(2.,7.),vec2(2.,7.)),bl=pn(p*vec2(1.,2.)+4.,vec2(1.,2.));q.c=mix(vec3(.455,.335,.240),vec3(.270,.180,.122),late*(.30+.70*a))*(.84+.30*gr)*(.74+.40*st+.20*bl);q.h=(1.-late)*-.22+gr*.22;q.r=.50+.14*gr-.08*late;q.a=.90+.10*gr;}
 else if(uK==2){ // 檜：白く、細かい目（よこ）
  vec2 p=u;float w=(pf(p*vec2(2.,2.),2.)-.5)*.16+(pn(p*vec2(1.,1.)+.3,1.)-.5)*.10;float r=(p.y+w)*18.,f=fract(r),i=floor(r),a=hp(vec2(i,5.),vec2(18.,99.));float late=ss(.55,.95,f)*ss(1.,.965,f);float gr=pn(p*vec2(5.,300.),vec2(5.,300.))*.6+pn(p*vec2(12.,620.),vec2(12.,620.))*.4;
  q.c=mix(vec3(.86,.735,.565),vec3(.69,.52,.345),late*(.35+.5*a))*(.90+.16*gr)*(.90+.18*pf(p*3.,3.));q.h=gr*.25-late*.15;q.r=.56+.12*gr;}
 else if(uK==3){ // 聚楽壁：砂とわら
  float a=pf(u*5.,5.),b=pf(u*48.+3.,48.),s=pn(u*220.,220.);float w=0.;for(int i=0;i<3;i++){float k=float(i);vec2 g=u*(20.+k*7.),n=floor(g),f=fract(g)-.5;float P=20.+k*7.;float an=hp(n+k*9.,vec2(P))*3.14159;vec2 d=vec2(cos(an),sin(an));float l=dot(f,d),c=dot(f,vec2(-d.y,d.x));w=max(w,ss(.022,.008,abs(c))*ss(.34,.26,abs(l))*step(.60,hp(n+k*31.,vec2(P))));}
  q.c=vec3(.66,.565,.42)*(.92+.16*a)*(.88+.24*b);q.c=mix(q.c,vec3(.82,.72,.52),w*.5);q.c*=.92+.16*s;q.h=b*.9+s*.35+w*.35;q.r=.90;q.a=.84+.16*b;}
 else if(uK==4){ // 和紙：長い繊維と、光のむら
  float f=0.;for(int i=0;i<5;i++){float k=float(i),P=4.+k*3.;vec2 g=u*P,n=floor(g),r=fract(g)-.5;float an=hp(n+k*13.,vec2(P))*6.28,cv=(hp(n+k*17.,vec2(P))-.5)*2.2;vec2 d=vec2(cos(an),sin(an));float l=dot(r,d),c=dot(r,vec2(-d.y,d.x))+cv*l*l;f+=ss(.016,.003,abs(c))*ss(.42,.2,abs(l))*(.35+.65*hp(n+k*23.,vec2(P)));}
  float m=pf(u*7.,7.),e=pf(u*vec2(60.,60.),60.);q.c=vec3(.93,.885,.80)*(.86+.22*m)*(.94+.12*e)+f*.07;q.h=f*.5+e*.4;q.r=.86;q.m=sat(f*.7+m*.5);}
 else { // 黒くふいた古い木（柱・枠）
  vec2 p=u;float w=(pn(p*vec2(1.,3.)+.4,vec2(1.,3.))-.5)*.10+(pn(p*vec2(3.,7.),vec2(3.,7.))-.5)*.02;float r=(p.y+w)*30.,f=fract(r),a=hp(vec2(mod(floor(r),30.),2.),vec2(30.,99.));float late=ss(.35,.9,f)*ss(1.,.94,f)*(.4+.6*a),gr=pn(p*vec2(6.,460.),vec2(6.,460.));q.c=mix(vec3(.225,.140,.090),vec3(.125,.072,.046),late)*(.76+.42*gr)*(.78+.44*pf(p*vec2(2.,4.),vec2(2.,4.)));q.h=gr*.35-late*.2;q.r=.38+.16*gr;q.a=.88+.12*gr;}
}`;
// 組2：金物・漆・布・焼きもの・黒電話・細かいきず
export const G_HARD = `
float scr(vec2 u,float P,float seed,float w){vec2 g=u*P,n=floor(g),f=fract(g)-.5;float an=hp(n+seed,vec2(P))*6.283,o=(hp(n+seed+5.,vec2(P))-.5)*.5;vec2 d=vec2(cos(an),sin(an));float c=dot(f,vec2(-d.y,d.x))+o,l=dot(f,d);return ss(w,0.,abs(c))*ss(.5,.25,abs(l))*step(.45,hp(n+seed+11.,vec2(P)));}
void pat(vec2 u,inout Q q){
 if(uK==0){ // 真ちゅう：使いこんだ、くもりと、みがかれた角
  float a=pf(u*4.,4.),b=pf(u*22.+4.,22.),s=scr(u,9.,1.,.02)+scr(u,14.,2.,.02)+scr(u,21.,3.,.03);float t=ss(.42,.66,a*.7+b*.35);q.c=mix(vec3(.96,.84,.56),vec3(.70,.53,.30),t*.75);q.c=mix(q.c,vec3(.40,.36,.24),ss(.60,.80,b)*t*.5);q.h=-s*.4+b*.25;q.r=.26+.30*t+.10*b-.06*s;q.a=1.-t*.25;}
 else if(uK==1){ // 漆：ごく細かいきずと、ふいたあと
  float a=pf(u*3.,3.),s=0.;for(int i=0;i<4;i++)s+=scr(u+a*.02,7.+float(i)*6.,float(i)*7.+3.,.008);q.c=vec3(1.)*(.94+.10*a);q.h=-s*.35;q.r=.10+.10*a+s*.18;q.m=s;}
 else if(uK==2){ // 布：平織り
  vec2 g=u*64.;vec2 f=fract(g)-.5,n=floor(g);float ck=mod(n.x+n.y,2.);float a=sqrt(max(0.,.25-f.x*f.x*.8)),b=sqrt(max(0.,.25-f.y*f.y*.8));float h=ck>.5?a:b;float v=hp(vec2(n.x,1.),vec2(64.))*.5+hp(vec2(n.y,2.),vec2(64.))*.5;q.c=vec3(.80+.26*v)*(.55+.9*h);q.h=h*1.1;q.r=.88;q.a=.45+1.1*h;}
 else if(uK==3){ // うわぐすり：貫入（細いひび）と、ゆるい波
  vec3 v=vo(u*9.+pf(u*8.,8.)*.7,vec2(9.));float c=ss(.05,.0,v.y-v.x),a=pf(u*3.,3.),b=pf(u*34.,34.);q.c=vec3(1.)*(.92+.14*a)*(1.-c*.20)*(1.-ss(.70,.85,b)*.10);q.h=a*.8-c*.10;q.r=.12+.08*a+c*.12;}
 else if(uK==4){ // 黒電話の樹脂：つやと、ふきあとと、ほこり
  float a=pf(u*4.,4.),s=scr(u,11.,3.,.012)+scr(u,18.,8.,.014)+scr(u,30.,9.,.02),d=pn(u*300.,300.);q.c=vec3(1.)*(.9+.2*a);q.h=-s*.25+a*.4;q.r=.12+.14*a+s*.15+ss(.93,1.,d)*.4;q.m=ss(.90,1.,d);}
 else { // アクリルの細かいきず
  float s=0.;for(int i=0;i<7;i++)s+=scr(u,5.+float(i)*4.,float(i)*3.+1.,.012+.002*float(i));float a=pf(u*5.,5.);q.c=vec3(s);q.h=-s*.4+a*.12;q.r=.04+.10*a+s*.25;q.m=s;}
}`;
// けやきの一枚板（長い1枚。くり返さない）。u は板の横、v は奥ゆき
export const G_KEYAKI = `void pat(vec2 u,inout Q q){vec2 p=vec2(u.x*5.,u.y);
 // 木の芯から外れた所を切った板：山形の年輪が、左右へ流れる
 float w=(pf(p*vec2(.9,1.6)+2.,64.)-.5)*.30+(pn(p*vec2(.35,.8)+9.,64.)-.5)*.34;float ax=.50+(pn(vec2(p.x*.5,3.),64.)-.5)*.55;float d=(p.y-ax)+w*.35;float z=.28+.10*sin(p.x*.9+1.)+(pn(p*vec2(.55,.9)+30.,64.)-.5)*.42+w*.32;float rr=sqrt(d*d*2.1+z*z)*17.+w*1.2;
 float i=floor(rr),f=fract(rr),a=h1(i*1.7+3.);float early=ss(.0,.05,f)*ss(.42,.10,f);        // 春の目：太い穴がならぶ、濃いすじ
 vec2 g=vec2(p.x*36.,p.y*420.);float por=ss(.52,.80,pn(g,vec2(4096.))*.62+pn(g*vec2(2.3,1.9)+7.,vec2(8192.))*.38);float fine=pn(vec2(p.x*9.,p.y*900.),vec2(8192.)),sh=pf(p*vec2(1.6,2.6)+5.,64.);
 float ray=ss(.70,.95,pn(vec2(p.x*160.,p.y*60.),vec2(8192.)))*.5;                                   // 横にちらちら光る、放射の組織
 vec3 c=mix(vec3(.665,.485,.310),vec3(.520,.345,.200),ss(.30,1.,f)*(.5+.5*a));c=mix(c,vec3(.270,.155,.085),early*(.50+.45*por)*(.6+.4*a));c*=1.-por*.20*(1.-early);c*=.86+.18*fine;c*=.70+.62*sh;c=mix(c,c*vec3(1.18,1.02,.80),ray*.5);
 float kn=length((p-vec2(1.28,.36))*vec2(1.,2.));c=mix(c,vec3(.13,.05,.02),ss(.055,.02,kn)*.8);
 q.c=c;q.h=-early*por*.55-por*.18+fine*.06;q.r=.16+.10*por*early+.06*sh+.05*fine;q.a=1.-.35*early*por;q.m=sat(.45+ray+(sh-.5)*.9+(pn(p*vec2(3.,2.)+w*6.,64.)-.5)*.9);}`;
// お膳や棚のために、まわりの景色（つやに映る物）。帳場：上の灯り・行灯・窓・天井
export const SKY_CHOBA = `
float bx(vec2 p,vec2 c,vec2 h,float s){vec2 d=abs(p-c)-h;return smoothstep(s,-s,max(d.x,d.y));}
vec4 sky(vec3 d){vec4 o=vec4(0.);float y=d.y;
 // R：部屋のうす明かり。天井の板と梁、床の暗さ
 float a=mix(.10,.34,smoothstep(-.6,.9,y));if(y>.05){vec2 c=d.xz/y;float b=smoothstep(.06,.0,abs(fract(c.x*.55+.2)-.5)-.40);a*=.62+.5*b;a+=.35*exp(-dot(c-vec2(-.2,1.2),c-vec2(-.2,1.2))*2.2);}o.r=a;
 // G：行灯（右手）。紙の四角と、まわりのあかり
 vec3 g=normalize(vec3(.92,.16,-.10));float k=max(dot(d,g),0.);vec3 s=normalize(cross(vec3(0.,1.,0.),g)),t=cross(g,s);if(dot(d,g)>.0){vec2 q=vec2(dot(d,s),dot(d,t))/dot(d,g);o.g+=7.5*bx(q,vec2(0.),vec2(.13,.24),.012)*(1.-.75*bx(q,vec2(0.),vec2(.006,.24),.004))*(1.-.7*bx(q,vec2(0.,-.02),vec2(.13,.005),.003));}o.g+=.42*pow(k,6.)+.06;
 // B：鍵の板の上の、横に長い灯りと、照らされた壁
 if(d.z<-.02){vec2 q=d.xy/-d.z;o.b+=.62*smoothstep(-.35,.75,q.y)*smoothstep(1.9,1.0,q.y)*smoothstep(1.6,.8,abs(q.x));o.b+=16.*bx(q,vec2(0.,1.12),vec2(1.15,.030),.012);}else{o.b+=.05*smoothstep(-.2,.6,y);}
 if(y>.1){vec2 q=d.xz/y;o.b+=6.*bx(q,vec2(.1,1.5),vec2(.9,.05),.03);}
 // うしろ（客の側）の、つり行灯と、廊下のあかり
 if(d.z>.02){vec2 q=d.xy/d.z;o.g+=1.5*bx(q,vec2(-.62,.62),vec2(.12,.20),.06)+1.7*bx(q,vec2(.78,.70),vec2(.13,.22),.06)+.35*exp(-dot(q-vec2(0.,.45),q-vec2(0.,.45))*1.4);o.b+=1.1*bx(q,vec2(.05,1.35),vec2(.75,.10),.10)+.30*exp(-dot(q-vec2(-.1,.8),q-vec2(-.1,.8))*1.8);o.r+=.10*exp(-dot(q,q)*.5);}
 // A：左の窓（たて格子）
 if(d.x<-.05){vec2 q=vec2(d.z,d.y)/-d.x;float w=bx(q,vec2(-.72,.30),vec2(.26,.52),.02);w*=1.-.8*smoothstep(.022,.012,abs(fract(q.x*5.2+.1)-.5)*.19);w*=1.-.8*smoothstep(.02,.01,abs(q.y-.32));o.a+=2.6*w;}o.a+=.05*smoothstep(.2,-.9,d.x);return o;}
`;

/* ── 文字の絵（canvas）── */
export const FNT = '"Kaisei Decol","Shippori Mincho","Yuji Syuku","Hiragino Mincho ProN","Yu Mincho","BIZ UDPMincho",serif';
export const KEYS = ['ota', 'kai', 'dai', 'tel', 'hp', 'joren'];
export const COL = { ota: 0xd9503f, kai: 0x3f6fb5, dai: 0xc9992e, tel: 0x7a8f5a, hp: 0x3fa79a, joren: 0xe9dfc8, shut: 0x8b8078 };
const NAMES = '松竹梅藤桐萩桂楓桜椿菊蘭葵橘柳桃杏蓮楠柊泉滝霞雲月雪鶴亀鷺鳳'.split('');
// 部屋の名：30までは木や花の名、それより多い宿は数字（4と9は、昔の宿では使わない）
export const roomName = (i, n) => { if (n <= 30) return NAMES[i % 30]; const D = [1, 2, 3, 5, 6, 7, 8, 10, 11, 12, 13, 15, 16, 17, 18], F = [2, 3, 5, 6]; return String(F[floor(i / 15) % 4] * 100 + D[i % 15]); };
// 絵の中の場所：部屋の名 60（10×6）＋ 札の字 8
export const CELL = 102, TW = 1024, TH = 1024;
// 字の仕組みを、いちばんはじめに起こしておく（GPUが忙しくなってからだと、ここで画面が止まる）
export function* wakeText(c) { const g = c.getContext('2d'); g.fillRect(0, 0, 4, 4); yield 1; for (const f of FNT.split(',')) { g.font = `700 24px ${f}`; g.fillText('1', 50, 50); yield 1; g.fillText('松', 50, 50); yield 1; } }
export function drawNames(c, n) { for (const _ of namesG(c, n)) void _; }
// 少しずつ描く（字の形をはじめて読みこむ時は、1字ずつでも時間がかかる）
export function* namesG(c, n) {
  const g = c.getContext('2d'); g.textAlign = 'center';  g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, TW, TH); g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle';
  for (let i = 0; i < min(n, 60); i++) { const s = roomName(i, n), x = (i % 10 + .5) * CELL, y = (floor(i / 10) + .5) * CELL; g.font = `700 ${s.length > 2 ? 54 : 84}px ${FNT}`; g.fillText(s, x, y + 3, CELL - 6); if (i % 3 === 2) yield; }
  let i = 0; for (const s of ['予', '海', '旅', '電', '宿', '常', '休', '満']) { g.font = `700 108px ${FNT}`; g.fillText(s, (i++ + .5) * 128, 736); if (i % 3 === 2) yield; }
}
// 日めくり：大きな数字
export function drawCal(c, m, d, hol) { const g = c.getContext('2d'), W = c.width, H = c.height; g.fillStyle = '#f6efe0'; g.fillRect(0, 0, W, H); const k = hol ? '#b8321f' : '#1c1713'; g.fillStyle = k; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `700 40px ${FNT}`; g.fillText(m + '月', W / 2, 40); g.fillRect(24, 68, W - 48, 2); g.font = `700 ${d > 9 ? 150 : 168}px ${FNT}`; g.fillText(String(d), W / 2, 162, W - 30); g.fillRect(24, 246, W - 48, 2); g.font = `700 30px ${FNT}`; g.fillText(hol ? '休みの前' : ' ', W / 2, 272); }

/* 宿帳の1見開き。R＝墨の濃さ G＝行の頭の丸。読めなくてよい、筆の字の列（1行＝1組、右から左へ）。返り値＝行ごとの通り道の番号 */
export const PG = { w: 1024, h: 700, n: 24 };
// 1行のまん中（絵の横の画素）
export const lineX = i => PG.w - 92 - (i + .5) * (PG.w - 126) / PG.n - (i < PG.n / 2 ? 0 : 16) + 8;
export function* drawPage(c, pg, seed = 1) {
  const g = c.getContext('2d'), { w, h, n } = PG, r = rng(seed * 977 + 13); g.globalCompositeOperation = 'source-over'; g.fillStyle = '#000'; g.fillRect(0, 0, w, h); g.globalCompositeOperation = 'lighten';
  const fill = max(0, min(1, +pg.fill || 0)), K = Object.entries(pg.by || {}).filter(q => q[1] > 0 && KEYS.includes(q[0])), S = K.reduce((a, q) => a + q[1], 0) || 1, cnt = fill > 0 ? max(1, Math.round(n * fill)) : 0, L = []; { const a = (K.length ? K : [['tel', 1]]).map(([k, v]) => [k, v / S * cnt]).map(([k, v]) => [k, floor(v), v % 1]); let left = cnt - a.reduce((s, x) => s + x[1], 0); a.sort((x, y) => y[2] - x[2]); for (let i = 0; left-- > 0; i++) a[i % a.length][1]++; for (const x of a) for (let i = 0; i < x[1]; i++) L.push(x[0]); for (let i = L.length - 1; i > 0; i--) { const j = floor(r() * (i + 1));[L[i], L[j]] = [L[j], L[i]]; } }
  // 右のページの右はしに、月の名
  g.fillStyle = 'rgb(255,0,0)'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `700 50px ${FNT}`; const T = String(pg.t || ''), nm = T.match(/^(\d+)(.*)$/), hd = nm ? [nm[1], ...nm[2]] : [...T]; hd.slice(0, 5).forEach((s, i) => g.fillText(s, w - 44, 66 + i * 56, 64)); yield;
  const dx = (w - 126) / n;
  for (let i = 0; i < n; i++) {
    const x = lineX(i); g.fillStyle = 'rgb(26,0,0)'; g.fillRect(x - dx / 2, 38, 1.4, h - 76); if (i >= cnt) continue; g.fillStyle = 'rgb(0,255,0)'; g.beginPath(); g.arc(x, 62, 9, 0, TAU); g.fill(); let y = 100; const nw = 3 + floor(r() * 3), sz = dx * (.64 + r() * .16);
    for (let k = 0; k < nw; k++) { const long = 1 + floor(r() * 3); for (let j = 0; j < long && y < h - 70; j++) { glyph(g, x + (r() - .5) * 2.4, y, sz * (k ? .86 : 1), r); y += sz * (k ? .98 : 1.12); } y += sz * (.35 + r() * .5); }
    if (i % 4 === 3) yield;
  }
  return L;
}
// 筆の字のような形：よこ・たて・はらい・点を、字らしく重ねる
function glyph(g, x, y, s, r) {
  const st = (x0, y0, x1, y1, w0, w1, bow = 0) => { const n = 7, dx = x1 - x0, dy = y1 - y0, l = Math.hypot(dx, dy) || 1, nx = -dy / l, ny = dx / l; for (let i = 0; i <= n; i++) { const t = i / n, b = Math.sin(t * PI) * bow, w = (w0 + (w1 - w0) * t) * (.82 + .36 * Math.abs(Math.cos(t * PI))); g.beginPath(); g.ellipse(x + (x0 + dx * t + nx * b) * s, y + (y0 + dy * t + ny * b) * s, w * s, w * s * .82, .7, 0, TAU); g.fill(); } };
  g.fillStyle = `rgb(${200 + floor(r() * 55)},0,0)`; const k = floor(r() * 6), j = () => (r() - .5) * .07, w = .058 + r() * .02;
  if (k === 0) { st(-.36, -.30 + j(), .36, -.34 + j(), w, w * 1.2); st(-.30, .02 + j(), .30, -.02, w, w); st(0, -.46, 0 + j(), .42, w * 1.2, w * .8); st(-.05, .04, -.38, .42, w, w * .3, .05); st(.05, .04, .40, .40, w * .8, w * 1.4, -.04); }
  else if (k === 1) { st(-.32, -.36, -.32, .34, w, w); st(-.32, -.36, .32, -.38, w, w); st(.32, -.38, .30, .36, w * 1.2, w); st(-.30, -.02, .28, -.04, w * .8, w * .8); st(-.30, .32, .30, .30, w * .8, w); }
  else if (k === 2) { st(-.40, -.18, .40, -.24, w, w * 1.3); st(.02, -.46, -.30, .40, w * 1.2, w * .3, .08); st(.04, -.18, .40, .42, w * .7, w * 1.5, -.08); }
  else if (k === 3) { for (let i = 0; i < 3; i++) st(-.28 + j(), -.34 + i * .20, .28, -.37 + i * .20 + j(), w * .9, w); st(-.02, -.44, 0, .30, w, w); st(-.38, .36, .40, .33, w * 1.1, w * 1.2); }
  else if (k === 4) { st(-.30, -.42, -.42, .02, w, w * .5, .03); st(-.30, -.12, -.30, .44, w, w); st(-.05, -.32, .38, -.35, w, w); st(.16, -.34, .14, .40, w * 1.1, w * .9); st(-.06, .02, .36, 0, w * .8, w); st(-.10, .38, .42, .36, w, w * 1.2); }
  else { st(-.10, -.44, .12, -.34, w, w * 1.3); st(-.38, -.18, .38, -.22, w, w); st(-.24, .04, -.30, .40, w, w * .8); st(-.24, .04, .26, .02, w * .8, w); st(.26, .02, .24, .40, w, w * .8); st(-.26, .36, .24, .34, w * .7, w * .8); }
}
export const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d', { willReadFrequently: true }); return c; };   // CPU側に置く（GPUへ送る時に止まらない）
export const tex = (c, o = {}) => { const t = new THREE.CanvasTexture(c); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; t.colorSpace = THREE.NoColorSpace; Object.assign(t, o); return t; };
