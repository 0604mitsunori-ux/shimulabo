# -*- coding: utf-8 -*-
"""理科の授業向けシミュ（2026-12-04）電力・熱量・電力量
   denryoku-netsuryou … 中2「電流とその利用」（第1分野（3）ア（ア）電流 ㋒電気とそのエネルギー）
   ①実験：6V−6W・6V−9W・6V−18W の電熱線で水をあたため、1分ごとの水温を記録（時間と上昇温度／電力と上昇温度のグラフ）
   ②熱量の計算：電流→電力→発熱量→水が得た熱量→上昇温度を、式と数字で順に表示（発熱量と水が得た熱量の比べ）
   ③電圧と電力：抵抗は一定として、電圧を変えたときの電流・電力（グラフを指でなぞれる）
   ④電気器具と電力量：消費電力×時間を J・Wh・kWh で表示
   計算：水が得た熱量＝（1−逃げる割合）×電力×時間、上昇温度＝水が得た熱量÷（4.2×水の質量）。
         逃げる割合の既定値 25.4% は、大阪府の確認プリントの測定例（1746 J のうち 444 J が水の温度上昇に使われなかった）から。
   下の Python の式は JS と同じ（記事の表・照合用）。"""
from common import slider, select, btn, stats, T, N, P

SIMS = []
def sim(**kw): SIMS.append(kw)

MEXT_CHU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm"
URL_ASUENE_JIKKEN = "https://energy-kyoiku.meti.go.jp/assets/57/m_asuene_p22-23.pdf"
URL_ASUENE_KIGU = "https://energy-kyoiku.meti.go.jp/assets/58/m_asuene_p60_2.pdf"
URL_OSAKA = "https://www.pref.osaka.lg.jp/documents/25642/rika_2nen_10_1kaku2.pdf"
URL_SHOENE = "https://www.enecho.meti.go.jp/category/saving_and_new/saving/general/howto/lighting/"
URL_TEPCO = "https://www.tepco.co.jp/ep/private/ampere2/ampere03.html"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)
def F(t): return '<span style="white-space:nowrap">%s</span>' % t   # 表の中で1文字ずつ折り返さない

# ---------- 計算（JS と同じ式・同じ定数） ----------
CW = 4.2            # 水1 gの温度を1℃上げるのに必要な熱量〔J〕（教科書の値）
T0 = 20.0           # はじめの水温（室温と同じとする）
# 大阪府「中学2年理科・第1分野 確認プリント 10 電流②」の測定例：6.0 V・0.97 A・水100 g・5分で 21.4→24.5℃
OSAKA = dict(V=6.0, I=0.97, m=100, T=[21.4, 22.0, 22.7, 23.3, 23.9, 24.5])
_Q = OSAKA["V"] * OSAKA["I"] * 300                                   # 1746 J
_GOT = CW * OSAKA["m"] * round(OSAKA["T"][5] - OSAKA["T"][0], 1)     # 1302 J
LOSS0 = round((1 - _GOT / _Q) * 100, 1)                              # 25.4 %
HEATERS = [("6V−6W", 6.0), ("6V−9W", 4.0), ("6V−18W", 2.0)]          # 名前, 抵抗〔Ω〕（6 Vで表示の電力になる）
def rise(p, t, m=100, loss=0.0): return (1 - loss / 100) * p * t / (CW * m)

# 電気器具の消費電力（出どころ：a＝資源エネルギー庁の授業展開例のワークシート、b＝省エネポータルサイト、c＝東京電力EPのアンペアの目安×100 V）
APP = [("led", "電球形LEDランプ", "LED電球", 7.5, "b"), ("haku", "白熱電球", "白熱電球", 54, "b"),
       ("tv", "液晶テレビ（55インチ）", "液晶テレビ", 220, "a"), ("sen", "洗濯機（容量10 kg・洗濯時）", "洗濯機（洗濯時）", 385, "a"),
       ("acc", "エアコン（8〜10畳用・冷房）", "エアコン（冷房）", 515, "a"), ("ach", "エアコン（8〜10畳用・暖房）", "エアコン（暖房）", 690, "a"),
       ("sou", "掃除機（強）", "掃除機（強）", 1000, "c"), ("dry", "ヘアドライヤー", "ヘアドライヤー", 1200, "a"),
       ("sui", "IHジャー炊飯器（5.5合・炊飯時）", "炊飯器（炊飯時）", 1300, "c"), ("iron", "スチームアイロン", "スチームアイロン", 1400, "a"),
       ("renji", "電子レンジ（30 Lクラス）", "電子レンジ", 1500, "c")]
SRC = dict(a="①", b="②", c="③")
def _n(v, d=0): return (("{:,.%df}" if v >= 10000 else "{:.%df}") % d).format(v)
def _g(v): return ("%g" % v)

TBL_RISE = T([[F(nm), F("%g Ω" % r), F("%.1f A" % (6 / r)), F("%g W" % (36 / r)), F("%s J" % _n(36 / r * 300)),
               F("%.2f ℃" % rise(36 / r, 300)), F("%.2f ℃" % rise(36 / r, 300, 100, LOSS0))] for nm, r in HEATERS],
             [F("電熱線"), F("抵抗"), F("6 Vでの電流"), F("電力"), F("5分間の発熱量"), F("上昇温度") + "<br>" + F("（熱が逃げない）"), F("上昇温度") + "<br>" + F("（%.1f%%が逃げる）" % LOSS0)])
TBL_MIN = T([[F("%d分" % m)] + [F("%.1f ℃" % rise(36 / r, m * 60, 100, LOSS0)) for _, r in HEATERS] + [F("%.1f ℃" % rise(36 / r, m * 60)) for _, r in HEATERS] for m in range(6)],
            [F("時間")] + [F(nm) + "<br>" + F("（%.1f%%が逃げる）" % LOSS0) for nm, _ in HEATERS] + [F(nm) + "<br>" + F("（逃げない）") for nm, _ in HEATERS])
_PO = OSAKA["V"] * OSAKA["I"]
TBL_OSAKA = T([[F("%d分" % m), F("%.1f ℃" % OSAKA["T"][m]), F("%.1f ℃" % (OSAKA["T"][0] + rise(_PO, m * 60, 100, LOSS0))), F("%.1f ℃" % (OSAKA["T"][0] + rise(_PO, m * 60)))] for m in range(6)],
              [F("時間"), F("プリントの測定例"), F("このシミュの式") + "<br>" + F("（%.1f%%が逃げる）" % LOSS0), F("熱が逃げない") + "<br>" + F("とした場合")])
TBL_VOLT = T([[F("%g V" % v), F("%.2f A" % (v / 6)), F("%s W" % _g(round(v * v / 6, 2))), F("%s倍" % _g(round(v / 6, 2))), F("%s倍" % _g(round((v / 6) ** 2, 2)))] for v in (2, 3, 4, 6, 9, 12)],
             [F("加える電圧"), F("電流"), F("電力"), F("電圧・電流は") + "<br>" + F("6 Vのときの"), F("電力は") + "<br>" + F("6 Vのときの")])
TBL_KIGU = T([[F(nm), F("%s W" % _g(w)), F("%s A" % _g(round(w / 100, 3))), F("%s Wh" % _g(round(w * 600 / 3600, 2))), F("%s J" % _n(w * 600)), SRC[s]] for _, nm, _, w, s in APP],
             [F("電気器具"), F("消費電力"), F("100 Vでの電流"), F("10分間の電力量"), F("ジュールで表すと"), F("出どころ")])

