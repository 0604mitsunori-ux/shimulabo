# -*- coding: utf-8 -*-
"""理科の授業向けシミュ（2026-12-03）放射線と半減期
   hangenki … 中2「電流とその利用（放射線の性質と利用）」・中3「科学技術と人間（エネルギーとエネルギー資源：放射線）」
               高校 物理基礎「エネルギーとその利用（放射線の種類と性質・半減期・単位）」・物理「原子と原子核（原子核の崩壊・半減期）」
   ①半減期（原子核が確率的にこわれる・グラフと理論の曲線・サイコロのモデル実験）②放射線の種類と透過力（紙・アルミニウム・鉛・水）
   ③距離・時間・しゃへい（距離の2乗に反比例・測定器のカウント）④身のまわりの放射線（自然放射線の内わけ：日本の平均と世界の平均）
   数値の出どころ：環境省「放射線による健康影響等に関する統一的な基礎資料（令和7年度版）」"""
from common import select, slider, btn, stats, T, N, P

SIMS = []
def sim(**kw): SIMS.append(kw)

MEXT_CHU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm"
MEXT_KOU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1407074.htm"
ENV = "https://www.env.go.jp/chemi/rhm/current/"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)

STAGE = r'''
<style>
.hk-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.hk-tabs button{flex:1 1 auto;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 12px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink-2);cursor:pointer;min-height:40px;}
.hk-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
#s1,#s2,#s3,#s4{font-size:15.5px;line-height:1.4;}
</style>
<div class="hk-tabs" role="tablist">
  <button type="button" data-m="decay" class="on">① 半減期</button>
  <button type="button" data-m="pass">② 種類と透過力</button>
  <button type="button" data-m="dist">③ 距離・時間・しゃへい</button>
  <button type="button" data-m="life">④ 身のまわりの放射線</button>
</div>
<canvas id="cv" class="lab light" width="640" height="480" aria-label="放射線と半減期のシミュレーション（原子核の崩壊・放射線の透過力・距離と受ける量・自然放射線の内わけ）"></canvas>
'''

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); const W=cv.width,H=cv.height; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
  const PI2=Math.PI*2;
  function tx(s,x,y,size,col,align,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.fillStyle=col; ctx.textAlign=align||'left'; ctx.fillText(s,x,y); ctx.textAlign='left'; }
  function tw(s,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(s).width; }
  function fit(s,x,y,size,col,align,bold,maxw){ let z=size; while(z>8&&tw(s,z,bold)>maxw) z-=0.5; tx(s,x,y,z,col,align,bold); return z; }
  function rr(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function circ(x,y,r){ ctx.beginPath(); ctx.arc(x,y,r,0,PI2); }
  function ln(x1,y1,x2,y2,col,w,dash){ ctx.strokeStyle=col; ctx.lineWidth=w||1; if(dash) ctx.setLineDash(dash); ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2,y2); ctx.stroke(); if(dash) ctx.setLineDash([]); }
  function tag(s,x,y,size,col,bg,align){ const w=tw(s,size,true), x0=align==='right'?x-w:align==='center'?x-w/2:x; ctx.fillStyle=bg||'rgba(255,255,255,0.94)'; rr(x0-5,y-size-2,w+10,size+8,6); ctx.fill(); tx(s,x0,y,size,col,'left',true); }
  function info(y,l1,l2){ const h=l2?52:32; ctx.fillStyle='rgba(255,255,255,.97)'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(10,y,W-20,h,10); ctx.fill(); ctx.stroke();
    fit(l1,W/2,y+21,14,'#0f172a','center',true,W-40); if(l2) fit(l2,W/2,y+41,12,'#475569','center',false,W-40); }
  function trim1(x){ return x>=1000?num(x):String(Math.round(x*10)/10); }
  // 放射線の粒の絵：a＝α線（陽子2個＋中性子2個）b＝β線（電子）g＝γ線・X線（電磁波）n＝中性子線
  const RC={a:'#dc2626',b:'#2563eb',g:'#d97706',n:'#475569'}, RCD={a:'#f87171',b:'#93c5fd',g:'#fde047',n:'#e2e8f0'};
  function glyph(k,x,y,ux,uy,s,dark,ph){ const c=(dark?RCD:RC)[k], a0=ctx.globalAlpha;
    if(k==='a'){ const d=s*0.5, r=s*0.54; [[-d,-d,1],[d,-d,0],[-d,d,0],[d,d,1]].forEach(function(o){ circ(x+o[0],y+o[1],r); ctx.fillStyle=o[2]?c:(dark?'#cbd5e1':'#94a3b8'); ctx.fill(); }); }
    else if(k==='b'){ ctx.strokeStyle=c; ctx.globalAlpha=a0*0.4; ctx.lineWidth=s*0.7; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(x-ux*s*4,y-uy*s*4); ctx.lineTo(x,y); ctx.stroke(); ctx.lineCap='butt'; ctx.globalAlpha=a0; circ(x,y,s*0.62); ctx.fillStyle=c; ctx.fill(); }
    else if(k==='g'){ ctx.strokeStyle=c; ctx.lineWidth=Math.max(1.6,s*0.42); ctx.lineJoin='round'; ctx.beginPath(); const len=s*6, amp=s*0.85; for(let i=0;i<=14;i++){ const u=i/14, q=-len*u, o=Math.sin(u*PI2*2+ph)*amp, px=x+ux*q-uy*o, py=y+uy*q+ux*o; if(i) ctx.lineTo(px,py); else ctx.moveTo(px,py); } ctx.stroke(); }
    else { circ(x,y,s*0.8); ctx.fillStyle=c; ctx.fill(); ctx.strokeStyle=dark?'#64748b':'#1e293b'; ctx.lineWidth=1; ctx.stroke(); } }

  let mode='decay', T=0, lastT=0, drag=null, lastStat=0;

  // ================= ① 半減期 =================
  // 半減期・出す放射線：環境省「放射線による健康影響等に関する統一的な基礎資料（令和7年度版）」第1章「自然由来・人工由来」の表
  const NUC={
    Rn222:{name:'ラドン222',T:3.8,u:'日',rays:['α','γ'],to:'ポロニウム218'},
    I131:{name:'ヨウ素131',T:8,u:'日',rays:['β','γ'],to:'キセノン131'},
    Cs134:{name:'セシウム134',T:2.1,u:'年',rays:['β','γ'],to:'バリウム134'},
    H3:{name:'トリチウム（水素3）',T:12.3,u:'年',rays:['β'],to:'ヘリウム3'},
    Cs137:{name:'セシウム137',T:30,u:'年',rays:['β','γ'],to:'バリウム137'},
    C14:{name:'炭素14',T:5730,u:'年',rays:['β'],to:'窒素14'},
    K40:{name:'カリウム40',T:13,u:'億年',rays:['β','γ'],to:'カルシウム40・アルゴン40'},
    U238:{name:'ウラン238',T:45,u:'億年',rays:['α','γ'],to:'トリウム234'},
    dice:{name:'サイコロ',T:1,u:'回',rays:[],to:''} };
  const RK={'α':'a','β':'b','γ':'g'};
  const BX=14, BY=54, BS=286, GX=368, GY=74, GW=252, GH=224, TMAX=6, KMAX=20, SECT=5, DHALF=Math.log(0.5)/Math.log(5/6);
  const D={nuc:'I131',n:20,t:0,run:false,goal:TMAX,spd:1,theory:true,life:[],order:[],ptr:0,alive:[],jx:[],jy:[],fl:[],parts:[],
    dice:{face:[],alive:[],out:[],k:0,phase:'idle',pt:0,hist:[[0,100]],left:100,last:0,auto:false}};
  function isDice(){ return D.nuc==='dice'; }
  function N0(){ return isDice()?100:D.n*D.n; }
  function leftN(){ return isDice()?D.dice.left:N0()-D.ptr; }
  function hl(nu){ return (nu.T>=1000?num(nu.T):String(nu.T))+nu.u; }
  function fmtEl(x,nu){ return (x>=1000?num(x):x.toFixed(1))+nu.u; }
  function decayReset(){ const n=N0(); D.t=0; D.run=false; D.goal=TMAX; D.parts=[]; D.fl=[]; D.life=[]; D.alive=[]; D.jx=[]; D.jy=[];
    for(let i=0;i<n;i++){ D.life.push(-Math.log(1-Math.random())/Math.LN2); D.alive.push(true); D.jx.push(rnd(-1,1)); D.jy.push(rnd(-1,1)); }
    D.order=D.life.map(function(_,i){ return i; }).sort(function(a,b){ return D.life[a]-D.life[b]; }); D.ptr=0;
    const dc=D.dice; dc.k=0; dc.phase='idle'; dc.pt=0; dc.hist=[[0,100]]; dc.left=100; dc.last=0; dc.auto=false; dc.face=[]; dc.alive=[]; dc.out=[];
    for(let i=0;i<100;i++){ dc.face.push(2+Math.floor(Math.random()*5)); dc.alive.push(true); dc.out.push(-1); } }
  function apos(i){ const n=isDice()?10:D.n, sp=BS/n, j=isDice()?0:sp*0.15; return [BX+sp*((i%n)+0.5)+D.jx[i]*j, BY+sp*(Math.floor(i/n)+0.5)+D.jy[i]*j]; }
  function emit(x,y,rays){ D.fl.push({x:x,y:y,t:0}); if(D.parts.length>320) return;
    rays.forEach(function(r){ const k=RK[r], a=rnd(0,PI2); D.parts.push({k:k,x:x,y:y,ux:Math.cos(a),uy:Math.sin(a),v:k==='a'?100:k==='b'?230:300,t:0,life:k==='a'?0.55:0.85,ph:rnd(0,6)}); }); }
  function advance(fx){ const n=N0(), nu=NUC[D.nuc]; while(D.ptr<n&&D.life[D.order[D.ptr]]<=D.t){ const i=D.order[D.ptr++]; D.alive[i]=false; if(fx){ const p=apos(i); emit(p[0],p[1],nu.rays); } } }
  function setTime(t){ D.t=clamp(t,0,TMAX); const n=N0(); D.ptr=0; for(let i=0;i<n;i++) D.alive[i]=true; advance(false); }
  function diceThrow(){ const dc=D.dice; if(dc.phase!=='idle'||dc.left<=0||dc.k>=KMAX) return false; dc.phase='shake'; dc.pt=0; return true; }
  function diceResolve(){ const dc=D.dice; let out=0; for(let i=0;i<100;i++){ if(!dc.alive[i]) continue; const f=1+Math.floor(Math.random()*6); dc.face[i]=f; if(f===1) out++; } dc.last=out; }
  function diceRemove(fx){ const dc=D.dice; dc.k++; for(let i=0;i<100;i++){ if(dc.alive[i]&&dc.face[i]===1){ dc.alive[i]=false; dc.out[i]=dc.k; if(fx){ const p=apos(i); D.fl.push({x:p[0],y:p[1],t:0}); } } } dc.left-=dc.last; dc.hist.push([dc.k,dc.left]); }
  function diceStep(dt){ const dc=D.dice;
    if(dc.phase==='idle'){ if(dc.auto&&!diceThrow()){ dc.auto=false; syncUI(); } return; }
    dc.pt+=dt*D.spd;
    if(dc.phase==='shake'&&dc.pt>=0.55){ diceResolve(); dc.phase='show'; dc.pt=0; }
    else if(dc.phase==='show'&&dc.pt>=0.8){ diceRemove(true); dc.phase='gone'; dc.pt=0; }
    else if(dc.phase==='gone'&&dc.pt>=0.4){ dc.phase='idle'; dc.pt=0; if(dc.left<=0||dc.k>=KMAX){ dc.auto=false; syncUI(); } } }
  function decayStep(dt){
    D.parts.forEach(function(p){ p.t+=dt; p.x+=p.ux*p.v*dt; p.y+=p.uy*p.v*dt; }); D.parts=D.parts.filter(function(p){ return p.t<p.life; });
    D.fl.forEach(function(f){ f.t+=dt; }); D.fl=D.fl.filter(function(f){ return f.t<0.45; });
    if(isDice()){ diceStep(dt); return; }
    if(!D.run) return;
    D.t=Math.min(D.goal,D.t+dt*D.spd/SECT); advance(true);
    if(D.t>=D.goal-1e-9){ D.run=false; D.goal=TMAX; syncUI(); } }
  const PIPS=[[],[[0,0]],[[-1,-1],[1,1]],[[-1,-1],[0,0],[1,1]],[[-1,-1],[1,-1],[-1,1],[1,1]],[[-1,-1],[1,-1],[0,0],[-1,1],[1,1]],[[-1,-1],[1,-1],[-1,0],[1,0],[-1,1],[1,1]]];
  function die(x,y,s,f,hot,al){ const a0=ctx.globalAlpha; ctx.globalAlpha=a0*al; ctx.fillStyle=hot?'#fee2e2':'#fff'; ctx.strokeStyle=hot?'#dc2626':'#64748b'; ctx.lineWidth=hot?2.2:1.2; rr(x-s/2,y-s/2,s,s,4); ctx.fill(); ctx.stroke();
    PIPS[f].forEach(function(p){ circ(x+p[0]*s*0.27,y+p[1]*s*0.27,f===1?s*0.15:s*0.085); ctx.fillStyle=f===1?'#dc2626':'#1e293b'; ctx.fill(); }); ctx.globalAlpha=a0; }
  function drawBox(){ const dice=isDice(), n=N0();
    ctx.fillStyle=dice?'#ecfeff':'#0b1020'; rr(BX,BY,BS,BS,10); ctx.fill(); ctx.strokeStyle=dice?'#67e8f9':'#334155'; ctx.lineWidth=1.5; ctx.stroke();
    ctx.save(); rr(BX,BY,BS,BS,10); ctx.clip();
    if(dice){ const dc=D.dice;
      for(let i=0;i<100;i++){ const p=apos(i);
        if(dc.alive[i]){ let x=p[0], y=p[1], f=dc.face[i]; if(dc.phase==='shake'){ x+=Math.sin(T*40+i*2.3)*2.4; y+=Math.cos(T*37+i*1.7)*2.4; f=((i*7+Math.floor(T*16)*13)%6)+1; } die(x,y,21,f,dc.phase==='show'&&f===1,1); }
        else if(dc.out[i]===dc.k&&dc.phase==='gone'){ die(p[0],p[1]-dc.pt*26,21,1,true,Math.max(0,1-dc.pt/0.4)); }
        else { ctx.strokeStyle='rgba(100,116,139,.28)'; ctx.lineWidth=1; ctx.setLineDash([3,3]); rr(p[0]-10.5,p[1]-10.5,21,21,4); ctx.stroke(); ctx.setLineDash([]); } }
    } else { const sp=BS/D.n, r=clamp(sp*0.33,2.6,9);
      ctx.fillStyle='#475569'; ctx.beginPath(); for(let i=0;i<n;i++){ if(D.alive[i]) continue; const p=apos(i); ctx.moveTo(p[0]+r*0.8,p[1]); ctx.arc(p[0],p[1],r*0.8,0,PI2); } ctx.fill();
      if(D.n<=20){ ctx.fillStyle='rgba(251,191,36,.2)'; ctx.beginPath(); for(let i=0;i<n;i++){ if(!D.alive[i]) continue; const p=apos(i); ctx.moveTo(p[0]+r*1.7,p[1]); ctx.arc(p[0],p[1],r*1.7,0,PI2); } ctx.fill(); }
      ctx.fillStyle='#fbbf24'; ctx.beginPath(); for(let i=0;i<n;i++){ if(!D.alive[i]) continue; const p=apos(i), wx=Math.sin(T*7+i*1.3)*r*0.14, wy=Math.cos(T*6+i*2.1)*r*0.14; ctx.moveTo(p[0]+wx+r,p[1]+wy); ctx.arc(p[0]+wx,p[1]+wy,r,0,PI2); } ctx.fill();
      D.parts.forEach(function(p){ ctx.globalAlpha=Math.max(0,1-p.t/p.life); glyph(p.k,p.x,p.y,p.ux,p.uy,p.k==='a'?5.2:p.k==='b'?4.6:4.8,true,p.ph+p.t*20); }); ctx.globalAlpha=1; }
    D.fl.forEach(function(f){ ctx.globalAlpha=Math.max(0,1-f.t/0.45); circ(f.x,f.y,6+f.t*46); ctx.strokeStyle=dice?'#dc2626':'#fff'; ctx.lineWidth=2.4; ctx.stroke(); }); ctx.globalAlpha=1;
    ctx.restore();
    const left=leftN(), s='のこり '+left+'個（'+(left/n*100).toFixed(1)+'%）', w=tw(s,13.5,true)+18; ctx.fillStyle=dice?'rgba(14,116,144,.92)':'rgba(15,23,42,.86)'; rr(BX+8,BY+BS-34,w,26,13); ctx.fill(); if(!dice){ ctx.strokeStyle='#fbbf24'; ctx.lineWidth=1.2; ctx.stroke(); } tx(s,BX+17,BY+BS-16,13.5,'#fff','left',true); }
  function drawGraph(){ const dice=isDice(), n=N0(), nu=NUC[D.nuc], xm=dice?KMAX:TMAX;
    const X=function(t){ return GX+GW*t/xm; }, Y=function(v){ return GY+GH*(1-v/n); };
    tx(dice?'のこっているサイコロの数':'のこっている原子核の数',GX-44,GY-12,12.5,'#0f172a','left',true);
    ctx.fillStyle='#fff'; ctx.fillRect(GX,GY,GW,GH);
    [[1,''],[0.5,'1/2'],[0.25,'1/4'],[0.125,'1/8']].forEach(function(f){ const y=Y(n*f[0]), v=n*f[0]; ln(GX,y,GX+GW,y,f[0]===1?'#cbd5e1':'#e2e8f0',1,f[0]===1?null:[4,3]);
      tx(Number.isInteger(v)?String(v):v.toFixed(1),GX-6,y+4,11.5,'#334155','right',true); if(f[1]) tx(f[1],GX+GW-4,y-3,10.5,'#94a3b8','right',false); });
    tx('0',GX-6,GY+GH+4,11.5,'#334155','right',true);
    if(dice){ for(let k=0;k<=KMAX;k+=4){ ln(X(k),GY+GH,X(k),GY+GH+4,'#64748b',1); tx(String(k),X(k),GY+GH+16,11.5,'#334155','center',true); }
      for(let j=1;j<=3;j++){ const x=X(DHALF*j); ln(x,GY,x,GY+GH,'#fca5a5',1,[3,3]); } tx('約3.8回ごとに半分',X(DHALF)+4,GY+GH-6,10.5,'#dc2626','left',true);
      tx('サイコロをふった回数（回）',GX+GW/2,GY+GH+34,11.5,'#475569','center',false);
    } else { let wmax=0; for(let k=1;k<=TMAX;k++) wmax=Math.max(wmax,tw(trim1(nu.T*k)+nu.u,10,false)); const every=wmax>GW/TMAX-5?2:1;
      for(let k=0;k<=TMAX;k++){ ln(X(k),GY,X(k),GY+GH+4,k?'#eef2f7':'#64748b',1); ln(X(k),GY+GH,X(k),GY+GH+4,'#64748b',1); tx(String(k),X(k),GY+GH+16,11.5,'#334155','center',true);
        if(k&&(k%every===(every===2?1:0))) tx(trim1(nu.T*k)+nu.u,X(k),GY+GH+29,10,'#0e7490','center',false); }
      tx('時間（上：半減期の何倍か／下：実際の時間）',GX+GW/2,GY+GH+44,11,'#475569','center',false); }
    ctx.strokeStyle='#64748b'; ctx.lineWidth=1.4; ctx.beginPath(); ctx.moveTo(GX,GY); ctx.lineTo(GX,GY+GH); ctx.lineTo(GX+GW,GY+GH); ctx.stroke();
    if(D.theory){ ctx.strokeStyle='#f97316'; ctx.lineWidth=2; ctx.setLineDash([6,4]); ctx.beginPath(); for(let k=0;k<=100;k++){ const t=xm*k/100, v=dice?n*Math.pow(5/6,t):n*Math.pow(0.5,t); if(k) ctx.lineTo(X(t),Y(v)); else ctx.moveTo(X(t),Y(v)); } ctx.stroke(); ctx.setLineDash([]); }
    ctx.strokeStyle='#2563eb'; ctx.lineWidth=2.4; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(X(0),Y(n));
    if(dice){ D.dice.hist.forEach(function(h){ ctx.lineTo(X(h[0]),Y(h[1])); }); ctx.stroke(); D.dice.hist.forEach(function(h){ circ(X(h[0]),Y(h[1]),3); ctx.fillStyle='#2563eb'; ctx.fill(); }); }
    else { for(let k=0;k<D.ptr;k++){ const t=D.life[D.order[k]]; ctx.lineTo(X(t),Y(n-k)); ctx.lineTo(X(t),Y(n-k-1)); } ctx.lineTo(X(D.t),Y(n-D.ptr)); ctx.stroke();
      ln(X(D.t),GY,X(D.t),GY+GH,'rgba(37,99,235,.35)',1.2,[2,3]); circ(X(D.t),Y(n-D.ptr),4.5); ctx.fillStyle='#2563eb'; ctx.fill(); ctx.strokeStyle='#fff'; ctx.lineWidth=1.5; ctx.stroke(); }
    const lx=GX+GW-142, ly=GY+8; ctx.fillStyle='rgba(255,255,255,.92)'; rr(lx,ly,136,D.theory?58:22,6); ctx.fill(); ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1; ctx.stroke();
    ln(lx+8,ly+11,lx+30,ly+11,'#2563eb',2.4); tx('このシミュの結果',lx+36,ly+15,11,'#1e3a8a','left',true);
    if(D.theory){ ln(lx+8,ly+29,lx+30,ly+29,'#f97316',2,[6,4]); tx('理論の曲線',lx+36,ly+33,11,'#c2410c','left',true);
      const b=dice?'N＝N₀×(5/6)':'N＝N₀×(1/2)', e=dice?'n':'t/T'; tx(b,lx+10,ly+51,11.5,'#c2410c','left',true); tx(e,lx+11+tw(b,11.5,true),ly+45,9,'#c2410c','left',true); } }
  function drawDecay(){ ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H); const dice=isDice(), nu=NUC[D.nuc], n=N0(), left=leftN();
    ctx.fillStyle='#fff'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(10,6,W-20,36,10); ctx.fill(); ctx.stroke();
    if(dice) fit('サイコロ100個のモデル実験：1回ふるごとに、1の目が出たサイコロを取りのぞく',W/2,30,13.5,'#0f172a','center',true,W-44);
    else fit(nu.name+'｜半減期 '+hl(nu)+'｜出す放射線：'+nu.rays.map(function(r){ return r+'線'; }).join('・')+'｜こわれた後：'+nu.to,W/2,30,13.5,'#0f172a','center',true,W-44);
    drawBox(); drawGraph();
    const ly=362;
    if(dice){ die(24,ly-4,15,4,false,1); tx('のこっているサイコロ',36,ly,12,'#334155','left',true); die(178,ly-4,15,1,true,1); tx('1の目が出た → 取りのぞく（こわれた原子核にあたる）',190,ly,12,'#b91c1c','left',true); }
    else { circ(22,ly-4,6); ctx.fillStyle='#fbbf24'; ctx.fill(); ctx.strokeStyle='#b45309'; ctx.lineWidth=1; ctx.stroke(); tx('こわれる前の原子核',32,ly,12,'#334155','left',true);
      circ(158,ly-4,5); ctx.fillStyle='#475569'; ctx.fill(); tx('こわれた後の原子核',168,ly,12,'#334155','left',true);
      let x=300; nu.rays.forEach(function(r){ const k=RK[r]; glyph(k,x+(k==='g'?22:8),ly-4,1,0,k==='a'?4.4:3.6,false,T*6); x+=k==='g'?28:18; tx(r+'線',x,ly,12,RC[k],'left',true); x+=tw(r+'線',12,true)+16; }); }
    let l1, l2;
    if(dice){ const dc=D.dice, th=100*Math.pow(5/6,dc.k); l1='ふった回数 '+dc.k+'回｜のこり '+left+'個｜理論値 '+th.toFixed(1)+'個（100×(5/6)の'+dc.k+'乗）';
      l2=dc.k===0?'「1回ふる」か「自動でふる」をおす。どのサイコロで1の目が出るかは、ふってみないとわからない':dc.phase==='show'?(dc.k+1)+'回目：'+dc.last+'個で1の目が出た（のこりの約6分の1）。赤いサイコロを取りのぞく':'毎回、のこりの約6分の1がへる。約3.8回ふるごとに、のこりはほぼ半分になる'; }
    else { const th=n*Math.pow(0.5,D.t); l1='経過時間 '+fmtEl(D.t*nu.T,nu)+'（半減期の'+D.t.toFixed(2)+'倍）｜のこり '+left+'個｜理論値 '+th.toFixed(1)+'個';
      l2=D.t<=0?'「スタート」をおすと、原子核が1個ずつ、確率にしたがってこわれていく（放射線を出して別の原子核に変わる）':D.t>=TMAX?'半減期の6倍の時間がたつと、のこりは はじめの約64分の1（1/2を6回かける）':'どの原子核がいつこわれるかは決まっていない。それでも全体では、半減期ごとにほぼ半分になる'; }
    info(374,l1,l2);
    if(dice){ tx('※ サイコロの目は毎回ランダムなので、くり返すたびに結果は少しずつ変わります。1個1個がいつ取りのぞかれるかは',W/2,446,11,'#64748b','center',false);
      tx('わからなくても、全体では決まった割合でへっていく点が、原子核の崩壊と同じです（理論値：(5/6)ⁿ＝1/2 となる n は約3.8）。',W/2,462,11,'#64748b','center',false); }
    else { tx('※ 原子核の数は、実際よりはるかに少なくしています。数が少ないほど、理論の曲線からのずれ（ばらつき）が',W/2,446,11,'#64748b','center',false);
      tx('大きく見えます。こわれた後の原子核が、さらに放射線を出して変わっていく場合もあります（ここでは1回目だけ）。',W/2,462,11,'#64748b','center',false); } }

  // ================= ② 種類と透過力 =================
  const LY=[106,182,258,334];
  const RAY=[{k:'a',name:'α線',sub:'ヘリウムの原子核',v:150,iv:0.22},{k:'b',name:'β線',sub:'電子',v:290,iv:0.13},{k:'g',name:'γ線・X線',sub:'電磁波',v:370,iv:0.13},{k:'n',name:'中性子線',sub:'中性子',v:230,iv:0.17}];
  const SH=[{name:'紙',x:204,w:8},{name:'アルミニウムの板',x:292,w:14},{name:'鉛や鉄の厚い板',x:384,w:42},{name:'水・コンクリート',x:482,w:66}];
  // 止まる割合（めやす）：α線は紙で止まる／β線はアルミニウムなどのうすい金属板で止まる／γ線・X線は鉛や鉄の厚い板で弱まる／中性子線は水やコンクリートで弱まる
  const STOP=[[1,1,1,1],[0,1,1,1],[0,0,0.88,0.45],[0,0,0,0.88]];
  const DETX=590;
  const Pm={on:[true,true,true,true],ps:[],acc:[0,0,0,0],run:true,lamp:[0,0,0,0],fx:[]};
  function passFate(ri){ for(let k=0;k<4;k++){ if(!Pm.on[k]) continue; const s=STOP[ri][k]; if(s>0&&Math.random()<s){ const sh=SH[k], f=ri===0?0:(ri===1?(k===1?rnd(0.15,0.9):rnd(0.03,0.2)):rnd(0.08,0.95)); return sh.x+1.5+f*(sh.w-2); } } return null; }
  function passRes(ri){ let p=1, full=-1; const part=[]; for(let k=0;k<4;k++){ if(!Pm.on[k]) continue; const s=STOP[ri][k]; if(s>=1){ full=k; p=0; break; } if(s>0){ part.push(k); p*=1-s; } } return {p:p,full:full,part:part}; }
  function passWord(ri){ const r=passRes(ri); if(r.full>=0) return SH[r.full].name+'で止まる'; if(r.part.length) return r.part.map(function(k){ return SH[k].name; }).join('と')+'で弱まる'; return '通りぬける'; }
  function passClear(){ Pm.ps=[]; Pm.fx=[]; Pm.lamp=[0,0,0,0]; }
  function passStep(dt){ if(!Pm.run) return;
    for(let ri=0;ri<4;ri++){ Pm.acc[ri]+=dt; if(Pm.acc[ri]>=RAY[ri].iv){ Pm.acc[ri]-=RAY[ri].iv; Pm.ps.push({ri:ri,x:128,y:LY[ri]+rnd(-13,13),stop:passFate(ri),ph:rnd(0,6)}); } Pm.lamp[ri]=Math.max(0,Pm.lamp[ri]-dt*5); }
    Pm.ps.forEach(function(p){ const r=RAY[p.ri]; let v=r.v; if(p.ri===3&&Pm.on[3]&&p.x>SH[3].x&&p.x<SH[3].x+SH[3].w){ v*=0.55; p.y=clamp(p.y+rnd(-1,1)*150*dt,LY[3]-24,LY[3]+24); }
      p.x+=v*dt; p.ph+=dt*22; if(p.stop!=null&&p.x>=p.stop){ p.dead=1; Pm.fx.push({x:p.stop,y:p.y,t:0,k:r.k}); } else if(p.x>=DETX){ p.dead=1; Pm.lamp[p.ri]=1; } });
    Pm.ps=Pm.ps.filter(function(p){ return !p.dead; }); Pm.fx.forEach(function(f){ f.t+=dt; }); Pm.fx=Pm.fx.filter(function(f){ return f.t<0.3; }); }
  function drawShield(k){ const sh=SH[k], y0=64, h=312, on=Pm.on[k];
    if(!on){ ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.3; ctx.setLineDash([5,4]); ctx.strokeRect(sh.x,y0,sh.w,h); ctx.setLineDash([]); return; }
    if(k===0){ ctx.fillStyle='#fffdf5'; ctx.fillRect(sh.x,y0,sh.w,h); ctx.strokeStyle='#a8a29e'; ctx.lineWidth=1.2; ctx.strokeRect(sh.x,y0,sh.w,h); }
    else if(k===1){ const g=ctx.createLinearGradient(sh.x,0,sh.x+sh.w,0); g.addColorStop(0,'#e5e7eb'); g.addColorStop(.5,'#f8fafc'); g.addColorStop(1,'#9ca3af'); ctx.fillStyle=g; ctx.fillRect(sh.x,y0,sh.w,h); ctx.strokeStyle='#6b7280'; ctx.lineWidth=1.2; ctx.strokeRect(sh.x,y0,sh.w,h); }
    else if(k===2){ const g=ctx.createLinearGradient(sh.x,0,sh.x+sh.w,0); g.addColorStop(0,'#64748b'); g.addColorStop(.35,'#94a3b8'); g.addColorStop(1,'#475569'); ctx.fillStyle=g; ctx.fillRect(sh.x,y0,sh.w,h); ctx.strokeStyle='#1e293b'; ctx.lineWidth=1.4; ctx.strokeRect(sh.x,y0,sh.w,h); }
    else { ctx.fillStyle='rgba(125,211,252,.42)'; ctx.fillRect(sh.x,y0,sh.w,h); ctx.strokeStyle='#0284c7'; ctx.lineWidth=1.4; ctx.strokeRect(sh.x,y0,sh.w,h);
      ctx.strokeStyle='rgba(2,132,199,.5)'; ctx.lineWidth=1; for(let j=0;j<5;j++){ ctx.beginPath(); for(let i=0;i<=12;i++){ const xx=sh.x+2+(sh.w-4)*i/12, yy=y0+30+j*62+Math.sin(i*1.1+T*2+j)*2.2; if(i) ctx.lineTo(xx,yy); else ctx.moveTo(xx,yy); } ctx.stroke(); } } }
  function drawPass(){ ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H);
    info(6,'放射線は種類によって、物を通りぬける力（透過力）がちがう',null);
    for(let ri=0;ri<4;ri++){ ln(126,LY[ri],DETX,LY[ri],'#e2e8f0',1,[3,5]); }
    for(let k=0;k<4;k++){ drawShield(k); const sh=SH[k]; fit(sh.name+(Pm.on[k]?'':'（なし）'),sh.x+sh.w/2,57,12,Pm.on[k]?'#0f172a':'#94a3b8','center',true,96); }
    Pm.ps.forEach(function(p){ const r=RAY[p.ri]; glyph(r.k,p.x,p.y,1,0,r.k==='a'?6.5:r.k==='b'?4.8:r.k==='g'?5:5.8,false,p.ph); });
    Pm.fx.forEach(function(f){ ctx.globalAlpha=1-f.t/0.3; ctx.strokeStyle=RC[f.k]; ctx.lineWidth=1.8; ctx.beginPath(); for(let j=0;j<5;j++){ const a=j*1.26+0.4, r1=3+f.t*14, r2=7+f.t*30; ctx.moveTo(f.x+Math.cos(a)*r1,f.y+Math.sin(a)*r1); ctx.lineTo(f.x+Math.cos(a)*r2,f.y+Math.sin(a)*r2); } ctx.stroke(); ctx.globalAlpha=1; });
    for(let ri=0;ri<4;ri++){ const r=RAY[ri], y=LY[ri], res=passRes(ri);
      ctx.fillStyle='#fff'; ctx.strokeStyle=RC[r.k]; ctx.lineWidth=1.6; rr(10,y-27,114,54,9); ctx.fill(); ctx.stroke(); tx(r.name,20,y-3,15,RC[r.k],'left',true); tx(r.sub,20,y+15,11,'#64748b','left',false);
      ctx.fillStyle=RC[r.k]; ctx.beginPath(); ctx.moveTo(124,y-7); ctx.lineTo(132,y); ctx.lineTo(124,y+7); ctx.closePath(); ctx.fill();
      const lit=Pm.lamp[ri]; ctx.fillStyle='#1e293b'; rr(DETX,y-22,40,36,6); ctx.fill(); circ(DETX+20,y-4,9); ctx.fillStyle=lit>0.05?'rgba(250,204,21,'+(0.35+0.65*lit)+')':'#475569'; ctx.fill(); if(lit>0.05){ circ(DETX+20,y-4,9+lit*7); ctx.strokeStyle='rgba(250,204,21,'+lit*0.7+')'; ctx.lineWidth=2; ctx.stroke(); }
      const wd=res.p>=1?'とどく':res.p<=0?'とどかない':'少しとどく'; tx(wd,DETX+20,y+28,11,res.p>=1?'#b45309':res.p<=0?'#64748b':'#0e7490','center',true);
      if(res.full>=0){ const sh=SH[res.full]; tag('止まる',sh.x+sh.w+7,y-13,11,RC[r.k],null,'left'); }
      res.part.forEach(function(k){ const sh=SH[k]; if(k===3) tag('弱まる',sh.x+sh.w/2,y-13,11,RC[r.k],null,'center'); else tag('弱まる',sh.x+sh.w+7,y-13,11,RC[r.k],null,'left'); }); }
    tx('測定器',DETX+20,57,11.5,'#334155','center',true);
    const all=Pm.on[0]&&Pm.on[1]&&Pm.on[2]&&Pm.on[3], none=!Pm.on[0]&&!Pm.on[1]&&!Pm.on[2]&&!Pm.on[3];
    info(388,all?'α線は紙で、β線はアルミニウムなどのうすい金属板で止まる':none?'さえぎる物がないと、4種類とも測定器までとどく':'置く物を変えて、どの放射線が止まるか・弱まるかを比べよう',
      all?'γ線・X線は鉛や厚い鉄の板で、中性子線は水やコンクリートなど水素をふくむ物で弱まる':none?'ただし実際のα線は、空気中でも数cmしか進めない。点線のわくをタップすると、しゃへい物を置けます':'図の中のしゃへい物をタップすると、置く・取りのぞくを切りかえられます');
    tx('※ しゃへい物はタップで置く・取るを切りかえ。止まる・弱まる割合は、物の厚さや放射線のエネルギーで変わります。',W/2,458,11,'#64748b','center',false);
    tx('図の粒の数・大きさ・通りぬける割合はめやすです。',W/2,473,11,'#64748b','center',false); }

  // ================= ③ 距離・時間・しゃへい =================
  const SX=64, SY=146, PXC=8.6, R0=40, AUTO=[10,20,30,40];
  const QX=58, QY=286, QW=262, QH=116;
  const G3={d:20,plates:0,tm:10,meas:false,mt:0,count:0,shown:null,rec:[],bg:[],hits:[],fx:[],nx:0.05,nb:0.05,bgAcc:0,flash:0,auto:false,ai:0,mv:0};
  function dX(){ return SX+G3.d*PXC; }
  function rel(){ return 100/(G3.d*G3.d)*Math.pow(0.5,G3.plates); }
  function expo(l){ return l>1e-9?-Math.log(1-Math.random())/l:1e9; }
  function plateX(j){ return 98+j*11; }
  function distRearm(){ G3.hits=[]; G3.nx=expo(R0*rel()); G3.nb=expo(R0*100/(G3.d*G3.d)-R0*rel()); }
  function setDist(d,keep){ d=clamp(Math.round(d),10,60); if(d===G3.d) return; G3.d=d; $('distR').value=d; const l=$('distRL'); if(l) l.textContent=d+' cm'; if(G3.meas&&!keep){ G3.meas=false; G3.shown=null; } distRearm(); }
  function startMeas(){ G3.meas=true; G3.mt=0; G3.count=0; G3.shown=null; }
  function endMeas(){ G3.meas=false; const r={d:G3.d,p:G3.plates,tm:G3.tm,c:G3.count}; G3.rec.unshift(r); if(G3.rec.length>5) G3.rec.pop(); G3.shown=r; }
  function refRec(r){ for(let i=0;i<G3.rec.length;i++){ const q=G3.rec[i]; if(q.d===10&&q.p===0&&q.c>0) return (r.c/r.tm)/(q.c/q.tm); } return null; }
  function distStep(dt){
    G3.bgAcc+=dt*95; while(G3.bgAcc>=1){ G3.bgAcc-=1; let ux=0,uy=0,uz=0,ok=false,g=0; while(!ok&&g++<8){ uz=rnd(-1,1); const a=rnd(0,PI2), q=Math.sqrt(1-uz*uz); ux=q*Math.cos(a); uy=q*Math.sin(a); ok=!(ux>0&&Math.abs(uy)<ux*0.42&&Math.abs(uz)<0.5); } if(ok) G3.bg.push({ux:ux,uy:uy,uz:uz,r:15}); }
    G3.bg.forEach(function(p){ p.r+=300*dt; }); G3.bg=G3.bg.filter(function(p){ const x=SX+p.ux*p.r, y=SY+p.uy*p.r; return x>0&&x<W&&y>40&&y<250; });
    const lam=R0*rel(), lb=R0*100/(G3.d*G3.d)-lam, L=dX()-SX;
    G3.nx-=dt; while(G3.nx<=0){ G3.hits.push({s:0,y1:SY+rnd(-20,20),kind:1}); G3.nx+=expo(lam); }
    if(lb>1e-6){ G3.nb-=dt; while(G3.nb<=0){ const u=Math.random()*(1-Math.pow(0.5,G3.plates)); let j=0, acc=0; for(j=0;j<G3.plates;j++){ acc+=Math.pow(0.5,j+1); if(u<acc) break; } G3.hits.push({s:0,y1:SY+rnd(-20,20),kind:0,pl:Math.min(j,G3.plates-1)}); G3.nb+=expo(lb); } }
    G3.hits.forEach(function(h){ h.s+=430*dt; const end=h.kind?L:plateX(h.pl)+3-SX; if(h.s>=end){ h.dead=1; if(h.kind){ G3.flash=1; if(G3.meas) G3.count++; G3.fx.push({x:dX(),y:h.y1,t:0}); } else { G3.fx.push({x:SX+end,y:SY+(h.y1-SY)*end/L,t:0,b:1}); } } });
    G3.hits=G3.hits.filter(function(h){ return !h.dead; }); G3.fx.forEach(function(f){ f.t+=dt; }); G3.fx=G3.fx.filter(function(f){ return f.t<0.25; }); G3.flash=Math.max(0,G3.flash-dt*7);
    if(G3.meas){ G3.mt+=dt; if(G3.mt>=G3.tm){ endMeas(); if(G3.auto){ G3.ai++; if(G3.ai>=AUTO.length){ G3.auto=false; } } syncUI(); } }
    else if(G3.auto){ const tgt=AUTO[G3.ai]; if(G3.d!==tgt){ G3.mv+=dt*26; while(G3.mv>=1&&G3.d!==tgt){ G3.mv-=1; setDist(G3.d+(tgt>G3.d?1:-1),true); } } else { G3.mv=0; startMeas(); } } }
  function relTxt(r){ if(r>=0.995) return '1倍（同じ）'; const inv=1/r; return '約'+(Math.abs(inv-Math.round(inv))<0.05?num(inv):inv.toFixed(1))+'分の1'; }
  function drawDist(){ ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H); const r=rel(), k=G3.d/10, x=dX();
    info(6,'距離 '+G3.d+' cm（10 cmの'+trim1(k)+'倍）・しゃへい板 '+G3.plates+'枚 → 受ける量は「10 cm・板なし」の '+relTxt(r),null);
    ctx.fillStyle='#fff'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(8,44,624,204,10); ctx.fill(); ctx.stroke();
    ctx.save(); rr(8,44,624,204,10); ctx.clip();
    ctx.fillStyle='rgba(250,204,21,.13)'; ctx.beginPath(); ctx.moveTo(SX,SY); ctx.lineTo(x,SY-22); ctx.lineTo(x,SY+22); ctx.closePath(); ctx.fill();
    G3.bg.forEach(function(p){ const px=SX+p.ux*p.r, py=SY+p.uy*p.r; ctx.strokeStyle='rgba(217,119,6,'+(0.14+0.5*(1-Math.abs(p.uz)))+')'; ctx.lineWidth=1.8; ctx.beginPath(); ctx.moveTo(px-p.ux*9,py-p.uy*9); ctx.lineTo(px,py); ctx.stroke(); });
    const L=x-SX; G3.hits.forEach(function(h){ const px=SX+h.s, py=SY+(h.y1-SY)*h.s/L; ctx.strokeStyle=h.kind?'#ea580c':'rgba(234,88,12,.55)'; ctx.lineWidth=2.6; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(px-12,py-(h.y1-SY)*12/L); ctx.lineTo(px,py); ctx.stroke(); ctx.lineCap='butt'; });
    G3.fx.forEach(function(f){ ctx.globalAlpha=1-f.t/0.25; circ(f.x,f.y,3+f.t*(f.b?26:40)); ctx.strokeStyle=f.b?'#64748b':'#facc15'; ctx.lineWidth=2; ctx.stroke(); ctx.globalAlpha=1; });
    ctx.restore();
    // ものさし
    ln(SX,222,SX+60*PXC,222,'#64748b',1.4); for(let c=0;c<=60;c+=5){ const xx=SX+c*PXC; ln(xx,222,xx,c%10?227:231,'#64748b',1.2); if(c%10===0) tx(c+(c===60?' cm':''),xx,243,11,'#475569','center',false); }
    // しゃへい板
    for(let j=0;j<G3.plates;j++){ const px=plateX(j), g=ctx.createLinearGradient(px,0,px+7,0); g.addColorStop(0,'#64748b'); g.addColorStop(1,'#334155'); ctx.fillStyle=g; ctx.fillRect(px,SY-46,7,92); ctx.strokeStyle='#0f172a'; ctx.lineWidth=1; ctx.strokeRect(px,SY-46,7,92); }
    if(G3.plates) tx('板'+G3.plates+'枚',plateX(0)+G3.plates*5.5-2,SY+60,11,'#334155','center',true);
    // 線源
    const gr=ctx.createRadialGradient(SX,SY,2,SX,SY,30); gr.addColorStop(0,'rgba(250,204,21,.55)'); gr.addColorStop(1,'rgba(250,204,21,0)'); ctx.fillStyle=gr; circ(SX,SY,30+2*Math.sin(T*5)); ctx.fill();
    circ(SX,SY,12); ctx.fillStyle='#facc15'; ctx.fill(); ctx.strokeStyle='#92400e'; ctx.lineWidth=2; ctx.stroke(); circ(SX,SY,3.5); ctx.fillStyle='#92400e'; ctx.fill();
    tx('線源',SX,SY-22,12,'#92400e','center',true); tx('（γ線）',SX,SY+34,11,'#92400e','center',false);
    // 測定器
    ctx.fillStyle='#334155'; rr(x,SY-27,40,54,6); ctx.fill(); ctx.fillStyle=G3.flash>0.05?'rgba(250,204,21,'+(0.4+0.6*G3.flash)+')':'#5eead4'; ctx.fillRect(x,SY-22,6,44); circ(x+24,SY-10,7); ctx.fillStyle=G3.flash>0.05?'#fde047':'#64748b'; ctx.fill();
    tx('測定器',x+20,SY+44,11.5,'#334155','center',true); ctx.strokeStyle='#0e7490'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(x+12,SY+56); ctx.lineTo(x+4,SY+60); ctx.lineTo(x+12,SY+64); ctx.moveTo(x+28,SY+56); ctx.lineTo(x+36,SY+60); ctx.lineTo(x+28,SY+64); ctx.stroke();
    const cx=clamp(x+20,70,W-70), disp=G3.meas?'カウント '+G3.count+'回':G3.shown?'結果 '+G3.shown.c+'回':'カウント —';
    ctx.fillStyle='#0f172a'; rr(cx-58,SY-71,116,G3.meas?42:26,7); ctx.fill(); tx(disp,cx,SY-53,13.5,'#a7f3d0','center',true);
    if(G3.meas){ tx('のこり '+Math.max(0,G3.tm-G3.mt).toFixed(1)+'秒',cx,SY-36,11,'#e2e8f0','center',false); ctx.fillStyle='#34d399'; ctx.fillRect(cx-58,SY-31.5,116*clamp(G3.mt/G3.tm,0,1),2.5); }
    tag('出す側：放射能の強さ〔ベクレル Bq〕',16,64,11,'#92400e','#fef3c7','left'); tag('受ける側：吸収線量〔グレイ Gy〕・人への影響〔シーベルト Sv〕',W-16,64,11,'#0f766e','#ccfbf1','right');
    // グラフ
    const X=function(d){ return QX+QW*(d-5)/55; }, Y=function(v){ return QY+QH*(1-v/1.08); };
    tx('受ける量（10 cm・板なしを1とする）',QX-42,QY-10,12,'#0f172a','left',true);
    ctx.fillStyle='#fff'; ctx.fillRect(QX,QY,QW,QH); [1,0.25].forEach(function(v){ ln(QX,Y(v),QX+QW,Y(v),'#e2e8f0',1,[4,3]); });
    tx('1',QX-6,Y(1)+4,11.5,'#334155','right',true); tx('1/4',QX-6,Y(0.25)+4,11.5,'#334155','right',true); tx('0',QX-6,QY+QH+4,11.5,'#334155','right',true);
    for(let d=10;d<=60;d+=10){ ln(X(d),QY+QH,X(d),QY+QH+4,'#64748b',1); tx(String(d),X(d),QY+QH+16,11.5,'#334155','center',true); }
    tx('線源からの距離（cm）',QX+QW/2,QY+QH+33,11.5,'#475569','center',false);
    ctx.strokeStyle='#64748b'; ctx.lineWidth=1.4; ctx.beginPath(); ctx.moveTo(QX,QY); ctx.lineTo(QX,QY+QH); ctx.lineTo(QX+QW,QY+QH); ctx.stroke();
    ctx.strokeStyle='#f97316'; ctx.lineWidth=2; ctx.setLineDash([6,4]); ctx.beginPath(); for(let d=10;d<=60;d+=1){ const v=100/(d*d); if(d>10) ctx.lineTo(X(d),Y(v)); else ctx.moveTo(X(d),Y(v)); } ctx.stroke(); ctx.setLineDash([]);
    [[20,'1/4'],[30,'1/9'],[40,'1/16']].forEach(function(q){ const v=100/(q[0]*q[0]); circ(X(q[0]),Y(v),3); ctx.fillStyle='#f97316'; ctx.fill(); tx(q[1],X(q[0])+5,Y(v)-7,11,'#c2410c','left',true); });
    tx('理論：距離の2乗に反比例',QX+QW-6,QY+16,11,'#c2410c','right',true);
    G3.rec.forEach(function(q){ const v=refRec(q); if(v==null) return; circ(X(q.d),Y(Math.min(1.06,v)),4.2); ctx.fillStyle=q.p?'#64748b':'#2563eb'; ctx.fill(); ctx.strokeStyle='#fff'; ctx.lineWidth=1.2; ctx.stroke(); });
    ln(X(G3.d),QY,X(G3.d),QY+QH,'rgba(220,38,38,.45)',1.2,[2,3]); circ(X(G3.d),Y(Math.min(1.06,r)),5); ctx.fillStyle='#dc2626'; ctx.fill(); ctx.strokeStyle='#fff'; ctx.lineWidth=1.5; ctx.stroke();
    // 記録
    const TX=344; tx('測定の記録（新しい順）',TX,QY-10,12,'#0f172a','left',true);
    ctx.fillStyle='#fff'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1; rr(TX,QY,286,QH,8); ctx.fill(); ctx.stroke();
    const col=[TX+8,TX+62,TX+112,TX+160,TX+218]; ['距離','板','時間','カウント','10 cmの'].forEach(function(s,i){ tx(s,col[i],QY+15,10.5,'#64748b','left',false); }); ln(TX+6,QY+20,TX+280,QY+20,'#e2e8f0',1);
    if(!G3.rec.length){ tx('「測定する」をおすと、ここに記録されます',TX+143,QY+58,11.5,'#94a3b8','center',false); tx('（先に 10 cm・板なしで測ると、比べやすい）',TX+143,QY+78,11,'#94a3b8','center',false); }
    G3.rec.forEach(function(q,i){ const y=QY+36+i*17.5, v=refRec(q), c=i===0?'#0f172a':'#475569'; tx(q.d+' cm',col[0],y,11.5,c,'left',i===0); tx(q.p+'枚',col[1],y,11.5,c,'left',i===0); tx(q.tm+'秒',col[2],y,11.5,c,'left',i===0); tx(q.c+'回',col[3],y,11.5,c,'left',true); tx(v==null?'—':v.toFixed(2)+'倍',col[4],y,11.5,q.p?'#64748b':'#2563eb','left',true); });
    tx('● 青：板なしの測定　● 灰：しゃへい板ありの測定　● 赤：いまの位置（理論）',W/2,451,11,'#475569','center',false);
    tx('※ 線源の強さは仮のものです。放射線が出るのは確率的なので、同じ条件でも数えた回数は毎回少しちがいます。',W/2,469,11,'#64748b','center',false); }

  // ================= ④ 身のまわりの放射線 =================
  // 年間の実効線量（mSv）：環境省「統一的な基礎資料（令和7年度版）」第2章「年間当たりの被ばく線量の比較」。日本の「宇宙」は航空機利用を含む
  const LIFE={jp:{name:'日本の平均',v:[0.31,0.33,0.47,0.99],med:2.6,ms:'2.6',tot:2.1},world:{name:'世界の平均',v:[0.39,0.48,1.26,0.29],med:0.60,ms:'0.60',tot:2.4}};
  const COMP=[{name:'宇宙から',col:'#7c3aed',d1:'宇宙から：地球にふりそそぐ宇宙線によるもの。高い所ほど多くなる',d2:'日本の平均 0.31 mSv（航空機の利用をふくむ）・世界の平均 0.39 mSv'},
    {name:'大地から',col:'#a16207',d1:'大地から：岩石や土、建物の材料にふくまれる放射性物質によるもの',d2:'日本の平均 0.33 mSv・世界の平均 0.48 mSv'},
    {name:'ラドン・トロン',col:'#0d9488',d1:'空気中のラドン・トロン：空気にまじった気体の放射性物質を吸いこむことによるもの',d2:'日本の平均 0.47 mSv・世界の平均 1.26 mSv（日本は世界の平均より少ない）'},
    {name:'食品から',col:'#ea580c',d1:'食品から：食べ物にふくまれるカリウム40や鉛210・ポロニウム210 などによるもの',d2:'日本の平均 0.99 mSv・世界の平均 0.29 mSv（日本は魚介類を多く食べるので多い）'},
    {name:'医療',col:'#64748b',d1:'医療：X線検査やCT検査などの放射線を使った検査によるもの（人工の放射線）',d2:'日本の平均 2.6 mSv・世界の平均 0.60 mSv'}];
  const PCX=168, GRD=306;
  const L4={area:'jp',med:false,sel:-1,sc:288/2.7,mf:0,ps:[],acc:[0,0,0,0,0],hit:[]};
  const BAR={jp:366,world:506,w:112,base:372};
  function lifeTarget(){ return L4.med?288/5.1:288/2.7; }
  function lifeSpawn(c){ let p;
    if(c===0) p={x:rnd(40,300),y:50,tx:PCX+rnd(-16,16),ty:rnd(172,282)};
    else if(c===1) p={x:rnd(40,300),y:392,tx:PCX+rnd(-16,16),ty:rnd(232,300)};
    else if(c===2) p={x:rnd(18,108),y:rnd(118,262),tx:PCX-3,ty:183};
    else if(c===3) p={x:266+rnd(-10,10),y:262,tx:PCX+3,ty:190};
    else p={x:246,y:158+rnd(-6,6),tx:PCX+rnd(-10,10),ty:rnd(212,246)};
    p.c=c; p.u=0; p.d=c===2?1.9:c===3?1.3:Math.hypot(p.tx-p.x,p.ty-p.y)/170; p.ph=rnd(0,6); L4.ps.push(p); }
  function lifeStep(dt){ L4.sc+=(lifeTarget()-L4.sc)*Math.min(1,dt*5); L4.mf+=((L4.med?1:0)-L4.mf)*Math.min(1,dt*5);
    const a=LIFE[L4.area]; for(let c=0;c<5;c++){ const v=c<4?a.v[c]:(L4.med?a.med:0); L4.acc[c]+=dt*v*12; while(L4.acc[c]>=1){ L4.acc[c]-=1; lifeSpawn(c); } }
    L4.ps.forEach(function(p){ p.u+=dt/p.d; }); L4.ps=L4.ps.filter(function(p){ return p.u<1; }); }
  function badge(c,x,y,l1,l2){ const co=COMP[c], w=Math.max(tw(l1,11.5,true),tw(l2,12,true))+18, sel=L4.sel===c; ctx.fillStyle=sel?co.col:'rgba(255,255,255,.95)'; ctx.strokeStyle=co.col; ctx.lineWidth=1.6; rr(x-w/2,y-17,w,36,8); ctx.fill(); ctx.stroke();
    tx(l1,x,y-3,11.5,sel?'#fff':co.col,'center',true); tx(l2,x,y+13,12,sel?'#fff':'#0f172a','center',true); co.box=[x-w/2,y-17,w,36]; }
  function drawLife(){ ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H); const a=LIFE[L4.area];
    info(6,'身のまわりの放射線（自然放射線）から1年間に受ける量：'+a.name+' 約'+a.tot.toFixed(1)+' mSv（ミリシーベルト）',null);
    // 左：場面
    ctx.save(); rr(10,46,316,350,10); ctx.clip();
    const sky=ctx.createLinearGradient(0,46,0,GRD); sky.addColorStop(0,'#1e1b4b'); sky.addColorStop(.3,'#60a5fa'); sky.addColorStop(1,'#e0f2fe'); ctx.fillStyle=sky; ctx.fillRect(10,46,316,GRD-46);
    for(let i=0;i<14;i++){ const sx=20+((i*83)%300), sy=50+((i*37)%34); ctx.fillStyle='rgba(255,255,255,'+(0.5+0.4*Math.sin(T*2+i))+')'; ctx.fillRect(sx,sy,1.8,1.8); }
    ctx.fillStyle='#a8a29e'; ctx.fillRect(10,GRD,316,90); ctx.fillStyle='#78716c'; for(let i=0;i<9;i++){ ctx.beginPath(); ctx.ellipse(28+i*36+((i*17)%9),GRD+26+((i*29)%44),11+(i%3)*4,6+(i%2)*3,0,0,PI2); ctx.fill(); } ctx.fillStyle='#65a30d'; ctx.fillRect(10,GRD-3,316,6);
    // 食べ物（茶わんと魚）・検査の機械
    ctx.fillStyle='#fff'; ctx.strokeStyle='#9a3412'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.arc(256,268,15,0,Math.PI); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.fillStyle='#fef3c7'; ctx.beginPath(); ctx.arc(256,268,13,Math.PI,PI2); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#fb923c'; ctx.beginPath(); ctx.ellipse(288,266,12,6,0,0,PI2); ctx.fill(); ctx.beginPath(); ctx.moveTo(298,266); ctx.lineTo(308,259); ctx.lineTo(308,273); ctx.closePath(); ctx.fill(); circ(282,264,1.3); ctx.fillStyle='#1e293b'; ctx.fill();
    if(L4.mf>0.03){ ctx.globalAlpha=L4.mf; ctx.fillStyle='#e2e8f0'; ctx.strokeStyle='#475569'; ctx.lineWidth=1.5; rr(252,142,44,32,5); ctx.fill(); ctx.stroke(); ctx.fillStyle='#475569'; ctx.fillRect(244,152,8,12); tx('X線',274,163,11,'#334155','center',true); ctx.globalAlpha=1; }
    // 人
    ctx.fillStyle='#475569'; rr(PCX-17,268,14,40,5); ctx.fill(); rr(PCX+3,268,14,40,5); ctx.fill();
    ctx.fillStyle='#38bdf8'; rr(PCX-23,200,46,76,12); ctx.fill(); ctx.strokeStyle='#38bdf8'; ctx.lineWidth=9; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(PCX-22,210); ctx.lineTo(PCX-36,250); ctx.moveTo(PCX+22,210); ctx.lineTo(PCX+36,250); ctx.stroke(); ctx.lineCap='butt';
    circ(PCX,178,20); ctx.fillStyle='#fde3cc'; ctx.fill(); ctx.strokeStyle='#d6a57c'; ctx.lineWidth=1.5; ctx.stroke(); ctx.fillStyle='#1f2937'; circ(PCX-7,175,2.2); ctx.fill(); circ(PCX+7,175,2.2); ctx.fill(); ctx.strokeStyle='#9a3412'; ctx.lineWidth=1.6; ctx.beginPath(); ctx.arc(PCX,182,7,Math.PI*0.2,Math.PI*0.8); ctx.stroke();
    ctx.fillStyle='#4a3020'; ctx.beginPath(); ctx.arc(PCX,174,20.5,Math.PI*1.05,Math.PI*1.95); ctx.quadraticCurveTo(PCX,160,PCX-19.5,170); ctx.fill();
    // 粒
    L4.ps.forEach(function(p){ const co=COMP[p.c], u=p.u, al=(L4.sel<0||L4.sel===p.c?1:0.18)*Math.min(1,u*8)*Math.min(1,(1-u)*5); ctx.globalAlpha=al;
      if(p.c===2){ const x=p.x+(p.tx-p.x)*u*u+Math.sin(p.ph+u*9)*8*(1-u), y=p.y+(p.ty-p.y)*u*u+Math.cos(p.ph+u*7)*6*(1-u); circ(x,y,3); ctx.fillStyle=co.col; ctx.fill(); }
      else if(p.c===3){ const x=p.x+(p.tx-p.x)*u, y=p.y+(p.ty-p.y)*u-Math.sin(Math.PI*u)*26; circ(x,y,3.4); ctx.fillStyle=co.col; ctx.fill(); }
      else { const x=p.x+(p.tx-p.x)*u, y=p.y+(p.ty-p.y)*u, l=Math.hypot(p.tx-p.x,p.ty-p.y)||1, ux=(p.tx-p.x)/l, uy=(p.ty-p.y)/l; ctx.strokeStyle=p.c===0?'#e9d5ff':co.col; ctx.lineWidth=2.2; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(x-ux*13,y-uy*13); ctx.lineTo(x,y); ctx.stroke(); ctx.lineCap='butt'; } });
    ctx.globalAlpha=1; ctx.restore();
    ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(10,46,316,350,10); ctx.stroke();
    const f2=function(v){ return v.toFixed(2)+' mSv'; };
    badge(0,PCX,70,'宇宙から',f2(a.v[0])); badge(1,PCX,372,'大地から',f2(a.v[1])); badge(2,92,130,'空気中のラドン・トロン',f2(a.v[2])); badge(3,272,306,'食品から',f2(a.v[3]));
    if(L4.med) badge(4,262,116,'医療（検査など）',a.ms+' mSv'); else COMP[4].box=null;
    // 右：積み上げ棒
    const sc=L4.sc, base=BAR.base, top=base-288; tx('1年間に受ける量（mSv）',342,62,12,'#0f172a','left',true);
    const stepv=L4.med?1:0.5; for(let v=0;v<=(L4.med?5:2.5)+1e-9;v+=stepv){ const y=base-v*sc; if(y<top-2) break; ln(360,y,628,y,v?'#e2e8f0':'#64748b',v?1:1.4,v?[3,3]:null); tx(String(Math.round(v*10)/10),356,y+4,11,'#475569','right',false); }
    COMP.forEach(function(c){ c.seg=[]; });
    ['jp','world'].forEach(function(key){ const q=LIFE[key], x=BAR[key], on=L4.area===key; let y=base;
      for(let c=0;c<5;c++){ const v=c<4?q.v[c]:q.med*L4.mf; if(v<=0.001) continue; const h=v*sc, co=COMP[c]; y-=h; const al=(on?1:0.6)*(L4.sel<0||L4.sel===c?1:0.35); ctx.globalAlpha=al; ctx.fillStyle=co.col; ctx.fillRect(x,y,BAR.w,h); ctx.globalAlpha=1; ctx.strokeStyle='#fff'; ctx.lineWidth=1; ctx.strokeRect(x,y,BAR.w,h);
        if(c===4){ ctx.save(); ctx.beginPath(); ctx.rect(x,y,BAR.w,h); ctx.clip(); ctx.strokeStyle='rgba(255,255,255,.28)'; ctx.lineWidth=2; for(let s=-h;s<BAR.w;s+=10){ ctx.beginPath(); ctx.moveTo(x+s,y+h); ctx.lineTo(x+s+h,y); ctx.stroke(); } ctx.restore(); }
        if(h>=13) fit(co.name+' '+(c<4?q.v[c].toFixed(2):q.ms),x+BAR.w/2,y+h/2+4,11,al<0.5?'#334155':'#fff','center',true,BAR.w-6); co.seg.push([x,y,BAR.w,h,key]); }
      const lab=L4.mf>0.5?'自然 '+q.tot.toFixed(1)+'＋医療 '+q.ms:'自然放射線 計 '+q.tot.toFixed(1); fit(lab,x+BAR.w/2,y-7,11.5,'#0f172a','center',true,BAR.w+22);
      if(on){ ctx.strokeStyle='#0e7490'; ctx.lineWidth=2.5; ctx.strokeRect(x-3,y-3,BAR.w+6,base-y+6); }
      ctx.fillStyle=on?'#0e7490':'#fff'; ctx.strokeStyle='#0e7490'; ctx.lineWidth=1.4; rr(x+8,base+8,BAR.w-16,22,11); ctx.fill(); ctx.stroke(); tx(q.name,x+BAR.w/2,base+23.5,12,on?'#fff':'#0e7490','center',true); });
    let l1, l2; if(L4.sel>=0){ l1=COMP[L4.sel].d1; l2=COMP[L4.sel].d2; }
    else if(L4.med){ l1='医療（X線検査など）で受ける量を加えると、'+a.name+'は '+a.tot.toFixed(1)+'＋'+a.ms+'＝約'+(a.tot+a.med).toFixed(1)+' mSv'; l2='自然の放射線も、検査などの人工の放射線も、同じシーベルト（Sv）という単位で比べられる'; }
    else { l1='自然放射線は、日本の平均が 約2.1 mSv、世界の平均が 約2.4 mSv（1年間）'; l2='日本は食品からが多く、ラドン・トロンからは少ない。棒や図の中の札をタップすると説明が出ます'; }
    info(404,l1,l2);
    tx('出典：環境省「放射線による健康影響等に関する統一的な基礎資料（令和7年度版）」｜1 mSv ＝ 1000分の1 Sv',W/2,472,10.5,'#64748b','center',false); }

  // ================= 共通 =================
  function tick(dt){ T+=dt; if(mode==='decay') decayStep(dt); else if(mode==='pass') passStep(dt); else if(mode==='dist') distStep(dt); else lifeStep(dt); }
  function draw(){ ctx.clearRect(0,0,W,H); if(mode==='decay') drawDecay(); else if(mode==='pass') drawPass(); else if(mode==='dist') drawDist(); else drawLife(); }
  function setK(id,k){ const el=$(id); if(el&&el.parentNode){ const kk=el.parentNode.querySelector('.k'); if(kk) kk.textContent=k; } }
  function st4(a){ for(let i=0;i<4;i++){ setK('s'+(i+1),a[i][0]); setStat('s'+(i+1),a[i][1]); } }
  function upd(){
    if(mode==='decay'){ const nu=NUC[D.nuc], n=N0(), left=leftN();
      if(isDice()){ const dc=D.dice; st4([['ふった回数',dc.k+'回'],['のこっているサイコロ',left+'個（'+left+'%）'],['理論値 100×(5/6)ⁿ',(100*Math.pow(5/6,dc.k)).toFixed(1)+'個'],['半分になるまでの回数','約3.8回']]);
        setShare('【半減期のモデル実験】サイコロ100個を'+dc.k+'回ふって、1の目が出たものを取りのぞくと、のこりは'+left+'個（理論値'+(100*Math.pow(5/6,dc.k)).toFixed(1)+'個）。約3.8回ごとに半分になる｜シミュラボ'); }
      else { st4([['経過時間（半減期の何倍か）',fmtEl(D.t*nu.T,nu)+'（'+D.t.toFixed(2)+'倍）'],['のこっている原子核',left+'個（'+(left/n*100).toFixed(1)+'%）'],['理論値 N₀×(1/2)^(t/T)',(n*Math.pow(0.5,D.t)).toFixed(1)+'個'],['放射能の強さ（はじめを100%）',(left/n*100).toFixed(1)+'%']]);
        setShare('【半減期】'+nu.name+'（半減期'+hl(nu)+'）の原子核'+n+'個は、'+fmtEl(D.t*nu.T,nu)+'後に'+left+'個（理論値'+(n*Math.pow(0.5,D.t)).toFixed(1)+'個）。半減期ごとに半分になる｜シミュラボ'); } }
    else if(mode==='pass'){ st4([['α線',passWord(0)],['β線',passWord(1)],['γ線・X線',passWord(2)],['中性子線',passWord(3)]]);
      setShare('【放射線の透過力】α線は紙で、β線はアルミニウムなどのうすい金属板で止まる。γ線・X線は鉛や厚い鉄の板、中性子線は水やコンクリートで弱まる｜シミュラボ'); }
    else if(mode==='dist'){ const r=rel();
      st4([['線源からの距離',G3.d+' cm（10 cmの'+trim1(G3.d/10)+'倍）'],['受ける量（10 cm・板なしを1）',relTxt(r)+(r<0.995?'（'+r.toFixed(3)+'倍）':'')],['カウント',G3.meas?G3.count+'回（測定中）':G3.shown?G3.shown.c+'回（'+G3.shown.tm+'秒間）':'まだ測定していない'],['1秒あたりの平均（理論）',(R0*r).toFixed(1)+'回']]);
      setShare('【放射線と距離】線源からの距離を2倍にすると受ける量は約4分の1、3倍で約9分の1（距離の2乗に反比例）。いま'+G3.d+' cmで「10 cm」の'+relTxt(r)+'｜シミュラボ'); }
    else { const a=LIFE[L4.area]; let mi=0; for(let c=1;c<4;c++) if(a.v[c]>a.v[mi]) mi=c;
      st4([[a.name+'（自然放射線）','約'+a.tot.toFixed(1)+' mSv／年'],['いちばん多い内わけ',COMP[mi].name+' '+a.v[mi].toFixed(2)+' mSv'],[L4.area==='jp'?'世界の平均（自然放射線）':'日本の平均（自然放射線）','約'+LIFE[L4.area==='jp'?'world':'jp'].tot.toFixed(1)+' mSv／年'],['医療（検査など）',a.ms+' mSv／年']]);
      setShare('【身のまわりの放射線】自然放射線から1年間に受ける量は、日本の平均で約2.1 mSv（食品0.99・ラドンなど0.47・大地0.33・宇宙0.31）、世界の平均で約2.4 mSv｜シミュラボ'); } }
  function showF(id,on){ const el=$(id).closest('.field'); if(el) el.style.display=on?'':'none'; }
  function syncUI(){ document.querySelectorAll('.hk-tabs button').forEach(function(b){ b.classList.toggle('on',b.dataset.m===mode); });
    showF('nucSel',mode==='decay'); showF('nSel',mode==='decay'&&!isDice()); showF('spdSel',mode==='decay'); showF('thSel',mode==='decay'); showF('shSel',mode==='pass'); showF('distR',mode==='dist'); showF('plateSel',mode==='dist'); showF('timeSel',mode==='dist');
    const b1=$('b1'), b2=$('b2'), b3=$('b3'); b2.style.display=''; b3.style.display='';
    if(mode==='decay'){ if(isDice()){ b1.textContent=D.dice.auto?'⏸ 止める':'▶ 自動でふる'; b3.textContent='🎲 1回ふる'; } else { b1.textContent=D.run?'⏸ 一時停止':(D.t>=TMAX?'▶ もう一度':'▶ スタート'); b3.textContent='⏭ 次の半減期まで進める'; } b2.textContent='⏮ はじめから'; }
    else if(mode==='pass'){ b1.textContent=Pm.run?'⏸ 止める':'▶ 動かす'; b2.textContent='⏮ 4つとも置く'; b3.style.display='none'; }
    else if(mode==='dist'){ b1.textContent=G3.meas&&!G3.auto?'■ 測定をやめる':'▶ 測定する（'+G3.tm+'秒）'; b2.textContent=G3.auto?'■ 自動測定をやめる':'▶ 10→20→30→40 cm を自動で測定'; b3.textContent='🗑 記録を消す'; }
    else { b1.textContent=L4.area==='jp'?'🌏 世界の平均を見る':'🗾 日本の平均を見る'; b2.textContent=L4.med?'医療をはずす（自然放射線だけ）':'🏥 医療（検査など）も加える'; b3.style.display='none'; }
    upd(); }
  function setMode(m){ if(['decay','pass','dist','life'].indexOf(m)<0) return; mode=m; drag=null; D.run=false; D.dice.auto=false; G3.auto=false; if(G3.meas){ G3.meas=false; } syncUI(); }
  function shPreset(v){ if(v==='mix') return; if(v==='all') Pm.on=[true,true,true,true]; else if(v==='none') Pm.on=[false,false,false,false]; else { const k=+v; Pm.on=[k===0,k===1,k===2,k===3]; } passClear(); }
  document.querySelectorAll('.hk-tabs button').forEach(function(b){ b.addEventListener('click',function(){ setMode(b.dataset.m); }); });
  $('nucSel').addEventListener('change',function(e){ D.nuc=e.target.value; decayReset(); syncUI(); });
  $('nSel').addEventListener('change',function(e){ D.n=+e.target.value; decayReset(); syncUI(); });
  $('spdSel').addEventListener('change',function(e){ D.spd=+e.target.value; });
  $('thSel').addEventListener('change',function(e){ D.theory=e.target.value==='1'; });
  $('shSel').addEventListener('change',function(e){ shPreset(e.target.value); upd(); });
  $('distR').addEventListener('input',function(e){ G3.auto=false; setDist(+e.target.value); syncUI(); });
  $('plateSel').addEventListener('change',function(e){ G3.plates=+e.target.value; G3.auto=false; if(G3.meas){ G3.meas=false; G3.shown=null; } distRearm(); syncUI(); });
  $('timeSel').addEventListener('change',function(e){ G3.tm=+e.target.value; G3.auto=false; if(G3.meas){ G3.meas=false; G3.shown=null; } syncUI(); });
  $('b1').addEventListener('click',function(){
    if(mode==='decay'){ if(isDice()){ const dc=D.dice; if(dc.auto){ dc.auto=false; } else { if(dc.left<=0||dc.k>=KMAX) decayReset(); D.dice.auto=true; } } else { if(D.run){ D.run=false; } else { if(D.t>=TMAX) decayReset(); D.goal=TMAX; D.run=true; } } }
    else if(mode==='pass'){ Pm.run=!Pm.run; }
    else if(mode==='dist'){ if(G3.meas&&!G3.auto){ G3.meas=false; G3.shown=null; } else { G3.auto=false; startMeas(); } }
    else { L4.area=L4.area==='jp'?'world':'jp'; }
    syncUI(); });
  $('b2').addEventListener('click',function(){
    if(mode==='decay'){ decayReset(); }
    else if(mode==='pass'){ shPreset('all'); $('shSel').value='all'; Pm.run=true; }
    else if(mode==='dist'){ if(G3.auto){ G3.auto=false; G3.meas=false; } else { G3.meas=false; G3.shown=null; G3.auto=true; G3.ai=0; G3.mv=0; } }
    else { L4.med=!L4.med; if(!L4.med&&L4.sel===4) L4.sel=-1; }
    syncUI(); });
  $('b3').addEventListener('click',function(){
    if(mode==='decay'){ if(isDice()){ D.dice.auto=false; if(D.dice.left<=0||D.dice.k>=KMAX) decayReset(); diceThrow(); } else { if(D.t>=TMAX) decayReset(); D.goal=Math.min(TMAX,Math.floor(D.t+1e-6)+1); D.run=true; } }
    else if(mode==='dist'){ G3.rec=[]; G3.shown=null; }
    syncUI(); });
  function inBox(b,x,y){ return b&&x>=b[0]&&x<=b[0]+b[2]&&y>=b[1]&&y<=b[1]+b[3]; }
  cv.addEventListener('pointerdown',function(e){ const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr; drag={x:x,y:y,moved:0,det:false}; try{ cv.setPointerCapture(e.pointerId); }catch(_){ }
    if(mode==='dist'&&y>50&&y<250&&Math.abs(x-(dX()+20))<46){ drag.det=true; G3.auto=false; syncUI(); } });
  cv.addEventListener('pointermove',function(e){ if(!drag) return; const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr; drag.moved+=Math.abs(x-drag.x)+Math.abs(y-drag.y); drag.x=x; drag.y=y;
    if(mode==='dist'&&drag.det){ const d0=G3.d; setDist((x-20-SX)/PXC); if(G3.d!==d0) syncUI(); } });
  function pup(){ if(!drag) return; const tap=drag.moved<8, x=drag.x, y=drag.y; drag=null; if(!tap) return;
    if(mode==='pass'){ for(let k=0;k<4;k++){ const sh=SH[k]; if(y>44&&y<380&&x>sh.x-18&&x<sh.x+sh.w+18){ Pm.on[k]=!Pm.on[k]; passClear(); const all=Pm.on.every(function(v){ return v; }), none=Pm.on.every(function(v){ return !v; }), cnt=Pm.on.filter(function(v){ return v; }).length; $('shSel').value=all?'all':none?'none':cnt===1?String(Pm.on.indexOf(true)):'mix'; upd(); break; } } }
    else if(mode==='life'){ let hit=-1; for(let c=0;c<5;c++){ if(inBox(COMP[c].box,x,y)) hit=c; (COMP[c].seg||[]).forEach(function(s){ if(inBox(s,x,y)){ hit=c; L4.area=s[4]; } }); }
      if(hit<0){ ['jp','world'].forEach(function(key){ if(x>=BAR[key]&&x<=BAR[key]+BAR.w&&y>BAR.base&&y<BAR.base+34) L4.area=key; }); L4.sel=-1; } else { L4.sel=L4.sel===hit?-1:hit; } syncUI(); }
    else if(mode==='decay'&&x>BX&&x<BX+BS&&y>BY&&y<BY+BS){ if(isDice()){ D.dice.auto=false; diceThrow(); } else if(D.t<TMAX){ D.run=!D.run; D.goal=TMAX; } syncUI(); } }
  cv.addEventListener('pointerup',pup); cv.addEventListener('pointercancel',function(){ drag=null; });
  function loop(t){ const dt=Math.min(0.05,(t-(lastT||t))/1000); lastT=t; tick(dt); draw(); if(t-lastStat>250){ lastStat=t; upd(); } requestAnimationFrame(loop); }
  decayReset(); distRearm(); syncUI(); draw(); requestAnimationFrame(loop);
  // 確認用：step＝内部時間を進めて描き直す／set＝場面や設定の変更（知らないキーは無視）／s＝現在の状態
  window.__t={
    step:function(sec){ let r=sec; while(r>1e-9){ const d=Math.min(1/60,r); tick(d); r-=d; } draw(); upd(); },
    set:function(o){ o=o||{};
      if(o.mode) setMode(o.mode);
      if(o.nuc&&NUC[o.nuc]){ D.nuc=o.nuc; $('nucSel').value=o.nuc; decayReset(); }
      if(o.n&&[10,20,30].indexOf(+o.n)>=0){ D.n=+o.n; $('nSel').value=String(D.n); decayReset(); }
      if(o.speed){ D.spd=+o.speed; } if(o.theory!=null){ D.theory=!!o.theory; $('thSel').value=D.theory?'1':'0'; }
      if(o.t!=null&&!isDice()){ setTime(+o.t); D.run=false; }
      if(o.throws!=null&&isDice()){ decayReset(); for(let i=0;i<Math.min(KMAX,+o.throws);i++){ if(D.dice.left<=0) break; diceResolve(); diceRemove(false); } }
      if(o.run!=null){ if(isDice()) D.dice.auto=!!o.run; else { D.run=!!o.run; D.goal=TMAX; } }
      if(o.shields){ if(Array.isArray(o.shields)){ for(let k=0;k<4;k++) Pm.on[k]=!!o.shields[k]; passClear(); } else { shPreset(String(o.shields)); $('shSel').value=String(o.shields); } }
      if(o.flow!=null) Pm.run=!!o.flow;
      if(o.plates!=null){ G3.plates=clamp(Math.round(+o.plates),0,3); $('plateSel').value=String(G3.plates); distRearm(); }
      if(o.tm!=null&&[5,10,20,30].indexOf(+o.tm)>=0){ G3.tm=+o.tm; $('timeSel').value=String(G3.tm); }
      if(o.d!=null) setDist(+o.d);
      if(o.measure){ startMeas(); } if(o.auto!=null){ G3.auto=!!o.auto; G3.ai=0; G3.mv=0; if(G3.auto){ G3.meas=false; G3.shown=null; } }
      if(o.clear){ G3.rec=[]; G3.shown=null; }
      if(o.area&&LIFE[o.area]) L4.area=o.area; if(o.med!=null) L4.med=!!o.med; if(o.sel!=null) L4.sel=clamp(Math.round(+o.sel),-1,4);
      if(o.settle){ L4.sc=lifeTarget(); L4.mf=L4.med?1:0; }
      syncUI(); draw(); },
    get s(){ const n=N0(); return {mode:mode,T:T,
      decay:{nuc:D.nuc,name:NUC[D.nuc].name,half:NUC[D.nuc].T,unit:NUC[D.nuc].u,n0:n,t:D.t,left:leftN(),theory:isDice()?100*Math.pow(5/6,D.dice.k):n*Math.pow(0.5,D.t),run:D.run,throws:D.dice.k,phase:D.dice.phase,parts:D.parts.length,diceHalf:DHALF},
      pass:{on:Pm.on.slice(),word:[0,1,2,3].map(passWord),p:[0,1,2,3].map(function(i){ return passRes(i).p; }),flying:Pm.ps.length},
      dist:{d:G3.d,plates:G3.plates,tm:G3.tm,rel:rel(),rate:R0*rel(),meas:G3.meas,mt:G3.mt,count:G3.count,rec:G3.rec.slice(),auto:G3.auto},
      life:{area:L4.area,med:L4.med,sel:L4.sel,v:LIFE[L4.area].v.slice(),sum:LIFE[L4.area].v.reduce(function(a,b){ return a+b; },0),tot:LIFE[L4.area].tot,medv:LIFE[L4.area].med,flying:L4.ps.length} }; } };
