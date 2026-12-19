import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, lerp, burst, sprite } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 1.2, 0], dist: 21, th: 0.15, ph: 0.38 }, top: { tgt: [0, 0, 0], dist: 27, th: 0, ph: 1.3 }, near: { tgt: [0, 1.2, 0], dist: 13, th: 0.4, ph: 0.3 } },
  camRow: '#camRow', bg: 0xeef1f3, minDist: 6, maxDist: 60,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(80, 50), mat(0xdfe6d8)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
// 時間の道（左：過去 → 右：未来）
const road = new THREE.Mesh(new THREE.BoxGeometry(24, 0.12, 2.6), mat(0xffffff)); road.position.y = 0.06; road.receiveShadow = true; scene.add(road);
const tip = new THREE.Mesh(new THREE.ConeGeometry(1.7, 2.2, 3), mat(0xffffff)); tip.rotation.set(PI / 2, 0, -PI / 2); tip.scale.set(1, 1, 0.05); tip.position.set(12.8, 0.06, 0); scene.add(tip);
[[-8, '過去（past）'], [0, '今（now）'], [8, '未来（future）']].forEach(([x, t]) => v.label(t, [x, 0.4, 2.2], { sub: true }));
[[-5, 'yesterday'], [5, 'tomorrow']].forEach(([x, t]) => { const s = sprite(t, { size: 0.5, color: '#6b7280' }); s.position.set(x, 0.35, 1.0); scene.add(s); const m = new THREE.Mesh(new THREE.BoxGeometry(0.06, 0.02, 2.6), mat(0x9aa3ad)); m.position.set(x, 0.13, 0); scene.add(m); });
const nowPole = new THREE.Mesh(new THREE.BoxGeometry(0.1, 3.2, 0.1), mat(0xd6352b)); nowPole.position.set(0, 1.6, -1.1); scene.add(nowPole);
// 人と、していること
const man = new THREE.Group(); { const b = new THREE.Mesh(new THREE.CapsuleGeometry(0.28, 0.7, 4, 12), mat(0x2c6b86)); b.position.y = 0.78; b.castShadow = true; const h = new THREE.Mesh(new THREE.SphereGeometry(0.27, 16, 12), mat(0xf2c9a0)); h.position.y = 1.6; man.add(b, h); scene.add(man); }
const ICON = { play: '⚽', study: '📖', watch: '📺' }, icons = {}; Object.entries(ICON).forEach(([k, e]) => { const s = sprite(e, { size: 0.9 }); s.visible = false; scene.add(s); icons[k] = s; });
const span = new THREE.Mesh(new THREE.BoxGeometry(1, 0.16, 1.5), new THREE.MeshStandardMaterial({ color: 0xf5c84c, transparent: true, opacity: 0.9 })); span.position.y = 0.2; scene.add(span);
const reps = Array.from({ length: 9 }, (_, i) => { const m = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 0.14, 20), mat(0xf5c84c)); m.position.set(-10 + i * 2.5, 0.2, 0); scene.add(m); return m; });
const V = { play: ['play', 'plays', 'played', 'playing', 'soccer', 'サッカーを', ['します', 'しています', 'しました', 'していました', 'する'], 'for three years', '3年間'], study: ['study', 'studies', 'studied', 'studying', 'English', '英語を', ['勉強します', '勉強しています', '勉強しました', '勉強していました', '勉強する'], 'for three years', '3年間'], watch: ['watch', 'watches', 'watched', 'watching', 'TV', 'テレビを', ['見ます', '見ています', '見ました', '見ていました', '見る'], 'for two hours', '2時間'] };
const SB = { I: ['I', '私は', 'am', 'was', 'have', 'do', 'you', 'are', 'were', 'have', 'do'], He: ['He', '彼は', 'is', 'was', 'has', 'does', 'he', 'is', 'was', 'has', 'does'], They: ['They', '彼らは', 'are', 'were', 'have', 'do', 'they', 'are', 'were', 'have', 'do'] };
const cap = s => s[0].toUpperCase() + s.slice(1);
// [名前, 位置x0, x1, 学年のめやす, 形, 文を作る関数]
const T = {
  pres: ['現在形（ふだんのこと・習慣）', -11, 11, '中1', '動詞の原形（主語が3人称単数のときは s / es をつける）', (s, w) => { const third = s[0] === 'He'; return [s[0] + ' ' + (third ? w[1] : w[0]) + ' ' + w[4] + ' every day.', s[1] + '毎日' + w[5] + w[6][0] + '。', cap(s[10]) + ' ' + s[6] + ' ' + w[0] + ' ' + w[4] + ' every day?', s[0] + ' ' + s[5] + (s[5] === 'does' ? "n't " : "n't ") + w[0] + ' ' + w[4] + ' every day.']; }],
  prog: ['現在進行形（今している最中）', -0.6, 0.6, '中1', 'be動詞（am / is / are）＋ 動詞の ing 形', (s, w) => [s[0] + ' ' + s[2] + ' ' + w[3] + ' ' + w[4] + ' now.', s[1] + '今、' + w[5] + w[6][1] + '。', cap(s[7]) + ' ' + s[6] + ' ' + w[3] + ' ' + w[4] + ' now?', s[0] + ' ' + s[2] + ' not ' + w[3] + ' ' + w[4] + ' now.']],
  past: ['過去形（過去にしたこと）', -5, -5, '中1', '動詞の過去形（規則動詞は ed をつける）', (s, w) => [s[0] + ' ' + w[2] + ' ' + w[4] + ' yesterday.', s[1] + '昨日、' + w[5] + w[6][2] + '。', 'Did ' + s[6] + ' ' + w[0] + ' ' + w[4] + ' yesterday?', s[0] + " didn't " + w[0] + ' ' + w[4] + ' yesterday.']],
  pprog: ['過去進行形（過去のある時にしていた最中）', -5.6, -4.4, '中2', 'be動詞の過去形（was / were）＋ 動詞の ing 形', (s, w) => [s[0] + ' ' + s[3] + ' ' + w[3] + ' ' + w[4] + ' at seven yesterday.', s[1] + '昨日の7時に、' + w[5] + w[6][3] + '。', cap(s[8]) + ' ' + s[6] + ' ' + w[3] + ' ' + w[4] + ' at seven yesterday?', s[0] + ' ' + s[3] + ' not ' + w[3] + ' ' + w[4] + ' at seven yesterday.']],
  will: ['未来（will）', 5, 5, '中2', 'will ＋ 動詞の原形', (s, w) => [s[0] + ' will ' + w[0] + ' ' + w[4] + ' tomorrow.', s[1] + '明日、' + w[5] + w[6][4] + 'でしょう（' + w[6][4] + 'つもりです）。', 'Will ' + s[6] + ' ' + w[0] + ' ' + w[4] + ' tomorrow?', s[0] + " won't " + w[0] + ' ' + w[4] + ' tomorrow.']],
  going: ['未来（be going to）', 5, 5, '中2', 'be動詞 ＋ going to ＋ 動詞の原形', (s, w) => [s[0] + ' ' + s[2] + ' going to ' + w[0] + ' ' + w[4] + ' tomorrow.', s[1] + '明日、' + w[5] + w[6][4] + '予定です。', cap(s[7]) + ' ' + s[6] + ' going to ' + w[0] + ' ' + w[4] + ' tomorrow?', s[0] + ' ' + s[2] + ' not going to ' + w[0] + ' ' + w[4] + ' tomorrow.']],
  perf: ['現在完了形（過去から今までずっと）', -8, 0, '中3', 'have / has ＋ 動詞の過去分詞', (s, w) => [s[0] + ' ' + s[4] + ' ' + w[2] + ' ' + w[4] + ' ' + w[7] + '.', s[1] + w[8] + '（ずっと）' + w[5] + w[6][1] + '。', cap(s[9]) + ' ' + s[6] + ' ' + w[2] + ' ' + w[4] + ' ' + w[7] + '?', s[0] + ' ' + s[4] + ' not ' + w[2] + ' ' + w[4] + ' ' + w[7] + '.']],
};
$('tense').innerHTML = Object.entries(T).map(([k, t], i) => '<button data-k="' + k + '"' + (i ? '' : ' class="on"') + '>' + t[0].split('（')[0] + (k === 'will' ? '（will）' : k === 'going' ? '（be going to）' : '') + '</button>').join('');
$('subj').innerHTML = Object.keys(SB).map((k, i) => '<button data-k="' + k + '"' + (i ? '' : ' class="on"') + '>' + k + '</button>').join('');
$('verb').innerHTML = Object.entries(V).map(([k, w], i) => '<button data-k="' + k + '"' + (i ? '' : ' class="on"') + '>' + ICON[k] + ' ' + w[0] + ' ' + w[4] + '</button>').join('');
let tense = 'pres', subj = 'I', verb = 'play', x0 = -11, x1 = 11, cx = 0, sent = '';
v.onFrame(t => { const act = tense === 'prog' || tense === 'pprog' || tense === 'perf' || tense === 'pres'; man.position.set(cx, 0.12 + (act ? Math.abs(Math.sin(t * 6)) * 0.3 : 0), 0); man.rotation.y = act ? Math.sin(t * 3) * 0.4 : 0;
  const ic = icons[verb]; Object.values(icons).forEach(s => s.visible = s === ic); ic.position.set(cx + 0.75, 1.3 + Math.sin(t * 6 + 1) * 0.25, 0.3);
  reps.forEach((m, i) => { m.visible = tense === 'pres'; m.scale.setScalar(1 + Math.max(0, Math.sin(t * 4 - i * 0.7)) * 0.35); });
  span.visible = tense !== 'pres' && x1 - x0 > 0.05; span.scale.x = Math.max(0.01, x1 - x0); span.position.x = (x0 + x1) / 2; });
