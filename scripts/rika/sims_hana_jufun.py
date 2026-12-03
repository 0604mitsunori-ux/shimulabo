# -*- coding: utf-8 -*-
"""理科の授業向けシミュ：花から実へ（2026-12-03）
   hana-jufun … 小5「植物の発芽，成長，結実」B（1）ア（エ）（花のつくり・受粉・実と種子）
                中1「植物の体の共通点と相違点」（柱頭・花柱・子房・やく・胚珠）／中3「生物の殖え方」（花粉管・受精）
   ①花のつくり（アサガオ／ヘチマのおばな・めばな。部分をタップ、名前クイズ、分解してならべる）
   ②受粉（ハチが運ぶ／風が運ぶ／同じ花の花粉がつく） ③花粉管と受精（拡大図） ④実のでき方（対照実験） ⑤花粉の形
   数値の出どころ：千葉県教育委員会 学習シート（アサガオ：めしべ1本・おしべ5本程度、トウモロコシのひげ＝めしべ）
                   岩手県立総合教育センター 観察・実験の手引き 5年「花から実へ」（実験手順、約3週間後 約35cm／約12cm、100〜200倍）
                   富山県総合教育センター「花粉と花粉管の観察」（ショ糖10％・寒天2％、花粉の形の類型）"""
from common import slider, select, btn, stats, T, N, P

MEXT_SHO = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387014.htm"
MEXT_CHU = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387016.htm"
IWATE1 = "https://www1.iwate-ed.jp/07tantou/kagaku/h19_manual/naiyou/5nen/04/manual050401.pdf"
IWATE2 = "https://www1.iwate-ed.jp/07tantou/kagaku/h19_manual/naiyou/5nen/04/manual050402.pdf"
IWATE3 = "https://www1.iwate-ed.jp/07tantou/kagaku/h19_manual/naiyou/5nen/04/manual050403.pdf"
CHIBA = "https://www.pref.chiba.lg.jp/kyouiku/shidou/gakuryoku/cc100/rika/documents/07r5.pdf"
TOYAMA = "https://www.digirika.tym.ed.jp/wp-content/uploads/kafuntokafunkan.pdf"
OCHA = "https://www.cf.ocha.ac.jp/archive/sec/projects/newprogram/2009_1/h21_5hanakaramihe90.pdf"
FUKUOKA = "https://fukuoka-edu.repo.nii.ac.jp/record/2561/files/08_3-08_%E8%A5%BF%E9%87%8E%E7%A7%80%E6%98%AD.pdf"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)

# 岩手県立総合教育センターの実験結果の例（約3週間後）：花粉あり 約35cm／花粉なし 約12cm
LEN_A, LEN_B = 35, 12

SIMS = []