STAGE = r'''
<style>
.dn-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.dn-tabs button{flex:1 1 auto;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 12px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink-2);cursor:pointer;min-height:40px;}
.dn-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
/* iPad縦の最初の画面に操作部まで入るように、このページだけ間をつめる */
.panel>div:first-child{gap:9px!important;}
.panel .lab-badge{margin-bottom:0;}
.panel .lab-btns{margin-top:0;}
.panel .lab-ctl .field{margin-bottom:0;}
</style>
<div class="dn-tabs" role="tablist">
  <button type="button" data-m="jikken" class="on">① 実験（水の温度）</button>
  <button type="button" data-m="netsuryou">② 熱量の計算</button>
  <button type="button" data-m="denatsu">③ 電圧と電力</button>
  <button type="button" data-m="kigu">④ 電気器具と電力量</button>
</div>
<canvas id="cv" class="lab light" width="640" height="520" aria-label="電力と熱量のシミュレーション（電熱線で水をあたためる実験、熱量の計算、電圧と電力のグラフ、電気器具の電力量）"></canvas>
'''

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); const W=cv.width,H=cv.height; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
  const TAU=Math.PI*2, INK='#0f172a', SUB='#475569', LINE='#cbd5e1', CQ='#ea580c', CWT='#2563eb', CF='#7c3aed';
  function tx(s,x,y,size,col,align,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.fillStyle=col; ctx.textAlign=align||'left'; ctx.fillText(s,x,y); ctx.textAlign='left'; }
  function tw(s,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(s).width; }
  function fit(s,size,bold,maxw){ let z=size; while(z>8.5&&tw(s,z,bold)>maxw) z-=0.5; return z; }
  function rr(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function tag(s,x,y,size,col,bg,align){ const w=tw(s,size,true); let x0=align==='right'?x-w:align==='center'?x-w/2:x; x0=clamp(x0,10,W-w-10); ctx.fillStyle=bg||'rgba(255,255,255,.94)'; rr(x0-5,y-size-2,w+10,size+8,6); ctx.fill(); tx(s,x0,y,size,col,'left',true); }
  function ln(x1,y1,x2,y2){ ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2,y2); ctx.stroke(); }
  function dot(x,y,r,col,st){ ctx.fillStyle=col; ctx.beginPath(); ctx.arc(x,y,r,0,TAU); ctx.fill(); if(st){ ctx.strokeStyle=st; ctx.lineWidth=1.5; ctx.stroke(); } }
  function panel(x,y,w,h){ ctx.fillStyle='#fff'; ctx.strokeStyle=LINE; ctx.lineWidth=1.2; rr(x,y,w,h,10); ctx.fill(); ctx.stroke(); }
  function badge(n,x,y,col){ dot(x,y,11,col); tx(String(n),x,y+4.5,13,'#fff','center',true); }
  const lerp=(a,b,p)=>a+(b-a)*p;
  // ---- 定数（記事の表と同じ）----
  const CW=4.2, T0=20, LOSS0=@LOSS0@, DUR=300;
  const HT={ w6:{nm:'6V−6W',sh:'6W',R:6,col:'#059669'}, w9:{nm:'6V−9W',sh:'9W',R:4,col:'#2563eb'}, w18:{nm:'6V−18W',sh:'18W',R:2,col:'#dc2626'} }, HK=['w6','w9','w18'];
  const APP=@APP@;
  const TM=[60,120,180,300,600,900,1200,1800,2700,3600,5400,7200,10800,14400,18000,21600,28800,36000,43200,86400];
  // ---- 状態 ----
  let mode='jikken', V=6, mass=100, loss=LOSS0, ht='w6', rs=5, tsec=300, speed=20, tNow=0, lastT=0, lastStat=0, drag=false;
  const E={t:0,on:false,done:false,gv:'time'}, A2={auto:false,f:0}, A3={auto:false,f:0}, K={sel:Math.max(0,APP.findIndex(a=>a.id==='dry')),tm:4};
  // ---- 表示のしかた ----
  function trim(s){ return s.indexOf('.')>=0?s.replace(/0+$/,'').replace(/\.$/,''):s; }
  const fV=v=>v.toFixed(1), fA=v=>v.toFixed(2), fT=v=>v.toFixed(1), fR=v=>trim(v.toFixed(1)), fL=v=>trim(v.toFixed(1)), fJ=v=>{ const r=Math.round(v); return r<10000?String(r):num(r); };
  function fP(v){ const s=v.toFixed(2); return s.slice(-1)==='0'?s.slice(0,-1):s; }
  function fS(v){ return v>=10000?num(v):v>=1000?String(Math.round(v)):trim(v.toPrecision(4)); }
  function fmtMS(s){ s=Math.round(s); return Math.floor(s/60)+'分'+String(s%60).padStart(2,'0')+'秒'; }
  function fmtDur(s){ s=Math.round(s); if(s<60) return s+'秒'; if(s<3600) return Math.floor(s/60)+'分'+(s%60?(s%60)+'秒':''); const mi=Math.round(s/60), h=Math.floor(mi/60), m=mi%60; return (h>=1000?num(h):h)+'時間'+(m?m+'分':''); }
  function nice(v,n){ const st=[0.1,0.2,0.5,1,2,5,10,20,50,100,200,500]; for(let i=0;i<st.length;i++){ if(v/st[i]<=n+1e-9) return {max:Math.max(st[i],Math.ceil(v/st[i]-1e-9)*st[i]),step:st[i]}; } return {max:v,step:v/n}; }
  // ---- 計算 ----
  const curR=()=>ht==='free'?rs:HT[ht].R, curCol=()=>ht==='free'?CF:HT[ht].col, curNm=()=>ht==='free'?'抵抗 '+fR(rs)+' Ω の電熱線':HT[ht].nm+' の電熱線（抵抗 '+HT[ht].R+' Ω）';
  const keep=()=>1-loss/100;
  function riseOf(P,t){ return keep()*P*t/(CW*mass); }                      // 上昇温度（沸騰を考えない）
  function ex(k,t){ const R=HT[k].R, I=V/R, P=V*I, Tn=Math.min(100,T0+riseOf(P,t)); return {R:R,I:I,P:P,T:Tn,rise:Tn-T0,boil:Tn>=100}; }
  function calc(){ const R=curR(), I=V/R, P=V*I, Q=P*tsec, got=Q*keep(), rise=got/(CW*mass); return {R:R,I:I,P:P,Q:Q,got:got,lost:Q-got,rise:rise,Tend:T0+rise,boil:T0+rise>100}; }
  function kigu(){ const a=APP[K.sel], t=TM[K.tm], J=a.w*t; return {a:a,t:t,J:J,Wh:J/3600,kWh:J/3.6e6,amp:a.w/100}; }
  // ---- 部品 ----
  function info(l1,l2,r1,r2,c2){ panel(8,6,W-16,44); const mw=W-36-(r1?112:0); tx(l1,18,25,fit(l1,14,true,mw),INK,'left',true); tx(l2,18,42,fit(l2,11.5,!!c2,mw),c2||SUB,'left',!!c2);
    if(r1){ tx(r2,W-18,21,9.5,SUB,'right',false); tx(r1,W-18,43,19,INK,'right',true); } }
  function axes(g,xm,xs,ym,ys){ ctx.lineWidth=1; const dy=ys<1;
    for(let v=0;v<=ym+1e-9;v+=ys){ const y=g.y1-(g.y1-g.y0)*v/ym; ctx.strokeStyle='#e2e8f0'; ln(g.x0,y,g.x1,y); tx(dy?v.toFixed(1):String(Math.round(v)),g.x0-5,y+3.5,10,SUB,'right',false); }
    for(let v=0;v<=xm+1e-9;v+=xs){ const x=g.x0+(g.x1-g.x0)*v/xm; ctx.strokeStyle='#94a3b8'; ln(x,g.y1,x,g.y1+4); tx(String(Math.round(v*10)/10),x,g.y1+15,10,SUB,'center',false); }
    ctx.strokeStyle='#475569'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(g.x0,g.y0-4); ctx.lineTo(g.x0,g.y1); ctx.lineTo(g.x1,g.y1); ctx.stroke(); }
  // 発泡ポリスチレンのコップ・水・電熱線・温度計・ガラス棒
  function drawCup(cx,top,sc,P,temp,on,ph){ ctx.save(); ctx.translate(cx,top); ctx.scale(sc,sc);
    const h=118, a=46, b=36, wl=h-(28+70*clamp(mass,50,300)/300), wr=clamp((temp-T0)/60,0,1), hot=on?clamp(P/20,0.25,1):0;
    const inn=()=>{ ctx.beginPath(); ctx.moveTo(-a,0); ctx.lineTo(a,0); ctx.lineTo(b,h); ctx.lineTo(-b,h); ctx.closePath(); };
    ctx.fillStyle='#fff'; ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1.6; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(-a-7,-2); ctx.lineTo(a+7,-2); ctx.lineTo(b+6,h+6); ctx.lineTo(-b-6,h+6); ctx.closePath(); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#f1f5f9'; inn(); ctx.fill();
    ctx.save(); inn(); ctx.clip();
    ctx.fillStyle='rgb('+Math.round(lerp(191,254,wr))+','+Math.round(lerp(225,205,wr))+','+Math.round(lerp(254,211,wr))+')'; ctx.fillRect(-a,wl,a*2,h-wl);
    if(on){ ctx.strokeStyle='rgba(234,88,12,'+(0.3+0.4*hot).toFixed(2)+')'; ctx.lineWidth=1.3; for(let j=0;j<3;j++){ const u=((tNow*0.7+j/3+ph*0.13)%1), yy=lerp(h-34,wl+2,u), xx=(j-1)*8; ctx.globalAlpha=1-u; ctx.beginPath(); for(let q=0;q<=7;q++) ctx.lineTo(xx+2.6*Math.sin(q*1.2+tNow*4+j),yy+q*1.6); ctx.stroke(); } ctx.globalAlpha=1; }
    ctx.restore();
    const wa=a-(a-b)*wl/h; ctx.strokeStyle='rgba(30,64,175,.5)'; ctx.lineWidth=1.2; ln(-wa+1,wl,wa-1,wl);
    ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1; inn(); ctx.stroke();
    const sw=on?5*Math.sin(tNow*4.2+ph):0; ctx.lineCap='round'; ctx.strokeStyle='rgba(148,163,184,.95)'; ctx.lineWidth=3.2; ln(-35+sw*1.6,-30,-25+sw,h-9); ctx.strokeStyle='rgba(255,255,255,.85)'; ctx.lineWidth=1; ln(-35.6+sw*1.6,-30,-25.6+sw,h-9); ctx.lineCap='butt';
    ctx.fillStyle='#475569'; rr(-16,-28,32,9,2); ctx.fill(); ctx.strokeStyle='#475569'; ctx.lineWidth=2.2; ln(-10,-19,-10,h-14); ln(10,-19,10,h-14);
    const cc=on?'rgb('+Math.round(lerp(194,239,hot))+','+Math.round(lerp(120,68,hot))+','+Math.round(lerp(60,40,hot))+')':'#64748b';
    if(on){ ctx.shadowColor='rgba(249,115,22,.95)'; ctx.shadowBlur=(4+9*hot)*dpr; }
    ctx.strokeStyle=cc; ctx.lineWidth=2.6; ctx.lineJoin='round'; ctx.beginPath(); for(let q=0;q<=40;q++){ const xx=-10+q*0.5, yy=h-14+4.5*Math.sin(q/40*TAU*4); if(q) ctx.lineTo(xx,yy); else ctx.moveTo(xx,yy); } ctx.stroke(); ctx.shadowBlur=0;
    ctx.fillStyle='#fff'; ctx.strokeStyle='#64748b'; ctx.lineWidth=1.2; rr(23,-32,6,h+8,3); ctx.fill(); ctx.stroke();
    ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1; for(let q=0;q<=5;q++){ const yy=lerp(h-30,-28,q/5); ln(29,yy,32.5,yy); }
    ctx.strokeStyle='#dc2626'; ctx.lineWidth=2.4; ln(26,h-24,26,lerp(h-30,-28,clamp(temp/100,0,1))); dot(26,h-22,4.8,'#dc2626','#7f1d1d');
    ctx.restore(); }
  // ---- ① 実験 ----
  const PY=258, PH=254;
  function drawJikken(){ const st=E.t, live=E.on||st>0;
    let msg='▶「電流を流す」か図をタップ → 5分間、1分ごとに水温を記録します', mc=null;
    if(E.on) msg='電流を流しています。ガラス棒でかき混ぜながら、1分ごとに水温を記録します';
    else if(E.done) msg='5分たちました。上昇温度は、時間にも電力にも比例しています';
    else if(st>0) msg='一時停止中（図をタップすると続きから）';
    if(V>6&&!E.on){ msg='定格（6 V）より高い電圧です。実際の実験では加えません（計算の確かめ用）'; mc='#b45309'; }
    info('電熱線に '+fV(V)+' V を加える ／ 水 '+mass+' g ／ まわりへ逃げる熱 '+fL(loss)+'%',msg,fmtMS(st),'電流を流した時間',mc);
    HK.forEach((k,i)=>{ const h=HT[k], x0=8+i*208, d=ex(k,st), cx=x0+62, rx=x0+124, gc=live?INK:'#94a3b8';
      ctx.fillStyle=h.col; rr(x0+8,56,76,21,10.5); ctx.fill(); tx(h.nm,x0+46,71.5,12.5,'#fff','center',true); tx('抵抗 '+h.R+' Ω',x0+124,71.5,11.5,SUB,'left',true);
      drawCup(cx,114,1,d.P,d.T,E.on,i*2.1);
      tx('電流',rx,104,10.5,SUB,'left',false); tx(fA(d.I)+' A',rx,121,14.5,gc,'left',true);
      tx('電力',rx,141,10.5,SUB,'left',false); tx(fP(d.P)+' W',rx,158,14.5,gc,'left',true);
      tx('水温',rx,180,10.5,SUB,'left',false); tx(fT(d.T)+'℃',rx,202,fit(fT(d.T)+'℃',18.5,true,80),h.col,'left',true);
      tx('上昇 '+fT(d.rise)+'℃',rx,222,fit('上昇 '+fT(d.rise)+'℃',12,true,80),INK,'left',true);
      if(d.boil) tx('沸騰（100℃）',rx,239,10.5,'#b91c1c','left',true); });
    tx('どのコップも、左から ガラス棒・電熱線・温度計。コップは発泡ポリスチレン（熱を伝えにくい）',W/2,252,10,SUB,'center',false);
    if(E.gv==='power') graphP(); else graphT();
    tableT(); }
  function yTop(){ let m=0; HK.forEach(k=>{ m=Math.max(m,riseOf(V*V/HT[k].R,DUR)); }); return nice(Math.min(80,Math.max(0.2,m)),6); }
  function graphT(){ const x0=8, w=364, g={x0:x0+42,x1:x0+w-36,y0:PY+48,y1:PY+PH-38}, nm=yTop(), X=m=>g.x0+(g.x1-g.x0)*m/5, Y=r=>g.y1-(g.y1-g.y0)*Math.min(r,nm.max)/nm.max;
    panel(x0,PY,w,PH); tx('電流を流した時間と、水の上昇温度',x0+10,PY+20,12.5,INK,'left',true);
    tx('上昇温度（℃）',x0+8,PY+37,9.5,SUB,'left',false); tx('電流を流した時間（分）',(g.x0+g.x1)/2,PY+PH-8,10.5,SUB,'center',false);
    axes(g,5,1,nm.max,nm.step);
    if(E.t<=0){ tag('▶「電流を流す」でグラフがのびます',(g.x0+g.x1)/2,(g.y0+g.y1)/2,12,'#0e7490',null,'center'); return; }
    const lab=[];
    HK.forEach(k=>{ const h=HT[k], d=ex(k,E.t); ctx.strokeStyle=h.col; ctx.lineWidth=2.4; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(X(0),Y(0));
      for(let s=5;s<E.t;s+=5) ctx.lineTo(X(s/60),Y(ex(k,s).rise)); ctx.lineTo(X(E.t/60),Y(d.rise)); ctx.stroke();
      for(let m=0;m<=Math.floor(E.t/60+1e-6);m++) dot(X(m),Y(ex(k,m*60).rise),3.6,h.col,'#fff');
      dot(X(E.t/60),Y(d.rise),4.2,h.col,'#fff'); lab.push({s:h.sh,col:h.col,y:Y(d.rise)+4}); });
    for(let i=1;i>=0;i--) if(lab[i].y-lab[i+1].y<11.5) lab[i].y=lab[i+1].y+11.5;
    lab.forEach(l=>tx(l.s,X(E.t/60)+8,Math.min(l.y,g.y1+2),10.5,l.col,'left',true)); }
  function graphP(){ const x0=8, w=364, g={x0:x0+42,x1:x0+w-36,y0:PY+48,y1:PY+PH-38}, nm=yTop(), px=nice(V*V/2,6), X=p=>g.x0+(g.x1-g.x0)*p/px.max, Y=r=>g.y1-(g.y1-g.y0)*Math.min(r,nm.max)/nm.max;
    panel(x0,PY,w,PH); tx('電力と、水の上昇温度（'+fmtMS(E.t)+'後）',x0+10,PY+20,12.5,INK,'left',true);
    tx('上昇温度（℃）',x0+8,PY+37,9.5,SUB,'left',false); tx('電力（W）',(g.x0+g.x1)/2,PY+PH-8,10.5,SUB,'center',false);
    axes(g,px.max,px.step,nm.max,nm.step);
    if(E.t<=0){ tag('▶「電流を流す」で点が上がっていきます',(g.x0+g.x1)/2,(g.y0+g.y1)/2,12,'#0e7490',null,'center'); return; }
    const d18=ex('w18',E.t); if(!d18.boil){ ctx.strokeStyle='#64748b'; ctx.setLineDash([6,4]); ctx.lineWidth=1.4; const pe=Math.min(px.max,nm.max*d18.P/d18.rise); ln(X(0),Y(0),X(pe),Y(d18.rise*pe/d18.P)); ctx.setLineDash([]); tx('原点を通る直線 ＝ 比例',g.x1-2,g.y1-8,10,SUB,'right',true); }
    HK.forEach(k=>{ const h=HT[k], d=ex(k,E.t), x=X(d.P), y=Y(d.rise); dot(x,y,5.2,h.col,'#fff'); if(k==='w6') tx(h.sh+'（'+fP(d.P)+' W）',x+9,y+15,10.5,h.col,'left',true); else tx(h.sh+'（'+fP(d.P)+' W）',x-8,y-9,10.5,h.col,'right',true); }); }
  function tableT(){ const x0=378, w=254, cx=[x0+32,x0+96,x0+159,x0+222], y0=PY+42, nrec=Math.floor(E.t/60+1e-6);
    panel(x0,PY,w,PH); tx('1分ごとの水温の記録（℃）',x0+10,PY+20,12.5,INK,'left',true);
    tx('時間',cx[0],y0,10.5,SUB,'center',true); HK.forEach((k,i)=>tx(HT[k].nm,cx[i+1],y0,11,HT[k].col,'center',true));
    ctx.strokeStyle=LINE; ctx.lineWidth=1; ln(x0+8,y0+7,x0+w-8,y0+7);
    for(let m=0;m<=5;m++){ const y=y0+26+m*21, ok=m<=nrec; if(m===nrec&&E.t>0){ ctx.fillStyle='#fef9c3'; rr(x0+6,y-15,w-12,20,5); ctx.fill(); }
      tx(m+'分',cx[0],y,11.5,ok?INK:'#94a3b8','center',true);
      HK.forEach((k,i)=>{ if(ok) tx(fT(ex(k,m*60).T),cx[i+1],y,12.5,INK,'center',false); else tx('・',cx[i+1],y,12,'#cbd5e1','center',false); }); }
    const yb=y0+26+6*21+3; ctx.strokeStyle=LINE; ln(x0+8,yb-17,x0+w-8,yb-17);
    tx('上昇',cx[0],yb,10.5,SUB,'center',true); const rs3=HK.map(k=>ex(k,E.t)); rs3.forEach((d,i)=>tx('+'+fT(d.rise),cx[i+1],yb,12.5,HT[HK[i]].col,'center',true));
    if(E.t>0&&rs3[0].rise>0){ const l1='上昇温度の比　1 : '+trim((rs3[1].rise/rs3[0].rise).toFixed(2))+' : '+trim((rs3[2].rise/rs3[0].rise).toFixed(2)), l2='電力の比（'+fP(rs3[0].P)+' : '+fP(rs3[1].P)+' : '+fP(rs3[2].P)+'）と同じ ＝ 比例';
      tx(l1,x0+w/2,yb+23,fit(l1,12,true,w-20),INK,'center',true); tx(rs3[2].boil?'沸騰すると、それ以上は上がりません':l2,x0+w/2,yb+41,fit(l2,11,false,w-20),SUB,'center',false); }
    else { tx('上昇温度 ＝ 水温 − はじめの水温（'+fT(T0)+'℃）',x0+w/2,yb+23,fit('上昇温度 ＝ 水温 − はじめの水温（20.0℃）',11,false,w-20),SUB,'center',false); tx('はじめの水温は、室温と同じにしてあります',x0+w/2,yb+41,10.5,SUB,'center',false); } }
  // ---- ② 熱量の計算 ----
  function drawNetsu(){ const c=calc(), col=curCol();
    info('電熱線の発熱量と、水が得た熱量をくらべる',curNm()+'に '+fV(V)+' V ／ '+fmtMS(tsec)+' ／ 水 '+mass+' g ／ 逃げる熱 '+fL(loss)+'%');
    const cards=[['電流 ＝ 電圧 ÷ 抵抗',fV(V)+' V ÷ '+fR(c.R)+' Ω ＝ '+fA(c.I)+' A',ht==='free'?'抵抗は一定とします（温度による変化は考えません）':'「'+HT[ht].nm+'」は、6 V で '+HT[ht].sh+' → 抵抗 '+HT[ht].R+' Ω','#0891b2'],
      ['電力 ＝ 電圧 × 電流',fV(V)+' V × '+fA(c.I)+' A ＝ '+fP(c.P)+' W','1 V の電圧で 1 A の電流が流れるときの電力が 1 W','#0891b2'],
      ['電熱線の発熱量 ＝ 電力 × 時間（秒）',fP(c.P)+' W × '+Math.round(tsec)+' s ＝ '+fJ(c.Q)+' J',fmtMS(tsec)+' ＝ '+Math.round(tsec)+' 秒。1 W の電力を 1 秒使うと 1 J',CQ],
      [loss>0?'水が得た熱量 ＝ 発熱量 ×（100 − '+fL(loss)+'）%':'水が得た熱量 ＝ 電熱線の発熱量（すべて水へ）',loss>0?fJ(c.Q)+' J × '+trim(keep().toFixed(3))+' ＝ '+fJ(c.got)+' J':fJ(c.Q)+' J ＝ '+fJ(c.got)+' J',loss>0?'まわりへ逃げた熱は '+fJ(c.lost)+' J（発熱量の '+fL(loss)+'%）':'計算問題でよくある前提（熱はすべて水の温度上昇に使われる）',CWT],
      ['水の上昇温度 ＝ 水が得た熱量 ÷（4.2 × 水の質量）',fJ(c.got)+' J ÷（4.2 × '+mass+' g）＝ '+c.rise.toFixed(2)+' ℃',c.boil?'100℃で沸騰するので、実際にはここまで上がりません':'水 1 g の温度を 1℃上げるのに必要な熱量は 約4.2 J',CWT]];
    cards.forEach((cd,i)=>{ const y=56+i*92; panel(8,y,322,86); badge(i+1,28,y+22,cd[3]); tx(cd[0],46,y+26,fit(cd[0],11.5,true,274),SUB,'left',true);
      tx(cd[1],20,y+54,fit(cd[1],16.5,true,298),INK,'left',true); tx(cd[2],20,y+75,fit(cd[2],10.5,false,298),i===4&&c.boil?'#b91c1c':SUB,'left',false); });
    panel(338,56,294,172); drawCup(392,98,0.88,c.P,Math.min(100,c.Tend),A2.auto,0);
    tx('水温',458,84,10.5,SUB,'left',false); const s1=fT(T0)+'℃ → '+fT(Math.min(100,c.Tend))+'℃'; tx(s1,458,107,fit(s1,17,true,164),INK,'left',true);
    tx('上昇温度（式どおり）',458,135,10.5,SUB,'left',false); tx(c.rise.toFixed(2)+' ℃',458,163,24,col,'left',true);
    const s2=c.boil?'100℃で沸騰します':'温度計の読みは '+fT(c.Tend)+'℃'; tx(s2,458,186,fit(s2,11,true,164),c.boil?'#b91c1c':SUB,'left',true);
    tx('はじめの水温 '+fT(T0)+'℃（室温と同じ）',458,206,fit('はじめの水温 20.0℃（室温と同じ）',10,false,164),SUB,'left',false);
    panel(338,236,294,276); const bx=354, bw=262, k=keep();
    tx('熱量をくらべる',bx,258,12.5,INK,'left',true);
    tx('電熱線の発熱量（電力 × 時間）',bx,280,11,CQ,'left',true); ctx.fillStyle='#fb923c'; rr(bx,286,bw,26,5); ctx.fill(); tx(fJ(c.Q)+' J',bx+bw-8,304,13.5,'#fff','right',true);
    tx('水が得た熱量',bx,334,11,CWT,'left',true); if(loss>0) tx('まわりへ逃げた熱',bx+bw,334,11,SUB,'right',true);
    ctx.save(); rr(bx,340,bw,26,5); ctx.clip(); ctx.fillStyle='#e2e8f0'; ctx.fillRect(bx,340,bw,26); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1; for(let x=bx+bw*k-26;x<bx+bw+4;x+=7) ln(x,366,x+26,340); ctx.fillStyle='#60a5fa'; ctx.fillRect(bx,340,bw*k,26); ctx.restore();
    tx(fJ(c.got)+' J（'+fL(100-loss)+'%）',bx,384,12.5,CWT,'left',true); if(loss>0) tx(fJ(c.lost)+' J（'+fL(loss)+'%）',bx+bw,384,12.5,SUB,'right',true);
    ctx.strokeStyle=LINE; ctx.lineWidth=1; ln(bx,396,bx+bw,396);
    const s3=fJ(c.Q)+' J ＝ '+fS(c.Q/3600)+' Wh ＝ 約'+fJ(c.Q/4.2)+' cal'; tx(s3,bx,417,fit(s3,12.5,true,bw),INK,'left',true); tx('（1 Wh ＝ 3600 J、1 cal ＝ 約4.2 J）',bx,434,10.5,SUB,'left',false);
    const ms=loss>0?['逃げた熱は、コップ・空気・温度計・ガラス棒や','電熱線そのものをあたためるのに使われた分です。','計算問題の答え合わせは「逃げる熱を0%にする」で。']:['熱がすべて水に伝わるとしたときの値です。','実際の実験では、熱の一部がまわりへ逃げるので、','水の上昇温度はこれより小さくなります。'];
    ms.forEach((s,i)=>tx(s,bx,458+i*17,fit(s,10.8,false,bw),i===2&&loss>0?'#0e7490':SUB,'left',i===2&&loss>0)); }
  // ---- ③ 電圧と電力 ----
  const GA={x0:304,x1:616,y0:98,y1:244}, GB={x0:304,x1:616,y0:330,y1:476};
  const LOOP=[[170,110],[224,110],[224,236],[36,236],[36,110],[90,110]], LLEN=(()=>{ let l=0; for(let i=0;i<5;i++) l+=Math.hypot(LOOP[i+1][0]-LOOP[i][0],LOOP[i+1][1]-LOOP[i][1]); return l; })();
  function along(s){ for(let i=0;i<5;i++){ const dx=LOOP[i+1][0]-LOOP[i][0], dy=LOOP[i+1][1]-LOOP[i][1], l=Math.hypot(dx,dy); if(s<=l) return [LOOP[i][0]+dx*s/l,LOOP[i][1]+dy*s/l]; s-=l; } return LOOP[5]; }
  let flow=0;
  function meter(x,y,ch){ ctx.fillStyle='#fff'; ctx.strokeStyle=INK; ctx.lineWidth=1.8; ctx.beginPath(); ctx.arc(x,y,15,0,TAU); ctx.fill(); ctx.stroke(); tx(ch,x,y+5.5,15,INK,'center',true); }
  function gline(g,xm,ym,f,col,lw,al){ ctx.save(); ctx.beginPath(); ctx.rect(g.x0,g.y0-6,g.x1-g.x0+1,g.y1-g.y0+6); ctx.clip(); ctx.globalAlpha=al; ctx.strokeStyle=col; ctx.lineWidth=lw; ctx.lineJoin='round'; ctx.beginPath(); for(let v=0;v<=12.001;v+=0.25){ const x=g.x0+(g.x1-g.x0)*v/xm, y=g.y1-(g.y1-g.y0)*f(v)/ym; if(v) ctx.lineTo(x,y); else ctx.moveTo(x,y); } ctx.stroke(); ctx.restore(); }
  function graphV(g,py,title,unit,ylab,f,val,R,col){ const nm=nice(f(12,R),6), X=v=>g.x0+(g.x1-g.x0)*v/12, Y=u=>g.y1-(g.y1-g.y0)*u/nm.max;
    panel(258,py,374,224); tx(title,268,py+20,12.5,INK,'left',true); tx(val,622,py+21,15,col,'right',true); tx(ylab,266,py+36,9.5,SUB,'left',false); tx('電圧（V）',g.x1,g.y1+28,10,SUB,'right',false);
    axes(g,12,2,nm.max,nm.step);
    if(ht!=='free'){ ctx.strokeStyle='#94a3b8'; ctx.setLineDash([3,4]); ctx.lineWidth=1; ln(X(6),g.y0,X(6),g.y1); ctx.setLineDash([]); tx('定格 6 V',X(6)+3,g.y1-6,9.5,'#64748b','left',false); }
    HK.forEach(k=>{ if(k===ht) return; const h=HT[k]; gline(g,12,nm.max,v=>f(v,h.R),h.col,1.4,0.4);
      let ve=12; while(ve>0.5&&f(ve,h.R)>nm.max*0.97) ve-=0.25; ctx.globalAlpha=0.75; tx(h.sh,X(ve)-4,Math.max(g.y0+8,Y(f(ve,h.R))-5),9.5,h.col,'right',true); ctx.globalAlpha=1; });
    gline(g,12,nm.max,v=>f(v,R),col,2.8,1);
    const x=X(V), y=Y(f(V,R)); ctx.strokeStyle=col; ctx.setLineDash([4,3]); ctx.lineWidth=1.2; ln(x,y,x,g.y1); ln(g.x0,y,x,y); ctx.setLineDash([]); dot(x,y,5.6,col,'#fff');
    tag(fV(V)+' V のとき '+val,x<470?x+10:x-10,y>g.y0+30?y-10:y+24,10.5,INK,'rgba(255,255,255,.92)',x<470?'left':'right'); }
  function drawDenatsu(){ const R=curR(), I=V/R, P=V*I, col=curCol(), r1=V/6, sm=ht!=='free'&&V>6;
    info('電圧を変えると、電流と電力はどう変わる？（抵抗は一定）',curNm()+'に '+fV(V)+' V。グラフを指でなぞっても、電圧を変えられます');
    panel(8,56,244,272);
    ctx.strokeStyle=INK; ctx.lineWidth=2; ctx.lineJoin='round'; ctx.beginPath(); LOOP.forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1])); ctx.stroke();
    ctx.lineWidth=1.6; ctx.beginPath(); ctx.moveTo(66,236); ctx.lineTo(66,292); ctx.lineTo(194,292); ctx.lineTo(194,236); ctx.stroke(); dot(66,236,3.2,INK); dot(194,236,3.2,INK);
    for(let i=0;i<12;i++){ const p=along((flow+i*LLEN/12)%LLEN); dot(p[0],p[1],3.1,'#f59e0b','#b45309'); }
    ctx.fillStyle='#e2e8f0'; ctx.strokeStyle=INK; ctx.lineWidth=1.8; rr(90,88,80,44,7); ctx.fill(); ctx.stroke(); tx('電源装置',130,104,10,SUB,'center',true); tx(fV(V)+' V',130,124,15.5,INK,'center',true);
    tx('＋',180,103,12,'#b91c1c','center',true); tx('−',80,103,13,'#1d4ed8','center',true); tx('電流の向き',214,150,10,'#b45309','right',true);
    ctx.fillStyle='#b45309'; ctx.beginPath(); ctx.moveTo(224,150); ctx.lineTo(219,140); ctx.lineTo(229,140); ctx.closePath(); ctx.fill();
    meter(224,178,'A'); tx('電流計',202,172,10,SUB,'right',true); tx(fA(I)+' A',202,190,14.5,INK,'right',true);
    ctx.fillStyle='#fff'; ctx.strokeStyle=col; ctx.lineWidth=2.6; rr(98,226,64,20,4); ctx.fill(); ctx.stroke(); ctx.lineWidth=1.6; ctx.beginPath(); for(let q=0;q<=12;q++){ const xx=104+q*4.33, yy=236+(q%2?-5:5)*(q===0||q===12?0:1); if(q) ctx.lineTo(xx,yy); else ctx.moveTo(xx,yy); } ctx.stroke();
    tx('電熱線（抵抗 '+fR(R)+' Ω）',130,217,11,col,'center',true); tx('電力 '+fP(P)+' W',130,264,13,col,'center',true);
    meter(130,292,'V'); tx('電圧計 '+fV(V)+' V',130,321,11.5,INK,'center',true);
    panel(8,336,244,176); tx('6 V のときとくらべると',20,357,12.5,INK,'left',true);
    [['電圧',fV(V)+' V',r1],['電流',fA(I)+' A',r1],['電力',fP(P)+' W',r1*r1]].forEach((a,i)=>{ const y=382+i*24; tx(a[0],22,y,12,SUB,'left',true); tx(a[1],150,y,14,i===2?col:INK,'right',true); tx(trim(a[2].toFixed(2))+'倍',238,y,13,i===2?'#b45309':INK,'right',true); });
    ctx.strokeStyle=LINE; ctx.lineWidth=1; ln(18,440,242,440);
    tx('電圧が2倍 → 電流も2倍 → 電力は4倍',20,459,fit('電圧が2倍 → 電流も2倍 → 電力は4倍',11.5,true,222),INK,'left',true);
    tx('電圧が半分 → 電流も半分 → 電力は4分の1',20,478,fit('電圧が半分 → 電流も半分 → 電力は4分の1',11.5,true,222),INK,'left',true);
    const s=sm?'定格の 6 V より高い電圧（計算の確かめ用）':'抵抗（'+fR(R)+' Ω）は変わらないものとしています'; tx(s,20,499,fit(s,10.5,sm,222),sm?'#b45309':SUB,'left',sm);
    graphV(GA,56,'電圧と電流（比例）','A','電流（A）',(v,r)=>v/r,fA(I)+' A',R,col);
    graphV(GB,288,'電圧と電力','W','電力（W）',(v,r)=>v*v/r,fP(P)+' W',R,col); }
  // ---- ④ 電気器具と電力量 ----
  const RH=41, RY=58;
  function drawKigu(){ const q=kigu(), a=q.a, wmax=APP[APP.length-1].w;
    info('電気器具の消費電力と電力量（電力量 ＝ 電力 × 時間）',a.nm+'（'+fS(a.w)+' W）を '+fmtDur(q.t)+' 使うと … 左の表をタップすると器具が変わります');
    panel(8,54,310,460);
    APP.forEach((p,i)=>{ const y=RY+i*RH, on=i===K.sel; if(on){ ctx.fillStyle='#ecfeff'; rr(11,y+1,304,RH-2,7); ctx.fill(); ctx.strokeStyle='#0e7490'; ctx.lineWidth=1.8; ctx.stroke(); } else if(i){ ctx.strokeStyle='#eef2f6'; ctx.lineWidth=1; ln(16,y,310,y); }
      tx(p.sh,19,y+25.5,fit(p.sh,12,true,116),on?'#0e7490':INK,'left',true);
      ctx.fillStyle=on?'#0e7490':'#94a3b8'; { const bw=Math.max(2.5,112*p.w/wmax); rr(140,y+13,bw,15,Math.min(3,bw/2)); ctx.fill(); } tx(fS(p.w)+' W',309,y+25.5,12.5,on?'#0e7490':INK,'right',true); });
    const x0=326, w=306; panel(x0,54,w,460);
    tx(a.nm,x0+12,78,fit(a.nm,14.5,true,w-24),INK,'left',true);
    tx('消費電力',x0+12,99,10.5,SUB,'left',false); tx(fS(a.w)+' W',x0+12,128,25,'#0e7490','left',true);
    tx('100 V のコンセントで使うとき',x0+w-12,105,10,SUB,'right',false); const sa='電流 ＝ '+fS(a.w)+' W ÷ 100 V ＝ '+fS(q.amp)+' A'; tx(sa,x0+w-12,125,fit(sa,11.5,true,170),INK,'right',true);
    ctx.strokeStyle=LINE; ctx.lineWidth=1; ln(x0+10,140,x0+w-10,140);
    const st='使う時間　'+fmtDur(q.t)+'（'+fJ(q.t)+' 秒 ＝ '+fS(q.t/3600)+' 時間）'; tx(st,x0+12,161,fit(st,12,true,w-24),INK,'left',true);
    const rows=[['J',fS(a.w)+' W × '+fJ(q.t)+' s',fJ(q.J)+' J','電力〔W〕× 時間〔秒〕',CQ],['Wh',fS(a.w)+' W × '+fS(q.t/3600)+' h',fS(q.Wh)+' Wh','電力〔W〕× 時間〔時間〕','#0e7490'],['kWh',fS(q.Wh)+' Wh ÷ 1000',fS(q.kWh)+' kWh','1 kWh ＝ 1000 Wh',CF]];
    rows.forEach((r,i)=>{ const y=172+i*60; ctx.fillStyle='#f8fafc'; ctx.strokeStyle=LINE; ctx.lineWidth=1; rr(x0+10,y,w-20,54,8); ctx.fill(); ctx.stroke();
      ctx.fillStyle=r[4]; rr(x0+16,y+8,40,18,9); ctx.fill(); tx(r[0],x0+36,y+21.5,11,'#fff','center',true); tx(r[3],x0+62,y+21.5,10.5,SUB,'left',false);
      tx(r[1]+' ＝',x0+18,y+44,fit(r[1]+' ＝',12,false,138),SUB,'left',false); tx(r[2],x0+w-18,y+44,fit(r[2],17,true,134),INK,'right',true); });
    tx('1 Wh ＝ 3600 J　／　1 kWh ＝ 3,600,000 J',x0+w/2,368,fit('1 Wh ＝ 3600 J　／　1 kWh ＝ 3,600,000 J',11,true,w-24),SUB,'center',true);
    ctx.strokeStyle=LINE; ln(x0+10,380,x0+w-10,380);
    tx('同じ電力量で使える時間',x0+12,401,12.5,INK,'left',true);
    const ref=[0,1,2].map(i=>APP[i]), tmax=q.J/ref[0].w;
    ref.forEach((p,i)=>{ const y=412+i*33, t=q.J/p.w; tx(p.sh+'（'+fS(p.w)+' W）',x0+12,y+13,10.5,SUB,'left',true); ctx.fillStyle=['#facc15','#fb923c','#60a5fa'][i]; { const bw=Math.max(3,(w-24)*t/tmax); rr(x0+12,y+18,bw,9,Math.min(3,bw/2)); ctx.fill(); } tx(fmtDur(t),x0+w-12,y+13,12,INK,'right',true); }); }
  function draw(){ ctx.clearRect(0,0,W,H); ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H); if(mode==='jikken') drawJikken(); else if(mode==='netsuryou') drawNetsu(); else if(mode==='denatsu') drawDenatsu(); else drawKigu(); }
  // ---- 時間を進める ----
  function tick(dt){ tNow+=dt;
    if(mode==='jikken'&&E.on){ E.t+=dt*speed; if(E.t>=DUR){ E.t=DUR; E.on=false; E.done=true; syncUI(); } }
    else if(mode==='netsuryou'&&A2.auto){ A2.f+=dt*40; if(A2.f>=600){ A2.f=600; A2.auto=false; } tsec=Math.max(1,Math.round(A2.f)); setSl('tsl',clamp(Math.round(tsec/30)*30,30,600)/60,fmtMS(tsec)); if(!A2.auto) syncUI(); }
    else if(mode==='denatsu'){ if(A3.auto){ A3.f+=dt*1.5; if(A3.f>=12){ A3.f=12; A3.auto=false; } V=clamp(Math.round(A3.f*2)/2,0.5,12); setSl('vol',V,fV(V)+' V'); if(!A3.auto) syncUI(); } flow=(flow+dt*18*Math.min(8,V/curR()))%LLEN; } }
  // ---- 統計欄・ボタン・操作部 ----
  function setK(id,k){ const el=$(id); if(el&&el.parentNode){ const kk=el.parentNode.querySelector('.k'); if(kk) kk.textContent=k; } }
  function st4(a){ for(let i=0;i<4;i++){ setK('s'+(i+1),a[i][0]); setStat('s'+(i+1),a[i][1]); } }
  function setSl(id,v,txt){ const s=$(id); if(!s) return; s.value=v; const l=$(id+'L'); if(l) l.textContent=txt!=null?txt:(s.dataset.fmt?s.dataset.fmt.replace('{v}',s.value):s.value); }
  function showF(id,on){ const el=$(id).closest('.field'); if(el) el.style.display=on?'':'none'; }
  function showB(id,on){ $(id).style.display=on?'':'none'; }
  function upd(){
    if(mode==='jikken'){ const d=HK.map(k=>ex(k,E.t));
      st4([['電流を流した時間',fmtMS(E.t)],['6V−6W の上昇温度',fT(d[0].rise)+' ℃'],['6V−9W の上昇温度',fT(d[1].rise)+' ℃'],['6V−18W の上昇温度',fT(d[2].rise)+' ℃']]);
      const e=HK.map(k=>ex(k,DUR)); setShare('【電熱線の発熱】'+fV(V)+' Vを加えて水'+mass+' gを5分あたためると、上昇温度は6V−6Wで'+fT(e[0].rise)+'℃、6V−9Wで'+fT(e[1].rise)+'℃、6V−18Wで'+fT(e[2].rise)+'℃。上昇温度は電力と時間に比例する｜シミュラボ'); }
    else if(mode==='netsuryou'){ const c=calc();
      st4([['電力',fP(c.P)+' W'],['電熱線の発熱量',fJ(c.Q)+' J'],['水が得た熱量',fJ(c.got)+' J'],['水の上昇温度',c.rise.toFixed(2)+' ℃']]);
      setShare('【電力と熱量】'+fV(V)+' V・'+fA(c.I)+' A（'+fP(c.P)+' W）の電熱線に'+fmtMS(tsec)+'電流を流すと発熱量は'+fJ(c.Q)+' J。水'+mass+' gが'+fJ(c.got)+' Jを得ると、温度は'+c.rise.toFixed(2)+'℃上がる｜シミュラボ'); }
    else if(mode==='denatsu'){ const R=curR(), I=V/R;
      st4([['電圧',fV(V)+' V'],['電流',fA(I)+' A'],['抵抗',fR(R)+' Ω'],['電力',fP(V*I)+' W']]);
      setShare('【電圧と電力】抵抗'+fR(R)+' Ωの電熱線に'+fV(V)+' Vを加えると、電流は'+fA(I)+' A、電力は'+fP(V*I)+' W。電圧を2倍にすると電流も2倍になり、電力は4倍になる｜シミュラボ'); }
    else { const q=kigu();
      st4([['消費電力',fS(q.a.w)+' W'],['使う時間',fmtDur(q.t)],['電力量',fS(q.Wh)+' Wh'],['ジュールで表すと',fJ(q.J)+' J']]);
      setShare('【電力量】'+q.a.nm+'（'+fS(q.a.w)+' W）を'+fmtDur(q.t)+'使うと、電力量は'+fS(q.Wh)+' Wh ＝ '+fS(q.kWh)+' kWh ＝ '+fJ(q.J)+' J｜シミュラボ'); } }
  function syncUI(){ document.querySelectorAll('.dn-tabs button').forEach(function(b){ b.classList.toggle('on',b.dataset.m===mode); });
    const j=mode==='jikken', n=mode==='netsuryou', d=mode==='denatsu', k=mode==='kigu';
    showF('vol',j||n||d); showF('ht',n||d); showF('rs',(n||d)&&ht==='free'); showF('tsl',n); showF('mass',j||n); showF('loss',j||n); showF('spd',j); showF('kg',k); showF('tm4',k);
    setSl('vol',V,fV(V)+' V'); setSl('rs',rs,fR(rs)+' Ω'); setSl('loss',loss,fL(loss)+'%'); setSl('tsl',clamp(Math.round(tsec/30)*30,30,600)/60,fmtMS(tsec)); setSl('tm4',K.tm,fmtDur(TM[K.tm]));
    $('ht').value=ht; $('mass').value=String(mass); $('kg').value=APP[K.sel].id;
    const b1=$('b1'), b2=$('b2'), b3=$('b3'); showB('b1',!k); showB('b2',j); showB('b3',j||n);
    if(j) b1.textContent=E.on?'⏸ 一時停止':(E.done?'⏮ もう一度':(E.t>0?'▶ 続ける':'▶ 電流を流す'));
    else if(n) b1.textContent=A2.auto?'■ 止める':'▶ 時間を自動で進める';
    else if(d) b1.textContent=A3.auto?'■ 止める':'▶ 電圧を自動で上げる';
    b2.textContent=E.gv==='power'?'📈 時間と上昇温度のグラフにもどす':'📈 電力と上昇温度のグラフを見る';
    b3.textContent=loss>0?'🧮 逃げる熱を0%にする（計算問題用）':'↩ 逃げる熱を '+fL(LOSS0)+'% にもどす';
    $('b4').textContent=j?'⏮ はじめから':'⏮ はじめの設定にもどす';
    upd(); }
  function stopAuto(){ if(A2.auto){ A2.auto=false; tsec=clamp(Math.round(tsec/30)*30,30,600); } A3.auto=false; }
  function setMode(m){ if(['jikken','netsuryou','denatsu','kigu'].indexOf(m)<0) return; stopAuto(); mode=m; drag=false; if(m!=='jikken') E.on=false; syncUI(); }
  function toggleRun(){ if(E.done){ E.t=0; E.done=false; E.on=true; } else E.on=!E.on; syncUI(); }
  document.querySelectorAll('.dn-tabs button').forEach(function(b){ b.addEventListener('click',function(){ setMode(b.dataset.m); try{ history.replaceState(null,'','#'+b.dataset.m); }catch(_){ } }); });
  $('vol').addEventListener('input',function(e){ A3.auto=false; V=+e.target.value; syncUI(); });
  $('rs').addEventListener('input',function(e){ rs=+e.target.value; syncUI(); });
  $('ht').addEventListener('change',function(e){ ht=e.target.value==='free'?'free':(HT[e.target.value]?e.target.value:'w6'); syncUI(); });
  $('tsl').addEventListener('input',function(e){ A2.auto=false; tsec=Math.round(+e.target.value*60); syncUI(); });
  $('mass').addEventListener('change',function(e){ mass=+e.target.value; syncUI(); });
  $('loss').addEventListener('input',function(e){ loss=+e.target.value; syncUI(); });
  $('spd').addEventListener('change',function(e){ speed=+e.target.value; });
  $('kg').addEventListener('change',function(e){ const i=APP.findIndex(a=>a.id===e.target.value); if(i>=0) K.sel=i; syncUI(); });
  $('tm4').addEventListener('input',function(e){ K.tm=clamp(Math.round(+e.target.value),0,TM.length-1); syncUI(); });
  $('b1').addEventListener('click',function(){
    if(mode==='jikken') toggleRun();
    else if(mode==='netsuryou'){ if(A2.auto) stopAuto(); else { A2.f=tsec>=600?0:tsec; A2.auto=true; } }
    else if(mode==='denatsu'){ if(A3.auto) A3.auto=false; else { A3.f=V>=12?0.5:V; A3.auto=true; } }
    syncUI(); });
  $('b2').addEventListener('click',function(){ E.gv=E.gv==='power'?'time':'power'; syncUI(); });
  $('b3').addEventListener('click',function(){ loss=loss>0?0:LOSS0; syncUI(); });
  $('b4').addEventListener('click',function(){ stopAuto();
    if(mode==='jikken'){ E.t=0; E.on=false; E.done=false; }
    else if(mode==='netsuryou'){ V=6; ht='w6'; tsec=300; mass=100; loss=LOSS0; }
    else if(mode==='denatsu'){ V=6; ht='w6'; }
    else { K.sel=Math.max(0,APP.findIndex(a=>a.id==='dry')); K.tm=4; }
    syncUI(); });
  // ---- 指・ペンでの操作 ----
  function vFromX(x){ return clamp(Math.round((x-GA.x0)/(GA.x1-GA.x0)*24)/2,0.5,12); }
  cv.addEventListener('pointerdown',function(e){ const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr;
    if(mode==='jikken'){ toggleRun(); }
    else if(mode==='denatsu'){ if(x>=262&&y>=58){ drag=true; A3.auto=false; V=vFromX(x); try{ cv.setPointerCapture(e.pointerId); }catch(_){ } syncUI(); } }
    else if(mode==='kigu'){ if(x>=8&&x<=318){ const i=Math.floor((y-RY)/RH); if(i>=0&&i<APP.length){ K.sel=i; syncUI(); } } } });
  cv.addEventListener('pointermove',function(e){ if(!drag||mode!=='denatsu') return; const p=cpos(cv,e), v=vFromX(p[0]/dpr); if(v!==V){ V=v; syncUI(); } });
  function pup(){ drag=false; }
  cv.addEventListener('pointerup',pup); cv.addEventListener('pointercancel',pup);
  function loop(ts){ const dt=Math.min(0.05,(ts-(lastT||ts))/1000); lastT=ts; tick(dt); draw(); if(ts-lastStat>200){ lastStat=ts; upd(); } requestAnimationFrame(loop); }
  speed=+$('spd').value;
  { const hm={'#netsuryou':'netsuryou','#denatsu':'denatsu','#kigu':'kigu','#jikken':'jikken'}[location.hash]; setMode(hm||'jikken'); }
  draw(); requestAnimationFrame(loop);
  // 確認用：s＝いまの状態／set＝画面や設定を直接切りかえて描き直す（知らないキーは無視）／step＝時間を進める（秒）
  window.__t={
    step:function(sec){ let r=+sec||0; while(r>1e-9){ const d=Math.min(1/60,r); tick(d); r-=d; } draw(); upd(); },
    set:function(o){ o=o||{};
      if(o.mode) setMode(o.mode);
      if(o.v!=null&&isFinite(+o.v)) V=clamp(Math.round(+o.v*2)/2,0.5,12);
      if(o.mass!=null&&[50,100,150,200,300].indexOf(+o.mass)>=0) mass=+o.mass;
      if(o.loss!=null&&isFinite(+o.loss)) loss=clamp(+o.loss,0,40);
      if(o.ht!=null&&(o.ht==='free'||HT[o.ht])) ht=o.ht;
      if(o.r!=null&&isFinite(+o.r)){ rs=clamp(Math.round(+o.r*2)/2,1,30); ht='free'; }
      if(o.min!=null) o.t=+o.min*60;
      if(o.t!=null&&isFinite(+o.t)){ E.t=clamp(+o.t,0,DUR); E.done=E.t>=DUR; if(E.done) E.on=false; }
      if(o.on!=null){ if(o.on&&E.done){ E.t=0; E.done=false; } E.on=!!o.on&&mode==='jikken'; }
      if(o.gv==='time'||o.gv==='power') E.gv=o.gv;
      if(o.speed!=null&&+o.speed>0){ speed=+o.speed; if(['1','6','20','60'].indexOf(String(speed))>=0) $('spd').value=String(speed); }
      if(o.tsec!=null&&isFinite(+o.tsec)) tsec=clamp(Math.round(+o.tsec),1,600);
      if(o.kigu!=null){ const i=APP.findIndex(a=>a.id===o.kigu); if(i>=0) K.sel=i; }
      if(o.tm!=null&&isFinite(+o.tm)) K.tm=clamp(Math.round(+o.tm),0,TM.length-1);
      if(o.tmsec!=null&&isFinite(+o.tmsec)){ let b=0; TM.forEach((s,i)=>{ if(Math.abs(s-o.tmsec)<Math.abs(TM[b]-o.tmsec)) b=i; }); K.tm=b; }
      if(o.auto!=null){ if(mode==='netsuryou'){ A2.auto=!!o.auto; A2.f=tsec>=600?0:tsec; } else if(mode==='denatsu'){ A3.auto=!!o.auto; A3.f=V>=12?0.5:V; } }
      if(o.clock!=null&&isFinite(+o.clock)) tNow=+o.clock;
      syncUI(); draw(); },
    get s(){ const c=calc(), q=kigu(); return {mode:mode,v:V,mass:mass,loss:loss,ht:ht,r:curR(),speed:speed,clock:tNow,
      jikken:{t:E.t,on:E.on,done:E.done,gv:E.gv,w6:ex('w6',E.t),w9:ex('w9',E.t),w18:ex('w18',E.t),end:{w6:ex('w6',DUR),w9:ex('w9',DUR),w18:ex('w18',DUR)}},
      netsuryou:{tsec:tsec,auto:A2.auto,I:c.I,P:c.P,Q:c.Q,got:c.got,lost:c.lost,rise:c.rise,Tend:c.Tend,boil:c.boil},
      denatsu:{auto:A3.auto,I:V/curR(),P:V*V/curR()},
      kigu:{id:q.a.id,w:q.a.w,t:q.t,J:q.J,Wh:q.Wh,kWh:q.kWh,amp:q.amp,tm:K.tm}}; } };
