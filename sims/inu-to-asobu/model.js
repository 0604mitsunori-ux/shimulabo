// 元のページのプログラム（計算・つまみ・グラフ）。scripts/renew_inu_to_asobu.py が作る
export const g = {};
(() => {
  'use strict';
  const K = {"SEED": 20261218, "G": 9.8, "H0": 1.0, "HX": 0.45, "VMIN": 3.0, "VMAX": 15.0, "V0": 9.5, "AMIN": 5, "AMAX": 80, "A0": 38, "E": 0.46, "FB": 0.72, "VSTOP": 0.9, "ROLL": 2.6, "FENCE": 33.0, "XMIN": -1.3, "BR": 0.11, "PREV": 0.55, "HOME": 1.7, "BODY": 0.85, "DV": 7.4, "DVR": 5.2, "COMEV": 0.85, "DACC": 9.0, "WV": 1.35, "REACT": 0.28, "MOUTH": 0.62, "PICK": 0.32, "CATCHH": 0.8, "IDLE": 8.0, "NSNIFF": 2, "L0": 0.1, "P0": 0.42, "GAIN": 0.16, "T1": 0.6, "T2": 3.0, "QMIN": 0.25, "LDONE": 0.9, "TSIT": 0.45, "SITHOLD": 6.0, "HS0": 2.5, "HS1": 4.5, "BR0": 0.3, "BR1": 0.4, "NEAR": 2.0, "DR": 0.36, "DG": 0.64, "VIEWDIV": 6.4, "PPMMIN": 50, "PPMMAX": 72}, S = {"OR_HUMAN": 396, "OR_DOG": 800, "OR_ELEPHANT": 1948, "OR_SPECIES": 13, "Y_OR": 2014, "HEAR_H_LO": 64, "HEAR_H_HI": 23000, "HEAR_D_LO": 67, "HEAR_D_HI": 45000, "CONE_DOG": 2, "CONE_HUMAN": 3, "CONE_S": 429, "CONE_L": 555, "N_DOGS_COLOR": 3, "Y_COLOR": 1989, "GREY_MS": 19, "WR100": 9.58, "WR_WIND": 0.9, "WR_YEAR": 2009, "LEARN_IMM": 60.0, "LEARN_DELAY": 25.0, "DELAY_S": 1, "CLUB_PRAISE": 0.62, "CLUB_FOOD": 0.98, "Y_LEARN": 2015}, HZ = [16, 64000];
  const $ = id => document.getElementById(id);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v)), lerp = (a, b, t) => a + (b - a) * t;
  const TAU = Math.PI * 2, RAD = Math.PI / 180;
  const FONT = 'system-ui,-apple-system,"Hiragino Sans","Noto Sans JP","Yu Gothic",sans-serif';
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
  let R = rng(K.SEED);

  // ---------- 計算（絵とは切りはなしてある） ----------
  // なげたボールが、さいしょに地面に落ちる所までのきょり（m）。空気のていこうなし
  function rangeOf(v, deg) { const a = deg * RAD, vx = v * Math.cos(a), vy = v * Math.sin(a); return vx * (vy + Math.sqrt(vy * vy + 2 * K.G * K.H0)) / K.G; }
  // ほめるのが d 秒おくれたときの、上がり方の割合（0〜1）
  function praiseQ(d) { if (!(d >= 0)) return 0; if (d <= K.T1) return 1; if (d <= K.T2) return 1 - (1 - K.QMIN) * (d - K.T1) / (K.T2 - K.T1); return 0; }
  const gainOf = d => K.GAIN * praiseQ(d);
  const obeyP = L => K.P0 + (1 - K.P0) * clamp(L, 0, 1);
  const holdOf = L => K.HS0 + K.HS1 * clamp(L, 0, 1);
  const hear = hz => ({ human: hz >= S.HEAR_H_LO && hz <= S.HEAR_H_HI, dog: hz >= S.HEAR_D_LO && hz <= S.HEAR_D_HI });
  const dogRGB = (r, g, b) => { const y = Math.round(K.DR * r + K.DG * g); return [y, y, b]; };

  // ---------- 色（犬の見え方のときは、ここで色を変える） ----------
  let dogView = false; const cc = new Map(), sc = new Map();
  const rgbOf = hex => { const n = parseInt(hex.slice(1), 16); return [n >> 16, n >> 8 & 255, n & 255]; };
  function C(hex, a) { const key = hex + (dogView ? 'd' : 'n') + (a === undefined ? '' : a); let v = cc.get(key); if (v) return v; let c = rgbOf(hex); if (dogView) c = dogRGB(c[0], c[1], c[2]); v = a === undefined ? 'rgb(' + c.join(',') + ')' : 'rgba(' + c.join(',') + ',' + a + ')'; cc.set(key, v); return v; }
  function shade(hex, f) { const key = hex + f; let v = sc.get(key); if (v) return v; v = '#' + rgbOf(hex).map(c => Math.round(f >= 0 ? c + (255 - c) * f : c * (1 + f)).toString(16).padStart(2, '0')).join(''); sc.set(key, v); return v; }
  const lum = hex => { const c = rgbOf(hex); return (c[0] * 0.3 + c[1] * 0.59 + c[2] * 0.11) / 255; };

  // ---------- 犬の見た目 ----------
  const SIZES = { s: 0.72, m: 1, l: 1.3 };
  const COATS = [['ちゃ', '#c98a4b'], ['くろ', '#3d3733'], ['しろ', '#f4efe6'], ['クリーム', '#ecd3a0'], ['グレー', '#9aa0a6'], ['こげちゃ', '#6f4a33']];
  const BALLS = { red: ['#e5484d', '赤'], blue: ['#2f6fe0', '青'], yellow: ['#f2c200', '黄'] };
  const PRESET = { shiba: { size: 'm', ears: 'tachi', tail: 'maki', coat: '#c98a4b', pat: 'socks' }, retr: { size: 'l', ears: 'tare', tail: 'fusa', coat: '#ecd3a0', pat: 'none' }, dal: { size: 'l', ears: 'tare', tail: 'sugu', coat: '#f4efe6', pat: 'buchi' } };
  const LOOK = Object.assign({}, PRESET.shiba);
  const LABEL = { size: { s: '小さい', m: '中くらい', l: '大きい' }, ears: { tachi: '立ち耳', tare: 'たれ耳', han: '半立ち耳' }, tail: { maki: 'まき尾', sugu: 'まっすぐ', fusa: 'ふさふさ' }, pat: { none: 'なし', socks: '白いむねと足', buchi: 'ぶち' } };

  // ---------- 世界 ----------
  const G = { t: 0, ball: null, dog: null, act: null, lv: null, st: null, pops: [], parts: [], aim: null, demo: null, demoT: 0, ballCol: 'red', throwT: -9, lastFetchT: -9 };
  function newDog() { return { x: K.HOME, v: 0, dir: -1, state: 'ready', st: 0, idle: 0, bowT: 0, ph: 0, wagPh: 0, tx: 0, sniffT: 0, sniffN: 0, done: false, stayOk: false, stayH: 0, breakAt: 0, staySit: false, pending: false, happyT: 0, blink: 0, pose: { sit: 0, bow: 0, crouch: 0, sniff: 0, run: 0, walk: 0, earS: 0.5, tailH: 0.5, wagA: 0.4, wagF: 2.5, mouth: 0.5, happy: 0, scared: 0, tilt: 0, headA: 0.2 }, head: [0, 0] }; }
  function reset(seed) {
    R = rng(seed || K.SEED); G.t = 0; G.act = null; G.pops.length = 0; G.parts.length = 0; G.aim = null; G.demoT = 0; G.throwT = -9; G.lastFetchT = -9;
    G.ball = { state: 'hand', x: K.HX, y: K.H0, vx: 0, vy: 0, x0: 0, y0: 0, vy0: 0, t0: 0, t: 0, landed: false, land: null, spin: 0, caught: false };
    G.dog = newDog(); G.lv = { sit: K.L0, stay: K.L0, come: K.L0 };
    G.st = { fetch: 0, best: 0, nice: 0, praise: 0, good: 0, last: null, lastV: K.V0, lastA: K.A0, tries: { sit: 0, stay: 0, come: 0 }, lastGain: null, lastDelay: null, lastCmd: null, lastOk: null, flinch: 0, pet: 0 };
  }
  const U = () => K.BODY * SIZES[LOOK.size];
  const CMD = { sit: 'おすわり', stay: 'まて', come: 'おいで' };
  let msgText = '';
  function msg(s) { msgText = s; const e = $('smMsg'); if (e) e.textContent = s; }
  function pop(x, y, txt, col) { G.pops.push({ x, y, txt, col: col || '#ffffff', t: 0 }); if (G.pops.length > 8) G.pops.shift(); }
  function burst(x, y, kind, n) { for (let i = 0; i < n; i++) G.parts.push({ x: x + (Math.random() - 0.5) * 0.5, y: y + Math.random() * 0.3, vx: (Math.random() - 0.5) * 1.6, vy: 1 + Math.random() * 1.4, t: 0, life: 0.9 + Math.random() * 0.5, kind }); if (G.parts.length > 60) G.parts.splice(0, G.parts.length - 60); }
  const setState = (d, s) => { d.state = s; d.st = 0; d.done = false; };
  const BUSY = { watch: 1, chase: 1, pick: 1, ret: 1, drop: 1 };

  function throwBall(v, deg) {
    const b = G.ball, d = G.dog; if (b.state !== 'hand') return false;
    v = clamp(+v, K.VMIN, K.VMAX); deg = clamp(+deg, K.AMIN, K.AMAX); const a = deg * RAD;
    b.state = 'fly'; b.x0 = b.x = K.HX; b.y0 = b.y = K.H0; b.vx = v * Math.cos(a); b.vy0 = b.vy = v * Math.sin(a); b.t0 = G.t; b.t = 0; b.landed = false; b.land = null; b.caught = false;
    G.st.lastV = v; G.st.lastA = deg; G.st.last = null; G.throwT = G.t; G.aim = null; G.demoT = 0;
    if (d.state === 'stay') { d.pending = true; msg(d.stayOk ? '「まて」のとちゅう。ボールを見ても、じっとがまんしています…' : 'ボールが気になって、そわそわしています…'); }
    else if (d.state === 'stayDone') { d.pending = true; }
    else { setState(d, 'watch'); msg('それっ！ 犬がボールを追いかけます。'); }
    return true;
  }
  function wanderSpot() { const d = G.dog; let x = 3.2 + R() * 7.5; if (Math.abs(x - d.x) < 1.6) x += 2.4; return x; }
  function leave(d) {
    const b = G.ball; d.staySit = false;
    if (d.pending || b.state === 'fly' || b.state === 'roll' || b.state === 'rest') { d.pending = false; setState(d, 'chase'); return; }
    if (Math.abs(d.x - K.HOME) < 0.5) { d.dir = -1; d.idle = 0; setState(d, 'ready'); } else { d.sniffT = 3 + R() * 2.5; setState(d, 'sniff'); }
  }
  function moveTo(d, tx, vmax, dt) {
    const dx = tx - d.x, ad = Math.abs(dx); if (ad < 0.05) { d.v = 0; return true; }
    d.dir = dx > 0 ? 1 : -1; const want = Math.min(vmax, Math.sqrt(2 * K.DACC * ad) + 0.5);
    d.v += clamp(want - d.v, -K.DACC * 2 * dt, K.DACC * dt); d.x += d.dir * Math.min(d.v * dt, ad); return false;
  }
  function command(c) {
    const d = G.dog, st = G.st; if (!CMD[c]) return 'none';
    pop(0.2, 1.75, CMD[c] + '！', '#fff7d6'); G.demoT = 0;
    if (BUSY[d.state]) { msg('ボールにむちゅうで、聞こえていないみたい。もどってきてから、言ってみよう。'); return 'busy'; }
    if (d.state === 'stay' || d.state === 'stayDone') { msg('いまは「まて」のとちゅうです。'); return 'busy'; }
    if (d.state === 'flinch') { msg('びっくりしています。落ち着くまで、少し待とう。'); return 'busy'; }
    if (c === 'come' && Math.abs(d.x - K.HOME) < K.NEAR) { msg('もう、そばにいるよ。犬がはなれた所にいるときに、「おいで」とよんでみよう。'); return 'near'; }
    if (c === 'sit' && d.state === 'sit') { msg('もう、すわっているよ。できたら、すぐ「えらい！」でほめよう。'); return 'already'; }
    st.tries[c]++; const ok = R() < obeyP(G.lv[c]); st.lastCmd = c; st.lastOk = ok; G.act = null;
    if (c === 'sit') {
      if (ok) { setState(d, 'sit'); msg('すわろうとしています。すわったら、すぐ「えらい！」'); }
      else { setState(d, 'confused'); msg('「おすわり」の意味が、まだ分からないみたい。くり返して、できたときにすぐほめよう。'); }
    } else if (c === 'stay') {
      d.staySit = d.state === 'sit'; d.stayH = holdOf(G.lv.stay); d.stayOk = ok; d.breakAt = d.stayH * (K.BR0 + K.BR1 * R()); d.pending = false; setState(d, 'stay');
      msg('「まて」。' + d.stayH.toFixed(1) + '秒、じっとできるかな？ 犬の上の輪が1しゅうしたら、すぐほめよう。');
    } else {
      if (ok) { setState(d, 'come'); msg('こっちへ走ってきます。そばに来たら、すぐ「えらい！」'); }
      else { setState(d, 'confused'); msg('聞こえたけれど、においのほうが気になるみたい。来てくれたときに、すぐほめよう。'); }
    }
    return ok ? 'ok' : 'ng';
  }
  function praise() {
    const d = G.dog, st = G.st; st.praise++; pop(0.2, 2.05, 'えらい！', '#ffe1cf'); G.demoT = 0;
    if (G.act && G.t - G.act.t <= K.T2) {
      const dl = G.t - G.act.t, c = G.act.cmd, g = gainOf(dl), was = G.lv[c]; G.lv[c] = Math.min(1, was + g); G.act = null; st.lastGain = g; st.lastDelay = dl;
      if (dl <= K.T1) st.good++;
      d.happyT = 1.3; burst(d.x, 0.9 * U() + 0.4, 'heart', dl <= K.T1 ? 7 : 3); pop(d.x, 1.5, '＋' + Math.round(g * 100) + '%', '#fff');
      const done = G.lv[c] >= K.LDONE && was < K.LDONE;
      msg((dl <= K.T1 ? 'ぴったり！ ' : 'すこしおそかったけど、つたわった。') + '「' + CMD[c] + '」のおぼえた度 ＋' + Math.round(g * 100) + '%（' + dl.toFixed(1) + '秒でほめた）' + (done ? '。「' + CMD[c] + '」を、おぼえた！' : ''));
      if (done) burst(d.x, 1.2, 'star', 10);
      if (d.state === 'stayDone') d.st = Math.max(d.st, K.T2 - 0.5);
      return g;
    }
    if (G.t - G.lastFetchT < 2.5) { d.happyT = 1.2; burst(d.x, 0.9 * U() + 0.4, 'heart', 4); msg('ボールをとってきたことを、ほめられて、うれしそう。'); return 0; }
    st.lastGain = 0; st.lastDelay = null; d.happyT = 0.5;
    msg(BUSY[d.state] ? 'うれしそう。でも、いまは走るのにむちゅうです。' : 'ほめられてうれしそう。でも、何をほめられたのかは、分からなかったみたい。「できたすぐあと」にほめよう。');
    return 0;
  }
  function touchDog() {
    const d = G.dog, st = G.st;
    if (BUSY[d.state] || d.state === 'come') { msg('走っているときは、さわれないよ。'); return 'busy'; }
    if (d.state === 'sniff' || d.state === 'wander' || d.state === 'back' || d.state === 'confused') {
      st.flinch++; setState(d, 'flinch');
      msg('急にさわったので、びっくり。耳をたおして、しっぽを下げました。本物の犬にも、急にさわらないでね。'); return 'flinch';
    }
    if (d.state === 'flinch') { msg('まだ、びっくりしています。落ち着くまで待とう。'); return 'flinch'; }
    if (d.state === 'stay') { msg('「まて」のとちゅう。いまは、そっと見守ろう。'); return 'busy'; }
    st.pet++; d.happyT = 1.3; burst(d.x, 0.9 * U() + 0.4, 'heart', 3);
    msg('こちらを見ているときに、ゆっくりなでたら、うれしそう。じっくりなでたいときは「犬なでシミュレーター」へ。'); return 'pet';
  }

  function step(dt) {
    G.t += dt; const b = G.ball, d = G.dog; d.st += dt;
    // ボール（1回ごとのはね上がりを、式でそのまま計算する）
    if (b.state === 'fly') {
      b.t += dt; let tau = G.t - b.t0, guard = 0;
      while (guard++ < 6) {
        const tl = (b.vy0 + Math.sqrt(b.vy0 * b.vy0 + 2 * K.G * b.y0)) / K.G;
        if (tau < tl) break;
        const lx = b.x0 + b.vx * tl, vyl = K.G * tl - b.vy0;
        if (!b.landed) { b.landed = true; b.land = lx - K.HX; G.st.last = b.land; }
        b.x0 = lx; b.y0 = 0; b.t0 += tl; tau -= tl; b.vx *= K.FB; b.vy0 = vyl * K.E;
        if (b.vy0 < K.VSTOP) { b.state = 'roll'; b.x = lx + b.vx * tau; b.y = 0; b.vy = 0; break; }
      }
      if (b.state === 'fly') { b.x = b.x0 + b.vx * tau; b.y = Math.max(0, b.y0 + b.vy0 * tau - 0.5 * K.G * tau * tau); b.vy = b.vy0 - K.G * tau; }
      if (b.x > K.FENCE) { b.x = K.FENCE; b.vx = -Math.abs(b.vx) * 0.4; if (b.state === 'fly') { b.x0 = b.x; b.y0 = b.y; b.vy0 = b.vy; b.t0 = G.t; } }
      b.spin += b.vx * dt / K.BR;
    } else if (b.state === 'roll') {
      b.t += dt; const s = Math.sign(b.vx), nv = Math.abs(b.vx) - K.ROLL * dt; if (nv <= 0) { b.vx = 0; b.state = 'rest'; } else { b.vx = s * nv; b.x += b.vx * dt; b.spin += b.vx * dt / K.BR; }
      if (b.x > K.FENCE) { b.x = K.FENCE; b.vx = -Math.abs(b.vx) * 0.4; }
    } else if (b.state === 'rest') b.t += dt;
    // 犬
    const home = K.HOME, mo = K.MOUTH * U();
    switch (d.state) {
      case 'ready':
        d.v = 0; d.dir = -1; if (G.aim) d.idle = 0; else d.idle += dt;
        d.bowT -= dt; if (d.bowT < -2.6) d.bowT = 1.1;
        if (b.state === 'hand' && d.idle > K.IDLE && G.demoT <= 0) { d.idle = 0; d.sniffN = 0; d.tx = wanderSpot(); setState(d, 'wander'); msg('犬が、より道をはじめました。地面のにおいが気になるみたい。「おいで」でよんでみよう。'); }
        break;
      case 'watch': d.dir = 1; d.v = 0; if (d.st >= K.REACT) setState(d, 'chase'); break;
      case 'chase': {
        if (b.state === 'hand' || b.state === 'mouth') { leave(d); break; }
        const dx = b.x - d.x; if (Math.abs(dx) > 0.2) d.dir = dx > 0 ? 1 : -1;
        const gap = Math.abs(dx) - mo, low = b.y < K.CATCHH;
        if (gap < K.PICK && low && b.t > 0.2) {
          const nice = b.state === 'fly' && !b.landed; if (nice) { G.st.nice++; b.land = b.x - K.HX; G.st.last = b.land; b.caught = true; pop(d.x, 1.7, 'ナイスキャッチ！', '#fff7d6'); burst(d.x, 1.2, 'star', 8); } else b.caught = false;
          b.state = 'held'; d.v *= 0.4; setState(d, 'pick');
        } else { d.v = Math.min(K.DV, d.v + K.DACC * dt); if (gap > 0.02) d.x += d.dir * Math.min(d.v * dt, gap + (low ? 0 : 0.3)); else d.v *= 0.85; }
        break; }
      case 'pick': d.v *= 0.8; if (d.st > 0.3) { b.state = 'mouth'; setState(d, 'ret'); } break;
      case 'ret': if (moveTo(d, home, K.DVR, dt)) { d.dir = -1; setState(d, 'drop'); } break;
      case 'drop':
        d.dir = -1; d.v = 0;
        if (d.st > 0.55) {
          b.state = 'hand'; b.x = K.HX; b.y = K.H0; const st = G.st; st.fetch++; if (b.land !== null && b.land > st.best) st.best = b.land; G.lastFetchT = G.t; d.idle = 0; d.bowT = 0.9; setState(d, 'ready');
          msg('とってきた！ ' + (b.caught ? '空中でキャッチした所まで ' : '落ちた所まで ') + (b.land === null ? '—' : b.land.toFixed(1) + 'm') + '。しっぽをふって、「もう1回！」とさそっています。');
        }
        break;
      case 'sit': d.v = 0; if (!d.done && d.st >= K.TSIT) { d.done = true; G.act = { cmd: 'sit', t: G.t }; msg('すわった！ いま、すぐ「えらい！」'); } if (d.st > K.SITHOLD) leave(d); break;
      case 'confused': d.v = 0; if (d.st > 1.4) leave(d); break;
      case 'stay':
        d.v = 0;
        if (d.stayOk) { if (d.st >= d.stayH) { G.act = { cmd: 'stay', t: G.t }; setState(d, 'stayDone'); msg(d.stayH.toFixed(1) + '秒、がまんできた！ いま、すぐ「えらい！」'); } }
        else if (d.st >= d.breakAt) { msg('がまんできずに、動いてしまいました。おぼえた度が上がると、長くがまんできるようになります。'); leave(d); }
        break;
      case 'stayDone': d.v = 0; if (d.st > K.T2 + 0.1) { if (d.pending) msg('よし！ ボールをとりに行きます。'); leave(d); } break;
      case 'come': if (moveTo(d, home, K.DV * K.COMEV, dt)) { d.dir = -1; G.act = { cmd: 'come', t: G.t }; d.idle = -2; setState(d, 'ready'); msg('来た！ いま、すぐ「えらい！」'); } break;
      case 'wander': if (moveTo(d, d.tx, K.WV, dt)) { d.sniffT = 3.5 + R() * 3; setState(d, 'sniff'); } break;
      case 'sniff': d.v = 0; if (d.st > d.sniffT) { d.sniffN++; if (d.sniffN >= K.NSNIFF) setState(d, 'back'); else { d.tx = wanderSpot(); setState(d, 'wander'); } } break;
      case 'back': if (moveTo(d, home, K.WV * 1.7, dt)) { d.dir = -1; d.idle = 0; setState(d, 'ready'); msg('じぶんで、もどってきました。'); } break;
      case 'flinch': d.v = 0; if (d.st > 1.5) leave(d); break;
    }
    if (b.state === 'mouth' || b.state === 'held') { b.x = d.x + d.dir * mo; b.y = 0.5 * U(); }
    if (G.act && G.t - G.act.t > K.T2) { G.act = null; if (d.state !== 'chase') msg('ほめるのが、間に合いませんでした。できたら、すぐほめよう（' + K.T2 + '秒まで）。'); }
    d.happyT = Math.max(0, d.happyT - dt); G.demoT = Math.max(0, G.demoT - dt);
    // ポーズを、なめらかに目標へ近づける
    const sp = Math.abs(d.v); d.ph += dt * (sp > 2.6 ? 2.1 + sp * 0.14 : sp * 0.95); const T = poseTarget(d), p = d.pose, k = Math.min(1, dt * 9);
    T.run = sp > 2.6 ? clamp((sp - 2) / (K.DV - 2), 0.35, 1) : 0; T.walk = sp > 0.1 && sp <= 2.6 ? 1 : 0;
    for (const key in p) p[key] += ((T[key] === undefined ? 0 : T[key]) - p[key]) * k;
    d.wagPh += dt * p.wagF; d.blink -= dt; if (d.blink < -0.13) d.blink = 2.5 + Math.random() * 3;
    for (let i = G.pops.length - 1; i >= 0; i--) { G.pops[i].t += dt; if (G.pops[i].t > 1.5) G.pops.splice(i, 1); }
    for (let i = G.parts.length - 1; i >= 0; i--) { const q = G.parts[i]; q.t += dt; q.x += q.vx * dt; q.y += q.vy * dt; q.vy -= 0.8 * dt; if (q.t > q.life) G.parts.splice(i, 1); }
  }

  const POSE = {
    relax: { earS: 0, tailH: 0.12, wagA: 0.28, wagF: 1.5, mouth: 0.6, headA: 0.15 },
    bow: { bow: 1, earS: 0.9, tailH: 0.9, wagA: 0.8, wagF: 3.6, mouth: 0.85, headA: 0.3 },
    fear: { crouch: 1, earS: -1, tailH: -1, wagA: 0, wagF: 1, mouth: 0, scared: 1, headA: -0.15 },
  };
  function poseTarget(d) {
    if (G.demoT > 0 && POSE[G.demo]) return Object.assign({}, POSE[G.demo]);
    let T;
    switch (d.state) {
      case 'ready': T = { bow: d.bowT > 0 && !G.aim ? 1 : (G.aim ? 0.55 : 0), earS: 1, tailH: 0.8, wagA: G.aim ? 0.35 : 0.65, wagF: 3.3, mouth: G.aim ? 0.2 : 0.75, headA: 0.3 }; break;
      case 'watch': T = { earS: 1, tailH: 0.6, wagA: 0.1, wagF: 3, mouth: 0, headA: 0.6 }; break;
      case 'chase': T = { earS: -0.45, tailH: 0.15, wagA: 0.06, wagF: 3, mouth: 0.55, headA: 0.05 }; break;
      case 'pick': T = { sniff: 0.9, earS: 0.6, tailH: 0.6, wagA: 0.4, wagF: 3, mouth: 0.6 }; break;
      case 'ret': T = { earS: 0.3, tailH: 0.75, wagA: 0.5, wagF: 3.2, mouth: 0.25, headA: 0.2 }; break;
      case 'drop': T = { sniff: 0.55, earS: 0.7, tailH: 0.85, wagA: 0.75, wagF: 3.6, mouth: 0.6 }; break;
      case 'sit': T = { sit: 1, earS: 0.6, tailH: 0.05, wagA: 0.3, wagF: 2.2, mouth: 0.35, headA: 0.4 }; break;
      case 'confused': T = { tilt: 1, earS: 0.85, tailH: 0.1, wagA: 0.08, wagF: 1.5, mouth: 0, headA: 0.25 }; break;
      case 'stay': T = { sit: d.staySit ? 1 : 0, earS: 1, tailH: 0.1, wagA: d.pending ? 0.16 : 0.07, wagF: 6, mouth: 0, headA: 0.35 }; break;
      case 'stayDone': T = { sit: d.staySit ? 1 : 0, earS: 0.9, tailH: 0.4, wagA: 0.45, wagF: 3, mouth: 0.5, headA: 0.4 }; break;
      case 'come': T = { earS: 0.3, tailH: 0.55, wagA: 0.3, wagF: 3, mouth: 0.65, headA: 0.15 }; break;
      case 'wander': case 'back': T = { earS: 0.2, tailH: 0.3, wagA: 0.22, wagF: 1.5, mouth: 0.25, headA: 0 }; break;
      case 'sniff': T = { sniff: 1, earS: 0, tailH: 0.25, wagA: 0.25, wagF: 1.8, mouth: 0 }; break;
      case 'flinch': T = Object.assign({}, POSE.fear); break;
      default: T = {};
    }
    if (d.happyT > 0 && d.state !== 'flinch') { T.happy = 1; T.wagA = 0.95; T.wagF = 4.2; T.tailH = Math.max(T.tailH || 0, 0.8); T.mouth = 1; T.tilt = 0; }
    return T;
  }
  const MOOD = {
    ready: ['高く上げて、はやくふる', '前へ向けて、ぴんと立てる', '前を低くして、おしりを上げる（さそうポーズ）', 'わくわく。「あそぼう！」'],
    watch: ['ぴたっと止まる', 'ボールのほうへ向ける', 'ボールのほうへ向きを変える', 'ボールに集中'],
    chase: ['後ろへのばす', '風で後ろへなびく', '体をのばして走る', 'ボールにむちゅう'],
    pick: ['上げてふる', '前へ向ける', '頭を下げて、くわえる', 'やった、つかまえた'],
    ret: ['高く上げてふる', '自然な位置', 'きみのほうへまっすぐ走る', 'とくいげ。見て見て！'],
    drop: ['大きくふる', '前へ向ける', 'きみの前で、頭を下げる', 'うれしい。もう1回！'],
    sit: ['地面の上で、ゆっくりふる', 'きみのほうへ向ける', 'おしりを下ろして、きみを見上げる', '落ち着いて、きみに注目'],
    confused: ['ほとんど動かない', 'ぴんと立てる', '首をかしげる', '「？」 まだ、意味が分からない'],
    stay: ['こきざみに、ふるえる', '前へ向けたまま', '動かず、じっとする', 'がまん、がまん…'],
    stayDone: ['ふりはじめる', '前へ向ける', 'じっとしたまま、きみを見る', 'できた！ ほめてほしい'],
    come: ['上げてふる', '自然な位置', 'きみのほうへ走る', 'よばれて、うれしい'],
    wander: ['自然な高さで、ゆっくりゆれる', '自然な位置', '力をぬいて歩く', 'リラックス。おさんぽ気分'],
    back: ['自然な高さで、ゆっくりゆれる', '自然な位置', 'きみのほうへ歩く', 'そろそろ、もどろうかな'],
    sniff: ['自然な高さで、ゆっくりゆれる', '自然な位置', '鼻を地面に近づける', 'においを調べるのにむちゅう'],
    flinch: ['下げて、足の間に入れる', '後ろへたおす', '体を低くして、かたくなる', 'びっくり。こわい'],
    d_relax: ['自然な高さで、ゆっくりゆれる', '自然な位置', '力がぬけて、やわらかい', 'リラックス'],
    d_bow: ['高く上げて、はやくふる', '前へ向けて立てる', '前足をのばし、おしりを上げる', '「あそぼう！」のさそい'],
    d_fear: ['下げて、足の間に入れる', '後ろへたおす', '体を低くして、かたくなる', 'こわい・きんちょう'],
    happy: ['大きく、はやくふる', '力がぬけている', '体全体をくねらせる', 'ほめられて、うれしい！'],
  };
  function mood() { const d = G.dog; if (G.demoT > 0) return MOOD['d_' + G.demo]; if (d.happyT > 0 && d.state !== 'flinch') return MOOD.happy; return MOOD[d.state] || MOOD.ready; }

  // ---------- 画面 ----------
  let running = true, uiAcc = 0;
  const camera = () => {}, draw = () => {}, start = () => {};

  // ---------- 表示 ----------
  const pct = v => Math.round(v * 100) + '%';
  function ui() {
    const st = G.st, b = G.ball, lv = G.lv;
    const flying = b.state === 'fly' && !b.landed;
    const HD = g.hud ||= {};
    HD.l = flying ? 'いまのきょり' : (b.caught && st.last !== null && b.state !== 'fly' ? 'キャッチした所' : 'とんだきょり');
    HD.d = flying ? (b.x - K.HX).toFixed(1) + 'm' : (st.last === null ? '—' : st.last.toFixed(1) + 'm');
    HD.s = st.fetch || b.state !== 'hand' ? st.lastV.toFixed(1) + ' m/秒・' + Math.round(st.lastA) + '°' : '—';
    $('rF').textContent = st.fetch + '回'; $('rFS').textContent = 'ナイスキャッチ ' + st.nice + '回'; $('rB').textContent = st.best > 0 ? st.best.toFixed(1) + 'm' : '—';
    $('rP').textContent = st.praise + '回'; $('rPS').textContent = 'ぴったり ' + st.good + '回（' + K.T1 + '秒以内）';
    let n = 0; for (const [c, id] of [['sit', 'Sit'], ['stay', 'Stay'], ['come', 'Come']]) { const v = lv[c]; if (v >= K.LDONE) n++; $('l' + id).style.width = pct(v); $('e' + id).textContent = pct(v) + (v >= K.LDONE ? ' おぼえた！' : ''); }
    $('rL').textContent = n + '／3';
    const m = mood(); $('mT').textContent = m[0]; $('mE').textContent = m[1]; $('mB').textContent = m[2]; $('mK').textContent = m[3];
    $('smThrow').disabled = b.state !== 'hand';
  }
  // 時計は3Dの画面から進める（1こまを1/60秒までに分けるのは元のまま）
  g.frame = real => { if (!running) return; let left = Math.min(real, 1 / 20); while (left > 1e-4) { const h = Math.min(left, 1 / 60); step(h); left -= h; } uiAcc += real; if (uiAcc > 0.15) { uiAcc = 0; ui(); } };

  // ---------- そうさ ----------
  function aimFrom(dx, dy, W, Hh) { const len = Math.hypot(dx, dy), pow = clamp(len / (Math.min(W, Hh) * 0.6), 0, 1); return { pow, v: K.VMIN + (K.VMAX - K.VMIN) * pow, ang: clamp(Math.atan2(dy, Math.max(dx, 1e-3)) / RAD, K.AMIN, K.AMAX) }; }
  function release(a) {
    if (G.ball.state !== 'hand') { msg('ボールがもどってきてから、なげよう。'); return; }
    if (!a || a.pow < 0.06) { msg('もう少し長く、右ななめ上へすべらせてみよう。'); return; }
    throwBall(a.v, a.ang); setSliders(a.v, a.ang); ui();
  }

  const sV = $('sV'), sA = $('sA'); sV.min = K.VMIN; sV.max = K.VMAX; sA.min = K.AMIN; sA.max = K.AMAX;
  function setSliders(v, a) { sV.value = v; sA.value = a; $('vV').textContent = (+v).toFixed(1) + ' m/秒'; $('vA').textContent = Math.round(a) + '°'; }
  sV.addEventListener('input', () => setSliders(+sV.value, +sA.value)); sA.addEventListener('input', () => setSliders(+sV.value, +sA.value));
  $('smThrow').addEventListener('click', () => { if (!throwBall(+sV.value, +sA.value)) msg('ボールがもどってきてから、なげよう。'); ui(); });
  $('cSit').addEventListener('click', () => { command('sit'); ui(); }); $('cStay').addEventListener('click', () => { command('stay'); ui(); }); $('cCome').addEventListener('click', () => { command('come'); ui(); });
  $('cPraise').addEventListener('click', () => { praise(); ui(); });
  function setDogView(v) { dogView = !!v; for (const id of ['smDog', 'smDog2']) { const b = $(id); b.classList.toggle('on', dogView); b.setAttribute('aria-pressed', String(dogView)); } $('smDog').textContent = dogView ? '👀 人の見え方にもどす' : '🐶 犬の見え方'; $('smDog2').textContent = dogView ? '👀 人の見え方にもどす' : '🐶 犬の見え方にする';
    msg(dogView ? '犬の見え方に近い色にしました。' + BALLS[G.ballCol][1] + 'いボールは、しばふの上で' + (G.ballCol === 'red' ? '見つけにくくなります。' : '見つけやすいままです。') + '（色の計算は、このページのめやす）' : '人の見え方にもどしました。'); if (!running) draw(); }
  $('smDog').addEventListener('click', () => setDogView(!dogView));
  $('smDog2').addEventListener('click', () => { setDogView(!dogView); if (dogView) $('dgK').scrollIntoView({ block: 'center', behavior: 'smooth' }); });
  function setBall(c) { if (!BALLS[c]) return; G.ballCol = c; document.querySelectorAll('[data-ball]').forEach(b => b.classList.toggle('on', b.dataset.ball === c)); }
  document.querySelectorAll('[data-ball]').forEach(b => b.addEventListener('click', () => { setBall(b.dataset.ball); msg('ボールを' + BALLS[G.ballCol][1] + '色にしました。「犬の見え方」で、しばふの上での目立ち方をくらべてみよう。'); }));
  document.querySelectorAll('[data-pose]').forEach(b => b.addEventListener('click', () => { const d = G.dog; if (BUSY[d.state] || d.state === 'come') { msg('走っているとちゅうです。もどってきてから、おしてみよう。'); return; } G.demo = b.dataset.pose; G.demoT = 3.2; d.idle = 0;
    msg({ relax: 'リラックス：体の力がぬけて、やわらかい。しっぽは自然な高さでゆれ、口もとはゆるんでいます。', bow: 'あそぼう（プレイバウ）：前足をのばして胸を低くし、おしりを上げます。あそびにさそうときに、よく見られます。', fear: 'こわい・きんちょう：体を低くかたくして、耳を後ろへたおし、しっぽを足の間に入れます。こんなときは、さわりません。' }[G.demo]); ui(); }));
  // 犬をつくる
  const coatBox = $('smCoats'); for (const [nm, hex] of COATS) { const b = document.createElement('button'); b.type = 'button'; b.className = 'sw'; b.dataset.k = 'coat'; b.dataset.v = hex; b.innerHTML = '<i style="background:' + hex + '"></i>' + nm; coatBox.appendChild(b); }
  function setLook(o) { for (const k in o) if (k in LOOK && (k === 'coat' ? COATS.some(c => c[1] === o[k]) : LABEL[k] && LABEL[k][o[k]])) LOOK[k] = o[k]; document.querySelectorAll('[data-k]').forEach(b => { const on = LOOK[b.dataset.k] === b.dataset.v; b.classList.toggle('on', on); b.setAttribute('aria-pressed', String(on)); }); if (!running) draw(); }
  document.querySelectorAll('[data-k]').forEach(b => b.addEventListener('click', () => setLook({ [b.dataset.k]: b.dataset.v })));
  const pick = a => a[Math.floor(Math.random() * a.length)];
  document.querySelectorAll('[data-pre]').forEach(b => b.addEventListener('click', () => { const k = b.dataset.pre; setLook(k === 'rand' ? { size: pick(['s', 'm', 'l']), ears: pick(['tachi', 'tare', 'han']), tail: pick(['maki', 'sugu', 'fusa']), coat: pick(COATS)[1], pat: pick(['none', 'socks', 'buchi']) } : PRESET[k]); msg('犬の見た目を変えました：' + lookText() + '。'); }));
  const lookText = () => LABEL.size[LOOK.size] + '・' + LABEL.ears[LOOK.ears] + '・' + LABEL.tail[LOOK.tail] + '・' + COATS.find(c => c[1] === LOOK.coat)[0] + '色';
  // 音の高さ
  const hzOf = v => HZ[0] * Math.pow(HZ[1] / HZ[0], v / 1000), hzRound = hz => hz < 1000 ? Math.round(hz) : Math.round(hz / 100) * 100;
  function hzUi() { const hz = hzRound(hzOf(+$('sHz').value)), h = hear(hz); $('vHz').textContent = hz.toLocaleString('ja-JP') + ' Hz'; const a = $('hH'), b = $('hD'); a.textContent = '人：' + (h.human ? '聞こえる' : '聞こえない'); a.className = h.human ? 'y' : ''; b.textContent = '犬：' + (h.dog ? '聞こえる' : '聞こえない'); b.className = h.dog ? 'y' : ''; return hz; }
  $('sHz').addEventListener('input', hzUi);

  // ---------- シェア ----------
  const shareText = () => { const st = G.st, lv = G.lv; return '犬と' + st.fetch + '回ボールあそび' + (st.best > 0 ? '・いちばん遠くは' + st.best.toFixed(1) + 'm' : '') + '。おぼえた度：おすわり' + pct(lv.sit) + '・まて' + pct(lv.stay) + '・おいで' + pct(lv.come) + '（' + lookText() + 'の犬）｜犬とあそぼうシミュレーター'; };
  function flashMsg(s) { const b = $('copyBtn'), o = b.textContent; b.textContent = s; setTimeout(() => b.textContent = o, 1600); }

  reset(); setSliders(K.V0, K.A0); setLook({}); setBall('red'); hzUi(); ui(); draw(); start();

  Object.assign(g, { G, K, SRC: S, LOOK, BALLS, step, ui, msg, throwBall, command, praise, touchDog, aimFrom, release, setLook, setBall, setDogView, setSliders, shareText, mood, reset, dogView: () => dogView,
    home() { G.dog = newDog(); G.act = null; G.aim = null; G.demoT = 0; G.pops.length = 0; G.parts.length = 0; G.throwT = -9; Object.assign(G.ball, { state: 'hand', x: K.HX, y: K.H0, vx: 0, vy: 0, t: 0, landed: false, land: null, spin: 0, caught: false }); },
    demo(n, sec) { G.demo = n; G.demoT = sec; G.dog.idle = 0; ui(); }, lv(v) { for (const k in G.lv) G.lv[k] = v; },
    keep: () => ({ lv: { ...G.lv }, st: JSON.parse(JSON.stringify(G.st)), look: { ...LOOK }, ball: G.ballCol, dv: dogView, v: +sV.value, a: +sA.value }),
    restore(k) { g.home(); G.lv = { ...k.lv }; G.st = JSON.parse(JSON.stringify(k.st)); G.lastFetchT = -9; setLook(k.look); setBall(k.ball); if (dogView !== k.dv) setDogView(k.dv); setSliders(k.v, k.a); msg('右ななめ上へ指をすべらせて、はなすと、ボールをなげられます。'); ui(); } });
  // ---------- テスト用 ----------
  const r4 = v => v === null || v === undefined ? null : +(+v).toFixed(4);
  function runFor(sec) { const n = Math.round((sec || 0) * 60); for (let i = 0; i < n; i++) step(1 / 60); camera(); ui(); draw(); }
  window.__t = {
    K, S,
    range: (v, deg) => r4(rangeOf(v, deg)), praiseQ: d => r4(praiseQ(d)), gain: d => r4(gainOf(d)), obeyP: L => r4(obeyP(L)), hold: L => r4(holdOf(L)),
    hear: hz => hear(hz), dogRGB: (r, g, b) => dogRGB(r, g, b), color: hex => C(hex),
    seed(s) { reset(s); setSliders(K.V0, K.A0); camera(); ui(); draw(); return this.s; },
    pause(v) { running = !v; if (running) start(); return running; },
    run(sec) { runFor(sec); return this.s; },
    throw(v, deg) { const ok = throwBall(v === undefined ? K.V0 : v, deg === undefined ? K.A0 : deg); if (ok) setSliders(G.st.lastV, G.st.lastA); ui(); return ok ? r4(rangeOf(G.st.lastV, G.st.lastA)) : false; },
    fetch(v, deg) { const r = this.throw(v, deg); let i = 0; while ((G.ball.state !== 'hand' || G.dog.state !== 'ready') && i++ < 3600) step(1 / 60); camera(); ui(); draw(); return { range: r, land: r4(G.ball.land), caught: !!G.ball.caught, sec: r4(i / 60), fetch: G.st.fetch }; },
    cmd(c) { const r = command(c); ui(); return r; },
    praise() { const g = praise(); ui(); return r4(g); },
    train(c, delay, n) { const out = []; for (let k = 0; k < (n || 1); k++) { let i = 0; while (G.dog.state !== 'ready' && G.dog.state !== 'sniff' && i++ < 3600) step(1 / 60); if (c === 'come') { i = 0; G.dog.idle = K.IDLE + 1; while (G.dog.state !== 'sniff' && i++ < 3600) step(1 / 60); } const r = command(c); i = 0; while (!G.act && r === 'ok' && i++ < 1800) step(1 / 60); let g = 0; if (G.act) { runFor(delay || 0); g = praise(); } else runFor(2); out.push([r, r4(g), r4(G.lv[c])]); } ui(); draw(); return out; },
    touch() { const r = touchDog(); ui(); return r; },
    pose(nm) { G.demo = nm; G.demoT = 3.2; runFor(0.8); return mood(); },
    set(o) { o = o || {}; setLook(o); if (o.ball) setBall(o.ball); if (o.dogView !== undefined) setDogView(o.dogView); if (o.lv) Object.assign(G.lv, o.lv); ui(); draw(); return this.s; },
    hz(v) { $('sHz').value = v; return hzUi(); },
    get s() { const d = G.dog, b = G.ball, st = G.st; return { t: r4(G.t), dog: { state: d.state, x: r4(d.x), v: r4(d.v), dir: d.dir, sit: r4(d.pose.sit), earS: r4(d.pose.earS), tailH: r4(d.pose.tailH), bow: r4(d.pose.bow) }, ball: { state: b.state, x: r4(b.x), y: r4(b.y), land: r4(b.land), caught: !!b.caught }, lv: { sit: r4(G.lv.sit), stay: r4(G.lv.stay), come: r4(G.lv.come) }, act: G.act ? { cmd: G.act.cmd, age: r4(G.t - G.act.t) } : null,
      stats: { fetch: st.fetch, best: r4(st.best), nice: st.nice, praise: st.praise, good: st.good, last: r4(st.last), tries: Object.assign({}, st.tries), lastGain: r4(st.lastGain), lastDelay: r4(st.lastDelay), flinch: st.flinch, pet: st.pet },
      look: Object.assign({}, LOOK), ballCol: G.ballCol, dogView, mood: mood(), running, hud: (g.hud || {}).d, msg: msgText, share: shareText() }; },
  };
})();