STAGE = r'''
<style>
.hj-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.hj-tabs button{flex:1 1 104px;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:9px 6px;font:inherit;font-size:13.5px;font-weight:800;color:var(--ink-2);cursor:pointer;line-height:1.3;}
.hj-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
.hj-cap{display:none;width:100%;box-sizing:border-box;margin:8px 0 0;padding:8px 12px;border-radius:10px;background:#ecfeff;border:1px solid #a5f3fc;font-size:13.5px;font-weight:700;color:#155e75;line-height:1.6;min-height:5.4em;text-align:left;}
@media(max-width:540px){.hj-cap{display:block;}}
</style>
<div class="hj-tabs" role="tablist">
  <button type="button" data-m="tsukuri" class="on">① 花のつくり</button>
  <button type="button" data-m="jufun">② 受粉</button>
  <button type="button" data-m="kan">③ 花粉管と受精</button>
  <button type="button" data-m="mi">④ 実のでき方</button>
  <button type="button" data-m="kafun">⑤ 花粉の形</button>
</div>
<canvas id="cv" class="lab light" width="640" height="470" aria-label="アサガオの花を切って中を見た図。花びら・がく・おしべ・めしべを指でおすと、名前とはたらきが出ます"></canvas>
<p id="hcap" class="hj-cap" aria-live="polite"></p>
'''

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); let W=cv.width; const H=cv.height, W0=W, SW=424; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  // はばのせまい画面（スマホ）では、左の図（はば424）だけを大きく見せる。説明は下のらんに出す
  let capText=''; const mqN=window.matchMedia?window.matchMedia('(max-width:540px)'):{matches:false};
  function fit(){ const w=mqN.matches?SW:W0; if(w!==W){ W=w; cv.width=W*dpr; cv.height=H*dpr; ctx.setTransform(dpr,0,0,dpr,0,0); } }
  const h1=document.querySelector('.sim-head h1'); if(h1&&!h1.children.length){ const t=h1.textContent, i=t.indexOf('（'); if(i>0){ h1.textContent=t.slice(0,i); const sp=document.createElement('span'); sp.style.display='inline-block'; sp.textContent=t.slice(i); h1.appendChild(sp); } }
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI",Meiryo,sans-serif';
  const TAU=Math.PI*2;
  function lerp(a,b,t){ return a+(b-a)*t; }
  function seg(x,a,b){ return clamp((x-a)/(b-a),0,1); }
  function sm(t){ t=clamp(t,0,1); return t*t*(3-2*t); }
  function hsh(i){ const s=Math.sin(i*127.1+311.7)*43758.5453; return s-Math.floor(s); }
  function mix(a,b,t){ const pa=parseInt(a.slice(1),16), pb=parseInt(b.slice(1),16), c=(k)=>Math.round(lerp((pa>>k)&255,(pb>>k)&255,clamp(t,0,1))); return '#'+((1<<24)|(c(16)<<16)|(c(8)<<8)|c(0)).toString(16).slice(1); }
  function tx(s,x,y,size,col,align,bold,halo){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.textAlign=align||'left'; if(halo){ ctx.lineWidth=3.5; ctx.strokeStyle=halo; ctx.lineJoin='round'; ctx.strokeText(s,x,y); } ctx.fillStyle=col; ctx.fillText(s,x,y); ctx.textAlign='left'; }
  function tw_(s,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(s).width; }
  function rr(x,y,w,h,r){ ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function box(x,y,w,h,r,fill,stroke,lw){ rr(x,y,w,h,r); if(fill){ ctx.fillStyle=fill; ctx.fill(); } if(stroke){ ctx.strokeStyle=stroke; ctx.lineWidth=lw||1.5; ctx.stroke(); } }
  function wrapLines(s,maxW,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; const out=[]; let line=''; for(const ch of s){ if(ctx.measureText(line+ch).width>maxW&&line&&'、。）」'.indexOf(ch)<0){ out.push(line); line=ch; } else line+=ch; } if(line) out.push(line); return out; }
  function dot(x,y,r,c){ ctx.fillStyle=c; ctx.beginPath(); ctx.arc(x,y,Math.max(0.1,r),0,TAU); ctx.fill(); }
  function pg(x,y,r){ dot(x,y,r,'#facc15'); ctx.strokeStyle='#a16207'; ctx.lineWidth=Math.max(0.8,r*0.12); ctx.beginPath(); ctx.arc(x,y,r,0,TAU); ctx.stroke(); if(r>3) dot(x-r*0.3,y-r*0.3,r*0.25,'rgba(255,255,255,.7)'); }
  function head(a,b){ tx(a,14,28,17,'#0f172a','left',true,'rgba(255,255,255,.92)'); if(b) tx(b,14,47,12.5,'#334155','left',true,'rgba(255,255,255,.92)'); }
  function hint(s){ tx(s,12,H-10,12,'#334155','left',true,'rgba(255,255,255,.95)'); }
  function tag(s,x,y,col,fg){ const w=tw_(s,12.5,true)+16; box(x-w/2,y-13,w,24,12,col,null); tx(s,x,y+4,12.5,fg||'#fff','center',true); }
  function leader(s,bx,by,ax,ay,col,hlt){ const w=tw_(s,13,true)+16; ctx.strokeStyle=col; ctx.lineWidth=1.8; ctx.beginPath(); ctx.moveTo(clamp(ax,bx+6,bx+w-6),ay<by?by:by+26); ctx.lineTo(ax,ay); ctx.stroke(); dot(ax,ay,3.2,col); box(bx,by,w,26,8,hlt?'#fef9c3':'#fff',col,2); tx(s,bx+8,by+18,13,'#0f172a','left',true); }
  function inset(cx,cy,r,bgc,f,tg,col){ if(tg){ const a=Math.atan2(tg[1]-cy,tg[0]-cx); ctx.strokeStyle=col; ctx.lineWidth=1.6; ctx.setLineDash([5,4]); ctx.beginPath(); ctx.moveTo(cx+Math.cos(a)*r,cy+Math.sin(a)*r); ctx.lineTo(tg[0],tg[1]); ctx.stroke(); ctx.setLineDash([]); ctx.beginPath(); ctx.arc(tg[0],tg[1],8,0,TAU); ctx.stroke(); }
    ctx.save(); ctx.beginPath(); ctx.arc(cx,cy,r,0,TAU); ctx.clip(); ctx.fillStyle=bgc; ctx.fillRect(cx-r,cy-r,r*2,r*2); ctx.translate(cx,cy); f(); ctx.restore();
    ctx.strokeStyle=col; ctx.lineWidth=3; ctx.beginPath(); ctx.arc(cx,cy,r,0,TAU); ctx.stroke(); }

  // ===== 状態（window.__t.s から見える）
  const MODES=['tsukuri','jufun','kan','mi','kafun'];
  const MNAME={tsukuri:'① 花のつくり',jufun:'② 受粉',kan:'③ 花粉管と受精',mi:'④ 実のでき方',kafun:'⑤ 花粉の形'};
  const OPT={tsukuri:[['asagao','アサガオ（1つの花におしべとめしべ）'],['hechima','ヘチマ（おばな・めばな）']],
    jufun:[['bee','こん虫が運ぶ（ヘチマ）'],['wind','風が運ぶ（トウモロコシ）'],['self','同じ花の花粉がつく（アサガオ）']],
    mi:[['hechima','ヘチマ'],['asagao','アサガオ']],
    kafun:[['asagao','アサガオ'],['hechima','ヘチマ'],['matsu','マツ'],['corn','トウモロコシ'],['all','4つをならべてくらべる']]};
  const S={mode:'tsukuri',lv:'sho',pl:{tsukuri:'asagao',jufun:'bee',mi:'hechima',kafun:'asagao'},names:false,ex:false,exT:0,sel:null,quiz:{on:false,id:null,ans:null,n:0,ok:0,t:0},
    kan:0,mi:0,self:0,wind:45,playing:false,cut:false,zoom:'hi',pan:[0,0],stig:0,cornN:0,t:0,toast:null};
  const chu=()=>S.lv==='chu';
  const L=(a,b)=>chu()?b:a;
  let hot=[]; const seen={};
  function addHot(id,p,r){ hot.push({id:id,x:p[0],y:p[1],r:r}); }
  function toast(s){ S.toast={s:s,t:0}; }

  // ===== 花の部分の名前とはたらき（[小学生向け, 中学生向け]）
  const PART={
    hanabira:{c:'#db2777',n:['花びら','花弁（かべん）'],d:['めしべやおしべを守っている。色や形で、こん虫を引きよせる花も多い。','花弁。めしべやおしべを守る。アサガオのように花弁がつながっている花を合弁花、1まいずつはなれている花を離弁花という。']},
    gaku:{c:'#15803d',n:['がく','がく'],d:['花のいちばん外がわにある。つぼみのとき、花を包んで守っている。','花のいちばん外がわにある。つぼみのとき、内がわを包んで守る。']},
    oshibe:{c:'#b45309',n:['おしべ','おしべ'],d:['先に、花粉の入ったふくろがある。アサガオの花には5本ある。','先の「やく」の中に花粉が入っている。'],dh:['おばなにだけある。先から花粉が出る。','おばなにだけある。先の「やく」の中に花粉が入っている。']},
    yaku:{c:'#b45309',n:['おしべの先','やく'],d:['花粉が入っているふくろ。ふくろが開くと、粉のような花粉が出てくる。','やく。中で花粉がつくられ、開くと花粉が出る。']},
    meshibe:{c:'#0e7490',n:['めしべ','めしべ'],d:['花のまん中に1本ある。先に花粉がつくと、もとの部分が実になる。','先から 柱頭・花柱・子房 の3つの部分からできている（細い部分が花柱）。'],dh:['めばなにだけある。先はねばねばしていて、花粉がつきやすい。','めばなにだけある。先（柱頭）に花粉がつくことを受粉という。']},
    saki:{c:'#0e7490',n:['めしべの先','柱頭（ちゅうとう）'],d:['ねばねばしていて、花粉がつきやすい。ここに花粉がつくことを「受粉」という。','柱頭。ねばりけがあり、花粉がつきやすい。ここに花粉がつくことを受粉という。']},
    moto:{c:'#0e7490',n:['めしべのもと','子房（しぼう）'],d:['受粉すると、ここがふくらんで実になる。実の中に種子ができる。','子房。中に胚珠がある。受粉して受精すると、子房は果実に、胚珠は種子になる。'],dh:['めばなの花の下にある細長いふくらみ。受粉すると、ここが育ってヘチマの実になる。','子房。めばなの花の下にある。中に胚珠があり、受精すると子房は果実に、胚珠は種子になる。']}};
  const pname=(id)=>PART[id].n[chu()?1:0];
  const pdesc=(id,h)=>((h&&PART[id].dh)||PART[id].d)[chu()?1:0];

  // ===== 右の説明らん（はばのせまい画面では、下のらんに文字で出す）
  function panel(p){ capText=p.title+(p.sub?'（'+p.sub+'）':'')+'：'+(p.cap||(p.body||[]).map(b=>b.c||b.t).join(' '));
    if(W<600) return; const x0=437, w=190; box(428,6,206,H-12,12,'#0f172a','#1e293b',1);
    let y=30; tx(p.title,x0,y,15,'#7dd3fc','left',true);
    if(p.sub){ y+=20; tx(p.sub,x0,y,12.5,'#fde68a','left',true); }
    y+=6;
    (p.rows||[]).forEach(r=>{ y+=21; const st=r[1]; if(st===1) box(x0-5,y-15,w+10,21,6,'rgba(250,204,21,.16)','#facc15',1.2);
      tx(st===2?'✓':st===1?'▶':'・',x0,y,12,st===2?'#4ade80':st===1?'#facc15':'#64748b','left',true); tx(r[0],x0+15,y,12,st?'#fff':'#94a3b8','left',st>0); });
    if(p.rows&&p.rows.length) y+=6;
    (p.body||[]).forEach(b=>{ const lines=wrapLines(b.t,w-4,12.5,false), hh=(b.h?22:6)+lines.length*17+8; if(y+4+hh>H-10) return;
      box(x0-5,y+4,w+10,hh,8,'rgba(30,41,59,.95)','#334155',1); let yy=y+4; if(b.h){ tx(b.h,x0+1,yy+17,12.5,b.col||'#fde68a','left',true); yy+=22; } else yy+=6;
      lines.forEach(l=>{ yy+=17; tx(l,x0+1,yy-4,12.5,'#e2e8f0','left',false); }); y+=hh+6; });
  }

  // ===== アサガオ（花を切って中を見た図）。g で部分ごとの位置を変えられる（分解してならべるとき）
  const SX=[-27,-15,-4,13,26], SB=[-9,-5,-1,5,9], SH=[-6,2,5,-2,-8];
  function asagao(o){
    const op=o.open==null?1:o.open, wl=o.wilt||0, fr=o.fruit||0, dd=o.dead||0, st=o.st==null?0.82:o.st, ex=o.ex||0, G=o.g||{}, base=[o.x,o.y,o.s];
    const Tg=(g)=>G[g]||base, Pt=(g,lx,ly)=>{ const t=Tg(g); return [t[0]+lx*t[2],t[1]+ly*t[2]]; };
    const into=(g,f)=>{ const t=Tg(g); ctx.save(); ctx.translate(t[0],t[1]); ctx.scale(t[2],t[2]); f(); ctx.restore(); };
    const c0=mix(o.c0||'#fbcfe8','#cdbbd8',wl), c1=mix(o.c1||'#db2777','#8b6a9a',wl);
    const gk=mix('#5fae57','#b7a45c',Math.max(dd,seg(fr,0.9,1)*0.5)), gks=mix('#3b7d3a','#8a7a3a',dd);
    const rw=lerp(21,118,op)*lerp(1,0.24,wl), ry=lerp(3,20,op)*lerp(1,0.4,wl), rimY=lerp(-160,-186,op)*lerp(1,0.72,wl), tip=lerp(34,0,sm(seg(op,0,0.5)))*(1-wl)+12*wl, sq=lerp(0.55,1,op);
    const ca=(o.ca==null?1:o.ca)*(1-seg(fr,0.08,0.22))*(1-seg(dd,0.3,0.55));
    function sepal(a,len,w,f,s){ ctx.save(); ctx.rotate(a); ctx.beginPath(); ctx.moveTo(-w,0); ctx.quadraticCurveTo(-w*1.5,-len*0.5,0,-len); ctx.quadraticCurveTo(w*1.5,-len*0.5,w,0); ctx.closePath(); ctx.fillStyle=f; ctx.fill(); ctx.strokeStyle=s; ctx.lineWidth=1.1; ctx.stroke(); ctx.restore(); }
    // くき・後ろがわのがく
    into('gaku',()=>{ if(!o.noStem&&ex<0.5){ ctx.globalAlpha=1-ex*2; ctx.strokeStyle='#4d9a45'; ctx.lineWidth=5; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(0,2); ctx.quadraticCurveTo(-3,26,o.sdx||0,o.slen||50); ctx.stroke(); ctx.globalAlpha=1; }
      [-0.3,0,0.3].forEach((a,i)=>sepal(lerp(a,(i-1)*0.5,ex),54,8,mix(gk,'#2f6b34',0.18),gks)); });
    // 花びら
    if(ca>0.01) into('hana',()=>{ ctx.globalAlpha=ca; const fy=rimY+lerp(4,20,op);
      ctx.beginPath(); ctx.moveTo(-12,-14); ctx.lineTo(-18,-90); ctx.bezierCurveTo(-22,-128,-rw*0.72,fy,-rw,rimY);
      if(tip>1.5){ ctx.quadraticCurveTo(-rw*0.7,rimY-tip*0.55,0,rimY-tip); ctx.quadraticCurveTo(rw*0.7,rimY-tip*0.55,rw,rimY); } else ctx.ellipse(0,rimY,rw,ry,0,Math.PI,TAU);
      ctx.bezierCurveTo(rw*0.72,fy,22,-128,18,-90); ctx.lineTo(12,-14); ctx.closePath();
      const gd=ctx.createLinearGradient(0,-14,0,rimY-ry); gd.addColorStop(0,'#ffffff'); gd.addColorStop(0.42,'#ffffff'); gd.addColorStop(0.74,c0); gd.addColorStop(1,c1);
      ctx.fillStyle=gd; ctx.fill(); ctx.strokeStyle=c1; ctx.lineWidth=1.6; ctx.lineJoin='round'; ctx.stroke();
      if(op>0.3&&wl<0.5){ ctx.strokeStyle='rgba(255,255,255,'+(0.5*seg(op,0.3,0.8)*(1-wl*2))+')'; ctx.lineWidth=5; ctx.lineCap='round'; [-2,-1,0,1,2].forEach(k=>{ const a=1.5*Math.PI+k*0.52; ctx.beginPath(); ctx.moveTo(k*6,-92); ctx.quadraticCurveTo(k*rw*0.2,-140,Math.cos(a)*rw*0.97,rimY+Math.sin(a)*ry*0.9); ctx.stroke(); }); }
      if(op<0.45&&wl<0.3){ ctx.strokeStyle=c1; ctx.globalAlpha=ca*(1-op/0.45)*0.55; ctx.lineWidth=1.2; for(let k=0;k<3;k++){ ctx.beginPath(); ctx.moveTo(-rw*0.9,rimY+34-k*30); ctx.quadraticCurveTo(0,rimY+6-k*30,rw*0.9,rimY+4-k*30); ctx.stroke(); } ctx.globalAlpha=ca; }
      if(ex>0.02&&tip<=1.5){ ctx.globalAlpha=ca*ex; ctx.beginPath(); ctx.ellipse(0,rimY,rw,ry,0,0,Math.PI); ctx.strokeStyle=c1; ctx.lineWidth=1.6; ctx.stroke(); }
      if(wl>0.3){ ctx.globalAlpha=ca*seg(wl,0.3,0.8)*0.7; ctx.strokeStyle=c1; ctx.lineWidth=1; for(let k=-2;k<=2;k++){ ctx.beginPath(); ctx.moveTo(k*6,-92); ctx.quadraticCurveTo(k*rw*0.5+Math.sin(k*2)*4,(rimY-92)/2,k*rw*0.35,rimY-tip*0.4); ctx.stroke(); } }
      ctx.globalAlpha=1; });
    // 手前がわのがく（左右）
    into('gaku',()=>{ [-0.66,0.66].forEach((a,i)=>sepal(lerp(a,(i?1:-1),ex),56,8,gk,gks)); });
    // おしべ
    if(!o.noSt) into('oshibe',()=>{ const fl=o.stFly||0; for(let i=0;i<5;i++){ const hh=lerp(62,114,st)+SH[i]*0.6, x1=lerp(SX[i]*0.75*sq,(i-2)*24,ex), x0=lerp(SB[i],(i-2)*24,ex);
        ctx.save(); if(fl>0){ ctx.translate(fl*(70+i*16),-fl*(50+i*12)); ctx.rotate(fl*(0.5+i*0.2)); ctx.globalAlpha=1-seg(fl,0.55,1); }
        ctx.lineCap='round'; ctx.strokeStyle='#a8a29e'; ctx.lineWidth=4.4; ctx.beginPath(); ctx.moveTo(x0,-16); ctx.quadraticCurveTo(x0,-hh*0.5,x1,-hh); ctx.stroke(); ctx.strokeStyle='#fafaf9'; ctx.lineWidth=2.8; ctx.stroke();
        ctx.fillStyle='#fffbeb'; ctx.strokeStyle='#a16207'; ctx.lineWidth=1; ctx.beginPath(); ctx.ellipse(x1,-hh-7,5.6,9.5,(i-2)*0.08,0,TAU); ctx.fill(); ctx.stroke();
        for(let k=0;k<6;k++) dot(x1+(hsh(i*7+k)-0.5)*8,-hh-7+(hsh(i*7+k+3)-0.5)*14,1.2,'#d6a93a');
        ctx.restore(); } });
    // めしべ（先・細い部分・もと）。実になるようす／かれるようす
    into('meshibe',()=>{ const sh=1-0.3*dd, oy=-13-13*fr, orx=(9+18*fr)*sh, ory=(11+17*fr)*sh, down=Math.max(sm(seg(fr,0.06,0.28)),sm(seg(dd,0.3,0.8)));
      const top=lerp(-122,oy-ory-8,down), oc=mix(mix(mix('#d9f99d','#7fb24a',seg(fr,0,0.5)),'#c2a26a',seg(fr,0.9,1)),'#a58f62',dd);
      ctx.lineCap='round'; ctx.strokeStyle='#8f9a6a'; ctx.lineWidth=5; ctx.beginPath(); ctx.moveTo(0,oy-ory+2); ctx.lineTo(0,top); ctx.stroke(); ctx.strokeStyle=mix('#eef7c8','#b9a88a',down); ctx.lineWidth=3.2; ctx.stroke();
      ctx.beginPath(); ctx.ellipse(0,oy,orx,ory,0,0,TAU); ctx.fillStyle=oc; ctx.fill(); ctx.strokeStyle=mix('#4d7c0f','#7c5f2a',Math.max(dd,seg(fr,0.9,1))); ctx.lineWidth=1.3; ctx.stroke();
      if(o.ovule&&fr<0.1&&dd<0.1){ dot(-3.6,oy+1,2.6,'#fffef5'); dot(3.6,oy+1,2.6,'#fffef5'); }
      if(o.seeds&&fr>0.6){ ctx.beginPath(); ctx.ellipse(0,oy,orx*0.78,ory*0.78,0,0,TAU); ctx.fillStyle='#f7f0da'; ctx.fill(); ctx.strokeStyle='#8a7a4a'; ctx.lineWidth=1; ctx.stroke();
        [[-0.36,0.18],[0.36,0.18],[0,-0.32]].forEach(q=>{ ctx.beginPath(); ctx.ellipse(q[0]*orx,oy+q[1]*ory,orx*0.27,ory*0.3,q[0],0,TAU); ctx.fillStyle='#3b2f2a'; ctx.fill(); }); }
      const sr=7.5*(1-0.5*down); dot(0,top-3,sr,mix('#f7fbd0','#a8916a',down)); ctx.strokeStyle='#7c8a4a'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.arc(0,top-3,sr,0,TAU); ctx.stroke();
      const np=Math.round(o.pol||0); for(let k=0;k<np;k++){ const a=k*2.4+0.5, r=sr*(0.35+0.75*hsh(k+3)); dot(Math.cos(a)*r,top-3+Math.sin(a)*r,2,'#f59e0b'); } });
    if(o.hot){ const hh=lerp(62,114,st), ga=lerp(0.66,1,ex);
      addHot('hanabira',Pt('hana',-rw*0.55,rimY+44),24); addHot('hanabira',Pt('hana',rw*0.55,rimY+44),24);
      addHot('gaku',Pt('gaku',-Math.sin(ga)*35,-Math.cos(ga)*35),14); addHot('gaku',Pt('gaku',Math.sin(ga)*35,-Math.cos(ga)*35),14);
      addHot('yaku',Pt('oshibe',lerp(SX[0]*0.75,-48,ex),-hh-7-SH[0]*0.6),13); addHot('yaku',Pt('oshibe',lerp(SX[4]*0.75,48,ex),-hh-7-SH[4]*0.6),13);
      addHot('oshibe',Pt('oshibe',lerp(-12,-48,ex),-hh*0.45),13); addHot('oshibe',Pt('oshibe',lerp(13,48,ex),-hh*0.45),13);
      addHot('saki',Pt('meshibe',0,-125),13); addHot('meshibe',Pt('meshibe',0,-80),12); addHot('moto',Pt('meshibe',0,-13),14); }
    return {stig:Pt('meshibe',0,-125),ov:Pt('meshibe',0,-13-13*fr),an:Pt('oshibe',SX[0]*0.75*sq,-(lerp(62,114,st)+SH[0]*0.6)-7)};
  }

  // ===== ヘチマ（横から見た図）。sex:'m' おばな／'f' めばな。ang=0 で上向き、π で下向き
  const FAN=[-1.26,-0.63,0,0.63,1.26], LOB=[[-8.5,-21],[8.5,-21],[0,-30]], HL0=16, HLM=40, HLF=72, HORG=24;
  function hechima(o){
    const s=o.s, op=o.open==null?1:o.open, wl=o.wilt||0, dd=o.dead||0, f=o.sex==='f', ov=o.ov||1, ovW=o.ovW||1, an=o.ang||0, ca=Math.cos(an), sa=Math.sin(an);
    const Pt=(lx,ly)=>[o.x+(lx*ca-ly*sa)*s,o.y+(lx*sa+ly*ca)*s];
    const L0=HL0, Lov=f?HLF*ov:HLM, hw=8*ovW*(1-0.3*dd), yf=-(L0+Lov);
    const plen=lerp(24,60,op)*lerp(1,0.4,wl), pw=lerp(8,25,op)*lerp(1,0.5,wl), spr=lerp(0.1,1,op)*lerp(1,0.3,wl);
    const pc=mix('#fde047','#a98232',wl), pe=mix('#ca8a04','#7a5c1e',wl), gc=mix('#6fbf52','#c2ad55',dd), gs=mix('#3f8a35','#8a7a3a',dd);
    ctx.save(); ctx.translate(o.x,o.y); ctx.rotate(an); ctx.scale(s,s); ctx.lineCap='round'; ctx.lineJoin='round';
    ctx.strokeStyle=gs; ctx.lineWidth=3.2; ctx.beginPath(); ctx.moveTo(0,0); ctx.lineTo(0,f?-L0:yf); ctx.stroke();
    if(f){ ctx.beginPath(); ctx.moveTo(-hw*0.45,-L0); ctx.bezierCurveTo(-hw*1.3,-L0-Lov*0.25,-hw*1.25,-L0-Lov*0.8,-hw*0.6,yf); ctx.lineTo(hw*0.6,yf); ctx.bezierCurveTo(hw*1.25,-L0-Lov*0.8,hw*1.3,-L0-Lov*0.25,hw*0.45,-L0); ctx.closePath();
      const gd=ctx.createLinearGradient(-hw,0,hw,0); gd.addColorStop(0,mix(gc,'#2f6b34',0.25)); gd.addColorStop(0.45,mix(gc,'#ffffff',0.25)); gd.addColorStop(1,mix(gc,'#2f6b34',0.3)); ctx.fillStyle=gd; ctx.fill(); ctx.strokeStyle=gs; ctx.lineWidth=1.3; ctx.stroke();
      ctx.strokeStyle='rgba(30,80,30,.28)'; ctx.lineWidth=1; [-0.5,0,0.5].forEach(k=>{ ctx.beginPath(); ctx.moveTo(k*hw*0.5,-L0-3); ctx.quadraticCurveTo(k*hw*1.5,-L0-Lov*0.5,k*hw*0.6,yf+3); ctx.stroke(); });
      if(o.seeds){ const y0=-L0-Lov*0.2, y1=-L0-Lov*0.86, n=Math.max(4,Math.round((y0-y1)/12)); ctx.beginPath(); ctx.ellipse(0,(y0+y1)/2,hw*0.7,(y0-y1)/2,0,0,TAU); ctx.fillStyle='#f7f3df'; ctx.fill(); ctx.strokeStyle='#7fa45a'; ctx.lineWidth=1.2; ctx.stroke();
        for(let k=0;k<n;k++){ const yy=lerp(y0-9,y1+9,k/(n-1)); [-1,1].forEach(sd=>{ ctx.beginPath(); ctx.ellipse(sd*hw*0.32,yy,hw*0.2,3.8,0,0,TAU); ctx.fillStyle='#fffdf2'; ctx.fill(); ctx.strokeStyle='#8a7a4a'; ctx.lineWidth=0.9; ctx.stroke(); }); } } }
    // 花びら
    [0,4,1,3,2].forEach(i=>{ const a=FAN[i]*spr+(wl>0?Math.sin(i*2.1)*0.25*wl:0); ctx.save(); ctx.translate(0,yf-1); ctx.rotate(a); ctx.beginPath(); ctx.moveTo(0,0); ctx.bezierCurveTo(-pw*0.9,-plen*0.3,-pw*1.15,-plen*0.98,0,-plen); ctx.bezierCurveTo(pw*1.15,-plen*0.98,pw*0.9,-plen*0.3,0,0);
      ctx.fillStyle=i===2?mix(pc,'#ffffff',0.14):pc; ctx.fill(); ctx.strokeStyle=pe; ctx.lineWidth=1.2; ctx.stroke();
      ctx.strokeStyle='rgba(161,98,7,.35)'; ctx.lineWidth=0.9; ctx.beginPath(); ctx.moveTo(0,-3); ctx.lineTo(0,-plen*0.82); ctx.moveTo(0,-plen*0.3); ctx.lineTo(-pw*0.45,-plen*0.7); ctx.moveTo(0,-plen*0.3); ctx.lineTo(pw*0.45,-plen*0.7); ctx.stroke(); ctx.restore(); });
    // おしべ（おばな）・めしべ（めばな）
    const oa=seg(op,0.3,0.7)*(1-seg(wl,0.3,0.7));
    if(oa>0.01){ ctx.globalAlpha=oa;
      if(f){ ctx.strokeStyle='#65a30d'; ctx.lineWidth=8; ctx.beginPath(); ctx.moveTo(0,yf-1); ctx.lineTo(0,yf-16); ctx.stroke(); ctx.strokeStyle='#bef264'; ctx.lineWidth=5.4; ctx.stroke();
        LOB.forEach(q=>{ ctx.beginPath(); ctx.arc(q[0],yf+q[1],7.8,0,TAU); ctx.fillStyle='#a3e635'; ctx.fill(); ctx.strokeStyle='#4d7c0f'; ctx.lineWidth=1.1; ctx.stroke(); });
        const np=Math.round(o.pol||0); for(let k=0;k<np;k++){ const q=LOB[k%3], a=k*2.3; dot(q[0]+Math.cos(a)*4.6,yf+q[1]+Math.sin(a)*4.6,2,'#fffbe0'); ctx.strokeStyle='#a16207'; ctx.lineWidth=0.6; ctx.stroke(); }
      } else { for(let i=0;i<5;i++){ const a=(i-2)*0.3, x1=Math.sin(a)*25, y1=yf-3-Math.cos(a)*25; ctx.strokeStyle='#ca8a04'; ctx.lineWidth=3.2; ctx.beginPath(); ctx.moveTo(Math.sin(a)*4,yf-3); ctx.lineTo(x1,y1); ctx.stroke();
          ctx.beginPath(); ctx.ellipse(x1,y1-3,5.2,7.4,a,0,TAU); ctx.fillStyle='#f59e0b'; ctx.fill(); ctx.strokeStyle='#b45309'; ctx.lineWidth=1.1; ctx.stroke(); dot(x1+2,y1-6,1.2,'#fff7ae'); dot(x1-2.2,y1-1,1.2,'#fff7ae'); } }
      ctx.globalAlpha=1; }
    // がく
    ctx.fillStyle=gc; ctx.strokeStyle=gs; ctx.lineWidth=1; [-1.0,-0.5,0,0.5,1.0].forEach(a=>{ ctx.save(); ctx.translate(0,yf+2); ctx.rotate(a*lerp(0.5,1,op)); ctx.beginPath(); ctx.moveTo(-3.8,0); ctx.quadraticCurveTo(-4.6,-9,0,-15); ctx.quadraticCurveTo(4.6,-9,3.8,0); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.restore(); });
    ctx.restore();
    if(o.hot){ addHot('hanabira',Pt(-Math.sin(1.26*spr)*plen*0.72,yf-Math.cos(1.26*spr)*plen*0.72),18); addHot('hanabira',Pt(Math.sin(0.63*spr)*plen*0.78,yf-Math.cos(0.63*spr)*plen*0.78),16);
      addHot('gaku',Pt(f?-8:8,yf-3),13); if(f){ addHot('meshibe',Pt(0,yf-HORG),17); addHot('moto',Pt(0,-L0-Lov/2),17); } else addHot('oshibe',Pt(0,yf-HORG-2),17); }
    return {org:Pt(0,yf-HORG),base:Pt(0,yf),ovm:Pt(0,-L0-Lov/2),tip:Pt(0,yf-plen),ov0:Pt(0,-L0),hw:hw*s};
  }

  // ===== 背景・葉・ふくろ・筆
  function sky(){ const g=ctx.createLinearGradient(0,0,0,H); g.addColorStop(0,'#dff3ff'); g.addColorStop(0.7,'#f4fbf0'); g.addColorStop(1,'#e3f3cf'); ctx.fillStyle=g; ctx.fillRect(0,0,W,H); }
  function leaf(x,y,s,rot,col){ ctx.save(); ctx.translate(x,y); ctx.rotate(rot); ctx.scale(s,s); ctx.beginPath(); ctx.moveTo(0,0); ctx.bezierCurveTo(-18,-6,-28,-24,-13,-33); ctx.bezierCurveTo(-9,-44,-3,-46,0,-56); ctx.bezierCurveTo(3,-46,9,-44,13,-33); ctx.bezierCurveTo(28,-24,18,-6,0,0); ctx.fillStyle=col||'#69b25a'; ctx.fill(); ctx.strokeStyle='#3f8a35'; ctx.lineWidth=1; ctx.stroke(); ctx.strokeStyle='rgba(255,255,255,.4)'; ctx.beginPath(); ctx.moveTo(0,-2); ctx.lineTo(0,-46); ctx.moveTo(0,-14); ctx.lineTo(-12,-28); ctx.moveTo(0,-14); ctx.lineTo(12,-28); ctx.stroke(); ctx.restore(); }
  function vine(pts,w){ ctx.strokeStyle='#4d9a45'; ctx.lineWidth=w||5; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(pts[0][0],pts[0][1]); for(let i=1;i<pts.length;i++){ const a=pts[i-1], b=pts[i]; ctx.quadraticCurveTo(a[0]+(b[0]-a[0])*0.5,a[1]+(i%2?-14:14),b[0],b[1]); } ctx.stroke(); }
  function bag(x,y0,y1,hw_,a,col){ if(a<=0.01) return; const up=y1<y0, d=up?-1:1; ctx.globalAlpha=a; ctx.beginPath(); ctx.moveTo(x-9,y0); ctx.bezierCurveTo(x-hw_,y0+d*26,x-hw_-3,y1-d*40,x-hw_*0.8,y1-d*8); ctx.quadraticCurveTo(x,y1+d*8,x+hw_*0.8,y1-d*8); ctx.bezierCurveTo(x+hw_+3,y1-d*40,x+hw_,y0+d*26,x+9,y0); ctx.closePath();
    ctx.fillStyle='rgba(255,255,255,.5)'; ctx.fill(); ctx.strokeStyle='rgba(100,116,139,.9)'; ctx.lineWidth=1.5; ctx.stroke();
    ctx.strokeStyle='rgba(255,255,255,.8)'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(x-hw_*0.55,y0+d*40); ctx.quadraticCurveTo(x-hw_*0.72,(y0+y1)/2,x-hw_*0.5,y1-d*30); ctx.stroke();
    ctx.strokeStyle=col; ctx.lineWidth=4; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(x-10,y0+d*3); ctx.lineTo(x+10,y0+d*3); ctx.stroke(); ctx.beginPath(); ctx.moveTo(x+8,y0+d*3); ctx.lineTo(x+20,y0-d*5); ctx.moveTo(x+8,y0+d*3); ctx.lineTo(x+21,y0+d*10); ctx.stroke(); ctx.globalAlpha=1; }
  function brush(tx_,ty,q,dx,dy){ if(q<=0.01) return; const bx=tx_+dx*(1-q)*70+Math.sin(S.t*14)*2.5*q, by=ty+dy*(1-q)*70+Math.cos(S.t*11)*2*q; ctx.globalAlpha=Math.min(1,q*3); ctx.lineCap='round';
    ctx.strokeStyle='#8b5a2b'; ctx.lineWidth=6; ctx.beginPath(); ctx.moveTo(bx+dx*20,by+dy*20); ctx.lineTo(bx+dx*96,by+dy*96); ctx.stroke(); ctx.strokeStyle='#d1d5db'; ctx.lineWidth=7; ctx.beginPath(); ctx.moveTo(bx+dx*16,by+dy*16); ctx.lineTo(bx+dx*24,by+dy*24); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(bx,by); ctx.lineTo(bx+dx*16-dy*5,by+dy*16+dx*5); ctx.lineTo(bx+dx*16+dy*5,by+dy*16-dx*5); ctx.closePath(); ctx.fillStyle='#57534e'; ctx.fill(); dot(bx+dx*3,by+dy*3,3.4,'#fde047'); ctx.globalAlpha=1; }
  function tweezers(x,y,q){ if(q<=0.01) return; ctx.globalAlpha=Math.min(1,q*3); ctx.strokeStyle='#64748b'; ctx.lineWidth=3; ctx.lineCap='round'; const ox=(1-q)*40, oy=-(1-q)*40; ctx.beginPath(); ctx.moveTo(x+ox,y+oy); ctx.lineTo(x+ox+52,y+oy-58); ctx.moveTo(x+ox+4,y+oy+2); ctx.lineTo(x+ox+62,y+oy-50); ctx.stroke(); ctx.globalAlpha=1; }

  // ===== ① 花のつくり
  const LAB={asagao:{hanabira:[14,126,0],yaku:[12,218,0],oshibe:[20,300,0],gaku:[44,386,0],saki:[304,186,1],meshibe:[308,264,1],moto:[288,398,1]},
    hechima:{hanabira:[6,150,0],oshibe:[124,150,0],gaku:[150,304,0],meshibe:[330,150,1],moto:[176,346,1]}};
  function drawTsukuri(){
    const g=ctx.createLinearGradient(0,0,0,H); g.addColorStop(0,'#eef8ff'); g.addColorStop(1,'#fffbea'); ctx.fillStyle=g; ctx.fillRect(0,0,W,H);
    hot=[]; const pl=S.pl.tsukuri, e=sm(S.exT), q=S.quiz;
    if(pl==='asagao'){ const bx=212, by=412, s0=1.58;
      const gg=e>0?{gaku:[lerp(bx,88,e),lerp(by,206,e),lerp(s0,1.0,e)],hana:[lerp(bx,296,e),lerp(by,228,e),lerp(s0,0.8,e)],oshibe:[lerp(bx,108,e),lerp(by,414,e),lerp(s0,1.05,e)],meshibe:[lerp(bx,316,e),lerp(by,414,e),lerp(s0,1.05,e)]}:null;
      asagao({x:bx,y:by,s:s0,g:gg,ex:e,hot:e<0.05,ovule:chu(),slen:40});
      if(e>0.55){ ctx.globalAlpha=seg(e,0.55,1); const nm=[['① がく（5まい）',88,232,'#15803d'],['② '+L('花びら','花弁')+'（5まいがつながっている）',296,254,'#db2777'],['③ おしべ（5本）',108,440,'#b45309'],['④ めしべ（1本）',316,440,'#0e7490']];
        nm.forEach(n=>{ const w=tw_(n[0],12.5,true)+14, x=clamp(n[1]-w/2,4,SW-w-4); box(x,n[2]-16,w,23,8,'#fff',n[3],1.8); tx(n[0],x+7,n[2],12.5,'#0f172a','left',true); });
        tx('花の外がわから順に ①→②→③→④',14,66,12.5,'#334155','left',true,'#fff'); ctx.globalAlpha=1; }
    } else { vine([[-10,440],[110,448],[230,438],[330,452],[434,440]],6); leaf(40,446,1.0,-0.5); leaf(208,444,0.9,0.3); leaf(404,448,1.0,0.6);
      ctx.strokeStyle='#4d9a45'; ctx.lineWidth=4; ctx.beginPath(); ctx.moveTo(112,358); ctx.quadraticCurveTo(106,404,96,446); ctx.moveTo(312,408); ctx.quadraticCurveTo(316,430,326,450); ctx.stroke();
      hechima({x:112,y:360,s:1.5,sex:'m',hot:true}); hechima({x:312,y:410,s:1.5,sex:'f',hot:true});
      tag('おばな',56,404,'#b45309'); tag('めばな',376,404,'#0e7490'); }
    // クイズ／名前の表示／おした場所
    if(q.on&&q.id){ const s=pname(q.id), ok=q.ans===q.id;
      if(q.ans){ hot.filter(h=>h.id===q.id).forEach(h=>{ ctx.strokeStyle='#16a34a'; ctx.lineWidth=3; ctx.beginPath(); ctx.arc(h.x,h.y,h.r+5+Math.sin(S.t*6)*1.5,0,TAU); ctx.stroke(); });
        box(8,56,SW-16,50,10,ok?'#dcfce7':'#fee2e2',ok?'#16a34a':'#dc2626',2); tx(ok?'○ 正かい！ 「'+s+'」':'× ざんねん。「'+s+'」は緑の丸のところ',18,77,14,'#0f172a','left',true); tx('画面をおすと、次の問題',18,97,12,'#334155','left',true); }
      else { box(8,56,SW-16,50,10,'#fff','#0e7490',2); tx('クイズ：「'+s+'」はどこ？',18,77,14.5,'#0f172a','left',true); tx('図の中の、その部分を指でおそう',18,97,12,'#334155','left',true); } }
    else if(S.names&&e<0.05){ const Lb=LAB[pl]; Object.keys(Lb).forEach(id=>{ const hs=hot.filter(h=>h.id===id); if(!hs.length) return; const h=Lb[id][2]?hs[hs.length-1]:hs[0]; const nm=pname(id), lw=tw_(nm,13,true)+16; leader(nm,Math.min(Lb[id][0],SW-5-lw),Lb[id][1],h.x,h.y,PART[id].c,S.sel&&S.sel.id===id); }); }
    else if(e<0.05){ hot.forEach(h=>{ if(seen[h.id]) return; ctx.setLineDash([4,4]); ctx.strokeStyle='rgba(14,116,144,.8)'; ctx.lineWidth=1.6; ctx.beginPath(); ctx.arc(h.x,h.y,h.r+2+Math.sin(S.t*3)*1.5,0,TAU); ctx.stroke(); ctx.setLineDash([]); });
      if(S.sel){ const h=S.sel, s=pname(h.id), w=tw_(s,13,true)+16; ctx.strokeStyle=PART[h.id].c; ctx.lineWidth=2.5; ctx.beginPath(); ctx.arc(h.x,h.y,15,0,TAU); ctx.stroke(); leader(s,clamp(h.x-w/2,6,SW-w-6),h.y-58<56?h.y+24:h.y-58,h.x,h.y,PART[h.id].c,true); } }
    head(pl==='asagao'?'アサガオの花（切って中を見た図）':'ヘチマの花（おばなと めばな）',q.on?null:(e>0.5?null:'点線の丸をおすと、名前とはたらきが出る'));
    if(!q.on&&e<0.05) hint('👆 花の部分を指でおす');
    const sel=S.sel&&!q.on?S.sel.id:null, hm=pl==='hechima';
    panel({title:'① 花のつくり',sub:pl==='asagao'?'アサガオ':'ヘチマ',
      body:[sel?{h:pname(sel),t:pdesc(sel,hm),col:'#fde68a'}:{h:pl==='asagao'?'1つの花に両方ある':'花が2種類ある',t:pl==='asagao'?'アサガオは、1つの花に、おしべ5本とめしべ1本がある。外がわから、がく・'+L('花びら','花弁')+'・おしべ・めしべの順についている。':'ヘチマは、おしべだけがある「おばな」と、めしべだけがある「めばな」が、同じ株に別々にさく。めばなは、花の下にふくらみがある。'},
        {h:'おぼえよう',col:'#86efac',t:L('花粉がめしべの先につくことを「受粉」という。受粉すると、めしべのもとが実になり、中に種子ができる。','花粉が柱頭につくことを受粉という。受粉して受精すると、子房は果実に、胚珠は種子になる。')},
        q.on?{h:'名前クイズ',col:'#7dd3fc',t:q.n+'問中 '+q.ok+'問 正かい',c:'名前クイズ：'+q.n+'問中 '+q.ok+'問 正かい。'}:{h:'ためしてみよう',col:'#7dd3fc',t:pl==='asagao'?'「分解してならべる」で、花の部分を外がわから順にならべられる。':'おばなと めばなで、ちがうところを3つさがそう。'}]});
  }
  function newQ(){ const ids=[]; hot.forEach(h=>{ if(ids.indexOf(h.id)<0) ids.push(h.id); }); if(!ids.length) return; let id=ids[Math.floor(Math.random()*ids.length)], n=0; while(ids.length>1&&id===S.quiz.id&&n++<20) id=ids[Math.floor(Math.random()*ids.length)]; S.quiz.id=id; S.quiz.ans=null; S.quiz.t=0; }
  function startQuiz(){ S.names=false; S.ex=false; S.exT=0; S.sel=null; S.quiz.on=false; draw(); S.quiz.on=true; newQ(); }

  // ===== ② 受粉：こん虫（ヘチマ）
  const MALE={x:106,y:404,s:1.4,sex:'m'}, FEM={x:316,y:440,s:1.4,sex:'f'}, MORG=[MALE.x,MALE.y-(HL0+HLM+HORG)*MALE.s], FORG=[FEM.x,FEM.y-(HL0+HLF+HORG)*FEM.s];
  const bee={x:212,y:130,vx:0,vy:0,dir:1,tg:null,free:null,hold:0,idle:0,carry:0,auto:true,msg:'',msgT:0};
  let puffs=[];
  function beeSay(s){ bee.msg=s; bee.msgT=2.6; }
  function beeStep(dt){ let goal; if(bee.tg==='m') goal=[MORG[0]+3,MORG[1]-9]; else if(bee.tg==='f') goal=[FORG[0]-3,FORG[1]-9]; else if(bee.free) goal=bee.free; else goal=[212+Math.sin(S.t*0.7)*110,128+Math.sin(S.t*1.1)*26];
    const dx=goal[0]-bee.x, dy=goal[1]-bee.y, d=Math.hypot(dx,dy)||1, sp=Math.min(170,d*3.2);
    bee.vx+=(dx/d*sp-bee.vx)*Math.min(1,dt*4); bee.vy+=(dy/d*sp-bee.vy)*Math.min(1,dt*4); bee.x+=bee.vx*dt; bee.y+=bee.vy*dt+Math.sin(S.t*9)*0.3; if(Math.abs(bee.vx)>10) bee.dir=bee.vx>0?1:-1;
    bee.msgT=Math.max(0,bee.msgT-dt); puffs.forEach(p=>{ p.t+=dt; p.x+=p.vx*dt; p.y+=p.vy*dt; p.vy+=40*dt; }); puffs=puffs.filter(p=>p.t<0.9);
    if(bee.tg&&d<12){ const h0=bee.hold; bee.hold+=dt;
      if(bee.tg==='m'){ if(bee.hold>0.2){ bee.carry=Math.min(8,bee.carry+dt*9); if(Math.random()<dt*14) puffs.push({x:MORG[0]+rnd(-12,12),y:MORG[1]+rnd(-8,6),vx:rnd(-20,20),vy:rnd(-30,0),t:0}); } if(h0<0.2&&bee.hold>=0.2) beeSay('体に花粉がついた');
        if(bee.hold>1.5){ bee.hold=0; bee.tg=bee.auto?'f':null; bee.free=null; bee.idle=0; } }
      else { if(h0<0.25&&bee.hold>=0.25){ if(bee.carry>0.5){ const k=Math.min(4,Math.round(bee.carry/2)); const first=S.stig<1; S.stig=Math.min(14,S.stig+k); bee.carry=Math.max(0,bee.carry-k*2); beeSay('花粉が'+L('めしべの先','柱頭')+'についた'); if(first) toast('受粉した！ 花粉が'+L('めしべの先','柱頭')+'についた'); updStats(); } else beeSay('花粉をもっていない…'); }
        if(bee.hold>1.5){ bee.hold=0; bee.tg=bee.auto?'m':null; bee.free=null; bee.idle=0; } } }
    else if(!bee.tg&&bee.auto){ bee.idle+=dt; if(bee.idle>0.9){ bee.tg='m'; bee.idle=0; bee.hold=0; } }
  }
  function drawBee(b){ ctx.save(); ctx.translate(b.x,b.y); ctx.scale(b.dir*1.25,1.25); ctx.rotate(clamp(b.vy*0.004,-0.4,0.4));
    const fl=Math.sin(S.t*60)*0.5; ctx.fillStyle='rgba(186,230,253,.75)'; ctx.strokeStyle='#7dd3fc'; ctx.lineWidth=0.8; [[-3,-8,-0.5+fl],[2,-8,0.2+fl]].forEach(w=>{ ctx.save(); ctx.translate(w[0],w[1]+3); ctx.rotate(w[2]); ctx.beginPath(); ctx.ellipse(0,-8,4.2,9,0,0,TAU); ctx.fill(); ctx.stroke(); ctx.restore(); });
    ctx.strokeStyle='#1f2937'; ctx.lineWidth=1; ctx.beginPath(); [[-4,5],[1,5],[5,5]].forEach(q=>{ ctx.moveTo(q[0],3); ctx.lineTo(q[0]-1,q[1]+4); }); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(-7,0,9,6.5,0,0,TAU); ctx.fillStyle='#fbbf24'; ctx.fill(); ctx.save(); ctx.clip(); ctx.fillStyle='#1f2937'; ctx.fillRect(-11,-8,3,16); ctx.fillRect(-5.5,-8,3,16); ctx.restore(); ctx.strokeStyle='#92400e'; ctx.lineWidth=0.8; ctx.beginPath(); ctx.ellipse(-7,0,9,6.5,0,0,TAU); ctx.stroke();
    dot(4,0,5.6,'#b7791f'); dot(10.5,-0.5,4.1,'#1f2937'); dot(11.8,-1.6,1.1,'#fff'); ctx.strokeStyle='#1f2937'; ctx.lineWidth=0.9; ctx.beginPath(); ctx.moveTo(12,-4); ctx.lineTo(15,-9); ctx.moveTo(10.5,-4.5); ctx.lineTo(12,-10); ctx.stroke();
    const n=Math.round(b.carry); for(let k=0;k<n;k++) dot(-2+hsh(k)*10,-3+hsh(k+9)*8,1.3,'#fff7ae');
    ctx.restore(); }
  function drawBeeScene(){ sky(); hot=[];
    ctx.strokeStyle='rgba(120,113,108,.25)'; ctx.lineWidth=1; for(let i=-4;i<12;i++){ ctx.beginPath(); ctx.moveTo(i*56,60); ctx.lineTo(i*56+200,H); ctx.moveTo(i*56+200,60); ctx.lineTo(i*56,H); ctx.stroke(); }
    vine([[-10,452],[100,458],[210,446],[320,460],[434,450]],6); leaf(36,458,1.1,-0.5); leaf(214,452,1.0,0.25); leaf(260,458,0.8,-0.7); leaf(406,458,1.1,0.6); leaf(170,400,0.7,-1.1,'#7cc06a');
    ctx.strokeStyle='#4d9a45'; ctx.lineWidth=4; ctx.beginPath(); ctx.moveTo(MALE.x,MALE.y-2); ctx.quadraticCurveTo(100,430,92,456); ctx.moveTo(FEM.x,FEM.y-2); ctx.quadraticCurveTo(322,448,330,458); ctx.stroke();
    hechima(MALE); hechima(Object.assign({pol:S.stig},FEM));
    tag('おばな',MALE.x+48,MALE.y-6,'#b45309'); tag('めばな',FEM.x+66,FEM.y-22,'#0e7490');
    puffs.forEach(p=>dot(p.x,p.y,1.6,'rgba(250,204,21,'+(1-p.t/0.9)+')'));
    // めしべの先を大きくして見たところ
    inset(346,112,54,'#f7fee7',()=>{ [[-21,10],[21,10],[0,-17]].forEach(q=>{ ctx.beginPath(); ctx.arc(q[0],q[1],23,0,TAU); ctx.fillStyle='#a3e635'; ctx.fill(); ctx.strokeStyle='#4d7c0f'; ctx.lineWidth=1.5; ctx.stroke(); });
      const n=Math.round(S.stig); for(let k=0;k<n;k++){ const q=[[-21,10],[21,10],[0,-17]][k%3], a=k*2.3+1, r=6+hsh(k+5)*11; ctx.save(); ctx.translate(q[0]+Math.cos(a)*r,q[1]+Math.sin(a)*r); ctx.rotate(hsh(k+2)*3); ctx.beginPath(); ctx.ellipse(0,0,6,2.8,0,0,TAU); ctx.fillStyle='#eef0a0'; ctx.fill(); ctx.strokeStyle='#7a8a2a'; ctx.lineWidth=0.9; ctx.stroke(); ctx.restore(); } },FORG,'#0e7490');
    box(268,169,152,35,8,'rgba(255,255,255,.94)',null); tx(L('めしべの先','柱頭')+'（大きくした図）',344,183,11.5,'#155e75','center',true); tx('花粉 '+Math.round(S.stig)+' つぶ',344,198,12.5,S.stig>0?'#b45309':'#64748b','center',true);
    drawBee(bee);
    if(bee.msgT>0){ const w=tw_(bee.msg,12.5,true)+16, x=clamp(bee.x-w/2,6,SW-w-6), y=bee.y-44; ctx.globalAlpha=Math.min(1,bee.msgT*2); box(x,y,w,24,10,'#fff','#b45309',1.6); tx(bee.msg,x+8,y+17,12.5,'#7c2d12','left',true); ctx.globalAlpha=1; }
    head('こん虫が花粉を運ぶ','ハチは、みつや花粉を集めに花へ来る'); hint('👆 花をおすと、ハチがその花へ飛ぶ');
    panel({title:'② 受粉',sub:'こん虫が運ぶ（ヘチマ）',rows:[['おばなで体に花粉がつく',bee.carry>0.5||S.stig>0?2:(bee.tg==='m'?1:0)],['めばなへ飛ぶ',S.stig>0?2:(bee.tg==='f'?1:0)],[L('めしべの先','柱頭')+'に花粉がつく',S.stig>0?2:0]],
      body:[{h:S.stig>0?'受粉した！':'受粉とは',col:S.stig>0?'#86efac':'#fde68a',t:'花粉が'+L('めしべの先','めしべの柱頭')+'につくことを「受粉」という。ヘチマは、おばなの花粉を、こん虫がめばなに運ぶ。'},
        {h:'ハチの体の花粉',col:'#7dd3fc',t:Math.round(bee.carry)+' つぶ（図の数）。おばな→めばなの順に行くと受粉する。めばなだけに行っても受粉しない。',c:'ハチが、おばな→めばなの順に行くと受粉する。めばなだけに行っても受粉しない。'},
        {h:'このあと',t:'受粉すると、'+L('めしべのもと','子房')+'が育って実になる（④で見られる）。'}]});
  }

  // ===== ② 受粉：風（トウモロコシ）
  const CORN=[{x:92,base:442,h:300,dir:1},{x:318,base:442,h:288,dir:-1}];
  CORN.forEach(c=>{ c.top=[c.x,c.base-c.h]; c.ey=c.base-c.h*0.46; c.etip=[c.x+c.dir*27.5,c.ey-33]; c.silk=[c.x+c.dir*42,c.ey-44]; });
  let parts=[], stuck=[], gust=0, emitAcc=0;
  function windV(){ return S.wind*0.9+(gust>0?60*Math.min(1,gust):0); }
  function windStep(dt){ gust=Math.max(0,gust-dt); const wv=windV(); emitAcc+=dt*(9+wv*0.22);
    while(emitAcc>1){ emitAcc-=1; const c=CORN[Math.random()<0.6?0:1], a=rnd(-0.9,0.9), r=rnd(8,44); parts.push({x:c.top[0]+Math.sin(a)*r,y:c.top[1]-Math.cos(a)*r+rnd(0,8),vy:rnd(20,40),k:rnd(0.55,1.25),ph:rnd(0,6)}); }
    parts.forEach(p=>{ const gg=0.65+0.35*Math.sin(S.t*1.3+p.ph); p.x+=wv*p.k*gg*dt+Math.sin(S.t*3+p.ph)*8*dt; p.y+=(p.vy+Math.sin(S.t*2.2+p.ph*2)*10)*dt;
      CORN.forEach((c,ci)=>{ if(!p.dead&&Math.hypot(p.x-c.silk[0],(p.y-c.silk[1])*0.8)<17&&Math.random()<0.55){ p.dead=1; if(stuck.length<44) stuck.push({c:ci,dx:p.x-c.silk[0],dy:p.y-c.silk[1]}); if(S.cornN===0) toast('ひげ（めしべ）の先に花粉がついた＝受粉'); S.cornN++; } }); });
    parts=parts.filter(p=>!p.dead&&p.y<438&&p.x<SW+20); if(parts.length>280) parts.splice(0,parts.length-280); }
  function drawCorn(c){ const wv=windV(), sway=Math.sin(S.t*1.6+c.x)*wv*0.035+wv*0.05, tx0=c.x+sway, ty0=c.base-c.h;
    const sp=(f)=>[c.x+sway*f*f,c.base-c.h*f];
    ctx.lineCap='round'; ctx.strokeStyle='#5aa046'; ctx.lineWidth=9; ctx.beginPath(); ctx.moveTo(c.x,c.base); ctx.quadraticCurveTo(c.x,c.base-c.h*0.5,tx0,ty0); ctx.stroke(); ctx.strokeStyle='rgba(255,255,255,.25)'; ctx.lineWidth=2.5; ctx.stroke();
    [0.16,0.32,0.52,0.68,0.84].forEach((f,i)=>{ const d=(i%2?1:-1)*c.dir, p=sp(f), bend=wv*0.12, ex_=p[0]+d*(92-i*6)+bend, ey_=p[1]+16+Math.sin(S.t*1.8+i)*3; ctx.beginPath(); ctx.moveTo(p[0],p[1]); ctx.quadraticCurveTo(p[0]+d*48+bend*0.4,p[1]-44,ex_,ey_); ctx.quadraticCurveTo(p[0]+d*44+bend*0.4,p[1]-26,p[0],p[1]+10); ctx.closePath(); ctx.fillStyle=i%2?'#63ab4c':'#58a043'; ctx.fill(); ctx.strokeStyle='#3f8a35'; ctx.lineWidth=1; ctx.stroke(); });
    // おばな（てっぺんのほ）
    for(let i=0;i<8;i++){ const a=(i-3.5)*0.27+wv*0.004, Lb=42-Math.abs(i-3.5)*3, x1=tx0+Math.sin(a)*Lb, y1=ty0-Math.cos(a)*Lb; ctx.strokeStyle='#c9b560'; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(tx0,ty0+4); ctx.quadraticCurveTo(tx0+Math.sin(a)*Lb*0.4,ty0-Lb*0.5,x1,y1); ctx.stroke(); for(let k=2;k<6;k++){ const u=k/6; dot(tx0+Math.sin(a)*Lb*u+((k%2)?2:-2),ty0-Math.cos(a)*Lb*u+2,1.7,'#e8d98a'); } }
    // めばな（実になるところ）と、ひげ（めしべ）
    const e0=sp(0.46); ctx.save(); ctx.translate(e0[0]+c.dir*13,e0[1]); ctx.rotate(c.dir*0.42); ctx.beginPath(); ctx.ellipse(0,0,11,36,0,0,TAU); ctx.fillStyle='#93cf68'; ctx.fill(); ctx.strokeStyle='#4f8f3a'; ctx.lineWidth=1.3; ctx.stroke(); ctx.strokeStyle='rgba(60,120,50,.5)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(-4,30); ctx.quadraticCurveTo(-7,0,-2,-34); ctx.moveTo(4,30); ctx.quadraticCurveTo(7,0,2,-34); ctx.stroke(); ctx.restore();
    ctx.lineWidth=1.2; for(let i=0;i<13;i++){ const a=-1.2+i*0.2, bend=wv*0.06; ctx.strokeStyle=i%3?'#f0dea0':'#e9c8b4'; ctx.beginPath(); ctx.moveTo(c.etip[0],c.etip[1]); ctx.quadraticCurveTo(c.etip[0]+c.dir*10+bend,c.etip[1]-18,c.silk[0]+Math.cos(a)*c.dir*16+bend,c.silk[1]-Math.sin(a)*12+6+Math.sin(S.t*2+i)*1.5); ctx.stroke(); }
  }
  function drawWind(){ sky(); hot=[]; ctx.fillStyle='#b9d98a'; ctx.fillRect(0,438,W,H-438); ctx.fillStyle='#9a7b4f'; ctx.fillRect(0,446,W,H-446);
    const wv=windV(); ctx.strokeStyle='rgba(100,150,200,'+Math.min(0.5,0.1+wv/250)+')'; ctx.lineWidth=1.5; ctx.lineCap='round'; for(let i=0;i<9;i++){ const y=70+i*38+Math.sin(i*2.3)*10, x=((S.t*(30+wv*1.6)+i*97)%(SW+160))-80, len=14+wv*0.45; ctx.beginPath(); ctx.moveTo(x,y); ctx.quadraticCurveTo(x+len*0.5,y-4,x+len,y); ctx.stroke(); }
    CORN.forEach(drawCorn);
    stuck.forEach(s=>{ const c=CORN[s.c]; pg(c.silk[0]+s.dx*0.8,c.silk[1]+s.dy*0.7+4,2); });
    parts.forEach(p=>dot(p.x,p.y,1.7,'#eab308'));
    tag('おばな',CORN[0].top[0]+62,CORN[0].top[1]-22,'#b45309'); tag('めばな（ひげ＝めしべ）',212,CORN[1].ey-74,'#0e7490');
    // 実（受粉しためばなだけが、つぶになる）
    box(140,356,144,78,10,'rgba(255,255,255,.96)','#b45309',1.8); tx('ひげ1本1本が、めしべ',212,373,11.5,'#7c2d12','center',true);
    const n=Math.min(30,S.cornN); for(let k=0;k<30;k++){ const i=k%10, j=Math.floor(k/10), on=hsh(k+3)*30<n; ctx.beginPath(); ctx.ellipse(158+i*12,388+j*11,5.2,4.6,0,0,TAU); ctx.fillStyle=on?'#facc15':'#f5f5f4'; ctx.fill(); ctx.strokeStyle=on?'#b45309':'#c8c2b8'; ctx.lineWidth=0.9; ctx.stroke(); }
    tx('受粉したところだけ実る',212,428,11,'#7c2d12','center',true);
    head('風が花粉を運ぶ','トウモロコシは、おばなが上、めばなが下'); hint('👆 画面をおすと、強い風がふく');
    panel({title:'② 受粉',sub:'風が運ぶ（トウモロコシ）',rows:[['おばなから花粉が出る',2],['風にのって飛ぶ',S.wind>10||gust>0?2:1],['ひげ（めしべ）につく',S.cornN>0?2:0]],
      body:[{h:'ひげは めしべ',t:'トウモロコシのひげの1本1本がめしべ。めばながたくさん集まっていて、受粉しためばなだけが、つぶ（実）になる。'},
        {h:'ついた花粉',col:'#7dd3fc',t:S.cornN+' つぶ（図の数）。風の強さを変えて、とどき方をくらべよう。',c:'風の強さを変えて、花粉のとどき方をくらべよう。'},
        {h:'風で運ばれる花',t:'マツやスギなども、花粉が風で運ばれる。'}]});
  }

  // ===== ② 受粉：同じ花の花粉がつく（アサガオ）
  function drawSelf(){ const g=ctx.createLinearGradient(0,0,0,H); g.addColorStop(0,'#eef8ff'); g.addColorStop(1,'#fffbea'); ctx.fillStyle=g; ctx.fillRect(0,0,W,H); hot=[];
    const p=S.self/100, open=sm(seg(p,0.2,0.85)), st=lerp(0.3,1,sm(seg(p,0.05,0.75))), pol=Math.round(12*seg(p,0.72,0.98));
    const r=asagao({x:212,y:420,s:1.5,open:open,st:st,pol:pol,ca:lerp(0.5,1,open),slen:34});
    leader(L('めしべの先','柱頭'),292,r.stig[1]-40,r.stig[0],r.stig[1],'#0e7490',pol>0); leader(L('おしべの先','やく')+'（花粉）',18,r.an[1]-14,r.an[0],r.an[1],'#b45309',false);
    if(pol>0){ const a=seg(p,0.72,0.8); ctx.globalAlpha=a; box(116,60,192,30,15,'#dcfce7','#16a34a',2); tx('受粉！ 花粉がついた',212,80,14,'#14532d','center',true); ctx.globalAlpha=1; }
    head('同じ花の花粉がつく（アサガオ）','切って中を見た図'); hint('👆 スライダーで、つぼみ → 花が開く');
    panel({title:'② 受粉',sub:'同じ花の花粉（アサガオ）',rows:[['つぼみ：おしべは短い',p>=0.2?2:1],['おしべがのびる',p>=0.72?2:(p>=0.2?1:0)],[L('めしべの先','柱頭')+'に花粉がつく',pol>=12?2:(pol>0?1:0)]],
      body:[{h:'自分の花粉で受粉',t:'アサガオは、同じ花のおしべの花粉が'+L('めしべの先','柱頭')+'について受粉する（自家受粉）。'},
        {h:'だから実験では',col:'#7dd3fc',t:'花粉をつけない花を用意するには、つぼみのうちに、おしべを全部取りのぞく（④で見られる）。'},
        {h:'図について',t:'花粉がつく時期は目安。つぼみが開くにつれて近づくようにかいている。'}]});
  }

  // ===== ③ 花粉管と受精（中学）
  function mkPath(pts){ const d=[]; for(let i=0;i<pts.length-1;i++){ const p0=pts[Math.max(0,i-1)], p1=pts[i], p2=pts[i+1], p3=pts[Math.min(pts.length-1,i+2)];
      for(let k=0;k<14;k++){ const t=k/14, t2=t*t, t3=t2*t, c=(j)=>0.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3); d.push([c(0),c(1)]); } }
    d.push(pts[pts.length-1]); const Ls=[0]; for(let i=1;i<d.length;i++) Ls.push(Ls[i-1]+Math.hypot(d[i][0]-d[i-1][0],d[i][1]-d[i-1][1])); const len=Ls[Ls.length-1];
    const at=(u)=>{ const s=clamp(u,0,1)*len; let i=1; while(i<Ls.length-1&&Ls[i]<s) i++; const a=d[i-1], b=d[i], t=(s-Ls[i-1])/((Ls[i]-Ls[i-1])||1); return [lerp(a[0],b[0],t),lerp(a[1],b[1],t)]; };
    const stroke=(u)=>{ const s=clamp(u,0,1)*len; ctx.beginPath(); ctx.moveTo(d[0][0],d[0][1]); for(let i=1;i<d.length&&Ls[i]<=s;i++) ctx.lineTo(d[i][0],d[i][1]); const e=at(u); ctx.lineTo(e[0],e[1]); ctx.stroke(); };
    return {at:at,stroke:stroke,len:len}; }
  const PX=138;
  const TUBE=mkPath([[PX-6,70],[PX-3,96],[PX,170],[PX-1,246],[PX-22,272],[PX-48,330],[PX-36,386],[PX-9,400],[PX,390],[PX,372]]);
  const TUBE2=mkPath([[PX+10,71],[PX+6,98],[PX+5,150],[PX+5,206]]), TUBE3=mkPath([[PX-18,75],[PX-9,100],[PX-7,152]]);
  const KROWS=[['花粉が柱頭につく（受粉）',2],['花粉管がのびる',12],['精細胞が花粉管の中を進む',26],['花粉管が胚珠にとどく',55],['受精（核が合体する）',64],['受精卵→胚、胚珠→種子',76],['子房→果実',90]];
  const KTXT=['花粉が、めしべの先の柱頭につくことを受粉という。','受粉した花粉から、花粉管が、子房の中の胚珠に向かってのびていく。','花粉管の中を、精細胞が運ばれていく。','花粉管の先が、胚珠の中の卵細胞のそばにとどく。','精細胞の核と卵細胞の核が合体することを受精という。受精した卵細胞を受精卵という。','受精卵は細胞分裂をくり返して胚になる。胚珠全体は種子になる。','子房は成長して果実になる。果実の中に種子がある。'];
  function kanStep(){ const v=S.kan; let k=-1; KROWS.forEach((r,i)=>{ if(v>=r[1]) k=i; }); return k; }
  function drawKan(){ const p=S.kan/100; ctx.fillStyle='#fffdf6'; ctx.fillRect(0,0,W,H); hot=[];
    const fin=sm(seg(p,0.78,1)), fade=1-sm(seg(p,0.74,0.92)), wi=sm(seg(p,0.8,1));
    // 花びら・おしべ（受精のあと、しおれて落ちる）
    if(fade>0.01){ ctx.globalAlpha=fade; [-1,1].forEach(sd=>{ ctx.save(); ctx.translate(PX+sd*94,268+(1-fade)*46); ctx.rotate(sd*(0.3+(1-fade)*0.5)); ctx.beginPath(); ctx.ellipse(0,0,46,152,0,0,TAU); ctx.fillStyle='rgba(249,168,212,.3)'; ctx.fill(); ctx.strokeStyle='rgba(219,39,119,.45)'; ctx.lineWidth=1.5; ctx.stroke(); ctx.restore();
        ctx.strokeStyle='#c9c2b2'; ctx.lineWidth=3; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(PX+sd*26,424); ctx.quadraticCurveTo(PX+sd*44,250,PX+sd*72,120); ctx.stroke();
        ctx.beginPath(); ctx.ellipse(PX+sd*72,108,9,15,sd*0.2,0,TAU); ctx.fillStyle='#fde68a'; ctx.fill(); ctx.strokeStyle='#a16207'; ctx.lineWidth=1.3; ctx.stroke(); for(let k=0;k<6;k++) dot(PX+sd*72+(hsh(k)-0.5)*12,108+(hsh(k+4)-0.5)*22,1.3,'#ca8a04'); }); ctx.globalAlpha=1; }
    // くき・がく
    ctx.strokeStyle='#4d9a45'; ctx.lineWidth=9; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(PX,432); ctx.lineTo(PX,H+6); ctx.stroke();
    [-1,1].forEach(sd=>{ ctx.beginPath(); ctx.moveTo(PX+sd*8,434); ctx.quadraticCurveTo(PX+sd*60,440,PX+sd*86,400); ctx.quadraticCurveTo(PX+sd*50,412,PX+sd*10,420); ctx.closePath(); ctx.fillStyle='#69b25a'; ctx.fill(); ctx.strokeStyle='#3f8a35'; ctx.lineWidth=1.2; ctx.stroke(); });
    // 子房・胚珠
    const sc=1+0.09*fin; ctx.save(); ctx.translate(PX,428); ctx.scale(sc,sc); ctx.translate(-PX,-428);
    ctx.beginPath(); ctx.ellipse(PX,338,76,90,0,0,TAU); ctx.fillStyle=mix('#b7e09a','#f2b56b',fin); ctx.fill(); ctx.strokeStyle=mix('#5a9a3e','#b4691f',fin); ctx.lineWidth=2; ctx.stroke();
    ctx.beginPath(); ctx.ellipse(PX,338,63,77,0,0,TAU); ctx.fillStyle=mix('#f0fbe6','#fdeccf',fin); ctx.fill();
    ctx.strokeStyle='#c2d48a'; ctx.lineWidth=7; ctx.beginPath(); ctx.moveTo(PX+22,376); ctx.quadraticCurveTo(PX+34,396,PX+30,412); ctx.stroke();
    ctx.beginPath(); ctx.ellipse(PX,338,36,46,0,0,TAU); ctx.fillStyle=mix('#fff6cf','#c98f4e',fin); ctx.fill(); ctx.strokeStyle=mix('#b59b3b','#7a4a1e',fin); ctx.lineWidth=1.8; ctx.stroke();
    ctx.globalAlpha=0.5*(1-fin); ctx.beginPath(); ctx.ellipse(PX,336,27,36,0,0.62*Math.PI,2.38*Math.PI); ctx.stroke(); ctx.globalAlpha=1;
    if(p<0.74){ dot(PX,368,9,'#fde68a'); ctx.strokeStyle='#b45309'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.arc(PX,368,9,0,TAU); ctx.stroke(); dot(PX,368,3.6,p>=0.68?'#c026d3':'#ef4444'); }
    else { const r=lerp(7,17,fin); ctx.beginPath(); ctx.ellipse(PX,362-fin*8,r*0.7,r,0,0,TAU); ctx.fillStyle='#8fcf63'; ctx.fill(); ctx.strokeStyle='#3f8a35'; ctx.lineWidth=1.2; ctx.stroke(); if(fin>0.5){ ctx.beginPath(); ctx.moveTo(PX,362-fin*8-r); ctx.lineTo(PX,362-fin*8+r*0.3); ctx.stroke(); } }
    ctx.restore();
    // 花柱・柱頭
    ctx.beginPath(); ctx.moveTo(PX-11,90); ctx.lineTo(PX-15,254); ctx.lineTo(PX+15,254); ctx.lineTo(PX+11,90); ctx.closePath(); ctx.fillStyle=mix('#d9f2c4','#c9b98a',wi); ctx.fill(); ctx.strokeStyle=mix('#6aa84f','#8a7a4a',wi); ctx.lineWidth=1.6; ctx.stroke();
    ctx.beginPath(); ctx.ellipse(PX,80,30,13,0,0,TAU); ctx.fillStyle=mix('#c5e8a5','#b9a878',wi); ctx.fill(); ctx.stroke(); for(let i=-3;i<=3;i++) dot(PX+i*8.5,70+Math.abs(i)*1.6,4,mix('#b4dc90','#a89868',wi));
    // 花粉管・精細胞
    const u=seg(p,0.12,0.6);
    if(p>0.1){ ctx.globalAlpha=1-0.75*wi; ctx.lineCap='round'; ctx.lineJoin='round'; [[TUBE3,Math.min(1,u*1.6)],[TUBE2,Math.min(1,u*1.4)],[TUBE,u]].forEach(q=>{ ctx.strokeStyle='#a16207'; ctx.lineWidth=5.5; q[0].stroke(q[1]); ctx.strokeStyle='#fde68a'; ctx.lineWidth=3.3; q[0].stroke(q[1]); });
      if(p<0.66){ const e=TUBE.at(Math.max(0,u-0.035)); dot(e[0],e[1],3.5,'#7c3aed'); } ctx.globalAlpha=1; }
    // 花粉（やくから柱頭へ）
    ctx.globalAlpha=1-0.75*wi; [[PX-6,70],[PX+10,71],[PX-18,75]].forEach((gq,i)=>{ const q=sm(seg(p,0.015+i*0.02,0.075+i*0.02)); pg(lerp(PX-72,gq[0],q),lerp(104,gq[1],q)-Math.sin(q*Math.PI)*34,5.2); }); ctx.globalAlpha=1;
    // 名前
    const fl=fin>0.6; if(fade>0.5) leader('やく',8,124,PX-76,114,'#b45309'); if(!fl){ leader('柱頭',56,50,PX-22,78,'#0e7490'); leader('花粉',170,58,PX+11,70,'#a16207'); }
    if(p>0.3&&!fl) leader('花粉管',166,196,PX+2,208,'#a16207');
    leader(fl?'果実（子房が成長）':'子房',fl?6:8,fl?262:296,PX-70,322,'#15803d',fl); leader(fl?'種子（胚珠が成長）':'胚珠',236,318,PX+33,332,'#b45309',fl); leader(p>=0.74?(fin>0.4?'胚':'受精卵'):'卵細胞',236,360,PX+7,p>=0.74?362-fin*8:368,'#be123c',p>=0.66);
    // 大きくした図
    const IC=[326,156,84]; let c1='', c2='', tg=null, f=null, bgc='#f7fee7';
    if(p<0.12){ tg=[PX,72]; c1='花粉が柱頭につく'; c2='＝ 受粉'; f=()=>{ ctx.fillStyle='#c5e8a5'; ctx.beginPath(); ctx.ellipse(0,112,134,80,0,0,TAU); ctx.fill(); ctx.strokeStyle='#5a9a3e'; ctx.lineWidth=2; ctx.stroke(); for(let i=-4;i<=4;i++) dot(i*22,36+i*i*1.6,9,'#b4dc90');
        const q=sm(seg(p,0.015,0.08)), y=lerp(-62,14,q); pg(0,y,20); tx('花粉',28,y-12,13,'#713f12','left',true,'#fff'); tx('柱頭',0,72,13,'#14532d','center',true,'#fff'); }; }
    else if(p<0.55){ const v=seg(p,0.12,0.55); tg=TUBE.at(Math.max(0,u-0.035)); c1='花粉管がのびる'; c2='中を精細胞が進む'; f=()=>{ ctx.fillStyle='#d9f2c4'; ctx.fillRect(-90,-90,180,180); ctx.fillStyle='#c5e8a5'; ctx.fillRect(-90,-90,180,44); ctx.strokeStyle='#5a9a3e'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(-90,-46); ctx.lineTo(90,-46); ctx.stroke();
        const ty=lerp(-36,120,Math.min(1,v*2.4)), sy=lerp(-40,62,v); ctx.lineCap='round'; ctx.strokeStyle='#a16207'; ctx.lineWidth=17; ctx.beginPath(); ctx.moveTo(-8,-48); ctx.quadraticCurveTo(-12,ty*0.4,-4,ty); ctx.stroke(); ctx.strokeStyle='#fde68a'; ctx.lineWidth=13.5; ctx.stroke();
        pg(-8,-58,18); if(v>0.08){ ctx.beginPath(); ctx.ellipse(-9+sy*0.03,sy,5,8,0,0,TAU); ctx.fillStyle='#7c3aed'; ctx.fill(); dot(-9+sy*0.03,sy,2.2,'#ddd6fe'); tx('精細胞',10,sy+5,13,'#5b21b6','left',true,'#fff'); }
        tx('花粉',16,-58,13,'#713f12','left',true,'#fff'); tx('花粉管',-64,Math.min(34,ty*0.5)+4,13,'#713f12','left',true,'#fff'); }; }
    else if(p<0.74){ bgc='#fff9df'; tg=[PX,372]; const done=p>=0.68; c1=done?'受精！ 核が合体した':'精細胞が卵細胞へ'; c2=done?'→ 受精卵になる':'花粉管が胚珠にとどいた'; f=()=>{ const v=sm(seg(p,0.56,0.68)), sx=lerp(-52,10,v), sy=lerp(-42,24,v);
        ctx.lineCap='round'; ctx.strokeStyle='#a16207'; ctx.lineWidth=17; ctx.beginPath(); ctx.moveTo(-90,-78); ctx.lineTo(-24,-10); ctx.stroke(); ctx.strokeStyle='#fde68a'; ctx.lineWidth=13.5; ctx.stroke();
        ctx.beginPath(); ctx.arc(10,24,32,0,TAU); ctx.fillStyle='#fde68a'; ctx.fill(); ctx.strokeStyle='#b45309'; ctx.lineWidth=2; ctx.stroke(); dot(10,24,11,done?'#c026d3':'#ef4444');
        if(!done){ ctx.beginPath(); ctx.ellipse(sx,sy,6,9,-0.7,0,TAU); ctx.fillStyle='#7c3aed'; ctx.fill(); dot(sx,sy,2.6,'#ddd6fe'); tx('精細胞',clamp(sx-8,-70,10),sy-14,13,'#5b21b6','left',true,'#fff'); }
        else { const a=seg(p,0.68,0.74); ctx.strokeStyle='rgba(192,38,211,'+(1-a)+')'; ctx.lineWidth=3; ctx.beginPath(); ctx.arc(10,24,14+a*40,0,TAU); ctx.stroke(); }
        tx(done?'受精卵':'卵細胞',-6,74,13,'#9f1239','left',true,'#fff'); tx('花粉管',-80,10,13,'#713f12','left',true,'#fff'); }; }
    else { bgc='#fff9df'; tg=[PX,362-fin*8]; const v=seg(p,0.74,0.97), k=Math.min(4,Math.floor(v*5)); c1=k<1?'受精卵':k<4?'細胞分裂をくり返す':'胚になる'; c2=k<4?'（細胞の数がふえる）':'胚珠は種子になる'; f=()=>{
        if(k<4){ const n=[1,2,4,8][k], R=[30,22,17,13][k], P_=[[[0,0]],[[-19,0],[19,0]],[[-16,-16],[16,-16],[-16,16],[16,16]],[[-24,-12],[0,-22],[24,-12],[-26,12],[0,2],[26,12],[-12,30],[12,30]]][k];
          for(let i=0;i<n;i++){ ctx.beginPath(); ctx.arc(P_[i][0],P_[i][1],R,0,TAU); ctx.fillStyle='#fde68a'; ctx.fill(); ctx.strokeStyle='#b45309'; ctx.lineWidth=1.8; ctx.stroke(); dot(P_[i][0],P_[i][1],R*0.33,'#c026d3'); } }
        else { ctx.beginPath(); ctx.moveTo(0,46); ctx.bezierCurveTo(-30,30,-44,-10,-22,-36); ctx.bezierCurveTo(-12,-46,-2,-30,0,-18); ctx.bezierCurveTo(2,-30,12,-46,22,-36); ctx.bezierCurveTo(44,-10,30,30,0,46); ctx.fillStyle='#8fcf63'; ctx.fill(); ctx.strokeStyle='#3f8a35'; ctx.lineWidth=2; ctx.stroke(); tx('胚',-8,8,15,'#14532d','left',true,'#fff'); } }; }
    inset(IC[0],IC[1],IC[2],bgc,f,tg,'#0e7490'); tx('大きくした図',IC[0],IC[1]-IC[2]-8,11.5,'#155e75','center',true,'#fff');
    tx(c1,IC[0],IC[1]+IC[2]+22,14,'#0f172a','center',true,'#fff'); tx(c2,IC[0],IC[1]+IC[2]+41,12.5,'#334155','center',true,'#fff');
    if(p>=0.66&&p<0.76){ ctx.globalAlpha=1-seg(p,0.72,0.76); tag('受精',PX+62,400,'#be123c'); ctx.globalAlpha=1; }
    head('花粉管と受精','めしべを たてに切った図（中学）');
    const ks=kanStep();
    panel({title:'③ 花粉管と受精',sub:'中学1年・3年の内容',rows:KROWS.map((r,i)=>[r[0],i<ks?2:(i===ks?1:0)]),
      body:[{h:ks<0?'はじめに':KROWS[ks][0],t:ks<0?'▶ をおすか、スライダーを動かそう。おしべの「やく」から出た花粉が、柱頭につくところから始まる。':KTXT[ks]},
        {h:'受粉と受精',col:'#86efac',t:'受粉＝花粉が柱頭につくこと。受精＝精細胞の核と卵細胞の核が合体すること。'}],
      cap:(ks<0?'花粉が柱頭につくところから始まる。':KROWS[ks][0]+'。'+KTXT[ks])});
  }

  // ===== ④ 実のでき方（受粉させる花 ア／受粉させない花 イ）
  function miDay(){ const v=S.mi; return v<=40?lerp(-1,2,v/40):lerp(2,21,(v-40)/60); }
  function dayToMi(d){ d=clamp(d,-1,21); return d<=2?(d+1)/3*40:40+(d-2)/19*60; }
  function miDayText(d){ return d<-0.02?'花がさく前の日':d<0.6?'花がさいた日':d>=20.5?'21日後（約3週間後）':Math.max(1,Math.round(d))+'日後'; }
  const MROWS={hechima:[['めばなのつぼみ2つにふくろ',-1],['花がさく',-0.2],['アだけ、めしべに花粉をつける',0.05],['花がしぼむ→ふくろを取る',0.4],['実が育つか、くらべる',1.7],['約3週間後の結果',20]],
    asagao:[['つぼみ2つのおしべを取る',-1],['ふくろをかける',-0.64],['花がさく',-0.2],['アだけ、めしべに花粉をつける',0.05],['花がしぼむ',0.4],['実が育つか、くらべる',1.7],['約3週間後の結果',20]]};
  const MTXT={hechima:['次の日にさきそうな、めばなのつぼみを2つえらび、ふくろをかける。花がさいても、こん虫や風が運ぶ花粉がつかないようにするため。','花がさいた。ふくろの中なので、まだどちらにも花粉はついていない。','アだけふくろを取り、おばなの花粉をめしべの先につけて、すぐにまたふくろをかける。イは、ふくろをかけたまま。変える条件は「花粉をつけるか、つけないか」だけ。','ヘチマの花は朝早く開き、日中にはしおれ出す。花がしぼんだら、どちらもふくろを取る。','アは、めしべのもとが大きくなっていく。イは大きくならず、黄色くなってかれていく。','ア（花粉をつけた）は実になった。イ（つけなかった）は実にならなかった。実ができるには、受粉が必要。'],
    asagao:['アサガオは同じ花の花粉で受粉するので、つぼみのうちに、ピンセットでおしべを全部取りのぞく（つぼみの中を、めしべだけにする）。','2つのつぼみにふくろをかける。ほかの花の花粉がつかないようにするため。','花がさいた。おしべがないので、どちらにも花粉はついていない。','アだけふくろを取り、ほかのアサガオの花粉をめしべの先につけて、またふくろをかける。イはそのまま。','花がしぼむ。ふくろはかけたまま、観察を続ける。','アは、めしべのもとがふくらんでいく。イは、ふくらまずにかれていく。','ア（花粉をつけた）は実になり、中に種子ができた。イ（つけなかった）は実にならなかった。']};
  function miStep(){ const d=miDay(), R=MROWS[S.pl.mi]; let k=0; R.forEach((r,i)=>{ if(d>=r[1]) k=i; }); return k; }
  function stBox(s,x,y,col){ const w=Math.min(196,tw_(s,12.5,true)+16); box(x-w/2,y-16,w,24,8,'rgba(255,255,255,.96)',col,1.8); tx(s,x,y+1,12.5,'#0f172a','center',true); }
  function drawMi(){ sky(); hot=[]; const d=miDay(), hm=S.pl.mi==='hechima', AX=hm?110:108, BX=hm?314:316, CA='#2563eb', CB='#db2777';
    const open=sm(seg(d,-0.35,-0.02)), wilt=sm(seg(d,0.38,1.1)), offA=seg(d,0.02,0.06)*(1-seg(d,0.25,0.31)), brq=sm(seg(d,0.06,0.11))*(1-sm(seg(d,0.2,0.25))), pol=10*seg(d,0.12,0.2), gro=sm(seg(d,1.2,21)), end=d>=20;
    let sa='', sb='';
    if(hm){ // たな・つる
      ctx.strokeStyle='#a16207'; ctx.lineWidth=7; ctx.lineCap='round'; ctx.beginPath(); ctx.moveTo(-10,66); ctx.lineTo(SW+10,66); ctx.stroke(); vine([[-10,60],[90,70],[200,58],[310,72],[434,60]],5); leaf(40,62,0.9,2.6); leaf(206,60,1.0,3.3); leaf(386,64,0.9,3.8); leaf(250,66,0.7,2.4,'#7cc06a');
      const bagOn=seg(d,-0.92,-0.74), bagOff=1-seg(d,1.4,1.7);
      const a=hechima({x:AX,y:72,ang:Math.PI,s:1.15,sex:'f',open:open,wilt:wilt,ov:lerp(1,__LA__/__LB__,Math.pow(gro,0.85)),ovW:lerp(1,2.9,gro),pol:pol,seeds:S.cut&&end});
      const b=hechima({x:BX,y:72,ang:Math.PI,s:1.15,sex:'f',open:open,wilt:wilt,dead:seg(d,2.5,10)});
      bag(AX,84,266,82,bagOn*(1-offA)*bagOff,CA); bag(BX,84,266,82,bagOn*bagOff,CB);
      brush(a.org[0]+2,a.org[1]+4,brq,0.62,0.78);
      if(brq>0.5) tx('おばなの花粉を筆でつける',AX+44,a.org[1]+104,12.5,'#7c2d12','left',true,'#fff');
      if(end){ const dim=(x,y0,y1,s,col)=>{ ctx.strokeStyle=col; ctx.lineWidth=1.6; ctx.beginPath(); ctx.moveTo(x,y0); ctx.lineTo(x,y1); ctx.moveTo(x-5,y0); ctx.lineTo(x+5,y0); ctx.moveTo(x-5,y1); ctx.lineTo(x+5,y1); ctx.stroke(); tx(s,x+7,(y0+y1)/2+5,13,col,'left',true,'#fff'); };
        dim(AX+a.hw+12,a.ov0[1],a.base[1],'約__LA__cm',CA); dim(BX+b.hw+14,b.ov0[1],b.base[1],'約__LB__cm',CB); tx('（長さは岩手県立総合教育センターの例）',160,366,11,'#475569','left',true,'#fff'); }
      sa=d<-0.92?'つぼみ':d<-0.2?'ふくろをかけた':d<0.02?'花がさいた':d<0.25?'ふくろを取って花粉をつける':d<0.38?'またふくろをかけた':d<1.4?'花がしぼむ':d<1.9?'ふくろを取る':end?'実になった！':'めしべのもとが育つ';
      sb=d<-0.92?'つぼみ':d<-0.2?'ふくろをかけた':d<0.02?'花がさいた':d<0.38?'ふくろをかけたまま':d<1.4?'花がしぼむ':d<1.9?'ふくろを取る':end?'実にならなかった':d<4?'大きくならない':'黄色くなって、かれていく';
    } else { vine([[-10,452],[100,460],[212,448],[320,460],[434,452]],5); leaf(30,456,1.0,-0.6,'#63ab4c'); leaf(212,456,1.1,0.1,'#63ab4c'); leaf(404,458,1.0,0.6,'#63ab4c');
      const fly=seg(d,-0.94,-0.7), bagOn=seg(d,-0.64,-0.5), o={y:352,s:0.75,open:open,wilt:wilt,ca:lerp(0.55,1,open)*(1-seg(d,1.6,3)),noSt:fly>=1,stFly:fly,st:0.45,slen:126};
      const oa=Object.assign({x:AX,pol:pol,fruit:sm(seg(d,1.5,21)),seeds:S.cut&&end,sdx:-8},o), ob=Object.assign({x:BX,dead:seg(d,2.5,10),sdx:8},o), a=asagao(oa), b=asagao(ob);
      tweezers(AX+10,352-80,sm(seg(d,-0.98,-0.9))*(1-seg(d,-0.74,-0.68))); tweezers(BX+10,352-80,sm(seg(d,-0.98,-0.9))*(1-seg(d,-0.74,-0.68)));
      bag(AX,368,140,99,bagOn*(1-offA)*0.9,CA); bag(BX,368,140,99,bagOn*0.9,CB);
      if(d>=3){ [[oa,a,CA],[ob,b,CB]].forEach(q=>{ inset(q[0].x,212,56,'#f8fff2',()=>{ asagao(Object.assign({},q[0],{x:0,y:40,s:1.6,slen:30,sdx:0,ca:0,pol:0})); },q[1].ov,q[2]); ctx.globalAlpha=1; });
        tx(L('めしべのもと','子房')+'を大きくした図',SW/2,128,12.5,'#155e75','center',true,'#fff'); }
      brush(a.stig[0]+3,a.stig[1],brq,0.62,-0.78);
      if(d>-0.98&&d<-0.66) tx('ピンセットで、おしべを全部取る',SW/2,150,13,'#334155','center',true,'#fff');
      if(brq>0.5) tx('ほかの花の花粉を筆でつける',AX+16,a.stig[1]-92,12,'#7c2d12','left',true,'#fff');
      sa=d<-0.94?'つぼみ':d<-0.64?'おしべを取る':d<-0.2?'ふくろをかけた':d<0.02?'花がさいた':d<0.25?'ふくろを取って花粉をつける':d<0.38?'またふくろをかけた':d<1.5?'花がしぼむ':end?'実になった！（中に種子）':'めしべのもとがふくらむ';
      sb=d<-0.94?'つぼみ':d<-0.64?'おしべを取る':d<-0.2?'ふくろをかけた':d<0.02?'花がさいた':d<0.38?'ふくろをかけたまま':d<1.5?'花がしぼむ':end?'実にならなかった':d<4?'ふくらまない':'かれていく'; }
    stBox(sa,AX,hm?404:404,CA); stBox(sb,BX,404,CB); tag('ア 花粉をつける',AX,438,CA); tag('イ 花粉をつけない',BX,438,CB);
    if(S.cut&&end){ if(hm) tx('実の中に種子ができている',AX+54,300,12,'#14532d','left',true,'#fff'); else tx('実の中に種子ができている',AX,288,12,'#14532d','center',true,'#fff'); }
    tx(hm?'受粉の実験（ヘチマ）':'受粉の実験（アサガオ）',14,28,17,'#0f172a','left',true,'rgba(255,255,255,.92)');
    { const s=miDayText(d), w=tw_(s,14,true)+22; box(SW-w-8,8,w,30,15,'#0f172a',null); tx(s,SW-w/2-8,29,14,'#fde68a','center',true); }
    const ks=miStep(), R=MROWS[S.pl.mi];
    panel({title:'④ 実のでき方',sub:(hm?'ヘチマ':'アサガオ')+'・'+miDayText(d),rows:R.map((r,i)=>[r[0],i<ks?2:(i===ks?1:0)]),
      body:[{h:R[ks][0],t:MTXT[S.pl.mi][ks]}],cap:R[ks][0]+'。'+MTXT[S.pl.mi][ks]});
  }

  // ===== ⑤ 花粉の形（けんび鏡で見たようす）
  const MC={x:212,y:252,r:172};
  const FEAT={asagao:{n:'アサガオ',f:'丸い形（球形）で、表面にとげがたくさんある。',w:'こん虫',c:'とげ'},hechima:{n:'ヘチマ',f:'細長い形で、すじが見える。',w:'こん虫',c:'細長い形'},matsu:{n:'マツ',f:'空気のふくろが2つついている。',w:'風',c:'空気のふくろ'},corn:{n:'トウモロコシ',f:'丸い形（球形）で、表面がなめらか。',w:'風',c:'なめらかな表面'}};
  const GR=[]; for(let i=0;i<81;i++){ const gx=i%9-4, gy=Math.floor(i/9)-4, c0=(gx===0&&gy===0); GR.push({x:gx*150+(c0?4:(hsh(i+1)-0.5)*70),y:gy*150+(c0?-3:(hsh(i+31)-0.5)*70),rot:hsh(i+61)*TAU,k:0.92+hsh(i+91)*0.16}); }
  const panLim=()=>S.zoom==='hi'?480:200;
  const zoomZ=()=>S.zoom==='hi'?1.8:0.42;
  function grain(kind,x,y,z,rot){ ctx.save(); ctx.translate(x,y); ctx.rotate(rot); ctx.scale(z,z); ctx.lineJoin='round';
    if(kind==='asagao'){ const R=30; ctx.fillStyle='#b9b2a0'; for(let i=0;i<22;i++){ const a=i/22*TAU; ctx.beginPath(); ctx.moveTo(Math.cos(a-0.07)*R,Math.sin(a-0.07)*R); ctx.lineTo(Math.cos(a)*(R+5.5),Math.sin(a)*(R+5.5)); ctx.lineTo(Math.cos(a+0.07)*R,Math.sin(a+0.07)*R); ctx.fill(); }
      const g=ctx.createRadialGradient(-8,-9,3,0,0,R); g.addColorStop(0,'#ffffff'); g.addColorStop(1,'#ddd7c8'); ctx.beginPath(); ctx.arc(0,0,R,0,TAU); ctx.fillStyle=g; ctx.fill(); ctx.strokeStyle='#8d8674'; ctx.lineWidth=1.2; ctx.stroke();
      for(let i=0;i<19;i++){ const a=hsh(i+7)*TAU, r=Math.sqrt(hsh(i+17))*R*0.86; dot(Math.cos(a)*r,Math.sin(a)*r,1.5,'#b9b2a0'); } }
    else if(kind==='hechima'){ const g=ctx.createLinearGradient(0,-12,0,12); g.addColorStop(0,'#eef3a6'); g.addColorStop(1,'#b9c94a'); ctx.beginPath(); ctx.ellipse(0,0,30,12,0,0,TAU); ctx.fillStyle=g; ctx.fill(); ctx.strokeStyle='#7a8a2a'; ctx.lineWidth=1.2; ctx.stroke(); ctx.strokeStyle='rgba(90,105,30,.7)'; ctx.lineWidth=1; ctx.beginPath(); ctx.moveTo(-24,1); ctx.quadraticCurveTo(0,-4,24,1); ctx.stroke(); }
    else if(kind==='matsu'){ [-1,1].forEach(sd=>{ ctx.beginPath(); ctx.arc(sd*15,10,13.5,0,TAU); ctx.fillStyle='rgba(250,244,214,.92)'; ctx.fill(); ctx.strokeStyle='#a38a3a'; ctx.lineWidth=1.1; ctx.stroke(); ctx.strokeStyle='rgba(163,138,58,.4)'; ctx.lineWidth=0.8; for(let k=-1;k<=1;k++){ ctx.beginPath(); ctx.arc(sd*15+k*5,10,9,0.6,2.5); ctx.stroke(); } });
      ctx.beginPath(); ctx.ellipse(0,-4,20,15,0,0,TAU); ctx.fillStyle='#f0de96'; ctx.fill(); ctx.strokeStyle='#a38a3a'; ctx.lineWidth=1.2; ctx.stroke(); }
    else { const R=23, g=ctx.createRadialGradient(-6,-7,2,0,0,R); g.addColorStop(0,'#fffdf0'); g.addColorStop(1,'#e6d489'); ctx.beginPath(); ctx.arc(0,0,R,0,TAU); ctx.fillStyle=g; ctx.fill(); ctx.strokeStyle='#a38a3a'; ctx.lineWidth=1.2; ctx.stroke(); ctx.strokeStyle='rgba(163,138,58,.8)'; ctx.lineWidth=1; ctx.beginPath(); ctx.arc(9,-8,3,0,TAU); ctx.stroke(); }
    ctx.restore(); }
  const FPT={asagao:[33,0],hechima:[20,-8],matsu:[17,14],corn:[-16,-16]};
  function drawKafun(){ ctx.fillStyle='#0b1020'; ctx.fillRect(0,0,W,H); hot=[]; const k=S.pl.kafun, z=zoomZ(), all=k==='all', pl_=panLim(), pnx=clamp(S.pan[0],-pl_,pl_), pny=clamp(S.pan[1],-pl_,pl_);
    ctx.save(); ctx.beginPath(); ctx.arc(MC.x,MC.y,MC.r,0,TAU); ctx.clip(); const g=ctx.createRadialGradient(MC.x,MC.y,20,MC.x,MC.y,MC.r); g.addColorStop(0,'#fbfdff'); g.addColorStop(1,'#d6e4f2'); ctx.fillStyle=g; ctx.fillRect(MC.x-MC.r,MC.y-MC.r,MC.r*2,MC.r*2);
    let near=null, nd=1e9;
    if(all){ [['asagao',-78,-88],['hechima',78,-88],['matsu',-78,46],['corn',78,46]].forEach(q=>{ grain(q[0],MC.x+q[1],MC.y+q[2],1.2,q[0]==='hechima'?-0.4:0); const F=FEAT[q[0]]; tx(F.n,MC.x+q[1],MC.y+q[2]+58,13,'#0f172a','center',true,'#fff'); tx(F.w+'が運ぶ',MC.x+q[1],MC.y+q[2]+74,11.5,F.w==='風'?'#0369a1':'#b45309','center',true,'#fff'); }); }
    else GR.forEach(q=>{ const x=MC.x+(q.x+pnx)*z, y=MC.y+(q.y+pny)*z, dd=Math.hypot(x-MC.x,y-MC.y); if(dd>MC.r+60*z) return; grain(k,x,y,z*q.k,q.rot); if(dd<nd){ nd=dd; near={x:x,y:y,q:q}; } });
    const vg=ctx.createRadialGradient(MC.x,MC.y,MC.r*0.8,MC.x,MC.y,MC.r); vg.addColorStop(0,'rgba(11,16,32,0)'); vg.addColorStop(1,'rgba(11,16,32,.3)'); ctx.fillStyle=vg; ctx.fillRect(MC.x-MC.r,MC.y-MC.r,MC.r*2,MC.r*2);
    if(!all&&S.zoom==='hi'&&near&&nd<110){ const F=FPT[k], c=Math.cos(near.q.rot), s=Math.sin(near.q.rot), zz=z*near.q.k, ax=near.x+(F[0]*c-F[1]*s)*zz, ay=near.y+(F[0]*s+F[1]*c)*zz, lb=FEAT[k].c, w=tw_(lb,13,true)+16; leader(lb,clamp(near.x-w/2,MC.x-130,MC.x+130-w),clamp(near.y+(k==='matsu'?30*z+14:-(40*z+34)),MC.y-140,MC.y+120),ax,ay,'#0e7490',true); }
    ctx.restore(); ctx.strokeStyle='#475569'; ctx.lineWidth=5; ctx.beginPath(); ctx.arc(MC.x,MC.y,MC.r+2,0,TAU); ctx.stroke();
    tx('けんび鏡で見た花粉',14,28,17,'#fff','left',true); tx(all?'4種類をならべた図':FEAT[k].n+'（'+(S.zoom==='hi'?'高い倍率':'低い倍率')+'）',14,48,12.5,'#fde68a','left',true);
    tx(all?'色と大きさは、見やすくかいた目安':'👆 指で動かすと、見える場所が変わる',12,H-10,12,'#cbd5e1','left',true);
    const wt=(w)=>w==='風'?'風にのって運ばれる。風が運ぶ花粉は、軽くてさらさらしているものが多い。':'こん虫の体について運ばれる。こん虫が運ぶ花粉は、とげやねばりけがあって、体につきやすいものが多い。';
    if(all) panel({title:'⑤ 花粉の形',sub:'4種類をくらべる',body:[{h:'こん虫が運ぶ花粉',col:'#fdba74',t:'アサガオ（とげのある球形）、ヘチマ（細長い形）。とげやねばりけがあって、こん虫の体につきやすいものが多い。'},{h:'風が運ぶ花粉',col:'#7dd3fc',t:'マツ（空気のふくろが2つ）、トウモロコシ（なめらかな球形）。軽くてさらさらしているものが多い。'},{h:'図について',t:'形の特ちょうを表した模式図。大きさの比は正確ではない。'}]});
    else { const F=FEAT[k]; panel({title:'⑤ 花粉の形',sub:F.n+'の花粉',body:[{h:'形',t:F.f},{h:'運ばれ方：'+F.w,col:F.w==='風'?'#7dd3fc':'#fdba74',t:wt(F.w)},{h:'観察のしかた',col:'#86efac',t:'セロハンテープに花粉を少しつけて、スライドガラスにはる。低い倍率から見て、100〜200倍くらいにする。'}],cap:F.f+' '+F.w+'が運ぶ花粉。'}); }
  }

  // ===== 進める・えがく
  function update(dt){ S.t+=dt; S.exT=clamp(S.exT+(S.ex?1:-1)*dt/0.9,0,1); if(S.toast){ S.toast.t+=dt; if(S.toast.t>3.2) S.toast=null; }
    const m=S.mode, k=S.pl.jufun, run=(key,sec)=>{ if(!S.playing) return; S[key]=Math.min(100,S[key]+dt*100/sec); if(S[key]>=100){ S.playing=false; syncBtns(); } syncTm(); };
    if(m==='jufun'){ if(k==='bee') beeStep(dt); else if(k==='wind') windStep(dt); else run('self',9); }
    else if(m==='kan') run('kan',26); else if(m==='mi') run('mi',28);
  }
  function draw(){ const m=S.mode;
    if(m==='tsukuri') drawTsukuri(); else if(m==='jufun'){ const k=S.pl.jufun; if(k==='bee') drawBeeScene(); else if(k==='wind') drawWind(); else drawSelf(); } else if(m==='kan') drawKan(); else if(m==='mi') drawMi(); else drawKafun();
    if(S.toast){ const s=S.toast.s, w=Math.min(SW-12,tw_(s,13.5,true)+26), a=Math.min(1,S.toast.t*4)*Math.min(1,(3.2-S.toast.t)*3), y=58-(1-a)*16, cx=(m==='jufun'&&S.pl.jufun==='bee')?Math.min(SW/2,8+w/2):SW/2; ctx.globalAlpha=a; box(cx-w/2,y,w,30,15,'#dcfce7','#16a34a',2.2); tx(s,cx,y+20,13.5,'#14532d','center',true); ctx.globalAlpha=1; }
  }
  let lastT=0, lastStat=0;
  function loop(t){ const dt=Math.min(0.05,(t-(lastT||t))/1000); lastT=t; update(dt); draw(); if(t-lastStat>250){ lastStat=t; updStats(); } requestAnimationFrame(loop); }

  // ===== 画面の外の表示・操作
  const fld=(id)=>$(id).closest('.field');
  function setV(id,s){ const e=$(id); if(!e||e.textContent===s) return; e.textContent=s; e.style.fontSize=s.length>9?'12.5px':(s.length>7?'14px':(s.length>5?'16px':'')); }
  function tmKey(){ const m=S.mode, k=S.pl.jufun; return m==='kan'?'kan':m==='mi'?'mi':(m==='jufun'&&k==='wind')?'wind':(m==='jufun'&&k==='self')?'self':null; }
  function tmText(key){ const v=S[key]; return key==='mi'?miDayText(miDay()).replace('（約3週間後）',''):key==='wind'?(v<10?'ほとんどなし':v<35?'よわい':v<70?'ふつう':'つよい'):key==='kan'?Math.round(v)+'%':(v<20?'つぼみ':v<85?'開いていく':'開いた'); }
  function syncTm(){ const key=tmKey(); fld('tm').style.display=key?'':'none'; if(!key) return; fld('tm').querySelector('label').textContent={kan:'進みぐあい',mi:'日数を進める',wind:'風の強さ',self:'つぼみ → 花が開く'}[key]; $('tm').value=S[key]; $('tmL').textContent=tmText(key); }
  function syncPl(){ const o=OPT[S.mode]; fld('pl').style.display=o?'':'none'; if(o){ fld('pl').querySelector('label').textContent=S.mode==='jufun'?'花粉の運ばれ方':'植物'; $('pl').innerHTML=o.map(q=>'<option value="'+q[0]+'">'+q[1]+'</option>').join(''); $('pl').value=S.pl[S.mode]; }
    fld('lv').style.display=(S.mode==='kan'||S.mode==='kafun')?'none':''; }
  function syncBtns(){ const b1=$('b1'), b2=$('b2'), b3=$('b3'), m=S.mode, k=S.pl.jufun, show=(b,on)=>{ b.style.display=on?'':'none'; }, pb=(key,s)=>S.playing?'⏸ 止める':(S[key]>=100?'⏮ もう一度はじめから':s);
    if(m==='tsukuri'){ b1.textContent=S.names?'🏷 名前をかくす':'🏷 名前をぜんぶ表示'; b2.textContent=S.quiz.on?'📖 クイズをやめる':'❓ 名前クイズ'; b3.textContent=S.ex?'🌸 もとの花にもどす':'🌸 分解してならべる'; show(b2,1); show(b3,S.pl.tsukuri==='asagao'); }
    else if(m==='jufun'){ b1.textContent=k==='bee'?(bee.auto?'✋ ハチを自分で動かす':'🐝 ハチを自動で飛ばす'):k==='wind'?'🌬 強い風をふかせる':pb('self','▶ 花が開くようすを見る'); b2.textContent='⏮ はじめから'; show(b2,1); show(b3,0); }
    else if(m==='kan'){ b1.textContent=pb('kan','▶ 自動で進める'); b2.textContent='⏮ はじめから'; b3.textContent='🔬 受精のところを見る'; show(b2,1); show(b3,1); }
    else if(m==='mi'){ b1.textContent=pb('mi','▶ 日数を自動で進める'); b2.textContent='⏮ はじめから'; b3.textContent=S.cut&&S.mi>=97?'🍈 実の外がわを見る':'🔪 実の中を見る'; show(b2,1); show(b3,1); }
    else { b1.textContent=S.zoom==='hi'?'🔍 低い倍率にする':'🔍 高い倍率にする'; b2.textContent='🎯 まん中にもどす'; show(b1,S.pl.kafun!=='all'); show(b2,S.pl.kafun!=='all'); show(b3,0); return; }
    show(b1,1); }
  function plName(){ const m=S.mode, v=S.pl[m]; return m==='kan'?'模式図の花':m==='jufun'?{bee:'ヘチマ',wind:'トウモロコシ',self:'アサガオ'}[v]:m==='kafun'?(v==='all'?'4種類':FEAT[v].n):(v==='asagao'?'アサガオ':'ヘチマ'); }
  function updStats(){ const hc=$('hcap'); if(hc&&hc.textContent!==capText) hc.textContent=capText; const m=S.mode, k=S.pl.jufun, d=miDay(), q=S.quiz; let ss='', sk='', sr='', share='';
    if(m==='tsukuri'){ ss=q.on?'名前クイズ中':S.ex?'分解してならべた':S.sel?pname(S.sel.id):'花の部分をおしてみよう'; sk='花粉が'+L('めしべの先','柱頭')+'につくこと'; sr=L('めしべのもと','子房')+'が実になる';
      share='【花から実へ】'+(S.pl.tsukuri==='asagao'?'アサガオは1つの花におしべ5本とめしべ1本':'ヘチマは、おばなとめばなが別々にさく')+'。花粉がめしべの先につく（受粉）と、めしべのもとが実になる｜シミュラボ'; }
    else if(m==='jufun'){ if(k==='bee'){ ss=bee.tg==='m'?'ハチがおばなへ':bee.tg==='f'?'ハチがめばなへ':'ハチが飛んでいる'; sk=S.stig>0?'した（花粉 '+Math.round(S.stig)+' つぶ）':'まだ'; share='【花から実へ】ヘチマは、ハチなどのこん虫が、おばなの花粉をめばなのめしべの先へ運んで受粉する｜シミュラボ'; }
      else if(k==='wind'){ ss='風：'+tmText('wind'); sk=S.cornN>0?'した（花粉 '+S.cornN+' つぶ）':'まだ'; share='【花から実へ】トウモロコシのひげは1本1本がめしべ。おばなの花粉が風で運ばれて、ひげにつくと受粉する｜シミュラボ'; }
      else { const p=S.self/100; ss=p<0.2?'つぼみ':p<0.72?'おしべがのびる':'花が開いた'; sk=p>=0.72?'した（同じ花の花粉）':'まだ'; share='【花から実へ】アサガオは、同じ花のおしべの花粉がめしべの先について受粉する（自家受粉）｜シミュラボ'; }
      sr='受粉すると、実ができる'; }
    else if(m==='kan'){ const ks=kanStep(); ss=ks<0?'受粉の前':KROWS[ks][0]; sk=S.kan>=8?'した':'まだ'; sr=S.kan>=90?'子房→果実、胚珠→種子':S.kan>=68?'受精した（受精卵）':'まだ'; share='【花から実へ】受粉すると花粉管がのび、精細胞の核と卵細胞の核が合体して受精。受精卵は胚に、胚珠は種子に、子房は果実になる｜シミュラボ'; }
    else if(m==='mi'){ ss=miDayText(d); sk=d>=0.14?'ア：した　イ：していない':'まだ（どちらも）'; sr=d>=20?'ア：できた　イ：できない':d>=2?'ア：育っている':'まだ';
      share='【花から実へ】'+(S.pl.mi==='hechima'?'ヘチマのめばな':'アサガオ')+'で実験。めしべの先に花粉をつけた花は約3週間後に実になり、つけなかった花は実にならない＝実ができるには受粉が必要｜シミュラボ'; }
    else { const v=S.pl.kafun; ss=v==='all'?'4種類をくらべる':(S.zoom==='hi'?'高い倍率':'低い倍率'); sk=v==='all'?'こん虫・風が運ぶ':FEAT[v].w+'が運ぶ花粉'; sr='受粉すると、実ができる'; share='【花から実へ】花粉の形くらべ：アサガオはとげのある球形、ヘチマは細長い形、マツは空気のふくろつき、トウモロコシはなめらかな球形｜シミュラボ'; }
    setV('sM',MNAME[m]); setV('sP',plName()); setV('sS',ss); setV('sK',sk); setV('sR',sr); setV('sQ',q.n?q.n+'問中 '+q.ok+'問 正かい':'まだ（0問）'); setShare(share); }
  const ARIA={tsukuri:'花を切って中を見た図。花びら・がく・おしべ・めしべを指でおすと、名前とはたらきが出ます',jufun:'受粉のようす。ハチや風が花粉を運び、めしべの先に花粉がつきます',kan:'めしべをたてに切った図。花粉管がのびて、精細胞と卵細胞が受精するようす',mi:'花粉をつけた花と、つけなかった花をくらべる実験。日数を進めると、実ができるかどうかがわかります',kafun:'けんび鏡で見た花粉の形'};
  function resetScene(){ const m=S.mode; S.playing=false; if(m==='jufun'){ S.stig=0; S.cornN=0; S.self=0; parts=[]; stuck=[]; puffs=[]; gust=0; bee.x=212; bee.y=130; bee.vx=bee.vy=0; bee.tg=null; bee.free=null; bee.carry=0; bee.hold=0; bee.idle=0; bee.msgT=0; } else if(m==='kan') S.kan=0; else if(m==='mi'){ S.mi=0; S.cut=false; } else if(m==='kafun') S.pan=[0,0]; }
  function setMode(m){ S.mode=m; fit(); S.playing=false; S.sel=null; S.quiz.on=false; S.toast=null;
    document.querySelectorAll('.hj-tabs button').forEach(b=>b.classList.toggle('on',b.dataset.m===m)); cv.setAttribute('aria-label',ARIA[m]);
    syncPl(); syncTm(); syncBtns(); draw(); updStats(); }
  function setPlant(v){ const o=OPT[S.mode]; if(!o||!o.some(q=>q[0]===v)) return; S.pl[S.mode]=v; $('pl').value=v; S.playing=false; S.sel=null; S.quiz.on=false; S.ex=false; S.exT=0; S.cut=false; S.toast=null; if(S.mode==='mi') S.mi=0; if(S.mode==='kafun') S.pan=[0,0]; syncTm(); syncBtns(); draw(); updStats(); }
  document.querySelectorAll('.hj-tabs button').forEach(b=>b.addEventListener('click',()=>setMode(b.dataset.m)));
  $('pl').addEventListener('change',()=>setPlant($('pl').value));
  $('lv').addEventListener('change',()=>{ S.lv=$('lv').value==='chu'?'chu':'sho'; draw(); updStats(); });
  $('tm').addEventListener('input',()=>{ const key=tmKey(); if(!key) return; S.playing=false; S[key]=+$('tm').value; if(key==='mi'&&S.mi<97) S.cut=false; $('tmL').textContent=tmText(key); syncBtns(); updStats(); });
  $('b1').addEventListener('click',()=>{ const m=S.mode, k=S.pl.jufun, play=(key)=>{ if(!S.playing&&S[key]>=100) S[key]=0; S.playing=!S.playing; };
    if(m==='tsukuri'){ S.names=!S.names; S.quiz.on=false; S.ex=false; }
    else if(m==='jufun'){ if(k==='bee'){ bee.auto=!bee.auto; bee.tg=null; bee.free=null; bee.idle=0; } else if(k==='wind') gust=3; else play('self'); }
    else if(m==='kan') play('kan'); else if(m==='mi'){ play('mi'); if(S.mi<97) S.cut=false; } else S.zoom=S.zoom==='hi'?'lo':'hi';
    syncTm(); syncBtns(); updStats(); });
  $('b2').addEventListener('click',()=>{ const m=S.mode; if(m==='tsukuri'){ S.sel=null; if(S.quiz.on) S.quiz.on=false; else startQuiz(); } else resetScene(); syncTm(); syncBtns(); updStats(); });
  $('b3').addEventListener('click',()=>{ const m=S.mode; if(m==='tsukuri'){ S.ex=!S.ex; S.quiz.on=false; S.names=false; S.sel=null; } else if(m==='kan'){ S.kan=54; S.playing=true; } else if(m==='mi'){ if(S.mi<97){ S.mi=100; S.cut=true; } else S.cut=!S.cut; S.playing=false; } syncTm(); syncBtns(); updStats(); });
  function tap(x,y){ const m=S.mode, k=S.pl.jufun; if(x>SW) return;
    if(m==='tsukuri'){ if(S.exT>0.05) return; let best=null, bd=1e9; hot.forEach(h=>{ const d=Math.hypot(x-h.x,y-h.y); if(d<h.r+10&&d<bd){ bd=d; best=h; } }); const q=S.quiz;
      if(q.on){ if(q.ans){ newQ(); return; } if(!best) return; q.ans=best.id; q.n++; if(best.id===q.id) q.ok++; updStats(); return; }
      if(best){ S.sel={id:best.id,x:best.x,y:best.y}; seen[best.id]=1; } else S.sel=null; updStats(); }
    else if(m==='jufun'&&k==='bee'){ bee.hold=0; bee.idle=-1.5; if(Math.hypot(x-MORG[0],y-MORG[1]-10)<72){ bee.tg='m'; bee.free=null; } else if(Math.hypot(x-FORG[0],y-FORG[1]-10)<72){ bee.tg='f'; bee.free=null; } else { bee.tg=null; bee.free=[x,clamp(y,50,430)]; } }
    else if(m==='jufun'&&k==='wind') gust=3;
  }
  let drag=null;
  cv.addEventListener('pointerdown',(e)=>{ const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr; { const pl_=panLim(); S.pan=[clamp(S.pan[0],-pl_,pl_),clamp(S.pan[1],-pl_,pl_)]; } drag={x:x,y:y,px:S.pan[0],py:S.pan[1]}; if(S.mode!=='kafun') tap(x,y); try{ cv.setPointerCapture(e.pointerId); }catch(_){} });
  cv.addEventListener('pointermove',(e)=>{ if(!drag||S.mode!=='kafun'||S.pl.kafun==='all') return; const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr, z=zoomZ(); const pl_=panLim(); S.pan=[clamp(drag.px+(x-drag.x)/z,-pl_,pl_),clamp(drag.py+(y-drag.y)/z,-pl_,pl_)]; });
  const dragEnd=()=>{ drag=null; }; cv.addEventListener('pointerup',dragEnd); cv.addEventListener('pointercancel',dragEnd);
  window.addEventListener('resize',()=>{ fit(); draw(); });
  const hsm={'#jufun':'jufun','#kafunkan':'kan','#mi':'mi','#kafun':'kafun'}[location.hash]; setMode(hsm||'tsukuri'); requestAnimationFrame(loop);
  window.__t={ s:S, bee:bee,
    step:function(sec){ const n=Math.max(1,Math.round(sec*30)); for(let i=0;i<n;i++) update(sec/n); draw(); updStats(); },
    set:function(o){ o=o||{}; if(o.mode&&MODES.indexOf(o.mode)>=0) setMode(o.mode); if(o.plant) setPlant(o.plant); if(o.lv){ S.lv=o.lv==='chu'?'chu':'sho'; $('lv').value=S.lv; }
      ['kan','mi','wind','self'].forEach(k=>{ if(o[k]!=null) S[k]=clamp(+o[k],0,100); }); if(o.day!=null) S.mi=dayToMi(+o.day);
      if(o.playing!=null) S.playing=!!o.playing; if(o.names!=null) S.names=!!o.names; if(o.explode!=null){ S.ex=!!o.explode; S.exT=S.ex?1:0; } if(o.cut!=null) S.cut=!!o.cut;
      if(o.zoom) S.zoom=o.zoom==='lo'?'lo':'hi'; if(o.pan) S.pan=[+o.pan[0]||0,+o.pan[1]||0]; if(o.stig!=null) S.stig=clamp(+o.stig,0,14); if(o.auto!=null) bee.auto=!!o.auto; if(o.gust) gust=3;
      if(o.quiz!=null){ if(o.quiz&&S.mode==='tsukuri') startQuiz(); else S.quiz.on=false; } if(o.ask&&PART[o.ask]){ S.quiz.id=o.ask; S.quiz.ans=null; }
      if(o.tap) tap(+o.tap[0],+o.tap[1]); if(o.step){ const n=Math.max(1,Math.round(o.step*30)); for(let i=0;i<n;i++) update(o.step/n); }
      syncTm(); syncBtns(); draw(); updStats(); } };
