# -*- coding: utf-8 -*-
"""理科の授業向けシミュ：メダカのたんじょう（2026-12-03）
   medaka-tanjou … 小5「動物の誕生」（B（2）ア（ア）魚には雌雄があり，生まれた卵は日がたつにつれて中の様子が変化してかえること）
   ①たまごの観察（かいぼうけんび鏡の丸い視野・日ごとの変化・心ぞうの拍動・血液の流れ・ふ化・はらのふくろ）
   ②水そう（おす・めす、えさ、産卵→水草にたまごをつける） ③おすとめすの見分け方（図とクイズ） ④観察カード（スタンプ）
   日数の出どころ：山本孝治（1937）日本水産学会誌 6（2） … log10 T = 1.923 − 0.0347θ（18〜30℃）
                   Iwamatsu（2004）Mech. Dev. 121 … 26℃での発生段階の時間（かえるまでの時間に対する割合として使用）"""
import json, math
from common import slider, select, btn, stats, T, N, P

MEXT_SHO = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387014.htm"
YAMAMOTO = "https://www.jstage.jst.go.jp/article/suisan1932/6/2/6_2_105/_article/-char/ja"
IWAMATSU = "https://doi.org/10.1016/j.mod.2004.03.012"
IWATE = "https://www1.iwate-ed.jp/07tantou/kagaku/h19_manual/naiyou/5nen/03/manual050300.pdf"
MIYAGI = "https://www.edu-c.pref.miyagi.jp/midori/science/jugyo-sien/medaka/medaka.pdf"
CHIBA = "https://www.pref.chiba.lg.jp/kyouiku/shidou/gakuryoku/cc100/rika/documents/04r5.pdf"
HIROSHIMA = "https://www.pref.hiroshima.lg.jp/uploaded/attachment/610416.pdf"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)


# ---- かえるまでの日数（山本 1937 の式。18℃より低いところは 14.2℃の実測 40.5日との間をつないだ目安）
def hatch_days(th):
    if th >= 18: return 10 ** (1.923 - 0.0347 * th)
    a = 1.923 - 0.0347 * 18; b = math.log10(40.5)
    return 10 ** (a + (b - a) * (18 - th) / (18 - 14.2))

# ---- 発生の節目：Iwamatsu（2004・26℃・ふ化 9日＝216時間）の時間を「かえるまでの時間に対する割合」にしたもの
FR = dict(cap=0.005, body=25 / 216, eye=26 / 216, heart=44 / 216, blood=50 / 216, black=64 / 216, move=0.5)
D25 = hatch_days(25)
def d25(k): return "約%.1f日" % (FR[k] * D25)

SIMS = []

