import { THREE, createView } from '../../assets/three/sim3d.js';
import { animator, ease, clamp, lerp, burst } from '../../assets/three/anim3d.js';
import { stage, merge, T, M, VC, bx, ball, canvas, tex, textSprite, seeded } from '../../assets/three/people3d.js';
import { rbox } from '../../assets/three/kit3d.js';
const $ = id => document.getElementById(id), PI = Math.PI, Q = new URLSearchParams(location.search);

/*CORE*/
// いちばん小さな「ことばのAI」：直前の n 語のあとに、どの言葉が何回来たかを数えただけのもの（n-gram）
const SEP = '\u0001';
function train(books, on, N = 3) {
  const m = Array.from({ length: N + 1 }, () => new Map()), use = books.filter(b => on.has(b.k)); let total = 0; const kinds = new Set();
  for (const b of use) { const w = b.words; total += w.length; for (let i = 0; i < w.length; i++) { kinds.add(w[i]); for (let n = 1; n <= N; n++) { if (i < n) continue; const k = w.slice(i - n, i).join(SEP); let e = m[n].get(k); if (!e) m[n].set(k, e = new Map()); e.set(w[i], (e.get(w[i]) || 0) + 1); } } }
  return { m, total, kinds: kinds.size, use };
}
// 次の言葉の候補。n 語の並びを読んだことがなければ、短くして探す
function nextOf(ai, out, n) {
  for (let k = Math.min(n, out.length); k >= 1; k--) { const e = ai.m[k].get(out.slice(-k).join(SEP)); if (e) { const s = [...e.values()].reduce((a, b) => a + b, 0); return { used: k, list: [...e].map(([w, c]) => ({ w, c, p: c / s })).sort((a, b) => b.p - a.p) }; } }
  return { used: 0, list: [] };
}
function choose(list, how, r) {
  if (!list.length) return null; if (how === 'top') return list[0];
  const q = list.map(x => how === 'wild' ? Math.pow(x.p, 0.4) : x.p), s = q.reduce((a, b) => a + b, 0); let t = r() * s; for (let i = 0; i < q.length; i++) { t -= q[i]; if (t <= 0) return list[i]; } return list[list.length - 1];
}
// 文を「どれか1冊に、そのままの並びで出てくる、いちばん長いかたまり」に前から区切る
function pieces(ai, out) {
  const res = []; let i = 0;
  while (i < out.length) {
    let best = { n: 0, b: null };
    for (const b of ai.use) { const w = b.words, idx = b.pos.get(out[i]) || []; for (const p of idx) { let n = 1; while (i + n < out.length && w[p + n] === out[i + n]) n++; if (n > best.n || (n === best.n && res.length && b.k === res[res.length - 1].b)) best = { n, b: b.k }; } }
    if (!best.n) best = { n: 1, b: null }; res.push({ from: i, n: best.n, b: best.b }); i += best.n;
  }
  return res;
}
function write(ai, start, n, how, r, max = 40) { const o = start.slice(); while (o.length < max && o[o.length - 1] !== '。') { const c = choose(nextOf(ai, o, n).list, how, r); if (!c) break; o.push(c.w); } return o; }
const prep = b => { b.words = b.w.split('|'); b.pos = new Map(); b.words.forEach((w, i) => { if (!b.pos.has(w)) b.pos.set(w, []); b.pos.get(w).push(i); }); return b; };
const STARTS = [['ごん|は', 'gon'], ['子狐|は', 'tebukuro'], ['二人|の', 'chumon'], ['クラムボン|は', 'yamanashi'], ['カンダタ|は', 'kumo'], ['杜子春|は', 'toshi'], ['校長先生|は', '']];
/*END*/

