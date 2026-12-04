# -*- coding: utf-8 -*-
"""理科の授業向けシミュ（高校 生物基礎：免疫）（2026-12-04）
   meneki … 生物基礎（2）ヒトの体の調節 ア（ｲ）免疫 ㋐免疫の働き
            ①3つの防御（物理的・化学的防御／自然免疫＝食作用・NK細胞／獲得免疫へ）
            ②獲得免疫のしくみ（抗原提示→ヘルパーT細胞→B細胞→形質細胞→抗体＝体液性免疫／キラーT細胞＝細胞性免疫／記憶細胞）
            ③一次応答と二次応答（抗体の量–日数のグラフ・別の抗原・ワクチン）
            ④免疫の異常（花粉症・自己免疫疾患・エイズ・血清療法）
   ③のグラフは模式図。めやすにした値と出どころ：
     一次応答で抗体が検出されるまで 5〜7日（Mayer, Univ. of South Carolina）→ 6日
     一次応答の最大 接種後4週間／二次応答の最大 7日以内（古市 2017・厚生労働省サイト掲載の予防接種基礎講座資料）
     抗原に反応できるB細胞は初回のあと約10〜100倍（Janeway Immunobiology 5th ed. Ch.10）→ 相乗平均 √1000≒31.6倍を最大値の比に
     最大のあとの減り方：IgG の半減期 21日（BioNumbers ID 104765）
     ④エイズ：健康なとき 700〜1500個/µL、200個未満で免疫不全状態（厚生労働省サイト「HIV検査・相談マップ」）"""
from common import slider, select, btn, stats, T, N, P

SIMS = []

MEXT_KOU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1407074.htm"
MAYER = "https://www.microbiologybook.org/mayer/Ab%20formation2000.htm"
OPENSTAX = "https://openstax.org/books/microbiology/pages/18-4-b-lymphocytes-and-humoral-immunity"
FURUICHI = "https://www.mhlw.go.jp/file/06-Seisakujouhou-10900000-Kenkoukyoku/0000167043.pdf"
MHLW51 = "https://www.mhlw.go.jp/content/10900000/001231909.pdf"
JANEWAY = "https://www.ncbi.nlm.nih.gov/books/NBK27158/"
BIONUM = "https://bionumbers.hms.harvard.edu/bionumber.aspx?id=104765"
HIVMAP = "https://www.mhlw.go.jp/hivkensa/knowledge/whatis/"
MSD = "https://www.msdmanuals.com/ja-jp/home/15-%E5%85%8D%E7%96%AB%E3%81%AE%E7%97%85%E6%B0%97/%E5%85%8D%E7%96%AB%E7%B3%BB%E3%81%AE%E7%94%9F%E7%89%A9%E5%AD%A6/%E7%8D%B2%E5%BE%97%E5%85%8D%E7%96%AB"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)

