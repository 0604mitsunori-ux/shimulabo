// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_gakkou_tsukuru.py が作る
export const g = {};
(() => {
  const $ = id => document.getElementById(id), VW = g;
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const lerp = (a, b, t) => a + (b - a) * t;
  function rng(s) { s = s >>> 0; return () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
  const TAU = Math.PI * 2, PI = Math.PI;
  const RM = !!(window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches);
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP",sans-serif';

  // ---------- 設定（めやす）。Python 側の CFG と同じもの ----------
  const CFG = {"types":[{"id":"hall","n":"ろうか","e":"🟫","kind":"walk","bg":"#e9cf9c","tip":"子どもが歩く所。部屋どうしをつなぐ"},{"id":"yard","n":"校庭","e":"🏃","kind":"walk","bg":"#ecdcae","tip":"休み時間に遊ぶ所。歩いて通ることもできる"},{"id":"class","n":"教室","e":"✏️","kind":"room","tag":"教","bg":"#fff7e0","tip":"1マスが1クラス。置いた数だけ子どもがふえる"},{"id":"wc","n":"トイレ","e":"🚻","kind":"room","tag":"ト","bg":"#e0e7ff","tip":"休み時間に使う。1マスに1度に3人まで"},{"id":"gym","n":"体育館","e":"🏀","kind":"room","tag":"体","bg":"#f3d9a4","tip":"体育の授業で使う"},{"id":"pool","n":"プール","e":"🏊","kind":"room","tag":"プ","bg":"#7dd3fc","tip":"水泳の授業で使う"},{"id":"library","n":"図書室","e":"📖","kind":"room","tag":"図","bg":"#fde7c7","tip":"読書の授業と、休み時間に使う"},{"id":"science","n":"理科室","e":"🧪","kind":"room","tag":"理","bg":"#d9f2e6","tip":"理科の授業で使う"},{"id":"music","n":"音楽室","e":"🎹","kind":"room","tag":"音","bg":"#fbdcec","tip":"音楽の授業で使う"},{"id":"art","n":"図工室","e":"🎨","kind":"room","tag":"工","bg":"#e9e2fb","tip":"図工の授業で使う"},{"id":"lunch","n":"給食室","e":"🍲","kind":"room","tag":"給","bg":"#ffe3cf","tip":"給食当番が給食を取りに行く"},{"id":"nurse","n":"保健室","e":"🩹","kind":"room","tag":"保","bg":"#e3f6ff","tip":"けがや病気のときに行く"},{"id":"staff","n":"職員室","e":"📋","kind":"room","tag":"職","bg":"#e5e7eb","tip":"先生がじゅんびをする部屋"},{"id":"flower","n":"花だん","e":"🌷","kind":"deco","bg":"#bfe3a3","tip":"かざり。どこに置いてもよい"}],"subj":[{"id":"kokugo","n":"国語","room":"class","fun":0,"col":"#ef4444"},{"id":"sansu","n":"算数","room":"class","fun":0,"col":"#3b82f6"},{"id":"shakai","n":"社会","room":"class","fun":0,"col":"#a16207"},{"id":"eigo","n":"外国語","room":"class","fun":0,"col":"#0891b2"},{"id":"rika","n":"理科","room":"science","fun":0,"col":"#16a34a"},{"id":"ongaku","n":"音楽","room":"music","fun":1,"col":"#db2777"},{"id":"zuko","n":"図工","room":"art","fun":1,"col":"#7c3aed"},{"id":"taiiku","n":"体育","room":"gym","fun":1,"col":"#ea580c"},{"id":"suiei","n":"水泳","room":"pool","fun":1,"col":"#0284c7"},{"id":"dokusho","n":"読書","room":"library","fun":0,"col":"#b45309"}],"k":{"COLS":10,"ROWS":9,"GATE":84,"SEED":4107,"START_H":8,"T_ARR":25,"T_HR":15,"T_LES":45,"T_GAP":5,"T_REC":20,"T_LUNCH":45,"T_CLEAN":15,"T_BYE":10,"T_LEAVE":20,"ARR_SPAN":40,"LEAVE_SPAN":14,"DELAY":8,"LATE":6,"LOG":10,"CAP_OK":5,"CAP_MAX":9,"PAT":6,"WC_P":0.22,"WC_CAP":3,"WC_DW":4,"YARD_P":0.6,"LIB_P":0.1,"PLAY_MIN":10,"WANDER":0.5,"LUNCH_N":4,"LUNCH_DW":3,"LUNCH_LIM":30,"CLEAN_R":4,"SIZE0":28,"SIZE_MIN":10,"CLASS_MAX":35,"SIZE_OK":20,"Y_PER":14,"W_NEAR":5,"D_OK":6,"D_SPAN":10,"BAL_N":5,"FUN_N":2,"M_CLASS":20,"M_ROOM":45,"M_LIB":15,"M_BAL":20,"T_YARD":30,"T_PLAY":25,"T_GYM":6,"T_POOL":5,"T_FLOWER":4,"T_LUNCHP":15,"T_FUN":15,"A_NURSE":20,"A_STAFF":12,"A_LINK":20,"A_GATE":18,"A_WC":15,"A_CROWD":15,"Y_HALL":40,"Y_SIZE":20,"Y_YARD":20,"Y_WC":20},"start":[[4,7,"hall"],[4,6,"hall"],[4,5,"hall"],[1,4,"hall"],[2,4,"hall"],[3,4,"hall"],[4,4,"hall"],[5,4,"hall"],[6,4,"hall"],[7,4,"hall"],[2,3,"class"],[3,3,"class"],[5,3,"class"],[6,3,"class"],[7,5,"wc"],[1,6,"yard"],[1,7,"yard"],[2,6,"yard"],[2,7,"yard"],[3,6,"yard"],[3,7,"yard"]],"tt0":["kokugo","sansu","rika","taiiku","ongaku","shakai"]};
  const K = CFG.k, COLS = K.COLS, ROWS = K.ROWS, NC = COLS * ROWS, GATE = K.GATE;
  const TY = {}; CFG.types.forEach(t => { TY[t.id] = t; });
  const SB = {}; CFG.subj.forEach(s => { SB[s.id] = s; });
  const KEY = 'shimulabo-gakkou-tsukuru-v1';
  const NB = []; for (let c = 0; c < NC; c++) { const x = c % COLS, y = (c / COLS) | 0, a = []; if (y > 0) a.push(c - COLS); if (x < COLS - 1) a.push(c + 1); if (y < ROWS - 1) a.push(c + COLS); if (x > 0) a.push(c - 1); NB.push(a); }
  const isWalk = t => t === 'hall' || t === 'yard';
  const isRoom = t => !!t && TY[t].kind === 'room';

  // ---------- 状態 ----------
  const st = { g: [], tt: CFG.tt0.slice(), clean: 1, size: K.SIZE0, tool: 'hall', play: false, speed: 1.5, snd: false };
  let A = null, R0 = null, sim = null, fx = [], heat = new Float32Array(NC), acc = 0, TT = 0, domKey = '', hover = -1, msgT = -99, bellT = 0, ended = false;
  const disp = { tot: 0, parts: [0, 0, 0, 0], spark: 0 };
  function startGrid() { const g = new Array(NC).fill(''); CFG.start.forEach(([x, y, t]) => { g[y * COLS + x] = t; }); g[GATE] = 'hall'; return g; }
  function save() { if (VW.quiet) return; try { localStorage.setItem(KEY, JSON.stringify({ v: 1, g: st.g, tt: st.tt, clean: st.clean, size: st.size })); } catch (_) { } }
  function load() {
    try {
      const o = JSON.parse(localStorage.getItem(KEY) || 'null'); if (!o || o.v !== 1 || !Array.isArray(o.g) || o.g.length !== NC) return false;
      st.g = o.g.map(t => (t && TY[t]) ? t : ''); st.g[GATE] = 'hall';
      if (Array.isArray(o.tt) && o.tt.length === 6 && o.tt.every((s, i) => SB[s] || (i === 5 && s === 'none'))) st.tt = o.tt.slice();
      st.clean = o.clean ? 1 : 0; st.size = clamp(Math.round(+o.size) || K.SIZE0, K.SIZE_MIN, K.CLASS_MAX); return true;
    } catch (_) { return false; }
  }
  const periods = () => st.tt.filter(s => s !== 'none');

  // ---------- つながりを調べる ----------
  function bfs(src) { const d = new Int16Array(NC).fill(-1), q = []; src.forEach(c => { if (d[c] < 0) { d[c] = 0; q.push(c); } }); for (let i = 0; i < q.length; i++) { const c = q[i]; for (const n of NB[c]) if (d[n] < 0 && isWalk(st.g[n])) { d[n] = d[c] + 1; q.push(n); } } return d; }
  function analyze() {
    const reach = bfs([GATE]), F = {}, accs = {}, R = {}, ok = new Uint8Array(NC), yards = []; let nRoom = 0, nOk = 0, flower = 0, hallN = 0;
    for (let c = 0; c < NC; c++) {
      const t = st.g[c]; if (!t) continue;
      if (t === 'flower') { flower++; continue; }
      if (t === 'yard') { if (reach[c] >= 0) yards.push(c); continue; }
      if (t === 'hall') { if (reach[c] >= 0) hallN++; continue; }
      nRoom++; const a = NB[c].filter(n => isWalk(st.g[n]) && reach[n] >= 0);
      if (a.length) { nOk++; ok[c] = 1; accs[c] = a; F[c] = bfs(a); (R[t] = R[t] || []).push(c); }
    }
    const classes = R.class || [], cf = {};
    let gd = 0, near = 0; classes.forEach(c => { let m = 1e9, w = 1e9; for (const a of accs[c]) { if (reach[a] < m) m = reach[a]; for (const wc of (R.wc || [])) { const d = F[wc][a]; if (d >= 0 && d < w) w = d; } } gd += m + 1; if (w + 1 <= K.W_NEAR) near++; });
    A = { reach, F, acc: accs, R, ok, yards, yardN: yards.length, Fy: yards.length ? bfs(yards) : null, classes, nRoom, nOk, nUn: nRoom - nOk, flower, hallN,
      gateDist: classes.length ? gd / classes.length : 0, wcNear: classes.length ? near / classes.length : 0,
      cellF(c) { return cf[c] || (cf[c] = bfs([c])); } };
  }

  // ---------- 1日のシミュレーション（1こま＝30秒） ----------
  function buildPhases() {
    const P = []; let m = 0, prev = 0;
    const add = (kind, label, dur, gap, p) => { m += gap || 0; P.push({ kind, label, t0: m * 2, t1: (m + dur) * 2, as: prev * 2, p: p == null ? -1 : p }); m += dur; prev = m; };
    add('arrive', '登校', K.T_ARR); add('hr', '朝の会', K.T_HR);
    periods().forEach((s, i) => { add('lesson', `${i + 1}時間目`, K.T_LES, K.T_GAP, i); if (i === 1) add('recess', '中休み', K.T_REC); if (i === 3) { add('lunch', '給食', K.T_LUNCH); add('recess', '昼休み', K.T_REC); if (st.clean) add('clean', 'そうじ', K.T_CLEAN); } });
    add('bye', '帰りの会', K.T_BYE, K.T_GAP); add('leave', '下校', K.T_LEAVE); return P;
  }
  function makeSim() {
    const r = rng(K.SEED), n = st.size, kids = [];
    const cls = A.classes.map((cell, ci) => ({ cell, ci, kids: [], back: 0, dutyN: 0, due: 0, cur: '', near: [] }));
    cls.forEach(c => {
      const f = A.F[c.cell]; for (let x = 0; x < NC; x++) if (f[x] >= 0 && f[x] <= K.CLEAN_R && st.g[x] === 'hall') c.near.push(x);
      for (let i = 0; i < n; i++) { const k = { id: kids.length, ci: c.ci, si: i, home: c.cell, c: -1, p: -1, in: -1, dk: c.cell, dc: -1, spawn: Math.floor(r() * K.ARR_SPAN), wait: 0, dwell: 0, need: '', due: 0, cred: 0, after: null, duty: 0, play: 0, yw: 0, pat: 0, mv: 0, idle: 0, gone: false, hue: (c.ci * 67 + 205) % 360, ox: (r() - .5) * .56, oy: (r() - .5) * .56 }; kids.push(k); c.kids.push(k); }
    });
    const S = { lessonNeed: 0, lessonOK: 0, moveNeed: 0, moveOK: 0, walkT: 0, crowdT: 0, wcNeed: 0, wcOK: 0, yardWant: 0, yardOK: 0, lunchNeed: 0, lunchOK: 0, miss: {}, peak: 0 };
    const s = { t: 0, r, occ: new Int16Array(NC), ins: new Int16Array(NC), kids, cls, S, ph: buildPhases(), pi: -1, done: false, log: [], prevKind: '' };
    s.end = s.ph[s.ph.length - 1].t1; return s;
  }
  const posOf = k => k.in >= 0 ? A.acc[k.in][0] : (k.c >= 0 ? k.c : GATE);
  function nearRoom(type, pos, used) { let b = -1, bd = 1e9; for (const rm of (A.R[type] || [])) { if (used && used[rm]) continue; const d = A.F[rm][pos]; if (d >= 0 && d < bd) { bd = d; b = rm; } } return b; }
  function setDest(s, k, dk, dc) { k.dk = dk; k.dc = dc == null ? -1 : dc; k.idle = 0; k.dwell = 0; k.pat = 0; k.wait = Math.floor(s.r() * K.DELAY); }
  function go(s, k, dk, need, due, cred) {
    const S = s.S; S.moveNeed++; if (need === 'L') S.lessonNeed++;
    if (k.in >= 0 && k.in === dk) { S.moveOK++; if (need === 'L') S.lessonOK += cred; k.dk = dk; k.idle = 0; k.dwell = 0; return; }
    setDest(s, k, dk); k.need = need; k.due = due; k.cred = cred;
  }
  function credit(s, k) { if (!k.need) return; if (s.t <= k.due) { s.S.moveOK++; if (k.need === 'L') s.S.lessonOK += k.cred; } k.need = ''; }
  function assign(s, ph) {
    const { kids, cls, S, r } = s;
    if (s.prevKind === 'recess') for (const k of kids) { if (k.yw && k.play >= K.PLAY_MIN) S.yardOK++; k.yw = 0; }
    s.prevKind = ph.kind;
    for (const k of kids) { k.need = ''; k.after = null; k.duty = 0; k.play = 0; }
    if (ph.kind === 'arrive') { for (const k of kids) { k.need = 'M'; k.due = ph.t1 + K.LATE; S.moveNeed++; } cls.forEach(c => { c.cur = '登校'; }); return; }
    if (ph.kind === 'hr') { cls.forEach(c => { c.cur = '朝の会（教室）'; }); return; }
    if (ph.kind === 'bye') { for (const k of kids) go(s, k, k.home, 'M', ph.t0 + K.LATE, 0); cls.forEach(c => { c.cur = '帰りの会（教室）'; }); return; }
    if (ph.kind === 'leave') { for (const k of kids) { setDest(s, k, 'gate'); k.wait = Math.floor(r() * K.LEAVE_SPAN); } cls.forEach(c => { c.cur = '下校'; }); return; }
    if (ph.kind === 'lesson') {
      const per = periods(), used = {};
      cls.forEach(c => {
        const sid = per[(ph.p + c.ci) % per.length], sb = SB[sid], pos = A.acc[c.cell][0]; let dk = c.cell, cred = 1, where = '教室';
        if (sb.room !== 'class') {
          const b = nearRoom(sb.room, pos, used);
          if (b >= 0) { used[b] = 1; dk = b; where = TY[sb.room].n; }
          else if (sid === 'taiiku' && A.yardN) { dk = 'yard'; where = '校庭'; }
          else { cred = 0; S.miss[sid] = (S.miss[sid] || 0) + 1; where = `教室。${TY[sb.room].n}が${(A.R[sb.room] || []).length ? '足りない' : 'ない'}`; }
        }
        c.cur = `${sb.n}（${where}）`; for (const k of c.kids) go(s, k, dk, 'L', ph.t0 + K.LATE, cred);
      }); return;
    }
    if (ph.kind === 'recess') {
      for (const k of kids) {
        const wc = r() < K.WC_P, x = r(), act = x < K.YARD_P ? 'yard' : x < K.YARD_P + K.LIB_P ? 'lib' : 'stay', pos = posOf(k); let dk = k.home;
        if (act === 'yard') { S.yardWant++; if (A.yardN) { dk = 'yard'; k.yw = 1; } } else if (act === 'lib') { const b = nearRoom('library', pos); if (b >= 0) dk = b; }
        if (wc) { S.wcNeed++; const w = nearRoom('wc', pos); if (w >= 0) { k.after = dk; dk = w; } }
        setDest(s, k, dk);
      }
      cls.forEach(c => { c.cur = ph.label; }); return;
    }
    if (ph.kind === 'lunch') {
      S.lunchNeed += cls.length;
      cls.forEach(c => { c.back = 0; c.due = ph.t0 + K.LUNCH_LIM; const lr = nearRoom('lunch', A.acc[c.cell][0]); c.dutyN = lr >= 0 ? Math.min(K.LUNCH_N, c.kids.length) : 0;
        c.kids.forEach((k, i) => { if (i < c.dutyN) { setDest(s, k, lr); k.duty = 1; } else setDest(s, k, k.home); }); c.cur = '給食' + (lr < 0 ? '（給食室がなくて、とどかない）' : ''); });
      return;
    }
    if (ph.kind === 'clean') { cls.forEach(c => { c.kids.forEach((k, i) => { if (i % 3 === 0 && c.near.length) setDest(s, k, 'cell', c.near[Math.floor(r() * c.near.length)]); else setDest(s, k, k.home); }); c.cur = 'そうじ'; }); }
  }
  const fieldOf = k => k.dk === 'yard' ? A.Fy : k.dk === 'gate' ? A.reach : k.dk === 'cell' ? A.cellF(k.dc) : A.F[k.dk];
  function stepK(s, k) {
    if (k.gone) return; const { occ, ins, S, r } = s, g = st.g;
    if (k.c < 0) { if (s.t >= k.spawn) { k.c = k.p = GATE; occ[GATE]++; } return; }
    if (k.wait > 0) { k.wait--; k.mv = 0; k.p = k.c; return; }
    if (k.in >= 0) {
      if (k.dk === k.in) {
        if (k.dwell > 0 && --k.dwell === 0) {
          if (g[k.in] === 'wc') { k.dk = k.after == null ? k.home : k.after; k.after = null; }
          else if (k.duty === 1) { k.duty = 2; k.dk = k.home; }
        }
        return;
      }
      const f = fieldOf(k), ac = A.acc[k.in]; let b = ac[0], bd = 1e9; if (f) for (const a of ac) { const d = f[a]; if (d >= 0 && d < bd) { bd = d; b = a; } }
      if (g[k.in] === 'wc') ins[k.in]--;
      k.from = k.in; k.in = -1; k.c = k.p = b; occ[b]++; k.mv = 0; return;
    }
    const cell = k.c; k.p = cell; k.mv = 0;
    if (g[cell] === 'hall' && !k.idle) { S.walkT++; if (occ[cell] > K.CAP_OK) S.crowdT++; }
    const f = fieldOf(k); if (!f || f[cell] < 0) { k.idle = 1; return; }
    if (f[cell] === 0) {
      if (typeof k.dk === 'number') {
        const room = k.dk; if (g[room] === 'wc') { if (ins[room] >= K.WC_CAP) return; ins[room]++; S.wcOK++; k.dwell = K.WC_DW; }
        occ[cell]--; k.in = room; credit(s, k);
        if (k.duty === 1 && g[room] === 'lunch') k.dwell = K.LUNCH_DW;
        else if (k.duty === 2 && room === k.home) { k.duty = 0; const c = s.cls[k.ci]; c.back++; if (c.back === c.dutyN && s.t <= c.due) S.lunchOK++; }
        return;
      }
      if (k.dk === 'gate') { occ[cell]--; k.gone = true; return; }
      if (k.dk === 'yard') { credit(s, k); k.play++; if (r() < K.WANDER) { const o = NB[cell].filter(n => g[n] === 'yard' && A.reach[n] >= 0); if (o.length) { const n = o[Math.floor(r() * o.length)]; occ[cell]--; occ[n]++; k.c = n; k.mv = 1; } } return; }
      k.idle = 1; k.sweep = 1; return;
    }
    let nb = -1, bo = 1e9; for (const n of NB[cell]) if (f[n] === f[cell] - 1) { const o = occ[n] + r() * .9; if (o < bo) { bo = o; nb = n; } }
    if (nb < 0) return;
    if (g[nb] === 'hall' && occ[nb] >= K.CAP_MAX && k.pat < K.PAT) { k.pat++; return; }
    k.pat = 0; occ[cell]--; occ[nb]++; k.c = nb; k.mv = 1;
  }
  function tick(s) {
    while (s.pi + 1 < s.ph.length && s.t >= s.ph[s.pi + 1].as) { s.pi++; assign(s, s.ph[s.pi]); }
    const ks = s.kids; for (let i = 0; i < ks.length; i++) { ks[i].sweep = 0; stepK(s, ks[i]); }
    if (s.t % K.LOG === 0) { let a = 0, b = 0, y = 0, h = 0; for (const k of ks) { if (k.gone || k.c < 0) continue; if (k.in >= 0) { if (st.g[k.in] === 'class') a++; else b++; } else if (st.g[k.c] === 'yard') y++; else h++; } s.log.push([a, b, y, h]); if (a + b + y + h > s.S.peak) s.S.peak = a + b + y + h; }
    s.t++; if (s.t >= s.end) { if (s.prevKind === 'recess') { for (const k of ks) { if (k.yw && k.play >= K.PLAY_MIN) s.S.yardOK++; k.yw = 0; } } s.done = true; }
  }
  function runSilent() { const s = makeSim(); let g = 0; while (!s.done && g++ < 5000) tick(s); return s; }
  const phaseAt = (s, t) => { for (const p of s.ph) if (t >= p.t0 && t < p.t1) return p; return null; };
  const nextPhase = (s, t) => { for (const p of s.ph) if (p.t0 > t) return p; return null; };

  // ---------- 点数（それぞれ100点） ----------
  function score() {
    const S = R0.S, nC = A.classes.length, N = nC * st.size, has = t => !!(A.R[t] && A.R[t].length), per = periods();
    const rate = { lesson: S.lessonNeed ? S.lessonOK / S.lessonNeed : 0, crowd: S.walkT ? S.crowdT / S.walkT : 0, wc: S.wcNeed ? S.wcOK / S.wcNeed : 1, yard: S.yardWant ? S.yardOK / S.yardWant : 0, lunch: S.lunchNeed ? S.lunchOK / S.lunchNeed : 0, move: S.moveNeed ? S.moveOK / S.moveNeed : 0 };
    const yardR = N ? Math.min(1, A.yardN * K.Y_PER / N) : 0, distinct = new Set(per).size, fun = per.filter(s => SB[s].fun).length, z = nC ? 1 : 0;
    const it = {
      M: [['教室がある', z * K.M_CLASS, K.M_CLASS], ['正しい部屋で授業ができた', z * K.M_ROOM * rate.lesson, K.M_ROOM], ['図書室がある', z * (has('library') ? K.M_LIB : 0), K.M_LIB], ['時間わりのバランス', z * K.M_BAL * Math.min(1, distinct / K.BAL_N), K.M_BAL]],
      T: [['校庭の広さ', K.T_YARD * yardR, K.T_YARD], ['休み時間に外で遊べた', K.T_PLAY * rate.yard, K.T_PLAY], ['体育館・プール・花だん', z * ((has('gym') ? K.T_GYM : 0) + (has('pool') ? K.T_POOL : 0) + (A.flower ? K.T_FLOWER : 0)), K.T_GYM + K.T_POOL + K.T_FLOWER], ['給食が時間どおりにとどいた', K.T_LUNCHP * rate.lunch, K.T_LUNCHP], ['体を動かす・つくる教科', z * K.T_FUN * Math.min(1, fun / K.FUN_N), K.T_FUN]],
      A: [['保健室がある', z * (has('nurse') ? K.A_NURSE : 0), K.A_NURSE], ['職員室がある', z * (has('staff') ? K.A_STAFF : 0), K.A_STAFF], ['全部の部屋がつながっている', z * K.A_LINK * (A.nRoom ? A.nOk / A.nRoom : 0), K.A_LINK], ['校門から教室が遠すぎない', z * K.A_GATE * clamp(1 - (A.gateDist - K.D_OK) / K.D_SPAN, 0, 1), K.A_GATE], ['トイレが近い', K.A_WC * A.wcNear, K.A_WC], ['ろうかがこみすぎない', z * K.A_CROWD * (1 - rate.crowd), K.A_CROWD]],
      Y: [['ろうかのゆとり', z * K.Y_HALL * (1 - rate.crowd), K.Y_HALL], ['1クラスの人数', z * K.Y_SIZE * clamp((K.CLASS_MAX - st.size) / (K.CLASS_MAX - K.SIZE_OK), 0, 1), K.Y_SIZE], ['校庭のゆとり', K.Y_YARD * yardR, K.Y_YARD], ['トイレに行けた', z * (has('wc') ? K.Y_WC * rate.wc : 0), K.Y_WC]],
    };
    const sum = a => a.reduce((p, q) => p + q[1], 0), M = sum(it.M), T = sum(it.T), Aa = sum(it.A), Y = sum(it.Y);
    return { M, T, A: Aa, Y, total: (M + T + Aa + Y) / 4, it, rate, yardR, kids: N, classes: nC };
  }
  function relayout(keepT) {
    analyze(); R0 = runSilent();
    const t0 = (keepT && sim) ? Math.min(sim.t, R0.end - 1) : 0; sim = makeSim(); let g = 0; while (sim.t < t0 && g++ < 5000) tick(sim);
    if (!keepT) { ended = false; acc = 0; } domKey = '';
  }

  // ---------- 置く・消す ----------
  function say(s) { $('gtNote').textContent = s; msgT = TT; }
  function placeAt(c, tool, quiet) {
    if (c < 0 || c >= NC) return false;
    if (c === GATE) { if (!quiet) say('校門は動かせません。校門から、ろうかをつなげていきましょう。'); return false; }
    const cur = st.g[c];
    if (tool === 'erase' || cur === tool) { if (!cur) return false; st.g[c] = ''; if (!quiet) { say(`${TY[cur].n}を消しました。`); beep(300, .05); } }
    else { if (!TY[tool]) return false; st.g[c] = tool; if (!quiet) beep(TY[tool].kind === 'room' ? 660 : 520, .05); }
    relayout(true); save();
    const t = st.g[c];
    if (!quiet && t && isRoom(t) && !A.ok[c]) say(`${TY[t].n}を置きました。でも、まだつながっていません。となりにろうかを置いて、校門までつなげましょう。`);
    else if (!quiet && t) say(t === 'class' ? `教室を置きました。${A.classes.length}クラス・子ども${A.classes.length * st.size}人の学校です。` : `${TY[t].n}を置きました。`);
    return true;
  }

  // ---------- 音（はじめはオフ） ----------
  let AC = null;
  function tone(f, at, d) { try { const o = AC.createOscillator(), g = AC.createGain(); o.type = 'sine'; o.frequency.value = f; g.gain.setValueAtTime(.0001, AC.currentTime + at); g.gain.exponentialRampToValueAtTime(.08, AC.currentTime + at + .03); g.gain.exponentialRampToValueAtTime(.001, AC.currentTime + at + d); o.connect(g); g.connect(AC.destination); o.start(AC.currentTime + at); o.stop(AC.currentTime + at + d + .05); } catch (_) { } }
  function audio() { if (!st.snd) return false; try { AC = AC || new (window.AudioContext || window.webkitAudioContext)(); if (AC.state === 'suspended') AC.resume(); return true; } catch (_) { return false; } }
  function beep(f, d) { if (audio()) tone(f, 0, d + .08); }
  function chime() { bellT = 1; if (audio() && st.speed <= 30) [659.3, 523.3, 587.3, 392].forEach((f, i) => tone(f, i * .42, .6)); }

  // ---------- 絵 ----------
  function fit(c, h) { const w = c.clientWidth || 600; if (h) { const hs = Math.round(h) + 'px'; if (c.style.height !== hs) { c.style.height = hs; c.style.aspectRatio = 'auto'; } } const hh = h || c.clientHeight || 300, d = Math.min(2, window.devicePixelRatio || 1); if (c.width !== Math.round(w * d) || c.height !== Math.round(hh * d)) { c.width = Math.round(w * d); c.height = Math.round(hh * d); } const g = c.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); return [w, hh, g]; }
  function rr(g, x, y, w, h, r) { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); }
  function poly(g, p, fill, stroke, lw) { g.beginPath(); for (let i = 0; i < p.length; i += 2) i ? g.lineTo(p[i], p[i + 1]) : g.moveTo(p[i], p[i + 1]); g.closePath(); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 1; g.stroke(); } }
  function line(g, p, col, lw) { g.beginPath(); for (let i = 0; i < p.length; i += 2) i ? g.lineTo(p[i], p[i + 1]) : g.moveTo(p[i], p[i + 1]); g.strokeStyle = col; g.lineWidth = lw || 1; g.lineCap = 'round'; g.lineJoin = 'round'; g.stroke(); }
  function circ(g, x, y, r, fill, stroke, lw) { g.beginPath(); g.arc(x, y, r, 0, TAU); if (fill) { g.fillStyle = fill; g.fill(); } if (stroke) { g.strokeStyle = stroke; g.lineWidth = lw || 1; g.stroke(); } }
  function ell(g, x, y, a, b, rot, fill) { g.beginPath(); g.ellipse(x, y, a, b, rot || 0, 0, TAU); g.fillStyle = fill; g.fill(); }
  function star(g, x, y, r, col) { g.beginPath(); for (let i = 0; i < 10; i++) { const a = -PI / 2 + i * PI / 5, q = i % 2 ? r * .45 : r; g.lineTo(x + Math.cos(a) * q, y + Math.sin(a) * q); } g.closePath(); g.fillStyle = col; g.fill(); }
  // 学校の絵は3D（view3d.js）がかく。ここは計算とグラフだけ
  const PCOL = { arrive: '#94a3b8', hr: '#fcd34d', lesson: '#60a5fa', recess: '#4ade80', lunch: '#fb923c', clean: '#c4b5fd', bye: '#fcd34d', leave: '#94a3b8' };
  function clock(t) { const m = K.START_H * 60 + Math.floor(t / 2); return Math.floor(m / 60) + ':' + String(m % 60).padStart(2, '0'); }
  const PARTS = [['M', 'まなび', '#3b82f6'], ['T', 'たのしさ', '#f59e0b'], ['A', 'あんぜん', '#10b981'], ['Y', 'ゆとり', '#8b5cf6']];
  function drawMeter(dt, sc) {
    const [W, Hh, g] = fit($('gtMeter')), tall = W < 520, k = RM ? 1 : clamp(dt * 5, 0, 1);
    if (sc.total > disp.tot + .4 && !RM) disp.spark = 1; disp.tot = lerp(disp.tot, sc.total, k); PARTS.forEach((p, i) => { disp.parts[i] = lerp(disp.parts[i], sc[p[0]], k); }); disp.spark = Math.max(0, disp.spark - dt * .8);
    g.clearRect(0, 0, W, Hh); g.fillStyle = '#f7fcf2'; g.fillRect(0, 0, W, Hh);
    const gw = tall ? W : W * .44, gh = tall ? Hh * .52 : Hh, cx = gw / 2, R = Math.min(gw * .4, gh * .62), cy = gh * .5 + R * .52;
    [[0, 40, '#fca5a5'], [40, 70, '#fde68a'], [70, 100, '#86efac']].forEach(([a, b, col]) => { g.beginPath(); g.arc(cx, cy, R, PI + PI * a / 100, PI + PI * b / 100); g.strokeStyle = col; g.lineWidth = R * .2; g.lineCap = 'butt'; g.stroke(); });
    for (let i = 0; i <= 10; i++) { const a = PI + PI * i / 10; line(g, [cx + Math.cos(a) * R * .86, cy + Math.sin(a) * R * .86, cx + Math.cos(a) * R * .78, cy + Math.sin(a) * R * .78], '#365314', i % 5 ? 1 : 2); }
    g.fillStyle = '#365314'; g.font = `700 ${Math.max(9, R * .1)}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; [0, 100].forEach(v => { const a = PI + PI * v / 100; g.fillText(v, cx + Math.cos(a) * R * .66, cy + Math.sin(a) * R * .66); });
    const na = PI + PI * clamp(disp.tot, 0, 100) / 100; line(g, [cx - Math.cos(na) * R * .08, cy - Math.sin(na) * R * .08, cx + Math.cos(na) * R * .84, cy + Math.sin(na) * R * .84], '#b91c1c', Math.max(2.5, R * .035)); circ(g, cx, cy, R * .08, '#23411a');
    if (disp.spark > 0) for (let i = 0; i < 6; i++) { const a = na + (i - 2.5) * .22, r2 = R * (1.02 + (1 - disp.spark) * .25); g.globalAlpha = disp.spark; star(g, cx + Math.cos(a) * r2, cy + Math.sin(a) * r2, R * .05, '#f59e0b'); } g.globalAlpha = 1;
    const sy = cy + R * .26, sr = Math.min(R * .13, gw * .05), st5 = disp.tot / 20;
    for (let i = 0; i < 5; i++) { const x = cx + (i - 2) * sr * 2.3; star(g, x, sy, sr, '#e5e7eb'); const f = clamp(st5 - i, 0, 1); if (f > 0) { g.save(); g.beginPath(); g.rect(x - sr, sy - sr, sr * 2 * f, sr * 2); g.clip(); star(g, x, sy, sr, '#f59e0b'); g.restore(); } }
    g.fillStyle = '#23411a'; g.font = `900 ${R * .3}px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(Math.round(disp.tot) + '点', cx, cy - R * .3);
    g.font = `700 ${Math.max(10, R * .11)}px ${FONT}`; g.fillText('総合点', cx, cy - R * .54);
    const bx = tall ? 14 : gw + 6, bw = (tall ? W : W - gw) - 28, by0 = tall ? gh + 4 : Hh * .1, bh = ((tall ? Hh - gh : Hh * .82) - 6) / 4, fs = clamp(bh * .3, 10, 14);
    PARTS.forEach((p, i) => {
      const y = by0 + i * bh, v = disp.parts[i]; g.fillStyle = '#374151'; g.font = `800 ${fs}px ${FONT}`; g.textAlign = 'left'; g.textBaseline = 'middle'; g.fillText(p[1], bx, y + bh * .28);
      g.textAlign = 'right'; g.fillText(`${v.toFixed(1)} / 100`, bx + bw, y + bh * .28);
      const hh = Math.min(bh * .3, 16); g.fillStyle = '#e5e7eb'; rr(g, bx, y + bh * .52, bw, hh, hh / 2); g.fill(); const fw = bw * clamp(v / 100, 0, 1); if (fw > 1) { g.fillStyle = p[2]; rr(g, bx, y + bh * .52, Math.max(fw, hh), hh, hh / 2); g.fill(); }
    });
  }
  const LCOL = ['#60a5fa', '#a78bfa', '#4ade80', '#fbbf24'], LNAME = ['教室', 'とくべつな部屋', '校庭', 'ろうか'];
  function drawDay() {
    const [W, Hh, g] = fit($('gtDay')), L = R0.log, n = L.length; g.clearRect(0, 0, W, Hh); g.fillStyle = '#fff'; g.fillRect(0, 0, W, Hh);
    const mx = Math.max(1, R0.S.peak);
    if (!A.classes.length) { g.fillStyle = '#64748b'; g.font = `700 13px ${FONT}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText('教室を置くと、ここに1日のグラフが出ます', W / 2, Hh / 2); return; }
    const Lp = 34, Rp = 8, T = 30, B = 34, pw = W - Lp - Rp, ph = Hh - T - B, X = i => Lp + pw * (i * K.LOG) / R0.end, Yv = v => T + ph * (1 - v / mx);
    g.font = `700 10px ${FONT}`; g.textBaseline = 'middle';
    for (let i = 0; i <= 2; i++) { const y = T + ph * (1 - i / 2); g.strokeStyle = '#e2e8f0'; g.lineWidth = 1; g.beginPath(); g.moveTo(Lp, y); g.lineTo(Lp + pw, y); g.stroke(); g.fillStyle = '#475569'; g.textAlign = 'right'; g.fillText(Math.round(mx * i / 2), Lp - 4, y); }
    const base = new Array(n).fill(0);
    for (let s = 0; s < 4; s++) { g.beginPath(); for (let i = 0; i < n; i++) g.lineTo(X(i), Yv(base[i] + L[i][s])); for (let i = n - 1; i >= 0; i--) g.lineTo(X(i), Yv(base[i])); g.closePath(); g.fillStyle = LCOL[s]; g.fill(); for (let i = 0; i < n; i++) base[i] += L[i][s]; }
    for (const p of R0.ph) { const x0 = Lp + pw * p.t0 / R0.end, x1 = Lp + pw * p.t1 / R0.end; g.fillStyle = PCOL[p.kind]; g.fillRect(x0, T + ph + 3, Math.max(1, x1 - x0 - 1), 6); }
    g.fillStyle = '#475569'; g.textAlign = 'center'; g.textBaseline = 'top'; const step = W < 420 ? 2 : 1; for (let h = K.START_H, j = 0; h * 60 <= K.START_H * 60 + R0.end / 2; h++, j++) { if (j % step) continue; const x = Lp + pw * ((h - K.START_H) * 120) / R0.end; g.fillText(h + '時', x, T + ph + 12); }
    if (sim && sim.t > 0 && !ended) { const x = Lp + pw * Math.min(sim.t, R0.end) / R0.end; g.strokeStyle = '#111827'; g.lineWidth = 1.5; g.beginPath(); g.moveTo(x, T - 3); g.lineTo(x, T + ph + 9); g.stroke(); }
    g.textBaseline = 'middle'; g.textAlign = 'left'; let lx = Lp; const fs = W < 420 ? 10 : 11.5; g.font = `800 ${fs}px ${FONT}`; LNAME.forEach((nm, i) => { g.fillStyle = LCOL[i]; g.fillRect(lx, 8, 10, 10); g.fillStyle = '#374151'; g.fillText(nm, lx + 13, 13.5); lx += 13 + g.measureText(nm).width + 10; });
  }

  // ---------- 文字の表示 ----------
  const starTxt = p => { const n = clamp(Math.round(p / 20), 0, 5); return '★'.repeat(n) + '☆'.repeat(5 - n); };
  const word = v => v >= 85 ? 'とてもよい' : v >= 70 ? 'よい' : v >= 50 ? 'まあまあ' : v >= 30 ? 'もう少し' : 'これから';
  function advice(sc) {
    const has = t => !!(A.R[t] && A.R[t].length), S = R0.S;
    if (!A.classes.length) return (st.g.indexOf('class') >= 0) ? '教室が校門とつながっていません。教室のとなりにろうかを置いて、校門までつなげましょう。' : 'まず教室を置きましょう。教室1つが1クラスです。';
    if (A.nUn) return `つながっていない部屋が${A.nUn}こあります（赤い「！」）。となりにろうかを置いて、校門までつなげましょう。`;
    const miss = Object.keys(S.miss); if (miss.length) { const s = SB[miss[0]], r = TY[s.room]; return `時間わりに${s.n}がありますが、${r.n}が${has(s.room) ? '足りません。もう1つ置くか、時間わりを見直しましょう' : 'ありません。' + r.n + 'を置きましょう'}。`; }
    if (!has('wc')) return 'トイレがありません。休み時間にこまる子が出ます。教室の近くに置きましょう。';
    if (!A.yardN) return '校庭がありません。休み時間に外で遊べるように、校庭を置きましょう。';
    if (!has('nurse')) return '保健室がありません。けがをしたときのために置きましょう（あんぜん＋' + K.A_NURSE + '点）。';
    if (!has('lunch')) return '給食室がありません。給食がとどくように置きましょう。';
    if (!has('library')) return '図書室を置くと、まなびの点が上がり、休み時間の行き先もふえます。';
    if (!has('staff')) return '職員室を置くと、あんぜんの点が上がります。';
    if (sc.rate.crowd > .2) return `ろうかがこんでいます（こんだ時間 ${(sc.rate.crowd * 100).toFixed(0)}%）。ろうかを2列にするか、回り道を作りましょう。`;
    if (sc.rate.lunch < 1) return '給食が時間どおりにとどかないクラスがあります。給食室を教室の近くに置きましょう。';
    if (sc.rate.wc < .85) return `トイレに行けなかった子がいます（行けた割合 ${(sc.rate.wc * 100).toFixed(0)}%）。トイレをふやすか、教室の近くに置きましょう。`;
    if (sc.yardR < 1) return `校庭がせまいようです。子ども${sc.kids}人には、校庭が${Math.ceil(sc.kids / K.Y_PER)}マスあるとゆとりが出ます（設定）。`;
    if (A.wcNear < 1) return 'トイレから遠い教室があります。そのあたりにもトイレを置きましょう。';
    if (sc.rate.yard < .9) return '休み時間に、校庭でじゅうぶん遊べない子がいます。校庭を教室の近くに置きましょう。';
    if (st.size > K.SIZE_OK + 4) return '1クラスの人数をへらすと、ゆとりの点が上がります。';
    return 'とてもいい学校です！ 時間わりを変えたり、教室をふやしたりして、ためしてみましょう。';
  }
  const areaH = n => n <= 0 ? 0 : n <= 40 ? 500 : n <= 480 ? 500 + 5 * (n - 40) : 2700 + 3 * (n - 480);
  const areaY = n => n <= 0 ? 0 : n <= 240 ? 2400 : n <= 720 ? 2400 + 10 * (n - 240) : 7200;
  function shareText(sc) { sc = sc || score(); return `🏫 わたしの学校：総合 ${starTxt(sc.total)} ${sc.total.toFixed(0)}点（まなび${sc.M.toFixed(0)}・たのしさ${sc.T.toFixed(0)}・あんぜん${sc.A.toFixed(0)}・ゆとり${sc.Y.toFixed(0)}）。${sc.classes}クラス・子ども${sc.kids}人。教室と校庭をならべて、自分だけの学校を作ろう！`; }
  function renderDom(sc) {
    const key = [sc.total.toFixed(2), sc.kids, st.tool, st.play, st.speed, st.snd, st.clean, st.tt.join(), A.nUn, ended, sim ? sim.pi : -1, st.g.join('').length].join('|');
    if (key === domKey) return; domKey = key;
    [['M', 'sM'], ['T', 'sT'], ['A', 'sA'], ['Y', 'sY']].forEach(([k, id]) => { $(id).textContent = sc[k].toFixed(0) + '点'; $(id + 'S').textContent = word(sc[k]); });
    $('gtPlay').textContent = st.play ? '⏸ 止める' : ended ? '▶ もう一度チャイムを鳴らす' : (sim && sim.t > 0 ? '▶ つづきを見る' : '▶ チャイムを鳴らす');
    $('gtSnd').textContent = st.snd ? '🔊 音：オン' : '🔇 音：オフ'; $('gtSnd').setAttribute('aria-pressed', st.snd ? 'true' : 'false');
    document.querySelectorAll('#gtTools button').forEach(b => { const on = b.dataset.v === st.tool; b.classList.toggle('on', on); b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    document.querySelectorAll('#gtSpeed button').forEach(b => b.classList.toggle('on', +b.dataset.v === st.speed));
    document.querySelectorAll('#gtClean button').forEach(b => b.classList.toggle('on', +b.dataset.v === st.clean));
    const T = TY[st.tool]; $('gtToolInfo').innerHTML = st.tool === 'erase' ? '<b>🧹 けす</b>：タップした所のものを消します。' : `<b>${T.e} ${T.n}</b>：${T.tip}`;
    $('gtSizeV').textContent = st.size + '人'; $('gtSizeS').textContent = `教室 ${sc.classes}こ × ${st.size}人 ＝ 子ども ${sc.kids}人。公立小学校の標準は、1クラス${K.CLASS_MAX}人までです（法律）。`;
    if (TT - msgT > 6 || !$('gtNote').textContent) $('gtNote').textContent = advice(sc);
    const ph = sim ? (phaseAt(sim, sim.t) || nextPhase(sim, sim.t)) : null;
    $('gtNow').innerHTML = !A.classes.length ? 'クラスがまだありません。教室を置いて、ろうかで校門までつなげましょう。' : ended ? '<b>下校しました。</b>「もう一度チャイムを鳴らす」で、また朝からはじまります。' : `<b>${ph ? ph.label : ''}</b>　` + sim.cls.slice(0, 8).map(c => `${c.ci + 1}組：${c.cur || '―'}`).join('／') + (sim.cls.length > 8 ? ` ほか${sim.cls.length - 8}クラス` : '');
    const NM = { M: '📘 まなび', T: '🎈 たのしさ', A: '🛟 あんぜん', Y: '🍃 ゆとり（こみぐあい）' };
    $('gtBreak').innerHTML = '<table><thead><tr><th>項目</th><th>点</th><th>満点</th></tr></thead><tbody>' + ['M', 'T', 'A', 'Y'].map(k => `<tr class="sec"><td colspan="3">${NM[k]}：${sc[k].toFixed(1)}点</td></tr>` + sc.it[k].map(r => `<tr><td>${r[0]}</td><td>${r[1].toFixed(1)}</td><td>${r[2]}</td></tr>`).join('')).join('') + `<tr><td><b>総合点（4つの平均）</b></td><td><b>${sc.total.toFixed(1)}</b></td><td>100</td></tr></tbody></table>`;
    const has = t => !!(A.R[t] && A.R[t].length), li = (ok, a, b) => `<li class="${ok ? 'ok' : 'ng'}"><i>${ok ? '✓' : '×'}</i><span>${a}<small>${b}</small></span></li>`;
    $('gtLaw').innerHTML = li(sc.classes > 0, `教室：${sc.classes}こ`, '小学校設置基準 第9条（校舎に少なくともそなえる）') + li(has('library'), '図書室', '小学校設置基準 第9条・学校図書館法 第3条') + li(has('nurse'), '保健室', '小学校設置基準 第9条・学校保健安全法 第7条')
      + li(has('staff'), '職員室', '小学校設置基準 第9条') + li(has('gym'), '体育館', '小学校設置基準 第10条') + li(A.yardN > 0, `運動場（校庭）：${A.yardN}マス`, '小学校設置基準 第8条')
      + li(st.size <= K.CLASS_MAX, `1クラス ${st.size}人（標準は${K.CLASS_MAX}人まで）`, '公立義務教育諸学校の学級編制及び教職員定数の標準に関する法律 第3条')
      + (sc.kids ? `<li class="ok"><i>📐</i><span>子ども${sc.kids}人の小学校の面積の基準：校舎 ${areaH(sc.kids).toLocaleString('ja-JP')}平方メートル以上・運動場 ${areaY(sc.kids).toLocaleString('ja-JP')}平方メートル以上<small>小学校設置基準 別表の式に当てはめた数字</small></span></li>` : '');
    $('gtEnd').innerHTML = sc.classes ? `今の学校は <b>${sc.classes}クラス・子ども${sc.kids}人</b>。総合点は <b>${starTxt(sc.total)} ${sc.total.toFixed(1)}点</b> です。正しい部屋で授業ができた割合 <b>${(sc.rate.lesson * 100).toFixed(0)}%</b>、ろうかでこんだ時間 <b>${(sc.rate.crowd * 100).toFixed(0)}%</b>、トイレに行けた割合 <b>${(sc.rate.wc * 100).toFixed(0)}%</b>、校庭で遊べた割合 <b>${(sc.rate.yard * 100).toFixed(0)}%</b>。${advice(sc)}` : advice(sc);
    drawDay();
  }

  // ---------- 動かす ----------
  let last = 0, dayT = -1; const hOcc = new Int16Array(NC);
  function loop(ts) {
    const dt = Math.min(.1, (ts - last) / 1000 || .016); last = ts; TT += dt;
    if (st.play && sim && A.classes.length) {
      acc += dt * (VW.spd ? VW.spd(st.speed) : st.speed); let n = 0;
      while (acc >= 1 && n++ < 200 && !sim.done) {
        acc -= 1; tick(sim);
        for (const p of sim.ph) if (p.t0 === sim.t && p.kind !== 'arrive' && p.kind !== 'leave') { chime(); if (!RM && fx.length < 30) A.classes.slice(0, 6).forEach(c => VW.fx?.(c) || fx.push({ c, ch: '♪', col: '#be185d', life: 1, ox: 0 })); }
      }
      if (acc > 1) acc = 1;
      if (sim.done) { st.play = false; ended = true; domKey = ''; say('下校しました。1日がおわりました。置き方や時間わりを変えて、もう一度チャイムを鳴らしてみましょう。'); }
    } else if (st.play) { st.play = false; domKey = ''; }
    const hk = RM ? 1 : clamp(dt * 5, 0, 1); hOcc.fill(0); if (sim && !ended) for (const k of sim.kids) if (!k.gone && k.in < 0 && k.c >= 0 && !k.sweep) hOcc[k.c]++;   // そうじ中の子は、こみぐあいの色に入れない
    for (let c = 0; c < NC; c++) heat[c] = lerp(heat[c], hOcc[c], hk);
    for (const f of fx) f.life -= dt * 1.1; fx = fx.filter(f => f.life > 0); bellT = Math.max(0, bellT - dt * .5);
    const sc = score(); drawMeter(dt, sc); renderDom(sc);
    if (sim && sim.t !== dayT && (sim.t % 6 === 0 || !st.play)) { dayT = sim.t; drawDay(); }
    requestAnimationFrame(loop);
  }

  // ---------- そうさ ----------
  const tb = $('gtTools'), mk = (v, label) => `<button type="button" data-v="${v}" aria-pressed="false">${label}</button>`;
  const tl = k => CFG.types.filter(t => t.kind === k).map(t => mk(t.id, `${t.e} ${t.n}`)).join('');
  tb.innerHTML = '<span class="gt-lab">歩く所</span>' + tl('walk') + mk('erase', '🧹 けす') + '<span class="gt-lab">部屋</span>' + tl('room') + tl('deco');
  tb.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.tool = b.dataset.v; domKey = ''; msgT = -99; });
  $('gtSpeed').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.speed = +b.dataset.v; domKey = ''; });
  $('gtClean').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.clean = +b.dataset.v; relayout(false); save(); });
  function buildTT() { $('gtTT').innerHTML = st.tt.map((s, i) => `<label>${i + 1}時間目<select data-i="${i}" aria-label="${i + 1}時間目の教科">${CFG.subj.map(x => `<option value="${x.id}"${x.id === s ? ' selected' : ''}>${x.n}</option>`).join('')}${i === 5 ? `<option value="none"${s === 'none' ? ' selected' : ''}>なし</option>` : ''}</select></label>`).join(''); }
  $('gtTT').addEventListener('change', e => { const s = e.target.closest('select'); if (!s) return; st.tt[+s.dataset.i] = s.value; relayout(false); save(); say('時間わりを変えました。朝からやり直します。'); });
  $('gtSize').addEventListener('input', e => { st.size = clamp(+e.target.value, K.SIZE_MIN, K.CLASS_MAX); relayout(false); save(); });
  function restart() { sim = makeSim(); ended = false; acc = 0; fx = []; domKey = ''; }
  $('gtPlay').addEventListener('click', () => { if (!A.classes.length) { say('教室がまだありません。教室を置いて、ろうかで校門までつなげてから、チャイムを鳴らしましょう。'); return; } if (ended || (sim && sim.done)) restart(); st.play = !st.play; if (st.play && sim.t === 0) chime(); domKey = ''; });
  $('gtAgain').addEventListener('click', () => { restart(); st.play = false; say('朝8時にもどしました。'); });
  $('gtSnd').addEventListener('click', () => { st.snd = !st.snd; domKey = ''; beep(700, .08); });
  function twice(id, label, fn) { let armed = 0; $(id).addEventListener('click', () => { const b = $(id); if (Date.now() - armed < 3500) { armed = 0; b.textContent = label; fn(); } else { armed = Date.now(); b.textContent = 'もう一度おすと実行します'; setTimeout(() => { if (armed && Date.now() - armed >= 3400) { armed = 0; b.textContent = label; } }, 3500); } }); }
  twice('gtClear', '🧹 ぜんぶ消す', () => { for (let c = 0; c < NC; c++) if (c !== GATE) st.g[c] = ''; st.play = false; relayout(false); save(); say('ぜんぶ消しました。校門から、ろうかを置いていきましょう。'); });
  function resetAll() { st.g = startGrid(); st.tt = CFG.tt0.slice(); st.clean = 1; st.size = K.SIZE0; st.play = false; $('gtSize').value = st.size; buildTT(); relayout(false); save(); }
  twice('gtRe', '↩ はじめから', () => { resetAll(); say('はじめの学校にもどしました。'); });
  window.addEventListener('resize', () => { domKey = ''; });
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  // ---------- はじめる ----------
  if (!load()) st.g = startGrid();
  $('gtSize').value = st.size; buildTT(); relayout(false); st.play = !RM && A.classes.length > 0; disp.tot = score().total;
  { const m = /^#tick=(\d+)$/.exec(location.hash || ''); if (m && sim) { let n = Math.min(+m[1], sim.end - 1); while (sim.t < n) tick(sim); st.play = false; } }   // テスト用：#tick=300 で、その時こくの様子から始める
  requestAnimationFrame(loop);
  const r2 = v => +v.toFixed(2);
  const brk = () => { const s = score(); return { total: r2(s.total), manabi: r2(s.M), tanoshisa: r2(s.T), anzen: r2(s.A), yutori: r2(s.Y), classes: s.classes, kids: s.kids, rates: { lesson: r2(s.rate.lesson), crowd: r2(s.rate.crowd), wc: r2(s.rate.wc), yard: r2(s.rate.yard), lunch: r2(s.rate.lunch), onTime: r2(s.rate.move) }, items: s.it }; };
  Object.assign(g, { CFG, K, COLS, ROWS, NC, GATE, NB, TY, SB, st, placeAt, resetAll, score, clock, starTxt, relayout, tick, shareText, startGrid, isRoom, redo() { domKey = ''; }, phase() { const p = sim ? phaseAt(sim, sim.t) : null; return !A.classes.length ? '' : ended ? '下校しました' : p ? p.label : 'いどう'; }, getSim: () => ({ sim, acc, ended }), putSim(o) { sim = o.sim; acc = o.acc; ended = o.ended; fx = []; domKey = ''; dayT = -1; } });
  const RO = { A: () => A, sim: () => sim, R0: () => R0, heat: () => heat, acc: () => acc, TT: () => TT, RM: () => RM, ended: () => ended }; for (const k in RO) Object.defineProperty(g, k, { get: RO[k] });
  window.__t = {
    CFG,
    // place(type, x, y)：type は 'hall' 'yard' 'class' 'wc' 'gym' 'pool' 'library' 'science' 'music' 'art' 'lunch' 'nurse' 'staff' 'flower'。'erase' で消す
    place(type, x, y) { const c = y * COLS + x; if (x < 0 || x >= COLS || y < 0 || y >= ROWS) return false; if (type !== 'erase' && st.g[c] === type) return true; return placeAt(c, type, true); },   // 画面のタップとちがい、同じものを重ねても消えない
    remove(x, y) { return placeAt(y * COLS + x, 'erase', true); },
    clear() { for (let c = 0; c < NC; c++) if (c !== GATE) st.g[c] = ''; relayout(false); save(); return this.score(); },
    // set({size, tt:[6つの教科id。6番目は 'none' も可], clean, speed, play, tool, sound})
    set(o) { o = o || {}; let re = false; if (o.size != null) { st.size = clamp(Math.round(+o.size), K.SIZE_MIN, K.CLASS_MAX); $('gtSize').value = st.size; re = true; } if (Array.isArray(o.tt) && o.tt.length === 6 && o.tt.every((s, i) => SB[s] || (i === 5 && s === 'none'))) { st.tt = o.tt.slice(); buildTT(); re = true; } if (o.clean != null) { st.clean = o.clean ? 1 : 0; re = true; }
      if (o.speed != null) st.speed = +o.speed; if (o.play != null) st.play = !!o.play; if (o.tool && (TY[o.tool] || o.tool === 'erase')) st.tool = o.tool; if (o.sound != null) st.snd = !!o.sound; if (re) { relayout(false); save(); } domKey = ''; return this.score(); },
    score() { return brk(); },
    // run()：今の学校で1日を計算して、数えた結果を返す。step(n)：画面のアニメをnこま（1こま＝30秒）進める
    run() { const s = runSilent(); return { stats: Object.assign({}, s.S), ticks: s.t, phases: s.ph.map(p => [p.label, clock(p.t0), clock(p.t1)]), log: s.log.slice() }; },
    step(n) { n = Math.max(1, n | 0); for (let i = 0; i < n && !sim.done; i++) tick(sim); if (sim.done) { ended = true; st.play = false; } domKey = ''; return this.s; },
    reset() { resetAll(); return this.score(); },
    get s() { let inN = 0, walking = 0; for (const k of sim.kids) { if (!k.gone && k.c >= 0) { inN++; if (k.in < 0) walking++; } } const p = phaseAt(sim, sim.t);
      return { clock: clock(sim.t), tick: sim.t, phase: p ? p.label : 'いどう', play: st.play, ended, speed: st.speed, sound: st.snd, tool: st.tool, size: st.size, tt: st.tt.slice(), clean: st.clean, reducedMotion: RM, grid: st.g.slice(), cols: COLS, rows: ROWS, gate: [GATE % COLS, (GATE / COLS) | 0],
        classes: A.classes.length, unreachable: A.nUn, yard: A.yardN, inside: inN, walking, now: sim.cls.map(c => c.cur), score: brk(), share: shareText() }; },
  };
})();
