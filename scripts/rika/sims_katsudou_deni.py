# -*- coding: utf-8 -*-
"""理科の授業向けシミュ（高校 生物：ニューロンの興奮）
   katsudou-deni … 生物（4）生物の環境応答 ア（ｱ）動物の反応と行動 ㋐刺激の受容と反応
                   （静止電位・活動電位・全か無かの法則・不応期・興奮の伝導（跳躍伝導）・シナプスでの伝達）
   膜電位は ホジキン・ハクスリーの式（Hodgkin & Huxley 1952・ヤリイカの巨大軸索・6.3℃）を、静止電位が −70 mV になるよう
   電位の基準を 5 mV ずらして計算している（①②と④の活動電位の形）。③の伝導と④のシナプス後電位は模式。"""
from common import canvas, slider, select, btn, stats, T, N, P

SIMS = []

MEXT_KOU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1407074.htm"
HH_DOI = "https://doi.org/10.1113/jphysiol.1952.sp004764"
WIKI_FIBER = "https://ja.wikipedia.org/wiki/%E7%A5%9E%E7%B5%8C%E7%B7%9A%E7%B6%AD"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)

STAGE = r'''
<style>
.kd-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.kd-tabs button{flex:1 1 130px;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 8px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink-2);cursor:pointer;}
.kd-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
</style>
<div class="kd-tabs" role="tablist">
  <button type="button" data-m="1" class="on">① 膜とイオン</button>
  <button type="button" data-m="2">② 刺激の強さ</button>
  <button type="button" data-m="3">③ 伝導</button>
  <button type="button" data-m="4">④ 伝達（シナプス）</button>
</div>
<canvas id="cv" class="lab light" width="640" height="520" aria-label="ニューロンの細胞膜の拡大図と、膜電位の時間変化のグラフ。刺激すると、ナトリウムチャネルとカリウムチャネルが開閉し、活動電位が描かれます"></canvas>
'''

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); let W=cv.width,H=cv.height; const ctx=cv.getContext('2d');
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
  const mq=window.matchMedia?window.matchMedia('(max-width:540px)'):{matches:false};
  let nar=false, forceNar=null, clk=0;
  function sizeCv(){ nar=forceNar==null?!!mq.matches:forceNar; W=nar?420:640; H=nar?600:520; cv.width=W*dpr; cv.height=H*dpr; ctx.setTransform(dpr,0,0,dpr,0,0); }
  const CNA='#7c3aed', CK='#ea580c', CCA='#16a34a', CCL='#0891b2', CNT='#db2777';
  const PHC=['#475569','#7c3aed','#ea580c','#0891b2'], PHN=['静止電位','脱分極','再分極','過分極'];
  // ---- 文字・図形
  function tx(s,x,y,size,col,align,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.fillStyle=col; ctx.textAlign=align||'left'; ctx.fillText(s,x,y); ctx.textAlign='left'; }
  function tw(s,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(s).width; }
  function rr(x,y,w,h,r){ r=Math.min(r,w/2,h/2); ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function pill(s,x,y,size,col,bg,align){ const w=tw(s,size,true)+12; let x0=align==='left'?x:(align==='right'?x-w:x-w/2); x0=clamp(x0,2,W-w-2); rr(x0,y-size,w,size+7,6); ctx.fillStyle=bg||'rgba(255,255,255,.92)'; ctx.fill(); tx(s,x0+6,y+1,size,col,'left',true); }
  function toks(s){ return s.match(/[A-Za-z0-9+\-−.⁺⁻²]+[、。）」]?|\n|[^\n][、。）」]?/g)||[]; }
  function lines(s,maxW,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; const out=[]; let cur='';
    toks(s).forEach(k=>{ if(k==='\n'){ out.push(cur); cur=''; return; } if(cur&&ctx.measureText(cur+k).width>maxW){ out.push(cur); cur=k===' '?'':k; } else cur+=k; });
    if(cur) out.push(cur); return out; }
  function para(s,x,y,maxW,size,col,lh,bold){ const L=lines(s,maxW,size,bold); L.forEach((l,i)=>tx(l,x,y+i*lh,size,col,'left',bold)); return L.length; }
  function fmtV(v){ const r=Math.round(v); return (r>0?'+':(r<0?'−':''))+Math.abs(r); }
  function tri(x,y,d,s,col){ ctx.fillStyle=col; ctx.beginPath(); ctx.moveTo(x+d*s,y); ctx.lineTo(x-d*s*0.7,y-s*0.9); ctx.lineTo(x-d*s*0.7,y+s*0.9); ctx.closePath(); ctx.fill(); }
  // ---- グラフ
  function gX(g,t){ return g.x+(t-g.t0)/(g.t1-g.t0)*g.w; }
  function gY(g,v){ return g.fy?g.fy(v):g.y+g.h-(v-g.v0)/(g.v1-g.v0)*g.h; }
  function frame(g,yt,yfmt,xt,xlab){ const xo=g.xo||0; ctx.fillStyle='#fff'; ctx.fillRect(g.x,g.y,g.w,g.h); ctx.lineWidth=1;
    yt.forEach(v=>{ const y=gY(g,v); ctx.strokeStyle=v===0?'#94a3b8':'#e2e8f0'; ctx.beginPath(); ctx.moveTo(g.x,y); ctx.lineTo(g.x+g.w,y); ctx.stroke(); tx(yfmt?yfmt(v):fmtV(v),g.x-5,y+4,10.5,'#475569','right'); });
    if(xt) xt.forEach(t=>{ if(t<g.t0-1e-6||t>g.t1+1e-6) return; const x=gX(g,t); ctx.strokeStyle='#eef2f7'; ctx.beginPath(); ctx.moveTo(x,g.y); ctx.lineTo(x,g.y+g.h); ctx.stroke(); tx(String(t),x,g.y+g.h+13+xo,10.5,'#475569','center'); });
    ctx.strokeStyle='#94a3b8'; ctx.strokeRect(g.x,g.y,g.w,g.h); if(xlab) tx(xlab,g.x+g.w,g.y+g.h+27+xo,10.5,'#64748b','right'); }
  function hline(g,v,col,label,dash,left){ const y=gY(g,v); ctx.strokeStyle=col; ctx.lineWidth=1.2; ctx.setLineDash(dash||[5,4]); ctx.beginPath(); ctx.moveTo(g.x,y); ctx.lineTo(g.x+g.w,y); ctx.stroke(); ctx.setLineDash([]); if(label) tx(label,g.x+g.w-5,left?y+12:y-4,10,col,'right',true); }
  function trace(g,tr,col,lw){ if(!tr||tr.length<2) return; ctx.save(); ctx.beginPath(); ctx.rect(g.x,g.y,g.w,g.h); ctx.clip(); ctx.strokeStyle=col; ctx.lineWidth=lw; ctx.lineJoin='round'; ctx.beginPath(); tr.forEach((p,i)=>{ const x=gX(g,p.t), y=gY(g,p.V); if(i) ctx.lineTo(x,y); else ctx.moveTo(x,y); }); ctx.stroke(); ctx.restore(); }

  // ===== ホジキン・ハクスリーの式（静止電位が −70 mV になるよう、電位の基準を 5 mV ずらしてある）
  function vtr(x,y){ return Math.abs(x/y)<1e-6?y:x/(1-Math.exp(-x/y)); }
  function hhStep(s,I,dt){ const V=s.V, u=V+5;
    const am=0.1*vtr(u+40,10), bm=4*Math.exp(-(u+65)/18), ah=0.07*Math.exp(-(u+65)/20), bh=1/(1+Math.exp(-(u+35)/10)), an=0.01*vtr(u+55,10), bn=0.125*Math.exp(-(u+65)/80);
    let tau=1/(am+bm), inf=am*tau; s.m=inf+(s.m-inf)*Math.exp(-dt/tau);
    tau=1/(ah+bh); inf=ah*tau; s.h=inf+(s.h-inf)*Math.exp(-dt/tau);
    tau=1/(an+bn); inf=an*tau; s.n=inf+(s.n-inf)*Math.exp(-dt/tau);
    s.gNa=s.m*s.m*s.m*s.h; s.gK=s.n*s.n*s.n*s.n; s.INa=120*s.gNa*(V-45); s.IK=36*s.gK*(V+82);
    s.V=V+dt*(I-s.INa-s.IK-0.3*(V+59.387)); }
  const REST=(function(){ const s={V:-70,m:0.053,h:0.596,n:0.3177}; for(let i=0;i<4000;i++) hhStep(s,0,0.01); return s; })();
  function newHH(){ return {V:REST.V,m:REST.m,h:REST.h,n:REST.n,gNa:REST.gNa,gK:REST.gK,INa:REST.INa,IK:REST.IK}; }
  const TH=-63.5;   // 閾値のめやす（このモデルでは 静止電位＋約6.5 mV）
  function mkTpl(disp,pulse){ const s=newHH(), out=[]; s.V+=disp; let t=0; for(let i=0;i<1800;i++){ hhStep(s,(pulse&&t<1)?pulse:0,0.01); t+=0.01; if(i%5===4) out.push(s.V); } return out; }
  const TPL_E=mkTpl(7.5,0), TPL_R=mkTpl(0,10);
  // 刺激の与え方（②）：one＝1ミリ秒の刺激を1回、two＝2回、hold＝80ミリ秒つづける
  function IB(kind,s,gap,t){ if(kind==='hold') return (t>=0&&t<80)?s:0; if(t>=0&&t<1) return s; if(kind==='two'&&t>=gap&&t<gap+1) return s; return 0; }
  function newRun(kind,s,gap){ return {kind:kind,s:s,gap:gap,T:kind==='hold'?100:40,t:-2,hh:newHH(),tr:[],lastS:-9,done:false,spk:[],pk:[],vmax:-99,v2:-99,end1:null,inSpk:false}; }
  function advRun(r,dtm){ let n=Math.max(1,Math.ceil(dtm/0.01)); const dt=dtm/n, hh=r.hh;
    while(n--&&!r.done){ const pv=hh.V; hhStep(hh,IB(r.kind,r.s,r.gap,r.t),dt); r.t+=dt; const V=hh.V;
      if(pv<-20&&V>=-20){ r.spk.push(r.t); r.pk.push(V); r.inSpk=true; }
      if(r.inSpk){ if(V>r.pk[r.pk.length-1]) r.pk[r.pk.length-1]=V; if(V<-60){ r.inSpk=false; if(r.end1==null) r.end1=r.t; } }
      if(V>r.vmax) r.vmax=V;
      if(r.kind==='two'&&r.t>=r.gap&&(r.spk.length===0||r.end1!=null)&&V>r.v2) r.v2=V;
      if(r.t-r.lastS>=(r.kind==='hold'?0.2:0.1)){ r.lastS=r.t; r.tr.push({t:r.t,V:V}); }
      if(r.t>=r.T-2) r.done=true; } }
  function calc(kind,s,gap){ const r=newRun(kind,s,gap||6); advRun(r,r.T); const n=r.spk.length; return {n:n,pk:r.pk.map(v=>Math.round(v*10)/10),vmax:Math.round(r.vmax*10)/10,v2:Math.round(r.v2*10)/10,f:n>=2?Math.round(1000*(n-1)/(r.spk[n-1]-r.spk[0])):0,spk:r.spk.map(v=>Math.round(v*100)/100)}; }

  // ===== 状態
  const S={scene:1,st:10,kind:'one',gap:6,nin:3,syn:'ex',spd:1,paused:false};

  // ===== ① 膜とイオン
  const A={}; S.A=A;
  function layA(){ A.OT=6; A.MT=104; A.MB=148; A.DB=246; A.chY=254; A.capY=282; A.capH=nar?56:40; const gy=A.capY+A.capH+18, gx=nar?40:50;
    A.g={x:gx,y:gy,w:W-gx-12,h:H-gy-34,v0:-95,v1:55}; A.px={pump:W*0.09,leak:W*0.235,na:[W*0.42,W*0.56],k:[W*0.74,W*0.88]}; }
  function mkA(sp,side){ return {sp:sp,side:side,x:rnd(10,W-10),y:side==='o'?rnd(A.OT+8,A.MT-18):rnd(A.MB+18,A.DB-8),a:rnd(0,6.283),st:'free',t:0}; }
  function resetA(){ layA(); A.hh=newHH(); A.t=0; A.lastS=-9; A.hist=[]; A.ph=0; A.sub=0; A.stim=0; A.I=0; A.stimF=0; A.marks=[]; A.pk=null; A.vmax=-99; A.nAP=0; A.qNa=0; A.qK=0; A.kNa=0; A.kK=0; A.leakT=1.4; A.pumpT=0.6; A.pumpPh=0; A.atpF=0;
    A.parts=[]; const add=(sp,side,n)=>{ for(let i=0;i<n;i++) A.parts.push(mkA(sp,side)); }; add('na','o',28); add('na','i',3); add('k','o',3); add('k','i',28); }
  function cntA(sp,side){ let n=0; A.parts.forEach(p=>{ if(p.st==='free'&&p.sp===sp&&p.side===side) n++; }); return n; }
  function crossA(sp,from,x){ const my=from==='o'?A.MT-12:A.MB+12; let best=null, bd=1e9;
    A.parts.forEach(p=>{ if(p.st!=='free'||p.sp!==sp||p.side!==from) return; const d=Math.hypot(p.x-x,p.y-my); if(d<bd){ bd=d; best=p; } });
    if(!best){ if(A.parts.length>110) return; best=mkA(sp,from); best.x=clamp(x+rnd(-30,30),10,W-10); A.parts.push(best); }
    best.st='go'; best.t=0; best.x0=best.x; best.y0=best.y; best.cx=x; best.from=from; }
  function moveA(p,d){ const r=5;
    if(p.st==='free'){ if(Math.random()<2*d) p.a+=randn()*1.5; let nx=p.x+Math.cos(p.a)*34*d, ny=p.y+Math.sin(p.a)*34*d; const y0=p.side==='o'?A.OT+r:A.MB+16, y1=p.side==='o'?A.MT-16:A.DB-r;
      if(nx<r+2){ nx=r+2; p.a=Math.PI-p.a; } else if(nx>W-r-2){ nx=W-r-2; p.a=Math.PI-p.a; } if(ny<y0){ ny=y0; p.a=-p.a; } else if(ny>y1){ ny=y1; p.a=-p.a; } p.x=nx; p.y=ny; }
    else if(p.st==='go'){ p.t+=d/0.26; const f=Math.min(1,p.t), my=p.from==='o'?A.MT-12:A.MB+12; p.x=p.x0+(p.cx-p.x0)*f; p.y=p.y0+(my-p.y0)*f; if(f>=1){ p.st='cross'; p.t=0; } }
    else { p.t+=d/0.3; const f=Math.min(1,p.t), ya=p.from==='o'?A.MT-12:A.MB+12, yb=p.from==='o'?A.MB+12:A.MT-12; p.x=p.cx; p.y=ya+(yb-ya)*f; if(f>=1){ p.st='free'; p.side=p.from==='o'?'i':'o'; p.a=(p.side==='i'?1:-1)*rnd(0.5,2.6); } } }
  function pumpA(d){ A.pumpT-=d; if(A.pumpT>0) return; const nai=cntA('na','i'), ko=cntA('k','o');
    if(A.pumpPh===0){ if(nai>3||ko>3){ A.pumpPh=1; A.pumpT=0.7; A.atpF=0.9; const n=Math.min(3,nai-3); for(let i=0;i<n;i++) crossA('na','i',A.px.pump-7+i*7); } }
    else if(A.pumpPh===1){ A.pumpPh=2; A.pumpT=0.7; const n=Math.min(2,ko-3); for(let i=0;i<n;i++) crossA('k','o',A.px.pump-4+i*8); }
    else { A.pumpPh=0; A.pumpT=0.35; } }
  function phA(pv){ const V=A.hh.V, up=V>pv;
    if(A.ph===0){ if(V>-66&&up){ A.ph=1; A.vmax=V; } }
    else if(A.ph===1){ if(V>A.vmax) A.vmax=V; if(!up){ if(V>-30){ A.ph=2; A.nAP++; A.pk={t:A.t,V:A.vmax}; } else if(V<-66){ A.ph=0; A.sub=4; } } }
    else if(A.ph===2){ if(V<REST.V-0.5) A.ph=3; }
    else if(up&&V>REST.V-1.2) A.ph=0; }
  function stimA(){ A.stim=1; A.I=S.st; A.stimF=0.9; A.sub=0; A.marks.push(A.t); if(A.marks.length>12) A.marks.shift(); }
  function updA(d){ const dtm=d*1.5; let n=Math.max(1,Math.ceil(dtm/0.01)); const dt=dtm/n, hh=A.hh;
    while(n--){ const pv=hh.V; let I=0; if(A.stim>0){ I=A.I; A.stim-=dt; } hhStep(hh,I,dt); A.t+=dt; phA(pv);
      A.qNa+=Math.max(0,-hh.INa-1.3)*dt; A.qK+=Math.max(0,hh.IK-4.5)*dt;
      if(A.t-A.lastS>=0.05){ A.lastS=A.t; A.hist.push({t:A.t,V:hh.V,ph:A.ph}); } }
    while(A.qNa>=270){ A.qNa-=270; crossA('na','o',A.px.na[(A.kNa++)%2]); }
    while(A.qK>=270){ A.qK-=270; crossA('k','i',A.px.k[(A.kK++)%2]); }
    while(A.hist.length>2&&A.hist[1].t<A.t-21) A.hist.shift();
    A.leakT-=d; if(A.leakT<=0){ A.leakT=2.6; crossA('k','i',A.px.leak); }
    pumpA(d); if(A.atpF>0) A.atpF-=d; if(A.sub>0) A.sub-=d; if(A.stimF>0) A.stimF-=d;
    A.parts.forEach(p=>moveA(p,d)); }
  function chanA(x,open,fill,stroke,ball,noGlow){ const g=4+10*open, MT=A.MT, MB=A.MB, h=MB-MT+12;
    if(open>0.15&&!noGlow){ ctx.globalAlpha=0.28*open; ctx.fillStyle=stroke; rr(x-28,MT-14,56,h+16,14); ctx.fill(); ctx.globalAlpha=1; }
    ctx.fillStyle=fill; ctx.strokeStyle=stroke; ctx.lineWidth=1.3; rr(x-g/2-15,MT-6,15,h,6); ctx.fill(); ctx.stroke(); rr(x+g/2,MT-6,15,h,6); ctx.fill(); ctx.stroke();
    if(open<0.15){ ctx.fillStyle=stroke; rr(x-g/2-1.5,MT+9,g+3,7,2); ctx.fill(); }
    if(ball!=null){ const bx=x+19-19*ball, by=MB+16-9*ball; ctx.strokeStyle=stroke; ctx.lineWidth=1.3; ctx.beginPath(); ctx.moveTo(x+g/2+8,MB+5); ctx.lineTo(bx,by); ctx.stroke(); ctx.fillStyle=stroke; ctx.beginPath(); ctx.arc(bx,by,4.6,0,6.3); ctx.fill(); } }
  function ionDot(x,y,sp,r){ r=r||5; if(sp==='k'){ ctx.fillStyle=CK; rr(x-r,y-r,2*r,2*r,2.5); ctx.fill(); } else { ctx.fillStyle=sp==='na'?CNA:(sp==='ca'?CCA:CCL); ctx.beginPath(); ctx.arc(x,y,r,0,6.3); ctx.fill(); }
    ctx.strokeStyle='#fff'; ctx.lineWidth=1.3; ctx.beginPath(); ctx.moveTo(x-r*0.5,y); ctx.lineTo(x+r*0.5,y); if(sp!=='cl'){ ctx.moveTo(x,y-r*0.5); ctx.lineTo(x,y+r*0.5); } ctx.stroke(); }
  function capA(){ if(A.sub>0&&A.ph===0) return ['閾値に届かなかったので、電位依存性ナトリウムチャネルはほとんど開かず、活動電位は起こらない。膜電位は静止電位にもどる。',0];
    return [['静止電位：細胞内は外に対して約 −70 mV。ナトリウムポンプが Na⁺ を外へ、K⁺ を中へ運んで濃度差を保ち、K⁺ が少しずつ外へもれ出ている。',
      '脱分極：電位依存性ナトリウムチャネルが開き、Na⁺ が細胞内へ流れこむ。細胞内の電位が上がり、外に対して＋になる。',
      '再分極：ナトリウムチャネルは閉じ（不活性化）、おくれて開いたカリウムチャネルから K⁺ が細胞外へ流れ出て、電位が下がる。',
      '過分極：カリウムチャネルが閉じるのがおくれるので、いったん静止電位より低くなる。このあと静止電位にもどる。'][A.ph],A.ph]; }
  function drawA(){ const g=A.g, hh=A.hh, V=hh.V, MT=A.MT, MB=A.MB, Px=A.px, fs=nar?10:10.5;
    ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H);
    ctx.fillStyle='#eff6ff'; ctx.fillRect(0,0,W,MT); ctx.fillStyle='#fefce8'; ctx.fillRect(0,MB,W,A.DB-MB+4);
    ctx.fillStyle='#fde68a'; ctx.fillRect(0,MT+3,W,MB-MT-6);
    ctx.fillStyle='#e0483e'; for(let x=5;x<W;x+=10){ ctx.beginPath(); ctx.arc(x,MT+4,4,0,6.3); ctx.fill(); ctx.beginPath(); ctx.arc(x,MB-4,4,0,6.3); ctx.fill(); }
    // 膜の両側の電荷
    const so=V<0?'+':'−', si=V<0?'−':'+', ed=[-24,Px.pump,Px.leak,Px.na[0],Px.na[1],Px.k[0],Px.k[1],W+24];
    ctx.globalAlpha=clamp(Math.abs(V)/35,0.12,1);
    for(let k=0;k+1<ed.length;k++){ const L=ed[k]+29, R=ed[k+1]-29; if(R<L) continue; const n=Math.floor((R-L)/24)+1; for(let i=0;i<n;i++){ const x=n===1?(L+R)/2:L+(R-L)*i/(n-1); tx(so,x,MT-6,13,so==='+'?'#dc2626':'#2563eb','center',true); tx(si,x,MB+16,13,si==='+'?'#dc2626':'#2563eb','center',true); } }
    ctx.globalAlpha=1;
    // タンパク質
    ctx.fillStyle='#fda4af'; ctx.strokeStyle='#be123c'; ctx.lineWidth=1.4; rr(Px.pump-22,MT-8,44,MB-MT+16,10); ctx.fill(); ctx.stroke(); tx('ATP',Px.pump,(MT+MB)/2+4,10,'#9f1239','center',true);
    chanA(Px.leak,0.6,'#fed7aa','#c2410c',null,true);
    const oNa=clamp(hh.gNa/0.2,0,1), inact=clamp((0.42-hh.h)/0.25,0,1), oK=clamp((hh.gK-0.012)/0.22,0,1);
    Px.na.forEach(x=>chanA(x,oNa,'#c4b5fd','#5b21b6',inact)); Px.k.forEach(x=>chanA(x,oK,'#fdba74','#9a3412'));
    A.parts.forEach(p=>ionDot(p.x,p.y,p.sp));
    // ラベル
    pill('ナトリウムポンプ',Px.pump,MT-27,fs,'#9f1239'); pill('電位依存性Na⁺チャネル',(Px.na[0]+Px.na[1])/2,MT-27,fs,'#5b21b6'); pill('電位依存性K⁺チャネル',(Px.k[0]+Px.k[1])/2,MT-27,fs,'#9a3412');
    if(A.atpF>0) pill('ATP → ADP＋リン酸',Px.pump,MT-47,fs,'#be123c','rgba(255,241,242,.96)');
    pill(oNa>0.15?(nar?'開：Na⁺が流れこむ':'開いている（Na⁺が流れこむ）'):(inact>0.5?(nar?'不活性化（開かない）':'不活性化（しばらく開かない）'):'閉じている'),(Px.na[0]+Px.na[1])/2,MB+38,fs,oNa>0.15?'#fff':'#5b21b6',oNa>0.15?'#6d28d9':null);
    pill(oK>0.15?(nar?'開：K⁺が流れ出る':'開いている（K⁺が流れ出る）'):'閉じている',(Px.k[0]+Px.k[1])/2,MB+38,fs,oK>0.15?'#fff':'#9a3412',oK>0.15?'#c2410c':null);
    pill('いつも開いているK⁺チャネル',Px.leak,MB+58,fs,'#9a3412');
    pill('細胞外：Na⁺が多い',6,19,fs+0.5,'#1e3a8a',null,'left'); pill('膜電位 '+fmtV(V)+' mV',W-6,19,fs+1.5,V>0?'#dc2626':'#0f172a',null,'right');
    pill('細胞内：K⁺が多い',6,A.DB-7,fs+0.5,'#713f12',null,'left');
    { const x=W-112, y=A.DB-11; rr(x-8,y-10,116,20,6); ctx.fillStyle='rgba(255,255,255,.92)'; ctx.fill(); ionDot(x+2,y,'na',4.5); tx('Na⁺',x+10,y+4,10.5,CNA,'left',true); ionDot(x+52,y,'k',4.5); tx('K⁺',x+60,y+4,10.5,CK,'left',true); }
    if(A.stimF>0) pill('⚡ 刺激（強さ '+A.I+'）',W/2,A.DB-7,12,'#92400e','#fef3c7');
    // 段階のチップ
    const cwid=(W-16-18)/4; for(let k=0;k<4;k++){ const x=8+k*(cwid+6), on=A.ph===k; rr(x,A.chY,cwid,22,11); ctx.fillStyle=on?PHC[k]:'#fff'; ctx.fill(); ctx.strokeStyle=PHC[k]; ctx.lineWidth=1.5; ctx.stroke(); tx(('①②③④')[k]+' '+PHN[k],x+cwid/2,A.chY+15.5,nar?11:12,on?'#fff':PHC[k],'center',true); }
    const cp=capA(); rr(8,A.capY,W-16,A.capH,8); ctx.fillStyle='#f8fafc'; ctx.fill(); ctx.strokeStyle=PHC[cp[1]]; ctx.lineWidth=1.5; ctx.stroke(); para(cp[0],16,A.capY+16,W-32,nar?11.5:12.5,'#0f172a',nar?16:17);
    // グラフ
    g.t1=Math.max(20,A.t); g.t0=g.t1-20; const xt=[]; for(let t=Math.ceil(g.t0/2)*2;t<=g.t1;t+=2) xt.push(t);
    tx('膜電位（mV）',g.x-(nar?36:44),g.y-6,10.5,'#475569'); frame(g,[-80,-40,0,40],null,xt,'時間（ミリ秒）');
    hline(g,REST.V,'#64748b','静止電位',null,true); hline(g,TH,'#b45309','閾値のめやす',[2,3]);
    ctx.save(); ctx.beginPath(); ctx.rect(g.x,g.y,g.w,g.h); ctx.clip(); ctx.lineWidth=2.6; ctx.lineCap='round'; const h=A.hist;
    for(let i=1;i<h.length;i++){ const a=h[i-1], b=h[i]; if(b.t<g.t0) continue; ctx.strokeStyle=PHC[b.ph]; ctx.beginPath(); ctx.moveTo(gX(g,a.t),gY(g,a.V)); ctx.lineTo(gX(g,b.t),gY(g,b.V)); ctx.stroke(); }
    ctx.lineCap='butt'; A.marks.forEach(t=>{ if(t>=g.t0) tx('⚡',gX(g,t),g.y+g.h-4,12,'#b45309','center'); });
    ctx.fillStyle=PHC[A.ph]; ctx.beginPath(); ctx.arc(gX(g,A.t),gY(g,V),4.5,0,6.3); ctx.fill(); ctx.restore();
    if(!A.marks.length) tx(nar?'「⚡ 刺激する」を押すか、上の図をタップ':'「⚡ 刺激する」を押すか、上の図をタップすると、活動電位が起こります',g.x+g.w/2,g.y+g.h*0.32,nar?11:12.5,'#94a3b8','center',true);
    if(A.pk&&A.pk.t>g.t0+0.6) pill(fmtV(A.pk.V)+' mV',gX(g,A.pk.t)+(nar?34:40),gY(g,A.pk.V)+12,10.5,'#7c3aed');
    if(S.paused) pill('一時停止中',W/2,19,11,'#334155');
  }

  // ===== ② 刺激の強さ（全か無かの法則・不応期・頻度）
  const B={trials:[],old:[],run:null,msg:'',p2:'hold'}; S.B=B;
  function layB(){ const gx=nar?40:50; B.g={x:gx,y:30,w:W-gx-12,h:nar?196:178,v0:-95,v1:55,xo:26}; B.sy=B.g.y+B.g.h+3; B.sh=22; B.my=B.sy+B.sh+(nar?64:56);
    const py=B.my+(nar?66:58), gap=nar?42:56, pw=(W-gx-12-gap)/2; B.p1={x:gx,y:py,w:pw,h:H-py-32}; B.p2g={x:gx+pw+gap,y:py,w:pw,h:H-py-32}; }
  function resetB(all){ layB(); if(all){ B.trials=[]; B.old=[]; B.run=null; B.msg=''; } }
  function startB(){ if(B.run&&B.run.tr.length>2){ B.old.push({tr:B.run.tr,T:B.run.T}); if(B.old.length>3) B.old.shift(); }
    B.run=newRun(S.kind,S.st,S.gap); B.msg=''; if(S.kind!=='one') B.p2=S.kind; if(S.kind==='two') B.run.first=calc('one',S.st).n>0; }
  function finishB(r){ const n=r.spk.length, s=r.s;
    if(r.kind==='one'){ B.trials.push({k:'one',s:s,v:r.vmax,ap:n>0}); B.msg=n>0?('活動電位が起こった（最大 '+fmtV(r.vmax)+' mV）。閾値以上なら、刺激を強くしても大きさはほぼ同じ。'):('閾値に届かず、活動電位は起こらなかった（最大 '+fmtV(r.vmax)+' mV）。'); }
    else if(r.kind==='two'){ if(!r.first){ B.msg=n>0?'1回目は閾値に届かなかったが、2回目の刺激の効果が重なって活動電位が起こった。':'どちらの刺激も閾値に届かなかった。1回で活動電位が起こる強さにして試そう。'; }
      else { const ok=n>=2; B.trials.push({k:'two',s:s,gap:r.gap,v:ok?r.pk[1]:r.v2,ap:ok}); B.msg=ok?('2回目の刺激でも活動電位が起こった（間隔 '+r.gap+' ミリ秒・最大 '+fmtV(r.pk[1])+' mV）。'):('2回目の刺激では活動電位が起こらなかった（間隔 '+r.gap+' ミリ秒）。1回目の興奮のあとの不応期に当たったため。'); } }
    else { const f=n>=2?Math.round(1000*(n-1)/(r.spk[n-1]-r.spk[0])):0; B.trials.push({k:'hold',s:s,n:n,f:f});
      B.msg=n>=2?('活動電位が '+n+' 回（1秒あたり約 '+f+' 回の頻度）。刺激を強くすると、大きさではなく頻度が増える。'):(n===1?'活動電位は はじめの1回だけ。もう少し強くすると、くり返し起こる。':'閾値に届かず、活動電位は起こらなかった。'); }
    r.res={n:n}; }
  function updB(d){ const r=B.run; if(!r||r.done) return; advRun(r,d*(r.kind==='hold'?20:8)); if(r.done) finishB(r); }
  function dotsB(g,list,fx,fy,cur){ list.forEach(o=>{ const x=gX(g,fx(o)), y=gY(g,fy(o)); ctx.beginPath(); ctx.arc(x,y,4.6,0,6.3); ctx.globalAlpha=(cur&&!cur(o))?0.3:1; if(o.ap){ ctx.fillStyle='#dc2626'; ctx.fill(); } else { ctx.fillStyle='#fff'; ctx.fill(); ctx.strokeStyle='#64748b'; ctx.lineWidth=2; ctx.stroke(); } ctx.globalAlpha=1; }); }
  function vthB(g,list,fx,lab){ let lo=-1e9, hi=1e9; list.forEach(o=>{ const x=fx(o); if(o.ap) hi=Math.min(hi,x); else lo=Math.max(lo,x); }); if(lo>-1e8&&hi<1e8&&lo<hi){ const x=gX(g,(lo+hi)/2); ctx.strokeStyle='#b45309'; ctx.setLineDash([4,3]); ctx.lineWidth=1.4; ctx.beginPath(); ctx.moveTo(x,g.y); ctx.lineTo(x,g.y+g.h); ctx.stroke(); ctx.setLineDash([]); tx(lab,x+(x>g.x+g.w*0.6?-4:4),g.y+12,10,'#b45309',x>g.x+g.w*0.6?'right':'left',true); } }
  function panelB(p,t1,t2){ tx(t1,p.x-(nar?30:8),p.y-24,nar?11:11.5,'#0f172a','left',true); tx(t2,p.x-(nar?30:8),p.y-9,10,'#64748b'); }
  function drawB(){ const g=B.g, r=B.run, T=r?r.T:(S.kind==='hold'?100:40); g.t0=-2; g.t1=T-2;
    ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H);
    tx('膜電位（mV）',g.x-(nar?36:44),g.y-10,10.5,'#475569');
    frame(g,[-80,-40,0,40],null,T>50?[0,20,40,60,80]:[0,5,10,15,20,25,30,35],'時間（ミリ秒）');
    hline(g,REST.V,'#64748b','静止電位',null,true); hline(g,TH,'#b45309','閾値のめやす',[2,3]);
    B.old.forEach(o=>{ if(o.T===T) trace(g,o.tr,'#cbd5e1',1.5); });
    if(r){ trace(g,r.tr,'#dc2626',2.4); if(!r.done&&r.tr.length){ const p=r.tr[r.tr.length-1]; ctx.fillStyle='#dc2626'; ctx.beginPath(); ctx.arc(gX(g,p.t),gY(g,p.V),4,0,6.3); ctx.fill(); }
      if(r.done&&r.pk.length) pill(fmtV(r.pk[0])+' mV',gX(g,r.spk[0])+(nar?36:42),gY(g,r.pk[0])+12,10.5,'#dc2626'); }
    else tx('「⚡ 刺激する」を押すと、ここに膜電位の変化が描かれます',g.x+g.w/2,g.y+g.h/2-20,nar?11:12.5,'#94a3b8','center',true);
    // 刺激の帯
    const sy=B.sy, sh=B.sh, s=r?r.s:S.st, kind=r?r.kind:S.kind, gap=r?r.gap:S.gap; tx('刺激',g.x-5,sy+sh-3,10.5,'#475569','right'); ctx.fillStyle='#fff'; ctx.fillRect(g.x,sy,g.w,sh); ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1; ctx.strokeRect(g.x,sy,g.w,sh);
    const per=kind==='hold'?[[0,80]]:(kind==='two'?[[0,1],[gap,gap+1]]:[[0,1]]); ctx.fillStyle=r?'#f59e0b':'#fde68a'; per.forEach(q=>{ const xa=gX(g,q[0]), xb=Math.max(xa+2.5,gX(g,q[1])), hh=Math.max(s>0?2:0,(sh-3)*s/20); ctx.fillRect(xa,sy+sh-hh,xb-xa,hh); });
    // 結果の文
    if(B.msg){ let L=lines(B.msg,W-28,nar?11.5:12.5,true); if(L.length>1) L=lines(B.msg,Math.min(W-28,tw(B.msg,nar?11.5:12.5,true)/L.length*1.1+24),nar?11.5:12.5,true); const y0=B.my-(L.length-1)*8; rr(8,y0-15,W-16,L.length*16+8,8); ctx.fillStyle=(r&&r.res&&r.res.n>0)?'#fef2f2':'#f1f5f9'; ctx.fill(); L.forEach((l,i)=>tx(l,W/2,y0+i*16,nar?11.5:12.5,'#0f172a','center',true)); }
    else if(r&&!r.done) tx('記録中…',W/2,B.my,12,'#94a3b8','center',true);
    // 下のパネル
    const p1=B.p1, g1={x:p1.x,y:p1.y,w:p1.w,h:p1.h,t0:0,t1:20.5,v0:-95,v1:55}; panelB(p1,'強さ と 最大の膜電位','（短い刺激を1回・mV）'); frame(g1,[-80,-40,0,40],null,[0,5,10,15,20],'刺激の強さ');
    hline(g1,REST.V,'#94a3b8',null); const one=B.trials.filter(o=>o.k==='one'); vthB(g1,one,o=>o.s,'閾値'); dotsB(g1,one,o=>o.s,o=>o.v);
    ctx.fillStyle='#f59e0b'; ctx.beginPath(); ctx.moveTo(gX(g1,S.st),g1.y+g1.h); ctx.lineTo(gX(g1,S.st)-5,g1.y+g1.h+7); ctx.lineTo(gX(g1,S.st)+5,g1.y+g1.h+7); ctx.closePath(); ctx.fill();
    const p2=B.p2g;
    if(B.p2==='two'){ const g2={x:p2.x,y:p2.y,w:p2.w,h:p2.h,t0:0,t1:25,v0:-95,v1:55}; panelB(p2,'間隔 と 2回目の最大膜電位','（短い刺激を2回・mV）'); frame(g2,[-80,-40,0,40],null,[0,5,10,15,20],nar?'間隔（ミリ秒）':'2回目までの間隔（ミリ秒）');
      hline(g2,REST.V,'#94a3b8',null); const two=B.trials.filter(o=>o.k==='two'); vthB(g2,two.filter(o=>o.s===S.st),o=>o.gap,'不応期←'); dotsB(g2,two,o=>o.gap,o=>o.v,o=>o.s===S.st); }
    else { const g2={x:p2.x,y:p2.y,w:p2.w,h:p2.h,t0:0,t1:20.5,v0:0,v1:130}; panelB(p2,'強さ と 興奮の頻度','（刺激を続けたとき・回/秒）'); frame(g2,[0,40,80,120],v=>String(v),[0,5,10,15,20],'刺激の強さ');
      B.trials.filter(o=>o.k==='hold').forEach(o=>{ const x=gX(g2,o.s), y=gY(g2,o.f); ctx.beginPath(); ctx.arc(x,y,4.6,0,6.3); if(o.n>=2){ ctx.fillStyle='#2563eb'; ctx.fill(); } else { ctx.fillStyle='#fff'; ctx.fill(); ctx.strokeStyle=o.n?'#2563eb':'#64748b'; ctx.lineWidth=2; ctx.stroke(); if(o.n===1) tx('1回',x,y-8,9.5,'#2563eb','center',true); } }); }
    if(S.paused) pill('一時停止中',W/2,19,11,'#334155');
  }

  // ===== ③ 伝導（無髄と有髄・両方向・不応期）
  const C={N:64,M:9}; S.C=C; const C_V=64/9.6, C_HOP=0.2, C_EXC=0.45, C_REF=1.7;
  function layC(){ C.x0=nar?22:44; C.x1=W-(nar?12:22); C.cw=(C.x1-C.x0)/C.N; C.th=17; C.y1=96; C.y2=260; C.info=nar?334:330; }
  function resetC(){ layC(); C.e1=[]; for(let i=0;i<C.N;i++) C.e1.push(1e9); C.e2=[]; for(let i=0;i<C.M;i++) C.e2.push(1e9); C.f1=[]; C.f2=[]; C.arcs=[]; C.marks=[]; C.t=0; C.on=false; C.arr={u:{},m:{}}; C.mode='idle'; C.hit={u:0,m:0}; }
  function stimC(i){ i=clamp(Math.round(i),0,C.N-1); let ok=false;
    if(C.e1[i]>=C_REF){ C.e1[i]=0; C.f1.push({p:i+0.5,d:1,s:i},{p:i+0.5,d:-1,s:i}); ok=true; }
    const k=clamp(Math.round(i/8),0,C.M-1); if(C.e2[k]>=C_REF){ C.e2[k]=0; C.f2.push({k:k,d:1,w:C_HOP,s:k},{k:k,d:-1,w:C_HOP,s:k}); ok=true; }
    C.marks.push({i:i,k:k,t:0,ok:ok}); if(!C.on){ C.on=true; C.t=0; } return ok; }
  function goC(mode){ resetC(); C.mode=mode; if(mode==='left') stimC(0); else if(mode==='mid') stimC(C.N/2); else { stimC(0); stimC(C.N-1); } }
  function updC(d){ if(C.on&&(C.f1.length||C.f2.length)) C.t+=d; for(let i=0;i<C.N;i++) C.e1[i]+=d; for(let i=0;i<C.M;i++) C.e2[i]+=d;
    C.f1=C.f1.filter(f=>{ let j=Math.floor(f.p); f.p+=f.d*C_V*d; const j1=Math.floor(f.p);
      while(j!==j1){ j+=f.d; if(j<0||j>=C.N){ if(Math.abs(j-f.s)>2) C.arr.u[f.d>0?'R':'L']=C.t; return false; } if(C.e1[j]<C_REF){ C.hit.u=1; return false; } C.e1[j]=0; } return true; });
    C.f2=C.f2.filter(f=>{ f.w-=d; while(f.w<=0){ const k2=f.k+f.d; if(k2<0||k2>=C.M) return false; if(C.e2[k2]<C_REF){ C.hit.m=1; return false; } C.e2[k2]=0; C.arcs.push({a:f.k,b:k2,t:0}); f.k=k2; f.w+=C_HOP; if(k2===0||k2===C.M-1){ C.arr.m[f.d>0?'R':'L']=C.t; return false; } } return true; });
    C.arcs=C.arcs.filter(a=>(a.t+=d)<0.4); C.marks=C.marks.filter(m=>(m.t+=d)<0.9); }
  function cellCol(e){ return e<C_EXC?'#f87171':(e<C_REF?'#cbd5e1':'#fef9c3'); }
  function sgn(s,x,y){ tx(s,x,y,11,s==='+'?'#dc2626':'#2563eb','center',true); }
  function msgC(){ const m=C.mode;
    if(m==='idle') return '下のボタンを押すか、軸索をタップして刺激してみよう。上が無髄神経繊維、下が有髄神経繊維で、同じ場所を同時に刺激します。';
    if(m==='blocked') return '不応期の部分（灰色）を刺激しても、興奮は起こらない。少し待って、色がもどってから刺激しよう。';
    if(m==='mid'||m==='tap') return '軸索の途中を刺激すると、興奮は両方向に伝わる。興奮が通りすぎた部分はしばらく不応期（灰色）になるので、興奮が逆もどりすることはない。';
    if(m==='both') return '両はしから来た興奮は、ぶつかった所で消える。たがいに、相手が通ってきた部分が不応期になっていて、その先へ進めないため。';
    return '興奮した部分ととなりの静止している部分のあいだに活動電流が流れ、となりが興奮する（伝導）。有髄神経繊維では髄鞘が電気を通しにくいので、興奮はランビエ絞輪から次のランビエ絞輪へとびとびに伝わる（跳躍伝導）。'; }
  function drawC(){ ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H); const x0=C.x0, x1=C.x1, cw=C.cw, th=C.th;
    // ---- 無髄
    let y=C.y1; tx('無髄神経繊維（髄鞘がない）',x0,y-th-46,12.5,'#0f172a','left',true);
    for(let i=0;i<C.N;i++){ ctx.fillStyle=cellCol(C.e1[i]); ctx.fillRect(x0+i*cw,y-th,cw+0.6,2*th); }
    ctx.strokeStyle='rgba(71,85,105,.45)'; ctx.lineWidth=1; for(let i=0;i<C.N;i++){ const e=C.e1[i]; if(e>=C_EXC&&e<C_REF){ ctx.beginPath(); ctx.moveTo(x0+i*cw,y+th); ctx.lineTo(x0+(i+1)*cw,y-th); ctx.stroke(); } }
    ctx.strokeStyle='#92400e'; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(x0,y-th); ctx.lineTo(x1,y-th); ctx.moveTo(x0,y+th); ctx.lineTo(x1,y+th); ctx.stroke();
    const q=nar?3:2; for(let i=1;i<C.N;i+=q){ const ex=C.e1[i]<C_EXC, xx=x0+(i+0.5)*cw; sgn(ex?'−':'+',xx,y-th-5); sgn(ex?'+':'−',xx,y+4); sgn(ex?'−':'+',xx,y+th+13); }
    let a=-1; for(let i=0;i<=C.N;i++){ const ex=i<C.N&&C.e1[i]<C_EXC; if(ex&&a<0) a=i; if(!ex&&a>=0){ pill('興奮',x0+(a+i)/2*cw,y-th-22,10.5,'#fff','#dc2626'); a=-1; } }
    a=-1; for(let i=0;i<=C.N;i++){ const rf=i<C.N&&C.e1[i]>=C_EXC&&C.e1[i]<C_REF; if(rf&&a<0) a=i; if(!rf&&a>=0){ if(i-a>=5) tx('不応期',x0+(a+i)/2*cw,y+th+30,10.5,'#475569','center',true); a=-1; } }
    C.f1.forEach(f=>tri(x0+f.p*cw+f.d*13,y+0.5,f.d,7,'#7f1d1d'));
    tx('細胞体側',x0,y+th+46,10,'#94a3b8'); tx('軸索の末端側',x1,y+th+46,10,'#94a3b8','right');
    if(C.arr.u.R!=null) pill('右はしに到着',x1,y-th-46,10.5,'#166534','#dcfce7','right'); else if(C.arr.u.L!=null) pill('左はしに到着',x1,y-th-46,10.5,'#166534','#dcfce7','right');
    C.marks.forEach(m=>tx(m.ok?'⚡':'✕',x0+(m.i+0.5)*cw,y-th-18,m.ok?17:15,m.ok?'#b45309':'#64748b','center',true));
    // ---- 有髄
    y=C.y2; const nx=k=>x0+k*8*cw; tx('有髄神経繊維（髄鞘がある）',x0,y-th-52,12.5,'#0f172a','left',true);
    ctx.fillStyle='#fef9c3'; ctx.fillRect(x0,y-th,x1-x0,2*th); ctx.strokeStyle='#92400e'; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(x0,y-th); ctx.lineTo(x1,y-th); ctx.moveTo(x0,y+th); ctx.lineTo(x1,y+th); ctx.stroke();
    for(let k=0;k<C.M-1;k++){ const xa=k===0?x0+12:nx(k)+6, xb=k+1===C.M-1?x1-12:nx(k+1)-6; ctx.fillStyle='#fde68a'; ctx.strokeStyle='#d97706'; ctx.lineWidth=1.5; rr(xa,y-th-9,xb-xa,2*th+18,11); ctx.fill(); ctx.stroke(); }
    for(let k=0;k<C.M;k++){ const e=C.e2[k], xa=clamp(nx(k)-5,x0,x1-10), ex=e<C_EXC; ctx.fillStyle=cellCol(e); ctx.fillRect(xa,y-th+1.5,10,2*th-3);
      if(ex){ ctx.fillStyle='rgba(248,113,113,.3)'; ctx.beginPath(); ctx.arc(xa+5,y,th+9,0,6.3); ctx.fill(); } sgn(ex?'−':'+',xa+5,y-th-3); sgn(ex?'+':'−',xa+5,y+4); }
    C.arcs.forEach(o=>{ const xa=nx(o.a), xb=nx(o.b), d=xb>xa?1:-1; ctx.globalAlpha=clamp(1.3-o.t/0.3,0,1); ctx.strokeStyle='#dc2626'; ctx.lineWidth=2.5; ctx.beginPath(); ctx.moveTo(xa,y-th-15); ctx.quadraticCurveTo((xa+xb)/2,y-th-44,xb-d*4,y-th-17); ctx.stroke(); tri(xb-d*3,y-th-15,d,6,'#dc2626'); ctx.globalAlpha=1; });
    { const xm=(nx(1)+nx(2))/2; ctx.strokeStyle='#92400e'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(xm,y+th+10); ctx.lineTo(xm,y+th+21); ctx.moveTo(nx(5),y+th+2); ctx.lineTo(nx(5),y+th+21); ctx.stroke(); tx('髄鞘',xm,y+th+34,11,'#92400e','center',true); tx('ランビエ絞輪',nx(5),y+th+34,11,'#92400e','center',true); }
    if(C.arr.m.R!=null) pill('右はしに到着',x1,y-th-52,10.5,'#166534','#dcfce7','right'); else if(C.arr.m.L!=null) pill('左はしに到着',x1,y-th-52,10.5,'#166534','#dcfce7','right');
    C.marks.forEach(m=>tx(m.ok?'⚡':'✕',clamp(nx(m.k),x0+6,x1-6),y-th-20,m.ok?17:15,m.ok?'#b45309':'#64748b','center',true));
    // ---- 説明
    let iy=C.info; rr(8,iy,W-16,H-iy-8,10); ctx.fillStyle='#fff'; ctx.fill(); ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1; ctx.stroke();
    let lx=18; [['#f87171','興奮している部分（内側が＋）'],['#cbd5e1','不応期'],['#fef9c3','静止している部分']].forEach(o=>{ const wd=tw(o[1],10.5,false)+24; if(lx+wd>W-14){ lx=18; iy+=18; } ctx.fillStyle=o[0]; ctx.fillRect(lx,iy+10,13,13); ctx.strokeStyle='#94a3b8'; ctx.strokeRect(lx,iy+10,13,13); tx(o[1],lx+17,iy+21,10.5,'#334155'); lx+=wd+8; });
    iy+=46; const n1=para(msgC(),18,iy,W-36,nar?12:14,'#0f172a',nar?18:22,true); iy+=n1*(nar?18:22)+6;
    const n2=para('アニメでは有髄を無髄の6倍の速さにしています（模式）。実際の例：太い有髄神経繊維（骨格筋を動かす運動神経など）は約100 m/s、細い無髄神経繊維は約1 m/s。',18,iy,W-36,nar?11:12.5,'#64748b',nar?16:19); iy+=n2*(nar?16:19)+8;
    if(C.mode==='left'||C.mode==='mid'||C.mode==='tap'){ const f=(fr,ar)=>{ const t=ar.R!=null?ar.R:ar.L; return t!=null?t.toFixed(1)+'秒':(fr.length?'伝導中…':'—'); };
      rr(18,iy-12,W-36,26,8); ctx.fillStyle='#f0fdf4'; ctx.fill(); tx((nar?'はしに着くまで（アニメ内）':'はしに着くまでの時間（アニメ内）')+'　無髄：'+f(C.f1,C.arr.u)+'　有髄：'+f(C.f2,C.arr.m),W/2,iy+5,nar?11.5:13,'#166534','center',true); }
    if(S.paused) pill('一時停止中',W/2,19,11,'#334155');
  }

  // ===== ④ 伝達（シナプス）
  const D={}; S.D=D; const D_OPEN=0.9, KN=1/0.6969;
  function layD(){ D.cx=W/2; D.bw=nar?128:150; D.axW=26; D.bT=46; D.bB=150; D.cB=186; D.pB=nar?284:288; D.sp=D.bw*2/6.6; D.capY=D.pB+12; D.capH=nar?58:40; const gy=D.capY+D.capH+18, gx=nar?40:50;
    const g={x:gx,y:gy,w:W-gx-12,h:H-gy-(nar?38:28),t0:0,t1:80}; g.fy=v=>{ const b=g.y+g.h; return v<=-55?b-(v+85)/30*g.h*0.56:b-g.h*0.56-(v+55)/100*g.h*0.44; }; D.g=g;
    D.rx=[]; for(let i=0;i<6;i++) D.rx.push(D.cx+(i-2.5)*D.sp); D.sx=[D.cx-2*D.sp,D.cx,D.cx+2*D.sp]; }
  function resetD(){ layD(); D.t=0; D.ev=[]; D.queue=[]; D.waves=[]; D.ca=[]; D.nt=[]; D.ions=[]; D.rec=[0,0,0,0,0,0]; D.psp=[]; D.bound={}; D.hist=[]; D.lastS=-9; D.stage=0; D.sent=0; D.nAP=0; D.rev=false; D.xT=0; D.caOpen=0; D.flashPre=0; D.flashPost=0; D.apT=null; D.cut=-1; D.tpl=TPL_E; D.sweep=false; D.ionT=0; D.V=REST.V; D.vmax=REST.V; D.vmin=REST.V; D.tgp=0;
    D.ves=D.sx.map((x,s)=>({x:x,y:D.bB-17,st:'dock',s:s,t:0,al:1})); }
  function sendD(){ resetD(); D.sweep=true; for(let i=0;i<S.nin;i++) D.queue.push(0.15+i*1.25); }
  function revD(){ resetD(); D.sweep=true; D.rev=true; D.waves.push({t:0,dir:-1}); D.ev.push({t:0.5,f:'rev'}); D.stage=8; }
  function pspD(tg){ let s=0; D.psp.forEach(e=>{ if(e.t<D.cut) return; const x=tg-e.t; if(x>0) s+=e.A*KN*(Math.exp(-x/15)-Math.exp(-x/1.5)); }); return s; }
  function VD(tg){ if(D.apT!=null){ const x=tg-D.apT, i=Math.floor(x/0.05); if(i<D.tpl.length) return D.tpl[i]+clamp((x-3)/5,0,1)*pspD(tg); } return REST.V+pspD(tg); }
  function fireD(e){ const tg=D.t*8;
    if(e.f==='ca'){ D.caOpen=0.7; D.flashPre=0.9; D.stage=Math.max(D.stage,2); for(let k=0;k<6;k++){ const sd=k<3?-1:1; D.ca.push({x0:D.cx+sd*(D.bw+rnd(12,30)),x1:D.cx+sd*(D.bw-rnd(22,46)),y:D.bT+50+(k%3)*14,t:-0.08*(k%3)}); } }
    else if(e.f==='fuse'){ let v=D.ves.find(o=>o.s===e.s&&o.st==='dock'); if(!v){ v={x:D.sx[e.s],y:D.bB-17,s:e.s,al:1}; D.ves.push(v); } v.st='fuse'; v.t=0; D.stage=Math.max(D.stage,3); D.ev.push({t:D.t+0.25,f:'rel',s:e.s,k:e.k}); }
    else if(e.f==='rel'){ D.ves.forEach(v=>{ if(v.s===e.s&&v.st==='fuse'){ v.st='gone'; v.t=0; } });
      for(let j=0;j<6;j++){ const p={x0:D.sx[e.s]+rnd(-6,6),y0:D.bB+3,t:0,k:e.k,al:1}; p.x=p.x0; p.y=p.y0; if(j<2){ p.tr=2*e.s+j; p.x1=D.rx[p.tr]; p.y1=D.cB-10; p.dur=0.34+0.1*j; p.st='fly'; } else { p.x1=D.sx[e.s]+rnd(-38,38); p.y1=D.bB+rnd(8,D.cB-D.bB-12); p.dur=0.5; p.st='drift'; } D.nt.push(p); }
      D.ev.push({t:D.t+0.7,f:'refill',s:e.s}); }
    else if(e.f==='refill'){ D.ves.push({x:D.sx[e.s],y:D.bT+58,st:'move',s:e.s,t:0,al:0}); }
    else if(e.f==='rev'){ D.apT=tg; D.cut=tg; D.tpl=TPL_R; D.nAP++; D.flashPost=1.6; D.xT=99; } }
  function updD(d){ D.t+=d; const tg=D.t*8;
    while(D.queue.length&&D.t>=D.queue[0]){ D.queue.shift(); const k=D.sent++; D.waves.push({t:0,dir:1}); D.ev.push({t:D.t+0.5,f:'ca'},{t:D.t+0.85,f:'fuse',s:k%3,k:k}); D.stage=Math.max(D.stage,1); }
    const due=D.ev.filter(e=>D.t>=e.t); D.ev=D.ev.filter(e=>D.t<e.t); due.forEach(fireD);
    D.waves=D.waves.filter(w=>(w.t+=d/0.5)<1.3); D.ca=D.ca.filter(c=>(c.t+=d/0.45)<1.9);
    D.nt=D.nt.filter(p=>{ p.t+=d;
      if(p.st==='fly'){ const f=Math.min(1,p.t/p.dur); p.x=p.x0+(p.x1-p.x0)*f+Math.sin(f*9+p.k)*3*(1-f); p.y=p.y0+(p.y1-p.y0)*f; if(f>=1){ p.st='bound'; p.t=0; D.rec[p.tr]=D_OPEN; if(!D.bound[p.k]){ D.bound[p.k]=1; D.psp.push({t:tg,A:S.syn==='ex'?3.8:-3}); D.stage=Math.max(D.stage,4); } } }
      else if(p.st==='bound'){ if(p.t>=D_OPEN){ p.st='fade'; p.t=0; p.vx=rnd(-26,26); } }
      else if(p.st==='drift'){ const f=Math.min(1,p.t/p.dur); p.x=p.x0+(p.x1-p.x0)*f; p.y=p.y0+(p.y1-p.y0)*f; if(f>=1){ p.st='fade'; p.t=0; p.vx=rnd(-14,14); } }
      else { p.x+=p.vx*d; p.y-=6*d; p.al=1-p.t/0.7; if(p.t>=0.7) return false; } return true; });
    for(let i=0;i<6;i++) if(D.rec[i]>0) D.rec[i]-=d;
    D.ionT-=d; if(D.ionT<=0){ D.ionT=0.2; D.rec.forEach((o,i)=>{ if(o>0) D.ions.push({x:D.rx[i],t:0}); }); } D.ions=D.ions.filter(o=>(o.t+=d/0.55)<1);
    D.ves=D.ves.filter(v=>{ v.t+=d; if(v.st==='fuse'){ v.y=D.bB-17+Math.min(1,v.t/0.25)*6; } else if(v.st==='gone'){ v.al=1-v.t/0.3; if(v.t>=0.3) return false; } else if(v.st==='move'){ const f=Math.min(1,v.t/0.8); v.al=Math.min(1,f*3); v.y=D.bT+58+(D.bB-17-D.bT-58)*f; if(f>=1) v.st='dock'; } return true; });
    if(D.caOpen>0) D.caOpen-=d; if(D.flashPre>0) D.flashPre-=d; if(D.flashPost>0) D.flashPost-=d;
    if(D.sweep){ const t0=D.tgp, n=Math.max(1,Math.ceil((tg-t0)/0.1));
      for(let i=1;i<=n;i++){ const t=t0+(tg-t0)*i/n; let v=VD(t); if(!D.rev&&(D.apT==null||t-D.apT>14)&&v>=TH&&v>D.V){ D.apT=t; D.cut=t; D.tpl=TPL_E; D.nAP++; D.flashPost=1.6; D.stage=5; v=VD(t); }
        D.V=v; if(v>D.vmax) D.vmax=v; if(v<D.vmin) D.vmin=v; if(t-D.lastS>=0.1){ D.lastS=t; D.hist.push({t:t,V:v}); } }
      D.tgp=tg;
      const busy=D.queue.length||D.ev.length||D.nt.length;
      if(!busy&&D.sent>0&&D.nAP===0&&D.psp.length&&tg-D.psp[D.psp.length-1].t>14) D.stage=S.syn==='ex'?6:7;
      if(tg>=80||(D.rev&&D.t>3.2)||(!busy&&!D.rev&&D.sent>0&&D.psp.length&&tg-D.psp[D.psp.length-1].t>32)) D.sweep=false; } }
  function capD(){ const ex=S.syn==='ex'; return ['「⚡ 興奮を送る」を押すと、シナプス前細胞の軸索を興奮が伝導してきて、神経伝達物質が次の細胞（シナプス後細胞）へ興奮を伝達します。',
    '① 興奮（活動電位）が、軸索を伝導して末端に届く。',
    '② 軸索の末端で電位依存性カルシウムチャネルが開き、Ca²⁺ が流れこむ。',
    '③ シナプス小胞が細胞膜と融合し、中の神経伝達物質がシナプス間隙に放出される。',
    ex?'④ 神経伝達物質がシナプス後細胞の受容体に結合してイオンチャネルが開き、Na⁺ が流れこむ。膜電位が上がる（興奮性シナプス後電位）。':'④ 神経伝達物質が受容体に結合してイオンチャネルが開き、Cl⁻ が流れこむ。膜電位が下がる（抑制性シナプス後電位）。',
    '⑤ 膜電位が閾値をこえ、シナプス後細胞に活動電位が発生した（興奮が伝達された）。神経伝達物質はすぐに分解・回収される。',
    '届いた興奮が少なく、膜電位が閾値に届かなかったので、シナプス後細胞に活動電位は発生しない。興奮の数を増やすと、電位の変化が重なって閾値をこえる。',
    '抑制性シナプスでは膜電位が静止電位より下がるので、シナプス後細胞は興奮しにくくなる。神経伝達物質はすぐに分解・回収される。',
    'シナプス後細胞を刺激した場合：興奮は細胞膜を伝導するが、こちら側にはシナプス小胞がなく、シナプス前細胞の膜には受容体がない。興奮は逆向きには伝達されない。'][D.stage]; }
  function vesD(x,y,al){ ctx.globalAlpha=al; ctx.fillStyle='#fff'; ctx.strokeStyle='#0369a1'; ctx.lineWidth=1.6; ctx.beginPath(); ctx.arc(x,y,11.5,0,6.3); ctx.fill(); ctx.stroke(); ctx.fillStyle=CNT; [[-4,-3],[4,-3],[0,1],[-4,5],[4,5]].forEach(o=>{ ctx.beginPath(); ctx.arc(x+o[0],y+o[1],2.6,0,6.3); ctx.fill(); }); ctx.globalAlpha=1; }
  function drawD(){ const cx=D.cx, bw=D.bw, bT=D.bT, bB=D.bB, cB=D.cB, pB=D.pB, ax=D.axW, g=D.g, ex=S.syn==='ex', fs=nar?10:10.5;
    ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H); ctx.save(); ctx.beginPath(); ctx.rect(0,0,W,pB+6); ctx.clip();
    ctx.fillStyle='#f1f5f9'; ctx.fillRect(0,0,W,pB+6);
    // シナプス後細胞
    ctx.fillStyle=D.flashPost>0?'#fecaca':'#fef3c7'; ctx.strokeStyle='#b45309'; ctx.lineWidth=3; rr(cx-bw-22,cB,2*bw+44,pB-cB+40,22); ctx.fill(); ctx.stroke();
    D.waves.forEach(w=>{ if(w.dir>0) return; const f=Math.min(1,w.t), yy=pB+6-(pB+6-cB-8)*f; const gr=ctx.createLinearGradient(0,yy-26,0,yy+26); gr.addColorStop(0,'rgba(248,113,113,0)'); gr.addColorStop(0.5,'rgba(239,68,68,.75)'); gr.addColorStop(1,'rgba(248,113,113,0)'); ctx.fillStyle=gr; ctx.fillRect(cx-bw-18,Math.max(cB+3,yy-26),2*bw+36,52); });
    // シナプス前細胞（軸索とその末端）
    const pre=()=>{ ctx.beginPath(); ctx.moveTo(cx-ax,-6); ctx.lineTo(cx-ax,bT-10); ctx.quadraticCurveTo(cx-ax,bT,cx-ax-14,bT); ctx.lineTo(cx-bw+28,bT); ctx.quadraticCurveTo(cx-bw,bT,cx-bw,bT+28); ctx.lineTo(cx-bw,bB-22); ctx.quadraticCurveTo(cx-bw,bB,cx-bw+22,bB); ctx.lineTo(cx+bw-22,bB); ctx.quadraticCurveTo(cx+bw,bB,cx+bw,bB-22); ctx.lineTo(cx+bw,bT+28); ctx.quadraticCurveTo(cx+bw,bT,cx+bw-28,bT); ctx.lineTo(cx+ax+14,bT); ctx.quadraticCurveTo(cx+ax,bT,cx+ax,bT-10); ctx.lineTo(cx+ax,-6); ctx.closePath(); };
    pre(); ctx.fillStyle=D.flashPre>0?'#fecaca':'#e0f2fe'; ctx.fill();
    ctx.save(); pre(); ctx.clip(); D.waves.forEach(w=>{ if(w.dir<0) return; const f=Math.min(1,w.t), yy=-10+(bB+10)*f; const gr=ctx.createLinearGradient(0,yy-30,0,yy+30); gr.addColorStop(0,'rgba(248,113,113,0)'); gr.addColorStop(0.5,'rgba(239,68,68,.8)'); gr.addColorStop(1,'rgba(248,113,113,0)'); ctx.fillStyle=gr; ctx.fillRect(0,yy-30,W,60); }); ctx.restore();
    pre(); ctx.strokeStyle='#0369a1'; ctx.lineWidth=3; ctx.stroke();
    // カルシウムチャネル
    [-1,1].forEach(sd=>{ const x=cx+sd*bw, y=bT+64, op=D.caOpen>0?1:0, gp=3+7*op; ctx.fillStyle='#bbf7d0'; ctx.strokeStyle='#15803d'; ctx.lineWidth=1.3; rr(x-9,y-gp/2-11,18,11,4); ctx.fill(); ctx.stroke(); rr(x-9,y+gp/2,18,11,4); ctx.fill(); ctx.stroke();
      for(let k=0;k<3;k++) ionDot(x+sd*(18+k*13)+Math.sin(clk*1.3+k*2+sd)*2,y-22+k*20+Math.cos(clk*1.1+k)*2,'ca',4); });
    D.ca.forEach(c=>{ if(c.t<0) return; const f=Math.min(1,c.t); ctx.globalAlpha=c.t>1?clamp(1.9-c.t,0,1):1; ionDot(c.x0+(c.x1-c.x0)*f,c.y,'ca',4); ctx.globalAlpha=1; });
    // シナプス小胞
    [[cx-D.sp*0.95,bT+52],[cx+D.sp*0.95,bT+56],[cx,bT+46]].forEach((o,i)=>vesD(o[0]+Math.sin(clk*0.9+i*2)*2,o[1]+Math.cos(clk*0.7+i)*2,1));
    D.ves.forEach(v=>vesD(v.x,v.y,clamp(v.al,0,1)));
    // 受容体（伝達物質依存性イオンチャネル）
    D.rx.forEach((x,i)=>{ const op=D.rec[i]>0?1:0, gp=3+6*op; if(op){ ctx.fillStyle='rgba(244,63,94,.22)'; ctx.beginPath(); ctx.arc(x,cB+4,17,0,6.3); ctx.fill(); } ctx.fillStyle='#fda4af'; ctx.strokeStyle='#be123c'; ctx.lineWidth=1.3; rr(x-gp/2-8,cB-9,8,26,3); ctx.fill(); ctx.stroke(); rr(x+gp/2,cB-9,8,26,3); ctx.fill(); ctx.stroke(); });
    D.ions.forEach(o=>{ ctx.globalAlpha=clamp(2.2-o.t*2.2,0,1); ionDot(o.x,cB-14+52*o.t,ex?'na':'cl',4); ctx.globalAlpha=1; });
    D.nt.forEach(p=>{ ctx.globalAlpha=clamp(p.al,0,1); ctx.fillStyle=CNT; ctx.beginPath(); ctx.arc(p.x,p.y,3.3,0,6.3); ctx.fill(); ctx.globalAlpha=1; });
    // ラベル
    tx('軸索',cx+ax+8,22,11,'#075985','left',true); tx('シナプス前細胞の軸索の末端',cx,bT+19,11,'#075985','center',true);
    tx('シナプス小胞',cx+bw-9,bT+38,fs,'#0369a1','right',true); tx('Ca²⁺チャネル',cx-bw-7,bT+30,fs,'#15803d','right',true);
    tx('シナプス間隙',cx-bw-7,(bB+cB)/2+4,fs,'#475569','right',true); tx('神経伝達物質',cx+bw+7,(bB+cB)/2+4,fs,CNT,'left',true);
    tx(nar?'受容体（伝達物質で開くイオンチャネル）':'受容体（神経伝達物質が結合すると開くイオンチャネル）',cx,cB+46,fs,'#9f1239','center',true);
    if(D.rec.some(o=>o>0)) pill(ex?'Na⁺ が流れこむ':'Cl⁻ が流れこむ',cx,cB+68,11,'#fff',ex?CNA:CCL);
    tx('シナプス後細胞',cx,pB-6,11.5,'#92400e','center',true);
    pill(ex?'興奮性（アセチルコリンなど）':'抑制性（GABAなど）',6,18,fs,ex?'#9f1239':'#155e75',null,'left');
    if(D.xT>0){ tx('✕',cx,(bB+cB)/2+15,40,'#dc2626','center',true); pill('逆向きには伝達されない',cx,cB+68,12,'#fff','#dc2626'); }
    ctx.restore();
    // 説明の帯
    rr(8,D.capY,W-16,D.capH,8); ctx.fillStyle='#f8fafc'; ctx.fill(); ctx.strokeStyle=D.stage===5?'#dc2626':'#94a3b8'; ctx.lineWidth=1.5; ctx.stroke(); para(capD(),16,D.capY+16,W-32,nar?11.5:12.5,'#0f172a',nar?16:17);
    // グラフ（シナプス後細胞の膜電位）
    tx('シナプス後細胞の膜電位（mV）',g.x-(nar?36:44),g.y-6,10.5,'#475569');
    frame(g,[-80,-70,-60,0,40],null,null,null); ctx.fillStyle='#fff'; ctx.fillRect(g.x-7,gY(g,-55)-4,14,8); ctx.strokeStyle='#64748b'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.moveTo(g.x-6,gY(g,-55)+3); ctx.lineTo(g.x+6,gY(g,-55)-1); ctx.moveTo(g.x-6,gY(g,-55)); ctx.lineTo(g.x+6,gY(g,-55)-4); ctx.stroke();
    hline(g,REST.V,'#64748b',null); tx('静止電位',g.x+5,gY(g,REST.V)-4,10,'#64748b','left',true); hline(g,TH,'#b45309','閾値のめやす',[2,3]);
    D.psp.forEach(e=>{ const x=gX(g,e.t); ctx.fillStyle=CNT; ctx.beginPath(); ctx.moveTo(x,g.y+12); ctx.lineTo(x-5,g.y+3); ctx.lineTo(x+5,g.y+3); ctx.closePath(); ctx.fill(); });
    trace(g,D.hist,'#be123c',2.4); if(D.sweep&&D.hist.length){ ctx.fillStyle='#be123c'; ctx.beginPath(); ctx.arc(gX(g,D.t*8),gY(g,D.V),4,0,6.3); ctx.fill(); }
    if(!D.hist.length) tx('ボタンを押すと、ここに電位の変化が描かれます',g.x+g.w/2,g.y+g.h*0.3,nar?11:12,'#94a3b8','center',true);
    { const xa=g.x+g.w-10-(gX(g,10)-gX(g,0)), xb=g.x+g.w-10, yy=g.y+g.h+12; ctx.strokeStyle='#475569'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(xa,yy); ctx.lineTo(xb,yy); ctx.moveTo(xa,yy-4); ctx.lineTo(xa,yy+4); ctx.moveTo(xb,yy-4); ctx.lineTo(xb,yy+4); ctx.stroke(); tx('10ミリ秒',xa-6,yy+4,10.5,'#475569','right'); if(nar){ tx('▼＝神経伝達物質が受容体に結合',g.x,yy+4,10,'#64748b'); tx('※ −55 mV より上は、縦を縮めて表示',g.x,yy+19,10,'#64748b'); } else tx('▼＝神経伝達物質が受容体に結合　※ −55 mV より上は縦を縮めて表示',g.x,yy+4,10,'#64748b'); }
    if(S.paused) pill('一時停止中',W-60,18,11,'#334155');
  }

  // ===== 画面の外の表示・操作
  const fld=id=>{ const e=$(id); return e?e.closest('.field'):null; };
  function showF(id,on){ const f=fld(id); if(f) f.style.display=on?'':'none'; }
  function setK(id,s){ const e=$(id); if(e&&e.previousElementSibling&&e.previousElementSibling.textContent!==s) e.previousElementSibling.textContent=s; }
  function setV(id,s){ const e=$(id); if(!e||e.textContent===s) return; e.textContent=s; e.style.fontSize=s.length>13?'12.5px':(s.length>9?'14px':(s.length>6?'16.5px':'')); }
  function stat(){ const sc=S.scene;
    if(sc===1){ const hh=A.hh, oNa=hh.gNa/0.2>0.15, oK=(hh.gK-0.012)/0.22>0.15; setK('sA','膜電位（いま）'); setV('sA',fmtV(hh.V)+' mV'); setK('sB','いまの段階'); setV('sB',PHN[A.ph]);
      setK('sC','活動電位の最大値'); setV('sC',A.pk?(fmtV(A.pk.V)+' mV（大きさ 約'+Math.round(A.pk.V-REST.V)+' mV）'):'まだ（刺激してみよう）'); setK('sD','Na⁺チャネル／K⁺チャネル'); setV('sD',(oNa?'開':'閉')+' ／ '+(oK?'開':'閉'));
      setShare('【ニューロンの興奮】静止電位 約−70 mV → Na⁺が流れこんで'+(A.pk?fmtV(A.pk.V):'約+35')+' mV → K⁺が流れ出てもとにもどる。活動電位を膜のチャネルとグラフで観察｜シミュラボ'); }
    else if(sc===2){ const r=B.run; setK('sA','刺激の強さ'); setV('sA',String(r?r.s:S.st)); setK('sB','結果'); setV('sB',!r?'まだ（刺激してみよう）':(!r.done?'記録中…':(r.spk.length?'活動電位が起こった':'起こらなかった')));
      setK('sC','最大の膜電位'); setV('sC',r&&r.done?fmtV(r.vmax)+' mV':'まだ'); setK('sD','活動電位の回数');
      const t=r&&r.done?B.trials[B.trials.length-1]:null; setV('sD',!r||!r.done?'まだ':(r.kind==='hold'&&t&&t.f?r.spk.length+'回（約'+t.f+'回/秒）':r.spk.length+'回'));
      setShare('【全か無かの法則】刺激の強さ'+(r?r.s:S.st)+(r&&r.done?(r.spk.length?'：活動電位が'+r.spk.length+'回（最大'+fmtV(r.vmax)+' mV）':'：閾値に届かず活動電位は起こらない'):'')+'。閾値以上なら大きさは同じで、強い刺激は頻度で伝わる｜シミュラボ'); }
    else if(sc===3){ const f=(fr,ar)=>fr.length?'伝導中':(ar.R!=null&&ar.L!=null?'両はしに到着':(ar.R!=null?'右はしに到着（'+ar.R.toFixed(1)+'秒）':(ar.L!=null?'左はしに到着（'+ar.L.toFixed(1)+'秒）':(C.on?'途中で消えた':'静止'))));
      setK('sA','無髄神経繊維（上）'); setV('sA',f(C.f1,C.arr.u)); setK('sB','有髄神経繊維（下）'); setV('sB',f(C.f2,C.arr.m));
      setK('sC','興奮が伝わる向き'); setV('sC',C.mode==='idle'?'まだ（刺激してみよう）':(C.mode==='left'?'はしから一方へ':(C.mode==='both'?'両はしから→ぶつかって消える':'刺激した所から両方向')));
      setK('sD','アニメの速さ（模式）'); setV('sD','有髄は無髄の6倍');
      setShare('【興奮の伝導】有髄神経繊維では興奮がランビエ絞輪をとびとびに伝わる（跳躍伝導）ので速い。途中を刺激すると両方向に伝わり、不応期があるので逆もどりしない｜シミュラボ'); }
    else { setK('sA','シナプス後細胞の膜電位'); setV('sA',fmtV(D.V)+' mV'); setK('sB','届いた興奮 → 活動電位'); setV('sB',D.rev?'（後の細胞を刺激）':(D.sent+'回 → '+D.nAP+'回'));
      setK('sC','シナプス後細胞の反応'); setV('sC',D.nAP>0?'活動電位が発生':(!D.psp.length?'まだ':(S.syn==='ex'?'興奮性シナプス後電位（最大 '+fmtV(D.vmax)+' mV）':'抑制性シナプス後電位（最小 '+fmtV(D.vmin)+' mV）')));
      setK('sD','興奮が伝わる向き'); setV('sD','前の細胞 → 後の細胞 だけ');
      setShare('【シナプスでの伝達】興奮が軸索の末端に届くと、シナプス小胞から神経伝達物質が放出され、次の細胞の受容体に結合して興奮を伝える。受容体は後の細胞にしかないので一方向｜シミュラボ'); } }
  function syncUI(){ const sc=S.scene, b1=$('b1'), b2=$('b2'), b3=$('b3'); const show=(b,on)=>{ b.style.display=on?'':'none'; };
    document.querySelectorAll('.kd-tabs button').forEach(b=>b.classList.toggle('on',+b.dataset.m===sc));
    showF('st',sc<=2); showF('kind',sc===2); showF('gap',sc===2&&S.kind==='two'); showF('nin',sc===4); showF('syn',sc===4);
    if(sc===1){ b1.textContent='⚡ 刺激する'; b2.textContent='↺ はじめから'; show(b2,1); show(b3,0); }
    else if(sc===2){ b1.textContent='⚡ 刺激する'; b2.textContent='🧹 記録を消す'; show(b2,1); show(b3,0); }
    else if(sc===3){ b1.textContent='⚡ 左はしを刺激'; b2.textContent='⚡ まん中を刺激'; b3.textContent='⚡ 両はしを同時に刺激'; show(b2,1); show(b3,1); }
    else { b1.textContent='⚡ 興奮を送る'; b2.textContent='↩ 後の細胞を刺激（逆向き）'; show(b2,1); show(b3,0); }
    $('b4').textContent=S.paused?'▶ 再開':'⏸ 一時停止';
    cv.setAttribute('aria-label',sc===1?'ニューロンの細胞膜の拡大図と、膜電位の時間変化のグラフ':sc===2?'刺激の強さと活動電位の関係を調べるグラフ':sc===3?'無髄神経繊維と有髄神経繊維を興奮が伝導するようす':'シナプスで神経伝達物質が放出され、次の細胞に興奮が伝達されるようす'); }
  function resetScene(){ if(S.scene===1) resetA(); else if(S.scene===2) resetB(false); else if(S.scene===3) resetC(); else resetD(); }
  function setScene(n){ S.scene=clamp(Math.round(n),1,4); resetScene(); syncUI(); stat(); }
  function press(k){ const sc=S.scene;
    if(k===1){ if(sc===1) stimA(); else if(sc===2) startB(); else if(sc===3) goC('left'); else sendD(); }
    else if(k===2){ if(sc===1) resetA(); else if(sc===2) resetB(true); else if(sc===3) goC('mid'); else revD(); }
    else if(k===3){ if(sc===3) goC('both'); }
    stat(); }
  function tap(x,y){ if(S.scene===1){ if(y<A.DB) { stimA(); stat(); } }
    else if(S.scene===3){ const on=(yy)=>Math.abs(y-yy)<C.th+24; if((on(C.y1)||on(C.y2))&&x>C.x0-10&&x<C.x1+10){ const ok=stimC((x-C.x0)/C.cw-0.5); if(ok){ if(C.mode==='idle'||C.mode==='blocked') C.mode='tap'; } else C.mode='blocked'; stat(); } } }
  function update(dt){ const d=dt*S.spd; clk+=dt; if(S.scene===1) updA(d); else if(S.scene===2) updB(d); else if(S.scene===3) updC(d); else updD(d); }
  function draw(){ if(S.scene===1) drawA(); else if(S.scene===2) drawB(); else if(S.scene===3) drawC(); else drawD(); }
  let lastT=0, lastStat=0;
  function loop(ts){ const dt=Math.min(0.05,(ts-(lastT||ts))/1000); lastT=ts; if(!S.paused) update(dt); draw(); if(ts-lastStat>200){ lastStat=ts; stat(); } requestAnimationFrame(loop); }
  function readCtl(){ S.st=+$('st').value; S.kind=$('kind').value; S.gap=+$('gap').value; S.nin=+$('nin').value; S.syn=$('syn').value; S.spd=+$('spd').value; }
  document.querySelectorAll('.kd-tabs button').forEach(b=>b.addEventListener('click',()=>setScene(+b.dataset.m)));
  ['st','gap','nin'].forEach(id=>$(id).addEventListener('input',()=>{ readCtl(); stat(); }));
  ['kind','syn','spd'].forEach(id=>$(id).addEventListener('change',()=>{ readCtl(); if(id==='kind'&&S.kind!=='one') B.p2=S.kind; if(id==='syn'&&S.scene===4) resetD(); syncUI(); stat(); }));
  $('b1').addEventListener('click',()=>press(1)); $('b2').addEventListener('click',()=>press(2)); $('b3').addEventListener('click',()=>press(3));
  $('b4').addEventListener('click',()=>{ S.paused=!S.paused; syncUI(); });
  cv.addEventListener('pointerdown',e=>{ const p=cpos(cv,e); tap(p[0]/dpr,p[1]/dpr); });
  function refit(){ const was=nar, want=forceNar==null?!!mq.matches:forceNar; if(want!==was){ sizeCv(); resetScene(); } }
  window.addEventListener('resize',refit); if(mq.addEventListener) mq.addEventListener('change',refit);
  function setSel(id,v){ const e=$(id); e.value=String(v); const l=$(id+'L'); if(l) l.textContent=e.dataset.fmt?e.dataset.fmt.replace('{v}',e.value):e.value; }
  sizeCv(); readCtl(); resetA(); layB(); resetC(); resetD();
  { const hs={'#shigeki':2,'#dendou':3,'#dentatsu':4}[location.hash]; setScene(hs||1); }
  draw(); requestAnimationFrame(loop);
  // 確認用：__t.s＝状態、__t.set({…})＝状態を上書きして描き直す（知らないキーは無視）
  window.__t={ s:S, calc:calc,
    set:function(o){ o=o||{};
      if(o.narrow!==undefined){ forceNar=o.narrow; sizeCv(); resetA(); layB(); resetC(); resetD(); }
      if(o.st!=null) setSel('st',clamp(+o.st,0,20)); if(o.kind!=null) setSel('kind',o.kind); if(o.gap!=null) setSel('gap',clamp(+o.gap,2,24)); if(o.nin!=null) setSel('nin',clamp(Math.round(+o.nin),1,5)); if(o.syn!=null) setSel('syn',o.syn); if(o.spd!=null) setSel('spd',o.spd);
      readCtl(); if(S.kind!=='one') B.p2=S.kind;
      if(o.scene!=null) setScene(+o.scene); if(o.paused!=null) S.paused=!!o.paused; if(o.clear){ if(S.scene===2) resetB(true); else resetScene(); }
      if(o.stim) press(+o.stim||1); if(o.tap) tap(o.tap[0],o.tap[1]);
      if(o.step){ const n=Math.max(1,Math.round(o.step*30)); for(let i=0;i<n;i++) update(o.step/n); }
      syncUI(); draw(); stat(); return S; } };
