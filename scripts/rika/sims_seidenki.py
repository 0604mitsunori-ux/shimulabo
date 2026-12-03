# -*- coding: utf-8 -*-
"""理科の授業向けシミュ（2026-12-03）静電気と放電
   seidenki-houden … 中2「電流とその利用」（第1分野（3）ア（ア）電流 ㋓静電気と電流）
   ①こすって帯電（電子の移動）②電気の力（しりぞけ合う・引き合う）③放電（火花・ネオン管・蛍光灯・雷）
   ④真空放電と電子線（クルックス管：電極板・U字磁石・十字板）⑤電流の正体（導線の中の電子）"""
from common import select, btn, stats, T, N, P

SIMS = []
def sim(**kw): SIMS.append(kw)

MEXT_CHU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)

STAGE = r'''
<style>
.sd-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.sd-tabs button{flex:1 1 auto;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 12px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink-2);cursor:pointer;min-height:40px;}
.sd-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
#s1,#s2,#s3,#s4{font-size:15.5px;line-height:1.4;}
</style>
<div class="sd-tabs" role="tablist">
  <button type="button" data-m="rub" class="on">① こすってためる</button>
  <button type="button" data-m="force">② 力を見る</button>
  <button type="button" data-m="spark">③ 放電</button>
  <button type="button" data-m="tube">④ 真空放電と電子線</button>
  <button type="button" data-m="wire">⑤ 電流の正体</button>
</div>
<canvas id="cv" class="lab light" width="640" height="470" aria-label="静電気と放電のシミュレーション（図の中の物を指でドラッグして動かせます）"></canvas>
'''

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); const W=cv.width,H=cv.height; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
  const PI2=Math.PI*2;
  function tx(s,x,y,size,col,align,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.fillStyle=col; ctx.textAlign=align||'left'; ctx.fillText(s,x,y); ctx.textAlign='left'; }
  function tw(s,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(s).width; }
  function rr(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function circ(x,y,r){ ctx.beginPath(); ctx.arc(x,y,r,0,PI2); }
  function tag(s,x,y,size,col,bg,align){ const w=tw(s,size,true), x0=align==='right'?x-w:align==='center'?x-w/2:x; ctx.fillStyle=bg||'rgba(255,255,255,0.94)'; rr(x0-5,y-size-2,w+10,size+8,6); ctx.fill(); tx(s,x0,y,size,col,'left',true); }
  function arrow(x1,y1,x2,y2,col,w,s){ const dx=x2-x1, dy=y2-y1, l=Math.hypot(dx,dy); if(l<2) return; const ux=dx/l, uy=dy/l; ctx.strokeStyle=col; ctx.lineWidth=w; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2-ux*s*1.3,y2-uy*s*1.3); ctx.stroke(); ctx.lineCap='butt';
    ctx.fillStyle=col; ctx.beginPath(); ctx.moveTo(x2,y2); ctx.lineTo(x2-ux*s*1.7-uy*s,y2-uy*s*1.7+ux*s); ctx.lineTo(x2-ux*s*1.7+uy*s,y2-uy*s*1.7-ux*s); ctx.closePath(); ctx.fill(); }
  // ＋の電気（赤）と −の電気をもつ電子（青）
  function chg(x,y,sg,r,al){ const a0=ctx.globalAlpha; if(al!=null) ctx.globalAlpha=a0*al; circ(x,y,r); ctx.fillStyle=sg>0?'#ef4444':'#2563eb'; ctx.fill(); ctx.strokeStyle='rgba(255,255,255,.95)'; ctx.lineWidth=1.2; ctx.stroke();
    ctx.strokeStyle='#fff'; ctx.lineWidth=Math.max(1.4,r*0.28); ctx.beginPath(); ctx.moveTo(x-r*0.5,y); ctx.lineTo(x+r*0.5,y); if(sg>0){ ctx.moveTo(x,y-r*0.5); ctx.lineTo(x,y+r*0.5); } ctx.stroke(); ctx.globalAlpha=a0; }
  function ring(x,y,r,col,lw){ circ(x,y,r); ctx.strokeStyle=col; ctx.lineWidth=lw||2; ctx.stroke(); }
  function info(y,l1,l2,dark){ const h=l2?52:32; ctx.fillStyle=dark?'rgba(15,23,42,.9)':'rgba(255,255,255,.96)'; ctx.strokeStyle=dark?'#475569':'#cbd5e1'; ctx.lineWidth=1.2; rr(10,y,W-20,h,10); ctx.fill(); ctx.stroke();
    tx(l1,W/2,y+21,14,dark?'#fde68a':'#0f172a','center',true); if(l2) tx(l2,W/2,y+41,12,dark?'#cbd5e1':'#475569','center',false); }
  function strawBody(x,y,w,h){ const g=ctx.createLinearGradient(0,y,0,y+h); g.addColorStop(0,'#f0f9ff'); g.addColorStop(.5,'#bae6fd'); g.addColorStop(1,'#7dd3fc'); ctx.fillStyle=g; rr(x,y,w,h,h/2.6); ctx.fill(); ctx.strokeStyle='#0ea5e9'; ctx.lineWidth=1.5; ctx.stroke(); ctx.fillStyle='rgba(255,255,255,.6)'; rr(x+6,y+3,w-12,Math.max(2,h*0.16),2); ctx.fill(); }
  function tissue(cx,cy,rx,ry,wob,al){ ctx.beginPath(); const n=56; for(let i=0;i<=n;i++){ const a=i/n*PI2, k=1+0.09*Math.sin(a*5+wob)+0.06*Math.sin(a*3-wob*1.7); const x=cx+Math.cos(a)*rx*k, y=cy+Math.sin(a)*ry*k; if(i) ctx.lineTo(x,y); else ctx.moveTo(x,y); } ctx.closePath();
    ctx.fillStyle='rgba(255,255,255,'+(al==null?0.9:al)+')'; ctx.fill(); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1.4; ctx.stroke();
    ctx.strokeStyle='rgba(148,163,184,.6)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(cx-rx*.6,cy-ry*.3); ctx.quadraticCurveTo(cx-rx*.1,cy-ry*.62,cx+rx*.5,cy-ry*.22); ctx.moveTo(cx-rx*.45,cy+ry*.45); ctx.quadraticCurveTo(cx+rx*.1,cy+ry*.1,cx+rx*.6,cy+ry*.4); ctx.stroke(); }
  function fist(x,y,w,h){ ctx.fillStyle='#f5c9a6'; ctx.strokeStyle='#b97a4e'; ctx.lineWidth=1.5; rr(x,y-h/2,w,h,Math.min(w,h)*0.32); ctx.fill(); ctx.stroke(); ctx.beginPath(); for(let k=1;k<4;k++){ ctx.moveTo(x+4,y-h/2+h*k/4); ctx.lineTo(x+w*0.45,y-h/2+h*k/4); } ctx.strokeStyle='rgba(185,122,78,.6)'; ctx.lineWidth=1; ctx.stroke(); }
  // 火花（ジグザグの道すじと枝分かれ）
  function mkBolt(x1,y1,x2,y2,rough,br){ let pts=[[x1,y1],[x2,y2]]; for(let it=0;it<5;it++){ const np=[pts[0]]; for(let i=1;i<pts.length;i++){ const a=pts[i-1], b=pts[i], d=Math.hypot(b[0]-a[0],b[1]-a[1])||1, nx=-(b[1]-a[1])/d, ny=(b[0]-a[0])/d, o=rnd(-1,1)*d*rough; np.push([(a[0]+b[0])/2+nx*o,(a[1]+b[1])/2+ny*o]); np.push(b); } pts=np; }
    const out=[pts]; for(let k=0;k<br;k++){ const i=2+Math.floor(Math.random()*(pts.length-6)), p=pts[i], ang=Math.atan2(y2-y1,x2-x1)+rnd(-1.2,1.2), l=Math.hypot(x2-x1,y2-y1)*rnd(0.3,0.75); out.push(mkBolt(p[0],p[1],p[0]+Math.cos(ang)*l,p[1]+Math.sin(ang)*l,rough,0)[0]); } return out; }
  function drawBolt(b,w,col,glow){ ctx.save(); ctx.lineJoin='round'; ctx.lineCap='round'; b.forEach(function(pts,k){ ctx.beginPath(); pts.forEach(function(p,i){ if(i) ctx.lineTo(p[0],p[1]); else ctx.moveTo(p[0],p[1]); }); ctx.shadowColor=glow; ctx.shadowBlur=18; ctx.strokeStyle=glow; ctx.lineWidth=(k?w*0.6:w)*2.6; ctx.globalAlpha=0.5; ctx.stroke(); ctx.globalAlpha=1; ctx.shadowBlur=5; ctx.strokeStyle=col; ctx.lineWidth=k?w*0.55:w; ctx.stroke(); }); ctx.restore(); }

  let mode='rub', T=0, lastT=0, drag=null, lastStat=0;
  const MAXE=6, NP=8;

  // ================= ① こすってためる =================
  const SX0=96, SX1=544, SY=322, STH=50, DXS=(SX1-SX0-72)/(NP-1);
  const HX=320, HY=462, HR=122, HTOP=HY-HR, NH=30, HS=[2,6,9,13,16,20,23,27];
  const ORD=[3,2,4,1,5,0], DON={straw:[5,6,4,7,1,2], shita:[3,4,2,5,1,6]};
  const R={kind:'straw',sent:0,moved:0,acc:0,strokes:0,ldir:0,mx:320,my:200,hops:[],fx:[],contact:false,auto:false,ph:0,hair:[],lift:0};
  function rubReset(kind){ R.kind=kind||R.kind; R.sent=0; R.moved=0; R.acc=0; R.strokes=0; R.ldir=0; R.hops=[]; R.fx=[]; R.auto=false; R.ph=0; R.mx=320; R.my=R.kind==='straw'?212:182; R.lift=0;
    R.hair=[]; for(let i=0;i<NH;i++){ R.hair.push({a:(198+144*i/(NH-1))*Math.PI/180,th:0,v:0,len:58+((i*37)%21),init:false}); } hairStep(0); }
  function recvPos(i,type){ // type 0:＋ 1:はじめからある − 2:移ってきた電子
    if(R.kind==='straw'){ return [SX0+36+(type===2?(ORD[i]+0.5):i)*DXS, type===0?SY-12:SY+12]; }
    return [R.mx-140+14+(type===2?(ORD[i]+0.5):i)*36.6, type===0?R.my-8.5:R.my+8.5]; }
  function sgeo(i){ const h=R.hair[i], rx=HX+HR*Math.cos(h.a), ry=HY+HR*Math.sin(h.a); let ex=rx+Math.cos(h.th)*h.len, ey=ry+Math.sin(h.th)*h.len; const yb=R.my+17;
    if(ey<yb&&Math.abs(ex-R.mx)<150){ const over=yb-ey; ey=yb; ex+=(i<NH/2?-1:1)*over*0.7; } return [rx,ry,ex,ey]; }
  function donPos(i,type){ // type 0:＋ 1:−
    if(R.kind==='straw'){ const x=R.mx+((i%4)-1.5)*36-6, y=R.my+(i<4?-22:12); return type===0?[x,y]:[x+14,y+10]; }
    const s=sgeo(HS[i]), f=type===0?0.4:0.82; return [s[0]+(s[2]-s[0])*f, s[1]+(s[3]-s[1])*f]; }
  function rubContact(){ return R.kind==='straw' ? Math.abs(R.my-SY)<72 : R.my>HTOP-60; }
  function rubLimit(){ R.mx=clamp(R.mx,100,540); R.my=clamp(R.my,R.kind==='straw'?206:160,R.kind==='straw'?400:HTOP-24); }
  function rubMoved(dx){ R.contact=rubContact(); if(!R.contact||Math.abs(dx)<0.01) return; const d=dx>0?1:-1; if(Math.abs(dx)>0.3&&d!==R.ldir){ R.ldir=d; R.strokes++; } R.acc+=Math.abs(dx);
    if(Math.random()<Math.min(1,Math.abs(dx)*0.1)){ if(R.kind==='straw') R.fx.push({x:R.mx+rnd(-70,70),y:SY-STH/2+rnd(-6,10),t:0,a:rnd(0,PI2)}); else R.fx.push({x:R.mx+rnd(-120,120),y:R.my+17+rnd(0,8),t:0,a:rnd(0,PI2)}); }
    while(R.acc>=150&&R.sent<MAXE){ R.acc-=150; const p=donPos(DON[R.kind][R.sent],1); R.hops.push({j:R.sent,x0:p[0],y0:p[1],t:0}); R.sent++; } if(R.sent>=MAXE) R.acc=0; }
  function hairStep(dt){ const qf=R.kind==='shita'?R.moved/MAXE:0, gap=HTOP-(R.my+17), L=qf*clamp(1.5-gap/140,0,1); R.lift=L;
    for(let i=0;i<NH;i++){ const h=R.hair[i], cx=Math.cos(h.a), sy=Math.sin(h.a), side=i<NH/2?-1:1, rx=HX+HR*cx, ry=HY+HR*sy;
      const rest=Math.atan2(0.78+sy*0.2, cx*0.15+side*0.36);
      const up=Math.atan2((R.my+17)-ry, clamp(rx+(i-(NH-1)/2)*5.5*qf,R.mx-128,R.mx+128)-rx);
      let d=up-rest; while(d>Math.PI) d-=PI2; while(d<-Math.PI) d+=PI2;
      const Le=1-(1-L)*(1-L), tgt=rest+d*Le+0.08*L*Math.sin(T*6+i*1.7)+0.015*Math.sin(T*1.3+i);
      if(!h.init||dt<=0){ h.th=tgt; h.v=0; h.init=true; } else { h.v+=((tgt-h.th)*70-h.v*8)*dt; h.th+=h.v*dt; } } }
  function rubStep(dt){ const px=R.mx;
    if(R.auto){ R.ph+=dt; const busy=R.sent<MAXE||R.hops.length>0;
      if(busy){ const cy=R.kind==='straw'?SY-46:HTOP-30; R.mx+=(320+128*Math.sin(R.ph*4.2)-R.mx)*Math.min(1,dt*16); R.my+=(cy-R.my)*Math.min(1,dt*6); }
      else { const ry=R.kind==='straw'?212:222; R.mx+=(320-R.mx)*Math.min(1,dt*4); R.my+=(ry-R.my)*Math.min(1,dt*2.4); if(Math.abs(R.my-ry)<1.5){ R.auto=false; syncUI(); } }
      rubLimit(); rubMoved(R.mx-px); }
    R.hops.forEach(function(h){ h.t+=dt/0.45; if(h.t>=1){ h.dead=1; R.moved++; const p=recvPos(h.j,2); R.fx.push({x:p[0],y:p[1],t:0,a:0,ring:1}); } }); R.hops=R.hops.filter(function(h){ return !h.dead; });
    R.fx.forEach(function(f){ f.t+=dt; }); R.fx=R.fx.filter(function(f){ return f.t<(f.ring?0.5:0.28); });
    hairStep(dt); }
  function board(x,name,sub,np,nn){ const w=302,y=8,h=66; ctx.fillStyle='#fff'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(x,y,w,h,10); ctx.fill(); ctx.stroke();
    tx(name,x+12,y+24,15,'#0f172a','left',true); if(sub) tx('（'+sub+'）',x+14+tw(name,15,true),y+24,11,'#64748b','left',false);
    tx('＋ '+np+'個',x+12,y+53,15,'#dc2626','left',true); tx('− '+nn+'個',x+92,y+53,15,'#1d4ed8','left',true);
    const st=nn>np?'−に帯電':nn<np?'＋に帯電':'帯電していない', col=nn>np?'#1d4ed8':nn<np?'#dc2626':'#64748b', bg=nn>np?'#dbeafe':nn<np?'#fee2e2':'#f1f5f9';
    const pw=tw(st,13,true)+20; ctx.fillStyle=bg; rr(x+w-pw-10,y+35,pw,25,12.5); ctx.fill(); tx(st,x+w-10-pw/2,y+53,13,col,'center',true); }
  function drawHead(L){ ctx.fillStyle='#fde3cc'; circ(HX,HY,HR); ctx.fill(); ctx.strokeStyle='#d6a57c'; ctx.lineWidth=2; ctx.stroke();
    const a1=Math.PI*1.07, a2=Math.PI*1.93; ctx.fillStyle='#4a3020'; ctx.beginPath(); ctx.arc(HX,HY,HR+3,a1,a2); ctx.quadraticCurveTo(HX,HY-HR*0.42,HX+(HR+3)*Math.cos(a1),HY+(HR+3)*Math.sin(a1)); ctx.closePath(); ctx.fill();
    const ey=HY-44-3*L; ctx.fillStyle='#fff'; ctx.beginPath(); ctx.ellipse(HX-40,ey,9,10+3*L,0,0,PI2); ctx.ellipse(HX+40,ey,9,10+3*L,0,0,PI2); ctx.fill(); ctx.fillStyle='#1f2937'; circ(HX-40,ey-3*L,5); ctx.fill(); circ(HX+40,ey-3*L,5); ctx.fill();
    ctx.strokeStyle='#4a3020'; ctx.lineWidth=2.5; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(HX-52,ey-17-5*L); ctx.lineTo(HX-28,ey-19-7*L); ctx.moveTo(HX+28,ey-19-7*L); ctx.lineTo(HX+52,ey-17-5*L); ctx.stroke(); ctx.lineCap='butt';
    ctx.fillStyle='rgba(248,113,113,.28)'; circ(HX-66,HY-22,11); ctx.fill(); circ(HX+66,HY-22,11); ctx.fill();
    if(L>0.35){ ctx.fillStyle='#7c2d12'; ctx.beginPath(); ctx.ellipse(HX,HY-14,7+3*L,8+4*L,0,0,PI2); ctx.fill(); } else { ctx.strokeStyle='#9a3412'; ctx.lineWidth=2.5; ctx.beginPath(); ctx.arc(HX,HY-28,20,Math.PI*0.2,Math.PI*0.8); ctx.stroke(); } }
  function drawRub(){ ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H); const st=R.kind==='straw', don=DON[R.kind];
    board(12,st?'ストロー':'下じき',st?'ポリプロピレン':'塩化ビニル',NP,NP+R.moved); board(326,st?'ティッシュペーパー':'かみの毛','',NP,NP-R.sent);
    const left=function(i){ return don.indexOf(i)>=0&&don.indexOf(i)<R.sent; };
    if(st){ strawBody(SX0,SY-STH/2,SX1-SX0,STH); tag('ストロー（大きくした図）',SX0+6,SY+STH/2+24,12,'#0369a1',null,'left');
      for(let i=0;i<NP;i++){ const p=recvPos(i,0), q=recvPos(i,1); chg(p[0],p[1],1,8); chg(q[0],q[1],-1,8); }
      for(let j=0;j<R.moved;j++){ const p=recvPos(j,2); ring(p[0],p[1],11,'rgba(250,204,21,'+(0.6+0.3*Math.sin(T*5+j))+')',3); chg(p[0],p[1],-1,8); }
      const sq=R.contact?1+0.04*Math.sin(T*30):1; tissue(R.mx,R.my,88*sq,58/sq,T*1.6+R.mx*0.04,R.contact?0.66:0.9); tx('ティッシュペーパー',R.mx,R.my-64,12,'#475569','center',true);
      for(let i=0;i<NP;i++){ const p=donPos(i,0); chg(p[0],p[1],1,8); if(!left(i)){ const q=donPos(i,1); chg(q[0],q[1],-1,8); } }
      chg(40,404,1,8); tx('＋の電気（動かない）',54,409,12.5,'#b91c1c','left',true); chg(240,404,-1,8); tx('−の電気をもつ電子（こすると移る）',254,409,12.5,'#1d4ed8','left',true);
      tx('※ 電子の大きさと数は、見やすいように実際と大きく変えています。',W/2,436,11,'#64748b','center',false); tx('＋と−の数の合計は、こする前と後で変わりません。',W/2,453,11,'#64748b','center',false);
    } else {
      drawHead(R.lift); ctx.lineCap='round';
      for(let i=0;i<NH;i++){ const s=sgeo(i), mx_=(s[0]+s[2])/2, my_=(s[1]+s[3])/2, sag=(1-R.lift)*9; ctx.strokeStyle=i%3?'#4a3020':'#6b4a33'; ctx.lineWidth=2.6; ctx.beginPath(); ctx.moveTo(s[0],s[1]); ctx.quadraticCurveTo(mx_+(i<NH/2?-1:1)*sag*0.4,my_+sag,s[2],s[3]); ctx.stroke(); }
      ctx.lineCap='butt';
      for(let i=0;i<NP;i++){ const p=donPos(i,0); chg(p[0],p[1],1,7); if(!left(i)){ const q=donPos(i,1); chg(q[0],q[1],-1,7); } }
      ctx.fillStyle='rgba(167,243,208,.82)'; ctx.strokeStyle='#059669'; ctx.lineWidth=1.6; rr(R.mx-140,R.my-17,280,34,5); ctx.fill(); ctx.stroke(); ctx.fillStyle='rgba(255,255,255,.5)'; ctx.fillRect(R.mx-134,R.my-14,268,3);
      tx('下じき',R.mx+146,R.my+5,12,'#047857','left',true);
      for(let i=0;i<NP;i++){ const p=recvPos(i,0), q=recvPos(i,1); chg(p[0],p[1],1,7); chg(q[0],q[1],-1,7); }
      for(let j=0;j<R.moved;j++){ const p=recvPos(j,2); ring(p[0],p[1],10,'rgba(250,204,21,'+(0.6+0.3*Math.sin(T*5+j))+')',3); chg(p[0],p[1],-1,7); }
      if(R.lift>0.25){ const yy=(R.my+17+HTOP)/2; arrow(40,yy+16,40,yy-16,'#f97316',4,6); arrow(60,yy-16,60,yy+16,'#f97316',4,6); tx('引き合う',72,yy+5,12.5,'#c2410c','left',true); }
    }
    R.hops.forEach(function(h){ const p=recvPos(h.j,2), u=h.t, x=h.x0+(p[0]-h.x0)*u, y=h.y0+(p[1]-h.y0)*u-Math.sin(Math.PI*u)*30;
      for(let k=1;k<=4;k++){ const v=Math.max(0,u-k*0.05), xx=h.x0+(p[0]-h.x0)*v, yy=h.y0+(p[1]-h.y0)*v-Math.sin(Math.PI*v)*30; ctx.fillStyle='rgba(37,99,235,'+(0.28-k*0.055)+')'; circ(xx,yy,7-k); ctx.fill(); }
      ring(x,y,11,'rgba(250,204,21,.9)',2.5); chg(x,y,-1,8); });
    R.fx.forEach(function(f){ if(f.ring){ ctx.globalAlpha=1-f.t/0.5; ring(f.x,f.y,10+f.t*40,'#facc15',2.5); ctx.globalAlpha=1; } else { ctx.strokeStyle='rgba(245,158,11,'+(1-f.t/0.28)+')'; ctx.lineWidth=2; ctx.beginPath(); for(let k=0;k<3;k++){ const a=f.a+k*2.1, r1=3+f.t*20, r2=8+f.t*40; ctx.moveTo(f.x+Math.cos(a)*r1,f.y+Math.sin(a)*r1); ctx.lineTo(f.x+Math.cos(a)*r2,f.y+Math.sin(a)*r2); } ctx.stroke(); } });
    let l1, l2;
    if(R.sent===0){ l1=st?'ティッシュペーパーをストローに重ねて、左右にこすろう':'下じきをかみの毛にあてて、左右にこすろう'; l2='図の中を指でドラッグします（「自動でこする」でも動きます）'; }
    else if(R.moved<MAXE){ l1='こすると、−の電気をもつ電子が'+(st?'ティッシュペーパーからストローへ':'かみの毛から下じきへ')+'移る'; l2='＋の電気は動かない。動くのは −の電気をもつ電子だけ'; }
    else if(st){ l1='ストローは −の電気を、ティッシュペーパーは＋の電気をおびた（帯電）'; l2='電子が6個移った。「② 力を見る」で、帯電した物どうしにはたらく力を確かめよう'; }
    else { l1=R.lift>0.3?'かみの毛（＋）は下じき（−）に引かれ、毛どうし（＋と＋）はしりぞけ合って広がる':'下じきは −、かみの毛は＋に帯電した。下じきを持ち上げてみよう'; l2='下じきを遠ざけると、かみの毛を引く力は小さくなる'; }
    info(80,l1,l2,false);
    if(R.sent===0&&!R.auto&&!drag){ const cx=st?R.mx+150:R.mx, cy=st?SY-STH/2-16:R.my+44, o=Math.sin(T*3)*22; if(st) arrow(R.mx,R.my+64,R.mx,SY-STH/2-5,'#0e7490',3.5,6); arrow(cx+o-4,cy,cx+o+26,cy,'#0e7490',3.5,6); arrow(cx+o+4,cy,cx+o-26,cy,'#0e7490',3.5,6); }
  }

  // ================= ② 力を見る =================
  const FC={x:320,y:268,L:128};
  const F={phi:-0.5,om:0,hx:560,hy:420,held:'straw',lv:2,f:0,r:999,near:1,auto:false,psi:0,trail:[],tt:0};
  function forceReset(){ F.phi=-0.5; F.om=0; F.hx=560; F.hy=420; F.auto=false; F.trail=[]; F.f=0; F.r=999; }
  function fEnd(sg){ return [FC.x+sg*FC.L*Math.cos(F.phi), FC.y+sg*FC.L*Math.sin(F.phi)]; }
  function forceStep(dt){
    if(F.auto){ F.psi+=dt*0.6; const gx=FC.x+160*Math.cos(F.psi), gy=FC.y+160*Math.sin(F.psi); F.hx+=(gx-F.hx)*Math.min(1,dt*5); F.hy+=(gy-F.hy)*Math.min(1,dt*5); }
    const s=F.held==='straw'?1:-1; let tau=0, best=1e9, bf=0, bi=1;
    for(let k=0;k<2;k++){ const sg=k?-1:1, e=fEnd(sg), dx=e[0]-F.hx, dy=e[1]-F.hy, r=Math.hypot(dx,dy)||1, rc=Math.max(r,30), f=9000*(F.lv/2)*(F.lv/2)/(rc*rc);
      let tq=((e[0]-FC.x)*dy-(e[1]-FC.y)*dx)/r*s*f; if(s<0&&r<42) tq*=Math.max(0,(r-34)/8); tau+=tq; if(r<best){ best=r; bf=f; bi=sg; } }
    F.om+=(tau*0.014-F.om*1.3)*dt; if(s<0&&best<40) F.om*=Math.exp(-14*dt); F.om=clamp(F.om,-6,6); F.phi+=F.om*dt;
    F.r=best; F.f=bf; F.near=bi; F.tt+=dt; if(F.tt>0.045){ F.tt=0; F.trail.push(F.phi); if(F.trail.length>6) F.trail.shift(); } }
  function chgUp(x,y,sg,r,rot){ ctx.save(); ctx.translate(x,y); ctx.rotate(-rot); chg(0,0,sg,r); ctx.restore(); } // 回した図の中でも記号をまっすぐにかく
  function rowCharges(x0,dx,n,nNeg,r,yo,rot){ for(let i=0;i<n;i++){ chgUp(x0+i*dx,-yo,1,r,rot); } for(let i=0;i<Math.min(n,nNeg);i++){ chgUp(x0+i*dx,yo,-1,r,rot); }
    for(let k=0;k<nNeg-n;k++){ const top=k<n-1, x=x0+((top?k:k-(n-1))+0.5)*dx; ring(x,top?-yo:yo,r+2,'rgba(250,204,21,.85)',2); chgUp(x,top?-yo:yo,-1,r,rot); } }
  function drawForce(){ ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H); const s=F.held==='straw'?1:-1;
    tx('上から見た図',16,84,11.5,'#64748b','left',true);
    ctx.setLineDash([5,6]); ring(FC.x,FC.y,FC.L,'#cbd5e1',1.5); ctx.setLineDash([]);
    ctx.fillStyle='#e2e8f0'; circ(FC.x,FC.y,34); ctx.fill(); ring(FC.x,FC.y,34,'#94a3b8',1.5); tx('回転台',FC.x,FC.y+52,11.5,'#64748b','center',true);
    F.trail.forEach(function(p,i){ ctx.save(); ctx.translate(FC.x,FC.y); ctx.rotate(p); ctx.fillStyle='rgba(125,211,252,'+(0.05+i*0.02)+')'; rr(-140,-14,280,28,10); ctx.fill(); ctx.restore(); });
    ctx.save(); ctx.translate(FC.x,FC.y); ctx.rotate(F.phi); strawBody(-140,-14,280,28); rowCharges(-120,48,6,6+2*F.lv,5.6,6.5,F.phi); ctx.restore();
    ctx.fillStyle='#475569'; circ(FC.x,FC.y,5); ctx.fill();
    const ang=Math.atan2(F.hy-FC.y,F.hx-FC.x); ctx.save(); ctx.translate(F.hx,F.hy); ctx.rotate(ang);
    if(s>0){ fist(112,0,58,50); strawBody(0,-14,150,28); rowCharges(18,34,4,4+2*F.lv,5.6,6.5,ang); }
    else { fist(96,0,58,50); ctx.save(); ctx.translate(46,0); tissue(0,0,50,38,T*1.4,0.92); for(let i=0;i<6;i++){ const x=-26+(i%3)*26, y=i<3?-12:13; chgUp(x,y,1,5.6,ang); if(i<6-2*F.lv) chgUp(x+9,y+7,-1,5.6,ang); } ctx.restore(); }
    ctx.restore();
    const e=fEnd(F.near), dx=e[0]-F.hx, dy=e[1]-F.hy, r=Math.hypot(dx,dy)||1, ux=dx/r, uy=dy/r, len0=clamp(30*Math.sqrt(F.f),0,78), len=s<0?Math.min(len0,Math.max(14,r-12)):len0;
    if(r>46){ ctx.setLineDash([3,5]); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(e[0],e[1]); ctx.lineTo(F.hx,F.hy); ctx.stroke(); ctx.setLineDash([]); }
    if(len>4){ const nx=s<0?-uy*9:0, ny=s<0?ux*9:0, lw=3.5+Math.min(3,F.f*0.35); arrow(e[0]+nx,e[1]+ny,e[0]+nx+s*ux*len,e[1]+ny+s*uy*len,'#f97316',lw,7); arrow(F.hx-nx,F.hy-ny,F.hx-nx-s*ux*len,F.hy-ny-s*uy*len,'#f97316',lw,7);
      ctx.fillStyle='#c2410c'; circ(e[0]+nx,e[1]+ny,4); ctx.fill(); circ(F.hx-nx,F.hy-ny,4); ctx.fill(); }
    if(r<260){ const mx_=(e[0]+F.hx)/2, my_=(e[1]+F.hy)/2; tag('約 '+(Math.max(r,30)/15).toFixed(1)+' cm',mx_-uy*-26,my_+ux*-26+4,12,'#334155',null,'center'); }
    const l1=s>0?'−と−：同じ種類の電気どうし → しりぞけ合う':'−と＋：ちがう種類の電気どうし → 引き合う';
    const l2=len0<=4?'こすった'+(s>0?'ストロー':'ティッシュペーパー')+'を、指でドラッグして回転台のストローのはしに近づけよう':'力の大きさ：10 cmのときの約'+(F.f/0.4).toFixed(1)+'倍（電気の力は、はなれていてもはたらき、近いほど大きい）';
    info(8,l1,l2,false); }

  // ================= ③ 放電 =================
  const PXE=300, PY=252;
  const S={q:0,obj:'finger',ox:500,oy:PY,bT:-1,bolt:null,bGen:-1,lastQ:0,lastObj:'finger',count:0,glow:0,glowD:0.5,flow:[],rubT:-1,auto:false,ret:false,lt:1.2,lb:null,lbT:-1,cool:0,ex:0,ey:0,since:99};
  const OBJ={finger:'指',metal:'金属の玉',neon:'ネオン管',keikou:'蛍光灯'};
  function sparkReset(){ S.q=0; S.ox=500; S.oy=PY; S.bT=-1; S.lastQ=0; S.count=0; S.glow=0; S.flow=[]; S.rubT=-1; S.auto=false; S.ret=false; S.cool=0; S.since=99; }
  function sparkGap(){ return Math.hypot(S.ox-PXE,Math.max(0,Math.abs(S.oy-PY)-14)); }
  function sparkTh(q){ return 10+11*q; }
  function discharge(){ S.lastQ=S.q; S.lastObj=S.obj; S.q=0; S.count++; S.cool=0.9; S.since=0; S.ex=S.ox; S.ey=S.oy;
    if(S.obj==='finger'||S.obj==='metal'){ S.bT=0; S.bGen=-1; } else { S.glow=1; S.glowD=0.45+0.13*S.lastQ; }
    for(let i=0;i<S.lastQ*2;i++) S.flow.push({t:-i*0.06,d:0.7}); upd(); }
  function sparkStep(dt){ S.since+=dt;
    if(S.rubT>=0){ S.rubT+=dt; if(Math.random()<dt*30) R.fx.push({x:60+rnd(0,220),y:PY-19+rnd(-4,6),t:0,a:rnd(0,PI2)}); if(S.rubT>=0.8){ S.rubT=-1; S.q=Math.min(5,S.q+1); upd(); } }
    R.fx.forEach(function(f){ f.t+=dt; }); R.fx=R.fx.filter(function(f){ return f.t<0.28; });
    if(S.auto){ if(S.q>0&&!S.ret){ S.ox-=150*dt; S.oy+=(PY-S.oy)*Math.min(1,dt*6); } else { S.ret=true; if(S.cool<=0.3){ S.ox+=(500-S.ox)*Math.min(1,dt*3); } if(S.ox>494){ S.auto=false; S.ret=false; syncUI(); } } }
    S.ox=clamp(S.ox,PXE+4,600); S.oy=clamp(S.oy,150,360);
    S.cool=Math.max(0,S.cool-dt);
    if(S.q>0&&S.cool<=0&&S.rubT<0&&sparkGap()<sparkTh(S.q)) discharge();
    if(S.bT>=0){ S.bT+=dt; if(S.bT>0.36) S.bT=-1; }
    S.glow=Math.max(0,S.glow-dt/S.glowD);
    S.flow.forEach(function(f){ f.t+=dt/f.d; }); S.flow=S.flow.filter(function(f){ return f.t<1; });
    S.lt-=dt; if(S.lt<=0){ S.lt=rnd(3.4,4.8); S.lbT=0; S.lb=mkBolt(540+rnd(-30,30),70,540+rnd(-50,50),128,0.2,2); } if(S.lbT>=0){ S.lbT+=dt; if(S.lbT>0.45) S.lbT=-1; } }
  function drawObj(x,y){ const o=S.obj;
    if(o==='finger'){ fist(x+80,y+12,96,78); ctx.fillStyle='#f5c9a6'; ctx.strokeStyle='#b97a4e'; ctx.lineWidth=1.5; rr(x,y-11,100,22,11); ctx.fill(); ctx.stroke(); ctx.fillStyle='#fdeee2'; rr(x+3,y-7,15,11,4); ctx.fill(); tx('指',x+128,y-38,13,'#e2e8f0','center',true); }
    else if(o==='metal'){ fist(x+92,y,70,60); ctx.fillStyle='#94a3b8'; ctx.fillRect(x+36,y-4,70,8); const g=ctx.createRadialGradient(x+14,y-7,2,x+20,y,21); g.addColorStop(0,'#fff'); g.addColorStop(.5,'#cbd5e1'); g.addColorStop(1,'#64748b'); ctx.fillStyle=g; circ(x+20,y,20); ctx.fill(); tx('金属の玉',x+20,y-30,13,'#e2e8f0','center',true); }
    else if(o==='neon'){ fist(x+116,y,64,56); ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x+18,y); ctx.moveTo(x+102,y); ctx.lineTo(x+124,y); ctx.stroke();
      const g=S.glow; if(g>0.01){ const gr=ctx.createRadialGradient(x+40,y,2,x+40,y,40); gr.addColorStop(0,'rgba(255,170,80,'+g+')'); gr.addColorStop(.5,'rgba(255,90,30,'+0.7*g+')'); gr.addColorStop(1,'rgba(255,60,20,0)'); ctx.fillStyle=gr; ctx.beginPath(); ctx.ellipse(x+40,y,42,26,0,0,PI2); ctx.fill(); }
      ctx.fillStyle='rgba(226,232,240,.14)'; ctx.strokeStyle='rgba(226,232,240,.85)'; ctx.lineWidth=1.5; rr(x+18,y-13,84,26,13); ctx.fill(); ctx.stroke();
      ctx.lineCap='round'; ctx.strokeStyle=g>0.01?'rgba(255,'+Math.round(200-60*g)+',120,1)':'#cbd5e1'; ctx.lineWidth=4; ctx.beginPath(); ctx.moveTo(x+24,y); ctx.lineTo(x+54,y); ctx.stroke(); ctx.strokeStyle='#cbd5e1'; ctx.beginPath(); ctx.moveTo(x+66,y); ctx.lineTo(x+96,y); ctx.stroke(); ctx.lineCap='butt';
      tx('ネオン管',x+60,y-24,13,'#e2e8f0','center',true); if(g>0.05) tag('−極側が光る',x+40,y+42,12,'#fdba74','rgba(15,23,42,.85)','center'); }
    else { const g=S.glow*(0.7+0.3*Math.sin(T*70)); fist(x+150,y,70,58);
      ctx.save(); if(g>0.01){ ctx.shadowColor='rgba(255,255,230,'+g+')'; ctx.shadowBlur=28; } const gr=ctx.createLinearGradient(x+8,0,x+208,0); gr.addColorStop(0,'rgba(255,255,235,'+(0.16+0.84*g)+')'); gr.addColorStop(1,'rgba(255,255,235,'+(0.16+0.45*g)+')'); ctx.fillStyle=gr; rr(x+8,y-12,200,24,12); ctx.fill(); ctx.restore();
      ctx.strokeStyle='rgba(226,232,240,.85)'; ctx.lineWidth=1.5; rr(x+8,y-12,200,24,12); ctx.stroke(); ctx.fillStyle='#94a3b8'; rr(x,y-12,13,24,4); ctx.fill(); fist(x+150,y,70,58);
      tx('蛍光灯',x+70,y-22,13,'#e2e8f0','center',true); } }
  function drawInset(){ const x=452,y=8,w=180,h=142; ctx.save(); rr(x,y,w,h,10); ctx.clip(); const g=ctx.createLinearGradient(0,y,0,y+h); g.addColorStop(0,'#0f172a'); g.addColorStop(1,'#334155'); ctx.fillStyle=g; ctx.fillRect(x,y,w,h);
    const fl=S.lbT>=0?Math.max(0,1-S.lbT/0.45):0; if(fl>0){ ctx.fillStyle='rgba(219,234,254,'+0.4*fl+')'; ctx.fillRect(x,y,w,h); }
    ctx.fillStyle='#64748b'; [[490,48,24],[520,38,28],[556,40,30],[590,48,24],[540,56,30],[505,58,20],[575,58,22]].forEach(function(c){ circ(c[0],c[1],c[2]); ctx.fill(); });
    for(let i=0;i<4;i++) chg(500+i*27,30,1,5.5); const nneg=2+Math.min(3,Math.floor((1-clamp(S.lt/4.2,0,1))*4)); for(let i=0;i<5;i++) chg(488+i*26,66,-1,5.5,i<nneg||fl>0?1:0.25);
    ctx.fillStyle='#365314'; ctx.fillRect(x,y+h-22,w,22); for(let i=0;i<5;i++) chg(486+i*27,y+h-22,1,5.5);
    if(S.lbT>=0&&S.lb&&((S.lbT*20)|0)%2===0) drawBolt(S.lb,1.6,'#fff','#93c5fd');
    ctx.restore(); ctx.strokeStyle='#64748b'; ctx.lineWidth=1.2; rr(x,y,w,h,10); ctx.stroke(); tx('雷も放電',x+w/2,y+h-6,11.5,'#fef08a','center',true); }
  function drawSpark(){ const g0=ctx.createLinearGradient(0,0,0,H); g0.addColorStop(0,'#0b1020'); g0.addColorStop(1,'#172036'); ctx.fillStyle=g0; ctx.fillRect(0,0,W,H);
    tx('部屋を暗くして観察',16,26,12,'#94a3b8','left',true);
    tx('たまった電気',16,56,13,'#e2e8f0','left',true); for(let i=0;i<5;i++){ ctx.fillStyle=i<S.q?'#facc15':'rgba(148,163,184,.25)'; rr(16+i*34,66,28,14,4); ctx.fill(); } tx(S.q>0?'−の電気が多い（−に帯電）':'帯電していない',16,100,12,S.q>0?'#93c5fd':'#94a3b8','left',true);
    drawInset();
    // パイプ
    const g=ctx.createLinearGradient(0,PY-19,0,PY+19); g.addColorStop(0,'#e2e8f0'); g.addColorStop(1,'#94a3b8'); ctx.fillStyle=g; rr(-20,PY-19,PXE+20,38,17); ctx.fill(); ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; ctx.stroke();
    tx('塩化ビニルのパイプ',14,PY+42,12,'#cbd5e1','left',true); tx('（ティッシュペーパーでこすると −に帯電する）',14,PY+59,11,'#94a3b8','left',false);
    for(let i=0;i<6;i++){ chg(46+i*44,PY-9,1,6.5); chg(46+i*44,PY+9,-1,6.5); }
    const ne=S.q*2, fade=S.cool>0?S.cool/0.9:0, nshow=ne>0?ne:(fade>0?S.lastQ*2:0);
    for(let k=0;k<nshow;k++){ const up=k%2===0, x=68+Math.floor(k/2)*44+Math.sin(T*9+k)*1.2, y=(up?PY-9:PY+9)+Math.cos(T*11+k*2)*1.2, al=ne>0?1:fade; ctx.globalAlpha=al; ring(x,y,9,'rgba(250,204,21,.9)',2); ctx.globalAlpha=1; chg(x,y,-1,6.5,al); }
    if(S.rubT>=0){ const u=S.rubT/0.8, x=150+105*Math.sin(u*PI2*2); tissue(x,PY-6,56,42,T*2,0.9); }
    R.fx.forEach(function(f){ ctx.strokeStyle='rgba(250,204,21,'+(1-f.t/0.28)+')'; ctx.lineWidth=2; ctx.beginPath(); for(let k=0;k<3;k++){ const a=f.a+k*2.1; ctx.moveTo(f.x+Math.cos(a)*(3+f.t*20),f.y+Math.sin(a)*(3+f.t*20)); ctx.lineTo(f.x+Math.cos(a)*(8+f.t*40),f.y+Math.sin(a)*(8+f.t*40)); } ctx.stroke(); });
    if(S.q>0&&S.rubT<0){ ctx.setLineDash([4,6]); ctx.strokeStyle='rgba(250,204,21,.45)'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.arc(PXE,PY,sparkTh(S.q),-1.25,1.25); ctx.stroke(); ctx.setLineDash([]); tx('ここまで近づくと放電',PXE+8,PY-sparkTh(S.q)-10,11,'rgba(253,224,71,.85)','left',true); }
    drawObj(S.ox,S.oy);
    if(S.bT>=0){ const gen=(S.bT/0.05)|0; if(gen!==S.bGen){ S.bGen=gen; S.bolt=mkBolt(PXE,PY+rnd(-6,6),S.ex,S.ey,0.22,Math.max(0,S.lastQ-1)); }
      const a=1-S.bT/0.36; ctx.globalAlpha=Math.min(1,a*1.6); drawBolt(S.bolt,1.2+S.lastQ*0.7,'#fff','#93c5fd'); ctx.globalAlpha=1;
      const gr=ctx.createRadialGradient(S.ex,S.ey,1,S.ex,S.ey,18+S.lastQ*14); gr.addColorStop(0,'rgba(255,255,255,'+0.9*a+')'); gr.addColorStop(1,'rgba(147,197,253,0)'); ctx.fillStyle=gr; circ(S.ex,S.ey,18+S.lastQ*14); ctx.fill();
      ctx.fillStyle='rgba(219,234,254,'+0.05*S.lastQ*a+')'; ctx.fillRect(0,0,W,H);
      tx(S.lastQ>=4?'バチッ！':S.lastQ>=2?'パチッ':'パチ',(PXE+S.ex)/2,PY-34-S.lastQ*7,15+S.lastQ*4,'rgba(253,224,71,'+Math.min(1,a*1.5)+')','center',true); }
    S.flow.forEach(function(f){ if(f.t<0) return; let x, y; if(f.t<0.3){ const u=f.t/0.3; x=PXE+(S.ex-PXE)*u; y=PY+(S.ey-PY)*u+Math.sin(u*9+f.d)*3; } else { const u=(f.t-0.3)/0.7; x=S.ex+u*230; y=S.ey; } ctx.fillStyle='rgba(96,165,250,.35)'; circ(x,y,8); ctx.fill(); chg(x,y,-1,5); });
    let l1, l2; const nm=OBJ[S.obj];
    if(S.since<3.5){ const big=S.lastQ>=4?'大きな':S.lastQ>=2?'':'小さな';
      if(S.lastObj==='neon'){ l1='ネオン管が一瞬光った ＝ 静電気でも電流が流れる'; l2='−に帯電したパイプから電子が流れこむ側（−極側）の電極が光る'; }
      else if(S.lastObj==='keikou'){ l1='蛍光灯が一瞬光った ＝ たまっていた電気が流れた'; l2='電気がなくなるとすぐ消える。たまった電気が多いほど、明るく長く光る'; }
      else { l1='放電：たまっていた電気が、空気中を一気に流れた（'+big+'火花）'; l2='電子がパイプから'+OBJ[S.lastObj]+'へ移った。たまった電気が多いほど、遠くからとび、火花も大きい'; } }
    else if(S.q===0){ l1='「こすってためる」をおして、パイプに −の電気をためよう'; l2='おすたびに、たまる電気がふえます（5だんかい）'; }
    else { l1=nm+'をパイプに近づけよう（指でドラッグ、または「近づける」）'; l2='電気がたくさんたまっているほど、はなれた所から放電する'; }
    info(H-62,l1,l2,true); }

  // ================= ④ 真空放電と電子線 =================
  const TY=205, XS=150, XE=548, XP1=215, XP2=345;
  const C4={type:'plate',volt:false,v:0,plate:0,pl:0,mag:0,mg:0,magY:500,magT:178,rays:[]};
  for(let i=0;i<84;i++){ const a=Math.random()*PI2, r=Math.sqrt(Math.random())*88; C4.rays.push([Math.cos(a)*r,Math.sin(a)*r,Math.random()]); }
  function magX(){ return C4.type==='plate'?[385,485]:[350,446]; }
  function tubeReset(){ C4.volt=false; C4.plate=0; C4.mag=0; C4.magT=178; $('plateSel').value='0'; $('magSel').value='0'; }
  function tubeStep(dt){ C4.v=clamp(C4.v+(C4.volt?dt/0.5:-dt/0.3),0,1); C4.pl+=(C4.plate-C4.pl)*Math.min(1,dt*5);
    C4.magY+=((C4.mag?C4.magT:500)-C4.magY)*Math.min(1,dt*5);
    const close=clamp((318-C4.magY)/(318-190),0,1); C4.mg+=(C4.mag*close-C4.mg)*Math.min(1,dt*8); }
  function beamPath(){ const pts=[], mxr=magX(); let y=TY, vy=0;
    for(let x=XS;x<=XE;x+=4){ pts.push([x,y]); let a=0; if(x>=XP1&&x<XP2) a-=C4.pl*0.0017; if(x>=mxr[0]&&x<mxr[1]) a+=C4.mg*0.0046; vy+=a*4; y+=vy*4; if(Math.abs(y-TY)>62){ pts.push([x+4,clamp(y,TY-62,TY+62)]); break; } } return pts; }
  function inCross(a,b){ return (Math.abs(a)<11&&Math.abs(b)<36)||(Math.abs(a)<36&&Math.abs(b)<11); }
  function plusPath(hl,hw){ ctx.beginPath(); ctx.moveTo(-hw,-hl); ctx.lineTo(hw,-hl); ctx.lineTo(hw,-hw); ctx.lineTo(hl,-hw); ctx.lineTo(hl,hw); ctx.lineTo(hw,hw); ctx.lineTo(hw,hl); ctx.lineTo(-hw,hl); ctx.lineTo(-hw,hw); ctx.lineTo(-hl,hw); ctx.lineTo(-hl,-hw); ctx.lineTo(-hw,-hw); ctx.closePath(); }
  function magnet(front){ if(C4.magY>470) return; const m=magX(), x=m[0], w=m[1]-m[0], y=C4.magY, n=C4.mag>=0; // 手前がN極（mag=1）
    if(!front){ ctx.fillStyle=n?'#1d4ed8':'#b91c1c'; rr(x+18,y-14,w,190,8); ctx.fill(); tx(n?'S':'N',x+w+6,y+6,15,'#fff','center',true); ctx.fillStyle='#475569'; rr(x,y+150,w+18,40,8); ctx.fill(); }
    else { ctx.fillStyle=n?'rgba(220,38,38,.5)':'rgba(37,99,235,.5)'; ctx.strokeStyle=n?'#fca5a5':'#93c5fd'; ctx.lineWidth=1.5; rr(x,y,w,176,8); ctx.fill(); ctx.stroke();
      tx(n?'N':'S',x+w/2,y+126,34,'#fff','center',true); tx('（手前）',x+w/2,y+144,11,'#fff','center',true);
      tag('U字磁石',x+w/2,y+170,11.5,'#e2e8f0','rgba(15,23,42,.85)','center'); } }
  function coil(xr,yr){ // 誘導コイルと導線
    ctx.strokeStyle='#94a3b8'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(92,TY); ctx.lineTo(36,TY); ctx.lineTo(36,357); ctx.lineTo(108,357); ctx.moveTo(288,357); ctx.lineTo(xr,357); ctx.lineTo(xr,yr); ctx.stroke();
    ctx.fillStyle='#1e293b'; ctx.strokeStyle='#64748b'; ctx.lineWidth=1.5; rr(108,341,180,32,6); ctx.fill(); ctx.stroke(); tx('誘導コイル（高い電圧）',204,362,12,'#e2e8f0','center',true);
    ctx.fillStyle=C4.volt&&((T*8)|0)%2===0?'#facc15':'#475569'; circ(120,357,4); ctx.fill(); }
  function tubeMsg(){ let l1, l2; const dev=Math.abs(C4.pl)>0.1||Math.abs(C4.mg)>0.1;
    if(!C4.volt){ l1='「電圧を入れる」をおすと、−極から電子線（陰極線）が出ます'; l2='クルックス管：中の空気をぬいたガラス管。高い電圧をかけると真空放電が起こる'; }
    else if(C4.type==='cross'){ l1=Math.abs(C4.mg)>0.1?'磁石を近づけると、十字形のかげが動く（電子線が曲がる）':'十字形のかげができる → 電子線は −極から出て、まっすぐ進む'; l2='電子線が当たったガラスのかべは、黄緑色に光る（蛍光）'; }
    else if(Math.abs(C4.pl)>0.1&&Math.abs(C4.mg)<=0.1){ l1='電子線は、＋極にした電極板のほうへ曲がる → 電子は −の電気をもつ'; l2='ちがう種類の電気は引き合う（−の電気をもつ電子が、＋の電極板に引かれる）'; }
    else if(Math.abs(C4.mg)>0.1){ l1='磁石を近づけると、電子線が曲がる（磁石の向きを逆にすると逆に曲がる）'; l2='電子の流れは、電流と同じように磁界から力を受ける。磁石をドラッグして近づけ方を変えられます'; }
    else { l1='電子線（陰極線）は −極から出て、＋極のほうへまっすぐ進む'; l2='電子線の正体は、−の電気をもつ小さな粒（電子）の流れ'; }
    info(H-62,l1,l2,true); }
  function drawTube(){ const g0=ctx.createLinearGradient(0,0,0,H); g0.addColorStop(0,'#0b1020'); g0.addColorStop(1,'#151d33'); ctx.fillStyle=g0; ctx.fillRect(0,0,W,H);
    const fl=0.8+0.2*Math.sin(T*47)*Math.sin(T*13.3), al=C4.v*fl;
    tx(C4.type==='plate'?'クルックス管（蛍光板入り）':'クルックス管（十字板入り）',16,28,13,'#e2e8f0','left',true);
    magnet(false);
    if(C4.type==='plate'){
      coil(604,TY);
      ctx.fillStyle='rgba(148,163,184,.10)'; rr(60,TY-88,520,176,84); ctx.fill();
      ctx.fillStyle='rgba(34,197,94,.10)'; ctx.strokeStyle='rgba(134,239,172,.4)'; ctx.lineWidth=1; ctx.fillRect(158,TY-66,390,132); ctx.strokeRect(158,TY-66,390,132);
      ctx.strokeStyle='rgba(134,239,172,.16)'; ctx.beginPath(); for(let x=198;x<548;x+=40){ ctx.moveTo(x,TY-66); ctx.lineTo(x,TY+66); } ctx.moveTo(158,TY); ctx.lineTo(548,TY); ctx.stroke();
      tx('蛍光板',540,TY-72,11.5,'#86efac','right',true);
      // 電極
      ctx.strokeStyle='#94a3b8'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(562,TY); ctx.lineTo(604,TY); ctx.stroke();
      ctx.fillStyle='#cbd5e1'; ctx.fillRect(90,TY-26,7,52); ctx.fillRect(556,TY-26,7,52); ctx.fillStyle='#94a3b8'; ctx.fillRect(144,TY-56,5,50); ctx.fillRect(144,TY+6,5,50);
      tag('−極',36,TY-16,13,'#93c5fd','rgba(15,23,42,.9)','center'); tag('＋極',604,TY-16,13,'#fca5a5','rgba(15,23,42,.9)','center'); tx('スリット',147,TY+78,10.5,'#94a3b8','center',true);
      // 電極板
      const up=C4.plate>0?'＋':C4.plate<0?'−':'', dn=C4.plate>0?'−':C4.plate<0?'＋':'';
      ctx.strokeStyle='#94a3b8'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(280,TY-54); ctx.lineTo(280,TY-108); ctx.moveTo(280,TY+54); ctx.lineTo(280,TY+108); ctx.stroke();
      ctx.fillStyle=C4.plate>0?'#f87171':C4.plate<0?'#60a5fa':'#94a3b8'; ctx.fillRect(XP1,TY-58,XP2-XP1,5); ctx.fillStyle=C4.plate<0?'#f87171':C4.plate>0?'#60a5fa':'#94a3b8'; ctx.fillRect(XP1,TY+53,XP2-XP1,5);
      if(up){ chg(280,TY-112,up==='＋'?1:-1,10); chg(280,TY+112,dn==='＋'?1:-1,10); tx('電極板（'+up+'極）',296,TY-108,11.5,up==='＋'?'#fca5a5':'#93c5fd','left',true); tx('電極板（'+dn+'極）',296,TY+117,11.5,dn==='＋'?'#fca5a5':'#93c5fd','left',true); }
      else { circ(280,TY-112,5); ctx.fillStyle='#94a3b8'; ctx.fill(); circ(280,TY+112,5); ctx.fill(); tx('電極板（電圧なし）',292,TY-108,11,'#94a3b8','left',true); }
      // 電子線
      if(C4.v>0.01){ const pts=beamPath(), nvis=Math.max(2,Math.floor(pts.length*Math.min(1,C4.volt?C4.v*1.15:1))), jit=function(p,i){ return p[1]+0.9*Math.sin(T*38+i*0.6)*(i/pts.length); };
        ctx.save(); ctx.globalAlpha=al; ctx.lineCap='round'; ctx.lineJoin='round'; ctx.beginPath(); for(let i=0;i<nvis;i++){ if(i) ctx.lineTo(pts[i][0],jit(pts[i],i)); else ctx.moveTo(pts[i][0],pts[i][1]); }
        ctx.shadowColor='#86efac'; ctx.shadowBlur=18; ctx.strokeStyle='rgba(134,239,172,.6)'; ctx.lineWidth=8; ctx.stroke(); ctx.shadowBlur=4; ctx.strokeStyle='#f0fff4'; ctx.lineWidth=2.2; ctx.stroke(); ctx.restore();
        const lp=pts[nvis-1]; if(nvis===pts.length){ const gr=ctx.createRadialGradient(lp[0],lp[1],1,lp[0],lp[1],26); gr.addColorStop(0,'rgba(220,255,160,'+0.95*al+')'); gr.addColorStop(1,'rgba(160,255,90,0)'); ctx.fillStyle=gr; circ(lp[0],lp[1],26); ctx.fill(); }
        for(let k=0;k<8;k++){ const u=(T*2.4+k/8)%1, yy=TY-21+k*6; if(Math.abs(yy-TY)<5) continue; const x=97+u*46; ctx.fillStyle='rgba(147,197,253,'+0.8*al+')'; circ(x,yy,2.4); ctx.fill(); }
        const nd=16; for(let k=0;k<nd;k++){ const u=(T*0.85+k/nd)%1, fi=u*(pts.length-1), i=Math.floor(fi); if(i>=nvis-1) continue; const p=pts[i], q=pts[i+1], f=fi-i, x=p[0]+(q[0]-p[0])*f, y=p[1]+(q[1]-p[1])*f+Math.sin(T*25+k*2.3)*1.6; ctx.fillStyle='rgba(96,165,250,'+0.45*C4.v+')'; circ(x,y,6.5); ctx.fill(); chg(x,y,-1,4.2,C4.v); }
        const p9=pts[Math.min(pts.length-1,9)]; tag('電子線（陰極線）',170,p9[1]-16,12,'#bbf7d0','rgba(15,23,42,.8)','left'); arrow(176,p9[1]+18,236,p9[1]+18,'#93c5fd',2.5,5); tx('電子の進む向き',242,p9[1]+22,10.5,'#93c5fd','left',true); }
      ctx.strokeStyle='rgba(191,219,254,.75)'; ctx.lineWidth=2.5; rr(60,TY-88,520,176,84); ctx.stroke(); ctx.strokeStyle='rgba(255,255,255,.25)'; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(130,TY-80); ctx.lineTo(500,TY-80); ctx.stroke();
    } else {
      coil(330,TY+122);
      const glass=function(){ ctx.beginPath(); ctx.moveTo(64,TY-30); ctx.lineTo(170,TY-30); ctx.bezierCurveTo(232,TY-30,250,TY-104,320,TY-104); ctx.lineTo(470,TY-104); ctx.bezierCurveTo(545,TY-104,545,TY+104,470,TY+104); ctx.lineTo(320,TY+104); ctx.bezierCurveTo(250,TY+104,232,TY+30,170,TY+30); ctx.lineTo(64,TY+30); ctx.closePath(); };
      glass(); ctx.fillStyle='rgba(148,163,184,.10)'; ctx.fill();
      const FX=492, sh=26*C4.mg;
      // 蛍光面（ガラスのかべ）
      ctx.save(); ctx.beginPath(); ctx.ellipse(FX,TY,40,96,0,0,PI2); ctx.clip(); if(al>0.01){ const gr=ctx.createRadialGradient(FX,TY,4,FX,TY,100); ctx.fillStyle='rgba(132,204,22,'+0.85*al+')'; ctx.fillRect(FX-44,TY-100,88,200); gr.addColorStop(0,'rgba(236,252,150,'+0.95*al+')'); gr.addColorStop(1,'rgba(163,230,53,'+0.3*al+')'); ctx.fillStyle=gr; ctx.fillRect(FX-44,TY-100,88,200);
        ctx.save(); ctx.translate(FX,TY+sh); ctx.scale(0.42,1); ctx.shadowColor='rgba(6,18,10,.9)'; ctx.shadowBlur=8; ctx.fillStyle='rgba(8,22,12,'+0.92*C4.v+')'; plusPath(61,18.6); ctx.fill(); ctx.restore();
        for(let k=0;k<7;k++){ const a=Math.random()*PI2, r=Math.sqrt(Math.random())*90, aa=Math.cos(a)*r, bb=Math.sin(a)*r; if(inCross(aa*0.591,(bb-sh)*0.591)) continue; ctx.fillStyle='rgba(255,255,255,'+0.8*al+')'; circ(FX+aa*0.42,TY+bb,1.6); ctx.fill(); } }
      ctx.restore(); ctx.strokeStyle='rgba(190,242,100,'+(0.25+0.5*C4.v)+')'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.ellipse(FX,TY,40,96,0,0,PI2); ctx.stroke();
      // 電子
      if(C4.v>0.01){ ctx.fillStyle='rgba(134,239,172,'+0.06*al+')'; ctx.beginPath(); ctx.moveTo(96,TY); ctx.lineTo(FX,TY-96); ctx.lineTo(FX,TY+96); ctx.closePath(); ctx.fill();
        C4.rays.forEach(function(ry){ const p=(T*0.75+ry[2])%1, blocked=inCross(ry[0]*0.591,ry[1]*0.591); if(blocked&&p>0.591) return; if(C4.volt&&C4.v<1&&p>C4.v) return; const x=96+(FX+ry[0]*0.42-96)*p, y=TY+ry[1]*p+sh*p*p; ctx.fillStyle='rgba(147,197,253,'+0.3*C4.v+')'; circ(x,y,5); ctx.fill(); ctx.fillStyle='rgba(219,234,254,'+C4.v+')'; circ(x,y,2.3); ctx.fill(); if(blocked&&p>0.56){ ring(x,y,5,'rgba(255,255,255,'+0.7*C4.v+')',1.5); } }); }
      // 十字形の金属板
      ctx.strokeStyle='#94a3b8'; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(330,TY+36); ctx.lineTo(330,TY+122); ctx.stroke();
      ctx.save(); ctx.translate(330,TY); ctx.scale(0.42,1); plusPath(36,11); const gm=ctx.createLinearGradient(-36,-36,36,36); gm.addColorStop(0,'#e2e8f0'); gm.addColorStop(1,'#64748b'); ctx.fillStyle=gm; ctx.fill(); ctx.restore(); ctx.save(); ctx.translate(330,TY); ctx.scale(0.42,1); plusPath(36,11); ctx.restore(); ctx.strokeStyle='#f1f5f9'; ctx.lineWidth=1.2; ctx.stroke();
      ctx.fillStyle='#cbd5e1'; ctx.fillRect(90,TY-18,7,36);
      glass(); ctx.strokeStyle='rgba(191,219,254,.75)'; ctx.lineWidth=2.5; ctx.stroke();
      tag('−極',36,TY-16,13,'#93c5fd','rgba(15,23,42,.9)','center'); tag('＋極',298,TY+128,13,'#fca5a5','rgba(15,23,42,.9)','center');
      tag('十字形の金属板',330,TY-112,12,'#e2e8f0','rgba(15,23,42,.85)','center');
      if(C4.v>0.5){ ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.moveTo(FX+8,TY+sh-30); ctx.lineTo(556,TY-66); ctx.stroke(); tag('十字形のかげ',590,TY-70,12,'#e2e8f0','rgba(15,23,42,.85)','center'); tag('黄緑色に光るガラス',560,TY+124,11.5,'#d9f99d','rgba(15,23,42,.85)','center'); tag('電子線（陰極線）',196,TY-44,12,'#bbf7d0','rgba(15,23,42,.8)','center'); }
    }
    magnet(true); tubeMsg(); }

  // ================= ⑤ 電流の正体 =================
  const Wr={on:false,rev:false,d:0,es:[],off:0,bulb:0};
  for(let i=0;i<26;i++) Wr.es.push({x:rnd(80,560),y:rnd(224,296),vx:rnd(-40,40),vy:rnd(-40,40)});
  function wireStep(dt){ const tgt=Wr.on?(Wr.rev?-1:1):0; Wr.d+=(tgt-Wr.d)*Math.min(1,dt*3); Wr.off+=Wr.d*dt*80; Wr.bulb+=((Wr.on?1:0)-Wr.bulb)*Math.min(1,dt*6);
    Wr.es.forEach(function(e){ e.vx+=rnd(-320,320)*dt; e.vy+=rnd(-320,320)*dt; e.vx=clamp(e.vx,-60,60); e.vy=clamp(e.vy,-60,60); e.x+=(e.vx*0.6+Wr.d*85)*dt; e.y+=e.vy*0.6*dt; if(e.y<220){ e.y=220; e.vy=Math.abs(e.vy); } if(e.y>300){ e.y=300; e.vy=-Math.abs(e.vy); } if(e.x>568) e.x-=496; if(e.x<72) e.x+=496; }); }
  function loopPos(s){ s=((s%960)+960)%960; if(s<165) return [265-s,70]; s-=165; if(s<95) return [100,70+s]; s-=95; if(s<440) return [100+s,165]; s-=440; if(s<95) return [540,165-s]; s-=95; return [540-s,70]; }
  function drawWire(){ ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H); const dir=Wr.rev?-1:1, on=Wr.on;
    ctx.strokeStyle='#334155'; ctx.lineWidth=3; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(150,70); ctx.lineTo(100,70); ctx.lineTo(100,165); ctx.lineTo(540,165); ctx.lineTo(540,70); ctx.lineTo(500,70); ctx.moveTo(210,70); ctx.lineTo(440,70); ctx.stroke();
    if(Math.abs(Wr.d)>0.03){ for(let s=0;s<960;s+=40){ const p=loopPos(s+Wr.off); if(p[1]===70&&((p[0]>140&&p[0]<222)||(p[0]>252&&p[0]<392)||(p[0]>432&&p[0]<508))) continue; chg(p[0],p[1],-1,5.5,Math.min(1,Math.abs(Wr.d)*1.5)); } }
    // スイッチ
    ctx.fillStyle='#334155'; circ(150,70,5); ctx.fill(); circ(210,70,5); ctx.fill(); ctx.strokeStyle='#334155'; ctx.lineWidth=4; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(150,70); if(on) ctx.lineTo(210,70); else ctx.lineTo(202,44); ctx.stroke(); ctx.lineCap='butt'; tx('スイッチ（'+(on?'入':'切')+'）',180,100,11.5,'#334155','center',true);
    // 乾電池（＋極のでっぱりが右。逆にすると左）
    ctx.save(); if(Wr.rev){ ctx.translate(640,0); ctx.scale(-1,1); } ctx.fillStyle='#f59e0b'; rr(262,50,112,40,6); ctx.fill(); ctx.fillStyle='#1f2937'; rr(262,50,34,40,6); ctx.fill(); ctx.fillRect(280,50,16,40); ctx.fillStyle='#9ca3af'; rr(374,61,9,18,3); ctx.fill(); ctx.strokeStyle='#92400e'; ctx.lineWidth=1.2; rr(262,50,112,40,6); ctx.stroke(); ctx.restore();
    tx('乾電池',320+(Wr.rev?-8:8),75,12,'#1f2937','center',true); tag(Wr.rev?'＋極':'−極',246,40,13,Wr.rev?'#b91c1c':'#1d4ed8',Wr.rev?'#fee2e2':'#dbeafe','center'); tag(Wr.rev?'−極':'＋極',394,40,13,Wr.rev?'#1d4ed8':'#b91c1c',Wr.rev?'#dbeafe':'#fee2e2','center');
    // 豆電球
    if(Wr.bulb>0.02){ const gr=ctx.createRadialGradient(470,62,2,470,62,46); gr.addColorStop(0,'rgba(253,224,71,'+0.9*Wr.bulb+')'); gr.addColorStop(1,'rgba(253,224,71,0)'); ctx.fillStyle=gr; circ(470,62,46); ctx.fill(); }
    ctx.fillStyle=Wr.bulb>0.5?'#fef08a':'#fff'; circ(470,60,19); ctx.fill(); ring(470,60,19,'#334155',2); ctx.strokeStyle='#b45309'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(460,70); ctx.lineTo(464,54); ctx.lineTo(470,62); ctx.lineTo(476,54); ctx.lineTo(480,70); ctx.stroke(); ctx.fillStyle='#64748b'; ctx.fillRect(458,76,24,10); tx('豆電球',470,104,11.5,'#334155','center',true);
    // 拡大
    ctx.strokeStyle='#0e7490'; ctx.lineWidth=1.5; ctx.strokeRect(290,158,60,14); ctx.setLineDash([4,4]); ctx.beginPath(); ctx.moveTo(290,172); ctx.lineTo(70,208); ctx.moveTo(350,172); ctx.lineTo(570,208); ctx.stroke(); ctx.setLineDash([]);
    const g=ctx.createLinearGradient(0,208,0,312); g.addColorStop(0,'#fed7aa'); g.addColorStop(.5,'#ffedd5'); g.addColorStop(1,'#fdba74'); ctx.fillStyle=g; rr(70,208,500,104,8); ctx.fill(); ctx.strokeStyle='#c2410c'; ctx.lineWidth=2; ctx.stroke();
    for(let c=0;c<9;c++){ for(let r=0;r<3;r++){ const x=98+c*55.5, y=230+r*30; ctx.fillStyle='#fecaca'; circ(x,y,10.5); ctx.fill(); ring(x,y,10.5,'#ef4444',1.5); tx('＋',x,y+4.5,12,'#b91c1c','center',true); } }
    Wr.es.forEach(function(e){ if(Math.abs(Wr.d)>0.2){ ctx.fillStyle='rgba(37,99,235,.18)'; circ(e.x-dir*9,e.y,5.5); ctx.fill(); } chg(e.x,e.y,-1,6.5); });
    tag('導線（金属）の中を大きくした図',78,200,12,'#9a3412','#fff7ed','left');
    tag((Wr.rev?'＋極':'−極')+'につながる側',74,330,11.5,Wr.rev?'#b91c1c':'#1d4ed8',null,'left'); tag((Wr.rev?'−極':'＋極')+'につながる側',566,330,11.5,Wr.rev?'#1d4ed8':'#b91c1c',null,'right');
    if(Wr.d*dir>0.3||Math.abs(Wr.d)>0.3){ arrow(320-dir*120,350,320+dir*120,350,'#2563eb',5,7); tx('電子の移動の向き（−極 → ＋極）',320,371,13,'#1d4ed8','center',true); arrow(320+dir*120,386,320-dir*120,386,'#dc2626',5,7); tx('電流の向き（＋極 → −極）',320,405,13,'#b91c1c','center',true); }
    else { tx('電子は、いろいろな向きに動き回っている（全体としては流れていない）',320,368,12.5,'#475569','center',true); }
    if(on) info(H-56,'電流の正体は電子の流れ。電子は −極から＋極へ移動し、電流の向きはその逆','電流の向き（＋極 → −極）は、電子が見つかる前に決められた',false);
    else info(H-56,'「スイッチを入れる」をおす（図をタップしても切りかわります）','金属の中には、自由に動き回れる電子がたくさんある',false); }

  // ================= 共通 =================
  function tick(dt){ T+=dt; if(mode==='rub') rubStep(dt); else if(mode==='force') forceStep(dt); else if(mode==='spark') sparkStep(dt); else if(mode==='tube') tubeStep(dt); else wireStep(dt); }
  function draw(){ ctx.clearRect(0,0,W,H); if(mode==='rub') drawRub(); else if(mode==='force') drawForce(); else if(mode==='spark') drawSpark(); else if(mode==='tube') drawTube(); else drawWire(); }
  function setK(id,k){ const el=$(id); if(el&&el.parentNode){ const kk=el.parentNode.querySelector('.k'); if(kk) kk.textContent=k; } }
  function st4(a){ for(let i=0;i<4;i++){ setK('s'+(i+1),a[i][0]); setStat('s'+(i+1),a[i][1]); } }
  function bendDir(){ const p=beamPath(), d=p[p.length-1][1]-TY; return Math.abs(d)<3?'まっすぐ':d<0?'上へ曲がる':'下へ曲がる'; }
  function upd(){
    if(mode==='rub'){ const st=R.kind==='straw', a=st?'ストロー':'下じき', b=st?'ティッシュペーパー':'かみの毛';
      st4([[a,R.moved>0?'−に帯電':'帯電していない'],[b,R.sent>0?'＋に帯電':'帯電していない'],['移った電子（図の数）',R.moved+'個'],['こすった回数',R.strokes+'回']]);
      setShare('【静電気】'+a+'と'+b+'をこすると、−の電気をもつ電子が'+b+'から'+a+'へ移り、'+a+'は−、'+b+'は＋に帯電する｜シミュラボ'); }
    else if(mode==='force'){ const s=F.held==='straw';
      st4([['電気の種類',s?'−と−（同じ種類）':'−と＋（ちがう種類）'],['はたらく力',s?'しりぞけ合う力':'引き合う力'],['きょり（めやす）','約'+(Math.max(F.r,30)/15).toFixed(1)+' cm'],['力の大きさ（10 cmを1）','約'+(F.f/0.4).toFixed(1)+'倍']]);
      setShare('【静電気の力】同じ種類の電気（−と−）はしりぞけ合い、ちがう種類の電気（＋と−）は引き合う。近いほど力は大きい｜シミュラボ'); }
    else if(mode==='spark'){ const sz=S.lastQ>=4?'大きい':S.lastQ>=2?'中くらい':S.lastQ>=1?'小さい':'まだなし';
      st4([['たまった電気',S.q+' / 5'],['近づける物',OBJ[S.obj]],['最後の放電',sz],['放電した回数',S.count+'回']]);
      setShare('【放電】たまった静電気は、指や金属を近づけると空気中を一気に流れる。たまった量が多いほど火花は大きい。雷も放電の一種｜シミュラボ'); }
    else if(mode==='tube'){ const what=C4.type==='cross'?(C4.mag?'十字板と磁石':'十字板'):((C4.plate?'電極板（'+(C4.plate>0?'上が＋':'下が＋')+'）':'')+(C4.plate&&C4.mag?'と':'')+(C4.mag?'磁石（手前が'+(C4.mag>0?'N':'S')+'極）':''))||'なし';
      st4([['電圧',C4.volt?'入（真空放電）':'切'],['電子線の出る極',C4.volt?'−極から出る':'（電圧を入れると出る）'],['電子線の進み方',C4.volt?(C4.type==='cross'?(Math.abs(C4.mg)>0.1?'曲がる（かげが動く）':'まっすぐ（かげができる）'):bendDir()):'—'],['近づけた物・かけた電圧',what]]);
      if(!C4.volt) setStat('s3','出ていない');
      setShare('【真空放電】クルックス管の電子線（陰極線）は−極から出て直進し、＋の電極板のほうへ曲がる。電子は−の電気をもつ粒｜シミュラボ'); }
    else { st4([['スイッチ',Wr.on?'入':'切'],['電子の移動の向き',Wr.on?'−極 → ＋極':'流れていない'],['電流の向き',Wr.on?'＋極 → −極':'流れていない'],['乾電池の向き',Wr.rev?'逆にした':'はじめの向き']]);
      setShare('【電流の正体】電流の正体は電子の流れ。電子は−極から＋極へ移動し、電流の向きはその逆（＋極から−極）｜シミュラボ'); }
  }
  function showF(id,on){ const el=$(id).closest('.field'); if(el) el.style.display=on?'':'none'; }
  function syncUI(){ document.querySelectorAll('.sd-tabs button').forEach(function(b){ b.classList.toggle('on',b.dataset.m===mode); });
    showF('pairSel',mode==='rub'); showF('heldSel',mode==='force'); showF('lvSel',mode==='force'); showF('objSel',mode==='spark'); showF('tubeSel',mode==='tube'); showF('plateSel',mode==='tube'&&C4.type==='plate'); showF('magSel',mode==='tube');
    const b1=$('b1'), b2=$('b2'), b3=$('b3'); b3.style.display='none';
    if(mode==='rub'){ b1.textContent=R.auto?'■ 止める':'▶ 自動でこする'; b2.textContent='⏮ はじめから'; }
    else if(mode==='force'){ b1.textContent=F.auto?'■ 止める':'▶ 自動で近づける'; b2.textContent='⏮ はなす'; }
    else if(mode==='spark'){ b1.textContent='🧻 こすってためる'; b2.textContent=S.auto?'■ 止める':'▶ 近づける'; b3.style.display=''; b3.textContent='⏮ はじめから'; }
    else if(mode==='tube'){ b1.textContent=C4.volt?'⚡ 電圧を切る':'⚡ 電圧を入れる'; b2.textContent='⏮ はじめから'; }
    else { b1.textContent=Wr.on?'スイッチを切る':'スイッチを入れる'; b2.textContent='🔄 乾電池の向きを逆にする'; }
    upd(); }
  function setMode(m){ mode=m; drag=null; R.fx=[]; R.auto=false; F.auto=false; S.auto=false; syncUI(); }
  document.querySelectorAll('.sd-tabs button').forEach(function(b){ b.addEventListener('click',function(){ setMode(b.dataset.m); }); });
  $('pairSel').addEventListener('change',function(e){ rubReset(e.target.value); syncUI(); });
  $('heldSel').addEventListener('change',function(e){ F.held=e.target.value; F.om=0; upd(); });
  $('lvSel').addEventListener('change',function(e){ F.lv=+e.target.value; upd(); });
  $('objSel').addEventListener('change',function(e){ S.obj=e.target.value; S.ox=500; S.oy=PY; S.glow=0; S.bT=-1; upd(); });
  $('tubeSel').addEventListener('change',function(e){ C4.type=e.target.value; if(C4.type==='cross'){ C4.plate=0; $('plateSel').value='0'; } syncUI(); });
  $('plateSel').addEventListener('change',function(e){ C4.plate=+e.target.value; upd(); });
  $('magSel').addEventListener('change',function(e){ C4.mag=+e.target.value; upd(); });
  $('b1').addEventListener('click',function(){
    if(mode==='rub'){ if(R.auto){ R.auto=false; } else { if(R.sent>=MAXE) rubReset(); R.auto=true; R.ph=0; } }
    else if(mode==='force'){ F.auto=!F.auto; if(F.auto) F.psi=Math.atan2(F.hy-FC.y,F.hx-FC.x); }
    else if(mode==='spark'){ if(S.rubT<0&&S.q<5){ S.rubT=0; S.since=99; } }
    else if(mode==='tube'){ C4.volt=!C4.volt; }
    else { Wr.on=!Wr.on; }
    syncUI(); });
  $('b2').addEventListener('click',function(){
    if(mode==='rub'){ rubReset(); }
    else if(mode==='force'){ forceReset(); }
    else if(mode==='spark'){ if(S.auto){ S.auto=false; } else { S.auto=true; S.ret=false; } }
    else if(mode==='tube'){ tubeReset(); }
    else { Wr.rev=!Wr.rev; }
    syncUI(); });
  $('b3').addEventListener('click',function(){ if(mode==='spark'){ sparkReset(); syncUI(); } });
  cv.addEventListener('pointerdown',function(e){ const p=cpos(cv,e); drag={x:p[0]/dpr,y:p[1]/dpr,moved:0}; try{ cv.setPointerCapture(e.pointerId); }catch(_){ }
    if(mode==='rub'&&R.auto){ R.auto=false; syncUI(); } if(mode==='force'&&F.auto){ F.auto=false; syncUI(); } if(mode==='spark'&&S.auto){ S.auto=false; syncUI(); } });
  cv.addEventListener('pointermove',function(e){ if(!drag) return; const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr, dx=x-drag.x, dy=y-drag.y; drag.x=x; drag.y=y; drag.moved+=Math.abs(dx)+Math.abs(dy);
    if(mode==='rub'){ const px=R.mx; R.mx+=dx; R.my+=dy; rubLimit(); rubMoved(R.mx-px); }
    else if(mode==='force'){ F.hx=clamp(F.hx+dx,20,620); F.hy=clamp(F.hy+dy,84,H-14); }
    else if(mode==='spark'){ S.ox+=dx; S.oy+=dy; }
    else if(mode==='tube'){ if(C4.mag) C4.magT=clamp(C4.magT+dy,150,318); } });
  function pup(){ if(!drag) return; const tap=drag.moved<6; drag=null; if(tap&&mode==='wire'){ Wr.on=!Wr.on; syncUI(); } }
  cv.addEventListener('pointerup',pup); cv.addEventListener('pointercancel',function(){ drag=null; });
  function loop(t){ const dt=Math.min(0.05,(t-(lastT||t))/1000); lastT=t; tick(dt); draw(); if(t-lastStat>250){ lastStat=t; upd(); } requestAnimationFrame(loop); }
  rubReset('straw'); syncUI(); draw(); requestAnimationFrame(loop);
  // 確認用：step＝内部時間を進めて描き直す／set＝場面や設定の変更／s＝現在の状態
  window.__t={
    step:function(sec){ let r=sec; while(r>1e-9){ const d=Math.min(1/60,r); tick(d); r-=d; } draw(); upd(); },
    set:function(o){ o=o||{};
      if(o.mode) setMode(o.mode);
      if(o.pair){ rubReset(o.pair); $('pairSel').value=o.pair; }
      if(o.moved!=null){ R.sent=R.moved=clamp(o.moved,0,MAXE); R.hops=[]; }
      if(o.mx!=null) R.mx=o.mx; if(o.my!=null) R.my=o.my;
      if(o.held){ F.held=o.held; $('heldSel').value=o.held; } if(o.lv){ F.lv=o.lv; $('lvSel').value=String(o.lv); }
      if(o.hx!=null) F.hx=o.hx; if(o.hy!=null) F.hy=o.hy; if(o.phi!=null){ F.phi=o.phi; F.om=0; }
      if(o.obj){ S.obj=o.obj; $('objSel').value=o.obj; } if(o.q!=null) S.q=clamp(o.q,0,5); if(o.ox!=null) S.ox=o.ox; if(o.oy!=null) S.oy=o.oy;
      if(o.tube){ C4.type=o.tube; $('tubeSel').value=o.tube; } if(o.volt!=null) C4.volt=!!o.volt; if(o.plate!=null){ C4.plate=o.plate; $('plateSel').value=String(o.plate); } if(o.mag!=null){ C4.mag=o.mag; $('magSel').value=String(o.mag); } if(o.magT!=null) C4.magT=o.magT;
      if(o.sw!=null) Wr.on=!!o.sw; if(o.rev!=null) Wr.rev=!!o.rev;
      if(o.auto!=null){ if(mode==='rub'){ R.auto=!!o.auto; R.ph=0; } else if(mode==='force'){ F.auto=!!o.auto; F.psi=Math.atan2(F.hy-FC.y,F.hx-FC.x); } else if(mode==='spark'){ S.auto=!!o.auto; S.ret=false; } }
      if(o.rub&&mode==='spark'){ S.rubT=0; }
      hairStep(0); syncUI(); draw(); },
    get s(){ return {mode:mode,T:T,
      rub:{kind:R.kind,sent:R.sent,moved:R.moved,strokes:R.strokes,plus:[NP,NP],minus:[NP+R.moved,NP-R.sent],lift:R.lift,mx:R.mx,my:R.my,auto:R.auto},
      force:{held:F.held,lv:F.lv,phi:F.phi,om:F.om,r:F.r,f:F.f,rel:F.f/0.4,hx:F.hx,hy:F.hy},
      spark:{q:S.q,obj:S.obj,ox:S.ox,gap:sparkGap(),th:sparkTh(S.q),lastQ:S.lastQ,count:S.count,glow:S.glow,bolt:S.bT>=0},
      tube:{type:C4.type,volt:C4.volt,v:C4.v,plate:C4.plate,mag:C4.mag,mg:C4.mg,endY:(function(){ const p=beamPath(); return p[p.length-1][1]-TY; })()},
      wire:{on:Wr.on,rev:Wr.rev,d:Wr.d,meanX:Wr.es.reduce(function(a,e){ return a+e.x; },0)/Wr.es.length} }; } };
