# -*- coding: utf-8 -*-
"""理科の授業向けシミュ（2026-12-04）密度（質量と体積をはかって物質を見分ける）
   mitsudo … 中1「身の回りの物質」（第1分野（2）ア（ア）物質のすがた ㋐身の回りの物質とその性質）
   場面：① はかって見分ける（電子てんびん→メスシリンダー→密度→表）／② 同じ体積・同じ質量でくらべる／
         ③ 液体に入れる（浮く・沈む）／④ 質量と体積のグラフ・計算問題。
   数値：金属と水銀は『理科年表』の値（20℃。亜鉛は25℃）、水 0.998（20℃）、エタノール 0.789（20℃）、氷 0.917（0℃）、
         食塩水（質量パーセント濃度20%）1.148（20℃・CRC Handbook）、ポリスチレン 1.05〜1.07（計算は 1.06）。
   下の D は JS の MT と同じ値（記事の表・照合用）。"""
import math
from common import canvas, select, slider, btn, stats, T, N, P

SIMS = []
def sim(**kw): SIMS.append(kw)

MEXT_CHU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm"
ATOMICA = "https://atomica.jaea.go.jp/data/detail/dat_detail_18-02-01-01.html"
KANAGAWA = "https://www.pref.kanagawa.jp/documents/28773/4-3.pdf"
OSAKA = "https://www.pref.osaka.lg.jp/documents/25642/bussitu_kakunin_01.pdf"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)
def F(t): return '<span style="white-space:nowrap">%s</span>' % t

# ---------- 密度（g/cm³）。JS の MT と同じ値 ----------
D = dict(al=("アルミニウム", 2.70, "2.70", "20℃"), zn=("亜鉛", 7.13, "7.13", "25℃"), fe=("鉄", 7.87, "7.87", "20℃"), cu=("銅", 8.96, "8.96", "20℃"),
         ag=("銀", 10.50, "10.50", "20℃"), pb=("鉛", 11.35, "11.35", "20℃"), au=("金", 19.32, "19.32", "20℃"),
         ice=("氷", 0.917, "0.917", "0℃"), ps=("ポリスチレン", 1.06, "1.05〜1.07", "室温"),
         w=("水", 0.998, "0.998", "20℃"), et=("エタノール", 0.789, "0.789", "20℃"), sw=("食塩水（20%）", 1.148, "1.148", "20℃"), hg=("水銀", 13.55, "13.55", "20℃"))
CM = ["ice", "al", "zn", "fe", "cu", "pb"]
SOL = ["ice", "ps", "al", "fe", "cu", "pb", "au"]
LIQ = ["w", "et", "sw", "hg"]
PAR = 13.5 * math.tan(math.radians(10)) / (10 / (math.pi * 1.35 * 1.35))   # 内径27mm・目の角度10°のときの読みのずれ（cm³）

DENS_TABLE = T([[F(D[k][0]), F(D[k][2]), F(D[k][3])] for k in ["al", "zn", "fe", "cu", "ag", "pb", "au"]]
               + [[F("氷"), F("0.917"), F("0℃")], [F("水"), F("0.998") + "<br>" + F("（4℃では 1.00）"), F("20℃")], [F("エタノール"), F("0.789"), F("20℃")],
                  [F("食塩水") + "<br>" + F("（質量パーセント濃度20%）"), F("1.148"), F("20℃")], [F("水銀"), F("13.55"), F("20℃")]],
               [F("物質"), F("密度（g/cm³）"), F("温度")])
CMP_TABLE = T([[F(D[k][0]), F(D[k][2]), F("%.1f g" % (D[k][1] * 10)), F("%.1f cm³" % (100 / D[k][1]))] for k in CM],
              [F("物質"), F("密度（g/cm³）"), F("体積 10 cm³ の質量"), F("質量 100 g の体積")])
def _fs(sk, lk):
    ds, dl = D[sk][1], D[lk][1]
    return F("浮く（%d%%）" % round(ds / dl * 100)) if ds < dl else F("沈む")
