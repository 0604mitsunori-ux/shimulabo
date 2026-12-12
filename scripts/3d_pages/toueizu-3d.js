import { THREE, createView } from '../../assets/three/sim3d.js';
const $ = id => document.getElementById(id);
const PI = Math.PI, N = 3, MAXH = 4;
const v = createView($('view'), {
  views: { persp: { tgt: [0, 1.2, 0], dist: 13, th: 0.6, ph: 0.5 }, front: { tgt: [0, 1.5, 0], dist: 13, th: 0, ph: 0 }, top: { tgt: [0, 0, 0], dist: 13, th: 0, ph: 1.45 }, right: { tgt: [0, 1.5, 0], dist: 13, th: PI / 2, ph: 0 } },
  camRow: '#camRow', bg: 0xf3f1ea, minDist: 5, maxDist: 34,
});
const { scene } = v;
const ground = new THREE.Mesh(new THREE.PlaneGeometry(60, 60), new THREE.ShadowMaterial({ opacity: 0.14 })); ground.rotation.x = -PI / 2; ground.position.y = -0.01; ground.receiveShadow = true; scene.add(ground);
const grid = new THREE.GridHelper(3, 3, 0xb9b3a4, 0xb9b3a4); grid.position.y = 0.002; scene.add(grid);
v.label('正面', [0, 0, 2.6], { accent: true }); v.label('右', [2.6, 0, 0], { sub: true }); v.label('左', [-2.6, 0, 0], { sub: true });
const cg = new THREE.BoxGeometry(1, 1, 1), eg = new THREE.EdgesGeometry(cg);
const cmat = new THREE.MeshStandardMaterial({ color: 0xf2b880, roughness: 0.75 }), lmat = new THREE.LineBasicMaterial({ color: 0x4a4f55 });
let H = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];   // H[奥→手前][左→右]
const PRE = { stairs: ['かいだん', [[3, 3, 3], [2, 2, 2], [1, 1, 1]]], L: ['L字', [[3, 0, 0], [1, 0, 0], [1, 1, 1]]], tower: ['とう', [[1, 1, 1], [1, 4, 1], [1, 1, 1]]], trick: ['見えない積み木', [[2, 1, 3], [1, 0, 1], [3, 1, 2]]], one: ['1個', [[0, 0, 0], [0, 1, 0], [0, 0, 0]]] };
$('pres').innerHTML = Object.entries(PRE).map(([k, p]) => '<button data-p="' + k + '">' + p[0] + '</button>').join('') + '<button data-p="rand">おまかせ</button>';
let grp = null;
function build() {
  if (grp) scene.remove(grp); grp = new THREE.Group(); scene.add(grp); grp.visible = !$('hide').checked;
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) for (let h = 0; h < H[r][c]; h++) {
    const m = new THREE.Mesh(cg, cmat); m.position.set(c - 1, h + 0.5, r - 1); m.castShadow = m.receiveShadow = true; grp.add(m);
    const e = new THREE.LineSegments(eg, lmat); e.position.copy(m.position); grp.add(e);
  }
}
function pad() {
  $('pad').innerHTML = H.map((row, r) => row.map((h, c) => '<button data-r="' + r + '" data-c="' + c + '" class="' + (h ? 'on' : '') + '">' + h + '</button>').join('')).join('');
}
function drawView(id, cols, rows, cell) {   // cell(i,j) = ぬるかどうか（i 横・j 下から）
  const cv = $(id), g = cv.getContext('2d'), W = cv.width, Hh = cv.height, s = Math.min((W - 16) / cols, (Hh - 16) / rows), ox = (W - s * cols) / 2, oy = (Hh + s * rows) / 2;
  g.clearRect(0, 0, W, Hh); g.fillStyle = '#fff'; g.fillRect(0, 0, W, Hh);
  for (let i = 0; i < cols; i++) for (let j = 0; j < rows; j++) { const on = cell(i, j); g.fillStyle = on ? '#f2b880' : '#fafaf7'; g.strokeStyle = on ? '#4a4f55' : '#dedbd2'; g.lineWidth = on ? 2 : 1; g.fillRect(ox + i * s, oy - (j + 1) * s, s, s); g.strokeRect(ox + i * s, oy - (j + 1) * s, s, s); }
}
function update() {
  build(); pad();
  const colMax = c => Math.max(H[0][c], H[1][c], H[2][c]), rowMax = r => Math.max(...H[r]);
  drawView('cvF', N, MAXH, (i, j) => colMax(i) > j);                       // 正面図（立面図）
  drawView('cvT', N, N, (i, j) => H[N - 1 - j][i] > 0);                     // 平面図（上が奥）
  drawView('cvR', N, MAXH, (i, j) => rowMax(N - 1 - i) > j);                // 右側面図（左が手前）
  let n = 0, surf = 0, maxN = 0;
  for (let r = 0; r < N; r++) for (let c = 0; c < N; c++) { const h = H[r][c]; n += h; if (h) surf += 2;
    for (const [dr, dc] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const o = (H[r + dr] || [])[c + dc] || 0; surf += Math.max(0, h - o); }
    if (h) { maxN += Math.min(colMax(c), rowMax(r)); } }
  $('big').textContent = n; $('sub').textContent = n ? '1辺1cmの立方体を ' + n + ' 個つんだ立体（真上から見ると ' + H.flat().filter(Boolean).length + ' マス）' : '下のマスをおして、積み木をつんでください';
  $('sV').textContent = n + ' cm³'; $('sS').textContent = surf + ' cm²（底もふくむ）'; $('sM').textContent = n ? maxN + ' 個' : '—';
  $('resNote').innerHTML = n ? '<strong>正面・真上・右の3つの図で、立体の形を表す。</strong><br>数学では正面から見た図を「立面図」、真上から見た図を「平面図」といい、合わせて投影図といいます。技術の製図では、正面図・平面図・右側面図の3つでかく方法を「第三角法」といいます。<br>' + (maxN > n ? 'かげになる所に、あと<b>' + (maxN - n) + '個</b>まで積み木を足しても、3つの図は変わりません（最大' + maxN + '個）。3つの図だけでは、立体が1つに決まらないことがあります。' : 'これ以上積み木を足すと、3つの図のどれかが変わります。') : '';
  window.SHARE = '積み木' + n + '個の立体を、正面・真上・横から見た図にしてみた🧱\n投影図から立体を想像する練習に👇';
}
$('pad').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const r = +b.dataset.r, c = +b.dataset.c; H[r][c] = (H[r][c] + 1) % (MAXH + 1); update(); });
$('pres').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; const k = b.dataset.p;
  H = k === 'rand' ? [0, 1, 2].map(() => [0, 1, 2].map(() => Math.random() < 0.25 ? 0 : 1 + Math.floor(Math.random() * 3))) : PRE[k][1].map(r => r.slice()); update(); });
$('hide').addEventListener('change', () => { grp.visible = !$('hide').checked; });
$('clr').onclick = () => { H = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]; update(); };
H = PRE.stairs[1].map(r => r.slice()); update();