'''
JS = JS.replace("@LOSS0@", "%.1f" % LOSS0).replace(
    "@APP@", "[" + ",".join("{id:'%s',nm:'%s',sh:'%s',w:%s}" % (i, nm, sh, _g(w)) for i, nm, sh, w, _ in APP) + "]")

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>電熱線に電流を流すと熱が発生し、水の温度が上がります。<b>水の上昇温度は、電流を流した時間に比例し、電熱線の電力にも比例します</b>。電力は <b>電力〔W〕＝電圧〔V〕×電流〔A〕</b>、電熱線の発熱量は <b>熱量〔J〕＝電力〔W〕×時間〔秒〕</b> で求められます。水が得た熱量は「4.2×水の質量〔g〕×上昇温度〔℃〕」で求められ、実際の実験では、電熱線の発熱量より小さくなります（熱の一部が、まわりへ逃げるためです）。電気器具が使う<b>電力量</b>も「電力×時間」で、単位は J のほかに Wh・kWh を使います。</p>
<p>単元：中学校 第1分野（3）電流とその利用 ア（ア）電流「電気とそのエネルギー」（中学2年）。学習指導要領の「電力の違いによって発生する熱や光などの量に違いがあること」と、内容の取扱いの「電力量も扱うこと。その際，熱量にも触れること」に対応しています。4つの画面（①実験 ②熱量の計算 ③電圧と電力 ④電気器具と電力量）を、タブで切りかえて使います。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：「① 実験」で、6V−6W・6V−9W・6V−18W の3本の電熱線に同じ電圧を加えたとき、5分後の水温がどうなるかを予想させてから「電流を流す」を押します。1分ごとの記録の表とグラフが、同時にできていきます。</li>
<li><b>展開</b>：班の実験の前に、グラフの形（原点を通る直線になるか）と、3本の電熱線の上昇温度の比を確かめます。実験の後は、班の記録と比べます。「逃げる熱の割合」を動かすと、班の結果に近い線をさがせます。「電力と上昇温度のグラフを見る」で、5分後の上昇温度が電力に比例することを確かめます。</li>
<li><b>まとめ</b>：「② 熱量の計算」で、電流→電力→発熱量→水が得た熱量→上昇温度の順に、式と数字を確かめます。定期テストの計算問題は、「逃げる熱を0%にする」を押し、問題文の電圧・時間・水の質量に合わせると、答え合わせができます。「③ 電圧と電力」「④ 電気器具と電力量」は、練習問題の確かめに使えます。</li>
</ul>
<p>生徒への問いの例</p>
<ol>
<li>同じ電熱線で、電流を流す時間を2倍にすると、水の上昇温度は何倍になりますか。グラフのどこからわかりますか。</li>
<li>6V−18W の電熱線の5分後の上昇温度は、6V−6W の電熱線の何倍ですか。電力の比と比べてみましょう。</li>
<li>電熱線の発熱量（電力×時間）と、水が得た熱量（4.2×水の質量×上昇温度）を比べると、どちらが大きいですか。差が出るのはなぜですか。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>電力（1秒間あたりに使う電気エネルギー）</h3>
<p>電気器具が、熱や光、音を出したり、物を動かしたりする能力の大きさを<b>電力</b>といい、単位はワット（W）です。1 V の電圧を加えて 1 A の電流が流れたときの電力が 1 W です。</p>
''' + P("<b>電力〔W〕＝電圧〔V〕×電流〔A〕</b>（P＝VI）。「6V−18W」の電熱線は、6 V の電圧を加えたときに 18 W の電力を消費する電熱線です。このとき流れる電流は 18 W÷6 V＝3 A、抵抗は 6 V÷3 A＝2 Ω です。") + '''
<h3>電熱線の発熱と、水の上昇温度（①の実験）</h3>
<p>発泡ポリスチレンのコップに、室温と同じ温度の水（くみ置きの水）を 100 g 入れ、電熱線を入れて 6 V の電圧を加えます。ガラス棒でゆっくりかき混ぜながら、1分ごとに水温を記録します。電熱線を 6V−6W、6V−9W、6V−18W にかえて、同じように調べます。</p>
''' + TBL_RISE + '''
<p>下の表は、水 100 g・6.0 V のときの、1分ごとの上昇温度です（このシミュレーターの計算）。どの電熱線でも、上昇温度は時間に比例します。同じ時間で比べると、上昇温度の比は 6W：9W：18W＝1：1.5：3 で、電力の比と同じです。</p>
''' + TBL_MIN + P("電熱線から発生する熱量は、<b>電力が大きいほど</b>、<b>電流を流す時間が長いほど</b>大きくなります。水の質量が同じなら、水の上昇温度は「電力×時間」に比例します。") + '''
<h3>熱量と、その求め方（②の計算）</h3>
<p>電熱線から発生した熱の量を<b>熱量</b>（発熱量）といい、単位はジュール（J）です。1 W の電力を 1 秒間使ったときに発生する熱量が 1 J です。</p>
''' + P("<b>熱量〔J〕＝電力〔W〕×時間〔秒〕</b>（Q＝Pt）。時間は<b>秒</b>になおして計算します（5分＝300秒）。") + '''
<p>水 1 g の温度を 1℃上げるのに必要な熱量は、約 4.2 J です。水が得た熱量は、次の式で求められます。</p>
''' + P("<b>水が得た熱量〔J〕＝4.2×水の質量〔g〕×水の上昇温度〔℃〕</b>") + '''
<p><b>計算問題の解き方（例）</b>：6V−9W の電熱線に 6.0 V の電圧を加えて、100 g の水を5分間あたためた。</p>
<ol>
<li>電流：9 W÷6 V＝<b>1.5 A</b>（抵抗は 6 V÷1.5 A＝4 Ω）</li>
<li>電力：6.0 V×1.5 A＝<b>9 W</b></li>
<li>5分間の発熱量：9 W×300 秒＝<b>2700 J</b></li>
<li>熱がすべて水の温度上昇に使われたとすると、上昇温度は 2700 J÷（4.2×100 g）＝<b>約@EX1@℃</b></li>
<li>実験で水温が 4.8℃上がっていたとすると、水が得た熱量は 4.2×100×4.8＝<b>2016 J</b>。発熱量との差の 684 J が、水の温度上昇に使われなかった熱です。</li>
</ol>
<h3>水が得た熱量が、電熱線の発熱量より小さくなる理由</h3>
<p>電熱線から出た熱は、水だけでなく、コップ、温度計、ガラス棒、電熱線そのもの、まわりの空気もあたためます。水面からの蒸発でも熱がうばわれます。そのため、実験で求めた「水が得た熱量」は、「電力×時間」で求めた発熱量より小さくなります。発泡ポリスチレンのコップを使うのは、熱を伝えにくく、まわりへ逃げる熱を少なくできるからです。</p>
<p>このシミュレーターでは、電熱線の発熱量のうち、<b>水の温度上昇に使われない分の割合</b>（まわりへ逃げる熱の割合）を 0〜40% の間で調節できます。はじめの値は <b>@LOSS@%</b> です。これは、大阪府が公開している確認プリント（中学2年理科・第1分野「電流②」）の測定例から求めました。21.4℃の水 100 g に、6.0 V・0.97 A の電熱線で5分間電流を流すと 24.5℃になった、という例です。発熱量は 6.0×0.97×300＝1746 J、水が得た熱量は 4.2×100×3.1＝1302 J で、差の 444 J（1746 J の @LOSS@%）が水の温度上昇に使われていません。同じ条件をこのシミュレーターの式に入れると、1分ごとの水温は次のようになります。</p>
''' + TBL_OSAKA + '''
<p>プリントの測定例と、このシミュレーターの式の値は、どの時間でも 0.1℃以内で合っています。熱が逃げないとした場合は、5分後に 25.6℃まで上がる計算になり、測定例より 1.1℃高くなります。</p>
''' + N(
    "<b>逃げる熱の割合は、実験の条件で大きく変わります</b>。コップの種類、ふたの有無、かき混ぜ方、水温と室温の差、電熱線の形などで変わるので、@LOSS@% は「1つの測定例から求めた値」であり、決まった値ではありません。班の実験結果に合わせるときは、スライダーで割合を変えてください。計算問題では、ふつう「電熱線から発生した熱は、すべて水の温度上昇に使われたものとする」という前提がつくので、0% にして確かめます。") + '''
<h3>電圧を変えると、電流と電力はどうなるか（③）</h3>
<p>電熱線の抵抗が変わらないとすると、オームの法則（電流＝電圧÷抵抗）から、電流は電圧に比例します。電力は「電圧×電流」なので、<b>電圧を2倍にすると、電流も2倍になり、電力は4倍</b>になります。電圧を半分にすると、電力は4分の1です。下の表は、6V−6W の電熱線（抵抗 6 Ω）の場合です。回路のつなぎ方（直列・並列）と電流・電圧の関係は、''' + '<a href="../denki-kairo/">電気回路シミュレーター</a>' + '''で確かめられます。</p>
''' + TBL_VOLT + '''
<h3>電力量と、その単位（④）</h3>
<p>電気器具が、ある時間に消費した電気エネルギーの量を<b>電力量</b>といいます。電力量も「電力×時間」で求められ、単位は熱量と同じジュール（J）です。家庭の電気の使用量のように大きな量を表すときは、時間の単位に「時間（h）」を使った、ワット時（Wh）やキロワット時（kWh）を使います。</p>
''' + P("<b>電力量〔J〕＝電力〔W〕×時間〔秒〕</b>、<b>電力量〔Wh〕＝電力〔W〕×時間〔時間〕</b>。1 Wh＝1 W×3600 秒＝<b>3600 J</b>、1 kWh＝1000 Wh＝<b>3,600,000 J</b>。") + '''
<p>たとえば、1200 W のヘアドライヤーを10分（600秒）使うと、電力量は 1200 W×600 秒＝720,000 J です。10分は 6分の1時間なので、1200 W×（1/6）時間＝200 Wh＝0.2 kWh とも表せます。家庭のコンセントの電圧は 100 V なので、このとき流れる電流は 1200 W÷100 V＝12 A です。</p>
''' + TBL_KIGU + N(
    "表の消費電力の出どころ：①＝経済産業省 資源エネルギー庁「明日からできるエネルギー教育 授業展開例［中学校編］」のワークシート「電気機器の消費電力の例（いずれも100V用）」。②＝資源エネルギー庁 省エネポータルサイトの照明のページ（54 W の白熱電球から 7.5 W の電球形LEDランプに交換する例）。③＝東京電力エナジーパートナー「主な電気機器のアンペアの目安」のアンペア数に 100 V をかけた値（掃除機 強 10 A、IHジャー炊飯器 13 A、電子レンジ 15 A）。どれも<b>代表的な例</b>で、実際の消費電力は機種や使い方（エアコンは室温や設定温度）で変わります。製品の消費電力は、本体の表示や取扱説明書で確かめられます。電気料金の計算は、" + '<a href="../denkidai-keisan/">電気代計算機</a>' + "を使ってください。") + N(
    "<b>このシミュレーターで単純化していること</b>：①まわりへ逃げる熱は、電熱線の発熱量の一定の割合としています。そのため、時間と上昇温度のグラフは原点を通る直線になります。実際には、水温が室温より高くなるほど逃げる熱が多くなるので、時間がたつとグラフの傾きが少しずつ小さくなります。②水が得る熱量は「4.2 J×水の質量〔g〕×上昇温度〔℃〕」で計算しています（4.2 は教科書の値。より正確には、20℃付近の水で約 4.18 J）。③電熱線の抵抗は、温度が変わっても一定としています。電源装置の電圧も一定で、導線や電流計の抵抗は考えていません。④はじめの水温は、室温と同じ 20.0℃としています。水温は 100℃で止めています（沸騰）。⑤③の画面では 12 V まで電圧を変えられますが、6V−6W などの電熱線に定格（6 V）より高い電圧を加えるのは計算の確かめ用で、実際の実験では行いません。⑥画面の数値は、四捨五入する前の値で計算し、表示するときに四捨五入しています。コップ・電熱線・温度計の絵は模式図です。") + '''

<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」第1分野（3）電流とその利用 ア（ア）電流 ㋒電気とそのエネルギー（''' + A(MEXT_CHU, "中学校学習指導要領解説") + '''）</li>
<li>中学校理科の教科書（第2学年「電流とその利用」：電力、電熱線の発熱と水の上昇温度、熱量、電力量）</li>
<li>経済産業省 資源エネルギー庁「明日からできるエネルギー教育 授業展開例［中学校編］」理科2学年「抵抗器（電熱線）での発熱量と電力」（''' + A(URL_ASUENE_JIKKEN, "実験の方法：水100 cm³・発泡ポリスチレンのカップ・1分ごとに5分間") + '''、''' + A(URL_ASUENE_KIGU, "ワークシート：電気機器の消費電力の例") + '''）</li>
<li>大阪府「中学2年理科・第1分野 確認プリント 10 電流②」（''' + A(URL_OSAKA, "問題") + '''。電熱線で水をあたためる測定例と、発熱量 1746 J・水が受けとった熱量 1302 J・水の温度上昇に使われなかった熱量 444 J の解答）</li>
<li>経済産業省 資源エネルギー庁 省エネポータルサイト「家庭向け省エネ関連情報 照明」（''' + A(URL_SHOENE, "54 W の白熱電球から 7.5 W の電球形LEDランプへの交換の例") + '''）</li>
<li>東京電力エナジーパートナー「''' + A(URL_TEPCO, "主な電気機器のアンペアの目安") + '''」</li>
<li>国立天文台 編「理科年表」（水の比熱）</li>
</ul>
'''
ARTICLE = ARTICLE.replace("@LOSS@", "%.1f" % LOSS0).replace("@EX1@", "%.1f" % rise(9, 300))