'''

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>ちがう種類の物質どうしをこすり合わせると、<b>−の電気をもつ電子</b>が一方からもう一方へ移り、電子を受け取った側は −の電気を、電子を失った側は＋の電気をおびます（<b>帯電</b>）。こうして物体にたまった電気が<b>静電気</b>です。同じ種類の電気どうしは<b>しりぞけ合い</b>、ちがう種類の電気どうしは<b>引き合い</b>ます。たまった電気が流れ出したり、電気が空間を移動したりする現象が<b>放電</b>で、クルックス管の<b>真空放電</b>で見える<b>電子線（陰極線）</b>から、電流の正体が電子の流れであることがわかります。</p>
<p>単元：中学校 第1分野（3）電流とその利用 ア（ア）電流「静電気と電流」（中学2年）。5つの場面（こする・力・放電・真空放電と電子線・電流の正体）を、タブで切りかえて確かめます。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：「① こすってためる」で、ストローとティッシュペーパー（または下じきとかみの毛）をこすり、＋と−の数がどう変わるかを見ます。実物の実験の前に予想を立てさせる場面でも、実験のあとに「見えない電子の動き」を説明する場面でも使えます。</li>
<li><b>展開</b>：「② 力を見る」で、回転台にのせたストローに、こすったストローやティッシュペーパーを近づけ、力の向きと大きさを調べます。「③ 放電」では、たまった電気の量を変えて、火花の大きさやネオン管の光り方を比べます。</li>
<li><b>まとめ</b>：「④ 真空放電と電子線」で、電極板や磁石で電子線が曲がる向きを確かめ、「⑤ 電流の正体」で、電子の移動の向きと電流の向きを整理します。</li>
</ul>
<p>生徒への問いの例</p>
<ol>
<li>こすったあと、ストローとティッシュペーパーの＋の数は変わりましたか。変わったのは何の数ですか。</li>
<li>電子線は、上下の電極板のうち＋極と −極のどちらのほうへ曲がりましたか。このことから、電子がもつ電気は＋と −のどちらだといえますか。</li>
<li>導線の中の電子は、乾電池の −極と＋極のどちらへ向かって移動していますか。電流の向きと同じですか。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>静電気が起こるしくみ（帯電）</h3>
<p>どの物質も、ふだんは＋の電気と −の電気を同じ数だけもっているので、全体としては電気をおびていません。ちがう種類の物質をこすり合わせると、−の電気をもつ電子が、一方の物質からもう一方へ移ります。＋の電気は移りません。電子をもらった側は −の電気が多くなって −に帯電し、電子を失った側は＋の電気が多くなって＋に帯電します。</p>
''' + T([["ストロー（ポリプロピレン）とティッシュペーパー", "ストロー", "ティッシュペーパー", "ティッシュペーパー → ストロー"],
         ["下じき（塩化ビニル）とかみの毛", "下じき", "かみの毛", "かみの毛 → 下じき"]],
        ["こすり合わせる物", "−に帯電する物", "＋に帯電する物", "電子が移る向き"]) + N(
    "どちらが＋・−になるかは、こすり合わせる物質の組み合わせで決まります。下じきには塩化ビニル以外の材質の物もあり、材質や表面のよごれ、湿度によって結果が変わることがあります。") + '''
<h3>電気の力（しりぞけ合う力と引き合う力）</h3>
<p>電気には＋と −の2種類があり、<b>同じ種類の電気（＋と＋、−と−）はしりぞけ合い、ちがう種類の電気（＋と−）は引き合い</b>ます。この力を電気の力（電気力）といい、はなれていてもはたらきます。こすったストローどうしは、どちらも −に帯電しているのでしりぞけ合い、こすったストロー（−）とティッシュペーパー（＋）は引き合います。下じきでこすったかみの毛が広がるのは、かみの毛どうしが同じ＋の電気をおびて、しりぞけ合うからです。</p>
<p>電気の力は、帯電した物どうしが近いほど大きくなります。このシミュレーションでは、きょりが半分になると力が4倍になる関係（高校で学ぶクーロンの法則）で計算し、「10 cmのときの何倍か」をめやすとして表示しています。</p>
<h3>放電</h3>
<p>たまっていた電気が流れ出す現象や、電気が空間を移動する現象を<b>放電</b>といいます。冬にドアノブにさわろうとしたときの「パチッ」や、<b>雷</b>も放電です。雷は、雲にたまった静電気が、雲と地面の間などで一気に流れる現象です。</p>
<p>帯電した物にネオン管や蛍光灯を近づけると、一瞬だけ光ります。これは、静電気でも、電池から流れる電流と同じはたらきをすることを示しています。ただし、たまっていた電気がなくなると流れは止まるので、光り続けることはありません。ネオン管は、2つの電極のうち −極側の電極のまわりが光ります。−に帯電した物に近づけたときは、帯電した物に近い側の電極が光ります。</p>
<h3>真空放電と電子線（陰極線）</h3>
<p>ガラス管の中の空気をぬいて圧力を小さくし、誘導コイルなどで高い電圧をかけると、空気がうすくても電流が流れます。これを<b>真空放電</b>といいます。真空放電管（クルックス管）では、−極から＋極に向かって、目に見えない何かが飛び出していることがわかります。これが<b>電子線（陰極線）</b>です。</p>
''' + T([["十字形の金属板を入れる", "−極と反対側のガラスに、十字形のかげができる", "電子線は −極から出て、直進する"],
         ["上下の電極板に電圧をかける", "電子線が＋極の電極板のほうへ曲がる", "電子線は −の電気をもつ"],
         ["U字磁石を近づける", "電子線が曲がる（磁石の向きを逆にすると逆に曲がる）", "電子の流れは、電流と同じように磁界から力を受ける"]],
        ["クルックス管での操作", "見えること", "わかること"]) + '''
<p>これらの実験などから、電子線は<b>−の電気をもつ小さな粒の流れ</b>であることがわかりました。この粒が<b>電子</b>です。電子は質量をもつ、とても小さな粒です。</p>
<h3>電流の正体</h3>
<p>金属の中には、自由に動き回れる電子がたくさんあります。電圧をかけていないとき、電子はいろいろな向きに動いていて、全体としては流れていません。導線に電池をつないで電圧をかけると、−の電気をもつ電子は＋極のほうへ引かれて、いっせいに移動します。これが電流です。</p>
''' + P("<b>電子は −極から＋極へ移動します。電流の向きは＋極から −極へ</b>と決められているので、電子の移動の向きと電流の向きは逆です。電流の向きは、電子が見つかる前に決められました。") + '''
<h3>X線と放射線</h3>
<p>1895年、ドイツのレントゲンは、真空放電の実験をしているときに、放電管から目に見えない何かが出ていることに気づき、これを<b>X線</b>と名づけました。X線は<b>放射線</b>の一種で、物質を通りぬける性質（透過性）があり、レントゲン撮影などの医療や、物をこわさずに中を調べる検査などに利用されています。</p>
''' + N("この図では、電子や＋の電気の粒を、実際よりはるかに大きく、はるかに少ない数でかいています（たとえば1 Aの電流が流れている導線では、1秒間に約6×10¹⁸個の電子が断面を通ります）。導線の中の電子の動きも、わかりやすいように速くかいています。「③ 放電」では、1回の放電で、たまっていた電気がすべて流れるものとしています。クルックス管からは弱いX線が出ることがあるため、実物の観察は先生の演示で行います。") + '''

<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」第1分野（3）電流とその利用 ア（ア）電流「静電気と電流」（''' + A(MEXT_CHU, "中学校学習指導要領解説") + '''）</li>
<li>中学校理科の教科書（第2学年「電流とその利用」の単元：静電気、放電、真空放電と電子線、電流の正体、放射線）</li>
<li>千葉大学 高大連携の実験資料「電荷分離による昇圧」（ネオン管は電源の負極につないだ電極のまわりが光る）</li>
<li>国立天文台 編「理科年表」（電気素量 1.602×10⁻¹⁹ C）</li>
</ul>
'''

