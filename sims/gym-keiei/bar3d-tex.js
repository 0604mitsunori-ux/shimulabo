// バーベルの3D：模様と字（2026-12-27 担当B）。ゴム・鉄・ローレット・木・布・チョークは、GPUでその場で計算して描く。外の画像は使わない
import { KIND, KEYS, yenT } from './bar3d-num.js';
export const Z = { flat: 0, rubber: 1, crumb: 2, steel: 3, knurl: 4, ply: 5, floor: 6, wall: 7, cloth: 8, chalk: 9, brick: 10, mesh: 11 }, ZN = 12;
export const G_BAR = `
float sn2(float x){return sin(x*6.28318);}
float cap(vec2 p,vec2 a,vec2 b,float r){vec2 q=p-a,d=b-a;return length(q-d*sat(dot(q,d)/dot(d,d)))-r;}
// 小さな手形（チョーク）：手のひら・4本の指・親指
float hand(vec2 p,float s){p/=s;float d=length((p-vec2(0.,-.10))*vec2(1.,.95))-.23;for(int i=0;i<4;i++){float k=float(i)-1.5;d=min(d,cap(p,vec2(k*.125,.08),vec2(k*.185,.44-.05*k*k),.052));}d=min(d,cap(p,vec2(-.17,-.10),vec2(-.40,.12),.058));return d*s;}
void pat(vec2 u,inout Q q){
 if(uK==0){q.c=vec3(1.);q.r=.5;}
 else if(uK==1){ // 重りのゴム：こまかいつぶと、すれたあと
  float a=pf(u*5.,5.),d=pf(u*42.,42.);vec3 v=vo(u*70.,vec2(70.));float pit=ss(.22,.05,v.x)*step(.80,v.z),sc=0.;for(int i=0;i<3;i++){float k=float(i);vec2 g=u*(3.+k*2.),n=floor(g),f=fract(g)-.5;float an=hp(n+k*7.,vec2(3.+k*2.))*6.28,o=(hp(n+k*9.+3.,vec2(3.+k*2.))-.5)*.5;vec2 dd=vec2(cos(an),sin(an));sc+=ss(.012,.0,abs(dot(f,vec2(-dd.y,dd.x))+o))*ss(.42,.1,abs(dot(f,dd)))*step(.45,hp(n+k*13.,vec2(3.+k*2.)));}
  q.c=vec3(1.)*(.86+.20*a+.06*d)*(1.-pit*.25)+sc*.05;q.h=d*.55-pit*.6-sc*.3+a*.2;q.r=.60+.16*(a-.5)-sc*.05+.08*d;q.a=1.-pit*.35;}
 else if(uK==2){ // 台の下のゴムの床：つぶをかためた板。灰と、ライムのつぶ
  vec3 v=vo(u*46.,vec2(46.)),w=vo(u*90.+.3,vec2(90.));float e=ss(.0,.16,v.y-v.x),a=pf(u*4.,4.);vec3 c=vec3(.105,.11,.118)*(.75+.5*v.z);c=mix(c,vec3(.40,.42,.44),step(.88,v.z)*.8);c=mix(c,vec3(.56,.72,.12),step(.965,fract(v.z*7.31))*.85);q.c=c*(.80+.35*a);q.h=e*.6+w.z*.3;q.r=.82;q.a=.55+.45*e;}
 else if(uK==3){ // 鉄・クローム：ろくろ目（u の向きに走る）と、小さな傷
  float l=pn(vec2(u.x*3.,u.y*220.),vec2(3.,220.))*.6+pn(vec2(u.x*5.,u.y*90.),vec2(5.,90.))*.4,a=pf(u*4.,4.);q.c=vec3(1.)*(.90+.12*l);q.h=l*.35;q.r=.34+.20*(l-.5)+.22*a;}
 else if(uK==4){ // ローレット：ななめのきざみ（四角すいのつぶ）
  vec2 g=vec2(u.x+u.y,u.x-u.y)*12.,f=abs(fract(g)-.5)*2.;float h=1.-max(f.x,f.y);h=ss(0.,.75,h);float a=pf(u*6.,6.);q.c=vec3(1.)*(.62+.42*h);q.h=h;q.r=.42-.12*h+.1*a;q.a=.45+.55*h;}
 else if(uK==5){ // 台の床：かえでの板。1枚ずつ色がちがう。すり傷と、にぶいつや
  float N=6.,y=u.y*N,i=floor(y),f=fract(y),jx=u.x*2.+hp(vec2(i,3.),vec2(N,9.)),b=floor(jx),fx=fract(jx),id=hp(vec2(mod(b,2.)+i*5.,1.),vec2(97.,9.));vec2 p=vec2(u.x*2.+id*7.,u.y*N+id*3.);
  float w=pn(p*vec2(2.,1.5)+.4,vec2(4.,N*1.5))*.6,g1=fract((f+w*.9+id)*(2.5+2.*id)),late=ss(.35,.95,g1)*ss(1.,.93,g1),fi=pn(vec2(u.x*14.,u.y*420.),vec2(14.,420.))*.55+pn(vec2(u.x*30.,u.y*900.),vec2(30.,900.))*.45;
  vec3 c=mix(vec3(.80,.625,.405),vec3(.655,.455,.255),late*.55+id*.45);c*=.86+.22*fi;c=mix(c,c*vec3(.80,.72,.62),step(.80,id)*.6);float gp=min(ss(.0,.035,f)*ss(1.,.965,f),ss(.0,.006,fx)*ss(1.,.994,fx));float sc=ss(.80,.9,pn(vec2(u.x*5.+u.y*3.,u.y*170.),vec2(5.,170.)))*.12;q.c=c*mix(.22,1.,gp)*(1.-sc*.4);q.h=gp*.9+fi*.12-late*.08;q.r=.36+.16*fi+sc*1.4+.1*late;q.a=mix(.35,1.,gp);}
 else if(uK==6){ // 体育館の床：細い板
  float N=16.,y=u.y*N,i=floor(y),f=fract(y),jx=u.x*3.+hp(vec2(i,5.),vec2(N,9.))*3.,fx=fract(jx),id=hp(vec2(floor(jx)*3.+i*7.,2.),vec2(97.,9.));float fi=pn(vec2(u.x*20.+id*9.,u.y*640.),vec2(20.,640.)),gp=min(ss(0.,.05,f)*ss(1.,.95,f),ss(0.,.008,fx)*ss(1.,.992,fx));q.c=mix(vec3(.62,.42,.235),vec3(.46,.29,.15),id)*(.82+.30*fi)*mix(.35,1.,gp);q.h=gp*.8+fi*.1;q.r=.20+.12*fi+.08*id;q.a=mix(.5,1.,gp);}
 else if(uK==7){float a=pf(u*3.,3.),d=pf(u*30.,30.),s=ss(.55,.85,pf(u*vec2(9.,2.),vec2(9.,2.)));q.c=vec3(1.)*(.84+.22*a+.08*d)*(1.-s*.12);q.h=d*.6+a*.3;q.r=.80;}
 else if(uK==8){ // 布：あみ目
  vec2 g=u*vec2(60.,46.);vec2 f=fract(g)-.5;f.y+=abs(f.x)*.7-.17;float h=ss(.62,.1,length(f*vec2(1.25,1.))),a=pf(u*5.,5.);q.c=vec3(1.)*(.80+.18*h+.10*(a-.5));q.h=h*.7+a*.5;q.r=.92;q.a=.6+.4*h;}
 else if(uK==9){ // チョーク：こすれたあと（印）と、小さな手形
  float a=pf(u*4.,4.),b=pf(u*11.+2.,11.),d=pf(u*60.,60.),m=0.;float sk=pf(vec2(u.x*3.+u.y*2.,u.y*22.-u.x*4.)+7.,1.);m=ss(.58,.86,a*.62+b*.44)*.34*(.35+.9*d)*(.55+.6*sk);for(int i=0;i<7;i++){float k=float(i);vec2 c=vec2(hp(vec2(k,1.),vec2(19.)),hp(vec2(k,5.),vec2(19.)));vec2 p=u-c;p-=floor(p+.5);float an=(hp(vec2(k,9.),vec2(19.))-.5)*1.6,cs=cos(an),s=sin(an);p=vec2(cs*p.x-s*p.y,s*p.x+cs*p.y);if(hp(vec2(k,11.),vec2(19.))>.5)p.x=-p.x;float h=hand(p,.105+.03*hp(vec2(k,13.),vec2(19.)));m=max(m,ss(.006,-.006,h)*(.30+.85*ss(.28,.66,pf(u*26.+k,26.)))*(.55+.45*hp(vec2(k,15.),vec2(19.))));}
  q.c=vec3(.93,.94,.95);q.m=sat(m);q.h=m*.4+d*.2;q.r=.92;}
 else if(uK==10){ // うしろの壁の板：たての羽目板
  float N=10.,x=u.x*N,i=floor(x),f=fract(x),id=hp(vec2(i,3.),vec2(N,9.)),fi=pn(vec2(u.x*300.,u.y*6.+id*5.),vec2(300.,6.)),gp=ss(0.,.06,f)*ss(1.,.94,f);q.c=vec3(1.)*(.74+.26*id)*(.82+.28*fi)*mix(.25,1.,gp);q.h=gp;q.r=.55+.15*fi;q.a=mix(.4,1.,gp);}
 else { // あなのあいた板（灯りの箱・スピーカー）
  vec2 g=u*24.,f=fract(g)-.5;float h=ss(.30,.22,length(f));q.c=vec3(1.)*(1.-h*.85);q.h=-h;q.r=.5;q.a=1.-h*.7;}
}`;
/* まわりの景色（クロームやゴムに映る物）。R 体育館のうす明かり・青い窓／G 上のおおきな灯り／B うしろの光（ライム）／A 判定の灯り */
export const SKY_BAR = `
float SB=1.;
float bx(vec2 p,vec2 c,vec2 h,float s){s*=SB;vec2 d=abs(p-c)-h;return smoothstep(s,-s,max(d.x,d.y));}
vec4 sky(vec3 d){vec4 o=vec4(0.);float y=d.y;
 o.r=mix(.06,.17,smoothstep(-.35,.9,y));if(d.z<-.06){vec2 q=d.xy/-d.z;float f=abs(fract(q.x*2.6)-.5);o.r+=2.1*bx(q,vec2(0.,.60),vec2(1.7,.13),.02)*smoothstep(.46,.42,f)*step(.04,abs(fract(q.y*9.)-.5));o.r+=.10*exp(-abs(q.y-.5)*2.);}
 if(d.z>.05){vec2 q=d.xy/d.z;o.r+=.85*bx(q,vec2(-.9,.62),vec2(.55,.26),.10)+.55*bx(q,vec2(1.2,.75),vec2(.30,.30),.10);}
 if(y>.06){vec2 q=d.xz/y;o.g+=11.*bx(q,vec2(-.10,.42),vec2(.95,.075),.02)+6.5*bx(q,vec2(.0,-.30),vec2(1.10,.055),.02)+3.2*bx(q,vec2(-.9,1.15),vec2(.40,.16),.05)+.42*exp(-dot(q,q)*.35);}
 o.g+=.30*smoothstep(.05,-.55,y);
 {vec2 a=vec2(atan(d.x,-d.z),y);o.b+=3.4*bx(a,vec2(1.05,.22),vec2(.055,.46),.02)+3.4*bx(a,vec2(-1.05,.22),vec2(.055,.46),.02);}
 if(d.z<-.1){vec2 q=d.xy/-d.z-vec2(0.,.62);for(int i=-1;i<=1;i++)o.a+=9.*smoothstep(.055*SB,.045,length(q-vec2(float(i)*.17,0.)));o.a+=.35*exp(-dot(q,q)*2.);}
 return o;}
`;
/* ── 字 ── */
export const FNT = '"Zen Kaku Gothic New","Noto Sans JP","Hiragino Kaku Gothic ProN","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
let fam = FNT; export const setFont = f => { fam = f && !/^(serif|sans-serif|times|"?times new roman"?)/i.test(f.trim()) ? f + ',' + FNT : FNT; };
const F = (w, px) => `${w} ${px}px ${fam}`;
export const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d', { willReadFrequently: false }); g.textAlign = 'center'; g.textBaseline = 'middle'; return [c, g]; };
const fit = (g, s, w, px, wt = 900) => { g.font = F(wt, px); const m = g.measureText(s).width; if (m > w) { px *= w / m; g.font = F(wt, px); } return px; };
// 重りの面の字：横4×たて3 の升。升の中は、上に名前・下に金額（まん中は穴）
export const FACE = [4, 3], drawFace = (g, S, i, k, name, yen) => {
  const x = (i % 4 + .5) * S, y = ((i / 4 | 0) + .5) * S; g.save(); g.beginPath(); g.rect(x - S / 2, y - S / 2, S, S); g.clip(); g.clearRect(x - S / 2, y - S / 2, S, S); g.fillStyle = '#fff'; g.translate(x, y); g.scale(S / 512, S / 512); const nm = [...(name || KIND[k]?.t || '')]; let L = [nm.join('')]; if (nm.length > 5) { const j = nm.indexOf('と'); const c = j > 1 && j < nm.length - 2 ? j + 1 : Math.ceil(nm.length / 2); L = [nm.slice(0, c).join(''), nm.slice(c).join('')]; }
  if (L.length === 1) { fit(g, L[0], 262, 104); g.fillText(L[0], 0, -138); } else { fit(g, L[0], 210, 64); g.fillText(L[0], 0, -176); fit(g, L[1], 280, 68); g.fillText(L[1], 0, -108); } fit(g, yenT(yen), 270, 92); g.fillText(yenT(yen), 0, 140); g.lineWidth = 7; g.strokeStyle = '#fff'; for (const s of [0, Math.PI]) { g.beginPath(); g.arc(0, 0, 212, s - .28, s + .28); g.stroke(); } g.restore();
};
// 重りのふちの字（たて書き）：1本＝幅 S×高さ 8S
export const drawRim = (g, S, i, k, name, yen) => {
  const H = S * 8, x = (i + .5) * S; g.save(); g.beginPath(); g.rect(i * S, 0, S, H); g.clip(); g.clearRect(i * S, 0, S, H); g.fillStyle = '#fff'; const nm = [...(name || KIND[k]?.t || '')], yn = yenT(yen), m = yn.match(/^([\d,.]+)(.*)$/), T = [...nm.map(c => [c, 1]), ['', .35], [m ? m[1] : yn, 1], ...(m ? [...m[2]].map(c => [c, .86]) : [])], tot = T.reduce((a, t) => a + t[1], 0), p = Math.min(S * .92, H * .96 / tot); let y = H / 2 - p * tot / 2; for (const [c, h] of T) { if (c) { g.save(); g.translate(x, y + p * h / 2); if (/[ー〜（）]/.test(c)) g.rotate(Math.PI / 2); fit(g, c, S * .92, p * .94); g.fillText(c, 0, p * .03); g.restore(); } y += p * h; } g.restore();
};
// 台の前の電光板：いまの重さ（毎月かならず出ていくお金の合計）
export const drawLed = (g, W, H, yen, sub = '今月の重さ') => { g.clearRect(0, 0, W, H); g.fillStyle = '#fff'; g.textAlign = 'left'; fit(g, sub, W * .30, H * .42, 800); g.fillText(sub, W * .035, H * .53); g.textAlign = 'right'; const s = yenT(yen), m = s.match(/^([\d,.]+)(.*)$/); fit(g, m[2], W * .2, H * .50, 800); const w2 = g.measureText(m[2]).width; g.fillText(m[2], W * .965, H * .58); fit(g, m[1], W * .55, H * .90); g.fillText(m[1], W * .955 - w2, H * .54); g.textAlign = 'center'; };
/* 顔：4×4 の升（1つ 128）。R＝線（目・口・まゆ） G＝ほほの赤み B＝白（目の光・歯） */
export const FC = { ok: 0, blink: 1, gutto: 2, niko: 3, komari: 4, nemu: 5, yurei: 6, yureiGu: 7, far: 8, wa: 9, toshi: 10, toshiB: 11, megane: 12, ok2: 13, niko2: 14, fuu: 15 };
export function* drawFaces(g, S = 128) {
  const R = a => `rgba(255,0,0,${a})`, G = a => `rgba(0,255,0,${a})`, B = a => `rgba(0,0,255,${a})`; g.globalCompositeOperation = 'source-over'; g.fillStyle = '#000'; g.fillRect(0, 0, S * 4, S * 4); g.globalCompositeOperation = 'lighter'; g.lineCap = g.lineJoin = 'round';
  const cell = (i, f) => { g.save(); g.translate((i % 4 + .5) * S, ((i / 4 | 0) + .5) * S); g.scale(S / 128, S / 128); f(); g.restore(); }, ln = (P, w = 5, c = R(1)) => { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); P.forEach((p, i) => i ? p.length > 2 ? g.quadraticCurveTo(...p) : g.lineTo(...p) : g.moveTo(...p)); g.stroke(); }, el = (x, y, a, b, c) => { g.fillStyle = c; g.beginPath(); g.ellipse(x, y, a, b, 0, 0, 7); g.fill(); };
  const eye = (k = 1, dx = 25, y = 2) => { for (const s of [-1, 1]) { el(s * dx, y, 6.4, 9.6 * k, R(1)); if (k > .6) { el(s * dx + 2, y - 3.6, 2.3, 2.9, B(1)); } } }, brow = (a = 0, y = -17, w = 4.6) => { for (const s of [-1, 1]) ln([[s * 34, y + a], [s * 25, y - 4, s * 16, y - a]], w); }, chk = a => { for (const s of [-1, 1]) { const q = g.createRadialGradient(s * 37, 21, 1, s * 37, 21, 14); q.addColorStop(0, G(a)); q.addColorStop(1, G(0)); g.fillStyle = q; g.fillRect(s * 37 - 15, 6, 30, 30); } }, open = (x, y, a, b) => { g.save(); g.beginPath(); g.moveTo(x - a, y); g.quadraticCurveTo(x, y - 2, x + a, y); g.quadraticCurveTo(x + a * .8, y + b, x, y + b); g.quadraticCurveTo(x - a * .8, y + b, x - a, y); g.fillStyle = R(.86); g.fill(); g.clip(); el(x, y - 1, a, 4.4, B(1)); g.restore(); }, arc = (y, s = 1, w = 5, dx = 25) => { for (const q of [-1, 1]) ln([[q * dx - 9, y + 4 * s], [q * dx, y - 7 * s, q * dx + 9, y + 4 * s]], w); };
  cell(FC.ok, () => { eye(); brow(); chk(.5); ln([[-9, 25], [0, 32, 9, 25]], 4.4); }); cell(FC.blink, () => { for (const s of [-1, 1]) ln([[s * 25 - 8, 4], [s * 25, 8, s * 25 + 8, 4]], 4.6); brow(); chk(.5); ln([[-9, 25], [0, 32, 9, 25]], 4.4); }); yield;
  cell(FC.gutto, () => { for (const s of [-1, 1]) { ln([[s * 34, -5], [s * 17, 3], [s * 34, 10]], 5); } brow(-5, -16, 5.6); chk(1); ln([[-11, 24], [0, 32, 11, 24]], 4.8); }); cell(FC.niko, () => { arc(2); brow(1, -19); chk(.95); open(0, 20, 13, 17); }); yield;
  cell(FC.komari, () => { eye(.85); brow(6, -17); chk(.35); ln([[-8, 31], [0, 24, 8, 31]], 4.4); }); cell(FC.nemu, () => { for (const s of [-1, 1]) ln([[s * 25 - 8, 4], [s * 25, 10, s * 25 + 8, 4]], 4.6); chk(.75); el(0, 26, 4.6, 5.6, R(.9)); }); yield;
  cell(FC.yurei, () => { eye(.92); chk(.9); ln([[-10, 22], [0, 33, 10, 22]], 4.6); }); cell(FC.yureiGu, () => { ln([[-34, -4], [-17, 3], [-34, 9]], 5); el(25, 2, 6.2, 9, R(1)); el(27, -1.6, 2.3, 2.8, B(1)); chk(1); ln([[-9, 23], [0, 32, 9, 23]], 4.8); }); yield;
  cell(FC.far, () => { eye(.5, 25, 5); for (const s of [-1, 1]) ln([[s * 25 - 9, 0], [s * 25 + 9, 0]], 4); brow(3, -15, 4); ln([[-7, 27], [7, 27]], 4.2); }); cell(FC.wa, () => { eye(1.05); brow(2, -23); chk(.6); el(0, 28, 7, 8.6, R(.9)); }); yield;
  cell(FC.toshi, () => { eye(.78); brow(1, -16, 5); chk(.45); ln([[-10, 25], [0, 32, 10, 25]], 4.4); for (const s of [-1, 1]) { ln([[s * 17, 17], [s * 21, 23, s * 19, 30]], 2.4, R(.45)); ln([[s * 38, 0], [s * 43, -3]], 2, R(.4)); ln([[s * 38, 4], [s * 43, 5]], 2, R(.4)); } }); cell(FC.toshiB, () => { arc(4, 1, 4.6); brow(1, -16, 5); chk(.6); ln([[-11, 24], [0, 33, 11, 24]], 4.4); for (const s of [-1, 1]) ln([[s * 17, 17], [s * 21, 23, s * 19, 30]], 2.4, R(.45)); }); yield;
  cell(FC.megane, () => { for (const s of [-1, 1]) { g.strokeStyle = R(1); g.lineWidth = 4; g.beginPath(); g.ellipse(s * 25, 3, 15.5, 13.5, 0, 0, 7); g.stroke(); el(s * 25, 3, 13.5, 11.5, B(.10)); } ln([[-10, 1], [0, -2, 10, 1]], 3.6); ln([[-40, 0], [-56, -4]], 3.6); ln([[40, 0], [56, -4]], 3.6); }); cell(FC.ok2, () => { eye(.95, 26); brow(-2, -16, 5.6); chk(.35); ln([[-7, 27], [0, 30, 9, 24]], 4.4); }); yield;
  cell(FC.niko2, () => { eye(1); brow(1, -20); chk(.9); open(0, 20, 11, 14); }); cell(FC.fuu, () => { for (const s of [-1, 1]) ln([[s * 25 - 8, 4], [s * 25, 9, s * 25 + 8, 4]], 4.6); brow(3, -17); chk(.9); el(0, 27, 5, 6.5, R(.85)); }); yield;
}
export { KEYS };