'''.replace("__LA__", str(LEN_A)).replace("__LB__", str(LEN_B))

# ---- 記事
ARTICLE = "<h2>このシミュレーションでわかること</h2>\n" + P(
    "花には<b>おしべ</b>や<b>めしべ</b>などがあります。おしべの<b>花粉</b>がめしべの先につくこと（<b>受粉</b>）で、"
    "<b>めしべのもとが実になり、実の中に種子ができます</b>。受粉しなかった花は、実になりません。") + '''
<p>小学校5年の理科「<b>植物の発芽、成長、結実</b>」（学習指導要領 第5学年 B（1）ア（エ）「花にはおしべやめしべなどがあり，花粉がめしべの先に付くとめしべのもとが実になり，実の中に種子ができること」）で学ぶ内容です。教科書では「花から実へ」「植物の実や種子のでき方」などの単元名になっています。中学校1年の「<b>植物の体の共通点と相違点</b>」（花のつくり：柱頭・花柱・子房・やく・胚珠）と、中学校3年の「<b>生物の殖え方</b>」（花粉管がのびて受精するしくみ）でも使えるように、ことばを小学生向け・中学生向けに切りかえられます。</p>
<p>画面は5つです。<b>①花のつくり</b>では、アサガオ（1つの花におしべとめしべ）と、ヘチマ（おばな・めばな）の花の部分を指でおして、名前とはたらきをたしかめます。名前クイズと、アサガオの花を分解して外がわから順にならべる動きもあります。<b>②受粉</b>では、ハチが花粉を運ぶようす、風が花粉を運ぶようす（トウモロコシ）、アサガオで同じ花の花粉がつくようすを見ます。<b>③花粉管と受精</b>は中学生向けで、花粉管がのびて胚珠にとどき、精細胞と卵細胞が受精するまでを拡大図で追います。<b>④実のでき方</b>は、花粉をつけた花とつけなかった花をくらべる実験を、日数を進めて見ます。<b>⑤花粉の形</b>は、けんび鏡で見た花粉の形くらべです。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：①でアサガオの花の部分を1つずつおして、名前をたしかめます。次にヘチマに切りかえて、「おばなとめばなで、ちがうところはどこだろう」「実になるのは、どの部分だろう」と問いかけます。実物の花を観察する前の見通しづくりと、観察のあとの名前の確認（名前クイズ）の両方に使えます。</li>
<li><b>展開</b>：④で実験の計画を立てます。「なぜ、つぼみのうちにふくろをかけるのか」「なぜ、アとイの2つを用意するのか」「アサガオでは、なぜ、おしべを取るのか」を、日数を1つずつ進めながら話し合います。じっさいの実験は結果が出るまで約3週間かかるので、待っている間の見通しや、うまくいかなかったときの確認にも使えます。②で、自然の中では、こん虫や風が花粉を運んでいることをたしかめます。</li>
<li><b>まとめ・発展</b>：⑤で花粉の形をくらべ、「こん虫が運ぶ花粉」と「風が運ぶ花粉」の形のちがいを考えます。中学校では、③で花粉管と受精を見て、「受粉」と「受精」のちがいを説明させます。画面のアドレスの最後に <code>#jufun</code>・<code>#kafunkan</code>・<code>#mi</code>・<code>#kafun</code> を付けると、その画面から始まります。</li>
</ul>
<p>児童・生徒への問いの例：</p>
<ol>
<li>めばなのつぼみに、花がさく前からふくろをかけておくのは、なぜでしょう。</li>
<li>花粉をつけた花（ア）と、つけなかった花（イ）で、同じにしておく条件は何でしょう。変える条件は何でしょう。</li>
<li>（中学）「受粉」と「受精」は、どうちがうでしょう。花粉が柱頭についてから種子ができるまでを、順に説明してみよう。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>ことばの意味</h3>
<ul>
<li><b>受粉</b>とは、おしべの花粉が、めしべの先（柱頭）につくことです。</li>
<li><b>おばな・めばな</b>とは、おしべだけがある花（おばな）と、めしべだけがある花（めばな）のことです。ヘチマ・ツルレイシ・カボチャ・キュウリ・トウモロコシなどは、おばなとめばなが別々にさきます。</li>
<li><b>自家受粉</b>とは、同じ花（同じ株）の花粉で受粉することです。アサガオは自家受粉をする植物です。</li>
<li><b>受精</b>（中学）とは、花粉管の中を運ばれてきた精細胞の核と、胚珠の中の卵細胞の核が合体することです。</li>
</ul>
<h3>花のつくり（小学校と中学校のことば）</h3>
''' + T([["花びら", "花弁（かべん）", "めしべやおしべを守る。色や形でこん虫を引きよせる花も多い。"],
          ["がく", "がく", "花のいちばん外がわにあり、つぼみのとき内がわを包んで守る。"],
          ["おしべ（先に花粉）", "おしべ（先の部分＝やく）", "やくの中で花粉がつくられる。"],
          ["めしべの先", "柱頭（ちゅうとう）", "花粉がつくところ。ねばねばしていて、花粉がつきやすい。"],
          ["（めしべの細い部分）", "花柱（かちゅう）", "柱頭と子房をつなぐ。花粉管がこの中をのびていく。"],
          ["めしべのもと", "子房（しぼう）", "受粉すると実（果実）になる。中に胚珠がある。"],
          ["（子房の中のつぶ）", "胚珠（はいしゅ）", "受精すると種子になる。"]],
         ["小学校のことば", "中学校のことば", "はたらき"]) + '''
