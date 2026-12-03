# -*- coding: utf-8 -*-
"""理科の授業向けシミュ：プレートの動きと地震・火山（2026-12-03）
   plate-ugoki … 中1「大地の成り立ちと変化（火山と地震：地震の伝わり方と地球内部の働き）」／高校 地学基礎「活動する地球（プレートの運動）」
   ① しずみこみ帯（日本付近の東西断面）：海嶺で生まれた海洋プレートが海溝で沈みこむ→陸のプレートの先が引きずりこまれてひずみがたまる
      →はね上がる＝海溝型地震・津波。マグマと火山、震源の分布、内陸の活断層の地震。
   ② 海嶺：プレートが生まれて両側に広がる。 ③ 日本付近の4枚のプレート（平面の模式図）。
   数値の出どころ：気象庁「地震・津波・火山を知る」「地震発生のしくみ」「南海トラフ地震について」、
   地震調査研究推進本部（用語集・超巨大地震（東北地方太平洋沖型））、国土地理院「活断層とは何か？」。"""
from common import T, N, P, slider, select, btn, stats

MEXT_CHU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm"
MEXT_KOU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1407074.htm"
JMA_TEXT1 = "https://www.jma.go.jp/jma/kishou/know/svd/text/chapter_1.html"
JMA_TEXT4 = "https://www.jma.go.jp/jma/kishou/know/svd/text/chapter_4.html"
JMA_EQ = "https://www.jma.go.jp/jma/kishou/know/jishin/jishin/about_eq.html"
JMA_NT = "https://www.jma.go.jp/jma/kishou/know/jishin/nteq/nteq.html"
JMA_TSU = "https://www.jma.go.jp/jma/kishou/know/jishin/tsunami/generation.html"
HQ_YOGO = "https://www.jishin.go.jp/main/yogo/e.htm"
HQ_TOHOKU = "https://jishin.go.jp/regional_seismicity/rs_kaiko/rs_tohokuoki_eq-type/"
GSI_KATSU = "https://www.gsi.go.jp/bousaichiri/explanation.html"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)

SIMS = []

STAGE = r'''
<style>
.pu-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.pu-tabs button{flex:1 1 150px;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 10px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink-2);cursor:pointer;}
.pu-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
</style>
<div class="pu-tabs" role="tablist">
  <button type="button" data-m="sub" class="on">① しずみこみ帯（日本付近）</button>
  <button type="button" data-m="ridge">② 海嶺（プレートが生まれる）</button>
  <button type="button" data-m="map">③ 日本付近の4枚のプレート</button>
</div>
<canvas id="cv" class="lab light" width="640" height="560" aria-label="プレートの動きと地震・火山の図（火山や活断層をタップできます）"></canvas>
'''

