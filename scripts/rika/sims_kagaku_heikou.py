# -*- coding: utf-8 -*-
"""理科の授業向けシミュ（2026-12-03）化学平衡とルシャトリエの原理（平衡の移動）
   kagaku-heikou … 高校「化学」（2）物質の変化と平衡 ア（ｲ）化学反応と化学平衡 ㋑化学平衡とその移動
   上＝容器（ピストンつき）の中の分子と、Q・K、正反応／逆反応の速さと回数。下＝濃度と時間のグラフ（または NH₃ の割合のグラフ）。
   平衡定数：NIST-JANAF 熱化学表の log Kf（100 K ごと・p°＝1 bar）から Kp を求め、表の温度の間は log K を 1/T の一次式で補間。
             濃度平衡定数は Kc ＝ Kp・(RT)^(−Δn)（理想気体、R＝0.0831446 L·bar/(K·mol)）。
   濃度の変化は決定論的な式（反応速度式）で計算し、粒の反応は「正反応・逆反応が起こった回数の積算」が 1 をこえるたびに1回起こす。
   → 粒の数は濃度の計算と、反応数回ぶん以内の差で一致する（乱数900操作の確認で最大2.8回ぶん）。分子の数・速さ・反応速度の大きさは模式。"""
import json, math
from common import canvas, select, slider, btn, stats, T, N, P

SIMS = []
def sim(**kw): SIMS.append(kw)

MEXT_KOU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1407074.htm"
JANAF = "https://janaf.nist.gov/"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)
def F(t): return '<span style="white-space:nowrap">%s</span>' % t   # 式は途中で折り返さない

# ---- 平衡定数のもと：NIST-JANAF 熱化学表の log Kf（生成反応の平衡定数の常用対数）----
#   N₂O₄ ⇄ 2NO₂      log Kp ＝ 2·logKf(NO₂) − logKf(N₂O₄)
#   N₂＋3H₂ ⇄ 2NH₃    log Kp ＝ 2·logKf(NH₃)
#   H₂＋I₂(気) ⇄ 2HI  log Kp ＝ 2·logKf(HI)（457.7 K より上では I₂ の基準状態が気体なので、500 K 以上の値を使う）
LOGKF = dict(
    NO2={250: -10.103, 298.15: -8.980, 300: -8.944, 350: -8.125, 400: -7.517},
    N2O4={250: -17.449, 298.15: -17.132, 300: -17.122, 350: -16.902, 400: -16.742},
    NH3={400: 0.776, 500: -0.501, 600: -1.382, 700: -2.029, 800: -2.524, 900: -2.916, 1000: -3.234},
    HI={500: 1.054, 600: 0.953, 700: 0.877, 800: 0.818})
TBL = dict(
    n2o4=[[t, round(2 * LOGKF["NO2"][t] - LOGKF["N2O4"][t], 3)] for t in sorted(LOGKF["NO2"])],
    nh3=[[t, round(2 * v, 3)] for t, v in sorted(LOGKF["NH3"].items())],
    hi=[[t, round(2 * v, 3)] for t, v in sorted(LOGKF["HI"].items())])
DN = dict(n2o4=1, nh3=-2, hi=0)
RG = 0.0831446   # L·bar/(K·mol)


def log_kp(rx, tk):
    a = TBL[rx]; i = 0
    while i < len(a) - 2 and tk > a[i + 1][0]: i += 1
    f = (1 / a[i][0] - 1 / tk) / (1 / a[i][0] - 1 / a[i + 1][0])
    return a[i][1] + (a[i + 1][1] - a[i][1]) * f
def kc(rx, c): tk = c + 273.15; return 10 ** log_kp(rx, tk) * (RG * tk) ** (-DN[rx])
def y_nh3(c, mpa):
    """N₂：H₂＝1：3 の混合気体が平衡に達したときの NH₃ のモル分率（理想気体）"""
    a = math.sqrt(10 ** log_kp("nh3", c + 273.15)) * (3 * math.sqrt(3) / 16) * mpa * 10
    return ((2 * a + 1) - math.sqrt(4 * a + 1)) / (2 * a)
SUP = str.maketrans("-0123456789", "⁻⁰¹²³⁴⁵⁶⁷⁸⁹")
def sci(x, sig=2):
    if 0.01 <= x < 1000: return ("%.*g" % (sig, x))
    e = math.floor(math.log10(x)); m = x / 10 ** e
    if float("%.*f" % (sig - 1, m)) >= 10: m /= 10; e += 1
    return "%.*f×10%s" % (sig - 1, m, str(e).translate(SUP))

