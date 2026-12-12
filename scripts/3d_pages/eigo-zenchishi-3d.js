import { THREE, createView, mat } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI;
const v = createView($('view'), {
  views: { front: { tgt: [0, 1, 0], dist: 13, th: 0.25, ph: 0.3 }, top: { tgt: [0, 0.5, 0], dist: 13, th: 0, ph: 1.35 }, side: { tgt: [0, 1, 0], dist: 13, th: 1.2, ph: 0.25 } },
  camRow: '#camRow', bg: 0xf3f1ea, minDist: 5, maxDist: 30,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.14 })); ground.rotation.x = -PI / 2; ground.position.y = -0.01; ground.receiveShadow = true; scene.add(ground);
const grid = new THREE.GridHelper(30, 30, 0xd8d3c6, 0xe6e2d8); grid.position.y = -0.005; scene.add(grid);
// つくえ（下にもぐれる）と、上にのった箱（中に入れられる）。もう1つの箱は between 用
const wood = mat(0xc89a66), boxM = new THREE.MeshStandardMaterial({ color: 0x6fa8dc, roughness: 0.8, transparent: true, opacity: 0.55, side: THREE.DoubleSide });
const desk = new THREE.Group(); scene.add(desk);
{ const top = new THREE.Mesh(new THREE.BoxGeometry(4, 0.15, 2.4), wood); top.position.y = 1.6; top.castShadow = top.receiveShadow = true; desk.add(top);
  for (const [x, z] of [[-1.8, -1], [1.8, -1], [-1.8, 1], [1.8, 1]]) { const l = new THREE.Mesh(new THREE.BoxGeometry(0.15, 1.6, 0.15), wood); l.position.set(x, 0.8, z); l.castShadow = true; desk.add(l); } }
const mkBox = () => { const g = new THREE.Group(); const w = 1.3, h = 1, t = 0.05;
  [[w, t, w, 0, t / 2, 0], [w, h, t, 0, h / 2, -w / 2], [w, h, t, 0, h / 2, w / 2], [t, h, w, -w / 2, h / 2, 0], [t, h, w, w / 2, h / 2, 0]].forEach(([a, b, c, x, y, z]) => { const m = new THREE.Mesh(new THREE.BoxGeometry(a, b, c), boxM); m.position.set(x, y, z); m.castShadow = true; g.add(m); });
  return g; };
const box = mkBox(); box.position.set(-0.9, 1.675, 0); scene.add(box);
const box2 = mkBox(); box2.position.set(1.1, 1.675, 0); scene.add(box2);   // between のときだけ出す
const THINGS = { ball: ['ball', 'ボール', 'The', 0xd6352b], apple: ['apple', 'りんご', 'The', 0x7fb53f], cat: ['cat', 'ねこ', 'The', 0xf0a020], pen: ['pencil case', 'ふでばこ', 'The', 0x8e6fd0] };
const thing = new THREE.Group(); scene.add(thing);
function mkThing(k) { thing.clear(); const col = THINGS[k][3];
  if (k === 'cat') { const b = new THREE.Mesh(new THREE.SphereGeometry(0.3, 24, 16), mat(col)); b.scale.set(1.2, 0.9, 0.9); b.position.y = 0.27; const h = new THREE.Mesh(new THREE.SphereGeometry(0.2, 20, 14), mat(col)); h.position.set(0.3, 0.52, 0); thing.add(b, h); for (const z of [-0.1, 0.1]) { const e = new THREE.Mesh(new THREE.ConeGeometry(0.07, 0.14, 8), mat(col)); e.position.set(0.3, 0.74, z); thing.add(e); } }
  else if (k === 'pen') { const b = new THREE.Mesh(new THREE.BoxGeometry(0.8, 0.22, 0.32), mat(col)); b.position.y = 0.11; thing.add(b); }
  else { const b = new THREE.Mesh(new THREE.SphereGeometry(0.3, 28, 20), mat(col)); b.position.y = 0.3; thing.add(b); if (k === 'apple') { const s = new THREE.Mesh(new THREE.CylinderGeometry(0.02, 0.02, 0.14, 6), mat(0x5a3d1e)); s.position.y = 0.64; thing.add(s); } }
  thing.traverse(o => { if (o.isMesh) o.castShadow = true; }); }
