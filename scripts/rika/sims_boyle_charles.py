# -*- coding: utf-8 -*-
"""理科の授業向けシミュ（2026-12-03）気体の法則と気体分子の運動
   boyle-charles … 高校 化学（1）物質の状態と平衡 ア（ア）㋑気体の性質／物理（1）様々な運動 ア（オ）気体分子の運動
   ①ボイルの法則（温度一定：ピストンを押し引き → p–V グラフ）②シャルルの法則（圧力一定：加熱・冷却 → V–T グラフ・絶対零度）
   ③ボイル–シャルルの法則・気体の状態方程式（pV＝nRT の計算機）④気体分子の速さの分布（マクスウェル分布）
   定数：R＝8.31 J/(mol·K)＝8.31×10³ Pa·L/(mol·K)、0℃＝273 K、アボガドロ定数 6.02×10²³ /mol（高校教科書の値）
   圧力計の値は状態方程式で計算した値。分子の動きは数・大きさ・速さを縮めた模式（速さは絶対温度の平方根に比例）。"""
from common import slider, select, btn, stats, T, N, P

SIMS = []
def sim(**kw): SIMS.append(kw)

MEXT_KOU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1407074.htm"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)

STAGE = r'''
<style>
.bc-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.bc-tabs button{flex:1 1 auto;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 12px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink-2);cursor:pointer;min-height:40px;}
.bc-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
#s1,#s2,#s3,#s4{font-size:15.5px;line-height:1.4;}
.lab-ctl input[type=range]:disabled{opacity:.45;}
</style>
<div class="bc-tabs" role="tablist">
  <button type="button" data-m="boyle" class="on">① ボイルの法則</button>
  <button type="button" data-m="charles">② シャルルの法則</button>
  <button type="button" data-m="eos">③ 状態方程式</button>
  <button type="button" data-m="maxwell">④ 分子の速さの分布</button>
</div>
<canvas id="cv" class="lab light" width="640" height="480" aria-label="気体の法則のシミュレーション（図の中を指で上下にドラッグするとピストンを動かせます）"></canvas>
'''

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); const W=cv.width,H=cv.height; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
  // 定数（高校教科書の値）：気体定数 R、R を Pa·L/(mol·K) で表した値、アボガドロ定数、0℃の絶対温度、ボルツマン定数、窒素のモル質量〔kg/mol〕
  const PI2=Math.PI*2, R=8.31, RL=8.31e3, NA=6.02e23, T0=273, KB=R/NA, MN2=0.028;

  // ---- 文字（{^5}＝上つき、{_2}＝下つき） ----
  function segs(s){ const out=[], re=/\{([\^_])([^}]*)\}/g; let i=0, m; while((m=re.exec(s))){ if(m.index>i) out.push([s.slice(i,m.index),0]); out.push([m[2],m[1]==='^'?1:-1]); i=re.lastIndex; } if(i<s.length) out.push([s.slice(i),0]); return out; }
  function rtw(s,size,bold){ let w=0; segs(s).forEach(function(g){ ctx.font=(bold?'bold ':'')+(g[1]?size*0.7:size)+'px '+FF; w+=ctx.measureText(g[0]).width; }); return w; }
  function rt(s,x,y,size,col,align,bold,maxW){ s=String(s); let w=rtw(s,size,bold); if(maxW&&w>maxW){ size=size*maxW/w; w=rtw(s,size,bold); }
    let x0=align==='center'?x-w/2:align==='right'?x-w:x; ctx.fillStyle=col; ctx.textAlign='left';
    segs(s).forEach(function(g){ const fs=g[1]?size*0.7:size; ctx.font=(bold?'bold ':'')+fs+'px '+FF; ctx.fillText(g[0],x0,y-(g[1]>0?size*0.4:g[1]<0?-size*0.18:0)); x0+=ctx.measureText(g[0]).width; }); }
  function rr(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function circ(x,y,r){ ctx.beginPath(); ctx.arc(x,y,r,0,PI2); }
  function arrow(x1,y1,x2,y2,col,w,s){ const dx=x2-x1, dy=y2-y1, l=Math.hypot(dx,dy); if(l<2) return; const ux=dx/l, uy=dy/l; ctx.strokeStyle=col; ctx.lineWidth=w; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2-ux*s*1.3,y2-uy*s*1.3); ctx.stroke(); ctx.lineCap='butt';
    ctx.fillStyle=col; ctx.beginPath(); ctx.moveTo(x2,y2); ctx.lineTo(x2-ux*s*1.7-uy*s,y2-uy*s*1.7+ux*s); ctx.lineTo(x2-ux*s*1.7+uy*s,y2-uy*s*1.7-ux*s); ctx.closePath(); ctx.fill(); }
  function info(l1,l2){ ctx.fillStyle='rgba(255,255,255,.97)'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(10,6,W-20,52,10); ctx.fill(); ctx.stroke(); rt(l1,W/2,27,14,'#0f172a','center',true,W-40); rt(l2,W/2,47,12,'#475569','center',false,W-40); }

  // ---- 数の書き方 ----
  function sig3(x){ const a=Math.abs(x); return a>=100?x.toFixed(0):a>=10?x.toFixed(1):a>=1?x.toFixed(2):x.toFixed(3); }
  function trim5(p){ let s=(p/1e5).toFixed(3); if(s.charAt(s.length-1)==='0') s=s.slice(0,-1); return s; }
  function sciP(x,d){ let e=Math.floor(Math.log10(x)), m=x/Math.pow(10,e), ms=m.toFixed(d); if(parseFloat(ms)>=10){ e++; ms=(m/10).toFixed(d); } return [ms,e]; }
  const SUP={'-':'⁻','0':'⁰','1':'¹','2':'²','3':'³','4':'⁴','5':'⁵','6':'⁶','7':'⁷','8':'⁸','9':'⁹'};
  function sciU(x,d){ const a=sciP(x,d); return a[0]+'×10'+String(a[1]).split('').map(function(c){ return SUP[c]; }).join(''); }
  function sciC(x,d){ const a=sciP(x,d); return a[0]+'×10{^'+String(a[1]).replace('-','−')+'}'; }
  function pC(p,exact){ if(!(p>0)) return '0 Pa'; if(p>=1e6||p<1e4) return sciC(p,2)+' Pa'; return (exact?trim5(p):sig3(p/1e5))+'×10{^5} Pa'; }
  function pU(p,exact){ if(!(p>0)) return '0 Pa'; if(p>=1e6||p<1e4) return sciU(p,2)+' Pa'; return (exact?trim5(p):sig3(p/1e5))+'×10⁵ Pa'; }
  function tc(Tk){ return Math.round(Tk-T0); }
  function mns(v){ return String(v).replace('-','−'); }

  // ---- 速さの色（おそい＝青 → 速い＝赤） ----
  const STOPS=[[0,[37,99,235]],[0.35,[6,182,212]],[0.62,[245,158,11]],[1,[220,38,38]]], LN=40, LUT=[];
  for(let i=0;i<LN;i++){ const u=i/(LN-1); let k=0; while(k<STOPS.length-2&&u>STOPS[k+1][0]) k++; const a=STOPS[k], b=STOPS[k+1], f=clamp((u-a[0])/(b[0]-a[0]),0,1); LUT.push('rgb('+[0,1,2].map(function(j){ return Math.round(a[1][j]+(b[1][j]-a[1][j])*f); }).join(',')+')'); }

  // ================= 状態 =================
  let mode='boyle', TT=0, lastT=0, drag=null, lastStat=0;
  const NPM=120, RP=3.3, CX0=46, CX1=236, CYB=430, HPL=6.4, MB={x0:30,x1:250,y0:98,y1:404};
  const TCOL={273:'#2563eb',300:'#059669',400:'#d97706',546:'#dc2626'}, PCOL={101300:'#ea580c',202600:'#7c3aed'};
  const B={V:22.4,T:273,auto:false,ph:0,graph:'pv',pts:[],vis:{}};
  const C={t:0,p:101300,dir:0,axis:'c',pts:[]};
  const E={p:101300,V:22.4,T:273,n:1,solve:'V',pin:null,preset:'std'};
  const PRE={std:{solve:'V',p:101300,T:273,n:1}, r27:{solve:'V',p:1e5,T:300,n:1}, pres:{solve:'p',V:8.3,T:300,n:0.5}, temp:{solve:'T',p:1e5,V:16.6,n:0.5}, mol:{solve:'n',p:101300,V:5.6,T:273}};
  const GAS={H2:{n:'水素',f:'H{_2}',u:'H₂',M:2.0}, He:{n:'ヘリウム',f:'He',u:'He',M:4.0}, N2:{n:'窒素',f:'N{_2}',u:'N₂',M:28}, O2:{n:'酸素',f:'O{_2}',u:'O₂',M:32}, CO2:{n:'二酸化炭素',f:'CO{_2}',u:'CO₂',M:44}};
  const M={gas:'N2',T:300,keep:[],hist:null,xm:1500,same:-99};
  const P=[]; let KV=0.3, pT=273, pM=MN2, fx=[], rate=0, imp=0;

  function cur(){ if(mode==='boyle') return {p:RL*B.T/B.V,V:B.V,T:B.T,n:1};
    if(mode==='charles'){ const Tk=C.t+T0; return {p:C.p,V:RL*Tk/C.p,T:Tk,n:1}; }
    if(mode==='eos') return {p:E.p,V:E.V,T:E.T,n:E.n};
    return {p:0,V:0,T:M.T,n:0}; }
  function solveE(){ if(E.solve==='V') E.V=E.n*RL*E.T/E.p; else if(E.solve==='p') E.p=E.n*RL*E.T/E.V; else if(E.solve==='T') E.T=E.p*E.V/(E.n*RL); else E.n=E.p*E.V/(RL*E.T); }

  // ================= 分子（3方向の速度をもち、画面には2方向だけをかく） =================
  function box(){ if(mode==='maxwell') return MB; return {x0:CX0,x1:CX1,y0:CYB-clamp(cur().V,1.5,48)*HPL,y1:CYB}; }
  // 速度の各成分は、正規分布を等しい確率の区間に分けて1個ずつとる（個数が少なくても、平均の運動エネルギーが (3/2)kT からずれないようにするため）
  function ndinv(q){ const x=2*q-1, a=0.147, l=Math.log(1-x*x), t=2/(Math.PI*a)+l/2; return (x<0?-1:1)*Math.SQRT2*Math.sqrt(Math.sqrt(t*t-l/a)-t); }
  function strat(n,s){ if(n<2) return [Math.random()<0.5?-s:s]; const a=[]; let s2=0; for(let i=0;i<n;i++){ const v=ndinv((i+0.5)/n); a.push(v); s2+=v*v; }
    for(let i=n-1;i>0;i--){ const j=Math.floor(Math.random()*(i+1)), t=a[i]; a[i]=a[j]; a[j]=t; } const k=s/Math.sqrt(s2/n); return a.map(function(v){ return v*k; }); }
  function renorm(Tk,Mm){ const k=Math.sqrt((Tk/Mm)/(pT/pM)); P.forEach(function(p){ p.vx*=k; p.vy*=k; p.vz*=k; }); pT=Tk; pM=Mm; }
  function place(p,bx){ p.x=rnd(bx.x0,bx.x1); p.y=rnd(bx.y0,bx.y1); }
  function setN(Nn,Tk,Mm,bx){ while(P.length>Nn) P.pop(); while(P.length<Nn){ const p={x:0,y:0,vx:0,vy:0,vz:0}; place(p,bx); P.push(p); }
    const s=Math.sqrt(R*Tk/Mm), ax=strat(Nn,s), ay=strat(Nn,s), az=strat(Nn,s); P.forEach(function(p,i){ p.vx=ax[i]; p.vy=ay[i]; p.vz=az[i]; }); pT=Tk; pM=Mm; }
  function scatter(){ const bx=box(); P.forEach(function(p){ place(p,bx); }); }
  function want(){ if(mode==='maxwell') return {N:200,T:M.T,M:GAS[M.gas].M/1000,kv:0.15}; const s=cur(); return {N:clamp(Math.round(NPM*s.n),1,420),T:clamp(s.T,10,3000),M:MN2,kv:0.3}; }
  function syncP(){ const w=want(); KV=w.kv; if(P.length!==w.N) setN(w.N,w.T,w.M,box()); if(Math.abs(pT-w.T)>1e-9||pM!==w.M) renorm(w.T,w.M); }
  // ピストンに当たる回数と、ピストンが受ける力積（どちらも図の中の分子について）。初めの値は式から求めた期待値
  function rateExp(){ const w=want(), bx=box(), h=Math.max(8,bx.y1-bx.y0); return w.N*KV*Math.sqrt(R*w.T/w.M)*Math.sqrt(2/Math.PI)/(2*h); }
  function impExp(){ const w=want(), bx=box(), h=Math.max(8,bx.y1-bx.y0); return w.N*KV*(R*w.T/w.M)/h; }
  function resetRate(){ syncP(); rate=rateExp(); imp=impExp(); }
  function pstep(dt){ const bx=box(), n=P.length, D=RP*2, D2=D*D; let hits=0, isum=0;
    for(let i=0;i<n;i++){ const p=P[i]; p.x+=p.vx*KV*dt; p.y+=p.vy*KV*dt;
      if(p.x<bx.x0){ p.x=Math.min(bx.x1,2*bx.x0-p.x); if(p.vx<0) p.vx=-p.vx; } else if(p.x>bx.x1){ p.x=Math.max(bx.x0,2*bx.x1-p.x); if(p.vx>0) p.vx=-p.vx; }
      if(p.y>bx.y1){ p.y=Math.max(bx.y0,2*bx.y1-p.y); if(p.vy>0) p.vy=-p.vy; }
      if(p.y<bx.y0){ if(p.vy<0){ p.y=Math.min(bx.y1,2*bx.y0-p.y); hits++; isum+=-2*p.vy; p.vy=-p.vy; if(mode!=='maxwell'&&fx.length<80) fx.push({x:p.x,t:0}); }
        else p.y=bx.y0+Math.random()*Math.min(40,bx.y1-bx.y0); } }   // 下がってきたピストンに追いこされた分子は、ピストンのすぐ下に散らす（1列に固まらないように）
    // 分子どうしの衝突は④だけ（①〜③は理想気体として、分子の大きさを考えない）
    if(mode==='maxwell') for(let i=0;i<n;i++){ const a=P[i]; for(let j=i+1;j<n;j++){ const b=P[j], dx=a.x-b.x; if(dx>D||dx<-D) continue; const dy=a.y-b.y, d2=dx*dx+dy*dy; if(d2>=D2||d2<=0) continue;
        const gx=a.vx-b.vx, gy=a.vy-b.vy, gz=a.vz-b.vz; if(gx*dx+gy*dy>=0) continue;
        const g=Math.sqrt(gx*gx+gy*gy+gz*gz)/2, uz=rnd(-1,1), ph=rnd(0,PI2), sq=Math.sqrt(1-uz*uz); let ux=sq*Math.cos(ph), uy=sq*Math.sin(ph); if(ux*dx+uy*dy<0){ ux=-ux; uy=-uy; }
        const mx=(a.vx+b.vx)/2, my=(a.vy+b.vy)/2, mz=(a.vz+b.vz)/2; a.vx=mx+ux*g; a.vy=my+uy*g; a.vz=mz+uz*g; b.vx=mx-ux*g; b.vy=my-uy*g; b.vz=mz-uz*g; } }
    if(dt>0){ const k=1-Math.exp(-dt/clamp(30/Math.max(rateExp(),1),0.4,2)); rate+=(hits/dt-rate)*k; imp+=(isum/dt-imp)*k; }   // 30回ぶんほどの衝突でならす
    fx.forEach(function(f){ f.t+=dt; }); fx=fx.filter(function(f){ return f.t<0.3; }); }
  function drawP(vref){ P.forEach(function(p){ const sp=Math.sqrt(p.vx*p.vx+p.vy*p.vy+p.vz*p.vz), c=LUT[Math.min(LN-1,Math.floor(sp/vref*LN))];
      ctx.strokeStyle=c; ctx.globalAlpha=0.4; ctx.lineWidth=2.2; ctx.beginPath(); ctx.moveTo(p.x,p.y); ctx.lineTo(p.x-p.vx*KV*0.07,p.y-p.vy*KV*0.07); ctx.stroke(); ctx.globalAlpha=1; ctx.fillStyle=c; circ(p.x,p.y,RP); ctx.fill(); }); }

  // ================= ピストンつき容器・圧力計・数値の小箱 =================
  function drawCyl(s,weights){ const Vd=clamp(s.V,1.5,48), yt=CYB-Vd*HPL, cx=(CX0+CX1)/2, u=clamp((s.T-150)/450,0,1);
    ctx.fillStyle='rgb('+Math.round(224+31*u)+','+Math.round(242-14*u)+','+Math.round(254-26*u)+')'; ctx.fillRect(CX0,yt,CX1-CX0,CYB-yt);
    for(let v=10;v<=40;v+=10){ const y=CYB-v*HPL; ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.moveTo(CX0-10,y); ctx.lineTo(CX0-3,y); ctx.stroke(); rt(v+' L',CX0-13,y+4,11,'#64748b','right',false); }
    ctx.save(); ctx.beginPath(); ctx.rect(CX0,yt,CX1-CX0,CYB-yt); ctx.clip(); drawP(1100);
    fx.forEach(function(f){ const al=1-f.t/0.3; ctx.strokeStyle='rgba(234,88,12,'+al+')'; ctx.lineWidth=2.4; ctx.beginPath(); ctx.arc(f.x,yt,3+f.t*36,0,Math.PI); ctx.stroke(); }); ctx.restore();
    ctx.strokeStyle='#475569'; ctx.lineWidth=4; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(CX0-2,100); ctx.lineTo(CX0-2,CYB+2); ctx.lineTo(CX1+2,CYB+2); ctx.lineTo(CX1+2,100); ctx.stroke();
    const g=ctx.createLinearGradient(0,yt-13,0,yt); g.addColorStop(0,'#e2e8f0'); g.addColorStop(1,'#94a3b8'); ctx.fillStyle=g; ctx.strokeStyle='#475569'; ctx.lineWidth=1.5; rr(CX0,yt-13,CX1-CX0,13,3); ctx.fill(); ctx.stroke();
    ctx.fillStyle='#94a3b8'; ctx.fillRect(cx-5,yt-39,10,26); ctx.strokeRect(cx-5,yt-39,10,26); ctx.fillStyle='#64748b'; rr(cx-30,yt-47,60,9,4); ctx.fill();
    if(weights){ [-62,62].forEach(function(o){ ctx.fillStyle='#7c3aed'; ctx.strokeStyle='#4c1d95'; ctx.lineWidth=1.4; rr(cx+o-22,yt-31,44,18,3); ctx.fill(); ctx.stroke(); rt('おもり',cx+o,yt-18,10.5,'#fff','center',true); }); }
    return yt; }
  function gauge(cx,cy,r,p){ ctx.fillStyle='#94a3b8'; ctx.fillRect(CX1+4,cy+16,cx-CX1-4,7); circ(cx,cy,r); ctx.fillStyle='#fff'; ctx.fill(); ctx.strokeStyle='#475569'; ctx.lineWidth=3; ctx.stroke();
    const a0=Math.PI*0.75, a1=Math.PI*2.25;
    for(let k=0;k<=10;k++){ const a=a0+(a1-a0)*k/10, big=k%2===0, r1=r-(big?9:6); ctx.strokeStyle='#334155'; ctx.lineWidth=big?1.8:1; ctx.beginPath(); ctx.moveTo(cx+Math.cos(a)*(r-3),cy+Math.sin(a)*(r-3)); ctx.lineTo(cx+Math.cos(a)*r1,cy+Math.sin(a)*r1); ctx.stroke();
      if(big) rt(String(k/2),cx+Math.cos(a)*(r-17),cy+Math.sin(a)*(r-17)+4,11,'#334155','center',true); }
    rt('×10{^5} Pa',cx,cy+r-9,8.5,'#64748b','center',false);
    const a=a0+(a1-a0)*clamp(p/5e5,0,1.04); ctx.strokeStyle='#dc2626'; ctx.lineWidth=2.6; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(cx-Math.cos(a)*6,cy-Math.sin(a)*6); ctx.lineTo(cx+Math.cos(a)*(r-11),cy+Math.sin(a)*(r-11)); ctx.stroke(); ctx.lineCap='butt'; circ(cx,cy,3.6); ctx.fillStyle='#334155'; ctx.fill(); }
  function mini(i,label,val,sub,col){ const x=246, y=66+i*64, w=92, h=58; ctx.fillStyle='#fff'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(x,y,w,h,8); ctx.fill(); ctx.stroke();
    rt(label,x+w/2,y+16,11,'#64748b','center',false,w-8); rt(val,x+w/2,y+36,15,col||'#0f172a','center',true,w-8); if(sub) rt(sub,x+w/2,y+51,10.5,'#64748b','center',false,w-6); }
  function leftSide(s,pstr,capt,weights,nsub){ const yt=drawCyl(s,weights);
    mini(0,'体積 V',sig3(s.V)+' L',(s.V>48||s.V<1.5)?'図は範囲の外':'','#0e7490'); mini(1,'温度',mns(tc(s.T))+'℃','T = '+sig3(s.T)+' K','#b45309'); mini(2,'物質量 n',(E.solve==='n'&&mode==='eos'?sig3(s.n):s.n.toFixed(2))+' mol',nsub,'#334155'); mini(3,'ピストンへの衝突','約'+Math.round(rate)+'回/秒','図の中の分子','#c2410c');
    gauge(294,392,40,s.p); rt('圧力計',294,340,11.5,'#64748b','center',false); rt(pstr,294,450,13.5,'#b91c1c','center',true,96);
    rt(capt,141,455,12,'#475569','center',true,232); rt('※ 分子の数・大きさ・速さは模式的に表している',141,472,10.5,'#64748b','center',false,236); return yt; }

  // ================= グラフの部品 =================
  function gx(g,v){ return g.x0+(v-g.xmin)/(g.xmax-g.xmin)*(g.x1-g.x0); }
  function gy(g,v){ return g.y1-(v-g.ymin)/(g.ymax-g.ymin)*(g.y1-g.y0); }
  function axes(g,xt,yt,xl,yl,xf,yf){ ctx.fillStyle='#fff'; ctx.fillRect(g.x0,g.y0,g.x1-g.x0,g.y1-g.y0); ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1; ctx.beginPath();
    xt.forEach(function(v){ const x=gx(g,v); ctx.moveTo(x,g.y0); ctx.lineTo(x,g.y1); }); yt.forEach(function(v){ const y=gy(g,v); ctx.moveTo(g.x0,y); ctx.lineTo(g.x1,y); }); ctx.stroke();
    ctx.strokeStyle='#334155'; ctx.lineWidth=1.6; ctx.beginPath(); ctx.moveTo(g.x0,g.y0); ctx.lineTo(g.x0,g.y1); ctx.lineTo(g.x1,g.y1); ctx.stroke();
    xt.forEach(function(v){ rt(xf?xf(v):String(v),gx(g,v),g.y1+15,11.5,'#475569','center',false); }); yt.forEach(function(v){ rt(yf?yf(v):String(v),g.x0-6,gy(g,v)+4,11.5,'#475569','right',false); });
    rt(yl,g.tx,g.y0-11,12,'#0f172a','left',true); rt(xl,g.x1,g.y1+32,12,'#0f172a','right',true); }
  function clipG(g){ ctx.save(); ctx.beginPath(); ctx.rect(g.x0,g.y0-2,g.x1-g.x0+3,g.y1-g.y0+3); ctx.clip(); }
  function dot(x,y,r,col,ring){ circ(x,y,r); ctx.fillStyle=col; ctx.fill(); if(ring){ ctx.strokeStyle='#fff'; ctx.lineWidth=1.6; ctx.stroke(); circ(x,y,r+3); ctx.strokeStyle=col; ctx.lineWidth=1.6; ctx.stroke(); } }
  function panel(){ ctx.fillStyle='#fff'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(348,312,284,162,10); ctx.fill(); ctx.stroke(); }
  const G1={x0:386,y0:92,x1:624,y1:270,tx:350};

  // ================= ① ボイルの法則（温度一定） =================
  function vminB(){ return Math.max(6,RL*B.T/5e5); }
  function recB(force){ const l=B.pts.length?B.pts[B.pts.length-1]:null; if(force||!l||l.T!==B.T||Math.abs(l.V-B.V)>=1.5){ B.pts.push({V:B.V,T:B.T}); if(B.pts.length>400) B.pts.shift(); } }
  function moveB(V){ const pv=B.V; B.V=clamp(V,vminB(),46); const vis=B.vis[B.T]||(B.vis[B.T]={}); [10,20,30,40].forEach(function(k){ if(pv!==B.V&&(pv-k)*(B.V-k)<=0) vis[k]=1; }); recB(); }
  function autoPh(){ const lo=vminB(), mid=(lo+46)/2, amp=(46-lo)/2; B.ph=Math.acos(clamp((B.V-mid)/amp,-1,1)); }
  function resetB(){ B.pts=[]; B.vis={}; B.auto=false; recB(true); }
  function cntB(Tk){ let c=0; B.pts.forEach(function(q){ if(q.T===Tk) c++; }); return c; }
  function drawBoyle(){ const s=cur(), inv=B.graph==='inv', col=TCOL[B.T], n=cntB(B.T);
    info(n<4&&!B.auto?'ピストンを指で上下に動かそう（温度は '+tc(B.T)+'℃ で一定）':'体積を小さくすると、分子がピストンに当たる回数が増えて、圧力が大きくなる', '体積が 1/2 になると圧力は 2倍。p × V はいつも同じ値（ボイルの法則）');
    const yt=leftSide(s,pC(s.p,false),'温度 '+tc(B.T)+'℃（'+B.T+' K）で一定',false,'（一定）');
    if(n<4&&!B.auto&&!drag){ const o=Math.sin(TT*3)*5, ax=(CX0+CX1)/2-46; arrow(ax,yt-32+o,ax,yt-54+o,'#0e7490',3.5,6); arrow(ax,yt-28+o,ax,yt-6+o,'#0e7490',3.5,6); rt('ドラッグ',ax,yt-62+o,12,'#0e7490','center',true); }
    const g=inv?{x0:G1.x0,y0:G1.y0,x1:G1.x1,y1:G1.y1,tx:G1.tx,xmin:0,xmax:0.18,ymin:0,ymax:5}:{x0:G1.x0,y0:G1.y0,x1:G1.x1,y1:G1.y1,tx:G1.tx,xmin:0,xmax:50,ymin:0,ymax:5};
    axes(g,inv?[0,0.05,0.1,0.15]:[0,10,20,30,40,50],[0,1,2,3,4,5],inv?'1/V〔1/L〕':'体積 V〔L〕','圧力 p〔×10{^5} Pa〕',inv?function(v){ return v===0?'0':v.toFixed(2); }:null,null);
    const fxv=function(V){ return inv?1/V:V; }; clipG(g); let row=0; const labs=[];
    [273,300,400,546].forEach(function(Tk){ if(cntB(Tk)<8) return; ctx.strokeStyle=TCOL[Tk]; ctx.globalAlpha=Tk===B.T?0.9:0.5; ctx.lineWidth=1.8; ctx.setLineDash([5,4]); ctx.beginPath();
      if(inv){ ctx.moveTo(gx(g,0),gy(g,0)); ctx.lineTo(gx(g,0.18),gy(g,RL*Tk*0.18/1e5)); } else { for(let i=0;i<=96;i++){ const V=4+i*0.5, x=gx(g,V), y=gy(g,RL*Tk/V/1e5); if(i) ctx.lineTo(x,y); else ctx.moveTo(x,y); } }
      ctx.stroke(); ctx.setLineDash([]); ctx.globalAlpha=1; labs.push(Tk); });
    B.pts.forEach(function(q){ dot(gx(g,fxv(q.V)),gy(g,RL*q.T/q.V/1e5),3.2,TCOL[q.T],false); });
    const px=gx(g,fxv(s.V)), py=gy(g,s.p/1e5); ctx.strokeStyle=col; ctx.lineWidth=1; ctx.setLineDash([3,3]); ctx.beginPath(); ctx.moveTo(px,py); ctx.lineTo(px,g.y1); ctx.moveTo(px,py); ctx.lineTo(g.x0,py); ctx.stroke(); ctx.setLineDash([]); dot(px,py,5,col,true); ctx.restore();
    if(labs.length){ labs.forEach(function(Tk){ rt(tc(Tk)+'℃：p×V = '+sciC(RL*Tk,2),g.x1-6,inv?g.y1-10-(labs.length-1-row)*16:g.y0+16+row*16,11.5,TCOL[Tk],'right',true); row++; }); }
    else rt('点を8個以上打つと、線が現れる',g.x1-6,inv?g.y1-10:g.y0+16,11.5,'#64748b','right',false);
    panel(); rt('V〔L〕',386,331,11.5,'#64748b','center',false); rt('p〔×10{^5} Pa〕',462,331,11.5,'#64748b','center',false); rt('p×V〔×10{^6} Pa·L〕',566,331,11.5,'#64748b','center',false);
    ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(358,338); ctx.lineTo(622,338); ctx.stroke(); const vis=B.vis[B.T]||{};
    [10,20,30,40].forEach(function(k,i){ const y=356+i*19, p=RL*B.T/k, ok=vis[k]&&k>=vminB(); rt(String(k),386,y,13,'#0f172a','center',true); rt(ok?(p/1e5).toFixed(3):'？',462,y,13,ok?col:'#94a3b8','center',true); rt(ok?(p*k/1e6).toFixed(2):'？',566,y,13,ok?'#0f172a':'#94a3b8','center',true); });
    ctx.beginPath(); ctx.moveTo(358,421); ctx.lineTo(622,421); ctx.stroke();
    rt('いま　V = '+sig3(s.V)+' L　p = '+pC(s.p,false),490,440,12.5,'#334155','center',false,268); rt('p × V = '+sciC(s.p*s.V,2)+' Pa·L',490,462,15,'#b91c1c','center',true,268); }

  // ================= ② シャルルの法則（圧力一定） =================
  function recC(force){ const l=C.pts.length?C.pts[C.pts.length-1]:null; if(force||!l||l.p!==C.p||Math.abs(l.t-C.t)>=12){ C.pts.push({t:C.t,p:C.p}); if(C.pts.length>400) C.pts.shift(); } }
  function resetC(){ C.pts=[]; C.dir=0; recC(true); }
  function cntC(p){ let c=0; C.pts.forEach(function(q){ if(q.p===p) c++; }); return c; }
  function flame(x,y,s){ const w=Math.sin(TT*14+x)*1.6; ctx.fillStyle='#f97316'; ctx.beginPath(); ctx.moveTo(x-7*s,y); ctx.quadraticCurveTo(x-9*s,y-10*s,x+w,y-22*s); ctx.quadraticCurveTo(x+9*s,y-10*s,x+7*s,y); ctx.closePath(); ctx.fill();
    ctx.fillStyle='#fde047'; ctx.beginPath(); ctx.moveTo(x-3.5*s,y); ctx.quadraticCurveTo(x-4.5*s,y-6*s,x+w*0.5,y-12*s); ctx.quadraticCurveTo(x+4.5*s,y-6*s,x+3.5*s,y); ctx.closePath(); ctx.fill(); }
  function ice(x,y){ ctx.fillStyle='#e0f2fe'; ctx.strokeStyle='#38bdf8'; ctx.lineWidth=1.5; rr(x-9,y-17,18,17,4); ctx.fill(); ctx.stroke(); ctx.strokeStyle='rgba(255,255,255,.95)'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(x-5,y-12); ctx.lineTo(x-1,y-12); ctx.stroke(); }
  function drawCharles(){ const s=cur(), k=C.axis==='k', col=PCOL[C.p], n=cntC(C.p), t=Math.round(C.t);
    info(C.dir>0?'加熱すると分子の運動が激しくなり、ピストンを押し上げて体積が増える':C.dir<0?'冷やすと分子の運動がおだやかになり、ピストンが下がって体積が減る':'加熱・冷却して、温度と体積の関係を調べよう（圧力は一定）', 'V–T グラフは直線になる。左へのばすと −273℃ で体積が 0 に向かう（絶対零度 ＝ 0 K）');
    leftSide(s,pC(s.p,true),C.dir>0?'加熱中':C.dir<0?'冷却中':'圧力一定（ピストンは自由に動く）',C.p>150000,'（一定）');
    if(C.dir>0){ [60,84,198,222].forEach(function(x){ flame(x,458,0.95); }); } else if(C.dir<0){ [60,82,200,222].forEach(function(x){ ice(x,458); }); }
    const g={x0:G1.x0,y0:G1.y0,x1:G1.x1,y1:G1.y1,tx:G1.tx,xmin:-300,xmax:250,ymin:0,ymax:50};
    axes(g,k?[-273,-173,-73,27,127,227]:[-200,-100,0,100,200],[0,10,20,30,40,50],k?'絶対温度 T〔K〕':'セルシウス温度 t〔℃〕','体積 V〔L〕',function(v){ return k?String(v+273):mns(v); },null);
    clipG(g); const labs=[];
    [101300,202600].forEach(function(p){ const c=cntC(p); if(c<6) return; let lo=1e9, hi=-1e9; C.pts.forEach(function(q){ if(q.p===p){ lo=Math.min(lo,q.t); hi=Math.max(hi,q.t); } });
      const V=function(tt){ return RL*(tt+T0)/p; }; ctx.strokeStyle=PCOL[p]; ctx.globalAlpha=p===C.p?0.95:0.55; ctx.lineWidth=1.8; ctx.beginPath(); ctx.moveTo(gx(g,lo),gy(g,V(lo))); ctx.lineTo(gx(g,hi),gy(g,V(hi))); ctx.stroke();
      ctx.setLineDash([5,4]); ctx.beginPath(); ctx.moveTo(gx(g,-273),gy(g,0)); ctx.lineTo(gx(g,lo),gy(g,V(lo))); ctx.moveTo(gx(g,hi),gy(g,V(hi))); ctx.lineTo(gx(g,250),gy(g,V(250))); ctx.stroke(); ctx.setLineDash([]); ctx.globalAlpha=1; labs.push(p); });
    C.pts.forEach(function(q){ dot(gx(g,q.t),gy(g,RL*(q.t+T0)/q.p),3.2,PCOL[q.p],false); });
    const px=gx(g,C.t), py=gy(g,s.V); ctx.strokeStyle=col; ctx.lineWidth=1; ctx.setLineDash([3,3]); ctx.beginPath(); ctx.moveTo(px,py); ctx.lineTo(px,g.y1); ctx.moveTo(px,py); ctx.lineTo(g.x0,py); ctx.stroke(); ctx.setLineDash([]); dot(px,py,5,col,true); ctx.restore();
    const zx=gx(g,-273); ctx.strokeStyle='#dc2626'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(zx,g.y1-5); ctx.lineTo(zx,g.y1+5); ctx.stroke(); if(!k) rt('−273',zx,g.y1+15,11.5,'#dc2626','center',true);
    if(labs.length){ circ(zx,g.y1,5); ctx.strokeStyle='#dc2626'; ctx.lineWidth=2; ctx.stroke(); rt(k?'↑ 絶対零度（−273℃）':'↑ 絶対零度（0 K）',zx-7,g.y1+32,11.5,'#dc2626','left',true);
      labs.forEach(function(p,i){ rt(trim5(p)+'×10{^5} Pa：V/T = '+(RL/p).toFixed(4),g.x0+8,g.y0+16+i*16,11.5,PCOL[p],'left',true); }); }
    else rt('点を6個以上打つと、線が現れる',g.x0+8,g.y0+16,11.5,'#64748b','left',false);
    panel(); const V0=RL*T0/C.p;
    rt('t = '+mns(t)+'℃　→　T = '+mns(t)+' + 273 = '+(t+T0)+' K',490,335,13.5,'#0f172a','center',true,268);
    rt('体積 V = '+sig3(s.V)+' L',490,361,16,'#0e7490','center',true,268);
    rt('V ÷ T = '+(s.V/s.T).toFixed(4)+' L/K（一定）',490,386,14,'#b91c1c','center',true,268);
    ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(358,398); ctx.lineTo(622,398); ctx.stroke();
    rt('0℃のときの体積 V{_0} = '+sig3(V0)+' L',490,417,12.5,'#334155','center',false,268);
    rt('1℃ごとに V{_0} の 1/273（'+(V0/273).toFixed(4)+' L）ずつ変わる',490,437,12.5,'#334155','center',false,268);
    rt('圧力 p = '+pC(C.p,true)+' で一定',490,461,12.5,col,'center',true,268); }

  // ================= ③ ボイル–シャルルの法則・気体の状態方程式 =================
  function drawEos(){ const s=cur(), sv=E.solve;
    info('p・V・T・n のうち 3つを決めると、残りの 1つが決まる（気体の状態方程式 pV = nRT）','「求める量」を選び、残りの 3つをスライダーで決めよう。'+(sv==='V'?'':'ピストンも指で動かせる。')+'R = 8.31×10{^3} Pa·L/(mol·K)');
    leftSide(s,pC(s.p,sv!=='p'),'求める量：'+({V:'体積 V',p:'圧力 p',T:'温度 T',n:'物質量 n'})[sv],false,'');
    const g={x0:G1.x0,y0:G1.y0,x1:G1.x1,y1:G1.y1,tx:G1.tx,xmin:0,xmax:50,ymin:0,ymax:5};
    axes(g,[0,10,20,30,40,50],[0,1,2,3,4,5],'体積 V〔L〕','圧力 p〔×10{^5} Pa〕',null,null); clipG(g);
    const iso=function(n,Tk,c,dash){ ctx.strokeStyle=c; ctx.lineWidth=1.8; ctx.setLineDash(dash?[5,4]:[]); ctx.beginPath(); for(let i=0;i<=98;i++){ const V=1+i*0.5, x=gx(g,V), y=gy(g,n*RL*Tk/V/1e5); if(i) ctx.lineTo(x,y); else ctx.moveTo(x,y); } ctx.stroke(); ctx.setLineDash([]); };
    if(E.pin){ iso(E.pin.n,E.pin.T,'#94a3b8',true); } iso(s.n,s.T,'#0e7490',false);
    const px=gx(g,s.V), py=gy(g,s.p/1e5);
    if(E.pin){ const qx=gx(g,E.pin.V), qy=gy(g,E.pin.p/1e5); if(Math.hypot(px-qx,py-qy)>16) arrow(qx,qy,px+(qx-px)/Math.hypot(px-qx,py-qy)*9,py+(qy-py)/Math.hypot(px-qx,py-qy)*9,'#f59e0b',2.2,5); dot(qx,qy,5,'#64748b',true); }
    dot(px,py,5,'#b91c1c',true); ctx.restore();
    if(E.pin){ const qx=gx(g,E.pin.V), qy=gy(g,E.pin.p/1e5); if(qx<g.x1&&qy>g.y0) rt('1',qx+9,qy-7,12,'#475569','left',true); if(px<g.x1&&py>g.y0) rt('2',px+9,py-7,12,'#b91c1c','left',true); }
    ctx.strokeStyle='#0e7490'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(352,g.y1+28); ctx.lineTo(368,g.y1+28); ctx.stroke(); rt('T = '+sig3(s.T)+' K、n = '+sig3(s.n)+' mol の等温線',372,g.y1+32,11.5,'#0e7490','left',true,178);
    if(s.V>50||s.p>5e5) rt('いまの状態はグラフの外',g.x1-6,g.y0+16,11.5,'#b91c1c','right',true);
    panel(); const sp=sv==='p'?'':trim5(E.p)+'×10{^5}', sn=E.n.toFixed(2), sT=String(Math.round(E.T)), sV=sv==='V'?'':E.V.toFixed(1), Rs='8.31×10{^3}'; let f1, f2, f3;
    if(sv==='V'){ f1='V = nRT ÷ p'; f2='= '+sn+' × '+Rs+' × '+sT+' ÷ ('+sp+')'; f3='= '+sig3(E.V)+' L'; }
    else if(sv==='p'){ f1='p = nRT ÷ V'; f2='= '+sn+' × '+Rs+' × '+sT+' ÷ '+sV; f3='= '+pC(E.p,false); }
    else if(sv==='T'){ f1='T = pV ÷ nR'; f2='= '+sp+' × '+sV+' ÷ ('+sn+' × '+Rs+')'; f3='= '+sig3(E.T)+' K（'+mns(tc(E.T))+'℃）'; }
    else { f1='n = pV ÷ RT'; f2='= '+sp+' × '+sV+' ÷ ('+Rs+' × '+sT+')'; f3='= '+sig3(E.n)+' mol'; }
    rt(f1,362,335,14.5,'#0f172a','left',true); rt(f2,372,357,12.5,'#334155','left',false,254); rt(f3,372,383,17,'#b91c1c','left',true,254);
    ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(358,395); ctx.lineTo(622,395); ctx.stroke();
    const kq=s.p*s.V/s.T;
    if(E.pin){ const k1=E.pin.p*E.pin.V/E.pin.T, same=Math.abs(k1-kq)<=1e-6*kq; rt('状態1　pV/T = '+sciC(k1,2)+' Pa·L/K',490,414,12.5,'#475569','center',false,268); rt('状態2　pV/T = '+sciC(kq,2)+' Pa·L/K',490,433,12.5,'#b91c1c','center',true,268);
      rt(same?'等しい（ボイル–シャルルの法則）':'n が変わると pV/T（＝ nR）も変わる',490,455,12.5,same?'#047857':'#b45309','center',true,268); }
    else { rt('pV/T = '+sciC(kq,2)+' Pa·L/K（＝ nR）',490,416,13,'#334155','center',true,268); rt('n が同じなら、p・V・T を変えても pV/T は一定',490,438,12,'#475569','center',false,268); rt('（「状態1として記録」で前後を比べられる）',490,457,11.5,'#64748b','center',false,268); } }

  // ================= ④ 気体分子の速さの分布（マクスウェル分布） =================
  const NB=30, G4={x0:322,y0:92,x1:624,y1:318,tx:268}, KCOL=['#7c3aed','#64748b','#0891b2'];
  function vth(Tk,Mm){ return {p:Math.sqrt(2*R*Tk/Mm),a:Math.sqrt(8*R*Tk/(Math.PI*Mm)),r:Math.sqrt(3*R*Tk/Mm)}; }
  function fmx(v,Tk,Mm){ const a=Mm/(2*R*Tk); return 4*Math.PI*Math.pow(a/Math.PI,1.5)*v*v*Math.exp(-a*v*v); }
  function xmaxM(){ let r=vth(M.T,GAS[M.gas].M/1000).r; M.keep.forEach(function(k){ r=Math.max(r,vth(k.T,GAS[k.gas].M/1000).r); }); const need=r*2.3; return need<=1500?1500:need<=3000?3000:need<=6000?6000:9000; }
  function histStep(dt){ const xm=xmaxM(); if(xm!==M.xm){ M.xm=xm; M.hist=null; } const bw=xm/NB, h=[]; for(let i=0;i<NB;i++) h.push(0);
    P.forEach(function(p){ const b=Math.floor(Math.sqrt(p.vx*p.vx+p.vy*p.vy+p.vz*p.vz)/bw); if(b<NB) h[b]+=1/P.length/bw; });
    if(!M.hist||dt<=0){ if(!M.hist) M.hist=h; } else { const k=1-Math.exp(-dt/0.7); for(let i=0;i<NB;i++) M.hist[i]+=(h[i]-M.hist[i])*k; } }
  function sameStart(){ const v=vth(M.T,GAS[M.gas].M/1000).r; P.forEach(function(p){ const uz=rnd(-1,1), ph=rnd(0,PI2), sq=Math.sqrt(1-uz*uz); p.vx=v*sq*Math.cos(ph); p.vy=v*sq*Math.sin(ph); p.vz=v*uz; }); M.hist=null; M.same=TT; histStep(0); }
  function drawMaxwell(){ const gs=GAS[M.gas], Mm=gs.M/1000, v=vth(M.T,Mm), bx=MB, since=TT-M.same;
    if(since<12) info('すべての分子を同じ速さ（'+Math.round(v.r)+' m/s）でスタート → 分子どうしの衝突で、速さがばらついていく','衝突をくり返すと、棒（図の中の分子の分布）が曲線（マクスウェル分布）の形に近づく');
    else info('分子の速さはそろっていない。温度が高いほど、分子が軽いほど、速い分子の割合が大きくなる','曲線はマクスウェル分布（計算値）。棒は、図の中の分子200個の速さの分布（少し前からの平均）');
    const u=clamp((M.T-150)/650,0,1); ctx.fillStyle='rgb('+Math.round(224+31*u)+','+Math.round(242-14*u)+','+Math.round(254-26*u)+')'; ctx.fillRect(bx.x0,bx.y0,bx.x1-bx.x0,bx.y1-bx.y0);
    ctx.save(); ctx.beginPath(); ctx.rect(bx.x0,bx.y0,bx.x1-bx.x0,bx.y1-bx.y0); ctx.clip(); drawP(M.xm*0.62); ctx.restore(); ctx.strokeStyle='#475569'; ctx.lineWidth=4; ctx.lineJoin='round'; ctx.strokeRect(bx.x0-2,bx.y0-2,bx.x1-bx.x0+4,bx.y1-bx.y0+4);
    rt('容器の中の気体分子（体積は一定）',140,86,11.5,'#64748b','center',false);
    rt(gs.n+' '+gs.f+'（分子量 '+(gs.M<10?gs.M.toFixed(1):gs.M)+'）　'+mns(tc(M.T))+'℃（'+M.T+' K）',140,428,13,'#0f172a','center',true,232);
    for(let i=0;i<LN;i++){ ctx.fillStyle=LUT[i]; ctx.fillRect(72+i*3.4,439,3.6,9); } rt('おそい',66,448,11,'#2563eb','right',true); rt('速い',214,448,11,'#dc2626','left',true);
    rt('※ 分子の数・大きさ・速さは模式的に表している',140,470,10.5,'#64748b','center',false,236);
    // グラフ：縦軸は「速さの幅 100 m/s あたりに入る分子の割合〔%〕」
    let pk=fmx(v.p,M.T,Mm)*1e4; M.keep.forEach(function(k){ const m2=GAS[k.gas].M/1000; pk=Math.max(pk,fmx(vth(k.T,m2).p,k.T,m2)*1e4); });
    let st=1; [1,2,5,10,20,50].some(function(c){ st=c; return pk*1.15/c<=6; }); const ym=Math.ceil(pk*1.12/st)*st, xm=M.xm, xs=xm/6, xt=[], yt=[]; for(let i=0;i<=6;i++) xt.push(Math.round(xs*i)); for(let y=0;y<=ym+1e-9;y+=st) yt.push(y);
    const g={x0:G4.x0,y0:G4.y0,x1:G4.x1,y1:G4.y1,tx:G4.tx,xmin:0,xmax:xm,ymin:0,ymax:ym};
    axes(g,xt,yt,'分子の速さ v〔m/s〕','分子の割合〔%／速さの幅 100 m/s〕',null,null); clipG(g);
    if(M.hist){ const bw=xm/NB; ctx.fillStyle='rgba(14,116,144,.24)'; ctx.strokeStyle='rgba(14,116,144,.5)'; ctx.lineWidth=1; for(let i=0;i<NB;i++){ const x=gx(g,i*bw), y=gy(g,M.hist[i]*1e4), w=gx(g,(i+1)*bw)-x; if(g.y1-y>0.3){ ctx.fillRect(x+0.5,y,w-1,g.y1-y); ctx.strokeRect(x+0.5,y,w-1,g.y1-y); } } }
    const curve=function(Tk,m2,c,dash,lw){ ctx.strokeStyle=c; ctx.lineWidth=lw; ctx.setLineDash(dash?[6,4]:[]); ctx.beginPath(); for(let i=0;i<=160;i++){ const vv=xm*i/160, x=gx(g,vv), y=gy(g,fmx(vv,Tk,m2)*1e4); if(i) ctx.lineTo(x,y); else ctx.moveTo(x,y); } ctx.stroke(); ctx.setLineDash([]); };
    M.keep.forEach(function(k,i){ curve(k.T,GAS[k.gas].M/1000,KCOL[i%3],true,1.8); }); curve(M.T,Mm,'#0e7490',false,2.6);
    [[v.p,'#059669'],[v.a,'#d97706'],[v.r,'#dc2626']].forEach(function(q){ const x=gx(g,q[0]), y=gy(g,fmx(q[0],M.T,Mm)*1e4); ctx.strokeStyle=q[1]; ctx.lineWidth=1.6; ctx.setLineDash([3,3]); ctx.beginPath(); ctx.moveTo(x,g.y1); ctx.lineTo(x,y); ctx.stroke(); ctx.setLineDash([]); dot(x,y,3.6,q[1],false); });
    ctx.restore();
    const lbl=function(k,c,bold,dy){ const gk=GAS[k.gas], m2=gk.M/1000, vp=vth(k.T,m2).p, x=gx(g,vp), y=gy(g,fmx(vp,k.T,m2)*1e4), s=gk.f+' '+mns(tc(k.T))+'℃', w=rtw(s,12,true); rt(s,clamp(x+10,g.x0+4,g.x1-w-4),clamp(y-6+dy,g.y0+12,g.y1-8),12,c,'left',bold); };
    M.keep.forEach(function(k,i){ lbl(k,KCOL[i%3],true,0); }); lbl({gas:M.gas,T:M.T},'#0e7490',true,M.keep.length?-14:0);
    const rows=[['#059669','最も確からしい速さ（山の頂上）',v.p],['#d97706','平均の速さ',v.a],['#dc2626','根二乗平均速度 √(3RT/M)',v.r]];
    rows.forEach(function(q,i){ const y=378+i*20; ctx.fillStyle=q[0]; rr(300,y-10,11,11,2); ctx.fill(); rt(q[1],317,y,12.5,'#334155','left',false); rt(Math.round(q[2])+' m/s',626,y,13.5,q[0],'right',true); });
    rt('分子1個の平均の運動エネルギー (3/2)kT = '+sciC(1.5*KB*M.T,2)+' J',463,446,12,'#0f172a','center',true,326); rt('（気体の種類によらず、絶対温度 T だけで決まる）',463,464,11.5,'#64748b','center',false,326); }

  // ================= 共通 =================
  function tick(dt){ TT+=dt;
    if(mode==='boyle'&&B.auto){ const lo=vminB(), mid=(lo+46)/2, amp=(46-lo)/2; B.ph+=dt*PI2/16; moveB(mid+amp*Math.cos(B.ph)); }
    if(mode==='charles'&&C.dir){ C.t=clamp(C.t+C.dir*40*dt,-150,227); recC(); if(C.t<=-150||C.t>=227){ C.dir=0; recC(true); syncUI(); } }
    syncP(); pstep(dt); if(mode==='maxwell') histStep(dt); }
  function draw(){ ctx.clearRect(0,0,W,H); ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H); if(mode==='boyle') drawBoyle(); else if(mode==='charles') drawCharles(); else if(mode==='eos') drawEos(); else drawMaxwell(); }
  function setK(id,k){ const el=$(id); if(el&&el.parentNode){ const kk=el.parentNode.querySelector('.k'); if(kk) kk.textContent=k; } }
  function st4(a){ for(let i=0;i<4;i++){ setK('s'+(i+1),a[i][0]); setStat('s'+(i+1),a[i][1]); } }
  function lab(id,t){ const l=$(id+'L'); if(l) l.textContent=t; }
  function sliders(){ const t=Math.round(C.t); $('tC').value=t; lab('tC',mns(t)+' ℃（'+(t+T0)+' K）'); const sv=E.solve, q='求める量 → ';
    $('p3').value=E.p/1e5; lab('p3',(sv==='p'?q+sig3(E.p/1e5):trim5(E.p))+'×10⁵ Pa'); $('V3').value=E.V; lab('V3',(sv==='V'?q+sig3(E.V):E.V.toFixed(1))+' L');
    $('t3').value=E.T-T0; lab('t3',(sv==='T'?q+sig3(E.T)+' K（'+mns(tc(E.T))+' ℃）':mns(tc(E.T))+' ℃（'+Math.round(E.T)+' K）')); $('n3').value=E.n; lab('n3',(sv==='n'?q+sig3(E.n):E.n.toFixed(2))+' mol');
    $('p3').disabled=sv==='p'; $('V3').disabled=sv==='V'; $('t3').disabled=sv==='T'; $('n3').disabled=sv==='n';
    $('tM').value=M.T-T0; lab('tM',mns(M.T-T0)+' ℃（'+M.T+' K）'); }
  function upd(){ const s=cur(), vr=Math.sqrt(3*R*s.T/MN2);
    if(mode==='boyle'){ st4([['圧力 p',pU(s.p,false)],['体積 V',sig3(s.V)+' L'],['p × V（一定）',sciU(s.p*s.V,2)+' Pa·L'],['ピストンへの衝突（図の中）','約'+Math.round(rate)+'回/秒']]);
      setShare('【ボイルの法則】'+tc(B.T)+'℃で一定のとき、1 molの気体は体積 '+sig3(s.V)+' L で圧力 '+pU(s.p,false)+'。p×V は '+sciU(s.p*s.V,2)+' Pa·L で一定｜シミュラボ'); }
    else if(mode==='charles'){ const t=Math.round(C.t); st4([['温度',mns(t)+'℃（'+(t+T0)+' K）'],['体積 V',sig3(s.V)+' L'],['V ÷ T（一定）',(s.V/s.T).toFixed(4)+' L/K'],['窒素分子の根二乗平均速度','約'+Math.round(vr)+' m/s']]);
      setShare('【シャルルの法則】圧力一定で '+mns(t)+'℃（'+(t+T0)+' K）のとき、1 molの気体の体積は '+sig3(s.V)+' L。V–Tグラフをのばすと −273℃で体積0に向かう｜シミュラボ'); }
    else if(mode==='eos'){ const sv=E.solve, val=sv==='V'?sig3(E.V)+' L':sv==='p'?pU(E.p,false):sv==='T'?sig3(E.T)+' K（'+mns(tc(E.T))+'℃）':sig3(E.n)+' mol';
      st4([['求めた量（'+({V:'体積 V',p:'圧力 p',T:'温度 T',n:'物質量 n'})[sv]+'）',val],['p V ÷ T（＝ nR）',sciU(s.p*s.V/s.T,2)+' Pa·L/K'],['分子の数（n × 6.02×10²³）',sciU(s.n*NA,2)+'個'],['窒素分子の根二乗平均速度','約'+Math.round(vr)+' m/s']]);
      setShare('【気体の状態方程式 pV=nRT】p='+pU(E.p,sv!=='p')+'、V='+sig3(E.V)+' L、T='+sig3(E.T)+' K、n='+sig3(E.n)+' mol｜シミュラボ'); }
    else { const gs=GAS[M.gas], v=vth(M.T,gs.M/1000); st4([['最も確からしい速さ',Math.round(v.p)+' m/s'],['平均の速さ',Math.round(v.a)+' m/s'],['根二乗平均速度',Math.round(v.r)+' m/s'],['分子1個の平均の運動エネルギー',sciU(1.5*KB*M.T,2)+' J']]);
      setShare('【気体分子の速さ】'+gs.n+'（'+gs.u+'）の '+mns(tc(M.T))+'℃での根二乗平均速度は約'+Math.round(v.r)+' m/s。温度が高いほど・分子が軽いほど速い｜シミュラボ'); }
    sliders(); }
  function showF(id,on){ const el=$(id).closest('.field'); if(el) el.style.display=on?'':'none'; }
  function syncUI(){ document.querySelectorAll('.bc-tabs button').forEach(function(b){ b.classList.toggle('on',b.dataset.m===mode); });
    showF('tempSel',mode==='boyle'); showF('graphSel',mode==='boyle'); showF('tC',mode==='charles'); showF('pSel',mode==='charles'); showF('axisSel',mode==='charles');
    ['solveSel','presetSel','p3','V3','t3','n3'].forEach(function(id){ showF(id,mode==='eos'); }); showF('gasSel',mode==='maxwell'); showF('tM',mode==='maxwell');
    const b1=$('b1'), b2=$('b2'), b3=$('b3'); b3.style.display='none';
    if(mode==='boyle'){ b1.textContent=B.auto?'■ 止める':'▶ 自動で押し引き'; b2.textContent='⏮ 点を消す'; }
    else if(mode==='charles'){ b1.textContent=C.dir>0?'■ 止める':'🔥 加熱する'; b2.textContent=C.dir<0?'■ 止める':'🧊 冷やす'; b3.style.display=''; b3.textContent='⏮ 点を消す'; }
    else if(mode==='eos'){ b1.textContent='📌 状態1として記録'; b2.textContent='記録を消す'; }
    else { b1.textContent='▶ 同じ速さからスタート'; b2.textContent='📌 この曲線を残す'; b3.style.display=''; b3.textContent='残した曲線を消す'; }
    upd(); }
  function setMode(m){ mode=m; drag=null; B.auto=false; C.dir=0; fx=[]; M.same=-99; M.hist=null; if(m==='eos') solveE(); P.length=0; syncP(); resetRate(); if(m==='maxwell') histStep(0); syncUI(); }
  function setTempB(Tk){ B.T=Tk; B.V=clamp(B.V,vminB(),46); recB(true); resetRate(); }
  function preset(k){ const q=PRE[k]; E.preset=k; if(!q) return; E.solve=q.solve; ['p','V','T','n'].forEach(function(x){ if(q[x]!=null) E[x]=q[x]; }); solveE(); $('solveSel').value=E.solve; syncP(); scatter(); resetRate(); }
  document.querySelectorAll('.bc-tabs button').forEach(function(b){ b.addEventListener('click',function(){ setMode(b.dataset.m); }); });
  $('tempSel').addEventListener('change',function(e){ setTempB(+e.target.value); upd(); });
  $('graphSel').addEventListener('change',function(e){ B.graph=e.target.value; });
  $('tC').addEventListener('input',function(e){ C.t=+e.target.value; C.dir=0; recC(); syncUI(); });
  $('pSel').addEventListener('change',function(e){ C.p=+e.target.value; recC(true); resetRate(); upd(); });
  $('axisSel').addEventListener('change',function(e){ C.axis=e.target.value; });
  $('solveSel').addEventListener('change',function(e){ E.solve=e.target.value; E.preset=''; $('presetSel').value=''; E.p=clamp(E.p,2e4,5e5); E.V=clamp(E.V,2,48); E.T=clamp(Math.round(E.T),100,600); E.n=clamp(E.n,0.1,2.5); solveE(); syncUI(); });
  $('presetSel').addEventListener('change',function(e){ preset(e.target.value); syncUI(); });
  function eIn(id,f){ $(id).addEventListener('input',function(e){ f(+e.target.value); E.preset=''; $('presetSel').value=''; solveE(); upd(); }); }
  eIn('p3',function(v){ E.p=v*1e5; }); eIn('V3',function(v){ E.V=v; }); eIn('t3',function(v){ E.T=v+T0; }); eIn('n3',function(v){ E.n=v; });
  $('gasSel').addEventListener('change',function(e){ M.gas=e.target.value; M.same=-99; syncP(); M.hist=null; histStep(0); upd(); });
  $('tM').addEventListener('input',function(e){ M.T=+e.target.value+T0; M.same=-99; syncP(); M.hist=null; histStep(0); upd(); });
  $('b1').addEventListener('click',function(){
    if(mode==='boyle'){ B.auto=!B.auto; if(B.auto) autoPh(); }
    else if(mode==='charles'){ C.dir=C.dir>0?0:1; if(C.dir>0&&C.t>=227) C.dir=0; }
    else if(mode==='eos'){ E.pin={p:E.p,V:E.V,T:E.T,n:E.n}; }
    else { sameStart(); }
    syncUI(); });
  $('b2').addEventListener('click',function(){
    if(mode==='boyle'){ resetB(); }
    else if(mode==='charles'){ C.dir=C.dir<0?0:-1; if(C.dir<0&&C.t<=-150) C.dir=0; }
    else if(mode==='eos'){ E.pin=null; }
    else { const dup=M.keep.some(function(k){ return k.gas===M.gas&&k.T===M.T; }); if(!dup){ M.keep.push({gas:M.gas,T:M.T}); if(M.keep.length>3) M.keep.shift(); } }
    syncUI(); });
  $('b3').addEventListener('click',function(){ if(mode==='charles'){ resetC(); } else if(mode==='maxwell'){ M.keep=[]; } syncUI(); });
  cv.addEventListener('pointerdown',function(e){ const p=cpos(cv,e); drag={x:p[0]/dpr,y:p[1]/dpr}; try{ cv.setPointerCapture(e.pointerId); }catch(_){ } if(mode==='boyle'&&B.auto){ B.auto=false; syncUI(); } });
  cv.addEventListener('pointermove',function(e){ if(!drag) return; const p=cpos(cv,e), y=p[1]/dpr, dV=-(y-drag.y)/HPL; drag.x=p[0]/dpr; drag.y=y;
    if(mode==='boyle'){ moveB(B.V+dV); }
    else if(mode==='eos'&&E.solve!=='V'){ E.V=clamp(Math.round((E.V+dV)*100)/100,2,48); E.preset=''; $('presetSel').value=''; solveE(); } });
  function pup(){ if(drag&&mode==='eos'&&E.solve!=='V'){ E.V=Math.round(E.V*10)/10; solveE(); } if(drag) upd(); drag=null; }
  cv.addEventListener('pointerup',pup); cv.addEventListener('pointercancel',pup);
  function loop(t){ const dt=Math.min(0.05,(t-(lastT||t))/1000); lastT=t; tick(dt); draw(); if(mode==='charles'&&C.dir) sliders(); if(t-lastStat>250){ lastStat=t; upd(); } requestAnimationFrame(loop); }
  solveE(); recB(true); recC(true); setMode('boyle'); draw(); requestAnimationFrame(loop);

  // 確認用：s＝現在の状態、set＝状態を上書きして描き直す（知らないキーは無視）、step＝内部時間を進めて描き直す
  window.__t={
    step:function(sec){ let r=sec; while(r>1e-9){ const d=Math.min(1/60,r); tick(d); r-=d; } draw(); upd(); },
    set:function(o){ o=o||{};
      if(o.mode&&['boyle','charles','eos','maxwell'].indexOf(o.mode)>=0) setMode(o.mode);
      if(o.tB!=null&&TCOL[o.tB]){ setTempB(+o.tB); $('tempSel').value=String(o.tB); }
      if(o.graph==='pv'||o.graph==='inv'){ B.graph=o.graph; $('graphSel').value=o.graph; }
      if(o.V!=null){ if(mode==='eos'){ if(E.solve!=='V'){ E.V=+o.V; solveE(); } } else if(mode==='boyle'){ moveB(+o.V); } }
      if(o.auto!=null){ B.auto=!!o.auto; if(B.auto) autoPh(); }
      if(o.clear){ resetB(); resetC(); E.pin=null; M.keep=[]; }
      if(o.pC===1||o.pC===2){ C.p=101300*o.pC; $('pSel').value=String(C.p); recC(true); }
      if(o.t!=null){ C.t=clamp(+o.t,-150,227); recC(); }
      if(o.axis==='c'||o.axis==='k'){ C.axis=o.axis; $('axisSel').value=o.axis; }
      if(o.heat!=null) C.dir=o.heat>0?1:o.heat<0?-1:0;
      if(o.fill){ if(mode==='boyle'){ const v0=B.V; for(let v=46;v>=vminB();v-=1) moveB(v); moveB(v0); } else if(mode==='charles'){ const t0=C.t; for(let t=-150;t<=227;t+=13){ C.t=t; recC(true); } C.t=t0; recC(true); } }
      if(o.preset!=null&&(PRE[o.preset]||o.preset==='')){ preset(o.preset); $('presetSel').value=o.preset; }
      if(o.solve&&['p','V','T','n'].indexOf(o.solve)>=0){ E.solve=o.solve; $('solveSel').value=o.solve; }
      if(o.p!=null) E.p=+o.p; if(o.T!=null) E.T=+o.T; if(o.tE!=null) E.T=+o.tE+T0; if(o.n!=null) E.n=+o.n; if(o.VE!=null) E.V=+o.VE;
      if(o.pin!=null) E.pin=o.pin?{p:E.p,V:E.V,T:E.T,n:E.n}:null;
      solveE();
      if(o.gas&&GAS[o.gas]){ M.gas=o.gas; $('gasSel').value=o.gas; } if(o.tM!=null) M.T=Math.round(+o.tM)+T0;
      if(o.keep!=null){ if(o.keep){ M.keep.push({gas:M.gas,T:M.T}); if(M.keep.length>3) M.keep.shift(); } else M.keep=[]; }
      syncP(); if(o.scatter) scatter(); if(o.same){ sameStart(); } if(o.rate!==false) resetRate(); if(mode==='maxwell'){ if(!o.same) M.hist=null; histStep(0); }
      syncUI(); draw(); },
    get s(){ const c=cur(), w=want(); let s1=0, s2=0; P.forEach(function(p){ const v2=p.vx*p.vx+p.vy*p.vy+p.vz*p.vz; s1+=Math.sqrt(v2); s2+=v2; }); const v=vth(w.T,w.M);
      return {mode:mode,T:TT,p:c.p,V:c.V,Tk:c.T,n:c.n,pVoverT:c.p*c.V/c.T,N:P.length,rate:rate,rateExp:rateExp(),simP:imp/impExp(),
        meanSpeed:s1/P.length,rmsSpeed:Math.sqrt(s2/P.length),vp:v.p,vmean:v.a,vrms:v.r,keAvg:1.5*KB*w.T,
        boyle:{V:B.V,T:B.T,auto:B.auto,graph:B.graph,pts:B.pts.length,vis:B.vis},
        charles:{t:C.t,p:C.p,dir:C.dir,axis:C.axis,pts:C.pts.length},
        eos:{p:E.p,V:E.V,T:E.T,n:E.n,solve:E.solve,preset:E.preset,pin:E.pin},
        maxwell:{gas:M.gas,T:M.T,keep:M.keep,xmax:M.xm,hist:M.hist} }; } };
