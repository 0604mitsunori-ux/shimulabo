// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_jishin_yure_shindo.py が作る
export const g = {};
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  // ---------- 定数（出どころは記事の「参考にした資料」） ----------
  const G = 9.80665, PI2 = Math.PI * 2, HP = Math.PI / 2;
  const SH = [{"k": "0", "n": "0", "lo": null, "hi": 0.5, "I": 0.25, "col": "#e2e8f0", "ink": "#334155", "man": "人はゆれを感じないが、地震計には記録される。", "in": "―", "out": "―"}, {"k": "1", "n": "1", "lo": 0.5, "hi": 1.5, "I": 1.0, "col": "#dbeafe", "ink": "#1e3a8a", "man": "屋内で静かにしている人の中には、ゆれをわずかに感じる人がいる。", "in": "―", "out": "―"}, {"k": "2", "n": "2", "lo": 1.5, "hi": 2.5, "I": 2.0, "col": "#93c5fd", "ink": "#1e3a8a", "man": "屋内で静かにしている人の大半が、ゆれを感じる。ねむっている人の中には、目を覚ます人もいる。", "in": "電灯などのつり下げた物が、わずかにゆれる。", "out": "―"}, {"k": "3", "n": "3", "lo": 2.5, "hi": 3.5, "I": 3.0, "col": "#3b82f6", "ink": "#ffffff", "man": "屋内にいる人のほとんどが、ゆれを感じる。歩いている人の中には、ゆれを感じる人もいる。ねむっている人の大半が、目を覚ます。", "in": "たなにある食器類が、音を立てることがある。", "out": "電線が少しゆれる。"}, {"k": "4", "n": "4", "lo": 3.5, "hi": 4.5, "I": 4.0, "col": "#fef08a", "ink": "#713f12", "man": "ほとんどの人がおどろく。歩いている人のほとんどが、ゆれを感じる。ねむっている人のほとんどが、目を覚ます。", "in": "電灯などのつり下げた物は大きくゆれ、たなにある食器類は音を立てる。すわりの悪い置物が、たおれることがある。", "out": "電線が大きくゆれる。自動車を運転していて、ゆれに気づく人がいる。"}, {"k": "5-", "n": "5弱", "lo": 4.5, "hi": 5.0, "I": 4.75, "col": "#facc15", "ink": "#713f12", "man": "大半の人が、こわいと感じ、物につかまりたいと感じる。", "in": "電灯などのつり下げた物ははげしくゆれ、たなにある食器類や本だなの本が落ちることがある。すわりの悪い置物の大半がたおれる。固定していない家具が動くことがあり、不安定なものはたおれることがある。", "out": "まれに窓ガラスがわれて落ちることがある。電柱がゆれるのがわかる。道路に被害が出ることがある。"}, {"k": "5+", "n": "5強", "lo": 5.0, "hi": 5.5, "I": 5.25, "col": "#fb923c", "ink": "#431407", "man": "大半の人が、物につかまらないと歩くことがむずかしいなど、行動にさしつかえを感じる。", "in": "たなにある食器類や本だなの本で、落ちるものが多くなる。テレビが台から落ちることがある。固定していない家具がたおれることがある。", "out": "窓ガラスがわれて落ちることがある。補強されていないブロックべいがくずれることがある。すえつけが不十分な自動販売機がたおれることがある。自動車の運転がむずかしくなり、止まる車もある。"}, {"k": "6-", "n": "6弱", "lo": 5.5, "hi": 6.0, "I": 5.75, "col": "#ea580c", "ink": "#ffffff", "man": "立っていることがむずかしくなる。", "in": "固定していない家具の大半が動き、たおれるものもある。ドアが開かなくなることがある。", "out": "かべのタイルや窓ガラスがこわれ、落ちることがある。"}, {"k": "6+", "n": "6強", "lo": 6.0, "hi": 6.5, "I": 6.25, "col": "#dc2626", "ink": "#ffffff", "man": "立っていることができず、はわないと動くことができない。ゆれにほんろうされ、動くこともできず、飛ばされることもある。", "in": "固定していない家具のほとんどが動き、たおれるものが多くなる。", "out": "かべのタイルや窓ガラスがこわれ、落ちる建物が多くなる。補強されていないブロックべいのほとんどがくずれる。"}, {"k": "7", "n": "7", "lo": 6.5, "hi": null, "I": 6.75, "col": "#86198f", "ink": "#ffffff", "man": "立っていることができず、はわないと動くことができない。ゆれにほんろうされ、動くこともできず、飛ばされることもある。", "in": "固定していない家具のほとんどが動いたりたおれたりし、飛ぶこともある。", "out": "かべのタイルや窓ガラスがこわれ、落ちる建物がさらに多くなる。補強されているブロックべいも、こわれるものがある。"}], BLD = [{"n": "木造2階建ての家", "s": "2階建て", "f": 2, "h": 7.0, "T": 0.21}, {"n": "鉄筋コンクリート5階建て", "s": "5階建て", "f": 5, "h": 15.0, "T": 0.3}, {"n": "鉄筋コンクリート14階建て", "s": "14階建て", "f": 14, "h": 42.0, "T": 0.84}, {"n": "鉄骨30階建てのビル", "s": "30階建て", "f": 30, "h": 120.0, "T": 3.6}, {"n": "鉄骨50階建てのビル", "s": "50階建て", "f": 50, "h": 200.0, "T": 6.0}], ZETA = 0.05;
  // 気象庁の計測震度：フィルター（ローカット×ハイカット×周期の効果）と I = 2 log a + 0.94
  const FL = f => Math.sqrt(1 - Math.exp(-Math.pow(f / 0.5, 3)));
  const FH = f => { const y = f / 10, q = y * y; return 1 / Math.sqrt(1 + 0.694 * q + 0.241 * q * q + 0.0557 * q * q * q + 0.009664 * Math.pow(q, 4) + 0.00134 * Math.pow(q, 5) + 0.000155 * Math.pow(q, 6)); };
  const gain = f => FL(f) * FH(f) * Math.sqrt(1 / f);
  const accGal = (I, T) => Math.pow(10, (I - 0.94) / 2) / gain(1 / T);
  const KEYS = SH.map(s => s.k);
  const shIndex = v => { const i = KEYS.indexOf(String(v).replace('弱', '-').replace('強', '+')); return i < 0 ? 6 : i; };

  const RW = 5.2, RH = 2.4;                     // 部屋のはば・天井の高さ m（設定）
  const T_PRE = 1.5, T_FULL = 3, T_DEC = 11, T_STOP = T_DEC + 3, T_END = T_STOP + 2, DT = 1 / 240, KIN = .8, SWAY = 1.5;   // SWAY：固定していない家具は上の段ほど大きくゆれる（いちばん上で床の2.5倍・設定）
  const MQ = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  const st = { si: 6, fix: false, T: 1, calm: !!(MQ && MQ.matches), run: false, t: 0, done: false, review: false, bT: 3.6, bSi: 3, bPlay: !(MQ && MQ.matches), bPh: 0 };
  let TT = 0;

  // ---------- 地面のゆれ ----------
  let GA = 0, GW = 1;
  function setGround() { GA = accGal(SH[st.si].I, st.T) / 100; GW = PI2 / st.T; }
  const env = t => t < T_PRE ? 0 : t < T_FULL ? sm((t - T_PRE) / (T_FULL - T_PRE)) : t < T_DEC ? 1 : t < T_STOP ? 1 - sm((t - T_DEC) / (T_STOP - T_DEC)) : 0;
  function ground(t) {
    let a = GA * env(t) * Math.sin(GW * (t - T_PRE)), x = -a / (GW * GW);
    if (t < T_FULL) { const p = .06 * GA * Math.sin(Math.PI * t / T_FULL), wp = GW * 3, s = Math.sin(wp * t); a += p * s; x -= p * s / (wp * wp); }   // はじめの小さなゆれ
    return { a, x };
  }

  // ---------- 部屋の中のもの ----------
  let B = {}, FUR = [], ORN = [], ITEMS = [], DUST = [], SHARDS = [], HIST = [], lamp, pic, wire, cur, person, glass, door, tv, tvb;
  function build() {
    const fx = st.fix;
    const blk = o => Object.assign({ x: 0, vx: 0, th: 0, om: 0, top: false, ax: 0, maxX: 0, maxTh: 0, fixed: false, wall: null, y0: 0, parent: null, lx: 0 }, o);
    B = {
      shelf: blk({ id: 'shelf', n: '本だな', layer: 'f', x0: 0, w: .30, h: 1.5, mu: .5, wall: 'L', open: 1, fixed: fx }),
      cab: blk({ id: 'cab', n: '食器だな', layer: 'f', x0: RW - .40, w: .40, h: 1.6, mu: .45, wall: 'R', open: -1, fixed: fx }),
      table: blk({ id: 'table', n: 'テーブル', layer: 'f', x0: 2.1, w: .9, h: .7, mu: .20, min: -.5, max: .15 }),
      chest: blk({ id: 'chest', n: 'ローチェスト', layer: 'b', x0: .42, w: .72, h: .6, mu: .22, fixed: fx }),
      tvst: blk({ id: 'tvst', n: 'テレビ台', layer: 'b', x0: 1.42, w: .42, h: .42, mu: .18, fixed: fx }),
      rack: blk({ id: 'rack', n: '細いラック', layer: 'b', x0: 2.86, w: .12, h: 1.6, mu: .4, fixed: fx }),
      wagon: blk({ id: 'wagon', n: 'ワゴン', layer: 'b', x0: 4.05, w: .42, h: .72, mu: fx ? .5 : .03 }),
    };
    FUR = Object.values(B);
    for (const b of FUR) { if (b.min == null) b.min = b.wall === 'L' ? 0 : -b.x0; if (b.max == null) b.max = b.wall === 'R' ? 0 : RW - b.w - b.x0; }
    // 置物（すわりの悪い物）：はば＝高さ×「おくゆき÷高さ」
    ORN = [
      blk({ kind: 'photo', n: '写真立て', layer: 'b', parent: B.chest, lx: .10, h: .20, w: .20 * .03, vw: .15, mu: .9, fixed: fx }),
      blk({ kind: 'doll', n: '人形', layer: 'b', parent: B.chest, lx: .36, h: .24, w: .24 * .05, vw: .10, mu: .9, fixed: fx }),
      blk({ kind: 'vase', n: '花びん', layer: 'b', parent: B.chest, lx: .58, h: .26, w: .26 * .07, vw: .10, mu: .9, fixed: fx }),
    ];
    for (const o of ORN) o.y0 = o.parent.h;
    const it = o => Object.assign({ u: 0, v: 0, st: 0, wx: 0, wy: 0, vx: 0, vy: 0, rot: 0, vr: 0, broken: false, lock: fx, bi: false }, o);
    ITEMS = [];
    // 食器だな（おくゆき45cm）：手前と奥に1つずつ × 4段。c＝動き出す強さ（重力の何倍か・設定）
    const D = [[1.28, .32, .07, .12, .07, 'glass'], [1.28, .04, .16, .08, .17, 'cups'], [1.06, .22, .17, .07, .09, 'plates'], [1.06, .02, .16, .09, .21, 'bowl'],
      [.84, .30, .09, .09, .10, 'cup'], [.84, .03, .18, .07, .25, 'plates'], [.62, .23, .16, .09, .12, 'bowl'], [.62, .02, .17, .13, .30, 'pot']];
    D.forEach((d, i) => ITEMS.push(it({ host: B.cab, kind: 'dish', lv: d[0], ix: d[1], w: d[2], h: d[3], c: d[4], shape: d[5], edge: B.cab.w - d[1] - d[2] / 2, i })));
    // 本だな（おくゆき30cm）：5段＋上に箱
    const BK = [[.04, .25, .20], [.33, .23, .16], [.62, .24, .12], [.91, .22, .09], [1.20, .24, .055]];
    BK.forEach((d, i) => ITEMS.push(it({ host: B.shelf, kind: 'book', lv: d[0], ix: .09, w: .20, h: d[1], c: d[2], edge: .30 - .09 - .10, i })));
    ITEMS.push(it({ host: B.shelf, kind: 'box', lv: 1.5, ix: .03, w: .24, h: .18, c: .10, edge: .30 - .03 - .12, i: 0 }));
    // テレビ：あしの小さいうす型（あしのおくゆき7.2cm・高さ60cm＝設定）。台の上でかたむいて、たおれると台から落ちる
    tvb = blk({ kind: 'tvb', n: 'テレビ', layer: 'b', parent: B.tvst, lx: .17, h: .6, w: .6 * .12, mu: .9, fixed: fx, y0: B.tvst.h });
    tv = it({ host: B.tvst, kind: 'tv', lv: .42, ix: .12, w: .22, h: .6, c: 9, edge: 9, i: 0 });
    ITEMS.push(tv);
    lamp = { x: 2.55, L: 0.25, th: 0, om: 0, z: .05, max: 0 };
    pic = { th: 0, om: 0, L: .16, z: .08 }; wire = { th: 0, om: 0, L: .30, z: .04, max: 0 }; cur = { th: 0, om: 0, L: .7, z: .3 };
    person = { k: 0, say: '', sayT: 0 }; glass = { lv: 0 }; door = 0; DUST = []; SHARDS = []; HIST = [];
    st.t = 0; st.done = false; st.review = false; st.run = false; setGround();
  }

  function stepBlock(b, abase, dt) {
    if (b.fixed || b.top) { b.ax = 0; return; }
    const f = -abase, bb = b.w / 2, hh = b.h / 2, ta = bb / hh;
    if (b.th === 0 && b.om === 0) {
      if (b.vx === 0 && b.mu >= ta && Math.abs(f) > ta * G) {          // かたむき始める（ロッキング）
        const d = Math.sign(f);
        if (!(b.wall === 'L' && d < 0) && !(b.wall === 'R' && d > 0)) { b.th = d * 1e-6; b.om = d * 1e-4; }
        b.ax = 0; return;
      }
      let a = 0;
      if (b.vx !== 0) a = f - Math.sign(b.vx) * b.mu * KIN * G;
      else if (Math.abs(f) > b.mu * G) a = f - Math.sign(f) * b.mu * G;   // すべり始める
      const v0 = b.vx; b.vx += a * dt;
      if (v0 !== 0 && b.vx * v0 < 0) b.vx = 0;
      b.x += b.vx * dt;
      if (b.x < b.min) { b.x = b.min; b.vx = 0; } else if (b.x > b.max) { b.x = b.max; b.vx = 0; }
      b.ax = (b.vx - v0) / dt; b.maxX = Math.max(b.maxX, Math.abs(b.x));
      return;
    }
    const R = Math.hypot(bb, hh), al = Math.atan2(bb, hh), p2 = 3 * G / (4 * R), s0 = b.th > 0 ? 1 : -1;
    const acc = s0 > 0 ? p2 * (-Math.sin(al - b.th) + f / G * Math.cos(al - b.th)) : p2 * (Math.sin(al + b.th) + f / G * Math.cos(al + b.th));
    b.om += acc * dt; b.th += b.om * dt; b.ax = 0;
    if (Math.abs(b.th) >= HP) { b.th = s0 * HP; b.om = 0; b.top = true; b.maxTh = HP; puff(b); return; }
    if (b.th * s0 <= 0) {                                               // 床にもどった：はね返りでいきおいがへる
      b.om *= Math.max(0, 1 - 1.5 * Math.pow(Math.sin(al), 2));
      if ((b.wall === 'L' && b.om < 0) || (b.wall === 'R' && b.om > 0) || Math.abs(b.om) < .03) { b.th = 0; b.om = 0; }
      else b.th = Math.sign(b.om) * 1e-6;
    }
    b.maxTh = Math.max(b.maxTh, Math.abs(b.th));
  }
  function hostPt(h, lx, ly) {     // 家具の中の点 → 部屋の中の位置
    const px = h.x0 + h.x + (h.th > 0 ? h.w : 0), dx = lx - (h.th > 0 ? h.w : 0), c = Math.cos(h.th), s = Math.sin(h.th);
    return [px + dx * c + ly * s, -dx * s + ly * c];
  }
  const itemLx = it => it.bi || it.host.open > 0 ? it.ix + it.u + it.w / 2 : it.host.w - (it.ix + it.u) - it.w / 2;
  function release(it) {
    const h = it.host, dir = it.bi ? 1 : h.open, p = hostPt(h, itemLx(it), it.lv + it.h / 2);
    it.st = 1; it.t0 = st.t; it.p0 = [p[0], p[1], h.th]; it.wx = p[0]; it.wy = p[1]; it.vx = dir * it.v + h.vx + (h.top ? dir * .6 : 0) + h.om * it.lv * Math.cos(h.th); it.vy = 0; it.rot = h.th;
    it.v0 = it.vx;
    it.vr = (it.kind === 'tv' ? Math.sign(it.u || 1) : dir) * (it.kind === 'dish' ? 5 : 3.2);
  }
  function stepItem(it, ag, dt) {
    const h = it.host;
    if (it.st === 0) {
      if (it.lock || it.kind === 'tv') return;
      if (h.top || Math.abs(h.th) > .7) { release(it); return; }
      const dir = it.bi ? 1 : h.open, F = dir * (-(ag * (1 + SWAY * it.lv / h.h) + h.ax) + G * Math.sin(h.th)), N = it.c * G * Math.cos(h.th);
      let a;
      if (it.v === 0) { if (Math.abs(F) <= N) return; a = F - Math.sign(F) * N; if (!it.bi && it.u <= 0 && a < 0) return; }
      else a = F - Math.sign(it.v) * N * KIN;
      const v0 = it.v; it.v += a * dt; if (v0 !== 0 && it.v * v0 < 0) it.v = 0;
      it.u += it.v * dt;
      if (!it.bi && it.u < 0) { it.u = 0; it.v = 0; }
      if (it.u > it.edge || (it.bi && it.u < -it.edge2)) release(it);
    } else if (it.st === 1) {
      it.vx += -ag * dt; it.vy -= G * dt; it.wx += it.vx * dt; it.wy += it.vy * dt; it.rot += it.vr * dt;
      if (it.wx < it.h / 2) { it.wx = it.h / 2; it.vx = 0; } else if (it.wx > RW - it.h / 2) { it.wx = RW - it.h / 2; it.vx = 0; }
      // テーブルの下（人がかくれる所）には入りこまないことにしている（単純化）
      if (h === B.cab) { const lim = B.table.x0 + B.table.x + B.table.w + .2; if (it.wx < lim) { it.wx = lim; it.vx = 0; } } else if (h === B.shelf) { const lim = B.table.x0 + B.table.x - .2; if (it.wx > lim) { it.wx = lim; it.vx = 0; } }
      const lying = it.kind === 'book' || it.kind === 'tv', rest = (lying ? it.w : it.h) / 2;
      if (it.wy <= rest) {
        it.wy = rest; it.st = 2; it.vx = it.vy = it.vr = 0;
        it.rot = lying ? (Math.sin(it.rot) >= 0 ? HP : -HP) : 0;
        if (it.kind === 'dish') { it.broken = true; it.tb = st.t; }
        dust(it.wx, .03, h.layer, 3);
      }
    }
  }
  function pend(p, a, dt) { const w0 = Math.sqrt(G / p.L); p.om += (-(G / p.L) * Math.sin(p.th) - (a / p.L) * Math.cos(p.th) - 2 * p.z * w0 * p.om) * dt; p.th += p.om * dt; if (Math.abs(p.th) > 1.3) { p.th = Math.sign(p.th) * 1.3; p.om *= -.3; } }
  function dust(x, y, layer, n) { if (st.calm) n = Math.ceil(n / 2); for (let i = 0; i < n && DUST.length < 90; i++) DUST.push({ x: x + (Math.random() - .5) * .3, y: y + Math.random() * .08, vx: (Math.random() - .5) * .7, vy: .15 + Math.random() * .45, r: .05 + Math.random() * .08, life: 1, layer }); }
  function puff(b) { if (b.parent) return; const x0 = b.x0 + b.x, d = b.th > 0 ? 1 : -1; for (let i = 0; i < 5; i++) dust(x0 + (d > 0 ? b.w : 0) + d * b.h * (i + .5) / 5, .05, b.layer, 3); }
  function collide() {             // 奥のかべぎわの家具どうしは、ぶつかったら止まる
    const L = [B.chest, B.tvst, B.rack, B.wagon].filter(b => !b.top);
    for (let i = 0; i < L.length - 1; i++) {
      const a = L[i], b = L[i + 1], ov = (a.x0 + a.x + a.w) - (b.x0 + b.x);
      if (ov > 0) { const ma = a.fixed || a.th !== 0 ? 0 : 1, mb = b.fixed || b.th !== 0 ? 0 : 1, m = ma + mb || 1; a.x -= ov * ma / m; b.x += ov * mb / m; a.vx = b.vx = 0; }
    }
  }
  let histAcc = 0;
  function step(dt) {
    const g = ground(st.t), a = g.a;
    for (const b of FUR) stepBlock(b, a, dt);
    collide();
    for (const o of ORN) stepBlock(o, a + o.parent.ax, dt);
    stepBlock(tvb, a + B.tvst.ax, dt);
    if (tvb.top && tv.st === 0) { const d = Math.sign(tvb.th); tv.st = 1; tv.wx = B.tvst.x0 + B.tvst.x + tvb.lx + d * .3; tv.wy = B.tvst.h + .12; tv.vx = d * 1.1; tv.vy = 0; tv.rot = d * HP; tv.vr = d * 1.5; }
    for (const it of ITEMS) stepItem(it, a, dt);
    pend(lamp, a, dt); pend(pic, a, dt); pend(wire, a, dt); pend(cur, a, dt);
    lamp.max = Math.max(lamp.max, Math.abs(lamp.th)); wire.max = Math.max(wire.max, Math.abs(wire.th));
    // 人：ゆれを感じたら、すぐテーブルの下へ（震度3以上）
    if (st.si >= 3 && st.t > T_PRE * .5) person.k = Math.min(1, person.k + dt / .8);
    // 窓ガラスとドアは、解説表に合わせた表現（計算ではない）
    const gl = st.si >= 8 ? 3 : st.si === 7 ? 2 : st.si === 6 ? 1 : 0;
    const g0 = glass.lv; glass.lv = Math.max(glass.lv, gl * sm((st.t - 5) / 3));
    if (g0 < 2.6 && glass.lv >= 2.6 && !st.fix) for (let i = 0; i < 9; i++) SHARDS.push({ x: .55 + Math.random() * .8, y: 1.0 + Math.random() * .7, vy: 0, r: Math.random() * 6, s: .03 + Math.random() * .04, rest: false });
    for (const s of SHARDS) if (!s.rest) { s.vy -= G * dt; s.y += s.vy * dt; s.r += 5 * dt; if (s.y <= .02) { s.y = .02; s.rest = true; } }
    if (st.si >= 7) door = Math.max(door, sm((st.t - 7) / 2));
    for (const d of DUST) { d.x += d.vx * dt; d.y += d.vy * dt; d.vy *= 1 - dt * 1.2; d.life -= dt * .7; }
    if (DUST.length && DUST[0].life <= 0) DUST = DUST.filter(d => d.life > 0);
    histAcc += dt; if (histAcc >= 1 / 60) { histAcc = 0; HIST.push(st.t, a); }
    st.t += dt;
  }
  function finish() { st.run = false; st.done = true; st.review = true; lastKey = ''; }
  function advance(sec) { const n = Math.max(1, Math.round(sec / DT)); for (let i = 0; i < n && st.t < T_END; i++) step(DT); if (st.t >= T_END - 1e-9 && !st.done) finish(); }

  function lampWord(d) { return d < 1 ? 'ほとんどゆれない' : d < 4 ? 'わずかにゆれる' : d < 12 ? '少しゆれる' : d < 35 ? '大きくゆれる' : 'はげしくゆれる'; }
  function res() {
    const S = SH[st.si], moved = FUR.filter(b => b.top || b.maxX > .01 || b.maxTh > .052), top = FUR.filter(b => b.top);
    const dishes = ITEMS.filter(i => i.kind === 'dish'), books = ITEMS.filter(i => i.kind === 'book' || i.kind === 'box');
    const fd = dishes.filter(i => i.st > 0).length, fb = books.filter(i => i.st > 0).length, lv = Math.round(glass.lv);
    return {
      shindo: S.n, I: S.I, period: st.T, fix: st.fix, time: +st.t.toFixed(2), done: st.done,
      accGal: +(GA * 100).toFixed(1), velCms: +(GA / GW * 100).toFixed(1), dispCm: +(GA / GW / GW * 100).toFixed(2),
      fallen: fd + fb, fallenDishes: fd, dishes: dishes.length, fallenBooks: fb, books: books.length, tvFallen: tv.st > 0,
      ornamentsDown: ORN.filter(o => o.top).length, ornaments: ORN.length,
      moved: moved.length, movedNames: moved.map(b => b.n), toppled: top.length, toppledNames: top.map(b => b.n), furniture: FUR.length,
      lampMaxDeg: +(lamp.max * 180 / Math.PI).toFixed(1), lampWord: lampWord(lamp.max * 180 / Math.PI), wireMaxDeg: +(wire.max * 180 / Math.PI).toFixed(1),
      glass: ['ok', 'smallCrack', 'crack', st.fix ? 'crackHeldByFilm' : 'broken'][lv], doorStuck: door > .5, personHid: person.k > .5, personHurt: false,
    };
  }
  function dangers() {
    const r = res(), L = [], bad = (x, y, l, t, d) => L.push({ x, y, l, kind: 'bad', t, d });
    if (r.lampMaxDeg >= 12) bad(lamp.x, 2.05, 'f', 'つり下げ照明の下', `照明が最大で約${Math.round(r.lampMaxDeg)}度ゆれました。つり下げた物の下からは、はなれます。`);
    const sb = ITEMS.filter(i => i.host === B.shelf && i.st > 0).length;
    if (B.shelf.top) bad(1.0, .25, 'f', '本だなの前', '本だながたおれました。背の高い家具がたおれてくる向きは、とても危険です。');
    else if (sb) bad(.55, .45, 'f', '本だなの前', `本や箱が${sb}つ落ちました。高い所に重い物を置かないことも大切です。`);
    const sd = ITEMS.filter(i => i.host === B.cab && i.st > 0).length;
    if (B.cab.top) bad(RW - 1.1, .25, 'f', '食器だなの前', '食器だながたおれ、食器がわれました。ゆれがおさまったら、破片をふまないように注意します。');
    else if (sd) bad(RW - .75, .4, 'f', '食器だなの前', `食器が${sd}こ落ちてわれました。ゆれがおさまったら、破片をふまないように注意します。`);
    if (r.tvFallen) bad(tv.wx, .2, 'b', 'テレビのまわり', 'テレビが台から落ちました。');
    if (B.rack.top) bad(B.rack.x0 + B.rack.x + (B.rack.th > 0 ? .9 : -.8), .2, 'b', '細いラックのそば', '細くて背の高い家具は、たおれやすい家具です。');
    if (B.wagon.maxX > .01) bad(B.wagon.x0 + B.wagon.x + .21, .4, 'b', 'キャスターつきワゴン', `${st.fix ? 'ロックしたワゴンも、強いゆれですべって' : 'ロックしていないワゴンが'}、最大で約${Math.max(1, Math.round(B.wagon.maxX * 100))}cm動きました。`);
    if (r.ornamentsDown) bad(B.chest.x0 + B.chest.x + .36, .75, 'b', 'たなの上の置物', `置物が${r.ornamentsDown}つたおれました。`);
    if (glass.lv >= .6) bad(.95, 1.5, 'b', '窓の近く', glass.lv >= 2.6 ? (st.fix ? '窓ガラスにひびが入りました。飛散防止フィルムで、破片は飛びちっていません。' : '窓ガラスがわれて落ちました。窓のそばからは、はなれます。') : '窓ガラスにひびが入りました（解説表に合わせた表現）。窓のそばからは、はなれます。');
    if (door > .5) bad(3.65, 1.0, 'b', 'ドア', 'わくがゆがんで、ドアが開かなくなることがあります。ゆれがおさまったら、戸を開けて出口を確保します。');
    if (person.k > .5) L.push({ x: B.table.x0 + B.table.x + .45, y: .32, l: 'f', kind: 'safe', t: 'テーブルの下', d: '落ちてくる物から頭を守れる場所。テーブルのあしを持って、ゆれがおさまるまで動きません。' });
    return L;
  }

  // ---------- キャンバス ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x, d];
  }
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  function rr(c, x, y, w, h, r) { c.beginPath(); c.roundRect ? c.roundRect(x, y, w, h, r) : c.rect(x, y, w, h); }
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 10;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, Math.max(3, W - w - 3)), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(15,23,42,.78)'; rr(c, x0, y0, w, hh, hh / 2); c.fill();
    c.fillStyle = col || '#f8fafc'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
    return { x: x0, y: y0, w, h: hh };
  }
  const R4 = (c, x, y, w, h) => c.fillRect(x, y, w, h);

  const rc = $('jyStrip');
  function drawRoom() {   // 3Dの画面のすぐ下の、細い地震計
    const [W, H, c] = fit(rc), Gm = { small: W < 520, yEnd: -1 }, g = st.run || st.t > 0 ? ground(st.t) : { a: 0, x: 0 };
    // 下の地震計
    const y0 = Gm.yEnd + 4, hS = H - y0;
    c.fillStyle = '#0f172a'; c.fillRect(0, Gm.yEnd, W, H - Gm.yEnd);
    c.strokeStyle = 'rgba(148,163,184,.25)'; c.lineWidth = 1; c.beginPath(); c.moveTo(0, y0 + hS / 2); c.lineTo(W, y0 + hS / 2); c.stroke();
    const tx0 = 8, tw = W - 16, full = Math.max(GA, 1e-4) * 1.12;
    c.fillStyle = 'rgba(248,113,113,.10)'; c.fillRect(tx0 + tw * T_FULL / T_END, y0, tw * (T_DEC - T_FULL) / T_END, hS);
    c.strokeStyle = '#f87171'; c.lineWidth = 1.5; c.beginPath();
    for (let i = 0; i < HIST.length; i += 2) { const x = tx0 + HIST[i] / T_END * tw, y = y0 + hS / 2 - HIST[i + 1] / full * (hS / 2 - 12); i ? c.lineTo(x, y) : c.moveTo(x, y); }
    c.stroke();
    const pxn = tx0 + clamp(st.t / T_END, 0, 1) * tw; c.fillStyle = '#fde047'; c.beginPath(); c.arc(pxn, y0 + hS / 2 - (st.run ? g.a / full * (hS / 2 - 12) : 0), 3.5, 0, 6.3); c.fill();
    c.font = `700 ${Gm.small ? 10 : 11}px ${FONT}`; c.textBaseline = 'top'; c.textAlign = 'left'; c.fillStyle = '#cbd5e1'; c.fillText('地震計（加速度）', 8, y0 + 1);
    c.textAlign = 'right'; c.fillText(`たてのはば ±${fmtGal(GA * 100)}ガル`, W - 8, y0 + 1);
  }
  const fmtGal = v => v < 10 ? v.toFixed(1) : Math.round(v).toLocaleString('ja-JP');

  // ---------- ② 建物 ----------
  const BS = BLD.map(b => Object.assign({ u: 0, v: 0, pk: 0 }, b));
  let bXg = 0, bA = 0, bW = 1, bK = 0;
  const bcv = $('jyBld');
  function bGround() { bA = accGal(SH[st.bSi].I, st.bT) / 100; bW = PI2 / st.bT; bK = 0; st.bPh = 0; for (const b of BS) b.u = b.v = b.pk = 0; }   // 条件を変えたら、止まった状態からゆれを少しずつ強くする
  const TRf = be => Math.sqrt(1 + Math.pow(2 * ZETA * be, 2)) / Math.sqrt(Math.pow(1 - be * be, 2) + Math.pow(2 * ZETA * be, 2));   // 地面の何倍ゆれるか（ずっと続いたとき）
  function bStep(dt) {
    const n = Math.max(1, Math.ceil(dt / DT)), h = dt / n;
    for (let i = 0; i < n; i++) {
      bK = Math.min(1, bK + h / Math.max(1.5, 2 * st.bT)); st.bPh += bW * h; const a = bA * sm(bK) * Math.sin(st.bPh); bXg = -a / (bW * bW);
      for (const b of BS) { const wn = PI2 / b.T; b.v += (-a - 2 * ZETA * wn * b.v - wn * wn * b.u) * h; b.u += b.v * h; b.pk = Math.max(b.pk * Math.exp(-h / (8 * Math.max(b.T, st.bT, .4))), Math.abs(b.u + bXg)); }
    }
  }
  function lpClass() {
    const V = bA / bW * 100; let m = 0;
    for (let T = 1.6; T < 7.85; T += .2) m = Math.max(m, V * TRf(T / st.bT));
    return { sva: m, cls: m >= 100 ? 4 : m >= 50 ? 3 : m >= 15 ? 2 : m >= 5 ? 1 : 0 };
  }
  function drawBld() {
    const [W, H, c] = fit(bcv), small = W < 520, chH = H;
    // 共振のグラフ
    const y0 = H - chH, pl = small ? 30 : 40, pr = 10, pt = 20, pb = small ? 24 : 26, gw = W - pl - pr, gh = chH - pt - pb;
    c.fillStyle = '#0f172a'; c.fillRect(0, y0, W, chH);
    const xT = T => pl + (Math.log10(T) + 1) / 2 * gw, yR = r => y0 + pt + gh - Math.min(r, 11) / 11 * gh;
    c.fillStyle = 'rgba(165,180,252,.13)'; c.fillRect(xT(1.6), y0 + pt, xT(7.8) - xT(1.6), gh);
    c.font = `700 ${small ? 9.5 : 11}px ${FONT}`; c.textBaseline = 'top'; c.fillStyle = '#cbd5e1'; c.textAlign = 'left'; c.fillText(small ? '建物は地面の何倍ゆれる？（上の数字も同じ）' : '建物は地面の何倍ゆれる？（このゆれが続いたとき）', small ? 6 : pl, y0 + 4);
    c.strokeStyle = 'rgba(148,163,184,.25)'; c.lineWidth = 1; c.textAlign = 'right'; c.textBaseline = 'middle';
    for (const r of [1, 5, 10]) { c.beginPath(); c.moveTo(pl, yR(r)); c.lineTo(W - pr, yR(r)); c.stroke(); c.fillStyle = '#94a3b8'; c.fillText(r + '倍', pl - 4, yR(r)); }
    c.textAlign = 'center'; c.textBaseline = 'top'; for (const T of [.1, .3, 1, 3, 10]) { c.fillStyle = '#94a3b8'; c.fillText(T + '秒', clamp(xT(T), pl + 8, W - 16), y0 + pt + gh + 5); }
    c.fillStyle = '#a5b4fc'; c.textBaseline = 'middle'; c.fillText(small ? '高いビルの周期' : '高いビルのゆれやすい周期', (xT(1.6) + xT(7.8)) / 2 + (st.bT > 3.2 ? -1 : 1) * (xT(7.8) - xT(1.6)) * .22, yR(small ? 4.4 : 7.6));
    c.strokeStyle = '#fde047'; c.lineWidth = 2; c.beginPath(); for (let i = 0; i <= 160; i++) { const T = Math.pow(10, -1 + i / 80), x = xT(T), y = yR(TRf(T / st.bT)); i ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke();
    c.setLineDash([4, 4]); c.strokeStyle = '#f87171'; c.beginPath(); c.moveTo(xT(st.bT), y0 + pt); c.lineTo(xT(st.bT), y0 + pt + gh); c.stroke(); c.setLineDash([]);
    pill(c, W, H, '地面のゆれ ' + fmtT(st.bT), xT(st.bT), y0 + pt + 8, 'c', '#fff', small ? 9.5 : 10.5, 'rgba(220,38,38,.92)');
    BS.forEach((b, i) => { const x = xT(b.T), y = yR(TRf(b.T / st.bT)); c.fillStyle = ['#fbbf24', '#cbd5e1', '#e2e8f0', '#93c5fd', '#a5b4fc'][i]; c.strokeStyle = '#0f172a'; c.lineWidth = 1.5; c.beginPath(); c.arc(x, y, small ? 5 : 6, 0, 6.3); c.fill(); c.stroke(); });
  }
  const fmtT = T => (T < 1 ? T.toFixed(2).replace(/0$/, '') : T.toFixed(1)) + '秒';

  // ---------- ③ 地震計 ----------
  const scv = $('jySeis');
  function drawSeis() {
    const [W, H, c] = fit(scv), small = W < 520, h1 = Math.round(H * (small ? .46 : .52));
    c.fillStyle = '#fefce8'; c.fillRect(0, 0, W, h1);
    c.strokeStyle = 'rgba(180,83,9,.16)'; c.lineWidth = 1; for (let x = 10; x < W; x += 20) { c.beginPath(); c.moveTo(x, 0); c.lineTo(x, h1); c.stroke(); } for (let y = 10; y < h1; y += 20) { c.beginPath(); c.moveTo(0, y); c.lineTo(W, y); c.stroke(); }
    const x0 = 10, tw = W - 20, mid = h1 / 2 + 6, amp = h1 / 2 - 24, full = Math.max(GA, 1e-4) * 1.1, xt = t => x0 + t / T_END * tw;
    c.fillStyle = 'rgba(248,113,113,.10)'; c.fillRect(xt(T_FULL), 18, xt(T_DEC) - xt(T_FULL), h1 - 18);
    c.strokeStyle = 'rgba(100,116,139,.45)'; c.lineWidth = 1; c.beginPath();
    const N = Math.round(tw * 2); for (let i = 0; i <= N; i++) { const t = i / N * T_END, y = mid - ground(t).a / full * amp; i ? c.lineTo(xt(t), y) : c.moveTo(xt(t), y); } c.stroke();
    c.strokeStyle = '#dc2626'; c.lineWidth = 1.8; c.beginPath(); for (let i = 0; i < HIST.length; i += 2) { const x = xt(HIST[i]), y = mid - HIST[i + 1] / full * amp; i ? c.lineTo(x, y) : c.moveTo(x, y); } c.stroke();
    const a = st.t > 0 && st.t < T_END ? ground(st.t).a : 0, px = xt(clamp(st.t, 0, T_END)), py = mid - a / full * amp;
    c.strokeStyle = '#334155'; c.lineWidth = 2; c.beginPath(); c.moveTo(px, 16); c.lineTo(px, py - 5); c.stroke(); c.fillStyle = '#0f172a'; c.beginPath(); c.moveTo(px - 5, py - 6); c.lineTo(px + 5, py - 6); c.lineTo(px, py + 1); c.closePath(); c.fill();
    c.font = `700 ${small ? 10 : 11.5}px ${FONT}`; c.textBaseline = 'top'; c.fillStyle = '#78350f'; c.textAlign = 'left'; c.fillText(small ? '地震計の記録（加速度）' : '地震計の記録（加速度）　うすい線＝これからのゆれ', 8, 3);
    c.textAlign = 'right'; c.fillText(`±${fmtGal(GA * 100)}ガル`, W - 8, 3);
    c.textAlign = 'center'; c.textBaseline = 'bottom'; c.fillStyle = '#92400e'; c.fillText('小さなゆれ', xt(T_PRE * .6), h1 - 3); c.fillText(`強いゆれ（約${T_DEC - T_FULL}秒）`, xt((T_FULL + T_DEC) / 2), h1 - 3);
    // 震度ごとの加速度（対数めもり）
    const y0 = h1, hh = H - h1, pl = 8, pr = 8, pt = small ? 34 : 30, pb = 22, bw = (W - pl - pr) / SH.length, gh = hh - pt - pb;
    c.fillStyle = '#0f172a'; c.fillRect(0, y0, W, hh);
    c.font = `700 ${small ? 9.5 : 11}px ${FONT}`; c.textAlign = 'left'; c.textBaseline = 'top'; c.fillStyle = '#cbd5e1';
    if (small) { c.fillText(`周期${fmtT(st.T)}のゆれが数秒つづくときの加速度（ガル）`, 8, y0 + 4); c.fillStyle = '#94a3b8'; c.fillText('ぼうの長さは、10倍ごとに同じ長さ', 8, y0 + 17); }
    else c.fillText(`周期${fmtT(st.T)}のゆれが数秒つづくときの加速度（ガル）　※ぼうの長さは、10倍ごとに同じ長さ（対数めもり）`, 8, y0 + 5);
    const lo = Math.log10(.2), hiL = Math.log10(4000);
    SH.forEach((S, i) => {
      const v = accGal(S.I, st.T), k = clamp((Math.log10(v) - lo) / (hiL - lo), .03, 1), x = pl + i * bw + bw * .14, w = bw * .72, y = y0 + pt + gh * (1 - k);
      c.fillStyle = S.col; rr(c, x, y, w, gh * k, 4); c.fill();
      if (i === st.si) { c.strokeStyle = '#fff'; c.lineWidth = 2.5; rr(c, x - 2, y - 2, w + 4, gh * k + 4, 5); c.stroke(); }
      c.fillStyle = '#f8fafc'; c.textAlign = 'center'; c.textBaseline = 'bottom'; c.font = `700 ${small ? 9 : 11}px ${FONT}`; c.fillText(fmtGal(v), x + w / 2, y - 3);
      c.textBaseline = 'top'; c.font = `800 ${small ? 10.5 : 12}px ${FONT}`; c.fillStyle = i === st.si ? '#fde047' : '#cbd5e1'; c.fillText(S.n, x + w / 2, y0 + pt + gh + 5);
    });
  }

  // ---------- 文字 ----------
  let lastKey = '', lastB = '';
  function updateText() {
    const r = res(), S = SH[st.si];
    const key = [st.si, st.fix, st.T, st.run, st.review, r.fallen, r.moved, r.toppled, Math.round(r.lampMaxDeg), r.tvFallen, r.glass, r.doorStuck, r.ornamentsDown, st.t > 0].join('|');
    if (key !== lastKey) {
      lastKey = key;
      $('rFall').textContent = `${r.fallen}／${r.dishes + r.books}`; $('rFallS').textContent = `食器${r.fallenDishes}・本や箱${r.fallenBooks}` + (r.tvFallen ? '・テレビも' : '');
      $('rMove').textContent = `${r.moved}／${r.furniture}`; $('rMoveS').textContent = r.moved ? r.movedNames.join('・') : (st.t > 0 ? '動いていない' : '家具は7つ');
      $('rTop').textContent = `${r.toppled}／${r.furniture}`; $('rTopS').textContent = r.toppled ? r.toppledNames.join('・') : (st.t > 0 ? 'たおれていない' : '―');
      $('rLamp').textContent = st.t > 0 ? `最大 約${r.lampMaxDeg < 10 ? r.lampMaxDeg.toFixed(1) : Math.round(r.lampMaxDeg)}度` : '―'; $('rLampS').textContent = st.t > 0 ? r.lampWord : 'ひも25cm（設定）';
      $('cMan').textContent = S.man; $('cIn').textContent = S.in; $('cOut').textContent = S.out;
      $('jyPlay').textContent = st.run ? '■ 止める' : st.t > 0 ? `▶ もう一度（震度${S.n}）` : `▶ 震度${S.n}で ゆらす`;
      const acc = GA * 100, gg = GA / G;
      let note = `震度${S.n}・周期${fmtT(st.T)}のゆれ：加速度は約${fmtGal(acc)}ガル（重力の約${gg < .1 ? gg.toFixed(3) : gg.toFixed(2)}倍）、地面は片側に約${fmtCm(GA / GW / GW * 100)}動きます。`;
      if (st.review) note += st.fix ? ' 家具を固定していたので、たおれたり落ちたりする物がへりました。「家具を固定する」をはずして、くらべてみましょう。' : (r.fallen + r.toppled + r.moved > 0 ? ' 「🔩 家具を固定する」をオンにして、もう一度ゆらしてみましょう。' : ' この震度では、家具はたおれませんでした。震度を上げてみましょう。');
      $('jyNote').textContent = note;
      const L = st.review ? dangers() : [];
      $('jyRev').innerHTML = L.map((d, i) => `<li class="${d.kind}"><i>${d.kind === 'safe' ? '○' : i + 1}</i><span><b>${d.t}</b>${d.d}</span></li>`).join('') + (st.review && !L.some(d => d.kind === 'bad') ? '<li class="safe"><i>○</i><span><b>危ない所は見つかりませんでした</b>このゆれでは、たおれたり落ちたりした物はありません。</span></li>' : '');
      document.querySelectorAll('#jyShindo button').forEach((b, i) => b.classList.toggle('on', i === st.si));
      document.querySelectorAll('#jyTP button').forEach(b => b.classList.toggle('on', Math.abs(+b.dataset.t - st.T) < .011));
      document.querySelectorAll('#jyMeter span').forEach((b, i) => b.classList.toggle('on', i === st.si));
      $('jyTV').textContent = fmtT(st.T) + (st.T <= .4 ? '（ガタガタ速い）' : st.T >= 1.6 ? '（ゆっくり大きい）' : '');
      $('sA').textContent = `約${fmtGal(acc)}ガル`; $('sAs').textContent = `計測震度${S.I}（震度${S.n}の代表・設定）`;
      $('sV').textContent = `約${fmtGal(GA / GW * 100)}cm/秒`; $('sD').textContent = '約' + fmtCm(GA / GW / GW * 100);
      $('jyEnd').innerHTML = `🧯 <b>震度3では家具はたおれませんが、震度6弱では固定していない家具の大半が動きます</b>（気象庁の解説表）。東京消防庁の調査では、近年の地震でけがをした人の3〜5割が、家具類の転倒・落下・移動によるものでした。<b>家具を固定する、ねる場所の近くに背の高い家具を置かない、ゆれたら「まず低く、頭を守り、動かない」</b>。今日、自分の部屋をたしかめてみましょう。`;
    }
    const lp = lpClass(), top = BS.reduce((a, b) => b.pk > a.pk ? b : a, BS[0]), X0 = bA / (bW * bW), ratio = top.pk / Math.max(X0, 1e-9);
    const kb = [st.bT, st.bSi, st.bPlay, top.s, ratio.toFixed(1), lp.cls].join('|');
    if (kb !== lastB) {
      lastB = kb;
      $('jyBTV').textContent = fmtT(st.bT); $('bTop').textContent = ratio < 1.5 ? 'どれも地面と同じくらい' : top.n; $('bTopS').textContent = ratio < 1.5 ? '' : `地面の約${ratio.toFixed(1)}倍（ゆれやすい周期 ${fmtT(top.T)}）`;
      $('bG').textContent = `片側に約${fmtCm(X0 * 100)}`; $('bGS').textContent = `震度${SH[st.bSi].n}・約${fmtGal(bA * 100)}ガル・約${fmtGal(bA / bW * 100)}cm/秒`;
      $('bLP').textContent = lp.cls ? `階級${lp.cls}` : '階級1にとどかない'; $('bLPS').textContent = `高いビルのゆれの速さ 約${fmtGal(lp.sva)}cm/秒`;
      $('jyBNote').textContent = st.bT < .5 ? 'ガタガタ速いゆれ：低い建物の周期に近いので、2階建てや5階建てがよくゆれます。高いビルは、しなやかにゆれを受け流します。' : st.bT < 1.5 ? '中くらいの速さのゆれ：10〜14階建てくらいの建物の周期に近いゆれです。' : `ゆっくり大きいゆれ（長周期地震動）：地面の震度は${SH[st.bSi].n}でも、周期の合う高いビルは共振して、地面の何倍も大きくゆれます。高い階ほど大きくゆれます。`;
      document.querySelectorAll('#jyBP button').forEach(b => b.classList.toggle('on', Math.abs(+b.dataset.t - st.bT) < .011));
      document.querySelectorAll('#jyBS button[data-s]').forEach(b => b.classList.toggle('on', shIndex(b.dataset.s) === st.bSi));
      $('jyBPlay').textContent = st.bPlay ? '⏸ 止める' : '▶ 動かす';
    }
  }
  const fmtCm = v => v < .1 ? (v * 10).toFixed(1) + 'mm' : v < 10 ? v.toFixed(1) + 'cm' : v < 100 ? Math.round(v) + 'cm' : (v / 100).toFixed(1) + 'm';

  // ---------- 動き ----------
  const VIS = { jyStrip: true, jyBld: true, jySeis: true };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => VIS[e.target.id] = e.isIntersecting), { rootMargin: '80px' }); Object.keys(VIS).forEach(id => io.observe($(id))); }
  function drawAll(force) { if (force || VIS.jyStrip) drawRoom(); if (force || VIS.jyBld) drawBld(); if (force || VIS.jySeis) drawSeis(); updateText(); }
  function say() {
    if (!st.run) { person.say = ''; return; }
    const i = st.si, t = st.t;
    person.say = t < T_PRE * .5 ? '' : i === 0 ? '' : i === 1 ? (t > 3 && t < 7 ? '…ん？' : '') : i === 2 ? (t > 2.5 && t < 8 ? 'あ、ゆれてる' : '') : t < 4.5 ? '地震だ！ テーブルの下へ' : t < T_STOP ? (i >= 5 ? 'あしを持って、動かない' : '頭を守って、待つ') : 'おさまってきた…';
  }
  let tPrev = performance.now();
  function loop(now) {
    const dt = Math.min(.05, (now - tPrev) / 1000); tPrev = now; TT += dt;
    if (st.run) advance(dt);
    say();
    if (st.bPlay && (VIS.jyBld || g.see === 'bld')) bStep(dt);
    drawAll(false); requestAnimationFrame(loop);
  }

  // ---------- 操作 ----------
  function reset() { build(); lastKey = ''; }
  function start() { $('jyWarn').hidden = true; if (st.t > 0) reset(); st.run = true; lastKey = ''; }
  function stop() { if (st.run) { st.run = false; st.done = true; st.review = true; lastKey = ''; } }
  const tFromS = v => Math.round(.2 * Math.pow(10, v / 100) * 20) / 20, sFromT = T => Math.round(Math.log10(T / .2) * 100);
  const bFromS = v => { const T = .2 * Math.pow(40, v / 100); return T < 1 ? Math.round(T * 20) / 20 : Math.round(T * 10) / 10; }, sFromB = T => Math.round(Math.log(T / .2) / Math.log(40) * 100);
  function setT(T) { st.T = clamp(+T, .2, 2); $('jyT').value = sFromT(st.T); reset(); }
  function setBT(T) { st.bT = clamp(+T, .2, 8); $('jyBT').value = sFromB(st.bT); bGround(); lastB = ''; }
  $('jyShindo').insertAdjacentHTML('beforeend', SH.map(s => `<button type="button" data-k="${s.k}" style="background:${s.col};color:${s.ink};border-color:${s.col}" aria-label="震度${s.n}">${s.n}</button>`).join(''));
  $('jyMeter').innerHTML = SH.map(s => `<span style="background:${s.col};color:${s.ink}">${s.n}<small>${s.lo == null ? '〜' + s.hi : s.hi == null ? s.lo + '〜' : s.lo + '〜'}</small></span>`).join('');
  $('jyShindo').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.si = shIndex(b.dataset.k); reset(); } });
  $('jyTP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setT(+b.dataset.t); });
  $('jyT').addEventListener('input', e => setT(tFromS(+e.target.value)));
  $('jyPlay').addEventListener('click', () => st.run ? stop() : start());
  $('jyReset').addEventListener('click', reset);
  $('jyFix').addEventListener('change', e => { st.fix = e.target.checked; reset(); });
  $('jyCalm').addEventListener('change', e => { st.calm = e.target.checked; });
  $('jyGo').addEventListener('click', start);
  $('jyGoCalm').addEventListener('click', () => { st.calm = true; $('jyCalm').checked = true; start(); });
  $('jyBT').addEventListener('input', e => setBT(bFromS(+e.target.value)));
  $('jyBP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setBT(+b.dataset.t); });
  $('jyBS').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.id === 'jyBPlay') st.bPlay = !st.bPlay; else { st.bSi = shIndex(b.dataset.s); bGround(); } lastB = ''; });
  if (MQ && MQ.addEventListener) MQ.addEventListener('change', e => { if (e.matches) { st.calm = true; $('jyCalm').checked = true; } });

  // ---------- シェア ----------
  function shareText() {
    const r = res(), S = SH[st.si];
    if (!st.review) return '🏠 震度0〜7で、部屋の中はどうなる？ 食器や本は落ちる？ 家具はたおれる？ 地震のゆれシミュレーターでたしかめてみよう！';
    return `🏠 震度${S.n}で部屋をゆらしたら…食器・本が${r.fallen}こ落ち、家具は${r.furniture}つのうち${r.moved}つが動いて${r.toppled}つたおれた${st.fix ? '（家具は固定）' : '（家具は固定なし）'}。家具を固定するとどう変わる？`;
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  // ---------- はじめる ----------
  build(); bGround(); $('jyT').value = sFromT(st.T); $('jyBT').value = sFromB(st.bT); $('jyCalm').checked = st.calm;
  bStep(st.bT * 12); drawAll(true);
  requestAnimationFrame(loop);
  Object.defineProperties(g, Object.getOwnPropertyDescriptors({ st, SH, RW, RH, G, T_PRE, T_FULL, T_DEC, T_STOP, T_END, BS, get B() { return B; }, get FUR() { return FUR; }, get ORN() { return ORN; }, get ITEMS() { return ITEMS; }, get DUST() { return DUST; }, get SHARDS() { return SHARDS; }, get lamp() { return lamp; }, get pic() { return pic; }, get wire() { return wire; }, get cur() { return cur; }, get person() { return person; }, get glass() { return glass; }, get door() { return door; }, get tv() { return tv; }, get tvb() { return tvb; }, get GA() { return GA; }, get GW() { return GW; }, get bXg() { return bXg; }, get bA() { return bA; }, get bW() { return bW; }, ground, env, hostPt, itemLx, res, dangers, start, stop, reset, advance, bStep, setT, setBT, bGround, lpClass, TRf, fmtT, fmtCm, fmtGal, shareText, touch() { lastKey = lastB = ''; } }));
  window.__t = {
    accGal, gain, dangers, res, TR: TRf,
    set(o) {
      o = o || {};
      if (o.shindo != null) st.si = shIndex(o.shindo);
      if (o.fix != null) { st.fix = !!o.fix; $('jyFix').checked = st.fix; }
      if (o.period != null) { st.T = clamp(+o.period, .2, 2); $('jyT').value = sFromT(st.T); }
      if (o.calm != null) { st.calm = !!o.calm; $('jyCalm').checked = st.calm; }
      if (o.bPeriod != null) setBT(+o.bPeriod);
      if (o.bShindo != null) { st.bSi = clamp(shIndex(o.bShindo), 2, 5); bGround(); }
      if (o.bPlay != null) st.bPlay = !!o.bPlay;
      if (o.shindo != null || o.fix != null || o.period != null) reset();
      lastKey = lastB = ''; drawAll(true);
    },
    run(sec) { $('jyWarn').hidden = true; reset(); st.run = true; advance(sec == null ? T_END : +sec); if (!st.done) { st.run = false; } say(); lastKey = ''; drawAll(true); return res(); },
    step(sec) { if (!st.done) { st.run = true; advance(+sec || 1); } lastKey = ''; drawAll(true); return res(); },
    bRun(sec) { bGround(); bStep(+sec || 40); lastB = ''; drawAll(true); const X0 = bA / (bW * bW); return { period: st.bT, shindo: SH[st.bSi].n, groundCm: +(X0 * 100).toFixed(2), ratios: BS.map(b => ({ n: b.s, T: b.T, ratio: +(b.pk / X0).toFixed(2), theory: +TRf(b.T / st.bT).toFixed(2) })), lp: lpClass() }; },
    get s() { return { shindo: SH[st.si].n, si: st.si, fix: st.fix, period: st.T, calm: st.calm, run: st.run, t: st.t, done: st.done, review: st.review, bPeriod: st.bT, bShindo: SH[st.bSi].n, bPlay: st.bPlay, share: shareText(), res: res() }; },
  };
})();
