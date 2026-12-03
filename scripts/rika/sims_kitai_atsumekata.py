# -*- coding: utf-8 -*-
"""理科の授業向けシミュ（2026-12-03）気体の発生と集め方・性質
   kitai-atsumekata … 中1「身の回りの物質」（第1分野（2）ア（ア）物質のすがた ㋑気体の発生と性質）
   場面：集める（発生装置＋水上置換・上方置換・下方置換を自分で選ぶ）／確かめる（4つの気体の確かめ方）／
         早見表（性質の表＋集め方の決め方）／アンモニアの噴水実験。
   数値：密度は20℃（理科年表の0℃・1気圧の値を20℃に換算した値＝教科書の表と同じ）、
         水への溶けやすさは20℃で水1cm³に溶ける気体の体積（教科書の表と同じ）。"""
from common import canvas, select, btn, stats, T, N, P

SIMS = []
def sim(**kw): SIMS.append(kw)

MEXT_CHU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm"
KANAGAWA = "https://www.pref.kanagawa.jp/documents/28773/574110.pdf"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)
def F(t): return '<span style="white-space:nowrap">%s</span>' % t

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); const W=cv.width,H=cv.height; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif';
  const TAU=6.2832;
  function tx(t,x,y,size,col,align,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.fillStyle=col; ctx.textAlign=align||'left'; ctx.fillText(t,x,y); ctx.textAlign='left'; }
  function tw(t,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(t).width; }
  function fit(t,x,y,maxW,size,col,align,bold){ let z=size; while(z>7.5&&tw(t,z,bold)>maxW) z-=0.5; tx(t,x,y,z,col,align,bold); }
  function rr(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function box(x,y,w,h,fill,stroke,lw){ ctx.fillStyle=fill||'#fff'; rr(x,y,w,h,9); ctx.fill(); ctx.strokeStyle=stroke||'#cbd5e1'; ctx.lineWidth=lw||1.2; ctx.stroke(); }
  function tag(t,x,y,size,col,bg,align){ const w=tw(t,size,true), x0=align==='right'?x-w:align==='center'?x-w/2:x; ctx.fillStyle=bg||'rgba(255,255,255,0.94)'; rr(x0-5,y-size-2,w+10,size+8,6); ctx.fill(); tx(t,x0,y,size,col,'left',true); }
  function toks(t){ return t.match(/[0-9A-Za-z.,³²%\/]+|[\s\S]/g)||[]; }
  function wrapT(t,x,y,maxW,size,col,lh,bold){ let line=''; toks(t).forEach(k=>{ if(line&&tw(line+k,size,bold)>maxW&&'、。）」・'.indexOf(k)<0){ tx(line,x,y,size,col,'left',bold); y+=lh; line=k; } else line+=k; }); if(line){ tx(line,x,y,size,col,'left',bold); y+=lh; } return y; }
  function line(pts,col,w){ ctx.strokeStyle=col; ctx.lineWidth=w; ctx.lineJoin='round'; ctx.lineCap='round'; ctx.beginPath(); pts.forEach((p,i)=>{ if(i) ctx.lineTo(p[0],p[1]); else ctx.moveTo(p[0],p[1]); }); ctx.stroke(); ctx.lineCap='butt'; }
  function arrow(x1,y1,x2,y2,col,w,z){ const dx=x2-x1, dy=y2-y1, l=Math.hypot(dx,dy); if(l<2) return; const ux=dx/l, uy=dy/l; ctx.strokeStyle=col; ctx.lineWidth=w; ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2-ux*z*1.3,y2-uy*z*1.3); ctx.stroke();
    ctx.fillStyle=col; ctx.beginPath(); ctx.moveTo(x2,y2); ctx.lineTo(x2-ux*z*1.7-uy*z,y2-uy*z*1.7+ux*z); ctx.lineTo(x2-ux*z*1.7+uy*z,y2-uy*z*1.7-ux*z); ctx.closePath(); ctx.fill(); }
  const lerp=(a,b,p)=>a+(b-a)*p, ease=p=>p*p*(3-2*p), hash=i=>{ const v=Math.sin(i*12.9898)*43758.5453; return v-Math.floor(v); };
  // ---------- データ（密度は20℃、溶けやすさは20℃で水1cm³に溶ける体積cm³）----------
  const AIR=1.20;
  const GAS={
    o2:{nm:'酸素',c:'#ef4444',e:'#991b1b',den:1.33,ratio:'1.11',sol:0.031,solS:'0.031',solT:'溶けにくい',gen:'flask',solid:'二酸化マンガン',liq:'うすい過酸化水素水',best:'水上置換法',aq:['—'],how:['水上置換法'],smell:'ない'},
    co2:{nm:'二酸化炭素',c:'#64748b',e:'#1e293b',den:1.84,ratio:'1.53',sol:0.88,solS:'0.88',solT:'少し溶ける',gen:'flask',solid:'石灰石',liq:'うすい塩酸',best:'下方置換法（水上置換法でもよい）',aq:['酸性','（炭酸水）'],how:['下方置換法','水上置換法でもよい'],smell:'ない'},
    h2:{nm:'水素',c:'#22c55e',e:'#166534',den:0.08,ratio:'0.07',sol:0.018,solS:'0.018',solT:'溶けにくい',gen:'flask',solid:'亜鉛',liq:'うすい塩酸',best:'水上置換法',aq:['—'],how:['水上置換法'],smell:'ない'},
    nh3:{nm:'アンモニア',c:'#8b5cf6',e:'#5b21b6',den:0.72,ratio:'0.60',sol:702,solS:'702',solT:'非常に溶けやすい',gen:'tube',solid:'塩化アンモニウム ＋ 水酸化カルシウム',liq:'',best:'上方置換法',aq:['アルカリ性','（アンモニア水）'],how:['上方置換法'],smell:'刺激臭'}
  };
  const ORDER=['o2','co2','h2','nh3'], MORDER=['suijo','joho','kaho'];
  const MET={suijo:'水上置換法',joho:'上方置換法',kaho:'下方置換法'};
  const SCN={collect:1,test:1,table:1,fountain:1};
  // 判定（o＝集められる、d＝たまるが向かない、x＝集められない）と、粒の動かし方
  const RES={o2:{suijo:['o','ok'],kaho:['d','mix'],joho:['x','esc']},
    co2:{suijo:['o','ok2'],kaho:['o','ok'],joho:['x','esc']},
    h2:{suijo:['o','ok'],joho:['d','ok'],kaho:['x','esc']},
    nh3:{suijo:['x','dis'],joho:['o','ok'],kaho:['x','esc']}};
  const WHY={
    o2_suijo:'酸素は水に溶けにくい（20℃で水1cm³に0.031cm³）ので、水と置きかえて集められます。空気が混じらず、たまった量も見えます。',
    o2_kaho:'酸素の密度は空気の1.11倍で、空気との差が小さいため、空気と混じりやすくなります。水に溶けにくい気体は、水上置換法で集めます。',
    o2_joho:'酸素は空気より密度が大きい（空気の1.11倍）ので、下向きの口から出ていきます。',
    co2_suijo:'二酸化炭素は水に少し溶けるだけ（20℃で水1cm³に0.88cm³）なので、水上置換法でも集められます。溶けた分は少なくなりますが、空気は混じりません。',
    co2_kaho:'二酸化炭素は空気より密度が大きい（空気の1.53倍）ので、底からたまって空気を上へおし出します。水に溶けて減ることがなく、多く集めたいときに向いています。',
    co2_joho:'二酸化炭素は空気より密度が大きい（空気の1.53倍）ので、下向きの口から落ちるように出ていきます。',
    h2_suijo:'水素は水に溶けにくい（20℃で水1cm³に0.018cm³）ので、水と置きかえて集められます。空気が混じらず、たまった量も見えます。',
    h2_joho:'水素は空気より密度がずっと小さい（空気の0.07倍）ので上にたまりますが、空気が混じっても見分けられず、たまった量もわかりません。水に溶けにくい気体は、水上置換法で集めます。',
    h2_kaho:'水素は空気より密度がずっと小さい（空気の0.07倍）ので、上向きの口からすぐに逃げていきます。',
    nh3_suijo:'アンモニアは水に非常に溶けやすい（20℃で水1cm³に702cm³）ので、泡は水に溶けてしまいます。水が逆流して、加熱した試験管が割れる危険もあります。',
    nh3_joho:'アンモニアは水に非常に溶けやすく、空気より密度が小さい（空気の0.60倍）ので、口を下に向けたかわいた容器に、上のほうからためます。',
    nh3_kaho:'アンモニアは空気より密度が小さい（空気の0.60倍）ので、上向きの口から逃げていきます。'};
  const GRADE={o:['○ 集められる','#15803d'],d:['△ たまるが、向かない','#b45309'],x:['× 集められない','#b91c1c']};
  const MARK={o:'○',d:'△',x:'×'}, SHORT={o:'○ できる',d:'△ 向かない',x:'× できない'};
  const FL='aaaagaagagag', NV=36, PR=6, RATE=3.4, VX0=440, VX1=550, FT_END=10;
  // ---------- 状態 ----------
  const s={scene:'collect',gas:'o2',method:'suijo',run:false,collect:false,slow:false,tg:0,c:0,em:0,acc:0,inN:0,ng:0,na:0,early:0,lost:0,done:false,grade:'',tt:0,fon:false,ft:0,fdone:false,tried:{}};
  let PA=[], FR=[], BU=[], DI=[], pops=[], fb=[], tNow=0, lastT=0, lastStat=0;
  const G=()=>GAS[s.gas], mode=()=>RES[s.gas][s.method][1];
  function geo(){ const c=s.c, c1=ease(Math.min(1,c*2)), c2=ease(Math.max(0,c*2-1));
    if(s.method==='suijo') return {yc:62,ym:266,sgn:1,tipX:lerp(404,495,ease(c)),tipY:lerp(276,260,ease(c)),post:[[360,126],[360,288]],yb:288,dir:-1};
    if(s.method==='joho') return {yc:62,ym:256,sgn:1,tipX:lerp(404,495,c1),tipY:lerp(264,90,c2),post:[[360,126],[360,292]],yb:292,dir:-1};
    return {yc:298,ym:104,sgn:-1,tipX:lerp(404,495,c1),tipY:lerp(98,274,c2),post:[[250,126],[250,66]],yb:66,dir:1}; }
  function count(){ let g=0,a=0; PA.forEach(p=>{ if(!p.esc){ if(p.k==='g') g++; else a++; } }); s.ng=g; s.na=a; }
  function resetRun(){ s.run=false; s.collect=false; s.tg=0; s.c=0; s.em=0; s.acc=0; s.inN=0; s.early=0; s.lost=0; s.done=false; s.grade=''; PA=[]; FR=[]; BU=[]; DI=[]; pops=[]; fb=[];
    if(s.method!=='suijo'){ const g=geo(), L=Math.abs(g.ym-g.yc); for(let i=0;i<NV;i++) PA.push({k:'a',x:rnd(VX0+12,VX1-12),y:g.yc+g.sgn*rnd(PR+2,L-PR-2),vx:rnd(-20,20),vu:rnd(-20,20)}); }
    count(); }
  function freeP(k,x,y,vx,vy){ FR.push({k:k,x:x,y:y,vx:vx===undefined?rnd(-25,25):vx,vy:vy===undefined?0:vy,t:0}); }
  function overflow(){ const g=geo(), md=mode(), u=p=>(p.y-g.yc)*g.sgn; let live=PA.filter(p=>!p.esc);
    while(live.length>NV){ let cand=md==='mix'?live:live.filter(p=>p.k==='a'); if(!cand.length) cand=live; let o=cand[0]; cand.forEach(p=>{ if(u(p)>u(o)) o=p; });
      PA.splice(PA.indexOf(o),1); if(o.k==='g'&&!s.done) s.lost++; freeP(o.k,o.x,g.ym+g.sgn*5,rnd(-45,45),g.sgn*rnd(25,50)); live=PA.filter(p=>!p.esc); } }
  function emit(){ const g=geo(), k=(s.em<FL.length&&FL[s.em]==='a')?'a':'g', md=mode(); s.em++;
    if(s.method==='suijo'){ BU.push({x:g.tipX+rnd(-2,2),y:g.tipY-5,r:k==='a'?5.5:6,k:k,ph:rnd(0,6.28),dis:k==='g'&&(md==='dis'||(md==='ok2'&&s.em%5===0))}); return; }
    const inside=s.collect&&s.c>=1;
    if(!inside){ freeP(k,g.tipX+rnd(-3,3),g.tipY+g.dir*6,rnd(-25,25),g.dir*30); return; }
    if(k==='a') s.early++; else s.inN++;
    if(k==='g'&&md==='esc'){ PA.push({k:'g',x:g.tipX+rnd(-6,6),y:g.tipY+g.dir*6,vx:rnd(-20,20),vu:0,esc:1}); return; }
    PA.push({k:k,x:g.tipX+rnd(-6,6),y:g.tipY+g.dir*6,vx:rnd(-30,30),vu:rnd(-10,10)}); overflow(); }
  function finish(){ s.done=true; s.run=false; s.grade=RES[s.gas][s.method][0]; s.tried[s.gas+'_'+s.method]=s.grade; count(); syncUI(); }
  function step(dt){ tNow+=dt; const ds=dt*(s.slow?0.45:1);
    if(s.scene==='test'){ s.tt+=ds; return; }
    if(s.scene==='fountain'){ if(s.fon&&!s.fdone){ s.ft+=ds; if(s.ft>=FT_END){ s.ft=FT_END; s.fdone=true; s.fon=false; syncUI(); } } return; }
    if(s.scene!=='collect') return;
    const GG=G(), md=mode(), ratio=+GG.ratio;
    if(s.run&&!s.done){ s.tg+=ds; if(s.collect&&s.c<1) s.c=Math.min(1,s.c+ds*1.5); s.acc+=ds*RATE; while(s.acc>=1){ s.acc-=1; emit(); }
      if(GG.gen==='flask'&&Math.random()<ds*16) fb.push({x:104+rnd(-56,56),y:298,r:rnd(2,4.5),v:rnd(40,70)}); }
    fb.forEach(b=>{ b.y-=b.v*ds; }); fb=fb.filter(b=>b.y>268);
    const g=geo(), L=Math.abs(g.ym-g.yc);
    // 容器の中の粒
    if(s.method==='suijo'){ const n=PA.length, Lg=Math.max(2*PR+4,186*n/NV);
      PA.forEach(p=>{ p.vx+=rnd(-260,260)*ds; p.vu+=rnd(-260,260)*ds; p.vx*=1-1.5*ds; p.vu*=1-1.5*ds; p.vx=clamp(p.vx,-45,45); p.vu=clamp(p.vu,-45,45);
        p.x+=p.vx*ds; let u=p.y-g.yc+p.vu*ds; if(u<PR+2){ u=PR+2; p.vu=Math.abs(p.vu); } if(u>Lg-PR){ u=Lg-PR; p.vu=-Math.abs(p.vu); }
        if(p.x<VX0+5+PR){ p.x=VX0+5+PR; p.vx=Math.abs(p.vx); } if(p.x>VX1-5-PR){ p.x=VX1-5-PR; p.vx=-Math.abs(p.vx); } p.y=g.yc+u; });
    } else { count(); const ub=L*s.ng/NV, vE=28+70*Math.min(1,Math.abs(ratio-1)*1.3);
      PA.forEach(p=>{ let u=(p.y-g.yc)*g.sgn;
        if(p.esc){ p.vu+=(vE-p.vu)*Math.min(1,ds*3); p.vx+=rnd(-200,200)*ds; p.vx=clamp(p.vx,-40,40); u+=p.vu*ds; p.x+=p.vx*ds;
          if(u>L+2){ p.dead=1; if(!s.done) s.lost++; freeP('g',p.x,g.ym+g.sgn*4,p.vx,g.sgn*vE); } }
        else { const J=md==='mix'?620:260; p.vx+=rnd(-J,J)*ds; p.vu+=rnd(-J,J)*ds;
          if(md==='mix'){ p.vu+=(p.k==='g'?-14:6)*ds; } else { if(p.k==='g'&&u>ub+6) p.vu-=240*ds; if(p.k==='a'&&u<ub-6) p.vu+=240*ds; }
          p.vx*=1-1.5*ds; p.vu*=1-1.5*ds; p.vx=clamp(p.vx,-45,45); p.vu=clamp(p.vu,md==='mix'?-90:-60,md==='mix'?90:60); u+=p.vu*ds; p.x+=p.vx*ds;
          if(u<PR+2){ u=PR+2; p.vu=Math.abs(p.vu); } if(u>L-PR){ u=L-PR; p.vu=-Math.abs(p.vu); } }
        if(p.x<VX0+5+PR){ p.x=VX0+5+PR; p.vx=Math.abs(p.vx); } if(p.x>VX1-5-PR){ p.x=VX1-5-PR; p.vx=-Math.abs(p.vx); } p.y=g.yc+g.sgn*u; });
      PA=PA.filter(p=>!p.dead); }
    // 泡（水上置換）
    BU.forEach(b=>{ b.y-=78*ds; b.x+=Math.sin(tNow*7+b.ph)*12*ds; const inB=b.x>VX0+6&&b.x<VX1-6;
      if(b.dis){ b.r-=(md==='dis'?17:7)*ds; if(b.r<1.2){ b.dead=1; if(inB&&!s.done) s.lost++; for(let i=0;i<3;i++) DI.push({x:b.x,y:b.y,vx:rnd(-28,28),vy:rnd(-22,22),t:0}); return; } }
      else if(md==='ok2'&&b.k==='g') b.r=Math.max(4.6,b.r-1.3*ds);
      if(inB){ const yi=g.yc+Math.max(2*PR+4,186*PA.length/NV); if(b.y<=yi+b.r){ b.dead=1; if(PA.length<NV){ PA.push({k:b.k,x:clamp(b.x,VX0+12,VX1-12),y:yi-PR,vx:rnd(-20,20),vu:-10}); if(b.k==='a') s.early++; else s.inN++; } } }
      else if(b.y<=214+b.r){ b.dead=1; pops.push({x:b.x,y:214,t:0}); freeP(b.k,b.x,208,rnd(-20,20),-25); } });
    BU=BU.filter(b=>!b.dead);
    DI.forEach(d=>{ d.t+=ds; d.x+=d.vx*ds; d.y+=d.vy*ds; }); DI=DI.filter(d=>d.t<1.3);
    pops.forEach(o=>o.t+=ds); pops=pops.filter(o=>o.t<0.4);
    FR.forEach(p=>{ p.t+=ds; const by=p.k==='g'?-(1-ratio)*75:0; p.vy+=(by-p.vy)*Math.min(1,ds*2.2); p.vx+=rnd(-70,70)*ds; p.x+=p.vx*ds; p.y+=p.vy*ds; }); FR=FR.filter(p=>p.t<2.4&&p.y>36&&p.y<316);
    count();
    if(s.run&&!s.done){
      if(s.method==='suijo'){ if(md==='dis'){ if(s.lost>=14) finish(); } else if(PA.length>=NV) finish(); }
      else if(md==='esc'){ if(s.lost>=14) finish(); }
      else if(md==='mix'){ if(s.inN>=32) finish(); }
      else if(s.na===0&&s.ng>=NV) finish(); }
  }
  // ---------- 集める場面：絵 ----------
  function dot(k,x,y,r,a){ const GG=G(); ctx.globalAlpha=a===undefined?1:clamp(a,0,1); ctx.beginPath(); ctx.arc(x,y,k==='g'?r:r-1,0,TAU); ctx.fillStyle=k==='g'?GG.c:'#cbd5e1'; ctx.fill(); ctx.strokeStyle=k==='g'?GG.e:'#94a3b8'; ctx.lineWidth=1; ctx.stroke(); ctx.globalAlpha=1; }
  function header(l,r){ fit(l,14,29,r?330:612,12,'#0f172a','left',true); if(r) fit(r,626,29,268,11.5,'#0e7490','right',true); ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(10,40); ctx.lineTo(630,40); ctx.stroke(); }
  function glassTube(pts){ line(pts,'#64748b',6); line(pts,'#e2e8f0',3.4); }
  function drawFlask(){ const GG=G(), on=s.run&&!s.done, X=104, hw=y=>22+50*clamp((y-196)/96,0,1);
    // 液
    ctx.fillStyle='rgba(186,230,253,.75)'; ctx.beginPath(); ctx.moveTo(X-hw(266),266); ctx.lineTo(X-72,292); ctx.lineTo(X-72,304); ctx.lineTo(X+72,304); ctx.lineTo(X+72,292); ctx.lineTo(X+hw(266),266); ctx.closePath(); ctx.fill();
    ctx.strokeStyle='rgba(3,105,161,.5)'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.moveTo(X-hw(266),266); ctx.lineTo(X+hw(266),266); ctx.stroke();
    // 固体
    for(let i=0;i<15;i++){ const x=X-58+i*8.2+hash(i+3)*4, y=300-hash(i+9)*3, r=s.gas==='o2'?2.2+hash(i+20)*1.8:s.gas==='co2'?4+hash(i+20)*3:3+hash(i+20)*2.2;
      ctx.fillStyle=s.gas==='o2'?'#1f2937':s.gas==='co2'?'#d6d3d1':'#94a3b8'; ctx.strokeStyle=s.gas==='o2'?'#030712':s.gas==='co2'?'#78716c':'#475569'; ctx.lineWidth=1; ctx.beginPath(); ctx.arc(x,y-r*0.4,r,0,TAU); ctx.fill(); ctx.stroke(); }
    fb.forEach(b=>{ ctx.fillStyle='rgba(255,255,255,.95)'; ctx.strokeStyle='#475569'; ctx.lineWidth=1; ctx.beginPath(); ctx.arc(b.x,b.y,b.r,0,TAU); ctx.fill(); ctx.stroke(); });
    // フラスコの上の空間の粒（はじめは空気）
    const shown=clamp(Math.floor((s.em-2)/1.4),0,7);
    for(let i=0;i<7;i++){ const px=X-34+i*11.5+4*Math.sin(tNow*2.1+i*1.7), py=222+hash(i+5)*30+4*Math.cos(tNow*1.8+i*2.3); dot(i<shown?'g':'a',px,py,4.5,0.9); }
    // ろうとの足・ガラス管（フラスコの中）
    line([[95,150],[95,190]],'#64748b',5); line([[95,150],[95,190]],'#e2e8f0',2.6);
    if(on){ const q=(tNow*1.8)%1; ctx.fillStyle='#38bdf8'; ctx.beginPath(); ctx.ellipse(95,194+q*70,2.4,3.6,0,0,TAU); ctx.fill(); }
    // フラスコ
    ctx.strokeStyle='#475569'; ctx.lineWidth=2.5; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(X-22,160); ctx.lineTo(X-22,196); ctx.lineTo(X-72,292); ctx.lineTo(X-72,304); ctx.lineTo(X+72,304); ctx.lineTo(X+72,292); ctx.lineTo(X+22,196); ctx.lineTo(X+22,160); ctx.stroke();
    // ゴム栓
    ctx.fillStyle='#b45309'; ctx.beginPath(); ctx.moveTo(X-25,150); ctx.lineTo(X+25,150); ctx.lineTo(X+21,172); ctx.lineTo(X-21,172); ctx.closePath(); ctx.fill();
    // 活栓つきろうと
    line([[95,126],[95,150]],'#64748b',5); line([[95,126],[95,150]],'#e2e8f0',2.6);
    ctx.fillStyle='#475569'; rr(89,134,12,8,2); ctx.fill(); ctx.fillRect(82,137,26,3);
    ctx.save(); ctx.beginPath(); ctx.ellipse(95,104,17,22,0,0,TAU); ctx.clip(); ctx.fillStyle='#fff'; ctx.fillRect(70,78,50,52); const lv=lerp(94,118,clamp(s.tg/14,0,1)); ctx.fillStyle='rgba(125,211,252,.8)'; ctx.fillRect(70,lv,50,130-lv); ctx.restore();
    ctx.strokeStyle='#475569'; ctx.lineWidth=2; ctx.beginPath(); ctx.ellipse(95,104,17,22,0,0,TAU); ctx.stroke(); ctx.fillStyle='#b45309'; rr(89,76,12,8,2); ctx.fill();
    // 名前
    fit(GG.liq,95,68,160,10.5,'#0369a1','center',true);
    ctx.strokeStyle='#64748b'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(158,299); ctx.lineTo(183,296); ctx.stroke(); tx(GG.solid,186,300,10.5,'#334155','left',true);
  }
  function drawTubeGen(){ const on=s.run&&!s.done, ang=Math.atan2(24,156), fd=s.em>=FL.length;
    // スタンド
    ctx.fillStyle='#64748b'; ctx.fillRect(138,182,5,126); rr(108,306,66,7,2); ctx.fill();
    // ガスバーナー
    ctx.fillStyle='#94a3b8'; ctx.fillRect(60,262,14,40); ctx.fillStyle='#475569'; rr(46,300,42,8,3); ctx.fill();
    if(on){ const f=1+0.08*Math.sin(tNow*26); ctx.fillStyle='rgba(59,130,246,.75)'; ctx.beginPath(); ctx.ellipse(67,262-24*f,9,24*f,0,0,TAU); ctx.fill(); ctx.fillStyle='rgba(191,219,254,.95)'; ctx.beginPath(); ctx.ellipse(67,262-13*f,4.5,13*f,0,0,TAU); ctx.fill(); }
    tx(on?'加熱中':'バーナー',82,290,10.5,on?'#1d4ed8':'#475569','left',true);
    // 試験管（口を少し下げる）
    ctx.save(); ctx.translate(40,190); ctx.rotate(ang);
    ctx.fillStyle='rgba(248,250,252,.95)'; ctx.beginPath(); ctx.moveTo(160,-15); ctx.lineTo(14,-15); ctx.quadraticCurveTo(0,-15,0,0); ctx.quadraticCurveTo(0,15,14,15); ctx.lineTo(160,15); ctx.closePath(); ctx.fill();
    ctx.fillStyle='#e2e8f0'; ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(4,6); ctx.lineTo(18,2); ctx.lineTo(40,5); ctx.lineTo(60,1); ctx.lineTo(72,13.5); ctx.lineTo(10,13.5); ctx.closePath(); ctx.fill(); ctx.stroke();
    if(on){ for(let k=0;k<6;k++){ const xx=64+((tNow*42+k*15)%90), yy=-4+4*Math.sin(tNow*3+k*1.9); ctx.globalAlpha=0.85; ctx.beginPath(); ctx.arc(xx,yy,4,0,TAU); const gk=fd||(k%2===0&&s.em>4); ctx.fillStyle=gk?G().c:'#cbd5e1'; ctx.fill(); ctx.strokeStyle=gk?G().e:'#94a3b8'; ctx.stroke(); ctx.globalAlpha=1; } }
    if(s.tg>1.5){ const nd=Math.min(5,Math.floor((s.tg-1.5)/1.6)+1); ctx.fillStyle='#38bdf8'; for(let k=0;k<nd;k++){ ctx.beginPath(); ctx.ellipse(146-k*9,11.5,3.4,2.2,0,0,TAU); ctx.fill(); } }
    ctx.strokeStyle='#475569'; ctx.lineWidth=2.5; ctx.beginPath(); ctx.moveTo(160,-15); ctx.lineTo(14,-15); ctx.quadraticCurveTo(0,-15,0,0); ctx.quadraticCurveTo(0,15,14,15); ctx.lineTo(160,15); ctx.stroke();
    ctx.fillStyle='#b45309'; ctx.beginPath(); ctx.moveTo(150,-17); ctx.lineTo(167,-13); ctx.lineTo(167,13); ctx.lineTo(150,17); ctx.closePath(); ctx.fill();
    ctx.restore();
    ctx.fillStyle='#475569'; rr(134,187,13,38,3); ctx.fill();
    fit(G().solid,110,170,196,10.5,'#334155','center',true);
    tag('口を少し下げる',214,270,10,'#b45309',null,'center'); arrow(212,254,206,234,'#b45309',1.5,4); if(s.tg>1.5) tx('水滴',168,244,9.5,'#0369a1','center',true);
  }
  function routePts(g){ const pre=G().gen==='flask'?[[115,184],[115,126]]:[[200,214.6],[222,217.5],[222,126]]; return pre.concat(g.post,[[g.tipX,g.yb],[g.tipX,g.tipY]]); }
  function drawRoute(g){ const pts=routePts(g); glassTube(pts);
    if(s.run&&!s.done){ let Ls=[], tot=0; for(let i=1;i<pts.length;i++){ const l=Math.hypot(pts[i][0]-pts[i-1][0],pts[i][1]-pts[i-1][1]); Ls.push(l); tot+=l; }
      const fd=s.em>=FL.length; let idx=0; for(let d=(tNow*70)%26; d<tot; d+=26, idx++){ let r=d, i=0; while(i<Ls.length-1&&r>Ls[i]){ r-=Ls[i]; i++; } const q=Ls[i]?r/Ls[i]:0, x=lerp(pts[i][0],pts[i+1][0],q), y=lerp(pts[i][1],pts[i+1][1],q);
        const gk=fd||(s.em>4&&idx%2===0); ctx.fillStyle=gk?G().c:'#94a3b8'; ctx.beginPath(); ctx.arc(x,y,2,0,TAU); ctx.fill(); } } }
  function vesselPath(g){ ctx.beginPath(); ctx.moveTo(VX0,g.ym); ctx.lineTo(VX0,g.yc+g.sgn*12); ctx.quadraticCurveTo(VX0,g.yc,VX0+12,g.yc); ctx.lineTo(VX1-12,g.yc); ctx.quadraticCurveTo(VX1,g.yc,VX1,g.yc+g.sgn*12); ctx.lineTo(VX1,g.ym); }
  function exitBox(){ const GG=G(), fd=s.em>=FL.length, x=228, y=146, w=106, h=84; box(x,y,w,h,'#fff','#cbd5e1');
    tx('いま管から出る気体',x+w/2,y+17,10,'#64748b','center',true);
    const nm=s.em===0?'（まだ出ていない）':s.em<5?'装置の中の空気':fd?GG.nm:'空気と'+GG.nm;
    fit(nm,x+w/2,y+40,w-10,12.5,s.em===0?'#94a3b8':fd?GG.e:'#475569','center',true);
    if(s.em>0&&!s.collect){ const ok=fd; ctx.fillStyle=ok?'#dcfce7':'#fef3c7'; rr(x+8,y+52,w-16,22,6); ctx.fill(); tx(ok?'集めてよい':'まだ集めない',x+w/2,y+67,11,ok?'#15803d':'#b45309','center',true); }
    else if(s.collect) { ctx.fillStyle='#e0f2fe'; rr(x+8,y+52,w-16,22,6); ctx.fill(); tx(s.done?'終わり':'集めている',x+w/2,y+67,11,'#0369a1','center',true); }
    else tx('はじめは空気が出る',x+w/2,y+67,9.5,'#94a3b8','center',false); }
  function panelSol(){ const x0=10,y0=330,w=305,h=116,GG=G(); box(x0,y0,w,h);
    fit('水への溶けやすさ（20℃で水1cm³に溶ける体積）',x0+10,y0+19,w-20,11.5,'#0f172a','left',true);
    ctx.beginPath(); ctx.arc(x0+16,y0+36,5,0,TAU); ctx.fillStyle=GG.c; ctx.fill(); fit(GG.nm+'：'+GG.solS+' cm³ → '+GG.solT,x0+26,y0+40.5,w-36,12.5,GG.e,'left',true);
    const ax=x0+22, aw=w-50, ay=y0+84, X=v=>ax+(Math.log10(v)+2)/5*aw;
    ctx.strokeStyle='#64748b'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(ax-8,ay); ctx.lineTo(ax+aw+8,ay); ctx.stroke();
    ['0.01','0.1','1','10','100','1000'].forEach((t,i)=>{ const x=ax+i*aw/5; ctx.beginPath(); ctx.moveTo(x,ay-3); ctx.lineTo(x,ay+4); ctx.stroke(); tx(t,x,ay+16,9.5,'#64748b','center',false); });
    tx('cm³（目もりは10倍ずつ）',x0+w-10,y0+110,9,'#94a3b8','right',false);
    ORDER.forEach(k=>{ const o=GAS[k], sel=k===s.gas, x=X(o.sol), up=(k==='o2'); ctx.globalAlpha=sel?1:0.55; ctx.beginPath(); ctx.arc(x,ay,sel?7:4.5,0,TAU); ctx.fillStyle=o.c; ctx.fill(); ctx.strokeStyle=o.e; ctx.lineWidth=sel?2:1; ctx.stroke(); ctx.globalAlpha=1;
      tx(o.nm,k==='h2'?x-6:k==='o2'?x+8:x,ay-(up?23:11),9.5,sel?o.e:'#64748b','center',sel); }); }
  function panelDen(){ const x0=325,y0=330,w=305,h=116,GG=G(); box(x0,y0,w,h);
    tx('密度（20℃）',x0+10,y0+19,11.5,'#0f172a','left',true); fit(GG.nm+'は空気の '+GG.ratio+' 倍',x0+w-10,y0+19,190,12,GG.e,'right',true);
    const rows=[['h2',GAS.h2.den],['nh3',GAS.nh3.den],['air',AIR],['o2',GAS.o2.den],['co2',GAS.co2.den]], bx=x0+72, sc=112/2.0;
    rows.forEach((r,i)=>{ const y=y0+33+i*16, o=GAS[r[0]], sel=r[0]===s.gas||r[0]==='air', nm=o?o.nm:'空気';
      tx(nm,bx-6,y+10,10,sel?'#0f172a':'#94a3b8','right',sel); ctx.globalAlpha=sel?1:0.4; ctx.fillStyle=o?o.c:'#94a3b8'; ctx.fillRect(bx,y+1,Math.max(2,r[1]*sc),11); ctx.globalAlpha=1;
      tx(r[1].toFixed(2)+' g/L'+(o?'（'+o.ratio+'倍）':''),bx+r[1]*sc+5,y+10,10,sel?'#0f172a':'#94a3b8','left',sel); });
    ctx.setLineDash([3,3]); ctx.strokeStyle='#475569'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(bx+AIR*sc,y0+33+2*16-2); ctx.lineTo(bx+AIR*sc,y0+h-4); ctx.stroke(); ctx.setLineDash([]); }
  const chipR=i=>[78+i*184,458,176,34];
  function panelVerdict(){ const x0=10,y0=452,w=620,h=140,GG=G(); box(x0,y0,w,h);
    tx('集め方',22,480,11.5,'#475569','left',true);
    MORDER.forEach((m,i)=>{ const r=chipR(i), sel=m===s.method, tr=s.tried[s.gas+'_'+m]; ctx.fillStyle=sel?'#0e7490':'#fff'; rr(r[0],r[1],r[2],r[3],8); ctx.fill(); ctx.strokeStyle=sel?'#0e7490':'#94a3b8'; ctx.lineWidth=1.5; ctx.stroke();
      tx(MET[m]+(tr?'　'+MARK[tr]:''),r[0]+r[2]/2,r[1]+22,13,sel?'#fff':'#334155','center',true); });
    let y=513;
    if(s.done){ const gr=GRADE[s.grade]; tx(gr[0],22,y,14,gr[1],'left',true); const hw=tw(gr[0],14,true);
      tx('（'+GG.nm+' × '+MET[s.method]+'）',22+hw+8,y,11.5,'#475569','left',true); y+=19;
      y=wrapT(WHY[s.gas+'_'+s.method],22,y,596,12,'#0f172a',18,false);
      if(s.early>0) fit('※ はじめの気体（装置の中の空気）も集めたので、空気が混じりました。少し出してから集め始めます。',22,y+1,596,10.5,'#b45309','left',true); }
    else { const fd=s.em>=FL.length, md=mode(); let t;
      if(!s.run&&s.em===0) t='集め方を選んで「気体を発生させる」をおします（図をタップしてもよい）。合っていれば気体がたまり、合っていなければ、逃げたり水に溶けたりします。まず予想してみましょう。';
      else if(!s.run) t='止めています。「続ける」をおすと、つづきから始まります。';
      else if(!s.collect) t=fd?GG.nm+'だけが出てくるようになりました。「集め始める」をおして、管の先を容器に入れます。':'はじめに出てくる気体は、装置の中にあった空気です。まだ集めずに、'+GG.nm+'だけが出てくるまで待ちます。';
      else if(s.method==='suijo') t=md==='dis'?'アンモニアの泡は、水に溶けてすぐに消えてしまいます。':md==='ok2'?'泡の一部は水に溶けますが、多くは集気びんにたまっていきます。':GG.nm+'の泡が水をおしのけて、集気びんの上からたまっていきます。';
      else if(md==='esc') t=s.method==='joho'?GG.nm+'は空気より密度が大きいので、下向きの口から出ていきます。':GG.nm+'は空気より密度が小さいので、上向きの口から逃げていきます。';
      else if(md==='mix') t=GG.nm+'は底のほうにたまりますが、空気との密度の差が小さく、空気と混じり合っています。';
      else t=s.method==='joho'?GG.nm+'は空気より密度が小さいので上にたまり、空気を下の口からおし出します。':GG.nm+'は空気より密度が大きいので底からたまり、空気を上の口からおし出します。';
      wrapT(t,22,y+4,596,13,'#0f172a',21,false); } }
  function drawCollect(){ const GG=G(), g=geo(), md=mode();
    header('① 発生：'+GG.solid+(GG.liq?' ＋ '+GG.liq:'（加熱）')+' → '+GG.nm,'② 集める：'+MET[s.method]+'（容器の中 気体'+s.ng+'・空気'+s.na+'）');
    if(GG.gen==='flask') drawFlask(); else drawTubeGen();
    ctx.save(); ctx.beginPath(); ctx.rect(0,41,W,270); ctx.clip();
    if(s.method==='suijo'){ const Lg=PA.length?Math.max(2*PR+4,186*PA.length/NV):0;
      ctx.fillStyle='rgba(186,230,253,.8)'; ctx.fillRect(342,214,282,91);
      ctx.fillStyle='#bae6fd'; ctx.fillRect(VX0+2,g.yc+2,VX1-VX0-4,g.ym-g.yc-2);
      if(Lg>0){ ctx.fillStyle='#fff'; ctx.fillRect(VX0+2,g.yc+2,VX1-VX0-4,Lg); ctx.strokeStyle='#0369a1'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(VX0+2,g.yc+2+Lg); ctx.lineTo(VX1-2,g.yc+2+Lg); ctx.stroke(); }
      ctx.strokeStyle='rgba(3,105,161,.55)'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(342,214); ctx.lineTo(VX0,214); ctx.moveTo(VX1,214); ctx.lineTo(624,214); ctx.stroke();
      ctx.strokeStyle='#475569'; ctx.lineWidth=3; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(340,198); ctx.lineTo(340,306); ctx.lineTo(626,306); ctx.lineTo(626,198); ctx.stroke();
      tx('水',604,298,11,'#0369a1','center',true);
    } else { ctx.fillStyle='#fff'; vesselPath(g); ctx.closePath(); ctx.fill();
      if(s.method==='kaho'){ ctx.strokeStyle='#94a3b8'; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(420,302); ctx.lineTo(628,302); ctx.stroke(); }
      else { ctx.fillStyle='#64748b'; ctx.fillRect(616,56,5,250); rr(586,304,44,7,2); ctx.fill(); ctx.fillStyle='#475569'; ctx.fillRect(VX1,146,68,6); } }
    PA.forEach(p=>dot(p.k,p.x,p.y,PR));
    DI.forEach(d=>dot('g',d.x,d.y,3,0.7*(1-d.t/1.3)));
    BU.forEach(b=>{ ctx.fillStyle='rgba(255,255,255,.92)'; ctx.strokeStyle=b.k==='g'?GG.e:'#64748b'; ctx.lineWidth=1.4; ctx.beginPath(); ctx.arc(b.x,b.y,Math.max(0.5,b.r),0,TAU); ctx.fill(); ctx.stroke(); if(b.r>3){ ctx.fillStyle=b.k==='g'?GG.c:'#cbd5e1'; ctx.beginPath(); ctx.arc(b.x,b.y,b.r*0.45,0,TAU); ctx.fill(); } });
    pops.forEach(p=>{ ctx.strokeStyle='rgba(3,105,161,'+(1-p.t/0.4).toFixed(2)+')'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.ellipse(p.x,p.y,4+p.t*22,2+p.t*6,0,0,TAU); ctx.stroke(); });
    drawRoute(g);
    ctx.strokeStyle='#475569'; ctx.lineWidth=2.5; ctx.lineJoin='round'; vesselPath(g); ctx.stroke(); ctx.beginPath(); ctx.moveTo(VX0-5,g.ym); ctx.lineTo(VX0+1,g.ym); ctx.moveTo(VX1-1,g.ym); ctx.lineTo(VX1+5,g.ym); ctx.stroke();
    FR.forEach(p=>dot(p.k,p.x,p.y,PR-1,1-p.t/2.4));
    ctx.restore();
    // 名前
    if(s.method==='suijo'){ tx('集気びん',590,84,10.5,'#334155','center',true); tx('はじめに水で',590,100,9.5,'#64748b','center',false); tx('満たしておく',590,113,9.5,'#64748b','center',false); }
    else if(s.method==='joho'){ tx('かわいた',584,84,10.5,'#334155','center',true); tx('容器',584,98,10.5,'#334155','center',true); tx('口は下向き',590,274,10.5,'#0e7490','center',true); }
    else { tx('集気びん',590,150,10.5,'#334155','center',true); tx('口は上向き',590,116,10.5,'#0e7490','center',true); }
    if(s.done&&s.grade){ const gr=GRADE[s.grade]; tag(MARK[s.grade],VX0-22,g.sgn>0?g.yc+26:g.yc-8,22,gr[1],null,'center'); }
    if(s.collect&&s.c>=1&&(s.run||s.done)){ if(md==='dis') tag('泡が水に溶けて消える',495,206,11,'#b91c1c',null,'center'); else if(md==='esc') tag(s.method==='joho'?'下へ出る':'上へ逃げる',s.method==='joho'?400:590,s.method==='joho'?246:92,11,'#b91c1c',null,'center'); else if(md==='mix') tag('空気と混じる',590,178,11,'#b45309',null,'center'); }
    if(s.run&&!s.collect&&s.em>=FL.length){ const q=(tNow*1.4)%1; ctx.strokeStyle='rgba(14,116,144,'+(1-q).toFixed(2)+')'; ctx.lineWidth=2.5; ctx.beginPath(); ctx.arc(g.tipX,g.tipY,8+q*16,0,TAU); ctx.stroke(); }
    exitBox();
    // 凡例
    ctx.beginPath(); ctx.arc(20,319,5,0,TAU); ctx.fillStyle=GG.c; ctx.fill(); ctx.strokeStyle=GG.e; ctx.lineWidth=1; ctx.stroke(); tx(GG.nm+'の粒',29,323,10,'#334155','left',true);
    const lx=34+tw(GG.nm+'の粒',10,true)+12; ctx.beginPath(); ctx.arc(lx,319,4.2,0,TAU); ctx.fillStyle='#cbd5e1'; ctx.fill(); ctx.strokeStyle='#94a3b8'; ctx.stroke(); tx('空気の粒',lx+9,323,10,'#334155','left',true);
    tx('粒の大きさと数は見やすく変えています',626,323,9.5,'#94a3b8','right',false);
    panelSol(); panelDen(); panelVerdict();
  }
  // ---------- 確かめる ----------
  const TESTS={
    o2:{how:'酸素を集めた集気びんに、火のついた線香を入れる。',res:'線香が炎を出して激しく燃える。',mean:'酸素には、ものを燃やすはたらきがある。酸素そのものは燃えない。',short:'火のついた線香 → 炎を出して激しく燃える',prop:'色もにおいもない。空気中に体積で約21％ふくまれる。'},
    co2:{how:'二酸化炭素を集めた集気びんに石灰水を入れ、ふたをしてよくふる。',res:'石灰水が白くにごる。',mean:'火のついた線香を入れると、火は消える。水に少し溶け、水溶液（炭酸水）は酸性を示す。',short:'石灰水を入れてふる → 白くにごる',prop:'色もにおいもない。空気より密度が大きい。'},
    h2:{how:'水素を集めた試験管の口に、マッチの火を近づける。',res:'ポンと音を立てて燃える。',mean:'水素が燃えると水ができる（試験管の内側がくもる）。水素は、物質の中でいちばん密度が小さい。',short:'マッチの火を近づける → ポンと音を立てて燃える',prop:'色もにおいもない。いちばん密度が小さい気体。'},
    nh3:{how:'水でぬらした赤色リトマス紙を、試験管の口に近づける。においは、手であおぐようにしてかぐ。',res:'赤色リトマス紙が青色に変わる。鼻をさすような刺激臭がある。',mean:'アンモニアは水に溶けるとアルカリ性を示す。有毒なので、直接かいだり深く吸いこんだりしない。',short:'ぬらした赤色リトマス紙 → 青色に変わる',prop:'色はないが、特有の刺激臭がある。有毒。'}};
  function flame(fx,fy,z){ ctx.fillStyle='#f97316'; ctx.beginPath(); ctx.ellipse(fx,fy-8*z,5.5*z,11*z,0,0,TAU); ctx.fill(); ctx.fillStyle='#fde047'; ctx.beginPath(); ctx.ellipse(fx,fy-5*z,2.8*z,6*z,0,0,TAU); ctx.fill(); }
  function jar(xc,y0,y1,hw,fill){ ctx.fillStyle=fill||'#fff'; ctx.fillRect(xc-hw,y0,hw*2,y1-y0); }
  function jarLine(xc,y0,y1,hw){ ctx.strokeStyle='#475569'; ctx.lineWidth=2.5; ctx.lineJoin='round'; ctx.beginPath(); ctx.moveTo(xc-hw-5,y0); ctx.lineTo(xc-hw,y0); ctx.lineTo(xc-hw,y1-8); ctx.quadraticCurveTo(xc-hw,y1,xc-hw+8,y1); ctx.lineTo(xc+hw-8,y1); ctx.quadraticCurveTo(xc+hw,y1,xc+hw,y1-8); ctx.lineTo(xc+hw,y0); ctx.lineTo(xc+hw+5,y0); ctx.stroke(); }
  function gasDots(k,xc,y0,y1,hw,n){ const o=GAS[k]; for(let i=0;i<n;i++){ const x=xc+(hash(i*3+1)*2-1)*(hw-9)+3*Math.sin(tNow*2+i*1.3), y=lerp(y0+10,y1-10,hash(i*7+2))+3*Math.cos(tNow*1.7+i*2.1); ctx.globalAlpha=0.8; ctx.beginPath(); ctx.arc(x,y,5,0,TAU); ctx.fillStyle=o.c; ctx.fill(); ctx.strokeStyle=o.e; ctx.lineWidth=1; ctx.stroke(); ctx.globalAlpha=1; } }
  function drawTest(){ const k=s.gas, GG=G(), T=TESTS[k], ta=(s.tt%7)/7;
    header('確かめる：'+GG.nm+'の性質','下のカードをタップすると、気体を切りかえます');
    box(10,48,620,280,'#fffbeb','#fcd34d');
    ctx.save(); ctx.beginPath(); ctx.rect(12,50,300,276); ctx.clip();
    if(k==='o2'){ const xc=150, y0=150, y1=304, hw=50; jar(xc,y0,y1,hw); gasDots(k,xc,y0,y1,hw,12); jarLine(xc,y0,y1,hw);
      ctx.strokeStyle='#94a3b8'; ctx.lineWidth=4; ctx.beginPath(); ctx.moveTo(xc+14,y0-4); ctx.lineTo(xc+hw+34,y0-4); ctx.stroke(); tx('ふた',xc+hw+40,y0,10,'#64748b','left',false);
      const p=ease(clamp(ta/0.3,0,1)), ty=lerp(104,226,p), fx=xc-12, burn=ta>=0.3&&ta<0.9, inJar=ty>y0+6;
      ctx.strokeStyle='#4d7c0f'; ctx.lineWidth=2.6; ctx.beginPath(); ctx.moveTo(fx,ty); ctx.lineTo(fx+12,ty-134); ctx.stroke();
      if(burn){ const gl=ctx.createRadialGradient(fx,ty-8,2,fx,ty-8,46); gl.addColorStop(0,'rgba(253,224,71,.75)'); gl.addColorStop(1,'rgba(253,224,71,0)'); ctx.fillStyle=gl; ctx.beginPath(); ctx.arc(fx,ty-8,46,0,TAU); ctx.fill(); flame(fx,ty,(1.7+0.25*Math.sin(s.tt*30))*clamp((ta-0.3)/0.08,0,1)); tag('炎を出して激しく燃える',xc,y0-44,12.5,'#c2410c',null,'center'); }
      else { ctx.fillStyle='#dc2626'; ctx.beginPath(); ctx.arc(fx,ty,3.4,0,TAU); ctx.fill(); ctx.strokeStyle='rgba(100,116,139,.6)'; ctx.lineWidth=1.5; ctx.beginPath(); for(let i=0;i<12;i++) ctx.lineTo(fx-3+Math.sin(s.tt*4+i*0.9)*3,ty-5-i*2.4); ctx.stroke(); tag(inJar?'酸素の中へ':'火のついた線香',xc,y0-44,12.5,'#475569',null,'center'); } }
    else if(k==='co2'){ const sh=ta>=0.22&&ta<0.6, dx=sh?Math.sin(s.tt*24)*7:0, xc=150+dx, y0=150, y1=304, hw=50, lv=32*clamp(ta/0.18,0,1), wq=clamp((ta-0.26)/0.3,0,1);
      jar(xc,y0,y1,hw); gasDots(k,xc,y0,y1-lv,hw,10);
      if(lv>0){ const c=Math.round(lerp(214,255,wq)); ctx.fillStyle='rgb('+Math.round(lerp(207,250,wq))+','+Math.round(lerp(232,250,wq))+','+c+')'; ctx.beginPath(); ctx.moveTo(xc-hw,y1-lv+(sh?Math.sin(s.tt*24)*4:0)); ctx.lineTo(xc+hw,y1-lv-(sh?Math.sin(s.tt*24)*4:0)); ctx.lineTo(xc+hw,y1); ctx.lineTo(xc-hw,y1); ctx.closePath(); ctx.fill();
        if(wq>0){ ctx.fillStyle='rgba(148,163,184,'+(0.75*wq).toFixed(2)+')'; for(let i=0;i<22;i++){ ctx.beginPath(); ctx.arc(xc-hw+8+hash(i+2)*(hw*2-16),y1-4-hash(i+31)*(lv-8),1.6,0,TAU); ctx.fill(); } } }
      jarLine(xc,y0,y1,hw);
      if(ta<0.2){ ctx.fillStyle='#cbd5e1'; ctx.fillRect(xc+16,y0-70,9,46); ctx.fillStyle='#475569'; ctx.beginPath(); ctx.moveTo(xc+16,y0-24); ctx.lineTo(xc+25,y0-24); ctx.lineTo(xc+20.5,y0-12); ctx.closePath(); ctx.fill(); ctx.fillStyle='#7dd3fc'; ctx.beginPath(); ctx.ellipse(xc+20.5,y0-8+((ta*9)%1)*120,2.6,4,0,0,TAU); ctx.fill(); }
      else { ctx.strokeStyle='#94a3b8'; ctx.lineWidth=4; ctx.beginPath(); ctx.moveTo(xc-hw-8,y0-4); ctx.lineTo(xc+hw+8,y0-4); ctx.stroke(); }
      tag(ta<0.2?'石灰水を入れる':wq<0.7?'ふたをして、よくふる':'石灰水が白くにごる',150,y0-44,12.5,wq>=0.7?'#1e293b':'#475569',null,'center'); }
    else if(k==='h2'){ const xc=120, y0=150, y1=300, hw=19; jar(xc,y0,y1,hw); const burned=ta>=0.35; if(!burned) gasDots(k,xc,y0,y1,hw,6);
      if(burned){ ctx.fillStyle='rgba(56,189,248,.8)'; for(let i=0;i<9;i++){ ctx.beginPath(); ctx.ellipse(xc+(i%2?1:-1)*(hw-5),y0+16+i*13,2.4,3.6,0,0,TAU); ctx.fill(); } tx('内側がくもる',xc+hw+10,y0+84,11,'#0369a1','left',true); tx('（水ができた）',xc+hw+10,y0+100,10.5,'#0369a1','left',false); }
      jarLine(xc,y0,y1,hw);
      const p=ease(clamp(ta/0.35,0,1)), mx=lerp(xc+150,xc+26,p), my=lerp(y0-30,y0-8,p);
      if(ta<0.6){ ctx.strokeStyle='#a16207'; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(mx,my); ctx.lineTo(mx+46,my-14); ctx.stroke(); ctx.fillStyle='#7f1d1d'; ctx.beginPath(); ctx.arc(mx,my,3.5,0,TAU); ctx.fill(); flame(mx-1,my-2,1+0.12*Math.sin(s.tt*28)); }
      if(burned){ const q=clamp((ta-0.35)/0.25,0,1); if(q<1){ ctx.strokeStyle='#f97316'; ctx.globalAlpha=1-q; ctx.lineWidth=3; for(let i=0;i<10;i++){ const an=i*TAU/10; ctx.beginPath(); ctx.moveTo(xc+Math.cos(an)*(8+q*18),y0-6+Math.sin(an)*(8+q*18)); ctx.lineTo(xc+Math.cos(an)*(16+q*36),y0-6+Math.sin(an)*(16+q*36)); ctx.stroke(); } ctx.globalAlpha=1; }
        ctx.globalAlpha=ta<0.75?1:Math.max(0,(0.9-ta)/0.15); tx('ポン！',xc+110,y0-36,30,'#dc2626','center',true); ctx.globalAlpha=1; }
      else tag('マッチの火を近づける',160,y0-58,12.5,'#475569',null,'center'); }
    else { const xc=110, y0=192, y1=312, hw=19; jar(xc,y0,y1,hw); gasDots(k,xc,y0,y1,hw,6); jarLine(xc,y0,y1,hw);
      const p=ease(clamp(ta/0.3,0,1)), px=lerp(xc+120,xc,p), py=lerp(y0-74,y0-52,p), q=clamp((ta-0.34)/0.22,0,1);
      ctx.strokeStyle='#64748b'; ctx.lineWidth=2.5; ctx.beginPath(); ctx.moveTo(px-3,py-6); ctx.lineTo(px+70,py-40); ctx.moveTo(px+3,py-6); ctx.lineTo(px+74,py-32); ctx.stroke();
      ctx.fillStyle='rgb('+Math.round(lerp(248,59,q))+','+Math.round(lerp(113,130,q))+','+Math.round(lerp(113,246,q))+')'; ctx.fillRect(px-8,py-8,16,48); ctx.strokeStyle='#475569'; ctx.lineWidth=1; ctx.strokeRect(px-8,py-8,16,48);
      ctx.strokeStyle='rgba(139,92,246,.55)'; ctx.lineWidth=1.6; for(let i=0;i<3;i++){ ctx.beginPath(); for(let j=0;j<=14;j++){ const yy=y0-4-j*4-((s.tt*18+i*8)%12), xx=xc-12+i*12+Math.sin(j*0.9+s.tt*3+i)*4; if(j) ctx.lineTo(xx,yy); else ctx.moveTo(xx,yy); } ctx.stroke(); }
      tag(q<0.5?'水でぬらした赤色リトマス紙':'青色に変わった',160,78,12.5,q<0.5?'#b91c1c':'#1d4ed8',null,'center');
      // 手であおぐ
      const hx=222+Math.sin(s.tt*5)*14, hy=y0-6; ctx.fillStyle='#fde68a'; ctx.strokeStyle='#b45309'; ctx.lineWidth=1.2; for(let i=0;i<4;i++){ rr(hx+1+i*7.2,hy-16,6,22,3); ctx.fill(); ctx.stroke(); } rr(hx,hy,30,30,8); ctx.fill(); ctx.stroke(); rr(hx+28,hy+8,9,16,4); ctx.fill(); ctx.stroke();
      arrow(hx-6,hy+8,hx-34,hy+8,'#7c3aed',2,4); arrow(hx-6,hy+22,hx-34,hy+22,'#7c3aed',2,4); tx('手であおぐ',240,hy+52,10.5,'#7c3aed','center',true); tx('ようにしてかぐ',240,hy+66,10.5,'#7c3aed','center',true); }
    ctx.restore();
    let y=74; tx('確かめ方',326,y,11.5,'#0e7490','left',true); y=wrapT(T.how,326,y+20,292,12.5,'#0f172a',19,false)+10;
    tx('結果',326,y,11.5,'#b91c1c','left',true); y=wrapT(T.res,326,y+20,292,13,'#b91c1c',20,true)+10;
    tx('わかること',326,y,11.5,'#0e7490','left',true); wrapT(T.mean,326,y+20,292,12,'#334155',18.5,false);
    ORDER.forEach((g2,i)=>{ const o=GAS[g2], x=10+(i%2)*315, yy=336+Math.floor(i/2)*130, sel=g2===k; box(x,yy,305,122,sel?'#f0fdfa':'#fff',sel?o.c:'#cbd5e1',sel?2.5:1.2);
      ctx.beginPath(); ctx.arc(x+18,yy+20,6,0,TAU); ctx.fillStyle=o.c; ctx.fill(); ctx.strokeStyle=o.e; ctx.lineWidth=1; ctx.stroke(); tx(o.nm,x+30,yy+25,14,'#0f172a','left',true);
      fit('集め方：'+o.best,x+293,yy+25,180,10.5,'#0e7490','right',true);
      let y2=wrapT(TESTS[g2].short,x+14,yy+50,278,12,'#b91c1c',18,true); wrapT(TESTS[g2].prop,x+14,y2+3,278,11,'#475569',16.5,false); });
  }
  // ---------- 早見表 ----------
  const COLS=[['気体',88],['色',46],['におい',60],['密度（20℃）',104],['水への溶けやすさ',112],['水溶液の性質',82],['集め方',128]];
  function miniIcon(m,cx,top,col){ const gt=p=>{ line(p,'#64748b',4); line(p,'#e2e8f0',2); };
    if(m==='suijo'){ ctx.fillStyle='rgba(186,230,253,.9)'; ctx.fillRect(cx-46,top+34,92,30); ctx.fillStyle='#bae6fd'; ctx.fillRect(cx-2,top+6,32,50); ctx.fillStyle='#fff'; ctx.fillRect(cx-2,top+6,32,22);
      for(let i=0;i<3;i++){ ctx.beginPath(); ctx.arc(cx+8+i*7,top+14+(i%2)*7,3,0,TAU); ctx.fillStyle=col; ctx.fill(); } ctx.strokeStyle='#475569'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(cx-2,top+56); ctx.lineTo(cx-2,top+6); ctx.lineTo(cx+30,top+6); ctx.lineTo(cx+30,top+56); ctx.stroke();
      ctx.beginPath(); ctx.moveTo(cx-46,top+28); ctx.lineTo(cx-46,top+64); ctx.lineTo(cx+46,top+64); ctx.lineTo(cx+46,top+28); ctx.stroke(); gt([[cx-58,top+10],[cx-30,top+10],[cx-30,top+60],[cx+14,top+60],[cx+14,top+52]]);
      ctx.fillStyle='#fff'; ctx.strokeStyle='#475569'; ctx.lineWidth=1; [[cx+14,top+44],[cx+16,top+34]].forEach(p=>{ ctx.beginPath(); ctx.arc(p[0],p[1],2.6,0,TAU); ctx.fill(); ctx.stroke(); }); }
    else if(m==='joho'){ ctx.fillStyle='#fff'; ctx.fillRect(cx-16,top+4,32,48); for(let i=0;i<4;i++){ ctx.beginPath(); ctx.arc(cx-8+(i%2)*14+(i>1?-3:3),top+12+Math.floor(i/2)*9,3,0,TAU); ctx.fillStyle=col; ctx.fill(); }
      ctx.strokeStyle='#475569'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(cx-16,top+52); ctx.lineTo(cx-16,top+4); ctx.lineTo(cx+16,top+4); ctx.lineTo(cx+16,top+52); ctx.stroke(); gt([[cx-58,top+62],[cx,top+62],[cx,top+14]]);
      arrow(cx+30,top+30,cx+30,top+10,col,2,4); arrow(cx-28,top+38,cx-28,top+56,'#94a3b8',2,4); }
    else { ctx.fillStyle='#fff'; ctx.fillRect(cx-16,top+16,32,48); for(let i=0;i<4;i++){ ctx.beginPath(); ctx.arc(cx-8+(i%2)*14+(i>1?-3:3),top+46+Math.floor(i/2)*9,3,0,TAU); ctx.fillStyle=col; ctx.fill(); }
      ctx.strokeStyle='#475569'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(cx-16,top+16); ctx.lineTo(cx-16,top+64); ctx.lineTo(cx+16,top+64); ctx.lineTo(cx+16,top+16); ctx.stroke(); gt([[cx-58,top+6],[cx,top+6],[cx,top+54]]);
      arrow(cx+30,top+38,cx+30,top+58,col,2,4); arrow(cx-28,top+34,cx-28,top+16,'#94a3b8',2,4); } }
  function drawTable(){ const GG=G();
    header('4つの気体の性質 早見表と、集め方の決め方','行をタップすると、気体を選べます');
    let x=10; ctx.fillStyle='#0e7490'; rr(10,46,620,26,6); ctx.fill();
    COLS.forEach(c=>{ fit(c[0],x+c[1]/2,63,c[1]-6,11,'#fff','center',true); x+=c[1]; });
    ORDER.forEach((k,i)=>{ const o=GAS[k], y=72+i*48, sel=k===s.gas; ctx.fillStyle=sel?'#ecfeff':(i%2?'#f8fafc':'#fff'); ctx.fillRect(10,y,620,48); if(sel){ ctx.strokeStyle=o.c; ctx.lineWidth=2.5; ctx.strokeRect(11,y+1,618,46); }
      const cells=[null,['ない'],[o.smell],[o.den.toFixed(2)+' g/L','空気の '+o.ratio+' 倍'],[o.solT,o.solS+' cm³'],o.aq,o.how]; let xx=10;
      COLS.forEach((c,j)=>{ const cxm=xx+c[1]/2;
        if(j===0){ ctx.beginPath(); ctx.arc(xx+14,y+24,6,0,TAU); ctx.fillStyle=o.c; ctx.fill(); ctx.strokeStyle=o.e; ctx.lineWidth=1; ctx.stroke(); fit(o.nm,xx+24,y+28.5,c[1]-28,12.5,'#0f172a','left',true); }
        else { const ce=cells[j], hot=(j===2&&k==='nh3'); if(ce.length===1) fit(ce[0],cxm,y+28.5,c[1]-6,12,hot?'#b91c1c':'#0f172a','center',j>=3||hot); else { fit(ce[0],cxm,y+21,c[1]-6,12,'#0f172a','center',true); fit(ce[1],cxm,y+38,c[1]-6,10.5,'#475569','center',false); } }
        xx+=c[1]; }); });
    ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1; for(let i=0;i<=4;i++){ ctx.beginPath(); ctx.moveTo(10,72+i*48); ctx.lineTo(630,72+i*48); ctx.stroke(); } x=10; COLS.forEach((c,j)=>{ if(j){ ctx.beginPath(); ctx.moveTo(x,72); ctx.lineTo(x,264); ctx.stroke(); } x+=c[1]; }); ctx.strokeRect(10,72,620,192);
    fit('密度と溶けやすさは20℃の値。溶けやすさは、水1cm³に溶ける気体の体積。空気の密度は 1.20 g/L。',320,281,616,10.5,'#64748b','center',false);
    // 集め方の決め方
    const k=s.gas, toL1=(k==='o2'||k==='h2'||k==='co2'), toQ2=(k==='nh3'), toL2=k==='co2', toL3=k==='nh3', hc=GG.c;
    const ln=(pts,on)=>line(pts,on?hc:'#94a3b8',on?4:2);
    ln([[190,312],[115,312],[115,430]],toL1); ln([[422,328],[422,356]],toQ2); ln([[350,388],[320,430]],toL2); ln([[494,388],[525,430]],toL3);
    box(190,296,260,32,'#fff','#0e7490',2); tx('水に溶けにくい？',320,317.5,13.5,'#0f172a','center',true);
    box(312,356,220,32,'#fff','#0e7490',2); tx('空気より密度が大きい？',422,377.5,13,'#0f172a','center',true);
    tx('はい',152,305,11.5,toL1?GG.e:'#475569','center',true); tx('溶けにくい・少し溶けるだけ',124,350,10,'#475569','left',false);
    tx('いいえ（溶けやすい）',430,347,10.5,toQ2?GG.e:'#475569','left',true);
    tx('大きい',324,412,11,toL2?GG.e:'#475569','right',true); tx('小さい',520,412,11,toL3?GG.e:'#475569','left',true);
    const LV=[['suijo',20,'水に溶けにくい気体',['o2','h2','co2'],toL1],['kaho',225,'水に溶け、空気より密度が大きい気体',['co2'],toL2],['joho',430,'水に溶け、空気より密度が小さい気体',['nh3'],toL3]];
    LV.forEach(a=>{ const x0=a[1], y0=430, w=190, h=144, on=a[4]; box(x0,y0,w,h,on?'#f0fdfa':'#fff',on?hc:'#cbd5e1',on?3:1.2);
      tx(MET[a[0]],x0+w/2,y0+21,13.5,'#0f172a','center',true); miniIcon(a[0],x0+w/2+6,y0+28,on?hc:'#94a3b8');
      fit(a[3].map(q=>GAS[q].nm).join('・'),x0+w/2,y0+116,w-12,12,on?GG.e:'#334155','center',true); fit(a[2],x0+w/2,y0+134,w-12,10,'#64748b','center',false); });
    const sm=k==='co2'?'二酸化炭素：水に少し溶けるだけ → 水上置換法でも、空気より密度が大きい → 下方置換法でも集められる':k==='nh3'?'アンモニア：水に非常に溶けやすい → 空気より密度が小さい → 上方置換法':GG.nm+'：水に溶けにくい → 水上置換法';
    fit(sm,320,592,616,11.5,GG.e,'center',true);
  }
  // ---------- アンモニアの噴水実験 ----------
  function fN(){ const q1=clamp(s.ft/1.2,0,1), q3=clamp((s.ft-2.4)/(FT_END-2.4),0,1); return Math.round(q3>0?lerp(20,3,q3):lerp(30,20,q1)); }
  function drawFountain(){ const t=s.ft, p1=clamp(t/1.2,0,1), p2=clamp((t-1.2)/1.2,0,1), p3=clamp((t-2.4)/(FT_END-2.4),0,1), cx=200, cy=170, RF=96, red='#e11d74', o=GAS.nh3;
    header('アンモニアの噴水実験（水に非常に溶けやすい・水溶液はアルカリ性）','');
    // スタンド
    ctx.fillStyle='#64748b'; ctx.fillRect(52,56,6,510); rr(24,564,90,9,3); ctx.fill(); ctx.fillStyle='#475569'; ctx.fillRect(58,276,126,6);
    // ビーカー
    const bl=lerp(456,524,ease(p3)), bx0=112, bx1=292, by1=552;
    ctx.fillStyle='rgba(186,230,253,.75)'; ctx.fillRect(bx0+2,bl,bx1-bx0-4,by1-bl-2); ctx.strokeStyle='rgba(3,105,161,.5)'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.moveTo(bx0+2,bl); ctx.lineTo(bx1-2,bl); ctx.stroke();
    // フラスコの中
    const a=Math.asin(18/RF), fp=()=>{ ctx.beginPath(); ctx.arc(cx,cy,RF,Math.PI/2+a,Math.PI/2-a+TAU,false); ctx.lineTo(cx+18,300); ctx.lineTo(cx-18,300); ctx.closePath(); };
    const yl=lerp(300,138,ease(p3)), nN=fN();
    ctx.save(); fp(); ctx.clip(); ctx.fillStyle='#fdfcff'; ctx.fillRect(cx-RF,cy-RF,RF*2,RF*2+40);
    if(p3>0){ ctx.fillStyle=red; ctx.globalAlpha=0.82; ctx.fillRect(cx-RF,yl,RF*2,300-yl+2); ctx.globalAlpha=1; }
    let drawn=0; for(let i=0;i<60&&drawn<nN;i++){ const px=cx+(hash(i+1)*2-1)*RF*0.82, py=cy+(hash(i+41)*2-1)*RF*0.82; if(Math.hypot(px-cx,py-cy)>RF-12) continue; drawn++; const jx=px+4*Math.sin(tNow*2.2+i), jy=py+4*Math.cos(tNow*1.9+i*1.7); if(jy>yl-8) continue;
      ctx.beginPath(); ctx.arc(jx,jy,5.5,0,TAU); ctx.fillStyle=o.c; ctx.fill(); ctx.strokeStyle=o.e; ctx.lineWidth=1; ctx.stroke(); }
    if(p3>0&&!s.fdone){ ctx.strokeStyle=red; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(196,188); ctx.lineTo(196+Math.sin(tNow*9)*2,128); ctx.stroke();
      ctx.fillStyle=red; for(let k=0;k<16;k++){ const q=((t*1.3)+k/16)%1, vx=(hash(k+7)*2-1)*88, x=196+vx*q, y=188-320*q+330*q*q; if(y>yl) continue; ctx.beginPath(); ctx.arc(x,y,2.4+hash(k+3)*1.6,0,TAU); ctx.fill(); } }
    if(p1>0&&p1<1){ ctx.fillStyle='#38bdf8'; for(let k=0;k<3;k++){ ctx.beginPath(); ctx.arc(210+(k-1)*5*p1,262-p1*46-k*9,2.8,0,TAU); ctx.fill(); } }
    ctx.restore();
    ctx.strokeStyle='#475569'; ctx.lineWidth=2.5; ctx.lineJoin='round'; ctx.beginPath(); ctx.arc(cx,cy,RF,Math.PI/2+a,Math.PI/2-a+TAU,false); ctx.lineTo(cx+18,300); ctx.moveTo(cx-18,300); ctx.lineTo(cx-18,cy+RF*Math.cos(a)); ctx.stroke();
    // ガラス管（先を細くしてある）と中の水
    line([[196,192],[196,530]],'#64748b',7); line([[196,192],[196,530]],'#f1f5f9',4);
    if(p2>0||p3>0){ const yw=lerp(bl,190,ease(p2)); line([[196,yw],[196,530]],p3>0?'#7dd3fc':'#7dd3fc',4); }
    else line([[196,bl],[196,530]],'#7dd3fc',4);
    ctx.fillStyle='#64748b'; ctx.beginPath(); ctx.moveTo(192.5,192); ctx.lineTo(199.5,192); ctx.lineTo(197.2,182); ctx.lineTo(194.8,182); ctx.closePath(); ctx.fill();
    // スポイト
    const sq=t<1.2?Math.sin(Math.PI*p1):0; line([[210,268],[210,340]],'#64748b',5); line([[210,268],[210,340]],'#bae6fd',2.6);
    ctx.fillStyle='#f87171'; ctx.strokeStyle='#b91c1c'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.ellipse(210,354,9*(1-0.4*sq),15,0,0,TAU); ctx.fill(); ctx.stroke();
    tx('スポイト（水）',226,358,10.5,'#b91c1c','left',true);
    // ゴム栓
    ctx.fillStyle='#b45309'; ctx.beginPath(); ctx.moveTo(cx-21,294); ctx.lineTo(cx+21,294); ctx.lineTo(cx+24,314); ctx.lineTo(cx-24,314); ctx.closePath(); ctx.fill();
    line([[196,294],[196,314]],'#f1f5f9',4); line([[210,294],[210,314]],'#bae6fd',2.6);
    // ビーカー
    ctx.strokeStyle='#475569'; ctx.lineWidth=3; ctx.beginPath(); ctx.moveTo(bx0-7,428); ctx.lineTo(bx0,435); ctx.lineTo(bx0,by1); ctx.lineTo(bx1,by1); ctx.lineTo(bx1,435); ctx.lineTo(bx1+7,428); ctx.stroke();
    tx('フェノールフタレイン溶液を',202,572,10.5,'#334155','center',true); tx('加えた水（無色）',202,587,10.5,'#334155','center',true);
    if(yl>128+30) tag('アンモニア',cx-44,106,12,o.e,'rgba(255,255,255,.85)','center');
    if(p3>0.45) tag('赤色に変わる（アルカリ性）',cx,Math.max(yl+32,186),11.5,'#9d174d','rgba(255,255,255,.92)','center');
    tx('かわいた丸底フラスコ',cx,64,10.5,'#334155','center',true);
    // 右：手順
    const steps=['スポイトの水を、フラスコの中におし出す。','アンモニアが水にどんどん溶けて、フラスコの中の気体が急に減る（中からおす力が小さくなる）。','ビーカーの水がガラス管をおし上げられ、噴水のようにふき出す。','アンモニアが溶けた水はアルカリ性。フェノールフタレイン溶液が赤色に変わる。'];
    const cur=(s.ft===0&&!s.fon)?-1:t<1.2?0:t<2.4?1:s.fdone?9:2;
    steps.forEach((st,i)=>{ const y0=52+i*88, now=cur===i||(cur===2&&i===3&&p3>0.12), on=cur===9||now||(cur<9&&i<cur); box(336,y0,294,80,now?'#fef3c7':on?'#f0fdfa':'#fff',now?'#f59e0b':on?'#5eead4':'#cbd5e1',now?2.5:1.2);
      ctx.fillStyle=now?'#f59e0b':on?'#0e7490':'#94a3b8'; ctx.beginPath(); ctx.arc(356,y0+22,11,0,TAU); ctx.fill(); tx(String(i+1),356,y0+26.5,13,'#fff','center',true);
      wrapT(st,374,y0+24,246,12,on?'#0f172a':'#64748b',18,now); });
    box(336,408,294,184,'#fff','#cbd5e1');
    tx('フラスコの中のアンモニアの粒',348,430,11.5,'#475569','left',true); tx(nN+' 個',618,430,14,o.e,'right',true);
    ctx.fillStyle='#ede9fe'; rr(348,440,270,10,5); ctx.fill(); ctx.fillStyle=o.c; rr(348,440,Math.max(10,270*nN/30),10,5); ctx.fill();
    let y=474; y=wrapT('アンモニアは水に非常に溶けやすい気体です（20℃で水1cm³に702cm³）。少しの水にも大量に溶けるので、フラスコの中の気体が減り、外の空気におされたビーカーの水が吸い上げられます。',348,y,270,11.5,'#0f172a',17.5,false);
    if(cur===-1) tag('▶「スポイトの水を入れる」か、図をタップ',202,404,12.5,'#0e7490',null,'center');
  }
  function draw(){ ctx.clearRect(0,0,W,H); ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H);
    if(s.scene==='collect') drawCollect(); else if(s.scene==='test') drawTest(); else if(s.scene==='table') drawTable(); else drawFountain(); }
  // ---------- 操作 ----------
  const SID=['sG','sM','sR','sN'], LBF={sG:'気体',sM:'いまの段階',sR:'水溶液の性質',sN:'フラスコの中の粒'}, LB0={}; let locked=false;
  SID.forEach(id=>{ const k=$(id)&&$(id).previousElementSibling; LB0[id]=k?k.textContent:''; });
  function syncUI(){ const GG=G(); let lb;
    if(s.scene==='collect') lb=s.done?'⏮ もう一度':!s.run?(s.em===0?'▶ 気体を発生させる':'▶ 続ける'):!s.collect?'🫙 集め始める':'⏸ 止める';
    else if(s.scene==='test') lb='▶ はじめから見る'; else if(s.scene==='table') lb='▶ 集める場面へ'; else lb=s.fdone?'⏮ もう一度':s.fon?'⏸ 止める':(s.ft>0?'▶ 続ける':'▶ スポイトの水を入れる');
    $('go').textContent=lb; $('slow').textContent=s.slow?'🐇 ふつうの速さにする':'🐢 ゆっくりにする';
    const fo=s.scene==='fountain';
    if(fo!==locked){ locked=fo; const gs=$('gas'), ms=$('method'); gs.disabled=fo; ms.disabled=fo; gs.parentNode.style.opacity=fo?'.55':''; ms.parentNode.style.opacity=fo?'.55':'';
      const old=ms.querySelector('option[value="none"]'); if(old) old.remove();
      if(fo){ const op=document.createElement('option'); op.value='none'; op.textContent='（噴水実験では選びません）'; ms.appendChild(op); ms.value='none'; } else ms.value=s.method;
      SID.forEach(id=>{ const k=$(id)&&$(id).previousElementSibling; if(k) k.textContent=fo?LBF[id]:LB0[id]; }); }
    if(fo){ const t=s.ft; setStat('sG','アンモニア'); setStat('sM',(t===0&&!s.fon)?'これから':s.fdone?'終わり':t<1.2?'① 水を入れる':t<2.4?'② 水に溶ける':'③④ 噴水'); setStat('sR','アルカリ性'); setStat('sN',fN()+' 個'); }
    else { setStat('sG',GG.nm); setStat('sM',MET[s.method]);
      const tr=s.tried[s.gas+'_'+s.method]; setStat('sR',s.done?SHORT[s.grade]:s.run?(s.collect?'集めている':'発生中'):tr?SHORT[tr]:'これから');
      setStat('sN',s.ng+' ／ '+s.na); }
    setShare('【気体の集め方】'+GG.nm+'：水に'+GG.solT+'（20℃で水1cm³に'+GG.solS+'cm³）、密度は空気の'+GG.ratio+'倍 → '+GG.best+'で集める｜シミュラボ'); }
  function setGas(k){ if(!GAS[k]) return; if(s.scene==='fountain'&&k!=='nh3') return; s.gas=k; $('gas').value=k; s.tt=0; resetRun(); syncUI(); }
  function setMethod(m){ if(!MET[m]) return; s.method=m; if(s.scene!=='fountain') $('method').value=m; resetRun(); syncUI(); }
  function setScene(c){ if(!SCN[c]) return; s.scene=c; $('scene').value=c; s.tt=0; if(c!=='collect') s.run=false; if(c==='fountain'&&s.gas!=='nh3'){ s.gas='nh3'; $('gas').value='nh3'; resetRun(); } syncUI(); }
  function act(){ if(s.scene==='collect'){ if(s.done){ resetRun(); s.run=true; } else if(!s.run) s.run=true; else if(!s.collect) s.collect=true; else s.run=false; }
    else if(s.scene==='test') s.tt=0; else if(s.scene==='table') setScene('collect');
    else { if(s.fdone){ s.ft=0; s.fdone=false; s.fon=true; } else s.fon=!s.fon; }
    syncUI(); }
  function resetAll(){ s.tried={}; s.ft=0; s.fon=false; s.fdone=false; s.tt=0; resetRun(); syncUI(); }
  function adv(sec){ let r=sec; while(r>1e-9){ const d=Math.min(0.04,r); step(d); r-=d; } }
  function loop(ts){ const dt=Math.min(0.05,(ts-(lastT||ts))/1000); lastT=ts; step(dt); draw(); if(ts-lastStat>250){ lastStat=ts; syncUI(); } requestAnimationFrame(loop); }
  $('go').addEventListener('click',act);
  $('slow').addEventListener('click',()=>{ s.slow=!s.slow; syncUI(); });
  $('reset').addEventListener('click',resetAll);
  $('gas').addEventListener('change',e=>setGas(e.target.value));
  $('method').addEventListener('change',e=>setMethod(e.target.value));
  $('scene').addEventListener('change',e=>setScene(e.target.value));
  cv.addEventListener('pointerdown',e=>{ const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr;
    if(s.scene==='collect'){ for(let i=0;i<3;i++){ const r=chipR(i); if(x>=r[0]&&x<=r[0]+r[2]&&y>=r[1]-4&&y<=r[1]+r[3]+4){ setMethod(MORDER[i]); draw(); return; } } if(y>326) return; act(); }
    else if(s.scene==='test'){ if(y>=336){ const i=(x<320?0:1)+(y<466?0:2); setGas(ORDER[i]); } else act(); }
    else if(s.scene==='table'){ if(y>=72&&y<264){ setGas(ORDER[Math.floor((y-72)/48)]); } }
    else act();
    draw(); });
  resetRun(); syncUI(); draw(); requestAnimationFrame(loop);
  window.__t={ s:s, step:function(sec){ adv(+sec||0); draw(); syncUI(); },
    set:function(o){ o=o||{};
      if('scene' in o&&o.scene!=='fountain') setScene(o.scene); if('gas' in o) setGas(o.gas); if('method' in o) setMethod(o.method); if(o.scene==='fountain') setScene(o.scene);
      if('slow' in o) s.slow=!!o.slow;
      if('run' in o){ if(o.run&&s.done) resetRun(); s.run=!!o.run; }
      if('collect' in o){ s.collect=!!o.collect; if(!s.collect) s.c=0; }
      if('c' in o) s.c=clamp(+o.c,0,1);
      if('tt' in o) s.tt=Math.max(0,+o.tt);
      if('ft' in o){ s.ft=clamp(+o.ft,0,FT_END); s.fdone=s.ft>=FT_END; if(s.fdone) s.fon=false; }
      if('fon' in o){ s.fon=!!o.fon; if(s.fon&&s.fdone){ s.ft=0; s.fdone=false; } }
      if('step' in o) adv(Math.max(0,+o.step||0));
      syncUI(); draw(); } };