'''

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>気体の圧力は、飛び回っている<b>気体分子が容器の壁に衝突する</b>ことで生じます。温度が一定のとき、一定量の気体の体積 V は圧力 p に反比例し（<b>ボイルの法則</b>：pV＝一定）、圧力が一定のとき、体積 V は絶対温度 T に比例します（<b>シャルルの法則</b>：V/T＝一定）。この2つをまとめたものが<b>ボイル–シャルルの法則</b>（pV/T＝一定）で、物質量 n まで入れると<b>気体の状態方程式 pV＝nRT</b> になります。</p>
<p>単元：高等学校「化学」（1）物質の状態と平衡 ア（ア）物質の状態とその変化「気体の性質」、および「物理」（1）様々な運動 ア（オ）気体分子の運動「気体分子の運動と圧力」。4つの場面（ボイルの法則・シャルルの法則・状態方程式・分子の速さの分布）を、タブで切りかえて確かめます。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：「① ボイルの法則」でピストンを押しこみ、分子がピストンに当たる回数と圧力計の針が同時に変わるようすを見せます。注射器と圧力センサーを使う実験の前に予想を立てさせる場面や、実験のあとに「見えない分子の運動」で結果を説明する場面で使えます。</li>
<li><b>展開</b>：「② シャルルの法則」で加熱・冷却して V–T グラフに点を打ち、直線を左へのばすと −273℃ で体積が 0 に向かうことから、絶対温度を導入します。横軸をセルシウス温度から絶対温度に切りかえると、同じ直線が原点を通る比例のグラフになることを確かめられます。</li>
<li><b>まとめ・演習</b>：「③ 状態方程式」で、求める量を選んで残りの3つを決め、手で計算した答えと照らし合わせます。「④ 分子の速さの分布」は、物理の「気体分子の運動」や、化学の「気体分子のエネルギー分布と絶対温度」の説明に使えます。</li>
</ul>
<p>生徒への問いの例</p>
<ol>
<li>温度を変えずに体積を半分にすると、圧力は何倍になりますか。このとき、分子1個の速さは変わっていますか。変わったのは何ですか。</li>
<li>V–T グラフの直線を左にのばすと、体積が 0 になるのは何℃ですか。圧力を2倍にして同じ実験をすると、その温度は変わりますか。</li>
<li>同じ温度の水素と酸素では、どちらの分子が速く動いていますか。分子1個の平均の運動エネルギーはどうですか。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>気体の圧力と分子の運動</h3>
<p>気体分子は、いろいろな向きに、いろいろな速さで飛び回っています（熱運動）。分子が容器の壁に衝突してはね返るとき、壁は力を受けます。数えきれないほどの分子が次々に衝突するので、壁はたえず押され続けます。単位面積あたりのこの力が、気体の<b>圧力</b>です。</p>
<ul>
<li>体積を小さくすると、分子が同じ壁にもどってくるまでの時間が短くなり、<b>衝突の回数が増える</b>ので圧力が大きくなります（温度が同じなら、分子の速さは変わりません）。</li>
<li>温度を上げると、分子の運動が激しくなり、<b>衝突の回数も1回の衝突の強さも増える</b>ので、体積が同じなら圧力が大きくなります。</li>
<li>圧力を一定に保って温度を上げると、1回の衝突が強くなるぶん体積が増え、衝突の回数は減って、圧力は同じに保たれます。</li>
</ul>
<h3>ボイルの法則（温度一定）</h3>
<p><b>温度が一定のとき、一定量の気体の体積 V は圧力 p に反比例します</b>。式で書くと pV＝k（k は一定）、または p₁V₁＝p₂V₂ です。p–V グラフは双曲線（反比例のグラフ）になり、横軸を 1/V にとると原点を通る直線になります。1 mol の気体を 0℃（273 K）に保ったときの値は、次のとおりです。</p>
''' + T([["10", "2.269", "2.27"], ["20", "1.134", "2.27"], ["22.4", "1.013", "2.27"], ["30", "0.756", "2.27"], ["40", "0.567", "2.27"]],
        ["体積 V〔L〕", "圧力 p〔×10⁵ Pa〕", "p × V〔×10⁶ Pa·L〕"]) + '''
<h3>シャルルの法則（圧力一定）と絶対温度</h3>
<p><b>圧力が一定のとき、一定量の気体の体積 V は、温度が 1℃ 上がるごとに、0℃ のときの体積 V₀ の 1/273 ずつ増えます</b>。セルシウス温度を t〔℃〕とすると V＝V₀(1＋t/273) です。この直線を低温側へのばすと、t＝−273℃ で体積が 0 になります。この温度を<b>絶対零度</b>といい、絶対零度を原点（0 K）とし、目盛りの間隔をセルシウス温度と同じにした温度が<b>絶対温度</b> T〔K〕です。</p>
''' + P("<b>T〔K〕＝ t〔℃〕＋ 273</b>（くわしくは 273.15）。絶対温度を使うと、シャルルの法則は「<b>V は T に比例する</b>（V/T＝一定、V₁/T₁＝V₂/T₂）」と書けます。") + '''
<p>実際の気体は、絶対零度になる前に液体や固体になります（窒素は −196℃ で液体になります）。−273℃ で体積が 0 になるというのは、気体のままでいると考えた<b>理想気体</b>についての話で、グラフの低温側は点線（のばした線）でかいています。</p>
<h3>ボイル–シャルルの法則</h3>
<p>2つの法則をまとめると、<b>一定量の気体の体積 V は、圧力 p に反比例し、絶対温度 T に比例します</b>。式で書くと pV/T＝一定、または p₁V₁/T₁＝p₂V₂/T₂ です。</p>
''' + N("<b>例題</b>：27℃、1.0×10⁵ Pa で 6.0 L の気体を、127℃、2.0×10⁵ Pa にすると体積は何 L か。<br>T₁＝27＋273＝300 K、T₂＝127＋273＝400 K。V₂＝p₁V₁T₂ ÷ (T₁p₂)＝1.0×10⁵×6.0×400 ÷ (300×2.0×10⁵)＝<b>4.0 L</b>。温度は必ず絶対温度に直してから代入します。") + '''
<h3>気体の状態方程式 pV＝nRT</h3>
<p>0℃（273 K）、1.013×10⁵ Pa（標準状態）で、1 mol の気体の体積は気体の種類によらず 22.4 L です。この値を pV/T に入れると、1 mol あたりの一定値<b>気体定数 R</b> が求められます。</p>
<p>R＝pV ÷ (nT)＝1.013×10⁵ Pa × 22.4 L ÷ (1 mol × 273 K)＝<b>8.31×10³ Pa·L/(mol·K)</b></p>
<p>物質量が n〔mol〕のとき pV/T＝nR なので、<b>pV＝nRT</b> となります。これが気体の状態方程式で、p・V・T・n のうち3つがわかれば残りの1つが求められます。体積を m³ で表すと R＝8.31 Pa·m³/(mol·K)＝8.31 J/(mol·K) です。</p>
''' + T([["0℃・1.013×10⁵ Pa で 1.00 mol の体積", "V＝nRT/p＝1.00×8.31×10³×273 ÷ (1.013×10⁵)", "22.4 L"],
         ["27℃・1.0×10⁵ Pa で 1.00 mol の体積", "V＝1.00×8.31×10³×300 ÷ (1.0×10⁵)", "24.9 L"],
         ["27℃・8.3 L の容器に 0.50 mol を入れたときの圧力", "p＝nRT/V＝0.50×8.31×10³×300 ÷ 8.3", "1.5×10⁵ Pa"],
         ["1.0×10⁵ Pa・16.6 L・0.50 mol のときの温度", "T＝pV/(nR)＝1.0×10⁵×16.6 ÷ (0.50×8.31×10³)", "400 K（127℃）"],
         ["0℃・1.013×10⁵ Pa で 5.6 L の気体の物質量", "n＝pV/(RT)＝1.013×10⁵×5.6 ÷ (8.31×10³×273)", "0.25 mol"]],
        ["求めるもの", "式", "答え"]) + N(
    "<b>分子量を求める</b>：質量 w〔g〕、モル質量 M〔g/mol〕の気体では n＝w/M なので、pV＝(w/M)RT、つまり M＝wRT/(pV) です。たとえば 27℃、1.0×10⁵ Pa で体積 2.49 L、質量 2.8 g の気体のモル質量は、M＝2.8×8.31×10³×300 ÷ (1.0×10⁵×2.49)≒28 g/mol（分子量 28。窒素にあたります）。") + '''
<h3>気体分子の速さと、その分布</h3>
<p>同じ温度でも、気体分子の速さはそろっていません。分子どうしが衝突するたびに速さが変わり、全体としては、おそい分子から速い分子までが決まった割合で混ざった状態になります。この速さの分布を<b>マクスウェル分布</b>といいます（分布の式そのものは高校の範囲をこえますが、山の形と温度による変化は「化学」でも扱います）。温度が高いほど、山は右（速い側）へ広がって低くなり、同じ温度なら、分子量の小さい気体ほど山が右にあります。</p>
<p>「物理」では、分子の運動から圧力を計算して状態方程式と比べることで、分子1個の平均の運動エネルギーが絶対温度だけで決まることを学びます。</p>
<p>(1/2)m v²の平均＝(3/2)kT（k＝R/N<sub>A</sub>＝1.38×10⁻²³ J/K：ボルツマン定数）　→　<b>根二乗平均速度 √(v²の平均)＝√(3RT/M)</b>（M はモル質量〔kg/mol〕）</p>
''' + T([["水素 H₂", "2.0", "1845", "1934"], ["ヘリウム He", "4.0", "1304", "1367"], ["窒素 N₂", "28", "493", "517"], ["酸素 O₂", "32", "461", "483"], ["二酸化炭素 CO₂", "44", "393", "412"]],
        ["気体", "分子量", "0℃（273 K）の根二乗平均速度〔m/s〕", "27℃（300 K）の根二乗平均速度〔m/s〕"]) + '''
<p>表の値は √(3RT/M) に R＝8.31 J/(mol·K) を入れて計算したものです。27℃ の窒素では、最も確からしい速さ（山の頂上）√(2RT/M) が約 422 m/s、平均の速さ √(8RT/(πM)) が約 476 m/s、根二乗平均速度が約 517 m/s で、この順に大きくなります。分子1個の平均の運動エネルギーは、27℃（300 K）ならどの気体でも (3/2)kT＝6.21×10⁻²¹ J です。</p>
''' + N("<b>このシミュレーションで単純化している点</b><ul style=\"margin:6px 0 0;padding-left:20px\">"
    "<li>画面の分子は 1 mol あたり120個（④は200個）で、実際の数（1 mol で 6.02×10²³ 個）や大きさ・速さを大きく縮めた模式図です。分子の速さは絶対温度の平方根に比例させ、①〜③は窒素分子の速さをもとにしています。</li>"
    "<li><b>圧力計の値は、気体の状態方程式 pV＝nRT で計算した値</b>です（図の中の分子の衝突から求めた値ではありません）。「ピストンへの衝突」の回数は図の中の分子を実際に数えたもので、分子の数が少ないため、ゆらぎがあります。図の中の分子がピストンにあたえる力積から求めた圧力は、長い時間で平均すると、状態方程式どおり nT/V に比例します（体積・温度・物質量を変えた8通りで確かめ、差は約2%以内でした）。</li>"
    "<li>分子は3方向の速度をもつものとして計算し、画面にはそのうち2方向の動きだけをかいています。①〜③では、理想気体として分子の大きさを考えず、分子どうしの衝突は省いています（分子は壁とだけ衝突します）。④では、分子どうしの衝突を、向きをランダムに変える簡単な規則で表しています。</li>"
    "<li>気体は理想気体として扱っています。実在気体は、低温・高圧では分子間力や分子自身の体積の影響で、状態方程式からずれます。</li>"
    "<li>①は温度を一定に保ちながら（まわりと熱をやりとりしながら）ゆっくり体積を変える場合、②は圧力を一定に保つ場合です。</li></ul>") + '''

<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「高等学校学習指導要領（平成30年告示）解説 理科編 理数編」化学 (1) 物質の状態と平衡 ア(ｱ) 物質の状態とその変化 ㋑気体の性質、物理 (1) 様々な運動 ア(ｵ) 気体分子の運動 ㋐気体分子の運動と圧力（''' + A(MEXT_KOU, "文部科学省 学習指導要領のページ") + '''）</li>
<li>高等学校「化学」の教科書（気体の性質：ボイルの法則、シャルルの法則、ボイル–シャルルの法則、気体の状態方程式、気体分子の熱運動と速さの分布）</li>
<li>高等学校「物理」の教科書（気体分子の運動：気体分子の運動と圧力、平均の運動エネルギーと絶対温度、根二乗平均速度）</li>
<li>国立天文台 編「理科年表」（気体定数 8.314 J/(mol·K)、アボガドロ定数 6.022×10²³ /mol、ボルツマン定数 1.381×10⁻²³ J/K、0℃＝273.15 K）</li>
</ul>
'''