'''

# ---- 記事
ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>ニューロン（神経細胞）の細胞膜では、ふだんは細胞内が細胞外に対して負になっています（<b>静止電位</b>、約−70 mV）。刺激を受けると<b>電位依存性ナトリウムチャネル</b>が開いて Na⁺ が細胞内に流れこみ、細胞内が一瞬だけ正（約+35 mV）になります。続いて<b>カリウムチャネル</b>から K⁺ が流れ出て、もとの電位にもどります。この一連の電位の変化が<b>活動電位</b>で、活動電位が発生することを<b>興奮</b>といいます。</p>
<p>興奮は、<b>閾値</b>以上の刺激でだけ、いつもほぼ同じ大きさで起こります（<b>全か無かの法則</b>）。興奮は軸索を<b>伝導</b>し、軸索の末端の<b>シナプス</b>では<b>神経伝達物質</b>によって次の細胞へ一方向に<b>伝達</b>されます。このシミュレーターでは、①膜のチャネルとイオンの動き、②刺激の強さと興奮の関係、③無髄神経繊維と有髄神経繊維の伝導、④シナプスでの伝達の4つの場面を、ボタンで切り替えて観察できます。</p>
''' + N('<b>対応する単元</b>：高等学校「生物」（4）生物の環境応答 ア（ｱ）動物の反応と行動「㋐刺激の受容と反応」。学習指導要領解説は、ここで「神経細胞に興奮が発生して神経細胞間を伝わること，神経細胞から興奮が伝わり効果器が反応すること」を扱うとし、「神経細胞に活動電位が発生して伝導することやシナプスを介して伝達することを示す資料」に基づいて考察させる例を挙げています。中学校2年「刺激と反応」（第2分野（3）生物の体のつくりと働き）で学ぶ、感覚神経・中枢神経・運動神経を信号が伝わるしくみの発展としても使えます。') + '''
<h2>授業での使い方</h2>
<h3>導入：静止電位と活動電位（①膜とイオン）</h3>
<p>まず何も押さずに、細胞外に Na⁺（紫の丸）が多く、細胞内に K⁺（オレンジの四角）が多いこと、膜の外側が＋・内側が−になっていることを確かめます。「⚡ 刺激する」を押すと、電位依存性ナトリウムチャネルが開いて Na⁺ が流れこみ、膜の内外の＋と−が入れかわります。下のグラフでは、いまの段階（静止電位→脱分極→再分極→過分極）が色で示されます。速さを「ゆっくり」にし、「⏸ 一時停止」で止めながら、チャネルの開閉とグラフの形を対応させます。</p>
<h3>展開：全か無かの法則・不応期・伝導（②③）</h3>
<p>②では、刺激の強さを 2、4、6、8、10、15、20 と変えて「刺激する」を押し、下の「強さ と 最大の膜電位」のグラフに点を打っていきます。強さ 7 を境に、活動電位が起こらない／同じ高さで起こる、の2つに分かれることを見つけさせます。「刺激を続ける」に切り替えると、強い刺激ほど活動電位の回数（頻度）が増えます。「短い刺激を2回」では、間隔を変えて不応期を調べられます。</p>
<p>③では、「左はしを刺激」で無髄神経繊維と有髄神経繊維の伝わる速さを比べ、「まん中を刺激」で興奮が両方向に伝わること、「両はしを同時に刺激」でぶつかった興奮が消えること（不応期のため）を確かめます。軸索を直接タップして、好きな場所を刺激することもできます。</p>
<h3>まとめ：伝達は一方向（④）</h3>
<p>④で「⚡ 興奮を送る」を押し、Ca²⁺ の流入→シナプス小胞の融合→神経伝達物質の放出→受容体への結合→シナプス後細胞の電位変化、の順を追います。「後の細胞を刺激（逆向き）」を押して、なぜ逆向きには伝わらないのかを図から説明させます。画面のアドレスの最後に <code>#shigeki</code>・<code>#dendou</code>・<code>#dentatsu</code> を付けると、②・③・④の場面から始まります。</p>
<h3>生徒への問いの例</h3>
<ol>
<li>活動電位の「上がるとき」と「下がるとき」に、それぞれどのイオンが、どちら向きに動いているだろう？チャネルの開閉とあわせて説明しよう。</li>
<li>刺激を強くしても活動電位の大きさが変わらないなら、「弱い刺激」と「強い刺激」のちがいを、ニューロンはどうやって伝えているのだろう？</li>
<li>軸索の途中を刺激すると興奮は両方向に伝わるのに、体の中では興奮が決まった向きにしか伝わらないのはなぜだろう？（ヒント：④のシナプス）</li>
</ol>
<h2>しくみ・解説</h2>
<h3>用語</h3>
<ul>
<li><b>ニューロン（神経細胞）</b>とは、細胞体・樹状突起・軸索からなる、興奮を伝える細胞です。</li>
<li><b>膜電位</b>とは、細胞膜をはさんだ細胞内と細胞外の電位の差です。細胞外を基準（0 mV）にして、細胞内の電位で表します。</li>
<li><b>静止電位</b>とは、興奮していないときの膜電位です。ニューロンではおよそ −60〜−90 mV で、このシミュレーターでは −70 mV にしています。</li>
<li><b>活動電位</b>とは、刺激を受けたときに起こる、すばやい膜電位の変化です。細胞内の電位が上がって正になり（<b>脱分極</b>）、すぐにもとにもどります（<b>再分極</b>）。</li>
<li><b>閾値</b>とは、興奮が起こる最小の刺激の強さです。</li>
<li><b>全か無かの法則</b>とは、1本のニューロンでは、閾値より弱い刺激では興奮が起こらず、閾値以上ならば刺激の強さに関係なく同じ大きさの興奮が起こることをいいます。</li>
<li><b>不応期</b>とは、興奮した直後の、刺激を受けても興奮しない（しにくい）時期です。</li>
<li><b>伝導</b>とは、興奮が同じニューロンの軸索を伝わることです。<b>伝達</b>とは、興奮がシナプスを介して次の細胞に伝わることです。</li>
<li><b>跳躍伝導</b>とは、髄鞘をもつ有髄神経繊維で、興奮がランビエ絞輪から次のランビエ絞輪へとびとびに伝わることです。</li>
<li><b>シナプス</b>とは、軸索の末端と次の細胞とがせまいすきま（<b>シナプス間隙</b>）をはさんで接している部分です。</li>
<li><b>神経伝達物質</b>とは、シナプス小胞にたくわえられ、軸索の末端から放出されて次の細胞に興奮を伝える物質です（アセチルコリン、ノルアドレナリン、グルタミン酸、γ-アミノ酪酸（GABA）など）。</li>
</ul>
<h3>活動電位の4つの段階</h3>
''' + T([["① 静止電位", "約 −70 mV", "どちらも閉じている", "ナトリウムポンプが濃度差を保つ。K⁺ が、いつも開いているカリウムチャネルから少しずつ外へもれ出て、細胞内が負になる"],
          ["② 脱分極", "−70 → 約 +35 mV", "Na⁺チャネルが開く", "Na⁺ が細胞内へ流れこむ（濃度の高い細胞外から低い細胞内へ）"],
          ["③ 再分極", "約 +35 → −70 mV", "Na⁺チャネルが閉じ（不活性化）、K⁺チャネルが開く", "K⁺ が細胞外へ流れ出る"],
          ["④ 過分極", "約 −81 mV まで下がる", "K⁺チャネルがおくれて閉じる", "K⁺ の流出が続き、静止電位より低くなる。そのあと静止電位にもどる"]],
         ["段階", "膜電位", "電位依存性チャネル", "イオンの動き"]) + '''
<p>活動電位1回で出入りする Na⁺ と K⁺ は、細胞の中と外にあるイオン全体のごくわずかです。そのため、活動電位が起こっても細胞内外の濃度はほとんど変わりません。流れこんだ Na⁺ と流れ出た K⁺ は、ナトリウムポンプが ATP のエネルギーを使ってもとにもどします（Na⁺ を3個外へ、K⁺ を2個中へ）。</p>
<h3>このシミュレーターの計算（①・②）</h3>
<p>①と②の膜電位は、<b>ホジキンとハクスリーの式</b>（1952年。ヤリイカの巨大軸索で測った Na⁺ と K⁺ の流れやすさを表す式）をそのまま計算しています。もとの式は静止電位が約 −65 mV なので、教科書の図に多い −70 mV になるよう、電位の基準を 5 mV ずらしています（温度は 6.3℃）。この式から出てくる値は次のとおりです。</p>
''' + T([["静止電位", "−70 mV", "およそ −60〜−90 mV"],
          ["活動電位の最大値", "約 +35 mV（静止電位からの大きさ 約105 mV）", "+30〜+40 mV ほど（大きさ 約100 mV）"],
          ["過分極の最小値", "約 −81 mV", "静止電位より少し低い"],
          ["閾値のめやす", "静止電位より 約6.5 mV 高い（約 −63.5 mV）", "細胞によってちがう"],
          ["活動電位が続く時間", "約4ミリ秒（静止電位にもどるまで）", "1〜数ミリ秒"]],
         ["項目", "このシミュレーター（式の計算結果）", "教科書などの値"]) + '''
<p>ヤリイカの巨大軸索・6.3℃ の式なので、ヒトなどのニューロンにくらべて時間の進み方がゆっくりです（不応期も長めに出ます）。グラフの形は「式を計算した結果」で、手でかいた模式図ではありませんが、実際のニューロンでは細胞の種類や温度によって形が変わります。</p>
<h3>全か無かの法則と、刺激の強さの伝え方（②）</h3>
<p>「刺激の強さ」は、膜を通して流す電流の大きさ（単位面積あたり、µA/cm²）です。1ミリ秒の短い刺激では、強さ 6.5 では活動電位は起こらず、7 以上で起こります。7 以上では、強さを 20 にしても最大値は +30〜+36 mV でほとんど変わりません。</p>
''' + T([["7", "5回", "約58回/秒"], ["10", "6回", "約68回/秒"], ["15", "7回", "約78回/秒"], ["20", "7回", "約86回/秒"]],
         ["刺激の強さ（80ミリ秒つづける）", "活動電位の回数", "頻度"]) + '''
<p>刺激を続けると、強い刺激ほど活動電位の<b>頻度</b>が高くなります。ニューロンは、刺激の強さを活動電位の大きさではなく頻度で伝えています。なお、続けて起こる2回目以降の活動電位は、前の興奮の影響が残っているうちに起こるので、1回目（約 +35 mV）より少し低くなります（+20〜+26 mV）。また、強さ 2.5〜6 で刺激を続けたときは、はじめの1〜2回だけ活動電位が起こります。</p>
<p>多数の軸索が束になった<b>神経</b>では、軸索ごとに閾値がちがうので、刺激を強くすると興奮する軸索の数が増え、神経全体の反応は段階的に大きくなります。全か無かの法則は、1本のニューロン（1本の軸索）について成り立つ法則です。</p>
<h3>不応期（②・③）</h3>
<p>活動電位の直後は、ナトリウムチャネルが不活性化していて、カリウムチャネルもまだ開いているため、刺激しても興奮が起こりません。②の「短い刺激を2回」で確かめると、このモデルでは、強さ 10 の刺激なら間隔が約15ミリ秒以上、強さ 20 なら約11ミリ秒以上あくと2回目の活動電位が起こります。不応期の終わりごろは、強い刺激であれば興奮が起こります。</p>
<p>不応期があるので、軸索を伝わってきた興奮が逆もどりすることはありません（③）。</p>
<h3>興奮の伝導と跳躍伝導（③）</h3>
<p>軸索の一部が興奮すると、興奮している部分（内側が＋）と、となりの静止している部分（内側が−）のあいだに<b>活動電流</b>が流れ、となりの部分が脱分極して興奮します。これがくり返されて、興奮は軸索を伝わっていきます。軸索の途中を刺激すると、興奮は両方向に伝わります。</p>
<p>脊椎動物の多くの神経繊維は、軸索のまわりを<b>髄鞘</b>（シュワン細胞などの細胞膜が何重にも巻きついたもの）がとり巻いています。髄鞘は電気を通しにくいので、活動電流は髄鞘の切れ目である<b>ランビエ絞輪</b>から次のランビエ絞輪へ流れ、興奮はとびとびに伝わります（<b>跳躍伝導</b>）。このため、有髄神経繊維は無髄神経繊維より伝導の速さが大きくなります。伝導の速さは、軸索が太いほど、また温度が高いほど大きくなります。</p>
''' + T([["有髄（太い）", "骨格筋を動かす運動神経など", "約15 µm", "約100 m/s"],
          ["有髄（細い）", "皮膚の痛覚・温度覚の一部", "約3 µm", "約15 m/s"],
          ["無髄", "皮膚の痛覚・温度覚の一部、交感神経の節後繊維", "約0.5 µm", "約1 m/s"],
          ["無髄（ヤリイカの巨大軸索）", "外とう膜を動かす", "約0.5 mm（約500 µm）", "約20 m/s"]],
         ["神経繊維", "例", "軸索の太さ", "伝導の速さ"]) + '''
<p>ヤリイカの巨大軸索は、髄鞘がないかわりに軸索を太くすることで速さをかせいでいます。それでも、太さが30分の1ほどしかない哺乳類の有髄神経繊維のほうが速く伝わります。③のアニメは、有髄を無髄の6倍の速さにした模式で、実際の速さの比を表したものではありません。</p>
<h3>シナプスでの伝達（④）</h3>
<ol>
<li>興奮が軸索の末端まで伝導してくると、末端の<b>電位依存性カルシウムチャネル</b>が開き、Ca²⁺ が流れこみます。</li>
<li><b>シナプス小胞</b>が細胞膜と融合し、中の神経伝達物質がシナプス間隙に放出されます。</li>
<li>神経伝達物質が、シナプス後細胞の<b>受容体</b>（伝達物質依存性イオンチャネル）に結合すると、チャネルが開きます。</li>
<li>興奮性シナプスでは Na⁺ が流れこんで膜電位が上がり（<b>興奮性シナプス後電位</b>）、閾値をこえるとシナプス後細胞に活動電位が発生します。抑制性シナプスでは Cl⁻ が流れこんで膜電位が下がり（<b>抑制性シナプス後電位</b>）、興奮しにくくなります。</li>
<li>神経伝達物質は、酵素による分解や、軸索の末端への回収によって、すぐにシナプス間隙から取り除かれます。</li>
</ol>
<p>神経伝達物質をたくわえたシナプス小胞は軸索の末端側にしかなく、受容体はシナプス後細胞側にしかありません。そのため、興奮はシナプス前細胞からシナプス後細胞へ、<b>一方向にだけ</b>伝わります。運動神経の末端と筋肉のあいだ（神経筋接合部）では、アセチルコリンが神経伝達物質としてはたらきます。</p>
''' + P('④のシナプス後細胞の電位は模式です。1回の伝達で約4 mV 上がり（抑制性では約3 mV 下がり）、10ミリ秒おきに届く興奮の効果が重なって、3回以上で閾値をこえるようにしてあります。実際のシナプス後電位の大きさや続く時間は、細胞やシナプスによってさまざまです。また、実際には伝達にかかる時間は1ミリ秒ほどですが、アニメでは見やすいように長く引きのばしています。①のイオンの粒は実際よりずっと少なく、膜やチャネルは大きくかいてあります。') + '''
<h2>参考</h2>
<ul class="seo-refs">
<li>''' + A(MEXT_KOU, "文部科学省「高等学校学習指導要領（平成30年告示）解説 理科編 理数編」") + ''' 生物（4）生物の環境応答 ア（ｱ）動物の反応と行動 ㋐刺激の受容と反応（pp.141〜142）</li>
<li>高等学校「生物」の教科書「動物の反応と行動」（ニューロンとその興奮、興奮の伝導と伝達）</li>
<li>A. L. Hodgkin, A. F. Huxley (1952) ''' + A(HH_DOI, "A quantitative description of membrane current and its application to conduction and excitation in nerve") + '''. <i>The Journal of Physiology</i> 117(4), 500–544（①・②の式と定数。ヤリイカの巨大軸索の伝導の速さ：18.5℃で実測 21.2 m/s）</li>
<li>神経繊維の分類（太さと伝導の速さ）：生理学の教科書に載っている分類表の平均値（Aα 繊維 15 µm・100 m/s、Aδ 繊維 3 µm・15 m/s、C 繊維 0.5 µm・1 m/s）。''' + A(WIKI_FIBER, "ウィキペディア「神経線維」") + '''の表で確認</li>
</ul>
'''

