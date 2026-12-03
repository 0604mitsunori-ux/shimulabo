# -*- coding: utf-8 -*-
"""理科の授業向けシミュ：人のたんじょう（2026-12-03）
   hito-tanjou … 小5「動物の誕生」（B（2）ア（イ）人は，母体内で成長して生まれること）
   ①子宮の中での育ち（受精後0〜38週・大きさと体重のめやす・身近なものとのくらべ）
   ②子宮の中のつくり（子宮・たいばん・へそのお・羊水・たい児／養分などの流れ） ③メダカとくらべる ④たしかめクイズ
   ※ 学習指導要領の内容の取扱い（4）「人の受精に至る過程は取り扱わない」→ 受精卵から始める。
   数値の出どころ：
     受精卵 約0.1mm・約38週・たいばん／へそのお／羊水の働き・メダカとのくらべ … 千葉県教育委員会 学習シート／名古屋市科学館 展示解説
     受精後5〜9週の大きさ（頭からおしりまで）… 日本超音波医学会「超音波胎児計測の標準化と日本人の基準値」（2003）CRL の50パーセンタイル
     受精後16〜38週の体重 … 同 推定胎児体重（平均と±2SD）。妊娠週数−2週＝受精後の週数として当てはめ
     受精後10週からの身長、10・14週の体重 … 松戸市「妊娠とからだの変化」（妊娠月ごとのめやす。月の終わりごろの値として当てはめ）"""
import json
from common import slider, select, btn, stats, T, N, P

MEXT_SHO = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387014.htm"
CHIBA = "https://www.pref.chiba.lg.jp/kyouiku/shidou/gakuryoku/cc100/rika/documents/05r5.pdf"
JSUM = "https://www.jsog.or.jp/public/shusanki/kijunchi.pdf"
NAGOYA = "https://www.ncsm.city.nagoya.jp/exhibit_files/pdf/L459.pdf"
MATSUDO = "https://www.city.matsudo.chiba.jp/kosodate/matsudodekosodate/kosodatenavi/ninshinshitara/mamapapa/text.files/ninshinkarada29.pdf"
GAKKEN = "https://kids.gakken.co.jp/box/rika/05/pdf/B045104130.pdf"
GIFU = "https://www.ed.gifu-u.ac.jp/file/5_14.pdf"
CHIBIMUSU = "https://happylilac.net/pdf/pg0008-007.pdf"
YAMAMOTO = "https://www.jstage.jst.go.jp/article/suisan1932/6/2/6_2_105/_article/-char/ja"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)


# ---- 大きさ（受精後の週）
# 頭からおしりまでの長さ（mm）：日本超音波医学会 2003 表1-1 CRL 50パーセンタイル。妊娠7週0日＝受精後5週 … 妊娠11週0日＝受精後9週
#   受精後6週（妊娠8週0日）は 7週6日 12.5 と 8週1日 14.0 の間、受精後8週（妊娠10週0日）は 9週6日 27.6 と 10週1日 30.3 の間
CRL_MM = {5: 10.1, 6: (12.5 + 14.0) / 2, 7: 20.0, 8: (27.6 + 30.3) / 2, 9: 38.4}
# 身長（cm）：松戸市「妊娠とからだの変化」妊娠第3〜10月のめやす。月の終わり（妊娠12・16…40週）＝受精後10・14…38週に当てはめ
HT = {10: (7, 9), 14: (14, 18), 18: (25, 25), 22: (30, 30), 26: (35, 35), 30: (40, 40), 34: (45, 45), 38: (50, 50)}
# 体重（g）：受精後10・14週は松戸市（妊娠第3・4月）。16〜38週は日本超音波医学会 2003 表3-2 推定胎児体重（妊娠18〜40週0日）
WT_A = {10: 20, 14: 120}
EFW_M = [187, 247, 313, 387, 469, 560, 660, 771, 892, 1023, 1163, 1313, 1470, 1635, 1805, 1980, 2156, 2333, 2507, 2676, 2838, 2989, 3125]
EFW_LO = [126, 166, 211, 262, 320, 386, 461, 546, 639, 742, 853, 972, 1098, 1231, 1368, 1508, 1650, 1790, 1927, 2059, 2181, 2292, 2388]
EFW_HI = [247, 328, 416, 512, 617, 733, 859, 996, 1144, 1304, 1474, 1653, 1842, 2039, 2243, 2451, 2663, 2875, 3086, 3294, 3494, 3685, 3862]
assert len(EFW_M) == len(EFW_LO) == len(EFW_HI) == 23
WEEKS = 38
DAYS = WEEKS * 7          # 266日
MEDAKA_DAYS = 11          # 千葉県教育委員会 学習シート「11日くらい」。山本（1937）の式では水温25℃で約11.4日


def fcm(v):
    s = "%.1f" % v
    return s[:-2] if s.endswith(".0") else s

def len_of(w):
    if w == 0: return dict(t="直径 約0.1mm", sub="受精卵の大きさ", k="egg", lo=0.01, hi=0.01)
    if w <= 4: return dict(t="1cmより小さい", sub="5週ごろで約1cmになる", k="lt", lo=0, hi=1.0)
    if w <= 9:
        v = CRL_MM[w] / 10
        return dict(t="約%scm" % fcm(v), sub="頭からおしりまでの長さ", k="crl", lo=round(v, 3), hi=round(v, 3))
    if w in HT:
        lo, hi = HT[w]
        return dict(t=("約%dcm" % lo) if lo == hi else ("約%d〜%dcm" % (lo, hi)), sub="身長（頭から足の先まで）", k="ht", lo=lo, hi=hi)
    p = max(k for k in HT if k < w); n = min(k for k in HT if k > w)
    return dict(t="%d〜%dcmの間" % (HT[p][0], HT[n][1]), sub="身長（%d週と%d週のめやすの間）" % (p, n), k="rng", lo=HT[p][0], hi=HT[n][1])

def wt_of(w):
    if w <= 4: return dict(t="ごくわずか", sub="まだ、とても軽い", k="none")
    if w <= 9: return dict(t="20gより軽い", sub="10週ごろで約20g", k="lt", hi=20)
    if w in WT_A: return dict(t="約%dg" % WT_A[w], sub="めやす（個人差があります）", k="a", m=WT_A[w])
    if w < 14: return dict(t="20〜120gの間", sub="10週と14週のめやすの間", k="rng", lo=20, hi=120)
    if w == 15: return dict(t="120〜%dgの間" % EFW_M[0], sub="14週と16週のめやすの間", k="rng", lo=120, hi=EFW_M[0])
    i = w - 16
    return dict(t="約%dg" % EFW_M[i], sub="はば %d〜%dg" % (EFW_LO[i], EFW_HI[i]), k="efw", m=EFW_M[i], lo=EFW_LO[i], hi=EFW_HI[i])

LEN = [len_of(w) for w in range(WEEKS + 1)]
WT = [wt_of(w) for w in range(WEEKS + 1)]

# ---- ようす（はじめの週, おわりの週, 図の中の言い方, 数値らんの短い言い方, 説明）
STAGES = [
    (0, 1, "受精卵が育ち始める", "受精卵が育ち始める", "受精卵の直径は約0.1mm。母親の子宮の中で育ち始めます。"),
    (2, 3, "子宮のかべについて育つ", "子宮のかべにつく", "子宮のかべについて、少しずつ育っています。まだ1cmより小さい大きさです。"),
    (4, 7, "心ぞうが動き始める", "心ぞうが動き始める", "約4週で心ぞうが動き始めます。体はまだ小さく、7週ごろで頭からおしりまで約2cmです。"),
    (8, 15, "目や耳、手足の形がはっきりする", "目・耳・手足の形", "約8週で目や耳ができ、手や足の形がはっきりしてきます。"),
    (16, 23, "人らしい体の形になる", "人らしい体の形", "約16週で人らしい体の形になります。手や足を動かします。"),
    (24, 31, "体の向きを変え、よく動く", "よく動く", "約24週。体の向きを変えたり、手足を動かしたりして、よく動きます。"),
    (32, 35, "体が丸みをおびてくる", "体が丸みをおびる", "体が丸みをおびてきます。生まれる日が近づくと、頭を下にしていることが多くなります。"),
    (36, 37, "回転できないくらい大きくなる", "回転できない大きさ", "約36週。子宮の中で回転できないくらい大きくなります。"),
    (38, 38, "もうすぐ生まれる", "もうすぐ生まれる", "受精してから約38週。身長約50cm、体重約3000gほどになって生まれます（個人差があります）。"),
]
EVENTS = [(4, "心ぞうが動き始める"), (8, "目や耳、手足の形ができる"), (16, "人らしい体の形になる"),
          (24, "向きを変え、よく動く"), (36, "回転できないほど大きい"), (38, "生まれる（たんじょう）")]

PARTS = [
    ("shikyu", "子宮", "母親の体の中にあり、受精卵が育つところ。子どもは、生まれるまでここで育ちます。"),
    ("taiban", "たいばん", "母親からの養分などと、子どもがいらなくなった物を交かんするところ。子宮のかべについています。"),
    ("heso", "へそのお", "たいばんと子どもをつなぐ管。養分などを子どもに運び、いらなくなった物をたいばんへ運ぶ通り道です。"),
    ("yousui", "羊水", "子宮の中をみたしている液体。外からのしょうげきをやわらげて、子どもを守ります。"),
    ("taiji", "たい児", "母親の子宮の中で育っている子どものこと。へそのおを通して、養分などをもらって育ちます。"),
]

RATIO = round(DAYS / MEDAKA_DAYS)   # 266÷11＝24.2 → 約24倍
CMP = [
    ("育つところ", "水の中のたまごの中（水草などにつく）", "母親の子宮の中"),
    ("養分", "たまごの中にふくまれている養分", "へそのおを通して、母親からもらう"),
    ("日数", "約%d日でふ化（水温25℃くらい）" % MEDAKA_DAYS, "約%d週（約%d日）でたんじょう" % (WEEKS, DAYS)),
    ("大きさ", "たまごの直径 約1mm", "受精卵の直径 約0.1mm"),
    ("にた点", "どちらも受精卵から育ち始め、少しずつ体ができて、親とにたすがたになる", ""),
]

QUIZ = [
    dict(q="受精卵は、母親の体の中のどこで育ちますか。", c=["子宮", "たいばん", "へそのお"], a=0,
         ex="受精卵は、母親の子宮の中で育ちます。子どもは生まれるまで子宮の中にいます。", hl="shikyu"),
    dict(q="人の子どもは、受精してからおよそ何週間で生まれますか。", c=["約4週間", "約20週間", "約38週間"], a=2,
         ex="人は、受精してから約38週間（約%d日）で生まれます。" % DAYS, hl=""),
    dict(q="たいばんと子どもをつないでいて、養分などの通り道になっているものは何ですか。", c=["羊水", "へそのお", "子宮"], a=1,
         ex="へそのおは、たいばんと子どもをつなぐ管です。養分などを子どもに運び、いらなくなった物をたいばんへ運びます。", hl="heso"),
    dict(q="羊水には、どんなはたらきがありますか。", c=["養分をつくる", "子どもに空気を送る", "外からのしょうげきをやわらげて、子どもを守る"], a=2,
         ex="子宮の中は羊水でみたされていて、外からのしょうげきをやわらげ、子どもを守っています。", hl="yousui"),
    dict(q="メダカと人の育ち方で、ちがうところはどれですか。", c=["メダカはたまごの中の養分で育ち、人は母親から養分をもらって育つ", "メダカも人も、たまごの中の養分だけで育つ", "メダカは受精卵から育つが、人は受精卵から育たない"], a=0,
         ex="メダカはたまごの中の養分で育ちます。人は、へそのおを通して母親から養分をもらって育ちます。どちらも受精卵から育ち始めます。", hl="taiban"),
]

DATA = dict(len=LEN, wt=WT, stage=[list(s) for s in STAGES], ev=[list(e) for e in EVENTS], parts=[list(p) for p in PARTS],
            cmp=[list(c) for c in CMP], quiz=QUIZ, md=MEDAKA_DAYS, days=DAYS, ratio=RATIO)