JS = r'''
const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); const W=cv.width,H=cv.height; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
function tx(s,x,y,size,col,align,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.fillStyle=col; ctx.textAlign=align||'left'; ctx.fillText(s,x,y); ctx.textAlign='left'; }
function tw(s,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(s).width; }
function rr(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
function tag(s,x,y,size,col,bg,align){ const w=tw(s,size,true), x0=align==='right'?x-w:align==='center'?x-w/2:x; ctx.fillStyle=bg||'rgba(255,255,255,0.93)'; rr(x0-5,y-size-2,w+10,size+8,6); ctx.fill(); tx(s,x0,y,size,col,'left',true); }
function halo(s,x,y,size,col,align){ ctx.font='bold '+size+'px '+FF; ctx.textAlign=align||'left'; ctx.lineJoin='round'; ctx.strokeStyle='rgba(255,255,255,.92)'; ctx.lineWidth=3.5; ctx.strokeText(s,x,y); ctx.fillStyle=col; ctx.fillText(s,x,y); ctx.textAlign='left'; }
function arrow(x1,y1,x2,y2,col,w,s){ const dx=x2-x1, dy=y2-y1, l=Math.hypot(dx,dy); if(l<2) return; const ux=dx/l, uy=dy/l; ctx.strokeStyle=col; ctx.lineWidth=w; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2-ux*s*1.3,y2-uy*s*1.3); ctx.stroke(); ctx.lineCap='butt';
  ctx.fillStyle=col; ctx.beginPath(); ctx.moveTo(x2,y2); ctx.lineTo(x2-ux*s*1.7-uy*s,y2-uy*s*1.7+ux*s); ctx.lineTo(x2-ux*s*1.7+uy*s,y2-uy*s*1.7-ux*s); ctx.closePath(); ctx.fill(); }
const sm=u=>{ u=clamp(u,0,1); return u*u*(3-2*u); };
const PI2=6.2832;
function poly(P){ ctx.beginPath(); P.forEach((p,i)=>{ i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]); }); ctx.closePath(); }
function line(P){ ctx.beginPath(); P.forEach((p,i)=>{ i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]); }); }
// 流れの矢印（折れ線にそって山形のしるしが動く）
function flow(P,ph,col,gap){ const L=[0]; for(let i=1;i<P.length;i++) L.push(L[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1])); const tot=L[L.length-1]; gap=gap||34;
  ctx.save(); ctx.strokeStyle='rgba('+col+',.16)'; ctx.lineWidth=7; ctx.lineCap='round'; ctx.lineJoin='round'; line(P); ctx.stroke();
  for(let d=((ph%gap)+gap)%gap; d<tot; d+=gap){ let i=1; while(i<L.length-1&&L[i]<d) i++; const u=(d-L[i-1])/Math.max(1e-6,L[i]-L[i-1]), x=P[i-1][0]+(P[i][0]-P[i-1][0])*u, y=P[i-1][1]+(P[i][1]-P[i-1][1])*u, a=Math.atan2(P[i][1]-P[i-1][1],P[i][0]-P[i-1][0]);
    const al=Math.min(1,d/18,(tot-d)/18); ctx.save(); ctx.translate(x,y); ctx.rotate(a); ctx.strokeStyle='rgba('+col+','+(0.85*al)+')'; ctx.lineWidth=2.6; ctx.beginPath(); ctx.moveTo(-5,-5); ctx.lineTo(2,0); ctx.lineTo(-5,5); ctx.stroke(); ctx.restore(); }
  ctx.restore(); }

// ================= ① しずみこみ帯（東西断面） =================
const SH=420, SL=150, YF=200, TH=36, XRG=598, XH=430, R=120, THA=40*Math.PI/180;
const L1=XRG-XH, LA=R*THA, XTH=XH-R*Math.sin(THA), YTH=YF+R*(1-Math.cos(THA)), YB=285;
const sT=L1+R*(32*Math.PI/180), sB=L1+LA+(YB-YTH)/Math.sin(THA), SMAX=L1+LA+(SH+26-YTH)/Math.sin(THA);
const bump=x=>24*Math.exp(-Math.pow((x-XRG)/30,2));
const thick=s=>TH*(0.3+0.7*(1-Math.exp(-Math.abs(s)/45)));
function pt(s){ if(s<=L1){ const x=XRG-s; return {x:x,y:YF-bump(x),a:0,th:thick(s)}; }
  const a=Math.min(THA,(s-L1)/R); let x=XH-R*Math.sin(a), y=YF+R*(1-Math.cos(a));
  if(s>L1+LA){ const d=s-L1-LA; x-=d*Math.cos(THA); y+=d*Math.sin(THA); }
  return {x:x,y:y,a:a,th:TH}; }
function pb(s,k){ const p=pt(s), t=p.th*(k===undefined?1:k); return [p.x+Math.sin(p.a)*t,p.y+Math.cos(p.a)*t]; }
function sOfX(x){ if(x>=XH) return XRG-x; if(x>=XTH) return L1+R*Math.asin((XH-x)/R); return L1+LA+(XTH-x)/Math.cos(THA); }
const oceanTopY=x=>pt(sOfX(x)).y;
const TIP0=pt(sT);
const VOL=[{x:176,w:34,h:60,chx:176,chy:224,crx:19,cry:10,sx:192,sy:334,iv:1.2,add:0.1,mg:0.45,er:-1,acc:0,stm:0,dacc:0},
           {x:112,w:25,h:36,chx:112,chy:238,crx:13,cry:7,sx:124,sy:398,iv:3,add:0.2,mg:0.2,er:-1,acc:0,stm:0,dacc:0}];
function cone(x,vo){ const d=Math.abs(x-vo.x)/vo.w; if(d>=1) return 0; return Math.min(vo.h*Math.pow(1-d,1.35),vo.h*0.9); }
let fOff=0;
function contBase(x){
  if(x<38) return 178;
  if(x<62) return 178-(178-SL)*sm((x-38)/24);
  if(x<=262){ const e=sm(Math.min((x-62)/14,(262-x)/14)); let y=SL-e*(8+2.5*Math.sin(x*0.21)+1.5*Math.sin(x*0.083+1))-cone(x,VOL[0])-cone(x,VOL[1]);
    if(x>206&&x<236) y-=fOff*sm((x-206)/14); return y; }
  const u=Math.min(1,(x-262)/(TIP0.x-262)); return SL+(TIP0.y-SL)*Math.pow(u,1.25); }
const slabTopY=x=>YTH+(XTH-x)*Math.tan(THA);
const P1=[[600,408],[597,332],[590,282],[566,258],[470,255],[425,259],[385,276],[300,341],[240,391],[206,422]];
const P1B=[[605,408],[608,332],[615,282],[628,263],[650,258]];
const P2=[[4,306],[150,306],[226,309],[243,318],[232,330],[196,352],[160,381],[124,410]];

let mode='sub', run=true, v=8, yps=40, showDots=true, tA=0, rT=0;
let years=0, since=0, slip=0, limit=46, nq=0, hist=[], phase='load', qT=0, D0=0, Spx=0, pOff=0, mOff=0;
let dots=[], dotAcc=0, rings=[], shake=0, shakeTau=1, puffs=[], sparks=[], blobs=[], drops=[], waves=[], floodT=-1, fT=-1, banner=null;
const LIM_LO=44, LIM_HI=48;   // 年8cm × 550〜600年（地震本部：超巨大地震（東北地方太平洋沖型）の平均発生間隔）

function addDot(t,near){ let x,y;
  if(t===0){ const s=near?rnd(sT+4,sB+16):rnd(sT+4,sB+34), p=pt(s), o=rnd(-3,3); x=p.x+Math.sin(p.a)*o; y=p.y+Math.cos(p.a)*o; }
  else if(t===1){ const s=Math.random()<0.2?rnd(sT-70,sT):rnd(sT,SMAX-14), p=pt(s), o=rnd(7,p.th-6); x=p.x+Math.sin(p.a)*o; y=p.y+Math.cos(p.a)*o; }
  else { x=near?226+randn()*13:(Math.random()<0.4?224+randn()*20:rnd(74,258)); x=clamp(x,70,259); y=contBase(x)+cone(x,VOL[0])+cone(x,VOL[1])+rnd(14,50); }
  dots.push({x:x,y:y,t:t,age:0}); if(dots.length>170) dots.shift(); }
function say(txt,col,max){ banner={txt:txt,col:col,t:0,max:max}; }
function startQuake(){ hist.push({y0:years-since,y1:years,s:slip}); if(hist.length>40) hist.shift(); nq++; D0=Spx; slip=0; since=0; limit=rnd(LIM_LO,LIM_HI); phase='quake'; qT=0;
  const h=pt(sT+(sB-sT)*0.45); for(let k=0;k<3;k++) rings.push({x:h.x,y:h.y,t:-k*0.35,max:2.8,col:'249,115,22',sp:70});
  shake=6; shakeTau=1.1; waves=[{x:346,dir:-1,t:0,a0:19,dec:0,hit:false},{x:346,dir:1,t:0,a0:19,dec:0,hit:false}];
  for(let k=0;k<12;k++) addDot(0,true); say('海溝型地震が発生！ 陸のプレートの先がはね上がった','#b91c1c',5.2); syncUI(); }
function startFault(){ if(phase!=='load'||fT>=0) return; fT=0; fOff=Math.min(9,fOff+3);
  for(let k=0;k<3;k++) rings.push({x:224,y:176,t:-k*0.3,max:2.2,col:'202,138,4',sp:55});
  shake=Math.max(shake,3.6); shakeTau=0.7; for(let k=0;k<8;k++) addDot(2,true); say('内陸型地震：活断層がずれた（震源が浅い。陸の下なので津波は起きない）','#854d0e',4); }
function erupt(vo){ if(vo.er<0){ vo.er=0; vo.mg=0; } }
function resetSub(pre){ years=0; since=0; slip=0; limit=rnd(LIM_LO,LIM_HI); nq=0; hist=[]; phase='load'; qT=0; Spx=0; dots=[]; rings=[]; shake=0; puffs=[]; sparks=[]; blobs=[]; drops=[]; waves=[]; floodT=-1; fT=-1; fOff=0; banner=null;
  VOL[0].mg=0.45; VOL[1].mg=0.2; VOL.forEach(o=>{ o.er=-1; o.acc=0; });
  if(pre){ const r0=run; run=true; for(let i=0;i<160;i++) tickSub(0.05); for(let i=0;i<70;i++){ const r=Math.random(); addDot(r<0.4?0:r<0.75?1:2); } dots.forEach(d=>{ d.age=9; }); run=r0; } }
function seaDepth(x){ return Math.max(2,(x<TIP0.x?contBase(x):oceanTopY(x))-SL); }
function eta(x){ let e=0; for(const w of waves){ const d=seaDepth(w.x); const amp=w.a0/2*sm(w.t/0.8)*(w.dir<0?Math.min(2.1,Math.pow(55/d,0.25)):1)*(w.hit?Math.max(0,1-w.dec):1), wd=w.dir<0?clamp(24*Math.sqrt(d/55),9,24):24; e+=amp*Math.exp(-Math.pow((x-w.x)/wd,2)); } return e; }

function tickSub(dt){
  if(!run) return;
  rT+=dt;
  if(phase==='load'){ const dy=yps*dt; years+=dy; since+=dy; slip+=v/100*dy; pOff+=v*yps*0.03*dt; mOff+=v*yps*0.03*dt; Spx=30*slip/46;
    dotAcc+=dt*3*Math.sqrt(v/8); while(dotAcc>1){ dotAcc-=1; const r=Math.random(); addDot(r<0.4?0:r<0.75?1:2); }
    if(slip>=limit){ const ov=(slip-limit)*100/v; years-=ov; since-=ov; slip=limit; Spx=30*slip/46; startQuake(); } }
  else { qT+=dt; Spx=D0*Math.exp(-qT/0.7)*Math.cos(PI2*qT/1.6); if(qT>=5){ phase='load'; Spx=0; }
    if(banner&&qT>2.4&&banner.max>5&&!banner.b){ banner.txt='海底がもち上がり、津波が発生 → 海岸へ'; banner.col='#075985'; banner.b=1; } }
  if(fT>=0){ fT+=dt; if(fT>3.2) fT=-1; }
  dots.forEach(d=>d.age+=dt); rings.forEach(r=>r.t+=dt); rings=rings.filter(r=>r.t<r.max);
  shake*=Math.exp(-dt/shakeTau); if(banner){ banner.t+=dt; if(banner.t>banner.max) banner=null; }
  waves.forEach(w=>{ const c=4.2*Math.sqrt(seaDepth(w.x)); w.t+=dt; if(w.t>0.35) w.x+=w.dir*c*dt; if(w.dir<0&&w.x<=270){ if(!w.hit){ w.hit=true; floodT=0; } w.x=270; w.dec+=dt/1.1; } });
  waves=waves.filter(w=>w.x<W+70&&w.dec<1);
  if(floodT>=0){ floodT+=dt; if(floodT>3) floodT=-1; }
  // マグマ・火山
  VOL.forEach((vo,i)=>{ vo.acc+=dt; vo.dacc+=dt;
    if(vo.acc>vo.iv){ vo.acc=0; blobs.push({x:vo.sx+rnd(-7,7),y:vo.sy+rnd(-4,4),v:i,r:rnd(4,6.5),ph:rnd(0,6)}); }
    if(vo.dacc>0.4){ vo.dacc=0; const x0=vo.sx+rnd(8,34); drops.push({x0:x0,y0:slabTopY(x0)-2,x1:vo.sx+rnd(-6,6),y1:vo.sy+rnd(-4,6),t:0}); }
    const cy=contBase(vo.x);
    if(vo.er>=0){ vo.er+=dt;
      if(vo.er<2.6){ const n=Math.floor(dt*90+Math.random()); for(let k=0;k<n;k++) sparks.push({x:vo.x+rnd(-2,2),y:cy,vx:rnd(-30,30),vy:rnd(-105,-50),life:0}); }
      if(vo.er<3.2&&Math.random()<dt*15) puffs.push({x:vo.x+rnd(-3,3),y:cy-3,vx:rnd(5,17),vy:rnd(-46,-26),r:5,gr:10,life:0,max:3.4,c:'87,83,78',a:0.6});
      if(vo.er>3.9) vo.er=-1; }
    else { vo.stm+=dt; if(vo.stm>0.5){ vo.stm=0; puffs.push({x:vo.x+rnd(-2,2),y:cy-2,vx:rnd(2,7),vy:rnd(-17,-10),r:2.5,gr:3.2,life:0,max:2.4,c:'255,255,255',a:0.6}); } }
    if(vo.mg>=1) erupt(vo); });
  blobs.forEach(b=>{ const vo=VOL[b.v], dx=vo.chx-b.x, dy=vo.chy-b.y, l=Math.hypot(dx,dy); b.x+=dx/l*17*dt+Math.sin(rT*3+b.ph)*7*dt; b.y+=dy/l*17*dt; if(l<6){ b.dead=1; vo.mg+=vo.add; } });
  blobs=blobs.filter(b=>!b.dead); drops.forEach(d=>d.t+=dt/1.6); drops=drops.filter(d=>d.t<1);
  sparks.forEach(s=>{ s.vy+=135*dt; s.x+=s.vx*dt; s.y+=s.vy*dt; s.life+=dt; }); sparks=sparks.filter(s=>s.life<1.5&&s.y<SL+4);
  puffs.forEach(p=>{ p.x+=p.vx*dt; p.y+=p.vy*dt; p.vy*=(1-0.45*dt); p.r+=p.gr*dt; p.life+=dt; }); puffs=puffs.filter(p=>p.life<p.max);
}

function contPoly(){ const P=[[-14,YB],[-14,contBase(0)]];
  for(let x=0;x<=262;x+=2) P.push([x,contBase(x)]);
  const tn=pt(sT+Spx), Dx=tn.x-TIP0.x, Dy=tn.y-TIP0.y;
  for(let x=265;x<TIP0.x;x+=3){ const f=Math.pow((x-262)/(TIP0.x-262),2); P.push([x+Dx*f,contBase(x)+Dy*f]); }
  P.push([tn.x,tn.y]);
  for(let k=1;k<=12;k++){ const u=k/12, p=pt(sT+(sB-sT)*u+Spx*(1-u)); P.push([p.x,p.y]); }
  return P; }

function drawSub(){
  const strain=clamp(slip/LIM_HI,0,1), quake=phase==='quake';
  ctx.save(); ctx.beginPath(); ctx.rect(0,0,W,SH); ctx.clip();
  // 空
  let g=ctx.createLinearGradient(0,0,0,SL); g.addColorStop(0,'#bae6fd'); g.addColorStop(1,'#e0f2fe'); ctx.fillStyle=g; ctx.fillRect(0,0,W,SL+4);
  for(let k=0;k<3;k++){ const cx=((tA*(5+k*2)+k*230)%(W+140))-70, cy=58+k*23; ctx.fillStyle='rgba(255,255,255,.75)'; ctx.beginPath(); ctx.ellipse(cx,cy,26,8,0,0,PI2); ctx.ellipse(cx+16,cy-6,17,8,0,0,PI2); ctx.ellipse(cx-17,cy-3,14,6,0,0,PI2); ctx.fill(); }
  const sx=shake>0.15?Math.sin(tA*61)*shake:0, sy=shake>0.15?Math.cos(tA*47)*shake*0.7:0;
  ctx.translate(sx,sy);
  // マントル
  g=ctx.createLinearGradient(0,SL,0,SH); g.addColorStop(0,'#f8b76b'); g.addColorStop(1,'#dd6b2c'); ctx.fillStyle=g; ctx.fillRect(-12,SL,W+24,SH-SL+12);
  g=ctx.createRadialGradient(XRG,300,10,XRG,300,120); g.addColorStop(0,'rgba(254,240,138,.75)'); g.addColorStop(1,'rgba(254,240,138,0)'); ctx.fillStyle=g; ctx.fillRect(XRG-130,180,260,250);
  // 海
  const seaP=[]; for(let x=-12;x<=W+12;x+=4) seaP.push([x,SL-eta(x)-1.1*Math.sin(x*0.09+tA*1.8)-0.6*Math.sin(x*0.21-tA*1.3)]);
  const topN=seaP.length; for(let x=W+12;x>=-12;x-=6) seaP.push([x,(x<TIP0.x+8?contBase(Math.max(0,x))+32:oceanTopY(x)+8)]);
  g=ctx.createLinearGradient(0,SL-16,0,SL+80); g.addColorStop(0,'#38bdf8'); g.addColorStop(1,'#0369a1'); ctx.fillStyle=g; poly(seaP); ctx.fill();
  ctx.strokeStyle='#0369a1'; ctx.lineWidth=1.6; line(seaP.slice(0,topN)); ctx.stroke();
  // マントルの流れ
  flow(P1,mOff,'255,255,255'); flow(P1B,mOff,'255,255,255'); flow(P2,mOff*0.6,'255,255,255');
  // 海嶺の下のマグマ
  const crY=YF-bump(XRG);
  g=ctx.createLinearGradient(0,crY,0,372); g.addColorStop(0,'#ef4444'); g.addColorStop(1,'rgba(251,146,60,.25)'); ctx.fillStyle=g;
  ctx.beginPath(); ctx.moveTo(XRG-5,crY+4); ctx.quadraticCurveTo(XRG-34,318,XRG,374); ctx.quadraticCurveTo(XRG+34,318,XRG+5,crY+4); ctx.closePath(); ctx.fill();
  for(let k=0;k<6;k++){ const yy=366-((rT*24+k*27)%150), xx=XRG+Math.sin(k*2.1+rT*1.4)*9*Math.min(1,(yy-crY)/90); ctx.fillStyle='rgba(254,240,138,.9)'; ctx.beginPath(); ctx.arc(xx,yy,2+(k%3),0,PI2); ctx.fill(); }
  // 海洋プレート
  const top=[], bot=[], mid=[]; for(let s=-56;s<=SMAX;s+=5){ const p=pt(s); top.push([p.x,p.y]); bot.push(pb(s)); mid.push(pb(s,6/p.th)); }
  ctx.fillStyle='#6b7c93'; poly(top.concat(bot.slice().reverse())); ctx.fill();
  const SP=26, SPAN=Math.ceil((SMAX+10)/SP)*SP;
  ctx.fillStyle='rgba(15,23,42,.24)';
  for(let k=0;k<SPAN/SP;k++){ const s0=(k*SP+pOff)%SPAN;
    [1,-1].forEach(sg=>{ if(sg<0&&s0>60) return; const a=[], b=[]; for(let u=0;u<=10;u+=2.5){ const s=sg*(s0+u); if(s>SMAX) break; const p=pt(s); a.push([p.x,p.y]); b.push(pb(s)); } if(a.length>1){ poly(a.concat(b.reverse())); ctx.fill(); } }); }
  ctx.fillStyle='#46556b'; poly(top.concat(mid.slice().reverse())); ctx.fill();
  ctx.strokeStyle='#1e293b'; ctx.lineWidth=1.2; line(top); ctx.stroke(); line(bot); ctx.stroke();
  for(let i=0;i<2;i++){ const s=(i*150+70+pOff)%300; if(s<sT-8){ const p=pt(s); ctx.fillStyle='#46556b'; ctx.beginPath(); ctx.moveTo(p.x-9,p.y+1); ctx.quadraticCurveTo(p.x,p.y-13,p.x+9,p.y+1); ctx.closePath(); ctx.fill(); } }
  // 海嶺のてっぺん（マグマが出てくる）
  ctx.strokeStyle='#ef4444'; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(XRG,crY-1); ctx.lineTo(XRG,crY+13); ctx.stroke();
  g=ctx.createRadialGradient(XRG,crY,1,XRG,crY,11+2*Math.sin(rT*4)); g.addColorStop(0,'rgba(253,224,71,.95)'); g.addColorStop(1,'rgba(239,68,68,0)'); ctx.fillStyle=g; ctx.beginPath(); ctx.arc(XRG,crY,13,0,PI2); ctx.fill();
  for(let k=0;k<3;k++){ const u=((rT*0.5+k/3)%1); ctx.fillStyle='rgba(30,41,59,'+(0.5*(1-u))+')'; ctx.beginPath(); ctx.arc(XRG+Math.sin(k*3+rT)*3,crY-4-u*22,2+u*4,0,PI2); ctx.fill(); }
  // 陸のプレート
  const CP=contPoly(); g=ctx.createLinearGradient(0,90,0,YB); g.addColorStop(0,'#ead2a4'); g.addColorStop(1,'#b98d5a'); ctx.fillStyle=g; poly(CP); ctx.fill();
  const hot=quake?0:strain; if(hot>0.02){ const tn=pt(sT+Spx); g=ctx.createRadialGradient(tn.x-18,tn.y+6,4,tn.x-30,tn.y+12,95); g.addColorStop(0,'rgba(220,38,38,'+(0.5*hot)+')'); g.addColorStop(1,'rgba(220,38,38,0)'); ctx.save(); poly(CP); ctx.clip(); ctx.fillStyle=g; ctx.fillRect(240,140,160,170); ctx.restore(); }
  ctx.strokeStyle='#6b4f2a'; ctx.lineWidth=1.3; poly(CP); ctx.stroke();
  // ひずみの目印線（先のほうほど大きくずれる）
  { const tn=pt(sT+Spx), Dx=tn.x-TIP0.x, Dy=tn.y-TIP0.y; ctx.strokeStyle='rgba(120,53,15,'+(0.35+0.4*strain)+')'; ctx.lineWidth=1.1;
    for(let i=1;i<=5;i++){ const x=262+(TIP0.x-262)*i/6, f=Math.pow((x-262)/(TIP0.x-262),2), s=sOfX(x), u=clamp((s-sT)/(sB-sT),0,1), q=pt(s+Spx*(1-u)); ctx.beginPath(); ctx.moveTo(x+Dx*f,contBase(x)+Dy*f+1); ctx.lineTo(q.x,q.y-1); ctx.stroke(); } }
  // 陸地（緑）・火山
  ctx.strokeStyle='#4d7c0f'; ctx.lineWidth=3.2; ctx.lineJoin='round'; ctx.beginPath(); for(let x=62;x<=262;x+=2){ x===62?ctx.moveTo(x,contBase(x)+1):ctx.lineTo(x,contBase(x)+1); } ctx.stroke();
  VOL.forEach(vo=>{ const a=[], b=[]; for(let x=vo.x-vo.w;x<=vo.x+vo.w;x+=2){ a.push([x,contBase(x)]); b.push([x,contBase(x)+cone(x,vo)+1.5]); }
    g=ctx.createLinearGradient(vo.x-vo.w,0,vo.x+vo.w,0); g.addColorStop(0,'#8d7b6a'); g.addColorStop(0.5,'#a8957f'); g.addColorStop(1,'#75665a'); ctx.fillStyle=g; poly(a.concat(b.reverse())); ctx.fill();
    const cy=contBase(vo.x);
    // 火道とマグマだまり
    ctx.strokeStyle='rgba(220,38,38,.85)'; ctx.lineWidth=vo.er>=0?4:2.6; ctx.beginPath(); ctx.moveTo(vo.chx,vo.chy-vo.cry+2); ctx.lineTo(vo.x,cy+1); ctx.stroke();
    const pul=1+0.07*Math.sin(rT*3+vo.x)+0.12*vo.mg; g=ctx.createRadialGradient(vo.chx,vo.chy,1,vo.chx,vo.chy,vo.crx*pul); g.addColorStop(0,'#fde047'); g.addColorStop(0.45,'#f97316'); g.addColorStop(1,'#b91c1c'); ctx.fillStyle=g; ctx.beginPath(); ctx.ellipse(vo.chx,vo.chy,vo.crx*pul,vo.cry*pul,0,0,PI2); ctx.fill();
    if(vo.er>=0){ const u=Math.min(1,vo.er/1.5); ctx.strokeStyle='rgba(239,68,68,'+(vo.er>3?(3.9-vo.er)/0.9:1)+')'; ctx.lineWidth=3; ctx.lineCap='round'; ctx.beginPath(); for(let k=0;k<=10;k++){ const x=vo.x+2+k/10*u*vo.w*0.55; k?ctx.lineTo(x,contBase(x)+1):ctx.moveTo(x,contBase(x)+1); } ctx.stroke(); ctx.lineCap='butt';
      g=ctx.createRadialGradient(vo.x,cy,1,vo.x,cy,16); g.addColorStop(0,'rgba(253,224,71,.95)'); g.addColorStop(1,'rgba(239,68,68,0)'); ctx.fillStyle=g; ctx.beginPath(); ctx.arc(vo.x,cy,16,0,PI2); ctx.fill(); } });
  // 活断層
  { const fy=contBase(236.5), on=fT>=0&&fT<1.4; ctx.strokeStyle=on?'#facc15':'#b91c1c'; ctx.lineWidth=on?4.5:2.4; ctx.setLineDash(on?[]:[5,3]); ctx.beginPath(); ctx.moveTo(236,fy-1); ctx.lineTo(211,fy+47); ctx.stroke(); ctx.setLineDash([]);
    if(on){ arrow(228,fy+26,220,fy+10,'#854d0e',2,3.5); arrow(232,fy+34,240,fy+50,'#854d0e',2,3.5); } }
  // プレートの境目（固着域）
  { const a=[]; for(let k=0;k<=12;k++){ const u=k/12, p=pt(sT+(sB-sT)*u+Spx*(1-u)); a.push([p.x,p.y]); }
    const gl=strain>0.85&&!quake?0.5+0.5*Math.sin(tA*9):0; ctx.strokeStyle='rgba(220,38,38,'+(0.4+0.6*strain)+')'; ctx.lineWidth=3+2.5*strain+2*gl; ctx.lineCap='round'; line(a); ctx.stroke(); ctx.lineCap='butt'; }
  // 震源の点
  if(showDots){ const C=['#f97316','#7c3aed','#facc15'], S=['#7c2d12','#3b0764','#713f12'];
    dots.forEach(d=>{ ctx.fillStyle=C[d.t]; ctx.strokeStyle=S[d.t]; ctx.lineWidth=0.9; ctx.beginPath(); ctx.arc(d.x,d.y,2.7,0,PI2); ctx.fill(); ctx.stroke();
      if(d.age<0.55){ ctx.strokeStyle=C[d.t]; ctx.globalAlpha=1-d.age/0.55; ctx.lineWidth=1.6; ctx.beginPath(); ctx.arc(d.x,d.y,3+d.age*22,0,PI2); ctx.stroke(); ctx.globalAlpha=1; } }); }
  // 地震の波（地面の中だけ）
  if(rings.length){ ctx.save(); ctx.beginPath(); ctx.rect(-12,SL,W+24,SH); CP.forEach((p,i)=>{ i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1]); }); ctx.closePath(); ctx.clip();
    rings.forEach(r=>{ if(r.t<0) return; ctx.strokeStyle='rgba('+r.col+','+(0.9*(1-r.t/r.max))+')'; ctx.lineWidth=3; ctx.beginPath(); ctx.arc(r.x,r.y,6+r.t*r.sp,0,PI2); ctx.stroke(); }); ctx.restore();
    const r0=rings[0]; if(r0.t<1.2){ ctx.fillStyle='rgba(254,240,138,'+(1-Math.max(0,r0.t)/1.2)+')'; ctx.beginPath(); for(let k=0;k<16;k++){ const a=k/16*PI2, rad=k%2?6:15; ctx.lineTo(r0.x+Math.cos(a)*rad,r0.y+Math.sin(a)*rad); } ctx.closePath(); ctx.fill(); } }
  // とちゅう省略のしるし
  ctx.fillStyle='#f8fafc'; ctx.strokeStyle='#64748b'; ctx.lineWidth=1; { const a=[], b=[]; for(let y=156;y<=250;y+=4){ a.push([519+3*Math.sin(y/6),y]); b.push([526+3*Math.sin(y/6),y]); } poly(a.concat(b.slice().reverse())); ctx.fill(); line(a); ctx.stroke(); line(b); ctx.stroke(); }
  // 文字（動かないもの）
  tx('日本海',5,167,10,'#0c4a6e','left',true); tx('太平洋',452,177,11,'#0c4a6e','left',true);
  arrow(506,213,446,213,'#fff',2.6,5); tx('年に '+v+' cm',476,230,11,'#fff','center',true);
  tag('海洋プレート（太平洋プレート）',478,284,11,'#1e293b',null,'center');
  tx('大陸プレート',10,262,11.5,'#5b3a12','left',true); tx('（北アメリカプレート）',6,277,10.5,'#5b3a12','left',true);
  tx('マントル',548,352,13,'#7c2d12','center',true); tx('（ゆっくり対流する）',548,367,10,'#7c2d12','center',true);
  tag('マグマができる（深さ約100km）',180,340,10.5,'#b91c1c',null,'right');
  tx('マグマだまり',200,228,10,'#7f1d1d','left',true);
  tag('火山',140,82,10.5,'#7f1d1d',null,'center');
  tag('活断層',244,186,10.5,'#b91c1c',null,'left');
  { const m=pt(sT+(sB-sT)*0.5+Spx*0.5); ctx.strokeStyle='rgba(255,255,255,.9)'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.moveTo(m.x+2,m.y+2); ctx.lineTo(392,306); ctx.stroke(); ctx.fillStyle='#fff'; ctx.beginPath(); ctx.arc(m.x+2,m.y+2,2.5,0,PI2); ctx.fill();
    tag('くっついている所（ひずみがたまる）',388,322,10.5,'#b91c1c',null,'left'); }
  // 水・マグマ
  drops.forEach(d=>{ const x=d.x0+(d.x1-d.x0)*d.t, y=d.y0+(d.y1-d.y0)*d.t; ctx.fillStyle='rgba(56,189,248,'+(1-d.t)+')'; ctx.beginPath(); ctx.arc(x,y,2.2,0,PI2); ctx.fill(); });
  VOL.forEach(vo=>{ g=ctx.createRadialGradient(vo.sx,vo.sy,2,vo.sx,vo.sy,20+3*Math.sin(rT*2.5+vo.x)); g.addColorStop(0,'rgba(239,68,68,.6)'); g.addColorStop(1,'rgba(239,68,68,0)'); ctx.fillStyle=g; ctx.beginPath(); ctx.arc(vo.sx,vo.sy,24,0,PI2); ctx.fill(); });
  blobs.forEach(b=>{ g=ctx.createRadialGradient(b.x-1,b.y-1,0.5,b.x,b.y,b.r); g.addColorStop(0,'#fde047'); g.addColorStop(0.5,'#f97316'); g.addColorStop(1,'#dc2626'); ctx.fillStyle=g; ctx.beginPath(); ctx.arc(b.x,b.y,b.r*(1+0.12*Math.sin(rT*6+b.ph)),0,PI2); ctx.fill(); });
  // 津波が海岸にとどく
  if(floodT>=0){ const u=floodT<0.7?sm(floodT/0.7):Math.max(0,1-(floodT-0.7)/2.3); ctx.fillStyle='rgba(14,165,233,.8)'; ctx.beginPath(); ctx.moveTo(276,SL+2); for(let x=276;x>=262-24*u;x-=2){ ctx.lineTo(x,Math.min(SL,contBase(x))-7*u*sm((x-(262-24*u))/14)); } ctx.lineTo(262-24*u,contBase(262-24*u)); ctx.lineTo(262,SL+2); ctx.closePath(); ctx.fill(); }
  waves.forEach(w=>{ if(w.dir<0&&w.t>0.9&&!w.hit) tag('津波',w.x,SL-eta(w.x)-9,10.5,'#075985',null,'center'); if(w.dir>0&&w.t>1.2&&w.x<W-30) tag('津波',w.x,SL-eta(w.x)-9,10.5,'#075985',null,'center'); });
  if(floodT>=0&&floodT<2.4) tag('津波が海岸に',258,SL-22,10.5,'#075985',null,'center');
  // けむり・溶岩
  puffs.forEach(p=>{ ctx.fillStyle='rgba('+p.c+','+(p.a*(1-p.life/p.max))+')'; ctx.beginPath(); ctx.arc(p.x,p.y,p.r,0,PI2); ctx.fill(); });
  sparks.forEach(s=>{ ctx.fillStyle=s.life<0.5?'#fde047':'#ef4444'; ctx.beginPath(); ctx.arc(s.x,s.y,1.8,0,PI2); ctx.fill(); });
  VOL.forEach(vo=>{ if(vo.er>=0&&vo.er<3) tag('噴火',vo.x-30,contBase(vo.x)-8,10.5,'#b91c1c',null,'right'); });
  // 先の動きの矢印
  { const tn=pt(sT+Spx);
    if(quake&&qT<2.6){ arrow(tn.x-6,tn.y-10,tn.x+18,tn.y-36,'#dc2626',4,6); for(let k=0;k<3;k++){ const ax=318+k*16, ay=contBase(ax)-4-((qT*26)%8); arrow(ax,ay,ax,ay-13,'#fff',2,3.5); } }
    else if(!quake&&run){ const o=(rT*14)%10; arrow(tn.x+14-o*0.85,tn.y-24+o*0.53,tn.x-4-o*0.85,tn.y-12.6+o*0.53,'#fde047',2.6,4.5); }
    ctx.strokeStyle='rgba(51,65,85,.6)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(326,112); ctx.lineTo(tn.x-12,tn.y-16); ctx.stroke(); }
  ctx.restore();
  // ゆれない文字
  ctx.save(); ctx.beginPath(); ctx.rect(0,0,W,SH); ctx.clip();
  if(!banner){ tx('← 西（大陸側）',8,16,10.5,'#475569','left',true); tx('東（太平洋側）→',W-8,16,10.5,'#475569','right',true); }
  tag(quake?'スロー再生中':'前の地震から '+num(since)+' 年・ひずみ '+Math.round(strain*100)+'%',8,42,13,quake?'#b91c1c':'#0f172a',null,'left');
  tag(quake&&qT<2.6?'はね上がる！':'先が引きずりこまれる',318,108,10.5,quake&&qT<2.6?'#b91c1c':'#92400e',null,'center');
  tag('日本海溝',378,132,11,'#0c4a6e',null,'center'); ctx.strokeStyle='rgba(12,74,110,.7)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(378,138); ctx.lineTo(TIP0.x+6,TIP0.y-4); ctx.stroke();
  tag('海嶺：プレートが生まれる',W-6,132,11,'#b91c1c',null,'right'); ctx.strokeStyle='rgba(185,28,28,.7)'; ctx.beginPath(); ctx.moveTo(XRG,138); ctx.lineTo(XRG,YF-bump(XRG)-12); ctx.stroke();
  tx('（途中を省略）',523,148,9.5,'#475569','center',true);
  if(showDots){ ctx.fillStyle='rgba(255,255,255,.92)'; rr(404,50,230,54,8); ctx.fill();
    [['#f97316','プレートの境目の地震（海溝型）'],['#7c3aed','沈みこむプレートの中の地震'],['#facc15','内陸の浅い地震（活断層など）']].forEach((r,i)=>{ ctx.fillStyle=r[0]; ctx.strokeStyle='#475569'; ctx.lineWidth=0.8; ctx.beginPath(); ctx.arc(415,63+i*16,3.5,0,PI2); ctx.fill(); ctx.stroke(); tx(r[1],424,67+i*16,10.5,'#1e293b','left',true); }); }
  if(banner){ ctx.globalAlpha=Math.min(1,banner.t/0.2,(banner.max-banner.t)/0.4); tag(banner.txt,W/2,21,12.5,'#fff',banner.col,'center'); ctx.globalAlpha=1; }
  if(!run) tag('⏸ 一時停止中（▶ で再開）',W/2,SH-14,12,'#0e7490',null,'center');
  ctx.restore();
  panelSub(strain);
}
function panelBase(){ ctx.fillStyle='#fff'; ctx.fillRect(0,SH,W,H-SH); ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(0,SH+0.5); ctx.lineTo(W,SH+0.5); ctx.stroke(); }
function nextTxt(){ const lo=(LIM_LO-slip)*100/v, hi=(LIM_HI-slip)*100/v, r=x=>num(Math.round(x/10)*10); if(phase==='quake') return 'いま発生'; return lo<=5?'まもなく（'+r(Math.max(10,hi))+'年以内）':'あと約'+r(lo)+'〜'+r(hi)+'年'; }
function panelSub(strain){
  panelBase();
  const x0=12, x1=268, by=446, bh=20;
  tx('ひずみメーター',x0,438,12,'#0f172a','left',true); tx(Math.round(strain*100)+'%',x1,438,13,strain>0.85?'#b91c1c':'#0f172a','right',true);
  let g=ctx.createLinearGradient(x0,0,x1,0); g.addColorStop(0,'#22c55e'); g.addColorStop(0.55,'#facc15'); g.addColorStop(1,'#dc2626');
  ctx.fillStyle='#e2e8f0'; rr(x0,by,x1-x0,bh,6); ctx.fill(); ctx.save(); rr(x0,by,x1-x0,bh,6); ctx.clip(); ctx.fillStyle=g; ctx.fillRect(x0,by,(x1-x0)*strain,bh);
  const xl=x0+(x1-x0)*LIM_LO/LIM_HI; ctx.fillStyle='rgba(185,28,28,.22)'; ctx.fillRect(xl,by,x1-xl,bh); ctx.strokeStyle='#b91c1c'; ctx.lineWidth=1; for(let x=xl-20;x<x1;x+=5){ ctx.beginPath(); ctx.moveTo(Math.max(xl,x),by+bh-(Math.max(xl,x)-x)); ctx.lineTo(x+bh,by); ctx.stroke(); } ctx.restore();
  ctx.strokeStyle='#64748b'; ctx.lineWidth=1.2; rr(x0,by,x1-x0,bh,6); ctx.stroke(); tx('限界',x1-1,by+bh+11,9.5,'#b91c1c','right',true);
  tx('たまったずれ '+slip.toFixed(1)+' m',x0,490,12,'#0f172a','left',true); tx('（年に'+v+'cm × '+num(since)+'年）',x0+tw('たまったずれ '+slip.toFixed(1)+' m',12,true)+2,490,10.5,'#475569','left',false);
  tx('次の地震のめやす：'+nextTxt(),x0,509,12,'#0e7490','left',true);
  tx('海溝型地震 '+nq+'回 ／ 合計 '+num(years)+'年',x0,527,11,'#334155','left',true);
  tx('限界＝ずれが44〜48m（このモデルでの仮定）',x0,546,10,'#64748b','left',false);
  // のこぎり形のグラフ
  const cx0=316, cx1=628, cy0=534, cy1=448, span=4*4600/v, t0=Math.max(0,years-span*0.85), t1=t0+span, X=t=>cx0+(t-t0)/(t1-t0)*(cx1-cx0), Y=m=>cy0-m/50*(cy0-cy1);
  tx('たまったずれ（m）の変化と地震（★）',cx0-22,436,11,'#0f172a','left',true);
  ctx.fillStyle='rgba(185,28,28,.12)'; ctx.fillRect(cx0,Y(LIM_HI),cx1-cx0,Y(LIM_LO)-Y(LIM_HI)); tx('限界 44〜48m',cx1-2,Y(LIM_LO)+10,9,'#b91c1c','right',true);
  ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1; [0,25,50].forEach(m=>{ ctx.beginPath(); ctx.moveTo(cx0,Y(m)); ctx.lineTo(cx1,Y(m)); ctx.stroke(); tx(m+'',cx0-4,Y(m)+3,9.5,'#64748b','right',false); });
  let stp=100; [200,500,1000,2000,5000].forEach(q=>{ if(span/stp>5) stp=q; });
  for(let t=Math.ceil(t0/stp)*stp;t<=t1;t+=stp){ ctx.strokeStyle='#e2e8f0'; ctx.beginPath(); ctx.moveTo(X(t),cy0); ctx.lineTo(X(t),cy1); ctx.stroke(); tx(num(t)+'年',X(t),cy0+13,9.5,'#64748b','center',false); }
  ctx.save(); ctx.beginPath(); ctx.rect(cx0,cy1-12,cx1-cx0,cy0-cy1+13); ctx.clip(); ctx.strokeStyle='#0e7490'; ctx.lineWidth=2.2; ctx.lineJoin='round'; ctx.beginPath(); let first=true;
  hist.forEach(h=>{ if(h.y1<t0) return; if(first){ ctx.moveTo(X(h.y0),Y(0)); first=false; } else ctx.lineTo(X(h.y0),Y(0)); ctx.lineTo(X(h.y1),Y(h.s)); ctx.lineTo(X(h.y1),Y(0)); });
  if(first) ctx.moveTo(X(years-since),Y(0)); else ctx.lineTo(X(years-since),Y(0)); ctx.lineTo(X(years),Y(slip)); ctx.stroke();
  hist.forEach(h=>{ if(h.y1>=t0) tx('★',X(h.y1),Y(h.s)-1,11,'#dc2626','center',true); });
  ctx.fillStyle='#0e7490'; ctx.beginPath(); ctx.arc(X(years),Y(slip),3.5,0,PI2); ctx.fill(); ctx.restore();
  ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.moveTo(cx0,cy1-6); ctx.lineTo(cx0,cy0); ctx.lineTo(cx1,cy0); ctx.stroke();
}

// ================= ② 海嶺 =================
const RC=320, RSL=110;
const ry=x=>236-58*Math.exp(-Math.pow((x-RC)/85,2))+7*Math.exp(-Math.pow((x-RC)/9,2));
const rth=x=>12+46*(1-Math.exp(-Math.abs(x-RC)/150));
let rYears=0, rOff=0, rDots=[], rPuffs=[], rAcc=0, rPAcc=0, rBurst=-1;
const RF=sg=>[[RC+sg*20,416],[RC+sg*22,346],[RC+sg*60,296],[RC+sg*150,300],[RC+sg*312,320]];
function tickRidge(dt){ if(!run) return; rT+=dt; rYears+=yps*5000*dt; rOff+=v*yps*0.03*dt; mOff+=v*yps*0.03*dt;
  rAcc+=dt*1.3; while(rAcc>1){ rAcc-=1; const x=clamp(RC+randn()*30,RC-90,RC+90); rDots.push({x:x,y:ry(x)+rnd(6,26),age:0}); }
  rPAcc+=dt; if(rPAcc>(rBurst>=0?0.07:0.4)){ rPAcc=0; rPuffs.push({x:RC+rnd(-5,5),y:ry(RC)-2,vx:rnd(-5,5),vy:-rnd(12,26),r:2.5,gr:5,life:0,max:2.3,c:'30,41,59',a:0.55}); }
  if(rBurst>=0){ rBurst+=dt; if(rBurst>2) rBurst=-1; }
  rDots.forEach(d=>d.age+=dt); rDots=rDots.filter(d=>d.age<5);
  rPuffs.forEach(p=>{ p.x+=p.vx*dt; p.y+=p.vy*dt; p.r+=p.gr*dt; p.life+=dt; }); rPuffs=rPuffs.filter(p=>p.life<p.max&&p.y>RSL+4); }
const mix=(a,b,t)=>'rgb('+Math.round(a[0]+(b[0]-a[0])*t)+','+Math.round(a[1]+(b[1]-a[1])*t)+','+Math.round(a[2]+(b[2]-a[2])*t)+')';
function drawRidge(){
  ctx.save(); ctx.beginPath(); ctx.rect(0,0,W,SH); ctx.clip();
  let g=ctx.createLinearGradient(0,0,0,RSL); g.addColorStop(0,'#bae6fd'); g.addColorStop(1,'#e0f2fe'); ctx.fillStyle=g; ctx.fillRect(0,0,W,RSL+4);
  g=ctx.createLinearGradient(0,RSL,0,SH); g.addColorStop(0,'#f8b76b'); g.addColorStop(1,'#dd6b2c'); ctx.fillStyle=g; ctx.fillRect(0,RSL,W,SH-RSL);
  g=ctx.createRadialGradient(RC,345,10,RC,345,180); g.addColorStop(0,'rgba(254,240,138,.85)'); g.addColorStop(1,'rgba(254,240,138,0)'); ctx.fillStyle=g; ctx.fillRect(RC-190,170,380,260);
  // 海
  const sp=[]; for(let x=0;x<=W;x+=4) sp.push([x,RSL-1.1*Math.sin(x*0.09+tA*1.8)-0.6*Math.sin(x*0.21-tA*1.3)]); for(let x=W;x>=0;x-=6) sp.push([x,ry(x)+8]);
  g=ctx.createLinearGradient(0,RSL,0,RSL+130); g.addColorStop(0,'#7dd3fc'); g.addColorStop(1,'#075985'); ctx.fillStyle=g; poly(sp); ctx.fill();
  flow(RF(-1),mOff,'255,255,255'); flow(RF(1),mOff,'255,255,255');
  // マグマ
  const cy=ry(RC); g=ctx.createLinearGradient(0,cy,0,356); g.addColorStop(0,'#ef4444'); g.addColorStop(1,'rgba(251,146,60,.2)'); ctx.fillStyle=g;
  ctx.beginPath(); ctx.moveTo(RC-6,cy+4); ctx.quadraticCurveTo(RC-44,300,RC,360); ctx.quadraticCurveTo(RC+44,300,RC+6,cy+4); ctx.closePath(); ctx.fill();
  // プレート（新しいほど赤く、古いほど灰色に）
  for(let x=0;x<W;x+=4){ const d=Math.abs(x+2-RC); ctx.fillStyle=d<4?'#f97316':mix([226,92,70],[107,124,147],sm(d/150)); ctx.beginPath(); ctx.moveTo(x,ry(x)); ctx.lineTo(x+4.6,ry(x+4.6)); ctx.lineTo(x+4.6,ry(x+4.6)+rth(x+4.6)); ctx.lineTo(x,ry(x)+rth(x)); ctx.closePath(); ctx.fill(); }
  for(let k=0;k<13;k++){ const d=(k*28+rOff)%364; [-1,1].forEach(sg=>{ const a=[], b=[]; for(let u=0;u<=9;u+=3){ const x=RC+sg*(d+u); a.push([x,ry(x)]); b.push([x,ry(x)+rth(x)]); } ctx.fillStyle='rgba(15,23,42,'+(0.22*Math.min(1,d/24))+')'; poly(a.concat(b.reverse())); ctx.fill(); }); }
  ctx.strokeStyle='#1e293b'; ctx.lineWidth=1.2; ctx.beginPath(); for(let x=0;x<=W;x+=4){ x?ctx.lineTo(x,ry(x)):ctx.moveTo(x,ry(x)); } ctx.stroke(); ctx.beginPath(); for(let x=0;x<=W;x+=4){ x?ctx.lineTo(x,ry(x)+rth(x)):ctx.moveTo(x,ry(x)+rth(x)); } ctx.stroke();
  for(let k=0;k<8;k++){ const yy=352-((rT*26+k*23)%(352-cy-6)), xx=RC+Math.sin(k*2.1+rT*1.4)*12*Math.min(1,(yy-cy)/70); ctx.fillStyle='rgba(254,240,138,.92)'; ctx.beginPath(); ctx.arc(xx,yy,2+(k%3),0,PI2); ctx.fill(); }
  const gr=14+3*Math.sin(rT*4)+(rBurst>=0?10:0); g=ctx.createRadialGradient(RC,cy,1,RC,cy,gr); g.addColorStop(0,'rgba(253,224,71,.95)'); g.addColorStop(1,'rgba(239,68,68,0)'); ctx.fillStyle=g; ctx.beginPath(); ctx.arc(RC,cy,gr,0,PI2); ctx.fill();
  rPuffs.forEach(p=>{ ctx.fillStyle='rgba('+p.c+','+(p.a*(1-p.life/p.max))+')'; ctx.beginPath(); ctx.arc(p.x,p.y,p.r,0,PI2); ctx.fill(); });
  if(showDots) rDots.forEach(d=>{ ctx.globalAlpha=Math.min(1,(5-d.age)/1.5); ctx.fillStyle='#f97316'; ctx.strokeStyle='#7c2d12'; ctx.lineWidth=0.9; ctx.beginPath(); ctx.arc(d.x,d.y,2.5,0,PI2); ctx.fill(); ctx.stroke(); if(d.age<0.5){ ctx.globalAlpha=1-d.age/0.5; ctx.strokeStyle='#f97316'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.arc(d.x,d.y,3+d.age*20,0,PI2); ctx.stroke(); } ctx.globalAlpha=1; });
  // 文字
  arrow(196,251,120,251,'#fff',3,6); tx('年に '+v+' cm',158,269,11.5,'#fff','center',true);
  arrow(444,251,520,251,'#fff',3,6); tx('年に '+v+' cm',482,269,11.5,'#fff','center',true);
  tag('海嶺（海底の山脈）',RC,92,12,'#b91c1c',null,'center'); ctx.strokeStyle='rgba(185,28,28,.7)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(RC,98); ctx.lineTo(RC,cy-14); ctx.stroke();
  tag('新しい海底',RC-62,168,10.5,'#b91c1c',null,'right'); tag('古い海底',40,214,10.5,'#334155',null,'left'); tag('古い海底',W-40,214,10.5,'#334155',null,'right');
  tag('マグマが上がってきて、新しいプレートになる',RC,386,11,'#b91c1c',null,'center');
  tx('マントル',70,372,13,'#7c2d12','center',true); tx('（ゆっくり対流する）',70,387,10,'#7c2d12','center',true);
  tx('海洋プレート',70,300,11,'#fff','center',true); tx('海洋プレート',W-70,300,11,'#fff','center',true);
  if(showDots) tag('● 浅い地震（規模は比較的小さい）',RC+150,152,10,'#9a3412',null,'center');
  tx('← 広がる',RC-150,136,11,'#0c4a6e','center',true); tx('広がる →',RC+150,136,11,'#0c4a6e','center',true);
  tag('経過 約'+num(rYears/10000)+'万年',8,26,13,'#0f172a',null,'left');
  if(!run) tag('⏸ 一時停止中（▶ で再開）',W/2,SH-14,12,'#0e7490',null,'center');
  ctx.restore();
  panelBase();
  tx('海底の年代（プレートができてからの時間）',14,440,12,'#0f172a','left',true);
  const bx0=14, bx1=300, byy=452; for(let x=bx0;x<bx1;x+=3){ const d=Math.abs(x-(bx0+bx1)/2)/((bx1-bx0)/2); ctx.fillStyle=mix([226,92,70],[107,124,147],sm(d*1.25)); ctx.fillRect(x,byy,3.4,18); }
  ctx.strokeStyle='#64748b'; ctx.lineWidth=1; ctx.strokeRect(bx0,byy,bx1-bx0,18);
  tx('古い',bx0,byy+32,10.5,'#334155','left',true); tx('新しい（海嶺）',(bx0+bx1)/2,byy+32,10.5,'#b91c1c','center',true); tx('古い',bx1,byy+32,10.5,'#334155','right',true);
  tx('海底は海嶺に近いほど新しく、海溝に近いほど古い。',14,508,11,'#334155','left',false);
  tx('海洋プレートの年代は、古いものでも2億年ほど。',14,525,11,'#334155','left',false);
  tx('図は高さの方向を大きく誇張しています。',14,545,10,'#64748b','left',false);
  const km=v*rYears/100000;
  tx('片側のプレートが動いた距離',330,440,12,'#0f172a','left',true);
  tx('約 '+num(km)+' km',330,468,22,'#0e7490','left',true); tx('（年に'+v+'cm × 約'+num(rYears/10000)+'万年）',330,486,10.5,'#475569','left',false);
  tx('年に'+v+'cmでも、100万年で '+(v*10)+' km 動く。',330,510,11.5,'#0f172a','left',true);
  tx('太平洋プレートにのるハワイは、年に約8cm日本に近づく。',330,528,10.5,'#475569','left',false);
}

// ================= ③ 日本付近の4枚のプレート（平面の模式図） =================
// 経度・緯度（およその値）を画面の位置に直す。左上が 東経121度・北緯46.4度
const MXY=p=>[(p[0]-121)*17,(46.4-p[1])*20.2], PJ=a=>a.map(MXY);
const T1=PJ([[155.3,46.7],[153.9,46.0],[152.4,45.2],[150.6,44.2],[148.9,43.2],[147.3,42.4],[146.0,41.7],[145.0,41.0],[144.5,40.2],[144.2,39.2],[144.05,38.2],[143.8,37.3],[143.2,36.3],[142.6,35.4],[142.0,34.3]]);
const T2=PJ([[142.0,34.3],[141.9,33.2],[142.1,32.1],[142.4,31.0],[142.8,30.0],[143.1,29.0],[143.3,28.0],[143.4,27.0],[143.5,26.0],[143.6,25.3]]);
const SG=PJ([[142.0,34.3],[141.2,34.42],[140.5,34.52],[140.0,34.64],[139.62,34.88],[139.35,35.1],[139.17,35.27],[139.0,35.36],[138.8,35.3],[138.62,35.14]]);
const SGS=SG.slice(0,7), SGL=SG.slice(6);   // 海の部分／陸の上を通る部分
const NK=PJ([[138.62,35.14],[138.58,34.8],[138.45,34.4],[138.2,34.0],[137.6,33.6],[136.9,33.25],[136.2,32.95],[135.5,32.65],[134.7,32.3],[134.0,32.0],[133.3,31.65],[132.8,31.2],[132.45,30.6],[132.1,29.9],[131.6,29.0],[131.0,28.1],[130.3,27.2],[129.6,26.3],[129.0,25.6],[128.7,25.3]]);
const BD=PJ([[141.2,46.7],[140.8,45.6],[140.2,44.6],[139.6,43.6],[139.15,42.6],[139.0,41.5],[138.9,40.5],[138.6,39.3],[138.15,38.6],[137.95,37.9],[137.87,37.04],[137.9,36.6],[138.0,36.2],[138.12,36.0],[138.35,35.65],[138.5,35.35],[138.62,35.14]]);
const rev=a=>a.slice().reverse();
const PAC=[[W+12,-12],[T1[0][0],-12]].concat(T1,T2.slice(1),[[T2[T2.length-1][0],SH+12],[W+12,SH+12]]);
const PHS=rev(SG).concat(T2.slice(1),[[T2[T2.length-1][0],SH+12],[NK[NK.length-1][0],SH+12]],rev(NK).slice(0,-1));
const NAM=[[BD[0][0],-12]].concat(BD,rev(SG).slice(1),rev(T1).slice(1),[[T1[0][0],-12]]);
const EUR=[[-12,-12],[BD[0][0],-12]].concat(BD,NK.slice(1),[[NK[NK.length-1][0],SH+12],[-12,SH+12]]);
// 陸地（海岸線のおよその経度・緯度を時計回りにならべたもの）
const LAND=[
 // 北海道
 [[140.20,41.40],[140.43,41.53],[140.55,41.70],[140.68,41.82],[140.72,41.75],[140.97,41.71],[141.19,41.81],[141.12,41.93],[140.85,42.03],[140.58,42.10],[140.30,42.24],[140.35,42.50],[140.70,42.58],[140.88,42.46],[141.00,42.30],[141.12,42.41],[141.35,42.55],[141.62,42.63],[141.93,42.56],[142.10,42.47],[142.38,42.32],[142.78,42.15],[143.00,42.08],[143.25,41.93],[143.33,42.28],[143.45,42.52],[143.68,42.70],[144.05,42.94],[144.38,42.98],[144.85,43.03],[145.13,43.07],[145.52,43.17],[145.82,43.39],[145.55,43.34],[145.30,43.32],[145.27,43.45],[145.25,43.62],[145.12,43.68],[145.18,44.00],[145.33,44.34],[145.00,44.07],[144.67,43.92],[144.30,44.02],[144.25,44.10],[143.90,44.15],[143.60,44.24],[143.36,44.36],[143.12,44.48],[142.96,44.59],[142.58,44.93],[142.36,45.13],[142.11,45.33],[141.94,45.52],[141.75,45.40],[141.64,45.45],[141.63,45.25],[141.73,44.90],[141.79,44.70],[141.70,44.38],[141.64,43.95],[141.50,43.85],[141.33,43.72],[141.40,43.55],[141.38,43.30],[141.28,43.17],[141.02,43.22],[140.78,43.20],[140.50,43.37],[140.34,43.33],[140.42,43.15],[140.52,42.98],[140.25,42.80],[140.03,42.68],[139.85,42.45],[139.78,42.25],[139.98,42.12],[140.13,42.00],[140.12,41.85],[140.02,41.62],[140.10,41.43]],
 // 本州
 [[140.91,41.55],[141.16,41.41],[141.46,41.43],[141.43,41.20],[141.40,40.95],[141.42,40.68],[141.55,40.53],[141.72,40.40],[141.82,40.19],[141.93,40.00],[141.97,39.80],[142.06,39.55],[141.95,39.42],[141.92,39.25],[141.80,39.03],[141.65,38.88],[141.50,38.68],[141.50,38.45],[141.57,38.28],[141.38,38.38],[141.25,38.42],[141.08,38.37],[141.00,38.25],[140.93,38.03],[140.96,37.83],[141.03,37.50],[141.03,37.30],[140.98,37.00],[140.85,36.90],[140.75,36.78],[140.65,36.58],[140.60,36.32],[140.62,36.10],[140.72,35.90],[140.87,35.71],[140.65,35.69],[140.48,35.55],[140.39,35.37],[140.40,35.25],[140.30,35.13],[140.10,35.08],[139.96,34.95],[139.87,34.90],[139.77,34.97],[139.85,35.03],[139.83,35.15],[139.80,35.31],[139.92,35.40],[140.05,35.55],[140.03,35.65],[139.90,35.67],[139.78,35.60],[139.72,35.50],[139.65,35.40],[139.70,35.27],[139.68,35.14],[139.62,35.14],[139.58,35.27],[139.48,35.31],[139.30,35.31],[139.16,35.25],[139.15,35.13],[139.08,35.05],[139.13,34.93],[139.05,34.78],[138.95,34.66],[138.85,34.60],[138.76,34.72],[138.78,34.90],[138.78,35.02],[138.87,35.09],[138.70,35.13],[138.55,35.05],[138.50,34.98],[138.38,34.92],[138.32,34.83],[138.23,34.60],[138.05,34.63],[137.80,34.65],[137.55,34.67],[137.25,34.61],[137.02,34.58],[137.15,34.66],[137.30,34.70],[137.32,34.77],[137.22,34.82],[137.05,34.78],[136.98,34.88],[136.97,34.70],[136.83,34.88],[136.85,35.05],[136.72,35.03],[136.65,34.95],[136.53,34.72],[136.57,34.60],[136.75,34.52],[136.90,34.48],[136.90,34.28],[136.75,34.27],[136.55,34.25],[136.33,34.20],[136.22,34.07],[136.10,33.88],[136.00,33.72],[135.95,33.62],[135.76,33.44],[135.62,33.50],[135.48,33.55],[135.34,33.68],[135.38,33.74],[135.25,33.80],[135.07,33.88],[135.12,34.00],[135.10,34.10],[135.15,34.22],[135.07,34.27],[135.20,34.33],[135.33,34.43],[135.43,34.57],[135.42,34.67],[135.33,34.71],[135.18,34.68],[134.98,34.64],[134.82,34.72],[134.65,34.77],[134.47,34.75],[134.38,34.73],[134.27,34.72],[134.15,34.62],[133.98,34.58],[133.85,34.45],[133.72,34.50],[133.50,34.47],[133.38,34.43],[133.20,34.40],[133.08,34.37],[132.92,34.32],[132.80,34.30],[132.57,34.22],[132.47,34.36],[132.32,34.33],[132.23,34.22],[132.23,34.10],[132.13,33.95],[132.10,33.83],[131.93,33.95],[131.80,34.03],[131.57,34.02],[131.40,34.00],[131.25,33.93],[131.15,33.97],[131.02,34.02],[130.93,33.95],
  [130.87,34.10],[130.87,34.35],[131.00,34.44],[131.18,34.38],[131.40,34.43],[131.60,34.64],[131.83,34.69],[132.08,34.90],[132.22,35.02],[132.48,35.21],[132.66,35.38],[132.63,35.44],[132.80,35.50],[133.05,35.57],[133.32,35.57],[133.25,35.50],[133.35,35.46],[133.55,35.53],[133.85,35.52],[134.23,35.54],[134.45,35.63],[134.63,35.66],[134.85,35.67],[135.05,35.72],[135.22,35.78],[135.30,35.68],[135.20,35.55],[135.38,35.50],[135.55,35.52],[135.75,35.50],[135.85,35.62],[135.98,35.62],[136.07,35.66],[136.00,35.78],[135.97,35.98],[136.13,36.22],[136.32,36.35],[136.58,36.60],[136.70,36.80],[136.75,36.92],[136.70,37.13],[136.73,37.32],[136.90,37.40],[137.10,37.48],[137.33,37.53],[137.28,37.42],[137.18,37.30],[137.02,37.22],[136.92,37.20],[137.03,37.13],[136.98,37.05],[137.00,36.86],[137.07,36.80],[137.22,36.77],[137.40,36.83],[137.45,36.93],[137.60,36.98],[137.87,37.04],[138.10,37.13],[138.25,37.18],[138.55,37.37],[138.70,37.54],[138.82,37.80],[139.06,37.95],[139.28,38.07],[139.45,38.23],[139.53,38.47],[139.60,38.62],[139.73,38.75],[139.83,38.92],[139.90,39.21],[140.03,39.38],[140.05,39.72],[139.97,39.85],[139.85,39.87],[139.72,39.88],[139.70,40.00],[139.87,39.98],[140.00,40.03],[140.00,40.22],[139.93,40.38],[139.85,40.60],[139.93,40.65],[140.20,40.78],[140.28,41.00],[140.30,41.13],[140.35,41.26],[140.48,41.20],[140.55,41.23],[140.65,41.15],[140.65,41.03],[140.70,40.90],[140.75,40.83],[140.87,40.90],[140.87,41.00],[140.97,40.93],[141.13,40.87],[141.25,40.95],[141.25,41.10],[141.20,41.28],[141.05,41.20],[140.82,41.13],[140.78,41.22],[140.80,41.33],[140.85,41.47]],
 // 四国
 [[132.02,33.34],[132.22,33.43],[132.42,33.52],[132.50,33.63],[132.68,33.75],[132.70,33.87],[132.78,33.98],[132.92,34.12],[133.02,34.06],[133.17,33.93],[133.30,33.97],[133.55,34.00],[133.65,34.12],[133.58,34.25],[133.75,34.28],[133.87,34.33],[134.05,34.35],[134.15,34.39],[134.20,34.32],[134.37,34.25],[134.55,34.22],[134.65,34.23],[134.60,34.08],[134.62,33.98],[134.70,33.90],[134.75,33.83],[134.55,33.73],[134.40,33.66],[134.30,33.55],[134.22,33.40],[134.18,33.25],[134.05,33.40],[133.90,33.50],[133.72,33.53],[133.55,33.50],[133.40,33.45],[133.28,33.37],[133.22,33.20],[133.10,33.08],[132.97,32.92],[132.97,32.78],[133.02,32.72],[132.87,32.77],[132.65,32.77],[132.72,32.92],[132.55,32.97],[132.48,33.10],[132.55,33.22],[132.43,33.33],[132.43,33.45],[132.22,33.38]],
 // 九州
 [[130.97,33.95],[131.00,33.80],[131.05,33.70],[131.18,33.61],[131.35,33.57],[131.50,33.62],[131.62,33.68],[131.73,33.58],[131.68,33.45],[131.52,33.35],[131.50,33.27],[131.65,33.25],[131.90,33.26],[131.82,33.12],[131.90,33.03],[131.93,32.95],[132.08,32.93],[131.92,32.80],[131.75,32.65],[131.68,32.55],[131.63,32.40],[131.57,32.22],[131.50,32.03],[131.45,31.88],[131.45,31.75],[131.40,31.60],[131.35,31.37],[131.20,31.42],[131.10,31.47],[131.05,31.35],[131.08,31.25],[130.90,31.10],[130.67,31.00],[130.78,31.20],[130.80,31.38],[130.72,31.52],[130.75,31.68],[130.62,31.72],[130.55,31.58],[130.57,31.40],[130.63,31.23],[130.57,31.16],[130.43,31.25],[130.28,31.27],[130.12,31.42],[130.30,31.55],[130.27,31.72],[130.20,31.85],[130.18,32.03],[130.35,32.12],[130.42,32.25],[130.52,32.40],[130.60,32.52],[130.50,32.62],[130.62,32.70],[130.58,32.82],[130.48,32.95],[130.42,33.03],[130.35,33.13],[130.25,33.17],[130.15,33.10],[130.22,32.97],[130.12,32.87],[130.28,32.87],[130.37,32.77],[130.30,32.65],[130.18,32.60],[130.18,32.73],[130.05,32.76],[129.92,32.70],[129.75,32.57],[129.80,32.72],[129.72,32.82],[129.63,32.95],[129.68,33.10],[129.58,33.22],[129.57,33.37],[129.75,33.37],[129.87,33.55],[129.97,33.47],[130.10,33.60],[130.22,33.60],[130.38,33.60],[130.38,33.68],[130.52,33.87],[130.68,33.90],[130.82,33.94]],
 // 天草・佐渡・淡路・対馬・種子島・奄美大島・沖縄本島
 [[130.00,32.55],[130.20,32.52],[130.43,32.56],[130.35,32.40],[130.20,32.30],[130.03,32.20],[129.98,32.35]],
 [[138.51,38.33],[138.50,38.15],[138.45,38.07],[138.57,38.05],[138.53,37.90],[138.30,37.80],[138.20,37.83],[138.32,37.97],[138.22,38.03],[138.28,38.20]],
 [[135.02,34.61],[134.95,34.42],[134.93,34.27],[134.75,34.19],[134.66,34.22],[134.72,34.35],[134.80,34.47],[134.93,34.58]],
 [[129.47,34.70],[129.42,34.40],[129.33,34.15],[129.20,34.12],[129.20,34.35],[129.30,34.62]],
 [[131.07,30.83],[131.05,30.55],[130.95,30.35],[130.87,30.40],[130.97,30.70]],
 [[129.72,28.52],[129.68,28.33],[129.42,28.15],[129.25,28.07],[129.15,28.25],[129.35,28.38],[129.55,28.48]],
 [[128.26,26.87],[128.28,26.65],[128.05,26.52],[127.93,26.45],[127.95,26.30],[127.82,26.25],[127.83,26.17],[127.67,26.08],[127.65,26.22],[127.72,26.44],[127.85,26.50],[127.97,26.59],[127.88,26.71],[127.98,26.70],[128.15,26.78]],
 // 国後・択捉・サハリン南部の2つの岬・済州島
 [[145.45,43.78],[145.60,43.72],[145.85,43.95],[146.15,44.15],[146.45,44.33],[146.58,44.50],[146.35,44.45],[146.00,44.35],[145.75,44.20],[145.55,44.00]],
 [[146.87,44.43],[147.20,44.60],[147.60,44.75],[148.00,45.00],[148.50,45.25],[148.88,45.50],[148.60,45.50],[148.10,45.30],[147.70,45.15],[147.30,44.95],[147.00,44.75]],
 [[141.80,46.80],[141.90,46.30],[142.08,45.90],[142.30,46.15],[142.45,46.80]],
 [[143.20,46.80],[143.40,46.30],[143.42,46.03],[143.58,46.30],[143.60,46.80]],
 [[126.15,33.30],[126.30,33.20],[126.60,33.23],[126.90,33.38],[126.90,33.52],[126.60,33.55],[126.30,33.47]],
 // 大陸（沿海州〜朝鮮半島〜遼東半島〜山東半島〜長江の河口あたり）
 [[119,48.9],[119,49],[119.1,49],[138.5,49],[138.6,49],[138.6,48.9],[138.25,46.5],[137.7,45.8],[136.8,45.0],[136.2,44.5],[135.6,44.0],[135.0,43.5],[134.2,43.1],[133.2,42.75],[132.9,42.8],[132.4,43.15],[132.05,43.1],[131.75,43.3],[131.5,42.9],[130.85,42.6],[130.7,42.3],[130.3,42.2],[130.0,41.9],[129.8,41.5],[129.75,40.9],[129.3,40.65],[128.6,40.2],[127.9,39.9],[127.55,39.75],[127.45,39.3],[127.6,39.1],[128.1,38.8],[128.45,38.45],[128.75,38.0],[129.1,37.6],[129.4,37.1],[129.45,36.6],[129.4,36.1],[129.57,36.05],[129.45,35.6],[129.25,35.25],[129.0,35.08],[128.6,35.05],[128.4,34.85],[127.9,34.85],[127.7,34.65],[127.3,34.55],[126.9,34.4],[126.5,34.3],[126.2,34.5],[126.35,34.85],[126.4,35.3],[126.55,35.7],[126.6,36.0],[126.45,36.3],[126.15,36.75],[126.5,36.95],[126.8,37.0],[126.6,37.4],[126.2,37.75],[125.7,37.95],[125.2,37.85],[124.7,38.1],[125.0,38.55],[125.2,38.75],[125.1,39.2],[124.7,39.55],[124.3,39.85],[123.6,39.75],[123.0,39.55],[122.3,39.2],[121.7,38.95],[121.2,38.75],[121.1,39.0],[121.4,39.4],[121.6,39.8],[120.5,40.2],[119,40.5],[119,37.8],[120.7,37.75],[121.4,37.55],[122.1,37.5],[122.7,37.4],[122.5,37.0],[122.2,36.9],[121.6,36.75],[120.9,36.5],[120.4,36.1],[119.5,35.5],[119,34.5],[119,32.5],[120.9,32.5],[121.6,32.0],[121.9,31.7],[121.9,31.2],[121.95,30.9],[121.5,30.7],[120.8,30.5],[121.3,30.2],[121.9,29.9],[121.95,29.3],[121.6,28.8],[121.6,28.3],[121.1,27.9],[120.6,27.4],[120.2,26.9],[119.7,26.3],[119,25.5]]
].map(PJ);
// 小さな島（点で表す）: [経度, 緯度, 半径px]
const ISL=[[141.24,45.18,2.4],[141.03,45.40,1.7],[139.47,42.15,2],[146.75,43.80,2],[146.15,43.50,1.2],[133.33,36.25,2.3],[133.05,36.08,1.7],[129.72,33.78,2],[128.75,32.70,2.4],[129.05,32.95,2],[129.85,31.80,1.4],[130.52,30.34,2.7],[130.20,30.46,1.1],[129.92,29.97,1.1],[129.87,29.85,1.2],[129.71,29.64,1.2],[129.60,29.46,1],[129.20,29.15,1],[129.97,28.32,1.5],[128.95,27.78,2.4],[128.62,27.37,1.7],[128.43,27.04,1.2],[127.95,27.03,1.1],[126.80,26.35,1.7],[127.33,26.20,1.1],[139.40,34.74,1.8],[139.26,34.37,1.1],[139.14,34.21,1.1],[139.52,34.08,1.4],[139.60,33.87,1],[139.79,33.11,1.5],[139.77,32.46,0.9],[140.30,30.48,0.9],[142.20,27.08,1.3],[142.15,26.65,1.1],[130.87,37.50,1.3],[131.25,25.85,1.1]].map(p=>{ const q=MXY(p); return [q[0],q[1],p[2]]; });
// 火山フロントにならぶおもな活火山（およその位置）
const VF=PJ([[145.16,44.13],[144.01,43.39],[142.69,43.42],[141.38,42.69],[140.84,42.54],[140.68,42.06],[141.17,41.80],[141.12,41.28],[140.88,40.66],[141.00,39.85],[140.79,38.96],[140.44,38.14],[140.24,37.74],[139.96,37.12],[139.38,36.80],[138.52,36.41],[138.73,35.36],[139.02,35.23],[139.39,34.72],[139.53,34.09],[139.76,33.14],[139.77,32.46],[140.30,30.48],[140.87,27.25],
               [133.54,35.37],[132.62,35.14],[131.25,33.09],[131.10,32.88],[130.86,31.93],[130.66,31.58],[130.53,31.18],[130.30,30.79],[130.22,30.44],[129.71,29.64],[128.22,27.88]]);
function pip(x,y,P){ let c=false; for(let i=0,j=P.length-1;i<P.length;j=i++){ const a=P[i], b=P[j]; if((a[1]>y)!==(b[1]>y)&&x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0]) c=!c; } return c; }
// なめらかな海岸線（点と点の中間を通る曲線でつなぐ）
function spoly(P){ const n=P.length; ctx.beginPath(); ctx.moveTo((P[n-1][0]+P[0][0])/2,(P[n-1][1]+P[0][1])/2); for(let i=0;i<n;i++){ const b=P[(i+1)%n]; ctx.quadraticCurveTo(P[i][0],P[i][1],(P[i][0]+b[0])/2,(P[i][1]+b[1])/2); } ctx.closePath(); }
let mPt=[], mQ=[], mAcc=0, mT=0;
for(let i=0;i<30;i++) mPt.push({p:0,x:rnd(350,650),y:rnd(-10,430)}); for(let i=0;i<16;i++) mPt.push({p:1,x:rnd(120,400),y:rnd(220,430)});
function tickMap(dt){ if(!run) return; mT+=dt;
  mPt.forEach(o=>{ if(o.p===0){ o.x-=0.927*26*dt; o.y-=0.375*26*dt; if(o.x<350){ o.x+=300; } if(o.y<-10){ o.y+=440; } } else { o.x-=0.707*16*dt; o.y-=0.707*16*dt; if(o.x<120){ o.x+=280; } if(o.y<220){ o.y+=210; } } });
  mAcc+=dt*8; while(mAcc>1){ mAcc-=1; const L=[T1,T1,T1,T2,SG,NK,NK,NK][Math.floor(Math.random()*8)], i=Math.floor(Math.random()*(L.length-1)), u=Math.random(), dx=L[i+1][0]-L[i][0], dy=L[i+1][1]-L[i][1], l=Math.hypot(dx,dy), o=rnd(2,34); mQ.push({x:L[i][0]+dx*u-dy/l*o,y:L[i][1]+dy*u+dx/l*o,age:0}); }
  mQ.forEach(q=>q.age+=dt); mQ=mQ.filter(q=>q.age<2.6); }
function trench(L,col,k){ k=k||1; ctx.strokeStyle=col; ctx.lineWidth=2.6; ctx.lineJoin='round'; line(L); ctx.stroke(); ctx.fillStyle=col; let acc=8;
  for(let i=0;i<L.length-1;i++){ const dx=L[i+1][0]-L[i][0], dy=L[i+1][1]-L[i][1], l=Math.hypot(dx,dy), ux=dx/l, uy=dy/l; while(acc<l){ const x=L[i][0]+ux*acc, y=L[i][1]+uy*acc; ctx.beginPath(); ctx.moveTo(x-ux*4*k,y-uy*4*k); ctx.lineTo(x+ux*4*k,y+uy*4*k); ctx.lineTo(x-uy*6.5*k,y+ux*6.5*k); ctx.closePath(); ctx.fill(); acc+=17*k; } acc-=l; } }
function drawMap(){
  ctx.save(); ctx.beginPath(); ctx.rect(0,0,W,SH); ctx.clip();
  [[EUR,'#e9d5ff'],[NAM,'#fed7aa'],[PHS,'#a7f3d0'],[PAC,'#bfdbfe']].forEach(r=>{ ctx.fillStyle=r[1]; poly(r[0]); ctx.fill(); });
  // 動きの矢印（流れる）
  mPt.forEach(o=>{ if(!pip(o.x,o.y,o.p?PHS:PAC)) return; const ux=o.p?-0.707:-0.927, uy=o.p?-0.707:-0.375; ctx.save(); ctx.translate(o.x,o.y); ctx.rotate(Math.atan2(uy,ux)); ctx.strokeStyle=o.p?'rgba(4,120,87,.55)':'rgba(29,78,216,.5)'; ctx.lineWidth=2; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(-9,0); ctx.lineTo(3,0); ctx.moveTo(-2,-4); ctx.lineTo(3,0); ctx.lineTo(-2,4); ctx.stroke(); ctx.restore(); });
  // 陸地
  ctx.lineJoin='round'; ctx.fillStyle='rgba(255,253,245,.93)'; ctx.strokeStyle='#57534e'; ctx.lineWidth=0.9;
  LAND.forEach(P=>{ spoly(P); ctx.fill(); ctx.stroke(); });
  ISL.forEach(p=>{ ctx.beginPath(); ctx.arc(p[0],p[1],p[2],0,PI2); ctx.fill(); ctx.stroke(); });
  ctx.setLineDash([6,5]); ctx.strokeStyle='#7c3aed'; ctx.lineWidth=2.2; line(BD); ctx.stroke(); ctx.setLineDash([]);
  trench(T1,'#1e3a8a'); trench(T2,'#1e3a8a'); trench(SGS,'#065f46',0.75); trench(NK,'#065f46');
  ctx.strokeStyle='#065f46'; ctx.lineWidth=1.8; line(SGL); ctx.stroke();
  // 地震の多い所（イメージ）
  if(showDots) mQ.forEach(q=>{ const a=Math.min(1,q.age/0.15,(2.6-q.age)/1.2); ctx.globalAlpha=a; ctx.fillStyle='#f97316'; ctx.beginPath(); ctx.arc(q.x,q.y,2.6,0,PI2); ctx.fill(); if(q.age<0.6){ ctx.strokeStyle='#f97316'; ctx.lineWidth=1.4; ctx.globalAlpha=1-q.age/0.6; ctx.beginPath(); ctx.arc(q.x,q.y,3+q.age*18,0,PI2); ctx.stroke(); } ctx.globalAlpha=1; });
  // 火山フロント
  VF.forEach((p,i)=>{ const s=3.5+0.7*Math.sin(mT*3+i); ctx.fillStyle='#dc2626'; ctx.strokeStyle='#fff'; ctx.lineWidth=0.9; ctx.beginPath(); ctx.moveTo(p[0],p[1]-s); ctx.lineTo(p[0]+s*0.9,p[1]+s*0.7); ctx.lineTo(p[0]-s*0.9,p[1]+s*0.7); ctx.closePath(); ctx.fill(); ctx.stroke(); });
  // ①の断面の位置（東北地方を東西に切る線）
  { const a=MXY([139.3,39.0]), b=MXY([145.6,38.4]); ctx.setLineDash([4,3]); ctx.strokeStyle='#0f172a'; ctx.lineWidth=1.6; ctx.beginPath(); ctx.moveTo(a[0],a[1]); ctx.lineTo(b[0],b[1]); ctx.stroke(); ctx.setLineDash([]); halo('①の断面',b[0]+4,b[1]+4,10,'#0f172a','left'); }
  // 大きな矢印と名前
  arrow(596,226,544,205,'#1d4ed8',5,8); halo('太平洋プレート',516,250,14,'#1e3a8a','center'); halo('年に約8cm',516,267,11.5,'#1e3a8a','center');
  arrow(306,350,276,320,'#047857',5,8); halo('フィリピン海プレート',272,374,13,'#065f46','center'); halo('年に3〜7cm',272,390,11,'#065f46','center');
  halo('北アメリカプレート',436,14,13,'#9a3412','center');
  halo('ユーラシアプレート',112,52,13,'#6b21a8','center');
  halo('千島海溝',512,62,10.5,'#1e3a8a','left'); halo('日本海溝',407,124,10.5,'#1e3a8a','left'); halo('伊豆・小笠原海溝',372,316,10.5,'#1e3a8a','left');
  { const p=MXY([140.9,34.46]); ctx.strokeStyle='#065f46'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(378,247); ctx.lineTo(p[0],p[1]); ctx.stroke(); ctx.fillStyle='#065f46'; ctx.beginPath(); ctx.arc(p[0],p[1],1.8,0,PI2); ctx.fill(); halo('相模トラフ',380,251,10,'#065f46','left'); }
  halo('南海トラフ',212,306,10.5,'#065f46','left'); halo('南西諸島海溝',158,410,10.5,'#065f46','left');
  { const p=MXY([141.0,39.85]); ctx.strokeStyle='#b91c1c'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(290,106); ctx.lineTo(p[0]-5,p[1]-3); ctx.stroke(); halo('火山フロント',290,104,10.5,'#b91c1c','right'); }
  halo('日本海',236,146,10,'#475569','center');
  tag('上が北・位置関係の模式図',W-8,SH-10,10,'#475569',null,'right');
  if(!run) tag('⏸ 一時停止中（▶ で再開）',W/2,SH-14,12,'#0e7490',null,'center');
  ctx.restore();
  panelBase();
  const L=[['#bfdbfe','太平洋プレート（海のプレート）'],['#a7f3d0','フィリピン海プレート（海のプレート）'],['#fed7aa','北アメリカ（北米）プレート（陸のプレート）'],['#e9d5ff','ユーラシアプレート（陸のプレート）']];
  L.forEach((r,i)=>{ ctx.fillStyle=r[0]; ctx.strokeStyle='#64748b'; ctx.lineWidth=1; ctx.fillRect(14,432+i*20,16,13); ctx.strokeRect(14,432+i*20,16,13); tx(r[1],36,443+i*20,11.5,'#0f172a','left',true); });
  tx('海のプレートが、陸のプレートの下に沈みこんでいる。',14,528,11,'#334155','left',false);
  tx('位置関係の模式図です。陸の形・境目の位置はおよそのものです。',14,546,10,'#64748b','left',false);
  const x0=330; trench([[x0,438],[x0+34,438]],'#1e3a8a'); tx('海溝・トラフ（▲の側のプレートの下へ沈みこむ）',x0+42,442,10.5,'#0f172a','left',true);
  ctx.setLineDash([6,5]); ctx.strokeStyle='#7c3aed'; ctx.lineWidth=2.2; ctx.beginPath(); ctx.moveTo(x0,460); ctx.lineTo(x0+34,460); ctx.stroke(); ctx.setLineDash([]); tx('陸のプレートどうしの境目（諸説あり）',x0+42,464,10.5,'#0f172a','left',true);
  ctx.fillStyle='#dc2626'; ctx.beginPath(); ctx.moveTo(x0+17,476); ctx.lineTo(x0+22,486); ctx.lineTo(x0+12,486); ctx.closePath(); ctx.fill(); tx('火山フロント（海溝とほぼ平行にならぶ）',x0+42,486,10.5,'#0f172a','left',true);
  ctx.fillStyle='#f97316'; ctx.beginPath(); ctx.arc(x0+17,503,3,0,PI2); ctx.fill(); tx('地震の多い所（イメージ。実際の記録ではない）',x0+42,507,10.5,'#0f172a','left',true);
  arrow(x0+30,526,x0+4,526,'#1d4ed8',3,5); tx('プレートの動く向き',x0+42,530,10.5,'#0f172a','left',true);
}

// ================= 共通 =================
function tick(dt){ tA+=dt; if(mode==='sub') tickSub(dt); else if(mode==='ridge') tickRidge(dt); else tickMap(dt); }
function draw(){ ctx.clearRect(0,0,W,H); if(mode==='sub') drawSub(); else if(mode==='ridge') drawRidge(); else drawMap(); }
function setK(id,k,small){ const el=$(id); if(el&&el.parentNode){ const kk=el.parentNode.querySelector('.k'); if(kk) kk.textContent=k; el.style.fontSize=small?'14px':''; } }
function syncUI(){
  $('go').textContent=run?'⏸ 一時停止':'▶ スタート';
  if(mode==='sub'){ setK('sA','プレートの速さ'); setK('sB','前の地震から'); setK('sC','たまったずれ'); setK('sD','ひずみ（限界48m）'); setK('sE','次の地震のめやす',true); setK('sF','海溝型地震の回数');
    setStat('sA','年に'+v+'cm'); setStat('sB',num(since)+'年'); setStat('sC',slip.toFixed(1)+' m'); setStat('sD',Math.round(clamp(slip/LIM_HI,0,1)*100)+'%'); setStat('sE',nextTxt()); setStat('sF',nq+'回');
    setShare('【プレートの動きと地震】年に'+v+'cm動くプレートでは、ずれが44〜48mたまるまで約'+num(4400/v)+'〜'+num(4800/v)+'年（モデル）。太平洋プレートは年に約8cm｜シミュラボ'); }
  else if(mode==='ridge'){ setK('sA','プレートの速さ'); setK('sB','経過した時間'); setK('sC','片側が動いた距離'); setK('sD','新しくできた海底のはば'); setK('sE','100万年で動く距離'); setK('sF','いちばん新しい海底');
    const km=v*rYears/100000; setStat('sA','年に'+v+'cm'); setStat('sB','約'+num(rYears/10000)+'万年'); setStat('sC','約'+num(km)+' km'); setStat('sD','約'+num(km*2)+' km'); setStat('sE',(v*10)+' km'); setStat('sF','海嶺');
    setShare('【海嶺】プレートは海嶺で生まれて両側に広がる。年に'+v+'cmでも100万年で'+(v*10)+'km動く｜シミュラボ'); }
  else { setK('sA','太平洋プレート'); setK('sB','フィリピン海プレート'); setK('sC','海のプレート',true); setK('sD','陸のプレート',true); setK('sE','太平洋プレートが沈みこむ所',true); setK('sF','フィリピン海プレートが沈みこむ所',true);
    setStat('sA','年に約8cm'); setStat('sB','年に3〜7cm'); setStat('sC','太平洋・フィリピン海'); setStat('sD','北アメリカ・ユーラシア'); setStat('sE','千島海溝・日本海溝など'); setStat('sF','相模トラフ・南海トラフなど');
    setShare('【日本付近の4枚のプレート】太平洋プレート（年に約8cm）とフィリピン海プレート（年に3〜7cm）が、陸のプレートの下に沈みこんでいる｜シミュラボ'); }
}
function setMode(m){ mode=m; document.querySelectorAll('.pu-tabs button').forEach(b=>b.classList.toggle('on',b.dataset.m===m));
  const show=(id,on)=>{ const el=$(id).closest('.field')||$(id); el.style.display=on?'':'none'; };
  show('v',m!=='map'); show('yps',m!=='map'); show('skip',m==='sub'); show('fault',m==='sub'); show('reset',m!=='map');
  const o=$('yps').options, f=m==='ridge'; [40,100,15].forEach((y,i)=>{ o[i].textContent=f?'1秒で'+(y*5000/10000)+'万年'+['（ふつう）','（速い）','（ゆっくり）'][i]:'1秒で'+y+'年'+['（ふつう）','（速い）','（ゆっくり）'][i]; });
  syncUI(); }
document.querySelectorAll('.pu-tabs button').forEach(b=>b.addEventListener('click',()=>setMode(b.dataset.m)));
$('v').addEventListener('input',e=>{ v=+e.target.value; syncUI(); });
$('yps').addEventListener('change',e=>{ yps=+e.target.value; });
$('dots').addEventListener('change',e=>{ showDots=e.target.value==='1'; });
$('go').addEventListener('click',()=>{ run=!run; syncUI(); });
$('skip').addEventListener('click',()=>{ if(mode!=='sub'||phase!=='load') return; const tgt=limit-v/100*yps*1.6; if(slip<tgt){ const dy=(tgt-slip)*100/v; years+=dy; since+=dy; slip=tgt; Spx=30*slip/46; } run=true; syncUI(); });
$('fault').addEventListener('click',()=>{ if(mode==='sub'){ run=true; startFault(); syncUI(); } });
$('reset').addEventListener('click',()=>{ if(mode==='sub') resetSub(false); else if(mode==='ridge'){ rYears=0; rDots=[]; rPuffs=[]; } run=true; syncUI(); });
cv.addEventListener('pointerdown',e=>{ const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr; if(y>SH) return;
  if(mode==='sub'){ for(const vo of VOL){ if(Math.abs(x-vo.x)<vo.w+4&&y<SL+8&&y>contBase(vo.x)-34){ run=true; erupt(vo); syncUI(); return; } }
    if(Math.abs(x-226)<24&&y>132&&y<204){ run=true; startFault(); syncUI(); return; } }
  if(mode==='ridge'&&Math.abs(x-RC)<60&&y>RSL&&y<300){ run=true; rBurst=0; syncUI(); return; }
  run=!run; syncUI(); });
let lastT=0, lastStat=0;
function loop(t){ const dt=Math.min(0.05,(t-(lastT||t))/1000); lastT=t; tick(dt); draw(); if(t-lastStat>250){ lastStat=t; syncUI(); } requestAnimationFrame(loop); }
resetSub(true); for(let i=0;i<60;i++){ tickRidge(0.05); tickMap(0.05); }
setMode('sub'); draw(); requestAnimationFrame(loop);
window.__t = { step:function(sec){ let r=sec; while(r>1e-9){ const d=Math.min(0.05,r); tick(d); r-=d; } draw(); syncUI(); },
  set:function(o){ if(o.mode) setMode(o.mode); if(o.v!==undefined){ v=+o.v; $('v').value=v; const l=$('vL'); if(l) l.textContent='年に '+v+' cm'; } if(o.yps!==undefined){ yps=+o.yps; } if(o.run!==undefined){ run=!!o.run; } if(o.dots!==undefined){ showDots=!!o.dots; }
    if(o.reset){ resetSub(false); } if(o.strain!==undefined){ const ns=limit*o.strain, dy=(ns-slip)*100/v; slip=ns; since+=dy; years+=dy; Spx=30*slip/46; } if(o.fault){ startFault(); } if(o.erupt!==undefined){ erupt(VOL[+o.erupt?1:0]); }
    draw(); syncUI(); },
  get s(){ return {mode:mode,run:run,v:v,yps:yps,years:years,since:since,slip:slip,limit:limit,strain:slip/LIM_HI,nq:nq,phase:phase,qT:qT,Spx:Spx,dots:dots.length,waves:waves.length,hist:hist.slice(),rYears:rYears,fOff:fOff}; } };
'''

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>地球の表面は、十数枚の<b>プレート</b>（かたい岩盤の板）でおおわれていて、それぞれが1年に数cmの速さで動いています。海洋プレートは<b>海嶺</b>で生まれ、<b>海溝</b>で大陸プレートの下に沈みこみます。このとき大陸プレートの先が引きずりこまれて<b>ひずみ</b>がたまり、限界になるとはね上がって<b>海溝型地震</b>が起こり、海底が動くことで<b>津波</b>が発生します。沈みこんだプレートの上ではマグマができて火山になり、震源は海溝から大陸側へ向かって深くなるように分布します。</p>
<p>単元：中学校 第2分野（2）「大地の成り立ちと変化」の「火山と地震（地震の伝わり方と地球内部の働き）」（中学1年）、高等学校 地学基礎（1）「地球のすがた」の「活動する地球（プレートの運動、火山活動と地震）」。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：「③ 日本付近の4枚のプレート」を映し、「日本のまわりで地震や火山が多いのはなぜだろう」と問いかけます。海溝と火山のならび方が平行になっていることに気づかせます。</li>
<li><b>展開</b>：「① しずみこみ帯」で、プレートの速さを変えて、ひずみメーターとのこぎり形のグラフを観察します。「地震の直前へ」ボタンで、はね上がる瞬間と津波をくり返し見せられます。震源の点の色ごとに、起こる場所と深さのちがいを読み取らせます。</li>
<li><b>まとめ・発展</b>：「② 海嶺」でプレートが生まれる所を見て、海嶺→海溝というプレートの一生をつなげます。高校では、発散境界・収束境界と火山活動・地震の関係の整理に使えます。</li>
</ul>
<p>問いの例：</p>
<ol>
<li>プレートの速さを年に8cmから4cmにすると、地震が起こるまでの年数はどう変わるでしょう。それはなぜですか。</li>
<li>震源の点は、太平洋側から日本海側へ向かって、深さがどのように変わっていますか。そこから何がわかりますか。</li>
<li>海溝型地震では津波が起こることがあるのに、内陸の活断層の地震では津波が起こらないのはなぜでしょう。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>プレートは年に数cmずつ動く</h3>
<p>プレートは、地殻とその下のマントルのいちばん上の部分を合わせた、かたい板のようにふるまう部分です。日本付近では、海のプレートである太平洋プレートが年に約8cm、フィリピン海プレートが年に3〜7cmほどの速さで日本列島に近づき、陸のプレートの下に沈みこんでいます（地震調査研究推進本部）。年に8cmは、100年で8m、100万年では80kmになります。</p>
''' + T([["太平洋プレート", "海のプレート（海洋プレート）", "年に約8cm", "千島海溝・日本海溝で陸のプレートの下へ、伊豆・小笠原海溝でフィリピン海プレートの下へ"],
         ["フィリピン海プレート", "海のプレート（海洋プレート）", "年に3〜7cmほど", "相模トラフ・駿河トラフ・南海トラフ・南西諸島海溝で陸のプレートの下へ"],
         ["北アメリカプレート（北米プレート）", "陸のプレート（大陸プレート）", "—", "教科書の図では、東日本側の陸のプレート"],
         ["ユーラシアプレート", "陸のプレート（大陸プレート）", "—", "教科書の図では、西日本側の陸のプレート"]],
        ["プレート", "種類", "日本列島に近づく速さ", "沈みこむ所など"]) + N(
    "教科書では「海洋プレート・大陸プレート」「北アメリカプレート」、気象庁や地震調査研究推進本部では「海のプレート・陸のプレート」「北米プレート」という言い方が使われます。同じものを指しています。陸のプレートを2枚に分ける境目（日本海の東のふち〜本州の中央部）は、「そこにプレートの境目がある」とする説にもとづくもので、位置について複数の考え方があります。") + '''
