import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI, G = 5, NB = 4;   // 交差点 5×5、区画 4×4、1区画 5
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0, 1], dist: 40, th: 0, ph: 0.8 }, top: { tgt: [0, 0, 0], dist: 42, th: 0, ph: 1.45 }, walk: { tgt: [0, 1, 6], dist: 14, th: 0, ph: 0.3 } },
  camRow: '#camRow', bg: 0xe6ece4, minDist: 6, maxDist: 90,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(120, 120), mat(0x8f959b)); ground.rotation.x = -PI / 2; ground.receiveShadow = true; scene.add(ground);
const nx = i => (i - 2) * G, nz = j => (j - 2) * G;
// 建物：区画（a,b）a=左から0〜3、b=上（北）から0〜3
const PL = [['station', '駅', 1, 3, 0xd9644a, '🚉'], ['park', '公園', 2, 3, 0x7fbf6a, '🌳'], ['library', '図書館', 0, 1, 0x9a7fd1, '📚'], ['hospital', '病院', 3, 0, 0xf2f2f2, '🏥'], ['post office', 'ゆうびん局', 2, 1, 0xe2622a, '📮'], ['school', '学校', 0, 0, 0xe9c9a3, '🏫'], ['bookstore', '本屋', 3, 2, 0x4f9fd8, '📖'], ['supermarket', 'スーパーマーケット', 1, 1, 0xe3c33d, '🛒'], ['police station', '警察しょ', 1, 0, 0x5a6f8f, '🚓'], ['restaurant', 'レストラン', 3, 1, 0xd98aa8, '🍴'], ['flower shop', '花屋', 0, 2, 0xf0a8c0, '💐'], ['fire station', '消防しょ', 2, 0, 0xc8553d, '🚒']];
const used = {};
PL.forEach(([en, ja, a, b, col, em]) => { used[a + ',' + b] = en; const cx = (a - 1.5) * G, cz = (b - 1.5) * G;
  if (en === 'park') { const m = new THREE.Mesh(new THREE.BoxGeometry(G - 1.2, 0.15, G - 1.2), mat(col)); m.position.set(cx, 0.08, cz); scene.add(m); for (const [dx, dz] of [[-1, -1], [1, 0.6], [0.2, -0.4]]) { const t = new THREE.Mesh(new THREE.SphereGeometry(0.6, 12, 8), mat(0x4f9a4a)); t.position.set(cx + dx, 1, cz + dz); t.castShadow = true; scene.add(t); } }
  else { const h = 1.6 + ((a * 3 + b * 5) % 4) * 0.5; const m = new THREE.Mesh(new THREE.BoxGeometry(G - 1.4, h, G - 1.4), mat(col)); m.position.set(cx, h / 2, cz); m.castShadow = m.receiveShadow = true; scene.add(m); }
  v.label(em + ' ' + en, [cx, 3.6, cz]); });