STAGE = r'''
<style>
.md-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.md-tabs button{flex:1 1 140px;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 8px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink-2);cursor:pointer;}
.md-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
.md-cap{display:none;width:100%;box-sizing:border-box;margin:8px 0 0;padding:8px 12px;border-radius:10px;background:#ecfeff;border:1px solid #a5f3fc;font-size:13.5px;font-weight:700;color:#155e75;line-height:1.6;min-height:3.9em;text-align:left;}
@media(max-width:540px){.md-cap{display:block;}}
</style>
<div class="md-tabs" role="tablist">
  <button type="button" data-m="egg" class="on">① たまごの観察</button>
  <button type="button" data-m="tank">② 水そう（たまごをうむ）</button>
  <button type="button" data-m="sex">③ おすとめす</button>
  <button type="button" data-m="card">④ 観察カード</button>
</div>
<canvas id="cv" class="lab" width="640" height="470" aria-label="メダカのたまごをかいぼうけんび鏡で見たようす。受精してからの日数を進めると、体・目・心ぞうができ、血液が流れ、ふ化するまでの変化が見られます"></canvas>
<p id="mcap" class="md-cap" aria-live="polite"></p>
'''

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); let W=cv.width; const H=cv.height, W0=W; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  // はばのせまい画面（スマホ）では、①は丸い画面だけを大きく見せる。説明は下のらんに出す
  let capText=''; const mqN=window.matchMedia?window.matchMedia('(max-width:540px)'):{matches:false};
  function fit(){ const w=(mqN.matches&&mode==='egg')?424:W0; if(w!==W){ W=w; cv.width=W*dpr; cv.height=H*dpr; ctx.setTransform(dpr,0,0,dpr,0,0); } }
  const h1=document.querySelector('.sim-head h1'); if(h1&&!h1.children.length){ const t=h1.textContent, i=t.indexOf('（'); if(i>0){ h1.textContent=t.slice(0,i); const sp=document.createElement('span'); sp.style.display='inline-block'; sp.textContent=t.slice(i); h1.appendChild(sp); } }
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI",Meiryo,sans-serif';
  const TAU=Math.PI*2;
  const FR=__FR__;
  function lerp(a,b,t){ return a+(b-a)*t; }
  function seg(x,a,b){ return clamp((x-a)/(b-a),0,1); }
  function sm(t){ t=clamp(t,0,1); return t*t*(3-2*t); }
  function pl(x,p){ if(x<=p[0][0]) return p[0][1]; for(let i=1;i<p.length;i++){ if(x<=p[i][0]){ const a=p[i-1], b=p[i]; return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]); } } return p[p.length-1][1]; }
  function hsh(i){ const s=Math.sin(i*127.1+311.7)*43758.5453; return s-Math.floor(s); }
  function tx(s,x,y,size,col,align,bold,halo){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.textAlign=align||'left'; if(halo){ ctx.lineWidth=3.5; ctx.strokeStyle=halo; ctx.lineJoin='round'; ctx.strokeText(s,x,y); } ctx.fillStyle=col; ctx.fillText(s,x,y); ctx.textAlign='left'; }
  function tw_(s,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(s).width; }
  function rr(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function box(x,y,w,h,r,fill,stroke,lw){ rr(x,y,w,h,r); if(fill){ ctx.fillStyle=fill; ctx.fill(); } if(stroke){ ctx.strokeStyle=stroke; ctx.lineWidth=lw||1.5; ctx.stroke(); } }
  function wrap(s,x,y,maxW,lh,size,col,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.textAlign='left'; ctx.fillStyle=col; let line='', yy=y;
    for(const ch of s){ if(ctx.measureText(line+ch).width>maxW&&line&&'、。）」'.indexOf(ch)<0){ ctx.fillText(line,x,yy); line=ch; yy+=lh; } else line+=ch; } if(line) ctx.fillText(line,x,yy); return yy; }
  function dot(x,y,r,c){ ctx.fillStyle=c; ctx.beginPath(); ctx.arc(x,y,Math.max(0.1,r),0,TAU); ctx.fill(); }

  // ===== かえるまでの日数（山本 1937：log10 T = 1.923 − 0.0347θ。18℃より低いところは実測 14.2℃・40.5日との間をつないだ目安）
  function hatchDays(th){ if(th>=18) return Math.pow(10,1.923-0.0347*th); const a=1.923-0.0347*18, b=Math.log10(40.5); return Math.pow(10,a+(b-a)*(18-th)/(18-14.2)); }
  const HW=0.3, POST=4;      // ふ化のようすを見せる長さ（日）、ふ化のあとに見る日数
  let mode='egg', temp=+$('wt').value, Th=hatchDays(temp), day=4.6, playing=false, speed=1, tNow=0, hb=0, pulse=0;
  function dmax(){ return Math.ceil((Th+HW+POST)*10)/10; }
  const ROWS=[['ふくらみができる',FR.cap],['体のもとができる',FR.body],['目ができてくる',FR.eye],['心ぞうが動き始める',FR.heart],['血液が流れ始める',FR.blood],['目が黒くなってくる',FR.black],['体がときどき動く',FR.move],['ふ化（かえる）',1]];
  function stageIdx(){ if(day>=Th+HW) return 9; if(day>=Th) return 8; const f=day/Th; let k=-1; ROWS.forEach((r,i)=>{ if(r[1]<1&&f>=r[1]) k=i; }); return k; }
  function stageName(){ const k=stageIdx(); if(k===9) return (day-Th-HW)<2.5?'はらのふくろの養分で育つ':'えさを食べ始める'; if(k===8) return 'ふ化（まくをやぶって出てくる）'; if(k<0) return '受精したばかり'; if(day/Th>0.9) return 'もうすぐかえる'; return ROWS[k][0]; }
  function nutr(){ const f=Math.min(1,day/Th), pd=Math.max(0,day-Th-HW); return day<Th+HW ? 1-0.62*Math.pow(f,1.3) : 0.38*(1-0.95*seg(pd,0,3)); }
  function nutrWord(){ const n=nutr(); return n>0.8?'たっぷり':n>0.55?'へってきた':n>0.3?'少なくなった':n>0.06?'のこりわずか':'ほとんどない'; }

  // ===== 観察カード
  const CARDS=[
    {id:'ke',e:'🧵',n:'たまごの毛',h:'①で、たまごのまわりの毛をタップ',d:'たまごのまくには毛が生えている。長い毛（付着毛）で水草にからみつく。'},
    {id:'abura',e:'🟡',n:'油のつぶ',h:'①で、たまごの中の丸いつぶをタップ',d:'たまごの中の養分の一部。はじめはたくさんあり、集まって数が少なくなっていく。'},
    {id:'fukurami',e:'🥚',n:'ふくらみ',h:'①で、受精して数時間後のたまごをさがそう',d:'受精して数時間たつと、ふくらんだ部分ができる。ここが体になっていく。'},
    {id:'karada',e:'🐟',n:'体のもと',h:'①で、1〜2日目ごろのたまごをさがそう',d:'体のもとになるものができて、だんだん長く、太くなっていく。'},
    {id:'me',e:'👀',n:'目',h:'①で、目をさがしてタップ',d:'目は、はじめはとうめい。日がたつと黒くなって、はっきり見える。'},
    {id:'shinzou',e:'💓',n:'心ぞうの動き',h:'①で、ドクドク動く部分をタップ',d:'心ぞうが動き始め、ドクドクと血液を送り出す。'},
    {id:'ketsueki',e:'🩸',n:'血液の流れ',h:'①で、赤いつぶが流れる管をタップ',d:'心ぞうの動きに合わせて、血液が体と養分のふくろの上を流れる。'},
    {id:'ugoki',e:'🌀',n:'体が動いた',h:'①で、後半のたまごをしばらく見よう',d:'かえる日が近づくと、たまごの中で体がときどきくるりと動く。'},
    {id:'fuka',e:'🐣',n:'ふ化',h:'①で、かえるしゅん間まで進めよう',d:'たまごのまくをやぶって、子メダカが出てくる。'},
    {id:'fukuro',e:'🍼',n:'はらのふくろ',h:'①で、かえった子メダカのはらをタップ',d:'かえって2〜3日は、はらのふくろの養分を使って育つ。'},
    {id:'sanran',e:'🌿',n:'たまごを水草に',h:'②で「たまごをうむようすを見る」',d:'めすは、うんだたまごをはらにつけて泳ぎ、やがて水草につける。'},
    {id:'osumesu',e:'🔍',n:'おす・めす名人',h:'③のクイズで3問正かいしよう',d:'おすとめすは、せびれとしりびれの形で見分けられる。'}];
  const got={}; let gotN=0, toast=null, selCard=null, allT=-1;
  function award(id){ if(got[id]) return; got[id]={day:day}; gotN++; toast={id:id,t:0}; if(gotN===CARDS.length) allT=0; updStats(); }
  const cardOf=(id)=>CARDS.filter(c=>c.id===id)[0];

  // ===== ① たまごの観察
  const MC={x:212,y:258,r:188}, RE=138, NB=44;
  const tw={a:0,from:0,to:0,t:1,next:3,fl:9};
  const fry={x:560,y:-20,ang:0,ph:0,amp:0.2,dart:0,dartT:2,food:[]};
  const cells=[]; for(let i=0;i<46;i++) cells.push({s:Math.random(),lp:i%3===0?1:0,k:rnd(0.8,1.2)});
  const OIL=[]; for(let i=0;i<16;i++) OIL.push({a:hsh(i)*TAU,q:0.2+0.75*Math.sqrt(hsh(i+20)),r:5+hsh(i+40)*4.5,m:0.04+0.4*hsh(i+60),ox:(hsh(i+80)-0.5)*26,oy:(hsh(i+90)-0.5)*18});
  let G=null, hot=[], call=null, ping=null, pops=[];
  function yolkR(f){ return pl(f,[[0,123],[0.12,123],[0.3,117],[0.6,102],[1,80]]); }
  function geom(){
    const f=Math.min(1,day/Th), hp=seg(day,Th,Th+HW), pd=Math.max(0,day-Th-HW), n=NB;
    const len=pl(f,[[0.1,56],[0.2,150],[0.3,250],[0.5,420],[0.7,580],[1,760]])*(1+0.05*seg(pd,0,POST));
    const gw=1+0.45*sm(seg(hp,0.25,0.9)), bw=pl(f,[[0.1,9],[0.2,13],[0.4,18],[0.7,23],[1,26]])*gw, headW=pl(f,[[0.1,13],[0.2,24],[0.4,36],[0.7,44],[1,50]])*gw;
    const Ry=yolkR(f), rho=Ry-4+bw*0.15, spir=(bw+3)/TAU*seg(f,0.3,0.8);
    const thrash=0.22*Math.sin(tNow*15)*seg(hp,0.01,0.12)*(1-seg(hp,0.2,0.32));
    const a0=-2.25+tw.a+thrash, p=sm(seg(hp,0.2,0.85));
    const fc=Math.cos(fry.ang), fs=Math.sin(fry.ang), hx=fry.x+fc*len/2, hy=fry.y+fs*len/2;
    const pts=[], hw=[], nrm=[]; let phi=0;
    for(let i=0;i<=n;i++){ const u=i/n, s=len*u, r=rho+spir*phi, a=a0-phi;
      let x=Math.cos(a)*r, y=Math.sin(a)*r;
      if(p>0){ const wob=Math.sin(fry.ph-u*5.2)*fry.amp*len*0.085*u*u; x=lerp(x,hx-fc*s-fs*wob,p); y=lerp(y,hy-fs*s+fc*wob,p); }
      pts.push([x,y]); phi+=(len/n)/r;
      let h=lerp(headW*0.42,bw/2,sm(seg(u,0.03,0.17))); if(u>0.17) h*=0.2+0.8*Math.pow(1-(u-0.17)/0.83,1.1); hw.push(h); }
    for(let i=0;i<=n;i++){ const a=pts[Math.max(0,i-1)], b=pts[Math.min(n,i+1)], dx=b[0]-a[0], dy=b[1]-a[1], d=Math.hypot(dx,dy)||1; nrm.push([-dy/d,dx/d]); }
    const at=(u,off)=>{ const x=clamp(u,0,1)*n, i=Math.min(n-1,Math.floor(x)), t=x-i, h=lerp(hw[i],hw[i+1],t), nx=lerp(nrm[i][0],nrm[i+1][0],t), ny=lerp(nrm[i][1],nrm[i+1][1],t);
      return [lerp(pts[i][0],pts[i+1][0],t)+nx*(off||0)*h, lerp(pts[i][1],pts[i+1][1],t)+ny*(off||0)*h, nx, ny, h]; };
    // 養分のふくろ（たまごの中では大きな球。ふ化のあとは、はらのふくろ）
    const kk=lerp(1,0.16,seg(pd,0,3)), srx=72*kk, sry=54*kk, b=at(0.27,0), sc=[b[0]-b[2]*(b[4]+sry*0.62), b[1]-b[3]*(b[4]+sry*0.62)];
    const Yc=[lerp(0,sc[0],p),lerp(0,sc[1],p)], yrx=lerp(Ry,srx,p), yry=lerp(Ry,sry,p), yrot=fry.ang*p;
    const hs=pl(f,[[0.2,4],[0.4,7],[1,10]]), hb_=at(0.14,0), heart=[hb_[0]-hb_[2]*(hb_[4]+hs*0.8), hb_[1]-hb_[3]*(hb_[4]+hs*0.8)];
    // 養分のふくろの上の血管（体 → ふくろの上 → 心ぞう）
    const vs=[0.44,0.6].map((u,j)=>{ const q=at(u,-1), mx=(q[0]+heart[0])/2, my=(q[1]+heart[1])/2, kc=j?0.05:0.3; return {u:u,p0:[q[0],q[1]],c:[Yc[0]-(mx-Yc[0])*kc,Yc[1]-(my-Yc[1])*kc],p1:heart}; });
    const q=sm(seg(hp,0.3,0.9));
    return {f:f,hp:hp,pd:pd,p:p,pts:pts,hw:hw,nrm:nrm,at:at,len:len,bw:bw,headW:headW,Ry:Ry,Yc:Yc,yrx:yrx,yry:yry,yrot:yrot,hs:hs,heart:heart,vs:vs,cam:{x:lerp(-14,560,q),y:lerp(12,-20,q),z:lerp(1,0.37,q)}};
  }
  function bez(v,t){ const a=1-t; return [a*a*v.p0[0]+2*a*t*v.c[0]+t*t*v.p1[0], a*a*v.p0[1]+2*a*t*v.c[1]+t*t*v.p1[1]]; }
  function cellPos(c){ const g=G, lp=c.lp, ut=lp?0.7:0.93, v=g.vs[lp], s=c.s;
    if(s<0.42){ const q=g.at(lerp(0.15,ut,s/0.42),-0.15); return [q[0],q[1]]; }
    if(s<0.68){ const q=g.at(lerp(ut,v.u,(s-0.42)/0.26),-0.6); return [q[0],q[1]]; }
    return bez(v,(s-0.68)/0.32); }
  const S2=(g,x,y)=>[MC.x+(x-g.cam.x)*g.cam.z, MC.y+(y-g.cam.y)*g.cam.z];
  function addHot(id,g,x,y,r){ const s=S2(g,x,y); hot.push({id:id,x:s[0],y:s[1],r:Math.max(13,r*g.cam.z+5)}); }

  function drawSpecimen(g){
    const f=g.f, hp=g.hp, p=g.p;
    // 水草の切れはしと、長い毛（付着毛）
    ctx.lineCap='round'; ctx.strokeStyle='rgba(74,160,90,.85)'; ctx.lineWidth=13; ctx.beginPath(); ctx.moveTo(-250,10); ctx.quadraticCurveTo(-150,110,-20,250); ctx.stroke();
    ctx.strokeStyle='rgba(120,196,120,.55)'; ctx.lineWidth=4; ctx.beginPath(); ctx.moveTo(-250,8); ctx.quadraticCurveTo(-150,108,-20,248); ctx.stroke();
    for(let i=0;i<5;i++){ const t=0.12+i*0.19, a=1-t, x=a*a*-250+2*a*t*-150+t*t*-20, y=a*a*10+2*a*t*110+t*t*250; ctx.save(); ctx.translate(x,y); ctx.rotate(0.85+(i%2?2.4:-0.4)+Math.sin(tNow*0.8+i)*0.06); ctx.fillStyle='rgba(98,178,104,.8)'; ctx.beginPath(); ctx.ellipse(22,0,22,6,0,0,TAU); ctx.fill(); ctx.restore(); }
    ctx.lineWidth=1; ctx.strokeStyle='rgba(96,116,138,.85)';
    for(let i=0;i<11;i++){ const a=2.42+(i-5)*0.055, x0=Math.cos(a)*RE, y0=Math.sin(a)*RE, sw=Math.sin(tNow*0.9+i*1.3)*5, ex=-150+i*11+sw, ey=118+((i*37)%50)-i*2;
      ctx.beginPath(); ctx.moveTo(x0,y0); ctx.bezierCurveTo(x0-26+sw,y0+10+(i%3)*8, ex+30-(i%4)*12,ey-34+sw, ex,ey); ctx.bezierCurveTo(ex-16,ey+12,ex+8+(i%3)*6,ey+26,ex-6+(i%2)*14,ey+34+sw*0.5); ctx.stroke(); }
    // 養分のふくろ（卵黄）
    ctx.save(); ctx.translate(g.Yc[0],g.Yc[1]); ctx.rotate(g.yrot);
    const yg=ctx.createRadialGradient(-g.yrx*0.25,-g.yry*0.3,g.yrx*0.1,0,0,g.yrx); yg.addColorStop(0,'rgba(255,250,214,.95)'); yg.addColorStop(1,'rgba(243,218,120,.93)');
    ctx.fillStyle=yg; ctx.beginPath(); ctx.ellipse(0,0,g.yrx,g.yry,0,0,TAU); ctx.fill(); ctx.strokeStyle='rgba(190,150,50,.9)'; ctx.lineWidth=1.5; ctx.stroke();
    // 油のつぶ
    const tgx=0, tgy=g.yry*0.42; let area=0;
    OIL.forEach((o,i)=>{ if(i===0) return; const w=sm(seg(f,o.m-0.03,o.m)); area+=o.r*o.r*w;
      if(f<o.m&&p<=0){ const t=sm(f/o.m), x=lerp(Math.cos(o.a)*o.q*g.Ry*0.86,tgx+o.ox,t), y=lerp(Math.sin(o.a)*o.q*g.Ry*0.86,tgy+o.oy,t); oil(x,y,o.r*(1-0.3*w)); } });
    const o0=OIL[0], t0=sm(f/0.3), R0=Math.sqrt(o0.r*o0.r+area)*(1-0.4*seg(f,0.5,1))*lerp(1,0.3,seg(g.pd,0,3));
    const ox=lerp(Math.cos(o0.a)*o0.q*g.Ry*0.8,tgx,t0)*(1-p)+p*g.yrx*0.3, oy=lerp(Math.sin(o0.a)*o0.q*g.Ry*0.8,tgy,t0)*(1-p)+p*g.yry*0.25;
    oil(ox,oy,Math.min(R0,g.yry*0.6)); ctx.restore();
    { const c=Math.cos(g.yrot), s=Math.sin(g.yrot); addHot('abura',g,g.Yc[0]+ox*c-oy*s,g.Yc[1]+ox*s+oy*c,Math.max(10,R0)); if(p>0.9) addHot('fukuro',g,g.Yc[0],g.Yc[1],Math.max(g.yry,16)); }
    // ふくらみ（はいばん）
    if(f>=0.004&&f<0.14&&hp<=0){ const al=1-seg(f,0.10,0.14), ch=pl(f,[[0.004,0],[0.012,22],[0.05,26],[0.115,6]]), ha=pl(f,[[0.004,0.3],[0.012,0.5],[0.05,0.62],[0.115,1.9]]), Ry=g.Ry, n=30;
      ctx.globalAlpha=al; ctx.beginPath();
      const co=Math.min(8.5,ch*0.42);
      for(let i=0;i<=n;i++){ const q=i/n*2-1, a=-Math.PI/2+ha*q, r=Ry+co*Math.pow(Math.cos(q*Math.PI/2),0.7); i?ctx.lineTo(Math.cos(a)*r,Math.sin(a)*r):ctx.moveTo(Math.cos(a)*r,Math.sin(a)*r); }
      for(let i=n;i>=0;i--){ const q=i/n*2-1, a=-Math.PI/2+ha*q, r=Ry-ch*0.7*Math.pow(Math.cos(q*Math.PI/2),0.7); ctx.lineTo(Math.cos(a)*r,Math.sin(a)*r); }
      ctx.closePath(); ctx.fillStyle='rgba(236,226,196,.96)'; ctx.fill(); ctx.strokeStyle='rgba(150,124,60,.95)'; ctx.lineWidth=1.4; ctx.stroke();
      const nl=f<0.005?0:f<0.008?1:f<0.0108?3:f<0.0162?5:f<0.03?9:0;   // 分かれてふえていく
      ctx.strokeStyle='rgba(150,124,60,.7)'; ctx.lineWidth=1;
      for(let j=1;j<=nl;j++){ const q=j/(nl+1)*2-1, a=-Math.PI/2+ha*q, cq=Math.pow(Math.cos(q*Math.PI/2),0.7), r=Ry-ch*0.7*cq, r2=Ry+co*cq; ctx.beginPath(); ctx.moveTo(Math.cos(a)*r2,Math.sin(a)*r2); ctx.lineTo(Math.cos(a)*r,Math.sin(a)*r); ctx.stroke(); }
      if(nl>=5){ ctx.beginPath(); for(let i=0;i<=n;i++){ const q=i/n*2-1, a=-Math.PI/2+ha*q, r=Ry-ch*0.2*Math.pow(Math.cos(q*Math.PI/2),0.7); i?ctx.lineTo(Math.cos(a)*r,Math.sin(a)*r):ctx.moveTo(Math.cos(a)*r,Math.sin(a)*r); } ctx.stroke(); }
      if(f>=0.03){ for(let j=0;j<26;j++){ const q=hsh(j+7)*2-1, a=-Math.PI/2+ha*q*0.92, r=Ry+co*0.6-(ch*0.7+co)*hsh(j+31)*0.9*Math.cos(q*Math.PI/2); dot(Math.cos(a)*r,Math.sin(a)*r,1.1,'rgba(150,124,60,.5)'); } }
      ctx.globalAlpha=1; addHot('fukurami',g,0,-Ry+Math.max(8,ch*0.5),24); }
    // 体
    const al=sm(seg(f,0.095,0.125));
    if(al>0){ ctx.globalAlpha=al; drawBody(g); ctx.globalAlpha=1; }
    // たまごのまく・短い毛
    const gap=1.5*sm(seg(hp,0.02,0.3)), sag=1-0.07*seg(hp,0.8,1);
    ctx.save(); ctx.scale(1,sag);
    ctx.fillStyle='rgba(190,222,242,.10)'; ctx.beginPath(); ctx.arc(0,0,RE,0,TAU); ctx.fill();
    ctx.strokeStyle='rgba(92,116,142,.95)'; ctx.lineWidth=2.4; ctx.beginPath(); ctx.arc(0,0,RE,gap/2,TAU-gap/2); ctx.stroke();
    ctx.strokeStyle='rgba(92,116,142,.45)'; ctx.lineWidth=1; ctx.beginPath(); ctx.arc(0,0,RE-4.5,gap/2,TAU-gap/2); ctx.stroke();
    if(gap>0.05){ ctx.strokeStyle='rgba(92,116,142,.9)'; ctx.lineWidth=2; [1,-1].forEach(sd=>{ const a=sd*gap/2; ctx.beginPath(); ctx.moveTo(Math.cos(a)*RE,Math.sin(a)*RE); ctx.quadraticCurveTo(Math.cos(a)*(RE+16),Math.sin(a)*(RE+16)+sd*4,Math.cos(a+sd*0.12)*(RE+26),Math.sin(a+sd*0.12)*(RE+26)); ctx.stroke(); }); }
    ctx.strokeStyle='rgba(96,116,138,.8)'; ctx.lineWidth=1;
    for(let i=0;i<48;i++){ const a=i/48*TAU+hsh(i)*0.08; const da=Math.min(a,TAU-a); if(da<gap/2+0.05) continue; const l=8+hsh(i+50)*8, sw=Math.sin(tNow*1.2+i)*0.12, a2=a+0.22+sw;
      ctx.beginPath(); ctx.moveTo(Math.cos(a)*RE,Math.sin(a)*RE); ctx.quadraticCurveTo(Math.cos(a)*(RE+l*0.6),Math.sin(a)*(RE+l*0.6),Math.cos(a2)*(RE+l),Math.sin(a2)*(RE+l)); ctx.stroke(); }
    ctx.restore();
    addHot('ke',g,-128,112,30);
  }
  function oil(x,y,r){ if(r<0.6) return; const gd=ctx.createRadialGradient(x-r*0.3,y-r*0.3,r*0.1,x,y,r); gd.addColorStop(0,'rgba(255,240,170,.9)'); gd.addColorStop(1,'rgba(240,186,60,.78)'); ctx.fillStyle=gd; ctx.beginPath(); ctx.arc(x,y,r,0,TAU); ctx.fill(); ctx.strokeStyle='rgba(170,120,20,.85)'; ctx.lineWidth=1.1; ctx.stroke();
    ctx.strokeStyle='rgba(255,255,255,.85)'; ctx.lineWidth=Math.max(1,r*0.14); ctx.beginPath(); ctx.arc(x,y,r*0.62,3.5,4.6); ctx.stroke(); }
  function drawBody(g){
    const f=g.f, n=NB, pts=g.pts, hw=g.hw, nrm=g.nrm, p=g.p;
    const bloodOn=sm(seg(f,FR.blood,FR.blood+0.08)), heartOn=f>=FR.heart;
    // 養分のふくろの上の血管
    if(f>=FR.blood-0.01){ ctx.strokeStyle='rgba(220,60,60,'+(0.25+0.3*bloodOn)+')'; ctx.lineWidth=2.2; g.vs.forEach((v,j)=>{ if(j&&f<0.45) return; ctx.beginPath(); ctx.moveTo(v.p0[0],v.p0[1]); ctx.quadraticCurveTo(v.c[0],v.c[1],v.p1[0],v.p1[1]); ctx.stroke(); });
      const m=bez(g.vs[0],0.5); if(bloodOn>0.3) addHot('ketsueki',g,m[0],m[1],20); }
    // 尾のまわりのうすいまく（ひれのもと）
    if(f>0.5){ const a2=seg(f,0.5,0.7); ctx.beginPath(); for(let i=18;i<=n;i++){ const e=hw[i]+(6+10*p)*a2*seg(i/n,0.4,0.7); ctx.lineTo(pts[i][0]+nrm[i][0]*e,pts[i][1]+nrm[i][1]*e); } ctx.lineTo(pts[n][0]+(pts[n][0]-pts[n-1][0])*1.6,pts[n][1]+(pts[n][1]-pts[n-1][1])*1.6);
      for(let i=n;i>=18;i--){ const e=hw[i]+(6+10*p)*a2*seg(i/n,0.4,0.7); ctx.lineTo(pts[i][0]-nrm[i][0]*e,pts[i][1]-nrm[i][1]*e); } ctx.closePath(); ctx.fillStyle='rgba(255,255,255,.4)'; ctx.fill(); ctx.strokeStyle='rgba(150,130,100,.45)'; ctx.lineWidth=1; ctx.stroke(); }
    // むなびれ（かえる日が近づくと、ひらひら動く）
    if(f>0.62){ const q=g.at(0.17,0), fl=Math.sin(tNow*17)*0.45*(0.4+0.6*Math.max(0,Math.sin(tNow*0.9))), L=g.headW*0.75; [1,-1].forEach(sd=>{ if(sd>0&&p>0.5) return; const bo=sd*lerp(1,0.25,p), bx=q[0]+q[2]*bo*q[4], by=q[1]+q[3]*bo*q[4], ba=Math.atan2(q[3]*sd,q[2]*sd)+sd*(0.7+fl);
      ctx.save(); ctx.translate(bx,by); ctx.rotate(ba); ctx.fillStyle='rgba(255,255,255,.55)'; ctx.strokeStyle='rgba(150,130,100,.6)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(0,0); ctx.quadraticCurveTo(L*0.6,-L*0.38,L,-L*0.1); ctx.quadraticCurveTo(L*0.7,L*0.3,0,0); ctx.fill(); ctx.stroke(); ctx.restore(); }); }
    // 体
    const an=Math.atan2(nrm[0][1],nrm[0][0]);
    ctx.beginPath(); ctx.moveTo(pts[0][0]+nrm[0][0]*hw[0],pts[0][1]+nrm[0][1]*hw[0]);
    for(let i=1;i<=n;i++) ctx.lineTo(pts[i][0]+nrm[i][0]*hw[i],pts[i][1]+nrm[i][1]*hw[i]);
    for(let i=n;i>=0;i--) ctx.lineTo(pts[i][0]-nrm[i][0]*hw[i],pts[i][1]-nrm[i][1]*hw[i]);
    ctx.arc(pts[0][0],pts[0][1],hw[0],an+Math.PI,an,true); ctx.closePath();
    ctx.fillStyle='rgba(255,247,226,.95)'; ctx.fill(); ctx.strokeStyle='rgba(168,124,58,.95)'; ctx.lineWidth=1.5; ctx.lineJoin='round'; ctx.stroke();
    if(f>0.15){ ctx.strokeStyle='rgba(168,124,58,'+(0.28*seg(f,0.15,0.22))+')'; ctx.lineWidth=1; for(let i=9;i<n-2;i++){ ctx.beginPath(); ctx.moveTo(pts[i][0]+nrm[i][0]*hw[i]*0.8,pts[i][1]+nrm[i][1]*hw[i]*0.8); ctx.lineTo(pts[i][0]-nrm[i][0]*hw[i]*0.8,pts[i][1]-nrm[i][1]*hw[i]*0.8); ctx.stroke(); } }
    if(f>0.42){ const pa=seg(f,0.42,0.62)*0.8; for(let i=5;i<n-3;i+=2){ const k=(i%4?0.5:-0.2); dot(pts[i][0]+nrm[i][0]*hw[i]*k,pts[i][1]+nrm[i][1]*hw[i]*k,1.3+hsh(i)*1.6,'rgba(50,40,30,'+pa+')'); } }
    // 体の中の血管と血液
    if(f>=FR.blood){ [[-0.15,'rgba(225,50,50,'],[-0.6,'rgba(190,60,90,']].forEach(v=>{ ctx.strokeStyle=v[1]+(0.3+0.25*bloodOn)+')'; ctx.lineWidth=1.8; ctx.beginPath(); for(let i=0;i<=30;i++){ const q=g.at(lerp(0.15,0.93,i/30),v[0]); i?ctx.lineTo(q[0],q[1]):ctx.moveTo(q[0],q[1]); } ctx.stroke(); });
      const nv=Math.round(cells.length*bloodOn); for(let i=0;i<nv;i++){ const c=cells[i]; if(c.lp&&f<0.45) continue; const q=cellPos(c); dot(q[0],q[1],2.5,'rgba(215,35,35,.95)'); } }
    // 心ぞう（2つの部屋が、かわるがわるちぢむ）
    if(heartOn){ const h=g.heart, hs=g.hs, s1=1+0.32*Math.max(0,Math.sin(hb*TAU)), s2=1+0.36*Math.max(0,Math.sin(hb*TAU-1.2)), red=f>=FR.blood, q=g.at(0.14,0), dx=-q[3], dy=q[2];
      ctx.fillStyle=red?'rgba(214,40,40,.92)':'rgba(240,150,150,.8)'; ctx.strokeStyle='rgba(140,20,20,.9)'; ctx.lineWidth=1.2;
      ctx.beginPath(); ctx.ellipse(h[0]-dx*hs*0.55,h[1]-dy*hs*0.55,hs*0.78*s1,hs*0.66*s1,0,0,TAU); ctx.fill(); ctx.stroke();
      ctx.beginPath(); ctx.ellipse(h[0]+dx*hs*0.55,h[1]+dy*hs*0.55,hs*0.9/s2*1.1,hs*0.74/s2*1.1,0,0,TAU); ctx.fill(); ctx.stroke();
      addHot('shinzou',g,h[0],h[1],hs*1.8); }
    // 目
    const ev=sm(seg(f,FR.eye,FR.eye+0.05)), ed=sm(seg(f,FR.black,FR.black+0.14));
    if(ev>0){ const q=g.at(0.045,0), er=g.headW*0.3; [1,-1].forEach(sd=>{ const eo=lerp(sd*0.36,0.05,p)*g.headW, x=q[0]+q[2]*eo, y=q[1]+q[3]*eo;
      ctx.globalAlpha*=ev; ctx.fillStyle='rgba(235,240,245,.9)'; ctx.beginPath(); ctx.arc(x,y,er,0,TAU); ctx.fill(); ctx.strokeStyle='rgba(110,110,110,.9)'; ctx.lineWidth=1.3; ctx.stroke();
      if(ed>0){ dot(x,y,er*0.96,'rgba(20,20,24,'+ed+')'); if(ed>0.6){ ctx.strokeStyle='rgba(203,213,225,'+(ed-0.4)+')'; ctx.lineWidth=er*0.2; ctx.beginPath(); ctx.arc(x,y,er*0.72,0,TAU); ctx.stroke(); } }
      ctx.strokeStyle='rgba(120,120,120,'+(1-ed)+')'; ctx.lineWidth=1; ctx.beginPath(); ctx.arc(x,y,er*0.42,0,TAU); ctx.stroke();
      dot(x-er*0.3,y-er*0.3,er*0.16,'rgba(255,255,255,'+(0.5+0.4*ed)+')'); ctx.globalAlpha/=ev; });
      if(ev>0.5) addHot('me',g,q[0],q[1],g.headW*0.75); }
    { const q=g.at(p>0.5?0.5:0.55,0); addHot('karada',g,q[0],q[1],g.bw*0.9+6); }
  }
  const CALL={ke:['たまごのまくの毛','長い毛（付着毛）で水草にからみつく'],abura:['油のつぶ','養分の一部。集まって数がへっていく'],fukurami:['ふくらみ','ここが分かれてふえ、体になっていく'],karada:['体','はじめは細く短い。だんだん長くなる'],me:['目','はじめはとうめい。あとで黒くなる'],shinzou:['心ぞう','ドクドク動いて、血液を送り出す'],ketsueki:['血管','赤い血液が流れている'],fukuro:['はらのふくろ','2〜3日は、この養分で育つ']};
  function drawEgg(){
    const g=G=geom(); hot=[];
    ctx.fillStyle='#0b1020'; ctx.fillRect(0,0,W,H);
    // 丸い視野
    ctx.save(); ctx.beginPath(); ctx.arc(MC.x,MC.y,MC.r,0,TAU); ctx.clip();
    const bg=ctx.createRadialGradient(MC.x,MC.y,20,MC.x,MC.y,MC.r); bg.addColorStop(0,'#f6fbfd'); bg.addColorStop(0.75,'#e3eef4'); bg.addColorStop(1,'#b9cdd9'); ctx.fillStyle=bg; ctx.fillRect(MC.x-MC.r,MC.y-MC.r,MC.r*2,MC.r*2);
    ctx.save(); ctx.translate(MC.x,MC.y); ctx.scale(g.cam.z,g.cam.z); ctx.translate(-g.cam.x,-g.cam.y);
    drawSpecimen(g);
    // かえった子メダカのえさ
    fry.food.forEach(o=>{ dot(o.x,o.y,5,'rgba(120,80,40,.85)'); });
    ctx.restore();
    pops.forEach(o=>{ const s=S2(g,o.x,o.y); tx(o.s,s[0],s[1]-o.t*26,14,'rgba(190,60,20,'+(1-o.t/1.1)+')','center',true,'rgba(255,255,255,.9)'); });
    // ものさし
    if(g.p<0.98){ ctx.globalAlpha=1-g.p; const mm=g.cam.z>0.7?0.5:1, L=230*g.cam.z*mm, x0=MC.x-L/2, y0=MC.y+MC.r-30; ctx.strokeStyle='#334155'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(x0,y0); ctx.lineTo(x0+L,y0); ctx.moveTo(x0,y0-4); ctx.lineTo(x0,y0+4); ctx.moveTo(x0+L,y0-4); ctx.lineTo(x0+L,y0+4); ctx.stroke(); tx(mm+' mm',MC.x,y0+15,11.5,'#334155','center',true,'rgba(255,255,255,.8)'); ctx.globalAlpha=1; }
    // まだ見つけていないところの目じるし
    const seen={}; let ns=0; ['shinzou','me','ketsueki','fukuro','fukurami','karada','abura','ke'].forEach(id=>{ const h=hot.filter(o=>o.id===id)[0]; if(!h||ns>=2||got[id]||(id==='karada'&&(g.f<FR.body||g.hp>0))) return; ns++; seen[h.id]=1; const k=(tNow*0.9+h.x*0.01)%1; ctx.strokeStyle='rgba(14,116,144,'+(0.75*(1-k))+')'; ctx.lineWidth=2; ctx.setLineDash([4,4]); ctx.beginPath(); ctx.arc(h.x,h.y,h.r+2+k*8,0,TAU); ctx.stroke(); ctx.setLineDash([]); });
    if(tw.fl<0.9&&g.hp<=0) tx('くるっ！',MC.x+88,MC.y-128,20,'rgba(190,60,20,'+(1-tw.fl/0.9)+')','center',true,'rgba(255,255,255,.9)');
    ctx.restore();
    ctx.strokeStyle='#020617'; ctx.lineWidth=7; ctx.beginPath(); ctx.arc(MC.x,MC.y,MC.r+2,0,TAU); ctx.stroke();
    ctx.strokeStyle='rgba(148,163,184,.55)'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.arc(MC.x,MC.y,MC.r+6,0,TAU); ctx.stroke();
    // 新しく見えてきたもの／タップしたところの説明
    const lab=(id,title,sub,col)=>{ const h=hot.filter(o=>o.id===id)[0]; if(!h) return false; const w=Math.max(tw_(title,14,true),tw_(sub,12,false))+20, up=h.y>MC.y+10, bx=clamp(h.x-w/2,8,414-w), by=up?h.y-h.r-58:h.y+h.r+16;
      ctx.strokeStyle=col; ctx.lineWidth=2.5; ctx.beginPath(); ctx.arc(h.x,h.y,h.r+3,0,TAU); ctx.stroke(); ctx.beginPath(); ctx.moveTo(h.x,up?h.y-h.r-3:h.y+h.r+3); ctx.lineTo(h.x,up?by+44:by); ctx.stroke();
      box(bx,by,w,44,9,'rgba(255,255,255,.97)',col,2); tx(title,bx+10,by+18,14,'#0f172a','left',true); tx(sub,bx+10,by+36,12,'#475569'); return true; };
    if(call){ const c=CALL[call.id]; if(call.t>4.2||!lab(call.id,c[0],c[1],'#0e7490')) call=null; }
    else if(ping&&ping.t<3.2){ const c=CALL[ping.id]; if(c) lab(ping.id,ping.label,c[1],'#d97706'); }
    // 上の見出し
    tx('受精後 '+day.toFixed(1)+'日',14,30,21,'#fff','left',true); tx(stageName(),14,54,15.5,'#fde68a','left',true);
    tx('👆 目・心ぞう・血管・油のつぶ・毛をタップ → 観察カード',14,463,11.5,'#94a3b8','left',true);
    capText=call&&CALL[call.id]?CALL[call.id][0]+'：'+CALL[call.id][1]:stageName()+'。'+(day<Th?'かえるまで、あと約'+(Th-day).toFixed(1)+'日。':(day<Th+HW?'まくをやぶって、子メダカが出てきます。':'かえって'+(day-Th-HW).toFixed(1)+'日。'+((day-Th-HW)<2.5?'はらのふくろの養分で育ち、まだえさは食べません。':'ふくろが小さくなり、えさを食べ始めます。')))+(day<Th&&temp<18?'（水温が低すぎて、かえりにくい）':'');
    if(W>=600) drawPanel(g);
    else { tx(day<Th?'あと約'+(Th-day).toFixed(1)+'日でかえる':(day<Th+HW?'🐣 ふ化！':'かえって '+(day-Th-HW).toFixed(1)+'日'),W-12,28,14,'#fff','right',true); tx('水温 '+temp+'℃',W-12,50,13,'#7dd3fc','right',true);
      tx('養分',W-124,446,12,'#fde68a','left',true); box(W-92,436,80,11,5,'#0f172a','#475569',1); const nw=78*nutr(); if(nw>2) box(W-91,437,nw,9,4,'#facc15'); }
  }
  function fmtD(d){ return d<0.5?'数時間':d.toFixed(1)+'日'; }
  function drawPanel(g){
    const x0=418, w=214, f=g.f, k=stageIdx();
    tx('水温 '+temp+'℃',x0,24,16,'#7dd3fc','left',true); tx('約'+Math.round(Th)+'日でかえる',x0+w,24,13.5,'#fff','right',true);
    tx(temp<18?'⚠ 水温が低すぎて、かえりにくい':'受精してからの日数（目安）',x0,44,11.5,temp<18?'#fca5a5':'#94a3b8','left',true);
    ROWS.forEach((r,i)=>{ const y=52+i*22, done=r[1]<1?f>=r[1]:day>=Th, cur=k===i||(i===7&&k===8);
      if(cur) box(x0-4,y,w+8,21,6,'rgba(250,204,21,.16)','#facc15',1.3);
      tx(done?'✔':'・',x0+2,y+15,12.5,done?'#4ade80':'#64748b','left',true); tx(r[0],x0+18,y+15,12.5,done?'#f1f5f9':'#7c8aa0','left',cur);
      tx(i===6?'後半ごろ':i===7?Th.toFixed(1)+'日':fmtD(r[1]*Th),x0+w,y+15,12,done?'#e2e8f0':'#64748b','right',false); });
    { const y=52+8*22, done=day>=Th+HW; if(k===9) box(x0-4,y,w+8,21,6,'rgba(250,204,21,.16)','#facc15',1.3); tx(done?'✔':'・',x0+2,y+15,12.5,done?'#4ade80':'#64748b','left',true); tx('はらのふくろで育つ',x0+18,y+15,12.5,done?'#f1f5f9':'#7c8aa0','left',k===9); tx('2〜3日',x0+w,y+15,12,done?'#e2e8f0':'#64748b','right'); }
    // 心ぞう
    let y=258; box(x0-4,y,w+8,56,8,'rgba(30,41,59,.9)','#334155',1);
    const hOn=f>=FR.heart, s=hOn?1+0.22*pulse:1; ctx.save(); ctx.translate(x0+20,y+30); ctx.scale(s,s); ctx.fillStyle=hOn?'#ef4444':'#475569'; ctx.beginPath(); ctx.moveTo(0,9); ctx.bezierCurveTo(-18,-4,-9,-16,0,-6); ctx.bezierCurveTo(9,-16,18,-4,0,9); ctx.fill(); ctx.restore();
    tx(hOn?'心ぞうが動いている':'心ぞうは、まだ動いていない',x0+40,y+19,12.5,hOn?'#fecaca':'#94a3b8','left',true);
    ctx.strokeStyle=hOn?'#f87171':'#475569'; ctx.lineWidth=1.8; ctx.beginPath(); for(let i=0;i<=84;i++){ const ph=hb-(84-i)/84*2.6, v=hOn?Math.pow(Math.max(0,Math.sin(ph*TAU-1.2)),6):0; const xx=x0+40+i*2, yy=y+44-v*16; i?ctx.lineTo(xx,yy):ctx.moveTo(xx,yy); } ctx.stroke();
    // 養分
    y=322; box(x0-4,y,w+8,46,8,'rgba(30,41,59,.9)','#334155',1); tx(day>=Th+HW?'はらのふくろの養分':'たまごの中の養分',x0+4,y+18,12.5,'#fde68a','left',true); tx(nutrWord(),x0+w-2,y+18,12.5,'#fff','right',true);
    box(x0+4,y+26,w-8,11,5,'#0f172a','#475569',1); const nw=(w-10)*nutr(); if(nw>2) box(x0+5,y+27,nw,9,4,'#facc15');
    // かえるまで
    y=376; box(x0-4,y,w+8,72,8,'rgba(30,41,59,.9)','#334155',1);
    if(day<Th){ tx('かえるまで',x0+4,y+19,12.5,'#bae6fd','left',true); tx('あと約'+(Th-day).toFixed(1)+'日',x0+w-2,y+19,14,'#fff','right',true); box(x0+4,y+28,w-8,11,5,'#0f172a','#475569',1); const pw=(w-10)*f; if(pw>2) box(x0+5,y+29,pw,9,4,'#38bdf8'); tx(temp>=18?(temp<=25?'水温が低いほど、日数がかかる':'水温が高いほど、早くかえる'):'かえっても、育ちにくい水温',x0+4,y+60,11.5,'#94a3b8','left',true); }
    else if(day<Th+HW){ tx('🐣 ふ化！',x0+4,y+24,17,'#fde68a','left',true); wrap('まくをやぶって、子メダカが出てくる',x0+4,y+46,w-6,16,12,'#e2e8f0',true); }
    else { const pd=day-Th-HW; tx('かえって '+pd.toFixed(1)+'日',x0+4,y+20,14,'#fff','left',true); wrap(pd<2.5?'はらのふくろの養分で育つ。まだ、えさは食べない。':'ふくろが小さくなり、えさを食べ始める。',x0+4,y+40,w-6,16,12,'#e2e8f0',true); }
  }

  // ===== メダカの絵（水そう・おすとめすの図で共通）
  const TINT=[['#ee9a3c','#f8bf63','#fdebc8'],['#f0a64a','#fac873','#fff0d2'],['#e58c35','#f4b65c','#fbe3bd']];
  function medaka(o){
    const L=o.L, fem=o.sex==='f', Am=(o.amp==null?1:o.amp), ph=o.ph||0, belly=fem?0.13:0.102;
    const bend=(x)=>{ if(x>0.12) return 0; const u=(0.12-x)/0.62; return Math.sin(ph-u*2.4)*0.075*Am*u*u*L; };
    const TOP=[[-0.32,-0.036],[-0.18,-0.062],[0.02,-0.082],[0.22,-0.082],[0.38,-0.066],[0.46,-0.045],[0.5,-0.012]];
    const BOT=[[-0.32,0.036],[-0.2,0.064],[-0.04,belly*0.86],[0.12,belly],[0.28,belly*0.86],[0.4,0.062],[0.475,0.022],[0.5,-0.012]];
    const tY=(x)=>pl(x,TOP), bY=(x)=>pl(x,BOT), PP=(x,y)=>[x*L,y*L+bend(x)];
    const path=(pts)=>{ ctx.beginPath(); pts.forEach((q,i)=>{ const p=PP(q[0],q[1]); i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]); }); ctx.closePath(); };
    const finFill='rgba(253,216,150,.72)', finEdge='rgba(170,100,24,.9)', lw=Math.max(0.8,L*0.0065);
    const fin=(pts,nr)=>{ path(pts); ctx.fillStyle=finFill; ctx.fill(); ctx.strokeStyle=finEdge; ctx.lineWidth=lw; ctx.lineJoin='round'; ctx.stroke();
      if(L>40&&nr){ const a=pts[0], b=pts[pts.length-1], out=pts.slice(1,-1); ctx.strokeStyle='rgba(170,100,24,.4)'; ctx.lineWidth=lw*0.6; for(let j=1;j<=nr;j++){ const t=j/(nr+1), x=t*(out.length-1), i=Math.min(out.length-2,Math.floor(x)), e=[lerp(out[i][0],out[i+1][0],x-i),lerp(out[i][1],out[i+1][1],x-i)], s=PP(lerp(a[0],b[0],t),lerp(a[1],b[1],t)), e2=PP(e[0],e[1]); ctx.beginPath(); ctx.moveTo(s[0],s[1]); ctx.lineTo(e2[0],e2[1]); ctx.stroke(); } } };
    const DOR=fem?[[-0.155,tY(-0.155)],[-0.176,tY(-0.176)-0.048],[-0.205,tY(-0.205)-0.066],[-0.238,tY(-0.238)-0.066],[-0.264,tY(-0.264)-0.046],[-0.268,tY(-0.268)]]
                 :[[-0.135,tY(-0.135)],[-0.162,tY(-0.162)-0.09],[-0.215,tY(-0.215)-0.102],[-0.268,tY(-0.268)-0.096],[-0.246,tY(-0.246)-0.024],[-0.3,tY(-0.3)-0.074],[-0.278,tY(-0.278)]];
    const ANL=fem?[[0.0,bY(0)],[-0.022,bY(-0.022)+0.07],[-0.11,bY(-0.11)+0.058],[-0.2,bY(-0.2)+0.03],[-0.25,bY(-0.25)+0.012],[-0.255,bY(-0.255)]]
                 :[[0.0,bY(0)],[-0.035,bY(-0.035)+0.108],[-0.13,bY(-0.13)+0.106],[-0.22,bY(-0.22)+0.102],[-0.3,bY(-0.3)+0.096],[-0.265,bY(-0.265)]];
    ctx.save(); ctx.translate(o.x,o.y); const fc=(o.face==null?1:o.face); ctx.rotate((o.tilt||0)*(fc<0?-1:1)); ctx.scale(Math.abs(fc)<0.18?(fc<0?-0.18:0.18):fc,1);
    // 尾びれ
    fin([[-0.32,-0.036],[-0.42,-0.078],[-0.5,-0.088],[-0.488,0],[-0.5,0.088],[-0.42,0.078],[-0.32,0.036]],7);
    fin(DOR,fem?4:6); fin(ANL,fem?7:10);
    fin([[0.09,bY(0.09)],[0.05,bY(0.05)+0.046],[0.03,bY(0.03)]],0);
    // 体
    const tint=TINT[(o.tint||0)%3], gr=ctx.createLinearGradient(0,-0.09*L,0,0.13*L); gr.addColorStop(0,tint[0]); gr.addColorStop(0.45,tint[1]); gr.addColorStop(1,tint[2]);
    const out=TOP.slice().reverse().concat(BOT).map(q=>PP(q[0],q[1]));
    ctx.beginPath(); ctx.moveTo(out[0][0],out[0][1]); for(let i=1;i<out.length-1;i++){ ctx.quadraticCurveTo(out[i][0],out[i][1],(out[i][0]+out[i+1][0])/2,(out[i][1]+out[i+1][1])/2); } ctx.closePath();
    ctx.fillStyle=gr; ctx.fill(); ctx.strokeStyle='rgba(150,84,18,.95)'; ctx.lineWidth=lw*1.2; ctx.stroke();
    if(L>40){ ctx.strokeStyle='rgba(150,84,18,.28)'; ctx.lineWidth=lw; ctx.beginPath(); for(let i=0;i<=10;i++){ const x=lerp(0.3,-0.3,i/10), p=PP(x,-0.005); i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]); } ctx.stroke();
      ctx.beginPath(); ctx.arc(0.33*L,0.01*L,0.058*L,-1.15,1.15); ctx.stroke(); }
    // たまご（うんだばかりのたまごを、はらにつけている）
    if(o.eggs>0){ for(let j=0;j<o.eggs;j++){ const ex=(-0.03+0.02*(j%4)-0.004*(j>3?1:0))*L, ey=(bY(0)+0.018+(j>3?0.03:0))*L, er=Math.max(2.2,L*0.027); ctx.fillStyle='rgba(255,246,200,.95)'; ctx.strokeStyle='rgba(160,120,40,.9)'; ctx.lineWidth=0.8; ctx.beginPath(); ctx.arc(ex,ey,er,0,TAU); ctx.fill(); ctx.stroke(); } }
    // むなびれ
    { const fa=2.55+Math.sin(ph*1.7)*0.32, bx=0.3*L, by=0.022*L, FL=0.115*L; ctx.save(); ctx.translate(bx,by); ctx.rotate(fa); ctx.fillStyle='rgba(254,226,170,.8)'; ctx.strokeStyle=finEdge; ctx.lineWidth=lw*0.9; ctx.beginPath(); ctx.moveTo(0,0); ctx.quadraticCurveTo(FL*0.6,-FL*0.42,FL,-FL*0.12); ctx.quadraticCurveTo(FL*0.75,FL*0.3,0,0); ctx.fill(); ctx.stroke(); ctx.restore(); }
    // 目・口
    const ex=0.405*L, ey=-0.014*L, er=0.037*L; dot(ex,ey,er,'#eef2f7'); ctx.strokeStyle='rgba(60,90,130,.9)'; ctx.lineWidth=lw; ctx.beginPath(); ctx.arc(ex,ey,er,0,TAU); ctx.stroke(); dot(ex+er*0.08,ey,er*0.6,'#0f172a'); dot(ex-er*0.15,ey-er*0.25,er*0.2,'#fff');
    if(o.gulp>0){ dot(0.495*L,-0.01*L,0.016*L,'#7c2d12'); } else { ctx.strokeStyle='rgba(120,60,10,.9)'; ctx.lineWidth=lw; ctx.beginPath(); ctx.moveTo(0.5*L,-0.014*L); ctx.lineTo(0.468*L,-0.002*L); ctx.stroke(); }
    // 見分けるところを強調
    if(o.hl){ ctx.lineJoin='round'; ctx.lineWidth=Math.max(2,L*0.012); ctx.strokeStyle=o.hlCol||'#ef4444'; ctx.globalAlpha=0.55+0.45*Math.sin(tNow*5); path(DOR); ctx.stroke(); path(ANL); ctx.stroke(); ctx.globalAlpha=1; }
    ctx.restore();
  }

  // ===== ② 水そう
  const TK={x0:12,y0:40,x1:628,y1:418,surf:64,floor:388};
  const PLANTS=[{x:92,h:240,n:24,amp:15,ph:0.3},{x:168,h:150,n:15,amp:9,ph:1.7},{x:452,h:270,n:27,amp:17,ph:2.4},{x:528,h:190,n:19,amp:12,ph:0.9},{x:584,h:120,n:12,amp:7,ph:3.3}];
  function plantPt(i,k){ const p=PLANTS[i]; return [p.x+Math.sin(tNow*0.75+p.ph+k*0.3)*p.amp*Math.pow(k/p.n,1.4), TK.floor-k*(p.h/p.n)]; }
  const fish=[]; for(let i=0;i<6;i++) fish.push({x:rnd(120,520),y:rnd(110,250),vx:rnd(-30,30),vy:rnd(-6,6),sex:i%2?'f':'m',face:1,dir:1,ph:rnd(0,6),L:i%2?90:84,tint:i,wa:rnd(0,6),eggs:0,gulp:0,lab:0,tilt:0});
  let foods=[], bubbles=[], bubT=0, pEggs=[], sp=null, tankMsg='';
  function fishStep(o,dt,act){
    let ax=0, ay=0, cx=0, cy=0, n=0, avx=0, avy=0;
    fish.forEach(p=>{ if(p===o) return; const dx=p.x-o.x, dy=p.y-o.y, d=Math.hypot(dx,dy); if(d<170){ cx+=p.x; cy+=p.y; avx+=p.vx; avy+=p.vy; n++; } if(d<64&&d>0.1){ ax-=dx/d*(64-d)*1.8; ay-=dy/d*(64-d)*1.8; } });
    if(n){ ax+=(cx/n-o.x)*0.11; ay+=(cy/n-o.y)*0.11; ax+=(avx/n-o.vx)*0.5; ay+=(avy/n-o.vy)*0.5; }   // 群れる
    o.wa+=rnd(-1,1)*dt*2.4; ax+=Math.cos(o.wa)*28; ay+=Math.sin(o.wa)*9+(150-o.y)*0.05;                   // 気まぐれ（水面に近いところが好き）
    let tg=null, best=1e9; foods.forEach(fd=>{ const d=Math.hypot(fd.x-o.x,fd.y-o.y); if(d<best){ best=d; tg=fd; } });
    if(tg){ const mx=o.x+o.dir*o.L*0.46, my=o.y-2, dx=tg.x-mx, dy=tg.y-my, d=Math.hypot(dx,dy)||1; ax+=dx/d*150; ay+=dy/d*150; if(d<11){ tg.dead=1; o.gulp=0.35; pops.push({x:tg.x,y:tg.y-6,t:0,s:'パクッ',tank:1}); } }
    if(o.x<TK.x0+84) ax+=(TK.x0+84-o.x)*2.4; if(o.x>TK.x1-84) ax-=(o.x-(TK.x1-84))*2.4;
    if(o.y<TK.surf+16) ay+=(TK.surf+16-o.y)*3; if(o.y>TK.floor-44) ay-=(o.y-(TK.floor-44))*3;
    o.vx+=ax*dt; o.vy+=ay*dt; o.vy*=(1-0.7*dt);
    const v=Math.hypot(o.vx,o.vy)||1, vmax=(tg?78:46)*act, vmin=13*act; if(v>vmax){ o.vx*=vmax/v; o.vy*=vmax/v; } else if(v<vmin){ o.vx*=vmin/v; o.vy*=vmin/v; }
    o.x+=o.vx*dt; o.y+=o.vy*dt; const xm=o.L*0.5+8; if(o.x<TK.x0+xm){ o.x=TK.x0+xm; o.vx=Math.abs(o.vx); } if(o.x>TK.x1-xm){ o.x=TK.x1-xm; o.vx=-Math.abs(o.vx); } o.y=clamp(o.y,TK.surf+10,TK.floor-22); moveAnim(o,dt);
  }
  function moveAnim(o,dt){ if(Math.abs(o.vx)>5) o.dir=o.vx>0?1:-1; o.face+=(o.dir-o.face)*Math.min(1,dt*7); o.ph+=dt*(5+Math.hypot(o.vx,o.vy)*0.17); o.tilt+=(clamp(Math.atan2(o.vy,Math.abs(o.vx)+8),-0.5,0.5)*0.7-o.tilt)*Math.min(1,dt*5); o.gulp=Math.max(0,o.gulp-dt); o.lab=Math.max(0,o.lab-dt); }
  function go(o,x,y,spd,dt){ const dx=x-o.x, dy=y-o.y, d=Math.hypot(dx,dy)||1, v=Math.min(spd,d*2.4); o.vx+=(dx/d*v-o.vx)*Math.min(1,dt*4); o.vy+=(dy/d*v-o.vy)*Math.min(1,dt*4); o.x+=o.vx*dt; o.y+=o.vy*dt; moveAnim(o,dt); return d; }
  const SPMSG=['おすがめすに近づいて、ならんで泳ぎます。','おすは、せびれとしりびれで、めすの体をかかえるようにします。','めすがたまごをうみ、おすが出した精子と結びつきます（受精）。','めすは、たまごをはらにつけたまま、しばらく泳ぎます。','めすは、たまごを水草にこすりつけるようにして、つけます。','水草についたたまごをタップすると、かいぼうけんび鏡で観察できます。'];
  function startSpawn(){ if(sp) return; const F=fish.filter(o=>o.sex==='f')[0], M=fish.filter(o=>o.sex==='m')[0]; pEggs=[]; F.eggs=0; sp={ph:0,t:0,M:M,F:F,cx:290,cy:170,rub:0}; syncBtns(); }
  function spawnStep(dt){ const M=sp.M, F=sp.F; sp.t+=dt;
    if(sp.ph===0){ go(F,sp.cx,sp.cy,18,dt); const d=go(M,F.x-F.face*8,F.y+12,64,dt); if((d<12&&sp.t>1.6)||sp.t>6){ sp.ph=1; sp.t=0; } }
    else if(sp.ph<=2){ go(F,sp.cx+Math.sin(tNow*0.6)*34,sp.cy+Math.sin(tNow*0.9)*8,11,dt); go(M,F.x-F.face*6+Math.sin(tNow*24)*1.6,F.y+11,60,dt); M.dir=F.dir;
      if(sp.ph===1&&sp.t>3.4){ sp.ph=2; sp.t=0; } else if(sp.ph===2){ F.eggs=Math.min(8,Math.floor(sp.t*3.5)); if(sp.t>3.4){ sp.ph=3; sp.t=0; } } }
    else if(sp.ph===3){ go(F,sp.cx+Math.sin(sp.t*0.8)*130,sp.cy+Math.sin(sp.t*1.6)*36,34,dt); if(sp.t>5){ sp.ph=4; sp.t=0; } }
    else if(sp.ph===4){ const a=plantPt(2,15), d=go(F,a[0]-F.dir*2,a[1]-10,40,dt); if(d<9||sp.t>7){ sp.rub+=dt; F.x+=Math.sin(sp.rub*20)*0.9; if(sp.rub>1.5){ F.eggs=0; for(let j=0;j<8;j++) pEggs.push({k:13+j*0.5,ox:(j%2?5:-5)+rnd(-1.5,1.5),oy:rnd(-2,2)}); sp.ph=5; sp.t=0; award('sanran'); } } }
    else { if(sp.t>7){ sp=null; syncBtns(); } }
  }
  function tankStep(dt){
    const act=0.55+0.45*seg(temp,15,25);   // 水温が低いと、動きがにぶくなる
    fish.forEach(o=>{ if(sp&&(o===sp.F&&sp.ph<5||o===sp.M&&sp.ph<3)) return; fishStep(o,dt,act); });
    if(sp) spawnStep(dt);
    foods.forEach(fd=>{ fd.t+=dt; if(fd.t>1.6) fd.y=Math.min(TK.floor-6,fd.y+dt*9); fd.x+=Math.sin(fd.t*2+fd.ph)*dt*5; if(fd.t>24) fd.dead=1; }); foods=foods.filter(fd=>!fd.dead);
    bubT-=dt; if(bubT<=0){ bubT=rnd(0.25,0.6); const i=Math.floor(Math.random()*PLANTS.length), k=Math.floor(rnd(6,PLANTS[i].n)), q=plantPt(i,k); bubbles.push({x:q[0]+rnd(-8,8),y:q[1],r:rnd(1.4,3.4),ph:rnd(0,6)}); }
    bubbles.forEach(b=>{ b.y-=dt*(22+b.r*7); b.x+=Math.sin(tNow*3+b.ph)*dt*8; }); bubbles=bubbles.filter(b=>b.y>TK.surf+2);
  }
  function feed(x){ for(let i=0;i<7;i++) foods.push({x:clamp((x==null?320:x)+rnd(-46,46),TK.x0+30,TK.x1-30),y:TK.surf+3+rnd(0,3),t:rnd(0,0.8),ph:rnd(0,6)}); }
  function caption(s,col){ capText=s; box(10,424,W-20,40,10,'rgba(255,255,255,.96)',col||'#0e7490',2); const w=tw_(s,13.5,true); if(w<W-44) tx(s,W/2,449,13.5,'#0f172a','center',true); else wrap(s,22,441,W-44,16,12.5,'#0f172a',true); }
  function drawTank(){
    ctx.fillStyle='#e2e8f0'; ctx.fillRect(0,0,W,H);
    const wg=ctx.createLinearGradient(0,TK.surf,0,TK.y1); wg.addColorStop(0,'#bfe6f5'); wg.addColorStop(1,'#5aa9cf'); box(TK.x0,TK.y0,TK.x1-TK.x0,TK.y1-TK.y0,10,'#f1f5f9'); ctx.fillStyle=wg; ctx.fillRect(TK.x0+3,TK.surf,TK.x1-TK.x0-6,TK.y1-TK.surf-3);
    // 光のすじ
    for(let i=0;i<5;i++){ const x=90+i*120+Math.sin(tNow*0.3+i)*24; ctx.fillStyle='rgba(255,255,255,'+(0.07+0.04*Math.sin(tNow*0.7+i*2))+')'; ctx.beginPath(); ctx.moveTo(x,TK.surf); ctx.lineTo(x+46,TK.surf); ctx.lineTo(x-30,TK.floor); ctx.lineTo(x-110,TK.floor); ctx.closePath(); ctx.fill(); }
    // 底の小石
    ctx.fillStyle='#c8a977'; ctx.fillRect(TK.x0+3,TK.floor,TK.x1-TK.x0-6,TK.y1-TK.floor-3);
    for(let i=0;i<90;i++){ const x=TK.x0+8+hsh(i)*(TK.x1-TK.x0-16), y=TK.floor+3+hsh(i+200)*(TK.y1-TK.floor-9); ctx.fillStyle=['#a98a5c','#d9c29a','#8f7a5a','#e7d7b8'][i%4]; ctx.beginPath(); ctx.ellipse(x,y,3+hsh(i+300)*4,2+hsh(i+400)*2.4,0,0,TAU); ctx.fill(); }
    // 水草
    PLANTS.forEach((p,i)=>{ ctx.lineCap='round'; ctx.strokeStyle='#2f8f4e'; ctx.lineWidth=3.2; ctx.beginPath(); for(let k=0;k<=p.n;k++){ const q=plantPt(i,k); k?ctx.lineTo(q[0],q[1]):ctx.moveTo(q[0],q[1]); } ctx.stroke();
      for(let k=2;k<=p.n;k++){ const q=plantPt(i,k), q0=plantPt(i,k-1), a=Math.atan2(q[1]-q0[1],q[0]-q0[0]); [1,-1].forEach(sd=>{ ctx.save(); ctx.translate(q[0],q[1]); ctx.rotate(a+sd*(1.15+0.12*Math.sin(tNow*1.1+k+i))); ctx.fillStyle=k%2?'#4caf68':'#3d9a59'; ctx.beginPath(); ctx.ellipse(7,0,7.5,2.6,0,0,TAU); ctx.fill(); ctx.restore(); }); } });
    // 水草についたたまご
    if(pEggs.length){ let cx=0, cy=0; pEggs.forEach(e=>{ const q=plantPt(2,e.k); const x=q[0]+e.ox, y=q[1]+e.oy; cx+=x; cy+=y; ctx.strokeStyle='rgba(120,130,140,.7)'; ctx.lineWidth=0.7; ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(q[0],q[1]); ctx.stroke(); ctx.fillStyle='rgba(255,248,205,.95)'; ctx.strokeStyle='rgba(150,110,30,.95)'; ctx.lineWidth=1; ctx.beginPath(); ctx.arc(x,y,3.6,0,TAU); ctx.fill(); ctx.stroke(); dot(x-1,y-1,1,'#fff'); });
      cx/=pEggs.length; cy/=pEggs.length; const k=(tNow*0.8)%1; ctx.strokeStyle='rgba(234,88,12,'+(1-k)+')'; ctx.lineWidth=2.5; ctx.beginPath(); ctx.arc(cx,cy,20+k*14,0,TAU); ctx.stroke(); box(cx-128,cy-13,104,26,8,'rgba(255,255,255,.95)','#ea580c',1.5); tx('🔍 タップで観察',cx-76,cy+5,12.5,'#9a3412','center',true); pEggs.c=[cx,cy]; }
    // えさ・あわ
    foods.forEach(fd=>{ ctx.fillStyle='#8a5a2b'; ctx.beginPath(); ctx.ellipse(fd.x,fd.y,2.6,1.6,fd.ph,0,TAU); ctx.fill(); });
    bubbles.forEach(b=>{ ctx.strokeStyle='rgba(255,255,255,.9)'; ctx.lineWidth=1; ctx.fillStyle='rgba(255,255,255,.25)'; ctx.beginPath(); ctx.arc(b.x,b.y,b.r,0,TAU); ctx.fill(); ctx.stroke(); });
    // メダカ
    fish.forEach(o=>{ medaka({x:o.x,y:o.y,L:o.L,face:o.face,tilt:o.tilt,ph:o.ph,sex:o.sex,tint:o.tint,eggs:o.eggs,gulp:o.gulp,hl:o.lab>0,hlCol:o.sex==='m'?'#2563eb':'#db2777',amp:1}); });
    if(sp&&sp.ph===2){ const F=sp.F, k=(sp.t*1.2)%1; ctx.fillStyle='rgba(255,255,255,'+(0.5*(1-k))+')'; ctx.beginPath(); ctx.arc(F.x-F.face*4,F.y+12,6+k*16,0,TAU); ctx.fill(); tx('✨受精',F.x,F.y+40,13,'#9a3412','center',true,'rgba(255,255,255,.9)'); }
    // たまごをうむところを、大きくして見せる
    if(sp&&sp.ph>=1&&sp.ph<=4){ const bx=TK.x0+10, by=TK.floor-136, bw=230, bh=126, cx=bx+bw/2+4, cy=by+bh/2+4, F=sp.F, M=sp.M;
      box(bx,by,bw,bh,10,'rgba(255,255,255,.94)','#ea580c',2); ctx.save(); ctx.beginPath(); ctx.rect(bx+2,by+2,bw-4,bh-4); ctx.clip();
      medaka({x:cx,y:cy-6,L:150,face:1,tilt:0,ph:F.ph,sex:'f',tint:F.tint,eggs:F.eggs,amp:0.6});
      if(sp.ph<=2){ ctx.globalAlpha=0.62; medaka({x:cx-12+Math.sin(tNow*24)*1.6,y:cy+8,L:142,face:1,tilt:-0.05,ph:M.ph,sex:'m',tint:M.tint,amp:0.8}); ctx.globalAlpha=1; }
      ctx.restore(); tx('🔍 大きくして見ると',bx+10,by+18,12,'#9a3412','left',true);
      if(sp.ph<=2) tx('手前がおす',bx+bw-10,by+18,11.5,'#1e3a8a','right',true);
      if(F.eggs>0&&sp.ph>=3){ ctx.strokeStyle='#9a3412'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(cx+6,cy+24); ctx.lineTo(cx+22,by+bh-24); ctx.stroke(); tx('はらについたたまご',bx+bw-10,by+bh-10,12,'#9a3412','right',true); } }
    fish.forEach(o=>{ if(o.lab>0){ const m=o.sex==='m', s=m?'おす：せびれに切れこみ・しりびれが大きい':'めす：せびれに切れこみなし・しりびれの後ろが短い', w=tw_(s,12.5,true)+18, bx=clamp(o.x-w/2,16,W-16-w), by=o.y<120?o.y+26:o.y-52; box(bx,by,w,26,8,'rgba(255,255,255,.96)',m?'#2563eb':'#db2777',2); tx(s,bx+9,by+18,12.5,m?'#1e3a8a':'#9d174d','left',true); } });
    pops.forEach(o=>{ if(o.tank) tx(o.s,o.x,o.y-o.t*22,13,'rgba(124,45,18,'+(1-o.t/1.1)+')','center',true,'rgba(255,255,255,.9)'); });
    // 水面・ガラス・水温計
    ctx.strokeStyle='rgba(255,255,255,.95)'; ctx.lineWidth=2; ctx.beginPath(); for(let x=TK.x0+3;x<=TK.x1-3;x+=6){ const y=TK.surf+Math.sin(x*0.05+tNow*1.6)*1.6; x===TK.x0+3?ctx.moveTo(x,y):ctx.lineTo(x,y); } ctx.stroke();
    box(TK.x0,TK.y0,TK.x1-TK.x0,TK.y1-TK.y0,10,null,'#64748b',3);
    box(22,84,16,150,8,'rgba(255,255,255,.9)','#64748b',1.2); const th=seg(temp,10,35)*118; box(27,84+136-th,6,th+8,3,'#ef4444'); dot(30,228,7,'#ef4444'); box(42,150,46,22,6,'rgba(255,255,255,.92)','#64748b',1); tx(temp+'℃',65,166,13,'#b91c1c','center',true);
    tx('メダカの水そう（ヒメダカ：おす3びき・めす3びき）',16,28,14.5,'#0f172a','left',true); tx('たまごをよくうむ水温：およそ25〜28℃',W-16,28,12,(temp>=25&&temp<=28)?'#0e7490':'#b45309','right',true);
    caption(sp?SPMSG[sp.ph]:(tankMsg||(pEggs.length?SPMSG[5]:'')||'メダカをタップすると、おすかめすかがわかります。水面の近くをタップすると、えさを落とせます。'),sp?'#ea580c':null);
    { const lf=fish.filter(o=>o.lab>0)[0]; if(lf) capText=lf.sex==='m'?'おす：せびれに切れこみがあり、しりびれが大きい。':'めす：せびれに切れこみがなく、しりびれの後ろが短い。'; }
  }

  // ===== ③ おすとめす（図・クイズ）
  const qz={on:false,sex:'m',face:1,L:340,y:205,tint:0,ans:null,n:0,ok:0,t:0};
  const QB={m:[130,398,170,54],f:[340,398,170,54],next:[200,398,240,54]};
  function newQ(){ qz.sex=Math.random()<0.5?'m':'f'; qz.face=Math.random()<0.5?1:-1; qz.L=rnd(300,350); qz.y=rnd(196,214); qz.tint=Math.floor(rnd(0,3)); qz.ans=null; qz.t=0; }
  function answer(a){ if(!qz.on||qz.ans) return; qz.ans=a; qz.n++; if(a===qz.sex) qz.ok++; if(qz.ok>=3) award('osumesu'); updStats(); }
  function leader(s,bx,by,ax,ay,col){ const w=tw_(s,13.5,true)+18; ctx.strokeStyle=col; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(clamp(ax,bx+8,bx+w-8),by+(ay<by?0:28)); ctx.lineTo(ax,ay); ctx.stroke(); dot(ax,ay,3.5,col); box(bx,by,w,28,8,'#fff',col,2); tx(s,bx+9,by+19,13.5,'#0f172a','left',true); }
  function drawSex(){
    const bg=ctx.createLinearGradient(0,0,0,H); bg.addColorStop(0,'#e0f2fe'); bg.addColorStop(1,'#bae6fd'); ctx.fillStyle=bg; ctx.fillRect(0,0,W,H);
    for(let i=0;i<14;i++){ const x=hsh(i)*W, y=H-((tNow*(14+hsh(i+9)*16)+hsh(i+3)*H)%H); ctx.strokeStyle='rgba(255,255,255,.7)'; ctx.lineWidth=1; ctx.beginPath(); ctx.arc(x+Math.sin(tNow+i)*5,y,2+hsh(i+5)*3,0,TAU); ctx.stroke(); }
    if(!qz.on){
      const L=330, mx=330, my=128, fy=306, bob=Math.sin(tNow*1.3)*3;
      tx('おすとめすの見分け方',16,28,16,'#0f172a','left',true); tx('せびれ と しりびれ の形がちがう',W-16,28,13,'#0e7490','right',true);
      medaka({x:mx,y:my+bob,L:L,face:1,ph:tNow*5,sex:'m',amp:0.55,hl:true,hlCol:'#2563eb',tint:0}); medaka({x:mx,y:fy-bob,L:L,face:1,ph:tNow*5+2,sex:'f',amp:0.55,hl:true,hlCol:'#db2777',tint:1});
      box(16,44,64,30,10,'#2563eb'); tx('おす',48,65,16,'#fff','center',true); box(16,222,64,30,10,'#db2777'); tx('めす',48,243,16,'#fff','center',true);
      leader('せびれに 切れこみがある',92,46,mx-0.247*L,my+bob-0.1*L,'#2563eb');
      leader('しりびれが大きく、平行四辺形に近い',300,186,mx-0.13*L,my+bob+0.17*L,'#2563eb');
      leader('せびれに 切れこみがない',92,224,mx-0.22*L,fy-bob-0.125*L,'#db2777');
      leader('しりびれの後ろが短い',70,372,mx-0.2*L,fy-bob+0.1*L,'#db2777');
      leader('はらがふくれている',400,372,mx+0.12*L,fy-bob+0.125*L,'#db2777');
      caption('下の「見分けクイズを始める」で、おすかめすかを当ててみよう。');
      capText='おす：せびれに切れこみがある。しりびれが大きく、平行四辺形に近い。／めす：せびれに切れこみがない。しりびれの後ろが短い。はらがふくれている。';
    } else {
      qz.t+=0.016; const e=1-Math.pow(1-seg(qz.t,0,1.1),3), x=lerp(qz.face>0?-220:W+220,320,e);
      tx('見分けクイズ',16,28,16,'#0f172a','left',true); box(W-196,10,182,28,9,'#fff','#0e7490',1.5); tx(qz.n?qz.n+'問中 '+qz.ok+'問 正かい':'3問正かいで観察カード',W-105,29,13,'#0e7490','center',true);
      medaka({x:x,y:qz.y+Math.sin(tNow*1.3)*4,L:qz.L,face:qz.face,ph:tNow*6,sex:qz.sex,amp:0.7,hl:!!qz.ans,hlCol:qz.sex==='m'?'#2563eb':'#db2777',tint:qz.tint});
      if(!qz.ans){ capText='このメダカは、おす？ めす？ せびれとしりびれをよく見て、ボタンをタップ。'; tx('このメダカは、おす？ めす？',W/2,76,20,'#0f172a','center',true); tx('せびれ と しりびれ をよく見よう',W/2,100,13.5,'#475569','center',true);
        box(QB.m[0],QB.m[1],QB.m[2],QB.m[3],14,'#2563eb','#1e40af',2); tx('おす',QB.m[0]+QB.m[2]/2,QB.m[1]+35,22,'#fff','center',true);
        box(QB.f[0],QB.f[1],QB.f[2],QB.f[3],14,'#db2777','#9d174d',2); tx('めす',QB.f[0]+QB.f[2]/2,QB.f[1]+35,22,'#fff','center',true); }
      else { const ok=qz.ans===qz.sex, m=qz.sex==='m'; capText=(ok?'正かい！ ':'ざんねん。')+(m?'おすです。せびれに切れこみがあり、しりびれが大きく平行四辺形に近い。':'めすです。せびれに切れこみがなく、しりびれの後ろが短い。'); tx(ok?'⭕ 正かい！':'❌ ざんねん',W/2-70,80,24,ok?'#15803d':'#b91c1c','center',true); tx(m?'おす です':'めす です',W/2+92,80,22,m?'#1e40af':'#9d174d','center',true);
        box(40,318,W-80,66,10,'rgba(255,255,255,.96)',m?'#2563eb':'#db2777',2);
        tx(m?'・せびれに 切れこみがある':'・せびれに 切れこみがない',56,343,14,'#0f172a','left',true); tx(m?'・しりびれが大きく、平行四辺形に近い':'・しりびれの後ろが短い（はらがふくれていることも多い）',56,368,14,'#0f172a','left',true);
        box(QB.next[0],QB.next[1],QB.next[2],QB.next[3],14,'#0e7490','#155e75',2); tx('つぎの問題 ▶',W/2,QB.next[1]+34,20,'#fff','center',true); }
    }
  }

  // ===== ④ 観察カード
  const CG={x:14,y:50,w:147,h:116,g:8};
  function drawCard(){
    ctx.fillStyle='#fdf6e3'; ctx.fillRect(0,0,W,H);
    tx('観察カード',16,32,18,'#7c2d12','left',true); tx('見つけた数  '+gotN+' / '+CARDS.length,W-16,32,16,'#b45309','right',true);
    CARDS.forEach((c,i)=>{ const x=CG.x+(i%4)*(CG.w+CG.g), y=CG.y+Math.floor(i/4)*(CG.h+CG.g), g=got[c.id], sel=selCard===c.id;
      box(x,y,CG.w,CG.h,10,g?'#fff':'#ede4cf',sel?'#0e7490':(g?'#f59e0b':'#d6c9a8'),sel?3:1.6);
      if(g){ tx(c.e,x+CG.w/2,y+44,32,'#000','center'); tx(c.n,x+CG.w/2,y+72,14,'#0f172a','center',true); tx(c.id==='sanran'||c.id==='osumesu'?'みつけた！':'受精後 '+g.day.toFixed(1)+'日',x+CG.w/2,y+92,11.5,'#64748b','center',true);
        ctx.save(); ctx.translate(x+CG.w-26,y+24); ctx.rotate(-0.3); ctx.strokeStyle='rgba(220,38,38,.85)'; ctx.lineWidth=2.2; ctx.beginPath(); ctx.arc(0,0,17,0,TAU); ctx.stroke(); tx('見た',0,4.5,11.5,'rgba(220,38,38,.9)','center',true); ctx.restore(); }
      else { tx('？',x+CG.w/2,y+46,30,'#b8a987','center',true); tx(c.n,x+CG.w/2,y+72,13.5,'#8b7d62','center',true); wrap(c.h,x+10,y+90,CG.w-18,13,10.5,'#8b7d62',false); } });
    const c=selCard?cardOf(selCard):null;
    caption(c?(got[c.id]?c.e+' '+c.n+'：'+c.d:'ヒント：'+c.h):(gotN===CARDS.length?'ぜんぶ見つけました。メダカの観察名人です！':'カードをタップすると、説明やヒントが出ます。①〜③でさがして、12まい集めよう。'),'#b45309');
    if(allT>=0&&allT<6){ for(let i=0;i<60;i++){ const x=hsh(i)*W, y=((allT*(90+hsh(i+7)*120)+hsh(i+13)*H)%(H+20))-10; ctx.fillStyle=['#f59e0b','#ef4444','#22c55e','#3b82f6','#ec4899'][i%5]; ctx.save(); ctx.translate(x,y); ctx.rotate(allT*3+i); ctx.fillRect(-4,-2,8,4); ctx.restore(); } }
  }

  // ===== 進める・えがく
  function update(dt){
    tNow+=dt; hb+=dt*1.93*Math.exp(0.045*(temp-26)); pulse=Math.pow(Math.max(0,Math.sin(hb*TAU-1.2)),2);
    pops.forEach(o=>o.t+=dt); pops=pops.filter(o=>o.t<1.1);
    if(toast){ toast.t+=dt; if(toast.t>3) toast=null; } if(allT>=0) allT+=dt;
    if(call) call.t+=dt; if(ping) ping.t+=dt;
    if(mode==='egg'){
      const f=day/Th;
      if(playing){ const k0=stageIdx(); let r=speed/3; if(day>=Th-0.01&&day<Th+HW) r=speed*HW/5.5; day+=dt*r; if(day>=dmax()){ day=dmax(); playing=false; syncBtns(); } syncDay();
        const k1=stageIdx(); if(k1!==k0&&k1>=0){ const id=['fukurami','karada','me','shinzou','ketsueki','me','karada','','','fukuro'][k1]; if(id){ ping={id:id,t:0,label:k1===9?'はらのふくろ':ROWS[k1][0]}; } } }
      // 体がときどき動く
      tw.fl+=dt; if(f>=FR.move&&day<Th){ tw.next-=dt; if(tw.next<=0){ tw.from=tw.a; tw.to=tw.a+(Math.random()<0.5?-1:1)*rnd(0.7,1.7); tw.t=0; tw.fl=0; tw.next=lerp(6,2.2,seg(f,FR.move,1))*rnd(0.7,1.3); award('ugoki'); } }
      if(tw.t<1){ tw.t=Math.min(1,tw.t+dt/0.4); tw.a=lerp(tw.from,tw.to,1-Math.pow(1-tw.t,3)); }
      if(day>=Th+HW*0.5) award('fuka');
      // 血液（心ぞうの動きに合わせて進む）
      cells.forEach(c=>{ c.s=(c.s+dt*(0.05+0.42*pulse)*c.k)%1; });
      // かえった子メダカ
      const pd=Math.max(0,day-Th-HW), act=seg(pd,2.2,3.2);
      fry.dartT-=dt; if(fry.dartT<=0){ fry.dart=1; fry.dartT=lerp(rnd(3,5.5),rnd(1.2,2.2),act); } fry.dart=Math.max(0,fry.dart-dt*1.6);
      fry.amp=0.1+0.9*fry.dart+0.25*act; fry.ph+=dt*(4+14*fry.dart+5*act);
      const R=lerp(12,30,act); fry.x=560+Math.sin(tNow*0.21)*R; fry.y=-20+Math.sin(tNow*0.17+1)*R*0.55; fry.ang=Math.sin(tNow*0.13)*0.12*(0.4+act);
      if(act>0.4&&G){ if(fry.food.length<4&&Math.random()<dt*1.2){ const h=G.pts[0]; fry.food.push({x:h[0]-rnd(20,300),y:h[1]+(Math.random()<0.5?-1:1)*rnd(150,280)}); }
        const h=G.pts[0]; fry.food.forEach(o=>{ const dx=h[0]-o.x, dy=h[1]-o.y, d=Math.hypot(dx,dy)||1; o.x+=dx/d*80*dt; o.y+=dy/d*80*dt; if(d<18){ o.dead=1; if(!pops.some(q=>q.t<0.5)) pops.push({x:h[0],y:h[1]-20,t:0,s:'パクッ'}); } }); fry.food=fry.food.filter(o=>!o.dead); } else fry.food=[];
    } else if(mode==='tank') tankStep(dt);
  }
  function draw(){
    if(mode==='egg') drawEgg(); else if(mode==='tank') drawTank(); else if(mode==='sex') drawSex(); else drawCard();
    if(toast){ const c=cardOf(toast.id), s='🔖 観察カード「'+c.n+'」を見つけた！', w=tw_(s,14,true)+26, a=Math.min(1,toast.t*4)*Math.min(1,(3-toast.t)*3), eg=mode==='egg', x=eg?Math.max(MC.x,w/2+6):W/2, y=(eg?62:8)-(1-a)*20; ctx.globalAlpha=a; box(x-w/2,y,w,32,16,'#fff7ed','#ea580c',2.5); tx(s,x,y+21,14,'#9a3412','center',true); ctx.globalAlpha=1; }
  }
  let lastT=0, lastStat=0;
  function loop(t){ const dt=Math.min(0.05,(t-(lastT||t))/1000); lastT=t; update(dt); draw(); if(t-lastStat>250){ lastStat=t; updStats(); } requestAnimationFrame(loop); }

  // ===== 画面の外の表示・操作
  const fld=(id)=>$(id).closest('.field');
  function setV(id,s){ const e=$(id); if(!e||e.textContent===s) return; e.textContent=s; e.style.fontSize=s.length>11?'13.5px':(s.length>7?'16px':''); }
  function syncDay(){ const s=$('dy'); s.max=dmax(); s.value=day.toFixed(1); $('dyL').textContent='受精後 '+day.toFixed(1)+'日'; }
  function updStats(){ { const mc=$('mcap'); if(mc&&mc.textContent!==capText) mc.textContent=capText; } setV('sT','約'+Math.round(Th)+'日（'+temp+'℃）'); setV('sD','受精後 '+day.toFixed(1)+'日'); setV('sS',stageName()); setV('sN',nutrWord()); setV('sC',gotN+' / '+CARDS.length+' まい'); setV('sQ',qz.n?qz.n+'問中 '+qz.ok+'問 正かい':'まだ（0問）');
    setShare('【メダカのたんじょう】水温'+temp+'℃では、受精から約'+Math.round(Th)+'日でふ化（目安）。たまごの中で体・目・心ぞうができ、血液が流れるようすを観察｜シミュラボ'); }
  function syncBtns(){ const b1=$('b1'), b2=$('b2'), b3=$('b3'), show=(b,on)=>{ b.style.display=on?'':'none'; };
    if(mode==='egg'){ b1.textContent=playing?'⏸ 止める':(day>=dmax()-0.01?'⏮ もう一度はじめから':'▶ 日数を自動で進める'); b2.textContent='⏮ 受精したばかりにもどす'; b3.textContent='🐣 かえるころを見る'; show(b2,1); show(b3,1); }
    else if(mode==='tank'){ b1.textContent=sp?'🥚 たまごをうんでいます…':'🥚 たまごをうむようすを見る'; b2.textContent='🍚 えさをあげる'; b3.textContent='🔍 たまごを観察する'; show(b2,1); show(b3,1); }
    else if(mode==='sex'){ b1.textContent=qz.on?'📖 見分け方の図にもどる':'❓ 見分けクイズを始める'; show(b2,0); show(b3,0); }
    else { b1.textContent='🔍 たまごの観察へ'; b2.textContent='🐟 水そうへ'; show(b2,1); show(b3,0); }
    fld('dy').style.display=mode==='egg'?'':'none'; fld('spd').style.display=mode==='egg'?'':'none'; fld('wt').style.display=(mode==='egg'||mode==='tank')?'':'none'; }
  function setMode(m){ mode=m; fit(); if(m!=='egg') playing=false; call=null; ping=null; selCard=null; tankMsg='';
    document.querySelectorAll('.md-tabs button').forEach(b=>b.classList.toggle('on',b.dataset.m===m));
    cv.setAttribute('aria-label',m==='egg'?'メダカのたまごをかいぼうけんび鏡で見たようす':m==='tank'?'メダカの水そう。おすとめすが泳ぎ、めすが水草にたまごをつける':m==='sex'?'メダカのおすとめすの見分け方の図とクイズ':'観察カード');
    syncBtns(); updStats(); }
  function setTemp(v){ temp=clamp(Math.round(v),15,30); Th=hatchDays(temp); $('wt').value=temp; $('wtL').textContent=temp+'℃'; day=Math.min(day,dmax()); syncDay(); updStats(); }
  function setDay(v){ day=clamp(v,0,dmax()); tw.next=Math.min(tw.next,1.2); syncDay(); updStats(); syncBtns(); }
  document.querySelectorAll('.md-tabs button').forEach(b=>b.addEventListener('click',()=>setMode(b.dataset.m)));
  $('wt').addEventListener('input',()=>setTemp(+$('wt').value));
  $('dy').addEventListener('input',()=>{ playing=false; setDay(+$('dy').value); });
  $('spd').addEventListener('change',()=>{ speed=+$('spd').value; });
  $('b1').addEventListener('click',()=>{
    if(mode==='egg'){ if(!playing&&day>=dmax()-0.01) setDay(0); playing=!playing; syncBtns(); }
    else if(mode==='tank') startSpawn();
    else if(mode==='sex'){ qz.on=!qz.on; if(qz.on) newQ(); syncBtns(); }
    else setMode('egg'); });
  $('b2').addEventListener('click',()=>{ if(mode==='egg'){ playing=false; tw.a=0; setDay(0); } else if(mode==='tank') feed(); else if(mode==='card') setMode('tank'); });
  $('b3').addEventListener('click',()=>{ if(mode==='egg'){ setDay(Math.max(0,Th-0.6)); playing=true; syncBtns(); } else if(mode==='tank') setMode('egg'); });
  const inBox=(b,x,y)=>x>=b[0]&&x<=b[0]+b[2]&&y>=b[1]&&y<=b[1]+b[3];
  function tap(x,y){
    if(mode==='egg'){ if(Math.hypot(x-MC.x,y-MC.y)>MC.r) return; const pri=['shinzou','me','ketsueki','fukuro','abura','fukurami','karada','ke']; let best=null, bs=1e9;
      hot.forEach(h=>{ const d=Math.hypot(x-h.x,y-h.y)-h.r; if(d<10){ const sc=(got[h.id]?50:0)+(d>0?20+d:0)+pri.indexOf(h.id); if(sc<bs){ bs=sc; best=h; } } });
      if(!best&&G&&G.hp<0.9){ const s=S2(G,0,0), d=Math.hypot(x-s[0],y-s[1])/G.cam.z; if(Math.abs(d-RE-6)<16) best={id:'ke'}; }
      if(best){ if(best.id==='karada'&&G.f<FR.body) return; call={id:best.id,t:0}; ping=null; award(best.id); } }
    else if(mode==='tank'){ if(pEggs.length&&pEggs.c&&Math.hypot(x-pEggs.c[0],y-pEggs.c[1])<34||pEggs.length&&pEggs.c&&x>pEggs.c[0]-130&&x<pEggs.c[0]-20&&Math.abs(y-pEggs.c[1])<16){ setMode('egg'); setDay(0); playing=true; syncBtns(); return; }
      let hit=null, bd=1e9; fish.forEach(o=>{ const d=Math.hypot((x-o.x)/1.6,y-o.y); if(d<24&&d<bd){ bd=d; hit=o; } });
      if(hit){ fish.forEach(o=>o.lab=0); hit.lab=3.2; } else if(y>TK.y0&&y<TK.floor&&x>TK.x0&&x<TK.x1) feed(x); }
    else if(mode==='sex'){ if(!qz.on) return; if(!qz.ans){ if(inBox(QB.m,x,y)) answer('m'); else if(inBox(QB.f,x,y)) answer('f'); } else if(inBox(QB.next,x,y)) newQ(); }
    else { CARDS.forEach((c,i)=>{ const cx=CG.x+(i%4)*(CG.w+CG.g), cy=CG.y+Math.floor(i/4)*(CG.h+CG.g); if(x>=cx&&x<=cx+CG.w&&y>=cy&&y<=cy+CG.h) selCard=c.id; }); }
  }
  window.addEventListener('resize',()=>{ fit(); draw(); });
  cv.addEventListener('pointerdown',(e)=>{ const p=cpos(cv,e); tap(p[0]/dpr,p[1]/dpr); });
  const hsm={'#suisou':'tank','#osumesu':'sex','#card':'card'}[location.hash]; setTemp(temp); setMode(hsm||'egg'); syncDay(); draw(); updStats(); requestAnimationFrame(loop);
  window.__t = { step:function(sec){ const n=Math.max(1,Math.round(sec*30)); for(let i=0;i<n;i++) update(sec/n); draw(); updStats(); },
    set:function(o){ if(o.mode) setMode(o.mode); if(o.temp!=null) setTemp(o.temp); if(o.day!=null) setDay(o.day); if(o.playing!=null){ playing=!!o.playing; syncBtns(); } if(o.speed!=null) speed=o.speed; if(o.spawn) startSpawn(); if(o.feed) feed(); if(o.quiz!=null){ qz.on=!!o.quiz; if(qz.on) newQ(); syncBtns(); } if(o.sex){ qz.sex=o.sex; } if(o.answer) answer(o.answer); if(o.tap) tap(o.tap[0],o.tap[1]); if(o.award) [].concat(o.award).forEach(award); if(o.all) CARDS.forEach(c=>award(c.id)); if(o.card) selCard=o.card; draw(); },
    get s(){ return {mode:mode,temp:temp,day:day,hatch:Th,dmax:dmax(),f:day/Th,stage:stageName(),nutr:nutr(),playing:playing,cards:gotN,got:Object.keys(got),quiz:{on:qz.on,sex:qz.sex,n:qz.n,ok:qz.ok,ans:qz.ans},spawn:sp?sp.ph:-1,eggs:pEggs.length,foods:foods.length,fish:fish.map(o=>[Math.round(o.x),Math.round(o.y),o.sex]),hot:hot.map(h=>[h.id,Math.round(h.x),Math.round(h.y),Math.round(h.r)])}; } };
