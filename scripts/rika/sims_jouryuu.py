# -*- coding: utf-8 -*-
"""理科の授業向けシミュ（2026-12-03）蒸留（水とエタノールの混合物を加熱して分ける）
   jouryuu … 中1「身の回りの物質」（第1分野（2）ア（ウ）状態変化 ㋑物質の融点と沸点）
   上＝実験装置（枝つきフラスコ・温度計・沸騰石・ガスバーナー・ガラス管・氷水で冷やした試験管3本）
   下＝時間と温度のグラフ＋粒子のモデル ／ 3本の液の比べ ／ 安全の確かめ
   計算：気液平衡はアントワン式＋ファンラール式（1気圧）。枝の手前で蒸気の一部が液にもどる（分縮）を1段入れた単蒸留。
         時間の流れは最初に全部計算しておき（simulate）、再生位置 t の状態を読むだけ（at）。
   下の Python 版 simulate は JS と同じ計算（記事の表・照合用）。"""
import math
from common import canvas, select, slider, btn, stats, T, N, P

SIMS = []
def sim(**kw): SIMS.append(kw)

MEXT_CHU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)
def F(t): return '<span style="white-space:nowrap">%s</span>' % t   # 表の中で1文字ずつ折り返さない

# ---------- 計算（JS と同じ式・同じ定数） ----------
A12, A21 = 1.6798, 0.9227            # ファンラール定数（エタノール(1)−水(2)）
ME, MW = 46.07, 18.015               # 分子量
RE, RW = 0.78934, 0.99823            # 20℃の密度 g/cm³
CPE, CPW = 2.44, 4.18                # 比熱 J/(g·K)
HE, HW = 38560.0, 40660.0            # 蒸発熱 J/mol（沸点での値）
QIN, PHI, TROOM, VT, LAG, DT = 40.0, 0.5, 20.0, 3.0, 4.0, 0.5
DW = [0.99823, 0.98187, 0.96864, 0.95382, 0.93518, 0.91384, 0.89113, 0.86766, 0.84344, 0.81797, 0.78934]  # 20℃ 質量0〜100%（10%きざみ）
NX = 500

def rho(w):
    i = min(9, int(math.floor(w * 10))); f = w * 10 - i
    return DW[i] + (DW[i + 1] - DW[i]) * f
def p_e(t): return 10 ** (8.11220 - 1592.864 / (t + 226.184))
def p_w(t): return 10 ** (8.07131 - 1730.63 / (t + 233.426))
def bubble(x):
    if x <= 0: g1, g2 = math.exp(A12), 1.0
    elif x >= 1: g1, g2 = 1.0, math.exp(A21)
    else:
        g1 = math.exp(A12 / (1 + A12 * x / (A21 * (1 - x))) ** 2); g2 = math.exp(A21 / (1 + A21 * (1 - x) / (A12 * x)) ** 2)
    lo, hi = 60.0, 105.0
    for _ in range(50):
        t = (lo + hi) / 2
        if x * g1 * p_e(t) + (1 - x) * g2 * p_w(t) > 760: hi = t
        else: lo = t
    t = (lo + hi) / 2
    return t, x * g1 * p_e(t) / 760
_VT = [bubble(i / NX) for i in range(NX + 1)]
def vle(x):
    u = max(0.0, min(1.0, x)) * NX; i = min(NX - 1, int(math.floor(u))); f = u - i
    return _VT[i][0] + (_VT[i + 1][0] - _VT[i][0]) * f, _VT[i][1] + (_VT[i + 1][1] - _VT[i][1]) * f
def stage(y0):
    lo, hi = 0.0, 1.0
    for _ in range(40):
        m = (lo + hi) / 2
        if PHI * m + (1 - PHI) * vle(m)[1] > y0: hi = m
        else: lo = m
    return (lo + hi) / 2
def wfrac(ne, nw):
    a, b = ne * ME, nw * MW
    return a / (a + b) if a + b > 0 else 0.0
def simulate(vw, ve):
    nw, ne, tl, r, t, k, ce, cw, boil, t_boil = vw * RW / MW, ve * RE / ME, TROOM, TROOM, 0.0, 0, 0.0, 0.0, False, -1.0
    x0 = ne / (ne + nw); b0 = vle(x0); t1s = vle(stage(b0[1]))[0]; kk = (t1s - TROOM) / (b0[0] - TROOM)
    tubes = []; t_start = 0.0; ta = -1.0
    while k < 3 and t < 3000:
        x = ne / (ne + nw); b = vle(x)
        if not boil:
            tl += QIN / (nw * MW * CPW + ne * ME * CPE) * DT
            if tl >= b[0]: tl = b[0]; boil = True; t_boil = t + DT; t_start = t_boil
            tgt = TROOM + (tl - TROOM) * kk
        else:
            y0 = b[1]; s1 = vle(stage(y0)); y1 = s1[1]; tl = b[0]; tgt = s1[0]
            d = (1 - PHI) * QIN / (y0 * HE + (1 - y0) * HW) * DT
            de = min(ne, d * y1); dw = min(nw, d * (1 - y1)); ne -= de; nw -= dw; ce += de; cw += dw
        r += (tgt - r) * (1 - math.exp(-DT / LAG)); t += DT
        if boil:
            if ta < 0: ta = tgt
            wc = wfrac(ce, cw); vol = (ce * ME + cw * MW) / rho(wc)
            if vol >= VT:
                tubes.append(dict(t0=t_start, t1=t, w=wc, rho=rho(wc), Ta=ta, Tb=tgt)); k += 1; ce = cw = 0.0; t_start = t; ta = -1.0
    return dict(x0=x0, Tb0=b0[0], T1s=t1s, tBoil=t_boil, tEnd=t, tubes=tubes)

LIQ = [("m205", "水20 cm³＋エタノール5 cm³", 20, 5), ("m173", "水17 cm³＋エタノール3 cm³", 17, 3), ("m1010", "水10 cm³＋エタノール10 cm³", 10, 10),
       ("w", "水だけ 25 cm³", 25, 0), ("e", "エタノールだけ 25 cm³", 0, 25)]