# 例題（430 ℃ の H₂＋I₂ ⇄ 2HI）：H₂・I₂ を 0.015 mol/L ずつ → (2x)²/(0.015−x)² ＝ K
K_HI = kc("hi", 430); RT_ = math.sqrt(K_HI); X_HI = 0.015 * RT_ / (2 + RT_)

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); const W=cv.width,H=cv.height; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
  const TAU=6.2832, RG=0.0831446;
  function tx(s,x,y,size,col,align,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.fillStyle=col; ctx.textAlign=align||'left'; ctx.fillText(s,x,y); ctx.textAlign='left'; }
  function tw(s,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(s).width; }
  function rr(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function box(x,y,w,h){ ctx.fillStyle='#fff'; rr(x,y,w,h,9); ctx.fill(); ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; ctx.stroke(); }
  function fit(s,x,y,maxW,size,col,align,bold){ let z=size; while(z>8&&tw(s,z,bold)>maxW) z-=0.5; tx(s,x,y,z,col,align,bold); }
  const NOHEAD='、。）」％℃';
  function wrap(s,x,y,maxW,size,lh,col,bold){ let line='', yy=y; for(const ch of s){ if(line&&tw(line+ch,size,bold)>maxW&&NOHEAD.indexOf(ch)<0){ tx(line,x,yy,size,col,'left',bold); line=ch; yy+=lh; } else line+=ch; } if(line){ tx(line,x,yy,size,col,'left',bold); yy+=lh; } return yy; }
  function tag(s,x,y,size,col,bg,align){ const w=tw(s,size,true), x0=align==='right'?x-w:align==='center'?x-w/2:x; ctx.fillStyle=bg||'rgba(255,255,255,0.94)'; rr(x0-5,y-size-2,w+10,size+8,6); ctx.fill(); tx(s,x0,y,size,col,'left',true); }
  const lerp=(a,b,p)=>a+(b-a)*p, ease=p=>p*p*(3-2*p);
  const SUP={'-':'⁻','0':'⁰','1':'¹','2':'²','3':'³','4':'⁴','5':'⁵','6':'⁶','7':'⁷','8':'⁸','9':'⁹'};
  function sci(x){ if(isNaN(x)) return '—'; if(!isFinite(x)) return '∞'; if(x===0) return '0'; if(x>=0.01&&x<1000) return x.toPrecision(3); if(x>=1000&&x<100000) return String(Math.round(+x.toPrecision(3)));
    let e=Math.floor(Math.log10(x)), m=x/Math.pow(10,e); if(+m.toFixed(2)>=10){ m/=10; e++; } return m.toFixed(2)+'×10'+String(e).split('').map(c=>SUP[c]).join(''); }
  const f3=x=>String(+x.toPrecision(3)), fc=v=>v>=1?v.toFixed(2):v>=0.1?v.toFixed(3):v.toFixed(4), fr=v=>v>=10?v.toFixed(0):v>=1?v.toFixed(1):v.toFixed(2);
  // ---- 配置 ----
  const X0=14, Y0=46, CH=190, Y1=Y0+CH, PXL=160, XM=X0+2*PXL;
  // ---- 分子（原子の色：H 白・N 青・O 赤・I 紫）----
  const AT={H:['#ffffff','#64748b',3.3],N:['#3b82f6','#1e3a8a',5],O:['#ef4444','#7f1d1d',4.6],I:['#8b5cf6','#4c1d95',6.8]};
  const SP={
    N2O4:{nm:'N₂O₄',jp:'四酸化二窒素',col:'#64748b',rad:12,mf:0.72,at:[['O',-7.8,-5.4],['O',-7.8,5.4],['O',7.8,-5.4],['O',7.8,5.4],['N',-3.4,0],['N',3.4,0]]},
    NO2:{nm:'NO₂',jp:'二酸化窒素',col:'#b45309',rad:9,mf:1.0,at:[['O',-5.6,2.6],['O',5.6,2.6],['N',0,-1.4]]},
    N2:{nm:'N₂',jp:'窒素',col:'#2563eb',rad:9,mf:1.0,at:[['N',-4.2,0],['N',4.2,0]]},
    H2:{nm:'H₂',jp:'水素',col:'#0d9488',rad:6,mf:1.7,at:[['H',-2.9,0],['H',2.9,0]]},
    NH3:{nm:'NH₃',jp:'アンモニア',col:'#db2777',rad:9,mf:1.15,at:[['N',0,0],['H',0,-6],['H',5.2,3],['H',-5.2,3]]},
    I2:{nm:'I₂',jp:'ヨウ素',col:'#7c3aed',rad:12,mf:0.6,at:[['I',-5.8,0],['I',5.8,0]]},
    HI:{nm:'HI',jp:'ヨウ化水素',col:'#ea580c',rad:9,mf:0.8,at:[['I',-1.5,0],['H',6.6,0]]}
  };
  function mol(k,x,y,a,s){ const m=SP[k], c=Math.cos(a), sn=Math.sin(a); m.at.forEach(q=>{ const A=AT[q[0]]; ctx.fillStyle=A[0]; ctx.beginPath(); ctx.arc(x+(q[1]*c-q[2]*sn)*s,y+(q[1]*sn+q[2]*c)*s,A[2]*s,0,TAU); ctx.fill(); ctx.strokeStyle=A[1]; ctx.lineWidth=1; ctx.stroke(); }); }
  // ---- 反応ごとの設定：tbl＝[温度K, log10 Kp（bar）]（NIST-JANAF）、u＝粒1個ぶんの物質量（mol）、kf・ea＝反応の速さ（模式）----
  const RX={
    n2o4:{short:'N₂O₄⇄2NO₂',eq:'N₂O₄（無色） ⇄ 2NO₂（赤かっ色）',dh:'ΔH＝＋57 kJ（右向きの正反応が吸熱）',endo:true,dn:1,gl:1,gr:2,
      sp:['N2O4','NO2'],nu:[-1,2],lhs:[['N2O4',1]],rhs:[['NO2',2]],u:0.00025,tmin:0,tmax:100,tstep:5,tdef:25,tbl:__TBL_N2O4__,
      kf:0.06,ea:2400,init:{left:[40,0],right:[0,80]},addN:[8,16],kunit:' mol/L',kexp:'K ＝ [NO₂]² / [N₂O₄]',tintSp:1,tint:[176,84,24]},
    nh3:{short:'N₂＋3H₂⇄2NH₃',eq:'N₂ ＋ 3H₂ ⇄ 2NH₃（アンモニアの合成）',dh:'ΔH＝−92 kJ（右向きの正反応が発熱）',endo:false,dn:-2,gl:4,gr:2,
      sp:['N2','H2','NH3'],nu:[-1,-3,2],lhs:[['N2',1],['H2',3]],rhs:[['NH3',2]],u:0.05,tmin:300,tmax:600,tstep:10,tdef:500,tbl:__TBL_NH3__,
      kf:0.0019,ea:2668,init:{left:[15,45,0],right:[0,0,30]},addN:[5,15,10],kunit:' (mol/L)⁻²',kexp:'K ＝ [NH₃]² / ([N₂][H₂]³)',tint:null},
    hi:{short:'H₂＋I₂⇄2HI',eq:'H₂ ＋ I₂（気体・紫色） ⇄ 2HI（無色）',dh:'ΔH＝−9.7 kJ（右向きの正反応が発熱）',endo:false,dn:0,gl:2,gr:2,
      sp:['H2','I2','HI'],nu:[-1,-1,2],lhs:[['H2',1],['I2',1]],rhs:[['HI',2]],u:0.0005,tmin:300,tmax:500,tstep:10,tdef:430,tbl:__TBL_HI__,
      kf:0.02,ea:1500,init:{left:[30,30,0],right:[0,0,60]},addN:[10,10,20],kunit:'',kexp:'K ＝ [HI]² / ([H₂][I₂])',tintSp:1,tint:[124,58,237]}
  };
  Object.keys(RX).forEach(k=>{ RX[k].Tref=RX[k].tdef+273.15; });
  function logKp(Rc,Tk){ const a=Rc.tbl; let i=0; while(i<a.length-2&&Tk>a[i+1][0]) i++; const f=(1/a[i][0]-1/Tk)/(1/a[i][0]-1/a[i+1][0]); return a[i][1]+(a[i+1][1]-a[i][1])*f; }
  function KcOf(Rc,Tk){ return Math.pow(10,logKp(Rc,Tk))*Math.pow(RG*Tk,-Rc.dn); }
  // ---- 状態 ----
  let rx='n2o4', R=RX.n2o4, init='left', TC=25, T=298.15, V=1, cat=false, on=false, speed=1, view='time', spI=0;
  let t=0, n=[], parts=[], evs=[], fl=[], accF=0, accR=0, thF=1, thR=1, nF=0, nR=0, hist=[], marks=[], last=null, K=1, tS=0, barMax=2, toast='', toastT=0, drag=false, grab=0, lastT=0, lastStat=0, rate=[0,0];
  const px=()=>X0+V*PXL, conc=i=>n[i]*R.u/V, concs=()=>n.map((v,i)=>conc(i)), names=a=>a.map(o=>SP[o[0]].nm).join('・');
  function Qof(nn,VV){ let num=1, den=1; R.nu.forEach((v,i)=>{ const c=nn[i]*R.u/VV; if(v>0) num*=Math.pow(c,v); else den*=Math.pow(c,-v); }); return den===0?(num===0?NaN:Infinity):num/den; }
  // 反応の速さ（1秒あたりの回数）。正反応 f と逆反応 r の比は、どの反応でも Q＝K のとき 1 になる形にしてある
  function ratesOf(nn){ const kf=R.kf*Math.exp(R.ea*(1/R.Tref-1/T))*(cat?5:1); let f,r;
    if(rx==='n2o4'){ f=kf*nn[0]; r=kf*R.u*nn[1]*nn[1]/(V*K); }
    else if(rx==='hi'){ f=kf*nn[0]*nn[1]/V; r=kf*nn[2]*nn[2]/(V*K); }
    else { f=kf*Math.sqrt(Math.max(0,nn[0]))*Math.pow(Math.max(0,nn[1]),1.5)/V; r=kf*nn[2]/(R.u*Math.sqrt(K)); }
    return [f,r]; }
  function ptot(){ let s=0; n.forEach(v=>{ s+=v; }); return s*R.u/V*RG*T*100; }   // kPa（理想気体）
  const pstr=()=>{ const p=ptot(); return p>=1000?(p/1000).toFixed(1)+' MPa':Math.round(p)+' kPa'; };
  function eqXi(nn,VV,KK){ let lo=-Infinity, hi=Infinity; R.nu.forEach((v,i)=>{ if(v<0) hi=Math.min(hi,nn[i]/-v); else lo=Math.max(lo,-nn[i]/v); });
    if(!(hi>lo)) return 0; for(let k=0;k<70;k++){ const m=(lo+hi)/2, q=Qof(nn.map((x,i)=>Math.max(0,x+R.nu[i]*m)),VV); if(q>KK) hi=m; else lo=m; } return (lo+hi)/2; }
  function isEq(){ const q=Qof(n,V); return isFinite(q)&&q>0&&Math.abs(Math.log(q/K))<0.04; }
  // ---- 粒 ----
  const vsp=k=>58*SP[k].mf*Math.sqrt(T/R.Tref);
  function mk(k,x,y,an){ const r=SP[k].rad, a=an===undefined?rnd(0,TAU):an, s=vsp(k)*rnd(0.75,1.25);
    return {k:k,x:x===undefined?rnd(X0+r,px()-r):x,y:y===undefined?rnd(Y0+r,Y1-r):y,vx:Math.cos(a)*s,vy:Math.sin(a)*s,a:rnd(0,TAU),w:rnd(-3,3),ev:null,nb:0}; }
  const cnt=k=>{ let c=0; parts.forEach(p=>{ if(p.k===k) c++; }); return c; };
  // 反応を1回起こす：近くにいる粒どうしを出会わせる（dir＝1 正反応、−1 逆反応）
  function fire(dir){ const need=dir>0?R.lhs:R.rhs, free=k=>parts.filter(p=>p.k===k&&!p.ev);
    const c0=free(need[0][0]); if(c0.length<need[0][1]) return false; let best=null;
    for(let tr=0;tr<Math.min(6,c0.length);tr++){ const a=c0[Math.floor(Math.random()*c0.length)], grp=[a]; let d=0, ok=true;
      need.forEach((nd,j)=>{ if(!ok) return; const m=nd[1]-(j===0?1:0); if(m<=0) return;
        const pool=free(nd[0]).filter(p=>grp.indexOf(p)<0).sort((p,q)=>Math.hypot(p.x-a.x,p.y-a.y)-Math.hypot(q.x-a.x,q.y-a.y)); if(pool.length<m){ ok=false; return; }
        for(let i=0;i<m;i++){ grp.push(pool[i]); d+=Math.hypot(pool[i].x-a.x,pool[i].y-a.y); } });
      if(!ok) return false; if(!best||d<best.d) best={grp:grp,d:d}; }
    const g=best.grp; let mx=0, my=0; g.forEach(p=>{ mx+=p.x; my+=p.y; }); mx/=g.length; my/=g.length; if(cat&&g.length>1) my=Y1-22;
    const e={dir:dir,grp:g,t:0,dur:clamp(0.9/(1+(rate[0]+rate[1])*0.3),0.14,0.45),mx:mx,my:my,off:g.map((p,i)=>{ const an=i*TAU/g.length+0.6; return g.length>1?[Math.cos(an)*8,Math.sin(an)*8]:[0,0]; })};
    g.forEach(p=>{ p.ev=e; p.sx=p.x; p.sy=p.y; }); evs.push(e); return true; }
  function finish(e){ if(e.dead) return; e.dead=1; const g=e.grp, x=g.length>1?e.mx:g[0].sx, y=g.length>1?e.my:g[0].sy; parts=parts.filter(p=>p.ev!==e);
    const out=e.dir>0?R.rhs:R.lhs, a0=rnd(0,TAU); let tot=0, i=0; out.forEach(o=>{ tot+=o[1]; });
    out.forEach(o=>{ for(let j=0;j<o[1];j++){ const an=a0+i*TAU/tot, r=SP[o[0]].rad; parts.push(mk(o[0],clamp(x+Math.cos(an)*7,X0+r,px()-r),clamp(y+Math.sin(an)*7,Y0+r,Y1-r),an)); i++; } });
    fl.push({x:x,y:y,t:0,d:e.dir}); if(e.dir>0) nF++; else nR++; }
  function finishAll(){ evs.forEach(finish); evs=[]; }
  function sample(){ hist.push({t:t,c:concs()}); if(hist.length>7000) hist.splice(0,1000); }
  function say(s){ toast=s; toastT=2.5; }
  function reset(){ K=KcOf(R,T); n=R.init[init].slice(); parts=[]; R.sp.forEach((k,i)=>{ for(let j=0;j<n[i];j++) parts.push(mk(k)); });
    evs=[]; fl=[]; t=0; tS=0; accF=0; accR=0; thF=1; thR=1; nF=0; nR=0; hist=[]; marks=[]; last=null; on=false; barMax=2; toastT=0; sample(); rate=ratesOf(n); syncUI(); }
  function step(dt0){ const dt=dt0*speed, h=dt/4; t+=dt;
    for(let s=0;s<4;s++){ const r=ratesOf(n); let hi=Infinity, lo=-Infinity; R.nu.forEach((v,i)=>{ if(v<0) hi=Math.min(hi,n[i]/-v); else lo=Math.max(lo,-n[i]/v); });
      const d=clamp((r[0]-r[1])*h,lo,hi); R.nu.forEach((v,i)=>{ n[i]=Math.max(0,n[i]+v*d); }); accF+=r[0]*h; accR+=r[1]*h; }
    rate=ratesOf(n);
    if(accF>4||accR>4) finishAll();
    while(accF>=thF){ if(!fire(1)) break; accF-=1; thF=rnd(0.6,1.4); }
    while(accR>=thR){ if(!fire(-1)) break; accR-=1; thR=rnd(0.6,1.4); }
    accF=Math.min(accF,6); accR=Math.min(accR,6);
    const pxx=px();
    evs.forEach(e=>{ e.t+=dt; const q=Math.min(1,e.t/e.dur), pq=ease(q), g=e.grp; e.mx=clamp(e.mx,X0+12,pxx-12);
      g.forEach((p,i)=>{ if(g.length===1){ p.sx=Math.min(p.sx,pxx-12); p.x=p.sx+Math.sin(e.t*70)*2.8*q; p.y=p.sy+Math.cos(e.t*83)*2.8*q; } else { p.x=lerp(p.sx,e.mx+e.off[i][0],pq); p.y=lerp(p.sy,e.my+e.off[i][1],pq); } p.a+=p.w*dt; });
      if(q>=1) finish(e); });
    evs=evs.filter(e=>!e.dead);
    parts.forEach(p=>{ if(p.nb>0) p.nb-=dt0; if(p.ev) return; p.x+=p.vx*dt; p.y+=p.vy*dt; p.a+=p.w*dt;
      if(Math.random()<dt*0.7){ const s=Math.hypot(p.vx,p.vy), an=rnd(0,TAU); p.vx=Math.cos(an)*s; p.vy=Math.sin(an)*s; }   // ほかの分子との衝突で向きが変わる（模式）
      const r=SP[p.k].rad*0.85; if(p.x<X0+r){ p.x=X0+r; p.vx=Math.abs(p.vx); } if(p.x>pxx-r){ p.x=pxx-r; p.vx=-Math.abs(p.vx); } if(p.y<Y0+r){ p.y=Y0+r; p.vy=Math.abs(p.vy); } if(p.y>Y1-r){ p.y=Y1-r; p.vy=-Math.abs(p.vy); } });
    fl.forEach(o=>{ o.t+=dt0; }); fl=fl.filter(o=>o.t<0.5);
    if(t-tS>=0.1){ tS=t; sample(); }
    barMax=Math.max(2,rate[0],rate[1],barMax*(1-dt0*0.15));
    if(toastT>0) toastT-=dt0;
    if(last&&!last.done&&isEq()) last.done=true;
  }
  // ---- 条件を変える：変える前後の K・Q を記録して、移動の向きと理由を文にする ----
  function explain(c){ const lr=Math.log(c.Q1/c.K1), dir=isNaN(lr)?0:Math.abs(lr)<0.03?0:(lr<0?1:-1), cmp=dir>0?'＜':'＞';
    const side=dir>0?'右（'+names(R.rhs)+' が増える向き）':'左（'+names(R.lhs)+' が増える向き）', sideS=dir>0?'右':'左';
    const gen='Q '+cmp+' K → '+side+'へ進む（平衡に達する前だったので、向きは Q と K の大小で決まる）', none='→ Q と K がほぼ等しいままなので、平衡はほとんど移動しない';
    c.dir=dir;
    if(c.type==='temp'){ const up=c.to>c.from, exp=(R.endo?1:-1)*(up?1:-1), big=c.K1>c.K0?'大きく':'小さく'; c.lab=up?'加熱':'冷却';
      c.l2=c.lab+'：'+c.from+' ℃ → '+c.to+' ℃　K が '+sci(c.K0)+' → '+sci(c.K1)+' に'+big+'なる（正反応が'+(R.endo?'吸熱':'発熱')+'の反応だから）';
      c.l3=dir===0?none:dir===exp?'Q '+cmp+' K → '+side+'へ移動。'+(up?'吸熱':'発熱')+'の向き＝温度の'+(up?'上昇':'低下')+'をやわらげる向き':gen;
      c.short=c.lab+'（'+c.from+'→'+c.to+'℃）で K が'+big+'なり、平衡は'+(dir===0?'ほぼ移動しない':sideS+'へ移動'); }
    else if(c.type==='vol'){ const comp=c.to<c.from, fac=c.from/c.to, exp=(R.dn>0?-1:1)*(comp?1:-1); c.lab=comp?'圧縮':'膨張';
      c.l2=c.lab+'：'+c.from.toFixed(1)+' L → '+c.to.toFixed(1)+' L　どの気体の濃度も '+f3(fac)+' 倍'+(R.dn===0?'。Q は変わらない（左辺 2分子 ⇄ 右辺 2分子）':' → Q は '+f3(Math.pow(fac,R.dn))+' 倍になる');
      c.l3=R.dn===0?'→ 平衡は移動しない（濃度が変わるので色の濃さは変わるが、物質量の割合は同じ）':dir===0?none
        :dir===exp?'Q '+cmp+' K → '+side+'へ移動。気体の分子の数が'+(comp?'減る':'増える')+'向き（'+(dir>0?R.gl+' → '+R.gr:R.gr+' → '+R.gl)+'）＝圧力の'+(comp?'増加':'減少')+'をやわらげる向き':gen;
      if(R.dn===0) c.dir=0;
      c.short=c.lab+'（'+c.from.toFixed(1)+'→'+c.to.toFixed(1)+' L）で平衡は'+(c.dir===0?'移動しない':sideS+'へ移動'); }
    else if(c.type==='add'||c.type==='rem'){ const add=c.type==='add', nm=SP[R.sp[c.sp]].nm, qup=(R.nu[c.sp]>0)===add, exp=qup?-1:1; c.lab=(add?'＋':'−')+nm;
      c.l2=nm+' を '+c.cnt+'個（'+f3(c.cnt*R.u)+' mol）'+(add?'加えた':'取りのぞいた')+' → ['+nm+'] が'+(add?'増えて':'減って')+'、Q が'+(qup?'大きく':'小さく')+'なる';
      c.l3=dir===0?none:dir===exp?'Q '+cmp+' K → '+side+'へ移動。'+(add?'加えた '+nm+' を減らす向き':'減った '+nm+' をおぎなう向き'):gen;
      c.short=nm+' を'+(add?'加える':'取りのぞく')+'と、平衡は'+(dir===0?'ほぼ移動しない':sideS+'へ移動'); }
    else { c.dir=0; c.lab=c.to?'触媒 入':'触媒 出';
      c.l2='触媒を'+(c.to?'入れた':'取り出した')+'：正反応も逆反応も同じ割合（このシミュでは 5 倍）で'+(c.to?'速く':'おそく')+'なる。K も Q も変わらない';
      c.l3='→ 平衡は移動しない。平衡に達するまでの時間が'+(c.to?'短く':'長く')+'なるだけ'; c.short='触媒を入れても平衡は移動しない（速く平衡に達するだけ）'; }
  }
  function change(type,o){ const now=performance.now(), Q1=Qof(n,V);
    if(last&&last.type===type&&(type==='temp'||type==='vol')&&now-last.wall<1500&&t-last.t2<5){ last.to=o.to; last.K1=K; last.Q1=Q1; last.wall=now; last.t2=t; last.done=false;
      if(last.to===last.from){ marks=marks.filter(m=>m.c!==last); last=marks.length?marks[marks.length-1].c:null; return; } }
    else { last=Object.assign({type:type,t:t,t2:t,wall:now,K1:K,Q1:Q1,done:false},o); marks.push({t:t,c:last}); if(marks.length>40) marks.shift(); }
    explain(last); }
  function setTemp(c){ c=clamp(Math.round(c/R.tstep)*R.tstep,R.tmin,R.tmax); if(c===TC) return; const o={from:TC,to:c,K0:K,Q0:Qof(n,V),c0:concs()}, T0=T;
    TC=c; T=c+273.15; K=KcOf(R,T); const f=Math.sqrt(T/T0); parts.forEach(p=>{ p.vx*=f; p.vy*=f; }); sample(); change('temp',o); rate=ratesOf(n); }
  function setVol(v){ v=clamp(Math.round(v*10)/10,0.5,2); if(Math.abs(v-V)<1e-9) return; const o={from:V,to:v,K0:K,Q0:Qof(n,V),c0:concs()}, s=v/V; sample(); V=v; const pxx=px();
    parts.forEach(p=>{ const r=SP[p.k].rad*0.85; p.x=clamp(X0+(p.x-X0)*s,X0+r,pxx-r); if(p.ev) p.sx=clamp(X0+(p.sx-X0)*s,X0+r,pxx-r); }); evs.forEach(e=>{ e.mx=clamp(X0+(e.mx-X0)*s,X0+12,pxx-12); });
    sample(); change('vol',o); rate=ratesOf(n); $('vol').value=v; labels(); }
  function addSp(i,sg){ const k=R.sp[i], nm=SP[k].nm; finishAll(); const o={sp:i,K0:K,Q0:Qof(n,V),c0:concs()}; let c=R.addN[i];
    if(sg>0){ if(parts.length+c>170){ say('これ以上は加えられません（粒が多すぎます）'); return; } sample(); for(let j=0;j<c;j++){ const p=mk(k); p.nb=0.9; parts.push(p); } n[i]+=c; }
    else { c=Math.min(c,cnt(k),Math.floor(n[i]+1e-9)); if(c<=0){ say(nm+' は、もう残っていません'); return; } sample(); let left=c; parts=parts.filter(p=>!(p.k===k&&left>0&&left--)); n[i]-=c; }
    o.cnt=c; sample(); change(sg>0?'add':'rem',o); rate=ratesOf(n); }
  function setCat(b){ if(b===cat) return; const o={from:cat,to:b,K0:K,Q0:Qof(n,V),c0:concs()}; cat=b; sample(); change('cat',o); rate=ratesOf(n); }
  function jumpEq(){ finishAll(); const xi=eqXi(n,V,K), k=Math.round(xi); R.nu.forEach((v,i)=>{ n[i]=Math.max(0,n[i]+v*xi); });
    for(let j=0;j<Math.abs(k);j++){ if(fire(k>0?1:-1)) finishAll(); } fl=[]; accF=Math.max(0,xi-k); accR=Math.max(0,k-xi); sample(); rate=ratesOf(n); if(last) last.done=true; }
  // ---- 描画：上の帯（反応式）----
  function drawTop(){ box(8,6,W-16,30); fit(R.eq,20,26,330,14.5,'#0f172a','left',true); fit(R.dh,W-20,26,262,12.5,R.endo?'#b91c1c':'#1d4ed8','right',true); }
  // ---- 容器（ピストンつき）----
  function drawBox(){ const pxx=px(), ym=(Y0+Y1)/2;
    ctx.fillStyle='#eef2f6'; ctx.fillRect(X0,Y0,XM-X0+8,CH); ctx.fillStyle='#fff'; ctx.fillRect(X0,Y0,pxx-X0,CH);
    if(R.tint){ const a=0.8*(1-Math.exp(-conc(R.tintSp)/0.011)); ctx.fillStyle='rgba('+R.tint.join(',')+','+a.toFixed(3)+')'; ctx.fillRect(X0,Y0,pxx-X0,CH); }
    if(cat){ for(let x=X0+7;x<pxx-4;x+=10){ ctx.fillStyle='#78716c'; ctx.beginPath(); ctx.arc(x,Y1-5,4.6,0,TAU); ctx.fill(); ctx.fillStyle='#d6d3d1'; ctx.beginPath(); ctx.arc(x-1.2,Y1-6.2,1.5,0,TAU); ctx.fill(); } }
    ctx.save(); ctx.beginPath(); ctx.rect(X0,Y0,pxx-X0,CH); ctx.clip();
    parts.forEach(p=>{ if(p.nb>0){ ctx.strokeStyle='rgba(22,163,74,'+Math.min(1,p.nb/0.5).toFixed(2)+')'; ctx.lineWidth=2; ctx.beginPath(); ctx.arc(p.x,p.y,SP[p.k].rad+4,0,TAU); ctx.stroke(); } mol(p.k,p.x,p.y,p.a,1); });
    fl.forEach(f=>{ const q=f.t/0.5; ctx.strokeStyle='rgba('+(f.d>0?'249,115,22':'14,165,233')+','+(1-q).toFixed(2)+')'; ctx.lineWidth=3; ctx.beginPath(); ctx.arc(f.x,f.y,6+q*20,0,TAU); ctx.stroke(); });
    ctx.restore();
    ctx.strokeStyle='#475569'; ctx.lineWidth=3; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(XM+8,Y0-1.5); ctx.lineTo(X0-1.5,Y0-1.5); ctx.lineTo(X0-1.5,Y1+1.5); ctx.lineTo(XM+8,Y1+1.5); ctx.stroke();
    ctx.fillStyle='#334155'; ctx.fillRect(pxx,Y0,9,CH); ctx.fillStyle='#94a3b8'; ctx.fillRect(pxx+9,ym-5,21,10); ctx.fillStyle=drag?'#0e7490':'#475569'; rr(pxx+29,ym-30,11,60,4); ctx.fill();
    tx('◀▶',pxx+34.5,ym-36,9,'#0e7490','center',true);
    if(cat) tag('触媒あり',X0+8,Y0+18,10.5,'#57534e','rgba(255,255,255,.88)');
    const f=(TC-R.tmin)/(R.tmax-R.tmin); ctx.fillStyle='rgb('+Math.round(lerp(56,239,f))+','+Math.round(lerp(189,68,f))+','+Math.round(lerp(248,68,f))+')'; rr(X0-3,Y1+4,XM-X0+11,7,3); ctx.fill();
    [0.5,1,1.5,2].forEach(v=>{ const x=X0+v*PXL; ctx.strokeStyle='#64748b'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.moveTo(x,Y1+12); ctx.lineTo(x,Y1+17); ctx.stroke(); tx(v.toFixed(1)+' L',x,Y1+28,10,'#64748b','center',false); });
    fit('温度 '+TC+' ℃　体積 '+V.toFixed(1)+' L　全圧 '+pstr(),X0,Y1+45,XM-X0+30,12.5,'#0f172a','left',true);
  }
  // ---- 右上：Q と K ----
  function drawQK(){ const x=380,y=44,w=252,h=118; box(x,y,w,h); const q=Qof(n,V), e=isEq();
    fit(R.kexp+'（濃度平衡定数）',x+10,y+16,w-20,11,'#475569','left',true);
    fit('平衡定数 K ＝ '+sci(K)+R.kunit,x+10,y+34,w-20,13.5,'#0f172a','left',true);
    fit('反応商　 Q ＝ '+sci(q)+R.kunit,x+10,y+52,w-20,13.5,'#b91c1c','left',true);
    const gx=x+16, gw=w-32, gy=y+60; ctx.fillStyle='#fed7aa'; ctx.fillRect(gx,gy,gw/2,8); ctx.fillStyle='#bfdbfe'; ctx.fillRect(gx+gw/2,gy,gw/2,8); ctx.fillStyle='#0f172a'; ctx.fillRect(gx+gw/2-1,gy-3,2,14);
    const lr=q>0&&isFinite(q)?Math.log10(q/K):(q===0?-9:9), mx=gx+gw/2+clamp(lr/2,-1,1)*gw/2;
    ctx.fillStyle='#dc2626'; ctx.beginPath(); ctx.moveTo(mx,gy+9); ctx.lineTo(mx-6,gy+18); ctx.lineTo(mx+6,gy+18); ctx.closePath(); ctx.fill();
    tx('Q＜K 正反応が進む',gx-6,gy+30,9.5,'#c2410c','left',true); tx('Q＞K 逆反応が進む',gx+gw+6,gy+30,9.5,'#1d4ed8','right',true); tx('K',gx+gw/2,gy+30,10,'#0f172a','center',true);
    fit(e?'Q ＝ K → 平衡状態（正反応と逆反応の速さが等しい）':q<K?'Q ＜ K → 右向き（正反応）に進む':'Q ＞ K → 左向き（逆反応）に進む',x+10,y+h-8,w-20,12.5,e?'#15803d':q<K?'#c2410c':'#1d4ed8','left',true);
  }
  // ---- 右下：反応の速さと回数 ----
  function drawRates(){ const x=380,y=168,w=252,h=112; box(x,y,w,h); tx('反応の速さ（1秒あたりに起こる回数）',x+10,y+17,11,'#475569','left',true);
    [['正反応 →',rate[0],'#f97316'],['逆反応 ←',rate[1],'#0ea5e9']].forEach((a,i)=>{ const yy=y+26+i*20; tx(a[0],x+10,yy+11,11.5,'#0f172a','left',true);
      ctx.fillStyle='#f1f5f9'; ctx.fillRect(x+72,yy,104,13); ctx.fillStyle=a[2]; ctx.fillRect(x+72,yy,104*Math.min(1,a[1]/barMax),13); tx(fr(a[1])+' 回/秒',x+w-8,yy+11,11,'#0f172a','right',true); });
    tx('起こった回数',x+10,y+84,11,'#475569','left',true); fit('正反応 '+nF+' 回　逆反応 '+nR+' 回',x+84,y+84,w-92,12.5,'#0f172a','left',true);
    const d=nF-nR; fit('正 − 逆 ＝ '+(d>0?'＋':d<0?'−':'')+Math.abs(d)+' 回（'+(d===0?'差なし':(d>0?'右':'左')+'へ進んだぶん')+'）',x+10,y+103,w-20,11,'#475569','left',false);
  }
  // ---- 説明の帯：いまの状態／直前の操作と移動の向き・理由 ----
  function status(){ if(toastT>0) return ['#b91c1c',toast];
    const q=Qof(n,V), l=names(R.lhs), r=names(R.rhs), pi=R.sp.length-1;
    if(t===0&&!on) return ['#0e7490','▶ で始めると、正反応（→）と逆反応（←）が同時に起こります。粒とグラフ、回数を見くらべましょう'];
    if(isEq()) return ['#15803d',last&&last.done&&last.dir!==0?'新しい平衡状態：['+SP[R.sp[pi]].nm+'] '+fc(last.c0[pi])+' → '+fc(conc(pi))+' mol/L。正反応と逆反応は同じ速さで続いている':'平衡状態：濃度は一定。でも正反応と逆反応は同じ速さで起こり続けている（止まっていない）'];
    return q<K?['#c2410c','Q ＜ K：正反応（→）のほうが速い → '+r+' が増え、'+l+' が減っていく']:['#1d4ed8','Q ＞ K：逆反応（←）のほうが速い → '+l+' が増え、'+r+' が減っていく']; }
  function drawBanner(){ box(8,288,W-16,58); const s=status(); fit(s[1],18,306,W-36,12.5,s[0],'left',true);
    fit(last?last.l2:'条件を変えると、ここに「平衡がどちらへ移動したか・その理由」が出ます',18,323,W-36,12,'#0f172a','left',false);
    fit(last?last.l3:'濃度（加える・取りのぞく）／圧力（体積）／温度／触媒 を変えてみましょう',18,339,W-36,12,last?'#7c2d12':'#475569','left',!!last); }
  function chips(x,y){ R.sp.forEach(k=>{ const m=SP[k]; mol(k,x+11,y,0,0.72); ctx.strokeStyle=m.col; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(x+24,y); ctx.lineTo(x+40,y); ctx.stroke(); tx(m.nm,x+44,y+4,11.5,m.col,'left',true); x+=50+tw(m.nm,11.5,true)+8; }); }
  function nice(v){ const e=Math.pow(10,Math.floor(Math.log10(v))), m=v/e, a=[[1,5],[1.5,3],[2,4],[2.5,5],[3,3],[4,4],[5,5],[6,3],[8,4],[10,5]]; for(let i=0;i<a.length;i++) if(m<=a[i][0]+1e-9) return [a[i][0]*e,a[i][1]]; return [10*e,5]; }
  // ---- 下：濃度と時間のグラフ ----
  function drawGraph(){ const bx=8, by=352, bw=W-16, bh=H-by-6; box(bx,by,bw,bh);
    tx('濃度と時間のグラフ',bx+12,by+20,12.5,'#0f172a','left',true); chips(bx+150,by+16); tx('経過 '+t.toFixed(1)+' 秒',bx+bw-12,by+20,11.5,'#475569','right',true);
    const gx0=62, gx1=530, gy0=by+48, gy1=by+bh-30; let ta=0, tb=30; if(t>26){ if(t<=104) tb=t*1.15; else { ta=t-104; tb=t+15.6; } }
    let i0=0; while(i0<hist.length-1&&hist[i0+1].t<ta) i0++; let ymx=0; for(let i=i0;i<hist.length;i++) hist[i].c.forEach(v=>{ if(v>ymx) ymx=v; });
    const nc=nice((ymx||1)*1.1), ym=nc[0], X=u=>gx0+(clamp(u,ta,tb)-ta)/(tb-ta)*(gx1-gx0), Y=c=>gy1-c/ym*(gy1-gy0), tick=ym/nc[1], dec=Math.max(0,-Math.floor(Math.log10(tick)+1e-9));
    for(let k=0;k<=nc[1];k++){ const y=Y(k*tick); ctx.strokeStyle=k?'#e2e8f0':'#475569'; ctx.lineWidth=k?1:1.5; ctx.beginPath(); ctx.moveTo(gx0,y); ctx.lineTo(gx1,y); ctx.stroke(); tx((k*tick).toFixed(dec),gx0-6,y+4,10,'#64748b','right',false); }
    ctx.strokeStyle='#475569'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(gx0,gy0-6); ctx.lineTo(gx0,gy1); ctx.stroke();
    const xs=(tb-ta)<=45?5:(tb-ta)<=90?10:20; for(let u=Math.ceil(ta/xs)*xs;u<=tb;u+=xs){ const x=X(u); ctx.strokeStyle='#475569'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(x,gy1); ctx.lineTo(x,gy1+4); ctx.stroke(); tx(String(u),x,gy1+15,10,'#64748b','center',false); }
    tx('mol/L',gx0-6,gy0-10,10,'#64748b','right',false); tx('時間（秒）',gx1+92,gy1+15,10,'#64748b','right',false);
    marks.forEach((m,j)=>{ if(m.t<ta) return; const x=X(m.t); ctx.setLineDash([4,3]); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.moveTo(x,gy0-4); ctx.lineTo(x,gy1); ctx.stroke(); ctx.setLineDash([]);
      tag(m.c.lab,Math.min(x+4,gx1-34),gy0+8+(j%3)*15,10,'#334155','rgba(241,245,249,.95)'); });
    const order=rx==='hi'?[1,2,0]:R.sp.map((k,i)=>i), ends=[];
    order.forEach(i=>{ const m=SP[R.sp[i]]; ctx.strokeStyle=m.col; ctx.lineWidth=2.6; ctx.lineJoin='round'; if(rx==='hi'&&i===0) ctx.setLineDash([7,5]); ctx.beginPath();
      for(let j=i0;j<hist.length;j++){ const hh=hist[j]; ctx.lineTo(X(hh.t),Y(hh.c[i])); } ctx.lineTo(X(t),Y(conc(i))); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle=m.col; ctx.beginPath(); ctx.arc(X(t),Y(conc(i)),3.5,0,TAU); ctx.fill(); ends.push({i:i,y:Y(conc(i))}); });
    ends.sort((a,b)=>a.y-b.y); for(let k=1;k<ends.length;k++) if(ends[k].y-ends[k-1].y<14) ends[k].y=ends[k-1].y+14; const over=ends.length?ends[ends.length-1].y-gy1:0; if(over>0) ends.forEach(e=>{ e.y-=over; });
    ends.forEach(e=>{ const m=SP[R.sp[e.i]]; tx(m.nm+' '+fc(conc(e.i)),gx1+8,e.y+4,11,m.col,'left',true); });
  }
  // ---- 下（切りかえ）：平衡時のアンモニアの割合（理想気体・N₂：H₂＝1：3）----
  function yEq(Tk,Pbar){ const a=Math.sqrt(Math.pow(10,logKp(RX.nh3,Tk)))*0.32476*Pbar; return a<1e-12?0:((2*a+1)-Math.sqrt(4*a+1))/(2*a); }
  function drawHaber(){ const bx=8, by=352, bw=W-16, bh=H-by-6; box(bx,by,bw,bh);
    fit('平衡時のアンモニアの割合（N₂：H₂＝1：3 で混ぜたとき・体積％）',bx+12,by+20,bw-24,12.5,'#0f172a','left',true);
    const gx0=52, gx1=368, gy0=by+40, gy1=by+bh-34, PM=60, X=p=>gx0+p/PM*(gx1-gx0), Y=v=>gy1-v*(gy1-gy0);
    ctx.fillStyle='rgba(34,197,94,.2)'; ctx.beginPath(); for(let p=10;p<=30;p++) ctx.lineTo(X(p),Y(yEq(673.15,p*10))); for(let p=30;p>=10;p--) ctx.lineTo(X(p),Y(yEq(873.15,p*10))); ctx.closePath(); ctx.fill();
    for(let v=0;v<=100;v+=20){ const y=Y(v/100); ctx.strokeStyle=v?'#e2e8f0':'#475569'; ctx.lineWidth=v?1:1.5; ctx.beginPath(); ctx.moveTo(gx0,y); ctx.lineTo(gx1,y); ctx.stroke(); tx(String(v),gx0-6,y+4,10,'#64748b','right',false); }
    for(let p=0;p<=PM;p+=10){ const x=X(p); ctx.strokeStyle=p?'#e2e8f0':'#475569'; ctx.lineWidth=p?1:1.5; ctx.beginPath(); ctx.moveTo(x,gy0); ctx.lineTo(x,gy1); ctx.stroke(); tx(String(p),x,gy1+14,10,'#64748b','center',false); }
    tx('NH₃（％）',gx0-40,gy0-8,10,'#64748b','left',false); tx('圧力（MPa）　10 MPa ＝ 1×10⁷ Pa',gx1,gy1+28,10,'#64748b','right',false);
    const curve=(c,col,lw)=>{ ctx.strokeStyle=col; ctx.lineWidth=lw; ctx.lineJoin='round'; ctx.beginPath(); for(let p=0;p<=PM;p+=0.5) ctx.lineTo(X(p),Y(yEq(c+273.15,p*10))); ctx.stroke(); };
    [200,300,400,500,600,700].forEach(c=>{ curve(c,'#64748b',1.6); tx(c+' ℃',gx1+5,Y(yEq(c+273.15,PM*10))+4,10.5,'#475569','left',true); });
    curve(TC,'#dc2626',3);
    const tot=n[0]+n[1]+n[2], frc=tot>0?n[2]/tot:0, pM=ptot()/1000, xi=eqXi(n,V,K), ne=n.map((v,i)=>v+R.nu[i]*xi), ye=ne[2]/(ne[0]+ne[1]+ne[2]);
    tag('いま '+TC+' ℃',X(46),Y(yEq(T,460))-9,10.5,'#dc2626','rgba(255,255,255,.9)','center');
    if(pM<=PM){ const x=X(pM), y=Y(frc); ctx.setLineDash([3,3]); ctx.strokeStyle='#0f172a'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(x,gy1); ctx.lineTo(x,y); ctx.lineTo(gx0,y); ctx.stroke(); ctx.setLineDash([]);
      ctx.fillStyle='#facc15'; ctx.strokeStyle='#0f172a'; ctx.lineWidth=2; ctx.beginPath(); ctx.arc(x,y,6,0,TAU); ctx.fill(); ctx.stroke(); }
    const x0=424, w=202; let y=by+50;
    tx('いまの容器の中（黄色の点）',x0,y,11.5,'#0f172a','left',true); y+=17;
    fit(TC+' ℃・'+pstr()+'　NH₃ '+(frc*100).toFixed(1)+' ％',x0,y,w,12,'#b91c1c','left',true); y+=16;
    fit('この条件で平衡に達すると '+(ye*100).toFixed(1)+' ％',x0,y,w,11.5,'#b91c1c','left',true); y+=14;
    if(n[0]>0&&Math.abs(n[1]/n[0]-3)>0.15){ fit('（N₂：H₂ が 1：3 でないので曲線からずれます）',x0,y,w,10,'#64748b','left',false); }
    y+=12; ctx.fillStyle='rgba(34,197,94,.35)'; ctx.fillRect(x0,y-9,11,11); tx('緑の帯＝工業的な条件のめやす',x0+16,y,10.5,'#15803d','left',true); y+=20;
    tx('なぜ 400〜600 ℃・高圧・触媒？',x0,y,11.5,'#0f172a','left',true); y+=16;
    y=wrap('① 低温ほど NH₃ の割合は大きいが、反応がおそい。',x0,y,w,10.5,14,'#334155',false);
    y=wrap('② 高圧ほど割合は大きいが、装置に強さと費用が要る。',x0,y,w,10.5,14,'#334155',false);
    y=wrap('③ 触媒（鉄が主成分）で速く平衡に。割合は変わらない。',x0,y,w,10.5,14,'#334155',false);
    wrap('④ できた NH₃ は冷やして液体にして取り出し、残った気体をまた反応させる。',x0,y,w,10.5,14,'#334155',false);
  }
  function draw(){ ctx.clearRect(0,0,W,H); ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H); drawTop(); drawBox(); drawQK(); drawRates(); drawBanner(); if(view==='haber') drawHaber(); else drawGraph();
    if(!on) tag(t===0?'▶「反応を始める」か、図をタップ':'⏸ 一時停止中（図をタップで再開）',X0+PXL,Y0+CH/2+5,14,'#0e7490',null,'center'); }
  function labels(){ $('tempL').textContent=TC+' ℃'; $('volL').textContent=V.toFixed(1)+' L'; }
  function syncUI(){ $('go').textContent=on?'⏸ 一時停止':(t>0?'▶ 再開する':'▶ 反応を始める'); $('cat').textContent=cat?'🧪 触媒を取り出す':'🧪 触媒を入れる'; $('hab').textContent=view==='haber'?'📉 濃度と時間のグラフにもどる':'📈 NH₃ の割合のグラフ';
    const q=Qof(n,V), pi=R.sp.length-1, e=isEq(); setStat('sK',sci(K)); setStat('sQ',sci(q)); setStat('sDir',e?'平衡状態':q<K?'→ 右向き':'← 左向き'); setStat('sN',nF+' / '+nR+' 回'); setStat('sP',pstr()); setStat('sC',SP[R.sp[pi]].nm+' '+fc(conc(pi)));
    setShare('【化学平衡】'+R.short+'：'+TC+'℃・'+V.toFixed(1)+' L で平衡定数 K＝'+sci(K)+R.kunit.trim()+'。'+(last?last.short:e?'正反応と逆反応が同じ速さでつり合い、濃度が一定に':'Q と K の大小で反応の進む向きが決まる')+'｜シミュラボ'); }
  function setRx(k){ rx=k; R=RX[k]; const ts=$('temp'); ts.min=R.tmin; ts.max=R.tmax; ts.step=R.tstep; ts.value=R.tdef; TC=R.tdef; T=TC+273.15; V=1; $('vol').value=1; cat=false; spI=0;
    $('sp').innerHTML=R.sp.map((s,i)=>'<option value="'+i+'">'+SP[s].nm+'（'+R.addN[i]+'個ずつ）</option>').join('');
    $('sK').previousElementSibling.textContent='平衡定数 K'+(R.kunit?'〔'+R.kunit.trim()+'〕':'（単位なし）'); $('sQ').previousElementSibling.textContent='反応商 Q'+(R.kunit?'〔'+R.kunit.trim()+'〕':'（単位なし）');
    if(k!=='nh3'&&view==='haber') view='time'; labels(); reset(); }
  function toggle(){ on=!on; syncUI(); }
  function loop(ts){ const dt=Math.min(0.05,(ts-(lastT||ts))/1000); lastT=ts; if(on) step(dt); draw(); if(ts-lastStat>250){ lastStat=ts; syncUI(); } requestAnimationFrame(loop); }
  function toHaber(b){ if(b){ if(rx!=='nh3'){ $('rx').value='nh3'; setRx('nh3'); } view='haber'; } else view='time'; }
  $('go').addEventListener('click',toggle);
  $('reset').addEventListener('click',()=>{ reset(); });
  $('add').addEventListener('click',()=>{ addSp(spI,1); syncUI(); });
  $('rem').addEventListener('click',()=>{ addSp(spI,-1); syncUI(); });
  $('cat').addEventListener('click',()=>{ setCat(!cat); syncUI(); });
  $('hab').addEventListener('click',()=>{ toHaber(view!=='haber'); syncUI(); });
  $('rx').addEventListener('change',e=>{ setRx(e.target.value); });
  $('init').addEventListener('change',e=>{ init=e.target.value; reset(); });
  $('sp').addEventListener('change',e=>{ spI=+e.target.value; });
  $('spd').addEventListener('change',e=>{ speed=+e.target.value; });
  $('temp').addEventListener('input',e=>{ setTemp(+e.target.value); labels(); });
  $('vol').addEventListener('input',e=>{ setVol(+e.target.value); labels(); });
  cv.addEventListener('pointerdown',e=>{ const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr, pxx=px();
    if(x>pxx-14&&x<pxx+48&&y>Y0-8&&y<Y1+8){ drag=true; grab=x-pxx; try{ cv.setPointerCapture(e.pointerId); }catch(_){ } e.preventDefault(); } else toggle(); });
  cv.addEventListener('pointermove',e=>{ if(!drag) return; const p=cpos(cv,e), x=p[0]/dpr; setVol((x-grab-X0)/PXL); });
  const endDrag=()=>{ drag=false; }; cv.addEventListener('pointerup',endDrag); cv.addEventListener('pointercancel',endDrag);
  setRx('n2o4'); draw(); requestAnimationFrame(loop);
  // ---- 確認用 ----
  const adv=sec=>{ let r=sec; while(r>1e-9){ const d=Math.min(0.04,r); step(d); r-=d; } };
  const idx=v=>v===true?spI:typeof v==='number'?(v>=0&&v<R.sp.length?v:-1):R.sp.indexOf(String(v));
  window.__t={ step:function(sec){ adv(+sec||0); draw(); syncUI(); },
    set:function(o){ o=o||{};
      if('rx' in o&&RX[o.rx]){ $('rx').value=o.rx; setRx(o.rx); }
      if('init' in o&&(o.init==='left'||o.init==='right')){ init=o.init; $('init').value=init; reset(); }
      if('temp' in o){ setTemp(+o.temp); $('temp').value=TC; labels(); }
      if('vol' in o) setVol(+o.vol);
      if('cat' in o) setCat(!!o.cat);
      if('speed' in o){ speed=+o.speed||1; $('spd').value=String(speed); }
      if('sp' in o){ const i=idx(o.sp); if(i>=0){ spI=i; $('sp').value=String(i); } }
      if('view' in o) toHaber(o.view==='haber');
      if('on' in o) on=!!o.on;
      if('eq' in o&&o.eq) jumpEq();
      if('add' in o){ const i=idx(o.add); if(i>=0) addSp(i,1); }
      if('rem' in o){ const i=idx(o.rem); if(i>=0) addSp(i,-1); }
      if('step' in o) adv(+o.step||0);
      syncUI(); draw(); },
    get s(){ const c={}, cn={}; R.sp.forEach((k,i)=>{ c[k]=conc(i); cn[k]=cnt(k); }); let tot=0; n.forEach(v=>{ tot+=v; });
      return {rx:rx,init:init,temp:TC,T:T,vol:V,cat:cat,on:on,speed:speed,view:view,sp:R.sp[spI],t:t,K:K,Q:Qof(n,V),eq:isEq(),n:n.slice(),count:cn,conc:c,rateF:rate[0],rateR:rate[1],nF:nF,nR:nR,
        P_kPa:ptot(),parts:parts.length,pending:evs.length,marks:marks.map(m=>m.c.lab),last:last?{type:last.type,dir:last.dir,l2:last.l2,l3:last.l3,done:last.done}:null,frac:tot>0?n[n.length-1]/tot:0}; } };