'''

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
<p>気体は、<b>水への溶けやすさ</b>と<b>空気と比べた密度</b>によって集め方が決まります。水に溶けにくい気体は<b>水上置換法</b>、水に溶けやすく空気より密度が大きい気体は<b>下方置換法</b>、水に溶けやすく空気より密度が小さい気体は<b>上方置換法</b>で集めます。このシミュレーションでは、酸素・二酸化炭素・水素・アンモニアを発生させ、集め方を自分で選んで、たまる・逃げる・水に溶けるようすを粒の動きで確かめられます。集めた気体の確かめ方、4つの気体の性質の早見表、アンモニアの噴水実験も見られます。</p>
<p>単元：中学校 第1分野（2）身の回りの物質 ア（ア）物質のすがた「気体の発生と性質」（中学1年）。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：「早見表」で4つの気体の密度と水への溶けやすさを見せ、「アンモニアを水上置換法で集めるとどうなるか」を予想させてから、「集める」で確かめます。うまくいかない集め方を安全に試せるのが、シミュレーションのよいところです。</li>
<li><b>展開</b>：実験の前に、気体ごとに集め方を選ばせて結果（○・△・×）を記録させます。「はじめに出てくる気体は装置の中の空気」であることを、「いま管から出る気体」の表示で確かめ、集め始めるタイミングを考えさせます。</li>
<li><b>まとめ</b>：「確かめる」で気体の見分け方を整理し、「早見表」の下の図で、集め方の決め方を自分の言葉で説明させます。発展として「アンモニアの噴水実験」で、溶けやすさとアルカリ性を結びつけます。</li>
</ul>
<p>生徒への問いの例</p>
<ol>
<li>アンモニアを水上置換法で集められないのはなぜですか。下方置換法でも集められないのはなぜですか。</li>
<li>二酸化炭素は、水上置換法でも下方置換法でも集められます。それぞれのよい点は何ですか。</li>
<li>気体を集めるとき、はじめに出てくる気体を集めないのはなぜですか。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>気体の集め方（捕集法）の決め方</h3>
''' + T([[F("水上置換法"), "水に溶けにくい気体", "水を満たした集気びんや試験管を水中で逆さに立て、気体を水と置きかえて集める", "空気が混じらない気体が集められる。たまった量が見える", F("酸素・水素・") + "<br>" + F("二酸化炭素")],
         [F("下方置換法"), "水に溶けやすく、空気より密度が大きい気体", "容器の口を上に向け、管を底のほうまで入れる。気体が底からたまり、空気を上へおし出す", "水に溶ける気体も集められる", F("二酸化炭素")],
         [F("上方置換法"), "水に溶けやすく、空気より密度が小さい気体", "かわいた容器の口を下に向け、管を奥（上）まで入れる。気体が上からたまり、空気を下へおし出す", "水に溶ける気体も集められる", F("アンモニア")]],
        [F("集め方"), "向いている気体", "やり方", "よい点", "例"]) + '''
<p>まず「水に溶けにくいか」を考え、溶けにくければ水上置換法を選びます。水に溶けやすい気体は水上置換法が使えないので、「空気より密度が大きいか小さいか」で下方置換法か上方置換法を選びます。</p>
''' + P("<b>二酸化炭素</b>は水に少し溶けるだけなので、水上置換法でも下方置換法でも集められます。空気の混じらない二酸化炭素を集めたいときは水上置換法、多く集めたいときは下方置換法が向いています。") + '''
<h3>4つの気体の性質（早見表）</h3>
''' + T([[F("酸素"), F("ない"), F("ない"), F("1.33 g/L") + "<br>" + F("（1.11倍）"), F("溶けにくい") + "<br>" + F("（0.031 cm³）"), "—", F("水上置換法")],
         [F("二酸化炭素"), F("ない"), F("ない"), F("1.84 g/L") + "<br>" + F("（1.53倍）"), F("少し溶ける") + "<br>" + F("（0.88 cm³）"), F("酸性") + "<br>" + F("（炭酸水）"), F("下方置換法") + "<br>" + F("（水上置換法でもよい）")],
         [F("水素"), F("ない"), F("ない"), F("0.08 g/L") + "<br>" + F("（0.07倍）"), F("溶けにくい") + "<br>" + F("（0.018 cm³）"), "—", F("水上置換法")],
         [F("アンモニア"), F("ない"), F("刺激臭"), F("0.72 g/L") + "<br>" + F("（0.60倍）"), F("非常に溶けやすい") + "<br>" + F("（702 cm³）"), F("アルカリ性") + "<br>" + F("（アンモニア水）"), F("上方置換法")]],
        [F("気体"), F("色"), F("におい"), F("密度（20℃）") + "<br>" + F("（空気を1として）"), F("水への溶けやすさ") + "<br>" + F("（水1cm³に溶ける体積）"), F("水溶液の性質"), "集め方"]) + N(
    "密度は20℃の値で、空気は 1.20 g/L です。（　）の倍率は、空気の密度を1としたときの比です（例：酸素 1.33÷1.20＝1.11）。水への溶けやすさは、20℃で水1cm³に溶ける気体の体積です。アンモニアは、酸素の約2万倍（702÷0.031）も水に溶けます。") + '''
<h3>気体の発生方法</h3>
''' + T([[F("酸素"), "二酸化マンガンに、うすい過酸化水素水（オキシドール）を加える", "酸素系漂白剤に湯を加える"],
         [F("二酸化炭素"), "石灰石に、うすい塩酸を加える", "貝がらや卵のからにうすい塩酸を加える。発泡入浴剤を湯に入れる"],
         [F("水素"), "亜鉛に、うすい塩酸を加える", "鉄やマグネシウムなどの金属に、うすい塩酸を加える"],
         [F("アンモニア"), "塩化アンモニウムと水酸化カルシウムの混合物を加熱する", "アンモニア水を加熱する"]],
        ["気体", "代表的な発生方法", "ほかの方法の例"]) + '''
<p>同じ気体でも、ちがう方法で発生させることができます。二酸化マンガンは、過酸化水素水から酸素が発生するのを助けるはたらきをしていて、二酸化マンガンそのものは変化しません。</p>
<h3>集めた気体の確かめ方</h3>
''' + T([[F("酸素"), "火のついた線香を入れる", "線香が炎を出して激しく燃える（ものを燃やすはたらきがある）"],
         [F("二酸化炭素"), "石灰水を入れて、よくふる", "石灰水が白くにごる"],
         [F("水素"), "マッチの火を近づける", "ポンと音を立てて燃え、水ができる"],
         [F("アンモニア"), "水でぬらした赤色リトマス紙を近づける。手であおぐようにしてにおいをかぐ", "赤色リトマス紙が青色に変わる（水溶液はアルカリ性）。刺激臭がある"]],
        ["気体", "確かめ方", "結果"]) + '''
<h3>実験の注意</h3>
<ul>
<li><b>はじめに出てくる気体は集めない</b>：発生装置の三角フラスコや試験管、管の中には、はじめ空気が入っています。はじめに出てくる気体にはこの空気が多く混じっているので、しばらく出してから集め始めます。水上置換法では、1本目の試験管に集めた気体は使いません。</li>
<li><b>アンモニアを発生させるとき</b>：加熱する試験管の口を少し下げます。発生した水が加熱している部分に流れると、試験管が割れることがあるためです。</li>
<li><b>水素</b>：空気や酸素と混じった水素に火をつけると、爆発することがあります。発生装置に火を近づけてはいけません。</li>
<li>保護眼鏡をかけ、換気をよくして実験します。においは、手であおぐようにしてかぎます。</li>
</ul>
<h3>アンモニアの噴水実験</h3>
<p>アンモニアを満たしたかわいた丸底フラスコに、スポイトで水を少し入れると、アンモニアが水にどんどん溶けて、フラスコの中の気体が急に減ります。すると、ビーカーの水がガラス管をおし上げられ、フラスコの中に噴水のようにふき出します。アンモニアが溶けた水はアルカリ性なので、フェノールフタレイン溶液を加えておいた水は、フラスコの中で赤色に変わります。この実験から、アンモニアが<b>水に非常に溶けやすい</b>ことと、<b>水溶液がアルカリ性</b>であることがわかります。</p>
''' + N("水がおし上げられるのは、フラスコの中の気体が減って中の圧力が下がり、ビーカーの水面をおしている大気圧のほうが大きくなるためです。圧力と大気圧は、中学2年で学習します。") + N(
    "<b>このモデルで単純化していること</b>：粒の大きさは実際よりはるかに大きく、数ははるかに少なくかいています。色は気体を見分けるためのもので、4つの気体には実際には色がありません。たまる速さ、逃げる速さ、空気と混じる割合、水に溶ける泡の割合は、ちがいがわかるように表した目安で、測定値ではありません。「はじめに出てくる空気」の粒の数も目安です。△（たまるが、向かない）は、実際には集められても、空気と混じりやすかったり、たまった量がわからなかったりする組み合わせです。発生装置と集気びんは簡単な形にしています。") + '''

<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」第1分野（2）身の回りの物質 ア（ア）物質のすがた ㋑気体の発生と性質（''' + A(MEXT_CHU, "中学校学習指導要領解説") + '''）。「水への溶けやすさ、空気に対する密度の大小など気体によって特性があり、それに応じた捕集法があること」「異なる方法を用いても同一の気体が得られること」を扱います。</li>
<li>国立天文台 編『理科年表』（丸善出版）「気体の密度」。0℃・1気圧の値（空気 1.293 g/L、酸素 1.429 g/L、二酸化炭素 1.977 g/L、水素 0.0899 g/L、アンモニア 0.771 g/L）を20℃に換算すると、本ページの値（空気 1.20、酸素 1.33、二酸化炭素 1.84、水素 0.08、アンモニア 0.72 g/L）になります。</li>
<li>中学校理科の教科書（第1学年「身のまわりの物質」：気体の性質の表、気体の集め方）。水への溶けやすさ（20℃で水1cm³に溶ける気体の体積：水素 0.018 cm³、酸素 0.031 cm³、二酸化炭素 0.88 cm³、アンモニア 702 cm³）は、教科書の表で使われている値（『理科年表』『化学便覧』にもとづく値）に合わせています。</li>
<li>神奈川県の中学校理科 学習教材「物質のすがた」（''' + A(KANAGAWA, "気体の性質・発生方法・集め方のまとめ") + '''）。空気と比べた重さ（20℃：酸素 1.11倍、二酸化炭素 1.53倍、アンモニア 0.60倍、水素 0.07倍）、二酸化炭素は水上置換でも下方置換でも集められること。</li>
</ul>
'''