RES = {k: simulate(vw, ve) for k, _, vw, ve in LIQ}
def _burn(w): return "よく燃える" if w >= 0.6 else ("火はつくが、すぐ消える" if w >= 0.3 else "火がつかない")
def _row(k, nm):
    r = RES[k]
    return [F(nm), F("約%.0f℃" % r["tubes"][0]["Ta"])] + [F("約%d%%" % round(tb["w"] * 100)) + "<br>" + F(_burn(tb["w"])) for tb in r["tubes"]] + [F("約%.0f℃" % r["tubes"][2]["Tb"]) + "<br>" + F("%d分%02d秒" % (r["tEnd"] // 60, r["tEnd"] % 60))]
RESULT_TABLE = T([_row(k, nm) for k, nm, _, _ in LIQ], [F("フラスコに入れる液"), F("出始めの温度"), F("1本目のエタノール"), F("2本目"), F("3本目"), F("終わりの温度と時間")])
_M = RES["m205"]["tubes"]

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); const W=cv.width,H=cv.height; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
  const TAU=6.2832;
  function tx(s,x,y,size,col,align,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.fillStyle=col; ctx.textAlign=align||'left'; ctx.fillText(s,x,y); ctx.textAlign='left'; }
  function tw(s,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(s).width; }
  function rr(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function tag(s,x,y,size,col,bg,align){ const w=tw(s,size,true), x0=align==='right'?x-w:align==='center'?x-w/2:x; ctx.fillStyle=bg||'rgba(255,255,255,0.94)'; rr(x0-5,y-size-2,w+10,size+8,6); ctx.fill(); tx(s,x0,y,size,col,'left',true); }
  function arrow(x1,y1,x2,y2,col,w,s){ const dx=x2-x1, dy=y2-y1, l=Math.hypot(dx,dy); if(l<2) return; const ux=dx/l, uy=dy/l; ctx.strokeStyle=col; ctx.lineWidth=w; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2-ux*s*1.3,y2-uy*s*1.3); ctx.stroke(); ctx.lineCap='butt';
    ctx.fillStyle=col; ctx.beginPath(); ctx.moveTo(x2,y2); ctx.lineTo(x2-ux*s*1.7-uy*s,y2-uy*s*1.7+ux*s); ctx.lineTo(x2-ux*s*1.7+uy*s,y2-uy*s*1.7-ux*s); ctx.closePath(); ctx.fill(); }
  function ln(x1,y1,x2,y2){ ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2,y2); ctx.stroke(); }
  function dot(x,y,r,col,st){ ctx.fillStyle=col; ctx.beginPath(); ctx.arc(x,y,r,0,TAU); ctx.fill(); if(st){ ctx.strokeStyle=st; ctx.lineWidth=1; ctx.stroke(); } }
  const lerp=(a,b,p)=>a+(b-a)*p, ease=p=>p*p*(3-2*p), hash=i=>{ const v=Math.sin(i*12.9898)*43758.5453; return v-Math.floor(v); };
  // ---- 計算：気液平衡（アントワン式＋ファンラール式・1気圧）と、枝の手前で一部が液にもどる単蒸留 ----
  const A12=1.6798, A21=0.9227, ME=46.07, MW=18.015, RE=0.78934, RW=0.99823, CPE=2.44, CPW=4.18, HE=38560, HW=40660, QIN=40, PHI=0.5, TROOM=20, VT=3, LAG=4, DT=0.5, NX=500;
  const DW=[0.99823,0.98187,0.96864,0.95382,0.93518,0.91384,0.89113,0.86766,0.84344,0.81797,0.78934];
  function rho(w){ const i=Math.min(9,Math.floor(w*10)), f=w*10-i; return DW[i]+(DW[i+1]-DW[i])*f; }
  const pE=T=>Math.pow(10,8.11220-1592.864/(T+226.184)), pW=T=>Math.pow(10,8.07131-1730.63/(T+233.426));
  function bubble(x){ let g1, g2; if(x<=0){ g1=Math.exp(A12); g2=1; } else if(x>=1){ g1=1; g2=Math.exp(A21); } else { g1=Math.exp(A12/Math.pow(1+A12*x/(A21*(1-x)),2)); g2=Math.exp(A21/Math.pow(1+A21*(1-x)/(A12*x),2)); }
    let lo=60, hi=105; for(let i=0;i<50;i++){ const T=(lo+hi)/2; if(x*g1*pE(T)+(1-x)*g2*pW(T)>760) hi=T; else lo=T; } const T=(lo+hi)/2; return [T,x*g1*pE(T)/760]; }
  const VTT=[], VYY=[]; for(let i=0;i<=NX;i++){ const b=bubble(i/NX); VTT.push(b[0]); VYY.push(b[1]); }
  function vle(x){ const u=clamp(x,0,1)*NX, i=Math.min(NX-1,Math.floor(u)), f=u-i; return [VTT[i]+(VTT[i+1]-VTT[i])*f,VYY[i]+(VYY[i+1]-VYY[i])*f]; }
  function stage(y0){ let lo=0, hi=1; for(let i=0;i<40;i++){ const m=(lo+hi)/2; if(PHI*m+(1-PHI)*vle(m)[1]>y0) hi=m; else lo=m; } return (lo+hi)/2; }
  const wfrac=(nE,nW)=>{ const a=nE*ME, b=nW*MW; return a+b>0?a/(a+b):0; }, mf=q=>q*ME/(q*ME+(1-q)*MW);
  function simulate(vw,ve){
    let nW=vw*RW/MW, nE=ve*RE/ME, TL=TROOM, R=TROOM, t=0, k=0, cE=0, cW=0, boil=false, tBoil=-1, tStart=0, Ta=-1;
    const x0=nE/(nE+nW), b0=vle(x0), T1s=vle(stage(b0[1]))[0], kk=(T1s-TROOM)/(b0[0]-TROOM);
    const o={t:[],R:[],TL:[],x:[],vf:[],k:[],v:[],w:[],tubes:[],x0:x0,Tb0:b0[0],T1s:T1s};
    const rec=()=>{ o.t.push(t); o.R.push(R); o.TL.push(TL); o.x.push(nE/(nE+nW)); o.vf.push((nE*ME+nW*MW)/rho(wfrac(nE,nW))); o.k.push(k); const wc=wfrac(cE,cW); o.v.push((cE*ME+cW*MW)/rho(wc)); o.w.push(wc); };
    rec();
    while(k<3&&t<3000){ const x=nE/(nE+nW), b=vle(x); let tgt;
      if(!boil){ TL+=QIN/(nW*MW*CPW+nE*ME*CPE)*DT; if(TL>=b[0]){ TL=b[0]; boil=true; tBoil=t+DT; tStart=tBoil; } tgt=TROOM+(TL-TROOM)*kk; }
      else { const y0=b[1], s1=vle(stage(y0)), y1=s1[1]; TL=b[0]; tgt=s1[0];
        const D=(1-PHI)*QIN/(y0*HE+(1-y0)*HW)*DT, dE=Math.min(nE,D*y1), dW=Math.min(nW,D*(1-y1)); nE-=dE; nW-=dW; cE+=dE; cW+=dW; }
      R+=(tgt-R)*(1-Math.exp(-DT/LAG)); t+=DT; rec();
      if(boil){ if(Ta<0) Ta=tgt; const wc=wfrac(cE,cW), vol=(cE*ME+cW*MW)/rho(wc);
        if(vol>=VT){ o.tubes.push({t0:tStart,t1:t,w:wc,rho:rho(wc),Ta:Ta,Tb:tgt}); k++; cE=0; cW=0; tStart=t; Ta=-1; } } }
    o.tBoil=tBoil; o.tEnd=t; return o; }
  // ---- 設定 ----
  const LQ={ m205:{nm:'水20 cm³＋エタノール5 cm³',sh:'水20＋エタノール5',vw:20,ve:5}, m173:{nm:'水17 cm³＋エタノール3 cm³',sh:'水17＋エタノール3',vw:17,ve:3}, m1010:{nm:'水10 cm³＋エタノール10 cm³',sh:'水10＋エタノール10',vw:10,ve:10},
    w:{nm:'水だけ 25 cm³',sh:'水だけ',vw:25,ve:0}, e:{nm:'エタノールだけ 25 cm³',sh:'エタノールだけ',vw:0,ve:25} };
  const cache={}, traj=k=>cache[k]||(cache[k]=simulate(LQ[k].vw,LQ[k].ve));
  const FX=112, FY=204, FR=48, NW=13, NT=58, BRY=96, GX=318, SP=58, TM=204, TBm=300, TIP=217, LIFT=17, TABLE=312, PY=340, PH=292, ZN=40, ZT=PY+26, ZB=PY+PH-58, ZS=PY+134, ZX0=384, ZX1=626;
  const CE='#f97316', CWA='#2563eb', BAND=['#ea580c','#9333ea','#0891b2'];
  let liq='m205', TR=traj(liq), t=0, on=false, done=false, fin=0, view='graph', safe=0, ref=false, speed=20, tNow=0, lift=0, bx=GX+SP, parts=[], bubs=[], drops=[], zl=[], zg=[], acc={p:0,b:0,d:0,z:0}, lastT=0, lastStat=0, S=null, hold=false;
  const mix=()=>LQ[liq].vw>0&&LQ[liq].ve>0, pc=v=>Math.round(v*100), fmt=s=>Math.floor(s/60)+'分'+String(Math.floor(s%60)).padStart(2,'0')+'秒';
  const flameOn=()=>(on||t>0)&&!(done&&fin>1.3), lvY=()=>FY+FR-(14+44*Math.pow(clamp(S.vf/25,0,1),0.6));
  function liqCol(w,a){ const c=[191,219,254], d=[253,186,116]; return 'rgba('+c.map((v,i)=>Math.round(lerp(v,d[i],clamp(w,0,1)))).join(',')+','+a+')'; }
  // 再生位置 tt の状態（あらかじめ計算した流れから読む）
  function at(tt){ const o=TR, n=o.t.length-1, u=clamp(tt/DT,0,n), i=Math.min(n-1,Math.floor(u)), f=u-i, L=a=>a[i]+(a[i+1]-a[i])*f;
    const k=o.k[i], same=o.k[i+1]===k, v=Math.min(VT,same?L(o.v):o.v[i]), x=L(o.x), boil=o.tBoil>=0&&tt>=o.tBoil-1e-9, y0=vle(x)[1], x1=stage(y0), y1=vle(x1)[1];
    return {i:i,R:L(o.R),TL:L(o.TL),x:x,wl:mf(x),y0:y0,x1:x1,y1:y1,w1:mf(y1),vf:L(o.vf),k:k,v:v,boil:boil,heat:clamp((L(o.TL)-TROOM)/(o.Tb0-TROOM),0,1),
      vol:[0,1,2].map(j=>j<k?VT:j===k?v:0), wt:[0,1,2].map(j=>j<k?o.tubes[j].w:j===k?(same?L(o.w):o.w[i]):0)}; }
  function initZoom(){ zl=[]; zg=[]; const ne=Math.round(TR.x0*ZN); for(let i=0;i<ZN;i++) zl.push({hx:ZX0+17+(i%8)*29.7+rnd(-3,3),hy:ZS+14+Math.floor(i/8)*18.5+rnd(-2.5,2.5),p1:rnd(0,6.28),p2:rnd(0,6.28),w1:rnd(5,9),w2:rnd(5,9),x:0,y:0,e:false}); for(let i=0;i<ne;i++) zl[Math.floor(hash(i+3)*ZN*0.999)].e=true;
    let c=zl.filter(o=>o.e).length; for(let i=0;c<ne&&i<ZN;i++) if(!zl[i].e){ zl[i].e=true; c++; } }
  function reset(){ TR=traj(liq); t=0; on=false; done=false; fin=0; lift=0; bx=GX+SP; parts=[]; bubs=[]; drops=[]; acc={p:0,b:0,d:0,z:0}; initZoom(); S=at(0); syncUI(); }
  // ---- 枝 → ゴム管 → ガラス管 の道すじ（lift＝ガラス管を持ち上げた量）----
  function pathPts(){ const L=lift*LIFT; return [[FX+NW,BRY],[243,135.6],[268,144-L*0.5],[296,153.4-L],[311,160-L],[317,169-L],[318,180-L],[318,TIP-L]]; }
  function along(P,s){ for(let i=0;i<P.length-1;i++){ const dx=P[i+1][0]-P[i][0], dy=P[i+1][1]-P[i][1], l=Math.hypot(dx,dy); if(s<=l||i===P.length-2){ const q=clamp(s/l,0,1); return [P[i][0]+dx*q,P[i][1]+dy*q]; } s-=l; } }
  const PLEN=(()=>{ const P=pathPts(); let l=0; for(let i=0;i<P.length-1;i++) l+=Math.hypot(P[i+1][0]-P[i][0],P[i+1][1]-P[i][1]); return l; })();
  const px=(p,lv)=>FX+p.off*(p.y>158?1+1.3*clamp((p.y-158)/Math.max(1,lv-158),0,1):1)+1.5*Math.sin(tNow*9+p.ph);
  function step(dt){ if(hold) return; tNow+=dt;
    if(on&&!done){ t+=dt*speed; if(t>=TR.tEnd){ t=TR.tEnd; done=true; on=false; fin=0; syncUI(); } }
    if(done) fin+=dt;
    S=at(t);
    const bt=GX-((done?2:S.k)-1)*SP;
    if(done||Math.abs(bx-bt)>0.5){ lift=Math.min(1,lift+dt*3.5); if(lift>=1) bx+=clamp(bt-bx,-170*dt,170*dt); } else lift=Math.max(0,lift-dt*3.5);
    syncZoom(on||done);
    if(!(on||done)) return;
    const boiling=S.boil&&!(done&&fin>1.3), lv=lvY();
    acc.b+=dt*(boiling?20:(!done&&S.heat>0.7?(S.heat-0.7)*30:0)); while(acc.b>1){ acc.b-=1; bubs.push({x:FX+[-20,-7,8,21][Math.floor(Math.random()*4)]+rnd(-2,2),y:FY+FR-10,r:rnd(1.5,boiling?4.5:2.5),vy:rnd(45,80),ph:rnd(0,6)}); }
    bubs.forEach(b=>{ b.y-=b.vy*dt; b.x+=Math.sin(tNow*7+b.ph)*12*dt; if(b.y<lv+b.r) b.dead=1; }); bubs=bubs.filter(b=>!b.dead);
    if(boiling){ acc.p+=dt*18; while(acc.p>1){ acc.p-=1; const back=Math.random()<PHI; parts.push({m:back?1:0,e:Math.random()<(back?S.x1:S.y1),off:(Math.random()<0.5?-1:1)*rnd(5,10),y:lv-2,top:back?rnd(104,150):BRY+rnd(-3,3),s:-1,ph:rnd(0,6),sx:0,sy:0}); } }
    parts.forEach(p=>{
      if(p.s<0){ p.y-=75*dt; if(p.y<=p.top){ if(p.m===1){ p.s=1; p.off=Math.sign(p.off)*(NW-3.5); } else { p.s=0; p.sx=px(p,lv); p.sy=p.y; } } }
      else if(p.m===1){ p.y+=42*dt; if(p.y>Math.min(lv,162)) p.dead=1; }
      else { p.s+=95*dt; if(p.s>PLEN) p.dead=1; } });
    parts=parts.filter(p=>!p.dead); if(parts.length>220) parts.splice(0,parts.length-220);
    if(boiling&&lift<0.05){ acc.d+=dt*3.2; while(acc.d>1){ acc.d-=1; drops.push({y:TIP+3,vy:30,w:S.w1}); } }
    const kk=done?2:S.k, floorY=TBm-(S.vol[kk]>0.01?4+S.vol[kk]/VT*44:2);
    drops.forEach(d=>{ d.vy+=420*dt; d.y+=d.vy*dt; if(d.y>floorY) d.dead=1; }); drops=drops.filter(d=>!d.dead);
    acc.z+=dt*(boiling?7:(done?0:2.2*Math.pow(S.heat,3))); while(acc.z>1){ acc.z-=1; zg.push({x:rnd(ZX0+10,ZX1-10),y:ZS-2,vx:rnd(-25,25),vy:-rnd(80,130),e:Math.random()<S.y0}); }
    zg.forEach(o=>{ o.x+=o.vx*dt; o.y+=o.vy*dt; if(o.x<ZX0+8||o.x>ZX1-8) o.vx=-o.vx; }); zg=zg.filter(o=>o.y>ZT-10);
  }
  // 粒子のモデル（液面の拡大）：液の中のエタノールの数を、いまの割合に合わせる（live のときは、減った分が液面から飛び出す）
  function syncZoom(live){ const ne=Math.round(S.x*ZN); let ce=zl.filter(o=>o.e).length;
    while(ce>ne){ const c=zl.filter(o=>o.e).sort((a,b)=>a.hy-b.hy)[0]; c.e=false; if(live) zg.push({x:c.hx,y:ZS-2,vx:rnd(-25,25),vy:-rnd(80,130),e:true}); ce--; }
    while(ce<ne){ const c=zl.filter(o=>!o.e); c[Math.floor(Math.random()*c.length)].e=true; ce++; } }
  // ---- 絵の部品 ----
  function mtube(x,yt,yb,hw,lvl,col){ const p=()=>{ ctx.beginPath(); ctx.moveTo(x-hw,yt); ctx.lineTo(x-hw,yb-hw); ctx.arc(x,yb-hw,hw,Math.PI,0,true); ctx.lineTo(x+hw,yt); };
    ctx.fillStyle='#fff'; p(); ctx.fill(); if(lvl<yb-0.5){ ctx.save(); p(); ctx.clip(); ctx.fillStyle=col; ctx.fillRect(x-hw,lvl,hw*2,yb-lvl+1); ctx.restore(); ctx.strokeStyle='rgba(30,64,175,.45)'; ctx.lineWidth=1; ln(x-hw+1,lvl,x+hw-1,lvl); }
    ctx.strokeStyle='#64748b'; ctx.lineWidth=1.8; ctx.lineJoin='round'; p(); ctx.stroke(); ln(x-hw-3,yt,x-hw,yt); ln(x+hw,yt,x+hw+3,yt); }
  function mflask(x,y,r,lvl,col){ const nw=r*0.3, a=Math.asin(nw/r), top=y-r*2; ctx.save(); ctx.beginPath(); ctx.arc(x,y,r-1,0,TAU); ctx.clip(); ctx.fillStyle=col; ctx.fillRect(x-r,lvl,2*r,2*r); ctx.restore();
    ctx.strokeStyle='#475569'; ctx.lineWidth=2; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(x+nw,top); ctx.lineTo(x+nw,y-r*Math.cos(a)); ctx.arc(x,y,r,-Math.PI/2+a,Math.PI*1.5-a); ctx.lineTo(x-nw,top); ctx.stroke(); }
  function gflame(x,y,s){ const f=s*(1+0.09*Math.sin(tNow*23)+0.05*Math.sin(tNow*37.7)); ctx.fillStyle='rgba(37,99,235,.72)'; ctx.beginPath(); ctx.moveTo(x-7,y); ctx.quadraticCurveTo(x-9,y-11*s,x,y-23*f); ctx.quadraticCurveTo(x+9,y-11*s,x+7,y); ctx.closePath(); ctx.fill();
    ctx.fillStyle='rgba(191,219,254,.95)'; ctx.beginPath(); ctx.moveTo(x-3.5,y); ctx.quadraticCurveTo(x-4,y-6*s,x,y-11*f); ctx.quadraticCurveTo(x+4,y-6*s,x+3.5,y); ctx.closePath(); ctx.fill(); }
  function oflame(x,y,s){ if(s<=0.03) return; ctx.fillStyle='rgba(96,165,250,.55)'; ctx.beginPath(); ctx.ellipse(x,y-10*s,7.5*s,13*s,0,0,TAU); ctx.fill(); ctx.fillStyle='#fb923c'; ctx.beginPath(); ctx.ellipse(x,y-8*s,5*s,10*s,0,0,TAU); ctx.fill(); ctx.fillStyle='#fde047'; ctx.beginPath(); ctx.ellipse(x,y-5*s,2.6*s,5.5*s,0,0,TAU); ctx.fill(); }
  function burnerAt(x,y,s){ ctx.fillStyle='#64748b'; rr(x-17*s,y-9*s,34*s,9*s,3); ctx.fill(); ctx.fillStyle='#94a3b8'; ctx.fillRect(x-6*s,y-31*s,12*s,22*s); ctx.fillStyle='#475569'; ctx.fillRect(x-9*s,y-20*s,18*s,4*s); }
  function panel(x,y,w,h){ ctx.fillStyle='#fff'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(x,y,w,h,10); ctx.fill(); ctx.stroke(); }
  function mark(x,y,i,sel){ ctx.fillStyle=sel?'#dc2626':'#fff'; ctx.strokeStyle='#dc2626'; ctx.lineWidth=2; ctx.beginPath(); ctx.arc(x,y,11,0,TAU); ctx.fill(); ctx.stroke(); tx(String(i+1),x,y+4.5,13,sel?'#fff':'#dc2626','center',true); }
  const markers=()=>[[138,228],[84,BRY],[GX+26,214],[142,292],[bx+29,272]];
  function tubeLine(pts,o,inn){ ctx.lineJoin='round'; ctx.lineCap='butt'; ctx.beginPath(); pts.forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1])); ctx.strokeStyle='#64748b'; ctx.lineWidth=o; ctx.stroke(); ctx.strokeStyle='#f1f7fd'; ctx.lineWidth=inn; ctx.stroke(); }
  // ---- 実験装置 ----
  function drawApp(){
    const P=pathPts(), lv=lvY(), boiling=S.boil&&!(done&&fin>1.3), L=lift*LIFT;
    ctx.fillStyle='#e2e8f0'; ctx.fillRect(0,TABLE,W,4);
    // 氷水のビーカーと試験管3本
    const x0=bx-88, x1=bx+88;
    ctx.fillStyle='rgba(186,230,253,.6)'; ctx.fillRect(x0+1,238,x1-x0-2,TABLE-2-238); ctx.strokeStyle='rgba(2,132,199,.55)'; ctx.lineWidth=1.2; ln(x0+1,238,x1-1,238);
    for(let j=0;j<3;j++){ const x=bx+(j-1)*SP, v=S.vol[j], act=j===S.k&&S.boil&&!done;
      mtube(x,TM,TBm,14,v>0.01?TBm-(4+v/VT*44):TBm,liqCol(S.wt[j],1));
      ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1; for(let g=1;g<=3;g++){ const yy=TBm-(4+g/3*44); ln(x+13,yy,x+8,yy); }
      if(act){ ctx.fillStyle=BAND[j]; rr(x-21,TABLE+7,42,17,8); ctx.fill(); } tx((j+1)+'本目',x,TABLE+20,11.5,act?'#fff':'#475569','center',true); }
    [-80,-37,-22,22,37,80].forEach((dx,i)=>{ const yy=237+2.5*Math.sin(tNow*1.6+i*1.9); ctx.save(); ctx.translate(bx+dx,yy); ctx.rotate(0.25*Math.sin(i*2.3+tNow*0.7)); ctx.fillStyle='rgba(255,255,255,.92)'; ctx.strokeStyle='#7dd3fc'; ctx.lineWidth=1.2; rr(-5.5,-5.5,11,11,2.5); ctx.fill(); ctx.stroke(); ctx.restore(); });
    ctx.strokeStyle='#475569'; ctx.lineWidth=2.5; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(x0-5,219); ctx.lineTo(x0,224); ctx.lineTo(x0,TABLE-1); ctx.lineTo(x1,TABLE-1); ctx.lineTo(x1,224); ctx.lineTo(x1+5,219); ctx.stroke();
    tag('試験管',x1+8,250,10.5,'#475569'); tag('氷水',x1+8,290,10.5,'#0369a1');
    // 三脚・金網・ガスバーナー
    ctx.strokeStyle='#475569'; ctx.lineWidth=3; ctx.lineCap='round'; ln(73,256,63,TABLE-1); ln(151,256,161,TABLE-1); ctx.lineCap='butt'; ctx.strokeStyle='#94a3b8'; ctx.lineWidth=4; ln(66,255,158,255);
    burnerAt(112,TABLE,1); if(flameOn()) gflame(112,TABLE-31,1);
    tag('ガスバーナー',112,TABLE+21,10,'#334155',null,'center');
    // フラスコの液・泡・沸騰石
    ctx.save(); ctx.beginPath(); ctx.arc(FX,FY,FR-1,0,TAU); ctx.clip(); ctx.fillStyle=liqCol(S.wl,0.85); ctx.fillRect(FX-FR,lv,FR*2,FR*2);
    bubs.forEach(b=>dot(b.x,b.y,b.r,'rgba(255,255,255,.9)','rgba(71,85,105,.7)'));
    [[-20,243],[-7,247.5],[8,248],[21,243]].forEach((s,i)=>{ ctx.fillStyle='#57534e'; ctx.beginPath(); for(let q=0;q<5;q++){ const an=q*TAU/5+i, r=3.2+1.2*hash(i*7+q); ctx.lineTo(FX+s[0]+Math.cos(an)*r,s[1]+Math.sin(an)*r*0.8); } ctx.closePath(); ctx.fill(); });
    ctx.restore();
    const hw=Math.sqrt(Math.max(0,FR*FR-(lv-FY)*(lv-FY))); ctx.strokeStyle='rgba(30,64,175,.45)'; ctx.lineWidth=1.2; ln(FX-hw+2,lv,FX+hw-2,lv);
    // 首の中の蒸気（上がる粒子・壁を伝って液にもどる粒子）
    parts.forEach(p=>{ if(p.s<0) dot(px(p,lv),p.y,2.6,p.e?CE:CWA); else if(p.m===1){ ctx.fillStyle=p.e?CE:CWA; ctx.beginPath(); ctx.ellipse(FX+p.off,p.y,2.1,3.6,0,0,TAU); ctx.fill(); } });
    // フラスコのガラス
    const a=Math.asin(NW/FR), jy=FY-FR*Math.cos(a);
    ctx.strokeStyle='#475569'; ctx.lineWidth=2.5; ctx.lineJoin='round'; ctx.beginPath(); ctx.arc(FX,FY,FR,-Math.PI/2+a,Math.PI*1.5-a); ctx.lineTo(FX-NW,NT); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(FX+NW,NT); ctx.lineTo(FX+NW,BRY-6); ctx.moveTo(FX+NW,BRY+7); ctx.lineTo(FX+NW,jy); ctx.stroke();
    // 枝 → ガラス管
    tubeLine([P[0],P[1]],10,6.5); ctx.strokeStyle='#f1f7fd'; ctx.lineWidth=6.5; ln(P[0][0]-3,P[0][1]-1,P[0][0]+3,P[0][1]+1);
    tubeLine(P.slice(2),9,5.5);
    parts.forEach(p=>{ if(p.m===0&&p.s>=0){ const q=along(P,p.s), u=clamp(p.s/22,0,1); ctx.globalAlpha=clamp((PLEN-p.s)/46,0,1); dot(lerp(p.sx,q[0],u),lerp(p.sy,q[1],u)+1.6*Math.sin(p.ph+p.s*0.15),2.5,p.e?CE:CWA); ctx.globalAlpha=1; } });
    const h0=along(P,112); ctx.strokeStyle='#92400e'; ctx.lineWidth=13; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(h0[0],h0[1]); ctx.lineTo(P[2][0]+5,P[2][1]+1.2); ctx.stroke(); ctx.lineCap='butt';
    drops.forEach(d=>{ ctx.fillStyle=liqCol(d.w,1); ctx.strokeStyle='rgba(30,64,175,.5)'; ctx.lineWidth=0.8; ctx.beginPath(); ctx.ellipse(GX,d.y,2.6,3.8,0,0,TAU); ctx.fill(); ctx.stroke(); });
    // ゴム栓・温度計
    ctx.fillStyle='#78716c'; ctx.beginPath(); ctx.moveTo(FX-NW-4,NT-11); ctx.lineTo(FX+NW+4,NT-11); ctx.lineTo(FX+NW-1,NT+7); ctx.lineTo(FX-NW+1,NT+7); ctx.closePath(); ctx.fill();
    ctx.fillStyle='#fff'; ctx.strokeStyle='#64748b'; ctx.lineWidth=1.3; rr(FX-3.5,10,7,BRY-10,3.5); ctx.fill(); ctx.stroke();
    ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1; for(let q=0;q<=5;q++){ const yy=lerp(BRY-6,16,q*20/110); ln(FX+3.5,yy,FX+7.5,yy); }
    ctx.strokeStyle='#dc2626'; ctx.lineWidth=2.6; ln(FX,BRY,FX,lerp(BRY-6,16,clamp(S.R/110,0,1))); dot(FX,BRY,5.5,'#dc2626','#7f1d1d');
    // 名前
    tag(S.R.toFixed(1)+'℃',92,34,15,'#b91c1c',null,'right'); tx('温度計',92,52,10.5,'#64748b','right',true);
    tag('枝つきフラスコ',6,136,10.5,'#334155'); tag('沸騰石',6,238,10.5,'#334155'); ctx.strokeStyle='#64748b'; ctx.lineWidth=1; ln(46,236,FX-24,243);
    tag('ゴム管',258,122-L*0.5,10,'#92400e',null,'center'); tag('ガラス管',GX+12,190-L,10.5,'#334155');
    if(boiling){ tx('蒸気 →',136,89,10.5,'#c2410c','left',true); tag('一部は液にもどる',134,152,10,'#1e40af'); }
    // 右上：時間・温度・いまの様子
    ctx.fillStyle='#fff'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(392,8,240,88,8); ctx.fill(); ctx.stroke();
    tx('加熱した時間',402,25,10.5,'#64748b','left',true); tx(fmt(t),402,50,21,'#0f172a','left',true); tx('温度計',528,25,10.5,'#64748b','left',true); tx(S.R.toFixed(1)+'℃',528,50,21,'#b91c1c','left',true);
    let s1, s2='フラスコの液：'+LQ[liq].sh;
    if(done){ s1='3本とも集め終わり'; s2='ガラス管を抜く → 火を消す'; }
    else if(S.boil){ s1='沸騰中：'+(S.k+1)+'本目に集めている（'+S.v.toFixed(1)+' cm³）'; s2=mix()?'出てくる液のエタノール 約'+pc(S.w1)+'%（質量）':'出てくる液：'+(liq==='w'?'水':'エタノール')+'（もとと同じ純物質）'; }
    else if(t>0||on) s1='加熱中：まだ沸騰していない'; else s1='加熱前（はじめの温度 20℃）';
    tx(s1,402,71,11,done?'#b45309':S.boil?BAND[S.k]:'#334155','left',true); tx(s2,402,88,10.5,'#475569','left',false);
    // 案内
    if(view==='safe') markers().forEach((m,i)=>mark(m[0],m[1],i,i===safe));
    else if(!on&&!done&&t===0) tag('▶「加熱を始める」か、図をタップ',496,124,13.5,'#0e7490',null,'center');
    else if(done){ if(fin<3.4||view==='graph') tag(fin<1.3?'① ガラス管を試験管から抜く':fin<3.4?'② それから火を消す（逆流を防ぐ）':'集め終わり。「3本の液を比べる」で確かめよう',492,124,12,'#b45309',null,'center'); }
    else if(!on) tag('一時停止中（図をタップで続き）',496,124,12.5,'#475569',null,'center');
  }
  // ---- 時間と温度のグラフ ----
  function curve(o,X,Y,upto,col,lw,dash){ ctx.strokeStyle=col; ctx.lineWidth=lw; ctx.setLineDash(dash||[]); ctx.lineJoin='round'; ctx.beginPath(); const n=Math.min(o.t.length-1,Math.floor(upto/DT)); for(let i=0;i<=n;i++){ const x=X(o.t[i]/60), y=Y(o.R[i]); if(i) ctx.lineTo(x,y); else ctx.moveTo(x,y); } if(o===TR&&upto<o.tEnd) ctx.lineTo(X(upto/60),Y(S.R)); ctx.stroke(); ctx.setLineDash([]); }
  function graph(){ const x0=8, y0=PY, w=362, h=PH, gx0=x0+40, gx1=x0+w-12, gy0=y0+42, gy1=y0+h-38, X=m=>gx0+(gx1-gx0)*m/22, Y=T=>gy1-(gy1-gy0)*T/110;
    panel(x0,y0,w,h);
    tx('加熱した時間と温度',x0+10,y0+19,12,'#0f172a','left',true); tx('いま '+S.R.toFixed(1)+'℃',x0+w-10,y0+19,12,'#b91c1c','right',true);
    tx('温度（℃）',x0+8,y0+35,9.5,'#64748b','left',false); tx('加熱した時間（分）',(gx0+gx1)/2,y0+h-8,10.5,'#64748b','center',false);
    for(let j=0;j<3;j++){ const st=j===0?TR.tBoil:TR.tubes[j-1].t1, en=TR.tubes[j].t1; if(t>st){ const xa=X(st/60), xb=X(Math.min(t,en)/60); ctx.fillStyle=BAND[j]; ctx.globalAlpha=0.11; ctx.fillRect(xa,gy0,xb-xa,gy1-gy0); ctx.globalAlpha=1; if(xb-xa>13) tx(xb-xa>34?(j+1)+'本目':'①②③'[j],(xa+xb)/2,gy1-6,10,BAND[j],'center',true); } }
    ctx.lineWidth=1; for(let T=0;T<=100;T+=20){ ctx.strokeStyle='#e2e8f0'; ln(gx0,Y(T),gx1,Y(T)); tx(String(T),gx0-5,Y(T)+3.5,10,'#475569','right',false); }
    for(let m=0;m<=22;m++){ ctx.strokeStyle='#94a3b8'; ln(X(m),gy1,X(m),gy1+(m%5===0?5:3)); if(m%5===0) tx(String(m),X(m),gy1+16,10,'#475569','center',false); }
    ctx.strokeStyle='#475569'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(gx0,gy0-4); ctx.lineTo(gx0,gy1); ctx.lineTo(gx1,gy1); ctx.stroke();
    [[100,'水の沸点 100℃','#1d4ed8',-4],[78.3,'エタノールの沸点 78.3℃','#c2410c',12]].forEach(a=>{ ctx.strokeStyle=a[2]; ctx.globalAlpha=0.6; ctx.setLineDash([5,4]); ctx.lineWidth=1.2; ln(gx0,Y(a[0]),gx1,Y(a[0])); ctx.setLineDash([]); ctx.globalAlpha=1; tx(a[1],gx1-2,Y(a[0])+a[3],9.5,a[2],'right',true); });
    if(ref){ [['w','#2563eb','水だけ'],['e','#ea580c','エタノールだけ']].forEach((g,i)=>{ if(g[0]!==liq) curve(traj(g[0]),X,Y,1e9,g[1],1.6,[6,4]);
        const ly=gy1-66+i*15, lw=tw(g[2]+'（純物質）',9.5,true); ctx.strokeStyle=g[1]; ctx.lineWidth=1.6; ctx.setLineDash([6,4]); ln(gx1-40-lw,ly-3.5,gx1-12-lw,ly-3.5); ctx.setLineDash([]); tx(g[2]+'（純物質）',gx1-6,ly,9.5,g[1],'right',true); }); }
    curve(TR,X,Y,t,'#dc2626',2.6); dot(X(t/60),Y(S.R),4.2,'#dc2626','#fff');
    if(S.boil) tag(mix()?'混合物：沸騰中も温度が少しずつ上がる':'純物質：沸騰している間は温度が一定',gx1-8,gy1-24,10.5,'#0f172a','rgba(255,255,255,.9)','right');
  }
  // ---- 粒子のモデル（液面の拡大）----
  function zoom(){ const x0=378, y0=PY, w=254, h=PH, boiling=S.boil&&!(done&&fin>1.3);
    panel(x0,y0,w,h); tx('粒子のモデル（液面の拡大）',x0+10,y0+19,12,'#0f172a','left',true);
    ctx.save(); rr(x0+5,ZT,w-10,ZB-ZT,8); ctx.clip(); ctx.fillStyle='#f1f5f9'; ctx.fillRect(x0,ZT,w,ZS-ZT); ctx.fillStyle=liqCol(S.wl,0.5); ctx.fillRect(x0,ZS,w,ZB-ZS);
    ctx.strokeStyle='rgba(30,64,175,.5)'; ctx.lineWidth=1.3; ln(x0,ZS,x0+w,ZS);
    const pt=(o)=>{ if(o.e) dot(o.x,o.y,7.5,CE,'#9a3412'); else dot(o.x,o.y,5.5,CWA,'#1e3a8a'); }, am=1.2+4.3*clamp((S.TL-TROOM)/80,0,1);
    zl.forEach(o=>{ o.x=o.hx+am*Math.sin(tNow*o.w1+o.p1); o.y=Math.max(ZS+8,o.hy+am*Math.cos(tNow*o.w2+o.p2)); pt(o); }); zg.forEach(pt); ctx.restore();
    ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(x0+5,ZT,w-10,ZB-ZT,8); ctx.stroke();
    tag('気体',x0+w-14,ZT+17,10,'#64748b',null,'right'); tag('液体',x0+w-14,ZB-8,10,'#1e3a8a',null,'right');
    const ne=zl.filter(o=>o.e).length;
    if(boiling) tag(mix()?'飛び出す粒子：エタノール '+pc(S.y0)+'%':'飛び出す粒子：すべて'+(liq==='w'?'水':'エタノール'),x0+12,ZT+18,10.5,liq==='w'?'#1e3a8a':'#c2410c'); else if(!done) tag(t>0||on?'まだ沸騰していない':'加熱前',x0+12,ZT+18,10.5,'#475569');
    tx(mix()?'液の中：エタノール '+pc(S.x)+'%（'+ZN+'個中'+ne+'個）':'液の中：'+(liq==='w'?'水':'エタノール')+'の粒子だけ（純物質）',x0+10,y0+h-42,10.5,'#1e3a8a','left',true);
    dot(x0+16,y0+h-28,5.5,CE,'#9a3412'); tx('エタノールの粒子',x0+25,y0+h-24,10,'#334155','left',false); dot(x0+122,y0+h-28,4.5,CWA,'#1e3a8a'); tx('水の粒子',x0+130,y0+h-24,10,'#334155','left',false); tx('（数の割合）',x0+w-8,y0+h-24,9.5,'#64748b','right',false);
    tx(!S.boil?'あたためると、粒子の動きが激しくなる':mix()?(S.x>0.004?'エタノールの粒子の方が、飛び出しやすい':'エタノールがほぼなくなり、水が出てくる'):'粒子は1種類。沸点で次々に飛び出す',x0+10,y0+h-7,10.5,'#0f172a','left',true);
  }
  // ---- 3本の液を比べる ----
  function drawCmp(){ panel(8,PY,W-16,PH);
    tx('3本の液を比べる',18,PY+19,12.5,'#0f172a','left',true); tx('色は見分けるためのもの。実際の液はどれも無色透明',W-18,PY+19,10,'#64748b','right',false);
    for(let j=0;j<3;j++){ const x0=14+j*205, y0=PY+28, w=202, h=222, col=BAND[j], full=done||j<S.k, part=!full&&j===S.k&&S.boil&&S.vol[j]>0.05, wj=S.wt[j], tb=TR.tubes[j];
      ctx.fillStyle=full?'#fffbeb':'#f8fafc'; rr(x0,y0,w,h,8); ctx.fill(); ctx.strokeStyle=col; ctx.globalAlpha=0.6; ctx.lineWidth=1.5; ctx.stroke(); ctx.globalAlpha=1;
      tx((j+1)+'本目',x0+10,y0+21,13.5,col,'left',true);
      if(!full&&!part){ tx('まだ集めていません',x0+w/2,y0+112,12,'#64748b','center',true); continue; }
      const ra=Math.round(tb.Ta), rb=Math.round(tb.Tb);
      tx(full?(ra===rb?'約'+ra+'℃で集めた':'約'+ra+'〜'+rb+'℃で集めた'):'集めているところ',x0+w-10,y0+21,10.5,'#475569','right',false);
      mtube(x0+30,y0+34,y0+122,13,y0+122-(4+S.vol[j]/VT*44),liqCol(wj,1));
      tx('エタノールの割合',x0+58,y0+48,10,'#64748b','left',false); tx('約'+pc(wj)+'%',x0+58,y0+73,21,'#0f172a','left',true); tx('（質量パーセント濃度）',x0+58,y0+88,9.5,'#64748b','left',false);
      tx('密度 約'+rho(wj).toFixed(2)+' g/cm³',x0+58,y0+105,10.5,'#334155','left',false);
      tx('におい：'+(wj>=0.6?'強い':wj>=0.3?'ある':wj>=0.03?'少しある':wj>=0.005?'ほとんどない':'ない'),x0+58,y0+122,11,'#334155','left',true);
      if(!full){ tx('3 cm³ たまるまで待ちます',x0+w/2,y0+178,11,'#64748b','center',true); continue; }
      const c=wj>=0.6?2:wj>=0.3?1:0, q=((tNow+j*0.5)%5)/5, cx=x0+84, cy=y0+190;
      tx('蒸発皿にとって、火を近づける',x0+w/2,y0+140,9.5,'#64748b','center',false);
      ctx.fillStyle='#fff'; ctx.strokeStyle='#64748b'; ctx.lineWidth=1.6; ctx.beginPath(); ctx.moveTo(cx-34,cy-8); ctx.quadraticCurveTo(cx,cy+22,cx+34,cy-8); ctx.closePath(); ctx.fill(); ctx.stroke();
      ctx.fillStyle=liqCol(wj,1); ctx.beginPath(); ctx.ellipse(cx,cy-5.5,21,3,0,0,TAU); ctx.fill();
      let s=0; if(c===2&&q>=0.25) s=(q<0.92?1:(1-q)/0.08)*(1+0.12*Math.sin(tNow*26)); if(c===1&&q>=0.25&&q<0.55) s=0.55*(1-(q-0.25)/0.3)*(1+0.15*Math.sin(tNow*30));
      oflame(cx,cy-6,s*1.5);
      if(c===1&&q>=0.55&&q<0.8){ ctx.strokeStyle='rgba(100,116,139,'+(0.7*(1-(q-0.55)/0.25)).toFixed(2)+')'; ctx.lineWidth=1.5; ctx.beginPath(); for(let k=0;k<10;k++) ctx.lineTo(cx+Math.sin(tNow*4+k*0.9)*3,cy-10-k*2.6); ctx.stroke(); }
      const pm=q<0.25?ease(q/0.25):q<0.4?1:Math.max(0,1-(q-0.4)/0.15), mx=lerp(cx+66,cx+18,pm), my=lerp(cy-22,cy-13,pm);
      ctx.strokeStyle='#a16207'; ctx.lineWidth=3; ln(mx,my,mx+32,my-13); dot(mx,my,3.3,'#7f1d1d'); oflame(mx-1,my-2,0.6+0.07*Math.sin(tNow*28));
      tx(['火がつかない','火はつくが、すぐ消える','火がついて、よく燃える'][c],x0+w/2,y0+h-9,12,c===2?'#c2410c':c===1?'#a16207':'#475569','center',true); }
    let m1='加熱を続けると、出てきた液が 3 cm³ ずつ、3本の試験管に順に集まります。', m2='集め終わると、におい・火をつけたときのようす・エタノールの割合を比べられます。';
    if(done&&mix()){ m1='先に出てくる液ほど、エタノールの割合が大きい（沸点の低いエタノールを多くふくむ蒸気が先に出てくるため）。'; m2='ただし1回の蒸留では完全には分けられず、どの液にも水とエタノールの両方がふくまれます。'; }
    else if(done){ m1='純物質を蒸留しても、出てくる液はもとと同じ物質です。3本とも性質は変わりません。'; m2='混合物（水とエタノール）にかえて、3本の液のちがいを比べてみましょう。'; }
    tx(m1,18,PY+269,11,'#0f172a','left',true); tx(m2,18,PY+285,11,'#475569','left',false);
  }
  // ---- 安全の確かめ ----
  const SF=[
    {t:'沸騰石を入れる',l:['加熱する前に、沸騰石を2〜3個入れます。','入れないと、液が急に沸騰してふき出すことがあります（突沸）。','入れ忘れたときは、火を消して液を冷ましてから入れます。']},
    {t:'温度計の球部は枝の高さ',l:['温度計の球部（液だめ）は、枝のつけ根の高さにします。','枝へ出ていく蒸気の温度をはかるためです。','液の中に入れると、出てくる蒸気の温度がわかりません。']},
    {t:'ガラス管の先を液につけない',l:['ガラス管の先が、たまった液につからないようにします。','つかっていると、液がフラスコへ逆流することがあります。','液がふえてきたら、試験管を下げて先を液から離します。']},
    {t:'火を消す前にガラス管を抜く',l:['火を消す前に、ガラス管を試験管から抜きます。','先に火を消すと、フラスコの中の気体が冷えて体積が小さくなり、','試験管の液が吸いこまれて逆流し、フラスコが割れることがあります。']},
    {t:'エタノールを火に近づけない',l:['エタノールは引火しやすい液体です。','集めた液やエタノールの容器を、火のそばに置きません。','火をつけて調べるときは、少量を蒸発皿にとって行います。','実験中は換気をし、保護眼鏡をかけます。']} ];
  const SCENE=[
    ()=>{ const q=(tNow%4)/4; [[352,232,'○ 沸騰石を入れた','#15803d'],[556,432,'× 入れなかった','#b91c1c']].forEach((a,i)=>{ const x=a[0], y=468, r=30;
        tag(a[2],a[1],392,11,a[3]); burnerAt(x,524,0.6); gflame(x,524-19,0.55);
        const bst=i===1&&q>0.62&&q<0.92, u=(q-0.62)/0.3;
        mflask(x,y,r,y+2,liqCol(0.1,0.9));
        if(i===0){ [-9,0,9].forEach(d=>dot(x+d,y+r-5,2.6,'#57534e')); for(let b=0;b<7;b++){ const yy=y+r-8-((tNow*36+b*11)%(r-8)); dot(x-12+b*4+2*Math.sin(tNow*5+b),yy,1.8,'#fff','#64748b'); } }
        else if(bst){ dot(x,y+12-u*8,5+u*17,'#fff','#64748b'); ctx.fillStyle=liqCol(0.1,0.9); ctx.fillRect(x-r*0.3+1.5,y-r*2+2,r*0.6-3,r*1.05);
          for(let d=0;d<8;d++){ const a2=(d-3.5)*0.24, v=30+(d%3)*9; ctx.fillStyle=liqCol(0.1,1); ctx.strokeStyle='rgba(30,64,175,.6)'; ctx.lineWidth=0.8; ctx.beginPath(); ctx.ellipse(x+Math.sin(a2)*v*u*1.5,y-r*2-v*u+u*u*24,2.6,3.8,0,0,TAU); ctx.fill(); ctx.stroke(); }
          tx('突沸！',492,446,16,'#dc2626','center',true); } }); },
    ()=>{ ctx.fillStyle='#f1f7fd'; ctx.fillRect(322,372,60,152); ctx.strokeStyle='#475569'; ctx.lineWidth=2.5; ln(322,372,322,524); ln(382,372,382,428); ln(382,454,382,524);
      ctx.lineJoin='round'; ctx.strokeStyle='#64748b'; ctx.lineWidth=26; ln(380,441,600,515); ctx.strokeStyle='#f1f7fd'; ctx.lineWidth=21; ln(376,440,604,516);
      for(let i=0;i<12;i++){ const s=(tNow*55+i*24)%288; let x, y; if(s<82){ x=334+(i%3)*17+(i%3===1?12:0); y=522-s; } else { const u=(s-82)/206; x=lerp(384,600,u); y=lerp(442,515,u)+((i%3)-1)*5; } dot(x,y,3.4,i%3?CE:CWA); }
      ctx.fillStyle='#fff'; ctx.strokeStyle='#64748b'; ctx.lineWidth=1.5; rr(346,366,12,80,6); ctx.fill(); ctx.stroke(); ctx.strokeStyle='#dc2626'; ctx.lineWidth=4; ln(352,380,352,440); dot(352,441,9.5,'#dc2626','#7f1d1d');
      ctx.strokeStyle='#15803d'; ctx.setLineDash([5,4]); ctx.lineWidth=1.5; ln(232,441,322,441); ctx.setLineDash([]); tag('球部は枝の高さ',232,430,11,'#15803d'); tag('枝',470,452,11,'#334155');
      tag('枝へ出ていく蒸気の温度をはかる',614,400,11,'#c2410c',null,'right'); tag('フラスコの首',232,512,10.5,'#334155'); },
    ()=>{ [[262,'○ 先は液の上','#15803d',452],[440,'× 液につかっている','#b91c1c',492]].forEach((a,i)=>{ const x=a[0];
        mtube(x,404,514,20,470,liqCol(0.7,1)); ctx.strokeStyle='#64748b'; ctx.lineWidth=9; ln(x,372,x,a[3]); ctx.strokeStyle='#f1f7fd'; ctx.lineWidth=5.5; ln(x,371,x,a[3]);
        if(i===0){ const yy=a[3]+3+((tNow*1.4)%1)*14; ctx.fillStyle=liqCol(0.7,1); ctx.beginPath(); ctx.ellipse(x,yy,2.6,3.8,0,0,TAU); ctx.fill(); }
        else { ctx.strokeStyle=liqCol(0.7,1); ctx.lineWidth=5.5; ln(x,470,x,470-10-6*Math.sin(tNow*2)); arrow(x+34,492,x+34,452,'#dc2626',2.5,5); tx('逆流する',x+44,476,11,'#dc2626','left',true); tx('ことがある',x+44,490,11,'#dc2626','left',true); }
        tag(a[1],x+30,418,11.5,a[2]); }); },
    ()=>{ const q=(tNow%7)/7, f=clamp((q-0.3)/0.55,0,1), R=[[520,492],[520,398],[292,398],[292,440]];
      mtube(520,428,516,18,472+f*18,liqCol(0.7,1));
      burnerAt(292,524,0.55); if(q<0.22) gflame(292,524-17,0.5);
      mflask(292,478,28,480-f*5,liqCol(0.05,0.9));
      ctx.lineJoin='round'; ctx.beginPath(); R.forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1])); ctx.strokeStyle='#64748b'; ctx.lineWidth=9; ctx.stroke(); ctx.strokeStyle='#f1f7fd'; ctx.lineWidth=5.5; ctx.stroke();
      if(f>0){ let rem=f*362; ctx.strokeStyle=liqCol(0.7,1); ctx.lineWidth=5.5; ctx.beginPath(); ctx.moveTo(R[0][0],R[0][1]); for(let i=0;i<3&&rem>0;i++){ const dx=R[i+1][0]-R[i][0], dy=R[i+1][1]-R[i][1], l=Math.hypot(dx,dy), u=Math.min(1,rem/l); ctx.lineTo(R[i][0]+dx*u,R[i][1]+dy*u); rem-=l; } ctx.stroke(); }
      ctx.fillStyle='#78716c'; ctx.fillRect(281,418,22,10);
      tag(q<0.22?'加熱中':q<0.3?'ガラス管を抜かずに、火を消すと…':q<0.85?'フラスコの中が冷えて、液が吸いこまれる':'逆流！ フラスコが割れることがある',232,392,11.5,q<0.22?'#334155':'#b91c1c');
      if(q>=0.85){ ctx.strokeStyle='#dc2626'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(270,470); ctx.lineTo(280,480); ctx.lineTo(274,488); ctx.lineTo(286,498); ctx.stroke(); tx('逆流！',398,470,17,'#dc2626','center',true); } },
    ()=>{ const q=(tNow%4)/4; burnerAt(290,522,0.8); gflame(290,522-25,0.8);
      mtube(378,436,512,13,474,liqCol(0.8,1)); mtube(560,436,512,13,474,liqCol(0.8,1));
      for(let i=0;i<4;i++){ const u=((tNow*0.45+i/4)%1), x=lerp(378,296,u), y=lerp(430,474,u); ctx.strokeStyle='rgba(234,88,12,'+(0.75*(1-u)).toFixed(2)+')'; ctx.lineWidth=1.6; ctx.beginPath(); for(let k=0;k<6;k++) ctx.lineTo(x+k*3,y+2.5*Math.sin(k*1.3+tNow*5+i)); ctx.stroke(); }
      if(q>0.55){ oflame(378,436,1.1*(1+0.1*Math.sin(tNow*27))); tx('引火！',424,452,15,'#dc2626','left',true); }
      tag('× 火の近くに置く',334,392,11.5,'#b91c1c',null,'center'); tag('○ 火から離す',560,392,11.5,'#15803d',null,'center'); arrow(436,500,528,500,'#15803d',2.5,5); tx('エタノールの蒸気',232,444,10,'#c2410c','left',true); } ];
  function drawSafe(){ panel(8,PY,W-16,PH);
    tx('安全の確かめ',18,PY+20,12.5,'#b91c1c','left',true); tx('番号をタップ（上の図の番号でもえらべます）',112,PY+20,10,'#64748b','left',false);
    SF.forEach((s,i)=>{ const y=PY+32+i*50, sel=i===safe; ctx.fillStyle=sel?'#fee2e2':'#fff'; rr(14,y,200,44,8); ctx.fill(); ctx.strokeStyle=sel?'#dc2626':'#cbd5e1'; ctx.lineWidth=sel?2:1.2; ctx.stroke(); mark(34,y+22,i,sel); tx(s.t,51,y+26.5,11.5,'#0f172a','left',true); });
    ctx.save(); rr(222,PY+32,402,152,8); ctx.clip(); ctx.fillStyle='#f8fafc'; ctx.fillRect(222,PY+32,402,152); SCENE[safe](); ctx.restore(); ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(222,PY+32,402,152,8); ctx.stroke();
    SF[safe].l.forEach((l,i)=>tx(l,226,PY+206+i*19,11.5,i===0?'#0f172a':'#334155','left',i===0));
  }
  function draw(){ ctx.clearRect(0,0,W,H); ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H); drawApp(); if(view==='cmp') drawCmp(); else if(view==='safe') drawSafe(); else { graph(); zoom(); } }
  function syncUI(){ $('go').textContent=on?'⏸ 一時停止':(done?'⏮ もう一度':(t>0?'▶ 続ける':'▶ 加熱を始める'));
    $('cmp').textContent=view==='cmp'?'📈 グラフと粒子にもどる':'🧪 3本の液を比べる'; $('safe').textContent=view==='safe'?'📈 グラフと粒子にもどる':'⚠️ 安全を確かめる'; $('ref').textContent=ref?'📉 純物質の線を消す':'📉 純物質の線を重ねる';
    setStat('sT',fmt(t)); setStat('sR',S.R.toFixed(1)+' ℃'); setStat('sC',(S.vol[0]+S.vol[1]+S.vol[2]).toFixed(1)+' cm³'); setStat('sW',S.boil?'約'+pc(S.w1)+'%':'まだ出ていない');
    const tb=TR.tubes, hd='【蒸留】'+LQ[liq].nm;
    setShare(done&&mix()?hd+'の混合物を加熱。エタノールの割合は1本目 約'+pc(tb[0].w)+'%、2本目 約'+pc(tb[1].w)+'%、3本目 約'+pc(tb[2].w)+'%。混合物は沸騰中も温度が上がり続ける｜シミュラボ'
      :done?hd+'を加熱すると、沸騰している間の温度は約'+tb[1].Tb.toFixed(1)+'℃で一定（純物質の沸点）｜シミュラボ'
      :mix()?hd+'の混合物を加熱すると、沸点の低いエタノールを多くふくむ液が先に出てくる。'+fmt(t)+'で'+S.R.toFixed(1)+'℃｜シミュラボ'
      :hd+'を加熱。純物質は、沸騰している間の温度が一定になる。'+fmt(t)+'で'+S.R.toFixed(1)+'℃｜シミュラボ'); }
  function toggle(){ if(done){ reset(); on=true; } else on=!on; syncUI(); }
  function loop(ts){ const dt=Math.min(0.05,(ts-(lastT||ts))/1000); lastT=ts; step(dt); draw(); if(ts-lastStat>250){ lastStat=ts; syncUI(); } requestAnimationFrame(loop); }
  $('go').addEventListener('click',toggle);
  $('reset').addEventListener('click',()=>{ reset(); });
  $('cmp').addEventListener('click',()=>{ view=view==='cmp'?'graph':'cmp'; syncUI(); });
  $('safe').addEventListener('click',()=>{ view=view==='safe'?'graph':'safe'; syncUI(); });
  $('ref').addEventListener('click',()=>{ ref=!ref; if(ref&&view!=='graph') view='graph'; syncUI(); });
  $('liq').addEventListener('change',e=>{ liq=e.target.value; reset(); });
  $('spd').addEventListener('change',e=>{ speed=+e.target.value; });
  cv.addEventListener('pointerdown',e=>{ const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr;
    if(view==='safe'){ const ms=markers(); for(let i=0;i<5;i++){ if(Math.hypot(x-ms[i][0],y-ms[i][1])<24){ safe=i; return; } }
      if(x>=10&&x<=218){ const r=y-(PY+30), i=Math.floor(r/50); if(i>=0&&i<5) safe=i; } return; }
    toggle(); });
  speed=+$('spd').value; reset(); draw(); requestAnimationFrame(loop);
  window.__t={ step:function(sec){ let r=sec; while(r>1e-9){ const d=Math.min(0.04,r); step(d); r-=d; } draw(); syncUI(); },
    warm:function(sec){ const sp=speed, o=on, hd=hold; hold=false; speed=0; if(!done) on=true; let r=sec; while(r>1e-9){ const d=Math.min(0.04,r); step(d); r-=d; } speed=sp; on=o; hold=hd; draw(); syncUI(); },
    set:function(o){ o=o||{};
      if('liq' in o&&LQ[o.liq]){ liq=o.liq; $('liq').value=liq; reset(); }
      if('speed' in o&&+o.speed>0){ speed=+o.speed; if([8,20,60].indexOf(speed)>=0) $('spd').value=String(speed); }
      if('min' in o) o.t=+o.min*60; if('p' in o) o.t=clamp(+o.p,0,1)*TR.tEnd;
      if('t' in o&&isFinite(+o.t)){ t=clamp(+o.t,0,TR.tEnd); done=t>=TR.tEnd; if(done){ on=false; fin=9; } else fin=0; S=at(t); bx=GX-((done?2:S.k)-1)*SP; lift=done?1:0; parts=[]; bubs=[]; drops=[]; zg=[]; }
      if('on' in o){ if(o.on&&done) reset(); on=!!o.on; }
      if('view' in o&&['graph','cmp','safe'].indexOf(o.view)>=0) view=o.view;
      if('safe' in o) safe=clamp(Math.round(+o.safe)||0,0,4);
      if('ref' in o) ref=!!o.ref;
      if('clock' in o&&isFinite(+o.clock)) tNow=+o.clock;
      if('hold' in o) hold=!!o.hold;
      S=at(t); syncZoom(false); syncUI(); draw(); },
    vle:vle, stage:stage, traj:function(k){ const o=traj(k||liq); return {x0:o.x0,Tb0:o.Tb0,T1s:o.T1s,tBoil:o.tBoil,tEnd:o.tEnd,tubes:o.tubes}; },
    get s(){ return {liq:liq,t:t,tEnd:TR.tEnd,tBoil:TR.tBoil,on:on,done:done,view:view,safe:safe,ref:ref,speed:speed,R:S.R,TL:S.TL,boil:S.boil,x:S.x,wl:S.wl,y0:S.y0,y1:S.y1,w1:S.w1,tube:S.k,vol:S.vol,wt:S.wt,flaskVol:S.vf,
      hold:hold,clock:tNow,lift:lift,bx:bx,parts:parts.length,bubbles:bubs.length,drops:drops.length,gas:zg.length,zoomEthanol:zl.filter(o=>o.e).length,tubes:TR.tubes}; } };