STAGE = r'''
<style>
.mk-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.mk-tabs button{flex:1 1 130px;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 8px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink-2);cursor:pointer;line-height:1.3;}
.mk-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
</style>
<div class="mk-tabs" role="tablist">
  <button type="button" data-m="1" class="on">① 3つの防御</button>
  <button type="button" data-m="2">② 獲得免疫</button>
  <button type="button" data-m="3">③ 一次・二次応答</button>
  <button type="button" data-m="4">④ 免疫の異常</button>
</div>
<canvas id="cv" class="lab light" width="640" height="520" aria-label="皮膚や粘膜、食作用をする白血球が病原体を防ぐようす"></canvas>
'''

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); let W=cv.width,H=cv.height; const ctx=cv.getContext('2d');
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
  const mq=window.matchMedia?window.matchMedia('(max-width:540px)'):{matches:false};
  let nar=false, forceNar=null, clk=0;
  function sizeCv(){ nar=forceNar==null?!!mq.matches:forceNar; W=nar?420:640; H=nar?600:520; cv.width=W*dpr; cv.height=H*dpr; ctx.setTransform(dpr,0,0,dpr,0,0); }
  // ---- 文字・図形
  function tx(s,x,y,size,col,align,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.fillStyle=col; ctx.textAlign=align||'left'; ctx.fillText(s,x,y); ctx.textAlign='left'; }
  function tw(s,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(s).width; }
  function rr(x,y,w,h,r){ r=Math.min(r,w/2,h/2); ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function pill(s,x,y,size,col,bg,align){ const w=tw(s,size,true)+12; let x0=align==='left'?x:(align==='right'?x-w:x-w/2); x0=clamp(x0,2,W-w-2); rr(x0,y-size,w,size+7,6); ctx.fillStyle=bg||'rgba(255,255,255,.92)'; ctx.fill(); tx(s,x0+6,y+1,size,col,'left',true); }
  function toks(s){ return s.match(/[A-Za-z0-9+\-−.〜µ]+[、。）」]*|\n|[^\n][、。）」]*/g)||[]; }
  function lines(s,maxW,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; const out=[]; let cur='';
    toks(s).forEach(k=>{ if(k==='\n'){ out.push(cur); cur=''; return; } if(cur&&ctx.measureText(cur+k).width>maxW){ out.push(cur); cur=k===' '?'':k; } else cur+=k; });
    if(cur) out.push(cur); return out; }
  function para(s,x,y,maxW,size,col,lh,bold){ const L=lines(s,maxW,size,bold); L.forEach((l,i)=>tx(l,x,y+i*lh,size,col,'left',bold)); return L.length; }
  function capBox(s,y,h,col){ rr(8,y,W-16,h,8); ctx.fillStyle='#f8fafc'; ctx.fill(); ctx.strokeStyle=col||'#94a3b8'; ctx.lineWidth=1.5; ctx.stroke(); para(s,16,y+17,W-32,12.5,'#0f172a',17); }
  const sm=x=>x*x*(3-2*x);
  function ez(u,a,b){ return u<=a?0:(u>=b?1:sm((u-a)/(b-a))); }
  function mix(p,q,f){ return [p[0]+(q[0]-p[0])*f,p[1]+(q[1]-p[1])*f]; }
  function al(a){ ctx.globalAlpha=clamp(a,0,1); }
  function ball(x,y,r,fill,stroke,lw){ ctx.beginPath(); ctx.arc(x,y,Math.max(0.1,r),0,6.3); ctx.fillStyle=fill; ctx.fill(); if(stroke){ ctx.strokeStyle=stroke; ctx.lineWidth=lw||1.6; ctx.stroke(); } }
  function hexa(x,y,r,col){ ctx.beginPath(); for(let i=0;i<6;i++){ const a=i*Math.PI/3+0.5; ctx.lineTo(x+Math.cos(a)*r,y+Math.sin(a)*r); } ctx.closePath(); ctx.fillStyle=col; ctx.fill(); }
  // 抗原の形（A＝▲、B＝■、C＝●、D＝◆）と、それに合うくぼみ（受容体・抗体の先）
  const AGC={A:'#dc2626',B:'#16a34a',C:'#2563eb',D:'#d97706'}, ABC={A:'#991b1b',B:'#166534',C:'#1e40af',D:'#92400e'}, AGM={A:'▲',B:'■',C:'●',D:'◆'}, ORD=['A','B','C'];
  function other(t,k){ return ORD[(ORD.indexOf(t)+k)%3]; }
  function ag(x,y,r,t,rot){ ctx.save(); ctx.translate(x,y); if(rot) ctx.rotate(rot); ctx.fillStyle=AGC[t]; ctx.beginPath();
    if(t==='A'){ ctx.moveTo(0,-r); ctx.lineTo(r*0.95,r*0.75); ctx.lineTo(-r*0.95,r*0.75); ctx.closePath(); }
    else if(t==='B') ctx.rect(-r*0.8,-r*0.8,r*1.6,r*1.6);
    else if(t==='C') ctx.arc(0,0,r*0.9,0,6.3);
    else { ctx.moveTo(0,-r); ctx.lineTo(r*0.8,0); ctx.lineTo(0,r); ctx.lineTo(-r*0.8,0); ctx.closePath(); }
    ctx.fill(); ctx.restore(); }
  function sock(x,y,r,t,a,col,lw,bound){ ctx.save(); ctx.translate(x,y); ctx.rotate(a+Math.PI/2);
    if(bound){ ctx.fillStyle=AGC[bound]; ctx.beginPath();
      if(bound==='A'||bound==='D'){ ctx.moveTo(0,-0.1*r); ctx.lineTo(r*0.95,-1.5*r); if(bound==='D') ctx.lineTo(0,-2.7*r); ctx.lineTo(-r*0.95,-1.5*r); ctx.closePath(); }
      else if(bound==='B') ctx.rect(-0.8*r,-1.7*r,1.6*r,1.6*r); else ctx.arc(0,-0.85*r,0.85*r,0,6.3);
      ctx.fill(); }
    ctx.strokeStyle=col; ctx.lineWidth=lw||2; ctx.lineJoin='round'; ctx.lineCap='round'; ctx.beginPath();
    if(t==='A'||t==='D'){ ctx.moveTo(-r,-r*1.2); ctx.lineTo(0,0); ctx.lineTo(r,-r*1.2); }
    else if(t==='B'){ ctx.moveTo(-r,-r*1.1); ctx.lineTo(-r,0); ctx.lineTo(r,0); ctx.lineTo(r,-r*1.1); }
    else ctx.arc(0,-r*0.9,r,0,Math.PI);
    ctx.stroke(); ctx.restore(); }
  function abY(x,y,s,t,rot,bound){ ctx.save(); ctx.translate(x,y); ctx.rotate(rot||0); ctx.strokeStyle=ABC[t]; ctx.lineWidth=Math.max(1.7,s*0.2); ctx.lineCap='round';
    ctx.beginPath(); ctx.moveTo(0,s); ctx.lineTo(0,0); ctx.lineTo(-s*0.6,-s*0.7); ctx.moveTo(0,0); ctx.lineTo(s*0.6,-s*0.7); ctx.stroke();
    sock(-s*0.6,-s*0.7,s*0.3,t,-2.28,ABC[t],Math.max(1.5,s*0.17),bound); sock(s*0.6,-s*0.7,s*0.3,t,-0.86,ABC[t],Math.max(1.5,s*0.17)); ctx.restore(); }
  // 細胞
  function lymph(x,y,r,kind,t,a,o){ o=o||{}; const C={h:['#bfdbfe','#1d4ed8','#3b82f6'],k:['#e9d5ff','#7e22ce','#a855f7'],b:['#fef08a','#a16207','#ca8a04']}[kind];
    if(o.glow) ball(x,y,r+8,'rgba(250,204,21,.4)');
    const n=kind==='b'?3:1; for(let i=0;i<n;i++){ const aa=a+(i-(n-1)/2)*0.8, c=Math.cos(aa), s=Math.sin(aa); ctx.strokeStyle=C[1]; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(x+c*r,y+s*r); ctx.lineTo(x+c*(r+7),y+s*(r+7)); ctx.stroke(); sock(x+c*(r+7),y+s*(r+7),4.2,t,aa,ABC[t],2,(o.bound&&i===(n-1)/2)?o.bound:null); }
    ball(x,y,r,o.gray?'#e2e8f0':C[0],o.gray?'#64748b':C[1]); ball(x-r*0.06,y+r*0.04,r*0.62,o.gray?'#94a3b8':C[2]);
    if(o.mem){ ctx.setLineDash([3,3]); ctx.strokeStyle='#0f172a'; ctx.lineWidth=1.6; ctx.beginPath(); ctx.arc(x,y,r+12,0,6.3); ctx.stroke(); ctx.setLineDash([]); tx('記',x,y+r*0.3,r*0.82,'#fff','center',true); } }
  function plasma(x,y,r){ ctx.beginPath(); ctx.ellipse(x,y,r*1.35,r*1.05,0,0,6.3); ctx.fillStyle='#fed7aa'; ctx.fill(); ctx.strokeStyle='#c2410c'; ctx.lineWidth=1.6; ctx.stroke(); ball(x-r*0.55,y,r*0.46,'#ea580c');
    ctx.strokeStyle='rgba(194,65,12,.55)'; ctx.lineWidth=1; for(let i=0;i<3;i++){ ctx.beginPath(); ctx.arc(x-r*0.55,y,r*(0.78+i*0.3),-0.75,0.75); ctx.stroke(); } }
  function dcell(x,y,r,t){ const n=7; ctx.beginPath(); for(let i=0;i<n*2;i++){ const a=i*Math.PI/n+0.2, q=i%2?r*0.55:r*(1.25+0.06*Math.sin(clk*2+i)); const px=x+Math.cos(a)*q, py=y+Math.sin(a)*q; if(i) ctx.lineTo(px,py); else ctx.moveTo(px,py); }
    ctx.closePath(); ctx.fillStyle='#99f6e4'; ctx.fill(); ctx.strokeStyle='#0f766e'; ctx.lineWidth=1.6; ctx.lineJoin='round'; ctx.stroke(); ball(x,y,r*0.4,'#14b8a6');
    if(t){ for(let i=0;i<n;i++){ const a=i*2*Math.PI/n+0.2; ag(x+Math.cos(a)*(r*1.25+4),y+Math.sin(a)*(r*1.25+4),3.8,t); } } }
  function macro(x,y,r,act){ if(act) ball(x,y,r+8,'rgba(251,113,133,.32)'); const n=10; ctx.beginPath(); for(let i=0;i<n;i++){ const a=i*2*Math.PI/n, q=r*(1+0.12*Math.sin(clk*1.7+i*2.1)); const px=x+Math.cos(a)*q, py=y+Math.sin(a)*q*0.86; if(i) ctx.lineTo(px,py); else ctx.moveTo(px,py); }
    ctx.closePath(); ctx.fillStyle='#fecdd3'; ctx.fill(); ctx.strokeStyle='#be123c'; ctx.lineWidth=1.6; ctx.lineJoin='round'; ctx.stroke(); ctx.beginPath(); ctx.ellipse(x-r*0.2,y,r*0.42,r*0.3,0.5,0,6.3); ctx.fillStyle='#e11d48'; ctx.fill(); }
  function neutro(x,y,r){ ball(x,y,r,'#ede9fe','#6d28d9'); [[-0.35,-0.1],[0.1,-0.3],[0.3,0.2]].forEach(o=>ball(x+o[0]*r,y+o[1]*r,r*0.33,'#7c3aed')); }
  function nkc(x,y,r){ ball(x,y,r,'#e2e8f0','#334155'); ball(x-r*0.15,y,r*0.5,'#64748b'); [[0.5,-0.4],[0.55,0.3],[0.1,0.65]].forEach(o=>ball(x+o[0]*r,y+o[1]*r,1.7,'#0f172a')); }
  function patho(x,y,r,t,vir){ if(vir) hexa(x,y,r,'#78716c'); else ball(x,y,r,'#a8a29e','#57534e',1.2); for(let i=0;i<4;i++){ const a=i*Math.PI/2+0.6; ag(x+Math.cos(a)*(r+2.5),y+Math.sin(a)*(r+2.5),Math.max(2.2,r*0.42),t); } }
  function bcell(x,y,w,h,st,t,dir){ rr(x-w/2,y-h/2,w,h,Math.min(w,h)*0.28); ctx.fillStyle=st?'#fecaca':'#fde6d2'; ctx.fill(); ctx.strokeStyle=st?'#dc2626':'#d6a37a'; ctx.lineWidth=1.5; ctx.stroke(); ball(x,y,Math.min(w,h)*0.2,st?'#f87171':'#e0b48c');
    if(st){ [[-0.3,-0.24],[0.3,0.22],[0.28,-0.26],[-0.3,0.26]].forEach(o=>hexa(x+o[0]*w,y+o[1]*h,2.6,'#78716c')); if(t) ag(x,y+(dir||-1)*(h/2+4),4,t); } }
  function zone(Z,label,fill,stroke,right){ rr(Z.x,Z.y,Z.w,Z.h,12); ctx.fillStyle=fill; ctx.fill(); ctx.strokeStyle=stroke; ctx.lineWidth=1.5; ctx.stroke(); if(label) tx(label,right?Z.x+Z.w-8:Z.x+8,Z.y+15,nar?10.5:11,stroke,right?'right':'left',true); }
  function mark(ok,x,y){ pill(ok?'◎ 形が合う':'✕ 合わない',x,y,nar?10:10.5,'#fff',ok?'#16a34a':'#64748b'); }
  function arrow(x0,y0,x1,y1,col,lw){ const a=Math.atan2(y1-y0,x1-x0), h=5+lw*1.4; ctx.strokeStyle=col; ctx.fillStyle=col; ctx.lineWidth=lw; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(x0,y0); ctx.lineTo(x1-Math.cos(a)*h*0.7,y1-Math.sin(a)*h*0.7); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x1-Math.cos(a-0.45)*h,y1-Math.sin(a-0.45)*h); ctx.lineTo(x1-Math.cos(a+0.45)*h,y1-Math.sin(a+0.45)*h); ctx.closePath(); ctx.fill(); }

  // ===== 状態
  const S={scene:1,ent:'wound',imm:'tai',ag:'A',sc3:'same',d2:42,th:'kafun',cd4:1100,spd:1,paused:false};

  // ===== ① 3つの防御
  const P1={}; S.P1=P1;
  function lay1(){ P1.by=nar?50:54; P1.ey=P1.by+20; P1.eh=30; P1.ty=P1.ey+P1.eh; P1.capH=nar?108:74; P1.capY=H-P1.capH-8; P1.chY=P1.capY-30; P1.vh=30; P1.vy=P1.chY-12-P1.vh;
    P1.nc=nar?9:13; P1.cw=W/P1.nc; P1.gi=Math.floor(P1.nc/2)-1; P1.g0=P1.gi*P1.cw; P1.g1=(P1.gi+2)*P1.cw; P1.ly=P1.ty+(P1.vy-P1.ty)*0.5; }
  function reset1(){ lay1(); const mid=(P1.ty+P1.vy)/2; P1.pa=[]; P1.cells=[]; for(let i=0;i<P1.nc;i++) P1.cells.push({inf:0,dead:0,t:0});
    const mk=(k,x,y,r,sp,ex)=>Object.assign({k:k,x:x,y:y,hx:x,hy:y,r:r,sp:sp,busy:0,fade:1,st:'home'},ex||{});
    P1.ph=[mk('m',W*0.22,mid+30,18,40),mk('d',W*0.70,mid-4,14,48),mk('n',W*0.15,P1.vy+P1.vh/2,10,78,{st:'vessel',d0:0.5}),mk('n',W*0.6,P1.vy+P1.vh/2,10,78,{st:'vessel',d0:1.3})];
    P1.nk=mk('k',W*0.86,P1.ty+50,11,60,{tg:-1}); P1.cnt={stop:0,eat:0,nk:0,dc:0,ent:0,inf:0,all:0}; P1.lit=[0,0,0]; P1.infl=0; P1.seq=0; }
  function isGap(i){ return S.ent==='wound'&&(i===P1.gi||i===P1.gi+1); }
  function pickCell(x){ let b=null, bd=1e9; P1.cells.forEach((c,i)=>{ if(c.inf||c.dead||isGap(i)) return; const d=Math.abs((i+0.5)*P1.cw-x); if(d<bd){ bd=d; b=i; } }); return b; }
  function infect(i){ const c=P1.cells[i]; if(c&&!c.inf&&!c.dead&&!isGap(i)){ c.inf=1; c.t=0; P1.cnt.inf++; } }
  function spawn1(n,x0){ for(let i=0;i<n;i++){ if(P1.pa.length>40) return; const id=P1.seq++; let x=x0!=null?x0:rnd(16,W-16); if(x0==null&&S.ent==='wound'&&id%2===0) x=rnd(P1.g0+14,P1.g1-14);
      P1.pa.push({x:x,y:x0!=null?8:-8-i*13,vir:id%3===2,st:'air',t:0,ph:rnd(0,6.28),a:rnd(0,6.28),ci:null,cl:null}); P1.cnt.all++; } }
  function upd1(d){ const inT=[];
    P1.pa.forEach(p=>{ p.t+=d;
      if(p.st==='air'){ p.y+=40*d; p.x=clamp(p.x+Math.sin(p.t*2+p.ph)*14*d,8,W-8);
        if(p.y>=P1.by-5){ if(S.ent==='wound'&&p.x>P1.g0+6&&p.x<P1.g1-6) p.st='fall';
          else if(S.ent==='muc'){ const ci=clamp(Math.floor(p.x/P1.cw),0,P1.nc-1), c=P1.cells[ci]; p.t=0; if(p.vir&&!c.inf&&!c.dead){ p.st='pen'; p.ci=ci; } else p.st='swept'; }
          else { p.st='stuck'; p.t=0; } } }
      else if(p.st==='fall'){ p.y+=40*d; if(p.y>P1.ty+12){ p.st='in'; p.t=0; P1.cnt.ent++; } }
      else if(p.st==='stuck'){ if(p.t>1.5){ p.st='gone'; P1.cnt.stop++; P1.lit[0]=2.5; } }
      else if(p.st==='swept'){ p.y=Math.min(p.y+12*d,P1.by+7); p.x-=46*d; if(p.x<-12||p.t>4){ p.st='gone'; P1.cnt.stop++; P1.lit[0]=2.5; } }
      else if(p.st==='pen'){ const X=(p.ci+0.5)*P1.cw, Y=P1.ey+P1.eh/2; p.x+=(X-p.x)*Math.min(1,d*2.5); p.y+=(Y-p.y)*Math.min(1,d*1.6); if(p.t>1.6){ p.st='gone'; infect(p.ci); } }
      else if(p.st==='in'){ p.cl=null;
        if(p.vir&&p.t>1.2){ if(p.ci==null||P1.cells[p.ci].inf||P1.cells[p.ci].dead||isGap(p.ci)) p.ci=pickCell(p.x);
          if(p.ci!=null){ const dx=(p.ci+0.5)*P1.cw-p.x, dy=P1.ty-2-p.y, L=Math.hypot(dx,dy)||1; p.x+=dx/L*30*d; p.y+=dy/L*30*d; if(L<6){ p.st='gone'; infect(p.ci); return; } } }
        else { if(Math.random()<2*d) p.a+=randn(); p.x+=Math.cos(p.a)*22*d; p.y+=Math.sin(p.a)*22*d+(p.y<P1.ty+50?14*d:0); }
        if(p.x<10){ p.x=10; p.a=Math.PI-p.a; } else if(p.x>W-10){ p.x=W-10; p.a=Math.PI-p.a; }
        if(!p.vir||p.t<=1.2){ if(p.y<P1.ty+10){ p.y=P1.ty+10; p.a=Math.abs(p.a%6.283); } else if(p.y>P1.vy-12){ p.y=P1.vy-12; p.a=-Math.abs(p.a%6.283); } }
        inT.push(p); }
      else if(p.st==='eaten'){ const o=p.by; p.x+=(o.x-p.x)*Math.min(1,d*6); p.y+=(o.y-p.y)*Math.min(1,d*6); if(p.t>1.1) p.st='gone'; } });
    P1.pa=P1.pa.filter(p=>p.st!=='gone');
    P1.cells.forEach((c,i)=>{ c.t+=d; if(c.dead&&c.t>7) c.dead=0; if(c.inf&&c.t>6&&P1.pa.length<16){ c.t=0; P1.pa.push({x:(i+0.5)*P1.cw,y:P1.ty+12,vir:true,st:'in',t:0,ph:0,a:1.57,ci:null,cl:null}); } });
    const anyInf=P1.cells.some(c=>c.inf);
    P1.ph.forEach(o=>{ if(o.busy>0) o.busy-=d;
      if(o.st==='vessel'){ o.x+=26*d; if(o.x>W+12) o.x=-12; if(inT.length&&o.wait==null) o.wait=o.d0; if(o.wait!=null){ o.wait-=d; if(o.wait<=0&&o.x>20&&o.x<W-20){ o.st='home'; o.hx=o.x; o.hy=P1.vy-44; } } return; }
      if(o.st==='go'){ const dx=W+8-o.x, dy=P1.ly-o.y, L=Math.hypot(dx,dy)||1; o.x+=dx/L*62*d; o.y+=dy/L*62*d; if(o.x>W+2){ P1.cnt.dc++; P1.lit[2]=8; o.st='away'; o.wait=3.5; } return; }
      if(o.st==='away'){ o.wait-=d; if(o.wait<=0){ o.st='home'; o.x=o.hx; o.y=o.hy; o.fade=0; } return; }
      if(o.fade<1) o.fade=Math.min(1,o.fade+d);
      let tg=null, bd=1e9; if(o.busy<=0) inT.forEach(p=>{ if(p.cl||p.st!=='in') return; const dd=Math.hypot(p.x-o.x,p.y-o.y); if(dd<bd){ bd=dd; tg=p; } });
      if(tg){ tg.cl=o; const st=Math.min(bd,o.sp*d); o.x+=(tg.x-o.x)/(bd||1)*st; o.y+=(tg.y-o.y)/(bd||1)*st;
        if(bd<o.r+3){ tg.st='eaten'; tg.t=0; tg.by=o; o.busy=1.2; P1.cnt.eat++; P1.lit[1]=3; if(o.k==='d') o.st='go'; } }
      else if(o.busy<=0){ o.x+=(o.hx-o.x)*Math.min(1,d*0.6)+Math.sin(clk*0.8+o.r)*5*d; o.y+=(o.hy-o.y)*Math.min(1,d*0.6)+Math.cos(clk*0.7+o.r)*5*d; } });
    const nk=P1.nk;
    if(nk.busy>0){ nk.busy-=d; if(nk.busy<=0&&nk.tg>=0){ const c=P1.cells[nk.tg]; if(c.inf){ c.inf=0; c.dead=1; c.t=0; P1.cnt.nk++; P1.lit[1]=3; } nk.tg=-1; } }
    else { let best=-1, bd=1e9; P1.cells.forEach((c,i)=>{ if(!c.inf) return; const dd=Math.abs((i+0.5)*P1.cw-nk.x); if(dd<bd){ bd=dd; best=i; } });
      if(best>=0){ const dx=(best+0.5)*P1.cw-nk.x, dy=P1.ty+nk.r+2-nk.y, L=Math.hypot(dx,dy); if(L<3){ nk.tg=best; nk.busy=1.4; } else { const st=Math.min(L,nk.sp*d); nk.x+=dx/L*st; nk.y+=dy/L*st; } }
      else { nk.x+=(nk.hx-nk.x)*Math.min(1,d*0.6)+Math.sin(clk*0.9)*5*d; nk.y+=(nk.hy-nk.y)*Math.min(1,d*0.6)+Math.cos(clk*0.8)*4*d; } }
    P1.infl+=(((inT.length||anyInf)?1:0)-P1.infl)*Math.min(1,d*1.5); for(let i=0;i<3;i++) if(P1.lit[i]>0) P1.lit[i]-=d; }
  function cap1(){ const c=P1.cnt;
    if(!c.all) return '「🦠 病原体が来る」を押すか、図の上のほう（体の外）をタップすると、病原体がやってきます。体の表面を「皮膚（傷なし）・皮膚（傷あり）・気管の粘膜」に切りかえて、どこで止められるかをくらべよう。';
    let s=S.ent==='skin'?'皮膚の表面は、死んだ細胞が重なった角質層でおおわれていて、病原体は入れない（物理的防御）。表面は汗や皮脂で弱酸性に保たれ、リゾチームやディフェンシンが細菌をこわす（化学的防御）。'
      :S.ent==='muc'?'気管の粘膜は粘液でおおわれ、病原体をからめとって繊毛の動きで外へ送り出す（物理的防御）。それでも一部のウイルスは細胞に感染する。感染細胞はNK細胞がこわす（自然免疫）。'
      :'傷口から入った病原体を、好中球・マクロファージ・樹状細胞が食作用で取りこんで分解する（自然免疫）。血管が広がって白血球が集まり、赤くはれて熱をもつ（炎症）。';
    if(c.dc>0) s+='抗原を取りこんだ樹状細胞はリンパ節へ移動し、T細胞に抗原を提示する（獲得免疫 → ②へ）。';
    return s; }
  function draw1(){ const by=P1.by, ey=P1.ey, ty=P1.ty, vy=P1.vy, vh=P1.vh, cw=P1.cw, skin=S.ent!=='muc', fs=nar?10:10.5;
    ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H); ctx.fillStyle='#f0f9ff'; ctx.fillRect(0,0,W,by); ctx.fillStyle='#fff7ed'; ctx.fillRect(0,by,W,vy+vh+6-by);
    if(P1.infl>0.02){ ctx.fillStyle='rgba(248,113,113,'+(0.17*P1.infl).toFixed(3)+')'; ctx.fillRect(0,ty,W,vy-ty); }
    const ve=4*P1.infl; ctx.fillStyle='#fecaca'; ctx.fillRect(0,vy-ve,W,vh+2*ve); ctx.strokeStyle='#ef4444'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(0,vy-ve); ctx.lineTo(W,vy-ve); ctx.moveTo(0,vy+vh+ve); ctx.lineTo(W,vy+vh+ve); ctx.stroke();
    for(let i=0;i<9;i++){ const x=((i*83+clk*26)%(W+30))-15; ctx.beginPath(); ctx.ellipse(x,vy+vh/2+((i%3)-1)*8,6,4,0,0,6.3); ctx.fillStyle='#f87171'; ctx.fill(); }
    pill('血管',6,vy+vh-7,fs,'#b91c1c',null,'left');
    if(skin){ for(let rw=0;rw<2;rw++){ for(let x=-18+rw*17;x<W;x+=35){ if(S.ent==='wound'&&x+33>P1.g0&&x<P1.g1) continue; rr(x,by+1+rw*10,33,8.5,4); ctx.fillStyle=rw?'#ead7b7':'#dcc39a'; ctx.fill(); ctx.strokeStyle='#a98a5b'; ctx.lineWidth=1; ctx.stroke(); } } }
    else { ctx.fillStyle='rgba(134,239,172,.6)'; ctx.fillRect(0,by-3,W,ey-by-6); ctx.strokeStyle='#15803d'; ctx.lineWidth=1.2; ctx.beginPath(); for(let x=3;x<W;x+=6){ ctx.moveTo(x,ey); ctx.lineTo(x-2+Math.sin(clk*5+x*0.11)*3,ey-10); } ctx.stroke(); }
    P1.cells.forEach((c,i)=>{ if(isGap(i)) return; const x=(i+0.5)*cw; if(c.dead){ ctx.setLineDash([3,3]); ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(x-cw/2+2,ey+2,cw-4,P1.eh-4,8); ctx.stroke(); ctx.setLineDash([]); return; }
      bcell(x,ey+P1.eh/2,cw-4,P1.eh-4,c.inf?1:0); });
    if(S.ent==='wound'){ ctx.strokeStyle='#dc2626'; ctx.lineWidth=2; [P1.g0,P1.g1].forEach((x,k)=>{ ctx.beginPath(); ctx.moveTo(x,by); for(let j=1;j<=5;j++) ctx.lineTo(x+((j%2)?4:-3)*(k?-1:1),by+(ty-by)*j/5); ctx.stroke(); }); }
    // リンパ管の入口
    rr(W-30,P1.ly-15,40,30,9); ctx.fillStyle='#bbf7d0'; ctx.fill(); ctx.strokeStyle='#15803d'; ctx.lineWidth=1.5; ctx.stroke(); tx('→',W-15,P1.ly+5,14,'#15803d','center',true); pill('リンパ節へ',W-4,P1.ly-24,fs,'#15803d',null,'right');
    // 白血球
    const nm={m:['マクロファージ','#be123c'],d:['樹状細胞','#0f766e'],n:['好中球','#6d28d9']};
    P1.ph.forEach(o=>{ if(o.st==='away') return; al(o.fade); if(o.k==='m') macro(o.x,o.y,o.r); else if(o.k==='d') dcell(o.x,o.y,o.r,o.st==='go'?'A':null); else neutro(o.x,o.y,o.r);
      if(o.st!=='vessel'&&(o.k!=='n'||Math.hypot(o.x-o.hx,o.y-o.hy)<22)) tx(nm[o.k][0],clamp(o.x,34,W-34),o.y+(o.k==='d'?o.r*1.3+5:o.r)+12,9.5,nm[o.k][1],'center',true); al(1); });
    const nk=P1.nk; if(nk.busy>0&&nk.tg>=0){ const cx=(nk.tg+0.5)*cw; ctx.strokeStyle='#0f172a'; ctx.lineWidth=1.5; ctx.beginPath(); for(let j=-1;j<=1;j++){ ctx.moveTo(nk.x+j*4,nk.y-nk.r); ctx.lineTo(cx+j*7+Math.sin(clk*30+j)*2,ty-8); } ctx.stroke(); }
    nkc(nk.x,nk.y,nk.r); tx('NK細胞',clamp(nk.x,24,W-24),nk.y+nk.r+12,9.5,'#334155','center',true);
    // 病原体
    P1.pa.forEach(p=>{ let r=p.vir?5:6.5, a=1; if(p.st==='stuck') a=1-p.t/1.5; else if(p.st==='swept') a=clamp(1.3-p.t/3,0,1); else if(p.st==='eaten'){ r*=1-p.t/1.2; a=1-p.t/1.3; } else if(p.st==='pen') a=1-p.t/2.2;
      al(a); patho(p.x,p.y,r,'A',p.vir); al(1); if(p.st==='stuck') tx('✕',p.x,p.y-9,11,'#64748b','center',true); });
    // ラベル
    pill('体の外',6,16,fs,'#075985',null,'left');
    pill(S.ent==='muc'?'気管の粘膜：粘液と繊毛':(S.ent==='wound'?'皮膚（傷あり）：角質層が切れている':'皮膚：角質層（死んだ細胞の層）'),W-6,16,fs,'#7c2d12',null,'right');
    pill(S.ent==='muc'?'粘液にはリゾチームなど':'表面は弱酸性・リゾチーム・ディフェンシン',W-6,35,fs,'#0f766e',null,'right');
    pill('組織',6,ty+16,fs,'#7c2d12',null,'left');
    if(P1.infl>0.5) pill(nar?'炎症：血管が広がり白血球が集まる':'炎症：血管が広がり、白血球が集まる',46,vy+vh-7,fs,'#b91c1c','#fee2e2','left');
    // 3つの防御のチップ
    const names=nar?['①物理・化学的防御','②自然免疫','③獲得免疫へ']:['① 物理的・化学的防御','② 自然免疫（食作用・NK細胞）','③ 獲得免疫へ（抗原提示）'], cols=['#0e7490','#b45309','#7e22ce'], wd=(W-16-12)/3;
    for(let k=0;k<3;k++){ const x=8+k*(wd+6), on=P1.lit[k]>0; rr(x,P1.chY,wd,22,11); ctx.fillStyle=on?cols[k]:'#fff'; ctx.fill(); ctx.strokeStyle=cols[k]; ctx.lineWidth=1.5; ctx.stroke(); tx(names[k],x+wd/2,P1.chY+15.5,nar?10.5:11.5,on?'#fff':cols[k],'center',true); }
    capBox(cap1(),P1.capY,P1.capH,'#94a3b8');
    if(S.paused) pill('一時停止中',W-6,P1.vy+P1.vh-7,10.5,'#334155',null,'right'); }

  // ===== ② 獲得免疫のしくみ
  const P2={st:0,u:0,auto:false,test:false,tt:0}; S.P2=P2; const D2=5.2;
  const HUM=['抗原提示','ヘルパーT細胞の活性化','B細胞の活性化','形質細胞が抗体をつくる','抗原抗体反応と食作用','記憶細胞が残る'], CEL=['抗原提示','T細胞の活性化と増殖','キラーT細胞が感染細胞をこわす','マクロファージの活性化','記憶細胞が残る'];
  function stg(){ return S.imm==='tai'?HUM:CEL; }
  function lay2(){ if(nar){ P2.L={x:8,y:38,w:W-16,h:296}; P2.R={x:8,y:340,w:W-16,h:128}; P2.capY=474; } else { P2.L={x:8,y:38,w:392,h:392}; P2.R={x:408,y:38,w:W-416,h:392}; P2.capY=438; } P2.capH=H-P2.capY-8; }
  function reset2(){ lay2(); P2.st=0; P2.u=0; P2.auto=false; P2.test=false; P2.tt=0; }
  function upd2(d){ P2.u+=d; if(P2.test) P2.tt+=d; if(P2.auto&&P2.u>D2+0.9){ if(P2.st<stg().length-1){ P2.st++; P2.u=0; } else P2.auto=false; } }
  function T2(k){ return P2.st>k?99:(P2.st===k?P2.u:-1); }
  function PL(fx,fy){ return [P2.L.x+P2.L.w*fx,P2.L.y+P2.L.h*fy]; }
  function PR(fx,fy){ return [P2.R.x+P2.R.w*fx,P2.R.y+P2.R.h*fy]; }
  function cap2(){ const t=S.ag, st=P2.st;
    if(S.imm==='tai'){ if(P2.test) return '別の抗原（'+AGM[other(t,1)]+'）をもつ病原体を入れた。いまある抗体は抗原'+AGM[t]+'に合う形なので、この病原体には結合しない。抗原'+AGM[other(t,1)]+'に合う別のB細胞が、あらためて一次応答を始めることになる。';
      return ['樹状細胞は、食作用で取りこんだ病原体を分解し、その断片（抗原）を細胞の表面に出して、リンパ節へ移動する。これを抗原提示という。',
        'T細胞は、細胞ごとに決まった1種類の抗原だけを認識する。提示された抗原と形の合うヘルパーT細胞だけが活性化して増える。形の合わないT細胞は反応しない。',
        'B細胞も、細胞ごとに1種類の抗原だけを認識する。抗原と形の合うB細胞が、同じ抗原で活性化したヘルパーT細胞によって活性化される。',
        '活性化したB細胞は増殖し、形質細胞（抗体産生細胞）になって、抗体を体液中に放出する。一部は記憶細胞になる。',
        '抗体は、形の合う抗原とだけ結合する（抗原抗体反応）。抗体が結合した病原体は、マクロファージなどの食作用で取りのぞかれる。抗体によるこの免疫を体液性免疫という。',
        '病原体がなくなると、形質細胞は減っていく。記憶細胞（増えたB細胞・T細胞の一部）は体内に長く残り、同じ抗原が再び入ると、すばやく強く反応する（免疫記憶 → ③へ）。'][st]; }
    return ['樹状細胞は、食作用で取りこんだ病原体を分解し、その断片（抗原）を細胞の表面に出して、リンパ節へ移動する。これを抗原提示という。',
      '提示された抗原と形の合うヘルパーT細胞とキラーT細胞だけが活性化し、増殖する。形の合わないT細胞は反応しない。',
      'キラーT細胞は、感染細胞の表面に出ている抗原の断片を認識して、感染細胞を直接こわす。感染していない細胞は攻撃しない。',
      'ヘルパーT細胞は、マクロファージなどを活性化して食作用をさかんにする。抗体ではなく、細胞が直接はたらいて異物を取りのぞくこの免疫を細胞性免疫という。',
      '増えたT細胞の一部は記憶細胞として体内に残り、同じ抗原が再び入ると、すばやく強く反応する（免疫記憶 → ③へ）。'][st]; }
  function drawHum(){ const t=S.ag, t0=T2(0), t1=T2(1), t2=T2(2), t3=T2(3), t4=T2(4), t5=T2(5), fs=nar?10:10.5, r=nar?11.5:13, R=nar?19:22, tb=other(t,1), pr=nar?7:9, mr=nar?15:18, as=nar?7:8.5;
    zone(P2.L,'リンパ節','#f0fdf4','#15803d'); zone(P2.R,'体液（病原体のいる場所）','#fff7ed','#c2410c',true);
    // 右：病原体・抗体・マクロファージ
    const pp=[PR(0.28,0.24),PR(0.72,0.32),PR(0.30,0.54),PR(0.70,0.66),PR(0.48,0.42)].map((p,i)=>[p[0]+Math.sin(clk*1.1+i*2)*3,p[1]+Math.cos(clk*0.9+i*1.7)*3]);
    const mh=nar?PR(0.93,0.66):PR(0.5,0.88), cc=nar?PR(0.5,0.52):PR(0.5,0.44), fc=ez(t4,0.8,2.4), fm=Math.max(0,ez(t4,2.4,3.4)-ez(t5,0,1.5)), fg=ez(t4,3.4,4.6);
    const mp=mix(mh,[cc[0]+(nar?40:0),cc[1]+(nar?0:38)],fm);
    const pq=pp.map((p,i)=>mix(mix(p,[cc[0]+Math.cos(i*1.257)*18,cc[1]+Math.sin(i*1.257)*15],fc),mp,fg));
    const dq=[PL(0.13,0.69),PL(0.33,0.69),PL(0.53,0.69),PL(0.73,0.69)];
    macro(mp[0],mp[1],mr,fm>0.5); if(nar) tx('マクロファージ',P2.R.x+P2.R.w-6,P2.R.y+P2.R.h-6,fs,'#be123c','right',true); else tx('マクロファージ',mp[0],mp[1]+mr+14,fs,'#be123c','center',true);
    if(t4<99){ al(1-fg); pq.forEach(p=>patho(p[0],p[1],pr*(1-0.5*fg),t)); al(1); }
    if(t3>2.4&&t4<99){ for(let k=0;k<10;k++){ const born=2.4+0.25*k, q=ez(t3,born,born+1.5); if(q<=0) continue; const pi=k%5, sl=k<5?-1:1, tg=[pq[pi][0]+sl*(pr+7),pq[pi][1]-pr-7], src=dq[k%3], p=mix([src[0],src[1]-10],tg,q);
        al((1-fg)*Math.min(1,q*4)); abY(p[0],p[1],as,t,Math.atan2(pq[pi][1]-p[1],pq[pi][0]-p[0])+Math.PI/2); } al(1); }
    if(P2.test){ const f=ez(P2.tt,0,1); al(f); pp.forEach(p=>patho(p[0],p[1],pr,tb));
      for(let k=0;k<4;k++){ const p=pp[k], d=26+5*Math.sin(P2.tt*4+k*1.7), a=-2.2+k*0.5, q=[p[0]+Math.cos(a)*d,p[1]+Math.sin(a)*d]; abY(q[0],q[1],as,t,Math.atan2(p[1]-q[1],p[0]-q[0])+Math.PI/2); }
      al(1); if(P2.tt>1.2) mark(false,pp[4][0],pp[4][1]-24); }
    // 左：樹状細胞
    const dc=mix(PL(1.12,0.2),PL(0.16,0.27),ez(t0,0,2.4)); dcell(dc[0],dc[1],R,t); tx('樹状細胞',dc[0],dc[1]-R*1.3-9,fs,'#0f766e','center',true);
    const tip=(a,ex)=>[dc[0]+Math.cos(a)*(R*1.25+4+ex),dc[1]+Math.sin(a)*(R*1.25+4+ex)], toDC=p=>Math.atan2(dc[1]-p[1],dc[0]-p[0]);
    // ヘルパーT細胞（受容体の形がちがう3個）
    const hp=[PL(0.52,0.13),PL(0.72,0.30),PL(0.56,0.50)], dim=t1>=99?0.4:1;
    const p0=mix(hp[0],tip(-0.698,r+17),ez(t1,0,0.9)-ez(t1,1.6,2.3));
    al(dim); lymph(p0[0],p0[1],r,'h',tb,toDC(p0)); lymph(hp[2][0],hp[2][1],r,'h',other(t,2),Math.PI); al(1);
    tx('ヘルパーT細胞',hp[0][0]+r+12,hp[0][1]-r+2,fs,'#1d4ed8','left',true);
    if(t1>0.9&&t1<1.8) mark(false,p0[0]+12,p0[1]-r-13);
    const f1=ez(t1,1.8,2.8), p1=mix(hp[1],tip(0.2,r+11),f1);
    lymph(p1[0],p1[1],r,'h',t,toDC(p1),{bound:f1>=1?t:null,glow:t1>2.8&&t1<99,mem:t5>0.6});
    if(t1>2.8&&t1<4.4) mark(true,p1[0]+34,p1[1]+r+20);
    if(t5>0.6) tx('記憶細胞',p1[0]+r+16,p1[1]+r+18,fs,'#0f172a','left',true);
    const bp=[PL(0.14,0.87),PL(0.42,0.89),PL(0.70,0.87)], bs=[tb,t,other(t,2)];
    if(t1>3.3){ const c1=mix(p1,hp[1],ez(t1,3.3,4.1)); lymph(c1[0],c1[1],r*(0.4+0.6*ez(t1,3.3,4.1)),'h',t,Math.PI); }
    if(t1>3.9){ const c2=mix(mix(p1,PL(0.80,0.50),ez(t1,3.9,4.7)),[bp[1][0]+r*2.0,bp[1][1]-r*1.6],ez(t2,2.6,3.6)); al(t3>=99?0.45:1); lymph(c2[0],c2[1],r*(0.4+0.6*ez(t1,3.9,4.7)),'h',t,t2>2.6?Math.atan2(bp[1][1]-c2[1],bp[1][0]-c2[0]):Math.PI); al(1); }
    // B細胞（受容体の形がちがう3個）
    const dimB=t3>=0?1-0.65*ez(t3,0,1):1;
    bs.forEach((s,i)=>{ if(i===1) return; al(dimB); lymph(bp[i][0],bp[i][1],r,'b',s,-Math.PI/2,{glow:P2.test&&s===tb&&P2.tt>2.2}); al(1); });
    if(t3<1.5) tx('B細胞',bp[0][0],bp[0][1]+r+13,fs,'#a16207','center',true);
    if(P2.test&&P2.tt>2.2) pill('抗原'+AGM[tb]+'に合うB細胞',bp[0][0]+20,bp[0][1]-r-22,fs,'#fff','#a16207');
    if(t2>=0&&t2<99){ for(let i=0;i<3;i++){ const a0=0.2+0.45*i, fa=ez(t2,a0,a0+1), tg=[bp[i][0],bp[i][1]-r-13], st=mix(nar?PL(0.5,1.18):PL(1.08,0.62),tg,fa);
        if(i===1){ if(fa<1) ag(st[0],st[1],4.5,t); } else { const g=ez(t2,a0+1.6,a0+2.4); al(1-g); ag(st[0]+g*18,st[1]-g*30,4.5,t); al(1); if(fa>=1&&g<=0) mark(false,tg[0]+4,tg[1]-13); } } }
    if(t3<1.5){ al(1-ez(t3,0.9,1.5)); lymph(bp[1][0],bp[1][1],r,'b',t,-Math.PI/2,{bound:(t2>=1.65)?t:null,glow:t2>3.6}); al(1); }
    if(t2>3.6&&t2<99) pill('ヘルパーT細胞がB細胞を活性化',bp[1][0]+16,bp[1][1]-r*3.6,fs,'#fff','#1d4ed8');
    if(t3>=0){ const fb=ez(t3,0,1.5), g=ez(t3,1.5,2.4), pa=t5>=0?1-0.7*ez(t5,0.5,2.5):1;
      dq.forEach((q,i)=>{ const p=mix(bp[1],q,fb); if(i<3){ if(g<1){ al(1-g); lymph(p[0],p[1],r,'b',t,-Math.PI/2); } if(g>0){ al(g*pa); plasma(p[0],p[1],r); } al(1); } else lymph(p[0],p[1],r,'b',t,-Math.PI/2,{mem:g>=1}); });
      if(g>=1){ tx('形質細胞（抗体産生細胞）',(dq[0][0]+dq[2][0])/2,dq[0][1]-r-9,fs,'#c2410c','center',true); tx('記憶細胞',dq[3][0],dq[3][1]-r-17,fs,'#0f172a','center',true); } } }
  function drawCel(){ const t=S.ag, t0=T2(0), t1=T2(1), t2=T2(2), t3=T2(3), t4=T2(4), fs=nar?10:10.5, r=nar?11.5:13, R=nar?19:22, mr=nar?15:17;
    zone(P2.L,'リンパ節','#f0fdf4','#15803d'); zone(P2.R,'感染した組織','#fff7ed','#c2410c',true);
    const bw=nar?50:54, bh=nar?42:46, dir=nar?1:-1, inf=nar?[0,2,3]:[0,3,4], bc=[];
    for(let i=0;i<6;i++) bc.push(nar?PR(0.09+0.164*i,0.34):PR(i%2?0.73:0.27,0.25+0.25*Math.floor(i/2)));
    const mh=nar?PR(0.92,0.70):PR(0.5,0.9), act=t3>1.6, att=inf.map(i=>[bc[i][0],bc[i][1]+dir*(bh/2+15+r)]);
    bc.forEach((p,i)=>{ const k=inf.indexOf(i); if(k<0){ bcell(p[0],p[1],bw,bh,0); return; } const g=ez(t2,2.6+0.3*k,4.0+0.3*k);
      if(g<1){ al(1-g); bcell(p[0],p[1],bw,bh,1,t,dir); al(1); }
      if(g>0){ ctx.setLineDash([4,4]); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1.2; rr(p[0]-bw/2,p[1]-bh/2,bw,bh,10); ctx.stroke(); ctx.setLineDash([]);
        const fd=ez(t3,2+0.2*k,4+0.2*k); if(fd<1){ al(g*(1-fd*fd)); for(let j=0;j<4;j++){ const q=mix([p[0]+Math.cos(j*1.6+k)*12*g,p[1]+Math.sin(j*1.6+k)*10*g],mh,fd); ball(q[0],q[1],3.2,'#f87171'); } al(1); } } });
    if(t2>4.3&&t3<2) pill('感染細胞がこわされた',bc[inf[1]][0],bc[inf[1]][1]+4,fs,'#475569');
    macro(mh[0],mh[1],mr*(act?1.2:1),act); if(nar) tx(act?'活性化したマクロファージ':'マクロファージ',P2.R.x+P2.R.w-6,P2.R.y+P2.R.h-5,fs,'#be123c','right',true); else tx(act?'活性化したマクロファージ':'マクロファージ',mh[0],mh[1]+mr*1.2+13,fs,'#be123c','center',true);
    const dc=mix(PL(1.12,0.2),PL(0.16,0.27),ez(t0,0,2.4)); dcell(dc[0],dc[1],R,t); tx('樹状細胞',dc[0],dc[1]-R*1.3-9,fs,'#0f766e','center',true);
    const tip=(a,ex)=>[dc[0]+Math.cos(a)*(R*1.25+4+ex),dc[1]+Math.sin(a)*(R*1.25+4+ex)], toDC=p=>Math.atan2(dc[1]-p[1],dc[0]-p[0]);
    const hX=PL(0.52,0.13), hM=PL(0.72,0.30), kM=PL(0.44,0.72), kX=PL(0.74,0.60), dim=t1>=99?0.4:1, mem=t4>0.6;
    const p0=mix(hX,tip(-0.698,r+17),ez(t1,0,0.9)-ez(t1,1.5,2.2));
    al(dim); lymph(p0[0],p0[1],r,'h',other(t,1),toDC(p0)); lymph(kX[0],kX[1],r,'k',other(t,2),Math.PI); al(1);
    tx('ヘルパーT細胞',hX[0]+r+12,hX[1]-r+2,fs,'#1d4ed8','left',true); tx('キラーT細胞',kX[0]-r,kX[1]-r-12,fs,'#7e22ce','left',true);
    if(t1>0.9&&t1<1.7) mark(false,p0[0]+12,p0[1]-r-13);
    const f1=ez(t1,1.6,2.5), p1=mix(hM,tip(0.2,r+11),f1), f2=ez(t1,2.4,3.3), p2=mix(kM,tip(1.995,r+11),f2);
    lymph(p1[0],p1[1],r,'h',t,toDC(p1),{bound:f1>=1?t:null,glow:t1>2.5&&t1<99,mem:mem}); lymph(p2[0],p2[1],r,'k',t,toDC(p2),{bound:f2>=1?t:null,glow:t1>3.3&&t1<99,mem:mem});
    if(t1>3.3&&t1<4.6) mark(true,p1[0]+34,p1[1]+r+20);
    if(mem){ tx('記憶細胞',p1[0]+r+16,p1[1]+r+18,fs,'#0f172a','left',true); tx('記憶細胞',p2[0]+r+16,p2[1]+r+14,fs,'#0f172a','left',true); }
    if(t1>3.4){ const hc=mix(mix(p1,hM,ez(t1,3.4,4.2)),[mh[0]-mr*1.2-r-12,mh[1]-2],ez(t3,0,1.4)); al(t4>=0?1-0.6*ez(t4,0.3,2):1); lymph(hc[0],hc[1],r*(0.4+0.6*ez(t1,3.4,4.2)),'h',t,t3>0.2?0:Math.PI); al(1);
      if(act&&t3<99) pill('ヘルパーT細胞が活性化',hc[0],hc[1]-r-13,fs,'#fff','#1d4ed8'); }
    const kh=[PL(0.50,0.56),PL(0.66,0.84),PL(0.30,0.88)];
    for(let i=0;i<3;i++){ const b0=3.5+0.35*i; if(t1<=b0) continue; const fz=ez(t2,0.2+0.4*i,1.8+0.4*i), p=mix(mix(p2,kh[i],ez(t1,b0,b0+0.8)),att[i],fz), dead=ez(t2,2.6+0.3*i,4.0+0.3*i);
      al(t4>=0?1-0.6*ez(t4,0.3,2):1); lymph(p[0],p[1],r*(0.4+0.6*ez(t1,b0,b0+0.8)),'k',t,fz>0.5?-dir*Math.PI/2:Math.PI,{bound:(fz>=1&&dead<0.4)?t:null}); al(1);
      if(i===0&&t2>1.8&&t2<2.8) mark(true,p[0]+(nar?44:-44),p[1]+dir*4); } }
  function draw2(){ ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H); const L=stg(), n=L.length;
    for(let i=0;i<n;i++){ const x=18+26*i, on=i===P2.st; ball(x,19,10,on?'#0e7490':(i<P2.st?'#a5f3fc':'#fff'),'#0e7490',1.5); tx(String(i+1),x,23,11.5,on?'#fff':'#0e7490','center',true); }
    tx(L[P2.st],18+26*n-4,23.5,nar?12:13,'#0f172a','left',true);
    if(!nar) tx(S.imm==='tai'?'体液性免疫':'細胞性免疫',W-10,23.5,12,'#0e7490','right',true);
    if(S.imm==='tai') drawHum(); else drawCel();
    capBox(cap2(),P2.capY,P2.capH,'#0e7490');
    if(S.paused) pill('一時停止中',P2.L.x+64,P2.L.y+16,10.5,'#334155','#e2e8f0','left'); }

  // ===== ③ 一次応答と二次応答（模式図。めやすにした値は記事の表を参照）
  const AB={L1:6,P1:28,L2:2,P2:7,HOLD:28,HL:21,K2:Math.sqrt(1000),FLOOR:0.01};
  function resp(tau,sec){ if(tau<0) return 0; const L=sec?AB.L2:AB.L1, tp=sec?AB.P2:AB.P1, pk=sec?AB.K2:1; if(tau<=L) return 0;
    if(tau<tp){ const x=(tau-L)/(tp-L), D=Math.log10(pk/AB.FLOOR); return pk*Math.pow(10,-D*(1-x)*(1-x)); }
    return pk*Math.pow(0.5,Math.max(0,tau-(sec?AB.HOLD:tp))/AB.HL); }
  function abAt(day,sc,d2){ const s=day-d2; let a=resp(day,false), b=0, n=null; if(sc!=='diff') a+=resp(s,true); if(sc==='diff'||sc==='both') b=resp(s,false); if(sc==='vac') n=resp(s,false); return {A:a,B:b,N:n}; }
  const P3={day:49,play:false,fresh:true,drag:false}; S.P3=P3; const G3={}, XMAX=140, YMIN=0.004, YMAX=300;
  function lay3(){ G3.sh=nar?104:60; const gx=nar?44:56, gy=G3.sh+26, bot=nar?106:88; G3.g={x:gx,y:gy,w:W-gx-(nar?14:20),h:H-gy-bot}; G3.rh=nar?56:40; G3.ry=H-G3.rh-8; }
  function X3(d){ return G3.g.x+d/XMAX*G3.g.w; }
  function Y3(v){ const g=G3.g, a=Math.log10(YMIN), b=Math.log10(YMAX); return g.y+g.h-(Math.log10(clamp(v,YMIN,YMAX))-a)/(b-a)*g.h; }
  function upd3(d){ if(P3.play){ P3.day+=d*14; if(P3.day>=XMAX){ P3.day=XMAX; P3.play=false; syncUI(); } } }
  function fmtA(v){ return v<AB.FLOOR?'検出できない':(v<0.1?v.toFixed(3):(v<10?v.toFixed(2):v.toFixed(1))); }
  function phA(day){ const sec=S.sc3!=='diff'&&day>=S.d2, t=sec?day-S.d2:day, vac=S.sc3==='vac';
    if(sec) return t<=AB.L2?[2,(vac?'病原体Aが侵入：':'2回目：')+'記憶細胞がすぐに抗原Aを認識して増え始める']:(t<AB.P2?[2,'二次応答：記憶細胞が形質細胞になり、多量の抗体を放出']:[3,'二次応答のあと：抗体は多いまま ゆっくり減る。記憶細胞も残る']);
    return t<=AB.L1?[0,(vac?'ワクチン接種：':'1回目：')+'抗原Aに合うB細胞はわずか。抗体はまだ検出できない']:(t<AB.P1?[1,'一次応答：合うB細胞が増えて形質細胞になり、抗体を放出']:[1,'一次応答のあと：抗体は減っていくが、記憶細胞が残る']); }
  function phB(day){ const t=day-S.d2; return t<0?[-1,'まだ体に入っていない（記憶細胞なし）']:(t<=AB.L1?[0,'抗原Bは初めて。合うB細胞はわずかで、抗体はまだ検出できない']:(t<AB.P1?[1,'抗原Bへの一次応答（抗原Aの記憶細胞は、Bには反応しない）']:[1,'抗原Bの記憶細胞が残る'])); }
  function rowS(y,tp,title,ph,v,memN){ const col=AGC[tp], fs=nar?10.5:11; pill(title,10,y+13,fs,'#fff',col,'left'); const x0=10+tw(title,fs,true)+18;
    const np=v<AB.FLOOR?0:clamp(Math.round(1.5*Math.log10(v/AB.FLOOR)),1,6), iw=memN*19+np*24, ix=W-12-iw;
    if(nar){ para(ph[1],10,y+31,W-20,10.5,'#334155',14); } else tx(ph[1],x0,y+14,11,'#334155');
    let x=nar?x0+4:ix; for(let i=0;i<memN;i++){ ball(x+8,y+9,5,'#fef08a','#a16207',1.3); ctx.setLineDash([2,2]); ctx.strokeStyle='#0f172a'; ctx.lineWidth=1; ctx.beginPath(); ctx.arc(x+8,y+9,8,0,6.3); ctx.stroke(); ctx.setLineDash([]); x+=19; }
    for(let i=0;i<np;i++){ plasma(x+11,y+9,6); x+=24; } }
  function draw3(){ const g=G3.g, sc=S.sc3, d2=S.d2, day=P3.day, cur=abAt(day,sc,d2), vac=sc==='vac', hasB=sc==='diff'||sc==='both', fs=nar?10:10.5;
    ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H); ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,G3.sh);
    // 体の中のようす（模式）
    const rh=nar?50:27, secA=sc!=='diff'&&day>=d2; rowS(4,'A','抗原A',phA(day),cur.A,day<14?0:((secA&&day-d2>=AB.P2)?6:3));
    if(hasB) rowS(4+rh,'B','抗原B',phB(day),cur.B,day-d2<14?0:3);
    else { const s=vac?'点線＝ワクチンを接種していない人に、同じ日に病原体Aが侵入した場合（一次応答から始まる）':'グラフを指でなぞると、その日の値が出ます。2回目の日は下のスライダーで変えられます。'; if(nar) para(s,10,4+rh+16,W-20,10.5,'#64748b',14); else tx(s,10,4+rh+15,11,'#64748b'); }
    // グラフの枠
    tx(nar?'血液中の抗体の量（相対値。一次応答の最大＝1）':'血液中の抗体の量（相対値。一次応答の最大を1とする）',g.x-(nar?36:46),g.y-8,fs,'#475569');
    ctx.fillStyle='#fff'; ctx.fillRect(g.x,g.y,g.w,g.h); ctx.fillStyle='#f1f5f9'; ctx.fillRect(g.x,Y3(AB.FLOOR),g.w,g.y+g.h-Y3(AB.FLOOR));
    [0.01,0.1,1,10,100].forEach(v=>{ const y=Y3(v); ctx.strokeStyle=v===1?'#cbd5e1':'#e2e8f0'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(g.x,y); ctx.lineTo(g.x+g.w,y); ctx.stroke(); tx(String(v),g.x-5,y+4,10.5,'#475569','right'); });
    for(let d=0;d<=XMAX;d+=14){ const x=X3(d); ctx.strokeStyle='#eef2f7'; ctx.beginPath(); ctx.moveTo(x,g.y); ctx.lineTo(x,g.y+g.h); ctx.stroke(); tx(String(d),x,g.y+g.h+13,10.5,'#475569','center'); }
    ctx.strokeStyle='#94a3b8'; ctx.strokeRect(g.x,g.y,g.w,g.h); tx(vac?'ワクチン接種からの日数（日）':'1回目の注射からの日数（日）',g.x+g.w,g.y+g.h+27,10.5,'#64748b','right');
    tx('検出できない量',g.x+g.w-5,g.y+g.h-4,9.5,'#94a3b8','right');
    // 注射の印
    const lab=vac?[nar?'ワクチン（抗原A）':'ワクチン（抗原Aをふくむ）を接種','病原体Aが侵入']:[nar?'1回目：抗原A':'1回目：抗原Aを注射',sc==='same'?(nar?'2回目：抗原A':'2回目：同じ抗原Aを注射'):(sc==='diff'?(nar?'2回目：抗原B':'2回目：別の抗原Bを注射'):(nar?'2回目：A＋B':'2回目：抗原AとBを注射'))];
    [[0,lab[0]],[d2,lab[1]]].forEach(o=>{ const x=X3(o[0]); ctx.strokeStyle='#475569'; ctx.setLineDash([4,3]); ctx.lineWidth=1.2; ctx.beginPath(); ctx.moveTo(x,g.y); ctx.lineTo(x,g.y+g.h); ctx.stroke(); ctx.setLineDash([]);
      const wl=tw('💉 '+o[1],fs,true)+12; pill('💉 '+o[1],(x+4+wl>g.x+g.w)?x-4:x+4,g.y+15,fs,'#0f172a','#e2e8f0',(x+4+wl>g.x+g.w)?'right':'left'); });
    // 曲線
    const curve=(key,col,dash,to)=>{ ctx.save(); ctx.beginPath(); ctx.rect(g.x,g.y,g.w,g.h); ctx.clip(); ctx.strokeStyle=col; ctx.lineWidth=dash?2:2.8; ctx.lineJoin='round'; ctx.setLineDash(dash||[]); ctx.beginPath(); let on=false;
      for(let d=0;d<=to+1e-6;d+=0.5){ const v=abAt(d,sc,d2)[key]; if(v==null) continue; const x=X3(d), y=Y3(v); if(on) ctx.lineTo(x,y); else { ctx.moveTo(x,y); on=true; } } ctx.stroke(); ctx.restore(); };
    al(0.22); curve('A',AGC.A,null,XMAX); if(hasB) curve('B',AGC.B,null,XMAX); al(1);
    if(vac){ al(day>=d2?0.9:0.3); curve('N','#64748b',[5,4],XMAX); al(1); }
    curve('A',AGC.A,null,day); if(hasB) curve('B',AGC.B,null,day);
    // 注記
    const note=(d,v,a,b,col)=>{ const fb=nar?9.5:10, L=Array.isArray(b)?b:(nar?lines(b,120,fb,false):[b]), wm=Math.max.apply(null,L.map(l=>tw(l,fb,false)).concat([tw(a,nar?11:12,true)])), x=clamp(X3(d),g.x+4,g.x+g.w-wm-6), y=Y3(v)-(9+11*L.length); tx(a,x,y,nar?11:12,col,'left',true); L.forEach((l,i)=>tx(l,x,y+(nar?12:13)+i*11,fb,'#334155','left')); };
    note(2,1,vac?'一次応答（ワクチン）':'一次応答',['6日目から検出','28日目に最大'],'#b91c1c');
    if(sc!=='diff'&&day>=d2+AB.L2) note(d2+AB.P2,AB.K2,'二次応答',nar?'約2日で増え始め、7日後に最大（約32倍）':'約2日で増え始め、7日後に最大（一次の約32倍）','#b91c1c');
    if(hasB&&day>=d2+AB.L1) note(d2+AB.P1-10,sc==='both'?0.07:1,'抗原Bへの一次応答',nar?'Aの記憶細胞は使えない':'抗原Aの記憶細胞は使えない','#166534');
    if(vac&&day>=d2+AB.L1) tx(nar?'ワクチンなし':'ワクチンなしの場合（点線）',clamp(X3(d2+AB.P1),g.x+60,g.x+g.w-60),Y3(1)-8,10,'#475569','center',true);
    // いまの日
    const cx=X3(day); ctx.strokeStyle='#0f172a'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.moveTo(cx,g.y); ctx.lineTo(cx,g.y+g.h); ctx.stroke(); ball(cx,Y3(cur.A),4.5,AGC.A,'#fff',1.5); if(hasB) ball(cx,Y3(cur.B),4.5,AGC.B,'#fff',1.5);
    rr(8,G3.ry,W-16,G3.rh,8); ctx.fillStyle='#f8fafc'; ctx.fill(); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1.5; ctx.stroke();
    const s1=Math.round(day)+'日目', s2='抗原Aに対する抗体：'+fmtA(cur.A), s3=hasB?('抗原Bに対する抗体：'+fmtA(cur.B)):(vac?('ワクチンなしの場合：'+fmtA(cur.N||0)):'');
    if(nar){ tx(s1+'　'+s2,16,G3.ry+22,12,'#0f172a','left',true); if(s3) tx(s3,16,G3.ry+42,12,hasB?AGC.B:'#475569','left',true); }
    else { tx(s1,18,G3.ry+25,14,'#0f172a','left',true); tx(s2,96,G3.ry+25,13,AGC.A,'left',true); if(s3) tx(s3,96+tw(s2,13,true)+22,G3.ry+25,13,hasB?AGC.B:'#475569','left',true); }
    if(S.paused) pill('一時停止中',g.x,g.y+g.h+28,10.5,'#334155','#e2e8f0','left'); }

  // ===== ④ 免疫の異常
  const P4={}; S.P4=P4;
  function lay4(){ P4.capH=nar?124:72; P4.capY=H-P4.capH-8; }
  function reset4(){ lay4(); P4.n=0; P4.t=99; P4.tol=true; P4.jt=99; P4.play=false; P4.inj=false; P4.zt=0; }
  function upd4(d){ P4.t+=d; P4.jt+=d; P4.zt+=d; if(S.th==='hiv'&&P4.play){ S.cd4=Math.max(50,S.cd4-d*130); setSel('cd4',Math.round(S.cd4/10)*10); if(S.cd4<=50){ P4.play=false; syncUI(); } } }
  function box(x,y,w,h,s,fill,stroke,col,size){ rr(x,y,w,h,8); ctx.fillStyle=fill; ctx.fill(); ctx.strokeStyle=stroke; ctx.lineWidth=1.5; ctx.stroke(); const L=lines(s,w-12,size,true), lh=size+4, y0=y+h/2-(L.length-1)*lh/2+size*0.36; L.forEach((l,i)=>tx(l,x+w/2,y0+i*lh,size,col,'center',true)); }
  function drawKafun(){ const n=P4.n, t=P4.t, fs=nar?10:10.5, my=nar?64:70, mx=nar?126:230, mcy=nar?196:214, mr=nar?44:50, pl=nar?[52,318]:[78,338], Zp=nar?{x:252,y:84,w:160,h:P4.capY-94}:{x:404,y:86,w:228,h:P4.capY-96};
    const sens=n>=2||(n===1&&t>4.6), fire=n>=2&&t>2.6, sym=n>=2&&t>3.2;
    ctx.fillStyle='#f0f9ff'; ctx.fillRect(0,0,W,my); ctx.fillStyle='#fff7ed'; ctx.fillRect(0,my,W,P4.capY-my-4); ctx.fillStyle='rgba(134,239,172,.7)'; ctx.fillRect(0,my-5,W,9);
    pill('鼻の中（空気）',6,16,fs,'#075985',null,'left'); pill('鼻の粘膜',6,my+22,fs,'#7c2d12',null,'left');
    // 花粉とアレルゲン
    const gx=[mx-46,mx+4,mx+52];
    if(n>0){ gx.forEach((x,i)=>{ const f=ez(t,0.1*i,1.1+0.1*i), y=-12+(my-14+12)*f; al(t>6?Math.max(0,1-(t-6)/2):1); ball(x,y,9,'#fde047','#ca8a04'); for(let j=0;j<8;j++){ const a=j*0.785+i; ctx.strokeStyle='#ca8a04'; ctx.lineWidth=1.3; ctx.beginPath(); ctx.moveTo(x+Math.cos(a)*9,y+Math.sin(a)*9); ctx.lineTo(x+Math.cos(a)*12,y+Math.sin(a)*12); ctx.stroke(); } al(1); });
      if(t<8) tx('花粉',gx[2]+18,my-18,fs,'#a16207','left',true); }
    // マスト細胞
    ball(mx,mcy,mr,'#ede9fe','#6d28d9',2); ball(mx-mr*0.15,mcy+2,mr*0.34,'#a78bfa');
    for(let i=0;i<16;i++){ const a=i*2.4, d0=mr*(0.48+0.3*((i*37)%10)/10), f=fire?ez(t,2.6+(i%5)*0.15,4.2+(i%5)*0.15):0, d=d0+f*(mr*1.1+(i%4)*9); if(fire) al(1-0.45*f); ball(mx+Math.cos(a)*d,mcy+Math.sin(a)*d,3,'#7c3aed'); al(1); }
    tx('マスト細胞（肥満細胞）',mx,mcy+mr+(nar?16:18),fs,'#5b21b6','center',true);
    if(fire) pill('ヒスタミンなどを放出',mx,mcy+mr+(nar?34:38),fs,'#fff','#7c3aed');
    const sl=[]; for(let i=0;i<7;i++){ const a=-Math.PI*0.92+i*Math.PI*0.84/6; sl.push([mx+Math.cos(a)*(mr+6),mcy+Math.sin(a)*(mr+6),a]); }
    // 形質細胞と抗体
    plasma(pl[0],pl[1],nar?12:14); tx('形質細胞',pl[0],pl[1]+(nar?27:31),fs,'#c2410c','center',true);
    if(n===1&&t>1.2&&t<4.8) pill(nar?'樹状細胞→T細胞→B細胞':'樹状細胞 → ヘルパーT細胞 → B細胞',nar?pl[0]+40:pl[0]+60,pl[1]-(nar?28:34),fs,'#0f766e','#ccfbf1');
    sl.forEach((s,i)=>{ let p=[s[0],s[1]], on=sens; if(n===1&&t<=4.6){ const f=ez(t,2.6+0.2*i,3.8+0.2*i); if(f<=0) return; p=mix(pl,p,f); on=true; }
      if(on) abY(p[0],p[1],nar?8.5:10,'D',s[2]+Math.PI/2+Math.PI,null); });
    // アレルゲン（◆）
    if(n>0&&t>1&&(n>=2||t<3.4)){ for(let i=0;i<4;i++){ const f=ez(t,1+0.12*i,(n===1?3:2.2)+0.05*i), tg=n===1?[pl[0]+10*i-12,pl[1]-22]:[sl[i*2][0]+Math.cos(sl[i*2][2])*(nar?11:13),sl[i*2][1]+Math.sin(sl[i*2][2])*(nar?11:13)], p=mix([gx[i%3],my],tg,f); al(n===1?1-ez(t,2.8,3.4):1); ag(p[0],p[1],4.5,'D'); al(1); } }
    if(n>=1&&sens&&!fire) pill('抗体（IgE）が表面に結合',mx,mcy-mr-(nar?26:30),fs,'#92400e');
    if(n>0&&t>1&&t<3) pill('◆ アレルゲン',mx+(nar?60:92),my+22,fs,'#b45309','#fef3c7');
    // からだの反応
    zone(Zp,'からだの反応','#fff','#64748b'); let y=Zp.y+26;
    ['くしゃみ','鼻水・鼻づまり','目のかゆみ'].forEach((s,i)=>{ rr(Zp.x+8,y,Zp.w-16,24,12); ctx.fillStyle=sym?'#fee2e2':'#f1f5f9'; ctx.fill(); ctx.strokeStyle=sym?'#dc2626':'#cbd5e1'; ctx.lineWidth=1.5; ctx.stroke(); tx(s,Zp.x+Zp.w/2,y+16.5,nar?11:12,sym?'#b91c1c':'#94a3b8','center',true); y+=30; });
    tx(sym?'症状が出ている':(sens?'症状はまだ出ない（準備の状態）':'症状はない'),Zp.x+Zp.w/2,y+10,fs,sym?'#b91c1c':'#475569','center',true); y+=nar?26:30;
    tx('アナフィラキシー',Zp.x+10,y+4,nar?11:12,'#0f172a','left',true);
    para('ハチの毒・食物・薬などが原因で、全身に急に強いアレルギー反応が出ること。血圧の低下などをともなう場合をアナフィラキシーショックという。',Zp.x+10,y+21,Zp.w-20,nar?10:10.5,'#334155',nar?14:15);
    capBox(n===0?'「🌼 花粉が入る」を押そう。花粉症は、花粉にふくまれる物質（アレルゲン）に対して免疫が過敏に反応して起こるアレルギーの一つ。アレルギーを引き起こす抗原をアレルゲンという。'
      :n===1?'1回目：アレルゲンに対する抗体（IgE）が形質細胞でつくられ、マスト細胞（肥満細胞）の表面に結合する。この段階では、まだ症状は出ない。もう一度「花粉が入る」を押そう。'
      :'2回目以降：アレルゲンが、マスト細胞の表面の抗体に結合すると、マスト細胞からヒスタミンなどが放出され、くしゃみ・鼻水・目のかゆみなどの症状が出る。',P4.capY,P4.capH,'#b45309'); }
  function drawJiko(){ const fs=nar?10:10.5, r=nar?11.5:13, tol=P4.tol, t=P4.jt, hh=nar?250:P4.capY-50;
    const Zc={x:8,y:38,w:nar?198:190,h:hh}, Zl={x:nar?214:206,y:38,w:nar?198:190,h:hh}, Zp=nar?{x:8,y:296,w:W-16,h:P4.capY-304}:{x:404,y:38,w:228,h:hh};
    ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H); zone(Zc,'自分の体の細胞','#fff7ed','#c2410c'); zone(Zl,'リンパ球','#f0fdf4','#15803d');
    tx(tol?'免疫寛容がはたらいている場合':'免疫寛容がはたらかない場合',10,24,nar?12:13,tol?'#166534':'#b91c1c','left',true);
    const bw=nar?52:56, bh=nar?44:48, cs=[0.24,0.52,0.80].map(f=>[Zc.x+Zc.w*0.34,Zc.y+Zc.h*f]), dmg=tol?0:ez(t,3,5);
    cs.forEach((p,i)=>{ rr(p[0]-bw/2,p[1]-bh/2,bw,bh,12); ctx.fillStyle=(dmg>0&&i<2)?'rgba(252,165,165,'+(0.4+0.6*dmg).toFixed(2)+')':'#fde6d2'; ctx.fill(); ctx.strokeStyle=(dmg>0.5&&i<2)?'#dc2626':'#d6a37a'; ctx.lineWidth=1.5; if(dmg>0.5&&i<2) ctx.setLineDash([5,3]); ctx.stroke(); ctx.setLineDash([]);
      ball(p[0],p[1],bh*0.2,'#e0b48c'); ag(p[0]+bw/2+4,p[1],4.5,'D',Math.PI/2); if(dmg>0.6&&i<2) tx('こわされる',p[0],p[1]+bh/2+13,fs,'#b91c1c','center',true); });
    tx('◆＝自分の細胞がもつ物質',Zc.x+8,Zc.y+Zc.h-8,nar?9.5:10,'#92400e');
    const sp=[Zl.x+Zl.w*0.42,Zl.y+Zl.h*0.24];
    if(tol){ al(0.55); lymph(sp[0],sp[1],r,'k','D',Math.PI,{gray:true}); al(1); tx('✕',sp[0],sp[1]+9,26,'#dc2626','center',true); }
    else { lymph(sp[0],sp[1],r,'k','D',Math.PI,{glow:true});
      for(let i=0;i<2;i++){ const f=ez(t,0.8+0.5*i,2.8+0.5*i); if(f<=0) continue; const tg=[cs[i][0]+bw/2+15+r,cs[i][1]], p=mix(sp,tg,f); lymph(p[0],p[1],r*(0.5+0.5*Math.min(1,f*3)),'k','D',Math.PI,{bound:f>=1?'D':null}); }
      const f=ez(t,1.6,3.4); if(f>0){ const p=mix([sp[0],sp[1]+30],[cs[2][0]+bw/2+19,cs[2][1]],f); al(Math.min(1,f*3)); abY(p[0],p[1],8,'D',-Math.PI/2,f>=1?'D':null); al(1); if(f>=1) tx('自己抗体',p[0]+16,p[1]+18,fs,'#92400e','center',true); } }
    para(tol?'自分の物質（◆）に合うリンパ球 → つくられる途中で取りのぞかれるか、はたらきをおさえられる':'自分の物質（◆）に合うリンパ球が活性化して、自分の細胞を攻撃する',Zl.x+10,sp[1]+r+(nar?30:34),Zl.w-20,fs,tol?'#475569':'#b91c1c',nar?14:15,true);
    const q1=[Zl.x+Zl.w*0.28,Zl.y+Zl.h*0.74], q2=[Zl.x+Zl.w*0.66,Zl.y+Zl.h*0.74]; lymph(q1[0],q1[1],r,'h','A',-Math.PI/2); lymph(q2[0],q2[1],r,'b','B',-Math.PI/2);
    para('外から来た抗原（▲■）に合うリンパ球は残る',Zl.x+10,q1[1]+r+(nar?18:20),Zl.w-20,fs,'#166534',nar?14:15,true);
    zone(Zp,'自己免疫疾患の例','#fff','#64748b'); let y=Zp.y+(nar?24:30);
    [['関節リウマチ','関節の組織'],['1型糖尿病','すい臓のランゲルハンス島のB細胞'],['重症筋無力症','筋肉の細胞にある受容体']].forEach(o=>{ if(nar){ tx(o[0],Zp.x+12,y+10,11,'#0f172a','left',true); tx('攻撃される：'+o[1],Zp.x+110,y+10,10.5,'#475569'); y+=20; }
      else { tx(o[0],Zp.x+12,y+10,12.5,'#0f172a','left',true); const n=para('攻撃されるもの：'+o[1],Zp.x+12,y+28,Zp.w-24,10.5,'#475569',15); y+=38+n*15; } });
    if(nar) y+=6; tx('免疫寛容（発展）',Zp.x+12,y+14,nar?11:12,'#0f172a','left',true); para('自分の体の成分に対しては免疫がはたらかない状態のこと。',Zp.x+12,y+(nar?30:32),Zp.w-24,10.5,'#475569',15);
    capBox(tol?'リンパ球は、いろいろな形の抗原に合うものがつくられる。そのうち自分の体の成分に反応するものは、取りのぞかれるか はたらきをおさえられるので、ふつうは自分の体を攻撃しない（免疫寛容・発展）。ボタンで、これがはたらかない場合を見てみよう。'
      :'自己免疫疾患：自分の体の細胞や成分を抗原として認識し、免疫がそれを攻撃してしまう病気。関節リウマチ、1型糖尿病、重症筋無力症などがある。',P4.capY,P4.capH,tol?'#15803d':'#dc2626'); }
  function drawHiv(){ const v=S.cd4, fs=nar?10:10.5, bx=nar?20:28, bw=W-2*bx, by=nar?62:60, X=q=>bx+q/1500*bw;
    ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H);
    tx(nar?'血液1 µL 中のヘルパーT細胞の数':'血液 1 µL 中のヘルパーT細胞（CD4陽性Tリンパ球）の数',bx,18,nar?11:12,'#0f172a','left',true);
    [[0,200,'#fecaca'],[200,700,'#fef3c7'],[700,1500,'#dcfce7']].forEach(o=>{ ctx.fillStyle=o[2]; ctx.fillRect(X(o[0]),by,X(o[1])-X(o[0]),16); }); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1; ctx.strokeRect(bx,by,bw,16);
    [0,200,700,1500].forEach(q=>tx(String(q),X(q),by+29,10,'#475569','center')); tx('健康なとき（700〜1500）',X(1100),by+12,fs,'#166534','center',true); if(!nar) tx('200未満：免疫不全状態',X(200)+6,by+42,fs,'#b91c1c','left',true); else tx('200未満：免疫不全状態',X(100)-10,by+42,fs,'#b91c1c','left',true);
    ctx.fillStyle='#0f172a'; ctx.beginPath(); ctx.moveTo(X(v),by+1); ctx.lineTo(X(v)-6,by-9); ctx.lineTo(X(v)+6,by-9); ctx.closePath(); ctx.fill(); pill(Math.round(v)+' 個/µL',X(v),by-14,nar?11:12,'#fff','#0f172a');
    const y0=by+52, Zf=nar?{x:8,y:y0,w:W-16,h:130}:{x:8,y:y0,w:300,h:P4.capY-y0-8}, Zr=nar?{x:8,y:y0+136,w:W-16,h:P4.capY-y0-144}:{x:316,y:y0,w:316,h:P4.capY-y0-8};
    zone(Zf,'血液の中（模式。●1個＝50個/µL）','#eff6ff','#1d4ed8');
    const cols=nar?10:6, rows=nar?3:5, n=Math.round(v/50), r=nar?9:10.5, gw=(Zf.w-20)/cols, gh=(Zf.h-30)/rows;
    for(let i=0;i<Math.min(n,cols*rows);i++){ const x=Zf.x+10+gw*(i%cols+0.5)+Math.sin(clk*0.9+i)*2.5, y=Zf.y+24+gh*(Math.floor(i/cols)+0.5)+Math.cos(clk*0.8+i*1.3)*2.5; lymph(x,y,r,'h','A',-Math.PI/2); if(v<1050&&i>=n-2){ hexa(x-3,y-2,2.4,'#dc2626'); hexa(x+4,y+3,2.4,'#dc2626'); } }
    const nv=clamp(Math.round((1500-v)/75),0,20); for(let i=0;i<nv;i++){ const x=Zf.x+14+((i*97+Math.sin(clk*0.6+i)*8+400)%(Zf.w-28)), y=Zf.y+26+((i*61+Math.cos(clk*0.5+i*2)*8+300)%(Zf.h-36)); hexa(x,y,4,'#dc2626'); ctx.strokeStyle='#7f1d1d'; ctx.lineWidth=1; ctx.stroke(); }
    if(nv>0) pill('赤＝HIV',Zf.x+Zf.w-8,Zf.y+Zf.h-10,fs,'#b91c1c',null,'right');
    // 右：免疫のはたらき
    zone(Zr,'ヘルパーT細胞が活性化するもの（模式）','#fff','#64748b'); const s=clamp(v/700,0,1), st=v>=700?'はたらく':(v>=200?'弱まる':'ほとんどはたらかない'), sc=v>=700?'#166534':(v>=200?'#b45309':'#b91c1c');
    const hw=nar?116:124, hx=Zr.x+Zr.w/2, hy=Zr.y+(nar?40:52), bwid=(Zr.w-36)/2, byy=Zr.y+(nar?86:Zr.h*0.46), bhh=nar?62:84;
    box(hx-hw/2,hy-15,hw,30,'ヘルパーT細胞','#bfdbfe','#1d4ed8','#1e3a8a',nar?11.5:12.5);
    [0,1].forEach(k=>{ const x=Zr.x+12+k*(bwid+12); al(0.2+0.8*s); arrow(hx+(k?30:-30),hy+17,x+bwid/2,byy-3,'#1d4ed8',1.5+4.5*s); al(1);
      rr(x,byy,bwid,bhh,8); ctx.fillStyle=k?'#f3e8ff':'#fef9c3'; ctx.fill(); ctx.strokeStyle=k?'#7e22ce':'#a16207'; ctx.lineWidth=1.5; ctx.stroke();
      tx(k?'細胞性免疫':'体液性免疫',x+bwid/2,byy+(nar?17:22),nar?12:13,k?'#6b21a8':'#854d0e','center',true); tx(k?'キラーT細胞など':'B細胞 → 形質細胞 → 抗体',x+bwid/2,byy+(nar?33:42),nar?9.5:10.5,'#475569','center');
      pill(st,x+bwid/2,byy+bhh-(nar?10:14),nar?11:12,'#fff',sc); });
    const yy=byy+bhh+(nar?10:14), hgt=Zr.y+Zr.h-yy-8; rr(Zr.x+12,yy,Zr.w-24,hgt,8); ctx.fillStyle=v<200?'#fee2e2':'#f1f5f9'; ctx.fill(); ctx.strokeStyle=v<200?'#dc2626':'#cbd5e1'; ctx.lineWidth=1.5; ctx.stroke();
    para(v<200?'日和見感染が起こりやすい：健康なときには発病しないような弱い病原体でも発病する。':'日和見感染：免疫のはたらきが下がったときに、ふつうは発病しない弱い病原体によって発病すること。',Zr.x+20,yy+(nar?15:18),Zr.w-40,nar?10.5:11.5,v<200?'#b91c1c':'#475569',nar?14:16,v<200);
    capBox('エイズ（後天性免疫不全症候群）：HIV（ヒト免疫不全ウイルス）がヘルパーT細胞に感染して増え、ヘルパーT細胞が減っていく。ヘルパーT細胞はB細胞やキラーT細胞を活性化する細胞なので、体液性免疫も細胞性免疫もはたらきにくくなる。スライダーか「経過を再生」で数を変えてみよう。',P4.capY,P4.capH,'#b91c1c'); }
  function drawKessei(){ const fs=nar?10:10.5, t=P4.zt, inj=P4.inj;
    ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H);
    const steps=['① 弱めた毒素を、ウマなどの動物に注射する','② 動物の体内で、毒素に対する抗体ができる','③ 抗体をふくむ血清を取り出す','④ 血清を患者に注射する'];
    let yb; if(nar){ const w=(W-16-8)/2; steps.forEach((s,i)=>box(8+(i%2)*(w+8),8+Math.floor(i/2)*58,w,50,s,i===3&&inj?'#ddd6fe':'#f5f3ff','#7c3aed','#4c1d95',10.5)); yb=128; }
    else { const w=(W-16-3*14)/4; steps.forEach((s,i)=>{ box(8+i*(w+14),10,w,62,s,i===3&&inj?'#ddd6fe':'#f5f3ff','#7c3aed','#4c1d95',11.5); if(i<3) tx('→',8+i*(w+14)+w+7,46,13,'#7c3aed','center',true); }); yb=84; }
    const Zb=nar?{x:8,y:yb,w:W-16,h:150}:{x:8,y:yb,w:300,h:P4.capY-yb-8}, Zg=nar?{x:8,y:yb+156,w:W-16,h:P4.capY-yb-164}:{x:316,y:yb,w:316,h:P4.capY-yb-8};
    zone(Zb,'患者の体液（▼＝毒素）','#fff7ed','#c2410c'); let bound=0;
    for(let i=0;i<8;i++){ const x=Zb.x+Zb.w*(0.14+0.24*(i%4)+0.05*(i>3?1:0))+Math.sin(clk*0.9+i*2)*5, y=Zb.y+Zb.h*(i>3?0.66:0.32)+((i*29)%17)-8+Math.cos(clk*0.8+i)*5, b0=0.5+0.35*i, f=inj?ez(t,b0,b0+1):0;
      if(f>=1) bound++; al(f>=1?0.55:1); ag(x,y+3,6,'A',Math.PI); al(1); if(f>0){ const p=mix([Zb.x+16,Zb.y+24],[x,y+15],f); abY(p[0],p[1],8,'A',0); } }
    P4.bound=bound; if(inj) pill('抗体が毒素に結合：'+bound+' / 8',Zb.x+Zb.w-8,Zb.y+Zb.h-10,fs,'#fff','#7c3aed','right'); else pill('まだ抗体がない',Zb.x+Zb.w-8,Zb.y+Zb.h-10,fs,'#b91c1c',null,'right');
    zone(Zg,'抗体の量の変化（模式図・数値なし）','#fff','#64748b'); const g={x:Zg.x+30,y:Zg.y+28,w:Zg.w-44,h:Zg.h-(nar?74:92)};
    ctx.strokeStyle='#64748b'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(g.x,g.y); ctx.lineTo(g.x,g.y+g.h); ctx.lineTo(g.x+g.w,g.y+g.h); ctx.stroke(); tx('時間 →',g.x+g.w,g.y+g.h+13,10,'#64748b','right'); ctx.save(); ctx.translate(g.x-9,g.y+g.h/2); ctx.rotate(-Math.PI/2); tx('抗体の量',0,0,10,'#64748b','center'); ctx.restore();
    const fa=u=>u<0.1?0:0.9*Math.exp(-(u-0.1)/0.22), fv=u=>u<0.22?0:(u<0.5?0.5*sm((u-0.22)/0.28):0.5-0.16*(u-0.5)/0.5);
    [[fa,'#7c3aed'],[fv,'#dc2626']].forEach(o=>{ ctx.strokeStyle=o[1]; ctx.lineWidth=2.4; ctx.lineJoin='round'; ctx.beginPath(); for(let i=0;i<=100;i++){ const u=i/100, x=g.x+u*g.w, y=g.y+g.h-o[0](u)*g.h; if(i) ctx.lineTo(x,y); else ctx.moveTo(x,y); } ctx.stroke(); });
    tx('💉',g.x+0.1*g.w,g.y+g.h+14,11,'#0f172a','center');
    const ly=g.y+g.h+(nar?26:30); ctx.fillStyle='#7c3aed'; ctx.fillRect(Zg.x+12,ly-8,14,4); tx('血清療法：すぐ効くが、長くは続かない',Zg.x+32,ly-2,fs,'#4c1d95','left',true); ctx.fillStyle='#dc2626'; ctx.fillRect(Zg.x+12,ly+(nar?8:10),14,4); tx('予防接種：日数がかかるが、記憶細胞が残る',Zg.x+32,ly+(nar?14:16),fs,'#b91c1c','left',true);
    capBox('血清療法：あらかじめ動物につくらせた抗体をふくむ血清を注射して、毒素などを抗体で無毒化する治療法。すぐに効くが、自分の体で抗体をつくったわけではないので記憶細胞はできず、効果は長く続かない。ヘビ毒や破傷風などに用いられる。北里柴三郎らが開発した。',P4.capY,P4.capH,'#7c3aed'); }
  function draw4(){ if(S.th==='kafun'){ ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H); drawKafun(); } else if(S.th==='jiko') drawJiko(); else if(S.th==='hiv') drawHiv(); else drawKessei(); if(S.paused) pill('一時停止中',W-14,P4.capY+P4.capH-9,10.5,'#334155','#e2e8f0','right'); }

  // ===== 画面の外の表示・操作
  const fld=id=>{ const e=$(id); return e?e.closest('.field'):null; };
  function showF(id,on){ const f=fld(id); if(f) f.style.display=on?'':'none'; }
  function setK(id,s){ const e=$(id); if(e&&e.previousElementSibling&&e.previousElementSibling.textContent!==s) e.previousElementSibling.textContent=s; }
  function setV(id,s){ const e=$(id); if(!e||e.textContent===s) return; e.textContent=s; e.style.fontSize=s.length>13?'12.5px':(s.length>9?'14px':(s.length>6?'16.5px':'')); }
  function setSel(id,v){ const e=$(id); e.value=String(v); const l=$(id+'L'); if(l) l.textContent=e.dataset.fmt?e.dataset.fmt.replace('{v}',e.value):e.value; }
  function stat(){ const sc=S.scene;
    if(sc===1){ const c=P1.cnt; setK('sA','体の表面で止めた病原体'); setV('sA',c.stop+' 個'); setK('sB','食作用で取りこんだ病原体'); setV('sB',c.eat+' 個'); setK('sC','NK細胞がこわした感染細胞'); setV('sC',c.nk+' 個'); setK('sD','リンパ節へ向かった樹状細胞'); setV('sD',c.dc+' 個');
      setShare('【免疫：3つの防御】体の表面で止めた病原体'+c.stop+'個、食作用で取りこんだ'+c.eat+'個、NK細胞がこわした感染細胞'+c.nk+'個。皮膚・粘膜 → 自然免疫 → 獲得免疫の順に病原体を防ぐ｜シミュラボ'); }
    else if(sc===2){ const L=stg(), t=S.ag; setK('sA','見ている反応'); setV('sA',S.imm==='tai'?'体液性免疫':'細胞性免疫'); setK('sB','いまの段階'); setV('sB',(P2.st+1)+'／'+L.length+' '+L[P2.st]); setK('sC','入ってきた抗原'); setV('sC','抗原'+t+'（'+AGM[t]+'）');
      setK('sD',P2.test?'別の抗原（'+AGM[other(t,1)]+'）に抗体は':'反応するリンパ球'); setV('sD',P2.test?'結合しない':AGM[t]+' に合うものだけ');
      setShare('【獲得免疫のしくみ】樹状細胞の抗原提示 → 形の合うヘルパーT細胞 → '+(S.imm==='tai'?'B細胞が形質細胞になって抗体を放出（体液性免疫）':'キラーT細胞が感染細胞をこわす（細胞性免疫）')+'。抗原に合うリンパ球だけがはたらく｜シミュラボ'); }
    else if(sc===3){ const c=abAt(P3.day,S.sc3,S.d2), hasB=S.sc3==='diff'||S.sc3==='both', vac=S.sc3==='vac'; setK('sA',vac?'ワクチン接種からの日数':'1回目の注射からの日数'); setV('sA',Math.round(P3.day)+' 日目'); setK('sB','抗原Aに対する抗体（相対値）'); setV('sB',fmtA(c.A));
      setK('sC',hasB?'抗原Bに対する抗体（相対値）':(vac?'ワクチンなしの場合（相対値）':'2回目の注射')); setV('sC',hasB?fmtA(c.B):(vac?fmtA(c.N||0):S.d2+' 日目'));
      setK('sD','抗原Aへの応答'); setV('sD',(S.sc3!=='diff'&&P3.day>=S.d2)?'二次応答':'一次応答');
      setShare('【一次応答と二次応答】同じ抗原の2回目は、約2日で抗体が増え始め、7日後には1回目の最大の約32倍に（模式図）。記憶細胞が残っているため。別の抗原では一次応答からやり直し｜シミュラボ'); }
    else { const th=S.th;
      if(th==='kafun'){ const n=P4.n, sens=n>=2||(n===1&&P4.t>4.6), fire=n>=2&&P4.t>2.6; setK('sA','花粉が入った回数'); setV('sA',n+' 回'); setK('sB','マスト細胞の表面の抗体'); setV('sB',sens?'結合している':'まだない'); setK('sC','ヒスタミンなどの放出'); setV('sC',fire?'放出された':'なし'); setK('sD','症状'); setV('sD',n>=2&&P4.t>3.2?'くしゃみ・鼻水など':'出ていない');
        setShare('【花粉症のしくみ】1回目は抗体（IgE）がマスト細胞につくだけ。2回目以降、アレルゲンが抗体に結合するとヒスタミンが放出され、くしゃみ・鼻水が出る｜シミュラボ'); }
      else if(th==='jiko'){ setK('sA','免疫寛容'); setV('sA',P4.tol?'はたらいている':'はたらかない場合'); setK('sB','自分の細胞への攻撃'); setV('sB',P4.tol?'起こらない':'起こる'); setK('sC','はたらかないと起こる病気'); setV('sC','自己免疫疾患'); setK('sD','例'); setV('sD','関節リウマチ・1型糖尿病など');
        setShare('【自己免疫疾患】自分の体の成分に反応するリンパ球は、ふつう取りのぞかれている（免疫寛容）。これがはたらかないと、免疫が自分の細胞を攻撃してしまう｜シミュラボ'); }
      else if(th==='hiv'){ const v=Math.round(S.cd4); setK('sA','ヘルパーT細胞の数'); setV('sA',v+' 個/µL'); setK('sB','健康なときの数'); setV('sB','700〜1500 個/µL'); setK('sC','体液性免疫・細胞性免疫'); setV('sC',v>=700?'はたらく':(v>=200?'弱まる':'ほとんどはたらかない')); setK('sD','日和見感染'); setV('sD',v<200?'起こりやすい':'起こりにくい');
        setShare('【エイズ】HIVはヘルパーT細胞に感染して数を減らす。血液1µLあたり200個未満（健康なとき700〜1500個）になると免疫不全の状態になり、日和見感染が起こりやすくなる｜シミュラボ'); }
      else { const b=P4.inj?(P4.bound||0):0; setK('sA','体液中の毒素'); setV('sA','8 個'); setK('sB','抗体が結合した毒素'); setV('sB',b+' 個'); setK('sC','効きはじめ'); setV('sC',P4.inj?'注射してすぐ':'まだ注射していない'); setK('sD','記憶細胞'); setV('sD','できない');
        setShare('【血清療法】動物につくらせた抗体をふくむ血清を注射して、毒素を無毒化する。すぐに効くが、記憶細胞はできないので長くは続かない。予防接種とのちがい｜シミュラボ'); } } }
  function syncUI(){ const sc=S.scene, b1=$('b1'), b2=$('b2'), b3=$('b3'); const show=(b,on)=>{ b.style.display=on?'':'none'; };
    document.querySelectorAll('.mk-tabs button').forEach(b=>b.classList.toggle('on',+b.dataset.m===sc));
    showF('ent',sc===1); showF('imm',sc===2); showF('ag',sc===2); showF('sc3',sc===3); showF('d2',sc===3); showF('th',sc===4); showF('cd4',sc===4&&S.th==='hiv');
    if(sc===1){ b1.textContent='🦠 病原体が来る'; b2.textContent='↺ はじめから'; show(b2,1); show(b3,0); }
    else if(sc===2){ const last=P2.st>=stg().length-1; b1.textContent=P2.auto?'⏸ 自動を止める':'▶ 自動で進める'; b2.textContent=last?'🧪 別の抗原を入れてみる':'次の段階へ →'; show(b2,!last||(S.imm==='tai'&&!P2.test)); b3.textContent='↺ はじめから'; show(b3,1); }
    else if(sc===3){ b1.textContent=P3.play?'⏸ 止める':'▶ 0日目から再生'; if(!P3.play&&!P3.fresh&&P3.day<XMAX-0.5&&P3.day>0) b1.textContent='▶ 続きを再生'; b2.textContent='↺ 0日目にもどす'; show(b2,1); show(b3,0); }
    else { const th=S.th; show(b3,0); show(b2,th!=='jiko'); b2.textContent='↺ はじめから';
      b1.textContent=th==='kafun'?'🌼 花粉が入る（'+(P4.n+1)+'回目）':(th==='jiko'?(P4.tol?'⚠ 免疫寛容がはたらかない場合':'✔ 免疫寛容がはたらく場合'):(th==='hiv'?(P4.play?'⏸ 止める':'▶ 経過を再生（治療しない場合）'):'💉 血清を注射')); }
    $('b4').textContent=S.paused?'▶ 再開':'⏸ 一時停止';
    cv.setAttribute('aria-label',sc===1?'皮膚や粘膜、食作用をする白血球、NK細胞が病原体を防ぐようす':sc===2?'樹状細胞の抗原提示から、T細胞・B細胞がはたらくまでの流れ':sc===3?'一次応答と二次応答の、抗体の量と日数のグラフ':'アレルギー・自己免疫疾患・エイズ・血清療法の図'); }
  function resetScene(){ if(S.scene===1) reset1(); else if(S.scene===2) reset2(); else if(S.scene===3){ lay3(); P3.play=false; P3.day=S.d2+AB.P2; P3.fresh=true; } else { reset4(); } }
  function setScene(n){ S.scene=clamp(Math.round(n),1,4); resetScene(); if(S.scene===1) spawn1(6); syncUI(); stat(); }
  function press(k){ const sc=S.scene;
    if(sc===1){ if(k===1) spawn1(6); else if(k===2) reset1(); }
    else if(sc===2){ const n=stg().length;
      if(k===1){ if(!P2.auto&&P2.st>=n-1) reset2(); P2.auto=!P2.auto; }
      else if(k===2){ if(P2.st<n-1){ P2.st++; P2.u=0; } else if(S.imm==='tai'&&!P2.test){ P2.test=true; P2.tt=0; } }
      else if(k===3) reset2(); }
    else if(sc===3){ if(k===1){ if(P3.play) P3.play=false; else { if(P3.fresh||P3.day>=XMAX-0.5) P3.day=0; P3.fresh=false; P3.play=true; } } else if(k===2){ P3.play=false; P3.day=0; P3.fresh=false; } }
    else { const th=S.th;
      if(k===2){ reset4(); if(th==='hiv'){ S.cd4=1100; setSel('cd4',1100); } }
      else if(k===1){ if(th==='kafun'){ P4.n++; P4.t=0; } else if(th==='jiko'){ P4.tol=!P4.tol; P4.jt=0; } else if(th==='hiv'){ if(!P4.play&&S.cd4<=50){ S.cd4=1100; setSel('cd4',1100); } P4.play=!P4.play; } else { P4.inj=true; P4.zt=0; } } }
    syncUI(); stat(); }
  function inG3(x,y){ const g=G3.g; return x>g.x-14&&x<g.x+g.w+14&&y>g.y-6&&y<g.y+g.h+22; }
  function tap(x,y){ if(S.scene===1){ if(y<P1.by){ spawn1(1,clamp(x,10,W-10)); stat(); } }
    else if(S.scene===3&&inG3(x,y)){ P3.drag=true; P3.play=false; P3.fresh=false; P3.day=clamp((x-G3.g.x)/G3.g.w*XMAX,0,XMAX); syncUI(); stat(); } }
  function update(dt){ const d=dt*S.spd; clk+=dt; if(S.scene===1) upd1(d); else if(S.scene===2) upd2(d); else if(S.scene===3) upd3(d); else upd4(d); }
  function draw(){ if(S.scene===1) draw1(); else if(S.scene===2) draw2(); else if(S.scene===3) draw3(); else draw4(); }
  let lastT=0, lastStat=0;
  function loop(ts){ const dt=Math.min(0.05,(ts-(lastT||ts))/1000); lastT=ts; if(!S.paused) update(dt); draw(); if(ts-lastStat>200){ lastStat=ts; stat(); } requestAnimationFrame(loop); }
  function readCtl(){ S.ent=$('ent').value; S.imm=$('imm').value; S.ag=$('ag').value; S.sc3=$('sc3').value; S.d2=+$('d2').value; S.th=$('th').value; S.cd4=+$('cd4').value; S.spd=+$('spd').value; }
  document.querySelectorAll('.mk-tabs button').forEach(b=>b.addEventListener('click',()=>setScene(+b.dataset.m)));
  ['d2','cd4'].forEach(id=>$(id).addEventListener('input',()=>{ if(id==='cd4') P4.play=false; readCtl(); if(id==='d2'&&P3.fresh) P3.day=S.d2+AB.P2; syncUI(); stat(); }));
  ['ent','imm','ag','sc3','th','spd'].forEach(id=>$(id).addEventListener('change',()=>{ readCtl(); if(id==='ent'){ reset1(); spawn1(6); } else if(id==='imm'||id==='ag') reset2(); else if(id==='th') reset4(); syncUI(); stat(); }));
  $('b1').addEventListener('click',()=>press(1)); $('b2').addEventListener('click',()=>press(2)); $('b3').addEventListener('click',()=>press(3));
  $('b4').addEventListener('click',()=>{ S.paused=!S.paused; syncUI(); });
  cv.addEventListener('pointerdown',e=>{ const p=cpos(cv,e); tap(p[0]/dpr,p[1]/dpr); if(P3.drag){ try{ cv.setPointerCapture(e.pointerId); }catch(_){} } });
  cv.addEventListener('pointermove',e=>{ if(!P3.drag||S.scene!==3) return; const p=cpos(cv,e); P3.day=clamp((p[0]/dpr-G3.g.x)/G3.g.w*XMAX,0,XMAX); stat(); });
  const dragEnd=()=>{ P3.drag=false; }; cv.addEventListener('pointerup',dragEnd); cv.addEventListener('pointercancel',dragEnd);
  function layAll(){ reset1(); reset2(); lay3(); reset4(); }
  function refit(){ const was=nar, want=forceNar==null?!!mq.matches:forceNar; if(want!==was){ sizeCv(); layAll(); if(S.scene===1) spawn1(6); } }
  window.addEventListener('resize',refit); if(mq.addEventListener) mq.addEventListener('change',refit);
  sizeCv(); readCtl(); layAll();
  { const hs={'#kakutoku':2,'#niji':3,'#ijou':4}[location.hash]; setScene(hs||1); }
  draw(); requestAnimationFrame(loop);
  // 確認用：__t.s＝状態、__t.set({…})＝画面・設定を直接切りかえる、__t.step(秒)＝時間を進める、__t.ab(日,場面,2回目の日)＝③の曲線の値
  window.__t={ s:S, ab:abAt, resp:resp,
    step:function(sec){ const n=Math.max(1,Math.round(sec*30)); for(let i=0;i<n;i++) update(sec/n); syncUI(); draw(); stat(); return S; },
    set:function(o){ o=o||{};
      if(o.narrow!==undefined){ forceNar=o.narrow; sizeCv(); layAll(); }
      ['ent','imm','ag','sc3','th','spd'].forEach(k=>{ if(o[k]!=null) setSel(k,o[k]); }); if(o.d2!=null) setSel('d2',clamp(Math.round(+o.d2),35,84)); if(o.cd4!=null) setSel('cd4',clamp(Math.round(+o.cd4/10)*10,50,1500));
      readCtl(); if(o.scene!=null) setScene(+o.scene); else if(o.ent!=null||o.imm!=null||o.ag!=null||o.th!=null||o.narrow!==undefined){ resetScene(); if(S.scene===1) spawn1(6); }
      if(o.paused!=null) S.paused=!!o.paused;
      if(o.stage!=null){ P2.st=clamp(Math.round(+o.stage)-1,0,stg().length-1); P2.u=o.u!=null?+o.u:D2; } else if(o.u!=null) P2.u=+o.u;
      if(o.test!=null){ P2.test=!!o.test; P2.tt=P2.test?3:0; if(P2.test){ P2.st=stg().length-1; P2.u=D2; } }
      if(o.day!=null){ P3.day=clamp(+o.day,0,XMAX); P3.fresh=false; P3.play=false; } if(o.play!=null){ P3.play=!!o.play; P4.play=!!o.play; }
      if(o.n!=null){ P4.n=Math.max(0,Math.round(+o.n)); P4.t=o.t!=null?+o.t:9; } if(o.tol!=null){ P4.tol=!!o.tol; P4.jt=o.t!=null?+o.t:9; } if(o.inj!=null){ P4.inj=!!o.inj; P4.zt=o.t!=null?+o.t:9; }
      if(o.go) press(+o.go||1); if(o.tap) tap(+o.tap[0],+o.tap[1]);
      if(o.step){ const n=Math.max(1,Math.round(o.step*30)); for(let i=0;i<n;i++) update(o.step/n); }
      syncUI(); draw(); stat(); return S; } };