sim(slug="seidenki-houden", cat="rika", emoji="⚡", score=81,
    title="静電気と放電のシミュレーター（電子の移動・電気の力・真空放電と電子線）",
    title_tag="静電気と放電のシミュレーター｜電子の移動・引き合う力としりぞけ合う力・真空放電と電子線（陰極線）・電流の正体（中2理科）",
    meta_desc="ストローとティッシュペーパーをこすると電子が移って帯電し、同じ種類の電気はしりぞけ合い、ちがう種類は引き合う。火花・ネオン管・雷の放電、クルックス管の真空放電と電子線（陰極線）、電流の正体までをアニメーションで確かめる中2理科の無料シミュレーター。",
    og_title="静電気と放電のシミュレーター（電子の移動・電気の力・真空放電と電子線）",
    og_desc="こすると電子が移って帯電。同じ種類の電気はしりぞけ合い、ちがう種類は引き合う。火花・ネオン管・雷の放電、クルックス管の電子線（陰極線）、電流の正体までアニメで。",
    card_desc="こすると電子が移って帯電。引き合う力としりぞけ合う力、火花の放電、クルックス管の電子線、電流の正体まで動きで。",
    lead="ストローとティッシュペーパー（または下じきとかみの毛）を指でこすると、−の電気をもつ電子が移って帯電するようすが見えます。帯電した物どうしの「しりぞけ合う力・引き合う力」、火花やネオン管・雷の放電、クルックス管の真空放電と電子線（陰極線）、そして「電流の正体は電子の流れ」までを、5つの場面で順に確かめられます。",
    model="中2 電流とその利用（静電気と電流）",
    level="中学2年",
    unit="中学校 第1分野（3）電流とその利用 ア（ア）電流 ㋓静電気と電流",
    canvas=STAGE,
    controls=select("pairSel", "こすり合わせる物", [("straw", "ストローとティッシュペーパー"), ("shita", "下じき（塩化ビニル）とかみの毛")])
           + select("heldSel", "近づける物", [("straw", "こすったストロー（−に帯電）"), ("tissue", "こすったティッシュペーパー（＋に帯電）")])
           + select("lvSel", "電気の量", [("2", "ふつう"), ("1", "少ない"), ("3", "多い")])
           + select("objSel", "近づける物", [("finger", "指"), ("metal", "金属の玉"), ("neon", "ネオン管"), ("keikou", "蛍光灯")])
           + select("tubeSel", "クルックス管の種類", [("plate", "蛍光板入り（電子線の道すじ）"), ("cross", "十字板入り（かげ）")])
           + select("plateSel", "上下の電極板", [("0", "電圧をかけない"), ("1", "上を＋極・下を−極にする"), ("-1", "上を−極・下を＋極にする")])
           + select("magSel", "U字磁石", [("0", "近づけない"), ("1", "近づける（手前がN極）"), ("-1", "近づける（手前がS極）")]),
    buttons=btn("b1", "▶ 自動でこする", True) + btn("b2", "⏮ はじめから") + btn("b3", "⏮ はじめから"),
    stats=stats([("s1", "ストロー", True), ("s2", "ティッシュペーパー", False), ("s3", "移った電子（図の数）", False), ("s4", "こすった回数", False)]),
    legend="赤い丸（＋）は＋の電気（動かない）、青い丸（−）は −の電気をもつ電子です。黄色い輪は、移ってきた電子を表します。①はティッシュペーパーや下じきを、②③は近づける物を、④は磁石を、指でドラッグして動かせます。電子の大きさ・数・速さは、見やすいように実際と大きく変えています。",
    article=ARTICLE,
    faqs=[("静電気はなぜ起こるのですか？", "ちがう種類の物質をこすり合わせると、−の電気をもつ電子が一方の物質からもう一方へ移るからです。電子を受け取った側は −の電気を、電子を失った側は＋の電気をおびます。これを帯電といい、物体にたまった電気を静電気といいます。"),
          ("ストローをティッシュペーパーでこすると、どちらが＋でどちらが −になりますか？", "ストロー（ポリプロピレン）が −、ティッシュペーパーが＋に帯電します。電子がティッシュペーパーからストローへ移るためです。こすったストローどうしはしりぞけ合い、こすったストローとティッシュペーパーは引き合います。"),
          ("放電とは何ですか？", "たまっていた電気が流れ出す現象や、電気が空間を移動する現象です。ドアノブにさわろうとしたときの火花や雷は、空気中で起こる放電です。圧力を小さくした気体の中を電流が流れる現象は、真空放電といいます。"),
          ("電子線（陰極線）にはどんな性質がありますか？", "−極から出て直進します（十字形の金属板のかげができる）。−の電気をもつので、電極板に電圧をかけると＋極のほうへ曲がります。また、磁石を近づけると曲がります。電子線は、−の電気をもつ小さな粒である電子の流れです。"),
          ("電子の移動の向きと電流の向きは同じですか？", "逆です。電子は −の電気をもつので、導線の中を −極から＋極へ移動します。電流の向きは＋極から −極へと決められています。電流の向きは、電子が見つかる前に決められたため、このようなちがいがあります。"),
          ("静電気でネオン管や蛍光灯が光るのはなぜですか？", "帯電した物にたまっていた電気が、ネオン管や蛍光灯の中を流れるからです。静電気でも電流が流れることがわかります。ただし、たまっていた電気はすぐになくなるので、光るのは一瞬です。")],
    rel=[("denki-kairo", "🔌", "電気回路シミュレーター（直列・並列・オームの法則）"),
         ("denryu-jikai", "🧲", "電流と磁界シミュレーター（電磁石・モーター・発電機）"),
         ("kaminari-houden", "⚡", "雷はなぜジグザグ？ 雷の通り道シミュレーター"),
         ("denshi-haichi", "⚛️", "原子の構造と電子配置のシミュレーター（周期表・価電子・イオン）"),
         ("denki-toorimichi", "💡", "電気の通り道シミュレーター（回路・電気を通す物）")],
    js=JS)