<h3>海溝型地震と津波のしくみ</h3>
<ol>
<li>海洋プレートが大陸プレートの下に沈みこむ。</li>
<li>プレートの境目がくっついている（固着している）ため、大陸プレートの先がいっしょに引きずりこまれ、ひずみがたまっていく。</li>
<li>ひずみにたえられなくなると、大陸プレートの先がはね上がる。これが海溝型地震（プレートの境目で起こる地震）。</li>
<li>このとき海底がもち上がったり沈んだりすると、その上の海水全体が動かされて津波が発生する。</li>
</ol>
<p>たとえば2011年3月11日の東北地方太平洋沖地震（マグニチュード9.0）では、プレートの境目が最大で50m以上ずれ動いたと推定されています。この型の地震の平均の発生間隔は550〜600年程度とされています（地震調査研究推進本部）。年に約8cmで550〜600年たつと、プレートが動く長さは 8cm×550〜600年＝44〜48m になり、ずれ動いた量とおよそ合います。</p>
''' + P("このシミュレーターのモデル：プレートの速さ × 年数 ＝ たまったずれ。ずれが44〜48mのどこか（毎回ランダムに決まる）に達すると地震が起こる、と仮定しています。") + T(
    [["年に2cm", "約2,200〜2,400年"], ["年に4cm", "約1,100〜1,200年"], ["年に6cm", "約730〜800年"], ["年に8cm", "約550〜600年"], ["年に10cm", "約440〜480年"]],
    ["プレートの速さ", "ずれが44〜48mたまるまでの年数（このモデル）"]) + N(
    "これは「1つのばね」に置きかえた単純なモデルです。実際のプレートの境目では、くっつき方が場所によってちがい、マグニチュード7〜8クラスの地震がもっと短い間隔でくり返し起きています。たとえば南海トラフでは、大きな地震がおおむね100〜150年の間隔でくり返し発生しています（気象庁）。地震の起こる間隔は一定ではなく、次の地震の日時を正確に知ることはできません。") + '''
