# -*- coding: utf-8 -*-
"""理科の授業向けシミュ（2026-12-04）放物運動
   houbutsu-undou … 高校 物理（1）様々な運動 ア（ア）平面内の運動と剛体のつり合い ㋑放物運動
                    高校 物理基礎（1）物体の運動とエネルギー ア（イ）様々な力とその働き ㋓物体の落下運動（水平投射・空気抵抗に定性的に触れる）
   ①水平投射（自由落下と同時に落ちる・0.1秒ごとの位置）②斜方投射（初速度と角度・速度の成分・最高点／滞空時間／水平到達距離・45°で最大・30°と60°）
   ③モンキーハンティング（ねらった的が同時に落ちると当たる）④空気抵抗（速さに比例する抵抗力）と、月・火星・木星の重力加速度
   どの画面にも x–t・y–t・vy–t グラフ。
   値：重力加速度 9.8 m/s²（高校教科書の値）。月 1.62・火星 3.69・木星 23.12 m/s² は NASA NSSDCA の各 Fact Sheet の
       Surface acceleration (eq)（木星は Acceleration (eq., 1 bar)）。
   仮に置いた値：④の球の質量 0.20 kg と抵抗力の比例定数 k（0〜0.50 kg/s）。抵抗力は速さに比例（f＝kv）とした。"""
import math, re
from common import slider, select, btn, stats, T, N, P

SIMS = []
def sim(**kw): SIMS.append(kw)

MEXT_KOU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1407074.htm"
NASA_FS = "https://nssdc.gsfc.nasa.gov/planetary/factsheet/"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)

G = 9.8                      # 重力加速度〔m/s²〕（高校教科書の値）
G_MOON, G_MARS, G_JUP = 1.62, 3.69, 23.12   # NASA NSSDCA Fact Sheet：Surface acceleration (eq)〔m/s²〕
MASS = 0.20                  # ④で仮に置いた球の質量〔kg〕

def numslider(id, label, mn, mx, val, step, unit):
    """数値の入力らん＋スライダー（計算問題の答え合わせ用に、0.1きざみの数値を直接入れられる）"""
    return ('<div class="field"><div class="slider-head"><label for="%s">%s</label>'
            '<span class="hb-num"><input type="number" id="%sN" inputmode="decimal" min="%s" max="%s" step="0.1" value="%s" aria-label="数値で入力">'
            '<span>%s</span></span></div>'
            '<input type="range" id="%s" min="%s" max="%s" value="%s" step="%s"></div>') % (id, label, id, mn, mx, val, unit, id, mn, mx, val, step)