sim(slug="kitai-atsumekata", cat="rika", emoji="💨", score=81,
    title="気体の集め方シミュレーター（水上置換法・上方置換法・下方置換法と気体の性質）",
    title_tag="気体の集め方シミュレーター｜水上置換法・上方置換法・下方置換法、酸素・二酸化炭素・水素・アンモニアの発生と性質（中1理科）",
    meta_desc="酸素・二酸化炭素・水素・アンモニアを発生させ、水上置換法・上方置換法・下方置換法を自分で選んで集める無料シミュレーター。合わない集め方では気体が逃げる・水に溶けるようすを粒の動きで表示。気体の確かめ方、性質の早見表、アンモニアの噴水実験つき。中1理科。",
    og_title="気体の集め方シミュレーター（水上置換法・上方置換法・下方置換法）",
    og_desc="気体を発生させ、集め方を自分で選ぶ。合っていればたまり、合っていなければ逃げる・水に溶ける。水への溶けやすさと空気と比べた密度で、集め方が決まることを粒の動きで確かめられます。",
    card_desc="酸素・二酸化炭素・水素・アンモニアを発生させ、集め方を選ぶ。合わないと逃げる・水に溶けるようすを粒で表示。",
    lead="酸素・二酸化炭素・水素・アンモニアを発生させ、水上置換法・上方置換法・下方置換法のどれで集めるかを自分で選びます。合っていれば容器に気体がたまり、合っていなければ逃げたり、水に溶けたりします。理由は、水への溶けやすさと空気と比べた密度で確かめられます。集めた気体の確かめ方、4つの気体の性質の早見表、アンモニアの噴水実験も見られます。",
    model="中1 気体の発生と性質（気体の集め方）",
    level="中学1年",
    unit="中学校 第1分野（2）身の回りの物質 ア（ア）物質のすがた ㋑気体の発生と性質",
    canvas=canvas(640, 600, light=True),
    controls=select("scene", "場面", [("collect", "① 発生させて集める"), ("test", "② 集めた気体を確かめる"), ("table", "③ 性質の早見表・集め方の決め方"), ("fountain", "④ アンモニアの噴水実験")])
           + select("gas", "気体", [("o2", "酸素（二酸化マンガン＋うすい過酸化水素水）"), ("co2", "二酸化炭素（石灰石＋うすい塩酸）"), ("h2", "水素（亜鉛＋うすい塩酸）"), ("nh3", "アンモニア（塩化アンモニウム＋水酸化カルシウム）")])
           + select("method", "集め方", [("suijo", "水上置換法"), ("joho", "上方置換法"), ("kaho", "下方置換法")]),
    buttons=btn("go", "▶ 気体を発生させる", True) + btn("slow", "🐢 ゆっくりにする") + btn("reset", "⏮ はじめから"),
    stats=stats([("sG", "気体", False), ("sM", "集め方", False), ("sR", "この集め方で集められる？", True), ("sN", "容器の中の粒（気体／空気）", False)]),
    legend="左＝気体の発生装置、右＝集める容器。色のついた粒＝発生させた気体、灰色の粒＝空気（色は見分けるためのもので、実際の気体に色はありません）。図の下の「集め方」をタップしても切りかえられます。○＝集められる、△＝たまるが向かない、×＝集められない。粒の大きさと数は、見やすいように変えています。",
    article=ARTICLE,
    faqs=[("水上置換法・上方置換法・下方置換法は、どう使い分けますか？", "水に溶けにくい気体は水上置換法で集めます。水に溶けやすい気体は、空気より密度が大きければ下方置換法、小さければ上方置換法で集めます。水への溶けやすさと、空気と比べた密度の2つで決まります。"),
          ("アンモニアを上方置換法で集めるのはなぜですか？", "アンモニアは水に非常に溶けやすい（20℃で水1cm³に約702cm³）ので、水上置換法では集められません。また、密度が空気の約0.60倍と小さいので、口を下に向けた容器の上のほうにたまります。そのため上方置換法で集めます。"),
          ("二酸化炭素は、水上置換法と下方置換法のどちらで集めますか？", "どちらでも集められます。二酸化炭素は水に少し溶けるだけなので水上置換法で集められ、空気より密度が大きい（約1.53倍）ので下方置換法でも集められます。空気の混じらない気体を集めたいときは水上置換法、多く集めたいときは下方置換法が向いています。"),
          ("気体を集めるとき、はじめに出てくる気体を集めないのはなぜですか？", "発生装置のフラスコや試験管、管の中には、はじめ空気が入っています。はじめに出てくる気体には、この空気が多く混じっているからです。しばらく気体を出してから集め始めます。"),
          ("酸素・二酸化炭素・水素・アンモニアは、どうやって見分けますか？", "酸素は、火のついた線香を入れると炎を出して激しく燃えます。二酸化炭素は、石灰水を入れてふると白くにごります。水素は、マッチの火を近づけるとポンと音を立てて燃えます。アンモニアは刺激臭があり、水でぬらした赤色リトマス紙を青色に変えます。"),
          ("アンモニアの噴水実験で、水がふき出して赤くなるのはなぜですか？", "アンモニアは水に非常に溶けやすいので、スポイトで入れた少しの水に大量に溶け、フラスコの中の気体が急に減ります。そのためビーカーの水がおし上げられて、噴水のようにふき出します。アンモニアが溶けた水はアルカリ性なので、フェノールフタレイン溶液が赤色に変わります。")],
    rel=[("joutai-henka", "🧊", "状態変化と粒子のシミュレーター"), ("youkaido", "🧂", "溶解度のシミュレーター"), ("nenshou", "🕯️", "ものの燃え方シミュレーター"),
         ("chuwa-ion", "⚗️", "酸・アルカリと中和のシミュレーター"), ("denki-bunkai", "🫧", "水溶液の電気分解シミュレーター")],
    js=JS)