SIMS = []

STAGE = r'''
<style>
.ht-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.ht-tabs button{flex:1 1 140px;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 8px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink-2);cursor:pointer;}
.ht-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
.ht-cap{display:none;width:100%;box-sizing:border-box;margin:8px 0 0;padding:8px 12px;border-radius:10px;background:#ecfeff;border:1px solid #a5f3fc;font-size:13.5px;font-weight:700;color:#155e75;line-height:1.6;min-height:3.9em;text-align:left;}
@media(max-width:540px){.ht-cap{display:block;}}
</style>
<div class="ht-tabs" role="tablist">
  <button type="button" data-m="grow" class="on">① 子宮の中での育ち</button>
  <button type="button" data-m="parts">② 子宮の中のつくり</button>
  <button type="button" data-m="cmp">③ メダカとくらべる</button>
  <button type="button" data-m="quiz">④ たしかめクイズ</button>
</div>
<canvas id="cv" class="lab light" width="640" height="470" aria-label="母親の子宮の中で子どもが育つようすの模式図。受精してからの週数を進めると、受精卵から少しずつ体ができ、大きくなるようすが見られます"></canvas>
<p id="mcap" class="ht-cap" aria-live="polite"></p>
'''

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); let W=cv.width, H=cv.height; const W0=W, H0=H; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  const D=__DATA__;
  // 状態（window.__t.s から見える）
  const S={mode:'grow',wk:14,playing:false,speed:1,flow:true,labels:true,sel:null,shake:0,day:0,cmpPlay:false,kick:0,t:0,seen:{},quiz:{i:0,ans:-1,ok:0,done:false}};
  let capText='', narrow=false, PG=null, QR=null, GP=null;
  // はばのせまい画面（スマホ）では、横の説明らんを図の下に回す。画面ごとに高さを変える
  const mqN=window.matchMedia?window.matchMedia('(max-width:540px)'):{matches:false};
  const NH={grow:628,parts:612,cmp:528,quiz:478};
  function fit(){ narrow=!!mqN.matches; const w=narrow?424:W0, h=narrow?NH[S.mode]:H0; if(w!==W||h!==H){ W=w; H=h; cv.width=W*dpr; cv.height=H*dpr; ctx.setTransform(dpr,0,0,dpr,0,0); } }
  const h1=document.querySelector('.sim-head h1'); if(h1&&!h1.children.length){ const t=h1.textContent, i=t.indexOf('（'); if(i>0){ h1.textContent=t.slice(0,i); const sp=document.createElement('span'); sp.style.display='inline-block'; sp.textContent=t.slice(i); h1.appendChild(sp); } }
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI",Meiryo,sans-serif';
  const TAU=Math.PI*2, PI=Math.PI;
  function lerp(a,b,t){ return a+(b-a)*t; }
  function seg(x,a,b){ return clamp((x-a)/(b-a),0,1); }
  function sm(t){ t=clamp(t,0,1); return t*t*(3-2*t); }
  function pl(x,p){ if(x<=p[0][0]) return p[0][1]; for(let i=1;i<p.length;i++){ if(x<=p[i][0]){ const a=p[i-1], b=p[i]; return a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0]); } } return p[p.length-1][1]; }
  function hsh(i){ const s=Math.sin(i*127.1+311.7)*43758.5453; return s-Math.floor(s); }
  function tx(s,x,y,size,col,align,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.textAlign=align||'left'; ctx.fillStyle=col; ctx.fillText(s,x,y); ctx.textAlign='left'; }
  function tw_(s,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(s).width; }
  function rr(x,y,w,h,r){ r=Math.min(r,w/2,h/2); ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function box(x,y,w,h,r,fill,stroke,lw){ rr(x,y,w,h,r); if(fill){ ctx.fillStyle=fill; ctx.fill(); } if(stroke){ ctx.strokeStyle=stroke; ctx.lineWidth=lw||1.5; ctx.stroke(); } }
  function dot(x,y,r,col){ ctx.beginPath(); ctx.arc(x,y,r,0,TAU); ctx.fillStyle=col; ctx.fill(); }
  function lines(s,maxW,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; const out=[]; let line=''; for(const ch of s){ if(line&&ctx.measureText(line+ch).width>maxW&&'、。）」ー？！'.indexOf(ch)<0){ out.push(line); line=ch; } else line+=ch; } if(line) out.push(line); return out; }
  function para(s,x,y,maxW,lh,size,col,bold,align){ const L=lines(s,maxW,size,bold); L.forEach((l,i)=>tx(l,x,y+i*lh,size,col,align,bold)); return y+L.length*lh; }
  function bz(P,t){ const u=1-t; return [u*u*u*P[0][0]+3*u*u*t*P[1][0]+3*u*t*t*P[2][0]+t*t*t*P[3][0], u*u*u*P[0][1]+3*u*u*t*P[1][1]+3*u*t*t*P[2][1]+t*t*t*P[3][1]]; }
  function bzT(P,t){ const u=1-t; return [3*(u*u*(P[1][0]-P[0][0])+2*u*t*(P[2][0]-P[1][0])+t*t*(P[3][0]-P[2][0])), 3*(u*u*(P[1][1]-P[0][1])+2*u*t*(P[2][1]-P[1][1])+t*t*(P[3][1]-P[2][1]))]; }
  function rot2(v,a){ const c=Math.cos(a), s=Math.sin(a); return [v[0]*c-v[1]*s, v[0]*s+v[1]*c]; }
  function bg(){ ctx.clearRect(0,0,W,H); ctx.fillStyle='#f7fbff'; ctx.fillRect(0,0,W,H); }
  function wkI(){ return clamp(Math.floor(S.wk+1e-6),0,38); }
  function stageOf(w){ for(const s of D.stage){ if(w>=s[0]&&w<=s[1]) return s; } return D.stage[D.stage.length-1]; }
  function partOf(id){ for(const p of D.parts){ if(p[0]===id) return p; } return null; }

  // ===== 子宮（洋なしの形→育つとたまご形に近づく）。n=1 でくびれが強い
  function wombPath(cx,cy,a,b,n){ const nw=a*lerp(0.34,0.15,n), kx=lerp(0.78,0.30,n), ky=lerp(0.99,0.66,n), my=lerp(0.56,0.46,n); ctx.beginPath(); ctx.moveTo(cx-nw,cy+b);
    ctx.bezierCurveTo(cx-a*kx,cy+b*ky, cx-a,cy+b*my, cx-a,cy-0.15*b); ctx.bezierCurveTo(cx-a,cy-0.85*b, cx-0.55*a,cy-b, cx,cy-b);
    ctx.bezierCurveTo(cx+0.55*a,cy-b, cx+a,cy-0.85*b, cx+a,cy-0.15*b); ctx.bezierCurveTo(cx+a,cy+b*my, cx+a*kx,cy+b*ky, cx+nw,cy+b); ctx.closePath(); }
  function wombGeom(cx,cy,a,b,n,pg){ const wall=Math.max(7,a*0.13), ia=a-wall, ib=b-wall*1.2, icy=cy-wall*0.2;
    const Q=[[cx,icy-ib],[cx+0.55*ia,icy-ib],[cx+ia,icy-0.85*ib],[cx+ia,icy-0.15*ib]];
    const pt=bz(Q,0.6), tg=bzT(Q,0.6), tl=Math.hypot(tg[0],tg[1]), tn=[tg[0]/tl,tg[1]/tl], nin=[-tn[1],tn[0]];
    const pw=ia*0.50*lerp(0.35,1,pg), ph=ia*0.21*pg;
    return {cx:cx,cy:cy,a:a,b:b,n:n,wall:wall,ia:ia,ib:ib,icy:icy,pt:pt,tn:tn,nin:nin,pw:pw,ph:ph,pg:pg,pc:[pt[0]+nin[0]*ph*0.8,pt[1]+nin[1]*ph*0.8]}; }
  function wombFor(wk,cx,cy,sc){ const g1=sm(seg(wk,0,38)); return wombGeom(cx,cy,lerp(94,142,g1)*sc,lerp(118,180,g1)*sc,1-sm(seg(wk,8,30)),sm(seg(wk,2,12))); }
  function drawWomb(g,o){ o=o||{}; const t=S.t;
    wombPath(g.cx,g.cy,g.a,g.b,g.n); ctx.fillStyle='#f8b4c4'; ctx.fill(); ctx.lineWidth=o.hl==='wall'?5:2.2; ctx.strokeStyle=o.hl==='wall'?'#f59e0b':'#e58aa0'; ctx.stroke();
    wombPath(g.cx,g.icy,g.ia,g.ib,g.n); const gr=ctx.createLinearGradient(0,g.icy-g.ib,0,g.icy+g.ib); gr.addColorStop(0,'#e8f7fe'); gr.addColorStop(1,'#bfe6f7'); ctx.fillStyle=gr; ctx.fill(); ctx.lineWidth=1.4; ctx.strokeStyle='#eda3b5'; ctx.stroke();
    ctx.strokeStyle='#e58aa0'; ctx.lineWidth=Math.max(1.2,g.wall*0.14); ctx.beginPath(); ctx.moveTo(g.cx,g.icy+g.ib+1); ctx.lineTo(g.cx,g.cy+g.b-1); ctx.stroke();
    ctx.save(); wombPath(g.cx,g.icy,g.ia,g.ib,g.n); ctx.clip();
    if(o.hl==='fluid'){ ctx.fillStyle='rgba(56,189,248,.30)'; ctx.fillRect(g.cx-g.a,g.cy-g.b,g.a*2,g.b*2); }
    const nb=o.mini?5:10; for(let i=0;i<nb;i++){ const px=g.cx+(hsh(i)*2-1)*g.ia*0.8+Math.sin(t*0.5+i)*4, py=g.icy+g.ib-((t*7*(0.5+hsh(i+20))+hsh(i+40)*400)%(g.ib*2)); dot(px,py,(o.mini?0.9:1.5)+hsh(i+7)*(o.mini?1:2.2),'rgba(255,255,255,.6)'); }
    if(g.pg>0.02){ ctx.save(); ctx.translate(g.pt[0],g.pt[1]); ctx.rotate(Math.atan2(g.tn[1],g.tn[0])); ctx.beginPath(); ctx.ellipse(0,0,g.pw,g.ph,0,0,TAU); ctx.fillStyle='#cf5f78'; ctx.fill(); if(o.hl==='plac'){ ctx.lineWidth=5; ctx.strokeStyle='#f59e0b'; ctx.stroke(); }
      ctx.fillStyle='rgba(255,255,255,.24)'; for(let i=-2;i<=2;i++){ ctx.beginPath(); ctx.arc(i*g.pw*0.34,g.ph*0.45,g.ph*0.2,0,TAU); ctx.fill(); } ctx.restore(); }
    ctx.restore(); }

  // ===== 子ども（たい児）の模式図。左向き・体を丸めたすがた。大きさ size＝頭からおしりまで
  const BELLY=[-0.02,0.11];
  function belly(x,y,s,rot){ const v=rot2(BELLY,rot); return [x+v[0]*s,y+v[1]*s]; }
  function drawBaby(x,y,size,rot,wk,o){ o=o||{}; const t=S.t+(o.ph||0), s=size;
    const g=sm(seg(wk,6,14)), ll=sm(seg(wk,4.5,13)), tail=1-sm(seg(wk,6,10)), fat=sm(seg(wk,26,36)), act=(o.act==null?1:o.act), kick=o.kick||0;
    const hr=lerp(0.285,0.215,sm(seg(wk,8,30)));
    const SK=wk<8?'#ffd6cf':'#ffddcc', OL=o.hl?'#f59e0b':'#e2947f', SH=wk<8?'#f8c3ba':'#f6c6b3';
    const ow=(o.hl?3.4:Math.max(1.1,Math.min(2.2,s*0.018)))/s;
    const Hc=[-0.05,-0.235], Nk=[0.07,-0.05], Cc=[0.21,0.10], Pp=[0.06,0.27], tw=lerp(0.20,0.30,g)+0.05*fat;
    const sw=Math.sin(t*1.3)*act, sw2=Math.sin(t*0.9+1)*act;
    const J=[0.05,0.27], lk=rot2([-0.21*ll,-0.07*ll],sw2*0.10-kick*0.2), K=[J[0]+lk[0],J[1]+lk[1]], lf=rot2([0.03*ll,0.19*ll],sw2*0.16+kick*1.0), F=[K[0]+lf[0],K[1]+lf[1]], ft=rot2([-0.075*ll,0.012*ll],sw2*0.16+kick*1.0), Ft=[F[0]+ft[0],F[1]+ft[1]];
    const Sh=[0.02,-0.03], ae=rot2([-0.13*ll,0.10*ll],sw*0.16), E=[Sh[0]+ae[0],Sh[1]+ae[1]], ah=rot2([-0.09*ll,-0.11*ll],sw*0.34), Hd=[E[0]+ah[0],E[1]+ah[1]];
    const lwL=(0.092+0.022*fat)*lerp(0.75,1,ll), lwA=(0.068+0.016*fat)*lerp(0.75,1,ll);
    ctx.save(); ctx.translate(x,y); ctx.rotate(rot); ctx.scale(s,s); ctx.lineCap='round'; ctx.lineJoin='round';
    const limb=(A,B,C,w,col,er,E2)=>{ for(let p=0;p<2;p++){ ctx.strokeStyle=p?col:OL; ctx.fillStyle=p?col:OL; ctx.lineWidth=w+(p?0:ow*2); ctx.beginPath(); ctx.moveTo(A[0],A[1]); ctx.lineTo(B[0],B[1]); ctx.lineTo(C[0],C[1]); if(E2) ctx.lineTo(E2[0],E2[1]); ctx.stroke(); if(er){ ctx.beginPath(); ctx.arc(C[0],C[1],er+(p?0:ow),0,TAU); ctx.fill(); } } };
    for(let p=0;p<2;p++){ const ex=p?0:ow*2; ctx.strokeStyle=p?SK:OL; ctx.fillStyle=p?SK:OL;
      if(tail>0.03){ ctx.lineWidth=0.085*tail+0.02+ex; ctx.beginPath(); ctx.moveTo(Pp[0],Pp[1]+0.03); ctx.quadraticCurveTo(0.0,0.47,-0.10-0.06*tail,0.40-0.07*tail); ctx.stroke(); }
      ctx.lineWidth=tw+ex; ctx.beginPath(); ctx.moveTo(Nk[0],Nk[1]); ctx.quadraticCurveTo(Cc[0],Cc[1],Pp[0],Pp[1]); ctx.stroke();
      ctx.beginPath(); ctx.arc(Hc[0],Hc[1],hr+ex/2,0,TAU); ctx.fill();
      if(g>0.3){ ctx.beginPath(); ctx.arc(Hc[0]-hr*0.96,Hc[1]+hr*0.24,hr*0.13*g+ex/2,0,TAU); ctx.fill(); } }
    if(ll>0.08){ limb(J,K,F,lwL,SK,0,ll>0.5?Ft:null); limb(Sh,E,Hd,lwA,SK,lwA*0.68,null); }
    if(s>=30){ const ex_=Hc[0]-hr*0.46, ey_=Hc[1]+hr*0.06, ea=seg(wk,6,8);
      if(ea>0){ ctx.globalAlpha=ea; if(wk<11){ dot(ex_,ey_,hr*0.10,'#5b4636'); } else { ctx.strokeStyle='#6b4f3f'; ctx.lineWidth=Math.max(0.012,1.4/s); ctx.beginPath(); ctx.arc(ex_,ey_-hr*0.05,hr*0.17,0.15*PI,0.85*PI); ctx.stroke(); } ctx.globalAlpha=1; }
      const ra=seg(wk,7,9); if(ra>0){ ctx.globalAlpha=ra; ctx.fillStyle=SH; ctx.strokeStyle=OL; ctx.lineWidth=Math.max(0.01,1/s); ctx.beginPath(); ctx.ellipse(Hc[0]+hr*0.26,Hc[1]+hr*0.14,hr*0.15,hr*0.21,0.2,0,TAU); ctx.fill(); ctx.stroke(); ctx.globalAlpha=1; }
      if(wk>=12){ ctx.fillStyle='rgba(255,130,130,.38)'; ctx.beginPath(); ctx.ellipse(Hc[0]-hr*0.42,Hc[1]+hr*0.46,hr*0.2,hr*0.13,0,0,TAU); ctx.fill(); }
      if(wk>=14){ ctx.strokeStyle='#c2756a'; ctx.lineWidth=Math.max(0.012,1.2/s); ctx.beginPath(); ctx.arc(Hc[0]-hr*0.74,Hc[1]+hr*0.50,hr*0.09,0.1*PI,0.75*PI); ctx.stroke(); }
      const ha=seg(wk,18,26); if(ha>0){ const a0=-0.74*PI; ctx.fillStyle='rgba(120,82,62,'+(0.45*ha).toFixed(2)+')'; ctx.beginPath(); ctx.arc(Hc[0],Hc[1],hr,a0,-0.02*PI); ctx.quadraticCurveTo(Hc[0]+hr*0.42,Hc[1]-hr*1.12,Hc[0]+hr*Math.cos(a0),Hc[1]+hr*Math.sin(a0)); ctx.fill(); } }
    if(wk>=4&&wk<14&&s>=22&&!o.noHeart){ const pu=Math.pow(Math.max(0,Math.sin(t*14)),3), ha2=wk<10?0.95:lerp(0.95,0,seg(wk,10,14)), r0=(wk<10?0.055:0.04)*(1+0.3*pu);
      ctx.globalAlpha=ha2; dot(0.08,0.03,r0,'#ef4444'); ctx.globalAlpha=ha2*0.6*pu; ctx.strokeStyle='#ef4444'; ctx.lineWidth=0.014; ctx.beginPath(); ctx.arc(0.08,0.03,r0*1.9,0,TAU); ctx.stroke(); ctx.globalAlpha=1; }
    ctx.restore(); }
  function cordPts(g,bw,bd){ const L=Math.hypot(bw[0]-g.pc[0],bw[1]-g.pc[1]), c2=[bw[0]+bd[0]*L*0.45,bw[1]+bd[1]*L*0.45], q=[g.pc[0]+g.nin[0]*L*0.35,g.pc[1]+g.nin[1]*L*0.35];
    return [g.pc,[lerp(q[0],c2[0],0.3)+Math.sin(S.t*0.8)*L*0.03,lerp(q[1],c2[1],0.3)],c2,bw]; }
  function drawCord(P,w,hl){ ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(P[0][0],P[0][1]); ctx.bezierCurveTo(P[1][0],P[1][1],P[2][0],P[2][1],P[3][0],P[3][1]); ctx.lineWidth=w+(hl?7:2.4); ctx.strokeStyle=hl?'#f59e0b':'#d77f98'; ctx.stroke(); ctx.lineWidth=w; ctx.strokeStyle='#fbd0db'; ctx.stroke(); }
  const FRAC=[[0,0.03],[4,0.10],[8,0.22],[12,0.34],[16,0.44],[24,0.60],[32,0.74],[38,0.80]];
  function pose(g,wk){ const t=S.t, bs=pl(wk,FRAC)*2*g.ib, act=wk>=36?0.2:(wk>=16?1:0.5);
    const rot=lerp(1.45,PI,sm(seg(wk,20,32)))+Math.sin(t*0.45)*0.2*act;
    const cx0=g.cx-g.ia*0.06*seg(wk,20,32), cy0=g.icy+g.ib*lerp(0.10,0.035,seg(wk,8,32));
    const near=[g.pc[0]+g.nin[0]*(bs*0.75+8),g.pc[1]+g.nin[1]*(bs*0.75+8)], k=sm(seg(wk,4,13));
    return {x:lerp(near[0],cx0,k)+Math.sin(t*0.37)*3*act, y:lerp(near[1],cy0,k)+Math.cos(t*0.31)*3*act, bs:bs, rot:rot, act:act}; }
  // 子宮の中身（受精卵の点 → へそのお＋子ども）
  function drawInside(g,wk,o){ o=o||{};
    if(wk<4){ const st=[g.cx-g.ia*0.25,g.icy-g.ib*0.15], k=sm(seg(wk,0,2)), q=[lerp(st[0],g.pt[0]+g.nin[0]*3,k),lerp(st[1],g.pt[1]+g.nin[1]*3,k)], r=(o.mini?1.5:2.4)+wk*0.3; dot(q[0],q[1],r+1.2,'#fff'); dot(q[0],q[1],r,'#f59e0b'); return {x:q[0],y:q[1],bs:0,tiny:true}; }
    const p=pose(g,wk), bw=belly(p.x,p.y,p.bs,p.rot), bd=[-Math.cos(p.rot),-Math.sin(p.rot)], P=cordPts(g,bw,bd);
    drawCord(P,clamp(p.bs*0.045,1.4,o.mini?3.2:7),o.hlCord); drawBaby(p.x,p.y,p.bs,p.rot,wk,{act:p.act,kick:o.kick,hl:o.hlBaby}); p.P=P; return p; }

  // ===== ① 子宮の中での育ち
  function drawBubble(wk,tg,tr){ const bx=72, by=386, r=56, al=1-seg(wk,9,10); if(al<=0) return; const wi=wkI(); ctx.save(); ctx.globalAlpha=al;
    const a=Math.atan2(tg[1]-by,tg[0]-bx); ctx.strokeStyle='#0e7490'; ctx.lineWidth=1.5; ctx.setLineDash([4,3]); ctx.beginPath(); ctx.moveTo(tg[0]-Math.cos(a)*tr,tg[1]-Math.sin(a)*tr); ctx.lineTo(bx+Math.cos(a)*r,by+Math.sin(a)*r); ctx.stroke(); ctx.setLineDash([]);
    ctx.beginPath(); ctx.arc(tg[0],tg[1],tr,0,TAU); ctx.stroke();
    dot(bx,by,r,'#f2fbff'); ctx.lineWidth=3; ctx.strokeStyle='#0e7490'; ctx.beginPath(); ctx.arc(bx,by,r,0,TAU); ctx.stroke();
    ctx.save(); ctx.beginPath(); ctx.arc(bx,by,r-2,0,TAU); ctx.clip();
    if(wi===0){ dot(bx,by+2,25,'#fff6d2'); ctx.strokeStyle='#e7b84f'; ctx.lineWidth=2.2; ctx.beginPath(); ctx.arc(bx,by+2,25,0,TAU); ctx.stroke(); dot(bx+3,by,8,'#f8dc93'); tx('受精卵',bx,by-34,12,'#0e7490','center',true); tx('約0.1mm',bx,by+45,11.5,'#475569','center',true); }
    else if(wi===1){ ctx.strokeStyle='#e7b84f'; ctx.lineWidth=2; for(let i=0;i<7;i++){ const an=i*TAU/6, rx=i<6?Math.cos(an)*13:0, ry=i<6?Math.sin(an)*13:0; dot(bx+rx,by+ry,8.6,'#fff6d2'); ctx.beginPath(); ctx.arc(bx+rx,by+ry,8.6,0,TAU); ctx.stroke(); } ctx.beginPath(); ctx.arc(bx,by,25,0,TAU); ctx.stroke(); tx('育ち始める',bx,by+43,10.5,'#475569','center',true); }
    else if(wi<=3){ ctx.fillStyle='#f8b4c4'; ctx.beginPath(); ctx.ellipse(bx,by-r-12,r*1.3,44,0,0,TAU); ctx.fill(); const rx=17+(wi-2)*4, ry=13+(wi-2)*3; ctx.beginPath(); ctx.ellipse(bx,by-26+ry,rx,ry,0,0,TAU); ctx.fillStyle='#ffd6cf'; ctx.fill(); ctx.strokeStyle='#e2947f'; ctx.lineWidth=1.8; ctx.stroke(); tx('子宮のかべ',bx,by-36,10.5,'#9d174d','center',true); tx('1cmより小さい',bx,by+37,10,'#475569','center',true); }
    else { drawBaby(bx+2,by+4,lerp(64,88,seg(wk,4,9)),0,wk,{act:0.6}); }
    ctx.restore(); tx('大きくした図',bx,by+r+17,12,'#0e7490','center',true); ctx.restore(); }
  function drawSizeCard(x,y,w,h){ const wi=wkI(), L=D.len[wi], G=D.wt[wi]; box(x,y,w,h,10,'#fff','#fbcfe8',1.5); tx('大きさと体重（めやす）',x+10,y+20,12.5,'#be185d','left',true);
    tx('大きさ',x+10,y+43,11.5,'#64748b'); tx(L.t,x+w-10,y+44,L.t.length>8?14:16,'#0f172a','right',true); tx(L.sub,x+w-10,y+60,10.5,'#64748b','right');
    tx('体重',x+10,y+84,11.5,'#64748b'); tx(G.t,x+w-10,y+85,G.t.length>8?14:16,'#0f172a','right',true); tx(G.sub,x+w-10,y+101,10.5,'#64748b','right'); }
  function cmpTexts(wi){ const L=D.len[wi], G=D.wt[wi];
    if(L.k==='egg') return ['受精卵は直径 約0.1mm','1mmの目もりの10分の1'];
    if(L.k==='lt') return ['1円玉（直径2cm）の','半分より小さい'];
    if(L.k==='crl') return ['頭からおしりまで '+L.t, Math.abs(L.hi-2)<0.05?'1円玉の直径と同じくらい':'1円玉の直径の 約'+(L.hi/2).toFixed(1)+'倍'];
    return ['身長 '+L.t, G.k==='efw'?'体重は500mLの水 約'+(G.m/500).toFixed(1)+'本分':(G.k==='a'?'体重は1円玉 約'+G.m+'枚分':'体重 '+G.t)]; }
  function drawCompare(x,y,w,h){ const wi=wkI(), L=D.len[wi]; box(x,y,w,h,10,'#fff','#bae6fd',1.5); tx('身近なものとくらべる',x+10,y+20,12.5,'#0e7490','left',true);
    const gx=x+12, gy=y+30, gw=w-24;
    if(L.k==='egg'){ const u=gw/10; box(gx,gy+22,gw,24,3,'#fef3c7','#eab308',1.2); ctx.strokeStyle='#a16207'; ctx.lineWidth=1; for(let i=0;i<=10;i++){ ctx.beginPath(); ctx.moveTo(gx+i*u,gy+22); ctx.lineTo(gx+i*u,gy+22+(i%5===0?13:8)); ctx.stroke(); }
      tx('ものさしの1cm（1目もり＝1mm）',gx,gy+60,10.5,'#854d0e'); dot(gx+u*0.5,gy+13,Math.max(1,u*0.05),'#ea580c'); tx('← 受精卵',gx+u*0.5+8,gy+17,11,'#c2410c','left',true); }
    else if(wi<=9){ const u=16, cy_=gy+31, cx_=gx+u+4; dot(cx_,cy_,u,'#e5e7eb'); ctx.strokeStyle='#9ca3af'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.arc(cx_,cy_,u,0,TAU); ctx.stroke(); ctx.beginPath(); ctx.arc(cx_,cy_,u-3,0,TAU); ctx.stroke(); tx('1',cx_,cy_+5.5,15,'#6b7280','center',true);
      tx('1円玉',cx_,gy+64,10.5,'#64748b','center'); const bx_=cx_+u+22;
      if(L.k==='lt'){ ctx.beginPath(); ctx.ellipse(bx_+8,cy_,5,4,0,0,TAU); ctx.fillStyle='#ffd6cf'; ctx.fill(); ctx.strokeStyle='#e2947f'; ctx.lineWidth=1.2; ctx.stroke(); tx('子ども',bx_+8,gy+64,10.5,'#64748b','center'); }
      else { const l=L.hi*u; drawBaby(bx_+l*0.38,cy_+l*0.03,l,0,S.wk,{act:0,noHeart:true}); ctx.strokeStyle='#475569'; ctx.lineWidth=1; const lx=bx_+l*0.78+6; ctx.beginPath(); ctx.moveTo(lx,cy_-l/2); ctx.lineTo(lx,cy_+l/2); ctx.moveTo(lx-3,cy_-l/2); ctx.lineTo(lx+3,cy_-l/2); ctx.moveTo(lx-3,cy_+l/2); ctx.lineTo(lx+3,cy_+l/2); ctx.stroke(); tx(L.t,lx+5,cy_+4,10.5,'#475569'); } }
    else { const u=gw/50; box(gx,gy+4,Math.max(6,L.hi*u),15,4,'#fed7aa','#fb923c',1.2); if(L.lo<L.hi) box(gx,gy+4,L.lo*u,15,4,'#fdba74'); if(L.hi>=25) tx('子どもの身長',gx+6,gy+15.5,10.5,'#7c2d12','left',true); else tx('子どもの身長',gx+Math.max(6,L.hi*u)+6,gy+15,10.5,'#c2410c');
      box(gx,gy+26,30*u,14,2,'#fef3c7','#eab308',1.2); ctx.strokeStyle='#a16207'; ctx.lineWidth=1; for(let i=0;i<=30;i+=5){ ctx.beginPath(); ctx.moveTo(gx+i*u,gy+26); ctx.lineTo(gx+i*u,gy+26+(i%10===0?8:5)); ctx.stroke(); } tx('30cmものさし',gx+30*u+6,gy+37,10.5,'#854d0e');
      ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(gx,gy+47); ctx.lineTo(gx+gw,gy+47); ctx.stroke(); for(let i=0;i<=50;i+=10){ ctx.beginPath(); ctx.moveTo(gx+i*u,gy+44); ctx.lineTo(gx+i*u,gy+50); ctx.stroke(); tx(String(i),gx+i*u,gy+62,10,'#64748b',i===50?'right':(i===0?'left':'center')); } }
    const T2=cmpTexts(wi); tx(T2[0],x+10,y+h-28,12,'#0f172a','left',true); tx(T2[1],x+10,y+h-11,12,'#0f172a','left',true); }
  function drawChecklist(x,y,w,h){ const wi=wkI(); box(x,y,w,h,10,'#fff','#bbf7d0',1.5); tx('育ちのようす（めやす）',x+10,y+20,12.5,'#15803d','left',true);
    D.ev.forEach((e,i)=>{ const yy=y+32+i*25, on=wi>=e[0]; box(x+8,yy,38,19,9.5,on?'#16a34a':'#e2e8f0'); tx('約'+e[0]+'週',x+27,yy+14,10.5,on?'#fff':'#64748b','center',true); tx(e[1],x+50,yy+14,11.5,on?'#14532d':'#94a3b8','left',on); }); }
  function drawGrow(){ bg(); const wk=S.wk, wi=wkI(), st=stageOf(wi);
    tx('受精してから',14,22,12.5,'#64748b'); tx(wi+'週',14,51,28,'#0e7490','left',true); tx('（'+(wi*7)+'日）',18+tw_(wi+'週',28,true),51,13,'#64748b');
    const pw=tw_(st[2],13.5,true)+22; box(412-pw,14,pw,27,13.5,'#0e7490'); tx(st[2],412-pw/2,32.5,13.5,'#fff','center',true);
    const g=wombFor(wk,212,262,1); drawWomb(g,{}); const p=drawInside(g,wk,{kick:S.kick}); GP=p;
    if(wk<10) drawBubble(wk,[p.x,p.y],p.tiny?7:Math.max(9,p.bs*0.6));
    if(S.kick>0.05&&wk>=10){ const a=Math.min(1,S.kick*2); ctx.globalAlpha=a; const kx=clamp(p.x+p.bs*0.5,60,380), ky=clamp(p.y-p.bs*0.45,90,420); box(kx-28,ky-17,56,24,12,'#fff','#fb923c',1.5); tx('ポコッ',kx,ky,12.5,'#c2410c','center',true); ctx.globalAlpha=1; }
    tx('※ 模式図です。大きさの比は、じっさいとちがいます',412,460,11,'#94a3b8','right');
    if(narrow){ drawSizeCard(8,476,200,144); drawCompare(216,476,200,144); }
    else { drawSizeCard(430,8,202,112); drawCompare(430,128,202,146); drawChecklist(430,282,202,180); } }

  // ===== ② 子宮の中のつくり
  const LB={shikyu:[14,100],taiban:[322,66],heso:[340,250],yousui:[14,392],taiji:[6,286]};
  function flowDots(P,r,off,n){ for(let k=0;k<n;k++){ const u=(S.t*0.16+k/n)%1, p=bz(P,u), tg=bzT(P,u), l=Math.hypot(tg[0],tg[1])||1; dot(p[0]-tg[1]/l*off,p[1]+tg[0]/l*off,r,k%2?'#38bdf8':'#fb923c');
      const u2=1-((S.t*0.16+(k+0.5)/n)%1), q=bz(P,u2), tq=bzT(P,u2), l2=Math.hypot(tq[0],tq[1])||1; dot(q[0]+tq[1]/l2*off,q[1]-tq[0]/l2*off,r*0.92,'#8d6e63'); } }
  function cordZoom(x,y,w,h,horiz){ box(x,y,w,h,10,'#fff','#fbcfe8',1.5); tx('へそのおの中（大きくした図）',x+10,y+20,12.5,'#be185d','left',true);
    const tw0=horiz?w*0.52:w-24, tx0=x+12, ty0=y+30, th=50; box(tx0,ty0,tw0,th,12,'#fbd0db','#d77f98',2); ctx.strokeStyle='rgba(215,127,152,.6)'; ctx.setLineDash([5,4]); ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(tx0+8,ty0+th/2); ctx.lineTo(tx0+tw0-8,ty0+th/2); ctx.stroke(); ctx.setLineDash([]);
    ctx.save(); rr(tx0+2,ty0+2,tw0-4,th-4,10); ctx.clip(); const mv=S.flow?S.t:0; for(let k=0;k<6;k++){ const u=(mv*0.22+k/6)%1; dot(tx0+u*tw0,ty0+13,4.2,k%2?'#38bdf8':'#fb923c'); const u2=1-((mv*0.22+(k+0.5)/6)%1); dot(tx0+u2*tw0,ty0+th-13,3.9,'#8d6e63'); } ctx.restore();
    tx('たいばん',tx0,ty0+th+15,11,'#64748b'); tx('子ども',tx0+tw0,ty0+th+15,11,'#64748b','right');
    const lx=horiz?tx0+tw0+16:x+10, ly=horiz?y+40:ty0+th+38;
    tx('たいばん → 子ども',lx,ly,11.5,'#334155','left',true); dot(lx+5,ly+15,4.2,'#fb923c'); tx('養分',lx+14,ly+19,11.5,'#334155'); dot(lx+53,ly+15,4.2,'#38bdf8'); tx('酸素など',lx+62,ly+19,11.5,'#334155');
    tx('子ども → たいばん',lx,ly+41,11.5,'#334155','left',true); dot(lx+5,ly+56,4,'#8d6e63'); tx('いらなくなった物',lx+14,ly+60,11.5,'#334155'); }
  function chainCard(x,y,w,h){ box(x,y,w,h,10,'#fff','#fed7aa',1.5); tx('養分などのとどき方',x+10,y+21,12.5,'#c2410c','left',true); tx('母親の体 → たいばん',x+10,y+43,12.5,'#0f172a','left',true); tx('→ へそのお → 子ども',x+10,y+62,12.5,'#0f172a','left',true); }
  function infoCard(x,y,w,h){ const p=partOf(S.sel); box(x,y,w,h,10,'#fff','#a5f3fc',1.5);
    if(p){ tx(p[1],x+12,y+28,17,'#0e7490','left',true); para(p[2],x+12,y+52,w-24,20,13,'#0f172a'); }
    else { tx('名前とはたらき',x+12,y+24,13.5,'#0e7490','left',true); para('絵の中の部分や、ことばをタップすると、名前とはたらきが出ます。',x+12,y+46,w-24,19,12.5,'#334155'); }
    const n=Object.keys(S.seen).length; tx('見た部分  '+n+' / '+D.parts.length,x+12,y+h-12,11.5,'#64748b'); D.parts.forEach((q,i)=>dot(x+w-14-(D.parts.length-1-i)*13,y+h-16,4.5,S.seen[q[0]]?'#16a34a':'#e2e8f0')); }
  function drawParts(){ bg(); tx('子宮の中のつくり',14,25,15.5,'#0e7490','left',true); tx('受精後 約32週ごろの模式図',14,45,12,'#64748b');
    const sh=S.shake, ox=Math.sin(S.t*20)*9*sh, bxo=Math.sin(S.t*20-1.3)*2.2*sh;
    const g=wombGeom(210+ox,266,126,166,0,1); drawWomb(g,{hl:S.sel==='shikyu'?'wall':(S.sel==='yousui'?'fluid':(S.sel==='taiban'?'plac':null))});
    const bs=0.70*2*g.ib, px=210+bxo-g.ia*0.13, py=g.icy+g.ib*0.10+Math.cos(S.t*0.31)*2, rot=PI+Math.sin(S.t*0.45)*0.04;
    const bw=belly(px,py,bs,rot), bd=[-Math.cos(rot),-Math.sin(rot)], P=cordPts(g,bw,bd);
    // 母親の体 → たいばん（かべをこえて行き来する）
    const A0=[g.pt[0]-g.nin[0]*46,g.pt[1]-g.nin[1]*46], B0=[g.pt[0]+g.nin[0]*g.ph*0.3,g.pt[1]+g.nin[1]*g.ph*0.3];
    if(S.flow){ for(let k=0;k<3;k++){ const u=(S.t*0.3+k/3)%1; dot(lerp(A0[0],B0[0],u)+g.tn[0]*5,lerp(A0[1],B0[1],u)+g.tn[1]*5,3.2,k%2?'#38bdf8':'#fb923c'); const u2=1-((S.t*0.3+(k+0.5)/3)%1); dot(lerp(A0[0],B0[0],u2)-g.tn[0]*5,lerp(A0[1],B0[1],u2)-g.tn[1]*5,3,'#8d6e63'); } }
    tx('母親の体',A0[0]+10,A0[1]+2,12,'#9d174d','left',true);
    drawBaby(px,py,bs,rot,32,{act:0.3,kick:S.kick,hl:S.sel==='taiji'});
    drawCord(P,9,S.sel==='heso'); if(S.flow) flowDots(P,3.1,2.4,7); dot(bw[0],bw[1],4.2,'#d77f98');
    const TG={shikyu:[g.cx-0.66*g.a,g.cy-0.79*g.b],taiban:[g.pt[0]+g.nin[0]*g.ph*0.35,g.pt[1]+g.nin[1]*g.ph*0.35],heso:bz(P,0.45),yousui:[g.cx-0.62*g.ia,g.icy+0.62*g.ib],taiji:[px-bs*0.22,py+bs*0.0]};
    PG={g:g,px:px,py:py,bs:bs,P:P,lb:[]};
    if(S.labels){ D.parts.forEach(p=>{ const id=p[0], L=LB[id], w=tw_(p[1],14,true)+20, on=S.sel===id, t2=TG[id], cxl=L[0]+w/2, cyl=L[1]+14;
        const dx=t2[0]-cxl, dy=t2[1]-cyl, k=Math.min(1,Math.min(Math.abs((w/2)/(dx||1e-6)),Math.abs(14/(dy||1e-6)))); ctx.strokeStyle=on?'#f59e0b':'#475569'; ctx.lineWidth=on?2.2:1.4; ctx.beginPath(); ctx.moveTo(cxl+dx*k,cyl+dy*k); ctx.lineTo(t2[0],t2[1]); ctx.stroke(); dot(t2[0],t2[1],3.2,on?'#f59e0b':'#475569');
        box(L[0],L[1],w,28,14,on?'#f59e0b':'#fff',on?'#b45309':'#475569',1.6); tx(p[1],cxl,L[1]+19.5,14,on?'#fff':'#0f172a','center',true); PG.lb.push([id,L[0],L[1],w,28]); }); }
    if(sh>0.02){ ctx.globalAlpha=Math.min(1,sh*3); box(84,438,256,26,13,'#0e7490'); tx('ゆれても、羊水が子どもを守る',212,456,12.5,'#fff','center',true); ctx.globalAlpha=1; }
    if(narrow){ cordZoom(8,476,408,128,true); }
    else { infoCard(430,8,202,172); cordZoom(430,188,202,192,false); chainCard(430,388,202,74); } }
  function pick(id){ if(id&&partOf(id)){ S.sel=id; S.seen[id]=1; } else S.sel=null; }
  function hitParts(x,y){ if(!PG) return null; for(const b of PG.lb){ if(x>=b[1]-4&&x<=b[1]+b[3]+4&&y>=b[2]-6&&y<=b[2]+b[4]+6) return b[0]; }
    const g=PG.g; for(let i=0;i<=24;i++){ const p=bz(PG.P,i/24); if(Math.hypot(x-p[0],y-p[1])<13) return 'heso'; }
    const dx=x-g.pt[0], dy=y-g.pt[1], lx=dx*g.tn[0]+dy*g.tn[1], ly=dx*g.nin[0]+dy*g.nin[1]; if(ly>-6&&(lx*lx)/(g.pw*g.pw)+(ly*ly)/(g.ph*g.ph)<=1.25) return 'taiban';
    const v=rot2([x-PG.px,y-PG.py],-PI); if((v[0]*v[0])/Math.pow(PG.bs*0.37,2)+Math.pow(v[1]+PG.bs*0.03,2)/Math.pow(PG.bs*0.50,2)<=1) return 'taiji';
    wombPath(g.cx,g.icy,g.ia,g.ib,g.n); if(ctx.isPointInPath(x*dpr,y*dpr)) return 'yousui';
    wombPath(g.cx,g.cy,g.a,g.b,g.n); if(ctx.isPointInPath(x*dpr,y*dpr)) return 'shikyu';
    return null; }

  // ===== ③ メダカとくらべる
  function drawMedaka(cx,cy,r,day){ const f=day/D.md, t=S.t;
    if(f<1){ const wob=f>0.5?Math.sin(t*3)*0.08*seg(f,0.5,1):0; dot(cx,cy,r,'rgba(255,255,255,.9)'); ctx.lineWidth=2; ctx.strokeStyle='#7dd3fc'; ctx.beginPath(); ctx.arc(cx,cy,r,0,TAU); ctx.stroke();
      const yr=r*lerp(0.74,0.46,f), yx=cx-r*0.06*f, yy=cy+r*0.10*f; dot(yx,yy,yr,'#fde68a'); ctx.strokeStyle='#f2c94c'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.arc(yx,yy,yr,0,TAU); ctx.stroke();
      for(let i=0;i<3;i++) dot(yx+Math.cos(i*2.1+1)*yr*0.36,yy+Math.sin(i*2.1+1)*yr*0.36,yr*0.11,'rgba(245,158,11,.55)');
      if(f>0.02&&f<0.12) dot(yx,yy-yr*0.95,r*0.12,'#dbe4ea');
      if(f>=0.12){ const span=lerp(0.9,5.2,seg(f,0.12,1)), rb=yr+r*0.10, a0=-PI/2-0.5+wob, th=r*lerp(0.10,0.17,f); ctx.lineCap='round';
        ctx.strokeStyle='#8a9aa8'; ctx.lineWidth=th+2; ctx.beginPath(); ctx.arc(yx,yy,rb,a0,a0+span); ctx.stroke(); ctx.strokeStyle='#dbe4ea'; ctx.lineWidth=th; ctx.stroke();
        const hx=yx+Math.cos(a0)*rb, hy=yy+Math.sin(a0)*rb, ux=Math.cos(a0), uy=Math.sin(a0); dot(hx,hy,th*0.85+1,'#8a9aa8'); dot(hx,hy,th*0.85,'#dbe4ea');
        const ec=f>0.3?'#111827':'#8a9aa8'; dot(hx+ux*th*0.5+uy*th*0.15,hy+uy*th*0.5-ux*th*0.15,th*0.3,ec); dot(hx-ux*th*0.5+uy*th*0.15,hy-uy*th*0.5-ux*th*0.15,th*0.3,ec);
        if(f>0.2){ const pu=Math.pow(Math.max(0,Math.sin(t*14)),3), ah=a0+0.5; dot(yx+Math.cos(ah)*(rb-th*0.15),yy+Math.sin(ah)*(rb-th*0.15),th*0.26*(1+0.3*pu),'#ef4444'); } } }
    else { const aft=day-D.md, fx=cx+Math.sin(t*0.7)*r*0.5, fy=cy+Math.sin(t*1.1)*r*0.2, dir=Math.cos(t*0.7)>=0?1:-1, shr=1-seg(aft,0,3), L=r*0.95, tl=Math.sin(t*9)*r*0.08;
      ctx.save(); ctx.translate(fx,fy); ctx.scale(dir,1); ctx.lineJoin='round';
      ctx.beginPath(); ctx.moveTo(-L*0.72,tl*0.6); ctx.lineTo(-L*1.04,tl-r*0.17); ctx.lineTo(-L*0.95,tl); ctx.lineTo(-L*1.04,tl+r*0.17); ctx.closePath(); ctx.fillStyle='#eaf0f4'; ctx.fill(); ctx.strokeStyle='#8a9aa8'; ctx.lineWidth=1.3; ctx.stroke();
      ctx.beginPath(); ctx.moveTo(L*0.62,0); ctx.bezierCurveTo(L*0.56,-r*0.27,L*0.05,-r*0.24,-L*0.75,tl*0.6-r*0.03); ctx.lineTo(-L*0.75,tl*0.6+r*0.03); ctx.bezierCurveTo(L*0.05,r*0.26,L*0.56,r*0.28,L*0.62,0); ctx.fillStyle='#dbe4ea'; ctx.fill(); ctx.strokeStyle='#8a9aa8'; ctx.lineWidth=1.6; ctx.stroke();
      if(shr>0.05){ ctx.beginPath(); ctx.ellipse(L*0.2,r*0.17,r*0.2*shr,r*0.13*shr,0,0,TAU); ctx.fillStyle='#fde68a'; ctx.fill(); ctx.strokeStyle='#f2c94c'; ctx.lineWidth=1; ctx.stroke(); }
      dot(L*0.42,-r*0.05,r*0.085,'#111827'); dot(L*0.44,-r*0.07,r*0.026,'#fff'); ctx.restore(); } }
  function drawCmp(){ bg(); const d=S.day, hw=(W-24)/2, x1=8, x2=16+hw, py=34, ph=narrow?166:176, fs0=narrow?11.5:12.5;
    tx('メダカ',x1+hw/2,24,15,'#0369a1','center',true); tx('人',x2+hw/2,24,15,'#be185d','center',true);
    box(x1,py,hw,ph,12,'#eaf6ff','#bae6fd',1.5); box(x2,py,hw,ph,12,'#fff5f7','#fbcfe8',1.5);
    ctx.save(); rr(x1,py,hw,ph,12); ctx.clip(); drawMedaka(x1+hw/2,py+ph/2-12,Math.min(62,ph*0.36),d); ctx.restore();
    const wk=Math.min(38,d/7), g=wombFor(wk,x2+hw/2,py+ph/2-11,(ph-32)/360); drawWomb(g,{mini:1}); drawInside(g,wk,{mini:1});
    const mh=d>=D.md, hb=d>=D.days; tx(mh?'ふ化＝たんじょう（約'+D.md+'日）':'たまごの中（受精後'+Math.floor(d)+'日）',x1+hw/2,py+ph-9,fs0,'#0369a1','center',true);
    tx(hb?'たんじょう（約38週）':'子宮の中（受精後'+Math.floor(d/7)+'週）',x2+hw/2,py+ph-9,fs0,'#be185d','center',true);
    if(S.cmpPlay&&d>D.md+1.5&&d<D.days) tx('▶▶ 早送り',x2+hw-10,py+18,11,'#be185d','right',true);
    // 日数のおび（同じものさしでくらべる）
    const ty=py+ph+8, bx0=narrow?52:62, bx1=W-14, bwd=bx1-bx0, u=bwd/D.days, r1=ty+18, r2=r1+22, mx=bx0+d*u;
    tx('いま '+Math.floor(d)+'日',clamp(mx,bx0+26,bx1-26),r1-5,11,'#0f172a','center',true);
    tx('メダカ',8,r1+13,12,'#0369a1','left',true); box(bx0,r1,bwd,16,4,'#e8eef4'); box(bx0,r1,Math.max(5,D.md*u),16,3,'#38bdf8'); tx('約'+D.md+'日',bx0+D.md*u+8,r1+13,11.5,'#0369a1','left',true);
    tx('人',8,r2+13,12,'#be185d','left',true); box(bx0,r2,bwd,16,4,'#f472b6'); tx('約38週（約'+D.days+'日）',bx0+bwd/2,r2+12.5,11.5,'#fff','center',true);
    ctx.strokeStyle='#0f172a'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(mx,r1-2); ctx.lineTo(mx,r2+18); ctx.stroke();
    [[0,'0'],[70,'10週'],[140,'20週'],[210,'30週'],[266,'38週']].forEach(e=>{ const xx=bx0+e[0]*u; ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(xx,r2+16); ctx.lineTo(xx,r2+21); ctx.stroke(); tx(e[1],xx,r2+32,10.5,'#64748b',e[0]===0?'left':(e[0]===266?'right':'center')); });
    // くらべる表
    let yy=r2+40; const lw=narrow?74:92, cw=(W-16-lw)/2, fs=narrow?12:13, lh=fs+5;
    D.cmp.forEach((r,i)=>{ const span=!r[2], a=lines(r[1],(span?cw*2:cw)-14,fs), b=span?[]:lines(r[2],cw-14,fs), n=Math.max(a.length,b.length,1), rh=n*lh+9;
      box(8,yy,W-16,rh,6,span?'#f0fdf4':(i%2?'#f8fafc':'#fff'),'#e2e8f0',1); tx(r[0],15,yy+lh+1,fs,'#334155','left',true);
      a.forEach((l,k)=>tx(l,8+lw+7,yy+lh+1+k*lh,fs,span?'#14532d':'#0c4a6e')); b.forEach((l,k)=>tx(l,8+lw+cw+7,yy+lh+1+k*lh,fs,'#831843'));
      ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(8+lw,yy+3); ctx.lineTo(8+lw,yy+rh-3); if(!span){ ctx.moveTo(8+lw+cw,yy+3); ctx.lineTo(8+lw+cw,yy+rh-3); } ctx.stroke(); yy+=rh+3; }); }

  // ===== ④ たしかめクイズ
  function drawQuiz(){ bg(); const q=S.quiz, n=D.quiz.length; QR={ch:[],next:null};
    if(!narrow){ box(430,8,202,454,10,'#fff','#bae6fd',1.5); tx('ヒントの図',442,30,12.5,'#0e7490','left',true); const Qh=(!q.done&&q.ans>=0)?D.quiz[q.i].hl:''; const g=wombGeom(531,170,84,108,0,1); drawWomb(g,{mini:1,hl:Qh==='shikyu'?'wall':(Qh==='yousui'?'fluid':(Qh==='taiban'?'plac':null))}); drawInside(g,32,{mini:1,hlCord:Qh==='heso'});
      para('わからないときは、②「子宮の中のつくり」や③「メダカとくらべる」で調べてみましょう。',442,312,178,19,12,'#334155'); tx('正かい',442,424,12,'#64748b'); tx(q.ok+' / '+n+' 問',620,428,20,'#0e7490','right',true); }
    if(q.done){ box(16,60,392,250,16,'#ecfeff','#a5f3fc',1.5); tx('クイズの結果',212,104,15,'#0e7490','center',true); tx(n+'問中 '+q.ok+'問 正かい',212,160,27,'#0f172a','center',true);
      para(q.ok===n?'全問正かいです。人のたんじょうのしくみが、よくわかっています。':'まちがえたところは、①〜③の画面でもう一度たしかめてみましょう。',212,204,330,22,13.5,'#334155',false,'center');
      QR.next=[112,250,200,42]; box(112,250,200,42,21,'#0e7490'); tx('もう一度ちょうせん',212,277,14,'#fff','center',true); return; }
    const Q=D.quiz[q.i]; tx('第'+(q.i+1)+'問',16,28,15,'#0e7490','left',true); tx('（全'+n+'問）',16+tw_('第'+(q.i+1)+'問',15,true)+4,28,12,'#64748b');
    for(let i=0;i<n;i++) dot(408-(n-1-i)*16,23,5,i<q.i||(i===q.i&&q.ans>=0)?'#0e7490':(i===q.i?'#67e8f9':'#e2e8f0'));
    box(16,40,392,80,12,'#ecfeff','#a5f3fc',1.5); const ql=lines(Q.q,364,15.5,true); ql.forEach((l,i)=>tx(l,30,40+40-(ql.length-1)*11.5+i*23+6,15.5,'#0f172a','left',true));
    Q.c.forEach((c,i)=>{ const y=130+i*68, st=q.ans<0?0:(i===Q.a?1:(i===q.ans?2:3)); box(16,y,392,60,12,st===1?'#dcfce7':(st===2?'#fee2e2':'#fff'),st===1?'#16a34a':(st===2?'#dc2626':'#cbd5e1'),st===1||st===2?2.5:1.5);
      dot(42,y+30,15,st===1?'#16a34a':(st===2?'#dc2626':'#e0f2fe')); tx(st===1?'○':(st===2?'×':String(i+1)),42,y+35.5,15,st===1||st===2?'#fff':'#0e7490','center',true);
      const cl=lines(c,330,14,true); cl.forEach((l,k)=>tx(l,68,y+35-(cl.length-1)*10+k*20,14,st===3?'#94a3b8':'#0f172a','left',true)); QR.ch.push([16,y,392,60]); });
    if(q.ans>=0){ const ok=q.ans===Q.a; box(16,336,392,82,10,'#fffbeb','#fde68a',1.5); tx(ok?'○ 正かい！':'× ざんねん… 正かいは「'+(Q.c[Q.a].length>12?(Q.a+1)+'番':Q.c[Q.a])+'」',28,357,13.5,ok?'#15803d':'#b91c1c','left',true); para(Q.ex,28,377,368,17.5,12.5,'#334155');
      QR.next=[232,424,176,38]; box(232,424,176,38,19,'#0e7490'); tx(q.i+1<n?'つぎの問題へ ▶':'結果を見る ▶',320,448.5,14,'#fff','center',true); }
    else tx('答えだと思うものをタップしてください',212,366,13,'#64748b','center'); }
  function answer(i){ const q=S.quiz; if(q.done||q.ans>=0||i<0||i>=D.quiz[q.i].c.length) return; q.ans=i; if(i===D.quiz[q.i].a) q.ok++; updStats(); }
  function nextQ(){ const q=S.quiz; if(q.done){ resetQuiz(); return; } if(q.ans<0) return; if(q.i+1>=D.quiz.length){ q.done=true; } else { q.i++; q.ans=-1; } updStats(); }
  function resetQuiz(){ S.quiz.i=0; S.quiz.ans=-1; S.quiz.ok=0; S.quiz.done=false; updStats(); }

  function draw(){ if(S.mode==='grow') drawGrow(); else if(S.mode==='parts') drawParts(); else if(S.mode==='cmp') drawCmp(); else drawQuiz(); }
  function update(dt){ S.t+=dt; if(S.kick>0) S.kick=Math.max(0,S.kick-dt*1.6); if(S.shake>0) S.shake=Math.max(0,S.shake-dt*0.5);
    if(S.mode==='grow'){ if(S.playing){ const w0=wkI(); S.wk=Math.min(38,S.wk+dt*1.4*S.speed); if(S.wk>=38){ S.wk=38; S.playing=false; syncBtns(); } if(wkI()!==w0){ syncWk(); updStats(); } }
      if(S.wk>=16&&S.wk<36&&S.kick<=0&&Math.random()<dt*0.22) S.kick=1; }
    if(S.mode==='cmp'&&S.cmpPlay){ S.day=Math.min(D.days,S.day+dt*(S.day<D.md+1.5?1.5:13)*S.speed); if(S.day>=D.days){ S.cmpPlay=false; syncBtns(); } syncDay(); } }
  let lastT=0, lastStat=0;
  function loop(t){ const dt=Math.min(0.05,(t-(lastT||t))/1000); lastT=t; update(dt); draw(); if(t-lastStat>250){ lastStat=t; updStats(); } requestAnimationFrame(loop); }

  // ===== 画面の外の表示・操作
  const fld=(id)=>$(id).closest('.field');
  function setV(id,s){ const e=$(id); if(!e||e.textContent===s) return; e.textContent=s; let w=0; for(const ch of s) w+=ch.charCodeAt(0)<128?0.55:1; e.style.fontSize=w>7.3?'13px':(w>5.6?'15.5px':''); }
  function syncWk(){ $('wk').value=wkI(); $('wkL').textContent=wkI()+'週'; }
  function syncDay(){ $('cd').value=Math.floor(S.day); $('cdL').textContent=Math.floor(S.day)+'日'; }
  function curWk(){ return S.mode==='cmp'?Math.min(38,Math.floor(S.day/7)):(S.mode==='parts'?32:wkI()); }
  function updStats(){ const wi=curWk(), st=stageOf(wi), L=D.len[wi], G=D.wt[wi], q=S.quiz, n=D.quiz.length, na=q.done?n:(q.i+(q.ans>=0?1:0));
    setV('sW',wi+'週（'+(wi*7)+'日）'); setV('sL',L.t); setV('sG',G.t); setV('sS',st[3]); setV('sP',Object.keys(S.seen).length+' / '+D.parts.length+' こ'); setV('sQ',na?na+'問中 '+q.ok+'問 正かい':'まだ（0問）');
    if(S.mode==='grow') capText='受精後'+wi+'週：'+st[4];
    else if(S.mode==='parts'){ const p=partOf(S.sel); capText=p?p[1]+'：'+p[2]:'絵の中の部分や、ことばをタップすると、名前とはたらきが出ます。'; }
    else if(S.mode==='cmp') capText='メダカは約'+D.md+'日、人は約38週（約'+D.days+'日）。人は、メダカの約'+D.ratio+'倍の時間をかけて、母親の子宮の中で育ちます。';
    else capText=q.done?n+'問中 '+q.ok+'問 正かいでした。':(q.ans>=0?D.quiz[q.i].ex:'答えだと思うものをタップしてください。');
    const mc=$('mcap'); if(mc&&mc.textContent!==capText) mc.textContent=capText;
    const w1=wkI(), s1=stageOf(w1); setShare('【人のたんじょう】受精後'+w1+'週：'+s1[2]+'。大きさ '+D.len[w1].t+'、体重 '+D.wt[w1].t+'（めやす）。人は受精から約38週、母親の子宮の中で育って生まれる｜シミュラボ'); }
  function syncBtns(){ const b1=$('b1'), b2=$('b2'), b3=$('b3'), show=(b,on)=>{ b.style.display=on?'':'none'; };
    if(S.mode==='grow'){ b1.textContent=S.playing?'⏸ 止める':(S.wk>=38?'⏮ もう一度はじめから':'▶ 週数を自動で進める'); b2.textContent='⏮ 受精卵にもどす'; b3.textContent='👶 生まれるころを見る'; show(b2,1); show(b3,1); }
    else if(S.mode==='parts'){ b1.textContent=S.flow?'⏸ 流れを止める':'▶ 養分などの流れを見る'; b2.textContent=S.labels?'🏷 名前をかくす':'🏷 名前を出す'; b3.textContent='🌊 羊水のはたらき（ゆらす）'; show(b2,1); show(b3,1); }
    else if(S.mode==='cmp'){ b1.textContent=S.cmpPlay?'⏸ 止める':(S.day>=D.days?'⏮ もう一度はじめから':'▶ 時間を進めてくらべる'); b2.textContent='⏮ はじめにもどす'; show(b2,1); show(b3,0); }
    else { b1.textContent='🔄 クイズをはじめからやり直す'; show(b2,0); show(b3,0); }
    fld('wk').style.display=S.mode==='grow'?'':'none'; fld('cd').style.display=S.mode==='cmp'?'':'none'; fld('spd').style.display=(S.mode==='grow'||S.mode==='cmp')?'':'none'; }
  const ARIA={grow:'母親の子宮の中で子どもが育つようすの模式図。週数を進めると、受精卵から少しずつ体ができて大きくなる',parts:'子宮の中のつくりの模式図。子宮、たいばん、へそのお、羊水、たい児',cmp:'メダカのたまごと人の子どもの育ち方をくらべる図と表',quiz:'人のたんじょうのたしかめクイズ'};
  function setMode(m){ if(!NH[m]) return; S.mode=m; fit(); if(m!=='grow') S.playing=false; if(m!=='cmp') S.cmpPlay=false;
    document.querySelectorAll('.ht-tabs button').forEach(b=>b.classList.toggle('on',b.dataset.m===m)); cv.setAttribute('aria-label',ARIA[m]); syncBtns(); updStats(); }
  function setWk(v){ S.wk=clamp(v,0,38); syncWk(); updStats(); syncBtns(); }
  function setDay(v){ S.day=clamp(v,0,D.days); syncDay(); updStats(); syncBtns(); }
  document.querySelectorAll('.ht-tabs button').forEach(b=>b.addEventListener('click',()=>{ setMode(b.dataset.m); draw(); }));
  $('wk').addEventListener('input',()=>{ S.playing=false; setWk(+$('wk').value); });
  $('cd').addEventListener('input',()=>{ S.cmpPlay=false; setDay(+$('cd').value); });
  $('spd').addEventListener('change',()=>{ S.speed=+$('spd').value; });
  $('b1').addEventListener('click',()=>{
    if(S.mode==='grow'){ if(!S.playing&&S.wk>=38) setWk(0); S.playing=!S.playing; }
    else if(S.mode==='parts'){ S.flow=!S.flow; }
    else if(S.mode==='cmp'){ if(!S.cmpPlay&&S.day>=D.days) setDay(0); S.cmpPlay=!S.cmpPlay; }
    else resetQuiz();
    syncBtns(); });
  $('b2').addEventListener('click',()=>{ if(S.mode==='grow'){ S.playing=false; setWk(0); } else if(S.mode==='parts'){ S.labels=!S.labels; syncBtns(); } else if(S.mode==='cmp'){ S.cmpPlay=false; setDay(0); } });
  $('b3').addEventListener('click',()=>{ if(S.mode==='grow'){ setWk(Math.min(S.wk,34)<34?34:S.wk>=38?34:S.wk); S.playing=true; syncBtns(); } else if(S.mode==='parts'){ S.shake=1; pick('yousui'); updStats(); } });
  const inBox=(b,x,y)=>b&&x>=b[0]&&x<=b[0]+b[2]&&y>=b[1]&&y<=b[1]+b[3];
  function tap(x,y){
    if(S.mode==='grow'){ if(GP&&!GP.tiny&&Math.hypot(x-GP.x,y-GP.y)<Math.max(34,GP.bs*0.55)) S.kick=1; }
    else if(S.mode==='parts'){ const id=hitParts(x,y); pick(id); updStats(); }
    else if(S.mode==='quiz'){ if(!QR) return; if(inBox(QR.next,x,y)){ nextQ(); return; } if(S.quiz.ans<0&&!S.quiz.done) QR.ch.forEach((b,i)=>{ if(inBox(b,x,y)) answer(i); }); } }
  window.addEventListener('resize',()=>{ fit(); draw(); });
  cv.addEventListener('pointerdown',(e)=>{ const p=cpos(cv,e); tap(p[0]/dpr,p[1]/dpr); draw(); });
  const hsm={'#tsukuri':'parts','#kurabe':'cmp','#quiz':'quiz'}[location.hash]; setMode(hsm||'grow'); syncWk(); syncDay(); draw(); updStats(); requestAnimationFrame(loop);
  // 確認用：__t.s＝状態、__t.set({…})＝状態を上書きして描き直す（知らないキーは無視）、__t.step(秒)＝時間を進める
  window.__t={ s:S,
    set:function(o){ o=o||{}; if(o.mode) setMode(o.mode); if(o.wk!=null){ S.wk=clamp(+o.wk,0,38); syncWk(); } if(o.playing!=null) S.playing=!!o.playing; if(o.speed!=null) S.speed=+o.speed;
      if(o.flow!=null) S.flow=!!o.flow; if(o.labels!=null) S.labels=!!o.labels; if(o.sel!==undefined) pick(o.sel); if(o.shake!=null) S.shake=+o.shake; if(o.day!=null){ S.day=clamp(+o.day,0,D.days); syncDay(); } if(o.cmpPlay!=null) S.cmpPlay=!!o.cmpPlay;
      if(o.kick!=null) S.kick=+o.kick; if(o.t!=null) S.t=+o.t; if(o.quiz){ ['i','ans','ok','done'].forEach(k=>{ if(o.quiz[k]!=null) S.quiz[k]=o.quiz[k]; }); } if(o.answer!=null) answer(+o.answer); if(o.next) nextQ();
      draw(); if(o.tap){ tap(o.tap[0],o.tap[1]); } syncBtns(); updStats(); draw(); },
    step:function(sec){ const n=Math.max(1,Math.round(sec*30)); for(let i=0;i<n;i++) update(sec/n); draw(); updStats(); } };
'''.replace("__DATA__", json.dumps(DATA, ensure_ascii=False))


# ---- 記事
def _size_rows():
    src = dict(egg="千葉県教育委員会・名古屋市科学館", lt="―", crl="日本超音波医学会（頭からおしりまで）", ht="松戸市（身長）", rng="松戸市（前後の週のめやすの間）")
    wsrc = dict(none="―", lt="―", a="松戸市", rng="前後の週のめやすの間", efw="日本超音波医学会")
    rows = []
    for w in (0, 4, 5, 6, 7, 8, 9, 10, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38):
        L, G = LEN[w], WT[w]
        wt = G["t"] + ("（%s）" % G["sub"] if G["k"] == "efw" else "")
        rows.append(["%d週" % w, "%d週" % (w + 2), L["t"] + ("" if L["k"] in ("egg", "lt", "ht", "rng") else "（頭からおしりまで）"), wt,
                     "大きさ：%s／体重：%s" % (src[L["k"]], wsrc[G["k"]])])
    return rows

ARTICLE = "<h2>このシミュレーションでわかること</h2>\n" + P(
    "人は、母親の体の中の<b>子宮</b>で、<b>受精卵</b>から少しずつ育ち、受精してから<b>およそ38週間</b>で生まれます。"
    "子宮の中の子ども（胎児）は、<b>たいばん</b>と<b>へそのお</b>を通して、母親から養分などをもらって育ちます。") + '''
<p>小学校5年の理科「<b>動物の誕生</b>」（学習指導要領 第5学年 B（2）ア（イ）「人は，母体内で成長して生まれること。」）で学ぶ内容です。学習指導要領の解説（理科編 p.71）は、「受精した卵が母体内で少しずつ成長して体ができていくこと」「母体内でへその緒を通して養分をもらって成長すること」をとらえるようにし、母体内の成長は直接観察することがむずかしいので、映像や模型、そのほかの資料を活用して調べるようにすることを挙げています。</p>
<p>学習指導要領では、人の受精に至る過程は取り扱わないことになっています。このシミュレーションも、<b>受精卵から</b>始まります。</p>
<p>画面は4つです。<b>①子宮の中での育ち</b>では、受精してからの週数を進めて、受精卵が育ち、心ぞうが動き始め、目や耳・手足ができ、体が大きくなっていくようすを続けて見られます。大きさと体重のめやす、1円玉や30cmものさしとのくらべも出ます。<b>②子宮の中のつくり</b>では、子宮・たいばん・へそのお・羊水をタップして名前とはたらきをたしかめ、養分などが行き来するようすを見られます。<b>③メダカとくらべる</b>は、メダカのたまごと人の育ち方を、同じ日数のものさしでくらべる画面です。<b>④たしかめクイズ</b>は、5問のクイズです。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：①で週数を0週にもどし、「受精卵の直径は約0.1mm。ここから、どのように育っていくのだろう」と問いかけます。メダカの学習のあとなら、③の画面で「メダカは約''' + str(MEDAKA_DAYS) + '''日でかえった。人は何日くらいかかるだろう」と予想させてから時間を進めます。</li>
<li><b>展開</b>：①の週数を4週、8週、16週、24週、36週、38週と止めながら、「何ができたか」「大きさや体重はどう変わったか」をノートに整理します。教科書や資料で調べたことと、くらべながら使えます。②では、たいばん・へそのお・羊水をタップして、名前とはたらきを自分の言葉でまとめます。</li>
<li><b>まとめ</b>：③の表で、メダカと人のにているところ・ちがうところを話し合い、④のクイズでたしかめます。画面のアドレスの最後に <code>#tsukuri</code>・<code>#kurabe</code>・<code>#quiz</code> を付けると、②・③・④の画面から始まります。</li>
</ul>
<p><b>問いの例</b></p>
<ul>
<li>受精卵は約0.1mm、生まれるころの身長は約50cm（500mm）です。長さは、およそ何倍になったといえるでしょうか。（500÷0.1＝5000倍）</li>
<li>子宮の中の子どもは、食べ物を食べたり、空気をすったりしていません。育つための養分は、どこから、どこを通ってとどくのでしょうか。</li>
<li>メダカのたまごと人では、「育つところ」「養分」「生まれるまでの日数」がどうちがいますか。にているところは、どこですか。</li>
</ul>

<h2>しくみ・解説</h2>
<h3>ことばの意味</h3>
''' + T([["受精卵", "育ち始める最初のたまご。人の受精卵の直径は、約0.1mmです。"]] + [[("胎児（たい児）" if p[0] == "taiji" else p[1]), p[2]] for p in PARTS],
        ["ことば", "意味・はたらき"]) + '''
<p>たいばんでは、母親の体から運ばれてきた養分などと、子どもの体でいらなくなった物が交かんされます。へそのおは、その通り道です。名古屋市科学館の展示解説は、たいばんで「栄養と酸素」をもらい、「不要なものと二酸化炭素」をわたすと説明しています。このシミュレーションの②では、たいばんから子どもへ向かう流れを「養分」（オレンジ）と「酸素など」（水色）、子どもからたいばんへ向かう流れを「いらなくなった物」（茶色）のつぶで表しています。</p>
''' + N("母親の血液と子どもの血液は、たいばんの中でまざり合うのではなく、うすいまくをへだてて、養分などをやりとりしています（名古屋市科学館の展示解説による）。") + '''
<h3>週数の数え方（受精してから約38週）</h3>
<p>小学校の理科では、「<b>受精してから</b>」の週数で表します。受精してから生まれるまでは、およそ38週間（38×7＝''' + str(DAYS) + '''日）です。病院などで使われる「妊娠週数」は、受精より約2週間前の日から数え始めるので、同じ時期でも約2週多い数になります（受精後38週＝妊娠40週）。このシミュレーションの週数は、すべて「受精してから」の週数です。</p>
<h3>育ちのようす（早見表）</h3>
''' + T([
    ["0週", "受精卵（直径 約0.1mm）が、子宮の中で育ち始める", "千葉県教育委員会、名古屋市科学館"],
    ["約2週", "子宮のかべについて育つ（受精後9〜10日ごろに、子宮のかべにつく）", "松戸市"],
    ["約4週", "心ぞうが動き始める", "岐阜大学 教師教育研究、ちびむすドリル"],
    ["約8週", "目や耳ができ、手や足の形がはっきりしてくる（学研キッズネットは「約7週め」）", "ちびむすドリル、学研キッズネット"],
    ["約16週", "人らしい体の形になる", "学研キッズネット（16週めごろ）"],
    ["約24週", "体の向きを変えたり、よく動いたりする", "松戸市（妊娠7か月＝受精後22〜25週ごろ「体の向きを自分でかえる」）"],
    ["約36週", "子宮の中で回転できないくらい大きくなる（学研キッズネットは「32週めごろ」）", "ちびむすドリル、学研キッズネット"],
    ["約38週", "生まれる。身長 約50cm、体重 約3000g（個人差がある）", "千葉県教育委員会、名古屋市科学館"],
], ["受精してから", "ようす", "出どころ"]) + '''
<p>「いつ、何ができるか」は、教科書や資料によって1〜4週ほどちがうことがあります。どれも「およそ」のめやすで、育ち方には個人差があります。</p>
<h3>大きさと体重のめやす</h3>
<p>シミュレーションに出る数値は、次の表のとおりです。教科書にのっている数値と少しちがうところがありますが、どれもめやすで、はばがあります。</p>
''' + T(_size_rows(), ["受精してから", "妊娠週数", "大きさ", "体重", "出どころ"]) + '''
<ul>
<li><b>受精後5〜9週の大きさ</b>は、日本超音波医学会の基準値（2003年）の「頭からおしりまでの長さ」の中央の値です（5週 10.1mm、7週 20.0mm、9週 38.4mm。6週と8週は、表の前後の日の値の間をとって約13mm・約29mm）。</li>
<li><b>受精後10週からの身長</b>は、松戸市の資料にある妊娠月ごとのめやす（妊娠3か月 約7〜9cm … 妊娠10か月 約50cm）を、月の終わりの週に当てはめたものです。その間の週は、「前のめやす〜次のめやすの間」と表しています（たとえば16週は「14〜25cmの間」。学研キッズネットは16週めごろを約18cmとしています）。</li>
<li><b>受精後16〜38週の体重</b>は、日本超音波医学会の基準値（2003年）の「推定胎児体重」の平均です（妊娠18〜40週の値を、2週ずらして当てはめ）。「はば」は、ほとんどの子どもが入る範囲（平均±2標準偏差）です。受精後38週の平均は3125g（はば 2388〜3862g）で、名古屋市科学館の展示解説などにある「約3000g」と合います。</li>
<li>受精後10週の約20g、14週の約120gは、松戸市の資料のめやすです。10週より前は、たしかめられる値がないため「20gより軽い」としています。</li>
</ul>
<p>「身近なものとくらべる」では、1円玉（直径20mm・重さ1g）、30cmものさし、500mLの水（約500g）とくらべています。たとえば受精後38週の体重 約3125gは、500mLの水の約6.3本分（3125÷500）です。</p>
<h3>羊水のはたらき</h3>
<p>子宮の中は、羊水という液体でみたされています。羊水は、外からのしょうげきをやわらげて、子どもを守っています。②の「羊水のはたらき（ゆらす）」をおすと、子宮がゆれても、中の子どもは大きくゆれないようすが見られます（ゆれの大きさは、はたらきを表すための目安です）。</p>
<h3>メダカとくらべる</h3>
''' + T([[c[0] if c[0] != "にた点" else "にているところ", c[1], c[2] if c[2] else "（メダカと同じ）"] for c in CMP], ["", "メダカ", "人"]) + '''
<p>メダカのたまごは、水温25℃くらいで約''' + str(MEDAKA_DAYS) + '''日でかえります（千葉県教育委員会の学習シートは「11日くらい」。山本 1937 の実験の式では水温25℃で約11.4日）。人は約''' + str(DAYS) + '''日なので、''' + str(DAYS) + '''÷''' + str(MEDAKA_DAYS) + '''＝約''' + str(RATIO) + '''倍の時間をかけて育ちます。③の画面では、メダカがかえるまではゆっくり、そのあとは早送りで時間が進みます。</p>
<h3>このシミュレーションで単純にしていること</h3>
<ul>
<li>絵は、形をわかりやすくした<b>模式図</b>です。子宮・たいばん・へそのお・子どもの大きさの比は、じっさいとはちがいます。育ち始めのころは、じっさいより大きくかいています（そのため、10週より前は「大きくした図」を別に出しています）。</li>
<li>子どもの体の向きや動き方は、一つの例です。頭を下にする時期や、体を動かすようすには個人差があります。「ポコッ」という動きは、手足を動かすようすを表したものです。</li>
<li>たいばんの位置は、人によってちがいます。図では、子宮の右上にかいています。</li>
<li>養分などの流れのつぶは、行き来があることを表す目安です。へそのおの中の血管の本数や、流れる速さは表していません。</li>
<li>大きさと体重は、資料のめやすをそのまま出しています。週と週の間をなめらかにつないだ数値は出していません。</li>
<li>③のメダカのたまごの絵は、単純にした模式図です。くわしくは「メダカのたんじょうシミュレーター」で観察できます。</li>
</ul>
<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「小学校学習指導要領（平成29年告示）解説 理科編」第5学年 B（2）動物の誕生（pp.70〜71）（''' + A(MEXT_SHO, "文部科学省 小学校学習指導要領解説のページ") + '''）</li>
<li>千葉県教育委員会 第5学年 生命のつながり「人のたんじょう」学習シート（''' + A(CHIBA, "PDF") + '''）… 子宮・約38週間・たいばん／へそのお／羊水のはたらき・メダカとのくらべ</li>
<li>名古屋市科学館 展示解説「胎児の成長」（''' + A(NAGOYA, "PDF") + '''）… 受精卵 約0.1mm・約38週間・身長約50cm／体重約3000g・週数の数え方・たいばんのはたらき</li>
<li>日本超音波医学会「超音波胎児計測の標準化と日本人の基準値」（2003年）（''' + A(JSUM, "日本産科婦人科学会のサイトにあるPDF") + '''）… 頭からおしりまでの長さ（CRL）・推定胎児体重</li>
<li>松戸市「妊娠とからだの変化」（''' + A(MATSUDO, "PDF") + '''）… 妊娠月ごとの身長・体重のめやす、育ちのようす</li>
<li>学研キッズネット 学習相談「赤ちゃんは、おなかの中でどんなふうにしているの」（''' + A(GAKKEN, "PDF") + '''）</li>
<li>藤井・川上（2009）岐阜大学教育学部 教師教育研究 第5号（人のたんじょうの授業実践）（''' + A(GIFU, "PDF") + '''）</li>
<li>ちびむすドリル 小学5年理科「人のたんじょう」（民間の学習プリント。教科書の言い方のたしかめに使用）（''' + A(CHIBIMUSU, "PDF") + '''）</li>
<li>山本孝治（1937）「メダカ及金魚卵の孵化日數と水温との關係」日本水産学会誌 6巻2号（''' + A(YAMAMOTO, "J-STAGE") + '''）</li>
<li>造幣局（1円アルミニウム貨の直径20mm・重さ1g）</li>
<li>小学校理科（5年）の教科書の「人のたんじょう」の単元</li>
</ul>
'''

FAQS = [
    ("人の子どもは、受精してから何週間くらいで生まれますか？", "およそ38週間（約%d日）です。小学校の理科では「受精してから」の週数で表します。病院などで使われる妊娠週数は、受精より約2週間前から数えるので、生まれるころは妊娠40週ごろになります。" % DAYS),
    ("子宮の中の子どもは、どうやって養分をとり入れていますか？", "たいばんとへそのおを通して、母親から養分などをもらっています。たいばんは子宮のかべにあり、母親からの養分などと、子どもがいらなくなった物を交かんするところです。へそのおは、たいばんと子どもをつなぐ管で、その通り道になっています。"),
    ("羊水には、どんなはたらきがありますか？", "子宮の中は羊水という液体でみたされています。羊水は、外からのしょうげきをやわらげて、子どもを守るはたらきをしています。"),
    ("心ぞうは、いつごろ動き始めますか？", "受精してから約4週で動き始めます。そのあと、約8週で目や耳ができ、手や足の形がはっきりしてきます。時期は資料によって少しちがい、どれもおよそのめやすです。"),
    ("生まれるころの身長と体重は、どれくらいですか？", "身長は約50cm、体重は約3000gがめやすです。日本超音波医学会の基準値（2003年）では、受精後38週（妊娠40週）の推定体重の平均は3125g、はばは2388〜3862gです。個人差があります。"),
    ("メダカと人の育ち方は、どこがちがいますか？", "メダカは、水の中のたまごの中で、たまごにふくまれている養分を使って育ち、水温25℃くらいで約%d日でかえります。人は、母親の子宮の中で、へそのおを通して母親から養分をもらって育ち、約38週で生まれます。どちらも受精卵から育ち始め、少しずつ体ができていくところはにています。" % MEDAKA_DAYS),
]

SIMS.append(dict(
    slug="hito-tanjou", cat="rika", emoji="👶", score=82,
    title="人のたんじょうシミュレーター（子宮の中での育ち・たいばんとへそのお・メダカとのくらべ）",
    title_tag="人のたんじょうシミュレーター｜母親の子宮の中での子どもの育ち（受精卵・たいばん・へそのお・羊水）とメダカとのくらべ（小5理科）",
    meta_desc="母親の子宮の中で子どもが育つようすを、週数を進めながら見られるシミュレーター。受精卵から約38週まで、体の変化と大きさ・体重のめやすを追い、1円玉やものさしとくらべます。たいばん・へそのお・羊水のはたらき、養分などの行き来、メダカとのくらべ、たしかめクイズつき。小学5年「動物の誕生」向け。",
    og_title="人のたんじょうシミュレーター｜子宮の中で受精卵から約38週、子どもが育つようす",
    og_desc="受精卵（約0.1mm）から約38週まで、子宮の中で子どもが育つようすを週ごとに見る。たいばん・へそのお・羊水のはたらきと養分などの流れ、メダカとのくらべ、クイズつき。小5理科「動物の誕生」。",
    card_desc="受精卵から約38週、子宮の中で子どもが育つようす。たいばん・へそのお・羊水のはたらき、メダカとのくらべも。",
    lead="母親の子宮の中で、子どもが育つようすを見られます。週数を進めると、受精卵から少しずつ体ができ、大きくなっていきます。たいばん・へそのお・羊水のはたらきや、メダカとのちがいもたしかめられます。",
    model="小5 動物の誕生（人の誕生）",
    level="小学5年",
    unit="小学校 第5学年 B（2）動物の誕生 ア（イ）人は，母体内で成長して生まれること",
    canvas=STAGE,
    controls=slider("wk", "受精してからの週数", 0, 38, 14, 1, "{v}週") + slider("cd", "受精してからの日数", 0, DAYS, 0, 1, "{v}日")
             + select("spd", "進む速さ", [("1", "ふつう"), ("0.4", "ゆっくり"), ("2.5", "はやい")]),
    buttons=btn("b1", "▶ 週数を自動で進める", True) + btn("b2", "⏮ 受精卵にもどす") + btn("b3", "👶 生まれるころを見る"),
    stats=stats([("sW", "受精してから", True), ("sL", "大きさ（めやす）", False), ("sG", "体重（めやす）", False),
                 ("sS", "いまのようす", False), ("sP", "②で見た部分", False), ("sQ", "たしかめクイズ", False)]),
    legend="絵は、形をわかりやすくした模式図です（ピンク＝子宮のかべ、赤むらさき＝たいばん、水色＝羊水）。子宮や子どもの大きさの比は、じっさいとはちがいます。大きさ・体重はめやすで、個人差があります。週数は「受精してから」の数え方です（妊娠週数より約2週少ない数になります）。",
    article=ARTICLE, faqs=FAQS,
    rel=[("medaka-tanjou", "🐟", "メダカのたんじょうシミュレーター"), ("hito-karada", "🫀", "人の体のつくりと働き"),
         ("konchu-sodachi", "🦋", "こん虫の育ち方と体のつくりシミュレーター"), ("hatsuga-jouken", "🫘", "種子の発芽と成長の条件シミュレーター"),
         ("saibou-bunretsu", "🧫", "細胞分裂シミュレーター")],
    js=JS))