// ---------------------------------------------------------------- 舞台
const S = { start: 'ごん|は', n: 2, how: 'lot', seed: 5 };
{ const n = +Q.get('n'); if (n >= 1 && n <= 3) S.n = n; if (['top', 'lot', 'wild'].includes(Q.get('how'))) S.how = Q.get('how'); const s = +Q.get('start'); if (s >= 1 && s <= STARTS.length) S.start = STARTS[s - 1][0]; }
const narrow = $('view').clientWidth < 520;
const VW = { follow: { tgt: [0, 1.5, 0], dist: 11, th: -0.12, ph: 0.2 }, all: { tgt: [0, 1.2, 0], dist: 20, th: 0, ph: 0.24 }, top: { tgt: [0, 0, 0], dist: 13, th: 0, ph: 1.1 } };
const v = createView($('view'), { views: VW, camRow: '#camRow', bg: 0x15263a, minDist: 3, maxDist: 60, near: 0.1, far: 200, fog: [26, 70] });
const { scene } = v, A = animator(v); stage(v, { size: 12, env: [0x33506e, 0x9fd4ff, 0xffe9c8], power: 2.1, hemi: 0.5, exposure: 1.12, sun: [-0.5, 1.2, 0.9] });
const BK = { gon: 0xe8793a, tebukuro: 0x58a8e6, chumon: 0x4fb46d, yamanashi: 0x9a86ee, kumo: 0xe25d86, toshi: 0xdcb236 }, GRAY = 0x8b98a8, hex = c => '#' + c.toString(16).padStart(6, '0');
const world = new THREE.Group(); scene.add(world);
const ground = new THREE.Mesh(new THREE.PlaneGeometry(220, 60), new THREE.MeshStandardMaterial({ color: 0x1c3550, roughness: 0.5, metalness: 0.1, envMapIntensity: 0.6 })); ground.rotation.x = -PI / 2; ground.receiveShadow = true; scene.add(ground);
{ const g = tex(canvas(128, 128, c => { c.strokeStyle = 'rgba(140,200,255,.32)'; c.lineWidth = 2; c.strokeRect(0, 0, 128, 128); }), [110, 30]); const m = new THREE.Mesh(new THREE.PlaneGeometry(220, 60), new THREE.MeshBasicMaterial({ map: g, transparent: true, depthWrite: false })); m.rotation.x = -PI / 2; m.position.y = 0.004; scene.add(m); }

// ---- 本だな（読ませた本）
const shelf = new THREE.Group(); scene.add(shelf); const bookM = {};
function makeBooks(books) {
  books.forEach((b, i) => {
    const g = new THREE.Group(), w = 1.35, h = 1.95, d = 0.34, c = BK[b.k]; g.position.set((i - 2.5) * 1.75, 0, -4.4); g.rotation.y = (2.5 - i) * 0.05;
    const cover = new THREE.Mesh(merge([[bx(w, h, 0.05), c, T(0, h / 2, d / 2)], [bx(w, h, 0.05), c, T(0, h / 2, -d / 2)], [bx(0.05, h, d), c, T(-w / 2, h / 2, 0)], [bx(w - 0.08, h - 0.1, d - 0.05), 0xf7f1e2, T(0.02, h / 2, 0)]]), VC({ roughness: 0.55 })); cover.castShadow = true; g.add(cover);
    const cv = canvas(270, 390, (q, W, H) => { q.fillStyle = hex(c); q.fillRect(0, 0, W, H); q.fillStyle = 'rgba(255,255,255,.93)'; q.fillRect(26, 26, W - 52, H - 52); q.fillStyle = '#1d2a36'; q.textAlign = 'center'; const t = b.t, z = t.length > 6 ? 34 : 44; q.font = `800 ${z}px "Hiragino Mincho ProN","Yu Mincho",serif`; [...t].forEach((ch, j) => q.fillText(ch === 'ー' ? '｜' : ch, W / 2 + 26, 78 + j * (z + 3))); q.font = '700 22px sans-serif'; [...b.a].forEach((ch, j) => q.fillText(ch, W / 2 - 66, 210 + j * 25)); });
    const f = new THREE.Mesh(new THREE.PlaneGeometry(w - 0.02, h - 0.02), new THREE.MeshStandardMaterial({ map: tex(cv), roughness: 0.6, transparent: true })); f.position.set(0, h / 2, d / 2 + 0.028); g.add(f);
    shelf.add(g); bookM[b.k] = { g, cover, f, y: 0, on: 1, hop: 0 };
  });
}
// ---- ロボット
const bot = new THREE.Group(); scene.add(bot); const bp = {};
{ const wh = M(0xf4f7fa, { roughness: 0.35 }), dk = M(0x1b2836, { roughness: 0.25 }), ac = M(0x36b3c6, { roughness: 0.4 }), put = (g, m, x, y, z, p = bot) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.castShadow = true; p.add(o); return o; };
  put(rbox(0.52, 0.42, 0.4, 0.12), wh, 0, 0.42, 0); put(ball(0.07), ac, 0, 0.42, 0.21); bp.head = new THREE.Group(); bp.head.position.y = 0.68; bot.add(bp.head); put(rbox(0.72, 0.5, 0.5, 0.18), wh, 0, 0.27, 0, bp.head); put(rbox(0.56, 0.32, 0.06, 0.03), dk, 0, 0.27, 0.235, bp.head);
  const ey = new THREE.MeshBasicMaterial({ color: 0x7ff0ff, toneMapped: false }); bp.eL = put(ball(0.052), ey, -0.13, 0.28, 0.27, bp.head); bp.eR = put(ball(0.052), ey, 0.13, 0.28, 0.27, bp.head); put(new THREE.CylinderGeometry(0.014, 0.014, 0.18, 8), dk, 0, 0.6, 0, bp.head); bp.lamp = put(ball(0.06), new THREE.MeshBasicMaterial({ color: 0xffd45e, toneMapped: false }), 0, 0.71, 0, bp.head);
  for (const s of [-1, 1]) { put(rbox(0.12, 0.26, 0.14, 0.05), ac, s * 0.33, 0.42, 0); put(rbox(0.17, 0.2, 0.24, 0.06), dk, s * 0.13, 0.11, 0.02); } }