'''

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>液体を加熱して沸騰させ、出てくる蒸気を冷やして再び液体として取り出す方法を<b>蒸留</b>といいます。水とエタノールの混合物を加熱すると、<b>沸点の低いエタノールを多くふくむ蒸気が先に出てくる</b>ので、1本目の試験管にはエタノールを多くふくむ液が集まり、2本目、3本目と進むほど水が多くなります。温度のグラフを見ると、混合物は沸騰が始まっても温度が一定にならず、少しずつ上がり続けます。水だけ、エタノールだけの<b>純物質</b>では、沸騰している間の温度は一定（沸点）です。</p>
<p>単元：中学校 第1分野（2）身の回りの物質 ア（ウ）状態変化「物質の融点と沸点」（中学1年）。学習指導要領の「混合物を加熱する実験を行い，沸点の違いによって物質の分離ができることを見いだして理解すること」に対応しています。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：まず「水だけ」「エタノールだけ」を加熱し、沸騰している間はグラフが平らになること（水は100℃、エタノールは約78℃）を確かめます。そのあとで「水とエタノールを混ぜたら、グラフはどうなるか」を予想させます。</li>
<li><b>展開</b>：実験の前に「安全を確かめる」で、沸騰石・温度計の位置・ガラス管の先・火を消す順番を確認します。実験の後は、混合物を加熱して、班で記録したグラフと形を比べます。「純物質の線を重ねる」で、水だけ・エタノールだけの線との違いを見せます。</li>
<li><b>まとめ</b>：「3本の液を比べる」で、におい・火をつけたときのようす・エタノールの割合を整理し、粒子のモデルで「なぜ先にエタノールが多く出てくるのか」を説明させます。混合の割合を変えると、結果がどう変わるかも確かめられます。</li>
</ul>
<p>生徒への問いの例</p>
<ol>
<li>水とエタノールの混合物を加熱したときの温度のグラフは、水だけを加熱したときとどこが違いますか。</li>
<li>1本目の試験管の液に火がつき、3本目の液に火がつかないのはなぜですか。「沸点」という言葉を使って説明しましょう。</li>
<li>1本目の液は、純粋なエタノールといえますか。そう考えた理由も答えましょう。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>純物質と混合物、沸点</h3>
<p>1種類の物質でできているものを<b>純物質</b>（純粋な物質）、いくつかの物質が混ざり合ったものを<b>混合物</b>といいます。液体が沸騰して気体に変化するときの温度が<b>沸点</b>で、純物質の沸点は物質の種類によって決まっています。1気圧での沸点は、水が100℃、エタノールが78.3℃（教科書では78℃）です。純物質を加熱すると、沸騰している間は加えた熱が状態変化に使われるので、温度は一定のままです。</p>
''' + T([[F("水"), F("100℃"), F("0℃"), F("1.00 g/cm³（4℃）"), F("ない"), F("燃えない")],
         [F("エタノール"), F("78.3℃") + "<br>" + F("（教科書では78℃）"), F("−115℃"), F("0.79 g/cm³（20℃）"), F("特有のにおい"), F("火がつき、燃える")]],
        [F("物質"), F("沸点（1気圧）"), F("融点"), F("密度"), F("におい"), F("火を近づけると")]) + '''
<h3>蒸留の装置と手順</h3>
<ol>
<li>枝つきフラスコに水とエタノールの混合物を入れ、<b>沸騰石</b>を2〜3個入れます。</li>
<li>温度計は、球部（液だめ）が<b>フラスコの枝の高さ</b>にくるようにとりつけます。枝へ出ていく蒸気の温度をはかるためです。</li>
<li>枝にゴム管でガラス管をつなぎ、ガラス管の先を、氷水で冷やした試験管に入れます。</li>
<li>弱い火で加熱し、一定の時間ごとに温度を記録します。出てきた液を、順に3本の試験管に集めます。</li>
<li>集め終わったら、<b>ガラス管を試験管から抜いてから</b>火を消します。</li>
<li>3本の液のにおいを比べ、少量を蒸発皿にとって火を近づけ、燃えるかどうかを調べます。</li>
</ol>
<h3>温度のグラフの読み方</h3>
<p>加熱を始めると温度は急に上がり、液が沸騰して蒸気が枝へ出始めると、グラフの傾きがゆるやかになります。水20 cm³とエタノール5 cm³の混合物では、傾きが変わるのは80℃を少しこえたあたり（このシミュレーターでは約83℃）で、エタノールの沸点（78.3℃）より少し高い温度です。その後もグラフは平らにならず、エタノールが減っていくにつれて温度は上がり続け、水の沸点（100℃）に近づいていきます。<b>混合物の沸点は、決まった温度にならない</b>ことがグラフから読み取れます。</p>
<h3>3本の試験管の液</h3>
<p>このシミュレーターで計算した結果は、次のとおりです（出てきた液を 3 cm³ ずつ集めた場合）。エタノールの割合は質量パーセント濃度です。</p>
''' + RESULT_TABLE + '''
<p>水20 cm³とエタノール5 cm³の混合物では、1本目は約@W1@%、2本目は約@W2@%、3本目は約@W3@%です。1本目の液はエタノールのにおいが強く、火をつけるとよく燃えます。3本目の液はほとんどが水で、火がつきません。ただし、1本目の液にも水がふくまれていて、<b>1回の蒸留では完全には分けられません</b>。エタノールが多い混合物（水10 cm³とエタノール10 cm³）では、3本ともエタノールが多く、温度もあまり上がりません。</p>
<h3>粒子のモデルで考える</h3>
<p>液体の中では、水の粒子とエタノールの粒子が混ざって動き回っています。加熱すると粒子の運動が激しくなり、液面から飛び出して気体になる粒子がふえます。エタノールは水より沸点が低く、粒子が飛び出しやすいので、液の中にはエタノールの粒子が少なくても、飛び出す粒子の中ではエタノールの割合が大きくなります。水20 cm³とエタノール5 cm³の混合物では、液の中のエタノールの粒子は100個中およそ7個ですが、沸騰し始めたときに飛び出す粒子では100個中およそ39個がエタノールです。水の粒子も同時に飛び出しているので、出てくる液には水もふくまれます。</p>
<h3>安全に実験するために</h3>
<ul>
<li><b>沸騰石を入れる</b>：入れないと、液が急に沸騰してふき出すことがあります（突沸）。加熱の途中で入れてはいけません。</li>
<li><b>ガラス管の先を、たまった液につけない</b>：つかっていると、液がフラスコへ逆流することがあります。</li>
<li><b>火を消す前に、ガラス管を試験管から抜く</b>：先に火を消すと、フラスコの中の気体が冷えて体積が小さくなり、試験管の液が吸いこまれて逆流し、熱いフラスコが割れることがあります。</li>
<li><b>エタノールを火に近づけない</b>：エタノールは引火しやすい液体です。集めた液やエタノールの容器を、ガスバーナーのそばに置きません。換気をし、保護眼鏡をかけます。</li>
</ul>
<h3>身のまわりの蒸留</h3>
<p>蒸留は、沸点の違いを利用して混合物から物質を分ける方法です。石油（原油）は、沸点の違いを利用して、ガソリン・灯油・軽油などに分けられています。学校の実験では、水とエタノールの混合物のほかに、みりんや赤ワインからエタノールを取り出す実験も行われます。</p>
''' + P("純物質は沸騰している間の<b>温度が一定</b>（沸点）。混合物は沸騰している間も<b>温度が上がり続ける</b>。蒸留では、<b>沸点の低い物質を多くふくむ液が先に</b>出てきます。") + N(
    "<b>このシミュレーターの計算は近似です</b>。①水とエタノールの混合物が沸騰する温度と、そのとき出てくる蒸気にふくまれるエタノールの割合（気液平衡）は、1気圧（1013 hPa）として、蒸気圧の式（アントワン式）と、混ざり方のずれを表す式（ファンラール式）で計算しています。純物質の沸点は水100.0℃、エタノール78.3℃になります。公表されている実測値の表（参考を参照）と比べると、同じ濃さの液が沸騰する温度が0.2〜1.6℃高く出る範囲があります。②学校の実験では、フラスコの首で蒸気の一部が冷えて液にもどるため、枝から出てくる蒸気は、液面から出た蒸気よりエタノールが多く、温度も低くなります。このシミュレーターでは「蒸気の半分が首で液にもどる」と仮定して、教科書のグラフの形（約80℃で傾きがゆるやかになり、100℃に近づく）に合うようにしました。この割合は実験の条件で変わるので、温度やエタノールの割合の数値は目安です。③液に伝わる熱は毎秒40 J（弱火）で一定とし、フラスコやまわりの空気があたたまる分は入れていません。沸騰が始まるまでの温度計の読みは、液の温度に合わせた近似です。実際の実験では、加熱のしかたによって時間の進み方が変わります。") + N(
    "<b>そのほか単純化していること</b>：出てきた液は 3 cm³ ずつ集める設定にしています。試験管は3本とも同じ氷水のビーカーに立て、ガラス管を持ち上げてビーカーをずらす形で切りかえています。フラスコを支えるスタンドは省いています。液と粒子の色（エタノールはオレンジ、水は青）は見分けるためのもので、実際の液はどれも無色透明です。粒子の大きさは実際よりはるかに大きく、数ははるかに少なくかいています。「火がつくか」は、エタノールが質量で60%以上なら「よく燃える」、30%以上60%未満なら「火はつくが、すぐ消える」、30%未満なら「火がつかない」としています。60%は消防法でアルコール類（危険物）にあたる濃さの境目で、30%は目安です。実際の燃え方は、液の温度や量によって変わります。においの強さも目安です。") + '''

<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」第1分野（2）身の回りの物質 ア（ウ）状態変化 ㋑物質の融点と沸点（''' + A(MEXT_CHU, "中学校学習指導要領解説") + '''）</li>
<li>中学校理科の教科書（第1学年「身のまわりの物質」：物質の融点と沸点、混合物の蒸留）</li>
<li>国立天文台 編「理科年表」（水・エタノールの沸点、融点、密度）</li>
<li>CRC Handbook of Chemistry and Physics（エタノール水溶液の密度（20℃）の表、エタノール水溶液の沸点と蒸気の組成の表）</li>
<li>Perry's Chemical Engineers' Handbook（エタノール−水の気液平衡、ファンラール式の定数）</li>
<li>消防法 別表第一、危険物の規制に関する規則（アルコール類は、含有量が60%未満の水溶液を除く）</li>
</ul>
'''
for _i in range(3): ARTICLE = ARTICLE.replace("@W%d@" % (_i + 1), str(round(_M[_i]["w"] * 100)))

