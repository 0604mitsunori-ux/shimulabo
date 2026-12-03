# -*- coding: utf-8 -*-
"""理科の授業向けシミュ（2026-12-03）力の合成と分解
   chikara-gousei … 中3「運動とエネルギー」（第1分野（5）ア（ア）力のつり合いと合成・分解 ㋑力の合成・分解）
                    高校 物理基礎（1）ア（イ）様々な力とその働き ㋑力のつり合い
   ①力の合成（平行四辺形・一直線上の2力）②力の分解（2方向を回せる）
   ③斜面上の台車（重力の分解・垂直抗力・すべり出すアニメ・表とグラフ）④3力のつり合い（リングとばねばかり／荷物を2人で持つ）"""
import math
from common import slider, select, btn, stats, T, N, P

SIMS = []
def sim(**kw): SIMS.append(kw)

MEXT_CHU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm"
MEXT_KOU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1407074.htm"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)

STAGE = r'''
<style>
.cg-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.cg-tabs button{flex:1 1 auto;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 12px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink-2);cursor:pointer;min-height:40px;}
.cg-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
/* iPad縦の最初の画面にボタンまで入るように、このページだけ間をつめる */
.panel>div:first-child{gap:9px!important;}
.panel .lab-badge{margin-bottom:0;}
.panel .lab-btns{margin-top:0;}
.panel .lab-ctl .field{margin-bottom:0;}
</style>
<div class="cg-tabs" role="tablist">
  <button type="button" data-m="gousei" class="on">① 力の合成</button>
  <button type="button" data-m="bunkai">② 力の分解</button>
  <button type="button" data-m="shamen">③ 斜面上の台車</button>
  <button type="button" data-m="tsuriai">④ 3力のつり合い</button>
</div>
<canvas id="cv" class="lab light" width="640" height="490" aria-label="力の合成と分解のシミュレーション（矢印の先や斜面のはしを指でドラッグして動かせます）"></canvas>
'''

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); const W=cv.width,H=cv.height; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
  const PI=Math.PI, PI2=PI*2, RAD=PI/180, G=30;
  const CA='#dc2626', CB='#2563eb', CR='#7c3aed', CG='#059669', CO='#ea580c', INK='#0f172a', SUB='#475569';
  function tx(s,x,y,size,col,align,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.fillStyle=col; ctx.textAlign=align||'left'; ctx.fillText(s,x,y); ctx.textAlign='left'; }
  function tw(s,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(s).width; }
  function fit(s,size,bold,maxw){ let z=size; while(z>9&&tw(s,z,bold)>maxw) z-=0.5; return z; }
  function rr(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function circ(x,y,r){ ctx.beginPath(); ctx.arc(x,y,r,0,PI2); }
  function tag(s,x,y,size,col,align,bg,xmax){ const w=tw(s,size,true); let x0=align==='right'?x-w:align==='center'?x-w/2:x; x0=clamp(x0,9,(xmax||W)-w-9); ctx.fillStyle=bg||'rgba(255,255,255,.93)'; rr(x0-5,y-size-2,w+10,size+8,6); ctx.fill(); tx(s,x0,y,size,col,'left',true); }
  function f1(v){ v=Math.round(v*10)/10; if(v===0) v=0; return v.toFixed(1); }
  function f2(v){ v=Math.round(v*100)/100; if(v===0) v=0; return v.toFixed(2); }
  function hyp(v){ return Math.hypot(v[0],v[1]); }
  // 力の矢印（tick を渡すと、1 Nごとに目盛りを入れる）
  function arrow(x1,y1,x2,y2,col,w,s,dash,tick){ const dx=x2-x1, dy=y2-y1, l=Math.hypot(dx,dy); if(l<3){ circ(x1,y1,w*0.8); ctx.fillStyle=col; ctx.fill(); return; }
    const ux=dx/l, uy=dy/l, hl=Math.min(s*1.7,l*0.62), hw=hl/1.7;
    ctx.strokeStyle=col; ctx.lineWidth=w; ctx.lineCap='butt'; if(dash) ctx.setLineDash(dash); ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2-ux*hl*0.85,y2-uy*hl*0.85); ctx.stroke(); ctx.setLineDash([]);
    ctx.fillStyle=col; ctx.beginPath(); ctx.moveTo(x2,y2); ctx.lineTo(x2-ux*hl-uy*hw,y2-uy*hl+ux*hw); ctx.lineTo(x2-ux*hl+uy*hw,y2-uy*hl-ux*hw); ctx.closePath(); ctx.fill();
    if(tick){ const e=w/2+0.6; ctx.lineWidth=1.6; ctx.strokeStyle='rgba(255,255,255,.96)'; ctx.beginPath(); for(let d=tick; d<l-hl*0.85; d+=tick){ const px=x1+ux*d, py=y1+uy*d; ctx.moveTo(px-uy*e,py+ux*e); ctx.lineTo(px+uy*e,py-ux*e); } ctx.stroke();
      ctx.lineWidth=1.5; ctx.strokeStyle=col; ctx.beginPath(); for(let d=tick; d<l-hl*0.85; d+=tick){ const px=x1+ux*d, py=y1+uy*d; ctx.moveTo(px-uy*e,py+ux*e); ctx.lineTo(px-uy*(e+4.5),py+ux*(e+4.5)); ctx.moveTo(px+uy*e,py-ux*e); ctx.lineTo(px+uy*(e+4.5),py-ux*(e+4.5)); } ctx.stroke(); } }
  function dline(x1,y1,x2,y2,col,w){ ctx.setLineDash([6,5]); ctx.strokeStyle=col; ctx.lineWidth=w||1.6; ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2,y2); ctx.stroke(); ctx.setLineDash([]); }
  function panel(x,y,w,h){ ctx.fillStyle='rgba(255,255,255,.96)'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(x,y,w,h,10); ctx.fill(); ctx.stroke(); }
  function row(x,y,w,label,val,col,big){ tx(label,x+10,y,12.5,'#334155','left',true); tx(val,x+w-10,y,big?17:15,col,'right',true); }
  function info(l1,l2){ ctx.fillStyle='rgba(255,255,255,.97)'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(8,8,W-16,52,10); ctx.fill(); ctx.stroke(); tx(l1,W/2,29,fit(l1,14.5,true,W-36),INK,'center',true); tx(l2,W/2,49,fit(l2,12.5,false,W-36),SUB,'center',false); }
  function gridBg(ox,oy){ ctx.fillStyle='#fcfdff'; ctx.fillRect(0,0,W,H); ctx.lineWidth=1; ctx.strokeStyle='#dbe4ee'; ctx.beginPath(); for(let x=ox%G; x<W; x+=G){ ctx.moveTo(x+0.5,62); ctx.lineTo(x+0.5,H); } for(let y=oy%G; y<H; y+=G){ if(y<62) continue; ctx.moveTo(0,y+0.5); ctx.lineTo(W,y+0.5); } ctx.stroke(); }
  function scaleKey(x,y){ ctx.fillStyle='rgba(255,255,255,.93)'; rr(x-8,y-13,G+110,24,6); ctx.fill(); ctx.strokeStyle='#334155'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x+G,y); ctx.moveTo(x,y-5); ctx.lineTo(x,y+5); ctx.moveTo(x+G,y-5); ctx.lineTo(x+G,y+5); ctx.stroke(); tx('1目盛り＝1 N',x+G+8,y+4.5,12.5,'#334155','left',true); }
  function sc(O,v){ return [O.x+v[0]*G,O.y-v[1]*G]; }
  function inReg(p){ return p[0]>=14&&p[0]<=440&&p[1]>=76&&p[1]<=H-14; }
  function angAB(a,b){ const la=hyp(a), lb=hyp(b); if(la<1e-9||lb<1e-9) return 0; return Math.acos(clamp((a[0]*b[0]+a[1]*b[1])/(la*lb),-1,1))/RAD; }
  // 一直線上にあるときだけ、2本の矢印を少しずらしてかく
  function coOff(a,b){ const la=hyp(a), lb=hyp(b); if(la<1e-6||lb<1e-6) return [0,0]; if(Math.abs(a[0]*b[1]-a[1]*b[0])/(la*lb)>0.035) return [0,0]; return [a[1]/la*8,a[0]/la*8]; }
  let mode='gousei', T=0, lastT=0, drag=null, lastStat=0;
  const touched={gousei:false,bunkai:false,shamen:false,tsuriai:false};
  function grip(x,y,ux,uy,col){ const cx=x-ux*7, cy=y-uy*7; if(!touched[mode]){ ctx.globalAlpha=0.5-0.3*Math.sin(T*4); circ(cx,cy,21+3*Math.sin(T*4)); ctx.strokeStyle=col; ctx.lineWidth=2.5; ctx.stroke(); ctx.globalAlpha=1; } ctx.globalAlpha=0.5; circ(cx,cy,15); ctx.strokeStyle=col; ctx.lineWidth=2; ctx.stroke(); ctx.globalAlpha=1; }
  function lab(s,p,v,of,sg,col){ const l=hyp(v)||1, ux=v[0]/l, uy=-v[1]/l; const x=clamp(p[0]+ux*24+of[0]*sg*2.6,28,W-28), y=clamp(p[1]+uy*24+of[1]*sg*2.6+5,86,H-8); tag(s,x,y,13,col,'center'); }
  function labSide(s,p,v,other,col){ const l=hyp(v)||1, ux=v[0]/l, uy=-v[1]/l; let nx=-uy, ny=ux; if(nx*other[0]-ny*other[1]>0){ nx=-nx; ny=-ny; } tag(s,clamp(p[0]-ux*16+nx*24,34,404),clamp(p[1]-uy*16+ny*24+5,86,H-8),13,col,'center'); }
  function mini(x,y,w,h,title,xmax,ymax,xt,curves,cx,xl){ panel(x,y,w,h); tx(title,x+w/2,y+17,fit(title,11.5,true,w-12),'#334155','center',true);
    const gx=x+30, gy=y+27, gw=w-44, gh=h-60; ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1; ctx.beginPath(); for(let k=0;k<4;k++){ const yy=gy+gh*k/4; ctx.moveTo(gx,yy+0.5); ctx.lineTo(gx+gw,yy+0.5); } ctx.stroke();
    ctx.strokeStyle='#64748b'; ctx.lineWidth=1.4; ctx.beginPath(); ctx.moveTo(gx,gy); ctx.lineTo(gx,gy+gh); ctx.lineTo(gx+gw,gy+gh); ctx.stroke();
    tx(String(ymax),gx-5,gy+4,10.5,SUB,'right'); tx('0',gx-5,gy+gh+4,10.5,SUB,'right'); tx('N',gx-5,gy+gh/2+4,10.5,SUB,'right');
    xt.forEach(function(v){ const xx=gx+gw*v/xmax; tx(v+'°',xx,gy+gh+14,10.5,SUB,'center'); ctx.beginPath(); ctx.moveTo(xx,gy+gh); ctx.lineTo(xx,gy+gh+3); ctx.stroke(); });
    tx(xl,x+w/2,y+h-7,10.5,SUB,'center');
    curves.forEach(function(c){ ctx.strokeStyle=c.col; ctx.lineWidth=2.2; ctx.beginPath(); for(let i=0;i<=60;i++){ const v=xmax*i/60, yy=gy+gh*(1-clamp(c.f(v)/ymax,0,1)); if(i) ctx.lineTo(gx+gw*i/60,yy); else ctx.moveTo(gx,yy); } ctx.stroke(); });
    const xx=gx+gw*clamp(cx/xmax,0,1); ctx.setLineDash([3,3]); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.moveTo(xx,gy); ctx.lineTo(xx,gy+gh); ctx.stroke(); ctx.setLineDash([]);
    curves.forEach(function(c){ const yy=gy+gh*(1-clamp(c.f(cx)/ymax,0,1)); circ(xx,yy,4.5); ctx.fillStyle=c.col; ctx.fill(); ctx.strokeStyle='#fff'; ctx.lineWidth=1.5; ctx.stroke(); }); }

  // ================= ① 力の合成 =================
  const O1={x:200,y:280};
  const S1={a:[0,0],b:[0,0],auto:false,af:60,dir:1};
  function setAng1(deg,ma,mb){ ma=ma==null?hyp(S1.a):ma; mb=mb==null?hyp(S1.b):mb; const h=deg/2*RAD; S1.a=[ma*Math.cos(h),ma*Math.sin(h)]; S1.b=[mb*Math.cos(h),-mb*Math.sin(h)]; S1.af=deg; }
  function reset1(){ S1.auto=false; S1.dir=1; setAng1(60,3,3); setSl('ang1',60); }
  function snap1(O,x,y,maxl){ let vx=(x-O.x)/G, vy=(O.y-y)/G; const l=Math.hypot(vx,vy); if(l>maxl){ vx*=maxl/l; vy*=maxl/l; } let gx=Math.round(vx), gy=Math.round(vy); if(Math.hypot(gx,gy)>maxl+0.31){ gx=Math.trunc(vx); gy=Math.trunc(vy); } return [gx,gy]; }
  function drawGousei(){ const O=O1, a=S1.a, b=S1.b, r=[a[0]+b[0],a[1]+b[1]]; gridBg(O.x,O.y);
    const pa=sc(O,a), pb=sc(O,b), pr=sc(O,r), of=coOff(a,b), col=(of[0]!==0||of[1]!==0), ang=angAB(a,b), la=hyp(a), lb=hyp(b), lr=hyp(r);
    if(!col){ ctx.fillStyle='rgba(124,58,237,.07)'; ctx.beginPath(); ctx.moveTo(O.x,O.y); ctx.lineTo(pa[0],pa[1]); ctx.lineTo(pr[0],pr[1]); ctx.lineTo(pb[0],pb[1]); ctx.closePath(); ctx.fill();
      dline(pa[0],pa[1],pr[0],pr[1],'#64748b'); dline(pb[0],pb[1],pr[0],pr[1],'#64748b');
      const ta=Math.atan2(-a[1],a[0]); let d=Math.atan2(-b[1],b[0])-ta; while(d>PI) d-=PI2; while(d<-PI) d+=PI2; ctx.strokeStyle='#475569'; ctx.lineWidth=2; ctx.beginPath(); ctx.arc(O.x,O.y,24,ta,ta+d,d<0); ctx.stroke(); }
    arrow(O.x,O.y,pr[0],pr[1],CR,6.5,10,null,G);
    arrow(O.x+of[0],O.y+of[1],pa[0]+of[0],pa[1]+of[1],CA,5,8.5);
    arrow(O.x-of[0],O.y-of[1],pb[0]-of[0],pb[1]-of[1],CB,5,8.5);
    circ(O.x,O.y,5.5); ctx.fillStyle=INK; ctx.fill();
    grip(pa[0]+of[0],pa[1]+of[1],a[0]/la,-a[1]/la,CA); grip(pb[0]-of[0],pb[1]-of[1],b[0]/lb,-b[1]/lb,CB);
    lab('力A',pa,a,of,1,CA); lab('力B',pb,b,of,-1,CB);
    if(lr>0.05) lab('合力',pr,r,[0,0],0,CR); else tag('合力 0 N',O.x,O.y-24,13,CR,'center');
    scaleKey(26,H-22);
    panel(452,70,178,112); row(452,95,178,'力A',f1(la)+' N',CA); row(452,119,178,'力B',f1(lb)+' N',CB); row(452,143,178,'間の角度',Math.round(ang)+'°','#334155'); row(452,170,178,'合力',f1(lr)+' N',CR,true);
    panel(452,188,178,104); tx('同じ向き（0°）のとき',462,208,11.5,SUB,'left',true); tx('合力＝A＋B＝'+f1(la+lb)+' N',462,225,12.5,INK,'left',true);
    tx('反対向き（180°）のとき',462,247,11.5,SUB,'left',true); tx('合力＝AとBの差＝'+f1(Math.abs(la-lb))+' N',462,264,12.5,INK,'left',true); tx('その間は平行四辺形の対角線',462,283,11,SUB,'left',false);
    mini(452,298,178,180,'2力の間の角度と合力の大きさ',180,Math.max(1,Math.ceil(la+lb-1e-9)),[0,90,180],[{col:CR,f:function(v){ return Math.sqrt(Math.max(0,la*la+lb*lb+2*la*lb*Math.cos(v*RAD))); }}],ang,'2力の間の角度');
    let l1, l2;
    if(ang<0.5){ l1='同じ向きの2力の合力は、2力の和　'+f1(la)+'＋'+f1(lb)+'＝'+f1(lr)+' N'; l2='一直線上で同じ向きのとき、合力はいちばん大きい（向きは2力と同じ）'; }
    else if(ang>179.5){ if(lr<0.05){ l1='同じ大きさで反対向きの2力 → 合力は0 N（2力はつり合っている）'; l2='一直線上で反対向きのとき、合力はいちばん小さい'; } else { l1='反対向きの2力の合力は、2力の差　'+f1(Math.max(la,lb))+'−'+f1(Math.min(la,lb))+'＝'+f1(lr)+' N'; l2='合力の向きは、大きいほうの力（力'+(la>lb?'A':'B')+'）と同じ向き'; } }
    else { l1='力Aと力Bを2辺とする平行四辺形の対角線が、合力（紫の矢印）'; l2=touched.gousei?'2力の間の角度を広げるほど、合力は小さくなる（いま '+Math.round(ang)+'° → 合力 '+f1(lr)+' N）':'矢印の先（○）を指でドラッグ。下のスライダーで2力の間の角度を変えられます'; }
    info(l1,l2); }

  // ================= ② 力の分解 =================
  const O2={x:200,y:280}, RH=172;
  const S2={f:[4,3],da:0,db:90,auto:false};
  const PRE2={right:{f:[4,3],da:0,db:90},slope:{f:[0,-5],da:-30,db:-120},open:{f:[0,4],da:30,db:150}};
  function reset2(k){ const p=PRE2[k||$('dirSel').value]||PRE2.right; S2.f=p.f.slice(); S2.da=p.da; S2.db=p.db; S2.auto=false; }
  function lineGap(da,db){ const d=(((da-db)%180)+180)%180; return Math.min(d,180-d); }
  function rayGap(){ return Math.abs((((S2.da-S2.db)%360)+540)%360-180); }
  function comp2(){ const ua=[Math.cos(S2.da*RAD),Math.sin(S2.da*RAD)], ub=[Math.cos(S2.db*RAD),Math.sin(S2.db*RAD)], det=ua[0]*ub[1]-ua[1]*ub[0], f=S2.f, a=(f[0]*ub[1]-f[1]*ub[0])/det, b=(ua[0]*f[1]-ua[1]*f[0])/det; return {ua:ua,ub:ub,a:a,b:b,ca:[a*ua[0],a*ua[1]],cb:[b*ub[0],b*ub[1]]}; }
  function handle(O,u,col,ch){ const x=O.x+u[0]*RH, y=O.y-u[1]*RH; if(!touched[mode]){ ctx.globalAlpha=0.5-0.3*Math.sin(T*4); circ(x,y,19+3*Math.sin(T*4)); ctx.strokeStyle=col; ctx.lineWidth=2.5; ctx.stroke(); ctx.globalAlpha=1; } circ(x,y,13); ctx.fillStyle=col; ctx.fill(); ctx.strokeStyle='#fff'; ctx.lineWidth=2; ctx.stroke(); tx(ch,x,y+4.5,13,'#fff','center',true); }
  function drawBunkai(){ const O=O2, f=S2.f, c=comp2(), lf=hyp(f), pf=sc(O,f), pa=sc(O,c.ca), pb=sc(O,c.cb); gridBg(O.x,O.y);
    ctx.save(); ctx.beginPath(); ctx.rect(6,64,438,H-70); ctx.clip();
    [[c.ua,CA],[c.ub,CB]].forEach(function(q){ ctx.setLineDash([3,5]); ctx.strokeStyle=q[1]; ctx.globalAlpha=0.55; ctx.lineWidth=1.6; ctx.beginPath(); ctx.moveTo(O.x-q[0][0]*700,O.y+q[0][1]*700); ctx.lineTo(O.x+q[0][0]*700,O.y-q[0][1]*700); ctx.stroke(); ctx.setLineDash([]); ctx.globalAlpha=1; });
    ctx.fillStyle='rgba(124,58,237,.07)'; ctx.beginPath(); ctx.moveTo(O.x,O.y); ctx.lineTo(pa[0],pa[1]); ctx.lineTo(pf[0],pf[1]); ctx.lineTo(pb[0],pb[1]); ctx.closePath(); ctx.fill();
    dline(pf[0],pf[1],pa[0],pa[1],'#64748b'); dline(pf[0],pf[1],pb[0],pb[1],'#64748b');
    arrow(O.x,O.y,pf[0],pf[1],CR,6.5,10);
    arrow(O.x,O.y,pa[0],pa[1],CA,5,8.5,null,G); arrow(O.x,O.y,pb[0],pb[1],CB,5,8.5,null,G);
    circ(O.x,O.y,5.5); ctx.fillStyle=INK; ctx.fill();
    grip(pf[0],pf[1],f[0]/lf,-f[1]/lf,CR);
    if(Math.abs(c.a)>0.05) labSide('分力A',pa,c.ca,c.cb,CA); if(Math.abs(c.b)>0.05) labSide('分力B',pb,c.cb,c.ca,CB); lab('力F',pf,f,[0,0],0,CR);
    ctx.restore();
    handle(O,c.ua,CA,'A'); handle(O,c.ub,CB,'B');
    scaleKey(26,H-22);
    const gap=Math.round(rayGap());
    panel(452,70,178,112); row(452,95,178,'もとの力F',f1(lf)+' N',CR,true); row(452,120,178,'分力A',f1(Math.abs(c.a))+' N',CA); row(452,144,178,'分力B',f1(Math.abs(c.b))+' N',CB); row(452,168,178,'2方向の間の角度',gap+'°','#334155');
    panel(452,188,178,86); tx('分力の大きさの和',462,208,11.5,SUB,'left',true); tx(f1(Math.abs(c.a))+'＋'+f1(Math.abs(c.b))+'＝'+f1(Math.abs(c.a)+Math.abs(c.b))+' N',462,226,13,INK,'left',true);
    tx(Math.abs(Math.abs(c.a)+Math.abs(c.b)-lf)<0.05?'（もとの力Fと同じ）':'もとの力F（'+f1(lf)+' N）とは',462,246,11.5,SUB,'left',false); if(Math.abs(Math.abs(c.a)+Math.abs(c.b)-lf)>=0.05) tx('等しくならない',462,262,11.5,SUB,'left',false);
    panel(452,280,178,198); tx('作図のしかた',462,301,12.5,INK,'left',true);
    ['① 力Fの矢印の先を通り、','　 方向Bに平行な線を引く','② 同じ先を通り、','　 方向Aに平行な線を引く','③ 力Fを対角線とする','　 平行四辺形ができる','④ その2辺が、分力Aと','　 分力B'].forEach(function(s,i){ tx(s,462,322+i*19.5,11.5,'#334155','left',false); });
    let l1='力Fを対角線とする平行四辺形の2辺が、分力Aと分力B', l2;
    if(Math.abs(c.b)<0.05||Math.abs(c.a)<0.05) l1='力Fが方向'+(Math.abs(c.b)<0.05?'A':'B')+'と同じ向きなので、分力'+(Math.abs(c.b)<0.05?'B':'A')+'は0 N';
    else if(!inReg(pa)||!inReg(pb)) l1='2方向の間の角度が小さい（または180°に近い）と、分力はとても大きくなる';
    l2=touched.bunkai?'分ける方向を変えると、同じ力Fでも分力の大きさが変わる（Ⓐ・Ⓑをドラッグして回す）':'力Fの矢印の先（○）と、方向を決めるⒶ・Ⓑを指でドラッグできます';
    info(l1,l2); }

  // ================= ③ 斜面上の台車 =================
  const P0={x:372,y:350}, SL=285, KN=22, HC=21, S0=92, RUNPX=150, SLOW=0.25, GA=9.8;
  const S3={th:30,w:5,st:'hold',t:0,s:0,v:0,dots:[],tEnd:0,vEnd:0};
  function reset3(){ S3.st='hold'; S3.t=0; S3.s=0; S3.v=0; S3.dots=[]; }
  function step3(dt){ if(S3.st!=='run') return; const a=GA*Math.sin(S3.th*RAD); S3.t+=dt*SLOW; if(a<1e-6){ S3.s=0; S3.v=0; return; }
    const tE=Math.sqrt(2/a); let fin=false; if(S3.t>=tE){ S3.t=tE; fin=true; }
    S3.s=Math.min(1,0.5*a*S3.t*S3.t); S3.v=a*S3.t; const n=Math.floor(S3.t/0.1+1e-9); while(S3.dots.length<n){ const tk=(S3.dots.length+1)*0.1; S3.dots.push(0.5*a*tk*tk); }
    if(fin){ S3.s=1; S3.st='done'; S3.tEnd=tE; S3.vEnd=a*tE; syncUI(); } }
  function geo3(){ const th=S3.th*RAD, c=Math.cos(th), s=Math.sin(th); return {th:th,c:c,s:s,tx:P0.x-SL*c,ty:P0.y-SL*s}; }
  function drawShamen(){ const g=geo3(), c=g.c, s=g.s, w=S3.w, par=w*s, per=w*c, al=S0+S3.s*RUNPX; ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H);
    ctx.fillStyle='#e2e8f0'; ctx.fillRect(14,P0.y,402,8); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(14,P0.y); ctx.lineTo(416,P0.y); ctx.stroke();
    ctx.fillStyle='#ede9e3'; ctx.beginPath(); ctx.moveTo(g.tx,g.ty); ctx.lineTo(P0.x,P0.y); ctx.lineTo(g.tx,P0.y); ctx.closePath(); ctx.fill(); ctx.strokeStyle='#a8a29e'; ctx.lineWidth=1.2; ctx.stroke();
    ctx.strokeStyle='#78716c'; ctx.lineWidth=4; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(g.tx,g.ty); ctx.lineTo(P0.x,P0.y); ctx.stroke(); ctx.lineCap='butt';
    if(S3.th>0){ ctx.strokeStyle='#475569'; ctx.lineWidth=2; ctx.beginPath(); ctx.arc(P0.x,P0.y,52,PI,PI+g.th,false); ctx.stroke(); }
    if(S3.th>=20) tx(S3.th+'°',P0.x-76,P0.y-8,14,'#334155','center',true); else tag('斜面の角度 '+S3.th+'°',22,P0.y+30,13,'#334155','left',null,424);
    // 斜面にそった座標でかくもの（x：斜面の上のはしからのきょり、y：マイナスが斜面の外側）
    ctx.save(); ctx.translate(g.tx,g.ty); ctx.rotate(g.th);
    ctx.fillStyle='#57534e'; ctx.fillRect(SL-13,-18,8,18); ctx.fillRect(2,-30,5,30);
    S3.dots.forEach(function(d){ circ(S0+d*RUNPX,9,3.2); ctx.fillStyle='#0e7490'; ctx.fill(); }); if(S3.st!=='hold'){ circ(S0,9,3.2); ctx.fillStyle='#0e7490'; ctx.fill(); }
    if(S3.st==='hold'){ ctx.strokeStyle='#64748b'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(7,-HC); ctx.lineTo(16,-HC); ctx.moveTo(52,-HC); ctx.lineTo(al-28,-HC); ctx.stroke();
      ctx.fillStyle='#f1f5f9'; ctx.strokeStyle='#475569'; ctx.lineWidth=1.5; rr(16,-HC-9,36,18,5); ctx.fill(); ctx.stroke(); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1; ctx.beginPath(); for(let i=22;i<=46;i+=4){ ctx.moveTo(i,-HC-5); ctx.lineTo(i,-HC+5); } ctx.stroke();
      const px=22+24*clamp(par/5,0,1); ctx.strokeStyle=CR; ctx.lineWidth=2.5; ctx.beginPath(); ctx.moveTo(px,-HC-8); ctx.lineTo(px,-HC+8); ctx.stroke(); }
    ctx.fillStyle='#38bdf8'; ctx.strokeStyle='#0369a1'; ctx.lineWidth=1.8; rr(al-28,-HC-12,56,20,4); ctx.fill(); ctx.stroke();
    [al-17,al+17].forEach(function(x){ circ(x,-7,7); ctx.fillStyle='#334155'; ctx.fill(); circ(x,-7,2.4); ctx.fillStyle='#cbd5e1'; ctx.fill(); });
    ctx.restore();
    const cx=g.tx+c*al+s*HC, cy=g.ty+s*al-c*HC, k=KN;
    const gt=[cx,cy+w*k], pt=[cx+c*par*k,cy+s*par*k], vt=[cx-s*per*k,cy+c*per*k];
    if(par>0.02&&per>0.02){ dline(gt[0],gt[1],pt[0],pt[1],'#64748b'); dline(gt[0],gt[1],vt[0],vt[1],'#64748b');
      ctx.strokeStyle='#64748b'; ctx.lineWidth=1.3; ctx.beginPath(); ctx.moveTo(cx+c*9,cy+s*9); ctx.lineTo(cx+c*9-s*9,cy+s*9+c*9); ctx.lineTo(cx-s*9,cy+c*9); ctx.stroke();
      ctx.strokeStyle='#475569'; ctx.lineWidth=1.6; ctx.beginPath(); ctx.arc(cx,cy,34,PI/2,PI/2+g.th,false); ctx.stroke(); }
    const q=[cx-s*HC+c*12,cy+c*HC+s*12], nt=[q[0]+s*per*k,q[1]-c*per*k];
    arrow(q[0],q[1],nt[0],nt[1],CG,4.5,8,null,k);
    arrow(cx,cy,vt[0],vt[1],CB,4.5,8,null,k);
    arrow(cx,cy,pt[0],pt[1],CO,4.5,8,null,k);
    arrow(cx,cy,gt[0],gt[1],CA,6,9.5,null,k);
    let st=null; if(S3.st==='hold'&&par>0.02){ const r0=[cx+s*27,cy-c*27]; st=[r0[0]-c*par*k,r0[1]-s*par*k]; arrow(r0[0],r0[1],st[0],st[1],CR,4.5,8,null,k); }
    circ(cx,cy,4); ctx.fillStyle=INK; ctx.fill();
    tag('重力 '+f1(w)+' N',gt[0],gt[1]+19,12.5,CA,'center',null,424);
    if(per>0.05) tag('垂直 '+f1(per)+' N',vt[0]-11,vt[1]+(S3.th<8?-6:10),12.5,CB,'right',null,424);
    if(par>0.05) tag('平行 '+f1(par)+' N',pt[0]+c*8+4,pt[1]+s*8+(S3.th<25?-8:12),12.5,CO,'left',null,424);
    if(per>0.05) tag('垂直抗力 '+f1(per)+' N',nt[0]+s*10+(s>0.3?4:0),nt[1]-c*10,12.5,CG,s>0.3?'left':'center',null,424);
    if(st){ if(S3.th<25) tag('ばねばかり '+f1(par)+' N',st[0]-9,st[1]+2,12.5,CR,'right',null,424); else tag('ばねばかり '+f1(par)+' N',st[0]+s*12,st[1]-c*12+2,12.5,CR,'center',null,424); }
    // 上のはし（角度を変えるつまみ）
    if(!touched.shamen){ ctx.globalAlpha=0.5-0.3*Math.sin(T*4); circ(g.tx,g.ty,19+3*Math.sin(T*4)); ctx.strokeStyle='#0e7490'; ctx.lineWidth=2.5; ctx.stroke(); ctx.globalAlpha=1; }
    circ(g.tx,g.ty,12); ctx.fillStyle='#fff'; ctx.fill(); ctx.strokeStyle='#0e7490'; ctx.lineWidth=3; ctx.stroke(); tx('↕',g.tx,g.ty+5,14,'#0e7490','center',true);
    // 色の説明と、時間・速さ
    ctx.fillStyle=CO; ctx.fillRect(16,72,11,11); tx('平行＝斜面に平行な分力',31,82,11.5,'#334155','left',true); ctx.fillStyle=CB; ctx.fillRect(16,89,11,11); tx('垂直＝斜面に垂直な分力',31,99,11.5,'#334155','left',true);
    const rd=S3.st==='hold'?'摩擦や空気の抵抗は考えません。動きは実際の4分の1の速さで再生します。':'時間 '+f2(S3.t)+' 秒　速さ '+f2(S3.v)+' m/s　進んだきょり '+f2(S3.s)+' m（青い点は0.1秒ごとの位置）';
    tx(rd,16,H-8,fit(rd,12,S3.st!=='hold',400),S3.st==='hold'?SUB:INK,'left',S3.st!=='hold');
    // 表
    panel(424,68,208,174); const tt='重力 '+f1(w)+' N の分け方（計算した値）'; tx(tt,528,86,fit(tt,11.5,true,196),'#334155','center',true);
    tx('角度',452,104,11,SUB,'center',true); tx('平行な分力',517,104,11,CO,'center',true); tx('垂直な分力',591,104,11,CB,'center',true);
    for(let i=0;i<7;i++){ const a=i*10, y=121+i*15.5; if(a===S3.th){ ctx.fillStyle='#fef08a'; rr(430,y-12,196,15.5,4); ctx.fill(); } tx(a+'°',452,y,11.5,'#334155','center',a===S3.th); tx(f2(w*Math.sin(a*RAD))+' N',517,y,11.5,'#334155','center',a===S3.th); tx(f2(w*Math.cos(a*RAD))+' N',591,y,11.5,'#334155','center',a===S3.th); }
    ctx.fillStyle='#fef9c3'; rr(430,221,196,17,4); ctx.fill(); tx('いま '+S3.th+'°',452,234,11.5,INK,'center',true); tx(f2(par)+' N',517,234,12,CO,'center',true); tx(f2(per)+' N',591,234,12,CB,'center',true);
    mini(424,248,208,152,'斜面の角度と分力の大きさ',90,w,[0,30,60,90],[{col:CO,f:function(v){ return w*Math.sin(v*RAD); }},{col:CB,f:function(v){ return w*Math.cos(v*RAD); }}],S3.th,'斜面の角度');
    panel(424,406,208,76); tx('高校では三角比で表す',434,424,11.5,SUB,'left',true); tx('平行な分力＝W sinθ',434,443,12.5,CO,'left',true); tx('垂直な分力＝W cosθ',434,461,12.5,CB,'left',true); tx('W：重力の大きさ　θ：斜面の角度',434,476,10,SUB,'left',false);
    let l1, l2;
    if(S3.st==='hold'){ l1='重力（赤）を、斜面に平行な分力と垂直な分力に分ける'; l2=touched.shamen?'重力を対角線とする長方形をかくと分力が求められる。ばねばかりは、平行な分力と同じ大きさを示す':'斜面の上のはし（↕）を指でドラッグするか、下のスライダーで角度を変えられます'; }
    else if(S3.th===0){ l1='斜面が水平（0°）のとき、斜面に平行な分力は0 N → 台車は動き出さない'; l2='重力と垂直抗力がつり合っている。角度をつけてから、もう一度手をはなそう'; }
    else if(S3.st==='run'){ l1='手をはなすと、斜面に平行な分力によって台車がすべり出す'; l2='すべっている間も分力の大きさは変わらない → 速さは一定の割合でふえる（角度が大きいほど速くふえる）'; }
    else { l1='斜面の角度 '+S3.th+'°：1 mすべるのに '+f2(S3.tEnd)+' 秒、下での速さは '+f2(S3.vEnd)+' m/s'; l2='角度を変えて比べよう。垂直抗力（緑）は、斜面に垂直な分力（青）とつり合っている'; }
    info(l1,l2); }

  // ================= ④ 3力のつり合い =================
  const O4={x:230,y:280}, K4={x:320,y:318}, STR=238, WB=4;
  const S4={exp:'ring',a:[3,2],b:[-3,2],phi:60,pf:60,auto:false,dir:1};
  function reset4(){ S4.a=[3,2]; S4.b=[-3,2]; S4.phi=60; S4.auto=false; S4.dir=1; setSl('ang4',60); }
  function ok4(a,b){ const c=[-(a[0]+b[0]),-(a[1]+b[1])]; return hyp(a)>0.5&&hyp(b)>0.5&&[a,b,c].every(function(v){ return Math.abs(v[0])<=4.001&&Math.abs(v[1])<=4.001; }); }
  function scaleBody(tx_,ty_,ux,uy,col,ch){ const cx=tx_+ux*36, cy=ty_+uy*36; ctx.strokeStyle='#64748b'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(tx_,ty_); ctx.lineTo(cx-ux*20,cy-uy*20); ctx.stroke();
    ctx.save(); ctx.translate(cx,cy); ctx.rotate(Math.atan2(uy,ux)); ctx.fillStyle='#f1f5f9'; ctx.strokeStyle='#475569'; ctx.lineWidth=1.5; rr(-20,-10,42,20,6); ctx.fill(); ctx.stroke(); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1; ctx.beginPath(); for(let i=-15;i<=-3;i+=4){ ctx.moveTo(i,-6); ctx.lineTo(i,6); } ctx.stroke(); ctx.beginPath(); ctx.arc(27,0,5,0,PI2); ctx.strokeStyle='#475569'; ctx.lineWidth=2; ctx.stroke(); ctx.restore();
    circ(cx+ux*9,cy+uy*9,8.5); ctx.fillStyle=col; ctx.fill(); tx(ch,cx+ux*9,cy+uy*9+4.5,12,'#fff','center',true); }
  function drawRing(){ const O=O4, a=S4.a, b=S4.b, r=[a[0]+b[0],a[1]+b[1]], c=[-r[0],-r[1]], la=hyp(a), lb=hyp(b), lc=hyp(c); gridBg(O.x,O.y);
    const pa=sc(O,a), pb=sc(O,b), pr=sc(O,r), pc=sc(O,c), col=Math.abs(a[0]*b[1]-a[1]*b[0])/(la*lb)<0.035;
    if(!col){ ctx.fillStyle='rgba(124,58,237,.06)'; ctx.beginPath(); ctx.moveTo(O.x,O.y); ctx.lineTo(pa[0],pa[1]); ctx.lineTo(pr[0],pr[1]); ctx.lineTo(pb[0],pb[1]); ctx.closePath(); ctx.fill(); dline(pa[0],pa[1],pr[0],pr[1],'#94a3b8'); dline(pb[0],pb[1],pr[0],pr[1],'#94a3b8'); }
    if(lc>0.05){ ctx.globalAlpha=0.75; arrow(O.x,O.y,pr[0],pr[1],CR,3.5,8,[7,5]); ctx.globalAlpha=1; }
    [[a,pa,la,CA,'A'],[b,pb,lb,CB,'B'],[c,pc,lc,CG,'C']].forEach(function(q){ if(q[2]<0.05) return; scaleBody(q[1][0],q[1][1],q[0][0]/q[2],-q[0][1]/q[2],q[3],q[4]); });
    arrow(O.x,O.y,pc[0],pc[1],CG,5,8.5,null,G); arrow(O.x,O.y,pa[0],pa[1],CA,5,8.5,null,G); arrow(O.x,O.y,pb[0],pb[1],CB,5,8.5,null,G);
    circ(O.x,O.y,9); ctx.fillStyle='#fff'; ctx.fill(); ctx.strokeStyle='#334155'; ctx.lineWidth=4; ctx.stroke();
    grip(pa[0],pa[1],a[0]/la,-a[1]/la,CA); grip(pb[0],pb[1],b[0]/lb,-b[1]/lb,CB);
    if(lc>0.05&&!col){ const u=[r[0]/lc,-r[1]/lc]; tag('AとBの合力',clamp(pr[0]+u[0]*8-u[1]*30,50,400),clamp(pr[1]+u[1]*8+u[0]*30+5,86,H-10),12,CR,'center'); }
    scaleKey(26,H-22);
    panel(452,70,178,112); row(452,95,178,'力A',f1(la)+' N',CA); row(452,119,178,'力B',f1(lb)+' N',CB); row(452,143,178,'AとBの合力',f1(lc)+' N',CR); row(452,170,178,'力C',f1(lc)+' N',CG,true);
    panel(452,188,178,86); tx('つり合いの条件',462,208,12,INK,'left',true); tx('力Cは、AとBの合力と',462,227,11.5,'#334155','left',false); tx('同じ大きさ・逆向き・一直線上',462,244,11.5,'#334155','left',false); tx('→ 3力の合力は 0 N',462,263,12,INK,'left',true);
    // 3つの矢印をつなぐと閉じた三角形になる（高校：ベクトルの和が0）
    panel(452,280,178,198); tx('矢印をつなぐと…',462,300,12,INK,'left',true);
    const pts=[[0,0],a,r], xs=pts.map(function(p){ return p[0]; }), ys=pts.map(function(p){ return p[1]; }), x0=Math.min.apply(null,xs), x1=Math.max.apply(null,xs), y0=Math.min.apply(null,ys), y1=Math.max.apply(null,ys);
    const sk=Math.min(22,138/Math.max(0.5,x1-x0),100/Math.max(0.5,y1-y0)), mx=541-(x0+x1)/2*sk, my=372+(y0+y1)/2*sk, P=function(p){ return [mx+p[0]*sk,my-p[1]*sk]; }, q0=P([0,0]), q1=P(a), q2=P(r);
    arrow(q0[0],q0[1],q1[0],q1[1],CA,3.5,7); arrow(q1[0],q1[1],q2[0],q2[1],CB,3.5,7); if(lc>0.05) arrow(q2[0],q2[1],q0[0],q0[1],CG,3.5,7);
    tx(lc>0.05&&!col?'A→B→Cの順につなぐと、':'A→B→Cの順につなぐと、',462,444,11,SUB,'left',false); tx('出発点にもどる（合力0）',462,460,11,SUB,'left',false); tx('高校：力の三角形',462,474,10,SUB,'left',false);
    let l1='力Cは、力Aと力Bの合力（点線）と一直線上で逆向き・同じ大きさ', l2=touched.tsuriai?'3つの力がつり合うとき、どの2力の合力も、残りの1力とつり合っている':'リングを3本のばねばかりで引く実験。力A・力Bの矢印の先（○）を指でドラッグ';
    if(lc<0.05) l1='力Aと力Bだけでつり合っている → 3本目の力Cは0 N';
    info(l1,l2); }
  function drawBag(){ const K=K4; gridBg(K.x,K.y); const h=S4.phi/2*RAD, sn=Math.sin(h), cs=Math.cos(h), Tn=WB/(2*cs), off=S4.phi<4?8:0;
    ctx.strokeStyle='#78716c'; ctx.lineWidth=2.5; ctx.beginPath(); ctx.moveTo(K.x,K.y); ctx.lineTo(K.x,K.y+26); ctx.stroke();
    ctx.fillStyle='#fde68a'; ctx.strokeStyle='#b45309'; ctx.lineWidth=2; rr(K.x-36,K.y+26,72,56,9); ctx.fill(); ctx.stroke(); ctx.fillStyle='#f59e0b'; ctx.fillRect(K.x-36,K.y+40,72,5);
    tag('荷物（400 g）',K.x+46,K.y+60,12,'#92400e','left');
    const tA=[K.x-sn*Tn*G-off,K.y-cs*Tn*G], tB=[K.x+sn*Tn*G+off,K.y-cs*Tn*G], tR=[K.x,K.y-WB*G];
    [-1,1].forEach(function(sg){ const ex=K.x+sg*sn*STR+sg*off*2, ey=K.y-cs*STR; ctx.strokeStyle='#78716c'; ctx.lineWidth=2.5; ctx.beginPath(); ctx.moveTo(K.x+sg*off,K.y); ctx.lineTo(ex,ey); ctx.stroke();
      if(!touched.tsuriai){ ctx.globalAlpha=0.5-0.3*Math.sin(T*4); circ(ex,ey,21+3*Math.sin(T*4)); ctx.strokeStyle=sg<0?CA:CB; ctx.lineWidth=2.5; ctx.stroke(); ctx.globalAlpha=1; }
      circ(ex,ey,15); ctx.fillStyle='#f5c9a6'; ctx.fill(); ctx.strokeStyle='#b97a4e'; ctx.lineWidth=1.8; ctx.stroke(); tx(sg<0?'A':'B',ex,ey+5,13.5,'#7c2d12','center',true); });
    if(!off){ ctx.fillStyle='rgba(124,58,237,.06)'; ctx.beginPath(); ctx.moveTo(K.x,K.y); ctx.lineTo(tA[0],tA[1]); ctx.lineTo(tR[0],tR[1]); ctx.lineTo(tB[0],tB[1]); ctx.closePath(); ctx.fill(); dline(tA[0],tA[1],tR[0],tR[1],'#94a3b8'); dline(tB[0],tB[1],tR[0],tR[1],'#94a3b8'); }
    ctx.globalAlpha=0.8; arrow(K.x,K.y,tR[0],tR[1],CR,3.5,8,[7,5]); ctx.globalAlpha=1;
    arrow(K.x-off,K.y,tA[0],tA[1],CA,5,8.5,null,G); arrow(K.x+off,K.y,tB[0],tB[1],CB,5,8.5,null,G);
    arrow(K.x,K.y,K.x,K.y+WB*G,CO,6,9.5,null,G);
    circ(K.x,K.y,5.5); ctx.fillStyle=INK; ctx.fill();
    tag('2本の合力 '+f1(WB)+' N',K.x,tR[1]-12,12,CR,'center');
    const ly=S4.phi>130?-26:S4.phi>100?14:2; tag('ひもA '+f1(Tn)+' N',tA[0]-14,tA[1]-ly,12.5,CA,'right'); tag('ひもB '+f1(Tn)+' N',tB[0]+14,tB[1]-ly,12.5,CB,'left');
    tag('重力 '+f1(WB)+' N',K.x+12,K.y+WB*G+2,12.5,CO,'left');
    mini(10,350,190,128,'ひもの間の角度と、ひも1本が引く力',150,8,[0,50,100,150],[{col:CA,f:function(v){ return WB/(2*Math.cos(v/2*RAD)); }}],S4.phi,'ひもの間の角度');
    panel(444,366,188,112); row(444,389,188,'荷物の重力',f1(WB)+' N',CO); row(444,412,188,'ひもの間の角度',S4.phi+'°','#334155'); row(444,435,188,'2本の合力',f1(WB)+' N',CR); row(444,462,188,'ひも1本の力',f1(Tn)+' N',CA,true);
    scaleKey(462,348);
    let l1, l2='2本のひもが引く力の合力（点線）は、いつも荷物の重力と同じ大きさで逆向き（上向き '+f1(WB)+' N）';
    if(S4.phi===0) l1='ひもをそろえて真上に引くと、ひも1本の力は重力の半分（'+f1(Tn)+' N）';
    else if(S4.phi===120) l1='角度が120°のとき、ひも1本の力は荷物の重力と同じ大きさ（'+f1(Tn)+' N）になる';
    else l1='ひもの間の角度を広げるほど、ひも1本が引く力は大きくなる（いま '+S4.phi+'° → '+f1(Tn)+' N）';
    if(!touched.tsuriai) l2='荷物を2人で持つ例。手（Ⓐ・Ⓑ）を指でドラッグするか、スライダーで角度を変えられます';
    info(l1,l2); }

  function draw(){ if(mode==='gousei') drawGousei(); else if(mode==='bunkai') drawBunkai(); else if(mode==='shamen') drawShamen(); else if(S4.exp==='ring') drawRing(); else drawBag(); }
  function tick(dt){ T+=dt;
    if(mode==='gousei'&&S1.auto){ S1.af+=S1.dir*dt*26; if(S1.af>=180){ S1.af=180; S1.dir=-1; } if(S1.af<=0){ S1.af=0; S1.dir=1; } setAng1(S1.af); setSl('ang1',Math.round(S1.af/5)*5,Math.round(S1.af)+'°'); }
    else if(mode==='bunkai'&&S2.auto){ S2.db+=dt*22; let n=0; while(lineGap(S2.da,S2.db)<15&&n++<40) S2.db+=1; if(S2.db>180) S2.db-=360; }
    else if(mode==='shamen'){ step3(dt); }
    else if(mode==='tsuriai'&&S4.auto){
      if(S4.exp==='ring'){ const w=dt*24*RAD, c=Math.cos(w), s=Math.sin(w), b=S4.b; S4.b=[b[0]*c-b[1]*s,b[0]*s+b[1]*c]; }
      else { let p=S4.pf+S4.dir*dt*24; if(p>=150){ p=150; S4.dir=-1; } if(p<=0){ p=0; S4.dir=1; } S4.pf=p; S4.phi=Math.round(p); setSl('ang4',Math.round(p/5)*5,S4.phi+'°'); } } }

  // ---- 統計欄・ボタン・操作部 ----
  function setK(id,k){ const el=$(id); if(el&&el.parentNode){ const kk=el.parentNode.querySelector('.k'); if(kk) kk.textContent=k; } }
  function st4(a){ for(let i=0;i<4;i++){ setK('s'+(i+1),a[i][0]); setStat('s'+(i+1),a[i][1]); } }
  function setSl(id,v,txt){ const s=$(id); if(!s) return; s.value=v; const l=$(id+'L'); if(l) l.textContent=txt!=null?txt:(s.dataset.fmt?s.dataset.fmt.replace('{v}',s.value):s.value); }
  function upd(){
    if(mode==='gousei'){ const a=S1.a, b=S1.b, la=hyp(a), lb=hyp(b), lr=hyp([a[0]+b[0],a[1]+b[1]]), ang=Math.round(angAB(a,b));
      st4([['力Aの大きさ',f1(la)+' N'],['力Bの大きさ',f1(lb)+' N'],['2力の間の角度',ang+'°'],['合力の大きさ',f1(lr)+' N']]);
      setShare('【力の合成】'+f1(la)+' Nと'+f1(lb)+' Nの2力は、間の角度が'+ang+'°のとき合力'+f1(lr)+' N。角度を広げるほど合力は小さくなる｜シミュラボ'); }
    else if(mode==='bunkai'){ const c=comp2(), lf=hyp(S2.f);
      st4([['もとの力Fの大きさ',f1(lf)+' N'],['2方向の間の角度',Math.round(rayGap())+'°'],['分力Aの大きさ',f1(Math.abs(c.a))+' N'],['分力Bの大きさ',f1(Math.abs(c.b))+' N']]);
      setShare('【力の分解】'+f1(lf)+' Nの力を、間の角度'+Math.round(rayGap())+'°の2方向に分けると、分力は'+f1(Math.abs(c.a))+' Nと'+f1(Math.abs(c.b))+' N。分ける方向で分力は変わる｜シミュラボ'); }
    else if(mode==='shamen'){ const par=S3.w*Math.sin(S3.th*RAD), per=S3.w*Math.cos(S3.th*RAD);
      st4([['台車にはたらく重力',f1(S3.w)+' N'],['斜面の角度',S3.th+'°'],['斜面に垂直な分力（垂直抗力と同じ）',f2(per)+' N'],['斜面に平行な分力',f2(par)+' N']]);
      setShare('【斜面上の台車】重力'+f1(S3.w)+' Nの台車を'+S3.th+'°の斜面にのせると、斜面に平行な分力は'+f2(par)+' N、垂直な分力は'+f2(per)+' N。角度が大きいほど速くすべる｜シミュラボ'); }
    else if(S4.exp==='ring'){ const a=S4.a, b=S4.b, la=hyp(a), lb=hyp(b), lc=hyp([a[0]+b[0],a[1]+b[1]]);
      st4([['力Aの大きさ',f1(la)+' N'],['力Bの大きさ',f1(lb)+' N'],['AとBの合力',f1(lc)+' N'],['つり合う力Cの大きさ',f1(lc)+' N']]);
      setShare('【3力のつり合い】'+f1(la)+' Nと'+f1(lb)+' Nの2力につり合う3つ目の力は'+f1(lc)+' N。2力の合力と逆向きで同じ大きさ｜シミュラボ'); }
    else { const Tn=WB/(2*Math.cos(S4.phi/2*RAD));
      st4([['荷物にはたらく重力',f1(WB)+' N'],['ひもの間の角度',S4.phi+'°'],['2本のひもの合力',f1(WB)+' N'],['ひも1本が引く力',f1(Tn)+' N']]);
      setShare('【荷物を2人で持つ】重力'+f1(WB)+' Nの荷物を2本のひもで持つと、ひもの間の角度'+S4.phi+'°でひも1本の力は'+f1(Tn)+' N。角度が開くほど大きな力が要る｜シミュラボ'); } }
  function showF(id,on){ const el=$(id).closest('.field'); if(el) el.style.display=on?'':'none'; }
  function syncUI(){ document.querySelectorAll('.cg-tabs button').forEach(function(b){ b.classList.toggle('on',b.dataset.m===mode); });
    showF('ang1',mode==='gousei'); showF('dirSel',mode==='bunkai'); showF('th',mode==='shamen'); showF('massSel',mode==='shamen'); showF('expSel',mode==='tsuriai'); showF('ang4',mode==='tsuriai'&&S4.exp==='bag');
    const b1=$('b1'), b2=$('b2'); b1.disabled=false; b2.textContent='⏮ はじめから';
    if(mode==='gousei'){ b1.textContent=S1.auto?'■ 止める':'▶ 角度を自動で広げる'; }
    else if(mode==='bunkai'){ b1.textContent=S2.auto?'■ 止める':'▶ 方向Bを自動で回す'; }
    else if(mode==='shamen'){ b1.textContent=S3.st==='hold'?'✋ 手をはなす':S3.st==='run'?'すべっています…':'▶ もう一度すべらせる'; b1.disabled=S3.st==='run'&&S3.th>0; b2.textContent='⏮ 台車をもどす'; }
    else { b1.textContent=S4.auto?'■ 止める':(S4.exp==='ring'?'▶ 力Bを自動で回す':'▶ 角度を自動で広げる'); }
    upd(); }
  function setMode(m){ if(['gousei','bunkai','shamen','tsuriai'].indexOf(m)<0) return; mode=m; drag=null; S1.auto=false; S2.auto=false; S4.auto=false; if(m!=='shamen'&&S3.st==='run') reset3(); syncUI(); }
  document.querySelectorAll('.cg-tabs button').forEach(function(b){ b.addEventListener('click',function(){ setMode(b.dataset.m); }); });
  $('ang1').addEventListener('input',function(e){ S1.auto=false; touched.gousei=true; setAng1(+e.target.value); syncUI(); });
  $('dirSel').addEventListener('change',function(e){ reset2(e.target.value); syncUI(); });
  $('th').addEventListener('input',function(e){ S3.th=+e.target.value; touched.shamen=true; reset3(); syncUI(); });
  $('massSel').addEventListener('change',function(e){ S3.w=(+e.target.value)/100; reset3(); syncUI(); });
  $('expSel').addEventListener('change',function(e){ S4.exp=e.target.value==='bag'?'bag':'ring'; S4.auto=false; syncUI(); });
  $('ang4').addEventListener('input',function(e){ S4.auto=false; touched.tsuriai=true; S4.phi=+e.target.value; syncUI(); });
  function startAuto4(){ if(S4.exp==='ring'){ const lb=hyp(S4.b), k=Math.min(1,4.3/(Math.abs(S4.a[1])+lb),4.9/(Math.abs(S4.a[0])+lb)); S4.a=[S4.a[0]*k,S4.a[1]*k]; S4.b=[S4.b[0]*k,S4.b[1]*k]; } else { S4.pf=S4.phi; S4.dir=S4.phi>=150?-1:1; } S4.auto=true; }
  $('b1').addEventListener('click',function(){
    if(mode==='gousei'){ S1.auto=!S1.auto; if(S1.auto){ S1.af=angAB(S1.a,S1.b); S1.dir=S1.af>=180?-1:1; } touched.gousei=true; }
    else if(mode==='bunkai'){ S2.auto=!S2.auto; touched.bunkai=true; }
    else if(mode==='shamen'){ if(S3.st==='run'&&S3.th>0) return; reset3(); S3.st='run'; touched.shamen=true; }
    else { if(S4.auto) S4.auto=false; else startAuto4(); touched.tsuriai=true; }
    syncUI(); });
  $('b2').addEventListener('click',function(){
    if(mode==='gousei') reset1(); else if(mode==='bunkai') reset2(); else if(mode==='shamen') reset3(); else reset4();
    syncUI(); });
  // ---- 指・ペンでの操作 ----
  function near(x,y,p){ return Math.hypot(x-p[0],y-p[1]); }
  function pick(x,y,list){ let best=null, bd=50; list.forEach(function(q){ const d=near(x,y,q[1]); if(d<bd){ bd=d; best=q[0]; } }); return best; }
  function bagHand(sg){ const h=S4.phi/2*RAD; return [K4.x+sg*Math.sin(h)*STR,K4.y-Math.cos(h)*STR]; }
  cv.addEventListener('pointerdown',function(e){ const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr; let k=null;
    if(mode==='gousei'){ k=pick(x,y,[['a',sc(O1,S1.a)],['b',sc(O1,S1.b)]]); }
    else if(mode==='bunkai'){ const c=comp2(); k=pick(x,y,[['f',sc(O2,S2.f)],['da',[O2.x+c.ua[0]*RH,O2.y-c.ua[1]*RH]],['db',[O2.x+c.ub[0]*RH,O2.y-c.ub[1]*RH]]]); }
    else if(mode==='shamen'){ const g=geo3(); k=pick(x,y,[['top',[g.tx,g.ty]]]); }
    else if(S4.exp==='ring'){ const ea=sc(O4,S4.a), eb=sc(O4,S4.b), la=hyp(S4.a), lb=hyp(S4.b); k=pick(x,y,[['a',ea],['b',eb],['a',[ea[0]+S4.a[0]/la*36,ea[1]-S4.a[1]/la*36]],['b',[eb[0]+S4.b[0]/lb*36,eb[1]-S4.b[1]/lb*36]]]); }
    else { k=pick(x,y,[['hand',bagHand(-1)],['hand',bagHand(1)]]); }
    if(!k) return; drag={k:k}; touched[mode]=true; S1.auto=false; S2.auto=false; S4.auto=false; try{ cv.setPointerCapture(e.pointerId); }catch(_){ } syncUI(); });
  cv.addEventListener('pointermove',function(e){ if(!drag) return; const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr, k=drag.k;
    if(mode==='gousei'){ const v=snap1(O1,x,y,4.3); if(v[0]===0&&v[1]===0) return; const a=k==='a'?v:S1.a, b=k==='b'?v:S1.b; if(!inReg(sc(O1,[a[0]+b[0],a[1]+b[1]]))) return; S1.a=a; S1.b=b; const ang=angAB(a,b); S1.af=ang; setSl('ang1',Math.round(ang/5)*5,Math.round(ang)+'°'); }
    else if(mode==='bunkai'){ if(k==='f'){ const v=snap1(O2,x,y,5.4); if(v[0]===0&&v[1]===0) return; if(!inReg(sc(O2,v))) return; S2.f=v; }
      else { const d=Math.round(Math.atan2(O2.y-y,x-O2.x)/RAD/5)*5, da=k==='da'?d:S2.da, db=k==='db'?d:S2.db; if(lineGap(da,db)<15) return; S2.da=da; S2.db=db; } }
    else if(mode==='shamen'){ const th=clamp(Math.round(Math.atan2(P0.y-y,P0.x-x)/RAD),0,60); if(th!==S3.th){ S3.th=th; reset3(); setSl('th',th); syncUI(); } }
    else if(S4.exp==='ring'){ const v=snap1(O4,x,y,5.7); const a=k==='a'?v:S4.a, b=k==='b'?v:S4.b; if(!ok4(a,b)) return; S4.a=a; S4.b=b; }
    else { const ph=clamp(Math.round(2*Math.atan2(Math.abs(x-K4.x),Math.max(1,K4.y-y))/RAD/5)*5,0,150); S4.phi=ph; setSl('ang4',ph); }
    upd(); });
  function pup(){ if(drag){ drag=null; upd(); } }
  cv.addEventListener('pointerup',pup); cv.addEventListener('pointercancel',pup);
  function loop(t){ const dt=Math.min(0.05,(t-(lastT||t))/1000); lastT=t; tick(dt); draw(); if(t-lastStat>200){ lastStat=t; upd(); } requestAnimationFrame(loop); }
  reset1(); reset2('right'); syncUI(); draw(); requestAnimationFrame(loop);
  // 確認用：s＝現在の状態／set＝場面や設定を上書きして描き直す（知らないキーは無視）／step＝内部時間を進める
  window.__t={
    step:function(sec){ let r=sec; while(r>1e-9){ const d=Math.min(1/60,r); tick(d); r-=d; } draw(); upd(); },
    set:function(o){ o=o||{};
      if(o.mode) setMode(o.mode);
      if(o.a&&o.a.length===2) S1.a=[+o.a[0],+o.a[1]]; if(o.b&&o.b.length===2) S1.b=[+o.b[0],+o.b[1]];
      if(o.ang!=null) setAng1(clamp(+o.ang,0,180),o.ma,o.mb);
      if(o.a||o.b||o.ang!=null){ const g=angAB(S1.a,S1.b); S1.af=g; setSl('ang1',Math.round(g/5)*5,Math.round(g)+'°'); }
      if(o.dir&&PRE2[o.dir]){ $('dirSel').value=o.dir; reset2(o.dir); }
      if(o.f&&o.f.length===2) S2.f=[+o.f[0],+o.f[1]]; if(o.da!=null) S2.da=+o.da; if(o.db!=null) S2.db=+o.db;
      if(o.mass!=null){ S3.w=(+o.mass)/100; const m=$('massSel'); if(m) m.value=String(o.mass); reset3(); }
      if(o.th!=null){ S3.th=clamp(Math.round(+o.th),0,60); setSl('th',S3.th); reset3(); }
      if(o.run!=null){ reset3(); if(o.run) S3.st='run'; }
      if(o.t!=null&&S3.st==='run'){ S3.t=0; S3.dots=[]; let r=+o.t; while(r>1e-9&&S3.st==='run'){ const d=Math.min(0.01,r); step3(d/SLOW); r-=d; } }
      if(o.exp){ S4.exp=o.exp==='bag'?'bag':'ring'; $('expSel').value=S4.exp; }
      if(o.ra&&o.ra.length===2) S4.a=[+o.ra[0],+o.ra[1]]; if(o.rb&&o.rb.length===2) S4.b=[+o.rb[0],+o.rb[1]];
      if(o.phi!=null){ S4.phi=clamp(Math.round(+o.phi),0,150); setSl('ang4',Math.round(S4.phi/5)*5,S4.phi+'°'); }
      if(o.touched!=null){ Object.keys(touched).forEach(function(k){ touched[k]=!!o.touched; }); }
      if(o.auto!=null){ if(mode==='gousei'){ S1.auto=!!o.auto; S1.af=angAB(S1.a,S1.b); S1.dir=S1.af>=180?-1:1; } else if(mode==='bunkai'){ S2.auto=!!o.auto; } else if(mode==='tsuriai'){ if(o.auto) startAuto4(); else S4.auto=false; } }
      syncUI(); draw(); },
    get s(){ const a=S1.a, b=S1.b, c2=comp2(), ra=S4.a, rb=S4.b;
      return {mode:mode,T:T,
        gousei:{a:a.slice(),b:b.slice(),A:hyp(a),B:hyp(b),ang:angAB(a,b),R:hyp([a[0]+b[0],a[1]+b[1]]),r:[a[0]+b[0],a[1]+b[1]],auto:S1.auto},
        bunkai:{f:S2.f.slice(),F:hyp(S2.f),da:S2.da,db:S2.db,gap:rayGap(),compA:c2.a,compB:c2.b,ca:c2.ca,cb:c2.cb,auto:S2.auto},
        shamen:{th:S3.th,w:S3.w,par:S3.w*Math.sin(S3.th*RAD),per:S3.w*Math.cos(S3.th*RAD),normal:S3.w*Math.cos(S3.th*RAD),st:S3.st,t:S3.t,s:S3.s,v:S3.v,tEnd:S3.tEnd,vEnd:S3.vEnd,dots:S3.dots.slice()},
        tsuriai:{exp:S4.exp,a:ra.slice(),b:rb.slice(),c:[-(ra[0]+rb[0]),-(ra[1]+rb[1])],A:hyp(ra),B:hyp(rb),C:hyp([ra[0]+rb[0],ra[1]+rb[1]]),phi:S4.phi,W:WB,tension:WB/(2*Math.cos(S4.phi/2*RAD)),auto:S4.auto} }; } };