// ---- 言葉のブロック（道）
const BH = 0.62; let ai = null, BOOKS = [], on = new Set(), out = [], blocks = [], cand = [], busy = false, auto = false, done = false, endX = 0, rnd = seeded(1), five = '';
const wOf = w => Math.max(0.62, 0.36 * [...w].reduce((a, c) => a + (/[ -~]/.test(c) ? 0.6 : 1), 0) + 0.3);
function block(w, col) { const g = new THREE.Group(), W = wOf(w), m = M(col, { roughness: 0.45 }), b = new THREE.Mesh(rbox(W - 0.05, BH, 0.8, 0.09), m); b.position.y = BH / 2; b.castShadow = b.receiveShadow = true; g.add(b); const t = textSprite(w, { flat: true, h: 0.56, color: '#fff', bg: null }); t.position.set(0, BH / 2, 0.412); g.add(t); g.userData = { W, m, goal: new THREE.Color(col), t }; return g; }
function addBlock(w, snap, from) {
  const g = block(w, GRAY), W = g.userData.W, x = endX + W / 2; endX += W; world.add(g); blocks.push(g); g.position.set(x, 0, 0); g.userData.x = x;
  if (from && !snap) { const p = from.clone(); A.run(auto ? 0.28 : 0.5, k => { g.position.set(lerp(p.x, x, k), lerp(p.y, 0, k) + Math.sin(k * PI) * 0.9, lerp(p.z, 0, k)); }, { e: ease.io }); }
  color(); return g;
}
const seams = Array.from({ length: 24 }, () => { const m = new THREE.Mesh(bx(0.07, 1.02, 0.98), new THREE.MeshBasicMaterial({ color: 0xff3b2f, toneMapped: false })); m.visible = false; world.add(m); return m; });
function color() { const p = pieces(ai, out); seams.forEach((m, j) => { const q = p[j + 1], b = q && blocks[q.from]; m.visible = !!b; if (b) m.position.set(b.userData.x - b.userData.W / 2, 0.5, 0); }); p.forEach((s, j) => { for (let i = s.from; i < s.from + s.n; i++) if (blocks[i]) { blocks[i].userData.goal.set(s.b ? BK[s.b] : GRAY); blocks[i].userData.gap = j; } }); return p; }
function hop(x, dur) { const f = bot.position.x; A.run(dur, k => { bot.position.x = lerp(f, x, k); bot.position.y = BH + Math.sin(k * PI) * 0.75; bot.rotation.z = -Math.sin(k * PI) * 0.12; }, { e: ease.io }); }

