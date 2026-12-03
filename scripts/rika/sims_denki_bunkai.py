# -*- coding: utf-8 -*-
"""理科の授業向けシミュ（2026-12-03）水溶液の電気分解
   denki-bunkai … 中3「化学変化とイオン」（第1分野（6）ア（ア）水溶液とイオン ㋐原子の成り立ちとイオン）
                  中2「化学変化と原子・分子」（第1分野（4）ア（ア）物質の成り立ち ㋐物質の分解：水の電気分解）
   全体図（ビーカー・電極・電源装置・導線）＋電極の表面の拡大図（電子の受けわたし）＋できた物質の確かめ。
   1サイクル＝電子 ne 個ぶん（塩化銅・塩酸は2個、水は4個）。数は 電子＝ne×n で必ずつじつまが合う。"""
from common import canvas, select, slider, btn, stats, T, N, P

SIMS = []
def sim(**kw): SIMS.append(kw)

MEXT_CHU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)
def F(t): return '<span style="white-space:nowrap">%s</span>' % t   # 式は途中で折り返さない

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
  const lerp=(a,b,p)=>a+(b-a)*p, ease=p=>p*p*(3-2*p), hash=i=>{ const v=Math.sin(i*12.9898)*43758.5453; return v-Math.floor(v); };
  function edot(x,y,r){ ctx.fillStyle='#facc15'; ctx.beginPath(); ctx.arc(x,y,r,0,TAU); ctx.fill(); ctx.strokeStyle='#a16207'; ctx.lineWidth=1; ctx.stroke(); }
  // ---- 配置 ----
  const BX0=80, BX1=560, RIM=114, LT=134, LB=362, IB=361, XL=170, XR=470, RT=98, TT=124, TB=308, TW=26, GL=160, PY=392, PH=158, PW=305, SY=556;
  // ---- 水溶液ごとの設定：ne＝1サイクルで動く電子の数、max＝サイクル数、cat/an＝電極で反応する粒と1サイクルの個数 ----
  const SOL={
    cucl2:{nm:'塩化銅水溶液',ion:'CuCl₂ → Cu²⁺ ＋ 2Cl⁻（電離）',ne:2,max:10,tubes:false,cat:['Cu2',1],an:['Cl-',2],init:[['Cu2',10],['Cl-',20]],
      eqC:'Cu²⁺ ＋ 2e⁻ → Cu',eqA:'2Cl⁻ → Cl₂ ＋ 2e⁻',all:'CuCl₂ → Cu ＋ Cl₂',allJ:'塩化銅 → 銅 ＋ 塩素',uC:'銅原子',uA:'塩素分子',mC:1,mA:1,gC:null,gA:'Cl2',rC:0,rA:2.6,tC:'赤い銅が付く',tA:'塩素の泡'},
    hcl:{nm:'うすい塩酸',ion:'HCl → H⁺ ＋ Cl⁻（電離）',ne:2,max:10,tubes:true,cat:['H+',2],an:['Cl-',2],init:[['H+',20],['Cl-',20]],
      eqC:'2H⁺ ＋ 2e⁻ → H₂',eqA:'2Cl⁻ → Cl₂ ＋ 2e⁻',all:'2HCl → H₂ ＋ Cl₂',allJ:'塩化水素 → 水素 ＋ 塩素',uC:'水素分子',uA:'塩素分子',mC:1,mA:1,gC:'H2',gA:'Cl2',rC:2.6,rA:2.6,tC:'水素がたまる',tA:'塩素（水にとける）'},
    water:{nm:'水（水酸化ナトリウムをとかした水）',ion:'NaOH → Na⁺ ＋ OH⁻（電離）',ne:4,max:12,tubes:true,cat:null,an:['OH',4],init:[['Na',12],['OH',12],['W',8]],
      eqC:'4H₂O ＋ 4e⁻ → 2H₂ ＋ 4OH⁻',eqA:'4OH⁻ → O₂ ＋ 2H₂O ＋ 4e⁻',all:'2H₂O → 2H₂ ＋ O₂',allJ:'水 → 水素 ＋ 酸素',uC:'水素分子',uA:'酸素分子',mC:2,mA:1,gC:'H2',gA:'O2',rC:3.2,rA:1.6,tC:'水素がたまる',tA:'酸素がたまる'},
    sugar:{nm:'砂糖水',ion:'砂糖は電離しない（非電解質）',ne:0,max:0,tubes:false,cat:null,an:null,init:[['S',14]],all:'',allJ:'',mC:0,mA:0,gC:null,gA:null,rC:0,rA:0}
  };
  const Q={Cu2:1,'H+':1,Na:1,'Cl-':-1,OH:-1,W:0,S:0};
  let sol='cucl2', S=SOL.cucl2, on=false, V=6, swap=false, speed=1, test=false;
  let t=0, ph=0, n=0, picked=false, fired=false, done=false, ions=[], bub=[], pops=[], fl=[], eoff=0, tNow=0, tt=0, gC=0, gA=0, bC=0, bA=0, Ishow=0, lastT=0, lastStat=0;
  const cx=()=>swap?XR:XL, ax=()=>swap?XL:XR, rodB=()=>S.tubes?300:316;
  const flowing=()=>on&&!done&&S.ne>0, cur=()=>flowing()?V/6:0;
  const dep=()=>sol==='cucl2'?Math.min(6,n*0.6):0;
  const gasY=role=>TT+(role==='C'?gC:gA)*GL;
  function obs(ex){ return S.tubes?[TW+2,TB+2]:[11+(ex===cx()?dep():0),rodB()+2]; }
  function inObs(x,y,r){ return [XL,XR].some(ex=>{ const o=obs(ex); return Math.abs(x-ex)<o[0]+r&&y<o[1]+r; }); }
  function mk(k){ let x,y,i=0; do{ x=rnd(BX0+12,BX1-12); y=rnd(LT+12,IB-10); }while(inObs(x,y,12)&&++i<60); return {k:k,x:x,y:y,vx:rnd(-30,30),vy:rnd(-30,30)}; }
  function reset(){ S=SOL[sol]; t=0; ph=0; n=0; picked=false; fired=false; done=false; ions=[]; bub=[]; pops=[]; fl=[]; gC=0; gA=0; bC=0; bA=0;
    S.init.forEach(a=>{ for(let i=0;i<a[1];i++) ions.push(mk(a[0])); }); syncUI(); }
  // 電極へ向かう粒を選ぶ（陽イオンは陰極へ、陰イオンは陽極へ）
  function pick(){ picked=true;
    const sel=(kind,k,ex,role)=>{ const c=ions.filter(o=>o.k===kind&&!o.tg).sort((a,b)=>Math.abs(a.x-ex)-Math.abs(b.x-ex)).slice(0,k);
      c.forEach((o,i)=>{ o.tg=role; o.sx=o.x; o.sy=o.y;
        if(S.tubes){ o.gx=ex+(i-(k-1)/2)*15; o.gy=TB+11+(i%2)*5; o.my=Math.max(o.y,TB+18); }
        else { const sd=o.x<ex?-1:1; o.gx=ex+sd*(obs(ex)[0]+10); o.gy=clamp(o.y+(i-(k-1)/2)*26,LT+20,rodB()-12); o.my=o.y; } }); };
    if(S.cat) sel(S.cat[0],S.cat[1],cx(),'C'); if(S.an) sel(S.an[0],S.an[1],ax(),'A'); }
  function along(o,p){ const l1=Math.abs(o.my-o.sy), l2=Math.hypot(o.gx-o.sx,o.gy-o.my), d=p*(l1+l2);
    if(d<l1){ o.x=o.sx; o.y=o.sy+(o.my-o.sy)*(d/l1); } else { const q=l2?(d-l1)/l2:1; o.x=o.sx+(o.gx-o.sx)*q; o.y=o.my+(o.gy-o.my)*q; } }
  function spawnB(role){ const kind=role==='C'?S.gC:S.gA; if(!kind) return; const ex=role==='C'?cx():ax(), r=rnd(3,6), sd=Math.random()<0.5?-1:1, rb=rodB();
    const y=S.tubes?rnd(Math.min(rb-8,gasY(role)+16),rb):rnd(LT+50,rb);
    bub.push({x:ex+sd*(10+r+(role==='C'?dep():0)),y:y,r:r,vy:rnd(38,62),role:role,kind:kind,ph:rnd(0,6.28)}); }
  // 電子の受けわたしが起きる瞬間：電子 ne 個ぶんの変化を、陰極と陽極で同時に数える
  function fire(){ fired=true; n++;
    ions.forEach(o=>{ if(o.tg){ o.dead=1; fl.push({x:o.gx,y:o.gy,t:0,c:o.tg==='C'?'#1d4ed8':'#b91c1c'}); } }); ions=ions.filter(o=>!o.dead);
    if(sol==='water'){ const x0=cx(); for(let i=0;i<4;i++) ions.push({k:'OH',x:x0+(i-1.5)*12,y:TB+12+(i%2)*6,vx:rnd(-25,25),vy:rnd(5,25)}); fl.push({x:x0,y:TB+8,t:0,c:'#1d4ed8'}); }
    for(let i=0;i<3;i++){ spawnB('C'); spawnB('A'); } }
  function step(dt){
    tNow+=dt; if(test) tt+=dt;
    const f=flowing(); Ishow+=(cur()-Ishow)*Math.min(1,dt*6);
    if(f){ const ds=dt*speed, I=V/6; t+=ds; eoff+=ds*I*46; ph+=ds*I/S.ne;
      if(!picked&&ph>=0.2) pick();
      if(!fired&&ph>=0.6) fire();
      if(fired||n>0){ bC+=ds*I*S.rC; bA+=ds*I*S.rA; while(bC>1){ bC-=1; spawnB('C'); } while(bA>1){ bA-=1; spawnB('A'); } }
      if(ph>=1){ ph-=1; picked=false; fired=false; if(n>=S.max){ done=true; on=false; ph=0; syncUI(); } } }
    const pm=ease(clamp((ph-0.2)/0.4,0,1));
    ions.forEach(o=>{
      if(o.tg){ along(o,pm); return; }
      o.vx+=rnd(-70,70)*dt; o.vy+=rnd(-70,70)*dt; o.vx=clamp(o.vx,-34,34); o.vy=clamp(o.vy,-34,34);
      const r=10; let dx=0, dy=0; if(f&&Q[o.k]){ const g=Q[o.k]>0?cx():ax(), e2=g===XL?XR:XL, D=26*(V/6)*speed, b2=obs(e2);
        if((e2-o.x)*(g-e2)>0&&o.y<b2[1]+r+4&&Math.abs(o.x-e2)<b2[0]+r+30) dy=D*1.8;   // 反対の電極の外側にいる → 下をくぐる
        else if(S.tubes&&Math.abs(o.x-g)<TW+r+8&&o.y<TB+r+4) dy=D*1.8;                  // 管の口（下）へ回りこむ
        else if(Math.abs(o.x-g)>(S.tubes?8:0)) dx=Math.sign(g-o.x)*D; }
      o.x+=(o.vx+dx)*dt; o.y+=(o.vy+dy)*dt;
      if(o.x<BX0+r){ o.x=BX0+r; o.vx=Math.abs(o.vx); } if(o.x>BX1-r){ o.x=BX1-r; o.vx=-Math.abs(o.vx); }
      if(o.y<LT+r){ o.y=LT+r; o.vy=Math.abs(o.vy); } if(o.y>IB-r){ o.y=IB-r; o.vy=-Math.abs(o.vy); }
      [XL,XR].forEach(ex=>{ const b=obs(ex); if(Math.abs(o.x-ex)<b[0]+r&&o.y<b[1]+r){
        if(o.y>b[1]&&Math.abs(o.x-ex)<b[0]){ o.y=b[1]+r; o.vy=Math.abs(o.vy); }
        else if(o.x<ex){ o.x=ex-b[0]-r; o.vx=-Math.abs(o.vx); } else { o.x=ex+b[0]+r; o.vx=Math.abs(o.vx); } } });
    });
    bub.forEach(b=>{ b.y-=b.vy*dt; b.x+=Math.sin(tNow*6+b.ph)*10*dt; if(b.kind==='Cl2') b.r-=dt*(sol==='hcl'?1.5:0.45);
      if(b.r<0.8) b.dead=1; else if(S.tubes){ if(b.y<gasY(b.role)+b.r) b.dead=1; } else if(b.y<LT+b.r){ b.dead=1; pops.push({x:b.x,y:LT,t:0}); } });
    bub=bub.filter(b=>!b.dead);
    fl.forEach(o=>o.t+=dt); fl=fl.filter(o=>o.t<0.6); pops.forEach(o=>o.t+=dt); pops=pops.filter(o=>o.t<0.4);
    const fC=sol==='water'?2*n/24:sol==='hcl'?n/10:0, fA=sol==='water'?n/24:sol==='hcl'?0.2*n/10:0;
    gC+=(fC-gC)*Math.min(1,dt*2.5); gA+=(fA-gA)*Math.min(1,dt*2.5);
  }
  // ---- 粒の絵 ----
  const PC={Cu2:['#2563eb','#fff','Cu²⁺'],'Cl-':['#16a34a','#fff','Cl⁻'],'H+':['#ec4899','#fff','H⁺'],Na:['#9333ea','#fff','Na⁺'],OH:['#0d9488','#fff','OH⁻'],
    Cu:['#b45309','#fff','Cu'],Cl:['#bef264','#365314','Cl'],H:['#ffffff','#334155','H'],OHn:['#99f6e4','#134e4a','OH'],O:['#ef4444','#fff','O']};
  function pt(k,x,y,r,a){ if(a!==undefined){ if(a<=0.01) return; ctx.globalAlpha=Math.min(1,a); }
    if(k==='W'){ ctx.fillStyle='#fff'; ctx.strokeStyle='#64748b'; ctx.lineWidth=1; [-1,1].forEach(s=>{ ctx.beginPath(); ctx.arc(x+s*r*0.78,y+r*0.62,r*0.48,0,TAU); ctx.fill(); ctx.stroke(); });
      ctx.fillStyle='#7dd3fc'; ctx.strokeStyle='#0284c7'; ctx.beginPath(); ctx.arc(x,y,r*0.9,0,TAU); ctx.fill(); ctx.stroke(); if(r>=10.5) tx('H₂O',x,y+r*0.28,r*0.62,'#0c4a6e','center',true); }
    else if(k==='S'){ ctx.fillStyle='#e7c99a'; ctx.strokeStyle='#92400e'; ctx.lineWidth=1.2; ctx.beginPath(); for(let i=0;i<6;i++){ const an=i*TAU/6; ctx.lineTo(x+Math.cos(an)*r*1.15,y+Math.sin(an)*r*1.15); } ctx.closePath(); ctx.fill(); ctx.stroke(); tx('砂糖',x,y+r*0.3,r*0.72,'#78350f','center',true); }
    else { const c=PC[k], q=(k==='H+'||k==='H')?r*0.82:r; ctx.fillStyle=c[0]; ctx.beginPath(); ctx.arc(x,y,q,0,TAU); ctx.fill(); ctx.strokeStyle=c[1]==='#fff'?'rgba(255,255,255,.9)':'#64748b'; ctx.lineWidth=1.2; ctx.stroke();
      tx(c[2],x,y+q*0.34,q*(c[2].length>2?0.74:0.92),c[1],'center',true); }
    ctx.globalAlpha=1; }
  const MOL={H2:['H','H₂'],Cl2:['Cl','Cl₂'],O2:['O','O₂']};
  function mol2(k,x,y,r){ const m=MOL[k], c=PC[m[0]]; [-1,1].forEach(s=>{ ctx.fillStyle=c[0]; ctx.beginPath(); ctx.arc(x+s*r*0.62,y,r,0,TAU); ctx.fill(); ctx.strokeStyle=c[1]==='#fff'?'rgba(255,255,255,.9)':'#64748b'; ctx.lineWidth=1.2; ctx.stroke(); });
    tx(m[1],x,y+r*0.36,r*1.0,c[1],'center',true); }
  // ---- 全体図 ----
  function liquid(al){ const fr=sol==='cucl2'?0.8*ions.filter(o=>o.k==='Cu2').length/10:0, w=[199,225,246], c=[86,146,246];   // 水の色（うすい水色）に、銅イオンの青を重ねる
    return 'rgb('+w.map((v,i)=>Math.round(lerp(255,lerp(v,c[i],fr),al))).join(',')+')'; }
  function rods(liq){ [XL,XR].forEach(ex=>{ const rb=rodB(), role=ex===cx()?'C':'A', g=role==='C'?gC:gA, out=ex<W/2?-1:1;
      if(S.tubes){ ctx.fillStyle=liq; ctx.fillRect(ex-TW,TT,TW*2,LT-TT);
        if(g>0.003){ ctx.fillStyle='#ffffff'; ctx.fillRect(ex-TW,TT,TW*2,g*GL); if((role==='C'?S.gC:S.gA)==='Cl2'){ ctx.fillStyle='rgba(190,242,100,.5)'; ctx.fillRect(ex-TW,TT,TW*2,g*GL); }
          ctx.strokeStyle='#0369a1'; ctx.lineWidth=1.6; ctx.beginPath(); ctx.moveTo(ex-TW,TT+g*GL); ctx.lineTo(ex+TW,TT+g*GL); ctx.stroke(); } }
      ctx.fillStyle='#374151'; ctx.fillRect(ex-9,RT,18,rb-RT); ctx.fillStyle='rgba(255,255,255,.2)'; ctx.fillRect(ex-6,RT+2,4,rb-RT-4);
      if(S.tubes){ ctx.strokeStyle='#64748b'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(ex-TW,TT); ctx.lineTo(ex-TW,TB); ctx.moveTo(ex+TW,TT); ctx.lineTo(ex+TW,TB); ctx.stroke();
        ctx.lineWidth=1; for(let k=1;k<=10;k++){ const y=TT+k*16; ctx.beginPath(); ctx.moveTo(ex+out*TW,y); ctx.lineTo(ex+out*(TW-(k%5===0?11:6)),y); ctx.stroke(); }
        ctx.fillStyle='#78716c'; rr(ex-TW-3,TT-13,TW*2+6,13,3); ctx.fill(); ctx.fillStyle='#374151'; ctx.fillRect(ex-9,TT-13,18,13); }
      if(sol==='cucl2'&&role==='C'&&n>0){ const d=dep(); ctx.globalAlpha=Math.min(1,0.3+n*0.09); ctx.fillStyle='#b4532a'; rr(ex-9-d,LT+4,18+2*d,rb-LT-4+d,3+d/2); ctx.fill(); ctx.globalAlpha=1;
        ctx.fillStyle='#9a3412'; for(let i=0;i<n*6;i++){ const sd=i%2?1:-1, yy=LT+10+hash(i+1)*(rb-LT-14); ctx.beginPath(); ctx.arc(ex+sd*(9+d),yy,1.6+hash(i+50)*2.4,0,TAU); ctx.fill(); } }
      // 拡大している場所
      const zy=S.tubes?TB-8:250; ctx.setLineDash([4,3]); ctx.strokeStyle='rgba(15,23,42,.55)'; ctx.lineWidth=1.3; ctx.beginPath(); ctx.arc(ex,zy,13,0,TAU); ctx.stroke();
      const pc=ex<W/2?10+PW/2:325+PW/2; ctx.beginPath(); ctx.moveTo(ex-12,zy+5); ctx.lineTo(pc-40,PY); ctx.moveTo(ex+12,zy+5); ctx.lineTo(pc+40,PY); ctx.stroke(); ctx.setLineDash([]);
    }); }
  function wires(){ const I=cur();
    [[XL,245],[XR,395]].forEach(a=>{ const ex=a[0], x0=a[1], isC=ex===cx(), l1=Math.abs(x0-ex), l2=RT-5-46, L=l1+l2;
      ctx.strokeStyle='#334155'; ctx.lineWidth=3; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(x0,46); ctx.lineTo(ex,46); ctx.lineTo(ex,RT); ctx.stroke();
      ctx.fillStyle='#94a3b8'; ctx.fillRect(ex-7,RT-5,14,10);
      if(I>0){ for(let s0=0;s0<L;s0+=21){ let s=(s0+eoff)%L; if(!isC) s=L-s; let x,y; if(s<l1){ x=x0+(ex-x0)*(s/l1); y=46; } else { x=ex; y=46+(s-l1); } edot(x,y,4); }
        const xa=Math.min(x0,ex)+14, xb=Math.max(x0,ex)-10, toRod=ex<x0?[xb,xa]:[xa,xb], e=isC?toRod:[toRod[1],toRod[0]];
        arrow(e[0],33,e[1],33,'#ca8a04',2.5,5); tx('電子 e⁻',(xa+xb)/2,26,10.5,'#a16207','center',true);
        arrow(e[1],60,e[0],60,'#dc2626',2.5,5); tx('電流',(xa+xb)/2,75,10.5,'#dc2626','center',true); }
    });
    // 電源装置
    ctx.fillStyle='#e2e8f0'; ctx.strokeStyle='#334155'; ctx.lineWidth=2; rr(252,8,136,76,8); ctx.fill(); ctx.stroke();
    tx('電源装置',320,22,10.5,'#334155','center',true);
    ctx.fillStyle='#0f172a'; rr(264,28,56,24,4); ctx.fill(); tx(V.toFixed(1)+' V',292,45,13.5,on?'#4ade80':'#64748b','center',true);
    const mx=352, my=60; ctx.fillStyle='#fff'; ctx.strokeStyle='#64748b'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.arc(mx,my,22,Math.PI,0); ctx.closePath(); ctx.fill(); ctx.stroke();
    const ang=Math.PI*(1.12+0.76*clamp(Ishow/2,0,1)); ctx.strokeStyle='#dc2626'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(mx,my-1); ctx.lineTo(mx+Math.cos(ang)*18,my-1+Math.sin(ang)*18); ctx.stroke();
    tx('電流計',mx,73,9.5,'#475569','center',true);
    ctx.fillStyle=on?'#22c55e':'#94a3b8'; ctx.beginPath(); ctx.arc(272,66,5,0,TAU); ctx.fill(); tx(on?'入':'切',281,70,10.5,'#334155','left',true);
    [[252,swap],[388,!swap]].forEach(a=>{ ctx.fillStyle=a[1]?'#dc2626':'#1d4ed8'; ctx.beginPath(); ctx.arc(a[0],46,9,0,TAU); ctx.fill(); ctx.strokeStyle='#fff'; ctx.lineWidth=1.5; ctx.stroke(); tx(a[1]?'＋':'−',a[0],50.5,12,'#fff','center',true); });
  }
  // ---- 電極の表面の拡大図（1サイクルの位相 ph で動く）----
  function zoom(px0,left,role){
    const d=left?1:-1, sx=left?px0+46:px0+PW-46, col=role==='C'?'#1d4ed8':'#b91c1c', X=u=>sx+d*u, Y=v=>PY+v, I=cur();
    ctx.save(); rr(px0,PY,PW,PH,10); ctx.clip();
    ctx.fillStyle=liquid(0.5); ctx.fillRect(px0,PY,PW,PH);
    ctx.fillStyle='#374151'; ctx.fillRect(left?px0:sx,PY,46,PH); ctx.fillStyle='rgba(255,255,255,.14)'; ctx.fillRect(left?px0+5:sx+35,PY,6,PH);
    if(I>0){ const dir=role==='C'?1:-1; for(let k=0;k<7;k++){ const yy=PY+(((k*28+dir*eoff*0.6)%196)+196)%196-18; if(yy>PY+26&&yy<PY+PH-24) edot(X(-25),yy,4.5); } }
    tx('電極',X(-23),PY+15,10,'#e5e7eb','center',true); tx(role==='C'?'e⁻↓':'e⁻↑',X(-23),PY+PH-8,11,I>0?'#fde047':'#9ca3af','center',true);
    const zp=(k,u,v,r,a)=>pt(k,X(u),Y(v),r,a), pa=ease(clamp((ph-0.2)/0.3,0,1)), pe=clamp((ph-0.5)/0.1,0,1), post=fired, pp=clamp((ph-0.6)/0.4,0,1), more=(n<S.max&&!done)||sol==='water';
    const slot=j=>({u:10+Math.floor(j/5)*19,v:40+(j%5)*18});
    const bubble=(k,u,v)=>{ ctx.fillStyle='rgba(255,255,255,.6)'; ctx.strokeStyle='#38bdf8'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.arc(X(u),Y(v),24,0,TAU); ctx.fill(); ctx.stroke(); mol2(k,X(u),Y(v),10); };
    const pairRise=(ak,mk_,a,b,q0)=>{ const mu=(a.u+b.u)/2+8, mv=(a.v+b.v)/2;
      if(q0<0.3){ const q=ease(q0/0.3); zp(ak,lerp(a.u,mu,q),lerp(a.v,mv-8,q),11); zp(ak,lerp(b.u,mu,q),lerp(b.v,mv+8,q),11); }
      else { const q=(q0-0.3)/0.7; bubble(mk_,mu+16*q+d*0,mv-q*(mv+34)); } };
    if(sol==='sugar'){ [[95,48],[185,92],[120,108]].forEach((p,i)=>zp('S',p[0]+7*Math.sin(tNow*1.3+i*2),p[1]+6*Math.cos(tNow*1.1+i*1.7),13)); }
    else {
      const cfg=role==='C'?(sol==='cucl2'?{k:'Cu2',K:1,r:13,us:13}:sol==='hcl'?{k:'H+',K:2,r:12,us:11}:{k:'W',K:4,r:11.5,us:14})
                         :(sol==='water'?{k:'OH',K:4,r:12,us:13}:{k:'Cl-',K:2,r:13,us:14});
      const sv=i=>cfg.K===2?58+i*36:38+i*23, surf=i=>cfg.K===1?{u:slot(n).u+2,v:slot(n).v}:{u:cfg.us,v:sv(i)};
      const far=i=>({u:[150,205,168,218][i%4],v:clamp(surf(i).v+(i%2?8:-8),40,110)}), ju=i=>6*Math.sin(tNow*2.3+i*1.7), jv=i=>5*Math.cos(tNow*1.9+i*2.1);
      const by=role==='C'?(sol==='water'?'Na':'Cl-'):(sol==='cucl2'?'Cu2':sol==='hcl'?'H+':null);
      if(by==='Na'){ zp('Na',232+2*Math.sin(tNow*1.7),66+1.5*Math.cos(tNow*2.1),11); tx('変化しない',X(232),Y(88),9.5,'#6b21a8','center',true); }
      else if(by&&!done){ const q=I>0?((eoff*0.006)%1):0.45; zp(by,lerp(110,290,q),106+4*Math.sin(tNow*1.6),11,0.55); if(I>0) tx(left?'→':'←',X(lerp(110,290,q)+17),Y(110),11,'#64748b','center',true); }
      if(sol==='cucl2'&&role==='C'){ for(let j=0;j<n;j++){ const s=slot(j); zp('Cu',s.u,s.v,9.5); } }
      if(!post){ if(more) for(let i=0;i<cfg.K;i++){ const s=surf(i), f=far(i); zp(cfg.k,lerp(f.u,s.u,pa)+ju(i)*(1-pa),lerp(f.v,s.v,pa)+jv(i)*(1-pa),cfg.r);
          if(pe>0&&pe<1){ const ne1=cfg.k==='Cu2'?2:1; for(let e=0;e<ne1;e++){ const dv=ne1===2?(e?6:-6):0, q=role==='C'?pe:1-pe; edot(X(lerp(-18,s.u,q)),Y(s.v+dv),4.5); } } } }
      else {
        if(pp<0.3){ const s0=role==='C'&&sol==='cucl2'?[slot(n-1)]:Array.from({length:cfg.K},(_,i)=>({u:cfg.us,v:sv(i)}));
          s0.forEach(s=>{ ctx.strokeStyle='#f59e0b'; ctx.globalAlpha=1-pp/0.3; ctx.lineWidth=2.5; ctx.beginPath(); ctx.arc(X(s.u),Y(s.v),12+pp*70,0,TAU); ctx.stroke(); ctx.globalAlpha=1; }); }
        if(role==='C'){
          if(sol==='hcl') pairRise('H','H2',{u:11,v:58},{u:11,v:94},pp);
          if(sol==='water'){ pairRise('H','H2',{u:9,v:38},{u:9,v:61},pp); pairRise('H','H2',{u:9,v:84},{u:9,v:107},pp);
            for(let i=0;i<4;i++) zp('OH',lerp(34,240,ease(pp)),38+i*23+(i-1.5)*4*pp,12,pp<0.6?1:1-(pp-0.6)/0.4); }
        } else {
          if(sol!=='water') pairRise('Cl','Cl2',{u:14,v:58},{u:14,v:94},pp);
          else if(pp<0.3){ const q=ease(pp/0.3); for(let i=0;i<4;i++) zp('OHn',lerp(13,34+(i%2)*20,q),lerp(38+i*23,62+Math.floor(i/2)*24,q),12); }
          else { const q=(pp-0.3)/0.7; bubble('O2',40+14*q,74-q*110); [54,96].forEach(v=>zp('W',lerp(64,240,ease(q)),v,11.5,q<0.6?1:1-(q-0.6)/0.4)); }
        }
        if(more) for(let i=0;i<cfg.K;i++){ const f=far(i); zp(cfg.k,lerp(285,f.u,ease(pp))+ju(i),f.v+jv(i),cfg.r); }
      }
      if(done&&sol!=='water') tx((role==='C'?PC[S.cat[0]][2]:PC[S.an[0]][2])+' がなくなった',X(150),Y(84),12.5,'#475569','center',true);
    }
    ctx.restore();
    ctx.strokeStyle=col; ctx.globalAlpha=0.55; ctx.lineWidth=1.5; rr(px0,PY,PW,PH,10); ctx.stroke(); ctx.globalAlpha=1;
    const zs=sol==='water'?'（拡大・発展）':'（拡大）', ttl=(role==='C'?'陰極の表面'+zs+'電子を受けとる':'陽極の表面'+zs+'電子をわたす');
    const cap=sol==='sugar'?'':role==='C'?(sol==='cucl2'?'Cu²⁺ が電子を2個受けとり、銅原子になって付く':sol==='hcl'?'H⁺ が電子を1個受けとり、2個で水素分子に':'水分子が電子を受けとり、水素と OH⁻ ができる')
      :(sol==='water'?'OH⁻ が電子をわたし、酸素と水ができる':'Cl⁻ が電子を1個わたし、2個で塩素分子に');
    tag(sol==='sugar'?(role==='C'?'陰極の表面（拡大）':'陽極の表面（拡大）'):ttl,X(8),PY+20,11.5,col,null,left?'left':'right');
    const ex_=sol==='sugar'?'イオンがない → 電子の受けわたしは起こらない':(role==='C'?S.eqC:S.eqA);
    if(cap) tag(cap,X(130),PY+PH-27,10.5,'#475569','rgba(255,255,255,.82)','center');
    tx(ex_,X(130),PY+PH-9,sol==='sugar'?11:13.5,'#0f172a','center',true);
  }
  // ---- できた物質の確かめ ----
  function drawTest(px0,role){
    const prod=sol==='cucl2'?(role==='C'?'Cu':'Cl2'):sol==='hcl'?(role==='C'?'H2':'Cl2'):sol==='water'?(role==='C'?'H2':'O2'):null;
    const col=role==='C'?'#1d4ed8':'#b91c1c', nm=role==='C'?'陰極':'陽極', x0=px0, y0=PY, ta=(tt%5)/5, mid=x0+PW/2;
    ctx.fillStyle='#fffbeb'; rr(px0,PY,PW,PH,10); ctx.fill(); ctx.strokeStyle=col; ctx.globalAlpha=0.55; ctx.lineWidth=1.5; ctx.stroke(); ctx.globalAlpha=1;
    if(!prod||n===0){ tx(nm+'側：まだ何もできていません',mid,y0+72,12.5,'#475569','center',true); tx(prod?'先にスイッチを入れて、電流を流しましょう':'砂糖水では変化が起こりません',mid,y0+94,11.5,'#64748b','center',false); return; }
    ctx.save(); rr(px0,PY,PW,PH,10); ctx.clip();
    const tube=()=>{ ctx.fillStyle='#eff6ff'; ctx.fillRect(x0+64,y0+52,36,70); ctx.strokeStyle='#64748b'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(x0+64,y0+50); ctx.lineTo(x0+64,y0+122); ctx.lineTo(x0+100,y0+122); ctx.lineTo(x0+100,y0+50); ctx.stroke(); tx('気体',x0+82,y0+100,10,'#64748b','center',true); };
    const flame=(fx,fy,s)=>{ ctx.fillStyle='#f97316'; ctx.beginPath(); ctx.ellipse(fx,fy-8*s,5.5*s,11*s,0,0,TAU); ctx.fill(); ctx.fillStyle='#fde047'; ctx.beginPath(); ctx.ellipse(fx,fy-5*s,2.8*s,6*s,0,0,TAU); ctx.fill(); };
    let l0='', l1='', l2='';
    if(prod==='H2'){ l0=nm+'側の気体：マッチの火を近づける'; l1='マッチの火を近づけると、ポンと音を立てて燃える'; l2='→ 水素 H₂'; tube();
      const p=ease(clamp(ta/0.35,0,1)), mx=lerp(x0+238,x0+112,p), my=lerp(y0+40,y0+46,p);
      ctx.strokeStyle='#a16207'; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(mx,my); ctx.lineTo(mx+44,my-12); ctx.stroke(); ctx.fillStyle='#7f1d1d'; ctx.beginPath(); ctx.arc(mx,my,3.5,0,TAU); ctx.fill(); flame(mx-1,my-2,1+0.12*Math.sin(tt*28));
      if(ta>=0.35){ const q=clamp((ta-0.35)/0.3,0,1); if(q<1){ ctx.strokeStyle='#f97316'; ctx.globalAlpha=1-q; ctx.lineWidth=3; for(let k=0;k<10;k++){ const an=k*TAU/10; ctx.beginPath(); ctx.moveTo(x0+82+Math.cos(an)*(8+q*16),y0+46+Math.sin(an)*(8+q*16)); ctx.lineTo(x0+82+Math.cos(an)*(15+q*32),y0+46+Math.sin(an)*(15+q*32)); ctx.stroke(); } ctx.globalAlpha=1; }
        ctx.globalAlpha=ta<0.85?1:(1-ta)/0.15; tx('ポン！',x0+190,y0+96,26,'#dc2626','center',true); ctx.globalAlpha=1; } }
    else if(prod==='O2'){ l0=nm+'側の気体：火のついた線香を入れる'; l1='火のついた線香を入れると、炎を出して激しく燃える'; l2='→ 酸素 O₂'; tube();
      const p=ease(clamp(ta/0.4,0,1)), ty=lerp(y0+40,y0+92,p), fxx=x0+82;
      ctx.strokeStyle='#65a30d'; ctx.lineWidth=2.5; ctx.beginPath(); ctx.moveTo(fxx,ty); ctx.lineTo(fxx+10,ty-96); ctx.stroke(); ctx.fillStyle='#dc2626'; ctx.beginPath(); ctx.arc(fxx,ty,3.2,0,TAU); ctx.fill();
      if(ta>0.4){ flame(fxx,ty,(1.25+0.2*Math.sin(tt*30))*clamp((ta-0.4)/0.1,0,1)); tx('炎を出して燃える',x0+200,y0+92,13,'#ea580c','center',true); }
      else { ctx.strokeStyle='rgba(100,116,139,.6)'; ctx.lineWidth=1.5; ctx.beginPath(); for(let k=0;k<12;k++){ ctx.lineTo(fxx-3+Math.sin(tt*4+k*0.9)*3,ty-4-k*2.2); } ctx.stroke(); } }
    else if(prod==='Cl2'){ l0=nm+'側の液：赤インクで色をつけた水に入れる'; l1='赤インクで色をつけた水に入れると、色が消える'; l2='→ 塩素 Cl₂（漂白作用）';
      const fa=ta<0.3?1:ta<0.75?1-(ta-0.3)/0.45:0; ctx.fillStyle='#fff'; ctx.fillRect(x0+48,y0+72,74,50); ctx.fillStyle='rgba(239,68,68,'+(0.06+0.62*fa).toFixed(3)+')'; ctx.fillRect(x0+48,y0+72,74,50);
      ctx.strokeStyle='#64748b'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(x0+48,y0+58); ctx.lineTo(x0+48,y0+122); ctx.lineTo(x0+122,y0+122); ctx.lineTo(x0+122,y0+58); ctx.stroke();
      ctx.fillStyle='#cbd5e1'; ctx.fillRect(x0+81,y0+28,8,22); ctx.fillStyle='#475569'; ctx.beginPath(); ctx.moveTo(x0+81,y0+50); ctx.lineTo(x0+89,y0+50); ctx.lineTo(x0+85,y0+58); ctx.closePath(); ctx.fill();
      if(ta<0.35){ ctx.fillStyle='#bef264'; ctx.strokeStyle='#65a30d'; ctx.lineWidth=1; ctx.beginPath(); ctx.arc(x0+85,y0+60+((ta*8)%1)*12,2.6,0,TAU); ctx.fill(); ctx.stroke(); }
      tx(fa>0.5?'赤い色の水':'色が消えた',x0+205,y0+70,13,fa>0.5?'#dc2626':'#475569','center',true);
      tx('塩素は有毒。においは',x0+205,y0+92,10.5,'#b91c1c','center',true); tx('手であおぐようにしてかぐ',x0+205,y0+106,10.5,'#b91c1c','center',true); }
    else { l0=nm+'に付いた赤い物質：こすってみる'; l1='赤い物質をろ紙にとってこすると、金属光沢が出る'; l2='→ 銅 Cu';
      ctx.fillStyle='#fff'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.ellipse(x0+108,y0+86,72,32,0,0,TAU); ctx.fill(); ctx.stroke();
      const sh=clamp((ta-0.15)/0.4,0,1), g=ctx.createLinearGradient(x0+78,0,x0+138,0); g.addColorStop(0,'#9a3412'); g.addColorStop(0.5,sh>0?'rgb('+Math.round(154+99*sh)+','+Math.round(52+134*sh)+','+Math.round(18+98*sh)+')':'#9a3412'); g.addColorStop(1,'#9a3412');
      ctx.fillStyle=g; ctx.beginPath(); ctx.ellipse(x0+108,y0+88,30,11,0,0,TAU); ctx.fill();
      if(ta<0.7){ const sx_=x0+108+Math.sin(tt*7)*22; ctx.strokeStyle='#94a3b8'; ctx.lineWidth=4; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(sx_+6,y0+82); ctx.lineTo(sx_+50,y0+44); ctx.stroke(); ctx.lineCap='butt'; ctx.fillStyle='#cbd5e1'; ctx.strokeStyle='#64748b'; ctx.lineWidth=1; ctx.beginPath(); ctx.ellipse(sx_,y0+86,9,5,-0.5,0,TAU); ctx.fill(); ctx.stroke(); }
      if(sh>0.5){ [[96,82],[118,90],[106,94]].forEach((p,i)=>{ ctx.globalAlpha=0.5+0.5*Math.sin(tt*9+i*2); tx('✦',x0+p[0],y0+p[1],11,'#fff7ed','center',true); ctx.globalAlpha=1; }); tx('金属光沢',x0+232,y0+90,13,'#b45309','center',true); } }
    ctx.restore();
    tx(l0,x0+12,y0+20,11.5,col,'left',true); tx(l1,mid,y0+136,11,'#334155','center',true); tx(l2,mid,y0+152,12.5,col,'center',true);
  }
  function draw(){
    ctx.clearRect(0,0,W,H); ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H);
    const liq=liquid(1), aX=ax(), cX=cx();
    ctx.fillStyle=liq; ctx.fillRect(BX0,LT,BX1-BX0,LB-LT);
    if(S.gA==='Cl2'&&n>0){ const g=ctx.createRadialGradient(aX,240,8,aX,240,110); g.addColorStop(0,'rgba(190,242,100,'+Math.min(0.42,n*0.045).toFixed(3)+')'); g.addColorStop(1,'rgba(190,242,100,0)'); ctx.fillStyle=g; ctx.fillRect(BX0,LT,BX1-BX0,LB-LT); }
    rods(liq);
    ions.forEach(o=>pt(o.k,o.x,o.y,o.k==='S'?11:10));
    bub.forEach(b=>{ ctx.fillStyle=b.kind==='Cl2'?'rgba(217,249,157,.9)':'rgba(255,255,255,.92)'; ctx.strokeStyle=b.kind==='Cl2'?'#4d7c0f':'#475569'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.arc(b.x,b.y,b.r,0,TAU); ctx.fill(); ctx.stroke(); });
    pops.forEach(p=>{ ctx.strokeStyle='rgba(101,163,13,'+(1-p.t/0.4).toFixed(2)+')'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.ellipse(p.x,p.y,4+p.t*22,2+p.t*6,0,0,TAU); ctx.stroke(); });
    fl.forEach(f=>{ ctx.strokeStyle=f.c; ctx.globalAlpha=1-f.t/0.6; ctx.lineWidth=2.5; ctx.beginPath(); ctx.arc(f.x,f.y,5+f.t*22,0,TAU); ctx.stroke(); ctx.globalAlpha=1; });
    // ビーカー
    ctx.strokeStyle='rgba(30,64,175,.35)'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(BX0,LT); ctx.lineTo(BX1,LT); ctx.stroke();
    ctx.strokeStyle='#475569'; ctx.lineWidth=3; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(BX0-8,RIM-3); ctx.lineTo(BX0-1,RIM+4); ctx.lineTo(BX0-1,LB+1); ctx.lineTo(BX1+1,LB+1); ctx.lineTo(BX1+1,RIM+4); ctx.lineTo(BX1+8,RIM-3); ctx.stroke();
    // 電極の名前・できる物質
    [XL,XR].forEach(ex=>{ const isC=ex===cX, lf=ex<W/2; tag(isC?'陰極（−側）':'陽極（＋側）',lf?ex-36:ex+36,108,12.5,isC?'#1d4ed8':'#b91c1c',null,lf?'right':'left');
      if(n>0&&S.ne>0){ const off=S.tubes?TW+7:16+dep(); tag(isC?S.tC:S.tA,lf?ex+off:ex-off,156,11.5,isC?'#1d4ed8':'#b91c1c',null,lf?'left':'right'); } });
    tag(S.nm+'　'+S.ion,W/2,LB+20,11.5,sol==='cucl2'?'#1e3a8a':'#334155',null,'center');
    wires();
    // 左上：時間と電子の数／右上：凡例
    ctx.fillStyle='#fff'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(8,8,142,78,8); ctx.fill(); ctx.stroke();
    tx('流した時間',16,25,10.5,'#64748b','left',true); tx(t.toFixed(1)+' 秒',16,50,21,'#0f172a','left',true); edot(21,68,4.5); tx('動いた電子 '+(S.ne*n)+' 個',31,72,11.5,'#a16207','left',true);
    ctx.fillStyle='#fff'; ctx.strokeStyle='#cbd5e1'; rr(490,8,142,78,8); ctx.fill(); ctx.stroke();
    edot(504,26,4.5); tx('電子 e⁻ の流れ',516,30,11,'#a16207','left',true); arrow(497,48,512,48,'#dc2626',2.5,4); tx('電流の向き',516,52,11,'#dc2626','left',true); tx('（電子の流れと逆）',498,72,10.5,'#64748b','left',true);
    // 下：拡大図 または 確かめ
    const lr=swap?'A':'C', rr_=swap?'C':'A';
    if(test){ drawTest(10,lr); drawTest(325,rr_); } else { zoom(10,true,lr); zoom(325,false,rr_); }
    // 全体の式と数のつじつま
    ctx.fillStyle='#fff'; ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(10,SY,W-20,52,10); ctx.fill(); ctx.stroke();
    if(S.ne>0){ tx('全体',22,SY+20,11.5,'#475569','left',true); tx(S.all+'　（'+S.allJ+'）',62,SY+20,13.5,'#0f172a','left',true);
      let s2='電子 '+(S.ne*n)+'個 ＝ '+S.uC+' '+(S.mC*n)+'個×'+(S.ne/S.mC)+' ＝ '+S.uA+' '+(S.mA*n)+'個×'+(S.ne/S.mA); if(sol==='water') s2+='　→ 体積の比 水素：酸素 ＝ 2：1';
      tx('数',22,SY+41,11.5,'#475569','left',true); tx(s2,62,SY+41,12,'#a16207','left',true); }
    else { tx('砂糖は水にとけてもイオンに分かれない（非電解質）→ 電流が流れず、電極では何も起こらない。',22,SY+20,12,'#0f172a','left',true); tx('電流が流れる水溶液にとけている物質が「電解質」（塩化銅・塩化水素・水酸化ナトリウムなど）。',22,SY+41,11.5,'#475569','left',true); }
    // 案内
    if(!on&&!done&&n===0) tag('▶「スイッチを入れる」か、図をタップ',W/2,238,14,'#0e7490',null,'center');
    if(on&&S.ne===0) tag('電流は流れない（砂糖は非電解質）',W/2,238,14,'#b91c1c',null,'center');
    if(done) tag(sol==='cucl2'?'Cu²⁺ と Cl⁻ がなくなり、電流が流れなくなった（青色も消えた）':sol==='hcl'?'H⁺ と Cl⁻ がなくなり、電流が流れなくなった':'陰極側の管がいっぱいになった。体積の比は 水素：酸素 ＝ 2：1',W/2,238,12.5,'#b45309',null,'center');
  }
  function syncUI(){ $('go').textContent=on?'⏸ スイッチを切る':(done?'⏮ もう一度':'▶ スイッチを入れる'); $('test').textContent=test?'🔬 拡大図にもどる':'🔍 できた物質を確かめる';
    setStat('sT',t.toFixed(1)+' 秒'); setStat('sE',(S.ne*n)+' 個');
    setStat('sC',S.ne?S.uC+' '+(S.mC*n)+'個':'変化なし'); setStat('sA',S.ne?S.uA+' '+(S.mA*n)+'個':'変化なし');
    const hd='【'+(sol==='water'?'水':S.nm)+'の電気分解】';
    setShare(sol==='sugar'?'【砂糖水】砂糖は非電解質。水にとけてもイオンに分かれないので、電圧をかけても電流が流れない｜シミュラボ'
      :sol==='cucl2'?hd+'陰極に銅（Cu²⁺＋2e⁻→Cu）、陽極に塩素（2Cl⁻→Cl₂＋2e⁻）。電子'+(2*n)+'個で銅原子'+n+'個・塩素分子'+n+'個｜シミュラボ'
      :sol==='hcl'?hd+'陰極に水素（2H⁺＋2e⁻→H₂）、陽極に塩素（2Cl⁻→Cl₂＋2e⁻）。電子'+(2*n)+'個で水素分子'+n+'個・塩素分子'+n+'個｜シミュラボ'
      :hd+'陰極に水素、陽極に酸素（2H₂O→2H₂＋O₂）。水素分子'+(2*n)+'個・酸素分子'+n+'個で、体積の比は2：1｜シミュラボ'); }
  function toggle(){ if(done){ reset(); on=true; } else on=!on; syncUI(); }
  function loop(ts){ const dt=Math.min(0.05,(ts-(lastT||ts))/1000); lastT=ts; step(dt); draw(); if(ts-lastStat>250){ lastStat=ts; syncUI(); } requestAnimationFrame(loop); }
  $('go').addEventListener('click',toggle);
  $('reset').addEventListener('click',()=>{ on=false; reset(); });
  $('swap').addEventListener('click',()=>{ swap=!swap; on=false; reset(); });
  $('test').addEventListener('click',()=>{ test=!test; tt=0; syncUI(); });
  $('sol').addEventListener('change',e=>{ sol=e.target.value; on=false; reset(); });
  $('v').addEventListener('input',e=>{ V=+e.target.value; });
  $('spd').addEventListener('change',e=>{ speed=+e.target.value; });
  cv.addEventListener('pointerdown',toggle);
  V=+$('v').value; reset(); draw(); requestAnimationFrame(loop);
  window.__t = { step:function(sec){ let r=sec; while(r>1e-9){ const d=Math.min(0.04,r); step(d); r-=d; } draw(); syncUI(); },
    set:function(o){ o=o||{}; if('sol' in o&&SOL[o.sol]){ sol=o.sol; $('sol').value=sol; on=false; reset(); } if('swap' in o){ swap=!!o.swap; on=false; reset(); }
      if('v' in o){ V=clamp(+o.v,3,12); $('v').value=V; $('v').dispatchEvent(new Event('input')); } if('speed' in o){ speed=+o.speed; $('spd').value=String(speed); }
      if('on' in o){ if(o.on&&done) reset(); on=!!o.on; } if('test' in o){ test=!!o.test; tt=0; } syncUI(); draw(); },
    get s(){ const c=k=>ions.filter(o=>o.k===k).length; return {sol:sol,on:on,V:V,swap:swap,speed:speed,test:test,t:t,ph:ph,n:n,done:done,electrons:S.ne*n,cathode:S.mC*n,anode:S.mA*n,
      cathodeSide:swap?'right':'left',gasC:gC,gasA:gA,bubbles:bub.length,ions:{Cu2:c('Cu2'),Cl:c('Cl-'),H:c('H+'),Na:c('Na'),OH:c('OH'),W:c('W'),S:c('S')}}; } };