<p>花の部分は、外がわから <b>がく → 花びら → おしべ → めしべ</b> の順についています。中学校では、めしべが「柱頭・花柱・子房」の3つの部分からできていることを学びます。</p>
<h3>アサガオとヘチマのちがい</h3>
''' + T([["アサガオ", "1つの花に、おしべとめしべの両方がある", "めしべ1本、そのまわりにおしべ5本程度", "同じ花の花粉で受粉する（自家受粉）"],
          ["ヘチマ・ツルレイシ", "おしべだけのおばなと、めしべだけのめばなが別々にさく", "めばなは、花の下に細長いふくらみ（めしべのもと）がある", "こん虫などが、おばなの花粉をめばなに運ぶ"],
          ["トウモロコシ", "おばなとめばなが別々（おばなが上、めばなが下）", "ひげの1本1本がめしべ", "風が花粉を運ぶ"]],
         ["植物", "花のつき方", "つくり", "受粉のしかた"]) + '''
<p>どの花でも、<b>実になるのは「めしべのもと」</b>です。ヘチマのめばなは、花がさく前から、花の下に小さなヘチマのような形のふくらみがあります。</p>
<h3>受粉と実のでき方を調べる実験</h3>
<p>「実ができるには、受粉が必要なのか」を調べる実験です。<b>変える条件は「花粉をつけるか、つけないか」だけ</b>にして、ほかの条件は同じにします。</p>
''' + T([["1", "次の日にさきそうな<b>めばなのつぼみを2つ</b>えらび、ふくろをかける（ア・イ）。", "次の日にさきそうな<b>つぼみを2つ</b>えらび、ピンセットで<b>おしべを全部取りのぞいて</b>から、ふくろをかける。"],
          ["2", "花がさいたら、<b>アだけ</b>ふくろを取って、めしべの先に花粉をつけ、すぐにまたふくろをかける。イは、ふくろをかけたままにする。", "花がさいたら、<b>アだけ</b>めしべの先に花粉をつけ、ふたたびふくろをかける。イはそのままにする。"],
          ["3", "花がしぼんだら、どちらもふくろを取り、実ができるかを観察する。", "観察を続ける。"],
          ["結果", "ア（花粉あり）は実になる。イ（花粉なし）は実にならない。", "ア（花粉あり）は実になり、中に種子ができる。イ（花粉なし）は実にならない。"]],
         ["手順", "ヘチマ", "アサガオ"]) + N(
    "手順は、岩手県立総合教育センター「小学校理科 観察・実験の手引き」5年「花から実へ」によります。同じ資料では、結果が出るまで<b>約3週間</b>かかり、ヘチマの結果の例として、<b>約3週間後に、花粉をつけたものは実になり（写真の例は約%dcm）、花粉をつけなかったものは実にならなかった（約%dcm）</b>ことが紹介されています。"
    "このシミュレーターの④は、この例に合わせて、21日後のアとイの長さの比を %d：%d にしています。とちゅうの日ごとの大きさは目安です。" % (LEN_A, LEN_B, LEN_A, LEN_B)) + '''