FLOAT_TABLE = T([[F(D[l][0]) + "<br>" + F(D[l][2])] + [_fs(k, l) for k in SOL] for l in LIQ],
                [F("液体＼固体")] + [F(D[k][0]) + "<br>" + F(D[k][2]) for k in SOL])

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); const W=cv.width,H=cv.height; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
  const TAU=6.2832;
  function tx(t,x,y,size,col,align,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.fillStyle=col; ctx.textAlign=align||'left'; ctx.fillText(t,x,y); ctx.textAlign='left'; }
  function tw(t,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(t).width; }
  function fit(t,x,y,maxW,size,col,align,bold){ let z=size; while(z>7.5&&tw(t,z,bold)>maxW) z-=0.5; tx(t,x,y,z,col,align,bold); }
  function rr(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function box(x,y,w,h,fill,stroke,lw){ ctx.fillStyle=fill||'#fff'; rr(x,y,w,h,9); ctx.fill(); ctx.strokeStyle=stroke||'#cbd5e1'; ctx.lineWidth=lw||1.2; ctx.stroke(); }
  function tag(t,x,y,size,col,bg,align){ const w=tw(t,size,true), x0=align==='right'?x-w:align==='center'?x-w/2:x; ctx.fillStyle=bg||'rgba(255,255,255,0.94)'; rr(x0-5,y-size-2,w+10,size+8,6); ctx.fill(); tx(t,x0,y,size,col,'left',true); }
  function toks(t){ return t.match(/[0-9A-Za-z.,³²%\/]+|[\s\S]/g)||[]; }
  function wrapT(t,x,y,maxW,size,col,lh,bold){ let line=''; toks(t).forEach(k=>{ if(line&&tw(line+k,size,bold)>maxW&&'、。）」・'.indexOf(k)<0){ tx(line,x,y,size,col,'left',bold); y+=lh; line=k; } else line+=k; }); if(line){ tx(line,x,y,size,col,'left',bold); y+=lh; } return y; }
  function ln(x1,y1,x2,y2){ ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2,y2); ctx.stroke(); }
  function dot(x,y,r,col,st){ ctx.fillStyle=col; ctx.beginPath(); ctx.arc(x,y,r,0,TAU); ctx.fill(); if(st){ ctx.strokeStyle=st; ctx.lineWidth=1.2; ctx.stroke(); } }
  function chip(x,y,w,h,label,on,size){ ctx.fillStyle=on?'#0e7490':'#fff'; rr(x,y,w,h,Math.min(12,h/2)); ctx.fill(); ctx.strokeStyle=on?'#0e7490':'#94a3b8'; ctx.lineWidth=1.3; ctx.stroke(); fit(label,x+w/2,y+h/2+size*0.36,w-10,size,on?'#fff':'#334155','center',true); }
  const lerp=(a,b,p)=>a+(b-a)*p, ease=p=>p*p*(3-2*p), inR=(x,y,r)=>x>=r.x&&x<=r.x+r.w&&y>=r.y&&y<=r.y+r.h;
  function rng(seed){ let a=seed>>>0; return function(){ a=(a+0x6D2B79F5)>>>0; let t=a; t=Math.imul(t^(t>>>15),t|1); t^=t+Math.imul(t^(t>>>7),t|61); return ((t^(t>>>14))>>>0)/4294967296; }; }
  // ---------- データ：密度（g/cm³）。金属と水銀は理科年表の値（20℃。亜鉛は25℃）----------
  const MT={
    al:{nm:'アルミニウム',d:2.70,ds:'2.70',tp:'20℃',c:'#d7dce3',e:'#6b7280',lc:'#16a34a'},
    zn:{nm:'亜鉛',d:7.13,ds:'7.13',tp:'25℃',c:'#b9c6d3',e:'#475569',lc:'#0891b2'},
    fe:{nm:'鉄',d:7.87,ds:'7.87',tp:'20℃',c:'#8d97a5',e:'#374151',lc:'#dc2626'},
    cu:{nm:'銅',d:8.96,ds:'8.96',tp:'20℃',c:'#dc8f5f',e:'#9a3412',lc:'#ea580c'},
    ag:{nm:'銀',d:10.50,ds:'10.50',tp:'20℃',c:'#eef0f3',e:'#6b7280',lc:'#64748b'},
    pb:{nm:'鉛',d:11.35,ds:'11.35',tp:'20℃',c:'#727c8a',e:'#1f2937',lc:'#7c3aed'},
    au:{nm:'金',d:19.32,ds:'19.32',tp:'20℃',c:'#f5c542',e:'#a16207',lc:'#a16207'},
    ice:{nm:'氷',d:0.917,ds:'0.917',tp:'0℃',c:'#dbeafe',e:'#60a5fa',lc:'#38bdf8'},
    ps:{nm:'ポリスチレン',d:1.06,ds:'1.06',tp:'1.05〜1.07 のまん中の値',c:'#fde68a',e:'#b45309',lc:'#b45309'},
    w:{nm:'水',d:0.998,ds:'0.998',tp:'20℃',c:'#93c5fd',e:'#1d4ed8',lc:'#2563eb',rgb:[147,197,253]},
    et:{nm:'エタノール',d:0.789,ds:'0.789',tp:'20℃',c:'#fdba74',e:'#c2410c',lc:'#d97706',rgb:[253,205,160]},
    sw:{nm:'食塩水（20%）',d:1.148,ds:'1.148',tp:'20℃',c:'#6ee7b7',e:'#047857',lc:'#059669',rgb:[150,230,200]},
    hg:{nm:'水銀',d:13.55,ds:'13.55',tp:'20℃',c:'#cbd5e1',e:'#475569',lc:'#475569',rgb:[186,194,206]} };
  const TB=['al','zn','fe','cu','ag','pb','au'], CM=['ice','al','zn','fe','cu','pb'], SOL=['ice','ps','al','fe','cu','pb','au'], LIQ=['w','et','sw','hg'];
  const SCN={meas:1,cmp:1,float:1,graph:1};
  const GS={m:{ks:['pb','cu','fe','zn','al','w'],lv:[40,46,42,38,44,44],ym:500,yt:100},l:{ks:['sw','w','ice','et'],lv:[45,40,35,45],ym:60,yt:10}};
  const QZ=[
    {t:'密度を求める',q:'質量 94.4 g、体積 12.0 cm³ の金属があります。この金属の密度は何 g/cm³ ですか。また、密度の表のどの金属と考えられますか。',a:['密度 ＝ 質量 ÷ 体積 ＝ 94.4 g ÷ 12.0 cm³ ＝ 7.866… → 約 7.87 g/cm³','表で密度が 7.87 g/cm³ の金属は、鉄です。'],ans:'約 7.87 g/cm³（鉄）',sa:'7.87 g/cm³',pt:[12,94.4]},
    {t:'質量を求める',q:'体積 15.0 cm³ の銅のかたまりがあります。質量は何 g ですか。銅の密度は 8.96 g/cm³ です。',a:['質量 ＝ 密度 × 体積 ＝ 8.96 g/cm³ × 15.0 cm³ ＝ 134.4 g'],ans:'134.4 g',sa:'134.4 g',pt:[15,134.4]},
    {t:'体積を求める',q:'質量 67.5 g のアルミニウムのかたまりがあります。体積は何 cm³ ですか。アルミニウムの密度は 2.70 g/cm³ です。',a:['体積 ＝ 質量 ÷ 密度 ＝ 67.5 g ÷ 2.70 g/cm³ ＝ 25.0 cm³'],ans:'25.0 cm³',sa:'25.0 cm³',pt:[25,67.5]},
    {t:'メスシリンダーの問題',q:'水を 40.0 cm³ 入れたメスシリンダーに、質量 85.6 g の金属を沈めたら、水面の目盛りが 52.0 cm³ になりました。この金属の密度は何 g/cm³ ですか。',a:['金属の体積 ＝ 52.0 cm³ － 40.0 cm³ ＝ 12.0 cm³','密度 ＝ 85.6 g ÷ 12.0 cm³ ＝ 7.133… → 約 7.13 g/cm³（表では亜鉛）'],ans:'約 7.13 g/cm³（亜鉛）',sa:'7.13 g/cm³',pt:[12,85.6]},
    {t:'液体の質量',q:'エタノール 50.0 cm³ の質量は何 g ですか。エタノールの密度は 0.789 g/cm³ です。また、同じ体積の水（密度 0.998 g/cm³）とくらべて、どちらの質量が小さいですか。',a:['質量 ＝ 0.789 g/cm³ × 50.0 cm³ ＝ 39.45 g → 約 39.5 g','水 50.0 cm³ は 0.998 × 50.0 ＝ 49.9 g。エタノールのほうが質量が小さい。'],ans:'約 39.5 g（エタノールのほうが小さい）',sa:'約 39.5 g',pt:[50,39.45],gs:'l'},
    {t:'グラフを読む',q:'グラフの点P（体積 20.0 cm³、質量 227 g）は、どの物質の直線の上にありますか。密度も求めましょう。',a:['密度 ＝ 227 g ÷ 20.0 cm³ ＝ 11.35 g/cm³','表で密度が 11.35 g/cm³ の金属は鉛。点Pは鉛の直線の上にあります。'],ans:'鉛（11.35 g/cm³）',sa:'鉛',pt:[20,227],al:true} ];
  // ---------- ① の配置（メスシリンダーは 100 cm³ 用・内径 27 mm として作図）----------
  const K=1.9, CYX=246, CYB=336, CYH=14.7, BENCH=344, PAN=298, SW=21.8, HS=3.463, CARRY=130;
  const ZX0=408, ZX1=572, ZY0=102, ZY1=362, ZCY=(ZY0+ZY1)/2, PPC=(ZY1-ZY0)/11, MEN=0.8;
  const PAR=13.5*Math.tan(10*Math.PI/180)/(10/(Math.PI*1.35*1.35)), PV={side:0,up:PAR,down:-PAR};
  const UP={x:354,y:256,w:46,h:46}, DN={x:354,y:310,w:46,h:46};
  const POS=[{x:176,y:BENCH},{x:84,y:PAN},{x:84,y:PAN},{x:CYX,y:CYB},{x:CYX,y:CYB}];
  const yW=v=>CYB-K*v;
  // ---------- ③ ④ の配置 ----------
  const BX0=72, BX1=268, BTOP=150, BBOT=380, SURF=212, OS=56, OCX=170, OY0=132;
  const MX0=8, MLW=112, MCW=(624-MLW)/7, MRY=458, MRH=42;
  const GX0=58, GX1=408, GY0=48, GY1=384;
  // ---------- 状態 ----------
  const s={scene:'meas',seed:1,si:0,step:0,pa:1,from:null,eye:'side',r1:0,r2:0,ans:null,ok:false,model:false,level:0,done:{},
    mode:'vol',vol:10,mass:100,pick:'fe', liq:'w',sol:'ice',guess:null,dr:0,ft:0,tried:{}, q:0,show:false,gv:20,gset:'m'};
  const LEGE=document.querySelector('.lab-legend'), LEG0=LEGE?LEGE.textContent:'';
  let SM=[], tNow=0, lastT=0, lastStat=0, drag=false, busy=false;
  function roll(seed){ s.seed=seed>>>0; const R=rng(s.seed), ks=['al','zn','fe','cu','pb']; for(let i=4;i>0;i--){ const j=Math.floor(R()*(i+1)), t=ks[i]; ks[i]=ks[j]; ks[j]=t; }
    SM='ABCDE'.split('').map((L,i)=>{ const V=Math.round((9+R()*9)*100)/100, V1=Math.round((44+R()*10)*100)/100, m=Math.round((MT[ks[i]].d*V+(R()-0.5)*0.06)*10)/10; return {L:L,mat:ks[i],V:V,V1:V1,m:m,c1:Math.round(V1),c2:Math.round(V1+V)}; }); s.done={}; }
  const cur=()=>SM[s.si], rk=()=>s.step>=3?'r2':'r1', cz=()=>s.step>=3?cur().c2:cur().c1;
  function samplePos(){ const to=POS[s.step], fr=s.from||to; if(s.pa>=1||(fr.x===to.x&&fr.y===to.y)) return {x:to.x,y:to.y}; const p=ease(s.pa);
    if(p<0.3) return {x:fr.x,y:lerp(fr.y,CARRY,p/0.3)}; if(p<0.6) return {x:lerp(fr.x,to.x,(p-0.3)/0.3),y:CARRY}; return {x:to.x,y:lerp(CARRY,to.y,(p-0.6)/0.4)}; }
  function curLevel(){ const o=cur(); if(s.step<3) return o.V1; if(s.pa>=1) return o.V1+o.V; const p=samplePos(), hs=o.V*HS; if(Math.abs(p.x-CYX)>0.5) return o.V1; let lv=o.V1; for(let i=0;i<8;i++) lv=o.V1+o.V*clamp(p.y-yW(lv),0,hs)/hs; return lv; }
  function meas(){ const o=cur(), mk=s.step>1||(s.step===1&&s.pa>=1), v2k=s.step>3||(s.step===3&&s.pa>=1), vol=Math.round((s.r2-s.r1)*10)/10; return {mk:mk,v1k:s.step>=2,v2k:v2k,vol:vol,rho:vol>0?o.m/vol:NaN}; }
  function nearest(rho){ let b=TB[0]; TB.forEach(k=>{ if(Math.abs(MT[k].d-rho)<Math.abs(MT[b].d-rho)) b=k; }); return b; }
  function setStep(n,anim){ n=clamp(Math.round(n),0,4); const fr=samplePos(), to=POS[n]; s.from=fr; s.step=n; s.pa=(anim&&(fr.x!==to.x||fr.y!==to.y))?0:1; s.model=false; if(n<4){ s.ans=null; s.ok=false; } s.level=curLevel(); syncSl(); syncB(); }
  function setSample(i){ s.si=clamp(Math.round(i)||0,0,4); const o=cur(); s.step=0; s.pa=1; s.from=null; s.ans=null; s.ok=false; s.model=false; s.r1=o.c1+2; s.r2=o.c2-2; s.level=o.V1; if(s.scene==='meas'){ $('a').value=String(s.si); syncSl(); syncB(); } }
  function next(){ if(s.step<4) setStep(s.step+1,true); else setSample((s.si+1)%5); }
  function bump(d){ const c=cz(), k=rk(); s[k]=clamp(Math.round((s[k]+d)*10)/10,c-5,c+5); s.model=false; syncSl(); }
  function readAt(y){ const c=cz(); s[rk()]=clamp(Math.round((c-(y-ZCY)/PPC)*10)/10,c-5,c+5); s.model=false; syncSl(); }
  function model(){ const o=cur(), r=v=>Math.round(v*10)/10; s.eye='side'; if(s.scene==='meas'&&s.step<4) $('b').value='side'; if(s.step>=3){ s.r2=r(o.V1+o.V); if(s.step>=4) s.r1=r(o.V1); } else s.r1=r(o.V1); s.model=true; syncSl(); }
  function answer(k){ if(!MT[k]||s.step<4) return; const o=cur(), M=meas(); s.ans=k; s.ok=k===o.mat; if(s.ok) s.done[o.L]={V:M.vol,m:o.m,rho:M.rho,mat:o.mat}; if(s.scene==='meas') $('b').value=k; }
  function setMode(m){ if(m!=='vol'&&m!=='mass') return; s.mode=m; if(s.scene==='cmp'){ $('a').value=m; syncSl(); } }
  const floats=()=>MT[s.sol].d<MT[s.liq].d;
  function sinkV(){ const ds=MT[s.sol].d, dl=MT[s.liq].d; return 50+260*clamp((ds-dl)/ds,0,1); }
  const fDur=()=>floats()?2.6:0.35+(BBOT-2-SURF)/sinkV()+0.4;
  function fState(){ const fl=floats(), f=MT[s.sol].d/MT[s.liq].d, eq=fl?SURF+f*OS:BBOT-2; let yb=OY0;
    if(s.dr>0){ const t=s.dr===2?99:s.ft, T1=0.35; if(t<T1) yb=OY0+(SURF-OY0)*(t/T1)*(t/T1); else { const u=t-T1; yb=fl?eq-(eq-SURF)*Math.exp(-2.6*u)*Math.cos(6.5*u):Math.min(eq,SURF+sinkV()*u); } }
    return {fl:fl,f:f,eq:eq,yb:yb}; }
  function setLiq(k){ if(LIQ.indexOf(k)<0) return; s.liq=k; s.dr=0; s.ft=0; s.guess=null; if(s.scene==='float') $('a').value=k; }
  function setSol(k){ if(SOL.indexOf(k)<0) return; s.sol=k; s.dr=0; s.ft=0; s.guess=null; if(s.scene==='float') $('b').value=k; }
  function drop(){ if(s.dr===0){ s.dr=1; s.ft=0; } }
  function finish(){ s.dr=2; s.tried[s.sol+'_'+s.liq]=floats()?'f':'s'; }
  function setQ(i){ s.q=clamp(Math.round(i)||0,0,QZ.length-1); s.show=false; s.gset=QZ[s.q].gs||'m'; if(s.scene==='graph'){ $('a').value=String(s.q); $('b').value=s.gset; } }
  function step(dt){ tNow+=dt; if(s.pa<1){ s.pa=Math.min(1,s.pa+dt/(s.step===3?1.6:0.9)); if(s.pa>=1) syncSl(); } s.level=curLevel();
    if(s.dr===1){ s.ft+=dt; if(s.ft>=fDur()) finish(); } }
  // ---------- ① はかって見分ける ----------
  const MCH=['① 質量をはかる','② 水の体積を読む','③ 沈めて、また読む','④ 計算して見分ける'];
  const GUIDE=['「電子てんびんにのせる」をおして、試料の質量をはかります。てんびんは水平な台に置き、表示を 0.0 g にしてからのせます。',
    '質量を記録しました。次に、メスシリンダーに入れた水の体積を読みます。',
    '右の拡大図で、赤い線を液面のへこんだ下の面に合わせます（線をドラッグ、または ▲▼）。合わせたら「記録して、試料を沈める」。',
    '試料を糸でつるして、静かに沈めました。ふえた分が試料の体積です。もう一度、赤い線を液面に合わせます。',
    '密度を計算しました。右の表から、密度がいちばん近い物質をタップしましょう。'];
  function drawSample(o,p){ const hs=o.V*HS; ctx.fillStyle=s.ok?MT[o.mat].c:'#aab4c3'; ctx.strokeStyle=s.ok?MT[o.mat].e:'#56627a'; ctx.lineWidth=1.5; rr(p.x-SW/2,p.y-hs,SW,hs,4); ctx.fill(); ctx.stroke(); tx(o.L,p.x,p.y-hs/2+4.5,12.5,'#1e293b','center',true); }
  function drawCyl(lv){ const xl=CYX-CYH, xr=CYX+CYH, top=yW(100)-10;
    ctx.fillStyle='rgba(147,197,253,.55)'; ctx.fillRect(xl,yW(lv),CYH*2,CYB-yW(lv)); ctx.strokeStyle='rgba(30,64,175,.7)'; ctx.lineWidth=1.3; ln(xl,yW(lv),xr,yW(lv));
    ctx.fillStyle='#cbd5e1'; rr(CYX-27,CYB,54,8,3); ctx.fill();
    ctx.strokeStyle='#475569'; ctx.lineWidth=2; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(xl-4,top-3); ctx.lineTo(xl,top+2); ctx.lineTo(xl,CYB); ctx.lineTo(xr,CYB); ctx.lineTo(xr,top+2); ctx.lineTo(xr+2,top-3); ctx.stroke();
    ctx.strokeStyle='#64748b'; ctx.lineWidth=1; for(let v=5;v<=100;v+=5){ const y=yW(v); ln(xl,y,xl+(v%50===0?12:v%10===0?8:5),y); if(v%20===0) tx(String(v),xl-5,y+3.5,9.5,'#475569','right',false); } }
  function drawBench(){ const o=cur(), p=samplePos(), lv=s.level, hs=o.V*HS, inCyl=s.step>=3&&Math.abs(p.x-CYX)<0.5&&p.y>yW(100);
    box(8,44,328,328,'#fff','#cbd5e1'); ctx.fillStyle='#e2e8f0'; ctx.fillRect(9,BENCH,326,5);
    tx('試料'+o.L+'：正体のわからない金属'+(s.ok?' → '+MT[o.mat].nm:''),18,62,11,'#475569','left',true);
    ctx.fillStyle='#94a3b8'; rr(34,PAN,100,6,3); ctx.fill(); ctx.fillStyle='#64748b'; ctx.fillRect(78,PAN+6,12,8); ctx.fillStyle='#475569'; rr(24,PAN+14,120,BENCH-PAN-14,6); ctx.fill();
    ctx.fillStyle='#0f172a'; rr(40,PAN+19,88,21,4); ctx.fill();
    const on=(s.step===1&&s.pa>=0.97)||s.step===2||(s.step===3&&s.pa<0.04); tx((on?o.m.toFixed(1):'0.0')+' g',121,PAN+35,14,'#86efac','right',true);
    if(s.step>=3){ ctx.strokeStyle='#92400e'; ctx.lineWidth=1.2; ln(p.x,p.y-hs,p.x,52); }
    if(inCyl){ drawSample(o,p); drawCyl(lv); } else { drawCyl(lv); drawSample(o,p); }
    if(s.step>=3) tx('糸',p.x+6,74,10,'#92400e','left',true);
    const c=cz(), ya=yW(c+5.5), yb=yW(c-5.5); ctx.strokeStyle='#0e7490'; ctx.lineWidth=1.3; ctx.setLineDash([4,3]); ctx.strokeRect(CYX-CYH-5,ya,CYH*2+10,yb-ya); ln(CYX+CYH+5,ya,344,ZY0); ln(CYX+CYH+5,yb,344,ZY1); ctx.setLineDash([]);
    tag('電子てんびん',84,364,10.5,'#334155',null,'center'); tag('メスシリンダー',CYX,364,10.5,'#334155',null,'center');
    if(s.step===0) tag('▶ 図をタップ：てんびんにのせる',110,96,11.5,'#0e7490',null,'center'); }
  function eyeIcon(x,y){ ctx.fillStyle='#fff'; ctx.strokeStyle='#334155'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(x-12,y); ctx.quadraticCurveTo(x,y-10,x+12,y); ctx.quadraticCurveTo(x,y+10,x-12,y); ctx.closePath(); ctx.fill(); ctx.stroke(); dot(x,y,4,'#334155'); }
  function drawZoom(){ const x0=344, y0=44, w=288, h=328, c=cz(), k=rk(), rd=s[k], lvA=s.level+PV[s.eye], Y=v=>ZCY-(v-c)*PPC, mid=(ZX0+ZX1)/2, half=(ZX1-ZX0)/2, yb=Y(lvA), R=MEN*PPC;
    box(x0,y0,w,h,'#fff','#cbd5e1');
    tx('液面の拡大（目盛りを読む）',x0+12,y0+20,12.5,'#0f172a','left',true); tx(s.step>=3?'試料を沈めたあと':'水だけのとき',x0+w-12,y0+20,10.5,'#0e7490','right',true);
    tx('液面のへこんだ下の面を、真横から読みます。',x0+12,y0+37,10.5,'#475569','left',false); tx('1目盛り（1 cm³）の10分の1まで、目分量で読みます。',x0+12,y0+51,10.5,'#475569','left',false);
    ctx.save(); ctx.beginPath(); ctx.rect(ZX0,ZY0,ZX1-ZX0,ZY1-ZY0); ctx.clip();
    ctx.fillStyle='#f8fafc'; ctx.fillRect(ZX0,ZY0,ZX1-ZX0,ZY1-ZY0);
    ctx.fillStyle='rgba(96,165,250,.26)'; ctx.fillRect(ZX0,yb-R,ZX1-ZX0,R+1);
    const curve=first=>{ for(let i=0;i<=40;i++){ const u=-1+i/20, px=mid+u*half, py=yb-R*Math.pow(Math.abs(u),3.2); if(first&&i===0) ctx.moveTo(px,py); else ctx.lineTo(px,py); } };
    ctx.beginPath(); ctx.moveTo(ZX0,ZY1+4); curve(false); ctx.lineTo(ZX1,ZY1+4); ctx.closePath(); ctx.fillStyle='rgba(147,197,253,.78)'; ctx.fill();
    if(s.eye!=='side'){ ctx.fillStyle='rgba(191,219,254,.8)'; ctx.strokeStyle='rgba(29,78,216,.55)'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.ellipse(mid,yb-R,half,10,0,0,TAU); ctx.fill(); ctx.stroke(); }
    ctx.beginPath(); curve(true); ctx.strokeStyle='#1d4ed8'; ctx.lineWidth=2; ctx.stroke();
    for(let v=Math.ceil(c-5.6);v<=Math.floor(c+5.6);v++){ const y=Y(v), len=v%10===0?52:v%5===0?36:22; ctx.strokeStyle='#1e293b'; ctx.lineWidth=v%5===0?1.8:1.2; ln(ZX0,y,ZX0+len,y); if(v%10===0) tag(String(v),ZX0+62,y+5,14,'#1e293b','rgba(255,255,255,.85)'); }
    ctx.restore();
    ctx.strokeStyle='#475569'; ctx.lineWidth=3; ln(ZX0,ZY0,ZX0,ZY1); ln(ZX1,ZY0,ZX1,ZY1);
    const ey=s.eye==='up'?ZY0+18:s.eye==='down'?ZY1-18:clamp(yb,ZY0+12,ZY1-12);
    ctx.strokeStyle='rgba(51,65,85,.55)'; ctx.lineWidth=1.2; ctx.setLineDash([5,4]); ln(604-13,ey,mid,yb); ctx.setLineDash([]); eyeIcon(604,ey); tx({side:'真横',up:'ななめ上',down:'ななめ下'}[s.eye],604,ey+(s.eye==='down'?-15:22),9.5,'#334155','center',true);
    const ry=clamp(Y(rd),ZY0,ZY1); ctx.strokeStyle='#dc2626'; ctx.lineWidth=2; ctx.setLineDash([7,4]); ln(ZX0-6,ry,ZX1+6,ry); ctx.setLineDash([]);
    ctx.fillStyle='#dc2626'; ctx.beginPath(); ctx.moveTo(ZX0-6,ry); ctx.lineTo(ZX0-17,ry-7); ctx.lineTo(ZX0-17,ry+7); ctx.closePath(); ctx.fill();
    tx('読み取り',x0+33,y0+78,10,'#64748b','center',true); tx(rd.toFixed(1),x0+33,y0+100,17,'#dc2626','center',true); tx('cm³',x0+33,y0+115,10,'#64748b','center',false);
    [[UP,'▲'],[DN,'▼']].forEach(b=>{ ctx.fillStyle='#fff'; ctx.strokeStyle='#0e7490'; ctx.lineWidth=1.6; rr(b[0].x,b[0].y,b[0].w,b[0].h,9); ctx.fill(); ctx.stroke(); tx(b[1],b[0].x+b[0].w/2,b[0].y+24,17,'#0e7490','center',true); tx(b[1]==='▲'?'+0.1':'−0.1',b[0].x+b[0].w/2,b[0].y+39,10,'#0e7490','center',true); });
    if(s.eye==='up') tag('ななめ上：大きく読みすぎる',mid,ZY1-10,10.5,'#b91c1c',null,'center');
    else if(s.eye==='down') tag('ななめ下：小さく読みすぎる',mid,ZY0+18,10.5,'#b91c1c',null,'center');
    if(s.model) tag('↑ へこんだ下の面に合わせた',mid,Math.min(ZY1-8,yb+24),10.5,'#15803d',null,'center'); }
  function drawRec(){ const x0=8, y0=380, w=328, h=252, o=cur(), M=meas(), act=s.step;
    box(x0,y0,w,h,'#fff','#cbd5e1'); tx('記録と計算（試料'+o.L+'）',x0+12,y0+22,13,'#0f172a','left',true);
    const row=(y,l,v,on,have)=>{ if(on){ ctx.fillStyle='#ecfeff'; rr(x0+6,y-16,w-12,23,6); ctx.fill(); } tx(l,x0+14,y,12,'#334155','left',false); tx(v,x0+w-14,y,have?13.5:11.5,have?'#0f172a':'#94a3b8','right',have); };
    row(y0+46,'① 試料の質量',M.mk?o.m.toFixed(1)+' g':'（まだ）',act===1,M.mk);
    row(y0+70,'② 水だけのときの目盛り',M.v1k?s.r1.toFixed(1)+' cm³':'（まだ）',act===2,M.v1k);
    row(y0+94,'③ 試料を沈めたあとの目盛り',M.v2k?s.r2.toFixed(1)+' cm³':'（まだ）',act===3,M.v2k);
    ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1; ln(x0+12,y0+104,x0+w-12,y0+104);
    if(M.v2k){ fit('試料の体積 ＝ ③ － ② ＝ '+s.r2.toFixed(1)+' － '+s.r1.toFixed(1)+' ＝ '+M.vol.toFixed(1)+' cm³',x0+14,y0+124,w-28,12,'#0f172a','left',false);
      if(M.vol>0){ tx('密度 ＝ 質量 ÷ 体積',x0+14,y0+146,12,'#0f172a','left',false); fit('＝ '+o.m.toFixed(1)+' g ÷ '+M.vol.toFixed(1)+' cm³ ＝ '+M.rho.toFixed(2)+' g/cm³',x0+14,y0+170,w-28,15,'#b91c1c','left',true); }
      else tx('体積が 0 以下です。目盛りを読み直しましょう。',x0+14,y0+150,12,'#b91c1c','left',true); }
    else { tx('試料の体積 ＝ ③ － ②',x0+14,y0+124,12,'#94a3b8','left',false); tx('密度 ＝ 質量 ÷ 体積',x0+14,y0+146,12,'#94a3b8','left',false); }
    let g=GUIDE[s.step], col='#334155';
    if(s.step===4&&s.ans){ const df=Math.abs(M.rho-MT[o.mat].d), far=df/MT[o.mat].d>0.04;
      if(s.ok){ g='正解。試料'+o.L+'は'+MT[o.mat].nm+'（表の値 '+MT[o.mat].ds+' g/cm³）です。測定した値との差は '+df.toFixed(2)+' g/cm³。'+(far?'差が大きいので、目盛りの読み方を確かめましょう。':''); col='#15803d'; }
      else { g=MT[s.ans].nm+'の密度は '+MT[s.ans].ds+' g/cm³ です。測定した '+(isFinite(M.rho)?M.rho.toFixed(2):'—')+' g/cm³ に、もっと近い物質をさがしましょう。'+(far?'「お手本の読み方」で読み直すと、値が変わります。':''); col='#b91c1c'; } }
    wrapT(g,x0+14,y0+198,w-28,11.5,col,16,s.step===4&&!!s.ans); }
  function drawTable(){ const x0=344, y0=380, w=288, h=252, o=cur(); box(x0,y0,w,h,'#fff','#cbd5e1');
    tx('密度の表（g/cm³）',x0+12,y0+22,13,'#0f172a','left',true); tx('20℃（亜鉛は25℃）',x0+w-12,y0+22,10,'#64748b','right',false);
    TB.forEach((k,i)=>{ const y=y0+34+i*28, sel=s.ans===k; ctx.fillStyle=sel?(s.ok?'#dcfce7':'#fee2e2'):(i%2?'#f8fafc':'#fff'); rr(x0+8,y+1,w-16,26,6); ctx.fill(); if(s.step>=4||sel){ ctx.strokeStyle=sel?(s.ok?'#16a34a':'#dc2626'):'#cbd5e1'; ctx.lineWidth=sel?2:1; ctx.stroke(); }
      tx(MT[k].nm,x0+20,y+19,12.5,'#0f172a','left',true); tx(MT[k].ds,x0+w-66,y+19,13.5,'#0f172a','right',true); if(sel) tx(s.ok?'○ 正解':'× ちがう',x0+w-16,y+19,11,s.ok?'#15803d':'#b91c1c','right',true); });
    tx(s.step>=4?(s.ok?'「次の試料へ」で、別の試料を調べられます。':'↑ 密度がいちばん近い物質をタップ'):'④で、この表から物質をえらびます。',x0+12,y0+h-9,10.5,s.step>=4&&!s.ok?'#0e7490':'#64748b','left',s.step>=4&&!s.ok); }
  function drawMeas(){ for(let i=0;i<4;i++) chip(8+i*158,8,150,30,MCH[i],s.step===i+1,11.5); drawBench(); drawZoom(); drawRec(); drawTable(); }
  // ---------- ② 同じ体積・同じ質量でくらべる ----------
  function cube(cx,by,a,col,edge){ const d=a*0.35, x=cx-(a+d)/2, y=by-a; ctx.lineJoin='round'; ctx.strokeStyle=edge; ctx.lineWidth=1.3;
    ctx.fillStyle=col; ctx.fillRect(x,y,a,a); ctx.strokeRect(x,y,a,a);
    ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x+d,y-d); ctx.lineTo(x+a+d,y-d); ctx.lineTo(x+a,y); ctx.closePath(); ctx.fillStyle=col; ctx.fill(); ctx.fillStyle='rgba(255,255,255,.35)'; ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x+a,y); ctx.lineTo(x+a+d,y-d); ctx.lineTo(x+a+d,y+a-d); ctx.lineTo(x+a,y+a); ctx.closePath(); ctx.fillStyle=col; ctx.fill(); ctx.fillStyle='rgba(15,23,42,.18)'; ctx.fill(); ctx.stroke(); }
  function cmpVals(){ return CM.map(k=>s.mode==='vol'?{k:k,V:s.vol,m:MT[k].d*s.vol}:{k:k,V:s.mass/MT[k].d,m:s.mass}); }
  function drawCmp(){ const vol=s.mode==='vol', vs=cmpVals(), maxSide=Math.cbrt(Math.max.apply(null,vs.map(v=>v.V))), sc=Math.min(26,66/maxSide), by=236, pi=CM.indexOf(s.pick);
    chip(8,8,308,34,'同じ体積で、質量をくらべる',vol,12.5); chip(324,8,308,34,'同じ質量で、体積をくらべる',!vol,12.5);
    box(8,48,624,452,'#fff','#cbd5e1');
    if(pi>=0){ ctx.fillStyle='#ecfeff'; rr(10+pi*104,50,100,448,8); ctx.fill(); ctx.strokeStyle='#67e8f9'; ctx.lineWidth=1.5; ctx.stroke(); }
    ctx.strokeStyle='#334155'; ctx.lineWidth=1.5; ln(20,64,20+sc,64); ln(20,60,20,68); ln(20+sc,60,20+sc,68); tx('1 cm',26+sc,68,10,'#334155','left',false);
    tx(vol?'どれも体積 '+s.vol.toFixed(1)+' cm³（立方体の1辺 '+Math.cbrt(s.vol).toFixed(2)+' cm）':'どれも質量 '+s.mass.toFixed(0)+' g',622,68,11,'#0e7490','right',true);
    const mx=Math.max.apply(null,vs.map(v=>vol?v.m:v.V));
    vs.forEach((v,i)=>{ const cx=60+104*i, M=MT[v.k], a=Math.cbrt(v.V)*sc;
      cube(cx,by,a,M.c,M.e);
      ctx.fillStyle='#94a3b8'; rr(cx-44,by,88,6,3); ctx.fill(); ctx.fillStyle='#0f172a'; rr(cx-40,by+10,80,24,5); ctx.fill(); tx(v.m.toFixed(1)+' g',cx+33,by+27,13,'#86efac','right',true);
      tx(M.nm,cx,by+56,12.5,'#0f172a','center',true); tx(M.ds+' g/cm³',cx,by+72,10.5,'#475569','center',false); tx('体積 '+v.V.toFixed(1)+' cm³',cx,by+88,10.5,vol?'#475569':'#b91c1c','center',!vol);
      const val=vol?v.m:v.V, bh=Math.max(2,104*val/mx); ctx.fillStyle=M.c; ctx.strokeStyle=M.e; ctx.lineWidth=1.3; ctx.fillRect(cx-28,490-bh,56,bh); ctx.strokeRect(cx-28,490-bh,56,bh);
      tx(val.toFixed(1)+(vol?' g':' cm³'),cx,490-bh-6,11.5,'#0f172a','center',true); });
    tx(vol?'質量をくらべる（体積は同じ）':'体積をくらべる（質量は同じ）',20,356,11.5,'#0f172a','left',true);
    ctx.strokeStyle='#475569'; ctx.lineWidth=1.5; ln(16,490,624,490);
    box(8,506,624,126,'#fff','#cbd5e1'); const P=MT[s.pick], al=MT.al, pb=MT.pb;
    tx(vol?'同じ体積なら、密度が大きい物質ほど質量が大きい。':'同じ質量なら、密度が大きい物質ほど体積が小さい。',20,528,13,'#0f172a','left',true);
    fit(vol?P.nm+'：質量 ＝ 密度 × 体積 ＝ '+P.ds+' g/cm³ × '+s.vol.toFixed(1)+' cm³ ＝ '+(P.d*s.vol).toFixed(1)+' g':P.nm+'：体積 ＝ 質量 ÷ 密度 ＝ '+s.mass.toFixed(0)+' g ÷ '+P.ds+' g/cm³ ＝ '+(s.mass/P.d).toFixed(1)+' cm³',20,552,600,12.5,'#b91c1c','left',true);
    fit(vol?'鉛の質量は、同じ体積のアルミニウムの約 '+(pb.d/al.d).toFixed(1)+' 倍（11.35 ÷ 2.70）。氷は水（0.998 g/cm³）より密度が小さい。':'アルミニウムの体積は、同じ質量の鉛の約 '+(pb.d/al.d).toFixed(1)+' 倍（11.35 ÷ 2.70）。氷は、同じ質量の水より体積が大きい。',20,574,600,11.5,'#334155','left',false);
    fit('密度 ＝ 物質 1 cm³ あたりの質量（g/cm³）。大きさや形が変わっても、物質の種類が同じなら密度は同じです。',20,596,600,11.5,'#334155','left',false);
    fit('密度は、金属が20℃（亜鉛は25℃）、氷が0℃の値。物質をタップすると、計算の式が変わります。',20,616,600,10.5,'#64748b','left',false); }
  // ---------- ③ 液体に入れる（浮く・沈む）----------
  function drawFloat(){ const F=fState(), so=MT[s.sol], lq=MT[s.liq], done=s.dr===2, ox=OCX-OS/2, oy=F.yb-OS;
    box(8,8,322,392,'#fff','#cbd5e1');
    tx('予想は？',18,41,12.5,'#0f172a','left',true); chip(96,16,100,40,'浮く',s.guess==='f',14); chip(206,16,100,40,'沈む',s.guess==='s',14);
    if(done) fit(s.guess?((s.guess==='f')===F.fl?'○ 予想どおり':'× 予想とちがった'):'（予想なし）',18,84,116,12.5,s.guess?((s.guess==='f')===F.fl?'#15803d':'#b91c1c'):'#64748b','left',true);
    else if(!s.guess) fit('↑ まず予想を',18,84,116,11.5,'#0e7490','left',true);
    ctx.fillStyle='rgba('+lq.rgb.join(',')+','+(s.liq==='hg'?0.9:0.62)+')'; ctx.fillRect(BX0,SURF,BX1-BX0,BBOT-SURF);
    if(s.liq==='hg'){ ctx.strokeStyle='rgba(255,255,255,.75)'; ctx.lineWidth=3; ln(BX0+12,SURF+10,BX0+12,BBOT-14); ctx.lineWidth=1.5; ln(BX0+22,SURF+18,BX0+22,BBOT-40); }
    ctx.fillStyle=so.c; ctx.strokeStyle=so.e; ctx.lineWidth=1.8; rr(ox,oy,OS,OS,5); ctx.fill(); ctx.stroke();
    if(F.yb>SURF+0.5){ const t0=Math.max(oy,SURF); ctx.fillStyle='rgba('+lq.rgb.join(',')+','+(s.liq==='hg'?0.5:0.3)+')'; ctx.fillRect(ox+1,t0,OS-2,F.yb-t0-1); }
    fit(so.nm,OCX,oy+OS/2+4,OS-8,11,'#1e293b','center',true);
    ctx.strokeStyle='rgba(30,64,175,.6)'; ctx.lineWidth=1.3; ln(BX0,SURF,ox,SURF); ln(ox+OS,SURF,BX1,SURF); if(F.yb<=SURF||oy>SURF) ln(ox,SURF,ox+OS,SURF);
    ctx.strokeStyle='#475569'; ctx.lineWidth=2.5; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(BX0-7,BTOP-4); ctx.lineTo(BX0,BTOP+3); ctx.lineTo(BX0,BBOT); ctx.lineTo(BX1,BBOT); ctx.lineTo(BX1,BTOP+3); ctx.lineTo(BX1+7,BTOP-4); ctx.stroke();
    tx('液面',BX1-6,SURF-6,10,'#1e40af','right',true);
    tx(lq.nm+'（'+lq.ds+' g/cm³）',OCX,395,11.5,'#0f172a','center',true);
    if(s.dr===0) tag('▶「入れて確かめる」か、ビーカーをタップ',169,146,11,'#0e7490',null,'center');
    else if(done) tag(so.nm+'は、'+lq.nm+'に'+(F.fl?'浮く':'沈む'),OCX,146,12.5,F.fl?'#1d4ed8':'#334155',null,'center');
    // 右：密度をくらべる
    const x0=338, w=294; box(x0,8,w,392,'#fff','#cbd5e1'); tx('密度をくらべる',x0+12,30,13,'#0f172a','left',true);
    [[42,'入れる固体',so,s.sol==='ps'?'1.05〜1.07（まん中の値で計算）':'（'+so.tp+'）'],[128,'ビーカーの液体',lq,'（'+lq.tp+'）']].forEach(r=>{ box(x0+10,r[0],w-20,78,'#f8fafc','#e2e8f0'); tx(r[1],x0+22,r[0]+20,10.5,'#64748b','left',true); fit(r[2].nm,x0+22,r[0]+48,120,17,'#0f172a','left',true); tx(r[2].ds+' g/cm³',x0+w-22,r[0]+48,17,'#0f172a','right',true); tx(r[3],x0+w-22,r[0]+67,10,'#64748b','right',false); });
    if(!done){ tx('固体と液体、密度が大きいのはどちら？',x0+22,240,12,'#0f172a','left',true); tx('予想してから、入れて確かめましょう。',x0+22,260,11.5,'#475569','left',false); }
    else { tx(so.ds+'  '+(F.fl?'＜':'＞')+'  '+lq.ds,x0+w/2,246,22,F.fl?'#1d4ed8':'#334155','center',true); tx('固体の密度のほうが'+(F.fl?'小さい → 浮く':'大きい → 沈む'),x0+w/2,270,13,'#0f172a','center',true);
      if(F.fl) fit('液面より下にある部分：体積の約 '+Math.round(F.f*100)+'%（'+so.ds+' ÷ '+lq.ds+'）',x0+w/2,292,w-28,11.5,'#475569','center',false); }
    box(x0+10,312,w-20,80,'#ecfeff','#a5f3fc'); tx('固体の密度 ＜ 液体の密度 → 浮く',x0+22,334,12,'#0f172a','left',true); tx('固体の密度 ＞ 液体の密度 → 沈む',x0+22,354,12,'#0f172a','left',true);
    fit(s.liq==='hg'?'水銀は有毒。学校では実験しません（映像で確かめる）':'浮力のしくみ →「水圧と浮力」のページへ',x0+22,378,w-44,11,s.liq==='hg'?'#b91c1c':'#64748b','left',s.liq==='hg');
    // 下：調べた結果
    box(8,408,624,224,'#fff','#cbd5e1'); tx('調べた結果（マスをタップすると、その組み合わせになります）',18,427,11.5,'#0f172a','left',true);
    SOL.forEach((k,j)=>{ const cx=MX0+MLW+MCW*(j+0.5); fit(MT[k].nm,cx,442,MCW-4,10.5,'#0f172a','center',true); tx(MT[k].ds,cx,454,9.5,'#64748b','center',false); });
    LIQ.forEach((l,i)=>{ const y=MRY+i*MRH; fit(MT[l].nm,MX0+10,y+19,MLW-14,11.5,'#0f172a','left',true); tx(MT[l].ds+' g/cm³',MX0+10,y+33,9.5,'#64748b','left',false);
      SOL.forEach((k,j)=>{ const x=MX0+MLW+MCW*j, r=s.tried[k+'_'+l], sel=k===s.sol&&l===s.liq; ctx.fillStyle=r==='f'?'#dbeafe':r==='s'?'#e2e8f0':'#fff'; rr(x+2,y+2,MCW-4,MRH-4,6); ctx.fill(); ctx.strokeStyle=sel?'#0e7490':'#cbd5e1'; ctx.lineWidth=sel?2.5:1; ctx.stroke();
        tx(r==='f'?'浮く':r==='s'?'沈む':'？',x+MCW/2,y+MRH/2+4.5,r?12.5:13,r==='f'?'#1d4ed8':r==='s'?'#334155':'#94a3b8','center',true); }); }); }
  // ---------- ④ 質量と体積のグラフ・計算問題 ----------
  function drawGraph(){ const g=GS[s.gset], X=v=>GX0+(GX1-GX0)*v/50, Y=m=>GY1-(GY1-GY0)*m/g.ym, Q=QZ[s.q];
    box(8,8,416,416,'#fff','#cbd5e1'); tx('質量と体積のグラフ',20,29,13,'#0f172a','left',true); tx('直線の傾き ＝ 密度',412,29,11.5,'#0e7490','right',true);
    tx('質量（g）',16,43,10,'#64748b','left',false); tx('体積（cm³）',(GX0+GX1)/2,414,10.5,'#64748b','center',false);
    ctx.lineWidth=1; for(let m=0;m<=g.ym+1e-9;m+=g.yt){ ctx.strokeStyle='#e2e8f0'; ln(GX0,Y(m),GX1,Y(m)); tx(String(m),GX0-6,Y(m)+3.5,10,'#475569','right',false); }
    for(let v=0;v<=50;v+=5){ ctx.strokeStyle=v%10===0?'#e2e8f0':'#f1f5f9'; ln(X(v),GY0,X(v),GY1); if(v%10===0) tx(String(v),X(v),GY1+15,10,'#475569','center',false); }
    ctx.strokeStyle='#475569'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(GX0,GY0-4); ctx.lineTo(GX0,GY1); ctx.lineTo(GX1+2,GY1); ctx.stroke();
    ctx.save(); ctx.beginPath(); ctx.rect(GX0,GY0,GX1-GX0+1,GY1-GY0+1); ctx.clip();
    g.ks.forEach(k=>{ const d=MT[k].d; ctx.strokeStyle=MT[k].lc; ctx.lineWidth=2.4; ln(X(0),Y(0),X(50),Y(d*50)); });
    ctx.restore();
    g.ks.forEach((k,i)=>{ const d=MT[k].d, lv=g.lv[i]; tag(MT[k].nm,X(lv),Y(d*lv)+4,10.5,MT[k].lc,'rgba(255,255,255,.92)','center'); });
    ctx.strokeStyle='#0e7490'; ctx.lineWidth=1.5; ctx.setLineDash([5,4]); ln(X(s.gv),GY0,X(s.gv),GY1); ctx.setLineDash([]);
    g.ks.forEach(k=>{ const m=MT[k].d*s.gv; if(m<=g.ym) dot(X(s.gv),Y(m),4,MT[k].lc,'#fff'); });
    ctx.fillStyle='#0e7490'; ctx.beginPath(); ctx.moveTo(X(s.gv),GY0+1); ctx.lineTo(X(s.gv)-7,GY0-10); ctx.lineTo(X(s.gv)+7,GY0-10); ctx.closePath(); ctx.fill();
    if(s.gset==='m') Object.keys(s.done).forEach(L=>{ const p=s.done[L]; if(p.V>0&&p.V<=50&&p.m<=g.ym){ const x=X(p.V), y=Y(p.m); ctx.fillStyle='#0f172a'; ctx.beginPath(); ctx.moveTo(x,y-6); ctx.lineTo(x+6,y); ctx.lineTo(x,y+6); ctx.lineTo(x-6,y); ctx.closePath(); ctx.fill(); tag(L,x+9,y+4,10.5,'#0f172a'); } });
    if(Q.pt&&(s.show||Q.al)&&Q.pt[1]<=g.ym){ const x=X(Q.pt[0]), y=Y(Q.pt[1]); dot(x,y,6,'#facc15','#b45309'); tag('P',x-20,y-9,11,'#b45309'); }
    // 右：たて線の位置の質量
    const x0=432, w=200; box(x0,8,w,416,'#fff','#cbd5e1'); tx('体積 '+s.gv.toFixed(1)+' cm³ のとき',x0+12,29,12.5,'#0e7490','left',true);
    tx('物質',x0+26,50,10,'#64748b','left',false); tx('質量',x0+134,50,10,'#64748b','right',false); tx('密度',x0+w-10,50,10,'#64748b','right',false);
    g.ks.forEach((k,i)=>{ const y=58+i*30; if(i%2===0){ ctx.fillStyle='#f8fafc'; rr(x0+6,y,w-12,28,5); ctx.fill(); } dot(x0+16,y+14,4.5,MT[k].lc); fit(MT[k].nm,x0+26,y+18.5,62,11.5,'#0f172a','left',true); tx((MT[k].d*s.gv).toFixed(1)+' g',x0+134,y+18.5,11.5,'#0f172a','right',true); tx(MT[k].ds,x0+w-10,y+18.5,11,'#475569','right',false); });
    let y=58+g.ks.length*30+22; y=wrapT('グラフは原点を通る直線（比例）になります。',x0+12,y,w-24,11.5,'#0f172a',17,true);
    y=wrapT('傾き ＝ 質量 ÷ 体積 ＝ 密度。線が急な物質ほど、密度が大きい。',x0+12,y+2,w-24,11.5,'#334155',17,false);
    y=wrapT(s.gset==='m'?'同じ体積（たて線）でくらべると、上にある線ほど質量が大きい。':'水より下の線（氷・エタノール）は、水より密度が小さい。',x0+12,y+2,w-24,11.5,'#334155',17,false);
    const ds=Object.keys(s.done); wrapT(ds.length?'◆＝①ではかった試料（'+ds.join('・')+'）':'①で試料を見分けると、その点（◆）がグラフに出ます。',x0+12,Math.max(y+8,378),w-24,10.5,'#64748b',15,false);
    // 下：計算問題
    box(8,432,624,200,'#fff','#cbd5e1'); tx('計算問題　問'+(s.q+1)+'／'+QZ.length+'（'+Q.t+'）',20,454,13,'#0f172a','left',true);
    fit('密度＝質量÷体積　質量＝密度×体積　体積＝質量÷密度',620,454,330,10.5,'#64748b','right',false);
    fit('密度（g/cm³）：アルミニウム 2.70　亜鉛 7.13　鉄 7.87　銅 8.96　鉛 11.35　水 0.998　エタノール 0.789',20,621,600,10.5,'#64748b','left',false);
    let yy=wrapT(Q.q,20,482,600,13.5,'#0f172a',21,false)+8;
    if(s.show){ Q.a.forEach(l=>{ yy=wrapT(l,20,yy,600,12.5,'#0e7490',20,true); }); tx('答え：'+Q.ans,20,Math.min(622,yy+8),15,'#b91c1c','left',true); }
    else tag('▶「答えを見る」で、解き方と答えが出ます',22,Math.min(618,yy+14),12,'#0e7490','#ecfeff'); }
  function draw(){ ctx.clearRect(0,0,W,H); ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H); if(s.scene==='meas') drawMeas(); else if(s.scene==='cmp') drawCmp(); else if(s.scene==='float') drawFloat(); else drawGraph(); }
  // ---------- 操作部（場面ごとに、えらぶ中身を入れかえる）----------
  const LEG={meas:LEG0,
    cmp:'立方体の大きさは、体積に合わせてかいています（左上の線が 1 cm）。下の棒グラフは、同じ体積のときは質量を、同じ質量のときは体積を表します。物質をタップすると、計算の式が変わります。密度は、金属が20℃（亜鉛は25℃）、氷が0℃の値です。',
    float:'「浮く」「沈む」をタップして予想してから、「入れて確かめる」をおします。下の表のマスをタップすると、固体と液体の組み合わせが変わります。浮き沈みは密度の大小だけで判定していて、動く速さは目安です。水銀は有毒なので、学校では実験しません。',
    graph:'グラフをなぞるか、スライダーを動かすと、たて線の位置（体積）が変わり、そのときの質量が右に出ます。直線の傾きが密度です。①で見分けた試料は、◆の点でグラフに出ます。'};
  const LBL={meas:['質量','体積','密度','見分けた結果'],cmp:['くらべ方','そろえた量','注目している物質','鉛 ÷ アルミニウム'],float:['固体の密度','液体の密度','結果','調べた組み合わせ'],graph:['体積（たて線）','そのときの質量','問題','答え']};
  function setOpts(id,label,opts,val){ const e=$(id), lb=document.querySelector('label[for="'+id+'"]'); if(lb) lb.textContent=label; e.innerHTML=''; opts.forEach(o=>{ const op=document.createElement('option'); op.value=o[0]; op.textContent=o[1]; e.appendChild(op); }); e.value=val; }
  function setSl(label,mn,mx,st,val,fmt,dis){ const e=$('v'), lb=document.querySelector('label[for="v"]'); if(lb) lb.textContent=label; busy=true; e.min=mn; e.max=mx; e.step=st; e.value=val; e.dataset.fmt=fmt; e.disabled=!!dis; e.parentNode.style.opacity=dis?'.45':''; e.dispatchEvent(new Event('input')); busy=false; }
  function syncSl(){ const sc=s.scene; if(sc==='meas'){ const c=cz(); setSl('赤い線の位置（'+(s.step>=3?'沈めたあと':'水だけ')+'）',c-5,c+5,0.1,s[rk()].toFixed(1),'{v} cm³'); }
    else if(sc==='cmp'){ if(s.mode==='vol') setSl('そろえる体積',1,30,0.5,s.vol,'{v} cm³'); else setSl('そろえる質量',10,300,5,s.mass,'{v} g'); }
    else if(sc==='float') setSl('（この場面では使いません）',0,1,1,0,'なし',true);
    else setSl('体積（グラフのたて線）',0,50,0.5,s.gv,'{v} cm³'); }
  function syncB(){ if(s.scene!=='meas') return; if(s.step>=4) setOpts('b','密度がいちばん近い物質は？',[['','（ここか、表からえらぶ）']].concat(TB.map(k=>[k,MT[k].nm+'（'+MT[k].ds+' g/cm³）'])),s.ans||''); else setOpts('b','目の位置',[['side','真横から（正しい読み方）'],['up','ななめ上から'],['down','ななめ下から']],s.eye); }
  function setScene(c){ if(!SCN[c]) return; s.scene=c; $('scene').value=c; drag=false;
    if(c==='meas'){ setOpts('a','試料','ABCDE'.split('').map((L,i)=>[String(i),'試料'+L+'（正体のわからない金属）']),String(s.si)); syncB(); }
    else if(c==='cmp'){ setOpts('a','くらべ方',[['vol','同じ体積で、質量をくらべる'],['mass','同じ質量で、体積をくらべる']],s.mode); setOpts('b','注目する物質',CM.map(k=>[k,MT[k].nm+'（'+MT[k].ds+' g/cm³）']),s.pick); }
    else if(c==='float'){ setOpts('a','ビーカーの液体',LIQ.map(k=>[k,MT[k].nm+'（'+MT[k].ds+' g/cm³）']),s.liq); setOpts('b','入れる固体',SOL.map(k=>[k,MT[k].nm+'（'+MT[k].ds+' g/cm³）']),s.sol); }
    else { setOpts('a','計算問題',QZ.map((q,i)=>[String(i),'問'+(i+1)+'：'+q.t]),String(s.q)); setOpts('b','グラフの線',[['m','金属5種類と水'],['l','水・エタノール・食塩水と氷']],s.gset); }
    syncSl(); syncUI(); }
  function syncUI(){ const sc=s.scene; ['s1','s2','s3','s4'].forEach((id,i)=>{ const k=$(id)&&$(id).previousElementSibling; if(k&&k.textContent!==LBL[sc][i]) k.textContent=LBL[sc][i]; });
    $('dice').style.display=sc==='meas'?'':'none'; if(LEGE&&LEGE.textContent!==LEG[sc]) LEGE.textContent=LEG[sc];
    if(sc==='meas'){ const o=cur(), M=meas(), ok=M.v2k&&M.vol>0;
      $('go').textContent=['▶ 電子てんびんにのせる','▶ メスシリンダーの水を読む','▶ 記録して、試料を沈める','▶ 記録して、密度を計算する','▶ 次の試料へ'][s.step]; $('alt').textContent='👁 お手本の読み方';
      setStat('s1',M.mk?o.m.toFixed(1)+' g':'これから'); setStat('s2',M.v2k?M.vol.toFixed(1)+' cm³':(s.step>=2?'水 '+s.r1.toFixed(1)+' cm³':'これから'));
      setStat('s3',ok?M.rho.toFixed(2)+' g/cm³':'これから'); setStat('s4',s.ans?(s.ok?MT[o.mat].nm+' ○':MT[s.ans].nm+' ×'):(s.step>=4?'表からえらぶ':'これから'));
      setShare(ok?'【密度】試料'+o.L+'：質量 '+o.m.toFixed(1)+' g ÷ 体積 '+M.vol.toFixed(1)+' cm³ ＝ '+M.rho.toFixed(2)+' g/cm³'+(s.ok?' → 密度の表から'+MT[o.mat].nm+'（'+MT[o.mat].ds+' g/cm³）と見分けられた':'。密度の表とくらべて、金属を見分ける')+'｜シミュラボ'
        :'【密度】電子てんびんで質量、メスシリンダーで体積をはかり、密度＝質量÷体積で正体のわからない金属を見分ける｜シミュラボ'); }
    else if(sc==='cmp'){ const vol=s.mode==='vol', P=MT[s.pick];
      $('go').textContent=vol?'⇄ 同じ質量でくらべる':'⇄ 同じ体積でくらべる'; $('alt').textContent='▶ 次の物質に注目';
      setStat('s1',vol?'同じ体積':'同じ質量'); setStat('s2',vol?s.vol.toFixed(1)+' cm³':s.mass.toFixed(0)+' g'); setStat('s3',P.nm+' '+(vol?(P.d*s.vol).toFixed(1)+' g':(s.mass/P.d).toFixed(1)+' cm³')); setStat('s4',(MT.pb.d/MT.al.d).toFixed(1)+' 倍');
      setShare(vol?'【密度】同じ体積 '+s.vol.toFixed(1)+' cm³ でくらべると、アルミニウム '+(2.70*s.vol).toFixed(1)+' g・鉄 '+(7.87*s.vol).toFixed(1)+' g・鉛 '+(11.35*s.vol).toFixed(1)+' g。密度が大きい物質ほど質量が大きい｜シミュラボ'
        :'【密度】同じ質量 '+s.mass.toFixed(0)+' g でくらべると、アルミニウム '+(s.mass/2.70).toFixed(1)+' cm³・鉄 '+(s.mass/7.87).toFixed(1)+' cm³・鉛 '+(s.mass/11.35).toFixed(1)+' cm³。密度が大きい物質ほど体積が小さい｜シミュラボ'); }
    else if(sc==='float'){ const so=MT[s.sol], lq=MT[s.liq], fl=floats(), n=Object.keys(s.tried).length;
      $('go').textContent=s.dr===0?'▶ 入れて確かめる':'⏮ 取り出す'; $('alt').textContent='▶ 次の固体へ';
      setStat('s1',so.ds+' g/cm³'); setStat('s2',lq.ds+' g/cm³'); setStat('s3',s.dr===2?(fl?'浮く':'沈む'):(s.dr===1?'入れている':'これから')); setStat('s4',n+' ／ 28');
      setShare('【浮く？沈む？】'+so.nm+'（'+so.ds+' g/cm³）を'+lq.nm+'（'+lq.ds+' g/cm³）に入れると'+(fl?'浮く':'沈む')+'。固体の密度が液体より小さいと浮き、大きいと沈む｜シミュラボ'); }
    else { const g=GS[s.gset], k=s.gset==='m'?'fe':'w', Q=QZ[s.q];
      $('go').textContent=s.show?'✕ 答えをかくす':'▶ 答えを見る'; $('alt').textContent='▶ 次の問題';
      setStat('s1',s.gv.toFixed(1)+' cm³'); setStat('s2',MT[k].nm+' '+(MT[k].d*s.gv).toFixed(1)+' g'); setStat('s3','問'+(s.q+1)+'／'+QZ.length); setStat('s4',s.show?Q.sa:'まだ見ていない');
      setShare('【密度】質量と体積のグラフは原点を通る直線で、傾きが密度。体積 '+s.gv.toFixed(1)+' cm³ のとき、'+g.ks.slice(0,3).map(x=>MT[x].nm+' '+(MT[x].d*s.gv).toFixed(1)+' g').join('・')+'｜シミュラボ'); } }
  function act(){ const sc=s.scene; if(sc==='meas') next(); else if(sc==='cmp') setMode(s.mode==='vol'?'mass':'vol'); else if(sc==='float'){ if(s.dr===0) drop(); else { s.dr=0; s.ft=0; } } else s.show=!s.show; syncUI(); }
  function alt(){ const sc=s.scene; if(sc==='meas') model(); else if(sc==='cmp'){ s.pick=CM[(CM.indexOf(s.pick)+1)%CM.length]; $('b').value=s.pick; } else if(sc==='float') setSol(SOL[(SOL.indexOf(s.sol)+1)%SOL.length]); else setQ((s.q+1)%QZ.length); syncUI(); }
  function resetAll(){ const sc=s.scene; if(sc==='meas') setSample(s.si); else if(sc==='cmp'){ s.vol=10; s.mass=100; s.pick='fe'; $('b').value='fe'; syncSl(); } else if(sc==='float'){ s.tried={}; s.dr=0; s.ft=0; s.guess=null; } else { setQ(0); s.gv=20; syncSl(); } syncUI(); }
  function adv(sec){ let r=sec; while(r>1e-9){ const d=Math.min(0.04,r); step(d); r-=d; } }
  function loop(ts){ const dt=Math.min(0.05,(ts-(lastT||ts))/1000); lastT=ts; step(dt); draw(); if(ts-lastStat>250){ lastStat=ts; syncUI(); } requestAnimationFrame(loop); }
  $('go').addEventListener('click',act);
  $('alt').addEventListener('click',alt);
  $('dice').addEventListener('click',()=>{ roll(Math.floor(Math.random()*4294967295)+1); setSample(0); syncUI(); });
  $('reset').addEventListener('click',resetAll);
  $('scene').addEventListener('change',e=>setScene(e.target.value));
  $('a').addEventListener('change',e=>{ const v=e.target.value, sc=s.scene; if(sc==='meas') setSample(+v); else if(sc==='cmp') setMode(v); else if(sc==='float') setLiq(v); else setQ(+v); syncUI(); });
  $('b').addEventListener('change',e=>{ const v=e.target.value, sc=s.scene; if(sc==='meas'){ if(s.step>=4){ if(v) answer(v); } else if(v in PV){ s.eye=v; s.model=false; } } else if(sc==='cmp'){ if(MT[v]) s.pick=v; } else if(sc==='float') setSol(v); else if(GS[v]) s.gset=v; syncUI(); });
  $('v').addEventListener('input',e=>{ if(busy) return; const v=+e.target.value, sc=s.scene; if(sc==='meas'){ s[rk()]=v; s.model=false; } else if(sc==='cmp'){ if(s.mode==='vol') s.vol=v; else s.mass=v; } else if(sc==='graph') s.gv=v; syncUI(); });
  const PT=e=>{ const p=cpos(cv,e); return [p[0]/dpr,p[1]/dpr]; };
  const gvAt=x=>clamp(Math.round((x-GX0)/(GX1-GX0)*100)/2,0,50);
  cv.addEventListener('pointerdown',e=>{ const q=PT(e), x=q[0], y=q[1], sc=s.scene;
    if(sc==='meas'){
      if(y<42){ const i=Math.floor((x-8)/158), tg=i+1; if(i>=0&&i<4&&tg<=s.step+1&&tg!==s.step) setStep(tg,tg===s.step+1); }
      else if(inR(x,y,UP)) bump(0.1); else if(inR(x,y,DN)) bump(-0.1);
      else if(x>=ZX0-20&&x<=632&&y>=ZY0-6&&y<=ZY1+6){ drag=true; try{ cv.setPointerCapture(e.pointerId); }catch(err){} readAt(y); }
      else if(x>=344&&y>=414&&y<414+TB.length*28){ if(s.step>=4) answer(TB[Math.floor((y-414)/28)]); }
      else if(x<336&&y>44&&y<372&&s.step<2) next(); }
    else if(sc==='cmp'){ if(y<46) setMode(x<320?'vol':'mass'); else if(y<500){ const i=clamp(Math.floor((x-8)/104),0,5); s.pick=CM[i]; $('b').value=s.pick; } }
    else if(sc==='float'){
      if(y>=12&&y<=60&&x>=92&&x<=200){ if(s.dr===0) s.guess='f'; } else if(y>=12&&y<=60&&x>=202&&x<=310){ if(s.dr===0) s.guess='s'; }
      else if(y>=MRY&&x>=MX0+MLW&&x<632&&y<MRY+4*MRH){ const j=clamp(Math.floor((x-MX0-MLW)/MCW),0,6), i=clamp(Math.floor((y-MRY)/MRH),0,3); setLiq(LIQ[i]); setSol(SOL[j]); }
      else if(x<330&&y>64&&y<400){ if(s.dr===0) drop(); else if(s.dr===2){ s.dr=0; s.ft=0; } } }
    else { if(x>=GX0-14&&x<=GX1+14&&y>=GY0&&y<=GY1+20){ drag=true; try{ cv.setPointerCapture(e.pointerId); }catch(err){} s.gv=gvAt(x); syncSl(); } }
    syncUI(); draw(); });
  cv.addEventListener('pointermove',e=>{ if(!drag) return; const q=PT(e); if(s.scene==='meas') readAt(q[1]); else if(s.scene==='graph'){ s.gv=gvAt(q[0]); syncSl(); } syncUI(); draw(); });
  const endDrag=()=>{ drag=false; };
  cv.addEventListener('pointerup',endDrag); cv.addEventListener('pointercancel',endDrag);
  roll(Math.floor(Math.random()*4294967295)+1); setSample(0);
  setScene({'#hakaru':'meas','#kuraberu':'cmp','#uku':'float','#graph':'graph'}[location.hash]||'meas'); draw(); requestAnimationFrame(loop);
  window.__t={ s:s, PAR:PAR, MT:MT,
    get samples(){ return SM; }, get m(){ return meas(); }, get f(){ return fState(); },
    step:function(sec){ adv(Math.max(0,+sec||0)); draw(); syncUI(); },
    set:function(o){ o=o||{};
      if('seed' in o){ roll(+o.seed||1); setSample(0); }
      if('scene' in o&&SCN[o.scene]) s.scene=o.scene;
      if('sample' in o){ const i=typeof o.sample==='string'&&isNaN(+o.sample)?'ABCDE'.indexOf(o.sample.toUpperCase()):+o.sample; if(i>=0&&i<5) setSample(i); }
      if('step' in o){ s.from=null; s.pa=1; setStep(+o.step,false); }
      if('eye' in o&&(o.eye in PV)) s.eye=o.eye;
      if('r1' in o&&isFinite(+o.r1)) s.r1=Math.round(+o.r1*10)/10;
      if('r2' in o&&isFinite(+o.r2)) s.r2=Math.round(+o.r2*10)/10;
      if('read' in o&&isFinite(+o.read)) s[rk()]=Math.round(+o.read*10)/10;
      if(o.model){ const st=s.step, r=v=>Math.round(v*10)/10, c=cur(); s.eye='side'; s.r1=r(c.V1); if(st>=3) s.r2=r(c.V1+c.V); s.model=true; }
      if('ans' in o){ if(o.ans==='ok') answer(cur().mat); else if(o.ans) answer(o.ans); else { s.ans=null; s.ok=false; } }
      if('mode' in o) setMode(o.mode);
      if('amt' in o&&isFinite(+o.amt)){ if(s.mode==='vol') s.vol=clamp(+o.amt,1,30); else s.mass=clamp(+o.amt,10,300); }
      if('pick' in o&&CM.indexOf(o.pick)>=0) s.pick=o.pick;
      if('liq' in o) setLiq(o.liq);
      if('sol' in o) setSol(o.sol);
      if('guess' in o) s.guess=o.guess==='f'||o.guess==='float'?'f':o.guess==='s'||o.guess==='sink'?'s':null;
      if('drop' in o){ if(o.drop==='done'){ s.dr=1; s.ft=fDur(); finish(); } else if(o.drop){ s.dr=0; drop(); } else { s.dr=0; s.ft=0; } }
      if('tried' in o){ if(o.tried==='all'){ SOL.forEach(k=>LIQ.forEach(l=>{ s.tried[k+'_'+l]=MT[k].d<MT[l].d?'f':'s'; })); } else if(!o.tried) s.tried={}; }
      if('q' in o) setQ(+o.q);
      if('show' in o) s.show=!!o.show;
      if('gset' in o&&GS[o.gset]) s.gset=o.gset;
      if('vol' in o&&isFinite(+o.vol)) s.gv=clamp(+o.vol,0,50);
      s.level=curLevel(); setScene(s.scene); draw(); } };