'''

# ---- 記事
ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>ヒトの体には、病原体などの異物を体に入れない、入ってきたら取りのぞく、というしくみが何重にも備わっています。①<b>物理的・化学的防御</b>（皮膚の角質層、粘膜の粘液と繊毛、リゾチームなど）、②<b>自然免疫</b>（好中球・マクロファージ・樹状細胞の<b>食作用</b>、NK細胞）、③<b>獲得免疫</b>（T細胞・B細胞が、特定の抗原だけに反応する）の3つです。</p>
<p>獲得免疫では、抗原と形の合うリンパ球だけが増え、<b>形質細胞（抗体産生細胞）</b>が抗体を出す<b>体液性免疫</b>と、<b>キラーT細胞</b>が感染細胞をこわす<b>細胞性免疫</b>がはたらきます。増えたリンパ球の一部は<b>記憶細胞</b>として残るので、同じ抗原が2回目に入ったときは、1回目より速く、多くの抗体がつくられます（<b>二次応答</b>）。このシミュレーターでは、この流れを4つの画面で観察し、アレルギー・自己免疫疾患・エイズ・血清療法までを確かめられます。</p>
''' + N('<b>対応する単元</b>：高等学校「生物基礎」（2）ヒトの体の調節 ア（ｲ）免疫「㋐免疫の働き」。学習指導要領解説は、ここで「免疫応答の概要」を扱い、「白血球による食作用についての資料」や「一次応答と二次応答における抗体生産量の変化を示した資料」に基づいて考察させ、記憶細胞や予防接種、身近な疾患の例として花粉症やエイズなどに触れることを挙げています。「科学と人間生活」（ヒトの生命現象：免疫、アレルギー）や、中学校2年「生物の体のつくりと働き」（白血球のはたらき）の発展としても使えます。') + '''
<h2>授業での使い方</h2>
<h3>導入：病原体はどこで止められるか（①3つの防御）</h3>
<p>「体の表面」を「皮膚（傷なし）」にして「🦠 病原体が来る」を押すと、病原体は角質層で止まり、中に入れません。「皮膚（傷あり）」に切りかえると、傷口から入った病原体を好中球・マクロファージ・樹状細胞が追いかけて取りこみます（食作用）。「気管の粘膜」では、粘液と繊毛が病原体を外へ送り出しますが、一部のウイルス（六角形の小さい粒）は細胞に感染し、その感染細胞をNK細胞がこわします。病原体を取りこんだ樹状細胞が右の「リンパ節へ」向かうところが、②の獲得免疫の始まりです。</p>
<h3>展開：形の合うリンパ球だけがはたらく（②獲得免疫）・2回目は速くて多い（③一次・二次応答）</h3>
<p>②では「次の段階へ →」で1段階ずつ進めます。受容体の形（くぼみ）がちがうヘルパーT細胞やB細胞が3個ずつあり、抗原の形（▲■●）と合うものだけが結合して増えます。「入ってきた抗原」を変えると、反応する細胞が入れかわります。体液性免疫の最後の段階で「🧪 別の抗原を入れてみる」を押すと、できた抗体が別の抗原には結合しないことを確かめられます。「見る反応」を細胞性免疫にすると、キラーT細胞が感染細胞だけをこわす様子になります。</p>
<p>③では、抗体の量の変化をグラフで見ます。「▶ 0日目から再生」を押す前に、2回目の注射のあとグラフがどうなるかを予想させます。場面を「2回目は別の抗原B」にすると、抗原Bに対する抗体は一次応答と同じ形でゆっくり増えます。「ワクチン→病原体が侵入」では、ワクチンを接種していない場合（点線）と立ち上がりをくらべられます。グラフを指でなぞると、その日の値が下に出ます。</p>
<h3>まとめ：免疫がはたらきすぎる・はたらかない（④免疫の異常）</h3>
<p>④の「テーマ」で、花粉症（アレルギー）、自己免疫疾患、エイズ（HIV）、血清療法を切りかえます。花粉症では「花粉が入る」を2回押して、1回目と2回目で何がちがうかを言葉にさせます。エイズでは、ヘルパーT細胞の数を減らしていくと、体液性免疫と細胞性免疫の両方が弱まる理由を、②の図にもどって説明させます。</p>
<p>画面のアドレスの最後に <code>#kakutoku</code>・<code>#niji</code>・<code>#ijou</code> を付けると、②・③・④の画面から始まります。</p>
<h3>生徒への問いの例</h3>
<ol>
<li>①で、皮膚に傷がないときとあるときで、はたらく防御はどう変わっただろう。3つの防御の順に説明しよう。</li>
<li>②で、3個のB細胞のうち1個だけが増えたのはなぜだろう。抗原を別の形に変えると、どうなると予想できるか。</li>
<li>③で、同じ抗原の2回目は速く・多く抗体ができるのに、別の抗原ではそうならないのはなぜだろう。予防接種のしくみと結びつけて説明しよう。</li>
</ol>
<h2>しくみ・解説</h2>
<h3>用語</h3>
<ul>
<li><b>免疫</b>とは、病原体などの異物を認識して、体から取りのぞくしくみです。</li>
<li><b>食作用</b>とは、白血球が異物を細胞内に取りこんで分解するはたらきです。食作用を行う細胞（好中球・マクロファージ・樹状細胞）を食細胞といいます。</li>
<li><b>抗原</b>とは、リンパ球が異物として認識する物質です。</li>
<li><b>抗原提示</b>とは、樹状細胞などが、取りこんで分解した異物の断片を細胞の表面に出して、T細胞に示すことです。</li>
<li><b>抗体</b>とは、形質細胞がつくって体液中に放出するタンパク質（免疫グロブリン）で、特定の抗原とだけ結合します。抗原と抗体の結合を<b>抗原抗体反応</b>といいます。</li>
<li><b>形質細胞（抗体産生細胞）</b>とは、活性化したB細胞が分化した、抗体をさかんにつくる細胞です。</li>
<li><b>体液性免疫</b>とは、抗体によって異物を取りのぞく免疫です。<b>細胞性免疫</b>とは、キラーT細胞などの細胞が直接はたらいて、感染細胞などを取りのぞく免疫です。</li>
<li><b>免疫記憶</b>とは、一度入った抗原の情報が<b>記憶細胞</b>として残り、同じ抗原が再び入ったときに、すばやく強い免疫応答が起こるしくみです。</li>
<li><b>免疫寛容</b>（発展）とは、自分の体の成分に対しては免疫がはたらかない状態のことです。</li>
</ul>
<h3>3つの防御</h3>
''' + T([["① 物理的・化学的防御", "皮膚の角質層、粘膜の粘液、気管の繊毛／皮膚表面の弱酸性、汗・涙・だ液のリゾチーム、ディフェンシン、胃酸", "異物を体内に入れない", "生まれつき"],
          ["② 自然免疫", "好中球・マクロファージ・樹状細胞（食作用）、NK細胞（感染細胞などをこわす）、炎症", "入ってきた異物を、種類を問わずすぐに取りのぞく", "生まれつき"],
          ["③ 獲得免疫（適応免疫）", "T細胞（ヘルパーT細胞・キラーT細胞）、B細胞、抗体", "特定の抗原だけに強く反応する。記憶が残る", "抗原が入ってから"]],
         ["防御", "はたらくもの", "特徴", "備わる時期"]) + '''
<p>リゾチームは細菌の細胞壁を分解する酵素、ディフェンシンは細菌の細胞膜をこわすタンパク質です。傷口などで自然免疫がはたらくと、血管が広がって血液の成分や白血球が集まり、赤くはれて熱や痛みをもちます。これが<b>炎症</b>です。</p>
<h3>獲得免疫のしくみ（②）</h3>
<ol>
<li>病原体を取りこんだ<b>樹状細胞</b>がリンパ節へ移動し、抗原の断片を細胞の表面に出します（抗原提示）。</li>
<li>T細胞とB細胞は、1個の細胞が1種類の抗原だけを認識します。提示された抗原に合う<b>ヘルパーT細胞</b>と<b>キラーT細胞</b>だけが活性化して増えます。</li>
<li><b>体液性免疫</b>：同じ抗原を認識したB細胞が、ヘルパーT細胞によって活性化されて増え、<b>形質細胞</b>になって抗体を放出します。抗体が結合した異物は、マクロファージなどの食作用で取りのぞかれます。</li>
<li><b>細胞性免疫</b>：キラーT細胞が、感染細胞の表面に出ている抗原の断片を認識して、感染細胞をこわします。ヘルパーT細胞は、マクロファージなどを活性化して食作用をさかんにします。</li>
<li>増えたT細胞・B細胞の一部は<b>記憶細胞</b>として残ります。</li>
</ol>
''' + T([["はたらくもの", "形質細胞がつくる抗体", "キラーT細胞、活性化したマクロファージ"],
          ["おもな相手", "体液中の病原体や毒素", "ウイルスなどに感染した細胞、移植された他人の組織など"],
          ["ヘルパーT細胞の役わり", "B細胞を活性化する", "キラーT細胞やマクロファージを活性化する"],
          ["例", "予防接種、血清療法", "ツベルクリン反応、移植された臓器への拒絶反応"]],
         ["", "体液性免疫", "細胞性免疫"]) + '''
<h3>一次応答と二次応答（③のグラフの描き方）</h3>
<p>初めての抗原が入ったときの免疫応答を<b>一次応答</b>、同じ抗原が2回目以降に入ったときの応答を<b>二次応答</b>といいます。一次応答では、抗原に合うリンパ球がごくわずかしかないので、増えて抗体が出てくるまでに日数がかかります。二次応答では、記憶細胞がすぐに増えて形質細胞になるので、抗体は短い時間で、一次応答よりずっと多くつくられます。別の抗原には別のリンパ球が反応するので、抗原Aの記憶細胞があっても、初めての抗原Bに対しては一次応答になります。</p>
<p>③のグラフは、次の値をめやすにして描いた<b>模式図</b>です（特定の実験の測定値ではありません）。縦軸は対数目盛りで、一次応答の最大を1とした相対値です。</p>
''' + T([["一次応答で抗体が検出されるまで", "6日", "「ふつう5〜7日」（Mayer）の中央。「約10日」とする教科書もある（OpenStax）"],
          ["一次応答で抗体が最大になる日", "28日目", "「4週間」（予防接種基礎講座2017の図。IgG抗体）"],
          ["二次応答で抗体が増え始めるまで", "2日", "「数日」（OpenStax）。この値は模式（出どころに具体的な日数はない）"],
          ["二次応答で抗体が最大になる日", "2回目から7日後", "「7日以内」（予防接種基礎講座2017の図）"],
          ["二次応答の最大／一次応答の最大", "約32倍（√1000）", "抗原に反応できるB細胞が、1回目のあと約10〜100倍になる（Janeway）ことから、その中間をめやすにした。抗体の量の比の実測値ではない"],
          ["最大になったあとの減り方", "21日で半分", "IgG抗体の半減期 21日（BioNumbers）。二次応答は最大の量が3週間続くとした（模式）"]],
         ["項目", "このシミュレーター", "めやすにした出どころ"]) + '''
<p>この描き方で、2回目の注射を42日目にしたときの値は次のようになります。</p>
''' + T([["6日目", "検出できない", "一次応答が始まる前"], ["14日目", "約0.16", "一次応答で増えているところ"], ["28日目", "1.00", "一次応答の最大"], ["42日目（2回目の直前）", "約0.63", "減ってきている"],
          ["46日目（2回目から4日後）", "約2.3", "一次応答の最大をこえる"], ["49日目（2回目から7日後）", "約32", "二次応答の最大"], ["140日目", "約3.2", "ゆっくり減るが、一次応答の最大より多い"]],
         ["1回目からの日数", "抗原Aに対する抗体の量（相対値）", "ようす"]) + '''
<p>実際の抗体の量や日数は、抗原の種類や量、動物の種類、測り方によって大きく変わります。教科書のグラフも「一次応答より二次応答のほうが速く、多い」ことを示す模式図です。定期テストでは、数値ではなく、グラフの形と理由（記憶細胞）を説明できることが大切です。</p>
<h3>予防接種（ワクチン）と血清療法</h3>
''' + T([["注射するもの", "弱毒化・不活化した病原体や、その成分など（ワクチン）", "あらかじめ動物につくらせた抗体をふくむ血清"],
          ["しくみ", "一次応答を起こさせて、記憶細胞をつくっておく", "注射した抗体が、毒素などに結合して無毒化する"],
          ["効きはじめ", "抗体ができるまで日数がかかる", "すぐ"],
          ["続く長さ", "記憶細胞が残るので長い", "注射した抗体がなくなると終わる（記憶細胞はできない）"],
          ["目的", "予防", "治療（ヘビ毒、破傷風など）"]],
         ["", "予防接種", "血清療法"]) + '''
<p>血清療法は、1890年に北里柴三郎とベーリングが、破傷風とジフテリアで開発しました。</p>
<h3>免疫の異常（④）</h3>
<ul>
<li><b>アレルギー</b>：免疫が過敏に反応して、体に不都合な症状が出ることです。原因となる抗原を<b>アレルゲン</b>といいます。花粉症では、花粉のアレルゲンに対する抗体（IgE）がマスト細胞（肥満細胞）の表面に結合し、次にアレルゲンが入ると、マスト細胞からヒスタミンなどが放出されて、くしゃみ・鼻水・目のかゆみが起こります。全身に急に強い症状が出るものを<b>アナフィラキシー</b>、血圧の低下などをともなうものを<b>アナフィラキシーショック</b>といいます。</li>
<li><b>自己免疫疾患</b>：自分の体の細胞や成分を抗原として認識し、免疫が攻撃してしまう病気です。関節リウマチ、1型糖尿病、重症筋無力症などがあります。</li>
<li><b>エイズ（後天性免疫不全症候群）</b>：HIV（ヒト免疫不全ウイルス）がヘルパーT細胞に感染し、ヘルパーT細胞が減っていく病気です。ヘルパーT細胞はB細胞もキラーT細胞も活性化するので、体液性免疫と細胞性免疫の両方がはたらきにくくなり、健康なときには発病しない弱い病原体で発病する<b>日和見感染</b>が起こりやすくなります。血液 1 µL 中のTリンパ球（CD4陽性）は、健康なときは700〜1500個で、200個未満になると免疫不全の状態になるとされています（厚生労働省サイト「HIV検査・相談マップ」）。</li>
</ul>
''' + P('このシミュレーターで単純化した点：①②④の細胞・病原体・抗体は、実際の大きさや数の比とはちがう模式図です（抗体は細胞よりずっと小さく、数はずっと多い）。抗原と受容体・抗体の「形が合う」は、▲■●◆の4種類の形で表しています。実際のリンパ球の受容体は非常に多くの種類があります。②では、B細胞が抗原を取りこんでヘルパーT細胞に提示する過程や、サイトカイン、MHCは省略しています。①で病原体が止まる割合、④のエイズで「ヘルパーT細胞が700個より少なくなると免疫のはたらきを表す矢印が細くなる」表示や、血清療法のグラフは、関係を示すための模式で、測定値ではありません。病気の診断や治療、予防接種を受けるかどうかの判断には使えません。') + '''
<h2>参考</h2>
<ul class="seo-refs">
<li>''' + A(MEXT_KOU, "文部科学省「高等学校学習指導要領（平成30年告示）解説 理科編 理数編」") + ''' 生物基礎（2）ヒトの体の調節 ア（ｲ）免疫 ㋐免疫の働き（p.122）</li>
<li>高等学校「生物基礎」の教科書「免疫」（物理的・化学的防御、自然免疫、獲得免疫、免疫記憶、免疫と病気）</li>
<li>Gene Mayer ''' + A(MAYER, "Immunology – Chapter Eight: Antibody formation") + '''（Microbiology and Immunology On-line, University of South Carolina School of Medicine）：一次応答の誘導期は「ふつう5〜7日」、二次応答は誘導期が短く、抗体の量が多く、長く続く</li>
<li>OpenStax ''' + A(OPENSTAX, "Microbiology 18.4 B Lymphocytes and Humoral Immunity") + '''：一次応答では約10日間は血清中に抗体が検出されず、二次応答ではこれが数日に短くなる</li>
<li>古市宗弘「免疫のシステムとワクチンの働き」予防接種基礎講座2017（''' + A(FURUICHI, "厚生労働省サイト掲載の資料") + '''）：一次免疫応答は4週間、二次免疫応答は7日以内に抗体（IgG）が最大になる図</li>
<li>''' + A(MHLW51, "厚生労働省 第51回厚生科学審議会予防接種・ワクチン分科会予防接種基本方針部会 資料5") + '''（2023年1月26日）：免疫記憶と、感染後に早く抗体が上がる例</li>
<li>C. A. Janeway ほか ''' + A(JANEWAY, "Immunobiology, 5th edition (2001) Chapter 10 “Immunological memory”") + '''：抗原に反応できるB細胞は、初回の免疫のあと約10〜100倍に増える</li>
<li>''' + A(BIONUM, "BioNumbers ID 104765（Harvard Medical School）") + '''：ヒトの IgG1 の半減期 21日</li>
<li>''' + A(HIVMAP, "厚生労働省サイト「HIV検査・相談マップ」HIV・エイズって何？") + '''：健康なときのTリンパ球は血液 1 µL 中に700〜1500個、200個未満で免疫不全状態</li>
<li>''' + A(MSD, "MSDマニュアル家庭版「獲得免疫」") + '''：一次免疫反応と二次免疫反応、メモリー細胞</li>
</ul>
'''