STAGE = r'''
<style>
.hb-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.hb-tabs button{flex:1 1 auto;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 12px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink-2);cursor:pointer;min-height:40px;}
.hb-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
.lab-ctl .slider-head{align-items:center;}
.hb-num{display:inline-flex;align-items:center;gap:5px;font-weight:800;color:var(--teal-d);font-size:13px;}
.lab-ctl .field .hb-num input[type="number"]{width:82px;min-height:0;height:32px;box-sizing:border-box;padding:2px 7px;border:1.5px solid var(--line);border-radius:8px;font:inherit;font-size:16px;font-weight:800;color:var(--ink);text-align:right;background:#fff;}
.lab-ctl input[type=range]:disabled{opacity:.4;}
#s1,#s2,#s3,#s4{font-size:15.5px;line-height:1.4;}
/* iPad縦の最初の画面にボタンまで入るように、このページだけ間をつめる */
.panel>div:first-child{gap:9px!important;}
.panel .lab-badge{margin-bottom:0;}
.panel .lab-btns{margin-top:0;}
.panel .lab-ctl .field{margin-bottom:0;}
</style>
<div class="hb-tabs" role="tablist">
  <button type="button" data-m="suihei" class="on">① 水平投射</button>
  <button type="button" data-m="shahou">② 斜方投射</button>
  <button type="button" data-m="monkey">③ モンキーハンティング</button>
  <button type="button" data-m="teikou">④ 空気抵抗・重力</button>
</div>
<canvas id="cv" class="lab light" width="640" height="490" aria-label="放物運動のシミュレーション（矢印の先や的を指でドラッグして動かせます）"></canvas>
'''

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); const W=cv.width,H=cv.height; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
  const PI=Math.PI, PI2=PI*2, RAD=PI/180;
  // 重力加速度〔m/s²〕：地球は高校教科書の値。月・火星・木星は NASA NSSDCA の各 Fact Sheet「Surface acceleration (eq)」（木星は1 bar面）
  const GE=9.8, BODY={moon:{g:1.62,n:'月'},mars:{g:3.69,n:'火星'},jupiter:{g:23.12,n:'木星'}};
  const MASS=0.20;   // ④の球の質量〔kg〕（抵抗力 f＝kv の計算のために仮に置いた値）
  const VS=6;        // 発射の矢印：1 m/s を 6 px でかく
  const CA='#dc2626', CB='#2563eb', CO='#ea580c', CV='#7c3aed', CX='#059669', CY='#db2777', INK='#0f172a', SUB='#475569';
  const SX0=8, SX1=440, SY0=66, SY1=316, OY=290;   // 左上の図のわくと、地面の高さ

  // ---- 文字（{_0}＝下つき、{^2}＝上つき） ----
  function segs(s){ const out=[], re=/\{([\^_])([^}]*)\}/g; let i=0, m; while((m=re.exec(s))){ if(m.index>i) out.push([s.slice(i,m.index),0]); out.push([m[2],m[1]==='^'?1:-1]); i=re.lastIndex; } if(i<s.length) out.push([s.slice(i),0]); return out; }
  function tw(s,size,bold){ s=String(s); const b=bold?'bold ':''; if(s.indexOf('{')<0){ ctx.font=b+size+'px '+FF; return ctx.measureText(s).width; } let w=0; segs(s).forEach(function(q){ ctx.font=b+(q[1]?size*0.72:size)+'px '+FF; w+=ctx.measureText(q[0]).width; }); return w; }
  function tx(s,x,y,size,col,align,bold){ s=String(s); const b=bold?'bold ':''; ctx.fillStyle=col;
    if(s.indexOf('{')<0){ ctx.font=b+size+'px '+FF; ctx.textAlign=align||'left'; ctx.fillText(s,x,y); ctx.textAlign='left'; return; }
    ctx.textAlign='left'; const w=tw(s,size,bold); let cx=align==='right'?x-w:align==='center'?x-w/2:x;
    segs(s).forEach(function(q){ ctx.font=b+(q[1]?size*0.72:size)+'px '+FF; ctx.fillText(q[0],cx,y+(q[1]<0?size*0.24:q[1]>0?-size*0.36:0)); cx+=ctx.measureText(q[0]).width; }); }
  function fit(s,size,bold,maxw){ let z=size; while(z>8.5&&tw(s,z,bold)>maxw) z-=0.5; return z; }
  function rr(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function circ(x,y,r){ ctx.beginPath(); ctx.arc(x,y,r,0,PI2); }
  function tag(s,x,y,size,col,align,xmax,ymin){ const w=tw(s,size,true); let x0=align==='right'?x-w:align==='center'?x-w/2:x; x0=clamp(x0,SX0+7,(xmax||W)-w-8); y=Math.max(y,ymin||0); ctx.fillStyle='rgba(255,255,255,.93)'; rr(x0-5,y-size-2,w+10,size+8,6); ctx.fill(); tx(s,x0,y,size,col,'left',true); }
  function arrow(x1,y1,x2,y2,col,w,s,dash){ const dx=x2-x1, dy=y2-y1, l=Math.hypot(dx,dy); if(l<2.5) return;
    const ux=dx/l, uy=dy/l, hl=Math.min(s*1.7,l*0.62), hw=hl/1.7;
    ctx.strokeStyle=col; ctx.lineWidth=w; ctx.lineCap='butt'; if(dash) ctx.setLineDash(dash); ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2-ux*hl*0.85,y2-uy*hl*0.85); ctx.stroke(); ctx.setLineDash([]);
    ctx.fillStyle=col; ctx.beginPath(); ctx.moveTo(x2,y2); ctx.lineTo(x2-ux*hl-uy*hw,y2-uy*hl+ux*hw); ctx.lineTo(x2-ux*hl+uy*hw,y2-uy*hl-ux*hw); ctx.closePath(); ctx.fill(); }
  function dline(x1,y1,x2,y2,col,w,d){ ctx.setLineDash(d||[5,4]); ctx.strokeStyle=col; ctx.lineWidth=w||1.4; ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2,y2); ctx.stroke(); ctx.setLineDash([]); }
  function panel(x,y,w,h){ ctx.fillStyle='rgba(255,255,255,.97)'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(x,y,w,h,10); ctx.fill(); ctx.stroke(); }
  function info(l1,l2){ panel(8,8,W-16,52); tx(l1,W/2,29,fit(l1,14.5,true,W-36),INK,'center',true); tx(l2,W/2,49,fit(l2,12.5,false,W-36),SUB,'center',false); }
  function fx(v,d){ const k=Math.pow(10,d); let s=(Math.round(v*k)/k).toFixed(d); if(parseFloat(s)===0) s=(0).toFixed(d); return s.replace('-','−'); }
  function f1(v){ return fx(v,1); }
  function f2(v){ return fx(v,2); }
  // 有効数字3けた
  function sg(v){ const a=Math.abs(v); if(a<1e-9) return '0'; return fx(v,a>=99.95?0:a>=9.995?1:a>=0.9995?2:3); }
  function fdeg(v){ return Math.abs(v-Math.round(v))<1e-9?String(Math.round(v)):fx(v,1); }
  function plain(v){ return String(Math.round(v*10)/10); }

  // ---- 運動の式（空気抵抗なし：等加速度運動。あり：速さに比例する抵抗力 f＝kv、c＝k/m の解析解） ----
  function mkP(x0,y0,vx,vy,g,c){ return {x0:x0,y0:y0,vx:vx,vy:vy,g:g,c:c}; }
  function launch(v0,th,g,c){ const a=th*RAD; let cx=Math.cos(a), sy=Math.sin(a); if(th>=90) cx=0; if(th<=0) sy=0; return mkP(0,0,v0*cx,v0*sy,g,c); }
  function pos(p,t){ if(p.c<1e-9) return {x:p.x0+p.vx*t,y:p.y0+p.vy*t-0.5*p.g*t*t,vx:p.vx,vy:p.vy-p.g*t};
    const e=Math.exp(-p.c*t), vt=p.g/p.c; return {x:p.x0+p.vx/p.c*(1-e),y:p.y0+(p.vy+vt)/p.c*(1-e)-vt*t,vx:p.vx*e,vy:(p.vy+vt)*e-vt}; }
  function tPeak(p){ if(p.vy<=0) return 0; return p.c<1e-9?p.vy/p.g:Math.log(1+p.vy*p.c/p.g)/p.c; }
  function tLand(p){ if(p.y0<=1e-12&&p.vy<=1e-12) return 0;
    if(p.c<1e-9) return (p.vy+Math.sqrt(p.vy*p.vy+2*p.g*p.y0))/p.g;
    let lo=tPeak(p), hi=lo+0.5; while(pos(p,hi).y>0) hi=lo+(hi-lo)*2; for(let i=0;i<70;i++){ const m=(lo+hi)/2; if(pos(p,m).y>0) lo=m; else hi=m; } return (lo+hi)/2; }
  function summ(p){ const tp=tPeak(p), T=tLand(p), a=pos(p,tp), b=pos(p,T); return {tp:tp,H:a.y,T:T,R:b.x-p.x0,vxL:b.vx,vyL:b.vy,vL:T>0?Math.hypot(b.vx,b.vy):0}; }
  let bestC={key:''};
  function bestAngle(v0,g,c){ const key=v0+'|'+g+'|'+c; if(bestC.key===key) return bestC; let ba=45, bR=-1;
    if(c<1e-9){ bR=v0*v0/g; } else { for(let i=50;i<=600;i++){ const a=i/10, r=summ(launch(v0,a,g,c)).R; if(r>bR){ bR=r; ba=a; } } }
    bestC={key:key,a:ba,R:bR}; return bestC; }

  // ---- 状態 ----
  let mode='suihei', TT=0, lastT=0, drag=null, frozenW=null;
  const S1={v0:7,h:4.9};                         // ① 水平投射
  const S2={v0:20,th:30,cmp:false,traces:[]};    // ② 斜方投射（④と共通の初速度・角度）
  const S3={v0:14,L:9,Hm:4.5,fall:true};         // ③ モンキーハンティング
  const S4={sel:'drag',k:0.1};                   // ④ くらべる相手
  const RN={st:'ready',t:0};                     // ready／run／pause／done と、シミュの中の時刻〔s〕
  const touched={suihei:false,shahou:false,monkey:false,teikou:false};
  let PL=null;

  const WL=[0.2,0.5,1,2,3,5,8,12,16,20,25,30,40,50,60,80,100,120,160,200,250,300,400,500,600,800,1000,1200,1600,2000];
  function pickW(need){ for(let i=0;i<WL.length;i++) if(WL[i]>=need) return WL[i]; return WL[WL.length-1]; }
  function nstep(raw){ const p=Math.pow(10,Math.floor(Math.log10(raw))), m=raw/p; return (m<=1.0001?1:m<=2.0001?2:m<=5.0001?5:10)*p; }
  function gstep(raw){ const p=Math.pow(10,Math.floor(Math.log10(raw))), m=raw/p; return (m<1.42?1:m<3.17?2:m<7.08?5:10)*p; }
  function rateFor(te){ if(te<=0) return 1; const c=[0.1,0.25,0.5,1,2,4,8,16,32]; let b=1, bd=1e9; c.forEach(function(r){ const d=Math.abs(Math.log(te/r/4)); if(d<bd){ bd=d; b=r; } }); return b; }
  function rateTxt(r){ return r===1?'実際と同じ速さ':r<1?'実際の1/'+Math.round(1/r)+'の速さ':'実際の'+r+'倍の速さ'; }
  function markFor(te){ const c=[0.1,0.2,0.5,1,2,5,10]; for(let i=0;i<c.length;i++) if(te/c[i]<=40) return c[i]; return 20; }
  function fmk(t){ return PL.mk<1?fx(t,1):fx(t,0); }
  function niceT(te){ const c=[0.5,0.6,0.8,1,1.2,1.5,2,2.5,3,4,5,6,8,10,12,15,20,25,30,40,50,60,80,100,120,150,200,300,400,600]; for(let i=0;i<c.length;i++) if(c[i]>=te-1e-9) return c[i]; return Math.ceil(te/100)*100; }
  function plan(){ const P={ox:46,objs:[]};
    if(mode==='suihei'){ const h=S1.h, v0=S1.v0, tf=Math.sqrt(2*h/GE);
      P.ox=96; P.pA=mkP(0,h,0,0,GE,0); P.pB=mkP(0,h,v0,0,GE,0); P.tf=tf; P.R=v0*tf; P.vy=GE*tf; P.vL=Math.hypot(v0,P.vy); P.ang=Math.atan2(P.vy,v0)/RAD;
      P.objs=[{p:P.pA,tEnd:tf,col:CA},{p:P.pB,tEnd:tf,col:CB}]; P.tEnd=tf; P.need=Math.max(1.1*P.R,1.85*h); }
    else if(mode==='shahou'){ const p=launch(S2.v0,S2.th,GE,0), s=summ(p); P.p=p; P.s=s; P.objs=[{p:p,tEnd:s.T,col:CB}]; P.tEnd=s.T; P.need=1.08*S2.v0*S2.v0/GE; }
    else if(mode==='monkey'){ const L=S3.L, Hm=S3.Hm, v0=S3.v0, th=Math.atan2(Hm,L), D=Math.hypot(L,Hm), p=mkP(0,0,v0*Math.cos(th),v0*Math.sin(th),GE,0), pm=mkP(L,Hm,0,0,GE,0);
      const tH=D/v0, drop=0.5*GE*tH*tH, yH=Hm-drop, tLB=2*p.vy/GE, tLM=Math.sqrt(2*Hm/GE);
      P.th=th/RAD; P.D=D; P.p=p; P.pm=pm; P.tH=tH; P.yH=yH; P.drop=drop; P.tLB=tLB; P.tLM=tLM; P.reach=yH>=0;
      if(S3.fall){ P.hit=yH>=0; P.tEnd=P.hit?tH:tLM; P.objs=[{p:p,tEnd:P.hit?tH:tLB,col:CB},{p:pm,tEnd:P.hit?tH:tLM,col:CA}]; }
      else { P.hit=false; P.tEnd=Math.min(tLB,11.8/p.vx); P.objs=[{p:p,tEnd:P.tEnd,col:CB},{p:pm,tEnd:0,col:CA}]; }
      P.need=12; }
    else { const b=BODY[S4.sel]||null, g2=b?b.g:GE, c2=b?0:S4.k/MASS, p1=launch(S2.v0,S2.th,GE,0), p2=launch(S2.v0,S2.th,g2,c2);
      P.p1=p1; P.p2=p2; P.s1=summ(p1); P.s2=summ(p2); P.g2=g2; P.c2=c2; P.body=b; P.n1=b?'地球':'抵抗なし'; P.n2=b?b.n:'抵抗あり';
      P.best=b?null:bestAngle(S2.v0,GE,c2);
      P.objs=[{p:p1,tEnd:P.s1.T,col:CB},{p:p2,tEnd:P.s2.T,col:CO}]; P.tEnd=Math.max(P.s1.T,P.s2.T); P.need=1.08*S2.v0*S2.v0/Math.min(GE,g2); }
    P.Wm=frozenW||pickW(P.need); P.sc=(SX1-12-P.ox)/P.Wm; P.gs=gstep(P.Wm/9); P.rate=rateFor(P.tEnd); P.mk=markFor(P.tEnd); P.tmax=niceT(P.tEnd); return P; }
  function wx(x){ return PL.ox+x*PL.sc; }
  function wy(y){ return OY-y*PL.sc; }
  function at(o,t){ const q=pos(o.p,Math.min(t,o.tEnd)); if(q.y<0) q.y=0; return q; }

  // ---- 図の部品 ----
  function clipScene(){ ctx.beginPath(); ctx.rect(SX0+1,SY0+1,SX1-SX0-2,SY1-SY0-2); ctx.clip(); }
  function sceneBase(){ const P=PL; ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H);
    ctx.fillStyle='#fff'; rr(SX0,SY0,SX1-SX0,SY1-SY0,10); ctx.fill();
    ctx.save(); rr(SX0,SY0,SX1-SX0,SY1-SY0,10); ctx.clip();
    const gs=P.gs, dec=gs<0.1?2:gs<1?1:0, ev=gs*P.sc<27?2:1;
    ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1; ctx.beginPath();
    for(let k=0; wx(k*gs)<=SX1; k++){ const x=Math.round(wx(k*gs))+0.5; ctx.moveTo(x,SY0); ctx.lineTo(x,OY); }
    for(let k=1; wy(k*gs)>=SY0; k++){ const y=Math.round(wy(k*gs))+0.5; ctx.moveTo(SX0,y); ctx.lineTo(SX1,y); }
    ctx.stroke();
    ctx.fillStyle='#e7e5e4'; ctx.fillRect(SX0,OY,SX1-SX0,SY1-OY); ctx.strokeStyle='#78716c'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(SX0,OY); ctx.lineTo(SX1,OY); ctx.stroke();
    for(let k=0; wx(k*gs)<=SX1-30; k+=ev) tx((k*gs).toFixed(dec),wx(k*gs),OY+16,10.5,'#57534e','center',false);
    tx('〔m〕',SX1-5,OY+16,10.5,'#57534e','right',true);
    for(let k=ev; wy(k*gs)>=SY0+14; k+=ev) tx((k*gs).toFixed(dec),39,wy(k*gs)+4,10.5,'#64748b','right',false);
    ctx.restore(); }
  function sceneFrame(){ ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(SX0,SY0,SX1-SX0,SY1-SY0,10); ctx.stroke(); }
  function path(p,te,col,w,dash,alpha){ if(te<=0) return; ctx.save(); ctx.globalAlpha=alpha==null?1:alpha; ctx.strokeStyle=col; ctx.lineWidth=w; ctx.lineJoin='round'; if(dash) ctx.setLineDash(dash); ctx.beginPath();
    const n=72; for(let i=0;i<=n;i++){ const q=pos(p,te*i/n), X=wx(q.x), Y=wy(Math.max(0,q.y)); if(i) ctx.lineTo(X,Y); else ctx.moveTo(X,Y); } ctx.stroke(); ctx.restore(); }
  function marks(o,t,r){ const n=Math.floor(Math.min(t,o.tEnd)/PL.mk+1e-9); ctx.fillStyle=o.col; ctx.globalAlpha=0.5; for(let k=0;k<=n;k++){ const q=pos(o.p,k*PL.mk); circ(wx(q.x),wy(q.y),r||3.6); ctx.fill(); } ctx.globalAlpha=1; }
  function ball(q,col,ch){ const X=wx(q.x), Y=wy(q.y); circ(X,Y,8); ctx.fillStyle=col; ctx.fill(); ctx.strokeStyle='#fff'; ctx.lineWidth=1.6; ctx.stroke(); if(ch) tx(ch,X,Y+3.8,10.5,'#fff','center',true); }
  function grip(x,y,col,key){ if(!touched[key]){ ctx.globalAlpha=0.5-0.3*Math.sin(TT*4); circ(x,y,20+3*Math.sin(TT*4)); ctx.strokeStyle=col; ctx.lineWidth=2.5; ctx.stroke(); ctx.globalAlpha=1; } ctx.globalAlpha=0.55; circ(x,y,14); ctx.strokeStyle=col; ctx.lineWidth=2; ctx.stroke(); ctx.globalAlpha=1; }
  // 速度の矢印（緑＝水平成分、ピンク＝鉛直成分、紫＝速度）
  function velArrows(x,y,vx,vy,k){ const ex=x+vx*k, ey=y-vy*k; if(Math.abs(vx*k)>3&&Math.abs(vy*k)>3){ dline(ex,y,ex,ey,'#94a3b8',1.2,[3,3]); dline(x,ey,ex,ey,'#94a3b8',1.2,[3,3]); }
    arrow(x,y,ex,y,CX,3.5,7); arrow(x,y,x,ey,CY,3.5,7); arrow(x,y,ex,ey,CV,4,8); }
  function launchArrow(key,fly){ const v0=S2.v0, th=S2.th, a=th*RAD, ox=PL.ox, ex=ox+v0*VS*Math.cos(a), ey=OY-v0*VS*Math.sin(a);
    ctx.globalAlpha=fly?0.28:1;
    if(!fly&&th>0&&th<90){ dline(ex,OY,ex,ey,'#94a3b8',1.2,[3,3]); dline(ox,ey,ex,ey,'#94a3b8',1.2,[3,3]); arrow(ox,OY,ex,OY,CX,3.5,7); arrow(ox,OY,ox,ey,CY,3.5,7); }
    arrow(ox,OY,ex,ey,CV,5.5,10);
    if(th>=10&&v0*VS>=40){ ctx.strokeStyle='#475569'; ctx.lineWidth=1.6; ctx.beginPath(); ctx.arc(ox,OY,24,-a,0,false); ctx.stroke(); }
    ctx.globalAlpha=1;
    if(!fly&&th>=10&&v0*VS>=40) tx(fdeg(th)+'°',ox+40*Math.cos(a/2),OY-40*Math.sin(a/2)+4,12,'#334155','center',true);
    if(!fly) grip(ex-Math.cos(a)*8,ey+Math.sin(a)*8,CV,key); }
  function cmpPaths(g,c){ [[15,'#d97706'],[30,'#0f766e'],[45,'#9333ea'],[60,'#0f766e'],[75,'#d97706']].forEach(function(q){ const p=launch(S2.v0,q[0],g,c), s=summ(p), a=pos(p,s.tp);
      path(p,s.T,q[1],1.5,null,0.6); circ(wx(s.R),OY,3.5); ctx.fillStyle=q[1]; ctx.fill(); tag(q[0]+'°',wx(a.x),wy(a.y)-5,10.5,q[1],'center',SX1,SY0+16); }); }
  function readout(lines,left){ const w=138, x=left?46:SX1-w-6, y=SY0+6, h=lines.length*16+9; ctx.fillStyle='rgba(255,255,255,.94)'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1; rr(x,y,w,h,8); ctx.fill(); ctx.stroke();
    lines.forEach(function(q,i){ tx(q[0],x+9,y+18.5+i*16,fit(q[0],12,true,w-17),q[1]||INK,'left',true); }); }
  // 図の下の表
  function utable(x,w,title,note,cols,rows){ const y=322, h=160; panel(x,y,w,h); const tz=fit(title,12,true,w-24); tx(title,x+12,y+18,tz,INK,'left',true);
    if(note) tx(note,x+w-12,y+18,fit(note,10.5,false,Math.max(40,w-34-tw(title,tz,true))),SUB,'right',false);
    const two=cols.some(function(c){ return c.t.indexOf('|')>=0; }), hh=two?31:17; ctx.fillStyle='#f1f5f9'; rr(x+6,y+25,w-12,hh,4); ctx.fill();
    cols.forEach(function(c){ const a=c.t.split('|'); if(two&&a.length===1){ tx(a[0],x+c.x,y+44.5,fit(a[0],11,true,c.w||80),c.col||'#334155',c.al||'center',true); return; }
      tx(a[0],x+c.x,y+37.5,fit(a[0],11,true,c.w||80),c.col||'#334155',c.al||'center',true); if(a[1]) tx(a[1],x+c.x,y+51,fit(a[1],10.5,false,c.w||80),c.col||'#334155',c.al||'center',false); });
    rows.forEach(function(r,i){ const yy=y+(two?70:56)+i*15.6; if(r.hl){ ctx.fillStyle=r.hl; rr(x+6,yy-11.5,w-12,15.2,4); ctx.fill(); }
      if(r.note){ tx(r.note,x+12,yy,fit(r.note,10.5,false,w-24),SUB,'left',false); return; }
      r.c.forEach(function(s,j){ tx(s,x+cols[j].x,yy,fit(s,11.5,!!r.b,cols[j].w||80),(r.col&&r.col[j])||'#334155',cols[j].al||'center',!!r.b); }); }); }
  function rowTimes(te,mk){ const n=Math.floor(te/mk-1e-9), stp=Math.max(1,Math.ceil(n/5)), a=[]; for(let k=stp;k<=n&&a.length<5;k+=stp) a.push(k*mk); return a; }
  function nowRow(times){ if(RN.st==='ready') return -1; let r=-1; times.forEach(function(tt,i){ if(tt<=RN.t+1e-9) r=i; }); return r; }
  // 右のグラフ（x–t・y–t・vy–t）
  function legend(items){ let x=452; items.forEach(function(q){ circ(x+5,76,4.5); ctx.fillStyle=q[1]; ctx.fill(); tx(q[0],x+13,80,11.5,'#334155','left',true); x+=13+tw(q[0],11.5,true)+11; }); }
  function tkv(v,st){ return fx(v,st<0.1?2:st<1?1:0); }
  function graph(i,name,desc,ser){ const x=448, w=184, h=129, y=86+i*134, tmax=PL.tmax, t=RN.t, fly=RN.st!=='ready';
    panel(x,y,w,h); tx(name,x+9,y+17,13,INK,'left',true); const nw=tw(name,13,true); tx(desc,x+15+nw,y+16.5,fit(desc,10.5,false,w-24-nw),SUB,'left',false);
    const gx=x+38, gy=y+26, gw=w-38-12, gh=h-26-19;
    let lo=0, hi=0; ser.forEach(function(s){ for(let j=0;j<=40;j++){ const v=s.f(s.tEnd*j/40); if(v<lo) lo=v; if(v>hi) hi=v; } });
    if(hi-lo<1e-9) hi=1;
    const st=nstep((hi-lo)/3.2); lo=Math.floor(lo/st+1e-6)*st; hi=Math.ceil(hi/st-1e-6)*st; const n=Math.round((hi-lo)/st), ev=n>5?2:1, iz=Math.round(-lo/st);
    const X=function(tt){ return gx+gw*tt/tmax; }, Y=function(v){ return gy+gh*(hi-v)/(hi-lo); };
    ctx.strokeStyle='#eef2f7'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(Math.round(gx+gw/2)+0.5,gy); ctx.lineTo(Math.round(gx+gw/2)+0.5,gy+gh); ctx.moveTo(Math.round(gx+gw)+0.5,gy); ctx.lineTo(Math.round(gx+gw)+0.5,gy+gh); ctx.stroke();
    for(let j=0;j<=n;j++){ const v=lo+j*st, yy=Math.round(Y(v))+0.5; ctx.strokeStyle=j===iz?'#64748b':'#e2e8f0'; ctx.lineWidth=j===iz?1.3:1; ctx.beginPath(); ctx.moveTo(gx,yy); ctx.lineTo(gx+gw,yy); ctx.stroke(); if((j-iz)%ev===0) tx(tkv(v,st),gx-5,yy+3.5,10,SUB,'right',false); }
    ctx.strokeStyle='#64748b'; ctx.lineWidth=1.3; ctx.beginPath(); ctx.moveTo(gx+0.5,gy); ctx.lineTo(gx+0.5,gy+gh); ctx.stroke();
    tx('0',gx,gy+gh+13,10,SUB,'center',false); tx(String(+(tmax/2).toFixed(2)),gx+gw/2,gy+gh+13,10,SUB,'center',false); tx(String(+tmax.toFixed(2))+' s',gx+gw+8,gy+gh+13,10,SUB,'right',false);
    ctx.save(); ctx.beginPath(); ctx.rect(gx-1,gy-3,gw+5,gh+6); ctx.clip();
    ser.forEach(function(s){ const te=s.tEnd; if(te<=0) return;
      const dr=function(t1,al){ ctx.globalAlpha=al; ctx.strokeStyle=s.col; ctx.lineWidth=s.w||2.2; ctx.lineJoin='round'; ctx.beginPath(); for(let j=0;j<=48;j++){ const tt=t1*j/48, xx=X(tt), yy=Y(s.f(tt)); if(j) ctx.lineTo(xx,yy); else ctx.moveTo(xx,yy); } ctx.stroke(); ctx.globalAlpha=1; };
      if(!fly) dr(te,s.a||1); else { dr(te,0.26*(s.a||1)); const tc=Math.min(t,te); if(tc>0) dr(tc,s.a||1); } });
    if(fly){ const xx=X(Math.min(t,tmax)); dline(xx,gy,xx,gy+gh,'#94a3b8',1.1,[3,3]); ser.forEach(function(s){ if(s.tEnd<=0) return; const tc=Math.min(t,s.tEnd); circ(X(tc),Y(s.f(tc)),3.6); ctx.fillStyle=s.col; ctx.fill(); ctx.strokeStyle='#fff'; ctx.lineWidth=1.2; ctx.stroke(); }); }
    ctx.restore(); }
  function graphs3(ser){ graph(0,'x–t','水平方向の位置〔m〕',ser.map(function(s){ return {col:s.col,tEnd:s.tEnd,w:s.w,a:s.a,f:s.x}; }));
    graph(1,'y–t','高さ〔m〕',ser.map(function(s){ return {col:s.col,tEnd:s.tEnd,w:s.w,a:s.a,f:s.y}; }));
    graph(2,'v{_y}–t','速度の鉛直成分〔m/s〕',ser.map(function(s){ return {col:s.col,tEnd:s.tEnd,w:s.w,a:s.a,f:s.vy}; })); }
  function serOf(o,w,a){ return {col:o.col,tEnd:o.tEnd,w:w,a:a,x:function(t){ return pos(o.p,t).x; },y:function(t){ return Math.max(0,pos(o.p,t).y); },vy:function(t){ return pos(o.p,t).vy; }}; }
  function runNote(){ return '点は'+plain(PL.mk)+'秒ごと・再生は'+rateTxt(PL.rate); }

  // ================= ① 水平投射 =================
  function drawSuihei(){ const P=PL, t=RN.t, h=S1.h, v0=S1.v0, yT=wy(h), xA=P.ox-24, xB=P.ox, fly=RN.st!=='ready', mov=RN.st==='run'||RN.st==='pause';
    sceneBase(); ctx.save(); clipScene();
    // 2球を同じ高さから同時にはなす装置（支柱と横棒）
    ctx.fillStyle='#a8a29e'; ctx.fillRect(46,yT-18,5,OY-yT+18); ctx.fillStyle='#78716c'; rr(42,yT-20,xB-42+12,6,3); ctx.fill();
    if(!fly){ ctx.strokeStyle='#78716c'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(xA,yT-14); ctx.lineTo(xA,yT-8); ctx.moveTo(xB,yT-14); ctx.lineTo(xB,yT-8); ctx.stroke(); }
    dline(xA,yT,SX1,yT,'#cbd5e1',1,[4,4]); dline(xA,yT,xA,OY,'#fca5a5',1.3); path(P.pB,P.tf,CB,1.6,[5,5],0.5);
    if(fly){ const n=Math.floor(Math.min(t,P.tf)/P.mk+1e-9); let ly=-99;
      for(let k=0;k<=n;k++){ const q=pos(P.pB,k*P.mk), X=wx(q.x), Y=wy(q.y);
        if(k>0) dline(xA,Y,X,Y,'#94a3b8',1,[3,3]);
        ctx.strokeStyle=CX; ctx.lineWidth=1.6; ctx.beginPath(); ctx.moveTo(X,yT-5); ctx.lineTo(X,yT+5); ctx.stroke();
        ctx.globalAlpha=0.55; circ(xA,Y,3.8); ctx.fillStyle=CA; ctx.fill(); circ(X,Y,3.8); ctx.fillStyle=CB; ctx.fill(); ctx.globalAlpha=1;
        if(k>0&&Y-ly>=13&&Y-yT>=15&&Y<OY-6){ tx(fmk(k*P.mk)+' s',X+8,Y+4,10.5,SUB,'left',false); ly=Y; } } }
    const qa=at(P.objs[0],t), qb=at(P.objs[1],t), Yn=wy(qb.y);
    if(mov&&t>0){ const k=50/Math.max(v0,P.vy); velArrows(wx(qb.x),Yn,qb.vx,qb.vy,k); arrow(xA,Yn,xA,Yn-qa.vy*k,CY,3.5,7); }
    const tipx=xB+v0*VS; if(!fly) arrow(xB,yT,tipx,yT,CX,5,9);
    circ(xA,Yn,8); ctx.fillStyle=CA; ctx.fill(); ctx.strokeStyle='#fff'; ctx.lineWidth=1.6; ctx.stroke(); tx('A',xA,Yn+3.8,10.5,'#fff','center',true);
    ball(qb,CB,'B');
    if(!fly) grip(tipx-8,yT,CX,'suihei');
    if(!touched.suihei){ ctx.globalAlpha=0.5-0.3*Math.sin(TT*4); circ(48,yT-17,18+3*Math.sin(TT*4)); ctx.strokeStyle='#0e7490'; ctx.lineWidth=2.5; ctx.stroke(); ctx.globalAlpha=1; }
    circ(48,yT-17,11.5); ctx.fillStyle='#fff'; ctx.fill(); ctx.strokeStyle='#0e7490'; ctx.lineWidth=2.6; ctx.stroke(); tx('↕',48,yT-12,13.5,'#0e7490','center',true);
    tag('高さ h＝'+sg(h)+' m',66,yT-29,12,'#334155','left',SX1,SY0+18);
    if(!fly) tag('v{_0}＝'+f1(v0)+' m/s',tipx+12,yT+4.5,12.5,CX,'left',SX1);
    if(RN.st==='done'){ tag(sg(P.R)+' m',wx(P.R),OY-14,12.5,CB,'center',SX1); }
    ctx.restore(); sceneFrame();
    const tt=Math.min(t,P.tf);
    readout([['t＝'+f2(tt)+' s'],['落下距離 '+f2(0.5*GE*tt*tt)+' m',CA],['Bの水平距離 '+f2(v0*tt)+' m',CB],['鉛直方向の速さ '+f2(GE*tt)+' m/s',CY]]);
    const times=rowTimes(P.tf,P.mk), nr=nowRow(times);
    const rows=times.map(function(tk,i){ return {c:[fmk(tk),sg(0.5*GE*tk*tk),sg(GE*tk),sg(v0*tk),sg(Math.hypot(v0,GE*tk))],hl:i===nr&&RN.st!=='done'?'#e0f2fe':null}; });
    rows.push({c:['着地 '+sg(P.tf),sg(h),sg(P.vy),sg(P.R),sg(P.vL)],hl:'#fef9c3',b:true});
    utable(SX0,SX1-SX0,'時間ごとの位置と速さ（計算した値）',runNote(),[{t:'時間|t〔s〕',x:44,w:70},{t:'A・Bの落下距離|½gt{^2}〔m〕',x:128,w:92,col:CA},{t:'鉛直方向の速さ|gt〔m/s〕',x:220,w:88,col:CY},{t:'Bの水平距離|v{_0}t〔m〕',x:308,w:84,col:CB},{t:'Bの速さ|〔m/s〕',x:390,w:72,col:CV}],rows);
    legend([['A 自由落下',CA],['B 水平投射',CB]]);
    const sA=serOf(P.objs[0],5,0.4), sB=serOf(P.objs[1],2.2,1); graphs3([sA,sB]);
    let l1, l2;
    if(RN.st==='ready'){ l1='Aは真下に落とし、Bは水平に投げる。同時にはなすと、どちらが先に地面に着く？'; l2=touched.suihei?'予想してから「▶ 同時にはなす」。初速度や高さを変えても、結果は同じになるだろうか':'緑の矢印の先（○）を左右に、支柱の ↕ を上下にドラッグして、初速度と高さを変えられます'; }
    else if(RN.st==='done'){ l1='AとBは同時に着地：落下時間 t＝√(2h/g)＝'+sg(P.tf)+' 秒（初速度によらない）'; l2='Bの水平到達距離 v{_0}t＝'+f1(v0)+'×'+sg(P.tf)+'＝'+sg(P.R)+' m　着地の速さ '+sg(P.vL)+' m/s（水平から下向きに '+f1(P.ang)+'°）'; }
    else { l1='AとBは、'+plain(P.mk)+'秒ごとの高さがいつも同じ（Bの鉛直方向の運動は、自由落下と同じ）'; l2='Bの水平方向の間かくは等しい（等速直線運動）。鉛直方向の間かくは、だんだん広がる（等加速度運動）'; }
    info(l1,l2); }

  // ================= ② 斜方投射 =================
  function drawShahou(){ const P=PL, t=RN.t, fly=RN.st!=='ready', mov=RN.st==='run'||RN.st==='pause', o=P.objs[0], s=P.s, v0=S2.v0, th=S2.th;
    sceneBase(); ctx.save(); clipScene();
    if(S2.cmp) cmpPaths(GE,0);
    else S2.traces.forEach(function(q){ if(q.v0===v0&&q.th===th) return; const p=launch(q.v0,q.th,GE,0), ss=summ(p), a=pos(p,ss.tp); path(p,ss.T,'#64748b',1.4,null,0.5); circ(wx(ss.R),OY,3.5); ctx.fillStyle='#64748b'; ctx.fill(); tag(fdeg(q.th)+'°'+(q.v0!==v0?'（'+f1(q.v0)+' m/s）':''),wx(a.x),wy(a.y)-5,10.5,'#64748b','center',SX1,SY0+16); });
    path(P.p,s.T,CB,1.8,[6,5],0.55);
    const ap=pos(P.p,s.tp);
    if(s.H*P.sc>12) dline(wx(ap.x),wy(ap.y),wx(ap.x),OY,'#94a3b8',1.2,[3,3]);
    if(fly){ path(P.p,Math.min(t,s.T),CB,2.6); marks(o,t); }
    const q=at(o,t);
    if(mov&&t>0) velArrows(wx(q.x),wy(q.y),q.vx,q.vy,52/v0);
    launchArrow('shahou',fly);
    ball(q,CB);
    if(s.H*P.sc>12) tag('最高点 '+sg(s.H)+' m',wx(ap.x),wy(ap.y)-12,12,'#334155','center',SX1,SY0+18);
    if(s.R*P.sc>6) tag(sg(s.R)+' m・'+sg(s.T)+' s',wx(s.R),OY-14,12,CB,'center',SX1);
    ctx.restore(); sceneFrame();
    readout([['t＝'+f2(Math.min(t,s.T))+' s'],['x＝'+sg(q.x)+' m　y＝'+sg(q.y)+' m',CB],['v{_x}＝'+f1(q.vx)+' m/s',CX],['v{_y}＝'+f1(q.vy)+' m/s',CY],['速さ v＝'+f1(Math.hypot(q.vx,q.vy))+' m/s',CV]]);
    // 表：同じ初速度で角度を変えたとき
    const std=[15,30,45,60,75], rows=std.map(function(a){ const ss=summ(launch(v0,a,GE,0)), c=a===45?'#9333ea':(a===30||a===60)?'#0f766e':'#d97706'; return {c:[a+'°',sg(ss.H),sg(ss.T),sg(ss.R)+(a===45?'（最大）':'')],col:[null,null,null,c],hl:Math.abs(a-th)<1e-9?'#e0f2fe':null}; });
    rows.push({c:['いま '+fdeg(th)+'°',sg(s.H),sg(s.T),sg(s.R)],hl:'#fef9c3',b:true});
    utable(SX0,292,'v{_0}＝'+f1(v0)+' m/s で角度を変えると（計算した値）','',[{t:'角度|θ',x:36,w:56},{t:'最高点の高さ|H〔m〕',x:104,w:74},{t:'滞空時間|T〔s〕',x:174,w:66},{t:'水平到達距離|R〔m〕',x:245,w:82}],rows);
    panel(306,322,134,160); tx('式（空気抵抗なし）',316,340,11.5,INK,'left',true);
    [['v{_x}＝v{_0}cosθ（一定）',CX],['v{_y}＝v{_0}sinθ−gt',CY],['H＝v{_0}{^2}sin{^2}θ／2g','#334155'],['T＝2v{_0}sinθ／g','#334155'],['R＝v{_0}{^2}sin2θ／g','#334155']].forEach(function(z,i){ tx(z[0],316,361+i*19.5,fit(z[0],11.5,true,116),z[1],'left',true); });
    tx('g＝9.8 m/s{^2}・点は'+plain(PL.mk)+'秒ごと',316,459,fit('g＝9.8 m/s{^2}・点は'+plain(PL.mk)+'秒ごと',10.5,false,118),SUB,'left',false); tx('再生は'+rateTxt(PL.rate),316,474,fit('再生は'+rateTxt(PL.rate),10.5,false,118),SUB,'left',false);
    legend([['ボールの運動',CB]]); graphs3([serOf(o,2.2,1)]);
    let l1, l2;
    if(RN.st==='ready'){ l1='初速度 '+f1(v0)+' m/s・'+fdeg(th)+'° → 最高点 '+sg(s.H)+' m、滞空時間 '+sg(s.T)+' 秒、水平到達距離 '+sg(s.R)+' m';
      l2=touched.shahou?'「▶ 投げる」で運動を再生。同じ初速度のまま角度を変えて、いちばん遠くまで届く角度をさがそう':'紫の矢印の先（○）を指でドラッグすると、初速度の大きさと向きを変えられます'; }
    else if(RN.st==='done'){ l1='着地：滞空時間 '+sg(s.T)+' 秒、水平到達距離 '+sg(s.R)+' m（最高点 '+sg(s.H)+' m）';
      l2=Math.abs(th-45)<1e-9?'45° のとき sin2θ＝1 で、水平到達距離は最大になる':(th>0&&th<90)?'同じ初速度なら、'+fdeg(90-th)+'°（＝90°−'+fdeg(th)+'°）で投げても同じ距離に届く。最大は 45° のとき':th>=90?'真上に投げると、同じ場所にもどる（鉛直投げ上げ）':'0° では、すぐに地面に着く'; }
    else { l1='水平方向は等速（v{_x}＝'+f1(P.p.vx)+' m/s のまま）、鉛直方向は加速度 −9.8 m/s{^2} の等加速度運動';
      l2=t<s.tp-1e-9?'上昇中：鉛直方向の速度 v{_y} は、1秒に 9.8 m/s ずつ小さくなる':'最高点（v{_y}＝0）をすぎると、下向きに速くなる。最高点でも水平方向の速度 v{_x} は残っている'; }
    info(l1,l2); }

  // ================= ③ モンキーハンティング =================
  function drawMonkey(){ const P=PL, t=RN.t, fly=RN.st!=='ready', ob=P.objs[0], om=P.objs[1], a=P.th*RAD, X0=wx(S3.L), Y0=wy(S3.Hm), ox=P.ox;
    sceneBase(); ctx.save(); clipScene();
    ctx.strokeStyle='#a8a29e'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(X0,SY0); ctx.lineTo(X0,Y0-13); ctx.stroke(); ctx.fillStyle='#78716c'; ctx.fillRect(X0-7,Y0-17,14,5);
    dline(ox,OY,ox+Math.cos(a)*640,OY-Math.sin(a)*640,'#a78bfa',1.6,[7,5]);
    path(P.p,ob.tEnd,CB,1.6,[5,5],0.5);
    if(S3.fall) dline(X0,Y0,X0,OY,'#fca5a5',1.3);
    const tb=Math.min(t,ob.tEnd), qb=at(ob,t), qm=at(om,t), d=0.5*GE*tb*tb;
    if(fly){ const n=Math.floor(Math.min(t,P.tEnd)/P.mk+1e-9);
      for(let k=1;k<=n;k++){ const tk=k*P.mk; if(tk<=ob.tEnd+1e-9){ const q=pos(P.p,tk), ax=wx(P.p.vx*tk), ay=wy(P.p.vy*tk); ctx.globalAlpha=0.6; ctx.strokeStyle=CY; ctx.lineWidth=1.6; ctx.beginPath(); ctx.moveTo(ax,ay); ctx.lineTo(wx(q.x),wy(q.y)); ctx.stroke(); ctx.globalAlpha=1;
          circ(ax,ay,3); ctx.fillStyle='#fff'; ctx.fill(); ctx.strokeStyle='#8b5cf6'; ctx.lineWidth=1.4; ctx.stroke(); ctx.globalAlpha=0.55; circ(wx(q.x),wy(q.y),3.8); ctx.fillStyle=CB; ctx.fill(); ctx.globalAlpha=1; }
        if(S3.fall&&tk<=om.tEnd+1e-9){ ctx.globalAlpha=0.55; circ(X0,wy(S3.Hm-0.5*GE*tk*tk),3.8); ctx.fillStyle=CA; ctx.fill(); ctx.globalAlpha=1; } }
      // いまの落下距離（ねらいの直線から弾まで／はじめの位置から的まで）
      if(tb>0){ const ax=wx(P.p.vx*tb), ay=wy(P.p.vy*tb); ctx.strokeStyle=CY; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(ax,ay); ctx.lineTo(ax,wy(qb.y)); ctx.stroke(); if(d*P.sc>16) tag(sg(d)+' m',ax-8,(ay+wy(qb.y))/2+4,11.5,CY,'right',SX1,SY0+16);
        if(S3.fall){ const dm=S3.Hm-qm.y; ctx.beginPath(); ctx.moveTo(X0,Y0); ctx.lineTo(X0,wy(qm.y)); ctx.stroke(); if(dm*P.sc>16) tag(sg(dm)+' m',X0+15,(Y0+wy(qm.y))/2+4,11.5,CY,'left',SX1,SY0+16); } } }
    // 的（はじめの位置のりんかくと、いまの的）
    if(fly&&S3.fall){ ctx.setLineDash([3,3]); circ(X0,Y0,11); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1.3; ctx.stroke(); ctx.setLineDash([]); }
    const Xm=wx(qm.x), Ym=wy(qm.y); circ(Xm,Ym,11); ctx.fillStyle=CA; ctx.fill(); circ(Xm,Ym,7); ctx.fillStyle='#fff'; ctx.fill(); circ(Xm,Ym,3.4); ctx.fillStyle=CA; ctx.fill();
    // 発射台
    ctx.save(); ctx.translate(ox,OY); ctx.rotate(-a); ctx.fillStyle='#334155'; rr(-8,-5.5,36,11,3); ctx.fill(); ctx.restore(); circ(ox,OY,7); ctx.fillStyle='#64748b'; ctx.fill();
    if(tb>0||RN.st!=='ready'){ circ(wx(qb.x),wy(qb.y),6.5); ctx.fillStyle=CB; ctx.fill(); ctx.strokeStyle='#fff'; ctx.lineWidth=1.5; ctx.stroke(); }
    if(RN.st==='done'&&P.hit){ const hx=wx(S3.L), hy=wy(P.yH); ctx.strokeStyle=CO; ctx.lineWidth=2.6; ctx.beginPath(); for(let i=0;i<8;i++){ const an=i*PI/4+0.3; ctx.moveTo(hx+Math.cos(an)*15,hy+Math.sin(an)*15); ctx.lineTo(hx+Math.cos(an)*24,hy+Math.sin(an)*24); } ctx.stroke(); tag('命中！',hx-30,hy+5,13,CO,'right',SX1,SY0+18); }
    if(!fly){ grip(X0,Y0,CA,'monkey'); tag('的',X0+18,Y0-12,12,CA,'left',SX1,SY0+18); if(P.th>=10) tx(f1(P.th)+'°',ox+46*Math.cos(a/2),OY-46*Math.sin(a/2)+4,12,'#334155','center',true); tag('ねらいの直線',ox+Math.cos(a)*P.D*P.sc*0.5-6,OY-Math.sin(a)*P.D*P.sc*0.5-12,11,'#7c3aed','right',SX1,SY0+18); }
    ctx.restore(); sceneFrame();
    const ymNow=S3.fall?qm.y:S3.Hm;
    readout([['t＝'+f2(Math.min(t,P.tEnd))+' s'],['落下距離 ½gt{^2}＝'+sg(d)+' m',CY],['弾の高さ '+sg(qb.y)+' m',CB],['的の高さ '+sg(ymNow)+' m',CA]],S3.L>5.2);
    const times=rowTimes(P.tEnd,P.mk), nr=nowRow(times);
    const mkRow=function(tk,lab,hl,b){ const inAir=tk<=ob.tEnd+1e-9, q=pos(P.p,Math.min(tk,ob.tEnd)); return {c:[lab,sg(0.5*GE*tk*tk),inAir?sg(Math.max(0,q.y)):'着地',S3.fall?sg(Math.max(0,S3.Hm-0.5*GE*tk*tk)):sg(S3.Hm),sg(q.x)],hl:hl,b:b}; };
    const rows=times.map(function(tk,i){ return mkRow(tk,fmk(tk),i===nr&&RN.st!=='done'?'#e0f2fe':null,false); });
    if(S3.fall&&P.hit) rows.push({c:['命中 '+sg(P.tH),sg(P.drop),sg(P.yH),sg(P.yH),sg(S3.L)],hl:'#fef9c3',b:true});
    else if(!S3.fall&&P.reach&&P.tH<=P.tEnd+1e-9){ rows.push({c:['的の真下 '+sg(P.tH),sg(P.drop),sg(P.yH),sg(S3.Hm),sg(S3.L)],hl:'#fef9c3',b:true}); }
    else rows.push(mkRow(P.tLB,'弾の着地 '+sg(P.tLB),'#fef9c3',true));
    utable(SX0,SX1-SX0,'弾と的の高さ（計算した値）',runNote(),[{t:'時間|t〔s〕',x:50,w:88},{t:'落下距離|½gt{^2}〔m〕',x:140,w:84,col:CY},{t:'弾の高さ|〔m〕',x:226,w:76,col:CB},{t:'的の高さ|〔m〕',x:308,w:76,col:CA},{t:'弾の水平位置|〔m〕',x:390,w:76,col:CB}],rows);
    legend([['弾',CB],[S3.fall?'的（同時に落ちる）':'的（落ちない）',CA]]);
    const sb=serOf(ob,2.2,1), smv={col:CA,tEnd:P.tEnd,w:2.2,a:1,x:function(){ return S3.L; },y:function(tt){ return S3.fall?Math.max(0,S3.Hm-0.5*GE*tt*tt):S3.Hm; },vy:function(tt){ return S3.fall?-GE*Math.min(tt,om.tEnd):0; }};
    graphs3([smv,sb]);
    let l1, l2;
    if(RN.st==='ready'){ if(S3.fall){ l1='的をまっすぐねらって撃つ。発射と同時に的が落ちはじめると、弾は当たる？'; l2=touched.monkey?'予想してから「▶ 撃つ」。初速度や的の位置を変えても、結果は同じになるだろうか':'的（◎）を指でドラッグして動かせます。発射台は、いつも的をまっすぐねらいます'; }
      else { l1='的が落ちない場合：的をまっすぐねらって撃つと、弾はどこを通る？'; l2='予想してから「▶ 撃つ」。弾は、ねらいの直線（点線）から ½gt{^2} だけ下を進む'; } }
    else if(RN.st==='done'){
      if(S3.fall&&P.hit){ l1='命中！ t＝（的までの距離）÷v{_0}＝'+sg(P.D)+'÷'+f1(S3.v0)+'＝'+sg(P.tH)+' 秒後、高さ '+sg(P.yH)+' m で当たる'; l2='初速度を変えると当たる高さは変わるが、的をまっすぐねらえば必ず当たる（弾も的も同じだけ落ちる）'; }
      else if(S3.fall){ l1='当たる前に、弾も的も地面に落ちた（初速度が小さく、的の真下まで届かない）'; l2='地面がなければ '+sg(P.tH)+' 秒後に、地面より '+sg(-P.yH)+' m 下で当たる。同じだけ落ちることは変わらない'; }
      else if(P.reach&&P.tH<=P.tEnd+1e-9){ l1='弾は、的の '+sg(P.drop)+' m 下を通りすぎた（的の位置まで '+sg(P.tH)+' 秒 → その間に ½gt{^2} だけ落ちる）'; l2='的も同時に落ちれば、ちょうどこの '+sg(P.drop)+' m だけ下がって弾に当たる。「的：同時に落ちる」で確かめよう'; }
      else { l1='弾は、的の手前（水平位置 '+sg(at(ob,P.tEnd).x)+' m）で地面に落ちた'; l2='初速度を大きくして、もう一度ためそう'; } }
    else { l1=S3.fall?'弾も的も、同じ時間に同じ距離 ½gt{^2} だけ落ちる（ピンクの線の長さが等しい）':'弾は、ねらいの直線（点線）から ½gt{^2} だけ落ちていく（ピンクの線）'; l2='重力がなければ、弾は点線の上をまっすぐ進んで的に当たる。そこから落ちる距離は、弾も的も同じ'; }
    info(l1,l2); }

  // ================= ④ 空気抵抗・重力 =================
  function drawTeikou(){ const P=PL, t=RN.t, fly=RN.st!=='ready', mov=RN.st==='run'||RN.st==='pause', o1=P.objs[0], o2=P.objs[1], s1=P.s1, s2=P.s2, v0=S2.v0, th=S2.th, k=S4.k;
    sceneBase(); ctx.save(); clipScene();
    if(S2.cmp) cmpPaths(P.g2,P.c2);
    path(P.p1,s1.T,CB,1.8,[6,5],0.55); path(P.p2,s2.T,CO,1.8,[6,5],0.75);
    if(fly){ path(P.p1,Math.min(t,s1.T),CB,2.4); path(P.p2,Math.min(t,s2.T),CO,2.6); marks(o1,t,3.2); marks(o2,t,3.2); }
    const x1=wx(s1.R), x2=wx(s2.R);
    if(s1.R*P.sc>6) tag(P.n1+' '+sg(s1.R)+' m',x1,OY-14,12,CB,'center',SX1);
    if(s2.R*P.sc>6) tag(P.n2+' '+sg(s2.R)+' m',x2,OY-(Math.abs(x1-x2)<120?38:14),12,CO,'center',SX1);
    const q1=at(o1,t), q2=at(o2,t);
    if(mov&&t>0){ const FS=28/Math.max(MASS*Math.max(GE,P.g2),P.c2*MASS*v0);
      if(t<s1.T) arrow(wx(q1.x),wy(q1.y),wx(q1.x),wy(q1.y)+MASS*GE*FS,'#475569',3.5,7);
      if(t<s2.T){ const X=wx(q2.x), Y=wy(q2.y); arrow(X,Y,X,Y+MASS*P.g2*FS,'#475569',3.5,7); if(P.c2>0){ const fxn=-P.c2*MASS*q2.vx*FS, fyn=P.c2*MASS*q2.vy*FS; arrow(X,Y,X+fxn,Y+fyn,CY,3.5,7); if(Math.hypot(fxn,fyn)>14) tag('抵抗力',X+fxn-6,Y+fyn-6,10.5,CY,'right',SX1,SY0+16); } } }
    launchArrow('teikou',fly);
    ball(q1,CB); ball(q2,CO);
    ctx.restore(); sceneFrame();
    readout([['t＝'+f2(Math.min(t,P.tEnd))+' s'],[P.n1+'：高さ '+sg(q1.y)+' m',CB],[P.n2+'：高さ '+sg(q2.y)+' m',CO],[P.n2+'の速さ '+f1(t<s2.T?Math.hypot(q2.vx,q2.vy):(t>0?s2.vL:v0))+' m/s',CO]]);
    const ratio=function(a,b){ return a>1e-9?fx(b/a,2)+' 倍':'—'; }, row=function(lab,a,b){ return {c:[lab,sg(a),sg(b),ratio(a,b)],col:[null,CB,CO,null]}; };
    const rows=[]; if(P.body) rows.push({c:['重力加速度 g〔m/s²〕','9.8',String(P.g2),ratio(GE,P.g2)],col:[null,CB,CO,null]});
    rows.push(row('最高点の高さ H〔m〕',s1.H,s2.H),row('最高点までの時間〔s〕',s1.tp,s2.tp),row('滞空時間 T〔s〕',s1.T,s2.T),row('水平到達距離 R〔m〕',s1.R,s2.R),row('着地の速さ〔m/s〕',s1.vL,s2.vL));
    if(!P.body) rows.push({c:['到達距離が最大になる角度','45.0°',f1(P.best.a)+'°','—'],col:[null,CB,CO,null]});
    rows.push({note:P.body?P.body.n+'の g＝'+P.g2+' m/s²（NASA の値）。空気抵抗は考えない。H・T・R は g に反比例する':'抵抗力 f＝kv。球の質量 m＝'+MASS.toFixed(2)+' kg・k＝'+k.toFixed(2)+' kg/s と仮定'+(k>0?'（終端速度 mg/k＝'+sg(MASS*GE/k)+' m/s）':'')});
    utable(SX0,SX1-SX0,'v{_0}＝'+f1(v0)+' m/s・'+fdeg(th)+'° で投げたとき',runNote(),[{t:'',x:14,w:150,al:'left'},{t:P.n1,x:256,w:70,col:CB},{t:P.n2,x:330,w:70,col:CO},{t:'何倍か',x:396,w:60}],rows);
    legend([[P.n1,CB],[P.n2,CO]]); graphs3([serOf(o1,2.2,1),serOf(o2,2.2,1)]);
    let l1, l2;
    if(P.body){ l1=P.body.n+'（g＝'+P.g2+' m/s{^2}）では、同じ投げ方で最高点・滞空時間・到達距離が地球の '+fx(GE/P.g2,2)+' 倍';
      l2=fly?'軌道はどちらも放物線。重力加速度が'+(P.g2<GE?'小さいほど、ゆっくり落ちて遠くまで届く':'大きいほど、速く落ちて近くに着く'):'紫の矢印の先（○）をドラッグして、初速度と角度を変えられます（②と共通）。「▶ 同時に投げる」で再生'; }
    else if(k<=0){ l1='抵抗力の比例定数 k＝0：空気抵抗なしと同じ軌道（放物線）になる'; l2='下のスライダーで k を大きくすると、抵抗ありの軌道（オレンジ）が変わります'; }
    else { l1='空気抵抗があると：最高点 '+sg(s2.H)+' m（なし '+sg(s1.H)+' m）、到達距離 '+sg(s2.R)+' m（なし '+sg(s1.R)+' m）';
      l2=fly?'抵抗力（ピンク）は速度と逆向きで、速いほど大きい。軌道は左右対称でなくなり、落ちるときのほうが急になる':'速さに比例する抵抗力 f＝kv を受ける場合。紫の矢印の先（○）をドラッグして初速度と角度を変えられます'; }
    info(l1,l2); }

  function draw(){ if(mode==='suihei') drawSuihei(); else if(mode==='shahou') drawShahou(); else if(mode==='monkey') drawMonkey(); else drawTeikou(); }
  function finish(){ RN.st='done'; if(mode==='shahou'){ const dup=S2.traces.some(function(q){ return q.v0===S2.v0&&q.th===S2.th; }); if(!dup){ S2.traces.push({v0:S2.v0,th:S2.th}); if(S2.traces.length>5) S2.traces.shift(); } } syncUI(); }
  function start(){ RN.st='run'; RN.t=0; if(PL.tEnd<=0) finish(); }
  function resetRun(){ RN.st='ready'; RN.t=0; }
  function tick(dt){ TT+=dt; if(RN.st==='run'){ RN.t+=dt*PL.rate; if(RN.t>=PL.tEnd-1e-9){ RN.t=PL.tEnd; finish(); } } }

  // ---- 統計欄・ボタン・操作部 ----
  function setK(id,k){ const el=$(id); if(el&&el.parentNode){ const kk=el.parentNode.querySelector('.k'); if(kk) kk.textContent=k; } }
  function st4(a){ for(let i=0;i<4;i++){ setK('s'+(i+1),a[i][0]); setStat('s'+(i+1),a[i][1]); } }
  function upd(){ const P=PL;
    if(mode==='suihei'){ st4([['落下時間（A・B共通）',sg(P.tf)+' 秒'],['着地の速さ（B）',sg(P.vL)+' m/s'],['着地の向き（水平から下向き）',f1(P.ang)+'°'],['Bの水平到達距離',sg(P.R)+' m']]);
      setShare('【水平投射】高さ'+sg(S1.h)+' mから'+f1(S1.v0)+' m/sで水平に投げると、'+sg(P.tf)+'秒後に'+sg(P.R)+' m先に着地。真下に落とした球と同時に地面に着く｜シミュラボ'); }
    else if(mode==='shahou'){ const s=P.s; st4([['初速度の成分（水平・鉛直）',f1(P.p.vx)+'・'+f1(P.p.vy)+' m/s'],['最高点の高さ',sg(s.H)+' m'],['滞空時間',sg(s.T)+' 秒'],['水平到達距離',sg(s.R)+' m']]);
      setShare('【斜方投射】初速度'+f1(S2.v0)+' m/s・'+fdeg(S2.th)+'°で投げると、最高点'+sg(s.H)+' m・滞空時間'+sg(s.T)+'秒・水平到達距離'+sg(s.R)+' m。45°で最大、30°と60°は同じ距離｜シミュラボ'); }
    else if(mode==='monkey'){ let r, sh;
      if(S3.fall){ r=P.hit?'高さ '+sg(P.yH)+' m で命中':'届く前に地面に落ちる'; sh=P.hit?'発射と同時に落ちる的を'+f1(S3.v0)+' m/sでまっすぐねらうと、'+sg(P.tH)+'秒後に高さ'+sg(P.yH)+' mで命中。弾も的も同じだけ落ちる':'初速度'+f1(S3.v0)+' m/sでは的の真下に届く前に地面に落ちる。地面がなければ'+sg(P.tH)+'秒後に当たる'; }
      else { r=P.reach&&P.tH<=P.tEnd+1e-9?'的の '+sg(P.drop)+' m 下を通る':'的の手前で地面に落ちる'; sh='落ちない的を'+f1(S3.v0)+' m/sでまっすぐねらうと、弾は的の'+sg(P.drop)+' m下を通る。的も同時に落ちれば当たる'; }
      st4([['ねらう角度',f1(P.th)+'°'],['的までの距離',sg(P.D)+' m'],['的の位置までの時間',sg(P.tH)+' 秒'],['結果',r]]);
      setShare('【モンキーハンティング】'+sh+'｜シミュラボ'); }
    else { const s1=P.s1, s2=P.s2; st4([['到達距離（'+P.n1+'）',sg(s1.R)+' m'],['最高点（'+P.n2+'）',sg(s2.H)+' m'],['滞空時間（'+P.n2+'）',sg(s2.T)+' 秒'],['到達距離（'+P.n2+'）',sg(s2.R)+' m']]);
      setShare(P.body?'【重力と放物運動】'+f1(S2.v0)+' m/s・'+fdeg(S2.th)+'°で投げると、地球では'+sg(s1.R)+' m、'+P.body.n+'（g＝'+P.g2+' m/s²）では'+sg(s2.R)+' m先に着地｜シミュラボ'
        :'【空気抵抗と放物運動】'+f1(S2.v0)+' m/s・'+fdeg(S2.th)+'°で投げると、抵抗なしで'+sg(s1.R)+' m、速さに比例する抵抗（k＝'+S4.k.toFixed(2)+' kg/s・質量0.20 kg）があると'+sg(s2.R)+' m｜シミュラボ'); } }
  const FLD={ v1:{get:function(){ return S1.v0; },set:function(v){ S1.v0=v; },mn:1,mx:30}, h1:{get:function(){ return S1.h; },set:function(v){ S1.h=v; },mn:1,mx:100},
    v2:{get:function(){ return S2.v0; },set:function(v){ S2.v0=v; },mn:1,mx:30}, th:{get:function(){ return S2.th; },set:function(v){ S2.th=v; },mn:0,mx:90},
    v3:{get:function(){ return S3.v0; },set:function(v){ S3.v0=v; },mn:3,mx:30} };
  function syncInputs(skip){ Object.keys(FLD).forEach(function(id){ const v=FLD[id].get(); $(id).value=v; if(skip!==id) $(id+'N').value=plain(v); });
    $('tgt').value=S3.fall?'fall':'fixed'; $('sel4').value=S4.sel; $('k').value=S4.k; const kl=$('kL'); if(kl) kl.textContent=S4.k.toFixed(2)+' kg/s'; }
  function showF(id,on){ const el=$(id).closest('.field'); if(el) el.style.display=on?'':'none'; }
  function syncUI(){ document.querySelectorAll('.hb-tabs button').forEach(function(b){ b.classList.toggle('on',b.dataset.m===mode); });
    showF('v1',mode==='suihei'); showF('h1',mode==='suihei'); showF('v2',mode==='shahou'); showF('th',mode==='shahou'); showF('v3',mode==='monkey'); showF('tgt',mode==='monkey'); showF('sel4',mode==='teikou'); showF('k',mode==='teikou');
    $('k').disabled=S4.sel!=='drag';
    const b1=$('b1'), b3=$('b3'), go={suihei:'▶ 同時にはなす',shahou:'▶ 投げる',monkey:'▶ 撃つ',teikou:'▶ 同時に投げる'}[mode];
    b1.textContent=RN.st==='run'?'⏸ 止める':RN.st==='pause'?'▶ つづける':RN.st==='done'?'▶ もう一度':go;
    b3.textContent=(mode==='shahou'||mode==='teikou')?(S2.cmp?'角度の比較を消す':'📐 15°〜75°をくらべる'):'⏭ '+plain(PL.mk)+'秒ずつ進める';
    upd(); }
  function changed(skip){ resetRun(); PL=plan(); syncInputs(skip); syncUI(); }
  function setMode(m){ if(['suihei','shahou','monkey','teikou'].indexOf(m)<0) return; mode=m; drag=null; frozenW=null; changed(); }
  document.querySelectorAll('.hb-tabs button').forEach(function(b){ b.addEventListener('click',function(){ setMode(b.dataset.m); }); });
  Object.keys(FLD).forEach(function(id){ const f=FLD[id], sl=$(id), nb=$(id+'N');
    sl.addEventListener('input',function(){ f.set(clamp(+sl.value,f.mn,f.mx)); touched[mode]=true; changed(); });
    nb.addEventListener('input',function(){ const v=parseFloat(nb.value); if(isFinite(v)&&v>=f.mn&&v<=f.mx){ f.set(Math.round(v*10)/10); touched[mode]=true; changed(id); } });
    nb.addEventListener('change',function(){ let v=parseFloat(nb.value); if(!isFinite(v)) v=f.get(); f.set(clamp(Math.round(v*10)/10,f.mn,f.mx)); changed(); }); });
  $('tgt').addEventListener('change',function(e){ S3.fall=e.target.value!=='fixed'; changed(); });
  $('sel4').addEventListener('change',function(e){ S4.sel=(e.target.value==='drag'||BODY[e.target.value])?e.target.value:'drag'; changed(); });
  $('k').addEventListener('input',function(e){ S4.k=clamp(+e.target.value,0,0.5); touched.teikou=true; changed(); });
  $('b1').addEventListener('click',function(){ touched[mode]=true; if(RN.st==='run') RN.st='pause'; else if(RN.st==='pause') RN.st='run'; else start(); syncUI(); });
  $('b2').addEventListener('click',function(){ resetRun(); S2.traces=[]; syncUI(); });
  $('b3').addEventListener('click',function(){ touched[mode]=true;
    if(mode==='shahou'||mode==='teikou'){ S2.cmp=!S2.cmp; }
    else { if(RN.st==='ready'||RN.st==='done') start(); if(RN.st!=='done'){ RN.st='pause'; RN.t=Math.min(PL.tEnd,(Math.floor(RN.t/PL.mk+1e-6)+1)*PL.mk); if(RN.t>=PL.tEnd-1e-9){ RN.t=PL.tEnd; finish(); } } }
    syncUI(); });
  // ---- 指・ペンでの操作 ----
  function pick(x,y,list){ let best=null, bd=50; list.forEach(function(q){ const d=Math.hypot(x-q[1][0],y-q[1][1]); if(d<bd){ bd=d; best=q[0]; } }); return best; }
  cv.addEventListener('pointerdown',function(e){ const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr; let k=null;
    if(mode==='suihei') k=pick(x,y,[['v',[PL.ox+S1.v0*VS,wy(S1.h)]],['h',[48,wy(S1.h)-17]]]);
    else if(mode==='monkey') k=pick(x,y,[['tg',[wx(S3.L),wy(S3.Hm)]]]);
    else { const a=S2.th*RAD; k=pick(x,y,[['tip',[PL.ox+S2.v0*VS*Math.cos(a),OY-S2.v0*VS*Math.sin(a)]]]); }
    if(!k) return; drag={k:k}; if(k==='h') frozenW=PL.Wm; touched[mode]=true; try{ cv.setPointerCapture(e.pointerId); }catch(_){ } changed(); });
  cv.addEventListener('pointermove',function(e){ if(!drag) return; const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr, k=drag.k;
    if(k==='v') S1.v0=clamp(Math.round((x-PL.ox)/VS*2)/2,1,30);
    else if(k==='h') S1.h=clamp(Math.round((OY-(y+17))/PL.sc*10)/10,1,Math.max(1,Math.min(100,Math.floor((OY-96)/PL.sc*10)/10)));
    else if(k==='tg'){ S3.L=clamp(Math.round((x-PL.ox)/PL.sc*10)/10,2,10.2); S3.Hm=clamp(Math.round((OY-y)/PL.sc*10)/10,0.5,6); }
    else { const dx=Math.max(0,x-PL.ox), dy=Math.max(0,OY-y); S2.v0=clamp(Math.round(Math.hypot(dx,dy)/VS*2)/2,1,30); S2.th=clamp(Math.round(Math.atan2(dy,dx)/RAD),0,90); }
    changed(); });
  function pup(){ if(!drag) return; drag=null; frozenW=null; changed(); }
  cv.addEventListener('pointerup',pup); cv.addEventListener('pointercancel',pup);

  // ---- 画面・設定をまとめて切りかえる（確認用の __t.set と、URLの # から使う。知らないキーは無視） ----
  function applySet(o){ o=o||{}; let v; const nv=function(key,mn,mx){ return (o[key]!=null&&o[key]!==''&&isFinite(+o[key]))?clamp(+o[key],mn,mx):null; };
    if(o.mode!=null&&['suihei','shahou','monkey','teikou'].indexOf(String(o.mode))>=0) mode=String(o.mode);
    if((v=nv('v0',mode==='monkey'?3:1,30))!=null){ if(mode==='suihei') S1.v0=v; else if(mode==='monkey') S3.v0=v; else S2.v0=v; }
    if((v=nv('h',1,100))!=null) S1.h=v;
    if((v=nv('th',0,90))!=null) S2.th=v;
    if((v=nv('L',2,10.2))!=null) S3.L=v;
    if((v=nv('Hm',0.5,6))!=null) S3.Hm=v;
    if(o.fall!=null) S3.fall=!!(+o.fall);
    if(o.sel!=null&&(o.sel==='drag'||BODY[o.sel])) S4.sel=String(o.sel);
    if((v=nv('k',0,0.5))!=null) S4.k=v;
    if(o.cmp!=null) S2.cmp=!!(+o.cmp);
    if(o.touched!=null) Object.keys(touched).forEach(function(q){ touched[q]=!!(+o.touched); });
    drag=null; frozenW=null; resetRun(); PL=plan();
    if(o.run!=null&&+o.run) start();
    if((v=nv('t',0,1e6))!=null){ if(RN.st==='ready') start(); if(RN.st!=='done'){ RN.st='pause'; RN.t=Math.min(v,PL.tEnd); if(RN.t>=PL.tEnd-1e-9){ RN.t=PL.tEnd; finish(); } } }
    syncInputs(); syncUI(); draw(); }
  function fromHash(){ let h=''; try{ h=decodeURIComponent((location.hash||'').replace(/^#/,'')); }catch(_){ h=''; } if(!h) return false; const o={};
    h.split('&').forEach(function(part,i){ const j=part.indexOf('='); if(j<0){ if(i===0) o.mode=part; } else o[part.slice(0,j)]=part.slice(j+1); });
    applySet(o); return true; }
  window.addEventListener('hashchange',fromHash);
  function loop(ts){ const dt=Math.min(0.05,(ts-(lastT||ts))/1000); lastT=ts; tick(dt); draw(); requestAnimationFrame(loop); }
  PL=plan(); syncInputs(); syncUI(); if(!fromHash()) draw(); requestAnimationFrame(loop);
  // 確認用：set＝画面・設定を切りかえる／step＝シミュの中の時間を進めて一時停止する（止まっていれば発射してから進める）／s＝いまの状態
  window.__t={ set:applySet,
    step:function(sec){ sec=Math.max(0,+sec||0); if(RN.st==='ready') start(); if(RN.st==='pause') RN.st='run';
      if(RN.st==='run'){ RN.t+=sec; if(RN.t>=PL.tEnd-1e-9){ RN.t=PL.tEnd; finish(); } else RN.st='pause'; } TT+=sec; syncUI(); draw(); },
    get s(){ const P=PL, o={mode:mode,st:RN.st,t:RN.t,tEnd:P.tEnd,rate:P.rate,mark:P.mk,Wm:P.Wm,g:GE};
      if(mode==='suihei') o.res={v0:S1.v0,h:S1.h,T:P.tf,R:P.R,vyL:P.vy,vL:P.vL,ang:P.ang};
      else if(mode==='shahou') o.res={v0:S2.v0,th:S2.th,vx:P.p.vx,vy0:P.p.vy,tp:P.s.tp,H:P.s.H,T:P.s.T,R:P.s.R,vL:P.s.vL,cmp:S2.cmp,traces:S2.traces.length};
      else if(mode==='monkey') o.res={v0:S3.v0,L:S3.L,Hm:S3.Hm,fall:S3.fall,th:P.th,D:P.D,tHit:P.tH,yHit:P.yH,drop:P.drop,hit:P.hit,tLandB:P.tLB,tLandM:P.tLM};
      else o.res={v0:S2.v0,th:S2.th,sel:S4.sel,k:S4.k,m:MASS,g2:P.g2,c:P.c2,base:P.s1,cmp:P.s2,best:P.best?{a:P.best.a,R:P.best.R}:null};
      o.now=P.objs.map(function(q){ const a=at(q,RN.t); return {x:a.x,y:a.y,vx:a.vx,vy:a.vy}; }); return o; } };
'''

# ---- 記事の表（Pythonで計算した値を入れる。JSとは別に計算している） ----
def sg(v):
    a = abs(v)
    if a < 1e-9: return "0"
    return "%.*f" % (0 if a >= 99.95 else 1 if a >= 9.995 else 2 if a >= 0.9995 else 3, v)

def hthrow(h, v0, g=G):
    t = math.sqrt(2 * h / g); return t, v0 * t, g * t, math.hypot(v0, g * t)

def oblique(v0, deg, g=G):
    a = math.radians(deg); vx, vy = v0 * math.cos(a), v0 * math.sin(a)
    return vx, vy, vy * vy / (2 * g), 2 * vy / g, v0 * v0 * math.sin(2 * a) / g

def drag_flight(v0, deg, k, m=MASS, g=G):
    """速さに比例する抵抗力 f＝kv のときの 最高点・最高点までの時間・滞空時間・水平到達距離（解析解＋二分法）"""
    if k <= 0:
        vx, vy, H, Tt, R = oblique(v0, deg, g); return H, vy / g, Tt, R
    c = k / m; a = math.radians(deg); vx, vy = v0 * math.cos(a), v0 * math.sin(a); vt = g / c
    y = lambda t: (vy + vt) / c * (1 - math.exp(-c * t)) - vt * t
    x = lambda t: vx / c * (1 - math.exp(-c * t))
    tp = math.log(1 + vy * c / g) / c
    lo, hi = tp, tp + 0.5
    while y(hi) > 0: hi = lo + (hi - lo) * 2
    for _ in range(80):
        mid = (lo + hi) / 2
        if y(mid) > 0: lo = mid
        else: hi = mid
    Tt = (lo + hi) / 2
    return y(tp), tp, Tt, x(Tt)

def best_angle(v0, k):
    return max((drag_flight(v0, i / 10, k)[3], i / 10) for i in range(50, 601))[1]

TBL_SUIHEI = T([["%s m" % hh] + ["%s 秒" % sg(hthrow(hh, 7)[0]), "%s m" % sg(hthrow(hh, 7)[1]), "%s m/s" % sg(hthrow(hh, 7)[2]), "%s m/s" % sg(hthrow(hh, 7)[3])]
                for hh in (1.0, 2.0, 4.9, 10.0, 19.6, 44.1)],
               ["高さ h", "落下時間 √(2h/g)", "水平到達距離（v<sub>0</sub>＝7.0 m/s）", "着地のときの鉛直方向の速さ gt", "着地の速さ"])
TBL_SHAHOU = T([["%d°" % d] + ["%s m/s" % sg(oblique(20, d)[0]), "%s m/s" % sg(oblique(20, d)[1]), "%s m" % sg(oblique(20, d)[2]), "%s 秒" % sg(oblique(20, d)[3]), "%s m" % sg(oblique(20, d)[4])]
                for d in (15, 30, 45, 60, 75)],
               ["角度 θ", "v<sub>0</sub>cosθ", "v<sub>0</sub>sinθ", "最高点の高さ H", "滞空時間 T", "水平到達距離 R"])
TBL_BODY = T([[n, "%s m/s²" % gg, "%s m" % sg(oblique(20, 45, gg)[2]), "%s 秒" % sg(oblique(20, 45, gg)[3]), "%s m" % sg(oblique(20, 45, gg)[4]), "%.2f 倍" % (G / gg)]
              for n, gg in (("地球", G), ("月", G_MOON), ("火星", G_MARS), ("木星", G_JUP))],
             ["場所", "重力加速度 g", "最高点の高さ", "滞空時間", "水平到達距離", "地球の何倍か"])
TBL_DRAG = T([["%.2f kg/s" % k, ("%s m/s" % sg(MASS * G / k)) if k > 0 else "—"] + ["%s m" % sg(drag_flight(20, 45, k)[0]), "%s 秒" % sg(drag_flight(20, 45, k)[2]), "%s m" % sg(drag_flight(20, 45, k)[3]), "%.1f°" % (best_angle(20, k) if k > 0 else 45.0)]
              for k in (0.0, 0.05, 0.10, 0.20, 0.40)],
             ["比例定数 k", "終端速度 mg/k", "最高点の高さ", "滞空時間", "水平到達距離", "到達距離が最大になる角度"])

_ex1 = hthrow(19.6, 14.7); _ex2 = oblique(19.6, 30)
_mk_t = math.hypot(9.0, 4.5) / 14.0; _mk_drop = 0.5 * G * _mk_t ** 2
_d10 = drag_flight(20, 45, 0.10)

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>投げ出された物体の運動（<b>放物運動</b>）は、<b>水平方向の等速直線運動</b>と、<b>鉛直方向の等加速度運動（加速度の大きさ g＝9.8 m/s²）</b>に分けて考えることができます。水平に投げた球と、同時に真下に落とした球は、同時に地面に着きます。斜めに投げたときの水平到達距離は、同じ初速度なら <b>45°</b> のとき最大になり、30° と 60° のように足して 90° になる2つの角度では同じになります。</p>
<p>単元：高等学校 物理（1）様々な運動 ア（ア）平面内の運動と剛体のつり合い「放物運動」（水平投射・斜方投射）。高等学校 物理基礎（1）物体の運動とエネルギー ア（イ）様々な力とその働き「物体の落下運動」で水平投射と空気抵抗にふれる場面でも使えます。4つの画面（水平投射・斜方投射・モンキーハンティング・空気抵抗と重力）をタブで切りかえ、どの画面でも x–t・y–t・v<sub>y</sub>–t グラフを見られます。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：「① 水平投射」で、「真下に落とした球と、水平に投げた球は、どちらが先に地面に着くか」を予想させてから再生します。0.1秒ごとの位置（ストロボ写真のような点）を横の点線で結んであるので、2球の高さがいつも同じことを確かめられます。「0.1秒ずつ進める」ボタンで、1コマずつ止めて見せることもできます。</li>
<li><b>展開</b>：「② 斜方投射」で、初速度を変えずに角度だけを変え、水平到達距離を記録させます。投げた軌道は画面に残るので、30° と 60° が同じ場所に落ちることに気づけます。「15°〜75°をくらべる」ボタンで、5つの角度の軌道を一度に重ねられます。問題演習では、初速度・角度・高さを数値で入力して、最高点の高さ・滞空時間・水平到達距離の答え合わせに使えます。</li>
<li><b>まとめ・発展</b>：「③ モンキーハンティング」で、的をまっすぐねらった弾が、同時に落ちはじめた的に当たる理由を、落下距離 ½gt² を使って説明させます。「④ 空気抵抗・重力」では、速さに比例する抵抗力を受けるときの軌道や、月・火星・木星で投げたときの軌道とくらべます。</li>
</ul>
<p>生徒への問いの例</p>
<ol>
<li>水平に投げる速さを2倍にすると、落下時間と水平到達距離は、それぞれどうなりますか。高さを4倍にするとどうなりますか。</li>
<li>初速度 20 m/s で斜めに投げるとき、水平到達距離が 30 m になる角度は1つだけですか。最高点での速度は 0 ですか。</li>
<li>モンキーハンティングで、弾の初速度を小さくすると、当たる時刻と当たる高さはどう変わりますか。それでも当たるのはなぜですか。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>水平投射</h3>
<p>高さ h から、水平方向に初速度 v<sub>0</sub> で投げた物体には、空中では重力だけがはたらきます（空気抵抗を考えない場合）。水平方向には力がはたらかないので速度は v<sub>0</sub> のまま変わらず、鉛直方向は自由落下と同じ運動になります。投げた点を原点、鉛直下向きを正とすると、t 秒後の位置と速度は次のとおりです。</p>
<ul>
<li>水平方向：x＝v<sub>0</sub>t、v<sub>x</sub>＝v<sub>0</sub>（等速直線運動）</li>
<li>鉛直方向：y＝½gt²、v<sub>y</sub>＝gt（自由落下と同じ）</li>
</ul>
<p>地面に着くまでの時間は ½gt²＝h から <b>t＝√(2h/g)</b> で、初速度にはよりません。水平到達距離は v<sub>0</sub>t です。下の表は g＝9.8 m/s² として計算した値です。</p>
''' + TBL_SUIHEI + P("落下時間は<b>高さだけ</b>で決まります。水平方向の速さを変えても、着地までの時間は変わりません。このシミュレーションのグラフでは、高さ y と鉛直方向の速度 v<sub>y</sub> を「上向きを正」としてかいているので、v<sub>y</sub>–t グラフは右下がりの直線（かたむき −9.8 m/s²）になります。") + '''
<h3>斜方投射</h3>
<p>水平から角度 θ の向きに初速度 v<sub>0</sub> で投げるとき、初速度を水平成分 v<sub>0</sub>cosθ と鉛直成分 v<sub>0</sub>sinθ に分解します。投げた点を原点、鉛直上向きを正とすると、次の式が成り立ちます。</p>
<ul>
<li>水平方向：v<sub>x</sub>＝v<sub>0</sub>cosθ、x＝v<sub>0</sub>cosθ・t（等速直線運動）</li>
<li>鉛直方向：v<sub>y</sub>＝v<sub>0</sub>sinθ−gt、y＝v<sub>0</sub>sinθ・t−½gt²（鉛直投げ上げと同じ）</li>
<li>最高点（v<sub>y</sub>＝0）の高さ：H＝v<sub>0</sub>²sin²θ／2g</li>
<li>滞空時間（もとの高さにもどるまで）：T＝2v<sub>0</sub>sinθ／g</li>
<li>水平到達距離：R＝v<sub>0</sub>cosθ×T＝v<sub>0</sub>²sin2θ／g</li>
</ul>
<p>下の表は、初速度 20 m/s、g＝9.8 m/s² のときの値です。</p>
''' + TBL_SHAHOU + P("水平到達距離 R＝v<sub>0</sub>²sin2θ／g は、sin2θ＝1 になる <b>θ＝45°</b> のとき最大です。また sin2θ＝sin(180°−2θ) なので、<b>θ と 90°−θ</b>（15° と 75°、30° と 60° など）では R が等しくなります。ただし、最高点の高さと滞空時間は、角度が大きいほうが大きくなります。最高点では鉛直方向の速度は 0 ですが、水平方向の速度 v<sub>0</sub>cosθ は残っています。") + '''
<p><b>計算問題の例</b>（数値を入力して確かめられます）</p>
<ul>
<li>高さ 19.6 m の地点から、水平に 14.7 m/s で投げた。→ 落下時間 ''' + sg(_ex1[0]) + ''' 秒、水平到達距離 ''' + sg(_ex1[1]) + ''' m、着地の速さ ''' + sg(_ex1[3]) + ''' m/s（「① 水平投射」で高さ 19.6、初速度 14.7）</li>
<li>地面から、水平と 30° の向きに 19.6 m/s で投げた。→ 最高点の高さ ''' + sg(_ex2[2]) + ''' m、滞空時間 ''' + sg(_ex2[3]) + ''' 秒、水平到達距離 ''' + sg(_ex2[4]) + ''' m（「② 斜方投射」で初速度 19.6、角度 30）</li>
</ul>
<h3>モンキーハンティング</h3>
<p>木の枝にぶら下がった的（サル）をまっすぐねらって弾を撃ち、発射と同時に的が落ちはじめるとします。重力がなければ、弾はねらいの直線の上を等速で進み、時間 t＝（的までの距離）÷v<sub>0</sub> で的の位置に着きます。実際には、弾はこの直線から ½gt² だけ下にずれます。的も同じ t 秒間に ½gt² だけ落ちるので、<b>弾と的は同じ高さで出会い、必ず当たります</b>（地面に着く前に届く場合）。初速度が小さいほど当たるまでの時間が長くなり、当たる位置が低くなるだけです。</p>
<p>たとえば、水平に 9.0 m、高さ 4.5 m の位置の的を初速度 14.0 m/s でねらうと、的までの距離は ''' + sg(math.hypot(9.0, 4.5)) + ''' m、当たるまでの時間は ''' + sg(_mk_t) + ''' 秒、その間の落下距離は ''' + sg(_mk_drop) + ''' m なので、高さ ''' + sg(4.5 - _mk_drop) + ''' m で当たります。「的：落ちない」を選ぶと、弾が的の ''' + sg(_mk_drop) + ''' m 下を通ることも確かめられます。</p>
<h3>空気抵抗がある場合</h3>
<p>物体が空気中を動くと、運動をさまたげる向きに空気抵抗がはたらきます。「④ 空気抵抗・重力」では、<b>速さに比例する抵抗力 f＝kv</b>（k は比例定数）を、速度と逆向きに受けるものとして軌道を計算しています。運動方程式は、水平方向が ma<sub>x</sub>＝−kv<sub>x</sub>、鉛直方向（上向きを正）が ma<sub>y</sub>＝−mg−kv<sub>y</sub> です。水平方向の速さはしだいに小さくなり、軌道は左右対称ではなくなります。長く落ち続けると、抵抗力と重力がつり合って速さが一定になります。このときの速さ <b>mg/k</b> を終端速度といいます。</p>
<p>下の表は、質量 0.20 kg の球を初速度 20 m/s・45° で投げたときの値です（質量と k は、このシミュレーションで仮に置いた値です）。</p>
''' + TBL_DRAG + '''
<h3>重力加速度がちがう場所</h3>
<p>重力加速度 g が小さい天体では、同じ投げ方でも、ゆっくり落ちて遠くまで届きます。空気抵抗がなければ、最高点の高さ・滞空時間・水平到達距離は、どれも g に反比例します。下の表は、初速度 20 m/s・45° で投げたときの値です。</p>
''' + TBL_BODY + N(
    "<b>このシミュレーションで単純化している点</b>：物体は大きさのない点（質点）として計算し、回転や風、高さによる重力の変化は考えていません。地球の重力加速度は、教科書で使われる 9.8 m/s² にしています（標準重力加速度は 9.80665 m/s²）。月・火星・木星の値は、NASA のファクトシートにある赤道での値（木星は気圧が 1 bar（約1気圧）になる高さでの値）で、月・火星・木星では空気抵抗を考えていません。空気抵抗の画面の球の質量（0.20 kg）と比例定数 k は仮に置いた値です。実際のボールの空気抵抗は、ふつうの速さでは速さの2乗に比例する成分が大きく、ここでの計算（速さに比例）とは軌道がちがいます。動きは、見やすいように実際より遅く（または速く）再生することがあり、再生の速さは画面の表の右上に示しています。「③ モンキーハンティング」では、発射台の先の長さを無視し、弾は発射台の回転の中心から出るものとしています。") + '''

<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「高等学校学習指導要領（平成30年告示）解説 理科編 理数編」物理（1）様々な運動（ア）平面内の運動と剛体のつり合い「放物運動」、物理基礎（1）物体の運動とエネルギー（イ）様々な力とその働き「物体の落下運動」（''' + A(MEXT_KOU, "文部科学省 学習指導要領のページ") + '''）</li>
<li>高等学校「物理基礎」「物理」の教科書（落体の運動、水平投射、斜方投射、空気の抵抗と終端速度）。重力加速度の大きさ 9.8 m/s²</li>
<li>NASA Space Science Data Coordinated Archive（NSSDCA）「Moon Fact Sheet」「Mars Fact Sheet」「Jupiter Fact Sheet」：Surface acceleration (eq) 月 1.62 m/s²、火星 3.69 m/s²、木星 Acceleration (eq., 1 bar) 23.12 m/s²（''' + A(NASA_FS, "NASA Planetary Fact Sheet") + '''。2026年12月に確認）</li>
<li>国立天文台 編「理科年表」（標準重力加速度 9.80665 m/s²）</li>
</ul>
'''

def _deg(t): return re.sub("°(</b>)? (?=[^ -~])", "°"+chr(92)+"1", t)   # 「°」のあとの空白をつめる（全角幅の「°」で間があきすぎるため）
ARTICLE = _deg(ARTICLE)

sim(slug="houbutsu-undou", cat="rika", emoji="🎯", score=80,
    title="放物運動のシミュレーター（水平投射・斜方投射・モンキーハンティング）",
    title_tag="放物運動のシミュレーター｜水平投射・斜方投射の軌道と最高点・滞空時間・水平到達距離、モンキーハンティング、空気抵抗（物理基礎・物理）",
    meta_desc="水平投射と自由落下が同時に落ちるようすを0.1秒ごとの位置で確かめ、斜方投射は初速度と角度を指で変えて最高点・滞空時間・水平到達距離を計算。モンキーハンティング、空気抵抗、月や火星の重力も見られる高校物理の無料シミュレーター。",
    og_title="放物運動のシミュレーター（水平投射・斜方投射・モンキーハンティング）",
    og_desc="水平投射と自由落下が同時に落ちるようすを0.1秒ごとの位置で確かめ、斜方投射は初速度と角度を指で変えて最高点・滞空時間・水平到達距離を計算。モンキーハンティング、空気抵抗、月や火星の重力もくらべられます。",
    card_desc="水平投射と自由落下は同時に落ちる。斜方投射は角度を指で変えて到達距離をくらべる。モンキーハンティング、空気抵抗も。",
    lead="水平に投げた球と真下に落とした球を、0.1秒ごとの位置でくらべられます。斜方投射は、矢印を指で動かして初速度と角度を変えると、最高点・滞空時間・水平到達距離がその場で出ます。モンキーハンティング、空気抵抗、月・火星の重力も確かめられます。",
    model="高校物理 放物運動（水平投射・斜方投射）",
    level="高校（物理基礎・物理）",
    unit="高等学校 物理（1）様々な運動 ア（ア）平面内の運動と剛体のつり合い ㋑放物運動／物理基礎（1）物体の運動とエネルギー ア（イ）様々な力とその働き ㋓物体の落下運動",
    canvas=STAGE,
    controls=numslider("v1", "初速度 v<sub>0</sub>（水平）", 1, 30, 7, 0.5, "m/s")
           + numslider("h1", "投げる高さ h", 1, 100, 4.9, 0.5, "m")
           + numslider("v2", "初速度 v<sub>0</sub>", 1, 30, 20, 0.5, "m/s")
           + numslider("th", "投げる角度 θ", 0, 90, 30, 1, "°")
           + numslider("v3", "弾の初速度 v<sub>0</sub>", 3, 30, 14, 0.5, "m/s")
           + select("tgt", "的", [("fall", "発射と同時に落ちる"), ("fixed", "落ちない（固定）")])
           + select("sel4", "くらべるもの", [("drag", "地球：空気抵抗なし と あり"), ("moon", "地球 と 月（g＝1.62 m/s²）"), ("mars", "地球 と 火星（g＝3.69 m/s²）"), ("jupiter", "地球 と 木星（g＝23.12 m/s²）")])
           + slider("k", "抵抗力の比例定数 k（球の質量 0.20 kg）", 0, 0.5, 0.1, 0.01, "{v} kg/s"),
    buttons=btn("b1", "▶ 同時にはなす", True) + btn("b2", "⏮ もどす") + btn("b3", "⏭ 0.1秒ずつ進める"),
    stats=stats([("s1", "落下時間（A・B共通）", False), ("s2", "着地の速さ（B）", False), ("s3", "着地の向き（水平から下向き）", False), ("s4", "Bの水平到達距離", True)]),
    legend="重力加速度は 9.8 m/s² です。①は緑の矢印の先と支柱の ↕、②④は紫の矢印の先、③は的を、指でドラッグして動かせます。数値のらんに直接入力することもできます（0.1きざみ）。矢印は 緑＝速度の水平成分、ピンク＝鉛直成分、紫＝速度 を表します。グラフの高さ y と速度の鉛直成分 v<sub>y</sub> は、上向きを正としています。空気抵抗は④の「抵抗あり」だけで考えています。",
    article=ARTICLE,
    faqs=[(q, _deg(a)) for q, a in [("水平に投げた球と、同時に真下に落とした球は、どちらが先に地面に着きますか？", "空気抵抗を考えなければ、同時に着きます。水平に投げた球も、鉛直方向には自由落下と同じ運動をするからです。高さ h から落ちる時間は √(2h/g) で、水平方向の速さにはよりません。高さ 4.9 m なら、どちらも %s 秒後に着地します。" % sg(hthrow(4.9, 7)[0])),
          ("斜方投射で、いちばん遠くまで届く角度は何度ですか？", "空気抵抗を考えず、投げた高さと同じ高さに落ちる場合は 45° です。水平到達距離は R＝v₀²sin2θ／g で表され、sin2θ が最大の 1 になるのが θ＝45° だからです。初速度 20 m/s なら、45° で %s m 届きます。" % sg(oblique(20, 45)[4])),
          ("30°と60°で投げると、水平到達距離が同じになるのはなぜですか？", "水平到達距離 R＝v₀²sin2θ／g の sin2θ が、30° では sin60°、60° では sin120° で、同じ値になるからです。足して 90° になる2つの角度では、到達距離が等しくなります。初速度 20 m/s のとき、どちらも %s m です。ただし、最高点の高さは 30° で %s m、60° で %s m とちがいます。" % (sg(oblique(20, 30)[4]), sg(oblique(20, 30)[2]), sg(oblique(20, 60)[2]))),
          ("斜方投射の最高点で、速度は0になりますか？", "0にはなりません。最高点で0になるのは鉛直方向の速度だけで、水平方向の速度 v₀cosθ はそのまま残っています。初速度 20 m/s・30° なら、最高点での速さは %s m/s です。加速度は、最高点でも下向きに 9.8 m/s² です。" % sg(oblique(20, 30)[0])),
          ("モンキーハンティングで、弾が的に当たるのはなぜですか？", "重力がなければ、弾はねらいの直線の上を進んで的に当たります。実際には、弾はその直線から ½gt² だけ下にずれますが、発射と同時に落ちはじめた的も、同じ時間に ½gt² だけ落ちます。落ちる距離が同じなので、弾と的は同じ高さで出会います。弾の初速度が変わっても、当たる高さが変わるだけです。"),
          ("空気抵抗があると、放物運動はどう変わりますか？", "最高点が低くなり、水平到達距離が短くなります。軌道は左右対称ではなくなり、落ちるときのほうが急になります。速さに比例する抵抗力（質量 0.20 kg、比例定数 0.10 kg/s と仮定）では、初速度 20 m/s・45° の水平到達距離は、抵抗なしの %s m から %s m に短くなります。到達距離が最大になる角度も、45° より小さくなります。" % (sg(oblique(20, 45)[4]), sg(_d10[3])))]],
    rel=[("kiroku-timer", "🛒", "記録タイマーと台車の運動シミュレーター（斜面の運動・自由落下）"),
         ("chikara-gousei", "📐", "力の合成と分解のシミュレーター（力の平行四辺形・斜面上の物体・3力のつり合い）"),
         ("tan-shindou", "🌀", "単振動シミュレーター（ばね振り子・単振り子）"),
         ("gravity", "🌌", "重力シミュレーター"),
         ("newtons-cradle", "🟤", "ニュートンのゆりかご")],
    js=JS)