'''
JS = JS.replace("__TBL_N2O4__", json.dumps(TBL["n2o4"])).replace("__TBL_NH3__", json.dumps(TBL["nh3"])).replace("__TBL_HI__", json.dumps(TBL["hi"]))

K_ROWS = [[F("N₂O₄ ⇄ 2NO₂"), F("ΔH＝＋57 kJ（吸熱）"), "mol/L",
           "<br>".join(F("%d ℃：%s" % (c, sci(kc("n2o4", c)))) for c in (0, 25, 50, 100)), "高温ほど K が大きい"],
          [F("N₂＋3H₂ ⇄ 2NH₃"), F("ΔH＝−92 kJ（発熱）"), "(mol/L)⁻²",
           "<br>".join(F("%d ℃：%s" % (c, sci(kc("nh3", c)))) for c in (300, 400, 500, 600)), "高温ほど K が小さい"],
          [F("H₂＋I₂（気）⇄ 2HI"), F("ΔH＝−9.7 kJ（発熱）"), "なし",
           "<br>".join(F("%d ℃：%s" % (c, sci(kc("hi", c)))) for c in (300, 400, 430, 500)), "高温ほど K が小さい（変化は小さい）"]]
NH3_ROWS = [[F("%d ℃" % c)] + [F("%.0f ％" % (100 * y_nh3(c, p))) for p in (10, 20, 30, 60)] for c in (200, 300, 400, 500, 600, 700)]

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>可逆反応では、正反応（右向き）と逆反応（左向き）が同時に起こっています。時間がたつと正反応と逆反応の速さが等しくなり、それぞれの物質の濃度が変わらなくなります。この状態が<b>化学平衡（平衡状態）</b>です。濃度が一定になっても反応が止まったわけではなく、正反応と逆反応が同じ速さで起こり続けています。このシミュレーターでは、容器の中の分子の動き、濃度と時間のグラフ、正反応・逆反応が起こった回数を同時に見て、そのことを確かめられます。</p>
<p>平衡状態で濃度・圧力・温度を変えると、その変化をやわらげる向きに平衡が移動します（<b>ルシャトリエの原理</b>）。移動の向きは、反応商 Q と平衡定数 K の大小でも判断できます。触媒は、平衡に達するまでの時間を短くしますが、平衡は移動させません。</p>
<p>単元：高等学校「化学」（2）物質の変化と平衡 ア（イ）化学反応と化学平衡 ㋑化学平衡とその移動（可逆反応、化学平衡及び化学平衡の移動）。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：「N₂O₄ ⇄ 2NO₂」を選び、▶ で反応を始めます。グラフが水平になったところで止めずに見せ、「濃度が変わらなくなった。反応は止まったのだろうか」と問いかけます。正反応と逆反応の回数がどちらも増え続けていること、1秒あたりの回数がほぼ同じになっていることを確かめます。「はじめの状態」を右辺の物質だけに変えても、同じ温度・同じ体積なら同じ濃度に落ち着くことも見せられます。</li>
<li><b>展開</b>：平衡状態になってから、物質を加える・取りのぞく、ピストンで体積を変える、温度を変える、触媒を入れる、の順に操作します。操作の前に移動の向きを予想させ、グラフの折れ曲がりと説明の帯（Q と K の大小、移動の向きと理由）で確かめます。N₂O₄ ⇄ 2NO₂ では、容器の色の濃さでも移動がわかります。「H₂＋I₂ ⇄ 2HI」で体積を変え、平衡が移動しない例と比べます。</li>
<li><b>まとめ</b>：「N₂＋3H₂ ⇄ 2NH₃」で「NH₃ の割合のグラフ」に切りかえ、温度と圧力を変えて黄色の点と赤い曲線の動きを見ます。低温・高圧ほどアンモニアの割合が大きいのに、工業的には 400〜600 ℃ で触媒を使う理由を、反応の速さと結びつけて説明させます。</li>
</ul>
<p>生徒への問いの例</p>
<ol>
<li>平衡状態では、正反応と逆反応の回数はどうなっていますか。「反応が止まっている」という説明のどこが正しくないですか。</li>
<li>N₂O₄ ⇄ 2NO₂ の容器を圧縮すると、色は圧縮した直後にどうなり、その後どう変わりますか。それぞれの理由を、濃度と平衡の移動に分けて説明しましょう。</li>
<li>アンモニアの合成で、温度を 500 ℃ から 300 ℃ に下げると、平衡時のアンモニアの割合と、平衡に達するまでの時間はそれぞれどうなりますか。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>可逆反応と化学平衡</h3>
<p>正反応と逆反応のどちらにも進む反応を<b>可逆反応</b>といい、⇄ で表します。反応が始まった直後は反応物の濃度が大きいので正反応が速く、生成物が増えるにつれて逆反応が速くなります。やがて<b>正反応の速さ＝逆反応の速さ</b>になると、見かけ上は反応が止まったように見えます。これが平衡状態です。同じ温度なら、左辺の物質から始めても右辺の物質から始めても、同じ平衡状態に達します。</p>
<h3>平衡定数 K と反応商 Q</h3>
<p>可逆反応 ''' + F("aA ＋ bB ⇄ cC ＋ dD") + ''' が平衡状態にあるとき、濃度の間には次の関係が成り立ちます（化学平衡の法則）。</p>
<p style="text-align:center">''' + F("K ＝ [C]<sup>c</sup>[D]<sup>d</sup> ／ [A]<sup>a</sup>[B]<sup>b</sup>") + '''</p>
<p>K を<b>平衡定数</b>（濃度平衡定数）といい、温度が変わらなければ、はじめの濃度によらず一定です。平衡状態でないときに同じ式で計算した値を<b>反応商 Q</b>といいます。Q と K を比べると、反応がどちらへ進むかがわかります。</p>
''' + T([[F("Q ＜ K"), "生成物（右辺）が足りない", "正反応が進む（右へ）"],
         [F("Q ＝ K"), "平衡状態", "見かけ上、変化しない"],
         [F("Q ＞ K"), "生成物（右辺）が多すぎる", "逆反応が進む（左へ）"]],
        ["Q と K", "状態", "反応の進む向き"]) + '''
<p>このシミュレーターで使っている平衡定数は、次のとおりです。温度を変えると、K そのものが変わることに注目してください。</p>
''' + T(K_ROWS, [F("反応"), F("エンタルピー変化"), F("K の単位"), F("平衡定数 K"), "温度との関係"]) + N(
    "平衡定数は、NIST-JANAF 熱化学表にある各物質の生成反応の平衡定数（log K<sub>f</sub>、100 K ごと）から圧平衡定数 K<sub>p</sub> を求め、理想気体として濃度平衡定数に直した値（K ＝ K<sub>p</sub>(RT)<sup>−Δn</sup>、Δn は右辺と左辺の気体の係数の和の差）です。表にない温度は、log K が絶対温度の逆数（1/T）の一次式になるとして補間しています（ファントホッフの式で、その温度の区間ではエンタルピー変化が一定とみなす<b>近似</b>です）。エンタルピー変化 ΔH は 25 ℃ での値です。H₂＋I₂ ⇄ 2HI の ΔH は資料によって −9〜−10 kJ と書かれ、このシミュレーターの温度範囲（300〜500 ℃）では約 −12 kJ になります。") + '''
<h3>ルシャトリエの原理（平衡の移動）</h3>
<p>平衡状態にある反応で、濃度・圧力・温度などの条件を変えると、<b>その変化をやわらげる向きに平衡が移動</b>し、新しい平衡状態になります。</p>
''' + T([["ある物質の濃度を大きくする", "その物質が減る向き", "N₂ を加える → NH₃ が増える向き（右）"],
         ["ある物質の濃度を小さくする", "その物質が増える向き", "NH₃ を取りのぞく → NH₃ が増える向き（右）"],
         ["圧力を大きくする（体積を小さくする）", "気体の分子の数が減る向き", "N₂＋3H₂ ⇄ 2NH₃ は右（4 → 2）、N₂O₄ ⇄ 2NO₂ は左（2 → 1）"],
         ["圧力を小さくする（体積を大きくする）", "気体の分子の数が増える向き", "N₂O₄ ⇄ 2NO₂ は右（1 → 2）"],
         ["温度を上げる", "吸熱の向き", "N₂O₄ ⇄ 2NO₂（正反応が吸熱）は右、アンモニアの合成（正反応が発熱）は左"],
         ["温度を下げる", "発熱の向き", "アンモニアの合成は右"],
         ["触媒を加える", "移動しない", "正反応も逆反応も同じ割合で速くなる"]],
        ["条件の変化", "平衡が移動する向き", "例"]) + '''
<p><b>濃度</b>：物質を加えたり取りのぞいたりした瞬間に Q が変わります。K は変わらないので、Q が K に戻る向きに反応が進みます。グラフでは、操作した物質の濃度が階段のように変わり、そのあと3つ（2つ）の線がなめらかに動いて新しい水平な線に落ち着きます。</p>
<p><b>圧力（体積）</b>：体積を半分にすると、どの気体の濃度も2倍になります。N₂O₄ ⇄ 2NO₂ では Q ＝ [NO₂]² ／ [N₂O₄] が 2²÷2＝2倍になって Q ＞ K となり、左へ移動します。N₂＋3H₂ ⇄ 2NH₃ では Q が 2²÷（2×2³）＝4分の1になって Q ＜ K となり、右へ移動します。H₂＋I₂ ⇄ 2HI は両辺の気体の分子の数が同じなので、Q が変わらず、平衡は移動しません。</p>
<p>N₂O₄ ⇄ 2NO₂ の入った注射器を圧縮すると、圧縮した直後は NO₂ の濃度が大きくなるので赤かっ色が濃くなります。そのあと平衡が N₂O₄ の側へ移動して少しうすくなりますが、圧縮する前よりは濃いままです。グラフの NO₂ の線でも、同じ動きを確かめられます。</p>
<p><b>温度</b>：濃度や圧力の場合とちがい、<b>温度を変えると平衡定数 K そのものが変わります</b>。正反応が発熱（ΔH ＜ 0）の反応は高温ほど K が小さく、正反応が吸熱（ΔH ＞ 0）の反応は高温ほど K が大きくなります。加熱した直後は Q がまだ変わっていないので、新しい K との大小で移動の向きが決まります。</p>
<p><b>触媒</b>：触媒は活性化エネルギーを小さくして、正反応と逆反応の両方を同じ割合で速くします。K も Q も変わらないので平衡は移動せず、平衡に達するまでの時間が短くなるだけです。</p>
<h3>アンモニアの工業的製法（ハーバー・ボッシュ法）</h3>
<p>''' + F("N₂ ＋ 3H₂ ⇄ 2NH₃　ΔH＝−92 kJ") + ''' は、正反応が発熱で、気体の分子の数が 4 から 2 に減る反応です。ルシャトリエの原理から、<b>低温・高圧ほど</b>平衡時のアンモニアの割合は大きくなります。下の表は、窒素と水素を 1：3 で混ぜたときの、平衡時のアンモニアの割合（体積百分率）です。</p>
''' + T(NH3_ROWS, ["温度", F("10 MPa"), F("20 MPa"), F("30 MPa"), F("60 MPa")]) + N(
    "この表とシミュレーターの「NH₃ の割合のグラフ」は、上の平衡定数を使い、気体を理想気体として計算した値です（10 MPa ＝ 1×10⁷ Pa）。高圧では実際の気体が理想気体からずれるので、実測の割合はこの計算より高めになります。グラフの形（低温・高圧ほど大きい）は教科書の図と同じです。") + '''
<p>しかし、温度が低いと反応がおそく、平衡に達するまでに時間がかかりすぎます。また、圧力を高くするほど、じょうぶな装置と大きなエネルギーが必要になります。そこで工業的には、<b>400〜600 ℃、1×10⁷〜3×10⁷ Pa ほどの高圧</b>で、<b>四酸化三鉄 Fe₃O₄ を主成分とする触媒</b>を使って合成します（条件の数値は教科書によって少し幅があります）。生じたアンモニアは冷やして液体にして取りのぞき、残った窒素と水素をくり返し反応させます。アンモニアを取りのぞくことも、平衡を右へ移動させる操作になっています。</p>
<h3>計算問題の解き方（例）</h3>
<p>430 ℃ で、1.0 L の容器に H₂ と I₂ を 0.015 mol ずつ入れました。平衡定数を K ＝ ''' + sci(K_HI) + ''' として、平衡時の HI の濃度を求めます。反応した H₂ を x〔mol/L〕とすると、平衡時は [H₂] ＝ [I₂] ＝ 0.015 − x、[HI] ＝ 2x なので、</p>
<p style="text-align:center">''' + F("K ＝ (2x)² ／ (0.015 − x)² ＝ %s" % sci(K_HI)) + '''　→　''' + F("2x ／ (0.015 − x) ＝ %.2f" % RT_) + '''　→　''' + F("x ≒ %.4f" % X_HI) + '''</p>
<p>よって [HI] ≒ ''' + ("%.3f" % (2 * X_HI)) + ''' mol/L、[H₂] ＝ [I₂] ≒ ''' + ("%.4f" % (0.015 - X_HI)) + ''' mol/L です。シミュレーターで「H₂＋I₂ ⇄ 2HI」を 430 ℃・1.0 L で動かし、グラフの右端の値と比べてみましょう。</p>
''' + P("平衡状態は「止まっている」のではなく、<b>正反応と逆反応がつり合っている</b>状態です。濃度・圧力を変えると Q が変わり、温度を変えると K が変わります。どちらの場合も、Q ＝ K になる向きに反応が進みます。") + N(
    "<b>このモデルで単純化していること</b>：画面の分子の数や速さは、見やすくするための模式です。粒1個は、N₂O₄ ⇄ 2NO₂ で 0.00025 mol、H₂＋I₂ ⇄ 2HI で 0.0005 mol、N₂＋3H₂ ⇄ 2NH₃ で 0.05 mol を表します。実際の分子の数ははるかに多く、分子の大きさは容器に比べてはるかに小さく、動きもはるかに速いです。濃度・Q・K・全圧の数値は、粒の数からではなく式で計算しています（粒の数は、その計算と反応数回ぶん以内の差におさまるようにしています）。反応の速さ（1秒あたりの回数）と、その温度による変わり方、触媒で 5 倍になるという設定は、平衡に達する様子を見やすくするための仮の値で、実際の反応速度ではありません（実際の N₂O₄ ⇄ 2NO₂ は一瞬で平衡に達し、アンモニアの合成は触媒がないとほとんど進みません）。アンモニアの合成は、実際には触媒の表面でいくつもの段階をへて進みます。N₂ 1個と H₂ 3個が一度に出会う表示は、反応式の係数を表すためのものです。気体はすべて理想気体として扱っています。N₂O₄ は沸点が約 21 ℃ で、低温で強く圧縮すると実際には液体になりますが、ここではすべて気体としています。温度を変えたときの体積の変化は考えず、容器の体積はピストンの位置で決まるものとしています。") + '''

<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「高等学校学習指導要領（平成30年告示）解説 理科編 理数編」化学（2）物質の変化と平衡 ア（イ）化学反応と化学平衡 ㋑化学平衡とその移動（''' + A(MEXT_KOU, "高等学校学習指導要領解説") + '''）</li>
<li>M. W. Chase, Jr., NIST-JANAF Thermochemical Tables, Fourth Edition, J. Phys. Chem. Ref. Data, Monograph 9（1998）。NH₃（気）・NO₂（気）・N₂O₄（気）・HI（気）・I₂（気）の表の標準生成エンタルピーと log K<sub>f</sub> を使用（''' + A(JANAF, "NIST-JANAF Thermochemical Tables") + '''）</li>
<li>高等学校「化学」の教科書（化学反応と化学平衡：可逆反応、化学平衡の法則、ルシャトリエの原理、アンモニアの工業的製法）</li>
</ul>
'''