'''

_EX = dict(m=53.9, v1=47.3, v2=67.2)   # 計算例（アルミニウム 19.96 cm³ を想定：2.70×19.96＝53.9 g）
_EXV = round(_EX["v2"] - _EX["v1"], 1)

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>物質 1 cm³ あたりの質量を<b>密度</b>といいます。密度は物質の種類によって決まっているので、<b>質量と体積をはかって密度を求めれば、見た目では区別できない物質を見分けられます</b>。このシミュレーションでは、正体のわからない金属の質量を電子てんびんではかり、メスシリンダーの水に沈めて体積をはかり、密度＝質量÷体積を計算して、密度の表から物質を見分けます。同じ体積・同じ質量でのくらべ、液体に入れたときに浮くか沈むか、質量と体積のグラフと計算問題も確かめられます。</p>
<p>単元：中学校 第1分野（2）身の回りの物質 ア（ア）物質のすがた「身の回りの物質とその性質」（中学1年）。学習指導要領解説の「物質の体積や質量に着目し，物質の密度を測定する実験を行い，求めた密度から物質を区別できることに気付かせる」に対応しています。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：「② 同じ体積・同じ質量でくらべる」で、同じ大きさの立方体でも物質によって質量がちがうことを見せ、小学校3年の「物と重さ」の学習とつなげます。「1 cm³ あたりの質量でくらべればよい」という考えを引き出します。</li>
<li><b>展開</b>：実験の前に「① はかって見分ける」で、電子てんびんとメスシリンダーの使い方、とくに<b>目盛りの読み方</b>（液面のへこんだ下の面を、真横から、最小目盛りの10分の1まで読む）を練習します。「目の位置」を「ななめ上から」「ななめ下から」に変えると、読みがずれて密度の値が変わることを確かめられます。実験の後は、班の測定値を「④ グラフ」の直線とくらべます。</li>
<li><b>まとめ</b>：「③ 液体に入れる」で、浮くか沈むかを密度の大小で予想させてから確かめます。氷が水に浮いてエタノールに沈むこと、鉄が水銀に浮くことを、密度の数値で説明させます。最後に「④ グラフと計算問題」で、密度・質量・体積の計算を練習します。</li>
</ul>
<p>生徒への問いの例</p>
<ol>
<li>同じ色にぬった金属のかたまりが5つあります。どの金属かを調べるには、何と何をはかればよいですか。</li>
<li>メスシリンダーの目盛りを、ななめ上から読むと、体積は実際より大きく読めますか、小さく読めますか。求めた密度はどうなりますか。</li>
<li>氷は水に浮きますが、エタノールには沈みます。「密度」という言葉を使って、理由を説明しましょう。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>密度とは</h3>
''' + N("密度〔g/cm³〕＝ 物質の質量〔g〕÷ 物質の体積〔cm³〕<br>質量〔g〕＝ 密度 × 体積　　体積〔cm³〕＝ 質量 ÷ 密度") + '''
<p>密度の単位は g/cm³（グラム毎立方センチメートル）です。物体の大きさや形が変わっても、物質の種類が同じなら密度は同じです。そのため、密度は物質を区別する手がかりになります。密度は温度によって少し変わるので、表には温度をそえて示します。</p>
''' + DENS_TABLE + N(
    "金属と水銀の値は、教科書の表で使われている値です（もとは『理科年表』の値。アルミニウム 2.699、鉄 7.874 は小数第2位までに四捨五入）。水は 4℃で最も密度が大きく、0.99997 g/cm³（約 1.00 g/cm³）です。20℃では 0.998 g/cm³ になります。エタノールは 20℃で 0.789 g/cm³（教科書では 0.79）、氷は 0℃で 0.917 g/cm³（教科書では 0.92）です。食塩水は、濃さによって密度が変わります。ここでは質量パーセント濃度20%（水 80 g に食塩 20 g）の値を使っています。") + '''
<h3>質量のはかり方（電子てんびん）</h3>
<ol>
<li>電子てんびんを、水平で安定した台の上に置きます。</li>
<li>何ものせていないときの表示を 0.0 g（または 0.00 g）にします。薬包紙や容器を使うときは、それをのせてから表示を 0 にします。</li>
<li>はかりたいものを静かにのせて、表示が止まってから数値を読みます。</li>
</ol>
<h3>体積のはかり方（メスシリンダー）</h3>
<ol>
<li>メスシリンダーを水平な台の上に置き、水を入れて、<b>目盛りを読みます</b>（はじめの体積）。</li>
<li>物体を糸でつるして、水の中に静かに沈めます。物体が全部水の中に入るようにします。</li>
<li>もう一度目盛りを読みます。<b>ふえた分が物体の体積</b>です。</li>
</ol>
''' + P("メスシリンダーの目盛りは、①<b>液面のへこんだ下の面</b>を、②目の高さを液面と同じにして<b>真横から</b>、③<b>最小目盛りの10分の1まで目分量で</b>読みます。100 cm³ 用のメスシリンダー（最小目盛り 1 cm³）なら、0.1 cm³ の位まで読みます。") + '''
<p>水は、ガラスの壁に近いところが少しせり上がるので、液面は中央がへこんだ形になります。へりの高いところではなく、中央の低いところの目盛りを読みます。ななめ上から見ると実際より大きく、ななめ下から見ると実際より小さく読んでしまいます。このシミュレーションでは、内径 27 mm のメスシリンダーを、水平から10°かたむいた向きから見た場合として、読みが約 ''' + ("%.1f" % PAR) + ''' cm³ ずれるようにしています。</p>
<h3>密度の計算の例</h3>
<p>ある金属のかたまりの質量が ''' + ("%.1f" % _EX["m"]) + ''' g、水だけのときの目盛りが ''' + ("%.1f" % _EX["v1"]) + ''' cm³、沈めたあとの目盛りが ''' + ("%.1f" % _EX["v2"]) + ''' cm³ だったとします。</p>
<ul>
<li>体積 ＝ ''' + ("%.1f" % _EX["v2"]) + ''' － ''' + ("%.1f" % _EX["v1"]) + ''' ＝ ''' + ("%.1f" % _EXV) + ''' cm³</li>
<li>密度 ＝ ''' + ("%.1f" % _EX["m"]) + ''' g ÷ ''' + ("%.1f" % _EXV) + ''' cm³ ＝ ''' + ("%.2f" % (_EX["m"] / _EXV)) + ''' g/cm³</li>
<li>密度の表でいちばん近いのは、アルミニウム（2.70 g/cm³）です。</li>
</ul>
<p>測定した値は、目盛りの読み取りのわずかな差で変わるので、表の値とぴったり同じにならないのがふつうです。いちばん近い値の物質をさがします。体積が小さいかたまりほど、0.1 cm³ の読みの差が密度に大きくひびきます。</p>
<h3>同じ体積・同じ質量でくらべる</h3>
''' + CMP_TABLE + '''
<p>同じ体積でくらべると、密度が大きい物質ほど質量が大きくなります。鉛の質量は、同じ体積のアルミニウムの約4.2倍（11.35÷2.70）です。同じ質量でくらべると、密度が大きい物質ほど体積が小さくなります。</p>
<h3>液体に入れると、浮くか沈むか</h3>
<p>固体を液体に入れたとき、<b>固体の密度が液体の密度より小さければ浮き、大きければ沈みます</b>。</p>
''' + FLOAT_TABLE + '''
<p>（　）は、浮いたときに液面より下にある部分の体積の割合（固体の密度÷液体の密度）です。氷（0.917 g/cm³）は、水（0.998 g/cm³）より密度が小さいので浮き、エタノール（0.789 g/cm³）より密度が大きいので沈みます。鉄（7.87 g/cm³）は水には沈みますが、水銀（13.55 g/cm³）より密度が小さいので水銀には浮きます。金（19.32 g/cm³）は水銀より密度が大きいので、水銀にも沈みます。浮力のしくみは、中学3年の「水中の物体に働く力」で学習します（<a href="../suiatsu-fuyuu/">水圧と浮力のシミュレーター</a>）。</p>
<h3>質量と体積のグラフ</h3>
<p>横軸に体積、縦軸に質量をとって、同じ物質でできた大きさのちがうかたまりの測定値を点で表すと、点は<b>原点を通る直線</b>の上に並びます（質量は体積に比例します）。この直線の<b>傾き（質量÷体積）が密度</b>です。密度が大きい物質ほど、直線の傾きが大きくなります。グラフの上に測定した点をとれば、どの物質の直線に近いかで物質を見分けられます。</p>
''' + P("密度＝質量÷体積（g/cm³）。密度は<b>物質の種類によって決まっている</b>ので、物質を見分ける手がかりになります。液体より<b>密度が小さい固体は浮き、大きい固体は沈みます</b>。") + N(
    "<b>このシミュレーションで単純化していること</b>：①試料は、空洞のない純粋な金属の円柱（直径 20 mm）とし、同じ色にぬってあるものとしています。試料の体積（9〜18 cm³）と、はじめの水の体積（44〜54 cm³）は、毎回ちがう値になります。②電子てんびんは 0.1 g の位まで表示し、±0.03 g までのばらつきを入れています。メスシリンダーの液面は 0.01 cm³ きざみの位置にあり、読み取りは 0.1 cm³ きざみなので、読み取りの誤差が残ります。③液面のへこみ（中央とへりの高さの差）は、見やすいように目盛り 0.8 cm³ 分の高さにかいています。ななめから見たときのずれ（約 "
    + ("%.1f" % PAR) + " cm³）は、内径 27 mm・角度10°を仮定して計算した目安で、実際のメスシリンダーの太さや見る角度によって変わります。水やガラスで光が曲がることは考えていません。④糸の体積、試料についた泡、温度による密度の変化は考えていません。") + N(
    "<b>「浮く・沈む」で単純化していること</b>：密度の大小だけで判定し、動く速さは目安です。氷は0℃、液体は20℃の密度でくらべています（実際には、氷はとけながら浮き沈みします）。ポリスチレンの密度は 1.05〜1.07 g/cm³ と幅があるので、まん中の 1.06 g/cm³ で計算しています（発泡ポリスチレンは空気をふくむので水に浮きます。プラスチックの性質は中学3年で学習します）。<b>水銀は有毒なので、学校では実験しません</b>。また、金・鉛・亜鉛・銅などの金属は水銀と混ざって合金（アマルガム）をつくるため、実際には長く入れておくことはできません。ここでは密度の大小だけを表しています。") + '''

<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」第1分野（2）身の回りの物質 ア（ア）物質のすがた ㋐身の回りの物質とその性質（''' + A(MEXT_CHU, "中学校学習指導要領解説") + '''）</li>
<li>国立天文台 編『理科年表』（丸善出版）「単体の密度」：アルミニウム 2.699（20℃）、鉄 7.874（20℃）、亜鉛 7.13（25℃）、銀 10.5（20℃）、鉛 11.35（20℃）、金 19.32（20℃）、水銀 13.55（20℃）。日本原子力研究開発機構の ''' + A(ATOMICA, "原子力百科事典 ATOMICA「物質の性質」の表2 密度") + '''（理科年表 2010年版と化学便覧からの引用）で確かめました。銅は、教科書・教育委員会の教材で使われている 8.96 g/cm³ を使っています。</li>
<li>神奈川県の中学校理科 学習教材「物質のすがた」（''' + A(KANAGAWA, "密度の表と問題") + '''）：金 19.32、銀 10.50、銅 8.96、鉄 7.87、アルミニウム 2.70、水銀 13.55、氷（0℃）0.92、水（4℃）1.00、ポリスチレン 1.06。</li>
<li>大阪府の中学校理科 確認プリント「物質のすがた」（''' + A(OSAKA, "密度の表と問題") + '''）：アルミニウム 2.70、亜鉛 7.13、鉄 7.87、銅 8.96、ポリスチレン 1.05〜1.07。</li>
<li>CRC Handbook of Chemistry and Physics「Concentrative Properties of Aqueous Solutions」：塩化ナトリウム水溶液（質量パーセント濃度20%、20℃）の密度 1.1478 g/cm³。水（20℃）0.9982 g/cm³、エタノール（20℃）0.7893 g/cm³、氷（0℃）0.9167 g/cm³（本ページでは 0.998、0.789、0.917 に丸めています）。</li>
<li>中学校理科の教科書（第1学年「身のまわりの物質」：密度、メスシリンダー・電子てんびんの使い方）</li>
</ul>
'''