'''.replace("__FR__", json.dumps(FR))

# ---- 記事
def _temp_rows():
    return [["%d℃" % t, "約%d日" % round(hatch_days(t)),
             "かえりにくい（低すぎる）" if t < 18 else ("ふ化率が高い" if t <= 26 else ("ふ化率が下がる" if t >= 30 else "かえる"))]
            for t in (15, 18, 20, 22, 25, 28, 30)]

ARTICLE = "<h2>このシミュレーションでわかること</h2>\n" + P(
    "メダカには<b>おすとめす</b>がいます。めすがうんだたまごは、おすが出した精子と結びつく（<b>受精</b>）と育ち始め、"
    "<b>日がたつにつれて中のようすが変化して</b>、子メダカがかえります（<b>ふ化</b>）。たまごの中には、育つための<b>養分</b>がふくまれています。") + '''
<p>小学校5年の理科「<b>動物の誕生</b>」（学習指導要領 第5学年 B（2）ア（ア）「魚には雌雄があり，生まれた卵は日がたつにつれて中の様子が変化してかえること」）で学ぶ内容です。学習指導要領の解説（理科編 pp.70〜71）は、たまごの中の変化を続けて観察して調べること、そのとき「雌雄では体の形状が異なること」や「卵の中には育つための養分が含まれていること」もとらえるようにすることを挙げています。</p>
<p>画面は4つです。<b>①たまごの観察</b>では、かいぼうけんび鏡で見たような丸い画面で、受精してからの日数を進めて、ふくらみ→体のもと→目→心ぞうの動き→血液の流れ→体の動き→ふ化、そして、かえった子メダカのはらのふくろが小さくなるまでを続けて見られます。水温を変えると、かえるまでの日数が変わります。<b>②水そう</b>では、メダカが泳ぎ、めすがたまごを水草につけるまでを見られます。<b>③おすとめす</b>は、せびれとしりびれの形のちがいの図と、見分けクイズです。<b>④観察カード</b>には、見つけたものがスタンプのように集まります。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：③の図でおすとめすのちがいをたしかめてから、②の水そうで「どれがおすで、どれがめすかな」と問いかけます（メダカをタップすると答えが出ます）。「たまごをうむようすを見る」で、めすが水草にたまごをつけるまでを見て、「このたまごは、このあとどうなるだろう」と予想させます。</li>
<li><b>展開</b>：実物のたまごを観察する前後に①を使います。日数を1日ずつ進めて止め、「何ができたか」「前の日と何が変わったか」をノートにかかせます。心ぞうや血管をタップすると名前が出るので、実物の観察で見るところがはっきりします。観察できなかった日や、ふ化のしゅん間の確認にも使えます。</li>
<li><b>まとめ・発展</b>：水温を20℃と28℃にして、かえるまでの日数をくらべます。かえったあと、はらのふくろが小さくなるようすを見て、「たまごの中の養分」と「はらのふくろ」のつながりを話し合います。画面のアドレスの最後に <code>#suisou</code>・<code>#osumesu</code>・<code>#card</code> を付けると、その画面から始まります。</li>
</ul>
<p>児童への問いの例：</p>
<ol>
<li>たまごの中で、はじめにできるのは何でしょう。目・心ぞう・体のもとを、できる順にならべてみよう。</li>
<li>たまごの中の子メダカは、えさを食べていないのに、なぜ育つことができるのでしょう。</li>
<li>水温が高いときと低いときでは、かえるまでの日数はどうちがうでしょう。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>ことばの意味</h3>
<ul>
<li><b>受精</b>とは、めすがうんだたまご（卵）と、おすが出した精子が結びつくことです。受精したたまごを<b>受精卵</b>といいます。</li>
<li><b>ふ化</b>とは、たまごの中で育った子どもが、たまごのまくをやぶって出てくることです。</li>
<li><b>付着毛</b>（ふちゃくもう）とは、メダカのたまごのまくについている長い毛で、水草などにからみつきます（付着糸ともいいます）。まくの表面には、短い毛もたくさん生えています。</li>
</ul>
<h3>たまごの中の変化（早見表）</h3>
<p>メダカのたまごは、直径が1mmと少しの丸い形で、中がすきとおって見えます。受精したばかりのたまごには、養分になる油のつぶがたくさん散らばっています。</p>
''' + T([["受精したばかり", "0日", "油のつぶが、たくさん散らばっている。"],
          ["ふくらみができる", "数時間", "たまごの一方に、ふくらんだ部分ができる。ここが分かれてふえ、体になっていく。油のつぶは集まって、数が少なくなっていく。"],
          ["体のもとができる", d25("body"), "細長い、体のもとになるものが見えてくる。"],
          ["目ができてくる", d25("eye"), "頭の両がわに、とうめいな目のもとができる。"],
          ["心ぞうが動き始める", d25("heart"), "心ぞうがドクドクと動き始める。"],
          ["血液が流れ始める", d25("blood"), "体と、養分のふくろの上の血管を、血液が流れるのが見える。"],
          ["目が黒くなってくる", d25("black"), "目が黒くなり、はっきり見えるようになる。"],
          ["体がときどき動く", "後半", "体が長くなって、たまごの中で丸まり、ときどきくるりと動く。養分のふくろは小さくなっていく。"],
          ["ふ化", "約%d日" % round(D25), "たまごのまくをやぶって、子メダカが出てくる。"],
          ["かえったあと", "ふ化して2〜3日", "はらのふくろの養分を使って育ち、えさを食べない。ふくろが小さくなると、えさを食べ始める。"]],
         ["ようす", "受精してからの時間（水温25℃の目安）", "見えるもの"]) + N(
    "この表の時間は、<b>水温26℃での研究</b>（Iwamatsu 2004：体のもと 約1日、心ぞうが動き始める 1日20時間、血液が流れ始める 2日2時間、目が黒くなり始める 2日16時間、ふ化 9日）の時間の割合を、下の「水温とかえるまでの日数」の式に当てはめた<b>目安</b>です。"
    "心ぞうや血液の流れは、動き始めたばかりのころは小さくて見つけにくいので、教科書の写真や、じっさいの観察では、これより1〜2日おそく見つかることがあります。たまごによるちがいもあります。"
    "「体がときどき動く」時期は、資料ではっきりした日数をたしかめられなかったため、後半（全体の半分をすぎたころ）から少しずつ回数がふえるようにしています。") + '''