sim(slug="boyle-charles", cat="rika", emoji="🎈", score=82,
    title="ボイル・シャルルの法則と気体の状態方程式のシミュレーター（気体分子の運動と圧力）",
    title_tag="ボイルの法則・シャルルの法則・気体の状態方程式のシミュレーター｜気体分子の運動と圧力・絶対温度・マクスウェル分布（高校化学・物理）",
    meta_desc="ピストンを押すと気体分子が壁に当たる回数が増えて圧力が上がる。p–Vグラフの双曲線（ボイルの法則）、V–Tグラフの直線と絶対零度（シャルルの法則）、pV＝nRTの計算機、分子の速さの分布（マクスウェル分布）までを動かして確かめる高校化学・物理の無料シミュレーター。",
    og_title="ボイル・シャルルの法則と気体の状態方程式のシミュレーター（気体分子の運動と圧力）",
    og_desc="ピストンを押し引きして p–V グラフの双曲線を、加熱・冷却して V–T グラフの直線と絶対零度を確かめる。pV＝nRT の計算機と、気体分子の速さの分布（マクスウェル分布）つき。",
    card_desc="ピストンを押すと分子の衝突が増えて圧力が上がる。p–Vの双曲線、V–Tの直線と絶対零度、pV＝nRTの計算まで。",
    lead="ピストンつきの容器の中を飛び回る気体分子を見ながら、ボイルの法則（温度一定で p と V は反比例）、シャルルの法則（圧力一定で V は絶対温度に比例）、ボイル–シャルルの法則、気体の状態方程式 pV＝nRT を確かめられます。ピストンを指で押し引きすると p–V グラフに点が打たれ、加熱・冷却すると V–T グラフの直線が −273℃（絶対零度）へ向かうようすがわかります。分子の速さの分布（マクスウェル分布）も、温度と気体の種類を変えて比べられます。",
    model="高校化学 気体の性質／高校物理 気体分子の運動",
    level="高校（化学・物理）",
    unit="高等学校 化学（1）物質の状態と平衡 ア（ア）物質の状態とその変化 ㋑気体の性質／物理（1）様々な運動 ア（オ）気体分子の運動 ㋐気体分子の運動と圧力",
    canvas=STAGE,
    controls=select("tempSel", "温度（一定に保つ）", [("273", "0℃（273 K）"), ("300", "27℃（300 K）"), ("400", "127℃（400 K）"), ("546", "273℃（546 K）")])
           + select("graphSel", "グラフの横軸", [("pv", "体積 V（p–V グラフ）"), ("inv", "体積の逆数 1/V（p–1/V グラフ）")])
           + slider("tC", "温度 t", -150, 227, 0, 1)
           + select("pSel", "圧力（一定に保つ）", [("101300", "1.013×10⁵ Pa"), ("202600", "2.026×10⁵ Pa（2倍）")])
           + select("axisSel", "グラフの横軸", [("c", "セルシウス温度 t〔℃〕"), ("k", "絶対温度 T〔K〕")])
           + select("solveSel", "求める量", [("V", "体積 V"), ("p", "圧力 p"), ("T", "温度 T"), ("n", "物質量 n")])
           + select("presetSel", "例題", [("std", "標準状態（0℃・1.013×10⁵ Pa）で 1.00 mol の体積"), ("r27", "27℃・1.0×10⁵ Pa で 1.00 mol の体積"), ("pres", "27℃・8.3 L に 0.50 mol → 圧力"), ("temp", "1.0×10⁵ Pa・16.6 L・0.50 mol → 温度"), ("mol", "0℃・1.013×10⁵ Pa・5.6 L → 物質量"), ("", "（自分で決める）")])
           + slider("p3", "圧力 p", 0.2, 5, 1.01, 0.01)
           + slider("V3", "体積 V", 2, 48, 22.4, 0.1)
           + slider("t3", "温度 t", -173, 327, 0, 1)
           + slider("n3", "物質量 n", 0.1, 2.5, 1, 0.01)
           + select("gasSel", "気体の種類", [("N2", "窒素 N₂（分子量 28）"), ("H2", "水素 H₂（分子量 2.0）"), ("He", "ヘリウム He（分子量 4.0）"), ("O2", "酸素 O₂（分子量 32）"), ("CO2", "二酸化炭素 CO₂（分子量 44）")])
           + slider("tM", "温度 t", -173, 727, 27, 1),
    buttons=btn("b1", "▶ 自動で押し引き", True) + btn("b2", "⏮ 点を消す") + btn("b3", "⏮ 点を消す"),
    stats=stats([("s1", "圧力 p", True), ("s2", "体積 V", False), ("s3", "p × V（一定）", False), ("s4", "ピストンへの衝突（図の中）", False)]),
    legend="丸は気体分子で、色は速さ（青＝おそい、赤＝速い）、うしろの線は進んできた向きを表します。①③は図の中を指で上下にドラッグするとピストンが動きます。圧力計の値は気体の状態方程式で計算した値です。分子の数・大きさ・速さは、実際と大きく変えた模式図です（1 mol あたり120個でかいています）。",
    article=ARTICLE,
    faqs=[("ボイルの法則とは何ですか？", "温度が一定のとき、一定量の気体の体積 V は圧力 p に反比例する、という法則です。式では pV＝一定（p₁V₁＝p₂V₂）と書きます。体積を半分にすると、分子が壁に衝突する回数が2倍になり、圧力は2倍になります。"),
          ("シャルルの法則とは何ですか？ なぜ −273℃ が出てくるのですか？", "圧力が一定のとき、一定量の気体の体積は、温度が1℃上がるごとに0℃のときの体積の1/273ずつ増える、という法則です。この関係をグラフにして低温側へのばすと、−273℃で体積が0になります。この温度を絶対零度（0 K）とし、T〔K〕＝t〔℃〕＋273 で表す温度が絶対温度です。絶対温度を使うと「体積は絶対温度に比例する（V/T＝一定）」と書けます。"),
          ("気体定数 R の値と単位は？", "圧力を Pa、体積を L で表すとき R＝8.31×10³ Pa·L/(mol·K) です。体積を m³ で表すと R＝8.31 Pa·m³/(mol·K)＝8.31 J/(mol·K) になります。0℃・1.013×10⁵ Pa で 1 mol の気体が 22.4 L を占めることから、R＝1.013×10⁵×22.4÷273 で求められます。"),
          ("27℃、1.0×10⁵ Pa で 1 mol の気体の体積は何 L ですか？", "V＝nRT/p＝1.00×8.31×10³×300÷(1.0×10⁵)＝24.9 L です。0℃・1.013×10⁵ Pa（標準状態）の 22.4 L より大きくなります。温度は 27＋273＝300 K と、絶対温度に直してから代入します。"),
          ("温度を上げると圧力が大きくなるのはなぜですか？", "温度が高いほど気体分子の熱運動が激しくなり、分子の速さが大きくなるからです。体積が同じなら、分子が壁に衝突する回数が増え、1回の衝突で壁を押す強さも大きくなるので、圧力は絶対温度に比例して大きくなります。"),
          ("同じ温度なら、どの気体の分子も同じ速さですか？", "ちがいます。同じ温度では、分子1個の平均の運動エネルギーはどの気体でも同じ（(3/2)kT）ですが、速さは分子量の小さい気体ほど大きくなります。根二乗平均速度は √(3RT/M) で、27℃では水素が約1934 m/s、窒素が約517 m/s、二酸化炭素が約412 m/s です。また、同じ気体の中でも分子の速さはそろっておらず、マクスウェル分布とよばれる分布をしています。")],
    rel=[("joutai-henka", "🧊", "状態変化と粒子のシミュレーター（固体・液体・気体）"),
         ("kuuki-mizu", "💉", "とじこめた空気と水のシミュレーター（注射器をおすと）"),
         ("kumo-dekikata", "☁️", "雲のでき方シミュレーター（上昇気流・断熱膨張・露点・フェーン現象・ペットボトル実験）"),
         ("diffusion", "🫧", "拡散シミュレーター"),
         ("denshi-haichi", "⚛️", "原子の構造と電子配置のシミュレーター（周期表・価電子・イオン）")],
    js=JS)