function speak() { if (!('speechSynthesis' in window)) return; try { speechSynthesis.cancel(); const u = new SpeechSynthesisUtterance(sent); u.lang = 'en-US'; u.rate = 0.85; speechSynthesis.speak(u); } catch (e) {} }
function show(anim) {
  const t = T[tense], s = SB[subj], w = V[verb], [en, ja, q, neg] = t[5](s, w); sent = en;
  const f = [x0, x1, cx], to = [t[1], t[2], tense === 'pres' ? 0 : tense === 'perf' ? 0 : (t[1] + t[2]) / 2];
  A.stop(); if (anim) A.run(1.1, k => { x0 = lerp(f[0], to[0], k); x1 = lerp(f[1], to[1], k); cx = lerp(f[2], to[2], k); }, { e: ease.io, done: () => burst(v, [to[2], 2.2, 0], { n: 26, speed: 3 }) }); else [x0, x1, cx] = to;
  $('big').textContent = en; $('sub').textContent = ja;
  $('sF').textContent = t[4]; $('sQ').textContent = q; $('sN').textContent = neg;
  $('resNote').innerHTML = '<strong>' + t[0] + '：' + t[4] + '</strong>（' + t[3] + 'で学ぶことが多い形）<br>'
    + { pres: '黄色の丸が、過去から未来まで、時間の道の上にくり返しならんでいます。現在形は、「今この時」だけでなく、ふだんくり返していること（習慣）を表します。', prog: '人が「今」の赤い柱の所で、動いている最中です。現在進行形は、今まさにしている動作を表します。', past: '人が「昨日」の所にいます。過去形は、過去にしたこと（もう終わったこと）を表します。', pprog: '「昨日の7時」という過去のある時点で、動作をしている最中だったことを表します。', will: '人が「明日」の所にいます。will は、これから先のこと（未来）や、その場で決めたことを表します。', going: '人が「明日」の所にいます。be going to は、前から決めていた予定を言うときによく使います。', perf: '黄色の帯が、過去から「今」までつながっています。現在完了形（継続）は、過去に始まったことが今も続いていることを表します。' }[tense]
    + '<br>・疑問文：' + q + '<br>・否定文：' + neg + '<br><span style="font-size:12.5px">※ 学ぶ学年は、教科書によってちがいます。主語を He にすると、動詞の形（plays、is、has、does など）が変わります。</span>';
  window.SHARE = en + '（' + ja + '）\n英語の時制を、時間の道の上で動かして確かめる👇';
}
[['tense', k => tense = k], ['subj', k => subj = k], ['verb', k => verb = k]].forEach(([id, set]) => $(id).addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; set(b.dataset.k); $(id).querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); show(id === 'tense'); if ($('snd').checked) speak(); }));
$('say').addEventListener('click', speak);
$('tourBtn').addEventListener('click', () => { A.stop(); const ks = Object.keys(T); ks.forEach((k, i) => setTimeout(() => { tense = k; $('tense').querySelectorAll('button').forEach(x => x.classList.toggle('on', x.dataset.k === k)); show(true); if ($('snd').checked) speak(); }, i * 3200)); });
show(false);