sim(slug="jouryuu", cat="rika", emoji="⚗️", score=79,
    title="蒸留シミュレーター（水とエタノールの混合物を分ける・温度のグラフと粒子のモデル）",
    title_tag="蒸留のシミュレーター｜水とエタノールの混合物の加熱、温度変化のグラフ・沸点・3本の試験管の比較（中1理科）",
    meta_desc="水とエタノールの混合物を加熱して分ける蒸留の実験を再現する無料シミュレーター。枝つきフラスコから蒸気が出て試験管に液がたまるようすと、時間と温度のグラフを同時に表示。1本目〜3本目のにおい・燃え方・エタノールの割合の比較、純物質との違い、粒子のモデル、安全の注意つき。",
    og_title="蒸留シミュレーター（水とエタノールの混合物を分ける）",
    og_desc="水とエタノールの混合物を加熱すると、沸点の低いエタノールを多くふくむ液が先に出てくる。温度のグラフ、3本の試験管の比較、粒子のモデル、安全の注意を一つの画面で。",
    card_desc="水とエタノールの混合物を加熱。温度のグラフが伸び、3本の試験管に液がたまる。先に出る液ほどエタノールが多い。",
    lead="枝つきフラスコに水とエタノールの混合物を入れて加熱し、出てきた蒸気を氷水で冷やして3本の試験管に集めます。加熱を始めると、液が沸騰して蒸気がガラス管を通り、試験管に液がたまっていきます。同時に、時間と温度のグラフが伸びていきます。水だけ・エタノールだけの純物質や、混合の割合を変えた場合と比べたり、3本の液のにおい・燃え方・エタノールの割合を比べたりできます。",
    model="中1 状態変化（蒸留・物質の融点と沸点）",
    level="中学1年",
    unit="中学校 第1分野（2）身の回りの物質 ア（ウ）状態変化 ㋑物質の融点と沸点",
    canvas=canvas(640, 640, light=True),
    controls=select("liq", "フラスコに入れる液", [(k, nm + ("（純物質）" if vw == 0 or ve == 0 else "（混合物）")) for k, nm, vw, ve in LIQ])
           + select("spd", "進む速さ", [("20", "ふつう"), ("8", "ゆっくり"), ("60", "速い")]),
    buttons=btn("go", "▶ 加熱を始める", True) + btn("cmp", "🧪 3本の液を比べる") + btn("safe", "⚠️ 安全を確かめる") + btn("ref", "📉 純物質の線を重ねる") + btn("reset", "⏮ はじめから"),
    stats=stats([("sT", "加熱した時間", False), ("sR", "温度計の温度", True), ("sC", "集めた液（合計）", False), ("sW", "出る液のエタノール", False)]),
    legend="上＝実験装置（枝つきフラスコ・温度計・沸騰石・ガスバーナー・ガラス管・氷水で冷やした試験管3本）。下＝時間と温度のグラフと、液面の粒子のモデル。オレンジ＝エタノールの粒子、青＝水の粒子。液の色は見分けるためのもので、実際はどれも無色透明です。図をタップしても、加熱を始めたり止めたりできます。温度やエタノールの割合は、計算による目安です。",
    article=ARTICLE,
    faqs=[("蒸留とは何ですか？", "液体を加熱して沸騰させ、出てくる蒸気（気体）を冷やして、再び液体として取り出す方法です。沸点の違いを利用して、混合物から物質を分けることができます。石油（原油）をガソリンや灯油などに分けるときにも使われています。"),
          ("水とエタノールの混合物を加熱すると、なぜ先にエタノールが多く出てくるのですか？", "エタノールの沸点（78℃）は水の沸点（100℃）より低く、エタノールの粒子の方が液面から飛び出しやすいからです。はじめに出てくる蒸気にはエタノールが多くふくまれ、それを冷やした1本目の液はエタノールの割合が大きくなります。"),
          ("混合物を加熱したとき、温度のグラフが平らにならないのはなぜですか？", "純物質は沸騰している間の温度が一定（沸点）ですが、混合物の沸点は決まった温度になりません。水とエタノールの混合物では、エタノールが先に多く出ていき、残った液の水の割合がしだいに大きくなるので、沸騰する温度が少しずつ上がり、水の沸点の100℃に近づいていきます。"),
          ("1本目の試験管の液は、純粋なエタノールですか？", "いいえ。エタノールを多くふくみますが、水もふくまれています。エタノールの蒸気といっしょに水の蒸気も出てくるためで、1回の蒸留では完全には分けられません。このシミュレーターでは、水20 cm³とエタノール5 cm³の混合物の1本目は、エタノールが質量で約%d%%です（計算による目安）。" % round(_M[0]["w"] * 100)),
          ("蒸留の実験で、沸騰石を入れるのはなぜですか？", "液が急に沸騰してふき出す「突沸」を防ぐためです。沸騰石を入れると、小さな泡が続けて出て、おだやかに沸騰します。沸騰石は加熱する前に入れます。"),
          ("火を消す前に、ガラス管を試験管から抜くのはなぜですか？", "ガラス管の先が試験管の液につかったまま火を消すと、フラスコの中の気体が冷えて体積が小さくなり、試験管の液が吸いこまれてフラスコへ逆流することがあるからです。熱いフラスコに冷たい液が入ると、フラスコが割れるおそれがあります。")],
    rel=[("joutai-henka", "🧊", "状態変化と粒子のシミュレーター（固体・液体・気体）"), ("youkaido", "🧂", "物の溶け方と溶解度シミュレーター（溶け残り・再結晶・濃度）"),
         ("atatamarikata", "🔥", "もののあたたまり方シミュレーター"), ("nenshou", "🕯️", "ものの燃え方と空気シミュレーター（集気びん・酸素と二酸化炭素）"), ("denki-bunkai", "🫧", "水溶液の電気分解シミュレーター")],
    js=JS)

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for k, nm, _, _ in LIQ:
        r = RES[k]
        print(nm, "x0=%.4f Tb0=%.2f T1s=%.2f tBoil=%.1f tEnd=%.1f" % (r["x0"], r["Tb0"], r["T1s"], r["tBoil"], r["tEnd"]))
        for i, tb in enumerate(r["tubes"]): print("  %d本目 w=%.2f%% rho=%.4f t=%.1f〜%.1f T=%.2f〜%.2f" % (i + 1, tb["w"] * 100, tb["rho"], tb["t0"], tb["t1"], tb["Ta"], tb["Tb"]))