FAQS = [
    ("静止電位とは何ですか？なぜ細胞内が負になるのですか？", "静止電位は、興奮していないニューロンの膜電位で、細胞外を基準にすると細胞内は約−70 mV（およそ−60〜−90 mV）です。ナトリウムポンプのはたらきで、細胞内には K⁺ が多く、細胞外には Na⁺ が多くなっています。静止時には一部のカリウムチャネルが開いていて、K⁺ が濃度の高い細胞内から細胞外へ少しずつ出ていくため、細胞内が負になります。"),
    ("活動電位は、どのようにして起こりますか？", "刺激で膜電位が閾値まで上がると、電位依存性ナトリウムチャネルが開いて Na⁺ が細胞内に流れこみ、細胞内の電位が約+30〜+40 mV まで上がります（脱分極）。ナトリウムチャネルはすぐに閉じ、おくれて開いたカリウムチャネルから K⁺ が細胞外へ流れ出て、電位は下がります（再分極）。いったん静止電位より低くなってから（過分極）、静止電位にもどります。"),
    ("全か無かの法則とは？刺激の強さは、どうやって伝わりますか？", "1本のニューロンでは、閾値より弱い刺激では興奮は起こらず、閾値以上の刺激では、刺激の強さに関係なく同じ大きさの興奮が起こります。これを全か無かの法則といいます。刺激が強いときは、活動電位の大きさではなく、活動電位が発生する頻度が高くなります。また、多数の軸索が束になった神経では、興奮する軸索の数が増えます。"),
    ("不応期とは何ですか？どんな意味がありますか？", "興奮した直後の、刺激を受けても興奮しない（しにくい）時期のことです。ナトリウムチャネルが不活性化していて、すぐには開かないために起こります。不応期があるので、軸索を伝わる興奮は、いま通ってきた部分へ逆もどりすることがありません。"),
    ("跳躍伝導とは？有髄神経繊維は、なぜ速く伝わるのですか？", "有髄神経繊維では、軸索が髄鞘でおおわれています。髄鞘は電気を通しにくいので、興奮は髄鞘の切れ目であるランビエ絞輪でだけ起こり、ランビエ絞輪から次のランビエ絞輪へとびとびに伝わります。これを跳躍伝導といいます。とちゅうを順に興奮させていく必要がないので、同じ太さの無髄神経繊維よりずっと速く伝わります。"),
    ("伝導と伝達のちがいは？シナプスでは、なぜ一方向にしか伝わらないのですか？", "伝導は、興奮が1つのニューロンの軸索を伝わることで、途中を刺激すれば両方向に伝わります。伝達は、興奮がシナプスで神経伝達物質によって次の細胞へ伝わることです。神経伝達物質を入れたシナプス小胞は軸索の末端側にだけあり、受容体は次の細胞側にだけあるので、伝達は軸索の末端から次の細胞への一方向にだけ起こります。"),
]