// 前置詞：英語、意味、置く場所、相手（desk / box）
const PRE = {
  on: ['on', '〜の上に（くっついて）', [0.9, 1.675, 0.3], 'desk'], under: ['under', '〜の下に', [0, 0, 0], 'desk'], in: ['in', '〜の中に', [-0.9, 1.73, 0], 'box'],
  by: ['by', '〜のそばに', [2.9, 0, 0.2], 'desk'], front: ['in front of', '〜の前に', [0, 0, 2.2], 'desk'], behind: ['behind', '〜の後ろに', [0, 0, -2.2], 'desk'],
  next: ['next to', '〜のとなりに', [0.25, 1.675, 0], 'box'], between: ['between', '〜と…の間に', [0.1, 1.675, 0], 'boxes'], over: ['over', '〜の上の方に（はなれて）', [0.9, 3.0, 0], 'desk'],
};
$('pres').innerHTML = Object.entries(PRE).map(([k, p]) => '<button data-k="' + k + '">' + p[0] + '</button>').join('');
$('things').innerHTML = Object.entries(THINGS).map(([k, t], i) => '<button data-k="' + k + '"' + (i === 0 ? ' class="on"' : '') + '>' + t[1] + '</button>').join('');
let curT = 'ball', curP = 'on', quiz = false, ans = null, ok = 0, tried = 0; const goal = new THREE.Vector3();
const lbl = v.label('', [0, 0, 0], { accent: true, obj: thing });
v.label('desk（つくえ）', [-1.9, 1.75, 1.2], { sub: true }); const lBox = v.label('box（はこ）', [-0.9, 2.85, 0], { sub: true });
v.label('← 見ている人はこちら（front）', [0, 0.05, 3.6], { sub: true });
const JA = { on: 'の上に', under: 'の下に', in: 'の中に', by: 'のそばに', front: 'の前に', behind: 'の後ろに', next: 'のとなりに', between: 'の間に', over: 'の上の方に' };
const sentence = (t, p) => { const T = THINGS[t], P = PRE[p]; const obj = P[3] === 'desk' ? 'the desk' : P[3] === 'box' ? 'the box' : 'the boxes';
  return ['The ' + T[0] + ' is ' + P[0] + ' ' + obj + '.', T[1] + 'は、' + (P[3] === 'desk' ? 'つくえ' : P[3] === 'box' ? 'はこ' : '2つのはこ') + JA[p] + 'あります。']; };