sim(slug="mitsudo", cat="rika", emoji="🔩", score=80,
    title="密度シミュレーター（質量と体積をはかって物質を見分ける・浮く沈む・グラフ）",
    title_tag="密度のシミュレーター｜密度の求め方・メスシリンダーの目盛りの読み方・金属の見分け方、浮く沈む、質量と体積のグラフ（中1理科）",
    meta_desc="電子てんびんで質量、メスシリンダーで体積をはかり、密度＝質量÷体積から正体のわからない金属（アルミニウム・鉄・銅・亜鉛・鉛）を見分ける無料シミュレーター。液面の目盛りの読み方の練習、同じ体積・同じ質量でのくらべ、液体に浮く・沈むの予想、質量と体積のグラフと計算問題つき。中1理科。",
    og_title="密度シミュレーター（質量と体積をはかって物質を見分ける）",
    og_desc="電子てんびんとメスシリンダーで質量と体積をはかり、密度から金属を見分ける。目盛りの読み方、同じ体積・同じ質量でのくらべ、浮く・沈む、質量と体積のグラフと計算問題を一つのページで。",
    card_desc="質量と体積をはかって密度を求め、正体のわからない金属を見分ける。目盛りの読み方、浮く・沈む、グラフと計算問題つき。",
    lead="正体のわからない金属の質量を電子てんびんではかり、メスシリンダーの水に沈めて体積をはかります。液面の目盛りを自分で読み取り、密度＝質量÷体積を計算して、密度の表から物質を見分けます。同じ体積・同じ質量でのくらべ、液体に入れたときに浮くか沈むかの予想、質量と体積のグラフと計算問題にも切りかえられます。",
    model="中1 物質のすがた（密度・物質の区別）",
    level="中学1年",
    unit="中学校 第1分野（2）身の回りの物質 ア（ア）物質のすがた ㋐身の回りの物質とその性質",
    canvas=canvas(640, 640, light=True),
    controls=select("scene", "場面", [("meas", "① はかって見分ける（質量・体積・密度）"), ("cmp", "② 同じ体積・同じ質量でくらべる"), ("float", "③ 液体に入れる（浮く・沈む）"), ("graph", "④ 質量と体積のグラフ・計算問題")])
           + select("a", "試料", [(str(i), "試料%s（正体のわからない金属）" % L) for i, L in enumerate("ABCDE")])
           + select("b", "目の位置", [("side", "真横から（正しい読み方）"), ("up", "ななめ上から"), ("down", "ななめ下から")])
           + slider("v", "赤い線の位置（水だけ）", 40, 60, 50, 0.1, "{v} cm³"),
    buttons=btn("go", "▶ 電子てんびんにのせる", True) + btn("alt", "👁 お手本の読み方") + btn("dice", "🎲 試料を入れかえる") + btn("reset", "⏮ はじめから"),
    stats=stats([("s1", "質量", False), ("s2", "体積", False), ("s3", "密度", True), ("s4", "見分けた結果", False)]),
    legend="①は、左上＝電子てんびんとメスシリンダー、右上＝液面の拡大図（赤い線をドラッグするか ▲▼ で、液面のへこんだ下の面に合わせます）、下＝記録と密度の表。試料は同じ色にぬってあるので、見た目では区別できません。密度の値は、金属と水銀が20℃（亜鉛は25℃）、氷が0℃、水・エタノール・食塩水が20℃のものです。液面のへこみや立方体の大きさは、見やすいようにかいた目安です。",
    article=ARTICLE,
    faqs=[("密度とは何ですか？どうやって求めますか？", "物質 1 cm³ あたりの質量のことで、単位は g/cm³ です。密度＝質量÷体積で求めます。たとえば質量 53.9 g、体積 19.9 cm³ のかたまりの密度は、53.9÷19.9＝約 2.71 g/cm³ です。"),
          ("密度で物質を見分けられるのはなぜですか？", "密度は物質の種類によって決まっていて、かたまりの大きさや形が変わっても同じだからです。質量と体積をはかって密度を求め、密度の表の値とくらべると、アルミニウム（2.70）・鉄（7.87）・銅（8.96）などを見分けられます。"),
          ("メスシリンダーの目盛りは、どう読みますか？", "水平な台に置き、目の高さを液面と同じにして真横から、液面のへこんだ下の面の目盛りを読みます。最小目盛りの10分の1まで目分量で読むので、最小目盛りが 1 cm³ のメスシリンダーなら、50.3 cm³ のように 0.1 cm³ の位まで読みます。"),
          ("形が複雑な物体の体積は、どうやってはかりますか？", "水を入れたメスシリンダーに物体を沈めて、ふえた分の体積を読みます。はじめの目盛りが 47.3 cm³、沈めたあとが 67.2 cm³ なら、物体の体積は 67.2－47.3＝19.9 cm³ です。水に浮くものや水に溶けるものは、この方法でははかれません。"),
          ("氷が水に浮き、エタノールに沈むのはなぜですか？", "氷の密度（0℃で約 0.92 g/cm³）は、水の密度（約 1.00 g/cm³）より小さいので水に浮きます。エタノールの密度（約 0.79 g/cm³）は氷より小さいので、氷はエタノールには沈みます。固体の密度が液体の密度より小さければ浮き、大きければ沈みます。"),
          ("鉄が水銀に浮くのは本当ですか？", "本当です。鉄の密度は 7.87 g/cm³、水銀の密度は 13.55 g/cm³ で、鉄のほうが小さいからです。金（19.32 g/cm³）のように水銀より密度が大きい金属は、水銀にも沈みます。水銀は有毒なので、学校では実験せず、映像や写真で確かめます。")],
    rel=[("suiatsu-fuyuu", "🌊", "水圧と浮力のシミュレーター"), ("mono-omosa", "🧱", "物と重さのシミュレーター"), ("joutai-henka", "🧊", "状態変化と粒子のシミュレーター"),
         ("kitai-atsumekata", "💨", "気体の集め方シミュレーター"), ("youkaido", "🧂", "物の溶け方と溶解度シミュレーター")],
    js=JS)

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print("視差のずれ PAR = %.3f cm³" % PAR)
    for k in CM: print("%-8s 10cm³→%.1f g  100g→%.1f cm³" % (D[k][0], D[k][1] * 10, 100 / D[k][1]))
    for l in LIQ: print(D[l][0], [("浮%d%%" % round(D[k][1] / D[l][1] * 100)) if D[k][1] < D[l][1] else "沈" for k in SOL])
    print("計算例 %.1f÷%.1f=%.3f" % (_EX["m"], _EXV, _EX["m"] / _EXV))
    for q in [(94.4, 12.0), (85.6, 12.0), (227, 20.0)]: print("問 %.1f÷%.1f=%.4f" % (q[0], q[1], q[0] / q[1]))
    print("8.96×15.0=%.2f  67.5÷2.70=%.2f  0.789×50=%.3f  0.998×50=%.2f" % (8.96 * 15, 67.5 / 2.7, 0.789 * 50, 0.998 * 50))