'''

# ---- 記事の表（Pythonで計算した値を入れる） ----
def _r(a, b, deg): return math.sqrt(a * a + b * b + 2 * a * b * math.cos(math.radians(deg)))
TBL_GOUSEI = T([["%d°" % d, "%.1f N" % _r(3, 3, d), "%.1f N" % _r(4, 3, d)] for d in (0, 30, 60, 90, 120, 150, 180)],
               ["2力の間の角度", "3 Nと3 Nの合力", "4 Nと3 Nの合力"])
TBL_SHAMEN = T([["%d°" % d, "%.2f N" % (5 * math.sin(math.radians(d))), "%.2f N" % (5 * math.cos(math.radians(d))),
                 "%.2f 秒" % math.sqrt(2 / (9.8 * math.sin(math.radians(d)))), "%.2f m/s" % math.sqrt(2 * 9.8 * math.sin(math.radians(d)))]
                for d in (10, 20, 30, 40, 50, 60)],
               ["斜面の角度", "斜面に平行な分力", "斜面に垂直な分力（＝垂直抗力）", "1 mすべる時間", "1 mすべったときの速さ"])
TBL_BAG = T([["%d°" % d, "%.1f N" % (4 / (2 * math.cos(math.radians(d / 2)))), "%.2f 倍" % (1 / (2 * math.cos(math.radians(d / 2))))]
             for d in (0, 30, 60, 90, 120, 150)],
            ["ひもの間の角度", "ひも1本が引く力（重力4 N）", "重力の何倍か"])

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>2つの力と同じはたらきをする1つの力を求めることを<b>力の合成</b>、求めた力を<b>合力</b>といいます。向きのちがう2力の合力は、2力を2辺とする<b>平行四辺形の対角線</b>で表されます。逆に、1つの力を、同じはたらきをする2つの力に分けることを<b>力の分解</b>、分けた力を<b>分力</b>といいます。斜面上の物体にはたらく重力は、<b>斜面に平行な分力</b>と<b>斜面に垂直な分力</b>に分解でき、斜面の角度が大きいほど、斜面に平行な分力が大きくなります。</p>
<p>単元：中学校 第1分野（5）運動とエネルギー ア（ア）力のつり合いと合成・分解「力の合成・分解」（中学3年）。高等学校 物理基礎（1）物体の運動とエネルギー「様々な力とその働き（力のつり合い）」でも使えます。4つの場面（力の合成・力の分解・斜面上の台車・3力のつり合い）を、タブで切りかえて確かめます。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：「④ 3力のつり合い」の「荷物を2人で持つ」で、ひもの間の角度を広げていき、ひも1本が引く力がどう変わるかを予想させます。荷物の重さは変わらないのに、なぜ大きな力が要るのかを問いにして、力の合成の学習につなげます。</li>
<li><b>展開</b>：「① 力の合成」で、2力の矢印の先を方眼の交点に合わせ、平行四辺形をノートに作図してから、画面の合力と比べます。「② 力の分解」では、分ける2方向を変えると分力がどう変わるかを調べます。ばねばかりを使った実物の実験の前後に、作図の確認として使えます。</li>
<li><b>まとめ</b>：「③ 斜面上の台車」で、斜面の角度を変えて重力の分力を調べ、手をはなして台車の速さのふえ方を比べます。斜面の運動（運動の規則性）の学習への橋わたしになります。</li>
</ul>
<p>生徒への問いの例</p>
<ol>
<li>3 Nと3 Nの2力の間の角度を0°から180°まで広げると、合力の大きさはどう変わりますか。合力が3 Nになるのは、角度が何度のときですか。</li>
<li>斜面の角度を大きくすると、斜面に平行な分力と斜面に垂直な分力は、それぞれどう変わりますか。重力の大きさは変わりますか。</li>
<li>荷物を2人で持つとき、2人が近づいて持つ場合と、はなれて持つ場合では、どちらが楽ですか。合力と分力の考え方で説明しましょう。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>力の合成（合力の求め方）</h3>
<p>一直線上にある2力の合力は、計算で求められます。<b>同じ向き</b>の2力の合力の大きさは2力の<b>和</b>で、向きは2力と同じです。<b>反対向き</b>の2力の合力の大きさは2力の<b>差</b>で、向きは大きいほうの力と同じです。同じ大きさで反対向きのときは、合力が0になり、2力はつり合っています。</p>
<p>一直線上にない2力の合力は、<b>作図</b>で求めます。2力の矢印を2辺とする平行四辺形をかくと、その対角線が合力を表します（力の平行四辺形の法則）。合力の大きさは、対角線の矢印の長さを測り、1 Nを表す長さ（このシミュレーションでは方眼の1目盛り）と比べて求めます。画面の合力の矢印には、1 Nごとの目盛りを入れてあります。</p>
''' + TBL_GOUSEI + P("2力の大きさが同じでも、<b>2力の間の角度が大きいほど、合力は小さく</b>なります。3 Nと3 Nの2力では、角度が120°のとき、合力もちょうど3 Nになります。") + '''
<h3>力の分解（分力の求め方）</h3>
<p>分力も作図で求めます。もとの力の矢印の先を通り、分けたい2方向にそれぞれ平行な線を引くと、もとの力を対角線とする平行四辺形ができます。その2辺が分力です。分ける方向の決め方によって、1つの力はいろいろな2力に分解できます。分力の大きさを足しても、もとの力の大きさになるとはかぎりません（たとえば、直角に交わる3 Nと4 Nの分力の合力は5 Nです）。</p>
<h3>斜面上の物体にはたらく力</h3>
<p>斜面上の台車にはたらく重力は、斜面に平行な分力と、斜面に垂直な分力に分解できます。重力の矢印を対角線とする長方形をかくと、2つの分力が求められます。斜面に垂直な分力は、斜面が台車をおし返す<b>垂直抗力</b>とつり合っています。そのため、台車を動かすはたらきをするのは、斜面に平行な分力だけです。</p>
<p>斜面の角度を大きくすると、斜面に平行な分力は大きくなり、斜面に垂直な分力は小さくなります。重力の大きさは変わりません。台車が斜面をすべっている間、斜面に平行な分力の大きさは変わらないので、台車の速さは一定の割合でふえていきます。斜面の角度が大きいほど、速さのふえ方は大きくなり、角度が90°になると自由落下になります。</p>
<p>下の表は、重力5 N（質量500 g）の台車について計算した値です。時間と速さは、摩擦や空気の抵抗がないものとして、止まっていた台車が斜面を1 mすべったときの値です。</p>
''' + TBL_SHAMEN + N(
    "<b>高校では</b>、三角比を使って分力を式で表します。重力の大きさを W、斜面の角度を θ とすると、斜面に平行な分力は <b>W sinθ</b>、斜面に垂直な分力は <b>W cosθ</b> です。台車の加速度は g sinθ（g は重力加速度 9.8 m/s²）で、質量にはよりません。2力のなす角が θ のときの合力の大きさは √(F<sub>1</sub>²＋F<sub>2</sub>²＋2F<sub>1</sub>F<sub>2</sub>cosθ) です。中学校では三角比を使わず、作図と、ばねばかりなどによる測定で調べます。") + '''
<h3>3力のつり合い</h3>
<p>1つの物体に3つの力がはたらいていて物体が動かないとき、3力はつり合っています。このとき、<b>どの2力の合力も、残りの1力と同じ大きさで逆向き、一直線上</b>にあります。リングを3本のばねばかりで引く実験では、2本のばねばかりが示す力を作図で合成すると、その合力が3本目のばねばかりの力とつり合うことが確かめられます。</p>
<p>荷物を2人で持つとき、2人が引く力の合力は、荷物にはたらく重力とつり合っています。合力の大きさは変わらないので、2人のうでやひもの間の角度が大きいほど、1人が引く力は大きくなります。下の表は、重力4 N（質量400 g）の荷物を、同じ長さの2本のひもで左右対称に持つときの値です。</p>
''' + TBL_BAG + N(
    "このシミュレーションでは、<b>質量100 gの物体にはたらく重力の大きさを1 N</b>としています（中学校の扱い。より正確には約0.98 N）。台車がすべる時間と速さは、重力加速度を9.8 m/s²として計算し、画面では実際の4分の1の速さで再生しています。摩擦や空気の抵抗、ひもやリングの重さは考えていません。「荷物を2人で持つ」の図では、3つの力が1点（ひもの結び目）にはたらくものとしてかいています。台車・荷物・手の大きさは、見やすいように実際の比率とは変えています。") + '''

<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」第1分野（5）運動とエネルギー ア（ア）力のつり合いと合成・分解「力の合成・分解」、（イ）運動の規則性（''' + A(MEXT_CHU, "中学校学習指導要領解説") + '''）</li>
<li>文部科学省「高等学校学習指導要領（平成30年告示）解説 理科編 理数編」物理基礎（1）物体の運動とエネルギー（イ）様々な力とその働き「力のつり合い」（''' + A(MEXT_KOU, "文部科学省 学習指導要領のページ") + '''）</li>
<li>中学校理科の教科書（第3学年「運動とエネルギー」の単元：力の合成と分解、斜面上の物体にはたらく力）</li>
<li>高等学校「物理基礎」の教科書（力の合成・分解、力のつり合い、斜面上の物体の運動）</li>
<li>国立天文台 編「理科年表」（標準重力加速度 9.80665 m/s²）</li>
</ul>
'''

