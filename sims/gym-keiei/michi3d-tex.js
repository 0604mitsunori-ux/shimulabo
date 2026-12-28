// 続く道の3D：模様（GPUで描く）・空・門の旗の字（2026-12-27 担当B）
import { FNT, setFont, canvas } from './bar3d-tex.js';
export { FNT, setFont, canvas };
// 0 無地 1 草の地面 2 土の道 3 丸太 4 布 5 コンクリート 6 塗った鉄 7 桜の幹 8 板 9 かわら
export const L = { flat: 0, grass: 1, soil: 2, log: 3, cloth: 4, con: 5, iron: 6, bark: 7, ply: 8, tile: 9 }, LN = 10;
export const G_MICHI = `void pat(vec2 u,inout Q q){
 if(uK==0){q.c=vec3(1.);q.h=.5;q.r=.5;}
 else if(uK==1){ // 草の地面：こまかい葉と、土の見える所
  float a=pf(u*5.,5.),b=pf(u*19.+3.,19.),c=pn(vec2(u.x*150.,u.y*34.),vec2(150.,34.)),d=pn(vec2(u.x*46.+u.y*9.,u.y*150.),vec2(46.,150.));float bl=max(c,d);q.c=vec3(.56+.62*bl)*(.70+.62*(a*.6+b*.4));q.m=ss(.56,.74,a*.7+b*.35);q.h=bl*.7+b*.5;q.r=.92;q.a=.45+.55*bl;}
 else if(uK==2){ // ふみかためた土の道：小石・足あと・わだち
  float a=pf(u*4.,4.),b=pf(u*30.,30.);vec3 v=vo(u*34.,vec2(34.)),w=vo(u*13.+.3,vec2(13.));float s=ss(.34,.18,v.x)*step(.55,v.z),t=ss(.30,.14,w.x)*step(.72,w.z);q.c=mix(vec3(.80,.72,.60)*(.72+.52*a)*(.84+.32*b),vec3(.78,.77,.74)*(.7+.5*v.z),max(s,t)*.75);q.h=a*.5+b*.35+s*.35+t*.6;q.r=.90-.12*t;q.a=.72+.28*max(s,b);
  for(int i=0;i<5;i++){float k=float(i);vec2 c=vec2(hp(vec2(k,2.),vec2(19.)),hp(vec2(k,7.),vec2(19.))),p=u-c;p-=floor(p+.5);float an=(hp(vec2(k,3.),vec2(19.))-.5)*1.2,cs=cos(an),sn=sin(an);p=vec2(cs*p.x-sn*p.y,sn*p.x+cs*p.y);float f=min(length(p*vec2(1.,.55))-.030,length((p-vec2(0.,-.075))*vec2(1.,.8))-.024),g=ss(.006,-.004,f);q.h-=g*.34;q.c*=1.-g*.16;}}
 else if(uK==3){ u=u.yx; // 丸太：皮をむいた木。たての割れ目・節
  float g=pn(vec2(u.x*34.,u.y*4.),vec2(34.,4.)),h=pn(vec2(u.x*120.,u.y*9.),vec2(120.,9.)),cr=0.,kn=0.;for(int i=0;i<9;i++){float k=float(i);vec2 c=vec2(hp(vec2(k,2.),vec2(23.)),hp(vec2(k,8.),vec2(23.))),p=u-c;p-=floor(p+.5);float L=.05+.13*hp(vec2(k,5.),vec2(23.)),t=abs(p.y)/L;p.x+=.006*sin(p.y*38.+k*2.);cr=max(cr,ss(1.,.2,abs(p.x)/max(.0042*(1.-t*t),1e-4))*step(t,1.));if(i<3){vec2 q=u-vec2(hp(vec2(k,11.),vec2(23.)),hp(vec2(k,14.),vec2(23.)));q-=floor(q+.5);float d=length(q*vec2(1.,.62));kn=max(kn,ss(.022,.010,d)+.35*ss(.004,.0,abs(d-.028)));}}q.c=mix(vec3(.99,.93,.82),vec3(.82,.70,.54),g*.7+h*.3)*(1.-.55*cr)*(1.-.46*kn);q.h=g*.4+h*.3-cr*.7-kn*.2;q.r=.72;q.a=1.-.6*cr;}
 else if(uK==4){ // 帆布：あみ目
  vec2 g=fract(u*96.)-.5;float h=ss(.55,.1,abs(g.x))*.5+ss(.55,.1,abs(g.y))*.5,a=pf(u*4.,4.);q.c=vec3(.88+.12*h)*(.93+.12*a);q.h=h*.6+a*.6;q.r=.94;q.a=.7+.3*h;}
 else if(uK==5){ // コンクリート：しみ・目地
  float a=pf(u*4.,4.),b=pf(u*40.,40.),d=pf(vec2(u.x*22.,u.y*2.),vec2(22.,2.));q.c=vec3(.88,.87,.84)*(.74+.36*a)*(.92+.14*b)*(1.-.28*ss(.55,.80,d));vec2 f=abs(fract(u*2.)-.5);float j=ss(.488,.497,max(f.x,f.y));q.c*=1.-.35*j;q.h=b*.4-j*.6;q.r=.88;q.a=1.-.4*j;}
 else if(uK==6){ // 塗った鉄：さび
  float a=pf(u*5.,5.),b=pf(u*34.,34.),r=ss(.60,.74,a*.7+b*.35);q.c=mix(vec3(.94+.08*b),vec3(.62,.36,.20)*(.7+.6*b),r*.8);q.h=b*.3+r*.4;q.r=.5+.4*r;q.a=1.-.2*r;}
 else if(uK==7){ u=u.yx; // 桜の幹：よこ筋
  float a=pn(vec2(u.x*6.,u.y*34.),vec2(6.,34.)),b=pf(u*vec2(18.,60.),vec2(18.,60.)),k=ss(.62,.80,a);q.c=vec3(.46,.36,.32)*(.62+.6*b)*(1.+.7*k);q.h=b*.6+k*.6;q.r=.82;q.a=.6+.4*b;}
 else if(uK==8){ // 板
  float N=5.,x=u.x*N,i=floor(x),f=fract(x),id=hp(vec2(i,3.),vec2(N,9.)),fi=pn(vec2(u.x*160.,u.y*5.+id*5.),vec2(160.,5.)),gp=ss(0.,.05,f)*ss(1.,.95,f);q.c=vec3(.99,.92,.79)*(.80+.20*id)*(.80+.32*fi)*mix(.35,1.,gp);q.h=gp+fi*.2;q.r=.7;q.a=mix(.4,1.,gp);}
 else { // かわら
  vec2 g=u*vec2(14.,10.);float r=floor(g.y);g.x+=.5*mod(r,2.);vec2 f=fract(g);float w=.5+.5*cos((f.x-.5)*6.2832),id=hp(vec2(floor(g.x),r),vec2(14.,10.));q.c=vec3(1.)*(.62+.30*id)*(.6+.5*f.y)*(.7+.4*w);q.h=w*.5+f.y*.5;q.r=.55;q.a=.5+.5*f.y;}
}`;
// 空：d＝見る向き。uSk*＝季節で変わる色  o＝色（rgb）
export const SKYC = `uniform vec3 uS0,uS1,uS2,uS3,uSd;uniform vec4 uSk; // uS0 天頂 uS1 まん中 uS2 地平線（日の側） uS3 地平線（反対側） uSd 日の向き uSk 夏の雲, うすい雲, 日の強さ, 冬のかすみ
float cf(vec2 p){return n2(p)*.5+n2(p*2.1+5.)*.27+n2(p*4.3+9.)*.15+n2(p*8.9+3.)*.08;}
vec3 skyc(vec3 d,float hq){float y=max(d.y,-.02),az=dot(normalize(vec2(d.x,d.z)+1e-5),normalize(uSd.xz)),w=pow(sat(az*.5+.5),3.),m=dot(d,uSd);
 vec3 hz=mix(uS3,uS2,w),c=mix(hz,uS1,smoothstep(.0,mix(.10,.21,w),y));c=mix(c,uS0,smoothstep(.035,.27,y));c+=uS2*.30*exp(-y*22.)*w;
 float cl=0.;if(hq>.5){vec2 q=d.xz/(y+.11);float s=cf(q*vec2(.42,1.25)+vec2(uTm*.004,3.)),a=smoothstep(.50,.80,s)*smoothstep(.015,.10,y)*uSk.y;vec3 lit=mix(uS1*.9+.10,uS2*1.25+.16,sat(w*1.25)*exp(-y*2.2));c=mix(c,lit*(.75+.55*smoothstep(.85,.5,s)),a*.80);
  // 夏の、もくもくした雲（左のほうの地平線から、立ちあがる）
  if(uSk.x>.01){float an=atan(d.x,-d.z);for(int k=0;k<3;k++){float f=float(k),x=(an+.40-f*.42)/(.30-.05*f),t=(.235-.06*f)*exp(-x*x*1.5)+.022,n=cf(vec2(an*17.+f*9.,y*24.)),n1=cf(vec2(an*41.+f*3.,y*56.+2.)),e=t*(.62+.62*n)+.018*(n1-.5)-y,a2=smoothstep(-.002,.008,e);if(a2>0.){float g=cf(vec2(an*17.+f*9.+.22*sign(uSd.x),y*24.+.55)),sh=sat(.55+(n-g)*2.6+(n1-.5)*.7);vec3 cc=mix(vec3(.30,.36,.56),vec3(1.05,.86,.70),sh)*(.72+.5*sat(y/t));cc=mix(cc,hz,exp(-y*26.)*.75);c=mix(c,cc,a2*uSk.x);}}}}
 float sd=sat(m);c+=(uS2*.9+vec3(.25,.10,.0))*(pow(sd,22.)*.20+pow(sd,200.)*.62)*uSk.z;c=mix(c,mix(vec3(3.2,1.45,.42),vec3(3.9,2.9,1.7),smoothstep(.9997,1.,m)),smoothstep(.99963,.99972,m)*sat(uSk.z*1.2));
 return mix(c,hz,uSk.w*exp(-y*6.));}
`;
// まわりの明るさの絵（人や水や木にあたる光）：R 青い空 G 日の側の地平線 B 日のまわり A 地面の照り返し
export const SKY_ENV = `
vec4 sky(vec3 d){vec3 s=normalize(vec3(.20,.085,-.97));float y=d.y,w=pow(sat(dot(normalize(vec2(d.x,d.z)+1e-5),normalize(s.xz))*.5+.5),3.),m=sat(dot(d,s));vec4 o=vec4(0.);
 o.r=smoothstep(-.06,.10,y)*mix(.75,1.05,sat(y));o.g=exp(-max(y,0.)*mix(9.,4.6,w))*(.16+1.1*w)*smoothstep(-.10,.02,y);o.b=pow(m,24.)*1.5+pow(m,240.)*7.;o.b*=smoothstep(-.03,.02,y);o.a=smoothstep(.04,-.16,y)*(.55+.45*w);return o;}
`;
/* ── 門の旗：1枚に6つ（横2・たて3）。t＝いつ n＝人数（数字は別の札） ── */
export const BC = [2, 3], BW = 640, BH = 150;
export function drawBan(g, i, t, k = 1) { const x = (i % 2) * BW, y = (i >> 1) * BH; g.save(); g.setTransform(k, 0, 0, k, x * k, y * k); g.clearRect(0, 0, BW, BH); g.textAlign = 'center'; g.textBaseline = 'middle'; let s = 116; do { g.font = `900 ${s}px ${fontOf()}`; s -= 4; } while (s > 40 && g.measureText(t).width > BW * .60); g.fillStyle = '#fff'; g.fillText(t, BW * .355, BH * .53); g.restore(); }
export function drawNum(g, i, n, k = 1) { const x = (i % 2) * BW, y = (i >> 1) * BH; g.save(); g.setTransform(k, 0, 0, k, x * k, y * k); g.clearRect(BW * .70, 0, BW * .30, BH); if (n !== null) { g.textBaseline = 'middle'; g.fillStyle = '#fff'; let s = 104; const f = fontOf(), a = String(n); g.font = `900 ${s}px ${f}`; let w = g.measureText(a).width; g.font = `900 ${s * .52}px ${f}`; const q = g.measureText('人').width, all = w + q + 4, lim = BW * .27; const z = Math.min(1, lim / all); s *= z; const x0 = BW * .845 - all * z / 2; g.textAlign = 'left'; g.font = `900 ${s}px ${f}`; g.fillText(a, x0, BH * .53); w = g.measureText(a).width; g.font = `900 ${s * .52}px ${f}`; g.fillText('人', x0 + w + 4, BH * .60); } g.restore(); }
let ff = FNT; export const setF = f => { setFont(f); ff = f && !/^(serif|sans-serif|times|"?times new roman"?)/i.test(f.trim()) ? f + ',' + FNT : FNT; }; const fontOf = () => ff;
/* ── 遠くの人の顔：小さく写る時だけ使われる絵（ミップの3〜5段目）を、目と口を太くした絵に入れかえる ──
   細い目のままだと、遠くでは肌の色にとけて「顔のない人」に見えるため。番号の並びは gym3d-hito-face.js の FACE と同じ */
