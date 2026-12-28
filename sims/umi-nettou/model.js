// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_umi_nettou.py が作る
export const g = {};
(() => {
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  const sm = t => { t = clamp(t, 0, 1); return t * t * (3 - 2 * t); };
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const R = rng(20261207);

  // ---------- 定数（出どころは記事の「参考にした資料」） ----------
  const T_NOW = 20.9, T_MAX = 100, T_TROP = 30, T_DEEP = 4, P0 = 0.101325, RHO = 1025, G0 = 9.80665, PC = 22.064, TCRIT = 647.096 - 273.15;
  const VENT_C = (700 - 32) * 5 / 9, VENT_D = 2450, VENUS_C = 737 - 273.15;
  const N = [0, 0.11670521452767e4, -0.72421316598842e6, -0.17073846940092e2, 0.12020824702470e5, -0.32325550322333e7, 0.14915108613530e2, -0.48232657361591e4, 0.40511340542057e6, -0.23855557567849, 0.65017534844798e3];
  function psat(tc) { const T = tc + 273.15, th = T + N[9] / (T - N[10]), A = th * th + N[1] * th + N[2], B = N[3] * th * th + N[4] * th + N[5], C = N[6] * th * th + N[7] * th + N[8]; return Math.pow(2 * C / (-B + Math.sqrt(B * B - 4 * A * C)), 4); }
  function tsat(p) { const b = Math.pow(p, .25), E = b * b + N[3] * b + N[6], F = N[1] * b * b + N[4] * b + N[7], G = N[2] * b * b + N[5] * b + N[8], D = 2 * G / (-F - Math.sqrt(F * F - 4 * E * G)); return (N[10] + D - Math.sqrt((N[10] + D) * (N[10] + D) - 4 * (N[9] + N[10] * D))) / 2 - 273.15; }
  const T_BOIL = tsat(P0);
  const depthP = d => P0 + RHO * G0 * d / 1e6;
  const D_CRIT = (PC - P0) * 1e6 / (RHO * G0);
  const boilAt = d => { const p = depthP(d); return p >= PC ? null : tsat(p); };
  const PS_NOW = psat(T_NOW), vap = t => psat(t) / PS_NOW, VMAX = vap(T_MAX);
  const wetK = t => clamp(Math.log(vap(t)) / Math.log(VMAX), 0, 1);   // 0（今の海）〜1（100℃）水蒸気の多さ（対数）
  const LIFE = [
    { k: 'coral', n: 'サンゴ', ok: 29, max: 40, why: ['23〜29℃でよく育つ', '白くなる（白化）', '40℃をこえて すめない'] },
    { k: 'fish', n: '魚・クラゲなど', ok: T_TROP, max: 40, why: ['ふだんの海', '熱帯より熱い（めやす）', '40℃をこえて すめない（めやす）'] },
    { k: 'euk', n: '熱に強い藻・カビ', ok: 60, max: 60, why: ['約60℃まで平気', '', '約60℃をこえて すめない'] },
    { k: 'bact', n: '熱に強い細菌', ok: 100, max: 100, why: ['100℃まで増えられる', '', '100℃をこえて すめない'] },
    { k: 'arch', n: '深海の微生物', ok: 122, max: 122, why: ['高い水圧で122℃まで', '', ''] },
  ];
  const lifeStat = (L, t) => t <= L.ok + 1e-9 ? 'ok' : t <= L.max + 1e-9 ? 'warn' : 'no';
  const STAT_T = { ok: 'すめる', warn: 'くるしい', no: 'すめない' };
  function human(t) {
    if (t < 37) return { lv: 0, n: '体温より低い', s: '泳げる', d: '海に入ると、体の熱が少しずつうばわれます。泳ぐことができます。', face: t < 30 ? '😄' : '🙂' };
    if (t <= 41) return { lv: 1, n: 'お風呂くらい', s: '長く入らない', d: 'お風呂は「41℃以下・10分まで」がめやす。泳ぎつづけると体に熱がこもります。', face: '😌' };
    if (t < 44) return { lv: 2, n: '熱いお風呂', s: '危ない', d: '42℃に10分つかると、体温が38℃近くまで上がるといわれます。', face: '😅' };
    if (t < 46) return { lv: 3, n: '低温やけど', s: '3〜4時間で', d: '44℃に3〜4時間ふれていると、低温やけどになるといわれます。', face: '😣' };
    if (t < 50) return { lv: 4, n: 'やけど注意', s: '30分〜1時間で', d: '46℃なら30分〜1時間で、低温やけどになるといわれます。', face: '🥵' };
    if (t < 60) return { lv: 5, n: 'すぐやけど', s: '2〜3分で', d: '50℃なら2〜3分でやけどになるといわれます。', face: '🥵' };
    if (t < T_BOIL - 1e-6) return { lv: 6, n: 'さわれない', s: 'すぐにやけど', d: 'もっと短い時間でやけどします（めやす）。海には近づけません。', face: '😱' };
    return { lv: 7, n: '沸とう', s: '近づけない', d: '海がぐつぐつにえたっています。湯気（水蒸気）でもやけどします。', face: '😱' };
  }
  function calc(t) {
    t = clamp(+t, T_NOW, T_MAX);
    const h = human(t), life = LIFE.map(L => ({ k: L.k, name: L.n, status: lifeStat(L, t), statusText: STAT_T[lifeStat(L, t)], okUpTo: L.ok, limit: L.max }));
    const k = wetK(t);
    return {
      T: +t.toFixed(2), boilC: +T_BOIL.toFixed(2), boiling: t >= T_BOIL - 1e-6, psatKPa: +(psat(t) * 1000).toFixed(2), vaporRatio: +vap(t).toFixed(2),
      vaporPctPerC: +((psat(t + .5) / psat(t - .5) - 1) * 100).toFixed(1),
      human: { level: h.lv, title: h.n, text: h.d }, life, liveCount: life.filter(x => x.status !== 'no').length,
      earth: { feedback: +k.toFixed(3), text: earthText(k), venusC: Math.round(VENUS_C) },
      scene: { steam: +k.toFixed(3), fog: +sm((k - .15) / .85).toFixed(3), rain: +clamp((k - .35) / .65, 0, 1).toFixed(3), boil: +clamp((t - 85) / (T_BOIL - 85), 0, 1).toFixed(3) },
    };
  }
  function earthText(k) {
    if (k < .08) return '今の地球。水蒸気は熱を吸いこみますが、熱の一部は宇宙へにげて、つりあっています。';
    if (k < .4) return '海から水蒸気がふえ、宇宙へにげる熱が少しへりました。地球は今より暑くなっていきます。';
    if (k < .8) return '水蒸気がとても多くなり、熱がにげにくい→もっと暑い→もっと水蒸気、のくり返しが強くなっています。';
    return '「暴走温室効果」のイメージ。くり返しが止まらなくなると、金星（地表 約' + Math.round(VENUS_C) + '℃）のような星に近づきます。';
  }

  // ---------- 状態 ----------
  const st = { T: T_NOW, Td: T_NOW, play: false, rate: 1, depth: 1000, depthD: 1000 };
  let TT = 0;
  const f1 = v => v < 10 ? v.toFixed(1) : v < 100 ? v.toFixed(0) : Math.round(v).toLocaleString('ja-JP');
  const tFromS = v => T_NOW + (T_MAX - T_NOW) * v / 1000, sFromT = t => Math.round((t - T_NOW) / (T_MAX - T_NOW) * 1000);
  const tTxt = t => (Math.abs(t - T_NOW) < .05 ? '約21℃（今の海）' : (t >= 99.95 ? '100' : t.toFixed(t < 99.5 ? 0 : 1)) + '℃');

  // ---------- キャンバス ----------
  function fit(c) {
    const w = c.clientWidth || 600, h = c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1);
    const pw = Math.round(w * d), ph = Math.round(h * d);
    if (c.width !== pw || c.height !== ph) { c.width = pw; c.height = ph; }
    const x = c.getContext('2d'); x.setTransform(d, 0, 0, d, 0, 0); return [w, h, x];
  }
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';
  const EFONT = '"Apple Color Emoji","Segoe UI Emoji","Noto Color Emoji",sans-serif';
  function pill(c, W, Hh, text, x, y, align, col, size, bg) {
    size = size || 12; c.font = `700 ${size}px ${FONT}`; c.textBaseline = 'middle';
    const tw = c.measureText(text).width, w = tw + 14, hh = size + 10;
    const x0 = clamp(align === 'c' ? x - w / 2 : align === 'r' ? x - w : x, 3, Math.max(3, W - w - 3)), y0 = clamp(y - hh / 2, 3, Hh - hh - 3);
    c.fillStyle = bg || 'rgba(15,23,42,.72)'; c.beginPath(); c.roundRect ? c.roundRect(x0, y0, w, hh, hh / 2) : c.rect(x0, y0, w, hh); c.fill();
    c.fillStyle = col || '#f8fafc'; c.textAlign = 'left'; c.fillText(text, x0 + 7, y0 + hh / 2 + .5);
    return { x: x0, y: y0, w, h: hh };
  }
  function emoji(c, e, x, y, size, flip) { c.save(); c.translate(x, y); if (flip) c.scale(-1, 1); c.font = `${size}px ${EFONT}`; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText(e, 0, 0); c.restore(); }
  function mix(a, b, t) { t = clamp(t, 0, 1); const p = s => [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16)]; const A = p(a), B = p(b); return `rgb(${Math.round(lerp(A[0], B[0], t))},${Math.round(lerp(A[1], B[1], t))},${Math.round(lerp(A[2], B[2], t))})`; }
  function keys(list, t) { t = clamp(t, 0, 1); const n = list.length - 1, i = Math.min(n - 1, Math.floor(t * n)); return mix(list[i], list[i + 1], t * n - i); }
  // やわらかい丸（湯気・雲・霧用のスプライト）
  const PUFF = document.createElement('canvas'); PUFF.width = PUFF.height = 64;
  { const p = PUFF.getContext('2d'), g = p.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(.5, 'rgba(255,255,255,.55)'); g.addColorStop(1, 'rgba(255,255,255,0)'); p.fillStyle = g; p.fillRect(0, 0, 64, 64); }
  const SMOKE = document.createElement('canvas'); SMOKE.width = SMOKE.height = 64;
  { const p = SMOKE.getContext('2d'), g = p.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(150,150,160,1)'); g.addColorStop(.55, 'rgba(110,112,124,.5)'); g.addColorStop(1, 'rgba(90,92,104,0)'); p.fillStyle = g; p.fillRect(0, 0, 64, 64); }

  // ---------- 生きものの絵 ----------
  function drawFish(c, x, y, s, dir, col, ph) {
    c.save(); c.translate(x, y); c.scale(dir, 1);
    const wag = Math.sin(ph) * .35;
    c.fillStyle = col; c.beginPath(); c.ellipse(0, 0, s, s * .5, 0, 0, 6.3); c.fill();
    c.beginPath(); c.moveTo(-s * .8, 0); c.lineTo(-s * 1.5, -s * (.5 + wag)); c.lineTo(-s * 1.5, s * (.5 - wag)); c.closePath(); c.fill();
    c.fillStyle = 'rgba(255,255,255,.35)'; c.beginPath(); c.ellipse(s * .1, -s * .15, s * .5, s * .14, 0, 0, 6.3); c.fill();
    c.fillStyle = '#0f172a'; c.beginPath(); c.arc(s * .55, -s * .1, Math.max(1.2, s * .1), 0, 6.3); c.fill();
    c.restore();
  }
  function drawCoral(c, x, y, s, bleach, seed) {
    const r = rng(seed), col = mix('#fb7185', '#f8fafc', bleach), col2 = mix('#f97316', '#e2e8f0', bleach);
    c.save(); c.lineCap = 'round';
    function br(x0, y0, a, len, w, d) {
      const x1 = x0 + Math.cos(a) * len, y1 = y0 + Math.sin(a) * len;
      c.strokeStyle = d % 2 ? col2 : col; c.lineWidth = w; c.beginPath(); c.moveTo(x0, y0); c.lineTo(x1, y1); c.stroke();
      if (d < 4) { br(x1, y1, a - .35 - r() * .3, len * .72, w * .72, d + 1); br(x1, y1, a + .35 + r() * .3, len * .72, w * .72, d + 1); }
      else { c.fillStyle = col; c.beginPath(); c.arc(x1, y1, w * .9, 0, 6.3); c.fill(); }
    }
    br(x, y, -Math.PI / 2 + (r() - .5) * .3, s, s * .22, 0);
    c.restore();
  }
  function drawMicrobe(c, x, y, s, k, ph) {
    c.save(); c.translate(x, y); c.rotate(ph * .3);
    if (k === 'euk') { c.fillStyle = '#4ade80'; c.beginPath(); c.arc(0, 0, s * .55, 0, 6.3); c.fill(); c.fillStyle = '#166534'; c.beginPath(); c.arc(s * .12, -s * .05, s * .2, 0, 6.3); c.fill(); }
    else if (k === 'bact') { c.fillStyle = '#facc15'; c.beginPath(); c.roundRect ? c.roundRect(-s * .7, -s * .28, s * 1.4, s * .56, s * .28) : c.rect(-s * .7, -s * .28, s * 1.4, s * .56); c.fill(); c.strokeStyle = '#a16207'; c.lineWidth = 1.2; c.beginPath(); c.moveTo(s * .7, 0); for (let i = 1; i < 5; i++) c.lineTo(s * .7 + i * s * .15, Math.sin(ph * 4 + i) * s * .15); c.stroke(); }
    else { c.fillStyle = '#fb923c'; c.beginPath(); for (let i = 0; i < 16; i++) { const a = i / 16 * 6.283, rr = i % 2 ? s * .4 : s * .6; c.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); } c.closePath(); c.fill(); c.fillStyle = '#7c2d12'; c.beginPath(); c.arc(0, 0, s * .16, 0, 6.3); c.fill(); }
    c.restore();
  }
  function noMark(c, x, y, r, a) {
    if (a <= .01) return; c.save(); c.globalAlpha = a; c.strokeStyle = '#e11d48'; c.lineWidth = Math.max(2, r * .18);
    c.beginPath(); c.arc(x, y, r, 0, 6.3); c.stroke(); c.beginPath(); c.moveTo(x - r * .7, y - r * .7); c.lineTo(x + r * .7, y + r * .7); c.stroke(); c.restore();
  }

  // ---------- ② 生きもの ----------
  const lc = $('unLife'), Lvis = LIFE.map(() => ({ a: 1, mk: 0 }));
  let lifeH = 0;
  function drawLife(dt) {
    const w0 = lc.clientWidth || 600, nar = w0 < 560, rowH = nar ? 70 : 54, top = 30, hh = top + rowH * LIFE.length + 8;
    if (Math.abs(lifeH - hh) > 1) { lc.style.height = hh + 'px'; lifeH = hh; }
    const [w, h, c] = fit(lc); const t = st.Td;
    c.clearRect(0, 0, w, h);
    const bx0 = nar ? 46 : 210, bx1 = w - (nar ? 12 : 104), TMAXB = 130, X = v => bx0 + (bx1 - bx0) * clamp(v, 0, TMAXB) / TMAXB;
    // めもり
    c.font = `700 11px ${FONT}`; c.fillStyle = '#64748b'; c.textAlign = 'center'; c.textBaseline = 'middle';
    for (let v = 0; v <= 120; v += nar ? 40 : 20) { c.fillText(v + '℃', X(v), 14); c.strokeStyle = 'rgba(148,163,184,.25)'; c.lineWidth = 1; c.beginPath(); c.moveTo(X(v), 22); c.lineTo(X(v), h - 6); c.stroke(); }
    LIFE.forEach((L, i) => {
      const y0 = top + i * rowH, st0 = lifeStat(L, t), V = Lvis[i];
      V.a += ((st0 === 'no' ? .25 : 1) - V.a) * (1 - Math.exp(-(dt || .016) * 4)); V.mk += ((st0 === 'no' ? 1 : 0) - V.mk) * (1 - Math.exp(-(dt || .016) * 4));
      const by = nar ? y0 + 42 : y0 + rowH / 2, bh = 12;
      // 絵
      const ix = nar ? 20 : 22, iy = nar ? y0 + 16 : by, ph = TT * 2 + i;
      c.save(); c.globalAlpha = V.a;
      if (L.k === 'coral') drawCoral(c, ix, iy + 11, 14, clamp((t - 29) / 8, 0, 1), 3);
      else if (L.k === 'fish') drawFish(c, ix + 2 + Math.sin(ph) * 2, iy, 9, 1, '#38bdf8', ph * 3);
      else drawMicrobe(c, ix, iy, 16, L.k, ph);
      c.restore(); noMark(c, ix, iy, 12, V.mk * .9);
      c.font = `800 ${nar ? 13 : 13.5}px ${FONT}`; c.textAlign = 'left'; c.fillStyle = '#0f172a';
      c.fillText(L.n, nar ? 40 : 44, nar ? y0 + 16 : by - 7);
      c.font = `600 11px ${FONT}`; c.fillStyle = '#64748b';
      const why = L.why[st0 === 'ok' ? 0 : st0 === 'warn' ? 1 : 2] || L.why[0];
      if (!nar) c.fillText(why, 44, by + 10);
      // 帯
      c.fillStyle = '#fecaca'; c.fillRect(bx0, by - bh / 2, bx1 - bx0, bh);
      c.fillStyle = '#86efac'; c.fillRect(X(0), by - bh / 2, X(L.ok) - X(0), bh);
      if (L.max > L.ok) { c.fillStyle = '#fde68a'; c.fillRect(X(L.ok), by - bh / 2, X(L.max) - X(L.ok), bh); }
      c.fillStyle = '#334155'; c.font = `700 10.5px ${FONT}`; c.textAlign = 'center';
      const okLab = (L.k === 'euk' ? '約' : '') + (L.ok === T_TROP && L.k === 'fish' ? '30' : L.ok) + '℃';
      c.fillText(okLab, clamp(X(L.ok), bx0 + 14, bx1 - 14), nar ? by + bh / 2 + 8 : by - bh / 2 - 7);
      // ステータス
      const bc = st0 === 'ok' ? '#16a34a' : st0 === 'warn' ? '#d97706' : '#e11d48';
      const tx = STAT_T[st0]; c.font = `800 12px ${FONT}`; const tw = c.measureText(tx).width + 16;
      const sx = nar ? w - tw - 8 : w - tw - 10, sy = nar ? y0 + 6 : by - 11;
      c.fillStyle = bc; c.beginPath(); c.roundRect ? c.roundRect(sx, sy, tw, 22, 11) : c.rect(sx, sy, tw, 22); c.fill();
      c.fillStyle = '#fff'; c.textAlign = 'center'; c.fillText(tx, sx + tw / 2, sy + 11.5);
    });
    // いまの水温の線
    const mx = X(t); c.strokeStyle = '#e11d48'; c.lineWidth = 2.5; c.setLineDash([5, 4]); c.lineDashOffset = -TT * 20;
    c.beginPath(); c.moveTo(mx, 24); c.lineTo(mx, h - 6); c.stroke(); c.setLineDash([]);
    c.fillStyle = '#e11d48'; c.beginPath(); c.moveTo(mx - 6, 22); c.lineTo(mx + 6, 22); c.lineTo(mx, 30); c.closePath(); c.fill();
  }

  // ---------- ③ 人のメーター ----------
  const hc = $('unHuman'), GA = [{ a: 0 }, { a: 0 }, { a: 0 }];
  function gauge(c, cx, cy, r, frac, zones, title, val, G, dt, shake) {
    const a0 = Math.PI * .85, a1 = Math.PI * 2.15, tgt = a0 + (a1 - a0) * clamp(frac, 0, 1);
    G.a = G.a ? G.a + (tgt - G.a) * (1 - Math.exp(-(dt || .016) * 5)) : tgt;
    zones.forEach(([f0, f1, col]) => { c.strokeStyle = col; c.lineWidth = r * .2; c.beginPath(); c.arc(cx, cy, r, a0 + (a1 - a0) * f0, a0 + (a1 - a0) * f1); c.stroke(); });
    c.strokeStyle = 'rgba(255,255,255,.5)'; c.lineWidth = 1;
    for (let i = 0; i <= 10; i++) { const a = a0 + (a1 - a0) * i / 10; c.beginPath(); c.moveTo(cx + Math.cos(a) * r * .72, cy + Math.sin(a) * r * .72); c.lineTo(cx + Math.cos(a) * r * .82, cy + Math.sin(a) * r * .82); c.stroke(); }
    const a = G.a + (shake ? Math.sin(TT * 40) * .03 : 0);
    c.strokeStyle = '#f8fafc'; c.lineWidth = 3; c.lineCap = 'round'; c.beginPath(); c.moveTo(cx - Math.cos(a) * r * .12, cy - Math.sin(a) * r * .12); c.lineTo(cx + Math.cos(a) * r * .86, cy + Math.sin(a) * r * .86); c.stroke();
    c.fillStyle = '#e11d48'; c.beginPath(); c.arc(cx, cy, r * .1, 0, 6.3); c.fill();
    c.textAlign = 'center'; c.textBaseline = 'middle';
    c.fillStyle = '#fff'; c.font = `800 ${clamp(r * .27, 12, 20)}px ${FONT}`; c.fillText(val, cx, cy + r * .48);
    c.fillStyle = '#cbd5e1'; c.font = `700 ${clamp(r * .22, 11, 14)}px ${FONT}`; c.fillText(title, cx, cy + r * .9);
  }
  function drawHuman(dt) {
    const [w, h, c] = fit(hc); const t = st.Td, H0 = human(t);
    c.fillStyle = '#0f172a'; c.fillRect(0, 0, w, h);
    const r = Math.min(w / 3 * .37, h * .38), cy = h * .46;
    gauge(c, w / 6, cy, r, (t - 20) / 40, [[0, 17 / 40, '#38bdf8'], [17 / 40, 21 / 40, '#22c55e'], [21 / 40, 24 / 40, '#f59e0b'], [24 / 40, 1, '#ef4444']], '🛁 お風呂', (t >= 99.95 ? '100' : t.toFixed(0)) + '℃', GA[0], dt, t > 60);
    gauge(c, w / 2, cy, r, H0.lv / 7, [[0, 2 / 7, '#22c55e'], [2 / 7, 3 / 7, '#f59e0b'], [3 / 7, 5 / 7, '#f97316'], [5 / 7, 1, '#ef4444']], '🔥 やけど危険', H0.n, GA[1], dt, H0.lv >= 6);
    const vf = Math.log(vap(t)) / Math.log(50);
    gauge(c, w * 5 / 6, cy, r, vf, [[0, .3, '#7dd3fc'], [.3, .65, '#a5b4fc'], [.65, 1, '#f0abfc']], '💨 水蒸気', '×' + f1(vap(t)), GA[2], dt, false);
    // 湯気（メーターの上）
    if (t > 40) { c.globalAlpha = .25; for (let i = 0; i < 5; i++) { const x = w / 6 + Math.sin(TT * 1.3 + i * 2) * r * .5, y = cy - r * .6 - ((TT * 18 + i * 13) % 40); c.drawImage(PUFF, x - 10, y - 10, 20, 20); } c.globalAlpha = 1; }
    $('cBath').textContent = t <= 41 ? (t < 37 ? '体温（約37℃）より低い水。お風呂としてはぬるめです。' : 'お風呂くらい。お風呂は「41℃以下・10分まで」がめやすです（政府広報）。') : t < 44 ? '熱いお風呂。42℃に10分つかると、体温が38℃近くまで上がるといわれます。' : 'お風呂にはとても入れない熱さです。';
    $('cBurn').textContent = H0.d;
    $('cVap').textContent = `空気がふくめる水蒸気は、今の海の約${f1(vap(t))}倍。波打ちぎわのぬれた砂も、海とほぼ同じ${f1(t)}℃（単純化）。`;
  }

  // ---------- ⑤ 深さと沸点 ----------
  const dc = $('unDeep'); const PLUME = []; const DBUB = []; let plAcc = 0;
  const DMAX = 3000, TMAXD = 420;
  function deepGeom(w, h) { const nar = w < 520, L = nar ? 44 : 56, Rr = 12, T0 = 34, B = 12; return { L, Rr, T0, B, X: v => L + (w - L - Rr) * clamp(v, 0, TMAXD) / TMAXD, Y: d => T0 + (h - T0 - B) * clamp(d, 0, DMAX) / DMAX, nar }; }
  function drawDeep(dt) {
    const [w, h, c] = fit(dc); dt = dt || .016; const G = deepGeom(w, h), { X, Y } = G, t = st.Td;
    st.depthD += (st.depth - st.depthD) * (1 - Math.exp(-dt * 6));
    // 海の色
    const bg = c.createLinearGradient(0, Y(0), 0, Y(DMAX)); bg.addColorStop(0, '#1d6fb8'); bg.addColorStop(.25, '#0e3f73'); bg.addColorStop(1, '#03122b');
    c.fillStyle = '#bfe6ff'; c.fillRect(0, 0, w, Y(0)); c.fillStyle = bg; c.fillRect(0, Y(0), w, h - Y(0));
    // 沸とうする領域
    c.fillStyle = 'rgba(251,146,60,.16)'; c.beginPath(); c.moveTo(X(TMAXD), Y(0));
    for (let d = 0; d <= D_CRIT; d += 10) c.lineTo(X(boilAt(d)), Y(d));
    c.lineTo(X(TCRIT), Y(D_CRIT)); c.lineTo(X(TMAXD), Y(D_CRIT)); c.closePath(); c.fill();
    // 超臨界
    c.fillStyle = 'rgba(167,139,250,.12)'; c.fillRect(X(TCRIT), Y(D_CRIT), X(TMAXD) - X(TCRIT), Y(DMAX) - Y(D_CRIT));
    c.strokeStyle = 'rgba(196,181,253,.7)'; c.setLineDash([4, 4]); c.lineWidth = 1.2; c.beginPath(); c.moveTo(X(0), Y(D_CRIT)); c.lineTo(X(TMAXD), Y(D_CRIT)); c.stroke(); c.setLineDash([]);
    // めもり
    c.font = `700 11px ${FONT}`; c.textBaseline = 'middle'; c.fillStyle = '#334155'; c.textAlign = 'center';
    for (let v = 0; v <= 400; v += 100) { c.fillText(v + '℃', clamp(X(v), 16, w - 20), 12); }
    c.fillText('温度 →', X(TMAXD * .5) + (G.nar ? 0 : 0), 26 - 2 > 0 ? 25 : 25);
    c.textAlign = 'right'; c.fillStyle = '#e2e8f0';
    for (let d = 0; d <= DMAX; d += 500) { c.fillText(d === 0 ? '海面' : d + 'm', G.L - 5, clamp(Y(d), Y(0) + 7, h - 8)); c.strokeStyle = 'rgba(148,163,184,.18)'; c.lineWidth = 1; c.beginPath(); c.moveTo(G.L, Y(d)); c.lineTo(w - G.Rr, Y(d)); c.stroke(); }
    for (let v = 100; v <= 400; v += 100) { c.strokeStyle = 'rgba(148,163,184,.14)'; c.beginPath(); c.moveTo(X(v), Y(0)); c.lineTo(X(v), h - G.B); c.stroke(); }
    // ふつうの海の温度（めやす）
    c.strokeStyle = '#7dd3fc'; c.lineWidth = 2.5; c.beginPath();
    for (let d = 0; d <= DMAX; d += 20) { const v = d < 200 ? lerp(T_NOW, 12, d / 200) : d < 1000 ? lerp(12, T_DEEP, (d - 200) / 800) : T_DEEP - (d - 1000) / 2000 * 1.5; d ? c.lineTo(X(v), Y(d)) : c.moveTo(X(v), Y(d)); }
    c.stroke();
    // 沸点の線
    c.strokeStyle = '#fb923c'; c.lineWidth = 3; c.setLineDash([12, 6]); c.lineDashOffset = -TT * 30; c.beginPath();
    for (let d = 0; d <= D_CRIT; d += 10) { const v = boilAt(d); d ? c.lineTo(X(v), Y(d)) : c.moveTo(X(v), Y(d)); }
    c.lineTo(X(TCRIT), Y(D_CRIT)); c.stroke(); c.setLineDash([]);
    c.fillStyle = '#c4b5fd'; c.beginPath(); c.arc(X(TCRIT), Y(D_CRIT), 5 + Math.sin(TT * 3), 0, 6.3); c.fill();
    // ①の水温の線
    const xs = X(t); c.strokeStyle = '#f43f5e'; c.lineWidth = 2; c.setLineDash([3, 4]); c.beginPath(); c.moveTo(xs, Y(0)); c.lineTo(xs, h - G.B); c.stroke(); c.setLineDash([]);
    // 沸とうのあわ（①の水温が沸点をこえる深さまで）
    let dBoil = 0; if (t >= T_BOIL - .05) { for (let d = 0; d <= D_CRIT; d += 1) { if (boilAt(d) > t) { dBoil = d; break; } } }
    if (dBoil > 0) { plAcc += dt * 40; while (plAcc > 1) { plAcc -= 1; DBUB.push({ x: xs + (R() - .5) * 30, y: Y(dBoil * R()), r: 1 + R() * 2, v: 20 + R() * 30 }); } }
    for (let i = DBUB.length - 1; i >= 0; i--) { const b = DBUB[i]; b.y -= b.v * dt; b.r += dt; if (b.y < Y(0) || DBUB.length > 120) DBUB.splice(i, 1); }
    c.strokeStyle = 'rgba(255,255,255,.8)'; c.lineWidth = 1; for (const b of DBUB) { c.beginPath(); c.arc(b.x, b.y, b.r, 0, 6.3); c.stroke(); }
    // 海底と熱水噴出孔
    const fy = Y(VENT_D);
    c.fillStyle = '#292524'; c.beginPath(); c.moveTo(G.L, h); c.lineTo(G.L, fy + 18);
    for (let x = G.L; x <= w; x += 20) c.lineTo(x, fy + 14 + Math.sin(x * .07) * 5); c.lineTo(w, h); c.closePath(); c.fill();
    const vx = X(VENT_C), cw = 16;
    c.fillStyle = '#44403c'; c.beginPath(); c.moveTo(vx - cw, fy + 18); c.lineTo(vx - 5, fy - 14); c.lineTo(vx + 5, fy - 14); c.lineTo(vx + cw, fy + 18); c.closePath(); c.fill();
    c.fillStyle = 'rgba(251,146,60,.8)'; c.beginPath(); c.ellipse(vx, fy - 14, 5, 2.5, 0, 0, 6.3); c.fill();
    if (PLUME.length < 90 && R() < dt * 40) PLUME.push({ x: vx + (R() - .5) * 4, y: fy - 14, vx: (R() - .5) * 8, vy: -(40 + R() * 25), s: 5, life: 0, max: 3 + R() * 1.8 });
    for (let i = PLUME.length - 1; i >= 0; i--) { const p = PLUME[i]; p.life += dt; p.x += p.vx * dt + Math.sin(TT * 2 + i) * .2; p.y += p.vy * dt; p.vy *= (1 - dt * .3); p.s += dt * 15; if (p.life > p.max) PLUME.splice(i, 1); }
    for (const p of PLUME) { c.globalAlpha = Math.sin(Math.PI * p.life / p.max) * .75; c.drawImage(SMOKE, p.x - p.s, p.y - p.s, p.s * 2, p.s * 2); }
    c.globalAlpha = 1;
    // しらべる深さ
    const dd = st.depthD, yy = Y(dd), b = boilAt(dd);
    c.strokeStyle = 'rgba(253,224,71,.9)'; c.lineWidth = 1.5; c.beginPath(); c.moveTo(G.L, yy); c.lineTo(w - G.Rr, yy); c.stroke();
    if (b != null) { c.fillStyle = '#fde047'; c.beginPath(); c.arc(X(b), yy, 6 + Math.sin(TT * 5) * 1.5, 0, 6.3); c.fill(); }
    emoji(c, '🤿', G.L + 16 + Math.sin(TT * 2) * 3, yy, 18, true);
    // ラベル
    const nar = G.nar;
    pill(c, w, h, nar ? 'これより右で沸とう' : '線より右の温度だと 沸とうする', X(boilAt(300)) + 8, Y(300), 'l', '#fed7aa', 11);
    pill(c, w, h, nar ? `約${Math.round(D_CRIT)}mより深い：超臨界` : `約${Math.round(D_CRIT)}mより深いと、沸とうという境目がない（超臨界）`, w - G.Rr - 2, Y(D_CRIT) - 14, 'r', '#ddd6fe', 11);
    pill(c, w, h, nar ? '熱水噴出孔 約371℃〜' : '熱水噴出孔：700°F（約371℃）をこえても沸とうしない', w - G.Rr - 2, fy + 40, 'r', '#fde68a', 11);
    pill(c, w, h, nar ? 'ふつうの海' : 'ふつうの海の水温（めやす）', X(T_DEEP) + 8, Y(DMAX * .62), 'l', '#bae6fd', 11);
    const lbl = b == null ? `深さ${Math.round(dd)}m：超臨界` : `深さ${Math.round(dd)}m：沸点 約${Math.round(b)}℃`;
    pill(c, w, h, lbl, b == null ? G.L + 34 : clamp(X(b) + 12, G.L + 34, w), yy - 16, 'l', '#fef08a', 11.5);
    if (dBoil > 0) pill(c, w, h, '海面だけ沸とう', xs + 6, Y(0) + 14, 'l', '#fecdd3', 11);
  }

  // ---------- 文字の表示 ----------
  let lastKey = '';
  function updateText() {
    const t = st.Td, C = calc(t), H0 = human(t), key = t.toFixed(1) + '|' + Math.round(st.depth) + '|' + st.play;
    if (key === lastKey) return; lastKey = key;
    $('unTV').textContent = tTxt(t);
    $('sT').textContent = tTxt(t); $('sTs').textContent = t >= T_BOIL - .05 ? '海面で沸とうする温度' : `沸とうまで あと${Math.max(0, T_BOIL - t).toFixed(0)}℃`;
    $('sV').textContent = `約${f1(C.vaporRatio)}倍`;
    $('sH').textContent = H0.face + ' ' + H0.n; $('sHs').textContent = H0.s;
    $('sL').textContent = `${C.liveCount}／5`;
    const dead = C.life.filter(x => x.status === 'no').map(x => x.name), warn = C.life.filter(x => x.status === 'warn').map(x => x.name);
    $('unNote').textContent = t < 25 ? '今の海に近い温度です。スライダーを右に動かすか「▶ 温度を上げていく」をおしてみましょう。'
      : (dead.length ? `${dead.join('・')}は、すめなくなりました。` : warn.length ? `${warn.join('・')}が、くるしくなってきました。` : '') + (C.scene.rain > .05 ? ' 湯気から雲ができ、雨がふりはじめています。' : C.scene.steam > .15 ? ' 海から湯気がふえてきました。' : '');
    $('unEarthNote').textContent = C.earth.text;
    const d = st.depth, p = depthP(d), b = boilAt(d);
    $('unDV').textContent = d === 0 ? '海面（0m）' : `${d.toLocaleString('ja-JP')}m`;
    $('dP').textContent = `約${f1(p / P0)}気圧`; $('dPs').textContent = `${p.toFixed(2)}MPa`;
    $('dB').textContent = b == null ? '境目なし' : `約${Math.round(b)}℃`; $('dBs').textContent = b == null ? `${PC}MPaより大きい＝超臨界` : (d < 1 ? '海面は約100℃' : `海面より${Math.round(b - T_BOIL)}℃高い`);
    $('dS').textContent = b == null ? '沸とうしない' : t >= b - .05 ? '沸とうする' : '沸とうしない';
    $('dSs').textContent = b == null ? '超臨界の深さ' : `${f1(t)}℃ ${t >= b - .05 ? '≧' : '＜'} 沸点 約${Math.round(b)}℃`;
    const pb = $('unPlay'); pb.textContent = st.play ? '⏸ 一時停止' : (t >= T_MAX - .01 ? '▶ もう一度 上げていく' : '▶ 温度を上げていく');
    document.querySelectorAll('#unPre button').forEach(bt => bt.classList.toggle('on', Math.abs(+bt.dataset.t - st.T) < .05));
    $('unEnd').innerHTML = `🌏 <b>本当の海は、海面の平均で約21℃</b>（2024年の平均 ${T_NOW}℃）、深い海は約4℃です。いちばん温かい熱帯の海でも約30℃。海が熱湯になることはありませんが、少し温度が上がるだけでもサンゴが白化したり、雨がふえたりします。<b>今の海の温度は、地球の天気と生きものを守る大事なカギ</b>です。`;
  }

  // ---------- 動き ----------
  function sim(dt) {
    TT += dt;
    if (st.play) { st.T = Math.min(T_MAX, st.T + dt * 4.2 * st.rate); if (st.T >= T_MAX) st.play = false; $('unT').value = sFromT(st.T); }
    st.Td += (st.T - st.Td) * (1 - Math.exp(-dt * 3.5)); if (Math.abs(st.T - st.Td) < .005) st.Td = st.T;
  }
  const VIS = { unLife: true, unHuman: true, unDeep: true };
  if ('IntersectionObserver' in window) { const io = new IntersectionObserver(es => es.forEach(e => VIS[e.target.id] = e.isIntersecting), { rootMargin: '80px' }); Object.keys(VIS).forEach(id => io.observe($(id))); }
  function drawAll(dt, force) {
    if (force || VIS.unLife) drawLife(dt);
    if (force || VIS.unHuman) drawHuman(dt);
    if (force || VIS.unDeep) drawDeep(dt);
    updateText();
  }
  const frame = dt => { if (dt) sim(dt); drawAll(dt || .016, false); };   // 3Dの1コマごとに呼ばれる

  // ---------- 操作 ----------
  function setT(t) { st.T = clamp(+t, T_NOW, T_MAX); $('unT').value = sFromT(st.T); }
  function play() { if (st.play) { st.play = false; return; } if (st.T >= T_MAX - .01) { setT(T_NOW); st.Td = T_NOW; } st.play = true; }
  const PRE = [['今の海', T_NOW], ['30℃', 30], ['40℃', 40], ['60℃', 60], ['80℃', 80], ['100℃', 100]];
  $('unPre').innerHTML = '<span class="un-lab">水温</span>' + PRE.map(([n, t]) => `<button type="button" data-t="${t}">${n}</button>`).join('');
  $('unPre').addEventListener('click', e => { const b = e.target.closest('button'); if (b) { st.play = false; setT(+b.dataset.t); } });
  $('unT').addEventListener('input', e => { st.play = false; setT(tFromS(+e.target.value)); });
  $('unPlay').addEventListener('click', play);
  $('unReset').addEventListener('click', () => { st.play = false; setT(T_NOW); });
  const DPRE = { crit: Math.round(D_CRIT), vent: VENT_D };
  function setDepth(d) { st.depth = clamp(Math.round(+d), 0, DMAX); $('unD').value = st.depth; }
  $('unD').addEventListener('input', e => setDepth(+e.target.value));
  $('unDP').addEventListener('click', e => { const b = e.target.closest('button'); if (b) setDepth(DPRE[b.dataset.d] != null ? DPRE[b.dataset.d] : +b.dataset.d); });
  // 深さのグラフをなぞる
  dc.addEventListener('pointerdown', e => { const r = dc.getBoundingClientRect(), G = deepGeom(r.width, r.height), y = e.clientY - r.top; if (e.pointerType === 'mouse' || true) setDepth((y - G.T0) / (r.height - G.T0 - G.B) * DMAX); });

  // ---------- シェア ----------
  function shareText() {
    const t = st.Td, C = calc(t), H0 = human(t);
    if (t < 25) return '🌊 本当の海は平均約21℃。海が熱湯だったら、空・生きもの・人・地球はどうなる？ シミュレーターで100℃まで上げてみよう！';
    return `🌊 海が${tTxt(t)}だったら…水蒸気は今の約${f1(C.vaporRatio)}倍、人は「${H0.n}」、生きものは5種類中${C.liveCount}種類しかすめない！ 深い海では100℃でも沸とうしないって知ってた？`;
  }
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  // ---------- はじめる ----------
  setT(T_NOW); setDepth(1000); st.depthD = 1000; drawAll(.016, true);
  const scene = t => calc(t).scene;
  Object.defineProperties(g, Object.getOwnPropertyDescriptors({ st, K: { T_NOW, T_MAX, T_BOIL, D_CRIT, VENT_C, VENT_D, VENUS_C, DMAX, LIFE, STAT_T }, vap, wetK, human, calc, scene, lifeStat, boilAt, depthP, tTxt, f1, setT, setDepth, play, frame, shareText }));
  window.__t = {
    calc,
    step(sec) { const n = Math.max(1, Math.round(sec * 30)); for (let i = 0; i < n; i++) sim(sec / n); drawAll(sec / n, true); },
    set(o) {
      o = o || {};
      if (o.T != null) { st.play = false; setT(+o.T); if (o.instant !== false) st.Td = st.T; }
      if (o.preset != null) { const p = PRE.find(x => x[0] === o.preset || x[1] === +o.preset); if (p) { st.play = false; setT(p[1]); st.Td = st.T; } }
      if (o.play != null) { if (o.play && !st.play) play(); else if (!o.play) st.play = false; }
      if (o.rate != null) st.rate = clamp(+o.rate, .1, 20);
      if (o.depth != null) { setDepth(DPRE[o.depth] != null ? DPRE[o.depth] : +o.depth); st.depthD = st.depth; }
      lastKey = ''; drawAll(.016, true);
    },
    get s() { return { T: st.T, Td: st.Td, play: st.play, rate: st.rate, depth: st.depth, depthP_MPa: depthP(st.depth), boilAtDepth: boilAt(st.depth), critDepth: D_CRIT, time: TT, share: shareText(), calc: calc(st.Td) }; },
  };
})();