function place(p) { curP = p; const P = PRE[p]; goal.set(...P[2]); box2.visible = p === 'between'; if (p === 'between') { box.position.x = -1.1; goal.x = 0; } else box.position.x = -0.9; lBox.at(box.position.x, 2.85, 0); }
function show() {
  const [en, ja] = sentence(curT, curP);
  $('pres').querySelectorAll('button').forEach(b => b.classList.toggle('on', !quiz && b.dataset.k === curP));
  if (quiz) { $('big').textContent = 'The ' + THINGS[curT][0] + ' is ＿＿＿ ' + (PRE[curP][3] === 'desk' ? 'the desk.' : PRE[curP][3] === 'box' ? 'the box.' : 'the boxes.'); $('sub').textContent = '下の4つから、合う言葉をえらんでください'; lbl.set(THINGS[curT][0]); }
  else { $('big').textContent = en; $('sub').textContent = ja; lbl.set(PRE[curP][0]); }
  $('sP').textContent = quiz ? '？' : PRE[curP][0] + '（' + PRE[curP][1] + '）'; $('sT').textContent = THINGS[curT][0] + '（' + THINGS[curT][1] + '）'; $('sQ').textContent = tried ? ok + ' / ' + tried + ' 問' : '—';
  $('resNote').innerHTML = quiz ? '' : '<strong>' + PRE[curP][0] + '</strong>：' + {
    on: '面にくっついて「上に」あるとき。かべや天じょうにくっついているときも on を使います（a picture on the wall）。', under: '何かの真下にあるとき。', in: '箱・部屋・かばんなど、囲まれた物の「中に」あるとき。',
    by: 'すぐ近く・そばにあるとき。near よりも近い感じです。', front: '物の正面・手前にあるとき。3語で1つのまとまりです。', behind: '物の後ろにかくれるようにあるとき。',
    next: 'すぐ横にならんでいるとき。', between: '2つの物の間にあるとき。between A and B の形でも使います。', over: 'はなれて真上にあるとき。くっついていれば on です。',
  }[curP] + '<br>カメラを回して、ちがう向きからも見てみましょう。前・後ろは、見ている人（front のしるし）から見た向きです。';
  window.SHARE = '"' + en + '" 🐈 前置詞を3Dで見ておぼえる👇';
}
function nextQ() { const keys = Object.keys(PRE), tk = Object.keys(THINGS); curT = tk[Math.floor(Math.random() * tk.length)]; mkThing(curT); let p; do { p = keys[Math.floor(Math.random() * keys.length)]; } while (p === curP); place(p); ans = p;
  const opts = [p]; while (opts.length < 4) { const o = keys[Math.floor(Math.random() * keys.length)]; if (!opts.includes(o) && !(p === 'on' && o === 'over') && !(p === 'by' && o === 'next') && !(p === 'next' && o === 'by')) opts.push(o); } opts.sort(() => Math.random() - 0.5);
  $('choices').innerHTML = opts.map(o => '<button data-k="' + o + '">' + PRE[o][0] + '</button>').join(''); $('things').querySelectorAll('button').forEach(b => b.classList.toggle('on', b.dataset.k === curT)); show(); }
$('choices').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || !ans) return; tried++; const right = b.dataset.k === ans; if (right) ok++;
  $('choices').querySelectorAll('button').forEach(x => { x.disabled = true; if (x.dataset.k === ans) x.classList.add('on'); });
  const [en, ja] = sentence(curT, ans); $('big').textContent = (right ? '⭕ ' : '❌ ') + en; $('sub').textContent = ja; $('sQ').textContent = ok + ' / ' + tried + ' 問'; ans = null; speak(en);
  $('choices').insertAdjacentHTML('beforeend', '<button id="nx" style="flex-basis:100%">次の問題 →</button>'); $('nx').onclick = nextQ; });
$('pres').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (quiz) { quiz = false; $('quizBtn').textContent = '🎯 クイズにする'; $('choices').innerHTML = ''; } place(b.dataset.k); show(); speak(sentence(curT, curP)[0]); });
$('things').addEventListener('click', e => { const b = e.target.closest('button'); if (!b || quiz) return; curT = b.dataset.k; mkThing(curT); $('things').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); show(); });
$('quizBtn').onclick = () => { quiz = !quiz; $('quizBtn').textContent = quiz ? '📖 見ておぼえる にもどす' : '🎯 クイズにする'; if (quiz) nextQ(); else { $('choices').innerHTML = ''; show(); } };
function speak(t) { if (!$('snd').checked || !('speechSynthesis' in window)) return; try { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(t); u.lang = 'en-US'; u.rate = 0.85; speechSynthesis.speak(u); } catch (e) {} }
$('say').onclick = () => { const on = $('snd').checked; $('snd').checked = true; speak(quiz && ans ? 'Where is the ' + THINGS[curT][0] + '?' : sentence(curT, curP)[0]); $('snd').checked = on || true; };
v.onFrame((t, dt) => { thing.position.lerp(goal, Math.min(1, dt * 5)); });
mkThing(curT); place('on'); thing.position.copy(goal); show();