<h3>水温とかえるまでの日数</h3>
<p>かえるまでの日数は、水温で変わります。水温が高いほど早く、低いほど日数がかかります。メダカのたまごをいろいろな水温で育てた実験（山本 1937）の結果は、次のとおりです。</p>
''' + T([["30.0℃", "8.1日", "47.6%"], ["25.6℃", "10.2日", "88.9%"], ["21.8℃", "14.5日", "87.0%"], ["18.2℃", "20.4日", "84.2%"],
          ["14.2℃", "40.5日", "28.6%（かえっても、まもなく死んだ）"], ["10.9℃", "かえらなかった", "0%"]],
         ["水温（平均）", "かえるまでの日数（平均）", "かえった割合（ふ化率）"]) + '''
<p>この実験では、たまごが正常に育つ水温は<b>18〜30℃</b>で、その中では、かえるまでの日数 T（日）と水温 θ（℃）の関係が <b>log<sub>10</sub>T ＝ 1.923 − 0.0347 × θ</b> という式に合うとされています（水温が10℃高いと、かかる日数が約2.2分の1になります）。このシミュレーターは、この式で日数を計算しています。</p>
''' + T(_temp_rows(), ["水温", "かえるまでの日数（このシミュレーター）", "山本（1937）の実験から"]) + N(
    "18℃より低い水温は式が合わないため、14.2℃・40.5日の実験結果との間をなめらかにつないだ目安です。じっさいの水そうでは、水温が1日の中で変わるので、日数は前後します。教育センターの資料でも「おおよそ10日から2週間」と、はばのある書き方になっています。"
    "なお、飼育の本やウェブサイトで「水温×日数＝およそ250」という目安が紹介されることがありますが、教科書や公的な資料では出どころをたしかめられなかったため、このシミュレーターでは使っていません（上の式で計算すると、水温×日数は 20℃で約339、25℃で約284、28℃で約250 と、水温によって変わります）。") + '''