'''

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>電解質の水溶液に電圧をかけて電流を流すと、<b>陽イオンは陰極へ、陰イオンは陽極へ</b>引かれて動き、陰極では電子を受けとり、陽極では電子をわたして、それぞれ決まった物質ができます。これが<b>電気分解</b>です。塩化銅水溶液では陰極に銅が付き、陽極から塩素が発生します。うすい塩酸では水素と塩素、水（水酸化ナトリウムをとかした水）では水素と酸素が 2：1 の体積の比で集まります。砂糖水のような非電解質の水溶液では、イオンがないので電流が流れません。</p>
<p>単元：中学校 第1分野（6）化学変化とイオン「水溶液とイオン（原子の成り立ちとイオン）」（中学3年）、第1分野（4）化学変化と原子・分子「物質の分解（水の電気分解）」（中学2年）。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：まず「砂糖水」と「塩化銅水溶液」でスイッチを入れ、電流計の針と導線の中の電子を比べます。「電流が流れる水溶液と流れない水溶液は、何がちがうのか」を粒のモデルから考えさせます。</li>
<li><b>展開</b>：実験の前後に「塩化銅水溶液」「うすい塩酸」を動かし、下の拡大図で、イオンが電極で電子を受けとる・わたす瞬間を確かめます。「＋−を入れかえる」で、銅が付く電極と塩素が出る電極も入れかわることを見せます。</li>
<li><b>まとめ</b>：「できた物質を確かめる」で確かめ方を整理し、陰極・陽極の変化を式で書きます。中学2年では「水」を選び、管にたまる気体の体積の比と 2H₂O → 2H₂ ＋ O₂ を結びつけます。</li>
</ul>
<p>生徒への問いの例</p>
<ol>
<li>塩化銅水溶液に電流を流し続けると、水溶液の青色がうすくなるのはなぜですか。</li>
<li>電源の＋極と−極を入れかえると、銅が付く電極はどうなりますか。そのことから、銅イオンは＋・−どちらの電気を帯びているといえますか。</li>
<li>うすい塩酸の電気分解では、できる水素分子と塩素分子の数は同じなのに、陽極側に集まる気体が少ないのはなぜですか。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>電解質と非電解質、電離</h3>
<p>水にとかしたときに電流が流れる物質を<b>電解質</b>、流れない物質を<b>非電解質</b>といいます。電解質は、水にとけると陽イオンと陰イオンに分かれます。これを<b>電離</b>といいます。砂糖やエタノールは、水にとけても分子のままでイオンに分かれないので、電流が流れません。</p>
''' + T([[F("塩化銅水溶液"), F("CuCl₂ → Cu²⁺ ＋ 2Cl⁻"), F("赤い銅が付く") + "<br>" + F("Cu²⁺ ＋ 2e⁻ → Cu"), F("塩素が発生") + "<br>" + F("2Cl⁻ → Cl₂ ＋ 2e⁻"), F("CuCl₂ → Cu ＋ Cl₂")],
         [F("うすい塩酸"), F("HCl → H⁺ ＋ Cl⁻"), F("水素が発生") + "<br>" + F("2H⁺ ＋ 2e⁻ → H₂"), F("塩素が発生") + "<br>" + F("2Cl⁻ → Cl₂ ＋ 2e⁻"), F("2HCl → H₂ ＋ Cl₂")],
         [F("水（水酸化ナトリウム") + "<br>" + F("をとかす）"), F("NaOH → Na⁺ ＋ OH⁻"), F("水素が発生"), F("酸素が発生"), F("2H₂O → 2H₂ ＋ O₂")],
         [F("砂糖水"), F("電離しない"), F("変化なし"), F("変化なし"), "—"]],
        [F("水溶液"), F("電離の式"), F("陰極（−側）"), F("陽極（＋側）"), F("全体の化学反応式")]) + '''
<h3>塩化銅水溶液の電気分解</h3>
<p>塩化銅水溶液の中には、銅イオン Cu²⁺ と塩化物イオン Cl⁻ が 1：2 の数の比であります。電圧をかけると、＋の電気を帯びた銅イオンは陰極に引かれ、陰極で電子を2個受けとって銅原子になり、電極に付きます。−の電気を帯びた塩化物イオンは陽極に引かれ、電子を1個わたして塩素原子になり、2個結びついて塩素分子になります。銅イオンが減るので、水溶液の青色はしだいにうすくなります。</p>
<h3>うすい塩酸の電気分解</h3>
<p>塩酸は塩化水素 HCl の水溶液で、水素イオン H⁺ と塩化物イオン Cl⁻ に電離しています。陰極では水素イオンが電子を受けとって水素分子になり、陽極では塩化物イオンが電子をわたして塩素分子になります。できる水素分子と塩素分子の数は同じですが、<b>塩素は水にとけやすい</b>ので、陽極側の管に集まる量は水素より少なくなります。</p>
<h3>水の電気分解（中学2年）</h3>
<p>純粋な水は電流がほとんど流れないので、水酸化ナトリウムを少しとかして電流を流れやすくします。電流を流すと、陰極側に水素、陽極側に酸素が集まり、その体積の比は <b>水素：酸素 ＝ 2：1</b> になります。水分子2個から水素分子2個と酸素分子1個ができること（2H₂O → 2H₂ ＋ O₂）と対応しています。</p>
''' + N("水の電気分解で電極の表面で起こる変化は、高校で学ぶ内容です。水酸化ナトリウム水溶液の場合、陰極では水分子が電子を受けとり（2H₂O ＋ 2e⁻ → H₂ ＋ 2OH⁻）、陽極では水酸化物イオンが電子をわたします（4OH⁻ → O₂ ＋ 2H₂O ＋ 4e⁻）。ナトリウムイオン Na⁺ は陰極に引かれますが、変化しません。拡大図では、電子4個ぶんを1回として表示しています。中学校では、全体の式 2H₂O → 2H₂ ＋ O₂ と体積の比をおさえれば十分です。") + '''
<h3>電子の流れと電流の向き</h3>
<p>電源の−極につないだ電極が<b>陰極</b>、＋極につないだ電極が<b>陽極</b>です。導線の中では、電子が電源の−極から陰極へ、陽極から電源の＋極へ流れます。<b>電流の向きは電子の流れと逆</b>（＋極 → 陽極、陰極 → −極）です。水溶液の中を電子が泳いでいくのではなく、イオンが動くことで電気が運ばれます。</p>
<h3>数のつじつま</h3>
<p>陰極で受けとられる電子の数と、陽極でわたされる電子の数は、いつも同じです。たとえば塩化銅水溶液では、電子20個が動くと、銅原子は 20÷2＝10個、塩素分子も 20÷2＝10個できます。水の電気分解では、電子4個で水素分子2個と酸素分子1個ができるので、分子の数の比も体積の比も 2：1 になります。図の下の「数」の行で確かめられます。</p>
<h3>できた物質の確かめ方</h3>
''' + T([["銅", "陰極に付いた赤い物質をろ紙にとり、薬品さじでこする", "金属光沢が出る"],
         [F("塩素"), "陽極側の液を、赤インクで色をつけた水に入れる。においを手であおぐようにしてかぐ", "赤インクの色が消える（漂白作用）。プールの消毒のようなにおい"],
         ["水素", "陰極側に集まった気体に、マッチの火を近づける", "ポンと音を立てて燃える"],
         ["酸素", "陽極側に集まった気体に、火のついた線香を入れる", "線香が炎を出して激しく燃える"]],
        ["物質", "確かめ方", "結果"]) + P(
    "<b>陽イオン（＋）は陰極へ、陰イオン（−）は陽極へ</b>。陰極では電子を受けとり、陽極では電子をわたします。") + N(
    "<b>実験の安全</b>：塩素は有毒です。窓を開けて換気をよくし、発生した気体を深く吸いこまないようにします。においは手であおぐようにしてかぎます。塩酸や水酸化ナトリウム水溶液が皮膚や衣服についたら、すぐに大量の水で洗い流します。保護眼鏡をかけて実験します。") + N(
    "<b>このモデルで単純化していること</b>：粒の大きさは実際よりはるかに大きく、数ははるかに少なくかいています。水溶液の水分子は、水の電気分解のときに一部だけ表示しています。電圧が大きいほど速く進むようにしていますが、実際の電流の大きさは水溶液の濃さや電極の面積などでも変わり、電圧が小さすぎると電気分解は進みません。イオンがなくなると止まるのはモデル上の表現で、実際には濃さがうすくなるにつれて電流が小さくなっていきます。塩酸の陽極側に集まる塩素の量（水素の約5分の1）は、とけやすさを表すための目安で、測定値ではありません。気体を集める管は簡単な形にしています（学校では、H形ガラス管の電気分解装置や簡易電気分解装置を使います）。「＋−を入れかえる」は、新しい水溶液と電極でやり直す設定です。") + '''

<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」第1分野（6）化学変化とイオン ア（ア）水溶液とイオン、（4）化学変化と原子・分子 ア（ア）物質の成り立ち（''' + A(MEXT_CHU, "中学校学習指導要領解説") + '''）</li>
<li>中学校理科の教科書（第3学年「化学変化とイオン」：電解質と非電解質、塩化銅水溶液・塩酸の電気分解）</li>
<li>中学校理科の教科書（第2学年「化学変化と原子・分子」：水の電気分解）</li>
</ul>
'''