FAQS = [
    ("自然免疫と獲得免疫のちがいは何ですか？", "自然免疫は、生まれつき備わっていて、異物の種類を問わずすぐにはたらく免疫です。好中球・マクロファージ・樹状細胞の食作用や、NK細胞による感染細胞の排除があります。獲得免疫は、T細胞やB細胞が特定の抗原だけを認識してはたらく免疫で、はたらき始めるまでに日数がかかりますが、反応が強く、記憶細胞が残ります。"),
    ("体液性免疫と細胞性免疫のちがいは？", "体液性免疫は、B細胞が分化した形質細胞（抗体産生細胞）がつくる抗体によって、体液中の病原体や毒素を取りのぞく免疫です。細胞性免疫は、キラーT細胞が感染細胞を直接こわしたり、ヘルパーT細胞がマクロファージを活性化したりして、細胞がはたらいて異物を取りのぞく免疫です。どちらも、樹状細胞の抗原提示とヘルパーT細胞の活性化から始まります。"),
    ("二次応答は、なぜ一次応答より速くて強いのですか？", "一次応答のときに増えたT細胞・B細胞の一部が、記憶細胞として体内に残っているからです。同じ抗原が再び入ると、記憶細胞がすぐに増えて形質細胞などになるので、短い時間で多量の抗体がつくられます。記憶細胞は抗原ごとにちがうので、別の抗原が入ったときは一次応答になります。"),
    ("予防接種（ワクチン）と血清療法のちがいは？", "予防接種は、弱毒化・不活化した病原体やその成分などを接種して、あらかじめ一次応答を起こさせ、記憶細胞をつくっておく方法です。本物の病原体が入ったときに二次応答が起こります。血清療法は、動物につくらせた抗体をふくむ血清を注射して、毒素などをすぐに無毒化する治療法です。自分で抗体をつくるわけではないので、記憶細胞はできず、効果は長く続きません。"),
    ("花粉症は、なぜ起こるのですか？", "花粉にふくまれる物質（アレルゲン）に対して、免疫が過敏に反応するためです。アレルゲンに対する抗体（IgE）がマスト細胞（肥満細胞）の表面に結合し、次にアレルゲンが入って抗体に結合すると、マスト細胞からヒスタミンなどが放出され、くしゃみ・鼻水・目のかゆみなどが起こります。このような反応をアレルギーといいます。"),
    ("エイズでは、なぜ免疫がはたらかなくなるのですか？", "HIV（ヒト免疫不全ウイルス）が、ヘルパーT細胞に感染して数を減らすからです。ヘルパーT細胞は、B細胞を活性化して抗体をつくらせ（体液性免疫）、キラーT細胞やマクロファージも活性化します（細胞性免疫）。そのため、ヘルパーT細胞が減ると獲得免疫の全体がはたらきにくくなり、健康なときには発病しない病原体による日和見感染が起こりやすくなります。"),
]

