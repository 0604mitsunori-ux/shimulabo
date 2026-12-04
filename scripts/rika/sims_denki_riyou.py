# -*- coding: utf-8 -*-
"""理科の授業向けシミュ：電気の利用（2026-12-04）
   denki-riyou … 小6「電気の利用」A（4）（発電・蓄電・電気の変換・センサーとプログラミング）
   ①つくる（手回し発電機／光電池）②ためる（コンデンサー）③くらべる（豆電球と発光ダイオードの点灯時間）
   ④変える（光・音・熱・運動）⑤プログラム（明るさセンサー・人感センサーで明かりを自動でつける）

   数値の出どころ（記事の「参考」にも書く）
   ・手回し発電機とコンデンサー：板橋区立中根橋小 工藤周一「手回し発電機で効率良く蓄電！」（お茶の水女子大学 SEC 掲載）の測定
       1秒に2回で30回 → 3, 3, 3.1 V ／ 60回 → 4.8, 4.5, 4.8 V（2回測定）／ 充電の電流 220〜280 mA
     → V = K·f·(1 − exp(−t/TC)) に2点を通して K, TC を決める（下の計算）。C は 1.0 F（耐電圧 5.5 V）とする。
   ・豆電球 2.5 V・0.3 A、発光ダイオードの電流 10〜30 mA、電流制限抵抗 200 Ω：富山県総合教育センター「豆電球と発光ダイオード」
   ・赤色LED 順電圧 2.0 V（20 mA、標準）：OptoSupply OSDR5113A データシート
   ・白熱電球の特性（消費電力 ∝ 電圧^1.6、明るさ ∝ 電圧^3.4）：照明の分野で使われる経験式
   ・モーター：マブチモーター FA-130RA-2270（1.5 V、無負荷 9100 r/min・0.20 A、停動 2.20 A）
   ・電熱線：ニクロム線（1種）の抵抗率 1.08 μΩ·m（JIS C 2520）、太さ 0.23 mm（宮城県総合教育センターの例）、長さ 10 cm
   ・電子オルゴール：長崎大学 富山・太田（2013）「約2 F・約2.0 V で約15分」から逆算（止まる電圧 1.0 V は仮定）
   ・日の出・日の入り：国立天文台 令和8年（2026）暦要項 東京の日出入"""
import math
from common import slider, select, btn, stats, T, N, P

MEXT_SHO = "https://www.mext.go.jp/a_menu/shotou/new-cs/1387014.htm"
KUDOU = "https://www.cf.ocha.ac.jp/archive/sec/usrimg/cst/h21_sakuhin/16kudou.pdf"
TOYAMA = "https://www.digirika.tym.ed.jp/wp-content/uploads/2014/01/denkyu_diode.pdf"
MIYAGI = "https://www.edu-c.pref.miyagi.jp/midori/science/jugyo-sien/jugyouan/pointo2011/sinpoint/pointpdf/69.pdf"
IBARAKI = "https://www.center.ibk.ed.jp/wysiwyg/file/download/1/712"
NAGASAKI = "https://nagasaki-u.repo.nii.ac.jp/record/7500/files/kyoukakyouiku53_27.pdf"
NAOJ = "https://eco.mtk.nao.ac.jp/koyomi/yoko/2026/rekiyou264.html"
LEDDS = "https://akizukidenshi.com/goodsaffix/OSDR5113A.pdf"
NARIKA = "https://global.narika.jp/product/102634w0"
def A(url, label): return '<a href="%s" target="_blank" rel="noopener">%s</a>' % (url, label)
def F(t): return '<span style="white-space:nowrap">%s</span>' % t

# ---------- 計算（JS と同じ式・同じ定数） ----------
# 手回し発電機＋コンデンサー：工藤（2010）の測定の平均（1秒に2回）
V30 = (3 + 3 + 3.1) / 3                      # 30回（15秒）
V60 = (4.8 + 4.5 + 4.8 + 4.8 + 4.5 + 4.8) / 6    # 60回（30秒）
I_CHG = (220 + 220 + 225 + 270 + 280 + 280) / 6 / 1000   # 充電の電流の平均（A）
F0 = 2.0                                     # 1秒に2回
_u = V60 / V30 - 1
TC = -15 / math.log(_u)                      # 時定数（秒）= 内部抵抗 × 容量
K = V30 / (1 - _u) / F0                      # 1秒に1回あたりの電圧（V）
CAP, VMAX = 1.0, 5.5                         # コンデンサー 1.0 F・耐電圧 5.5 V
RG = TC / CAP                                # 発電機の内部抵抗（Ω）
C_CHECK = TC / (K * F0 / I_CHG)              # 電流の測定から逆算した容量（F）＝ 1.0 F と矛盾しないことの確かめ
B_V, B_I, B_P, B_L = 2.5, 0.3, 0.6, 3.4      # 豆電球 2.5 V・0.3 A、電流 ∝ V^0.6（消費電力 ∝ V^1.6）、明るさ ∝ V^3.4
L_V, L_I, L_R = 2.0, 0.020, 200.0            # 赤色LED 2.0 V（20 mA）、電流制限抵抗 200 Ω
L_N = 2 * 1.380649e-23 * 298.15 / 1.602176634e-19    # 理想係数2 × kT/q（25℃）
M_VN, M_I, M_IS, M_RPM = 1.5, 0.20, 2.20, 9100.0     # FA-130RA-2270
M_R = M_VN / M_IS
M_KE = (M_VN - M_I * M_R) / M_RPM
H_RHO, H_D, H_LEN = 1.08e-6, 0.23e-3, 0.10   # ニクロム線
H_R = H_RHO * H_LEN / (math.pi * (H_D / 2) ** 2)
O_V = 1.0                                    # 電子オルゴールが止まる電圧（仮定）
O_I = 2.2 * (2.0 - O_V) / 900                # 長崎大の実験（2.2 F・2.0 V・約15分）から逆算
OFF = 0.01                                   # 定格の1％より小さくなったら「消えた」

def bulb_i(v): return 0.0 if v <= 0 else B_I * (v / B_V) ** B_P
def bulb_l(v): return 0.0 if v <= 0 else (v / B_V) ** B_L
def led_i(vs, rs):
    if vs < 1: return 0.0
    lo, hi = -21.0, -1.6
    for _ in range(44):
        m = (lo + hi) / 2; i = math.exp(m)
        if L_V + L_N * math.log(i / L_I) + i * rs > vs: hi = m
        else: lo = m
    return math.exp((lo + hi) / 2)
def gen_bulb(e):
    lo, hi = 0.0, e
    for _ in range(44):
        m = (lo + hi) / 2
        if m + RG * bulb_i(m) > e: hi = m
        else: lo = m
    return (lo + hi) / 2
DEV = dict(
    bulb=(0.02, lambda v: bulb_i(v), lambda v, v0: bulb_l(v) >= OFF),
    led=(0.25, lambda v: led_i(v, L_R), lambda v, v0: led_i(v, L_R) >= L_I * OFF),
    mbox=(0.5, lambda v: O_I if v >= O_V else 0.0, lambda v, v0: v >= O_V),
    motor=(0.02, lambda v: M_I if v > M_I * M_R else v / M_R, lambda v, v0: v > M_I * M_R),
    heat=(0.01, lambda v: v / H_R, lambda v, v0: v >= 0.1 * v0))
def v_n(n): return K * F0 * (1 - math.exp(-(n / F0) / TC))
def disc(dev, v0):
    dt, cur, on = DEV[dev]; v, t, n = v0, 0.0, 1
    if not on(v, v0): return 0.0, cur(v0)
    while n < 40000:
        v1 = max(0.0, v - cur(v) * dt / 2 / CAP); v = max(0.0, v - cur(v1) * dt / CAP); t += dt; n += 1
        if not on(v, v0): return t, cur(v0)
    return t, cur(v0)