<ul>
<li><b>つぼみのうちにふくろをかける理由</b>：花がさいたときに、こん虫や風が運んできた花粉が、めしべの先につかないようにするためです。</li>
<li><b>2つ用意する理由</b>：「花粉あり」と「花粉なし」をくらべるためです。</li>
<li><b>アサガオで、おしべを取る理由</b>：アサガオは同じ花の花粉で受粉する（自家受粉）ので、そのままでは「花粉をつけない花」をつくれないからです。</li>
<li>ヘチマの花は朝早く開き、日ざしの強い日中にはしおれ出すので、花粉をつける作業は午前の早い時間に行います（岩手県立総合教育センター）。</li>
</ul>
<h3>花粉の運ばれ方と、花粉の形</h3>
<p>花粉は、こん虫や鳥、風などによって運ばれます。花粉の形は植物によってちがいます。けんび鏡では、低い倍率から見はじめて、100〜200倍くらいにすると形がよくわかります。</p>
''' + T([["アサガオ", "丸い形（球形）で、表面にとげがたくさんある", "こん虫（同じ花の花粉もつく）"],
          ["ヘチマ", "細長い形で、すじが見える", "こん虫"],
          ["マツ", "空気のふくろが2つついている", "風"],
          ["トウモロコシ", "丸い形（球形）で、表面がなめらか", "風"]],
         ["植物", "花粉の形", "運ばれ方"]) + '''