export function* farFaces(v, tex) {
  const gl = v.gl, P = Math.PI, x = v.rd.properties.get(tex).__webglTexture; if (!x) return; const S = 128, mk = n => { const c = document.createElement('canvas'); c.width = c.height = n; return [c, c.getContext('2d', { willReadFrequently: true })]; }, [c, g] = mk(S), [d, h] = mk(32), OP = 0, SH = 1, JO = 2, E = [OP, SH, JO, OP, OP, SH, JO, OP, OP, OP, OP, OP, SH, SH, JO, JO, OP, SH, OP, OP], M = 'sssossbollllssssmoms'.split('');
  for (let i = 0; i < 20; i++) {
    for (const [lv, n, k] of [[3, 32, 1], [4, 16, 1.22], [5, 8, 1.45]]) {
      g.clearRect(0, 0, S, S); g.lineCap = 'round'; for (const s of [-1, 1]) { const X = 64 + s * 21.5, Y = 57; g.fillStyle = g.strokeStyle = '#24140e'; g.lineWidth = 7 * k; g.beginPath(); if (E[i] === OP) { g.ellipse(X, Y, 7.6 * k, 9.8 * k, 0, 0, P * 2); g.fill(); } else if (E[i] === SH) { g.arc(X, Y - 6, 10 * k, .5, P - .5); g.stroke(); } else { g.arc(X, Y + 6, 10 * k, P + .5, -.5); g.stroke(); } if (n > 8) { g.lineWidth = 4 * k; g.strokeStyle = 'rgba(44,28,20,.8)'; g.beginPath(); const t = i === 9 || i === 11 || i === 18 ? 4 : 0; g.moveTo(X - s * 9, 38 - t); g.lineTo(X + s * 9, 38 + t * .6); g.stroke(); g.fillStyle = 'rgba(236,110,96,.40)'; g.beginPath(); g.arc(64 + s * 34, 80, 10, 0, P * 2); g.fill(); } }
      const m = M[i]; g.strokeStyle = '#8c3a34'; g.fillStyle = '#8c2c2a'; g.lineWidth = 6 * k; g.beginPath(); if (m === 'b') { g.arc(64, 88, 13 * k, 0, P); g.fill(); } else if (m === 'o') { g.ellipse(64, 93, 6 * k, 7 * k, 0, 0, P * 2); g.fill(); } else if (m === 'l') { g.moveTo(56, 94); g.lineTo(72, 94); g.stroke(); } else { g.arc(64, 84, 12, .5, P - .5); g.stroke(); }
      h.clearRect(0, 0, 32, 32); h.imageSmoothingEnabled = true; let src = c; if (n < 32) { h.drawImage(c, 0, 0, 32, 32); src = d; } if (n < 32) { h.globalCompositeOperation = 'copy'; h.drawImage(src, 0, 0, 32, 32, 0, 0, n, n); h.globalCompositeOperation = 'source-over'; } else h.drawImage(c, 0, 0, 32, 32); const D = h.getImageData(0, 0, n, n).data, o = new Uint8Array(D.length); for (let q = 0; q < D.length; q += 4) { const a = D[q + 3]; if (a < 6) { o[q] = 60; o[q + 1] = 36; o[q + 2] = 28; } else { o[q] = D[q]; o[q + 1] = D[q + 1]; o[q + 2] = D[q + 2]; o[q + 3] = a; } }
      v.rd.state.bindTexture(gl.TEXTURE_2D_ARRAY, x); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, lv, 0, 0, i, n, n, 1, gl.RGBA, gl.UNSIGNED_BYTE, o); v.rd.state.unbindTexture();
    } yield;
  }
}