<h3>おすとめすの見分け方</h3>
''' + T([["せびれ", "切れこみがある", "切れこみがない（丸みがある）"],
          ["しりびれ", "大きく、平行四辺形に近い", "おすより小さく、後ろが短い"],
          ["はら", "—", "ふくれている（たまごをもっているとき）"]],
         ["見るところ", "おす", "めす"]) + '''
<p>たまごをうむとき、おすは、せびれとしりびれでめすの体をかかえるようにします。めすは、うんだたまごをしばらくはらにつけて泳ぎ、やがて水草などにつけます。たまごは、付着毛で水草にからみつきます。</p>
<h3>メダカを飼って、たまごを観察するとき</h3>
<ul>
<li>たまごをうませるには、水温を25℃くらいにし、明るい時間を長くします（教育センターの資料の例：水温およそ25〜28℃・日照時間13〜14時間以上／水温25℃程度・照明を1日12時間）。</li>
<li>親のメダカがたまごを食べてしまうことがあるので、たまごは水草ごと別の入れ物に移します。白くにごったたまごは、受精していないたまごです。カビが生えやすいので取りのぞきます。</li>
<li>かいぼうけんび鏡は、日光が直接当たらない、明るいところに置いて使います。</li>
<li>生き物や水にさわったあとは、石けんで手をあらいましょう。飼っているメダカを、川や池に放してはいけません。</li>
</ul>
<h3>このシミュレーションで単純にしていること</h3>
<ul>
<li>たまごの中の絵は、写真ではなく、形をわかりやすくした<b>模式図</b>です。じっさいの体は、丸い養分のふくろの表面にそって立体的に巻きついています。目・心ぞう・血管の位置や大きさ、血管の本数、油のつぶの数は、見やすいように単純にしています。</li>
<li>水温を変えたとき、どの変化も同じ割合で早く（おそく）なるものとしています。心ぞうの動く速さは、水温が高いほど速くしていますが、これも目安です。</li>
<li>ふ化のとき、体のどこから先に出るかは、たまごによってちがいます。図は一つの例です。</li>
<li>たまごの中の体は上から見た形（目が2つ見える）、かえったあとの子メダカは横から見た形（目が1つ見える）でかいています。ふ化のあとは、子メダカの全体が入るように小さくうつしているので、ものさし（mm）は出ません。</li>
<li>養分のバーは、養分がへっていくようすを表した目安で、量をはかった数値ではありません。</li>
<li>水そうのメダカは、じっさいより大きくかいています。たまごをうむようすは、短い時間にまとめています。水そうの水温を変えると泳ぐ速さが少し変わりますが、これは目安です。水温が低いときにたまごをうまなくなるようすまでは再現していません（たまごをよくうむ水温の例は、上の「メダカを飼って、たまごを観察するとき」を見てください）。</li>
</ul>
<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「小学校学習指導要領（平成29年告示）解説 理科編」第5学年 B（2）動物の誕生（pp.70〜71）（''' + A(MEXT_SHO, "文部科学省 小学校学習指導要領解説のページ") + '''）</li>
<li>山本孝治（1937）「メダカ及金魚卵の孵化日數と水温との關係」日本水産学会誌 6巻2号 pp.105-109（''' + A(YAMAMOTO, "J-STAGE") + '''）</li>
<li>Iwamatsu, T.（2004）"Stages of normal development in the medaka <i>Oryzias latipes</i>" Mechanisms of Development 121, pp.605-618（''' + A(IWAMATSU, "doi:10.1016/j.mod.2004.03.012") + '''）</li>
<li>岩手県立総合教育センター 小学校理科 観察・実験の手引き 5年「メダカのめすとおすをかって，たまごをうませよう」（''' + A(IWATE, "PDF") + '''）</li>
<li>宮城県総合教育センター 理科教育研究グループ「メダカの飼い方，ふやし方」（''' + A(MIYAGI, "PDF") + '''）</li>
<li>千葉県教育委員会 第5学年 生命のつながり「メダカのたんじょう」学習シート（''' + A(CHIBA, "PDF") + '''）</li>
<li>小学校理科（5年）の教科書の「メダカのたんじょう」「魚のたんじょう」の単元</li>
</ul>
'''

FAQS = [
    ("メダカのたまごは、受精してから何日くらいでかえりますか？", "水温で変わります。水温25℃くらいで約11日、20℃で約17日、28℃で約9日が目安です（山本 1937 の実験の式による）。水温が高いほど早く、低いほど日数がかかります。じっさいの水そうでは水温が変わるので、おおよそ10日から2週間と考えておくとよいでしょう。"),
    ("メダカのおすとめすは、どこで見分けますか？", "せびれとしりびれの形で見分けます。おすは、せびれに切れこみがあり、しりびれが大きくて平行四辺形に近い形です。めすは、せびれに切れこみがなく、しりびれの後ろが短くなっています。たまごをもっているめすは、はらがふくれています。"),
    ("たまごの中の子メダカは、何を養分にして育ちますか？", "たまごの中にふくまれている養分を使って育ちます。育つにつれて、養分のふくろは小さくなっていきます。かえったばかりの子メダカは、はらにふくろがあり、2〜3日はその中の養分を使って育つので、えさを食べません。"),
    ("たまごの中の変化は、どんな順に見られますか？", "受精して数時間でふくらんだ部分ができ、1〜2日で体のもとと目のもとが見えてきます。そのあと心ぞうが動き始め、血液が流れるのが見えるようになり、目が黒くなります。後半になると体がときどき動くようになり、やがてまくをやぶって出てきます（水温25℃で約11日）。"),
    ("メダカのたまごについている毛は、何のためにありますか？", "長い毛（付着毛）は、水草などにからみついて、たまごが流されないようにするはたらきがあります。めすは、うんだたまごをしばらくはらにつけて泳いだあと、水草にこすりつけるようにして、たまごをつけます。"),
    ("水温が低いと、たまごはかえらないのですか？", "メダカのたまごが正常に育つ水温は18〜30℃とされています（山本 1937）。この実験では、約14℃ではかえるまでに約40日かかり、かえった子メダカもまもなく死んでしまいました。約11℃では、かえりませんでした。"),
]

SIMS.append(dict(
    slug="medaka-tanjou", cat="rika", emoji="🐟", score=82,
    title="メダカのたんじょうシミュレーター（たまごの中の変化・水温と日数・おすとめすの見分け方）",
    title_tag="メダカのたんじょうシミュレーター｜たまごの中の変化（体・目・心ぞう・血液の流れ・ふ化）と水温・日数、おすとめすの見分け方（小5理科）",
    meta_desc="メダカのたまごを、かいぼうけんび鏡で見たような画面で観察できるシミュレーター。受精してからの日数を進めると、ふくらみ→体のもと→目→心ぞうの動き→血液の流れ→ふ化、はらのふくろが小さくなるまでが続けて見られます。水温でかえるまでの日数が変わる。おすとめすの見分けクイズ、観察カードつき。小学5年「動物の誕生」向け。",
    og_title="メダカのたんじょうシミュレーター｜たまごの中で体・目・心ぞうができ、ふ化するまで",
    og_desc="メダカのたまごの中を日ごとに観察。ふくらみ→体のもと→目→心ぞうがドクドク→血液が流れる→くるりと動く→ふ化。水温でかえるまでの日数が変わる。おすとめすの見分けクイズと観察カードつき。",
    card_desc="たまごの中で体・目・心ぞうができ、血液が流れ、ふ化するまでを日ごとに観察。水温と日数、おすめすクイズも。",
    lead="メダカのたまごを、かいぼうけんび鏡で見たような丸い画面で観察できます。日数を進めると、体・目・心ぞうができて血液が流れ、子メダカがかえります。水温を変えると、かえるまでの日数が変わります。",
    model="小5 動物の誕生（魚の誕生）",
    level="小学5年",
    unit="小学校 第5学年 B（2）動物の誕生 ア（ア）魚には雌雄があり，生まれた卵は日がたつにつれて中の様子が変化してかえること",
    canvas=STAGE,
    controls=slider("dy", "受精してからの日数", 0, 15.7, 4.6, 0.1) + slider("wt", "水温", 15, 30, 25, 1, "{v}℃")
             + select("spd", "進む速さ", [("1", "ふつう"), ("0.4", "ゆっくり"), ("3", "はやい")]),
    buttons=btn("b1", "▶ 日数を自動で進める", True) + btn("b2", "⏮ 受精したばかりにもどす") + btn("b3", "🐣 かえるころを見る"),
    stats=stats([("sT", "かえるまでの日数（目安）", True), ("sD", "受精してからの日数", False), ("sS", "いまのようす", False),
                 ("sN", "たまごの中の養分", False), ("sC", "観察カード", False), ("sQ", "見分けクイズ", False)]),
    legend="①の丸い画面は、たまごをかいぼうけんび鏡で見たようすの模式図です（黄色＝養分のふくろと油のつぶ、赤＝心ぞうと血液）。日数は水温25℃で約11日でかえる場合などの目安で、じっさいのたまごでは前後します。点線の丸は、まだタップしていない観察ポイントです。",
    article=ARTICLE, faqs=FAQS,
    rel=[("konchu-sodachi", "🦋", "こん虫の育ち方と体のつくりシミュレーター"), ("hatsuga-jouken", "🫘", "種子の発芽と成長の条件シミュレーター"),
         ("kisetsu-seibutsu", "🌸", "季節と生き物シミュレーター"), ("hito-karada", "🫀", "人の体のつくりと働き"),
         ("saibou-bunretsu", "🧫", "細胞分裂シミュレーター")],
    js=JS))