sim(slug="denryoku-netsuryou", cat="rika", emoji="♨️", score=79,
    title="電力と熱量のシミュレーター（電熱線の発熱・水の上昇温度・電力量）",
    title_tag="電力・熱量・電力量のシミュレーター｜電熱線の発熱と水の上昇温度のグラフ、P＝VI・Q＝Pt の計算、Wh・kWh・J の換算（中2理科）",
    meta_desc="6V−6W・6V−9W・6V−18W の電熱線で水をあたためる実験を再現する無料シミュレーター。1分ごとの水温の記録と、時間・電力と上昇温度のグラフが同時にできる。電力 P＝VI、熱量 Q＝Pt、水が得た熱量、電圧を変えたときの電力、電気器具の電力量（Wh・kWh・J）まで、計算問題の答え合わせに使えます。",
    og_title="電力と熱量のシミュレーター（電熱線の発熱・水の上昇温度・電力量）",
    og_desc="3本の電熱線で水をあたため、1分ごとの水温とグラフを同時に記録。電力・熱量・水が得た熱量の計算、電圧と電力の関係、電気器具の電力量（Wh・kWh・J）まで確かめられます。",
    card_desc="3本の電熱線で水をあたため、水温のグラフをつくる。電力・熱量・電力量の計算問題の答え合わせにも。",
    lead="発泡ポリスチレンのコップの水に、6V−6W・6V−9W・6V−18W の電熱線を入れて電流を流すと、1分ごとの水温の記録と、上昇温度のグラフが同時にできていきます。電力（P＝VI）・熱量（Q＝Pt）・水が得た熱量の計算、電圧を変えたときの電流と電力、家庭の電気器具の電力量（Wh・kWh・J）まで、4つの画面で確かめられます。",
    model="中2 電力・熱量・電力量（電気とそのエネルギー）",
    level="中学2年",
    unit="中学校 第1分野（3）電流とその利用 ア（ア）電流 ㋒電気とそのエネルギー",
    canvas=STAGE,
    controls=slider("vol", "電熱線に加える電圧", 0.5, 12, 6, 0.5, "{v} V")
           + select("ht", "電熱線", [("w6", "6V−6W（抵抗 6 Ω）"), ("w9", "6V−9W（抵抗 4 Ω）"), ("w18", "6V−18W（抵抗 2 Ω）"), ("free", "抵抗を自分で決める")])
           + slider("rs", "電熱線の抵抗", 1, 30, 5, 0.5, "{v} Ω")
           + slider("tsl", "電流を流す時間", 0.5, 10, 5, 0.5, "{v} 分")
           + select("mass", "水の質量", [("100", "100 g"), ("50", "50 g"), ("150", "150 g"), ("200", "200 g"), ("300", "300 g")])
           + slider("loss", "まわりへ逃げる熱の割合", 0, 40, LOSS0, 0.2, "{v}%")
           + select("spd", "進む速さ", [("20", "ふつう（5分を15秒で）"), ("6", "ゆっくり（5分を50秒で）"), ("60", "速い（5分を5秒で）"), ("1", "実際と同じ速さ（5分）")])
           + select("kg", "電気器具", [(i, "%s（%s W）" % (nm, _g(w))) for i, nm, _, w, _ in APP])
           + slider("tm4", "使う時間", 0, 19, 4, 1),
    buttons=btn("b1", "▶ 電流を流す", True) + btn("b2", "📈 電力と上昇温度のグラフを見る") + btn("b3", "🧮 逃げる熱を0%にする（計算問題用）") + btn("b4", "⏮ はじめから"),
    stats=stats([("s1", "電流を流した時間", False), ("s2", "6V−6W の上昇温度", False), ("s3", "6V−9W の上昇温度", False), ("s4", "6V−18W の上昇温度", True)]),
    legend="①は図をタップしても、電流を流したり止めたりできます。③はグラフを指でなぞると電圧が変わり、④は左の表をタップすると電気器具が変わります。水 1 g の温度を 1℃上げるのに必要な熱量は 4.2 J、はじめの水温は 20.0℃（室温と同じ）としています。「まわりへ逃げる熱の割合」のはじめの値（%.1f%%）は、公開されている測定例から求めた値で、実験の条件によって変わります。" % LOSS0,
    article=ARTICLE,
    faqs=[("電力はどうやって求めますか？", "電力〔W〕＝電圧〔V〕×電流〔A〕で求めます。たとえば、6 V の電圧を加えて 1.5 A の電流が流れる電熱線の電力は、6×1.5＝9 W です。「6V−9W」と表示された電熱線は、6 V の電圧を加えたときに 9 W の電力を消費します。"),
          ("電熱線の発熱量（熱量）はどうやって求めますか？", "熱量〔J〕＝電力〔W〕×時間〔秒〕で求めます。時間は秒になおします。9 W の電熱線に5分間（300秒）電流を流すと、発熱量は 9×300＝2700 J です。電力が大きいほど、時間が長いほど、発熱量は大きくなります。"),
          ("水が得た熱量はどうやって求めますか？", "水 1 g の温度を 1℃上げるのに必要な熱量は約 4.2 J なので、水が得た熱量〔J〕＝4.2×水の質量〔g〕×上昇温度〔℃〕で求めます。100 g の水の温度が 4.8℃上がったときは、4.2×100×4.8＝2016 J です。"),
          ("水が得た熱量が、電熱線の発熱量より小さくなるのはなぜですか？", "電熱線から出た熱の一部が、コップ、温度計、ガラス棒、まわりの空気などへ逃げて、水の温度上昇に使われないからです。発泡ポリスチレンのコップを使うのは、熱を伝えにくく、逃げる熱を少なくできるためです。計算問題では、ふつう「熱はすべて水の温度上昇に使われたものとする」という前提がつきます。"),
          ("電熱線に加える電圧を2倍にすると、電力は何倍になりますか？", "4倍になります。抵抗が変わらないとき、電圧を2倍にすると電流も2倍になり、電力は「電圧×電流」なので 2×2＝4倍です。6V−6W の電熱線（抵抗 6 Ω）では、6 V で 6 W、12 V で 24 W、3 V で 1.5 W になります。"),
          ("1 Wh や 1 kWh は、何 J ですか？", "1 Wh は、1 W の電力を1時間（3600秒）使ったときの電力量で、1 W×3600 秒＝3600 J です。1 kWh は 1000 Wh なので、3,600,000 J です。1200 W のドライヤーを10分使ったときの電力量は、200 Wh＝0.2 kWh＝720,000 J です。")],
    rel=[("denki-kairo", "🔌", "電気回路シミュレーター（直列・並列・オームの法則）"),
         ("atatamarikata", "🔥", "物のあたたまり方シミュレーター（金属・水・空気）"),
         ("kassha-shigoto", "🏗️", "滑車と仕事の原理シミュレーター（仕事・仕事率）"),
         ("denkidai-keisan", "💡", "電気代計算機"),
         ("led-setsuyaku", "💡", "LED電球の節約シミュ")],
    js=JS)

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print("既定の逃げる割合 LOSS0 = %.1f %%（発熱量 %.0f J・水が得た熱量 %.0f J・差 %.0f J）" % (LOSS0, _Q, _GOT, _Q - _GOT))
    for nm, r in HEATERS:
        p = 36 / r
        print(nm, "R=%g I=%.2f P=%g Q5=%g  上昇(0%%)=%.3f  上昇(%.1f%%)=%.3f" % (r, 6 / r, p, p * 300, rise(p, 300), LOSS0, rise(p, 300, 100, LOSS0)))
    for i, nm, _, w, s in APP:
        print(nm, w, "W", w / 100, "A", "10分:", w * 600, "J", w * 600 / 3600, "Wh", SRC[s])