sim(slug="chikara-gousei", cat="rika", emoji="📐", score=80,
    title="力の合成と分解のシミュレーター（力の平行四辺形・斜面上の物体・3力のつり合い）",
    title_tag="力の合成と分解のシミュレーター｜合力・分力の作図（力の平行四辺形）・斜面上の物体にはたらく力・3力のつり合い（中3理科・物理基礎）",
    meta_desc="2つの力の矢印を指で動かすと、平行四辺形と合力がその場で変わる。力の分解、斜面上の台車にはたらく重力の分力と垂直抗力、リングを3本のばねばかりで引く3力のつり合いまで、方眼（1目盛り1 N）で確かめる中3理科・物理基礎の無料シミュレーター。",
    og_title="力の合成と分解のシミュレーター（力の平行四辺形・斜面上の物体・3力のつり合い）",
    og_desc="力の矢印を指で動かすと、平行四辺形と合力がその場で変わる。力の分解、斜面上の台車の分力と垂直抗力、3力のつり合い、荷物を2人で持つときの力まで方眼で確かめられます。",
    card_desc="力の矢印を指で動かすと平行四辺形と合力が変わる。分解、斜面上の台車の分力、3力のつり合いまで方眼で確かめる。",
    lead="2つの力の矢印の先を指で動かすと、力の平行四辺形と合力の矢印がその場で変わります。1つの力を2方向に分ける「力の分解」、斜面上の台車にはたらく重力の分力と垂直抗力、リングを3本のばねばかりで引く「3力のつり合い」までを、4つの場面で確かめられます。方眼の1目盛りは1 Nです。",
    model="中3 力の合成・分解（運動とエネルギー）",
    level="中学3年、高校（物理基礎）",
    unit="中学校 第1分野（5）運動とエネルギー ア（ア）力のつり合いと合成・分解 ㋑力の合成・分解／高等学校 物理基礎（1）ア（イ）様々な力とその働き ㋑力のつり合い",
    canvas=STAGE,
    controls=slider("ang1", "2力の間の角度（力の大きさはそのまま）", 0, 180, 60, 5, "{v}°")
           + select("dirSel", "分ける2方向", [("right", "横と縦（直角に分ける）"), ("slope", "30°の斜面に平行・垂直（重力を分ける）"), ("open", "120°開いた2方向")])
           + slider("th", "斜面の角度", 0, 60, 30, 1, "{v}°")
           + select("massSel", "台車の質量", [("500", "500 g（重力 5 N）"), ("300", "300 g（重力 3 N）"), ("200", "200 g（重力 2 N）")])
           + select("expSel", "実験", [("ring", "リングを3本のばねばかりで引く"), ("bag", "荷物を2人で持つ（2本のひも）")])
           + slider("ang4", "ひもの間の角度", 0, 150, 60, 5, "{v}°"),
    buttons=btn("b1", "▶ 角度を自動で広げる", True) + btn("b2", "⏮ はじめから"),
    stats=stats([("s1", "力Aの大きさ", False), ("s2", "力Bの大きさ", False), ("s3", "2力の間の角度", False), ("s4", "合力の大きさ", True)]),
    legend="方眼の1目盛りは1 Nです（質量100 gの物体にはたらく重力を1 Nとしています）。①④は力の矢印の先、②は力Fの矢印の先と方向を決めるⒶ・Ⓑ、③は斜面の上のはしを、指でドラッグして動かせます。矢印についている細い目盛りは1 Nごとの印です。摩擦や空気の抵抗は考えていません。",
    article=ARTICLE,
    faqs=[("力の合成とは何ですか？合力はどうやって求めますか？", "2つの力と同じはたらきをする1つの力を求めることを力の合成といい、求めた力を合力といいます。一直線上の2力は、同じ向きなら和、反対向きなら差で求めます。向きのちがう2力は、2力の矢印を2辺とする平行四辺形をかき、その対角線を合力とします。"),
          ("2力の間の角度を大きくすると、合力はどうなりますか？", "2力の大きさが同じでも、間の角度が大きいほど合力は小さくなります。角度が0°（同じ向き）のとき合力はいちばん大きく、180°（反対向き）のときいちばん小さくなります。3 Nと3 Nの2力では、0°で6 N、90°で約4.2 N、120°で3 N、180°で0 Nです。"),
          ("力の分解とは何ですか？", "1つの力を、それと同じはたらきをする2つの力に分けることです。分けた力を分力といいます。もとの力の矢印を対角線とし、分けたい2方向を2辺とする平行四辺形をかくと、その2辺が分力になります。分ける方向によって、分力の大きさは変わります。"),
          ("斜面の角度を大きくすると、台車にはたらく力はどう変わりますか？", "台車にはたらく重力の大きさは変わりませんが、重力の斜面に平行な分力は大きくなり、斜面に垂直な分力は小さくなります。斜面に平行な分力が大きいほど、台車の速さのふえ方は大きくなります。重力5 Nの台車では、斜面に平行な分力は30°で2.50 N、60°で約4.33 Nです。"),
          ("垂直抗力とは何ですか？斜面上ではどの力とつり合っていますか？", "面が物体を、面に垂直な向きにおし返す力です。斜面上の物体では、垂直抗力は重力の斜面に垂直な分力とつり合っています。そのため、斜面にそって物体を動かすはたらきをするのは、重力の斜面に平行な分力だけです。"),
          ("荷物を2人で持つとき、はなれて持つと重く感じるのはなぜですか？", "2人が引く力の合力は、荷物にはたらく重力とつり合っていて、大きさは変わりません。2人のひも（うで）の間の角度が大きいほど、同じ合力をつくるのに必要な1人分の力が大きくなるからです。角度が120°のとき、1人が引く力は荷物の重力と同じ大きさになります。")],
    rel=[("kiroku-timer", "🛒", "記録タイマーと台車の運動シミュレーター（斜面の運動・自由落下）"),
         ("bane-nobi", "🪀", "ばねののびと力のシミュレーター（フックの法則・重さと質量）"),
         ("suiatsu-fuyuu", "🌊", "水圧と浮力のシミュレーター（ばねばかり・ゴム膜・ペットボトル）"),
         ("kassha-shigoto", "🏗️", "滑車と仕事の原理シミュレーター（仕事・仕事率）"),
         ("teko-tsuriai", "⚖️", "てこのつり合いシミュレーター")],
    js=JS)
