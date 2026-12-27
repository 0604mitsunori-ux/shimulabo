// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_ramen_enbun.py が作る
export const g = {};
(() => {
  const K = {"MOL": 58.5, "HALF": 21, "TBW": 0.6, "AVG": 9.8, "SPOON": 30, "EDEMA": 2.5, "GOALS": [["おとなの男性", 7.5], ["おとなの女性", 6.5], ["10〜11さい", 6.0], ["8〜9さい", 5.0]], "NA": 140, "TA": 1.0, "TW0": 3.0, "TW1": 0.3, "TEND": 72, "H": 0.66, "GAP": 0.13, "FLOW": 1.05, "TSP": 0.62, "NB": 5, "SZ": [0.75, 1, 1.3], "WIN": 180}, KINDS = [{"id": "shoyu", "name": "しょうゆラーメン", "s": 425, "c": 1.4, "n": 0.4, "t": 1.6, "cl": 55, "tp": "base", "nori": 1, "oil": 46, "rgb": "134,58,10", "edge": "78,28,2", "oilc": "255,196,84", "k": 2.7, "ok": 1, "note": "青森県が258品をはかった結果の、まん中の値です。"}, {"id": "miso", "name": "みそラーメン", "s": 445, "c": 1.4, "n": 0.4, "t": 1.6, "cl": 55, "tp": "miso", "nori": 0, "oil": 38, "rgb": "190,116,44", "edge": "120,62,14", "oilc": "255,170,60", "k": 11, "ok": 1, "note": "青森県が205品をはかった結果の、まん中の値です。"}, {"id": "shio", "name": "しおラーメン", "s": 350, "c": 1.94, "n": 1.2, "t": 1.1, "cl": 55, "tp": "shio", "nori": 0, "oil": 40, "rgb": "214,168,74", "edge": "150,104,24", "oilc": "255,236,150", "k": 1.15, "ok": 1, "note": "京都市の計算例（スープ350mLで食塩6.8g）です。"}, {"id": "ton", "name": "とんこつラーメン", "s": 300, "c": 1.4, "n": 0.4, "t": 1.6, "cl": 55, "tp": "ton", "nori": 1, "oil": 34, "rgb": "233,208,170", "edge": "176,138,92", "oilc": "255,246,214", "k": 17, "ok": 0, "note": "<b>仮の値</b>：とんこつのスープをはかった公的な数字が見つからなかったので、青森県の参考値の量（300g）と、しょうゆ・みそのこさを当てはめています。"}, {"id": "tsuke", "name": "つけめん", "s": 200, "c": 3.0, "n": 0.4, "t": 1.6, "cl": 40, "tp": "tsuke", "nori": 0, "oil": 40, "rgb": "112,58,24", "edge": "66,28,6", "oilc": "255,186,84", "k": 14, "ok": 0, "note": "<b>仮の値</b>：つけめんのつけ汁の公的な数字が見つからなかったので、大学の実験の「つけそば」のつゆ（3.00％）のこさを借りています。量200gは設定です。"}], LV = [{"name": "やさしい", "tol": 0.5, "f": 0.4, "kinds": [0, 1], "sizes": [1]}, {"name": "ふつう", "tol": 0.5, "f": 0.7, "kinds": [0, 1, 2], "sizes": [1]}, {"name": "むずかしい", "tol": 0.35, "f": 0.9, "kinds": [0, 1, 2, 3, 4], "sizes": [0, 1, 2]}];
  const $ = id => document.getElementById(id), TAU = Math.PI * 2, PI = Math.PI;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const ease = t => t < 0 ? 0 : t > 1 ? 1 : t * t * (3 - 2 * t);
  const f1 = v => (Math.round(v * 10) / 10).toFixed(1), f2 = v => (Math.round(v * 100) / 100).toFixed(2);
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif', SERIF = '"Hiragino Mincho ProN","Yu Mincho","Noto Serif JP",serif';
  function rng(s) { s >>>= 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  let R0 = Math.random;

  // ================= 計算 =================
  // どんぶりの内がわは「球の一部」。ふちの半径 A=1、深さ H から球の半径 R と、球の中心からふちの面までのきょり E が決まる
  const A = 1, H = K.H, R = (A * A + H * H) / (2 * H), E = R - H;
  const D0 = E + K.GAP;                                   // はじめの水面の深さ（球の中心から）
  const capV = d => { const h = clamp(R - d, 0, 2 * R); return PI * h * h * (3 * R - h) / 3; };   // 球の一部の体積
  const V0 = capV(D0), THMAX = Math.atan2(A, E);          // この角度までかたむけると、ちょうど空になる
  function depth(v) { let a = D0 - 0.02, b = R; for (let i = 0; i < 26; i++) { const m = (a + b) / 2; if (capV(m) > v) a = m; else b = m; } return (a + b) / 2; }
  const lip = th => E * Math.cos(th) + A * Math.sin(th);  // いちばん低いふちの、球の中心からの深さ
  const MM = 1000 / K.MOL;                                // 食塩1gに入っているナトリウム（ミリモル）
  const LPG = MM / K.NA;                                  // 食塩1gに見合う水（L）
  const HL = Math.LN2 / K.HALF;                           // 1時間あたりに出ていく割合

  function parts(k, sz, frac, eat, conc, clg) {                // frac＝飲んだスープの割合（めんが持ち上げた分をのぞく）, eat＝めん・具を食べた割合
    const q = KINDS[k], m = K.SZ[sz], c = (conc || q.c) / 100, S = q.s * m, cl = clg === undefined ? q.cl * m * eat : clg;
    const drunk = Math.min(S - cl, S * frac);
    return { noodle: q.n * m * eat, top: q.t * eat, cling: cl * c, soup: drunk * c, S, clG: cl, drunk, total: q.n * m * eat + q.t * eat + cl * c + drunk * c, all: q.n * m + q.t + S * c, c };
  }
  // 塩と水のモデル：salt＝この1食の食塩(g)。いつもの1食より多い分だけ、余分の塩になる
  function model(salt, o) {
    const dt = 0.05, N = Math.round(K.TEND / dt), TBW = K.TBW * o.kg, usual = K.AVG / 3, next = o.light ? o.goal / 3 : usual;
    const pend = [[0, salt - usual], [12, next - usual], [17, next - usual], [24, next - usual]];
    const tw = o.water ? K.TW1 : K.TW0; let n = 0, w = 0, gut = 0; const W = [], C = [], S = [];
    for (let i = 0; i <= N; i++) {
      const t = i * dt; for (const p of pend) if (Math.abs(t - p[0]) < dt / 2) gut += p[1] * MM;
      const ab = gut * dt / K.TA, out = n * HL * dt; gut -= ab; n += ab - out;
      const want = n / K.NA; w += (want - w) * Math.min(1, dt / tw);
      W.push(w); C.push((n - K.NA * w) / TBW); S.push(n / MM);
    }
    const at = (a, t) => { const x = clamp(t / dt, 0, N), i = Math.min(N - 1, x | 0); return lerp(a[i], a[i + 1], x - i); };
    return { W, C, S, dt, w: t => at(W, t), c: t => at(C, t), s: t => at(S, t), wMax: Math.max(...W), cMax: Math.max(...C), max: salt * LPG, morning: at(W, 12), extra: salt - usual };
  }

  // ================= 状態 =================
  const KEY = 'shimulabo-ramen-enbun-v1';
  let sv = { art: [], best: [0, 0, 0] };
  try { const j = JSON.parse(localStorage.getItem(KEY)); if (j && Array.isArray(j.art) && Array.isArray(j.best)) sv = j; } catch (e) { }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(sv)); } catch (e) { } };
  const NB = K.NB;
  const G = { mode: 'eat', k: 0, sz: 1, conc: 0, v: V0, th: 0, thv: 0, tgt: 0, hold: false, drag: null, clingV: 0, bites: 0, art: 0, done: false, flow: 0, slosh: 0, sloshV: 0, slx: 0, slxV: 0, t: 0, acts: [], shown: 0, touched: false, zoom: 1, reveal: 0, heat: 1, artNew: false };
  const L = { half: false, veg: false, water: false, light: false, kg: 60, goal: 0, other: 0, t: 12, play: false };
  const goalV = () => K.GOALS[L.goal][1];
  const kd = () => KINDS[G.k], conc = () => G.conc || kd().c, soupG = () => kd().s * K.SZ[G.sz], eat = () => G.bites / NB;
  const drunkFrac = () => clamp(1 - G.v / V0 - G.clingV / V0, 0, 1);
  const cur = () => parts(G.k, G.sz, drunkFrac(), eat(), conc(), G.clingV / V0 * soupG());
  const started = () => G.bites > 0 || drunkFrac() > 0.004;

  function pickArt() { const rest = ARTS.map((_, i) => i).filter(i => !sv.art.includes(i)); return rest.length && R0() < 0.7 ? rest[(R0() * rest.length) | 0] : (R0() * ARTS.length) | 0; }
  function newBowl(noMen) {
    Object.assign(G, { v: V0, th: 0, thv: 0, tgt: 0, hold: false, drag: null, clingV: 0, bites: 0, art: pickArt(), done: false, flow: 0, acts: [], shown: 0, reveal: 0, heat: 1, artNew: false });
    if (noMen) { G.bites = NB; G.clingV = 0; }
    seedOil(); G.sloshV = 0.5;
  }

  // ================= 油の輪 =================
  let oil = [];
  function seedOil() { const q = kd(), r = rng((R0() * 1e9) | 0); oil = []; for (let i = 0; i < q.oil; i++) { const a = r() * TAU, d = Math.sqrt(r()) * 0.93; oil.push({ x: Math.cos(a) * d, y: Math.sin(a) * d, vx: 0, vy: 0, r: 0.013 + Math.pow(r(), 2.2) * 0.055, w: 0, p: r() * TAU }); } }
  function stepOil(dt, r) {
    const n = oil.length;
    for (let i = 0; i < n; i++) {
      const p = oil[i]; const X = p.x * r, Y = p.y * r;
      p.vx += (-p.y * 0.05 + G.slxV * 0.5 + Math.sin(G.t * 0.7 + p.p) * 0.02) * dt; p.vy += (p.x * 0.05 + G.sloshV * 0.5 + G.flow * 1.6 + Math.cos(G.t * 0.6 + p.p) * 0.02) * dt;
      for (let j = i + 1; j < n; j++) {
        const q = oil[j]; if (q.r <= 0 || p.r <= 0) continue;
        const dx = q.x * r - X, dy = q.y * r - Y, d = Math.hypot(dx, dy) || 1e-6, gap = d - p.r - q.r;
        if (gap < 0.075) { const f = 0.055 * (1 - Math.max(0, gap) / 0.075) * dt / d; p.vx += dx * f * q.r * 8; p.vy += dy * f * q.r * 8; q.vx -= dx * f * p.r * 8; q.vy -= dy * f * p.r * 8; }
        if (gap < -0.35 * Math.min(p.r, q.r) && Math.hypot(p.r, q.r) < 0.19) {       // くっつく：面積を足す
          const a1 = p.r * p.r, a2 = q.r * q.r, s = a1 + a2; p.x = (p.x * a1 + q.x * a2) / s; p.y = (p.y * a1 + q.y * a2) / s; p.vx = (p.vx * a1 + q.vx * a2) / s; p.vy = (p.vy * a1 + q.vy * a2) / s; p.r = Math.sqrt(s); p.w = 0.32; p.wa = Math.atan2(dy, dx); q.r = 0; G.merged = (G.merged || 0) + 1;
        }
      }
    }
    oil = oil.filter(p => p.r > 0);
    for (const p of oil) { const dm = Math.exp(-dt * 1.3); p.vx *= dm; p.vy *= dm; p.x += p.vx * dt / Math.max(0.2, r); p.y += p.vy * dt / Math.max(0.2, r); p.w *= Math.exp(-dt * 1.7); const d = Math.hypot(p.x, p.y), m = Math.max(0.05, 1 - p.r / Math.max(r, 0.1) * 0.8); if (d > m) { p.x *= m / d; p.y *= m / d; p.vx *= 0.4; p.vy *= 0.4; } }
  }

  // ================= どんぶりの底の絵（すべて自作） =================
  const AI = '#1f4f86', AKA = '#c0392b';
  function ln(c, col, w, pts, close) { c.beginPath(); c.moveTo(pts[0], pts[1]); for (let i = 2; i < pts.length; i += 4) c.quadraticCurveTo(pts[i], pts[i + 1], pts[i + 2], pts[i + 3]); if (close) c.closePath(); c.strokeStyle = col; c.lineWidth = w; c.lineCap = c.lineJoin = 'round'; c.stroke(); }
  const dot = (c, col, x, y, r) => { c.fillStyle = col; c.beginPath(); c.arc(x, y, r, 0, TAU); c.fill(); };
  function word(c, a, b, col) { c.fillStyle = col; c.textAlign = 'center'; c.textBaseline = 'middle'; c.save(); c.scale(0.01, 0.01); c.font = '900 50px ' + SERIF; c.fillText(a, 0, -25); c.fillText(b, 0, 29); c.restore(); }
  const ARTS = [
    { n: 'さかな', d(c) { c.fillStyle = AI; c.beginPath(); c.moveTo(-0.62, 0.02); c.quadraticCurveTo(-0.2, -0.48, 0.3, -0.04); c.quadraticCurveTo(0.44, -0.2, 0.66, -0.34); c.quadraticCurveTo(0.55, 0, 0.66, 0.34); c.quadraticCurveTo(0.44, 0.2, 0.3, 0.06); c.quadraticCurveTo(-0.2, 0.46, -0.62, 0.02); c.fill(); dot(c, '#fff', -0.38, -0.05, 0.065); dot(c, AI, -0.39, -0.05, 0.03); for (const x of [-0.12, 0.04, 0.18]) ln(c, '#eaf2fb', 0.035, [x, -0.15, x + 0.09, 0, x, 0.15]); ln(c, AI, 0.04, [-0.6, 0.62, -0.3, 0.5, 0, 0.62, 0.3, 0.74, 0.6, 0.62]); ln(c, AI, 0.03, [-0.4, -0.62, -0.2, -0.72, 0, -0.62, 0.2, -0.52, 0.4, -0.62]); } },
    { n: 'ねむりねこ', d(c) { c.fillStyle = AI; c.beginPath(); c.moveTo(-0.62, 0.36); c.quadraticCurveTo(-0.72, -0.2, -0.1, -0.24); c.quadraticCurveTo(0.6, -0.3, 0.64, 0.2); c.quadraticCurveTo(0.62, 0.46, 0.2, 0.44); c.quadraticCurveTo(-0.3, 0.46, -0.62, 0.36); c.fill(); c.beginPath(); c.moveTo(-0.66, 0.24); c.quadraticCurveTo(-0.76, -0.02, -0.68, -0.26); c.lineTo(-0.5, -0.1); c.lineTo(-0.32, -0.1); c.lineTo(-0.14, -0.26); c.quadraticCurveTo(-0.06, 0, -0.16, 0.24); c.quadraticCurveTo(-0.4, 0.44, -0.66, 0.24); c.fillStyle = '#f7f3ea'; c.fill(); c.strokeStyle = AI; c.lineWidth = 0.045; c.stroke(); ln(c, AI, 0.04, [-0.58, 0.08, -0.52, 0.14, -0.46, 0.08]); ln(c, AI, 0.04, [-0.34, 0.08, -0.28, 0.14, -0.22, 0.08]); dot(c, AKA, -0.4, 0.17, 0.03); ln(c, AI, 0.1, [0.6, 0.26, 0.5, 0.62, 0.1, 0.54]); ln(c, AI, 0.035, [0.1, -0.52, 0.24, -0.54, 0.12, -0.4, 0.18, -0.38, 0.28, -0.4]); } },
    { n: 'お山と日の出', d(c) { dot(c, AKA, 0.3, -0.26, 0.24); c.fillStyle = AI; c.beginPath(); c.moveTo(-0.78, 0.36); c.quadraticCurveTo(-0.36, 0.14, -0.2, -0.36); c.lineTo(0.06, -0.36); c.quadraticCurveTo(0.24, 0.14, 0.76, 0.36); c.closePath(); c.fill(); c.fillStyle = '#f7f3ea'; c.beginPath(); c.moveTo(-0.23, -0.27); c.lineTo(-0.2, -0.36); c.lineTo(0.06, -0.36); c.lineTo(0.1, -0.26); c.lineTo(0.16, -0.08); c.lineTo(0.04, -0.17); c.lineTo(-0.06, -0.03); c.lineTo(-0.17, -0.17); c.lineTo(-0.31, -0.06); c.closePath(); c.fill(); ln(c, AI, 0.04, [-0.6, 0.54, -0.3, 0.44, 0, 0.54, 0.3, 0.64, 0.6, 0.54]); } },
    { n: 'うめの花', d(c) { for (let i = 0; i < 5; i++) { const a = -PI / 2 + i * TAU / 5; dot(c, AKA, Math.cos(a) * 0.34, Math.sin(a) * 0.34, 0.255); } for (let i = 0; i < 5; i++) { const a = -PI / 2 + i * TAU / 5; ln(c, '#fbe4c0', 0.03, [0, 0, Math.cos(a) * 0.14, Math.sin(a) * 0.14, Math.cos(a) * 0.3, Math.sin(a) * 0.3]); dot(c, '#fbe4c0', Math.cos(a) * 0.32, Math.sin(a) * 0.32, 0.035); } dot(c, '#f4c95d', 0, 0, 0.1); ln(c, AI, 0.05, [-0.78, 0.5, -0.5, 0.7, 0.1, 0.72]); } },
    { n: 'かめ', d(c) { c.fillStyle = AI; for (const [x, y] of [[-0.42, 0.3], [0.4, 0.3], [-0.4, -0.34], [0.38, -0.34]]) dot(c, AI, x, y, 0.15); c.beginPath(); c.ellipse(-0.66, -0.02, 0.17, 0.13, 0, 0, TAU); c.fill(); dot(c, '#fff', -0.72, -0.05, 0.03); c.beginPath(); c.ellipse(0, 0, 0.54, 0.43, 0, 0, TAU); c.fillStyle = '#2f7a5b'; c.fill(); c.strokeStyle = AI; c.lineWidth = 0.05; c.stroke(); c.beginPath(); for (let i = 0; i < 6; i++) { const a = i * TAU / 6, x = Math.cos(a) * 0.24, y = Math.sin(a) * 0.2; i ? c.lineTo(x, y) : c.moveTo(x, y); } c.closePath(); for (let i = 0; i < 6; i++) { const a = i * TAU / 6; c.moveTo(Math.cos(a) * 0.24, Math.sin(a) * 0.2); c.lineTo(Math.cos(a) * 0.52, Math.sin(a) * 0.41); } c.strokeStyle = '#f2ead6'; c.lineWidth = 0.035; c.stroke(); } },
    { n: 'くじら', d(c) { c.fillStyle = AI; c.beginPath(); c.moveTo(-0.66, 0.12); c.quadraticCurveTo(-0.66, -0.34, -0.1, -0.3); c.quadraticCurveTo(0.34, -0.24, 0.46, 0.02); c.quadraticCurveTo(0.56, -0.1, 0.5, -0.32); c.quadraticCurveTo(0.68, -0.26, 0.74, -0.12); c.quadraticCurveTo(0.78, 0.3, 0.2, 0.42); c.quadraticCurveTo(-0.5, 0.5, -0.66, 0.12); c.fill(); c.fillStyle = '#f7f3ea'; c.beginPath(); c.moveTo(-0.65, 0.16); c.quadraticCurveTo(-0.2, 0.26, 0.2, 0.41); c.quadraticCurveTo(-0.5, 0.48, -0.65, 0.16); c.fill(); dot(c, '#fff', -0.4, 0.0, 0.045); ln(c, AI, 0.05, [-0.2, -0.36, -0.2, -0.6, -0.4, -0.6]); ln(c, AI, 0.05, [-0.18, -0.36, -0.16, -0.62, 0.04, -0.58]); } },
    { n: '「ありがとう」', d(c) { word(c, 'あり', 'がとう', AKA); } },
    { n: '「まんぷく」', d(c) { word(c, 'まん', 'ぷく', AI); } },
  ];

  // ================= 絵：下じゅんび =================
  const DPR = Math.min(2, window.devicePixelRatio || 1);
  function rr(c, x, y, w, h, r) { c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); }
  function size() { for (const o of [bodyC, grC]) if (o) o.fit(); }
  // 具：x,y は水面の平面での場所、b＝何口めで食べるか
  const TOPS = {
    base: [['ch', -0.32, -0.3, 2, 0.29], ['ch', -0.05, -0.43, 4, 0.27], ['egg', 0.42, -0.2, 3, 0.2], ['men', -0.47, 0.17, 4, 5], ['nar', 0.42, 0.24, 1, 0.13]],
    miso: [['ch', -0.32, -0.32, 2, 0.28], ['moy', 0.02, -0.12, 3, 0], ['egg', 0.45, -0.24, 4, 0.19], ['corn', 0.32, 0.27, 1, 0], ['men', -0.5, 0.15, 4, 4]],
    shio: [['ch', -0.3, -0.32, 2, 0.29], ['egg', 0.4, -0.22, 3, 0.2], ['wak', -0.42, 0.2, 4, 0], ['yuz', 0.14, 0.12, 1, 0], ['men', 0.46, 0.2, 4, 4]],
    ton: [['ch', -0.32, -0.3, 2, 0.29], ['ch', 0, -0.44, 3, 0.26], ['kik', 0.42, -0.14, 4, 0], ['ben', 0.4, 0.27, 1, 0]],
    tsuke: [['ch', -0.24, -0.14, 3, 0.2], ['men', 0.28, -0.12, 4, 3], ['nar', 0.1, 0.27, 2, 0.12]]
  };
  const nq = rng(41), NEGI = Array.from({ length: 34 }, () => { const a = nq() * TAU, d = Math.sqrt(nq()) * 0.34; return [Math.cos(a) * d - 0.02, Math.sin(a) * d * 0.8 + 0.2, 0.017 + nq() * 0.017, nq() < 0.5, nq()]; });
  const lvl = () => depth(G.v);
  // ---------- 箸で めんを持ち上げる ----------
  function liftAct(real) {
    const q = kd(), tsu = q.id === 'tsuke', T = real ? 2.5 : 3.4; let fired = false;
    return { kind: 'lift', tsu, t: 0, T, real, step() { if (real && !fired && this.t > 1.45) { fired = true; snd('slurp'); } if (this.t > 0.38 && this.t < 0.5) G.sloshV += 0.05; }, end() { if (real) applyBite(); } };
  }
  function applyBite() { if (G.bites >= NB) return; const m = kd().cl / kd().s / NB * V0; G.bites++; const t = Math.min(G.v, m); G.v -= t; G.clingV += t; G.sloshV += 0.7; G.slxV += (R0() - 0.5) * 1.2; afterChange(); if (G.bites === NB) say(kd().id === 'tsuke' ? '🥢 めんと具を完食！ つぎは、つけ汁をどうする？' : '🥢 めんと具を完食！ つぎは、スープをどこまで飲む？'); }
  function bite() { if (G.mode !== 'eat' || G.acts.some(a => a.real)) return; touch(); if (G.bites >= NB) { say('めんと具は、もう食べおわりました。'); return; } G.acts = [liftAct(true)]; }
  // ---------- れんげ ----------
  function spoon() {
    if (G.acts.some(a => a.real)) return; touch(); if (G.v / V0 < 0.02) { say('スープは、もう のこっていません。'); return; }
    let got = false; G.acts = [{ kind: 'spoon', t: 0, T: 2.1, real: true, step() { if (!got && this.t > 0.72) { got = true; const m = Math.min(G.v, K.SPOON / soupG() * V0); G.v -= m; G.sloshV += 0.9; G.slxV += 0.8; snd('sip'); afterChange(); } }, end() { finishCheck(); } }];
  }

  // ================= 音 =================
  let gulpT = 0; const snd = k => g.snd?.(k);
  // ================= 進める =================
  function touch() { G.touched = true; }
  function setHold(v) { if (v && CH.on && CH.wait) return; if (v) { touch(); G.acts = G.acts.filter(a => a.real); } G.hold = v; $('bTilt').classList.toggle('on', v); }
  function step(dt) {
    G.t += dt; const locked = G.acts.some(a => a.real);
    if (G.hold) G.tgt = Math.min(THMAX + 0.03, G.tgt + K.TSP * dt * (G.tgt < 0.32 ? 2.2 : 1)); else if (!G.drag) G.tgt = Math.max(0, G.tgt - 3.4 * dt);
    const want = locked ? 0 : G.tgt; const was = G.th; G.thv += ((want - G.th) * 130 - G.thv * 21) * dt; G.th = clamp(G.th + G.thv * dt, 0, THMAX + 0.04); if (was > 0.05 && G.th <= 0.05 && G.thv < 0) snd('put');
    // 流れ出す量：こえた高さの1.5乗に比例（せきをこえる水の式の形）
    const d = lvl(), h = lip(G.th) - d; let qv = h > 0 ? K.FLOW * (G.mode === 'ch' ? LV[CH.lv].f : 1) * Math.pow(h, 1.5) * dt : 0; qv = Math.min(qv, G.v); if (G.v / V0 < 0.02 && G.th > THMAX - 0.09) qv = Math.min(G.v, 0.02 * V0 * dt * 2.5);
    G.v -= qv; const fl = qv / dt; G.flow += (fl - G.flow) * Math.min(1, dt * 12); if (G.flow < 1e-4) G.flow = 0;
    if (fl > 0.004) { gulpT -= dt; if (gulpT <= 0) { gulpT = 0.34; snd('gulp'); G.sloshV += 0.12; } if (qv > 0) afterChange(true); }
    G.sloshV += (-G.slosh * 60 - G.sloshV * 2.4 - (G.thv) * 1.3) * dt; G.slosh += G.sloshV * dt; G.slxV += (-G.slx * 55 - G.slxV * 2.2) * dt; G.slx += G.slxV * dt; G.slosh = clamp(G.slosh, -1, 1); G.slx = clamp(G.slx, -1, 1);
    for (const a of G.acts) { a.t += dt; a.step && a.step(); } const dn = G.acts.filter(a => a.t >= a.T); G.acts = G.acts.filter(a => a.t < a.T); dn.forEach(a => a.end && a.end());
    const f = G.v / V0; G.zoom += ((RM ? 1 : 1 + 0.13 * ease((0.35 - f) / 0.3)) - G.zoom) * Math.min(1, dt * 2.5);
    if (G.done) G.reveal += dt;
    finishCheck();
  }
  function visual(dt) { stepOil(dt, Math.sqrt(Math.max(0, R * R - lvl() ** 2))); const tot = G.mode === 'ch' ? cur().soup : cur().total; G.shown += (tot - G.shown) * Math.min(1, dt * 9); if (Math.abs(tot - G.shown) < 0.004) G.shown = tot; }
  function finishCheck() {
    if (G.done || G.v / V0 > 0.0015) return; G.v = 0; G.done = true; G.reveal = 0.001; const nw = !sv.art.includes(G.art); if (nw) { sv.art.push(G.art); save(); } G.artNew = nw; drawArts(); snd('ok'); afterChange();
    if (G.mode === 'eat') say('✨ どんぶりの底から <b>' + ARTS[G.art].n + '</b> が出てきました' + (nw ? '（図鑑に追加！ ' + sv.art.length + '／' + ARTS.length + '）' : '') + (G.bites < NB ? '。めんと具が、まだ のこっています。' : '。'));
  }
  let dirty = true, uiT = 0;
  function afterChange() { dirty = true; }
  function say(h) { $('rmMsg').innerHTML = h; }

  // ================= ぴったりチャレンジ =================
  const CH = { on: false, lv: 0, i: 0, target: 0, pts: [], wait: true, err: [] };
  function chStart(lv) { CH.lv = lv; CH.on = true; CH.i = 0; CH.pts = []; CH.err = []; chRound(); }
  function chRound() { const l = LV[CH.lv]; G.k = l.kinds[(R0() * l.kinds.length) | 0]; G.sz = l.sizes[(R0() * l.sizes.length) | 0]; G.conc = 0; newBowl(true); const s = soupG() * conc() / 100; CH.target = Math.round(s * (0.22 + R0() * 0.5) * 10) / 10; CH.wait = false; $('bStop').disabled = false; syncChips(); $('rmRes').hidden = true; dirty = true;
    say('🎯 第' + (CH.i + 1) + '問：<b>' + kd().name + '</b>（スープ' + Math.round(soupG()) + 'g・こさ' + f1(conc()) + '％）。食塩 <b>' + f1(CH.target) + ' g</b> ぶん飲んだら「ここまで！」'); }
  function chStop() {
    if (!CH.on || CH.wait) return; if (drunkFrac() < 0.004) { say('まず、どんぶりをかたむけて、スープを飲みましょう。'); return; }
    CH.wait = true; setHold(false); G.drag = null; G.tgt = 0; const l = LV[CH.lv], got = cur().soup, er = got - CH.target, a = Math.abs(er), p = Math.max(0, Math.round(100 - a / l.tol * 25)); CH.pts.push(p); CH.err.push(er); const k = a <= l.tol ? 0 : a <= l.tol * 2 ? 1 : 2; snd(['ok', 'near', 'miss'][k]);
    if (k === 0) G.sloshV += 1.2;
    const last = CH.pts.length === 3, sum = CH.pts.reduce((x, y) => x + y, 0); let h = '<b class="big">' + ['🎉 ぴったり！', '🙂 おしい！', '🌊 ずれた…'][k] + '</b><span>ねらい ' + f1(CH.target) + ' g → 飲んだ塩 <b>' + f2(got) + ' g</b>（' + (er >= 0 ? '＋' : '−') + f2(a) + ' g）　' + p + '点</span>';
    if (last) { const nb_ = sum > sv.best[CH.lv]; if (nb_) { sv.best[CH.lv] = sum; save(); } const w = sum >= K.WIN; h += '<hr><b class="big">' + (w ? '🏅 せいこう！' : '合計') + ' ' + sum + '点</b><span>300点まんてん・' + K.WIN + '点でせいこう／じこベスト ' + sv.best[CH.lv] + '点' + (nb_ ? '　<b>こうしん！</b>' : '') + '</span><span class="tip">' + tip() + '</span>'; $('chNext').textContent = '🔁 もう1回'; } else { h += '<span class="tip">' + tip() + '</span>'; $('chNext').textContent = 'つぎの問題 →'; }
    $('rmResIn').innerHTML = h; $('rmRes').hidden = false; $('bStop').disabled = true; dirty = true; ui(true); const wr = $('rmWrap').getBoundingClientRect(); if (wr.top < 70) scrollBy({ top: wr.top - 80, behavior: RM ? 'auto' : 'smooth' });
  }
  function tip() { const s = soupG() * conc() / 100, m = CH.err.reduce((a, b) => a + b, 0) / CH.err.length; return (m > 0.15 ? '飲みすぎぎみ。早めに手をはなすと近づきます。' : m < -0.15 ? '少なめぎみ。もう少し、がまんしてみましょう。' : 'いい感かくです。') + '（このスープの塩 ' + f1(s) + ' g のうち、ねらいは ' + Math.round(CH.target / s * 100) + '％）' + (CH.pts.length === 1 ? '<br>コツ：底はせまいので、<b>水面の高さが半分なら、のこりは半分より ずっと少ない</b>。' : ''); }

  // ================= 画面の数字 =================
  function labMeal() { const s = started() && G.mode === 'eat', p = s ? cur() : parts(G.k, G.sz, 1, 1, conc()), cg = s ? G.clingV / V0 * soupG() : undefined; let fr = s ? drunkFrac() : 1, e = s ? eat() : 1; return { live: s, fr, e, p, cg }; }
  function labSalt(half) { const m = labMeal(); return parts(G.k, G.sz, half ? Math.min(m.fr, 0.5) : m.fr, m.e, conc(), m.cg).total; }
  let M = null, M0 = null;
  function calcLab() { const o = { kg: L.kg, water: L.water, light: L.light, goal: goalV() }; M = model(labSalt(L.half), o); M0 = model(labSalt(false), { kg: L.kg, water: false, light: false, goal: goalV() }); }
  const cups = l => f1(Math.max(0, l) / 0.2);
  function ui(force) {
    const c = cur(), hide = CH.on && !CH.wait && CH.lv > 0; const sh = G.mode === 'ch' ? (G.shown) : G.shown;
    g.hud = { s: hide ? '？' : f2(sh), g: f1(CH.target), r: g.hud?.r ?? f1(goalV()), over: g.hud?.over };
    if (!dirty && !force) return; dirty = false;
    const gl = goalV(), al = Math.max(gl * 1.15, parts(G.k, G.sz, 1, 1, conc()).total + L.other) * 1.02, pc = v => (v / al * 100).toFixed(2) + '%';
    $('gO').style.width = pc(L.other); $('gN').style.width = pc(c.noodle); $('gT').style.width = pc(c.top); $('gC').style.width = pc(c.cling); $('gS').style.width = pc(c.soup); $('gLine').style.left = pc(gl); $('gLineT').textContent = '1日の目標 ' + f1(gl) + ' g';
    $('gLineT').style.transform = gl / al > 0.6 ? 'translateX(-100%)' : 'none';
    $('vN').textContent = f2(c.noodle); $('vT').textContent = f2(c.top); $('vC').textContent = f2(c.cling); $('vS').textContent = f2(c.soup);
    const rest = gl - L.other - c.total; g.hud.r = f1(Math.abs(rest)); g.hud.over = rest < 0; const rl = $('rRest'); rl.textContent = (rest >= 0 ? f1(rest) : '＋' + f1(-rest)) + ' g'; $('rRestL').textContent = rest >= 0 ? '今日 あと' : '目標を こえた分'; $('rRestS').textContent = rest >= 0 ? '目標 ' + f1(g) + ' g まで。1食に ならすと ' + f1(rest / 2) + ' g が2回分' : '目標は「ふだんの食べ方」の話。きょうだけで決まりません';
    $('rTot').textContent = f2(c.total) + ' g'; $('rTotS').textContent = '全部食べて飲むと ' + f1(c.all) + ' g';
    calcLab(); const m = labMeal(); $('labNow').innerHTML = (m.live ? 'いま上で食べた分' : '<b>全部食べて、スープも飲みほした場合</b>（上で食べると、その分に変わります）') + '：' + kd().name + ' <b>' + f2(labSalt(L.half)) + ' g</b>' + (M.extra <= 0.2 ? '（いつもの1食とほぼ同じか少ないので、体の水は ふえない計算です）' : '');
    $('mSalt').textContent = f2(labSalt(L.half)) + ' g'; const lo = 0, hi = Math.max(0, M.morning); $('mReal').textContent = hi < 0.005 ? 'ほぼ 0 L' : '0〜' + f2(hi) + ' L'; $('mRealS').textContent = '200mLコップで 0〜' + cups(hi) + 'はい'; $('mMax').textContent = f2(M.max) + ' L';
    $('mConc').textContent = '＋' + f1(Math.max(0, M.cMax)) ;
    verdicts(); if (bodyC) { grC.draw(); bodyC.dirty = true; }
    const b = $('bMen'); b.disabled = G.mode !== 'eat' || G.bites >= NB; $('bMenS').textContent = 'あと ' + (NB - G.bites) + ' 口'; $('bSpoon').disabled = G.v <= 0 || (CH.on && CH.wait); $('bTilt').disabled = G.v <= 0 || (CH.on && CH.wait);
  }
  function verdicts() {
    const o = (h, w, l) => model(labSalt(h), { kg: L.kg, water: w, light: l, goal: goalV() }), b = M0, h = o(true, false, false), l = o(false, false, true), w = o(false, true, false), dS = labSalt(false) - labSalt(true), ml = x => Math.round(Math.abs(x) * 1000 / 10) * 10;
    $('xHalf').innerHTML = dS > 0.05 ? '塩 <b>−' + f1(dS) + ' g</b>／翌朝の水の上のほう <b>−' + ml(b.morning - h.morning) + ' mL</b>' : 'もう、半分以上 のこしています';
    $('xWater').innerHTML = 'こさの上がり <b>＋' + f1(Math.max(0, b.cMax)) + ' → ＋' + f1(Math.max(0, w.cMax)) + '</b>／たまる水の量は <b>へらない</b>（翌朝の差 ' + (Math.abs(w.morning - b.morning) < 0.005 ? '0' : '＋' + ml(w.morning - b.morning)) + ' mL）';
    $('xLight').innerHTML = '翌朝はまだ同じ。翌日の夜（24時間後）に <b>−' + ml(b.w(23.9) - l.w(23.9)) + ' mL</b>、2日後に <b>−' + ml(b.w(48) - l.w(48)) + ' mL</b>';
  }

  // ================= 体の絵 =================
  function Cv(id, drawFn) { const el = $(id), c = el.getContext('2d'), o = { el, c, w: 0, h: 0, vis: false, dirty: true, fit() { const r = el.getBoundingClientRect(); o.w = r.width; o.h = r.height; el.width = Math.round(r.width * DPR); el.height = Math.round(r.height * DPR); o.dirty = true; if (M) o.draw(); }, draw() { c.setTransform(DPR, 0, 0, DPR, 0, 0); c.clearRect(0, 0, o.w, o.h); if (o.w) drawFn(c, o.w, o.h); } }; return o; }
  const hourTxt = t => { const h = (19 + t) % 24, d = Math.floor((19 + t) / 24); return ['食べた日', '翌日', '2日後', '3日後'][Math.min(3, d)] + ' ' + Math.floor(h) + '時'; };
  function bodyPath(c, x, y, k) { c.beginPath(); const P = (a, b) => [x + a * k, y + b * k]; const m = (a, b) => c.moveTo(...P(a, b)), q = (a, b, d, e, f, g) => c.bezierCurveTo(...P(a, b), ...P(d, e), ...P(f, g)); m(0, -1.36); q(0.24, -1.36, 0.31, -1.14, 0.28, -0.95); q(0.26, -0.8, 0.17, -0.74, 0.13, -0.68); q(0.12, -0.56, 0.2, -0.52, 0.38, -0.46); q(0.62, -0.4, 0.66, -0.2, 0.68, 0.06); q(0.7, 0.34, 0.74, 0.52, 0.72, 0.74); q(0.7, 0.86, 0.58, 0.86, 0.56, 0.74); q(0.53, 0.46, 0.5, 0.26, 0.47, 0.06); q(0.44, 0.36, 0.42, 0.6, 0.48, 1.02); c.lineTo(...P(-0.48, 1.02)); q(-0.42, 0.6, -0.44, 0.36, -0.47, 0.06); q(-0.5, 0.26, -0.53, 0.46, -0.56, 0.74); q(-0.58, 0.86, -0.7, 0.86, -0.72, 0.74); q(-0.74, 0.52, -0.7, 0.34, -0.68, 0.06); q(-0.66, -0.2, -0.62, -0.4, -0.38, -0.46); q(-0.2, -0.52, -0.12, -0.56, -0.13, -0.68); q(-0.17, -0.74, -0.26, -0.8, -0.28, -0.95); q(-0.31, -1.14, -0.24, -1.36, 0, -1.36); c.closePath(); }
  const LOOP = [[0.27, -0.32], [0.12, -0.52], [0.07, -0.74], [0, -0.96], [-0.07, -0.74], [-0.12, -0.52], [-0.27, -0.32], [-0.33, -0.02], [-0.3, 0.26], [-0.2, 0.47], [0, 0.42], [0.2, 0.47], [0.3, 0.26], [0.33, -0.02]];
  function loopAt(u) { const n = LOOP.length, x = ((u % 1) + 1) % 1 * n, i = x | 0, t = x - i, p = k => LOOP[(i + k + n) % n], a = p(-1), b = p(0), d = p(1), e = p(2); return [0, 1].map(j => 0.5 * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t * t * t)); }
  const cube = (c, x, y, r, a) => { c.save(); c.translate(x, y); c.rotate(a); c.fillStyle = '#fff'; c.fillRect(-r, -r, r * 2, r * 2); c.fillStyle = 'rgba(224,122,40,.55)'; c.fillRect(0, -r, r, r * 2); c.strokeStyle = '#b4541a'; c.lineWidth = 1; c.strokeRect(-r, -r, r * 2, r * 2); c.restore(); };
  const drop = (c, x, y, r, col) => { c.fillStyle = col || '#2f8fd0'; c.beginPath(); c.moveTo(x, y - r * 1.5); c.bezierCurveTo(x + r * 1.2, y - r * 0.2, x + r, y + r, x, y + r); c.bezierCurveTo(x - r, y + r, x - r * 1.2, y - r * 0.2, x, y - r * 1.5); c.fill(); c.fillStyle = 'rgba(255,255,255,.7)'; c.beginPath(); c.ellipse(x - r * 0.35, y, r * 0.2, r * 0.38, 0.4, 0, TAU); c.fill(); };
  function phase() { const t = L.t, c = M.c(t), dw = (M.w(t + 0.25) - M.w(Math.max(0, t - 0.25))); if (M.extra <= 0.2) return -1; if (t < 1.2) return 0; if (c > M.cMax * 0.55 && c > 0.12) return 1; if (dw > 0.004) return 2; return 3; }
  function drawBody(c, w, h) {
    const k = Math.min(h / 2.62, w * 0.36), x = w < 520 ? w * 0.31 : w * 0.34, y = h * 0.57, T = G.t, n = Math.max(0, M.s(L.t)), wa = Math.max(0, M.w(L.t)), cc = Math.max(0, M.c(L.t)), ph = phase();
    let g = c.createLinearGradient(0, 0, 0, h); g.addColorStop(0, '#fdf6ea'); g.addColorStop(1, '#f3e6d0'); c.fillStyle = g; c.fillRect(0, 0, w, h);
    c.fillStyle = 'rgba(90,50,20,.13)'; c.beginPath(); c.ellipse(x + 8, y + k * 1.04, k * 0.72, k * 0.09, 0, 0, TAU); c.fill();
    c.save(); c.shadowColor = 'rgba(80,50,20,.28)'; c.shadowBlur = 12; c.shadowOffsetX = 5; c.shadowOffsetY = 6; bodyPath(c, x, y, k); c.fillStyle = '#e6f1f5'; c.fill(); c.restore();
    c.save(); bodyPath(c, x, y, k); c.clip(); g = c.createLinearGradient(x - k * 0.7, y - k, x + k * 0.7, y + k); const da = clamp(0.34 + wa * 0.42, 0, 0.85); g.addColorStop(0, `rgba(170,214,232,${da * 0.7})`); g.addColorStop(0.5, `rgba(96,170,208,${da})`); g.addColorStop(1, `rgba(52,120,170,${da})`); c.fillStyle = g; c.fillRect(0, 0, w, h);
    for (let i = 0; i < 5; i++) { c.strokeStyle = 'rgba(255,255,255,.2)'; c.lineWidth = 2; c.beginPath(); for (let j = 0; j <= 20; j++) { const X = x - k * 0.8 + j * k * 0.08, Y = y - k * 0.1 + i * k * 0.24 + Math.sin(j * 0.8 + T * 1.1 + i) * k * 0.014; j ? c.lineTo(X, Y) : c.moveTo(X, Y); } c.stroke(); } c.restore();
    bodyPath(c, x, y, k); c.strokeStyle = 'rgba(48,96,128,.55)'; c.lineWidth = 1.6; c.stroke();
    // 血管の輪（こさで色が変わる）
    const hot = clamp(cc / 3.2, 0, 1); c.lineCap = 'round'; const lp = () => { c.beginPath(); for (let i = 0; i <= 70; i++) { const p = loopAt(i / 70); i ? c.lineTo(x + p[0] * k, y + p[1] * k) : c.moveTo(x + p[0] * k, y + p[1] * k); } c.closePath(); }; lp(); c.strokeStyle = 'rgba(110,30,30,.3)'; c.lineWidth = k * 0.115; c.stroke(); lp(); c.strokeStyle = `rgb(${Math.round(lerp(226, 206, hot))},${Math.round(lerp(120, 62, hot))},${Math.round(lerp(112, 34, hot))})`; c.lineWidth = k * 0.092; c.stroke(); lp(); c.strokeStyle = 'rgba(255,235,225,.4)'; c.lineWidth = k * 0.022; c.stroke();
    // 脳・胃・じん臓・ぼうこう
    const pulse = ph === 1 ? 1 + Math.sin(T * 6) * 0.05 : 1; c.save(); c.translate(x, y - k * 1.1); c.scale(k * pulse, k * pulse); c.fillStyle = ph === 1 ? '#f0a08e' : '#e9bcae'; c.beginPath(); for (let i = 0; i <= 40; i++) { const a = i * TAU / 40, d = 1 + 0.07 * Math.sin(a * 9); c.lineTo(Math.cos(a) * 0.185 * d, Math.sin(a) * 0.135 * d); } c.fill(); c.strokeStyle = 'rgba(150,70,60,.6)'; c.lineWidth = 0.012; for (const s of [-1, 1]) { c.beginPath(); c.moveTo(0.02 * s, -0.1); c.quadraticCurveTo(0.12 * s, -0.07, 0.07 * s, 0); c.quadraticCurveTo(0.03 * s, 0.06, 0.12 * s, 0.07); c.stroke(); } c.restore();
    c.save(); c.translate(x + k * 0.02, y - k * 0.04); c.scale(k, k); g = c.createRadialGradient(-0.05, -0.05, 0, 0, 0, 0.22); g.addColorStop(0, '#f7c9a0'); g.addColorStop(1, '#d98a5a'); c.fillStyle = g; c.beginPath(); c.moveTo(0.04, -0.17); c.bezierCurveTo(0.2, -0.16, 0.2, 0.1, 0.02, 0.14); c.bezierCurveTo(-0.1, 0.17, -0.18, 0.1, -0.16, 0.04); c.bezierCurveTo(-0.08, 0.06, 0, 0, -0.02, -0.16); c.closePath(); c.fill(); c.strokeStyle = 'rgba(140,70,30,.5)'; c.lineWidth = 0.012; c.stroke(); c.restore();
    for (const s of [-1, 1]) { const pu = ph === 3 ? 1 + Math.sin(T * 4 + s) * 0.05 : 1; c.save(); c.translate(x + s * k * 0.2, y + k * 0.44); c.scale(s * k * pu, k * pu); g = c.createRadialGradient(0.02, -0.04, 0, 0, 0, 0.16); g.addColorStop(0, '#d0705c'); g.addColorStop(1, '#8e3528'); c.fillStyle = g; c.beginPath(); c.moveTo(-0.03, -0.13); c.bezierCurveTo(0.11, -0.16, 0.12, 0.16, -0.03, 0.13); c.bezierCurveTo(-0.09, 0.09, -0.01, 0.04, -0.01, 0); c.bezierCurveTo(-0.01, -0.04, -0.09, -0.09, -0.03, -0.13); c.fill(); c.restore(); c.strokeStyle = '#d9a94a'; c.lineWidth = k * 0.024; c.beginPath(); c.moveTo(x + s * k * 0.18, y + k * 0.53); c.quadraticCurveTo(x + s * k * 0.14, y + k * 0.7, x + s * k * 0.05, y + k * 0.8); c.stroke(); }
    c.save(); c.translate(x, y + k * 0.86); c.fillStyle = '#f6e3a4'; c.strokeStyle = '#b98a2c'; c.lineWidth = 1.5; c.beginPath(); c.ellipse(0, 0, k * 0.13, k * 0.095, 0, 0, TAU); c.fill(); c.stroke(); c.save(); c.clip(); c.fillStyle = '#e8bd3a'; const ur = ph === 3 ? 0.35 + 0.3 * (Math.sin(T * 0.9) * 0.5 + 0.5) : 0.25; c.fillRect(-k, k * 0.095 - ur * k * 0.19, k * 2, k); c.restore(); c.restore();
    // 塩のつぶ（1つぶ＝0.25g）・水のしずく（1つ＝25mL）が血管をめぐる
    const ns = Math.round(n / 0.25), nw = Math.round(wa / 0.025); for (let i = 0; i < nw; i++) { const p = loopAt(i * 0.6180339 + T * 0.028); drop(c, x + p[0] * k + Math.sin(i * 7) * k * 0.022, y + p[1] * k + Math.cos(i * 5) * k * 0.022, k * 0.03); } for (let i = 0; i < ns; i++) { const p = loopAt(i * 0.7548776 + 0.13 + T * 0.036); cube(c, x + p[0] * k + Math.cos(i * 3) * k * 0.02, y + p[1] * k + Math.sin(i * 4) * k * 0.02, k * 0.023, i + T * 0.5); }
    if (ph === 0) for (let i = 0; i < 9; i++) { const u = (T * 0.4 + i / 9) % 1; cube(c, x + Math.sin(i * 9) * k * 0.05 * u, y - k * 0.72 + u * k * 0.66, k * 0.024, i + T); }
    if (ph === 2 || ph === 1 && L.t < 4) for (let i = 0; i < 6; i++) { const u = (T * 0.5 + i / 6) % 1; c.globalAlpha = 1 - u * 0.4; drop(c, x + Math.sin(i * 5) * k * 0.03, y - k * 0.78 + u * k * 0.7, k * 0.036); c.globalAlpha = 1; }
    if (ph === 3) for (let i = 0; i < 8; i++) { const u = (T * 0.33 + i / 8) % 1, s = i % 2 ? 1 : -1, X = x + s * k * lerp(0.18, 0.04, u * u), Y = y + k * lerp(0.54, 0.84, u); i % 3 ? drop(c, X, Y, k * 0.022, '#d9a520') : cube(c, X, Y, k * 0.017, i); }
    // 文字
    const fs = w < 420 ? 11 : 12.5, lab = (s, X, Y, on, al) => { c.font = (on ? '900 ' : '700 ') + fs + 'px ' + FONT; c.textAlign = al || 'left'; c.textBaseline = 'middle'; c.lineWidth = 4; c.strokeStyle = 'rgba(253,246,234,.95)'; c.strokeText(s, X, Y); c.fillStyle = on ? '#b8371f' : '#4a3a2c'; c.fillText(s, X, Y); };
    lab('のど・脳', x + k * 0.36, y - k * 1.12, ph === 1); lab('血管', x - k * 0.73, y - k * 0.52, ph === 0 || ph === 2, 'center'); lab('じん臓', x + k * 0.36, y + k * 0.44, ph === 3); lab('尿', x + k * 0.17, y + k * 0.9, ph === 3);
    if (ph === 1) { const bx = x + k * 0.36, by = y - k * 1.31; c.fillStyle = '#fff'; c.strokeStyle = '#d8a48e'; c.lineWidth = 1.5; rr(c, bx, by - 13, fs * 7.4, 25, 12); c.fill(); c.stroke(); c.fillStyle = '#b8371f'; c.font = '800 ' + fs + 'px ' + FONT; c.fillText('のどがかわく', bx + 9, by); }
    // 右：水のコップ・こさのメーター
    const X0 = w < 520 ? w * 0.655 : w * 0.62, cw = w < 520 ? 23 : 30, full = wa / 0.2, y0 = h * 0.2; c.textAlign = 'left'; c.font = '800 ' + (fs + 1) + 'px ' + FONT; c.fillStyle = '#3a2a1c'; c.fillText('ふえた水（上のほう）', X0, y0 - 27);
    c.font = '900 ' + (w < 520 ? 23 : 30) + 'px ' + FONT; c.fillStyle = '#1c6ea6'; c.fillText('＋' + f2(wa) + ' L', X0 - 3, y0); const yc = y0 + 22; for (let i = 0; i < 6; i++) { const a = X0 + (i % (w < 520 ? 3 : 6)) * (cw + 8), b = yc + (w < 520 ? (i / 3 | 0) : 0) * (cw * 1.35 + 7), fl = clamp(full - i, 0, 1), ch = cw * 1.25; c.beginPath(); c.moveTo(a, b); c.lineTo(a + cw, b); c.lineTo(a + cw * 0.86, b + ch); c.lineTo(a + cw * 0.14, b + ch); c.closePath(); c.fillStyle = 'rgba(255,255,255,.6)'; c.fill(); c.save(); c.clip(); g = c.createLinearGradient(a, 0, a + cw, 0); g.addColorStop(0, '#7cc4ea'); g.addColorStop(1, '#2f86c2'); c.fillStyle = g; c.fillRect(a, b + ch * (1 - fl * 0.9) + (fl > 0 ? Math.sin(T * 3 + i) : 0), cw, ch); c.restore(); c.strokeStyle = 'rgba(70,110,140,.75)'; c.lineWidth = 1.4; c.stroke(); }
    const ym = yc + (w < 520 ? cw * 2.7 + 30 : cw * 1.35 + 34); c.font = '700 ' + (fs - 0.5) + 'px ' + FONT; c.fillStyle = '#5b4a3a'; c.fillText('コップ1ぱい＝200mL', X0, ym - 9);
    const yb = ym + 24; c.font = '800 ' + (fs + 1) + 'px ' + FONT; c.fillStyle = '#3a2a1c'; c.fillText('血の塩のこさ', X0, yb); const bw = w - X0 - 14; g = c.createLinearGradient(X0, 0, X0 + bw, 0); g.addColorStop(0, '#f1cdbf'); g.addColorStop(1, '#c23a1c'); c.fillStyle = g; rr(c, X0, yb + 12, bw, 11, 5.5); c.fill(); const px = X0 + clamp(cc / 4, 0, 1) * bw; c.fillStyle = '#fff'; c.strokeStyle = '#7a2412'; c.lineWidth = 2.4; c.beginPath(); c.arc(px, yb + 17.5, 8, 0, TAU); c.fill(); c.stroke(); c.font = '700 ' + (fs - 0.5) + 'px ' + FONT; c.fillStyle = '#5b4a3a'; c.textAlign = 'left'; c.fillText((w < 420 ? 'ふだん＋' : 'ふだんより ＋') + f1(cc) + ' mmol/L', X0, yb + 38);
    c.textAlign = 'left'; c.font = '900 ' + (fs + 2) + 'px ' + FONT; c.fillStyle = '#3a2a1c'; c.fillText(hourTxt(L.t), 12, 18); c.font = '700 ' + fs + 'px ' + FONT; c.fillText('食べてから', 12, 36); c.fillText(Math.round(L.t) + '時間', 12, 51);
    document.querySelectorAll('[data-ph]').forEach(e => e.classList.toggle('on', +e.dataset.ph === ph));
  }
  // ================= グラフ =================
  function drawGraph(c, w, h) {
    const l = 44, r = w - 12, sp = w < 520, t0 = 30, b0 = h * 0.62, t1 = h * 0.735, b1 = h - 26, top = Math.max(1.2, Math.ceil(Math.max(M.max, M0.max) * 1.12 * 5) / 5), lo = Math.min(0, ...M.W, ...M0.W) < -0.02 ? -0.2 : 0, X = t => l + (r - l) * t / K.TEND, Y = v => b0 - (b0 - t0) * (v - lo) / (top - lo), cm = Math.max(3.5, M0.cMax * 1.15), Y2 = v => b1 - (b1 - t1) * (v + 0.3) / (cm + 0.3), fs = sp ? 10.5 : 12;
    c.fillStyle = '#fffdf8'; c.fillRect(0, 0, w, h); for (const [a, b] of [[4, 12], [28, 36], [52, 60]]) { c.fillStyle = 'rgba(52,66,110,.075)'; c.fillRect(X(a), t0 - 6, X(b) - X(a), b1 - t0 + 6); }
    c.font = '700 ' + fs + 'px ' + FONT; c.textBaseline = 'middle'; c.textAlign = 'right'; const stp = top > 2 ? 0.4 : 0.2; for (let v = lo; v <= top + 0.001; v += stp) { c.strokeStyle = Math.abs(v) < 0.01 ? '#8d7c68' : '#eadfce'; c.lineWidth = 1; c.beginPath(); c.moveTo(l, Y(v)); c.lineTo(r, Y(v)); c.stroke(); c.fillStyle = '#6d5d4c'; if (Math.round(v / stp) % 2 === 0) c.fillText(f1(v), l - 6, Y(v)); }
    c.textAlign = 'left'; c.font = '800 ' + (fs + 1) + 'px ' + FONT; c.fillStyle = '#1c5f8f'; c.fillText('体にふえた水（L）', l, 12);
    c.textAlign = 'right'; c.font = '700 ' + (fs - 0.5) + 'px ' + FONT; c.fillStyle = '#7a6a58'; c.fillText(sp ? 'むくみの目安 2.5L超は、ずっと上↑' : 'むくみが はっきり出る 2.5L超 は、ずっと上 ↑', r, 12);
    const line = (a, F) => { c.beginPath(); for (let i = 0; i < a.length; i += 6) { const x = X(i * M.dt), y = F(a[i]); i ? c.lineTo(x, y) : c.moveTo(x, y); } };
    // 幅
    line(M.W, Y); c.lineTo(X(K.TEND), Y(0)); c.lineTo(X(0), Y(0)); c.closePath(); const g = c.createLinearGradient(0, Y(M.wMax), 0, Y(0)); g.addColorStop(0, 'rgba(47,143,208,.5)'); g.addColorStop(1, 'rgba(47,143,208,.12)'); c.fillStyle = g; c.fill();
    const chg = L.half || L.water || L.light; if (chg) { line(M0.W, Y); c.setLineDash([3, 4]); c.strokeStyle = '#8a8f98'; c.lineWidth = 2; c.stroke(); c.setLineDash([]); }
    line(M.W, Y); c.strokeStyle = '#1c6ea6'; c.lineWidth = 3; c.lineJoin = 'round'; c.stroke();
    c.setLineDash([7, 5]); c.strokeStyle = '#c4442b'; c.lineWidth = 2; c.beginPath(); c.moveTo(X(0), Y(M.max)); c.lineTo(r, Y(M.max)); c.stroke(); c.setLineDash([]); c.textAlign = 'right'; c.font = '800 ' + fs + 'px ' + FONT; const tx = (s, x, y, col, al) => { c.textAlign = al || 'left'; c.lineWidth = 4; c.strokeStyle = 'rgba(255,253,248,.95)'; c.strokeText(s, x, y); c.fillStyle = col; c.fillText(s, x, y); };
    tx('いちばん大きい見積もり ' + f2(M.max) + ' L（全部たまったら）', r, Y(M.max) - 9, '#b03a22', 'right');
    const im = M.W.indexOf(M.wMax) * M.dt; tx('実際に近い幅', X(Math.max(im, 9) + 11), Y(Math.max(0.05, M.w(Math.max(im, 9) + 11))) - 13, '#17557f');
    // 下：こさ
    c.font = '800 ' + (fs + 1) + 'px ' + FONT; c.textAlign = 'left'; c.fillStyle = '#a13a1e'; c.fillText('血の塩のこさ（ふだんとの差・mmol/L）', l, t1 - 12); c.strokeStyle = '#8d7c68'; c.lineWidth = 1; c.beginPath(); c.moveTo(l, Y2(0)); c.lineTo(r, Y2(0)); c.stroke(); c.font = '700 ' + fs + 'px ' + FONT; c.textAlign = 'right'; c.fillStyle = '#6d5d4c'; c.fillText('0', l - 6, Y2(0)); c.fillText('+3', l - 6, Y2(3)); c.strokeStyle = '#eadfce'; c.beginPath(); c.moveTo(l, Y2(3)); c.lineTo(r, Y2(3)); c.stroke();
    if (chg) { line(M0.C, Y2); c.setLineDash([3, 4]); c.strokeStyle = '#8a8f98'; c.lineWidth = 2; c.stroke(); c.setLineDash([]); } line(M.C, Y2); c.strokeStyle = '#c4442b'; c.lineWidth = 3; c.stroke();
    c.font = '700 ' + fs + 'px ' + FONT; c.fillStyle = '#5b4a3a'; for (const [t, s] of sp ? [[0, '食べた夜'], [14, '翌朝'], [27, '翌日 夜'], [48, '2日後'], [72, '3日後']] : [[0, '食べた夜 19時'], [12, '翌朝 7時'], [24, '翌日の夜'], [36, '2日後の朝'], [48, '2日後の夜'], [72, '3日後の夜']]) { c.textAlign = t === 0 ? 'left' : t === 72 ? 'right' : 'center'; c.fillText(s, X(t) + (t === 0 ? -14 : 0), h - 10); c.strokeStyle = '#d9ccb8'; c.beginPath(); c.moveTo(X(t), b1); c.lineTo(X(t), b1 + 5); c.stroke(); }
    c.strokeStyle = '#2b2118'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(X(L.t), t0 - 4); c.lineTo(X(L.t), b1); c.stroke(); for (const [y, col] of [[Y(M.w(L.t)), '#1c6ea6'], [Y2(M.c(L.t)), '#c4442b']]) { c.fillStyle = '#fff'; c.strokeStyle = col; c.lineWidth = 3; c.beginPath(); c.arc(X(L.t), y, 5.5, 0, TAU); c.fill(); c.stroke(); }
  }
  let bodyC = null, grC = null;

  // ================= 図鑑 =================
  function drawArts() { const box = $('rmArts'); if (!box.children.length) ARTS.forEach((a, i) => { const d = document.createElement('div'); d.innerHTML = '<canvas width="132" height="132"></canvas><small></small>'; box.appendChild(d); }); ARTS.forEach((a, i) => { const d = box.children[i], cv2 = d.firstChild, c = cv2.getContext('2d'), has = sv.art.includes(i); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, 132, 132); c.fillStyle = 'rgba(60,30,10,.2)'; c.beginPath(); c.arc(69, 72, 58, 0, TAU); c.fill(); let g = c.createRadialGradient(48, 44, 8, 66, 66, 62); g.addColorStop(0, has ? '#fffdf6' : '#eee4d2'); g.addColorStop(1, has ? '#ecdcb8' : '#d9cbb2'); c.fillStyle = g; c.beginPath(); c.arc(66, 66, 59, 0, TAU); c.fill(); c.strokeStyle = has ? '#b8382a' : '#c3b296'; c.lineWidth = 4; c.beginPath(); c.arc(66, 66, 55, 0, TAU); c.stroke(); c.translate(66, 66); if (has) { c.scale(46, 46); a.d(c); } else { c.fillStyle = '#a8977c'; c.font = '900 46px ' + FONT; c.textAlign = 'center'; c.textBaseline = 'middle'; c.fillText('？', 0, 3); } d.lastChild.textContent = has ? a.n : 'まだ'; }); $('rmArtN').textContent = sv.art.length + '／' + ARTS.length; }

  // ================= 入力 =================
  const bt = $('bTilt'); bt.addEventListener('pointerdown', e => { e.preventDefault(); try { bt.setPointerCapture(e.pointerId); } catch (x) { } setHold(true); }); for (const ev of ['pointerup', 'pointercancel', 'lostpointercapture']) bt.addEventListener(ev, () => setHold(false)); bt.addEventListener('contextmenu', e => e.preventDefault());
  bt.addEventListener('keydown', e => { if ((e.code === 'Space' || e.key === 'Enter') && !e.repeat) { e.preventDefault(); setHold(true); } }); bt.addEventListener('keyup', () => setHold(false));
  $('bMen').addEventListener('click', bite); $('bSpoon').addEventListener('click', spoon);
  const syncChips = () => { document.querySelectorAll('[data-kind]').forEach(b => { const on = +b.dataset.kind === G.k; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); document.querySelectorAll('[data-size]').forEach(b => { const on = +b.dataset.size === G.sz; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on); }); $('sConc').value = conc(); $('vConc').textContent = f2(conc()) + ' ％'; $('kNote').innerHTML = '<b>' + kd().name + '</b>：スープ ' + Math.round(soupG()) + ' g・こさ ' + f2(conc()) + ' ％。' + kd().note; };
  document.querySelectorAll('[data-kind]').forEach(b => b.addEventListener('click', () => { G.k = +b.dataset.kind; G.conc = 0; touch(); newBowl(); syncChips(); say('🍜 ' + kd().name + '、おまちどおさま。'); dirty = true; if (!RM) G.acts = [liftAct(false)]; }));
  document.querySelectorAll('[data-size]').forEach(b => b.addEventListener('click', () => { G.sz = +b.dataset.size; dirty = true; syncChips(); }));
  $('sConc').addEventListener('input', () => { G.conc = +$('sConc').value; dirty = true; syncChips(); });
  $('bAgain').addEventListener('click', () => { touch(); newBowl(); say('🍜 あたらしい1ぱい。画面の中なら、何ばい飲んでも塩分ゼロです。'); dirty = true; });
  function setMode(m) { G.mode = m; const e = m === 'eat'; $('mEat').classList.toggle('on', e); $('mCh').classList.toggle('on', !e); $('mEat').setAttribute('aria-pressed', e); $('mCh').setAttribute('aria-pressed', !e); $('boxEat').hidden = !e; $('boxCh').hidden = e; $('bMen').hidden = !e; $('bAgain').hidden = !e; $('bStop').hidden = e; $('boxG').hidden = !e; $('rmRes').hidden = true; touch(); if (e) { CH.on = false; G.k = 0; G.sz = 1; G.conc = 0; newBowl(); syncChips(); say('めんをすすって、スープは好きなところまで。'); } else chStart(CH.lv); dirty = true; }
  $('mEat').addEventListener('click', () => setMode('eat')); $('mCh').addEventListener('click', () => setMode('ch'));
  document.querySelectorAll('[data-lv]').forEach(b => b.addEventListener('click', () => { document.querySelectorAll('[data-lv]').forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); }); chStart(+b.dataset.lv); }));
  $('bStop').addEventListener('click', chStop); $('chNext').addEventListener('click', () => { if (CH.pts.length === 3) chStart(CH.lv); else { CH.i++; chRound(); } });
  document.querySelectorAll('[data-goal]').forEach(b => b.addEventListener('click', () => { L.goal = +b.dataset.goal; document.querySelectorAll('[data-goal]').forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); }); dirty = true; }));
  $('sOther').addEventListener('input', () => { L.other = +$('sOther').value; $('vOther').textContent = f1(L.other) + ' g'; dirty = true; }); $('sKg').addEventListener('input', () => { L.kg = +$('sKg').value; $('vKg').textContent = L.kg + ' kg'; dirty = true; });
  document.querySelectorAll('[data-x]').forEach(b => b.addEventListener('click', () => { const k = b.dataset.x; L[k] = !L[k]; b.classList.toggle('on', L[k]); b.setAttribute('aria-pressed', L[k]); if (k === 'veg' && L.veg) { b.classList.remove('shake'); void b.offsetWidth; b.classList.add('shake'); } dirty = true; }));
  $('sT').addEventListener('input', () => { L.t = +$('sT').value; L.play = false; plB(); dirty = true; }); const plB = () => { $('bPlay').textContent = L.play ? '⏸ とめる' : '▶ 3日間を早送り'; }; $('bPlay').addEventListener('click', () => { L.play = !L.play; if (L.play && L.t > K.TEND - 1) L.t = 0; plB(); });
  const shareText = () => { if (G.mode === 'ch') return 'ラーメンのスープ「ぴったりチャレンジ」（' + LV[CH.lv].name + '）じこベスト ' + sv.best[CH.lv] + '点／300点'; const c = cur(), n = started() ? c : parts(G.k, G.sz, 1, 1, conc()); return kd().name + '：' + (started() ? 'スープを' + Math.round(drunkFrac() * 100) + '％飲んで' : 'スープまで飲みほすと') + '食塩 ' + f1(n.total) + ' g（計算上のめやす）'; };

  // ================= ループ =================
  let vis = true, last = 0, raf = false, seen = false;
  bodyC = Cv('rmBody', drawBody); grC = Cv('rmGraph', drawGraph);
  // 動きが重い機械では、絵のこまかさを少し下げる
  function loop(ts) { if (document.hidden || !(bodyC.vis || grC.vis)) { raf = false; last = 0; return; } const dt = last ? Math.min(0.05, (ts - last) / 1000) : 1 / 60; last = ts;
    G.lab = 1;
    if (L.play) { L.t = Math.min(K.TEND, L.t + dt * K.TEND / 14); $('sT').value = L.t; if (L.t >= K.TEND) { L.play = false; plB(); } if (grC.vis) grC.draw(); }
    if (bodyC.vis && (!RM || bodyC.dirty || L.play)) { bodyC.dirty = false; bodyC.draw(); } requestAnimationFrame(loop); }
  function wake() { if (!raf) { raf = true; last = 0; requestAnimationFrame(loop); } }
  if (window.IntersectionObserver) { const io = new IntersectionObserver(es => { es.forEach(e => { if (e.target === bodyC.el) { bodyC.vis = e.isIntersecting; if (e.isIntersecting && !seen && !RM) { seen = true; L.t = 0; L.play = true; plB(); } } else grC.vis = e.isIntersecting; }); wake(); }, { threshold: 0.05 }); [bodyC.el, grC.el].forEach(e => io.observe(e)); } else bodyC.vis = grC.vis = true;
  document.addEventListener('visibilitychange', () => { if (!document.hidden) wake(); else setHold(false); });
  let rz = 0; window.addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { size(); dirty = true; wake(); }, 120); });
  size(); newBowl(); if (!RM) G.acts = [liftAct(false)]; syncChips(); drawArts(); calcLab(); size(); ui(true); wake();

  Object.assign(g, { G, K, KINDS, TOPS, NEGI, ARTS, CH, V0, THMAX, NB, depth, cur, newBowl, liftAct, bite, spoon, applyBite, setHold, setMode, touch, finishCheck, shareText, sync: syncChips, dirt() { dirty = true; }, get oil() { return oil; }, frame(dt) { const n = Math.ceil(dt / 0.012); for (let i = 0; i < n; i++) step(dt / n); visual(dt); ui(false); } });
  // ================= テスト用 =================
  window.__t = { K, KINDS, parts, model, LPG, depth, capV, V0, THMAX, G, L, CH, setMode, chStop, newBowl,
    seed(s) { R0 = rng(s); }, full: k => +parts(k, 1, 1, 1).total.toFixed(2), left0: k => +parts(k, 1, 0, 1).total.toFixed(2),
    drink(frac) { G.v = V0 * (1 - frac) - G.clingV; if (G.v < 0) G.v = 0; dirty = true; ui(true); return cur().total; },
    // 自動プレイ：人の見つもりのずれ（sd）と手をはなすおくれ（lag 秒）を入れて、本物と同じ計算で飲む
    auto(lv, n, sd, lag, sd0) { const keep = sv.best.slice(), r = rng(sd0 || 7), gs = () => Math.sqrt(-2 * Math.log(r() + 1e-9)) * Math.cos(TAU * r()); R0 = rng((sd0 || 7) + 99); let win = 0; const res = []; for (let g = 0; g < n; g++) { G.mode = 'ch'; chStart(lv); for (let q = 0; q < 3; q++) { const s = soupG() * conc() / 100, aim = CH.target + (lv ? gs() * sd * s : 0); setHold(true); let guard = 0; while (cur().soup < aim && guard++ < 5000) step(1 / 100); for (let t = 0; t < Math.max(0, lag + gs() * 0.05); t += 0.01) step(1 / 100); setHold(false); for (let t = 0; t < 0.6; t += 0.01) step(1 / 100); chStop(); if (q < 2) { CH.i++; chRound(); } } const sum = CH.pts.reduce((a, b) => a + b, 0); res.push(sum); if (sum >= K.WIN) win++; } sv.best = keep; save(); setMode('eat'); return { win: win / n, avg: Math.round(res.reduce((a, b) => a + b, 0) / n), min: Math.min(...res), max: Math.max(...res) }; },
    get s() { const c = cur(); return { mode: G.mode, kind: kd().id, bites: G.bites, left: +(G.v / V0).toFixed(3), th: +(G.th * 180 / PI).toFixed(1), total: +c.total.toFixed(3), soup: +c.soup.toFixed(3), noodle: c.noodle, top: c.top, cling: +c.cling.toFixed(3), done: G.done, art: G.art, arts: sv.art.length, best: sv.best, oil: oil.length, merged: G.merged || 0, morning: +M.morning.toFixed(3), max: +M.max.toFixed(3), cMax: +M.cMax.toFixed(2), t: +L.t.toFixed(1), target: CH.target, pts: CH.pts, msg: $('rmMsg').textContent }; } };
})();