<p>こん虫が運ぶ花粉には、とげやねばりけがあって、こん虫の体につきやすいものが多くあります。風が運ぶ花粉には、軽くてさらさらしているものや、マツのように空気のふくろをもつものがあります。</p>
<h3>花粉管と受精（中学校3年）</h3>
<ol>
<li>花粉が柱頭につく（<b>受粉</b>）。</li>
<li>花粉から<b>花粉管</b>がのび、花柱の中を通って、子房の中の胚珠に向かう。</li>
<li>花粉管の中を、<b>精細胞</b>が運ばれていく。</li>
<li>花粉管が胚珠にとどくと、精細胞の核と、胚珠の中の<b>卵細胞</b>の核が合体する（<b>受精</b>）。受精した卵細胞を<b>受精卵</b>という。</li>
<li>受精卵は細胞分裂をくり返して<b>胚</b>になり、胚珠全体は<b>種子</b>になる。子房は成長して<b>果実</b>になる。</li>
</ol>
<p>受精のようすを直接観察するのはむずかしいので、授業では、花粉管がのびるようすを観察します。寒天をとかした砂糖水（ショ糖10％・寒天2％の例）をうすく固め、その上に花粉をまいて、けんび鏡で見ます。ホウセンカやインパチェンス（アフリカホウセンカ）は、花粉をまくとすぐに花粉管がのび始めるので、観察に向いています。スカシユリでは、1時間ほどで花粉管がのび始め、3時間ほどで四方にのびた花粉管が見られます（富山県総合教育センター）。</p>
<h3>このシミュレーションで単純にしていること</h3>
<ul>
<li>花の絵は、形をわかりやすくした<b>模式図</b>です。アサガオは花を切って中を見た形、ヘチマは横から見た形でかいています。おしべ・めしべの大きさや位置は、見やすいように大きくかいています。</li>
<li>②のハチが運ぶ花粉の数、風で飛ぶ花粉の数は、図の中の数で、じっさいの数ではありません。じっさいの花粉はとても小さく、数も多いです。トウモロコシの実の図（つぶ30こ）も、しくみを表した目安です。</li>
<li>②の「同じ花の花粉がつく（アサガオ）」は、花粉がつく時期を、つぼみが開くにつれておしべの先がめしべの先に近づくようにかいた目安です。</li>
<li>③は、胚珠が1つの花として、めしべをたてに切った形でかいています。じっさいの花では、胚珠の数は植物によってちがいます。また、じっさいの花粉管の中には精細胞が2つありますが、中学校で学ぶ範囲に合わせて、卵細胞と受精する1つだけをかいています。花粉管ののびる速さや、受精までの時間は植物によってちがうので、時間は出していません。</li>
<li>④の日数は、21日後（約3週間後）の結果を岩手県立総合教育センターの例に合わせたもので、とちゅうの育ち方は目安です。気温や育ち方によって、じっさいの日数は前後します。アサガオの実と種子の大きさ・数も目安です。ヘチマの花がさいた日の「めしべのもと」の長さは、花粉をつけなかった花（イ）の21日後と同じ長さでかいています。アサガオは、めしべのもとが小さいので、3日後からは丸いわくの中に大きくした図を出しています。</li>
<li>⑤の花粉は、形の特ちょうを表した模式図で、色と大きさの比は正確ではありません。</li>
</ul>
<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「小学校学習指導要領（平成29年告示）解説 理科編」第5学年 B（1）植物の発芽，成長，結実（''' + A(MEXT_SHO, "文部科学省 小学校学習指導要領解説のページ") + '''）</li>
<li>文部科学省「中学校学習指導要領（平成29年告示）解説 理科編」第2分野（1）ア（イ）㋐ 植物の体の共通点と相違点、（5）ア（ア）㋑ 生物の殖え方（''' + A(MEXT_CHU, "文部科学省 中学校学習指導要領解説のページ") + '''）</li>
<li>岩手県立総合教育センター「小学校理科 観察・実験の手引き」5年「花から実へ」観察1（''' + A(IWATE1, "PDF") + '''）・観察2（''' + A(IWATE2, "PDF") + '''）・実験1（''' + A(IWATE3, "PDF") + '''）</li>
<li>千葉県教育委員会 学習シート 第5学年 生命のつながり（5）「植物の花のつくりと実や種子」（''' + A(CHIBA, "PDF") + '''）</li>
<li>富山県総合教育センター「花粉と花粉管の観察」（''' + A(TOYAMA, "PDF") + '''）</li>
<li>お茶の水女子大学 サイエンス＆エデュケーションセンター「花から実へ ③花粉と花粉管伸長の観察」（''' + A(OCHA, "PDF") + '''）</li>
<li>西野秀昭・上園拓海（2023）「小学校5年生理科の単元『植物の実や種子のでき方』における生物教材の改善に関する研究」福岡教育大学紀要 第72号 第3分冊（''' + A(FUKUOKA, "福岡教育大学学術情報リポジトリ") + '''）</li>
<li>小学校理科（5年）の教科書の「花から実へ」「植物の実や種子のでき方」、中学校理科（1年・3年）の教科書の「花のつくりとはたらき」「生物のふえ方」の単元</li>
</ul>
'''

FAQS = [
    ("受粉とは何ですか？", "おしべの花粉が、めしべの先（柱頭）につくことです。受粉すると、めしべのもと（子房）が実になり、実の中に種子ができます。受粉しなかった花は、実になりません。"),
    ("花のどの部分が実になりますか？", "めしべのもとの部分（中学校では子房といいます）が実になります。ヘチマのめばなでは、花の下にある細長いふくらみが実になります。実の中には種子ができます。"),
    ("受粉の実験で、つぼみにふくろをかけるのはなぜですか？", "花がさいたときに、こん虫や風が運んできた花粉が、めしべの先につかないようにするためです。花粉をつける花（ア）にも、つけない花（イ）にもふくろをかけて、変える条件を「花粉をつけるか、つけないか」だけにします。"),
    ("アサガオの実験で、つぼみのうちにおしべを取るのはなぜですか？", "アサガオは、同じ花のおしべの花粉がめしべの先について受粉する（自家受粉）植物だからです。そのままでは花粉をつけない花をつくれないので、花が開く前のつぼみのうちに、おしべを全部取りのぞいてからふくろをかけます。"),
    ("受粉と受精は、どうちがいますか？", "受粉は、花粉がめしべの柱頭につくことです。受精は、受粉のあと、花粉からのびた花粉管の中を運ばれてきた精細胞の核と、胚珠の中の卵細胞の核が合体することです。受精すると、受精卵は胚に、胚珠は種子に、子房は果実になります（中学校3年で学びます）。"),
    ("トウモロコシのひげは何ですか？", "ひげの1本1本がめしべです。トウモロコシは、めばながたくさん集まってできていて、おばなの花粉が風で運ばれてひげにつくと受粉します。受粉しためばなだけが実（つぶ）になるので、つぶがぬけたところは、受粉しなかったところです。"),
]

SIMS.append(dict(
    slug="hana-jufun", cat="rika", emoji="🌼", score=81,
    title="花から実へシミュレーター（花のつくり・受粉・花粉管と受精・実と種子のでき方）",
    title_tag="受粉・花のつくりのシミュレーター｜花から実へ（おしべ・めしべ・花粉管と受精・実と種子のでき方）小5・中1・中3理科",
    meta_desc="アサガオ・ヘチマの花のつくり、ハチや風による受粉、花粉管がのびて受精するようす、花粉をつけた花とつけない花の実のでき方のちがいを、さわって学べるシミュレーター。花粉の形くらべも。小5「花から実へ」、中1「花のつくり」、中3「生物の殖え方」向け。",
    og_title="花から実へシミュレーター｜花のつくり・受粉・花粉管と受精・実と種子のでき方",
    og_desc="アサガオとヘチマの花のつくり、ハチや風による受粉、花粉管がのびて受精するまで、花粉をつけた花とつけない花をくらべる実験、花粉の形くらべ。小5「花から実へ」から中3「受精」まで使えます。",
    card_desc="花のつくり、ハチや風による受粉、花粉管と受精、花粉あり・なしの実験、花粉の形を5つの画面で。小5〜中3。",
    lead="アサガオとヘチマの花の部分をおして、おしべ・めしべなどの名前とはたらきをたしかめられます。ハチや風が花粉を運んで受粉するようす、花粉をつけた花とつけない花で実のでき方がちがうようすを、動く図で見られます。中学生向けに、花粉管がのびて受精するまでの拡大図もあります。",
    model="小5 花から実へ／中1 花のつくり／中3 受精",
    level="小学5年、中学1年・3年",
    unit="小学校 第5学年 B（1）植物の発芽，成長，結実 ア（エ）／中学校 第2分野（1）ア（イ）㋐ 植物の体の共通点と相違点／中学校 第2分野（5）ア（ア）㋑ 生物の殖え方",
    canvas=STAGE,
    controls=select("pl", "植物", [("asagao", "アサガオ（1つの花におしべとめしべ）"), ("hechima", "ヘチマ（おばな・めばな）")])
             + select("lv", "ことば", [("sho", "小学生向け（めしべの先・めしべのもと）"), ("chu", "中学生向け（柱頭・子房・胚珠）")])
             + slider("tm", "進みぐあい", 0, 100, 0, 0.5),
    buttons=btn("b1", "🏷 名前をぜんぶ表示", True) + btn("b2", "❓ 名前クイズ") + btn("b3", "🌸 分解してならべる"),
    stats=stats([("sM", "いまの画面", False), ("sP", "見ている植物", False), ("sS", "いまのようす", True),
                 ("sK", "受粉", False), ("sR", "実と種子", False), ("sQ", "名前クイズ", False)]),
    legend="花の絵は、形をわかりやすくした模式図です（アサガオは花を切って中を見た形、ヘチマは横から見た形）。花粉の数、④のとちゅうの日ごとの育ち方、⑤の花粉の色と大きさは目安です。④の21日後の長さ（約35cm・約12cm）は、岩手県立総合教育センターの実験結果の例です。",
    article=ARTICLE, faqs=FAQS,
    rel=[("hatsuga-jouken", "🫘", "種子の発芽と成長の条件シミュレーター"), ("medaka-tanjou", "🐟", "メダカのたんじょうシミュレーター"),
         ("kisetsu-seibutsu", "🌸", "季節と生き物シミュレーター"),
         ("saibou-bunretsu", "🧫", "細胞分裂シミュレーター"), ("mendel-iden", "🌱", "遺伝の規則性シミュレーター")],
    js=JS))
