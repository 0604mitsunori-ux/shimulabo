import { THREE, createView, mat } from '../../assets/three/sim3d.js';
import { animator, ease, burst, sprite, tone } from '../../assets/three/anim3d.js';
const $ = id => document.getElementById(id), PI = Math.PI;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 0.6, 0.4], dist: 20, th: 0, ph: 0.75 }, top: { tgt: [0, 0, 0.4], dist: 20, th: 0, ph: 1.45 }, player: { tgt: [0, 0.8, -0.5], dist: 15, th: 0, ph: 0.4 } },
  camRow: '#camRow', bg: 0xeef1f3, minDist: 6, maxDist: 50,
});
const { scene } = v, A = animator(v);
const floor = new THREE.Mesh(new THREE.PlaneGeometry(60, 40), mat(0xdfe6d8)); floor.rotation.x = -PI / 2; floor.position.y = -0.02; floor.receiveShadow = true; scene.add(floor);
const body = new THREE.Mesh(new THREE.BoxGeometry(17.2, 0.6, 5.2), mat(0x22262b)); body.position.set(0, 0.3, -0.3); body.castShadow = true; scene.add(body);
// 2オクターブ＋1（C4〜C6）。半音の番号 s：0 = C4
const LET = ['C', 'D', 'E', 'F', 'G', 'A', 'B'], JA = { C: 'ド', D: 'レ', E: 'ミ', F: 'ファ', G: 'ソ', A: 'ラ', B: 'シ' }, NIHON = { C: 'ハ', D: 'ニ', E: 'ホ', F: 'ヘ', G: 'ト', A: 'イ', B: 'ロ' }, NAT = [0, 2, 4, 5, 7, 9, 11];
const WK = 1.08, keys = []; let wi = 0;
for (let s = 0; s <= 24; s++) { const pc = s % 12, white = NAT.includes(pc);
  if (white) { const m = new THREE.Mesh(new THREE.BoxGeometry(WK - 0.06, 0.4, 4.2), new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.4 })); m.position.set((wi - 7) * WK, 0.8, 0); m.castShadow = true; scene.add(m); keys.push({ s, m, white, x: (wi - 7) * WK, press: 0, base: 0xffffff }); wi++; }
  else { const m = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.42, 2.6), new THREE.MeshStandardMaterial({ color: 0x22262b, roughness: 0.4 })); m.position.set((wi - 7) * WK - WK / 2, 1.12, -0.8); m.castShadow = true; scene.add(m); keys.push({ s, m, white, x: (wi - 7) * WK - WK / 2, press: 0, base: 0x22262b }); } }
keys.forEach(k => { k.y0 = k.m.position.y; k.tag = null; });
const freq = s => 261.6256 * 2 ** (s / 12);
const TYPE = { major: ['長音階', [2, 2, 1, 2, 2, 2, 1], '全・全・半・全・全・全・半', '長調', '明るい感じ'], minor: ['短音階（自然短音階）', [2, 1, 2, 2, 1, 2, 2], '全・半・全・全・半・全・全', '短調', '暗い・さびしい感じ'] };
const ROOT = [['C', 0], ['D', 2], ['E', 4], ['F', 5], ['G', 7], ['A', 9]];
$('root').innerHTML = ROOT.map((r, i) => '<button data-i="' + i + '"' + (i ? '' : ' class="on"') + '>' + JA[r[0]] + '（' + NIHON[r[0]] + '）</button>').join('');
$('type').innerHTML = '<button data-k="major" class="on">長音階（長調）</button><button data-k="minor">短音階（短調）</button>';
$('deg').innerHTML = ['Ⅰ', 'Ⅱ', 'Ⅲ', 'Ⅳ', 'Ⅴ', 'Ⅵ', 'Ⅶ'].map((d, i) => '<button data-i="' + i + '"' + (i ? '' : ' class="on"') + '>' + d + '</button>').join('');
let root = 0, type = 'major', deg = 0, scale = [], lit = new Set(), chord = [];
// 音名：音階の音は、ド・レ・ミ…の文字を1つずつ順に使ってつづる
function spell() { const r = ROOT[root], li = LET.indexOf(r[0]); let s = r[1]; scale = [];
  for (let i = 0; i <= 7; i++) { const L = LET[(li + i) % 7], nat = NAT[(li + i) % 7], acc = ((s % 12) - nat + 18) % 12 - 6; scale.push({ s, L, acc, name: JA[L] + (acc === 1 ? '♯' : acc === -1 ? '♭' : ''), nihon: (acc === 1 ? '嬰' : acc === -1 ? '変' : '') + NIHON[L] }); if (i < 7) s += TYPE[type][1][i]; } }
function tags() { keys.forEach(k => { if (k.tag) { scene.remove(k.tag); k.tag = null; } const n = scale.find(x => x.s === k.s); if (n) { const t = sprite(n.name, { size: 0.5, color: k.white ? '#22262b' : '#ffffff' }); t.position.set(k.x, k.white ? 1.06 : 1.4, k.white ? 1.5 : -0.1); scene.add(t); k.tag = t; } }); }
v.onFrame((t, dt) => { keys.forEach(k => { k.press = Math.max(0, k.press - dt * 2.2); const inS = scale.some(x => x.s === k.s), inC = chord.includes(k.s);
  k.m.position.y = k.y0 - Math.min(1, k.press * 2) * 0.16; k.m.material.color.setHex(k.press > 0.02 ? 0xf5c84c : inC ? 0xf0a23c : inS ? (k.white ? 0xcfe6f5 : 0x2c6b86) : k.base); if (k.tag) k.tag.position.y = (k.white ? 1.06 : 1.4) - Math.min(1, k.press * 2) * 0.16; }); });