'''

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>放射性物質の原子核は、放射線を出して別の原子核に変わります（<b>原子核の崩壊</b>。壊変ともいいます）。1個の原子核がいつこわれるかは確率で決まっていて予想できませんが、たくさん集まると、<b>決まった時間ごとに数が半分になる</b>という規則性が現れます。この時間が<b>半減期</b>です。放射線にはα線・β線・γ線・X線・中性子線などの種類があり、物を通りぬける力（<b>透過力</b>）がちがいます。また、線源からはなれるほど、受ける放射線の量は小さくなります。</p>
<p>単元：中学校 第1分野（3）電流とその利用「静電気と電流」（放射線の性質と利用。中学2年）、（7）科学技術と人間「エネルギーとエネルギー資源」（放射線。中学3年）。高等学校 物理基礎（2）「エネルギーとその利用」（放射線の種類と性質、半減期、放射線に関する単位）、物理（4）原子「原子と原子核」（原子核の崩壊、半減期）。4つの場面をタブで切りかえて確かめます。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：「④ 身のまわりの放射線」で、放射線は宇宙・大地・空気・食べ物など自然界にもあることを確かめます。続けて「② 種類と透過力」で、紙・アルミニウムの板・鉛の板・水をタップして置きかえ、どの放射線が止まるかを予想させてから動かします。</li>
<li><b>展開</b>：「① 半減期」で、原子核の数を100個・400個・900個と変えて、グラフが理論の曲線にどれくらい重なるかを比べます。「サイコロ（モデル実験）」を選ぶと、教室で行う「サイコロをふって1の目が出たら取りのぞく」実験と同じ考え方で確かめられます。実験の前の予想にも、実験のあとの結果の整理にも使えます。</li>
<li><b>まとめ</b>：「③ 距離・時間・しゃへい」で、測定器を10 cm・20 cm・30 cm・40 cmに置いてカウントを比べ、受ける量が距離の2乗に反比例することを確かめます。単位（ベクレル・グレイ・シーベルト）の使い分けも、この場面の図で整理できます。</li>
</ul>
<p>生徒への問いの例</p>
<ol>
<li>ヨウ素131（半減期8日）が400個あります。24日後には、およそ何個のこっていると考えられますか。シミュレーションの結果とくらべましょう。</li>
<li>α線・β線・γ線のうち、紙を通りぬけ、アルミニウムの板で止まるのはどれですか。</li>
<li>線源からの距離を10 cmから30 cmにすると、測定器のカウントはおよそ何分の1になりますか。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>放射線・放射性物質・放射能</h3>
<p>放射線を出す物質を<b>放射性物質</b>、放射線を出す能力を<b>放射能</b>といいます。電球にたとえると、電球が放射性物質、光が放射線、光を出す能力が放射能にあたります。放射線には、物質を通りぬける性質（<b>透過性</b>）や、原子から電子をはじき飛ばす性質（電離作用）があり、レントゲン撮影などの医療、物をこわさずに中を調べる検査、農業や工業などで利用されています。</p>
<h3>半減期</h3>
<p>放射性物質の原子核は不安定で、放射線を出して別の原子核に変わります。もとの原子核の数が半分になるまでの時間を<b>半減期</b>といい、放射性物質の種類ごとに決まっています。はじめの数を N₀、半減期を T とすると、時間 t がたったあとにのこっている数 N は、次の式で表されます。</p>
''' + P("<b>N ＝ N₀ ×（1/2）<sup>t/T</sup></b>　半減期の1倍の時間で 1/2、2倍で 1/4、3倍で 1/8 になります。放射能の強さ（1秒間にこわれる原子核の数）も、のこっている数に比例して、同じ割合で小さくなります。") + T(
    [["1倍", "1/2（50%）", "8日", "30年", "5,730年"],
     ["2倍", "1/4（25%）", "16日", "60年", "11,460年"],
     ["3倍", "1/8（12.5%）", "24日", "90年", "17,190年"],
     ["4倍", "1/16（6.25%）", "32日", "120年", "22,920年"],
     ["10倍", "1/1024（約0.1%）", "80日", "300年", "57,300年"]],
    ["たった時間（半減期の何倍か）", "のこる割合", "ヨウ素131", "セシウム137", "炭素14"]) + '''
<p>問い1の答え：24日は半減期8日の3倍なので、400×（1/2）³＝<b>50個</b>です。シミュレーションでは50個ちょうどにならないことがあります。1個1個の原子核がこわれるかどうかは確率で決まるためで、数が多いほど理論の値に近づきます。</p>
''' + T([["ラドン222", "α線・γ線", "3.8日", "自然"],
         ["ヨウ素131", "β線・γ線", "8日", "人工"],
         ["セシウム134", "β線・γ線", "2.1年", "人工"],
         ["トリチウム（水素3）", "β線", "12.3年", "自然・人工"],
         ["セシウム137", "β線・γ線", "30年", "人工"],
         ["炭素14", "β線", "5,730年", "自然"],
         ["カリウム40", "β線・γ線", "13億年", "自然"],
         ["ウラン238", "α線・γ線", "45億年", "自然"]],
        ["放射性物質", "出す放射線", "半減期", "自然・人工"]) + N(
    "半減期と出す放射線は、環境省「放射線による健康影響等に関する統一的な基礎資料（令和7年度版）」の表の値です。こわれたあとの原子核が、さらに放射線を出して次々に変わっていく場合もあります（ウラン238やラドン222など）。このシミュレーションでは、1回目の変化だけを扱っています。") + '''
<h3>サイコロのモデル実験</h3>
<p>サイコロをたくさん用意して一度にふり、1の目が出たサイコロを取りのぞきます。のこりをもう一度ふって、また1の目を取りのぞきます。これをくり返すと、のこりの数は1回ごとに約 5/6 倍になり、<b>約3.8回ごとに半分</b>になります（（5/6）ⁿ＝1/2 となる n は約3.8）。「どのサイコロで1の目が出るかはわからないが、全体としては決まった割合でへっていく」という点が、原子核の崩壊と同じです。</p>
<h3>放射線の種類と透過力</h3>
''' + T([["α線", "ヘリウムの原子核（陽子2個＋中性子2個）の流れ", "紙で止まる"],
         ["β線", "電子の流れ", "アルミニウムなどのうすい金属板で止まる"],
         ["γ線・X線", "電磁波（光のなかま）", "鉛や鉄の厚い板で弱まる"],
         ["中性子線", "中性子の流れ", "水やコンクリートなど、水素をふくむ物で弱まる"]],
        ["放射線", "正体", "さえぎる物"]) + '''
<p>α線は紙1枚で止まりますが、γ線やX線、中性子線は多くの物を通りぬけます。通りぬける力が大きい放射線ほど、さえぎるために厚い物や重い物が必要です。止まる・弱まる割合は、物の厚さや放射線のエネルギーによって変わります。</p>
<h3>距離・時間・しゃへい</h3>
<p>小さな線源から出た放射線は、四方八方に広がっていきます。そのため、同じ大きさの測定器に入る放射線の数は、<b>線源からの距離の2乗に反比例</b>します。距離を2倍にすると約 1/4、3倍にすると約 1/9、4倍にすると約 1/16 です。問い3の答えは「およそ9分の1」です。</p>
<p>体の外から受ける放射線の量を小さくするには、①線源から<b>はなれる（距離）</b>、②線源の近くにいる<b>時間を短くする（時間）</b>、③線源との間に<b>さえぎる物を置く（しゃへい）</b>の3つの方法があります。このシミュレーションの「しゃへい板」は、1枚で放射線が半分になる厚さの板として計算しています（2枚で1/4、3枚で1/8）。</p>
<h3>放射線に関する単位</h3>
''' + T([["ベクレル（Bq）", "放射能の強さ（放射線を出す側）", "1秒間に1個の原子核がこわれるとき 1 Bq"],
         ["グレイ（Gy）", "吸収線量（放射線を受ける側）", "物質1 kgあたりに吸収された放射線のエネルギー（1 Gy＝1 J/kg）"],
         ["シーベルト（Sv）", "人が受けた放射線の影響の大きさ", "放射線の種類や、受けた体の部分によるちがいを考えに入れて表す。1 mSv（ミリシーベルト）＝1000分の1 Sv"]],
        ["単位", "何を表すか", "説明"]) + '''
<h3>身のまわりの放射線</h3>
<p>放射線は、自然界にも存在します。宇宙からふりそそぐ宇宙線、大地の岩石や土にふくまれる放射性物質、空気中のラドンなど、食べ物にふくまれるカリウム40などから、わたしたちは日常的に放射線を受けています。これを<b>自然放射線</b>といいます。</p>
''' + T([["宇宙から", "0.31", "0.39"],
         ["大地から", "0.33", "0.48"],
         ["空気中のラドン・トロンから", "0.47", "1.26"],
         ["食品から", "0.99", "0.29"],
         ["自然放射線の合計", "<b>約2.1</b>", "<b>約2.4</b>"],
         ["（参考）医療での検査など", "2.6", "0.60"]],
        ["1年間に受ける量（mSv）", "日本の平均", "世界の平均"]) + N(
    "数値は、環境省「放射線による健康影響等に関する統一的な基礎資料（令和7年度版）」第2章「年間当たりの被ばく線量の比較」によります（もとのデータは国連科学委員会2008年報告、原子力安全研究協会「生活環境放射線（国民線量の算定）第3版 増補版」2024年）。日本の「宇宙から」は、航空機の利用で受ける量をふくみます。平均の値なので、住んでいる地域や生活のしかたによって一人一人ちがいます。") + '''
<h3>発展：炭素14で年代を調べる</h3>
<p>生きている植物や動物の体の中では、炭素14の割合がほぼ一定に保たれています。生物が死ぬと新しい炭素を取りこまなくなるので、炭素14は半減期5,730年でへっていきます。遺跡から出た木や骨にのこっている炭素14の割合を調べると、その生物が生きていた年代を求められます（放射年代測定）。たとえば、炭素14の割合がもとの 1/4 になっていれば、半減期の2倍の時間がたっているので、5,730×2＝<b>約11,460年前</b>です。「① 半減期」で炭素14を選ぶと、のこりの割合と年数の関係を確かめられます。</p>
''' + N("この図では、原子核や放射線の粒を、実際よりはるかに大きく、はるかに少ない数でかいています。「② 種類と透過力」の止まる・弱まる割合と、「③ 距離・時間・しゃへい」の線源の強さ（10 cmで1秒あたり平均40回）は、ちがいが見やすいように決めた仮の値です。実際の測定では、線源がなくても自然放射線によるカウントがあるので、その分を差し引いて考えます。") + '''

<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」第1分野（3）電流とその利用、（7）科学技術と人間（''' + A(MEXT_CHU, "中学校学習指導要領解説") + '''）</li>
<li>文部科学省「高等学校学習指導要領（平成30年告示）解説 理科編」物理基礎（2）エネルギーとその利用、物理（4）原子（''' + A(MEXT_KOU, "高等学校学習指導要領解説") + '''）</li>
<li>環境省「放射線による健康影響等に関する統一的な基礎資料（令和7年度版）」第1章 放射線の基礎知識（''' + A(ENV + "01-02-04.html", "自然由来・人工由来（半減期の表）") + '''、''' + A(ENV + "01-02-07.html", "半減期と放射能の減衰") + '''、''' + A(ENV + "01-03-08.html", "放射線の透過力") + '''）</li>
<li>環境省 同資料 第2章 放射線による被ばく（''' + A(ENV + "02-03-03.html", "単位間の関係") + '''、''' + A(ENV + "02-05-01.html", "自然・人工放射線からの被ばく線量") + '''）、第4章（''' + A(ENV + "04-03-01.html", "外部被ばくの低減三原則") + '''）</li>
<li>中学校理科の教科書（第2学年「電流とその利用」、第3学年「科学技術と人間」の放射線の項）、高等学校「物理基礎」「物理」の教科書（原子核の崩壊と半減期）</li>
</ul>
'''