// ---- 候補の柱
const pillars = new THREE.Group(); scene.add(pillars);
function clearCand() { for (const c of cand) { pillars.remove(c.g); c.g.traverse(o => { o.geometry && o.geometry.dispose(); }); } cand = []; }
function showCand(list, pickW) {
  clearCand(); const top = list.slice(0, narrow ? 5 : 6); if (pickW && !top.includes(pickW)) top[top.length - 1] = pickW; const rest = list.length - top.length, restP = 1 - top.reduce((a, b) => a + b.p, 0), n = top.length;
  let px = endX + 1.0;
  top.forEach((c, i) => {
    const tw = Math.max(1.0, wOf(c.w) + 0.02), x = px + tw / 2, col = 0x2f8fb5, g = new THREE.Group(); px += tw + 0.16; const H = 0.12 + c.p * 4.2, m = M(col, { roughness: 0.35, emissive: 0x0a3a55, emissiveIntensity: 0.6 }), b = new THREE.Mesh(rbox(0.86, 1, 0.8, 0.06), m); b.position.y = 0.5; b.castShadow = true; const bar = new THREE.Group(); bar.add(b); bar.scale.y = 0.001; g.add(bar);
    const t = textSprite(c.w, { h: 0.5, color: '#10202e' }), q = textSprite(c.p >= 0.0095 ? Math.round(c.p * 100) + '%' : '1%より下', { h: 0.36, color: '#bfe9ff', bg: null }); g.add(t, q); g.position.set(x, 0, 0); pillars.add(g);
    const o = { g, c, bar, t, q, m, H, x, h: 0.001, s: 1 }; cand.push(o); A.run(auto ? 0.22 : 0.5, k => { o.h = Math.max(0.001, H * k); }, { e: ease.back, delay: auto ? 0 : i * 0.05 });
  });
  if (rest > 0) { const g = new THREE.Group(), t = textSprite(`ほか${rest}語\nあわせて${Math.max(1, Math.round(restP * 100))}%`, { h: 0.4, color: '#bfe9ff', bg: 'rgba(16,32,46,.75)' }); g.add(t); t.position.y = 0.5; g.position.set(px + 0.55, 0, 0); pillars.add(g); cand.push({ g, rest: true, h: 0, bar: null }); }
}
v.onFrame((t, dt) => {
  for (const c of cand) if (c.bar) { c.bar.scale.y = c.h; c.t.position.y = c.h + 0.34; c.q.position.y = c.h + 0.78; }
  for (const b of blocks) b.userData.m.color.lerp(b.userData.goal, Math.min(1, dt * 7));
  shelf.position.x += (v.goal.tgt.x - shelf.position.x) * Math.min(1, dt * 2.5);
  for (const k in bookM) { const b = bookM[k], sel = on.has(k) ? 1 : 0; b.on += (sel - b.on) * Math.min(1, dt * 5); b.hop = Math.max(0, b.hop - dt * 1.6); b.g.position.y = -1.35 * (1 - b.on) + Math.sin(b.hop * PI) * 0.45; b.g.scale.setScalar(0.75 + 0.25 * b.on); b.f.material.color.setScalar(0.35 + 0.65 * b.on); }
  const bl = Math.sin(t * 0.9) > 0.985 ? 0.1 : 1; bp.eL.scale.y = bp.eR.scale.y = bl; bp.head.rotation.y = 0.25 + Math.sin(t * 0.8) * 0.12; bp.lamp.scale.setScalar(busy ? 1 + Math.abs(Math.sin(t * 12)) * 0.5 : 1);
  ground.position.x = Math.round(v.cam.tgt.x);
});
function frameCam() {
  const el = $('view'), asp = Math.max(1.6, el.clientWidth / Math.max(1, el.clientHeight)), half = Math.tan((v.camera ? v.camera.fov : 40) * PI / 360) * asp, w = endX + 1.6;
  VW.follow.tgt = [endX + (narrow ? 1.3 : 0.9), narrow ? 1.7 : 1.45, 0]; VW.follow.dist = narrow ? 11.5 : 11; VW.top.tgt = [endX, 0, 0];
  VW.all.tgt = [endX / 2, 1, 0]; VW.all.dist = clamp(w / (2 * half) + 0.9, 9, 58);
  const c = document.querySelector('#camRow button.on'); v.setView(c ? c.dataset.v : 'follow');
}