SIMS.append(dict(
    slug="katsudou-deni", cat="rika", emoji="🧠", score=81,
    title="ニューロンの興奮シミュレーター（静止電位・活動電位・跳躍伝導・シナプス）",
    title_tag="活動電位・静止電位のシミュレーター｜ニューロンの興奮、全か無かの法則、跳躍伝導、シナプスでの伝達（高校生物）",
    meta_desc="ニューロンの細胞膜でナトリウムチャネルとカリウムチャネルが開閉し、活動電位が生じる様子を膜電位のグラフと連動して観察。全か無かの法則・不応期、跳躍伝導、シナプスでの伝達まで4場面で確かめられるシミュレーター。高校「生物」動物の反応と行動の授業向け。",
    og_title="ニューロンの興奮シミュレーター｜静止電位・活動電位・跳躍伝導・シナプスでの伝達",
    og_desc="Na⁺が流れこんで細胞内が＋に、K⁺が流れ出てもとにもどる。活動電位をチャネルの開閉とグラフで観察。全か無かの法則、不応期、跳躍伝導、シナプスでの一方向の伝達も、ボタンで切り替えて確かめられる。",
    card_desc="Na⁺・K⁺チャネルの開閉と活動電位のグラフが連動。全か無かの法則、跳躍伝導、シナプスでの伝達まで4場面で観察。",
    lead="ニューロン（神経細胞）の興奮を、4つの場面で観察できます。①細胞膜のナトリウムチャネルとカリウムチャネルが開閉して活動電位が生じる様子、②刺激の強さと興奮の関係（全か無かの法則・不応期）、③無髄神経繊維と有髄神経繊維の伝導（跳躍伝導）、④シナプスでの神経伝達物質による伝達です。膜電位はホジキン・ハクスリーの式で計算しています。",
    model="生物 動物の反応と行動（ニューロンの興奮・伝導・伝達）",
    level="高校（生物）、中学2年「刺激と反応」の発展",
    unit="高等学校 生物（4）生物の環境応答 ア（ｱ）動物の反応と行動 ㋐刺激の受容と反応",
    canvas=STAGE,
    controls=slider("st", "刺激の強さ", 0, 20, 10, 0.5)
             + select("kind", "刺激のしかた", [("one", "短い刺激を1回"), ("two", "短い刺激を2回（不応期を調べる）"), ("hold", "刺激を続ける（頻度を調べる）")])
             + slider("gap", "2回目までの間隔", 2, 24, 6, 0.5, "{v} ミリ秒")
             + slider("nin", "続けて届く興奮の数", 1, 5, 3, 1, "{v} 回")
             + select("syn", "シナプスの種類", [("ex", "興奮性（アセチルコリンなど）"), ("in", "抑制性（GABAなど）")])
             + select("spd", "速さ", [("1", "ふつう"), ("0.5", "ゆっくり"), ("2", "はやい")]),
    buttons=btn("b1", "⚡ 刺激する", True) + btn("b2", "↺ はじめから") + btn("b3", "⚡ 両はしを同時に刺激") + btn("b4", "⏸ 一時停止"),
    stats=stats([("sA", "膜電位（いま）", True), ("sB", "いまの段階", False), ("sC", "活動電位の最大値", False), ("sD", "Na⁺チャネル／K⁺チャネル", False)]),
    legend="①紫の丸＝Na⁺、オレンジの四角＝K⁺。紫の筒＝電位依存性ナトリウムチャネル、オレンジの筒＝カリウムチャネル、ピンク＝ナトリウムポンプ。膜の両側の＋・−は電荷のかたより。膜電位はホジキン・ハクスリーの式（ヤリイカの巨大軸索・6.3℃、静止電位を−70 mVに合わせたもの）の計算結果です。刺激の強さは電流の大きさ（µA/cm²）。イオンの粒は実際よりずっと少なくかいてあり、実際には活動電位1回で濃度はほとんど変わりません。②のうすい灰色の線は、前の記録です。③の速さの比と④の電位は模式です。",
    article=ARTICLE, faqs=FAQS,
    rel=[("maku-yuso", "🚪", "膜輸送のシミュレーター（拡散・チャネル・担体・ナトリウムポンプ）"), ("rinshishitsu-maku", "🧼", "リン脂質と細胞膜のでき方シミュレーター"),
         ("hito-karada", "🫀", "人の体のつくりと働き"), ("reaction-test", "⚡", "反応速度テスト"), ("kouso-hannou-sokudo", "⚗️", "酵素反応の速度シミュレーター")],
    js=JS))