sim(slug="denki-bunkai", cat="rika", emoji="🫧", score=80,
    title="水溶液の電気分解シミュレーター（塩化銅水溶液・塩酸・水の電気分解とイオンの動き）",
    title_tag="電気分解のシミュレーター｜塩化銅水溶液・塩酸・水の電気分解、陰極・陽極の変化とイオン・電子の動き（中2・中3理科）",
    meta_desc="塩化銅水溶液・うすい塩酸・水の電気分解を、イオンと電子の動きで確かめる無料シミュレーター。陽イオンは陰極へ、陰イオンは陽極へ動き、電極で電子を受けとる・わたす瞬間を拡大図で表示。水素と酸素の体積比2：1、砂糖水（非電解質）との比較、気体の確かめ方つき。",
    og_title="水溶液の電気分解シミュレーター（塩化銅水溶液・塩酸・水）",
    og_desc="陽イオンは陰極へ、陰イオンは陽極へ。電極で電子を受けとる・わたす瞬間を拡大図で。銅が付き、塩素の泡が出て、青色がうすくなる。水の電気分解は水素：酸素＝2：1。",
    card_desc="塩化銅水溶液・塩酸・水に電流を流すと、イオンが電極へ動き、銅や気体ができる。電子の受けわたしを拡大図で。",
    lead="ビーカーの水溶液に2本の炭素棒（電極）を入れ、電源装置につないで電流を流します。スイッチを入れると、陽イオンは陰極へ、陰イオンは陽極へ動き、電極の表面で電子を受けとったりわたしたりして、銅や水素、塩素、酸素ができます。水溶液を塩化銅水溶液・うすい塩酸・水（水酸化ナトリウムをとかした水）・砂糖水から選び、電極の＋−を入れかえたり、できた物質の確かめ方を見たりできます。",
    model="中3 水溶液とイオン（電気分解）／中2 水の電気分解",
    level="中学2年・中学3年",
    unit="中学校 第1分野（6）化学変化とイオン ア（ア）水溶液とイオン／第1分野（4）化学変化と原子・分子 ア（ア）物質の成り立ち",
    canvas=canvas(640, 616, light=True),
    controls=select("sol", "水溶液", [("cucl2", "塩化銅水溶液"), ("hcl", "うすい塩酸"), ("water", "水（水酸化ナトリウムをとかした水）"), ("sugar", "砂糖水（非電解質）")])
           + slider("v", "電源の電圧", 3, 12, 6, 1, "{v} V")
           + select("spd", "速さ", [("1", "ふつう"), ("0.5", "ゆっくり"), ("2", "速い")]),
    buttons=btn("go", "▶ スイッチを入れる", True) + btn("swap", "🔁 ＋−を入れかえる") + btn("test", "🔍 できた物質を確かめる") + btn("reset", "⏮ はじめから"),
    stats=stats([("sT", "流した時間", False), ("sE", "動いた電子", True), ("sC", "陰極にできたもの", False), ("sA", "陽極にできたもの", False)]),
    legend="上＝電源装置と導線（黄色のつぶ＝電子 e⁻）。中＝ビーカーと2本の炭素棒（電極）。下＝電極の表面の拡大図。青 Cu²⁺ 銅イオン、緑 Cl⁻ 塩化物イオン、ピンク H⁺ 水素イオン、紫 Na⁺ ナトリウムイオン、青緑 OH⁻ 水酸化物イオン、水色 水分子、茶色の六角形 砂糖の分子。拡大図の茶色 Cu 銅原子、黄緑 Cl₂ 塩素分子、白 H₂ 水素分子、赤 O₂ 酸素分子。粒の大きさと数は、見やすいように変えています。図をタップしてもスイッチを入れたり切ったりできます。",
    article=ARTICLE,
    faqs=[("塩化銅水溶液を電気分解すると、陰極と陽極には何ができますか？", "陰極には赤色の銅が付き、陽極からは塩素が発生します。陰極では銅イオンが電子を受けとり（Cu²⁺ ＋ 2e⁻ → Cu）、陽極では塩化物イオンが電子をわたします（2Cl⁻ → Cl₂ ＋ 2e⁻）。全体の化学反応式は CuCl₂ → Cu ＋ Cl₂ です。"),
          ("陽イオンと陰イオンは、それぞれどちらの電極へ動きますか？", "＋の電気を帯びた陽イオンは陰極（電源の−極につないだ電極）へ、−の電気を帯びた陰イオンは陽極（電源の＋極につないだ電極）へ引かれて動きます。"),
          ("塩化銅水溶液の青色が、電流を流すとうすくなるのはなぜですか？", "水溶液の青色は銅イオン Cu²⁺ によるものです。電気分解が進むと、銅イオンが陰極で銅原子になって電極に付き、水溶液中の銅イオンが減るので、青色がうすくなります。"),
          ("塩酸の電気分解で、陽極側に集まる気体が少ないのはなぜですか？", "陰極では水素、陽極では塩素が発生し、できる分子の数は同じです（2HCl → H₂ ＋ Cl₂）。しかし塩素は水にとけやすいので、発生した塩素の多くが水溶液にとけ、管に集まる量は水素より少なくなります。"),
          ("水の電気分解で、水酸化ナトリウムをとかすのはなぜですか？", "純粋な水は電流がほとんど流れないからです。水酸化ナトリウムを少しとかすと電流が流れやすくなり、水が水素と酸素に分解されます（2H₂O → 2H₂ ＋ O₂）。陰極側に水素、陽極側に酸素が、体積の比 2：1 で集まります。"),
          ("砂糖水に電流が流れないのはなぜですか？", "砂糖は非電解質で、水にとけても分子のままでイオンに分かれない（電離しない）からです。水溶液中に電気を帯びた粒子がないので、電圧をかけても電流が流れません。")],
    rel=[("daniel-denchi", "🔋", "ダニエル電池のシミュレーター"), ("chuwa-ion", "⚗️", "酸・アルカリと中和のシミュレーター"),
         ("denshi-haichi", "⚛️", "原子の構造と電子配置のシミュレーター"), ("hannoushiki", "🧩", "化学反応式 組み立てシミュレーター"), ("denki-kairo", "🔌", "電気回路シミュレーター")],
    js=JS)