// ---------------------------------------------------------------- 進める
const spans = (o, p) => p.map(s => `<span style="border-bottom:3px solid ${s.b ? hex(BK[s.b]) : '#8b98a8'};padding-bottom:1px">${o.slice(s.from, s.from + s.n).join('')}</span>`).join('');
const nameOf = k => (BOOKS.find(b => b.k === k) || {}).t;
function verdict(o) {
  const p = pieces(ai, o), bs = new Set(p.map(x => x.b).filter(Boolean)), unk = p.some(x => !x.b);
  if (p.length === 1 && p[0].b) return `『${nameOf(p[0].b)}』に、このまま出てくる文です（まる写し）`;
  const nm = [...bs].slice(0, 3).map(k => `『${nameOf(k)}』`).join('') + (bs.size > 3 ? `など${bs.size}冊` : ''), n = p.filter(x => x.b).length;
  return `この文は、どの本にもありません。${nm}の文のかけらを、${n}つつないだものです${unk ? '。はじめの言葉は、どの本にも出てきません' : ''}`;
}
function refresh() {
  const c = nextOf(ai, out, S.n), p = pieces(ai, out); $('resLabel').textContent = done ? 'AIが書いた文' : 'AIが書いているところ'; $('big').innerHTML = spans(out, p) + (done ? '' : '<span style="opacity:.35">＿</span>'); $('bigUnit').textContent = '';
  $('sub').textContent = done ? verdict(out) : `次の言葉の候補は${c.list.length}語。${c.used < Math.min(S.n, out.length) ? `「${out.slice(-S.n).join('')}」という並びは読んだことがないので、直前の${c.used}語だけで選びます` : `いちばん多いのは「${c.list[0] ? c.list[0].w : '—'}」`}`;
  const st = [['s1', '読んだ言葉', ai.total.toLocaleString() + '語'], ['s2', '次の言葉の候補', done ? '—' : c.list.length + '語'], ['s3', 'つないだ数', p.length + 'つ']]; for (const [id, k, x] of st) { const e = $(id); e.textContent = x; e.parentElement.querySelector('.k').textContent = k; }
  $('resNote').innerHTML = `線の色は、その並びが出てくる本の色です。赤い線は、別の場面や別の本へ飛んだ「つなぎ目」です。このAIは、${ai.use.length}冊・${ai.total.toLocaleString()}語を読んで「直前の${S.n}語のあとに、どの言葉が何回来たか」を数えただけの、いちばん小さな見本です。ふだん使われている生成AIは、けたちがいに多くの文章と、ずっと長い前後のつながりを使いますが、「次に来そうな言葉を確率で選ぶ」ところは同じ考え方です。`;
  $('nextBtn').disabled = busy || done; $('autoBtn').disabled = busy; $('fiveBtn').disabled = busy; $('autoBtn').innerHTML = done ? '↺ 同じはじまりで、もう一度' : '⏩ 文のおわりまで書かせる'; for (const x of ['nextBtn', 'autoBtn', 'fiveBtn']) $(x).style.opacity = $(x).disabled ? 0.45 : 1;
}
function step(cb) {
  const c = nextOf(ai, out, S.n), w = choose(c.list, S.how, rnd); if (!w) { finish(); return; } busy = true; if (!cand.length || !cand.some(q => q.c === w || (q.c && q.c.w === w.w))) showCand(c.list, c.list.find(x => x.w === w.w)); refresh();
  const P = cand.filter(q => q.c), hit = P.findIndex(q => q.c.w === w.w), laps = auto ? 0 : S.how === 'top' ? 0 : P.length > 1 ? 9 + hit : 0; let d = auto ? 0.24 : 0.55; const glow = (q, k) => { q.m.emissive.set(k ? 0xffb020 : 0x0a3a55); q.m.emissiveIntensity = k ? 0.9 : 0.6; q.m.color.set(k ? 0xffc23d : 0x2f8fb5); };
  for (let i = 0; i < laps; i++) { const j = ((hit - (laps - 1 - i)) % P.length + P.length * 9) % P.length; A.run(0.01, () => {}, { delay: d, done: () => P.forEach((q, z) => glow(q, z === j)) }); d += 0.045 + i * i * 0.0018; }
  A.run(0.01, () => {}, { delay: d, done: () => P.forEach((q, z) => glow(q, z === hit)) });
  A.run(0.01, () => {}, { delay: d + (auto ? 0.1 : 0.32), done: () => {
    const q = P[hit], from = new THREE.Vector3(q.x, q.h + 0.2, 0); out.push(w.w); const g = addBlock(w.w, false, from), pc = pieces(ai, out), b = pc[pc.length - 1].b; if (b && bookM[b]) bookM[b].hop = 1; clearCand(); hop(g.userData.x, auto ? 0.28 : 0.5); frameCam();
    if (w.w === '。' || out.length >= 40) { A.run(0.01, () => {}, { delay: 0.55, done: finish }); return; }
    A.run(0.01, () => {}, { delay: auto ? 0.3 : 0.55, done: () => { busy = false; if (cb) cb(); else { showCand(nextOf(ai, out, S.n).list); refresh(); } } });
  } });
}
function finish() { busy = auto = false; done = true; clearCand(); refresh(); const c = document.querySelector('#camRow button.on'); if (!c || c.dataset.v === 'follow') { frameCam(); v.setView('all'); } A.run(0.7, k => { bot.position.y = BH + Math.abs(Math.sin(k * PI * 2)) * 0.5; }, {}); }
function reset(keepSeed) {
  A.stop(); clearCand(); for (const b of blocks) world.remove(b); blocks = []; seams.forEach(m => m.visible = false); out = []; endX = 0; busy = auto = done = false; if (!keepSeed) S.seed++; rnd = seeded(S.seed * 9973 + 17); for (let i = 0; i < 5; i++) rnd();
  for (const w of S.start.split('|')) { out.push(w); addBlock(w, true); } bot.position.set(blocks[blocks.length - 1].userData.x, BH, 0); bot.rotation.z = 0; v.setView('follow'); frameCam(); showCand(nextOf(ai, out, S.n).list); refresh();
}
function run() { if (done) { reset(); } auto = true; const go = () => { if (!auto) return; step(go); }; go(); }
function writeFive() {
  let h = ''; const seen = new Set(); for (let i = 0; i < 5; i++) { const o = write(ai, S.start.split('|'), S.n, S.how, rnd), p = pieces(ai, o); seen.add(o.join('')); h += `<li style="margin:0 0 7px;line-height:1.9">${spans(o, p)}</li>`; }
  $('fiveOut').innerHTML = `<p style="margin:10px 0 6px;font-weight:800;font-size:14px">同じはじまり、同じAIで、5回書かせた文（${seen.size}通り）</p><ol style="margin:0;padding-left:22px;font-size:14.5px">${h}</ol>`;
}
function pick(id, opts, key, cb) { const r = $(id); r.innerHTML = opts.map(([k, t]) => `<button type="button" data-k="${k}">${t}</button>`).join(''); const m = () => r.querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.k === String(S[key]))); r.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; S[key] = typeof S[key] === 'number' ? +b.dataset.k : b.dataset.k; m(); cb(); }); m(); }
function buildAI() { ai = train(BOOKS, on); $('fiveOut').innerHTML = ''; reset(true); }
fetch('/sims/kotoba-ai-3d/books.json').then(r => r.json()).then(j => {
  BOOKS = j.books.map(prep); on = new Set(BOOKS.map(b => b.k)); const q = Q.get('books'); if (q) on = new Set(q.split(',').filter(k => BK[k])); makeBooks(BOOKS);
  pick('start', STARTS.map(([w]) => [w, w.replace('|', '') + '…']), 'start', () => { $('fiveOut').innerHTML = ''; reset(true); });
  pick('nword', [[1, '直前の1語'], [2, '直前の2語'], [3, '直前の3語']], 'n', () => { $('fiveOut').innerHTML = ''; reset(true); });
  pick('how', [['top', 'いつも1番多い言葉'], ['lot', 'くじ引き（多いほど当たりやすい）'], ['wild', '冒険（めずらしい言葉も選ぶ）']], 'how', () => { $('fiveOut').innerHTML = ''; reset(true); });
  const R = $('books'), draw = () => { R.innerHTML = BOOKS.map(b => `<button type="button" data-k="${b.k}" class="${on.has(b.k) ? 'on' : ''}" style="${on.has(b.k) ? `background:${hex(BK[b.k])};border-color:${hex(BK[b.k])}` : ''}">${b.t}</button>`).join(''); }; draw();
  R.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const k = b.dataset.k; if (on.has(k)) { if (on.size === 1) return; on.delete(k); } else on.add(k); draw(); buildAI(); });
  $('nextBtn').onclick = () => { if (!busy && !done) step(); }; $('autoBtn').onclick = () => { if (!busy) run(); }; $('fiveBtn').onclick = () => { if (!busy) writeFive(); };
  $('legend').innerHTML = BOOKS.map(b => `<span><i style="background:${hex(BK[b.k])}"></i>${b.t}</span>`).join('') + '<span><i style="background:#ff3b2f;width:4px;height:13px;border:0"></i>つなぎ目</span>';
  buildAI(); v.setView('follow', true); window.__kai = { S, get out() { return out; }, get ai() { return ai; }, get busy() { return busy; }, get done() { return done; }, pieces, write };
}).catch(e => { window.__err = String(e && e.stack || e); $('big').textContent = '本を読みこめませんでした'; });
