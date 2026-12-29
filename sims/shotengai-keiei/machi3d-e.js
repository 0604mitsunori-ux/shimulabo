// まちの3D：字と絵。看板の絵（建物にはる 1024×1024）と、札の絵（画面の上に出す 1024×1024）
import { THREE } from './hito3d-geo.js';
import { AT } from './machi3d-kit.js';
import { CO } from './machi3d-riv.js';
const FN = '"BIZ UDPGothic","Yu Gothic","Hiragino Sans","Noto Sans JP",sans-serif', { min, max, PI } = Math, css = c => '#' + c.toString(16).padStart(6, '0');
const cv = n => { const c = document.createElement('canvas'); c.width = c.height = n; return [c, c.getContext('2d')]; }, tx = (c, pm) => { const t = new THREE.CanvasTexture(c); t.flipY = false; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = 4; t.colorSpace = THREE.NoColorSpace; if (pm) t.premultiplyAlpha = true; return t; };
const rr = (g, x, y, w, h, r) => { g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r); g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath(); };
const fit = (g, s, w, px, wt = 800) => { let k = px; for (; k > 10; k -= 2) { g.font = `${wt} ${k}px ${FN}`; if (g.measureText(s).width <= w) break; } return k; };
// しるし（円の中の白い絵）。中心 x,y・半径 r
export function mark(g, k, x, y, r) {
  g.save(); g.translate(x, y); g.scale(r / 22, r / 22); g.fillStyle = css(CO[k] ?? CO.road); g.beginPath(); g.arc(0, 0, 22, 0, 7); g.fill(); g.fillStyle = g.strokeStyle = '#fff'; g.lineWidth = 3; g.lineJoin = g.lineCap = 'round';
  if (k === 'mall') { rr(g, -10, -5, 20, 17, 3); g.fill(); g.beginPath(); g.arc(0, -5, 6, PI, 0); g.stroke(); } else if (k === 'sup') { g.beginPath(); g.moveTo(-12, -3); g.lineTo(12, -3); g.lineTo(8, 11); g.lineTo(-8, 11); g.closePath(); g.fill(); g.beginPath(); g.arc(0, -3, 8, PI, 0); g.stroke(); } else if (k === 'drug') { g.rotate(-.7); rr(g, -13, -6, 26, 12, 6); g.fill(); g.fillStyle = css(CO.drug); g.fillRect(-1, -4, 2, 8); g.fillRect(1, -3.4, 9, 6.8); } else if (k === 'conbi') { g.beginPath(); g.moveTo(0, -13); g.quadraticCurveTo(3, -13, 5, -9); g.lineTo(13, 6); g.quadraticCurveTo(15, 11, 9, 11); g.lineTo(-9, 11); g.quadraticCurveTo(-15, 11, -13, 6); g.lineTo(-5, -9); g.quadraticCurveTo(-3, -13, 0, -13); g.fill(); g.fillStyle = '#1f2328'; g.fillRect(-5, 3, 10, 8); }
  else if (k === 'road') { rr(g, -13, -1, 26, 9, 3); g.fill(); g.beginPath(); g.moveTo(-8, -1); g.lineTo(-4, -8); g.lineTo(5, -8); g.lineTo(9, -1); g.fill(); g.beginPath(); g.arc(-7, 9, 3.4, 0, 7); g.arc(7, 9, 3.4, 0, 7); g.fill(); } else if (k === 'net') { rr(g, -11, -9, 22, 19, 2); g.fill(); g.fillStyle = css(CO.net); g.fillRect(-2.5, -9, 5, 8); g.fillRect(-11, -1, 22, 1.8); } else { g.fillStyle = k === 'tori' ? '#1f2328' : '#fff'; g.strokeStyle = g.fillStyle; g.lineWidth = 3.4; g.beginPath(); g.arc(0, 1, 10, PI, 0); g.stroke(); g.fillRect(-11.6, 1, 3.4, 10); g.fillRect(8.2, 1, 3.4, 10); g.beginPath(); g.arc(0, 4, 2.2, 0, 7); g.arc(-4, 9, 2, 0, 7); g.arc(4, 9, 2, 0, 7); g.fill(); } g.restore();
}
// 建物の看板
export class Sign {
  constructor() { const [c, g] = cv(1024); this.c = c; this.g = g; this.key = ''; g.fillStyle = '#ffffff'; g.fillRect(0, 0, 1024, 1024); this.base(); this.tex = tx(c); }
  box(r, bg, s, fg, o = {}) { const g = this.g, [x, y, w, h] = r; g.save(); g.beginPath(); g.rect(x - 2, y - 2, w + 4, h + 4); g.clip(); g.fillStyle = bg; g.fillRect(x - 2, y - 2, w + 4, h + 4); if (o.bar) { g.fillStyle = o.bar; g.fillRect(x - 2, y + h - 8, w + 4, 10); } g.fillStyle = fg; g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, s, w - (o.m ?? 24), h * (o.k || .74), 900); g.fillText(s, x + w / 2, y + h * .53); g.restore(); }
  base() {
    const g = this.g; this.box(AT.byoin, '#f7faf8', '病院', '#2f8f7c'); this.box(AT.yaku, '#5b4a3a', '役所', '#fff4dc'); this.box(AT.eki, '#2f7fa8', '駅', '#ffffff'); this.box(AT.haiso, '#7d6bb0', '配送センター', '#ffffff'); this.box(AT.jinja, '#b8402c', '神社', '#fff');
    { const [x, y, w, h] = AT.yu; g.fillStyle = '#d8cdb9'; g.fillRect(x, y, w, h); g.fillStyle = '#b8402c'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 78px ${FN}`; g.fillText('ゆ', x + w / 2, y + h / 2 + 4); }
    { const [x, y, w] = AT.tokei, c = x + w / 2, d = y + w / 2; g.fillStyle = '#39443f'; g.fillRect(x, y, w, w); g.fillStyle = '#f8f3e4'; g.beginPath(); g.arc(c, d, 43, 0, 7); g.fill(); g.strokeStyle = '#1f2328'; g.lineWidth = 4; for (let i = 0; i < 12; i++) { const a = i / 12 * 2 * PI; g.beginPath(); g.moveTo(c + Math.sin(a) * 36, d - Math.cos(a) * 36); g.lineTo(c + Math.sin(a) * 41, d - Math.cos(a) * 41); g.stroke(); } g.lineWidth = 6; g.lineCap = 'round'; for (const [a, l] of [[10.12 / 12 * 2 * PI, 20], [8 / 60 * 2 * PI, 31]]) { g.beginPath(); g.moveTo(c, d); g.lineTo(c + Math.sin(a) * l, d - Math.cos(a) * l); g.stroke(); } }
    { const [x, y, w] = AT.hako; g.fillStyle = '#7d6bb0'; g.fillRect(x, y, w, w); mark(g, 'net', x + w / 2, y + w / 2, 46); }
  }
  // 名前が変わった時だけ描く。kinds・names は 12 まで
  text({ name, rv, plate }) {
    const k = JSON.stringify([name, rv.map(r => [r.name, r.kind, r.st === 'gone']), plate]); if (k === this.key) return false; this.key = k; const g = this.g;
    for (let i = 0; i < 12; i++) { const r = rv[i], a = AT.riv(i); if (r) this.box(a, r.st === 'gone' ? '#8b8a86' : css(CO[r.kind] ?? CO.road), r.name, r.st === 'gone' ? '#b9b6ae' : r.kind === 'tonari' ? '#3a2410' : '#ffffff', { m: 40 }); else { g.fillStyle = '#999'; g.fillRect(...a); } }
    const cs = [...name]; for (let i = 0; i < 12; i++) { const [x, y, w, h] = AT.moji(i); g.fillStyle = '#f7efdc'; g.fillRect(x - 4, y - 4, w + 8, h + 8); if (!cs[i]) continue; g.strokeStyle = '#e2b25a'; g.lineWidth = 4; g.strokeRect(x + 3, y + 3, w - 6, h - 6); g.fillStyle = '#d8432b'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.font = `900 62px ${FN}`; g.fillText(cs[i], x + w / 2, y + h / 2 + 3); }
    { const [x, y, w, h] = AT.plate; const G = g.createLinearGradient(0, y, 0, y + h); G.addColorStop(0, '#d9b45c'); G.addColorStop(.5, '#c39a42'); G.addColorStop(1, '#a97f30'); g.fillStyle = G; g.fillRect(x, y - 2, w, h + 4); g.textAlign = 'center'; g.textBaseline = 'middle'; fit(g, plate, w - 90, 56, 800); g.fillStyle = 'rgba(255,240,190,.55)'; g.fillText(plate, x + w / 2, y + h / 2 + 5); g.fillStyle = '#3a2810'; g.fillText(plate, x + w / 2, y + h / 2 + 2); }
    this.tex.needsUpdate = true; return true;
  }
}
// 画面に出す札。put(id, …) で絵を作り、場所（uv と、たてよこの比）を返す
export class Labels {
  constructor() { const [c, g] = cv(1024); this.c = c; this.g = g; this.tex = tx(c, 1); this.key = ''; this.at = {}; }
  // L=[{ id, kind, name, me, dim, sub（% や順位）, big }]
  draw(L) {
    const k = JSON.stringify(L); if (k === this.key) return false; this.key = k; const g = this.g; g.clearRect(0, 0, 1024, 1024); g.fillStyle = '#fbf6e8'; g.fillRect(1010, 1010, 14, 14); this.at = {}; let x = 4, y = 4; const H = 76, next = w => { if (x + w > 1020) { x = 4; y += H; } const a = [x, y]; x += w + 6; return a; }, put = (id, w, h, f) => { const [a, b] = next(w); f(a, b); this.at[id] = { uv: [a / 1024, b / 1024, (a + w) / 1024, (b + h) / 1024], w, h }; };
    for (const o of L) {
      g.font = `800 36px ${FN}`; const tw = Math.ceil(g.measureText(o.name).width), w = tw + 72 + (o.me ? 8 : 0), h = 66; put(o.id, w, h, (a, b) => { g.save(); g.shadowColor = 'rgba(20,14,30,.55)'; g.shadowBlur = 5; g.shadowOffsetY = 2; g.fillStyle = o.me ? '#d8432b' : o.dim ? '#8f8c88' : '#fbf6e8'; rr(g, a + 4, b + 5, w - 8, 52, 26); g.fill(); g.restore(); if (o.me) { g.strokeStyle = '#ffe2a0'; g.lineWidth = 3; rr(g, a + 7, b + 8, w - 14, 46, 23); g.stroke(); } mark(g, o.kind, a + 31, b + 31, o.me ? 19 : 22); g.fillStyle = o.me ? '#fff8e6' : o.dim ? '#e9e6e0' : '#1f2328'; g.textAlign = 'left'; g.textBaseline = 'middle'; g.font = `800 36px ${FN}`; g.fillText(o.name, a + 58, b + 33); });
      if (o.sub) { const m = /^(\d+)(.*)$/.exec(o.sub) || [0, o.sub, ''], f1 = `900 56px ${FN}`, f2 = `900 34px ${FN}`; g.font = f1; const w1 = g.measureText(m[1]).width; g.font = f2; const w2 = g.measureText(m[2]).width, W = Math.ceil(w1 + w2 + 26); put(o.id + '#', W, 70, (a, b) => { g.lineJoin = 'round'; g.textAlign = 'left'; g.textBaseline = 'alphabetic'; for (const [st, col, lw] of [[1, '#241a30', 13], [0, o.me ? '#ffd24a' : o.dim ? '#c9c4bc' : '#ffffff', 0]]) { g.strokeStyle = g.fillStyle = col; g.lineWidth = lw; g.font = f1; st ? g.strokeText(m[1], a + 12, b + 55) : g.fillText(m[1], a + 12, b + 55); g.font = f2; st ? g.strokeText(m[2], a + 14 + w1, b + 55) : g.fillText(m[2], a + 14 + w1, b + 55); } }); }
    } this.tex.needsUpdate = true; return true;
  }
}