<h3>3つのタイプの地震と震源の深さ</h3>
''' + T([["プレートの境目の地震（オレンジ）", "沈みこむ海洋プレートと大陸プレートの境目", "南海地震、東南海地震、平成15年（2003年）十勝沖地震、平成23年（2011年）東北地方太平洋沖地震"],
         ["沈みこむプレートの中の地震（むらさき）", "沈みこんでいく海洋プレートの内部。大陸側ほど深い", "昭和三陸地震、平成5年（1993年）釧路沖地震、平成6年（1994年）北海道東方沖地震"],
         ["内陸の浅い地震（黄色）", "陸のプレートの浅い所（深さ約20kmより浅い）。活断層がずれて起こるものがある", "平成7年（1995年）兵庫県南部地震、平成16年（2004年）新潟県中越地震、平成20年（2008年）岩手・宮城内陸地震、平成28年（2016年）熊本地震"]],
        ["タイプ（図の点の色）", "起こる場所", "例（気象庁による）"]) + '''
<p>震源は、海溝の近くでは浅く、大陸側（日本海側）へ行くほど深くなります。これは、沈みこむプレートにそって地震が起きているためで、日本付近では深さ700kmくらいまで地震が発生しています。一方、内陸の地震は震源が浅く、真上の地域が強くゆれます。</p>
<p>活断層は、くり返しずれ動いてきて、今後もずれ動くと考えられる断層です。1つの活断層が大きな地震を起こす間隔は1000年〜数万年と長いのが特徴です（国土地理院）。このシミュレーターでは「活断層の地震」ボタン（または図の活断層をタップ）で起こします。</p>
<h3>マグマと火山</h3>
<p>沈みこんだ海洋プレートが深さ約100kmに達すると、プレートからしぼり出された水のはたらきで、その上のマントルの一部がとけてマグマができると考えられています。マグマは上がってマグマだまりにたまり、地表にふき出すと火山になります。そのため火山は海溝とほぼ平行にならび、この列を火山フロントといいます。海溝と火山フロントの間には火山がほとんどありません。</p>
<h3>海嶺：プレートが生まれる所</h3>
<p>海嶺（かいれい）は海底の山脈で、プレートがはなれていく境目です。下からマグマが上がってきて冷え固まり、新しい海洋プレートになって両側に広がっていきます。そのため、海底の岩石の年代は海嶺で新しく、海溝に近いほど古くなっています。海洋プレートの年代は古いものでも2億年ほどです。プレートを動かす力については、マントルの対流などが考えられていますが、はっきりとはわかっていません。</p>
''' + N("図は、深さ（高さ）の方向を横の方向にくらべて大きく誇張しています。プレートの厚さ・海溝の深さ・引きずりこまれる量・しまもようの流れる速さも、見やすいように実際とは大きく変えています。「① しずみこみ帯」では、海溝と海嶺の間を省略して1枚にまとめています（実際の海嶺は日本からはるかに遠い所にあります）。震源の点は、起こりやすい場所を表すイメージで、実際の観測記録ではありません。「③」の地図は位置関係を表す模式図です。") + '''
<h2>参考</h2>
<ul class="seo-refs">
<li>''' + A(MEXT_CHU, "文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」") + ''' 第2分野（2）大地の成り立ちと変化 ア（ウ）火山と地震 ㋑地震の伝わり方と地球内部の働き</li>
<li>''' + A(MEXT_KOU, "文部科学省「高等学校学習指導要領（平成30年告示）解説 理科編 理数編」") + ''' 地学基礎（1）地球のすがた ア（イ）活動する地球（p.152〜153）</li>
<li>''' + A(JMA_TEXT1, "気象庁「地震・津波・火山を知る」1. 地球と大地の動き") + '''（プレートの枚数と速さ、海嶺と海溝、海洋プレートの年代、深さ約700kmまでの地震、火山フロント）</li>
<li>''' + A(JMA_TEXT4, "気象庁「地震・津波・火山を知る」4. 火山") + '''（沈みこみ帯でのマグマのでき方）</li>
<li>''' + A(JMA_EQ, "気象庁「地震発生のしくみ」") + '''（プレート境界の地震・沈み込むプレート内の地震・陸域の浅い地震とその例）</li>
<li>''' + A(JMA_TSU, "気象庁「津波発生と伝播のしくみ」") + '''／''' + A(JMA_NT, "気象庁「南海トラフ地震について」") + '''（おおむね100〜150年の間隔）</li>
<li>''' + A(HQ_YOGO, "地震調査研究推進本部「用語集」") + '''（太平洋プレート 年間8cm程度、フィリピン海プレート 年間3〜7cm程度）</li>
<li>''' + A(HQ_TOHOKU, "地震調査研究推進本部「超巨大地震（東北地方太平洋沖型）」") + '''（平均発生間隔550〜600年程度、最大のすべり量50m以上）</li>
<li>''' + A(GSI_KATSU, "国土地理院「活断層とは何か？」") + '''（活断層による大地震の発生間隔 1000年〜数万年）</li>
<li>中学校理科の教科書（1年）「大地の成り立ちと変化」、高等学校「地学基礎」の教科書「活動する地球」の章</li>
</ul>
'''

FAQS = [
    ("プレートはどれくらいの速さで動いていますか？", "1年に数cmです。日本付近では、太平洋プレートが年に約8cm、フィリピン海プレートが年に3〜7cmほどの速さで日本列島に近づいています（地震調査研究推進本部）。年に8cmでも、100年で8m、100万年で80kmになります。"),
    ("海溝型地震はどのようにして起こりますか？", "海洋プレートが大陸プレートの下に沈みこむとき、境目がくっついているために大陸プレートの先がいっしょに引きずりこまれ、ひずみがたまります。ひずみが限界に達すると、大陸プレートの先がはね上がって地震が起こります。"),
    ("海溝型地震で津波が起こるのはなぜですか？", "海底の下で大きな地震が起こると、海底がもち上がったり沈んだりします。すると、その上の海水全体が動かされて海面が変化し、大きな波になってまわりに広がります。これが津波です。震源が陸の下にある内陸の地震では、海底が動かないので津波は起こりません。"),
    ("日本の火山が海溝と平行にならんでいるのはなぜですか？", "沈みこんだ海洋プレートが深さ約100kmに達したあたりで、プレートから出た水のはたらきでマントルの一部がとけ、マグマができると考えられているからです。プレートがその深さになる場所は海溝とほぼ平行な線になるので、火山も海溝と平行にならびます（火山フロント）。"),
    ("震源の深さは、場所によってどうちがいますか？", "太平洋側（海溝の近く）では浅く、日本海側（大陸側）へ行くほど深くなります。沈みこむプレートにそって地震が起こるためで、日本付近では深さ700kmくらいまで地震が発生しています。内陸の活断層などで起こる地震は、深さ約20kmより浅い所で起こります。"),
    ("海溝型地震と内陸型地震（活断層の地震）のちがいは何ですか？", "海溝型地震はプレートの境目などで起こり、規模が大きくなりやすく、津波をともなうことがあります。南海トラフではおおむね100〜150年の間隔でくり返しています。内陸型地震は陸のプレートの浅い所で活断層などがずれて起こり、1つの活断層がずれる間隔は1000年〜数万年と長いものの、震源が浅く人の住む場所に近いので、大きな被害が出ることがあります。"),
]

SIMS.append(dict(
    slug="plate-ugoki", cat="rika", emoji="🌏", score=82,
    title="プレートの動きと地震・火山のシミュレーター（しずみこみ・海溝型地震・海嶺）",
    title_tag="プレートの動きと地震・火山のシミュレーター｜海溝型地震と津波のしくみ・しずみこみ・海嶺・日本付近の4枚のプレート（中1理科・地学基礎）",
    meta_desc="海洋プレートが海嶺で生まれ、海溝で大陸プレートの下に沈みこむ。引きずりこまれた先にひずみがたまり、はね上がって海溝型地震と津波が起こるようすをアニメーションで確かめるシミュレーター。プレートの速さ（年に何cm）を変えると地震までの年数が変わる。マグマと火山、震源の分布、活断層の地震、海嶺、日本付近の4枚のプレートの図つき。中1理科・高校地学基礎向け。",
    og_title="プレートの動きと地震・火山のシミュレーター｜海溝型地震と津波のしくみ",
    og_desc="海洋プレートが沈みこみ、大陸プレートの先が引きずりこまれてひずみがたまり、はね上がって海溝型地震と津波が起こる。マグマと火山、震源の分布、海嶺、日本付近の4枚のプレートまで動きで確かめられます。",
    card_desc="プレートが沈みこんでひずみがたまり、はね上がって海溝型地震と津波に。マグマ・火山・震源の分布・海嶺も動きで。",
    lead="「① しずみこみ帯」は日本付近の東西の断面です。海嶺で生まれた海洋プレートが動いてきて、海溝で大陸プレートの下に沈みこみ、大陸プレートの先が引きずりこまれてひずみがたまっていきます。限界になるとはね上がって海溝型地震が起こり、津波が海岸へ向かいます。プレートの速さを変えると、ひずみのたまる速さが変わります。火山や活断層をタップすると、噴火や内陸の地震も起こせます。「② 海嶺」「③ 日本付近の4枚のプレート」に切りかえられます。",
    model="中1 火山と地震（プレートの動き）／地学基礎 活動する地球",
    level="中学1年、高校（地学基礎）",
    unit="中学校 第2分野（2）大地の成り立ちと変化 ア（ウ）火山と地震／高等学校 地学基礎（1）地球のすがた ア（イ）活動する地球",
    canvas=STAGE,
    controls=slider("v", "プレートの速さ", 2, 10, 8, 1, "年に {v} cm")
             + select("yps", "早送り", [("40", "1秒で40年（ふつう）"), ("100", "1秒で100年（速い）"), ("15", "1秒で15年（ゆっくり）")])
             + select("dots", "震源の点", [("1", "表示する"), ("0", "表示しない")]),
    buttons=btn("go", "⏸ 一時停止", True) + btn("skip", "⏩ 地震の直前へ") + btn("fault", "⚡ 活断層の地震") + btn("reset", "⏮ はじめから"),
    stats=stats([("sA", "プレートの速さ", False), ("sB", "前の地震から", False), ("sC", "たまったずれ", True),
                 ("sD", "ひずみ（限界48m）", False), ("sE", "次の地震のめやす", False), ("sF", "海溝型地震の回数", False)]),
    legend="①：灰色の帯＝海洋プレート（しまもようの流れ＝プレートの動き）、うす茶＝大陸プレート、オレンジ＝マントル（白い山形＝対流の向き）、赤い線＝プレートの境目のくっついている所。点＝震源（オレンジ：プレートの境目／むらさき：沈みこむプレートの中／黄：内陸の浅い地震）。火山・活断層はタップできます。図は深さの方向を大きく誇張しています。",
    article=ARTICLE, faqs=FAQS,
    rel=[("jishin-ha", "📳", "地震の伝わり方シミュレーター（P波・S波・初期微動継続時間）"), ("kazan-kaseigan", "🌋", "火山の形と火成岩シミュレーター（マグマのねばりけ・冷え方）"),
         ("tsunami-kishi", "🌊", "津波はなぜ岸で高くなる？ シミュレーター"), ("jishin-live", "🗾", "日本はいまも揺れている"), ("chisou", "⛏️", "地層のでき方と柱状図シミュレーター（鍵層・化石・断層・しゅう曲）")],
    js=JS))