sim(slug="kagaku-heikou", cat="rika", emoji="⚖️", score=81,
    title="化学平衡とルシャトリエの原理シミュレーター（平衡の移動・平衡定数・アンモニアの合成）",
    title_tag="化学平衡・ルシャトリエの原理のシミュレーター｜濃度・圧力・温度・触媒と平衡の移動、平衡定数 K と反応商 Q（高校化学）",
    meta_desc="容器の中で正反応と逆反応が同時に起こり、濃度が一定になる化学平衡を、分子の動きと濃度−時間のグラフで確かめる無料シミュレーター。濃度・圧力・温度・触媒を変えて、ルシャトリエの原理による平衡の移動と、Q と K の大小を数値で表示。アンモニア合成の温度・圧力と割合のグラフつき。",
    og_title="化学平衡とルシャトリエの原理シミュレーター（平衡の移動・平衡定数）",
    og_desc="正反応と逆反応が同じ速さでつり合う化学平衡を、分子の動きとグラフで。濃度・圧力・温度・触媒を変えると平衡はどちらへ移動する？ Q と K の大小、アンモニア合成のグラフも。",
    card_desc="正反応と逆反応がつり合う化学平衡。濃度・圧力・温度・触媒を変えて、平衡の移動を分子の動きとグラフで。",
    lead="容器の中で分子が飛び回り、正反応と逆反応が同時に起こります。濃度のグラフが水平になっても、反応の回数は増え続けます。濃度・圧力（体積）・温度・触媒を変えて、平衡がどちらへ移動するかを確かめましょう。反応は3種類から選べます。",
    model="化学 化学反応と化学平衡（化学平衡とその移動・ルシャトリエの原理）",
    level="高校（化学）",
    unit="高等学校 化学（2）物質の変化と平衡 ア（ｲ）化学反応と化学平衡 ㋑化学平衡とその移動",
    canvas=canvas(640, 650, light=True),
    controls=select("rx", "反応", [("n2o4", "N₂O₄ ⇄ 2NO₂（吸熱）"), ("nh3", "N₂＋3H₂ ⇄ 2NH₃（発熱）"), ("hi", "H₂＋I₂ ⇄ 2HI（発熱）")])
           + select("init", "はじめの状態", [("left", "左辺の物質だけ"), ("right", "右辺の物質だけ")])
           + select("sp", "加える・取りのぞく物質", [("0", "N₂O₄（8個ずつ）"), ("1", "NO₂（16個ずつ）")])
           + slider("temp", "温度", 0, 100, 25, 5, "{v} ℃")
           + slider("vol", "体積（圧力）", 0.5, 2, 1, 0.1, "{v} L")
           + select("spd", "速さ", [("1", "ふつう"), ("0.4", "ゆっくり"), ("3", "速い（3倍）")]),
    buttons=btn("go", "▶ 反応を始める", True) + btn("add", "＋ 加える") + btn("rem", "− 取りのぞく") + btn("cat", "🧪 触媒を入れる") + btn("hab", "📈 NH₃ の割合のグラフ") + btn("reset", "⏮ はじめから"),
    stats=stats([("sK", "平衡定数 K", False), ("sQ", "反応商 Q", False), ("sDir", "反応の進む向き", True), ("sN", "正反応／逆反応の回数", False), ("sP", "全圧", False), ("sC", "右辺の物質の濃度（mol/L）", False)]),
    legend="左上＝ピストンつきの容器（ピストンの取っ手を左右にドラッグすると体積が変わります）。原子の色：白 H、青 N、赤 O、紫 I。だいだい色の輪＝正反応が起こった場所、水色の輪＝逆反応が起こった場所、緑の輪＝加えた分子。容器の色は NO₂（赤かっ色）や I₂（紫色）の濃度を表します。容器の下の帯の色＝温度（青：低い、赤：高い）。右上＝反応商 Q と平衡定数 K、正反応・逆反応の速さと回数。下＝濃度と時間のグラフ（点線＝条件を変えたとき）。分子の数と速さ、反応の速さは模式です。図をタップすると一時停止・再開できます。",
    article=ARTICLE,
    faqs=[("化学平衡の状態では、反応は止まっているのですか？", "止まっていません。平衡状態では、正反応と逆反応が同じ速さで起こり続けています。生成する量と消費される量が等しいので、それぞれの物質の濃度が変わらず、見かけ上、反応が止まったように見えます。"),
          ("ルシャトリエの原理とは何ですか？", "平衡状態にある反応で、濃度・圧力・温度などの条件を変えると、その変化をやわらげる向きに平衡が移動する、という原理です。たとえば、ある物質を加えるとその物質が減る向きに、圧力を上げると気体の分子の数が減る向きに、温度を上げると吸熱の向きに移動します。"),
          ("H₂＋I₂ ⇄ 2HI は、圧力を変えても平衡が移動しないのはなぜですか？", "左辺（H₂ 1分子＋I₂ 1分子）と右辺（HI 2分子）で、気体の分子の数が同じだからです。体積を変えるとどの物質の濃度も同じ割合で変わり、反応商 Q ＝ [HI]² ／ ([H₂][I₂]) の値が変わらないので、平衡は移動しません。濃度は変わるので、ヨウ素の紫色の濃さは変わります。"),
          ("触媒を加えると、平衡はどうなりますか？", "平衡は移動しません。触媒は活性化エネルギーを小さくして、正反応と逆反応の両方を同じ割合で速くします。平衡定数も変わらないので、平衡時の濃度は同じで、平衡に達するまでの時間だけが短くなります。"),
          ("温度を上げると、平衡定数はどう変わりますか？", "正反応が発熱（ΔH ＜ 0）の反応では、温度を上げると平衡定数 K は小さくなります。正反応が吸熱（ΔH ＞ 0）の反応では、K は大きくなります。たとえばアンモニアの合成（ΔH＝−92 kJ）の K は、400 ℃ で約 %s、500 ℃ で約 %s (mol/L)⁻² です。濃度や圧力を変えても、K は変わりません。" % (sci(kc("nh3", 400)), sci(kc("nh3", 500)))),
          ("アンモニアの合成は低温のほうが有利なのに、400〜600 ℃ で行うのはなぜですか？", "アンモニアの合成は発熱反応なので、平衡時のアンモニアの割合は低温ほど大きくなります。しかし、低温では反応がおそく、平衡に達するまでに時間がかかりすぎます。そこで、反応の速さが十分になる 400〜600 ℃ で、触媒（四酸化三鉄 Fe₃O₄ が主成分）を使い、高圧にしてアンモニアの割合を上げています。")],
    rel=[("hannoushiki", "⚗️", "化学反応式 組み立てシミュレーター"), ("denki-bunkai", "🫧", "水溶液の電気分解シミュレーター"),
         ("joutai-henka", "🧊", "状態変化と粒子のシミュレーター"), ("kagaku-shitsuryou", "🧪", "化学変化と質量のシミュレーター"),
         ("kouso-hannou-sokudo", "⚗️", "酵素の反応速度シミュレーター")],
    js=JS)