sim(slug="hangenki", cat="rika", emoji="☢️", score=80,
    title="放射線と半減期のシミュレーター（原子核の崩壊・α線β線γ線の透過力・距離と線量）",
    title_tag="半減期と放射線のシミュレーター｜原子核の崩壊・α線β線γ線の透過力・距離の2乗に反比例・ベクレルとシーベルト（中学理科・高校物理）",
    meta_desc="たくさんの原子核が確率的にこわれて、半減期ごとに半分になるようすをグラフと理論の曲線で確かめる無料シミュレーター。α線・β線・γ線・中性子線の透過力、距離の2乗に反比例する関係、自然放射線の内わけ（日本と世界の平均）、ベクレル・グレイ・シーベルトも学べます。",
    og_title="放射線と半減期のシミュレーター（原子核の崩壊・透過力・距離と線量）",
    og_desc="原子核が確率的にこわれて、半減期ごとに半分になるようすをグラフで。α線・β線・γ線・中性子線の透過力、距離の2乗に反比例、自然放射線の内わけ、ベクレルとシーベルトまで。",
    card_desc="原子核が確率的にこわれて半減期ごとに半分に。α線・β線・γ線の透過力、距離と受ける量、自然放射線の内わけまで動きで。",
    lead="数百個の原子核が、確率にしたがって1個ずつこわれていくようすを見ながら、のこりの数のグラフを理論の曲線 N＝N₀×(1/2)^(t/T) と重ねて確かめられます。α線・β線・γ線・中性子線が紙やアルミニウム、鉛、水でどこまで止まるか、線源からはなれると受ける量がどう変わるか、身のまわりの自然放射線の内わけまで、4つの場面で学べます。",
    model="中2・中3 放射線／高校 原子核の崩壊と半減期",
    level="中学2年・3年、高校（物理基礎・物理）",
    unit="中学校 第1分野（3）電流とその利用（放射線の性質と利用）・（7）科学技術と人間（エネルギーとエネルギー資源）／高等学校 物理基礎 (2)様々な物理現象とエネルギーの利用 (ｴ)エネルギーとその利用・物理 (4)原子 (ｲ)原子と原子核 ㋑原子核",
    canvas=STAGE,
    controls=select("nucSel", "放射性物質（半減期）", [("I131", "ヨウ素131（8日）"), ("Rn222", "ラドン222（3.8日）"), ("Cs134", "セシウム134（2.1年）"), ("H3", "トリチウム（12.3年）"), ("Cs137", "セシウム137（30年）"), ("C14", "炭素14（5,730年）"), ("K40", "カリウム40（13億年）"), ("U238", "ウラン238（45億年）"), ("dice", "サイコロ（モデル実験）")])
           + select("nSel", "原子核の数", [("20", "400個"), ("10", "100個"), ("30", "900個")])
           + select("spdSel", "進む速さ", [("1", "ふつう"), ("0.5", "ゆっくり"), ("2", "はやい")])
           + select("thSel", "理論の曲線", [("1", "重ねて表示する"), ("0", "かくす（先に予想する）")])
           + select("shSel", "しゃへい物の置き方", [("all", "紙・アルミニウム・鉛・水を順に置く"), ("0", "紙だけ"), ("1", "アルミニウムの板だけ"), ("2", "鉛や鉄の厚い板だけ"), ("3", "水・コンクリートだけ"), ("none", "何も置かない"), ("mix", "（タップで選んだ組み合わせ）")])
           + slider("distR", "線源から測定器までの距離", 10, 60, 20, 1, "{v} cm")
           + select("plateSel", "しゃへい板（1枚で半分になる厚さ）", [("0", "置かない"), ("1", "1枚"), ("2", "2枚"), ("3", "3枚")])
           + select("timeSel", "測定する時間", [("10", "10秒"), ("5", "5秒"), ("20", "20秒"), ("30", "30秒")]),
    buttons=btn("b1", "▶ スタート", True) + btn("b2", "⏮ はじめから") + btn("b3", "⏭ 次の半減期まで進める"),
    stats=stats([("s1", "経過時間", True), ("s2", "のこっている原子核", False), ("s3", "理論値", False), ("s4", "放射能の強さ", False)]),
    legend="①は黄色い丸がこわれる前の原子核、灰色の丸がこわれた後の原子核です。赤と灰色の4つの玉はα線、青い点はβ線、波線はγ線・X線、灰色の玉は中性子線を表します。②はしゃへい物をタップして置きかえ、③は測定器を指でドラッグして動かせます。④は棒や札をタップすると説明が出ます。粒の大きさ・数・速さは、見やすいように実際と大きく変えています。",
    article=ARTICLE,
    faqs=[("半減期とは何ですか？", "放射性物質の原子核の数が、放射線を出して別の原子核に変わることで、もとの半分になるまでの時間です。放射性物質の種類ごとに決まっていて、ヨウ素131は約8日、セシウム137は約30年、炭素14は5,730年です。半減期の2倍の時間がたつと4分の1、3倍で8分の1になります。"),
          ("半減期の2倍の時間がたつと、放射性物質はなくなりますか？", "なくなりません。半減期ごとに「そのときのこっている数の半分」になるので、2倍の時間では 1/2×1/2＝1/4 がのこります。3倍で 1/8、10倍で 1/1024（約0.1%）です。"),
          ("α線・β線・γ線のちがいは何ですか？", "α線はヘリウムの原子核の流れ、β線は電子の流れ、γ線は電磁波です。通りぬける力（透過力）がちがい、α線は紙で、β線はアルミニウムなどのうすい金属板で止まります。γ線やX線は、鉛や鉄の厚い板で弱めることができます。"),
          ("ベクレルとシーベルトのちがいは何ですか？", "ベクレル（Bq）は放射性物質が放射線を出す能力（放射能）の強さを表す単位で、1秒間に1個の原子核がこわれるとき1 Bqです。シーベルト（Sv）は、人が放射線を受けたときの影響の大きさを表す単位です。物質が吸収した放射線のエネルギーは、グレイ（Gy）で表します。"),
          ("線源からの距離を2倍にすると、受ける放射線の量はどうなりますか？", "約4分の1になります。小さな線源から出た放射線は四方八方に広がるので、受ける量は距離の2乗に反比例します。距離を3倍にすると約9分の1、4倍にすると約16分の1です。"),
          ("放射線は自然界にもあるのですか？", "あります。宇宙からの宇宙線、大地の岩石や土、空気中のラドン、食べ物にふくまれるカリウム40などから出ています。環境省の資料では、自然放射線から1年間に受ける量は、日本の平均で約2.1ミリシーベルト、世界の平均で約2.4ミリシーベルトとされています。")],
    rel=[("seidenki-houden", "⚡", "静電気と放電のシミュレーター（電子の移動・電気の力・真空放電と電子線）"),
         ("denshi-haichi", "⚛️", "原子の構造と電子配置のシミュレーター（周期表・価電子・イオン）"),
         ("shuukihyou", "🧪", "さわれる周期表（電子配置が3Dで回る・温度で状態が変わる・発見の歴史）"),
         ("chisou", "⛏️", "地層のでき方シミュレーター"),
         ("solar-hatsuden", "🔋", "今日のソーラー発電シミュ")],
    js=JS)