for (let a = 0; a < NB; a++) for (let b = 0; b < NB; b++) { const cx = (a - 1.5) * G, cz = (b - 1.5) * G; const m = new THREE.Mesh(new THREE.BoxGeometry(G - 1, 0.08, G - 1), mat(used[a + ',' + b] ? 0xd9d5cc : 0xb9cf9a)); m.position.set(cx, 0.04, cz); m.receiveShadow = true; scene.add(m); }
// 歩く人（向きが分かるように、前に矢印）
const me = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.32, 0.7, 4, 10), mat(0x22262b)); b.position.y = 0.75; const h = new THREE.Mesh(new THREE.SphereGeometry(0.26, 14, 10), mat(0xf0c9a0)); h.position.y = 1.55; const ar = new THREE.Mesh(new THREE.ConeGeometry(0.3, 0.8, 12), mat(0xd6352b)); ar.rotation.x = -PI / 2; ar.position.set(0, 0.15, -0.9); me.add(b, h, ar); me.traverse(o => { o.castShadow = true; }); scene.add(me); }
const lMe = v.label('You are here.', [0, 0, 0], { accent: true });
const trail = new THREE.Line(new THREE.BufferGeometry(), new THREE.LineBasicMaterial({ color: 0xd6352b })); scene.add(trail);
const DX = [0, 1, 0, -1], DZ = [-1, 0, 1, 0];   // 0=北（おく） 1=東（右） 2=南（手前） 3=西（左）
const START = { i: 2, j: 4, d: 0 }; let st = { ...START }, path = [[2, 4]], log = [], dest = 'library', queue = [], anim = null;
const DEST = PL.filter(p => p[0] !== 'station' && p[0] !== 'park');
$('dest').innerHTML = DEST.map(p => '<option value="' + p[0] + '"' + (p[0] === dest ? ' selected' : '') + '>' + p[5] + ' the ' + p[0] + '（' + p[1] + '）</option>').join('');
const sideBlocks = s => { const { i, j, d } = s; return d === 0 ? [[i - 1, j - 1], [i, j - 1]] : d === 1 ? [[i, j - 1], [i, j]] : d === 2 ? [[i, j], [i - 1, j]] : [[i - 1, j], [i - 1, j - 1]]; };   // [左前, 右前]
const where = s => { const [l, r] = sideBlocks(s).map(b => used[b.join(',')]); return l === dest ? 'left' : r === dest ? 'right' : null; };
const canF = s => { const i = s.i + DX[s.d], j = s.j + DZ[s.d]; return i >= 0 && i <= 4 && j >= 0 && j <= 4; };
const ORD = ['', 'first', 'second', 'third', 'fourth'], ORDJ = ['', '1つ目', '2つ目', '3つ目', '4つ目'];
function route() {   // お手本：いちばん少ない手数の道（はば優先探索）
  const key = s => s.i + ',' + s.j + ',' + s.d, q = [[{ ...START }, []]], seen = new Set([key(START)]);
  while (q.length) { const [s, acts] = q.shift(); if (where(s)) return acts;
    for (const a of ['F', 'L', 'R']) { const n = { ...s }; if (a === 'F') { if (!canF(s)) continue; n.i += DX[s.d]; n.j += DZ[s.d]; } else n.d = (s.d + (a === 'R' ? 1 : 3)) % 4; if (seen.has(key(n))) continue; seen.add(key(n)); q.push([n, [...acts, a]]); } }
  return [];
}
function sentences(acts, side) {
  const en = [], ja = []; let f = 0;
  for (const a of acts) { if (a === 'F') { f++; continue; }
    const t = a === 'R' ? 'right' : 'left', tj = a === 'R' ? '右' : '左';
    if (f) { en.push('Go straight and turn ' + t + ' at the ' + ORD[f] + ' corner.'); ja.push('まっすぐ行って、' + ORDJ[f] + 'の角を' + tj + 'に曲がってください。'); } else { en.push('Turn ' + t + '.'); ja.push(tj + 'に曲がってください。'); } f = 0; }
  if (f) { en.push('Go straight for ' + (f === 1 ? 'one block.' : ['', '', 'two', 'three', 'four'][f] + ' blocks.')); ja.push('まっすぐ' + f + '区画（ブロック）進んでください。'); }
  if (side) { en.push('You can see it on your ' + side + '.'); ja.push((side === 'right' ? '右' : '左') + 'がわに見えます。'); }
  return [en, ja];
}
function show() {
  me.position.set(nx(st.i), 0, nz(st.j)); me.rotation.y = -st.d * PI / 2; lMe.at(nx(st.i), 2.4, nz(st.j));
  trail.geometry.dispose(); trail.geometry = new THREE.BufferGeometry().setFromPoints(path.map(([i, j]) => new THREE.Vector3(nx(i), 0.12, nz(j))));
  const side = where(st), p = PL.find(x => x[0] === dest), [en, ja] = sentences(log, side);
  lMe.set(side ? "Here we are!" : 'You are here.');
  $('big').textContent = side ? 'It’s on your ' + side + '.' : log.length ? ({ F: 'Go straight.', L: 'Turn left.', R: 'Turn right.' })[log[log.length - 1]] : 'Where is the ' + dest + '?';
  $('sub').textContent = side ? p[1] + 'は、あなたの' + (side === 'right' ? '右' : '左') + 'がわにあります（着きました）' : log.length ? ({ F: 'まっすぐ進んでください。', L: '左に曲がってください。', R: '右に曲がってください。' })[log[log.length - 1]] : p[1] + 'はどこですか？（駅の前からスタート）';
  $('sQ').textContent = 'Excuse me. Where is the ' + dest + '?'; $('sN').textContent = log.length + ' 回（お手本は ' + route().length + ' 回）'; $('sS').textContent = side ? '着きました 🎉' : 'まだ着いていません';
  $('resNote').innerHTML = '<strong>ここまでの道案内（英語）</strong><br>' + (en.length ? en.map((s, k) => '<b>' + s + '</b><br><span style="font-size:13px;color:#555">' + ja[k] + '</span>').join('<br>') : '下のボタンで、人を動かしてみましょう。「お手本を見る」をおすと、道案内の例が出ます。') + '<br><br><b>道案内でよく使う表現</b><br>Go straight.（まっすぐ行く）／Turn right. ・ Turn left.（右・左に曲がる）／at the second corner（2つ目の角で）／for two blocks（2区画）<br>You can see it on your right.（右がわに見えます）／It’s next to the park.（公園のとなりです）／It’s between the school and the flower shop.（学校と花屋の間です）<br><span style="font-size:12.5px">※ 赤い矢印が、人の向いている向きです。「右」「左」は、歩いている人から見た向きで考えます。</span>';
  window.SHARE = 'Where is the ' + dest + '? 🗺️ Go straight, turn right...\n3Dの町で、英語の道案内を練習👇';
}
function act(a) { if (where(st) && a === 'F' && false) return; if (a === 'F') { if (!canF(st)) return; st.i += DX[st.d]; st.j += DZ[st.d]; path.push([st.i, st.j]); } else st.d = (st.d + (a === 'R' ? 1 : 3)) % 4; log.push(a); show(); }
function reset() { st = { ...START }; path = [[2, 4]]; log = []; queue = []; show(); }
$('goBtn').onclick = () => { queue = []; act('F'); }; $('leftBtn').onclick = () => { queue = []; act('L'); }; $('rightBtn').onclick = () => { queue = []; act('R'); }; $('resetBtn').onclick = reset;
$('modelBtn').onclick = () => { reset(); queue = route(); anim = 0; };
$('dest').addEventListener('input', () => { dest = $('dest').value; reset(); });
v.onFrame((t, dt) => { if (!queue.length) return; anim += dt; if (anim > 0.6) { anim = 0; act(queue.shift()); } });
show();