function hit(s, dur = 0.7, when = 0) { const k = keys.find(x => x.s === s); if (!k) return; if (when) A.wait(when, () => { k.press = 1; }); else k.press = 1; if ($('snd').checked) { tone(freq(s), dur, { type: 'triangle', vol: 0.16, when }); tone(freq(s) * 2, dur * 0.6, { type: 'sine', vol: 0.04, when }); } }
function triad() { const a = scale[deg], b = scale[(deg + 2) % 7], c = scale[(deg + 4) % 7]; const s1 = a.s, s2 = b.s + (deg + 2 >= 7 ? 12 : 0), s3 = c.s + (deg + 4 >= 7 ? 12 : 0); return { notes: [a, b, c], s: [s1, s2, s3], q: s2 - s1 === 4 && s3 - s2 === 3 ? '長三和音（明るい）' : s2 - s1 === 3 && s3 - s2 === 4 ? '短三和音（暗い）' : s2 - s1 === 3 && s3 - s2 === 3 ? '減三和音' : '増三和音' }; }
function info() {
  const T = TYPE[type], r = scale[0], tr = triad(), key = r.nihon + T[3]; chord = tr.s;
  $('big').textContent = key + '（' + r.name + 'から始まる' + T[0].split('（')[0] + '）'; $('sub').textContent = scale.map(x => x.name).join(' → ');
  $('sK').textContent = T[2]; $('sC').textContent = ['Ⅰ', 'Ⅱ', 'Ⅲ', 'Ⅳ', 'Ⅴ', 'Ⅵ', 'Ⅶ'][deg] + '：' + tr.notes.map(x => x.name).join('・') + '（' + tr.q + '）';
  const sharps = scale.slice(0, 7).filter(x => x.acc === 1).length, flats = scale.slice(0, 7).filter(x => x.acc === -1).length; $('sN').textContent = sharps ? '♯ ' + sharps + ' つ' : flats ? '♭ ' + flats + ' つ' : 'なし（白いけんばんだけ）';
  $('resNote').innerHTML = '<strong>' + T[0] + 'は、音と音のへだたりが「' + T[2] + '」の順にならんだ音階です（' + T[4] + '）。</strong><br>'
    + 'となり合うけんばん（黒いけんばんもふくむ）どうしのへだたりが<b>半音</b>、半音2つ分が<b>全音</b>です。どの音から始めても、この順にならべれば、同じ感じの音階になります。そのために、黒いけんばん（♯・♭）が必要になります。<br>'
    + key + 'の音階：' + scale.map(x => x.name).join('・') + '（' + (sharps ? '♯が ' + sharps + ' つ' : flats ? '♭が ' + flats + ' つ' : '♯も♭もなし') + '）<br>'
    + '<b>和音</b>は、高さのちがう音を同時に鳴らしたものです。音階の音を1つおきに3つ重ねると、三和音ができます。いまの和音は ' + tr.notes.map(x => x.name).join('・') + ' の<b>' + tr.q + '</b>です。'
    + (type === 'major' ? '長調では、Ⅰ・Ⅳ・Ⅴ の和音が、曲の中心になる主な和音（主要三和音）です。' : '') + '<br><span style="font-size:12.5px">※ 音は、けんばんの位置から計算した高さ（ラ＝440Hz、平均律）の、かんたんな電子音です。短音階は、自然短音階をあつかっています。日本の音名は「ハ・ニ・ホ・ヘ・ト・イ・ロ」です。</span>';
  window.SHARE = key + 'の音階は ' + scale.slice(0, 7).map(x => x.name).join('・') + '🎹\nけんばんを光らせて、音階と和音のしくみを確かめる👇';
}
function refresh() { spell(); tags(); info(); }
function playScale() { A.stop(); scale.forEach((x, i) => hit(x.s, 0.5, i * 0.42)); A.wait(scale.length * 0.42 + 0.2, () => playChord(true)); }
function playChord(fx) { const tr = triad(); tr.s.forEach(s => hit(s, 1.6)); if (fx) burst(v, [keys.find(k => k.s === tr.s[1]).x, 2.2, 0], { n: 30, speed: 3 }); }
function cadence() { A.stop(); const seq = type === 'major' ? [0, 3, 4, 0] : [0, 3, 4, 0]; seq.forEach((d, i) => A.wait(i * 1.1, () => { deg = d; $('deg').querySelectorAll('button').forEach(x => x.classList.toggle('on', +x.dataset.i === d)); info(); playChord(i === 3); })); }
$('root').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; root = +b.dataset.i; $('root').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); refresh(); playScale(); });
$('type').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; type = b.dataset.k; $('type').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); refresh(); playScale(); });
$('deg').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; A.stop(); deg = +b.dataset.i; $('deg').querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); info(); playChord(true); });
$('scaleBtn').addEventListener('click', playScale); $('chordBtn').addEventListener('click', () => { A.stop(); playChord(true); }); $('cadBtn').addEventListener('click', cadence);
// けんばんをおして音を出す
const ray = new THREE.Raycaster(), pt = new THREE.Vector2(); let down = null;
v.renderer.domElement.addEventListener('pointerdown', e => down = [e.clientX, e.clientY]);
v.renderer.domElement.addEventListener('pointerup', e => { if (!down || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 6) return; const r = v.renderer.domElement.getBoundingClientRect(); pt.set((e.clientX - r.left) / r.width * 2 - 1, -(e.clientY - r.top) / r.height * 2 + 1); ray.setFromCamera(pt, v.camera); const h = ray.intersectObjects(keys.map(k => k.m))[0]; if (h) hit(keys.find(k => k.m === h.object).s); });
refresh(); scale.forEach((x, i) => A.wait(0.5 + i * 0.16, () => { keys.find(k => k.s === x.s).press = 1; }));