def f_s(t):
    if t < 60: return "%.1f秒" % t
    s = int(math.floor(t + 0.5)); return "%d分%d秒" % (s // 60, s % 60)
def f_a(i): return ("%.2f A" % i) if i >= 0.1 else (("%.3f A" % i) if i >= 0.01 else ("%.4f A" % i))

NS = [10, 20, 30, 40, 50]
RES = {n: dict(v=v_n(n), b=disc("bulb", v_n(n))[0], l=disc("led", v_n(n))[0]) for n in NS}
DN = [("bulb", "豆電球", "光（と熱）"), ("led", "発光ダイオード", "光"), ("mbox", "電子オルゴール", "音"), ("motor", "モーター", "運動（回る動き）"), ("heat", "電熱線", "熱")]
RES30 = {k: disc(k, v_n(30)) for k, _, _ in DN}

# プログラムの画面：国立天文台 令和8年（2026）暦要項 東京の日出入
SEAS = [("haru", "3月22日（春分のころ）", 5 + 42 / 60, 17 + 54 / 60), ("natsu", "6月20日（夏至のころ）", 4 + 25 / 60, 19.0), ("fuyu", "12月17日（冬至のころ）", 6 + 44 / 60, 16.5)]
VIS = [7.5, 8 + 10 / 60, 15 + 40 / 60, 17 + 20 / 60, 18.5, 19.75, 21 + 10 / 60, 22.5]   # 人が通る時こく（場面の設定）
VD = 2 / 60                                                                            # 1回に、センサーの前にいる時間（2分・場面の設定）
def _ov(a, b, c, d): return max(0.0, min(b, d) - max(a, c))
def on_min(pg, r, s):
    dk = lambda a, b: _ov(a, b, 0, r) + _ov(a, b, s, 24)
    if pg == "A": return 1440.0
    if pg == "B": return dk(0, 24) * 60
    return sum(((VD if pg == "C" else dk(v, v + VD)) * 60) for v in VIS)
def f_d(m):
    m = int(round(m)); return ("%d時間%s" % (m // 60, ("%d分" % (m % 60)) if m % 60 else "")) if m >= 60 else "%d分" % m
def f_hm(h): m = int(round(h * 60)); return "%d時%02d分" % (m // 60, m % 60)

STAGE = r'''
<style>
.dr-tabs{display:flex;gap:6px;flex-wrap:wrap;justify-content:center;width:100%;max-width:640px;}
.dr-tabs button{flex:1 1 100px;border:1.5px solid var(--line);background:#fff;border-radius:999px;padding:10px 6px;font:inherit;font-size:14px;font-weight:800;color:var(--ink-2);cursor:pointer;line-height:1.3;}
.dr-tabs button.on{background:#0e7490;border-color:#0e7490;color:#fff;}
.dr-cap{display:none;width:100%;box-sizing:border-box;margin:0;padding:8px 12px;border-radius:10px;background:#ecfeff;border:1px solid #a5f3fc;font-size:13.5px;font-weight:700;color:#155e75;line-height:1.6;min-height:4.8em;text-align:left;}
@media(max-width:540px){.dr-cap{display:block;}}
</style>
<div class="dr-tabs" role="tablist">
  <button type="button" data-m="tsukuru" class="on">① つくる</button>
  <button type="button" data-m="tameru">② ためる</button>
  <button type="button" data-m="kuraberu">③ くらべる</button>
  <button type="button" data-m="kaeru">④ 変える</button>
  <button type="button" data-m="program">⑤ プログラム</button>
</div>
<canvas id="cv" class="lab light" width="640" height="580" aria-label="手回し発電機に豆電球をつないだ図。ハンドルを回すと電気ができて、豆電球がつきます"></canvas>
<p id="cap" class="dr-cap" aria-live="polite"></p>
'''

JS = r'''
  const cv=$('cv'); const dpr=Math.min(2,window.devicePixelRatio||1); const W=cv.width,H=cv.height; cv.width=W*dpr; cv.height=H*dpr; const ctx=cv.getContext('2d'); ctx.setTransform(dpr,0,0,dpr,0,0);
  const FF='"Hiragino Sans","Hiragino Kaku Gothic ProN","Noto Sans JP","Yu Gothic UI","Yu Gothic",Meiryo,sans-serif', TAU=Math.PI*2;
  function tx(s,x,y,size,col,align,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; ctx.fillStyle=col; ctx.textAlign=align||'left'; ctx.fillText(s,x,y); ctx.textAlign='left'; }
  function tw(s,size,bold){ ctx.font=(bold?'bold ':'')+size+'px '+FF; return ctx.measureText(s).width; }
  function rr(x,y,w,h,r){ r=Math.min(r,w/2,h/2); ctx.beginPath(); ctx.moveTo(x+r,y); ctx.arcTo(x+w,y,x+w,y+h,r); ctx.arcTo(x+w,y+h,x,y+h,r); ctx.arcTo(x,y+h,x,y,r); ctx.arcTo(x,y,x+w,y,r); ctx.closePath(); }
  function box(x,y,w,h,r,fill,stroke,lw){ rr(x,y,w,h,r); if(fill){ ctx.fillStyle=fill; ctx.fill(); } if(stroke){ ctx.strokeStyle=stroke; ctx.lineWidth=lw||1.5; ctx.stroke(); } }
  function ln(x1,y1,x2,y2){ ctx.beginPath(); ctx.moveTo(x1,y1); ctx.lineTo(x2,y2); ctx.stroke(); }
  function dot(x,y,r,c){ ctx.fillStyle=c; ctx.beginPath(); ctx.arc(x,y,Math.max(0.1,r),0,TAU); ctx.fill(); }
  function wrap(s,x,y,maxW,size,col,bold,lh){ ctx.font=(bold?'bold ':'')+size+'px '+FF; let line=''; for(const ch of s){ if(ctx.measureText(line+ch).width>maxW&&line&&'、。）」'.indexOf(ch)<0){ tx(line,x,y,size,col,'left',bold); y+=lh; line=ch; } else line+=ch; } if(line){ tx(line,x,y,size,col,'left',bold); y+=lh; } return y; }
  function pill(s,x,y,size,fg,bg,align){ const w=tw(s,size,true)+18, x0=align==='center'?x-w/2:align==='right'?x-w:x; box(x0,y-size-5,w,size+12,(size+12)/2,bg,null); tx(s,x0+9,y,size,fg,'left',true); }
  function glow(x,y,r,rgb,a){ if(a<=0.01) return; const g=ctx.createRadialGradient(x,y,0,x,y,r); g.addColorStop(0,'rgba('+rgb+','+Math.min(1,a).toFixed(3)+')'); g.addColorStop(1,'rgba('+rgb+',0)'); ctx.fillStyle=g; ctx.beginPath(); ctx.arc(x,y,r,0,TAU); ctx.fill(); }
  function head(a,b){ tx(a,14,25,17,'#0f172a','left',true); if(b) tx(b,14,45,12.5,'#334155','left',false); }
  const lerp=(a,b,t)=>a+(b-a)*t, sstep=(a,b,x)=>{ const t=clamp((x-a)/(b-a),0,1); return t*t*(3-2*t); };

  // ===== 計算（定数の出どころは記事の「参考」）
  const K=__K__, TC=__TC__, CAP=__CAP__, RG=TC/CAP, F0=__F0__, VMAX=__VMAX__;
  const B_V=__BV__, B_I=__BI__, B_P=__BP__, B_L=__BL__, L_V=__LV__, L_I=__LI__, L_N=__LN__, L_R=__LR__, M_I=__MI__, M_R=__MR__, M_KE=__MKE__, M_RPM=__MRPM__, H_R=__HR__, O_I=__OI__, O_V=__OV__, OFF=__OFF__;
  const bulbI=V=>V<=0?0:B_I*Math.pow(V/B_V,B_P), bulbL=V=>V<=0?0:Math.pow(V/B_V,B_L);
  function ledI(Vs,Rs){ if(Vs<1) return 0; let lo=-21, hi=-1.6; for(let i=0;i<44;i++){ const m=(lo+hi)/2, I=Math.exp(m); if(L_V+L_N*Math.log(I/L_I)+I*Rs>Vs) hi=m; else lo=m; } return Math.exp((lo+hi)/2); }
  function genBulb(E){ let lo=0, hi=E; for(let i=0;i<44;i++){ const m=(lo+hi)/2; if(m+RG*bulbI(m)>E) hi=m; else lo=m; } return (lo+hi)/2; }
  const DEV={
    bulb:{nm:'豆電球',to:'光',to2:'光（と熱）',col:'#ca8a04',dt:0.02,I:V=>bulbI(V),on:V=>bulbL(V)>=OFF,w:['ついている','消えた','つかない']},
    led:{nm:'発光ダイオード',to:'光',to2:'光',col:'#dc2626',dt:0.25,I:V=>ledI(V,L_R),on:V=>ledI(V,L_R)>=L_I*OFF,w:['ついている','消えた','つかない']},
    mbox:{nm:'電子オルゴール',to:'音',to2:'音',col:'#b45309',dt:0.5,I:V=>V>=O_V?O_I:0,on:V=>V>=O_V,w:['鳴っている','止まった','鳴らない']},
    motor:{nm:'モーター',to:'運動',to2:'運動（回る動き）',col:'#0284c7',dt:0.02,I:V=>V>M_I*M_R?M_I:V/M_R,on:V=>V>M_I*M_R,w:['回っている','止まった','回らない']},
    heat:{nm:'電熱線',to:'熱',to2:'熱',col:'#ea580c',dt:0.01,I:V=>V/H_R,on:(V,V0)=>V>=0.1*V0,w:['熱くなっている','冷めた','熱くならない']} };
  const DKEYS=['bulb','led','mbox','motor','heat'];
  const vN=n=>K*F0*(1-Math.exp(-(n/F0)/TC));
  const dcache={};
  function disc(dev,V0){ const key=dev+V0.toFixed(4); if(dcache[key]) return dcache[key]; const d=DEV[dev], dt=d.dt, vs=[V0]; let V=V0, t=0, tOff=d.on(V,V0)?-1:0;
    while(vs.length<40000){ const V1=Math.max(0,V-d.I(V)*dt/2/CAP); V=Math.max(0,V-d.I(V1)*dt/CAP); t+=dt; vs.push(V); if(tOff<0&&!d.on(V,V0)) tOff=t; if(tOff>=0&&t>tOff*1.25+3) break; }
    if(tOff<0) tOff=t; return dcache[key]={dev:dev,dt:dt,V:vs,V0:V0,tOff:tOff,I0:d.I(V0),tEnd:t}; }
  function vAt(tr,t){ const u=clamp(t/tr.dt,0,tr.V.length-1), i=Math.min(tr.V.length-2,Math.floor(u)); return tr.V[i]+(tr.V[i+1]-tr.V[i])*(u-i); }
  function lvl(dev,V,V0){ if(dev==='bulb') return bulbL(V); if(dev==='led') return ledI(V,L_R)/L_I; if(dev==='mbox') return V>=O_V?1:0; if(dev==='motor') return V>M_I*M_R?clamp((V-M_I*M_R)/M_KE/M_RPM,0.08,1.6):0; return clamp(V*V/H_R/1.5,0,1)*(V>=0.1*V0?1:0.3); }
  const fA=I=>{ const a=Math.abs(I); return (a<5e-5?'0':a>=0.1?a.toFixed(2):a>=0.01?a.toFixed(3):a.toFixed(4))+' A'; };
  const fS=t=>{ if(t<60) return t.toFixed(1)+'秒'; const s=Math.round(t); return Math.floor(s/60)+'分'+(s%60)+'秒'; };
  const hm=h=>{ const m=Math.round(h*60); return Math.floor(m/60)+'時'+String(m%60).padStart(2,'0')+'分'; };
  const dur=m=>{ m=Math.round(m); return m>=60?Math.floor(m/60)+'時間'+(m%60?(m%60)+'分':''):m+'分'; };

  // ===== 状態（window.__t.s から見える）
  const MODES=['tsukuru','tameru','kuraberu','kaeru','program'];
  const MN={tsukuru:'① つくる',tameru:'② ためる',kuraberu:'③ くらべる',kaeru:'④ 変える',program:'⑤ プログラム'};
  const SEAS={haru:{nm:'3月22日',r:5+42/60,s:17+54/60},natsu:{nm:'6月20日',r:4+25/60,s:19},fuyu:{nm:'12月17日',r:6+44/60,s:16.5}};
  const VIS=[7.5,8+10/60,15+40/60,17+20/60,18.5,19.75,21+10/60,22.5], VD=2/60, WK=1.2/60, DOOR=0.857, RANGE=0.25;
  const PGN={A:'ずっと つけたまま',B:'暗くなったら つける',C:'人が近づいたら つける',D:'暗くて、人が近づいたら つける'};
  const S={mode:'tsukuru',src:'gen',dev:'bulb',f:2,fc:2,fm:0,dir:1,man:false,drag:false,ang:-0.6,ph:0,ma:0,li:100,an:0,n:30,clock:0,
    A:{st:'idle',turns:0,V:0,V0:0,t:0,rec:{}}, B:{st:'idle',t:0,ff:false}, C:{st:'idle',t:0,ff:false},
    P:{pg:'D',ss:'haru',hr:18.5,px:0.2,play:false,drag:false}};
  const P_=S.P;
  let capText='';

  // ①：いまの電流など
  function live(){ const d=S.dev; let E=0, I=0, V=0, lv=0, rev=false, spin=0, mv=0;
    if(S.src==='sun'){ const p=(S.li/100)*Math.max(0,Math.cos(S.an*Math.PI/180)); spin=p>0.08?p*S.dir:0; return {sun:true,p:p,E:0,I:p*0.3*S.dir,V:0,lv:Math.abs(spin),rev:false,spin:spin,mv:p*S.dir,ok:p>0.08}; }
    E=K*S.fc; const sg=S.dir;
    if(d==='bulb'){ V=genBulb(E); I=bulbI(V)*sg; lv=bulbL(V); }
    else if(d==='led'){ if(sg>0){ I=ledI(E,L_R+RG); lv=I/L_I; V=E-I*RG; } else { rev=E>0.3; V=E; } }
    else if(d==='motor'){ const i=Math.min(M_I,E/(RG+M_R)); V=E-i*RG; const rpm=Math.max(0,(V-i*M_R)/M_KE); I=i*sg; spin=rpm>0?clamp(rpm/M_RPM,0.08,1.6)*sg:0; lv=Math.abs(spin); }
    else if(d==='heat'){ const i=E/(RG+H_R); V=i*H_R; I=i*sg; lv=clamp(i*i*H_R/0.15,0,1); }
    else { if(sg>0){ V=E; if(E>=O_V){ I=O_I; lv=1; } } else { rev=E>0.3; V=E; } }
    mv=Math.sign(I)*Math.pow(Math.min(1,Math.abs(I)/0.3),0.4);
    return {sun:false,E:E,I:I,V:V,lv:lv,rev:rev,spin:spin,mv:mv,ok:lv>=(d==='bulb'?OFF:d==='led'?OFF:0.02)}; }

  // ⑤：プログラム
  const isDark=(h,ss)=>{ const q=SEAS[ss||P_.ss]; return h<q.r||h>=q.s; };
  const isNear=()=>Math.abs(P_.px-DOOR)<RANGE;
  const lampOn=(pg,dk,nr)=>pg==='A'?true:pg==='B'?dk:pg==='C'?nr:(dk&&nr);
  const ov=(a,b,c,d)=>Math.max(0,Math.min(b,d)-Math.max(a,c));
  function onUntil(pg,h,ss){ const q=SEAS[ss||P_.ss], dk=(a,b)=>ov(a,b,0,q.r)+ov(a,b,q.s,24); if(pg==='A') return h*60; if(pg==='B') return dk(0,h)*60; let m=0; VIS.forEach(v=>{ const b=Math.min(h,v+VD); if(b>v) m+=(pg==='C'?b-v:dk(v,b))*60; }); return m; }
  function visitAt(h){ for(let i=0;i<VIS.length;i++){ if(h>=VIS[i]-WK&&h<=VIS[i]+VD+WK) return i; } return -1; }
  function scriptPx(h){ const i=visitAt(h); if(i<0) return 0.04; const v=VIS[i], e=DOOR-RANGE; if(h<v) return lerp(0.04,e-0.004,(h-(v-WK))/WK); if(h>v+VD) return lerp(e-0.004,0.04,(h-v-VD)/WK); return e+0.004+(RANGE-0.05)*Math.sin(Math.PI*(h-v)/VD); }

  // ===== 時間を進める
  function update(dt){ S.clock+=dt; const m=S.mode;
    if(m==='tsukuru'){
      if(S.man){ S.fm*=Math.exp(-dt*(S.drag?2:2.6)); if(!S.drag) S.ang+=S.fm*TAU*dt; S.fc=Math.min(4,Math.abs(S.fm)); if(Math.abs(S.fm)>0.04) S.dir=S.fm>0?1:-1; }
      else { S.fc+=(S.f-S.fc)*Math.min(1,dt*5); if(Math.abs(S.f-S.fc)<0.002) S.fc=S.f; S.ang+=S.dir*S.fc*TAU*dt; }
      const r=live(); if(Math.abs(r.I)>1e-6) S.ph+=dt*Math.sign(r.I)*(26+110*Math.pow(Math.min(1,Math.abs(r.I)/0.3),0.4)); S.ma+=dt*r.spin*22; }
    else if(m==='tameru'){ const a=S.A;
      if(a.st==='charging'){ a.turns=Math.min(S.n,a.turns+F0*dt); a.V=vN(a.turns); S.ang+=TAU*F0*dt; S.ph+=dt*(30+90*(K*F0-a.V)/(K*F0)); if(a.turns>=S.n-1e-9){ a.st='charged'; a.V0=a.V; syncBtns(); } }
      else if(a.st==='using'){ const tr=disc('bulb',a.V0); a.t+=dt; S.ph+=dt*(26+110*Math.pow(Math.min(1,bulbI(a.V)/0.3),0.4)); if(a.t>=tr.tOff){ a.t=tr.tOff; a.st='done'; a.rec[S.n]=tr.tOff; syncBtns(); } a.V=vAt(tr,a.t); } }
    else if(m==='kuraberu'||m==='kaeru'){ const b=m==='kuraberu'?S.B:S.C; if(b.st==='run'){ b.t+=dt*(b.ff?30:1); S.ph+=dt*60; const e=endT(); if(b.t>=e){ b.t=e; b.st='done'; b.ff=false; syncBtns(); } }
      if(m==='kaeru'&&b.st==='run'){ const tr=disc(S.dev,vN(S.n)); S.ma+=dt*lvl('motor',vAt(tr,b.t),tr.V0)*22; } }
    else { if(P_.play){ const i=visitAt(P_.hr); let nx=24; VIS.forEach(v=>{ if(v-WK>P_.hr+1e-9) nx=Math.min(nx,v-WK); });
        if(i>=0) P_.hr=Math.min(24,P_.hr+dt*(VD+2*WK)/2.4); else P_.hr=Math.min(nx,P_.hr+dt*2.4);
        P_.px=scriptPx(P_.hr); if(P_.hr>=24){ P_.hr=24; P_.play=false; P_.px=0.2; syncBtns(); } syncHr(); } }
  }
  function endT(){ const V0=vN(S.n); if(S.mode==='kuraberu') return Math.max(disc('bulb',V0).tOff,disc('led',V0).tOff,0.5); return Math.max(disc(S.dev,V0).tOff,0.5); }

  // ===== 絵の部品
  function wire(pts,col,lw){ ctx.strokeStyle=col||'#334155'; ctx.lineWidth=lw||3; ctx.lineJoin='round'; ctx.lineCap='round'; ctx.beginPath(); pts.forEach((p,i)=>i?ctx.lineTo(p[0],p[1]):ctx.moveTo(p[0],p[1])); ctx.stroke(); ctx.lineCap='butt'; }
  function flow(pts,dirn,ph){ if(!dirn) return; const seg=[]; let L=0; for(let i=0;i<pts.length-1;i++){ const l=Math.hypot(pts[i+1][0]-pts[i][0],pts[i+1][1]-pts[i][1]); seg.push(l); L+=l; }
    const sp=26, off=((ph%sp)+sp)%sp; for(let s=off;s<L;s+=sp){ let q=s, i=0; while(i<seg.length-1&&q>seg[i]){ q-=seg[i]; i++; } const u=seg[i]?q/seg[i]:0; dot(lerp(pts[i][0],pts[i+1][0],u),lerp(pts[i][1],pts[i+1][1],u),3.4,'#f59e0b'); } }
  function dBulb(x,y,s,L){ const a=clamp(Math.pow(clamp(L,0,3),0.45),0,1.3); glow(x,y,34*s*(1+0.5*a),'253,224,71',a*0.9);
    ctx.fillStyle=L>=OFF?'rgba(254,240,138,'+(0.45+0.55*Math.min(1,a)).toFixed(2)+')':'#f8fafc'; ctx.strokeStyle='#64748b'; ctx.lineWidth=1.8; ctx.beginPath(); ctx.arc(x,y,17*s,0,TAU); ctx.fill(); ctx.stroke();
    ctx.strokeStyle=L>=OFF?'#ea580c':'#94a3b8'; ctx.lineWidth=1.6; ctx.beginPath(); ctx.moveTo(x-6*s,y+14*s); ctx.lineTo(x-5*s,y); for(let i=1;i<=4;i++) ctx.lineTo(x-5*s+i*2.5*s,y+(i%2?-4:0)*s); ctx.lineTo(x+6*s,y+14*s); ctx.stroke();
    box(x-9*s,y+15*s,18*s,13*s,2,'#cbd5e1','#64748b',1.2); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1; for(let i=1;i<3;i++) ln(x-9*s,y+15*s+i*4.3*s,x+9*s,y+15*s+i*4.3*s);
    box(x-14*s,y+28*s,28*s,10*s,3,'#475569',null); }
  function dLed(x,y,s,L){ const a=clamp(L,0,1.2); glow(x,y-3*s,30*s*(1+0.5*a),'248,113,113',Math.pow(a,0.4)*0.95);
    ctx.fillStyle=a>=OFF?'#ef4444':'#fecaca'; ctx.strokeStyle='#991b1b'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(x-9*s,y+10*s); ctx.lineTo(x-9*s,y-4*s); ctx.arc(x,y-4*s,9*s,Math.PI,0); ctx.lineTo(x+9*s,y+10*s); ctx.closePath(); ctx.fill(); ctx.stroke();
    if(a>=OFF) dot(x-3*s,y-6*s,3*s,'rgba(255,255,255,.75)');
    box(x-11*s,y+10*s,22*s,4*s,1,'#dc2626','#991b1b',1); ctx.strokeStyle='#64748b'; ctx.lineWidth=2; ln(x-4*s,y+14*s,x-4*s,y+36*s); ln(x+4*s,y+14*s,x+4*s,y+29*s);
    tx('＋',x-15*s,y+33*s,10*s,'#b91c1c','center',true); tx('−',x+14*s,y+29*s,10*s,'#1d4ed8','center',true); }
  function dMotor(x,y,s,ang,spd){ box(x-20*s,y-13*s,40*s,26*s,6,'#cbd5e1','#475569',1.6); box(x-25*s,y-7*s,5*s,14*s,2,'#94a3b8',null); ctx.strokeStyle='#475569'; ctx.lineWidth=3; ln(x+20*s,y,x+31*s,y);
    const px=x+31*s, r=21*s; if(spd>0.5){ ctx.fillStyle='rgba(56,189,248,.3)'; ctx.beginPath(); ctx.arc(px,y,r,0,TAU); ctx.fill(); }
    ctx.fillStyle='#0ea5e9'; for(let i=0;i<3;i++){ const a=ang+i*TAU/3; ctx.beginPath(); ctx.ellipse(px+Math.cos(a)*r*0.55,y+Math.sin(a)*r*0.55,r*0.5,r*0.17,a,0,TAU); ctx.fill(); } dot(px,y,3.5*s,'#334155'); }
  function dMbox(x,y,s,on){ box(x-22*s,y-15*s,44*s,30*s,5,'#fde68a','#b45309',1.6); ctx.strokeStyle='#b45309'; ctx.lineWidth=1.3; for(let i=1;i<=3;i++){ ctx.beginPath(); ctx.arc(x,y,i*4*s,0,TAU); ctx.stroke(); }
    if(on){ for(let i=0;i<3;i++){ const u=((S.clock*0.6+i/3)%1); tx(i%2?'♪':'♫',x-18*s+i*18*s+5*Math.sin(S.clock*3+i),y-20*s-u*24*s,(12+3*i)*Math.min(1.4,s),'rgba(180,83,9,'+(1-u).toFixed(2)+')','center',true); } } }
  function dHeat(x,y,s,h){ const c=h>0.02?'rgb('+Math.round(lerp(148,239,h))+','+Math.round(lerp(163,68,h))+','+Math.round(lerp(184,68,h))+')':'#94a3b8'; if(h>0.05) glow(x,y,36*s,'251,146,60',h*0.6);
    box(x-27*s,y-12*s,5*s,32*s,2,'#475569',null); box(x+22*s,y-12*s,5*s,32*s,2,'#475569',null); ctx.strokeStyle=c; ctx.lineWidth=2.4*s; ctx.beginPath(); for(let i=0;i<=40;i++){ const u=i/40; ctx.lineTo(x-22*s+u*44*s,y-4*s+Math.sin(u*TAU*5)*5*s); } ctx.stroke();
    if(h>0.15){ ctx.strokeStyle='rgba(239,68,68,'+(0.55*h).toFixed(2)+')'; ctx.lineWidth=1.5; for(let i=0;i<3;i++){ ctx.beginPath(); for(let k=0;k<8;k++) ctx.lineTo(x-14*s+i*14*s+Math.sin(S.clock*4+k+i)*3,y-14*s-k*3*s); ctx.stroke(); } }
    box(x-31*s,y+20*s,62*s,6*s,2,'#cbd5e1',null); }
  function dDev(dev,x,yb,s,lv,spd){ if(dev==='bulb') dBulb(x,yb-38*s,s,lv); else if(dev==='led') dLed(x,yb-36*s,s,lv); else if(dev==='motor') dMotor(x-6*s,yb-15*s,s,S.ma,spd||0); else if(dev==='mbox') dMbox(x,yb-17*s,s,lv>0); else dHeat(x,yb-26*s,s,lv); }
  function dCap(x,y,s,fr){ ctx.strokeStyle='#64748b'; ctx.lineWidth=2; ln(x-6*s,y+22*s,x-6*s,y+36*s); ln(x+6*s,y+22*s,x+6*s,y+40*s);
    box(x-15*s,y-24*s,30*s,48*s,6,'#1e3a8a','#0f172a',1.5); box(x-15*s,y-24*s,9*s,48*s,3,'#93c5fd',null); tx('−',x-10.5*s,y+4*s,11*s,'#1e3a8a','center',true);
    const gx=x+22*s, gh=48*s, gw=11*s; box(gx,y-24*s,gw,gh,3,'#fff','#64748b',1.2); if(fr>0.01){ const hh=Math.max(2,(gh-3)*clamp(fr,0,1)); ctx.fillStyle='#facc15'; ctx.fillRect(gx+1.5,y-24*s+gh-1.5-hh,gw-3,hh); } }
  const HR=52;
  function dGen(x0,y0,ang,hl,arrowDir,sc){ sc=sc||1; ctx.save(); ctx.translate(x0,y0); ctx.scale(sc,sc); const x=0, y=0;
    box(x-62,y-44,150,88,14,'rgba(186,230,253,.6)','#0369a1',2); box(x+40,y-17,42,34,5,'#94a3b8','#475569',1.4);
    ctx.save(); ctx.rotate(ang); ctx.fillStyle='#fbbf24'; ctx.strokeStyle='#b45309'; ctx.lineWidth=1.4; ctx.beginPath(); for(let i=0;i<24;i++){ const a=i*TAU/24, r=i%2?30:25; ctx.lineTo(Math.cos(a)*r,Math.sin(a)*r); } ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.restore();
    ctx.save(); ctx.translate(x+36,y); ctx.rotate(-ang*3.4); ctx.fillStyle='#fde68a'; ctx.strokeStyle='#b45309'; ctx.lineWidth=1.2; ctx.beginPath(); for(let i=0;i<12;i++){ const a=i*TAU/12, r=i%2?9:6.5; ctx.lineTo(Math.cos(a)*r,Math.sin(a)*r); } ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.restore();
    if(arrowDir){ const a0=-2.3, a1=-0.85, R=72; ctx.strokeStyle='#0369a1'; ctx.lineWidth=3; ctx.beginPath(); ctx.arc(x,y,R,a0,a1); ctx.stroke(); const ae=arrowDir>0?a1:a0, t=arrowDir>0?1:-1, ex=x+Math.cos(ae)*R, ey=y+Math.sin(ae)*R, ux=-Math.sin(ae)*t, uy=Math.cos(ae)*t; ctx.fillStyle='#0369a1'; ctx.beginPath(); ctx.moveTo(ex+ux*11,ey+uy*11); ctx.lineTo(ex-uy*7,ey+ux*7); ctx.lineTo(ex+uy*7,ey-ux*7); ctx.closePath(); ctx.fill(); }
    const hx=x+Math.cos(ang)*HR, hy=y+Math.sin(ang)*HR; ctx.strokeStyle='#334155'; ctx.lineWidth=7; ctx.lineCap='round'; ln(x,y,hx,hy); ctx.lineCap='butt'; dot(x,y,6,'#334155'); dot(hx,hy,hl?16:13,hl?'#f97316':'#ef4444'); dot(hx,hy,5,'#fff');
    dot(x+88,y-20,4.5,'#dc2626'); dot(x+88,y+20,4.5,'#334155'); ctx.restore(); }
  function dSun(x,y){ const p=S.li/100, a=-S.an*Math.PI/180;
    glow(x,y-150,40+30*p,'253,224,71',0.25+0.6*p); box(x-26,y-178,52,14,5,'#475569',null); ctx.fillStyle=p>0?'#fde047':'#e2e8f0'; ctx.strokeStyle='#a16207'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.arc(x,y-152,15,0,TAU); ctx.fill(); ctx.stroke();
    const n=Math.round(p*8); ctx.strokeStyle='rgba(234,179,8,.75)'; ctx.lineWidth=2; for(let i=0;i<n;i++){ const xx=x-49+i*14+(8-n)*7; ln(xx,y-128,xx,y-22); ctx.fillStyle='rgba(234,179,8,.9)'; ctx.beginPath(); ctx.moveTo(xx,y-14); ctx.lineTo(xx-4.5,y-24); ctx.lineTo(xx+4.5,y-24); ctx.closePath(); ctx.fill(); }
    ctx.strokeStyle='#475569'; ctx.lineWidth=4; ln(x,y,x,y+40); box(x-30,y+38,60,7,3,'#64748b',null);
    ctx.save(); ctx.translate(x,y); ctx.rotate(a); box(-58,-8,116,16,3,'#1e3a8a','#0f172a',1.5); ctx.strokeStyle='#60a5fa'; ctx.lineWidth=1; for(let i=1;i<6;i++) ln(-58+i*19.3,-8,-58+i*19.3,8); ctx.restore();
    tx('電灯の光',x+34,y-146,11.5,'#a16207','left',true); }
  function dMeter(x,y,v){ box(x-46,y-40,92,62,8,'#fff','#475569',1.8); ctx.strokeStyle='#94a3b8'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.arc(x,y+10,34,Math.PI*1.17,Math.PI*1.83); ctx.stroke();
    for(let i=-4;i<=4;i++){ const a=-Math.PI/2+i*0.26, r2=i%2?38:41; ln(x+Math.cos(a)*34,y+10+Math.sin(a)*34,x+Math.cos(a)*r2,y+10+Math.sin(a)*r2); }
    const a=-Math.PI/2+clamp(v,-1,1)*1.04; ctx.strokeStyle='#dc2626'; ctx.lineWidth=2.4; ln(x,y+10,x+Math.cos(a)*30,y+10+Math.sin(a)*30); dot(x,y+10,3.8,'#334155'); tx('けん流計',x,y+37,11.5,'#334155','center',true); }

  // ===== ① つくる
  const GX=132, GY=252, GS=1.4, TXR=GX+88*GS, TYA=GY-20*GS, TYB=GY+20*GS;
  function msg1(r){ const d=S.dev;
    if(r.sun) return r.ok?'光電池に光が当たると電流が流れ、モーターが回ります。光が強いほど、また光がまっすぐ当たるほど、電流は大きくなります。':'光が弱いか、光がななめに当たっていて、モーターが回るほどの電流が流れていません。';
    if(S.fc<0.05) return 'ハンドルを回していないので、電気はできていません。スライダーを動かすか、赤いハンドルを指で回してみよう。';
    if(d==='bulb') return r.V>3.5?'回しすぎ！ 豆電球に大きな電流が流れて、フィラメントが切れることがあります。':r.lv<OFF?'ゆっくりすぎて、豆電球はまだ光って見えません。もう少し速く回してみよう。':'速く回すほど電流が大きくなり、豆電球は明るくなります。逆に回しても、豆電球はつきます（電流の向きは逆になる）。';
    if(d==='led') return r.rev?'逆に回すと電流の向きが逆になり、発光ダイオードはつきません。発光ダイオードは、＋と−の向きが決まっています。':r.ok?'発光ダイオードは、豆電球よりずっと小さい電流で光ります。ハンドルの手ごたえも軽くなります。':'もう少し速く回すと、発光ダイオードが光ります。';
    if(d==='motor') return r.spin?'モーターが回ります（電気→運動）。逆に回すと電流の向きが逆になり、モーターも逆に回ります。':'ゆっくりすぎて、モーターは回りません。もう少し速く回してみよう。';
    if(d==='mbox') return r.rev?'逆に回すと、電子オルゴールは鳴りません。電子オルゴールも、＋と−の向きが決まっています。':r.ok?'電子オルゴールが鳴ります（電気→音）。使う電流はとても小さく、手ごたえはいちばん軽くなります。':'もう少し速く回すと、電子オルゴールが鳴ります。';
    return '電熱線が熱くなります（電気→熱）。大きな電流が流れるので、ハンドルの手ごたえはいちばん重くなります。'; }
  function drawTsukuru(){ const r=live(), gen=!r.sun, d=gen?S.dev:'motor';
    head('① 電気をつくる',gen?'手回し発電機のハンドルを回すと、電気ができます（赤いハンドルは指でも回せます）':'光電池に光を当てると、電気ができます');
    const A=[[TXR,TYA],[286,TYA],[286,104],[600,104],[600,330],[552,330]], B=[[468,330],[420,330],[420,396],[286,396],[286,TYB],[TXR,TYB]];
    wire(A,'#dc2626'); wire(B,'#334155'); const loop=A.concat(B); flow(r.I>0?loop:loop.slice().reverse(),r.I,Math.abs(S.ph));
    box(456,322,108,16,4,'#e2e8f0','#94a3b8',1.2); dDev(d,510,322,1.7,r.lv,Math.abs(r.spin)); tx(DEV[d].nm,510,360,14,'#0f172a','center',true);
    dMeter(440,104,r.mv);
    if(gen){ dGen(GX,GY,S.ang,S.drag,S.fc>0.05?S.dir:0,GS); tx('手回し発電機',GX+18,GY+84,14,'#0f172a','center',true); }
    else { wire([[GX+40,GY+4],[TXR,TYA]],'#dc2626'); wire([[GX+40,GY+10],[TXR,TYB]],'#334155'); dSun(GX,GY); dot(TXR,TYA,5,'#dc2626'); dot(TXR,TYB,5,'#334155'); tx('光電池',GX,GY+68,14,'#0f172a','center',true); }
    if(Math.abs(r.I)>1e-6) tx(r.I>0?'電流 →':'← 電流',316,92,13,'#b45309','left',true);
    // 下の表示
    box(12,412,616,158,12,'#fff','#cbd5e1',1.2);
    if(gen){ tx('回す速さ',28,436,12,'#64748b','left',true); tx('1秒に '+S.fc.toFixed(1)+' 回',28,465,23,'#0f172a','left',true); tx('回す向き',28,490,12,'#64748b','left',true); tx(S.fc<0.05?'止まっている':S.dir>0?'右回り':'左回り（逆）',28,513,16,S.dir>0||S.fc<0.05?'#0f172a':'#b91c1c','left',true); }
    else { tx('光の強さ',28,436,12,'#64748b','left',true); tx(S.li+'%',28,465,23,'#0f172a','left',true); tx('光電池のかたむき',28,490,12,'#64748b','left',true); tx(S.an+'°'+(S.an===0?'（光がまっすぐ当たる）':''),28,513,16,'#0f172a','left',true); }
    tx('電流の大きさ',226,436,12,'#64748b','left',true); tx(gen?fA(r.I):String(Math.round(r.p*100)),226,465,23,'#b45309','left',true); if(!gen) tx('（いちばん強いときを100）',226+tw(String(Math.round(r.p*100)),23,true)+6,465,11,'#64748b','left',false);
    tx('電流の向き',226,490,12,'#64748b','left',true); tx(Math.abs(r.I)<1e-6?'流れていない':r.I>0?'赤い線 → 黒い線':'黒い線 → 赤い線（逆）',226,513,16,r.I<0?'#b91c1c':'#0f172a','left',true);
    tx(gen?'ハンドルの手ごたえ':'モーターの回る速さ',424,436,12,'#64748b','left',true); const hv=gen?Math.min(1,Math.abs(r.I)/0.3):Math.abs(r.spin);
    box(424,446,190,18,9,'#f1f5f9','#cbd5e1',1); if(hv>0.005) box(424,446,Math.max(18,190*hv),18,9,gen?'#f97316':'#0ea5e9',null); tx(gen?'軽い':'おそい',424,480,11,'#64748b','left',false); tx(gen?'重い':'速い',614,480,11,'#64748b','right',false);
    const st=gen&&r.rev?DEV[d].w[2]:r.ok?DEV[d].w[0]:DEV[d].w[2]; tx(DEV[d].nm+'：'+st,424,513,16,r.ok?'#15803d':'#b91c1c','left',true);
    ctx.strokeStyle='#e2e8f0'; ctx.lineWidth=1; ln(24,524,616,524); wrap(msg1(r),28,543,588,12.5,'#0f172a',true,18);
    capText=MN.tsukuru+'：'+msg1(r); }

  // ===== ② ためる
  function drawTameru(){ const a=S.A, tr=a.V0?disc('bulb',a.V0):null, use=a.st==='using'||a.st==='done', con=!use;
    head('② 電気をためる','手回し発電機をコンデンサーにつなぎ、1秒に2回の速さでハンドルを回します');
    const gx=100, gy=200, R1=[[gx+88,gy-20],[gx+104,gy-20],[gx+104,100],[392,100],[392,272],[327.5,272],[327.5,240]], K1=[[gx+88,gy+20],[250,gy+20],[250,272],[312.5,272],[312.5,235]];
    if(con){ wire(R1,'#dc2626'); wire(K1,'#334155'); if(a.st==='charging') flow(R1,1,S.ph); }
    else { wire([[gx+88,gy-20],[gx+112,gy-30]],'#dc2626'); wire([[gx+88,gy+20],[gx+112,gy+30]],'#334155'); }
    const R2=[[327.5,240],[327.5,292],[478,292],[478,214],[503,214]], K2=[[312.5,235],[312.5,308],[592,308],[592,214],[537,214]];
    if(use){ wire(R2,'#dc2626'); wire(K2,'#334155'); if(a.st==='using') flow(R2.concat(K2.slice().reverse()),1,S.ph); }
    dGen(gx,gy,S.ang,false,a.st==='charging'?1:0); tx('手回し発電機',gx+13,gy+64,13,'#0f172a','center',true);
    dCap(320,190,1.25,a.V/VMAX); tx('コンデンサー',326,124,13,'#0f172a','center',true); tx('（電気をためる）',326,140,11,'#64748b','center',false);
    dBulb(520,174,1.2,use?bulbL(a.V):0); tx('豆電球',520,244,13,'#0f172a','center',true);
    box(18,58,164,62,10,'#f0f9ff','#bae6fd',1.2); tx('ハンドルを回した回数',28,76,11.5,'#0369a1','left',true); tx(Math.floor(a.turns+1e-6)+' 回',28,108,25,'#0f172a','left',true); tx('／'+S.n+'回',28+tw(Math.floor(a.turns+1e-6)+' 回',25,true)+4,108,13,'#64748b','left',true);
    box(204,58,176,34,10,'#fefce8','#fde047',1.2); tx('たまった電気',214,80,11.5,'#854d0e','left',true); tx(a.V.toFixed(2)+' V',372,81,17,'#0f172a','right',true);
    box(440,58,160,62,10,'#fff7ed','#fed7aa',1.2); tx('豆電球がついていた時間',450,76,11.5,'#9a3412','left',true); tx(use?a.t.toFixed(1)+' 秒':'— 秒',450,108,25,use?'#0f172a':'#94a3b8','left',true);
    const hint=a.st==='idle'?'▶「ハンドルを回してためる」をおそう':a.st==='charging'?'ためているところ…（回すほど、電気がたまる）':a.st==='charged'?'たまった！ 発電機をはずして「豆電球につなぐ」をおそう':a.st==='using'?'ためた電気で、豆電球がついている':'消えた。'+S.n+'回ためた電気で '+fS(a.t)+' ついた';
    pill(hint,320,334,12.5,'#fff',a.st==='charged'?'#15803d':a.st==='done'?'#475569':'#0e7490','center');
    // グラフ
    const x0=12, y0=348, w=392, h=222, gx0=x0+46, gx1=x0+w-14, gy0=y0+40, gy1=y0+h-36, X=n=>gx0+(gx1-gx0)*n/50, Y=v=>gy1-(gy1-gy0)*v/VMAX;
    box(x0,y0,w,h,12,'#fff','#cbd5e1',1.2); tx('回した回数と、たまった電気',x0+12,y0+20,12.5,'#0f172a','left',true); tx('電圧（V）',x0+10,y0+34,10.5,'#64748b','left',false); tx('ハンドルを回した回数（回）',(gx0+gx1)/2,y0+h-8,11,'#64748b','center',false);
    ctx.lineWidth=1; for(let v=0;v<=5;v++){ ctx.strokeStyle='#e2e8f0'; ln(gx0,Y(v),gx1,Y(v)); tx(String(v),gx0-6,Y(v)+4,10.5,'#475569','right',false); } for(let n=0;n<=50;n+=10){ ctx.strokeStyle='#e2e8f0'; ln(X(n),gy0,X(n),gy1); tx(String(n),X(n),gy1+15,10.5,'#475569','center',false); }
    ctx.strokeStyle='#dc2626'; ctx.setLineDash([5,4]); ctx.lineWidth=1.2; ln(gx0,Y(VMAX),gx1,Y(VMAX)); ctx.setLineDash([]); tx('コンデンサーの限度 5.5 V',gx1-2,Y(VMAX)+13,10,'#b91c1c','right',true);
    ctx.strokeStyle='#475569'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(gx0,gy0-4); ctx.lineTo(gx0,gy1); ctx.lineTo(gx1,gy1); ctx.stroke();
    const nn=a.st==='idle'?0:a.turns; if(nn>0){ ctx.strokeStyle='#ca8a04'; ctx.lineWidth=3; ctx.lineJoin='round'; ctx.beginPath(); for(let i=0;i<=40;i++){ const q=nn*i/40; ctx.lineTo(X(q),Y(vN(q))); } ctx.stroke(); dot(X(nn),Y(vN(nn)),5,'#ca8a04'); }
    Object.keys(a.rec).forEach(k=>{ const n=+k; ctx.strokeStyle='#0e7490'; ctx.lineWidth=2; ctx.beginPath(); ctx.arc(X(n),Y(vN(n)),6.5,0,TAU); ctx.stroke(); tx(vN(n).toFixed(2)+' V',X(n)-4,Y(vN(n))-11,10.5,'#0e7490','right',true); });
    // 記録
    const rx=412, rw=216; box(rx,y0,rw,h,12,'#fff','#cbd5e1',1.2); tx('記録（豆電球がついた時間）',rx+10,y0+20,12,'#0f172a','left',true);
    [10,20,30,40,50].forEach((n,i)=>{ const yy=y0+34+i*33, v=a.rec[n], sel=n===S.n; box(rx+8,yy,rw-16,28,7,sel?'#ecfeff':'#f8fafc',sel?'#0e7490':'#e2e8f0',sel?1.8:1); tx(n+'回',rx+18,yy+19,13,'#0f172a','left',true);
      if(v!=null){ box(rx+62,yy+8,Math.max(4,82*v/16),12,4,'#facc15',null); tx(fS(v),rx+rw-16,yy+19,13,'#0f172a','right',true); } else tx('まだ',rx+rw-16,yy+19,11.5,'#94a3b8','right',false); });
    tx('回数を変えて、5回ともためしてみよう',rx+10,y0+h-10,10.5,'#64748b','left',false);
    capText=MN.tameru+'：'+hint+'。たまった電気 '+a.V.toFixed(2)+' V。ハンドルを多く回すほど、コンデンサーにたまる電気は多くなり、豆電球は長くつきます。'; }

  // ===== ③ くらべる
  function tick(tm){ const c=[2,5,10,20,30,60,120,300,600]; for(const s of c) if(tm/s<=7) return s; return 1200; }
  const tl=s=>s<60?s+'秒':(s/60)+'分';
  function drawKuraberu(){ const b=S.B, V0=vN(S.n), TR={bulb:disc('bulb',V0),led:disc('led',V0)}, run=b.st!=='idle';
    head('③ くらべる','同じ回数（'+S.n+'回）だけためたコンデンサーに、豆電球と発光ダイオードをつなぎます');
    ['bulb','led'].forEach((k,j)=>{ const x0=12+j*312, tr=TR[k], t=Math.min(b.t,tr.tOff), V=run?vAt(tr,b.t):V0, on=run&&tr.tOff>0&&b.t<tr.tOff, never=tr.tOff<=0;
      box(x0,56,304,278,12,j?'#fff5f5':'#fffbeb',j?'#fecaca':'#fde68a',1.4); tx(DEV[k].nm,x0+14,80,15,'#0f172a','left',true);
      const cx=x0+78, cy=206, dx=x0+216, R=[[cx+6,cy+42],[cx+6,292],[x0+170,292],[x0+170,252],[k==='bulb'?dx-19:dx-5.4,252]], Kk=[[cx-6,cy+38],[cx-6,308],[x0+264,308],[x0+264,252],[k==='bulb'?dx+19:dx+5.4,252]];
      if(run){ wire(R,'#dc2626'); wire(Kk,'#334155'); if(on) flow(R.concat(Kk.slice().reverse()),1,S.ph*(k==='bulb'?1:0.35)); }
      else { wire(R.slice(0,2),'#dc2626'); wire(Kk.slice(0,2),'#334155'); }
      dCap(cx,cy,1,V/VMAX); tx('コンデンサー',cx+6,cy-36,11.5,'#334155','center',true); tx(V.toFixed(2)+' V',cx+6,cy-52,13,'#0f172a','center',true);
      if(k==='bulb'){ dBulb(dx,198,1.35,run?bulbL(V):0); box(dx-24,249,48,7,3,'#94a3b8',null); } else { dLed(dx,203,1.35,run?ledI(V,L_R)/L_I:0); box(dx-14,249,28,7,3,'#94a3b8',null); }
      tx('ついていた時間',x0+290,78,11.5,'#64748b','right',true); tx(run?(never?'0秒':fS(t)):'—',x0+290,110,24,run?'#0f172a':'#94a3b8','right',true);
      pill(!run?'まだ つないでいない':never?'つかない（電気が足りない）':on?'ついている':'消えた',x0+150,136,12.5,'#fff',!run?'#94a3b8':on?(j?'#dc2626':'#ca8a04'):'#475569','center');
      tx('はじめの電流 '+fA(tr.I0),x0+290,326,11.5,'#334155','right',true); });
    // グラフ
    const x0=12, y0=342, w=616, h=228, gx0=x0+46, gx1=x0+w-150, gy0=y0+40, gy1=y0+h-36, end=Math.max(TR.bulb.tOff,TR.led.tOff,0.5);
    const tm=b.st==='idle'?20:b.st==='done'?Math.max(20,end*1.08):Math.max(20,Math.min(end*1.08,b.t*1.35)), X=t=>gx0+(gx1-gx0)*t/tm, Y=v=>gy1-(gy1-gy0)*v/5;
    box(x0,y0,w,h,12,'#fff','#cbd5e1',1.2); tx('コンデンサーにのこっている電気（電圧）の変わり方',x0+12,y0+20,12.5,'#0f172a','left',true); tx('電圧（V）',x0+10,y0+34,10.5,'#64748b','left',false); tx('つないでからの時間',(gx0+gx1)/2,y0+h-8,11,'#64748b','center',false);
    ctx.lineWidth=1; for(let v=0;v<=5;v++){ ctx.strokeStyle='#e2e8f0'; ln(gx0,Y(v),gx1,Y(v)); tx(String(v),gx0-6,Y(v)+4,10.5,'#475569','right',false); }
    const ts=tick(tm); for(let q=0;q<=tm+1e-9;q+=ts){ ctx.strokeStyle='#e2e8f0'; ln(X(q),gy0,X(q),gy1); tx(tl(q),X(q),gy1+15,10.5,'#475569','center',false); }
    ctx.strokeStyle='#475569'; ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(gx0,gy0-4); ctx.lineTo(gx0,gy1); ctx.lineTo(gx1,gy1); ctx.stroke();
    if(run){ [['bulb','#ca8a04'],['led','#dc2626']].forEach(c=>{ const tr=TR[c[0]], te=Math.min(b.t,tr.tEnd,tm); ctx.strokeStyle=c[1]; ctx.lineWidth=2.8; ctx.lineJoin='round'; ctx.beginPath(); for(let i=0;i<=120;i++){ const q=te*i/120; ctx.lineTo(X(q),Y(vAt(tr,q))); } ctx.stroke();
        if(tr.tOff>0&&b.t>=tr.tOff&&tr.tOff<=tm){ dot(X(tr.tOff),Y(vAt(tr,tr.tOff)),5.5,c[1]); tx('消えた',X(tr.tOff)+(c[0]==='bulb'?8:-8),Y(vAt(tr,tr.tOff))-9,11,c[1],c[0]==='bulb'?'left':'right',true); } }); }
    else tx('▶「同時につなぐ」をおすと、線が出ます',(gx0+gx1)/2,(gy0+gy1)/2,13,'#0e7490','center',true);
    const lx=gx1+14; ctx.strokeStyle='#ca8a04'; ctx.lineWidth=3; ln(lx,y0+48,lx+22,y0+48); tx('豆電球',lx+28,y0+52,12,'#0f172a','left',true); ctx.strokeStyle='#dc2626'; ln(lx,y0+70,lx+22,y0+70); tx('発光ダイオード',lx+28,y0+74,12,'#0f172a','left',true);
    const dn=b.st==='done'; tx('結果',lx,y0+104,11.5,'#64748b','left',true);
    tx('豆電球 '+(dn||b.t>=TR.bulb.tOff&&run?fS(TR.bulb.tOff):'…'),lx,y0+124,12.5,'#0f172a','left',true); tx('LED '+(dn?(TR.led.tOff>0?fS(TR.led.tOff):'つかない'):'…'),lx,y0+144,12.5,'#0f172a','left',true);
    if(dn&&TR.led.tOff>0&&TR.bulb.tOff>0){ tx('発光ダイオードは',lx,y0+170,11.5,'#b91c1c','left',true); tx('約'+Math.round(TR.led.tOff/TR.bulb.tOff)+'倍',lx,y0+194,20,'#b91c1c','left',true); tx('長くついた',lx+tw('約'+Math.round(TR.led.tOff/TR.bulb.tOff)+'倍',20,true)+4,y0+194,11.5,'#b91c1c','left',true); }
    else if(b.ff) tx('早送り中（30倍）',lx,y0+176,12,'#0e7490','left',true);
    capText=MN.kuraberu+'：'+(dn?(TR.led.tOff>0?S.n+'回ためた電気で、豆電球は'+fS(TR.bulb.tOff)+'、発光ダイオードは'+fS(TR.led.tOff)+'ついた。発光ダイオードは、少ない電気で長く光る。':'たまった電気が少ないと（電圧が低いと）、発光ダイオードはつきません。回数をふやしてみよう。'):'同じ回数だけためた電気で、豆電球と発光ダイオードのどちらが長くつくかをくらべます。予想してから「同時につなぐ」をおそう。'); }

  // ===== ④ 変える
  function cardAt(x,y){ if(y<54||y>134) return null; const i=Math.floor((x-12)/124); return i>=0&&i<5&&x-12-i*124<=120?DKEYS[i]:null; }
  function drawKaeru(){ const c=S.C, d=S.dev, V0=vN(S.n), tr=disc(d,V0), run=c.st!=='idle', V=run?vAt(tr,c.t):V0, on=run&&tr.tOff>0&&c.t<tr.tOff, never=tr.tOff<=0, lv=on?lvl(d,V,V0):0, D=DEV[d];
    head('④ 電気を変える','電気は、光・音・熱・運動に変えて使われます（器具をタップしてえらぶ）');
    DKEYS.forEach((k,i)=>{ const x=12+i*124, sel=k===d; box(x,56,120,76,10,sel?'#ecfeff':'#fff',sel?'#0e7490':'#cbd5e1',sel?2.5:1.2); dDev(k,x+(k==='motor'?26:30),k==='heat'?108:k==='mbox'?106:112,0.6,0,0); tx(DEV[k].nm,x+114,80,k==='mbox'||k==='led'?10.5:12,'#0f172a','right',true); tx('→ '+DEV[k].to,x+114,112,15,DEV[k].col,'right',true); });
    box(12,140,616,238,12,'#f8fafc','#cbd5e1',1.2);
    const cx=110, cy=262, R=[[cx+9,cy+60],[cx+9,352],[380,352],[380,330]], Kk=[[cx-9,cy+54],[cx-9,366],[520,366],[520,330]];
    if(run){ wire(R,'#dc2626'); wire(Kk,'#334155'); if(on) flow(R.concat([[520,330]],Kk.slice().reverse()),1,S.ph*clamp(0.3+tr.I0*4,0.3,1.4)); } else { wire(R.slice(0,2),'#dc2626'); wire(Kk.slice(0,2),'#334155'); }
    dCap(cx,cy,1.5,V/VMAX); tx('コンデンサー',cx+8,cy-62,12.5,'#334155','center',true); tx(S.n+'回ためた電気  '+V.toFixed(2)+' V',cx+8,cy-44,12,'#0f172a','center',true);
    box(372,322,156,10,4,'#94a3b8',null); dDev(d,450,322,1.9,lv,lv);
    // 矢印「電気 → ○○」
    const ax=206, ay=232; tx('電気',ax,ay+6,18,'#ca8a04','left',true); ctx.strokeStyle=on?D.col:'#cbd5e1'; ctx.lineWidth=5; ln(ax+46,ay,ax+92,ay); ctx.fillStyle=on?D.col:'#cbd5e1'; ctx.beginPath(); ctx.moveTo(ax+106,ay); ctx.lineTo(ax+90,ay-10); ctx.lineTo(ax+90,ay+10); ctx.closePath(); ctx.fill(); tx(D.to,ax+114,ay+7,22,on?D.col:'#94a3b8','left',true);
    tx(D.nm+'：電気を'+D.to2+'に変える',206,172,13.5,'#0f172a','left',true);
    tx('動いていた時間',612,166,11.5,'#64748b','right',true); tx(run?(never?'0秒':fS(Math.min(c.t,tr.tOff))):'—',612,196,24,run?'#0f172a':'#94a3b8','right',true);
    pill(!run?'▶「コンデンサーにつなぐ」をおそう':never?D.w[2]+'（電気が足りない）':on?D.w[0]:D.w[1],612,226,12.5,'#fff',!run?'#0e7490':on?D.col:'#475569','right');
    if(c.ff) tx('早送り中（30倍）',612,250,11.5,'#0e7490','right',true);
    // 表
    const y0=386; box(12,y0,616,184,12,'#fff','#cbd5e1',1.2); tx('器具',26,y0+20,11.5,'#64748b','left',true); tx('電気を何に変える',170,y0+20,11.5,'#64748b','left',true); tx('はじめの電流',420,y0+20,11.5,'#64748b','right',true); tx(S.n+'回ためた電気で動く時間',614,y0+20,11.5,'#64748b','right',true);
    DKEYS.forEach((k,i)=>{ const yy=y0+28+i*30, q=disc(k,V0), sel=k===d; box(18,yy,604,26,6,sel?'#ecfeff':i%2?'#f8fafc':'#fff',sel?'#0e7490':null,1.8); tx(DEV[k].nm,26,yy+18,13,'#0f172a','left',true); tx(DEV[k].to2,170,yy+18,13,DEV[k].col,'left',true); tx(fA(q.I0),420,yy+18,13,'#0f172a','right',true); tx(q.tOff>0?fS(q.tOff):DEV[k].w[2],614,yy+18,13,'#0f172a','right',true); });
    capText=MN.kaeru+'：'+D.nm+'は、電気を'+D.to2+'に変える器具です。'+S.n+'回ためた電気で'+(tr.tOff>0?fS(tr.tOff)+'動きます（はじめの電流 '+fA(tr.I0)+'）。':'は動きません（電気が足りない）。')+'器具によって、使う電気の量がちがいます。'; }

  // ===== ⑤ プログラム
  const SX=12, SY=56, SW=392, SH=244, GY5=268;
  function person(x,y,col){ ctx.strokeStyle=col; ctx.lineWidth=5; ctx.lineCap='round'; ln(x,y-34,x,y-14); ln(x,y-14,x-7,y); ln(x,y-14,x+7,y); ln(x-9,y-26,x+9,y-26); ctx.lineCap='butt'; dot(x,y-43,8.5,col); }
  function block(x,y,w,h,col,s,act){ box(x,y,w,h,7,col,act?'#facc15':null,3); if(s) tx(s,x+10,y+h/2+4.5,12.5,'#fff','left',true); }
  function chip(x,y,s,ok){ const w=tw(s,12,true)+16; box(x,y,w,22,11,ok?'#16a34a':'#64748b','#fff',1.5); tx(s,x+8,y+15.5,12,'#fff','left',true); return w; }
  function drawProgram(){ const q=SEAS[P_.ss], h=P_.hr, dk=isDark(h), nr=isNear(), on=lampOn(P_.pg,dk,nr);
    head('⑤ センサーとプログラム','げんかんの明かりを、センサーを使って自動でつけたり消したりします');
    const L=Math.min(sstep(q.r-0.45,q.r+0.45,h),1-sstep(q.s-0.45,q.s+0.45,h)), mixc=(a,b,t)=>'rgb('+a.map((v,i)=>Math.round(lerp(v,b[i],t))).join(',')+')';
    ctx.save(); rr(SX,SY,SW,SH,12); ctx.clip(); ctx.fillStyle=mixc([15,23,42],[186,230,253],L); ctx.fillRect(SX,SY,SW,SH);
    if(L<0.5){ for(let i=0;i<26;i++){ const hx=Math.sin(i*91.7)*43758.5, hy=Math.sin(i*37.3)*24634.6; dot(SX+(hx-Math.floor(hx))*SW,SY+6+(hy-Math.floor(hy))*130,1.3,'rgba(255,255,255,'+(0.9*(1-2*L)).toFixed(2)+')'); } dot(SX+70,SY+52,15,'rgba(254,249,195,'+(1-2*L).toFixed(2)+')'); dot(SX+77,SY+47,13,mixc([15,23,42],[186,230,253],L)); }
    if(h>q.r-0.3&&h<q.s+0.3){ const u=(h-q.r)/(q.s-q.r), sx=SX+24+u*250, sy=GY5-6-Math.sin(Math.PI*clamp(u,0,1))*186; glow(sx,sy,44,'253,224,71',0.5); dot(sx,sy,16,'#fde047'); }
    ctx.fillStyle=mixc([20,83,45],[134,239,172],L); ctx.fillRect(SX,GY5,SW,SY+SH-GY5);
    // センサーのとどくはんい
    const zx=SX+(DOOR-RANGE)*SW; ctx.fillStyle=nr?'rgba(250,204,21,.45)':'rgba(255,255,255,.25)'; ctx.fillRect(zx,GY5+4,SX+SW-zx,10); tx('人感センサーのとどくはんい',zx+4,GY5+27,10.5,L>0.5?'#14532d':'#d1fae5','left',true);
    // 家
    const wx=SX+292; ctx.fillStyle=mixc([71,85,105],[254,243,199],L); ctx.fillRect(wx,150,100,GY5-150); ctx.fillStyle=mixc([127,29,29],[220,38,38],L); ctx.beginPath(); ctx.moveTo(wx-14,152); ctx.lineTo(wx+50,104); ctx.lineTo(wx+114,152); ctx.closePath(); ctx.fill();
    ctx.fillStyle=mixc([69,26,3],[146,64,14],L); ctx.fillRect(wx+34,204,36,GY5-204); dot(wx+63,238,2.5,'#fde68a');
    if(on){ glow(wx+52,184,70,'253,224,71',0.75); ctx.fillStyle='rgba(253,224,71,.28)'; ctx.beginPath(); ctx.moveTo(wx+52,186); ctx.lineTo(wx-24,GY5+2); ctx.lineTo(wx+100,GY5+2); ctx.closePath(); ctx.fill(); }
    box(wx+40,172,24,9,3,'#475569',null); ctx.fillStyle=on?'#fde047':'#e2e8f0'; ctx.strokeStyle='#64748b'; ctx.lineWidth=1.2; ctx.beginPath(); ctx.arc(wx+52,186,8,0,TAU); ctx.fill(); ctx.stroke();
    box(wx+8,176,14,14,3,'#0f172a',null); dot(wx+15,183,3.5,nr?'#facc15':'#64748b');
    person(SX+P_.px*SW,GY5+2,L>0.5?'#1e3a8a':'#bfdbfe');
    ctx.restore(); ctx.strokeStyle='#cbd5e1'; ctx.lineWidth=1.2; rr(SX,SY,SW,SH,12); ctx.stroke();
    pill(hm(h)+(dk?'（夜）':'（昼）'),SX+10,SY+24,13,'#fff','rgba(15,23,42,.72)','left'); pill(on?'明かり：ついている':'明かり：消えている',SX+SW-10,SY+24,12.5,on?'#422006':'#fff',on?'#fde047':'rgba(15,23,42,.72)','right');
    if(!P_.play) tx('人は、指で左右に動かせます',SX+P_.px*SW>SX+150?SX+12:SX+110,GY5-62,11.5,L>0.5?'#1e3a8a':'#e0f2fe','left',true);
    // プログラム
    const bx=412; box(bx,SY,216,SH,12,'#f1f5f9','#cbd5e1',1.2); tx('プログラム',bx+10,SY+20,12.5,'#0f172a','left',true);
    let y=SY+29; block(bx+8,y,200,24,'#d97706','ずっと くり返す'); y+=27;
    if(P_.pg==='A'){ block(bx+22,y,186,26,'#7c3aed','明かりを つける',true); y+=32; }
    else { const two=P_.pg==='D'; box(bx+22,y,186,two?52:28,7,'#ea580c',null); tx('もし',bx+30,y+19,12.5,'#fff','left',true);
      if(two){ const w1=chip(bx+62,y+3,'暗い',dk); tx('かつ',bx+68+w1,y+19,12.5,'#fff','left',true); const w2=chip(bx+30,y+27,'人が近くにいる',nr); tx('なら',bx+36+w2,y+43,12.5,'#fff','left',true); y+=55; }
      else { const w1=chip(bx+62,y+3,P_.pg==='B'?'暗い':'人が近くにいる',P_.pg==='B'?dk:nr); tx('なら',bx+68+w1,y+19,12.5,'#fff','left',true); y+=31; }
      block(bx+36,y,172,24,'#7c3aed','明かりを つける',on); y+=27; block(bx+22,y,186,22,'#ea580c','でなければ'); y+=25; block(bx+36,y,172,24,'#475569','明かりを 消す',!on); y+=30; }
    dot(bx+18,SY+SH-40,5,dk?'#16a34a':'#94a3b8'); tx('明るさセンサー：'+(dk?'暗い':'明るい'),bx+28,SY+SH-36,12,'#0f172a','left',true);
    dot(bx+18,SY+SH-18,5,nr?'#16a34a':'#94a3b8'); tx('人感センサー：'+(nr?'人が近くにいる':'だれもいない'),bx+28,SY+SH-14,12,'#0f172a','left',true);
    // 1日の流れ
    const ty=308, t0=44, t1=612, TX=hh=>t0+(t1-t0)*hh/24; box(12,ty,616,70,12,'#fff','#cbd5e1',1.2); tx('1日の流れ（'+q.nm+'の東京：日の出 '+hm(q.r)+'・日の入り '+hm(q.s)+'）',22,ty+18,11.5,'#0f172a','left',true);
    ctx.fillStyle='#1e293b'; ctx.fillRect(t0,ty+26,t1-t0,14); ctx.fillStyle='#bae6fd'; ctx.fillRect(TX(q.r),ty+26,TX(q.s)-TX(q.r),14);
    ctx.fillStyle='#facc15'; if(P_.pg==='A') ctx.fillRect(t0,ty+29,t1-t0,8); else if(P_.pg==='B'){ ctx.fillRect(t0,ty+29,TX(q.r)-t0,8); ctx.fillRect(TX(q.s),ty+29,t1-TX(q.s),8); } else VIS.forEach(v=>{ if(P_.pg==='C'||isDark(v)) ctx.fillRect(TX(v)-1.5,ty+27,4,12); });
    VIS.forEach(v=>{ ctx.fillStyle='#0e7490'; ctx.beginPath(); ctx.moveTo(TX(v),ty+42); ctx.lineTo(TX(v)-4.5,ty+50); ctx.lineTo(TX(v)+4.5,ty+50); ctx.closePath(); ctx.fill(); });
    for(let hh=0;hh<=24;hh+=6) tx(hh+'時',TX(hh),ty+64,10.5,'#475569','center',false); tx('▲＝人が通る',616,ty+18,10.5,'#0e7490','right',true);
    ctx.strokeStyle='#dc2626'; ctx.lineWidth=2.5; ln(TX(h),ty+22,TX(h),ty+52);
    // 1日でついている時間
    const by=386; box(12,by,616,184,12,'#fff','#cbd5e1',1.2); tx('1日（24時間）で、明かりがついている時間',22,by+20,12.5,'#0f172a','left',true); tx('黄色＝明かりがつく時間　人が8回通る場合',614,by+20,10.5,'#64748b','right',false);
    ['A','B','C','D'].forEach((k,i)=>{ const yy=by+30+i*37, m=onUntil(k,24), sel=k===P_.pg; box(18,yy,604,32,7,sel?'#ecfeff':'#f8fafc',sel?'#0e7490':'#e2e8f0',sel?2:1); tx(PGN[k],28,yy+21,12.5,'#0f172a','left',true);
      box(262,yy+10,200,12,5,'#e2e8f0',null); box(262,yy+10,Math.max(3,200*m/1440),12,5,'#facc15',null); tx(dur(m),556,yy+21,13,'#0f172a','right',true); tx((m/1440*100<10?(m/1440*100).toFixed(1):Math.round(m/1440*100))+'%',614,yy+21,12,'#64748b','right',true); });
    capText=MN.program+'：'+hm(h)+'。明るさセンサーは「'+(dk?'暗い':'明るい')+'」、人感センサーは「'+(nr?'人が近くにいる':'だれもいない')+'」。プログラム「'+PGN[P_.pg]+'」では、明かりは'+(on?'つきます':'消えます')+'。1日でついている時間は '+dur(onUntil(P_.pg,24))+'。'; }

  function draw(){ ctx.clearRect(0,0,W,H); ctx.fillStyle='#f8fafc'; ctx.fillRect(0,0,W,H); const m=S.mode; if(m==='tsukuru') drawTsukuru(); else if(m==='tameru') drawTameru(); else if(m==='kuraberu') drawKuraberu(); else if(m==='kaeru') drawKaeru(); else drawProgram(); }

  // ===== 操作部
  const showF=(id,on)=>{ const e=$(id), f=e&&e.closest('.field'); if(f) f.style.display=on?'':'none'; }, showB=(id,on)=>{ $(id).style.display=on?'':'none'; };
  const setK=(id,s)=>{ const e=$(id); if(e&&e.previousElementSibling&&e.previousElementSibling.textContent!==s) e.previousElementSibling.textContent=s; };
  function syncHr(){ $('hr').value=String(Math.round(P_.hr*4)/4); $('hrL').textContent=hm(P_.hr); }
  function syncCtl(){ const m=S.mode, gen=S.src==='gen';
    showF('src',m==='tsukuru'); showF('dev',(m==='tsukuru'&&gen)||m==='kaeru'); showF('sp',m==='tsukuru'&&gen); showF('li',m==='tsukuru'&&!gen); showF('an',m==='tsukuru'&&!gen);
    showF('n',m==='tameru'||m==='kuraberu'||m==='kaeru'); showF('pg',m==='program'); showF('ss',m==='program'); showF('hr',m==='program');
    $('src').value=S.src; $('dev').value=S.dev; $('sp').value=String(S.f); $('spL').textContent='1秒に '+(+S.f).toFixed(1)+' 回'; $('n').value=String(S.n); $('nL').textContent=S.n+' 回'; $('pg').value=P_.pg; $('ss').value=P_.ss; $('li').value=String(S.li); $('liL').textContent=S.li+'%'; $('an').value=String(S.an); $('anL').textContent=S.an+'°'; syncHr(); }
  function syncBtns(){ const m=S.mode, b1=$('b1'), b2=$('b2'), b3=$('b3'); showB('b2',true); showB('b3',false);
    if(m==='tsukuru'){ b1.textContent=S.src==='gen'?'🔄 回す向きを逆にする':'🔁 つなぐ向きを逆にする'; b2.textContent=S.f>0&&!S.man?'⏸ 回すのをやめる':'▶ ハンドルを回す'; showB('b2',S.src==='gen'); }
    else if(m==='tameru'){ const st=S.A.st; b1.textContent=st==='charging'?'⏳ ためているところ':st==='idle'?'▶ ハンドルを回してためる':'⏮ ためなおす'; b2.textContent='💡 豆電球につなぐ'; b2.disabled=st!=='charged'; b2.style.opacity=st==='charged'?'1':'0.45'; b3.textContent='🗑 記録を消す'; showB('b3',true); }
    else if(m==='kuraberu'||m==='kaeru'){ const b=m==='kuraberu'?S.B:S.C; b1.textContent=b.st==='idle'?(m==='kuraberu'?'▶ 同時につなぐ':'▶ コンデンサーにつなぐ'):'⏮ もう一度'; b2.textContent=b.ff?'⏵ ふつうの速さにもどす':'⏩ 早送り（30倍）'; showB('b2',b.st==='run'); }
    else { b1.textContent=P_.play?'⏸ 止める':'▶ 1日を早送りで見る'; b2.textContent=isDark(P_.hr)?'☀️ 昼にする（12時）':'🌙 夜にする（20時）'; b3.textContent=isNear()?'🚶 人をはなす':'🚶 人を近づける'; showB('b3',true); }
    if(m!=='tameru'){ b2.disabled=false; b2.style.opacity='1'; } }
  function upd(){ const hc=$('cap'); if(hc&&hc.textContent!==capText) hc.textContent=capText; const m=S.mode; let k=['','','',''], v=['','','',''], sh='';
    if(m==='tsukuru'){ const r=live();
      if(r.sun){ k=['光の強さ','光電池のかたむき','電流（最大を100）','モーター']; v=[S.li+'%',S.an+'°',String(Math.round(r.p*100)),r.spin?(r.spin>0?'回っている':'逆回り'):'止まっている']; sh='【電気の利用】光電池は、光が強いほど、光がまっすぐ当たるほど、大きな電流が流れる（光の強さ'+S.li+'%・かたむき'+S.an+'°で、最大の'+Math.round(r.p*100)+'%）｜シミュラボ'; }
      else { k=['回す速さ','回す向き','電流の大きさ',DEV[S.dev].nm]; v=['1秒に'+S.fc.toFixed(1)+'回',S.fc<0.05?'止まっている':S.dir>0?'右回り':'左回り（逆）',fA(r.I),r.rev?DEV[S.dev].w[2]:r.ok?DEV[S.dev].w[0]:DEV[S.dev].w[2]];
        sh='【電気の利用】手回し発電機を1秒に'+S.fc.toFixed(1)+'回の速さで回すと、'+DEV[S.dev].nm+'に'+fA(r.I)+'の電流が流れる。速く回すほど電流は大きく、逆に回すと電流の向きも逆になる｜シミュラボ'; } }
    else if(m==='tameru'){ const a=S.A; k=['回した回数','たまった電気（電圧）','豆電球がついた時間','いまのようす']; v=[Math.floor(a.turns+1e-6)+'回／'+S.n+'回',a.V.toFixed(2)+' V',a.st==='using'||a.st==='done'?fS(a.t):'まだ（0秒）',{idle:'ためる前',charging:'ためている',charged:'たまった',using:'ついている',done:'消えた'}[a.st]];
      sh='【電気の利用】手回し発電機を1秒に2回の速さで'+S.n+'回まわすと、コンデンサー（1.0 F）に約'+vN(S.n).toFixed(1)+' Vの電気がたまり、豆電球が約'+fS(disc('bulb',vN(S.n)).tOff)+'つく｜シミュラボ'; }
    else if(m==='kuraberu'){ const b=S.B, V0=vN(S.n), tb=disc('bulb',V0), tl_=disc('led',V0), run=b.st!=='idle'; k=['ためた回数','豆電球がついた時間','発光ダイオードがついた時間','何倍長い？'];
      v=[S.n+'回',run?fS(Math.min(b.t,tb.tOff)):'まだ（0秒）',run?(tl_.tOff>0?fS(Math.min(b.t,tl_.tOff)):'つかない'):'まだ（0秒）',b.st==='done'&&tl_.tOff>0?'約'+Math.round(tl_.tOff/tb.tOff)+'倍':b.st==='done'?'つかない':'まだ'];
      sh='【電気の利用】同じ'+S.n+'回ためたコンデンサーで、豆電球は約'+fS(tb.tOff)+'、発光ダイオードは'+(tl_.tOff>0?'約'+fS(tl_.tOff)+'（約'+Math.round(tl_.tOff/tb.tOff)+'倍）':'つかない')+'。発光ダイオードは少ない電気で長く光る｜シミュラボ'; }
    else if(m==='kaeru'){ const tr=disc(S.dev,vN(S.n)), D=DEV[S.dev]; k=['えらんだ器具','電気を何に変える','はじめの電流','動く時間（'+S.n+'回分）']; v=[D.nm,D.to,fA(tr.I0),tr.tOff>0?fS(tr.tOff):D.w[2]];
      sh='【電気の利用】'+D.nm+'は電気を'+D.to2+'に変える。'+S.n+'回ためたコンデンサーで'+(tr.tOff>0?'約'+fS(tr.tOff)+'動く':'は動かない')+'。器具によって使う電気の量がちがう｜シミュラボ'; }
    else { const dk=isDark(P_.hr), nr=isNear(), on=lampOn(P_.pg,dk,nr); k=['明るさセンサー','人感センサー','明かり','1日でつく時間']; v=[dk?'暗い':'明るい',nr?'人がいる':'だれもいない',on?'ついている':'消えている',dur(onUntil(P_.pg,24))];
      sh='【電気の利用】げんかんの明かりを「'+PGN[P_.pg]+'」プログラムにすると、1日でついている時間は'+dur(onUntil(P_.pg,24))+'（つけたままなら24時間）。センサーとプログラムで電気をむだなく使える｜シミュラボ'; }
    for(let i=0;i<4;i++){ setK('s'+(i+1),k[i]); setStat('s'+(i+1),v[i]); } setShare(sh); }
  const ARIA={tsukuru:'手回し発電機につないだ器具の図。ハンドルを回すと電気ができます',tameru:'手回し発電機でコンデンサーに電気をためる図と、回した回数とたまった電気のグラフ',kuraberu:'同じだけ電気をためたコンデンサーに、豆電球と発光ダイオードをつないで、ついている時間をくらべる図',kaeru:'電気を光・音・熱・運動に変える器具の図と表',program:'げんかんの明かりを、明るさセンサーと人感センサーで自動でつけるプログラムの図'};
  function resetRun(){ S.A.st='idle'; S.A.turns=0; S.A.V=0; S.A.V0=0; S.A.t=0; S.B.st='idle'; S.B.t=0; S.B.ff=false; S.C.st='idle'; S.C.t=0; S.C.ff=false; }
  function setMode(m){ if(MODES.indexOf(m)<0) return; S.mode=m; resetRun(); P_.play=false; S.man=false; S.drag=false; document.querySelectorAll('.dr-tabs button').forEach(b=>b.classList.toggle('on',b.dataset.m===m)); cv.setAttribute('aria-label',ARIA[m]); syncCtl(); syncBtns(); draw(); upd(); }
  function after(){ syncCtl(); syncBtns(); draw(); upd(); }
  document.querySelectorAll('.dr-tabs button').forEach(b=>b.addEventListener('click',()=>setMode(b.dataset.m)));
  $('src').addEventListener('change',e=>{ S.src=e.target.value==='sun'?'sun':'gen'; S.man=false; S.dir=1; after(); });
  $('dev').addEventListener('change',e=>{ if(DEV[e.target.value]){ S.dev=e.target.value; resetRun(); } after(); });
  $('sp').addEventListener('input',e=>{ S.f=+e.target.value; S.man=false; after(); });
  $('li').addEventListener('input',e=>{ S.li=+e.target.value; after(); });
  $('an').addEventListener('input',e=>{ S.an=+e.target.value; after(); });
  $('n').addEventListener('input',e=>{ S.n=+e.target.value; resetRun(); after(); });
  $('pg').addEventListener('change',e=>{ P_.pg=e.target.value; after(); });
  $('ss').addEventListener('change',e=>{ P_.ss=e.target.value; after(); });
  $('hr').addEventListener('input',e=>{ P_.hr=+e.target.value; P_.play=false; after(); });
  let lastF=2;
  $('b1').addEventListener('click',()=>{ const m=S.mode;
    if(m==='tsukuru'){ S.dir=-S.dir; if(S.man){ S.man=false; } }
    else if(m==='tameru'){ const a=S.A; if(a.st!=='charging'){ const rec=a.rec; resetRun(); a.rec=rec; a.st='charging'; } }
    else if(m==='kuraberu'||m==='kaeru'){ const b=m==='kuraberu'?S.B:S.C; if(b.st==='idle'){ b.st='run'; b.t=0; } else { b.st='idle'; b.t=0; b.ff=false; } }
    else { if(P_.play) P_.play=false; else { if(P_.hr>=24-1e-6) P_.hr=0; P_.play=true; } }
    after(); });
  $('b2').addEventListener('click',()=>{ const m=S.mode;
    if(m==='tsukuru'){ if(S.f>0&&!S.man){ lastF=S.f; S.f=0; } else { S.f=lastF||2; S.man=false; } }
    else if(m==='tameru'){ const a=S.A; if(a.st==='charged'){ a.st='using'; a.t=0; } }
    else if(m==='kuraberu'||m==='kaeru'){ const b=m==='kuraberu'?S.B:S.C; b.ff=!b.ff; }
    else { P_.play=false; P_.hr=isDark(P_.hr)?12:20; }
    after(); });
  $('b3').addEventListener('click',()=>{ const m=S.mode; if(m==='tameru'){ S.A.rec={}; } else if(m==='program'){ P_.play=false; P_.px=isNear()?0.2:DOOR-0.1; } after(); });
  // 指での操作：①ハンドルを回す／④器具をえらぶ／⑤人を動かす
  let lastA=0, lastT=0;
  cv.addEventListener('pointerdown',e=>{ const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr, m=S.mode;
    if(m==='tsukuru'&&S.src==='gen'&&Math.hypot(x-GX,y-GY)<112){ S.man=true; S.drag=true; S.fm=S.dir*S.fc; lastA=Math.atan2(y-GY,x-GX); lastT=performance.now(); S.ang=lastA; try{ cv.setPointerCapture(e.pointerId); }catch(_){} syncBtns(); }
    else if(m==='kaeru'){ const k=cardAt(x,y); if(k){ S.dev=k; resetRun(); after(); } }
    else if(m==='program'&&x>=SX&&x<=SX+SW&&y>=SY&&y<=SY+SH){ P_.drag=true; P_.play=false; P_.px=clamp((x-SX)/SW,0.03,0.97); try{ cv.setPointerCapture(e.pointerId); }catch(_){} syncBtns(); } });
  cv.addEventListener('pointermove',e=>{ if(!S.drag&&!P_.drag) return; const p=cpos(cv,e), x=p[0]/dpr, y=p[1]/dpr;
    if(S.drag){ if(Math.hypot(x-GX,y-GY)<10) return; const a=Math.atan2(y-GY,x-GX), now=performance.now(); let da=a-lastA; if(da>Math.PI) da-=TAU; if(da<-Math.PI) da+=TAU; const dtE=Math.max(0.008,(now-lastT)/1000); S.fm+=(clamp(da/TAU/dtE,-4,4)-S.fm)*0.3; S.ang=a; lastA=a; lastT=now; }
    else P_.px=clamp((x-SX)/SW,0.03,0.97); });
  const pEnd=()=>{ if(S.drag){ S.drag=false; S.f=0; $('sp').value='0'; $('spL').textContent='1秒に 0.0 回'; } P_.drag=false; syncBtns(); };
  cv.addEventListener('pointerup',pEnd); cv.addEventListener('pointercancel',pEnd);
  let lastTs=0, lastUp=0;
  function loop(ts){ const dt=Math.min(0.05,(ts-(lastTs||ts))/1000); lastTs=ts; update(dt); draw(); if(ts-lastUp>200){ lastUp=ts; upd(); if(S.mode==='program') syncBtns(); } requestAnimationFrame(loop); }
  const hs={'#tameru':'tameru','#kuraberu':'kuraberu','#kaeru':'kaeru','#program':'program'}[location.hash];
  setMode(hs||'tsukuru'); requestAnimationFrame(loop);
  window.__t={ s:S, live:live, disc:function(d,v){ const q=disc(d,v); return {tOff:q.tOff,I0:q.I0,V0:q.V0}; }, vN:vN, onUntil:onUntil, consts:{K:K,TC:TC,CAP:CAP,RG:RG,H_R:H_R,O_I:O_I,L_N:L_N,M_R:M_R,M_KE:M_KE},
    step:function(sec){ const n=Math.max(1,Math.round(sec*30)); for(let i=0;i<n;i++) update(sec/n); draw(); upd(); syncBtns(); },
    set:function(o){ o=o||{}; if(o.mode) setMode(o.mode);
      if(o.src) S.src=o.src==='sun'?'sun':'gen'; if(o.dev&&DEV[o.dev]){ S.dev=o.dev; resetRun(); }
      if(o.f!=null){ S.f=clamp(+o.f,0,4); S.fc=S.f; S.man=false; } if(o.dir!=null) S.dir=+o.dir<0?-1:1; if(o.light!=null) S.li=clamp(+o.light,0,100); if(o.angle!=null) S.an=clamp(+o.angle,0,90);
      if(o.n!=null){ S.n=clamp(Math.round(+o.n/10)*10,10,50); resetRun(); }
      if(o.rec){ S.A.rec={}; (o.rec==='all'?[10,20,30,40,50]:o.rec).forEach(n=>{ S.A.rec[n]=disc('bulb',vN(n)).tOff; }); }
      if(o.turns!=null){ const a=S.A; a.turns=clamp(+o.turns,0,S.n); a.V=vN(a.turns); a.st=a.turns>=S.n?'charged':a.turns>0?'charging':'idle'; a.V0=a.st==='charged'?a.V:0; a.t=0; }
      if(o.run){ const m=S.mode; if(m==='tameru'){ const a=S.A; if(a.st==='charged'){ a.st='using'; a.t=0; } else { a.st='charging'; a.turns=0; a.V=0; } } else if(m==='kuraberu'){ S.B.st='run'; S.B.t=0; } else if(m==='kaeru'){ S.C.st='run'; S.C.t=0; } else if(m==='program'){ P_.play=true; } }
      if(o.t!=null){ const m=S.mode, t=Math.max(0,+o.t); if(m==='tameru'){ const a=S.A; if(!a.V0){ a.turns=S.n; a.V0=vN(S.n); } const tr=disc('bulb',a.V0); a.t=Math.min(t,tr.tOff); a.V=vAt(tr,a.t); a.st=t>=tr.tOff?'done':'using'; if(a.st==='done') a.rec[S.n]=tr.tOff; }
        else if(m==='kuraberu'||m==='kaeru'){ const b=m==='kuraberu'?S.B:S.C, e=endT(); b.t=Math.min(t,e); b.st=t>=e?'done':'run'; } }
      if(o.ff!=null){ S.B.ff=!!o.ff; S.C.ff=!!o.ff; }
      if(o.pg&&PGN[o.pg]) P_.pg=o.pg; if(o.season&&SEAS[o.season]) P_.ss=o.season; if(o.hour!=null) P_.hr=clamp(+o.hour,0,24); if(o.person!=null) P_.px=o.person===true?DOOR-0.1:o.person===false?0.2:clamp(+o.person,0.03,0.97); if(o.play!=null) P_.play=!!o.play;
      if(o.clock!=null) S.clock=+o.clock; if(o.ang!=null) S.ang=+o.ang;
      after(); } };
'''
for _k, _v in [("__K__", K), ("__TC__", TC), ("__CAP__", CAP), ("__F0__", F0), ("__VMAX__", VMAX), ("__BV__", B_V), ("__BI__", B_I), ("__BP__", B_P), ("__BL__", B_L),
               ("__LV__", L_V), ("__LI__", L_I), ("__LN__", L_N), ("__LR__", L_R), ("__MI__", M_I), ("__MR__", M_R), ("__MKE__", M_KE), ("__MRPM__", M_RPM),
               ("__HR__", H_R), ("__OI__", O_I), ("__OV__", O_V), ("__OFF__", OFF)]:
    JS = JS.replace(_k, repr(float(_v)))
assert "__" not in JS.replace("window.__t", ""), "置きかえ忘れ"

# ---------- 記事 ----------
TBL_N = T([[F("%d回" % n), F("%.2f V" % RES[n]["v"]), F(f_s(RES[n]["b"])), F(f_s(RES[n]["l"]) if RES[n]["l"] > 0 else "つかない"),
            F("約%d倍" % round(RES[n]["l"] / RES[n]["b"]) if RES[n]["l"] > 0 else "—")] for n in NS],
          [F("ハンドルを回した回数"), F("たまった電気（電圧）"), F("豆電球がついた時間"), F("発光ダイオードがついた時間"), F("何倍長い？")])
TBL_D = T([[F(nm), F(to), F(f_a(RES30[k][1])), F(f_s(RES30[k][0]))] for k, nm, to in DN],
          [F("器具"), F("電気を何に変える"), F("はじめの電流"), F("30回ためた電気で動く時間")])
TBL_P = T([[F(nm), F(f_hm(r)), F(f_hm(s))] + [F(f_d(on_min(pg, r, s))) for pg in "ABCD"] for _, nm, r, s in SEAS],
          [F("日"), F("日の出"), F("日の入り"), F("つけたまま"), F("暗くなったら"), F("人が近づいたら"), F("暗くて人が近づいたら")])
_E3 = K * 3
_gb2 = gen_bulb(K * 2); _gb3 = gen_bulb(K * 3)

ARTICLE = '''
<h2>このシミュレーションでわかること</h2>
''' + P("電気は、<b>つくる</b>こと（発電）も、<b>ためる</b>こと（蓄電）もできます。つくった電気やためた電気は、<b>光・音・熱・運動</b>などに変えて使われます。同じ量の電気でも、発光ダイオードは豆電球よりずっと長く光ります。") + '''
<p>小学校6年の理科「<b>電気の利用</b>」（学習指導要領 第6学年 A（4）「発電や蓄電，電気の変換」）で学ぶ内容です。教科書では「電気の利用」「電気とわたしたちのくらし」「発電と電気の利用」などの単元名になっています。</p>
<p>画面は5つです。<b>①つくる</b>では、手回し発電機のハンドルを回す速さや向きを変えて、電流の大きさと向きがどう変わるかを見ます。光電池に切りかえることもできます。<b>②ためる</b>では、手回し発電機をコンデンサーにつないで、ハンドルを回した回数と、たまった電気の量の関係を調べます。<b>③くらべる</b>では、同じ回数だけためた電気で、豆電球と発光ダイオードがついている時間をくらべます。<b>④変える</b>では、豆電球・発光ダイオード・電子オルゴール・モーター・電熱線が、電気を何に変えているかを見ます。<b>⑤プログラム</b>では、明るさセンサーと人感センサーを使って、げんかんの明かりを自動でつけたり消したりするプログラムをためします。</p>

<h2>授業での使い方</h2>
<ul>
<li><b>導入</b>：①で、ハンドルを回す速さを変えたり、逆に回したりして、豆電球・発光ダイオード・モーターのようすを予想させます。「逆に回しても豆電球はつくか」「発光ダイオードはどうか」を先に予想してから動かすと、実物の手回し発電機で確かめる活動につながります。赤いハンドルは、指でなぞって回すこともできます。</li>
<li><b>展開</b>：②で、回す回数を10回・20回…と変えて記録をとります。実験の前の見通しづくりや、班の結果がばらついたときの確かめに使えます。③では、同じ回数だけためた電気で豆電球と発光ダイオードをくらべます。発光ダイオードは長くつくので、豆電球が消えたあとは「早送り」を使います。</li>
<li><b>まとめ・発展</b>：④で、身の回りの電気製品が電気を何に変えているかを話し合います。⑤では、4つのプログラムで「1日のうち明かりがついている時間」をくらべ、センサーを使うと電気をむだなく使えることを確かめます。画面のアドレスの最後に <code>#tameru</code>・<code>#kuraberu</code>・<code>#kaeru</code>・<code>#program</code> を付けると、その画面から始まります。</li>
</ul>
<p>児童への問いの例：</p>
<ol>
<li>手回し発電機のハンドルを逆に回すと、豆電球・発光ダイオード・モーターは、それぞれどうなるでしょう。</li>
<li>同じ回数だけ電気をためたのに、発光ダイオードの方が豆電球より長くついているのは、なぜでしょう。</li>
<li>げんかんの明かりを「暗くて、人が近づいたときだけつける」ようにすると、どんなよいことがあるでしょう。こまることはないでしょうか。</li>
</ol>

<h2>しくみ・解説</h2>
<h3>電気をつくる（発電）</h3>
<p>手回し発電機の中には、モーターが入っています。モーターは電流を流すと回りますが、反対に、モーターのじくを回すと電気ができます。ハンドルを<b>速く回すほど、電流は大きく</b>なり、豆電球は明るく、モーターは速く回ります。ハンドルを<b>逆に回すと、電流の向きが逆</b>になります。豆電球は電流の向きが逆でもつきますが、発光ダイオードと電子オルゴールは、＋と−の向きが決まっているので、逆に回すとつきません（鳴りません）。モーターは逆に回ります。</p>
<p>つなぐ器具によって、ハンドルの手ごたえも変わります。大きな電流が流れる器具（電熱線や豆電球）ほど手ごたえは重く、電流の小さい器具（発光ダイオードや電子オルゴール）ほど軽くなります。大きな電流をつくるには、それだけ大きな力で回さなければならないからです。</p>
<p><b>光電池</b>（太陽電池）は、光が当たると電気ができます。光が強いほど、また、光がまっすぐ当たるほど、電流は大きくなります。</p>
<h3>電気をためる（蓄電）</h3>
<p><b>コンデンサー</b>は、電気をためることができる器具です。手回し発電機をつないでハンドルを回すと、回した回数が多いほど、たくさんの電気がたまります。このシミュレーターで計算した結果は、次のとおりです（1秒に2回の速さで回した場合）。</p>
''' + TBL_N + '''
<p>回数を2倍にしても、たまる電気は2倍にはなりません。電気がたまってくると、コンデンサーに電気をおしこみにくくなるからです。また、10回ではたまった電気が少なく、発光ダイオードはつきません（発光ダイオードは、約1.8 Vより低い電圧では光りません）。</p>
<p>じっさいの実験では、ためたあとに手回し発電機をつないだままにすると、ためた電気が発電機に流れてハンドルがひとりでに回り、電気がへってしまいます。ためおわったら、すぐに発電機をはずします。また、回しすぎるとコンデンサーや豆電球をこわすことがあります。</p>
<h3>豆電球と発光ダイオード</h3>
<p>豆電球は、フィラメントに電流を流して高い温度にし、光を出します。このとき、電気の多くは熱に変わります。発光ダイオード（LED）は、電気を直接光に変えるので、熱があまり出ず、小さな電流で光ります。豆電球の電流は約0.3 A、明るい発光ダイオードでも電流は0.01〜0.03 Aで、豆電球の10分の1以下です。そのため、同じ量の電気をためたコンデンサーにつなぐと、発光ダイオードの方がずっと長くつきます。信号機や家の照明が電球から発光ダイオードに変わってきたのは、電気をむだなく使えるからです。</p>
<h3>電気を変える（変換）</h3>
<p>30回ためた電気（''' + "%.2f" % v_n(30) + ''' V）で、それぞれの器具が動く時間を計算すると、次のようになります。</p>
''' + TBL_D + '''
<p>電熱線や豆電球、モーターは大きな電流が流れるので、ためた電気をすぐに使い切ります。発光ダイオードや電子オルゴールは電流が小さいので、長く動きます。身の回りの電気製品も、電気を光（照明）、音（スピーカー）、熱（ドライヤー、トースター）、運動（せん風機、せんたく機）などに変えて使っています。</p>
<h3>センサーとプログラム</h3>
<p>身の回りには、センサーとコンピューターを使って、電気をむだなく使う工夫をしている物があります。人が近づいたときだけつく明かりや、暗くなると自動でつく街灯などです。コンピューターは、「もし〜なら…する、でなければ…する」という<b>プログラム</b>（命令の集まり）にしたがって、明かりをつけたり消したりします。</p>
<p>⑤の画面で、4つのプログラムの「1日で明かりがついている時間」をくらべると、次のようになります（人が1日に8回、げんかんを通り、1回に2分間センサーの前にいる場合）。</p>
''' + TBL_P + '''
<p>「暗くて、人が近づいたときだけつける」プログラムでは、明かりがついている時間は1日に数分だけです。つけたままのときとくらべて、使う電気はごくわずかですみます。</p>
''' + N(
    "<b>このシミュレーターの計算と、単純化していること</b>：<br>"
    "① <b>手回し発電機とコンデンサー</b>は、小学校の先生による測定（1秒に2回の速さで30回まわすと約3.0 V、60回で約4.7 V、充電の電流220〜280 mA。参考を参照）に合うように決めています。発電機の電圧は回す速さに比例する（1秒に1回あたり%.2f V）とし、コンデンサーは1.0 F（5.5 Vまで使える物）としました。測定の電流から逆算した容量は%.2f Fで、1.0 Fと大きくはちがいません。同じ測定の「1秒に1回で60回」は3.6 V（計算は3.1 V）、「1秒に3回で60回」は4.8 V（計算は5.6 V）で、速さを変えたときは合わない部分があります。そのため②の画面は、1秒に2回の速さだけにしています。<br>"
    "② <b>手回し発電機やコンデンサーは、学校によって種類がちがいます</b>。出力が3 Vまでの発電機や、2.3〜2.5 V用で容量の大きいコンデンサーを使う学校では、たまる電気やついている時間の数字は変わります。「回数が多いほど長くつく」「発光ダイオードの方が長くつく」という関係は同じです。<br>"
    "③ <b>豆電球</b>は2.5 V・0.3 Aの物とし、電流は電圧の0.6乗に、明るさは電圧の3.4乗に比例するという、電球でよく使われる近似式を使っています。この式は、もともと決められた電圧の近くで使うもので、低い電圧では目安です。<b>発光ダイオード</b>は赤色（2.0 Vで0.02 A）に200 Ωの抵抗をつないだ物とし、電圧と電流の関係はダイオードの式（理想係数2と仮定）で計算しています。<br>"
    "④ 「消えた」の決め方：豆電球は明るさが、発光ダイオードは電流が、決められた値の1%%より小さくなったときとしています。じっさいには、部屋の明るさや見る人によって変わります。発光ダイオードは、うす暗くなってからも長い時間光りつづけます。<br>"
    "⑤ <b>モーター</b>は、マブチモーター FA-130RA（1.5 V用）のカタログの値（何もつけないで回したとき0.20 A）を使い、電流は一定としています。<b>電熱線</b>は太さ0.23 mm・長さ10 cmのニクロム線（%.2f Ω）で、熱くなっても抵抗は変わらないとしています。<b>電子オルゴール</b>の電流（約%.4f A）は、大学の実験の記録（約2 Fのコンデンサーに約2.0 Vためると約15分鳴る）から逆算した目安で、1.0 Vより低くなると止まると仮定しています。<br>"
    "⑥ ①の画面のけん流計のはりは、小さな電流でも向きがわかるように、ふれ方を大きくしてあります。光電池の電流は、いちばん強いときを100とした割合で表しています。電子オルゴールの音は出ません。<br>"
    "⑦ ⑤の画面の「人が通る時こく（1日に8回）」と「1回に2分間」は、くらべやすくするために決めた場面の設定です。「暗い」は日の入りから日の出までとし、うす明るい時間は考えていません。日の出・日の入りの時こくは、国立天文台の2026年の東京の値です。"
    % (K, C_CHECK, H_R, O_I)) + '''

<h2>参考</h2>
<ul class="seo-refs">
<li>文部科学省「小学校学習指導要領（平成29年告示）解説 理科編」第6学年 A（4）電気の利用（''' + A(MEXT_SHO, "小学校学習指導要領解説") + '''）</li>
<li>小学校理科の教科書（第6学年「電気の利用」「電気とわたしたちのくらし」）</li>
<li>工藤周一（板橋区立中根橋小学校）「手回し発電機で効率良く蓄電！」お茶の水女子大学 サイエンス＆エデュケーションセンター（''' + A(KUDOU, "PDF") + '''）：回した回数・速さと、コンデンサーの電圧・電流の測定</li>
<li>富山県総合教育センター「豆電球と発光ダイオード」（''' + A(TOYAMA, "PDF") + '''）：豆電球の規格（2.5 V・0.3 A）、発光ダイオードの電流（0.01〜0.03 A）、電流制限抵抗（200 Ω程度）、手回し発電機の電圧</li>
<li>宮城県総合教育センター「電気とわたしたちのくらし」指導のポイント（''' + A(MIYAGI, "PDF") + '''）：回す向き・速さと器具のようす、手ごたえのちがい、電熱線の太さ</li>
<li>茨城県教育研修センター 掲載の学習指導案「電気の性質とはたらき」（''' + A(IBARAKI, "PDF") + '''）：1秒に2回の速さで50回、豆電球と発光ダイオードの点灯時間の比較</li>
<li>富山哲之・太田真奈美（2013）「炭素材を用いた電気二重層コンデンサの製作と活用」長崎大学教育学部紀要 教科教育学 53（''' + A(NAGASAKI, "PDF") + '''）：市販のコンデンサー（1.0 F・耐電圧5.5 V）、電子オルゴールなどが動く時間</li>
<li>OptoSupply 赤色LED OSDR5113A データシート（''' + A(LEDDS, "PDF") + '''）：順電圧 2.0 V（20 mA、標準）</li>
<li>マブチモーター FA-130RA-2270 の仕様（1.5 V、無負荷 9100 r/min・0.20 A、停動 2.20 A）</li>
<li>JIS C 2520「電熱用合金線及び帯」（ニクロム線1種の体積抵抗率 1.08 μΩ·m）</li>
<li>ナリカ ゼネコンV3 製品情報（''' + A(NARIKA, "製品ページ") + '''）：出力が最大3 Vの手回し発電機の例</li>
<li>国立天文台「令和8年（2026）暦要項 東京の日出入」（''' + A(NAOJ, "暦計算室") + '''）</li>
</ul>
'''

FAQS = [
    ("手回し発電機は、なぜハンドルを回すと電気ができるのですか？",
     "手回し発電機の中には、モーターが入っています。モーターは電流を流すと回りますが、反対に、じくを回すと電気ができます。ハンドルを回すと、歯車でモーターのじくが速く回り、電気ができます。発電所の発電機も、水や蒸気、風の力でじくを回して電気をつくっています。"),
    ("手回し発電機を逆に回すと、どうなりますか？",
     "電流の向きが逆になります。豆電球は、電流の向きが逆でもつきます。モーターは逆向きに回ります。発光ダイオードと電子オルゴールは、＋と−の向きが決まっているので、逆に回すとつきません（鳴りません）。"),
    ("コンデンサーとは何ですか？",
     "電気をためることができる器具です。手回し発電機や光電池でつくった電気をためておき、あとで豆電球や発光ダイオードにつないで使うことができます。ハンドルを回す回数を多くするほど、たくさんの電気がたまります。"),
    ("同じ量の電気で、発光ダイオードが豆電球より長くつくのはなぜですか？",
     "発光ダイオードは、豆電球よりずっと小さい電流で光るからです。豆電球は約0.3 Aの電流が流れ、電気の多くが熱に変わります。発光ダイオードは電気を直接光に変えるので、0.01〜0.03 Aほどの電流で光ります。このシミュレーターの計算では、30回ためた電気で豆電球は約%s、発光ダイオードは約%sつきます（目安）。" % (f_s(RES[30]["b"]), f_s(RES[30]["l"]))),
    ("電気は、どんなものに変えて使われていますか？",
     "光（照明、信号機）、音（スピーカー、電子オルゴール）、熱（ドライヤー、トースター、電気ストーブ）、運動（せん風機やせんたく機のモーター）などに変えて使われています。1つの電気製品が、いくつかのはたらきを組み合わせていることもあります。"),
    ("センサーやプログラムは、電気の利用とどんな関係がありますか？",
     "センサーで明るさや人の動きを調べ、プログラムで「暗くて、人が近づいたときだけ明かりをつける」のように決めておくと、必要なときだけ電気を使うことができます。人が近づくとつく明かりや、暗くなると自動でつく街灯、人がいないと止まるエアコンなどに使われています。")]

SIMS = [dict(
    slug="denki-riyou", cat="rika", emoji="🔋", score=80,
    title="電気の利用シミュレーター（手回し発電機・コンデンサー・豆電球と発光ダイオード・プログラミング）",
    title_tag="電気の利用のシミュレーター｜手回し発電機・コンデンサー・豆電球とLEDの点灯時間・センサーのプログラミング（小6理科）",
    meta_desc="小学校6年「電気の利用」のシミュレーター。手回し発電機を回す速さ・向きと電流、コンデンサーにためる回数と豆電球がつく時間、豆電球と発光ダイオード（LED）の点灯時間の比較、電気を光・音・熱・運動に変える器具、センサーで明かりを自動でつけるプログラミング体験まで、5つの画面で学べます。",
    og_title="電気の利用シミュレーター｜手回し発電機・コンデンサー・豆電球とLED・プログラミング",
    og_desc="手回し発電機で電気をつくり、コンデンサーにためて、豆電球と発光ダイオードの点灯時間をくらべる。電気を光・音・熱・運動に変える器具と、センサーで明かりを自動でつけるプログラムも。小6「電気の利用」。",
    card_desc="手回し発電機でつくり、コンデンサーにためて、豆電球とLEDの点灯時間をくらべる。センサーのプログラムも。小6。",
    lead="手回し発電機のハンドルを回して電気をつくり、コンデンサーにためて、豆電球や発光ダイオードを光らせます。回す速さや向き、回した回数を変えると、電流やついている時間がどう変わるかを確かめられます。電気を光・音・熱・運動に変える器具や、明るさセンサーと人感センサーで明かりを自動でつけるプログラムもためせます。",
    model="小6 電気の利用（発電・蓄電・電気の変換）",
    level="小学6年",
    unit="小学校 第6学年 A（4）電気の利用",
    canvas=STAGE,
    controls=select("src", "電気をつくる道具", [("gen", "手回し発電機"), ("sun", "光電池（モーターにつなぐ）")])
             + select("dev", "つなぐ器具", [("bulb", "豆電球"), ("led", "発光ダイオード（LED）"), ("mbox", "電子オルゴール"), ("motor", "モーター"), ("heat", "電熱線")])
             + slider("sp", "ハンドルを回す速さ", 0, 4, 2, 0.5)
             + slider("li", "光の強さ", 0, 100, 100, 10)
             + slider("an", "光電池のかたむき", 0, 90, 0, 10)
             + slider("n", "ハンドルを回す回数", 10, 50, 30, 10)
             + select("pg", "プログラム", [("D", "暗くて、人が近づいたら つける"), ("B", "暗くなったら つける"), ("C", "人が近づいたら つける"), ("A", "ずっと つけたまま")])
             + select("ss", "季節", [(k, nm) for k, nm, _, _ in SEAS])
             + slider("hr", "時こく", 0, 24, 18.5, 0.25),
    buttons=btn("b1", "🔄 回す向きを逆にする", True) + btn("b2", "⏸ 回すのをやめる") + btn("b3", "🗑 記録を消す"),
    stats=stats([("s1", "回す速さ", False), ("s2", "回す向き", False), ("s3", "電流の大きさ", True), ("s4", "豆電球", False)]),
    legend="図は、形をわかりやすくした模式図です。電流の大きさ・たまった電気・ついている時間は、学校の実験の測定や器具の規格をもとに計算した目安で、使う器具によって変わります。オレンジ色の点は、電流の向きを表しています（＋から−へ）。",
    article=ARTICLE, faqs=FAQS,
    rel=[("denki-toorimichi", "💡", "電気の通り道シミュレーター"), ("denki-kairo", "🔌", "電気回路シミュレーター"), ("denryu-jikai", "🧭", "電流と磁界シミュレーター"),
         ("led-setsuyaku", "💡", "LED電球の節約シミュ"), ("solar-hatsuden", "🔋", "今日のソーラー発電シミュ")],
    js=JS)]

if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    print("K=%.4f V/(回/秒)  TC=%.3f s  RG=%.2f Ω  容量の逆算=%.3f F  3回/秒の起電力=%.2f V" % (K, TC, RG, C_CHECK, _E3))
    print("L_N=%.5f  M_R=%.4f Ω  M_KE=%.4e  H_R=%.3f Ω  O_I=%.5f A" % (L_N, M_R, M_KE, H_R, O_I))
    print("発電機＋豆電球：2回/秒 V=%.2f I=%.3f 明るさ=%.0f%% ／ 3回/秒 V=%.2f I=%.3f" % (_gb2, bulb_i(_gb2), bulb_l(_gb2) * 100, _gb3, bulb_i(_gb3)))
    for n in NS: print("%d回 V=%.3f 豆電球=%s LED=%s" % (n, RES[n]["v"], f_s(RES[n]["b"]), f_s(RES[n]["l"])))
    for k, nm, _ in DN: print(nm, f_a(RES30[k][1]), f_s(RES30[k][0]))
    for _, nm, r, s in SEAS: print(nm, [f_d(on_min(pg, r, s)) for pg in "ABCD"])