SIMS.append(dict(
    slug="meneki", cat="rika", emoji="🛡️", score=81,
    title="免疫のしくみシミュレーター（自然免疫・獲得免疫・一次応答と二次応答）",
    title_tag="免疫のシミュレーター｜自然免疫と獲得免疫、体液性免疫・細胞性免疫、一次応答と二次応答のグラフ（高校 生物基礎）",
    meta_desc="病原体が皮膚・粘膜、食作用、T細胞・B細胞で防がれる流れを、細胞の動きで観察。抗原と形の合うリンパ球だけがはたらく様子、一次応答と二次応答の抗体量のグラフ、ワクチン、花粉症・自己免疫疾患・エイズ・血清療法まで4画面で確かめられる。高校 生物基礎「免疫」の授業向け。",
    og_title="免疫のしくみシミュレーター｜自然免疫・獲得免疫・一次応答と二次応答",
    og_desc="皮膚・粘膜 → 食作用とNK細胞 → T細胞・B細胞。抗原と形の合うリンパ球だけが増え、抗体が結合する。同じ抗原の2回目は速く・多い（二次応答）。花粉症・エイズ・血清療法も図で確かめられる。",
    card_desc="皮膚・粘膜、食作用、T細胞・B細胞と抗体。形の合う・合わないと、一次・二次応答のグラフで免疫を観察。",
    lead="ヒトの免疫を、4つの画面で観察できます。①病原体が皮膚・粘膜、食作用やNK細胞（自然免疫）で防がれる様子、②樹状細胞の抗原提示から、形の合うT細胞・B細胞だけがはたらく獲得免疫（体液性免疫・細胞性免疫）、③一次応答と二次応答の抗体量のグラフとワクチン、④花粉症・自己免疫疾患・エイズ・血清療法です。",
    model="生物基礎 ヒトの体の調節（免疫の働き）",
    level="高校（生物基礎）、科学と人間生活",
    unit="高等学校 生物基礎（2）ヒトの体の調節 ア（ｲ）免疫 ㋐免疫の働き",
    canvas=STAGE,
    controls=select("ent", "体の表面", [("wound", "皮膚（傷あり）"), ("skin", "皮膚（傷なし）"), ("muc", "気管の粘膜")])
             + select("imm", "見る反応", [("tai", "体液性免疫（B細胞と抗体）"), ("sai", "細胞性免疫（キラーT細胞）")])
             + select("ag", "入ってきた抗原", [("A", "抗原A（▲）"), ("B", "抗原B（■）"), ("C", "抗原C（●）")])
             + select("sc3", "場面", [("same", "同じ抗原Aを2回注射"), ("diff", "2回目は別の抗原B"), ("both", "2回目は抗原AとBを同時に"), ("vac", "ワクチン→病原体Aが侵入")])
             + slider("d2", "2回目（侵入）の日", 35, 84, 42, 1, "{v} 日目")
             + select("th", "テーマ", [("kafun", "アレルギー（花粉症）"), ("jiko", "自己免疫疾患"), ("hiv", "エイズ（HIV）"), ("kessei", "血清療法")])
             + slider("cd4", "ヘルパーT細胞の数", 50, 1500, 1100, 10, "{v} 個/µL")
             + select("spd", "速さ", [("1", "ふつう"), ("0.5", "ゆっくり"), ("2", "はやい")]),
    buttons=btn("b1", "🦠 病原体が来る", True) + btn("b2", "↺ はじめから") + btn("b3", "↺ はじめから") + btn("b4", "⏸ 一時停止"),
    stats=stats([("sA", "体の表面で止めた病原体", True), ("sB", "食作用で取りこんだ病原体", False), ("sC", "NK細胞がこわした感染細胞", False), ("sD", "リンパ節へ向かった樹状細胞", False)]),
    legend="抗原の形：▲＝抗原A、■＝抗原B、●＝抗原C（④の◆はアレルゲンや自分の物質）。受容体や抗体の先のくぼみが同じ形のときだけ結合します。青＝ヘルパーT細胞、紫＝キラーT細胞、黄＝B細胞、オレンジのだ円＝形質細胞（抗体産生細胞）、Y字＝抗体、点線の輪＝記憶細胞、緑の星形＝樹状細胞、ピンク＝マクロファージ。①の六角形の小さい粒はウイルス。細胞や抗体の大きさ・数は模式です。③のグラフは教科書・公的資料の記述をめやすに描いた模式図で、縦軸は対数目盛りです。",
    article=ARTICLE, faqs=FAQS,
    rel=[("kansen-agent", "🦠", "感染はこう広がる SIRシミュレーター"), ("virus-sekken-alcohol", "🧴", "ウイルスと洗剤・アルコールのシミュレーター"),
         ("katsudou-deni", "🧠", "ニューロンの興奮シミュレーター"), ("maku-yuso", "🚪", "膜輸送のシミュレーター"), ("hito-karada", "🫀", "人の体のつくりと働き")],
    js=JS))
