// 髪の毛を2Dで描く道具。この作品の決まり＝髪1本が、お客さん1人。
// 見出しの毛束（色見本）・人数の毛束・くらべる毛束・弟子の木・小さな印（はさみ、くし、椅子）
const rng = s => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const hex = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), mix = (a, b, k) => a.map((x, i) => x + (b[i] - x) * k), css = (c, a = 1) => `rgba(${c.map(Math.round).join(',')},${a})`;
/* 見出しの7色と、人ごとの色（あなた＝プラム。ほかの人は、髪の色見本から） */
export const TAB = { now: '#3b2a2a', promo: '#b4552d', staff: '#a5596a', shop: '#6f7370', ude: '#b99467', town: '#7c7a4d', money: '#5b2a55' };
export const MEC = '#6d2f63', HC = ['#b4552d', '#4a3230', '#a5596a', '#8d8f8b', '#c09a68', '#7c7a4d', '#8a4a3a', '#5d6470', '#c98a7a'];
export const hueOf = s => s.me ? MEC : HC[[...String(s.id)].reduce((a, c) => (a * 31 + c.charCodeAt(0)) >>> 0, 7) % HC.length];

/* 毛束を1つ描く。n本の線を、うしろ（暗い）から手前（明るい）へ重ね、つやの帯を2本入れる */
export function tress(x, X, Y, w, h, n, col, o = {}) {
  const r = rng(o.seed || 7), c = hex(col), dk = mix(c, [18, 12, 18], .62), hi = mix(c, [255, 240, 226], o.gloss ?? .58), curl = o.curl ?? .1, g1 = o.g1 ?? .24, G = [];
  for (let k = 0; k < 6; k++) { const b = mix(dk, c, .25 + k * .17), t = mix(b, hi, .25 + k * .13), g = x.createLinearGradient(0, Y, 0, Y + h); g.addColorStop(0, css(mix(b, [12, 8, 12], .45))); g.addColorStop(.1, css(b)); g.addColorStop(g1 - .07, css(b)); g.addColorStop(g1, css(t)); g.addColorStop(g1 + .09, css(b)); g.addColorStop(.6, css(mix(b, c, .3))); g.addColorStop(.68, css(mix(b, hi, .12 + k * .08))); g.addColorStop(.78, css(b)); g.addColorStop(1, css(mix(b, hi, .16))); G.push(g); }
  x.save(); x.lineCap = 'round'; const top = o.top ?? .62, lw = o.lw ?? (n > 160 ? .75 : n > 70 ? .95 : n > 24 ? 1.25 : 1.6);
  for (let i = 0; i < n; i++) {
    const z = i / Math.max(1, n - 1), u = (r() + r() + r()) / 1.5 - 1, e = 1 - Math.abs(u), x0 = X + u * w * .5 * top, sp = u * w * .5 + (r() - .5) * w * .1, sw = Math.sin(r() * 6.3) * w * .05 + (o.sway || 0) * w * .25, L = h * (.8 + .2 * Math.min(1, e * 1.5 + r() * .35)), k = Math.max(0, Math.min(5, Math.floor(z * 3.2 + e * 2.2 + r() * 1.2)));
    x.strokeStyle = G[k]; x.globalAlpha = o.a ?? .96; x.lineWidth = lw * (.75 + r() * .5); x.beginPath(); x.moveTo(x0, Y); x.bezierCurveTo(x0 + sp * .16, Y + L * .3, X + sp + curl * w * Math.sin(u * 3 + 1), Y + L * .56, X + sp * (1 - (o.tip ?? .42)) + sw + curl * w * .5, Y + L); x.stroke();
  }
  x.restore();
}
/* 根もとをとめる金具 */
export function band(x, X, Y, w, h, c1 = '#8d959b', c2 = '#f6fafb') { const g = x.createLinearGradient(X - w / 2, 0, X + w / 2, 0); g.addColorStop(0, c1); g.addColorStop(.28, c2); g.addColorStop(.46, '#cdd5da'); g.addColorStop(.72, '#7d868d'); g.addColorStop(1, '#b9c1c7'); x.fillStyle = g; x.beginPath(); x.roundRect(X - w / 2, Y, w, h, Math.min(3, h / 2)); x.fill(); x.fillStyle = 'rgba(33,26,36,.28)'; x.fillRect(X - w / 2 + 1, Y + h - 1, w - 2, 1); }
const cv = (w, h) => { const d = Math.min(3, Math.max(2, window.devicePixelRatio || 1)), c = document.createElement('canvas'); c.width = w * d; c.height = h * d; const x = c.getContext('2d'); x.scale(d, d); return [c, x]; };
/* 見出しの札にする毛束（はじめに1回だけ描いて、絵として使う） */
export function swatches() { const o = {}; let i = 0; for (const k in TAB) { const [c, x] = cv(52, 74); tress(x, 26, 6, 38, 66, 300, TAB[k], { seed: 11 + i * 7, curl: .1 - .035 * (i % 3), tip: .5, gloss: .66, top: .74 }); band(x, 26, 1, 31, 8); o[k] = c.toDataURL(); i++; } return o; }

/* data-tr="本数|色|種|まがり|前の本数" と書いた canvas を、全部描く（人数が変わったら、なめらかに） */
let anim = 0;
export function paint(root = document, still) {
  const L = [...root.querySelectorAll('canvas[data-tr]')]; if (!L.length) return; cancelAnimationFrame(anim); const t0 = performance.now(), calm = still || matchMedia('(prefers-reduced-motion:reduce)').matches;
  const one = (c, k) => { const w = c.clientWidth, h = c.clientHeight; if (!w || !h) return; const [n, col, seed, curl, from] = c.dataset.tr.split('|'), d = Math.min(2.5, window.devicePixelRatio || 1), x = c.getContext('2d'); if (c.width !== Math.round(w * d)) { c.width = Math.round(w * d); c.height = Math.round(h * d); } x.setTransform(d, 0, 0, d, 0, 0); x.clearRect(0, 0, w, h);
    const N = Math.max(0, Math.round((from === '' || from == null ? 0 : +from) + (n - (from === '' || from == null ? 0 : +from)) * k)), W = c.dataset.lie ? 0 : Math.min(w - 6, 7 + (w - 13) * Math.sqrt(Math.min(1, N / (+c.dataset.max || 220))));
    if (c.dataset.lie) { x.translate(0, h); x.rotate(-Math.PI / 2); tress(x, h / 2, 5, h * .82, Math.max(12, (w - 8) * c.dataset.lie * k), Math.round(+n), col, { seed: +seed, curl: +curl || .06, tip: .3, top: .8, g1: .3 }); band(x, h / 2, 0, h * .72, 7); return; }
    if (N) tress(x, w / 2, 8, W, h - 12, N, col, { seed: +seed || 5, curl: +curl || .1, sway: Math.sin(k * 9) * (1 - k) * .5 }); band(x, w / 2, 2, Math.max(9, W * .7), 9, '#8a6a2f', '#f0d9a6'); };
  if (calm) return L.forEach(c => one(c, 1)); const f = t => { const k = Math.min(1, (t - t0) / 620), e = 1 - (1 - k) ** 3; for (const c of L) if (c.isConnected) one(c, e); if (k < 1) anim = requestAnimationFrame(f); }; one(L[0], .01); anim = requestAnimationFrame(f); setTimeout(() => { for (const c of L) if (c.isConnected) one(c, 1); }, 760);
}
export const tr = (n, col, o = {}) => `<canvas class="tr ${o.c || ''}" data-tr="${Math.round(n)}|${col}|${o.seed || 5}|${o.curl ?? .1}|${o.from != null ? Math.round(o.from) : ''}"${o.max ? ` data-max="${o.max}"` : ''}${o.lie ? ` data-lie="${o.lie}"` : ''} aria-hidden="true"></canvas>`;

/* ── 小さな印 ── */
const sv = (vb, p, c = '') => `<svg viewBox="${vb}" class="${c}" aria-hidden="true">${p}</svg>`;
export const SCI = c => sv('0 0 40 40', '<g fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"><circle cx="10.5" cy="30" r="5.4"/><circle cx="29.5" cy="30" r="5.4"/><path d="M13.6 25.4 28 5M26.4 25.4 12 5"/></g><circle cx="20" cy="16.4" r="1.7" fill="currentColor"/>', c);
export const CHAIR = c => sv('0 0 40 40', '<path fill="currentColor" d="M11 5h12a3 3 0 0 1 3 3v13H9V8a3 3 0 0 1 2-3zM7 22h22a3 3 0 0 1 0 6H8a3 3 0 0 1-1-6zM16 28h5v6h6v2.6H10V34h6zM29 15h4v8h-4z"/>', c);
export const BOWL = c => sv('0 0 40 40', '<path fill="currentColor" d="M5 18h26a12 12 0 0 1-9 11v5h-7v-5A12 12 0 0 1 5 18zM30 6a6 6 0 0 1 6 6v5h-3v-5a3 3 0 0 0-6 0v2h-3v-2a6 6 0 0 1 6-6z"/>', c);

/* ── 弟子の木：前の店 → あなた → あなたの店から出た人。枝は、髪の毛 ── */
export function tree(S, o) {
  const L = S.deshi || [], n = L.length, K = o.sp ? 3 : 4, W = o.sp || n < 3 ? 380 : 520, rows = Math.ceil(n / K), top = 92, H = 194 + rows * 138, my = H - 96, r = rng(S.seed % 9973 + 3); let g = '', t = '';
  const wisp = (x0, y0, x1, y1, col, k, a = 1) => { let s = ''; const b = hex(col); for (let i = 0; i < k; i++) { const u = (r() - .5) * 2, q = mix(b, i % 3 ? [255, 236, 214] : [20, 12, 20], i % 3 ? r() * .4 : .3); s += `<path d="M${(x0 + u * 5).toFixed(1)} ${y0}C${(x0 + u * 9).toFixed(1)} ${(y0 - (y0 - y1) * .5).toFixed(1)} ${(x1 - u * 13).toFixed(1)} ${(y1 + (y0 - y1) * .52).toFixed(1)} ${(x1 + u * 3.4).toFixed(1)} ${y1}" stroke="${css(q, a)}" stroke-width="${(.7 + r() * .7).toFixed(2)}" fill="none"/>`; } return s; };
  L.forEach((d, i) => { const row = Math.floor(i / K), inRow = Math.min(K, n - row * K), j = i - row * K, x = W / 2 + (j - (inRow - 1) / 2) * 124 + (row % 2 && K > 3 ? 10 : 0), y = top + (rows - 1 - row) * 138, on = d.st === 'open', c = on ? HC[i % HC.length] : '#8b8488'; g += wisp(W / 2 + (j - (inRow - 1) / 2) * 7, my - 24, x, y + 22, c, on ? 22 : 9, on ? .95 : .45);
    t += `<g transform="translate(${x} ${y})"${on ? '' : ' opacity=".62"'}><circle r="33" fill="#f8f4f1" stroke="${on ? '#c39a55' : '#9b9498'}" stroke-width="2.4"/><clipPath id="dt${i}"><circle r="31"/></clipPath><image href="img/${o.face(d)}.webp" x="-31" y="-31" width="62" height="62" clip-path="url(#dt${i})"${on ? '' : ' style="filter:grayscale(1)"'}/><text y="-43" class="a">${o.esc(d.name.split(' ')[0])}さん</text><text y="50" class="b">${o.esc([...d.shop].slice(0, 9).join('') + ([...d.shop].length > 9 ? '…' : ''))}</text><text y="64" class="c">${on ? `お客さん ${Math.round(d.fans)}人` : `${o.ym(Math.max(1, (d.cl ?? S.m) - d.m))}で閉店`}</text></g>`; });
  g = wisp(W / 2, H - 20, W / 2, my + 20, '#4a3230', 26) + g;
  return `<svg class="tree" style="max-width:${Math.round(W * 1.08)}px" viewBox="0 0 ${W} ${H}" role="img" aria-label="あなたの店から出た人 ${n}人">${g}<g transform="translate(${W / 2} ${my})"><circle r="39" fill="#f0b48a" stroke="#c39a55" stroke-width="3"/><clipPath id="dtm"><circle r="37"/></clipPath><image href="img/${o.me}.webp" x="-37" y="-37" width="74" height="74" clip-path="url(#dtm)"/><text x="52" y="-4" class="m" text-anchor="start">${o.esc(o.nm)}</text><text x="52" y="14" class="c" text-anchor="start">あなた</text></g><text x="${W / 2 + 16}" y="${H - 6}" class="c" text-anchor="start">前の店のオーナー</text>${t}</svg>`;
}
/* 横に寝かせた、長い毛束の絵（月のしめの帯や、棒グラフの地に使う） */
const STR = new Map();
export function strip(col, w = 620, h = 26) { const k = col + w + h; if (STR.has(k)) return STR.get(k); const [c, x] = cv(w, h), r = rng(17), b = hex(col), dk = mix(b, [18, 12, 18], .6), hi = mix(b, [255, 240, 226], .55); x.fillStyle = css(dk); x.fillRect(0, 0, w, h);
  for (let i = 0; i < h * 9; i++) { const z = i / (h * 9), y = h * (.02 + .96 * r()), e = 1 - Math.abs(y / h - .5) * 2, a = mix(dk, mix(b, hi, r() * .55 * e), .3 + .7 * Math.min(1, z + e * .5)); x.strokeStyle = css(a, .9); x.lineWidth = .5 + r() * .9; x.beginPath(); x.moveTo(-6, y); const d = (r() - .5) * h * .34; x.bezierCurveTo(w * .28, y + d, w * .62, y - d, w + 6, y + (r() - .5) * h * .2); x.stroke(); }
  for (let i = 0; i < 5; i++) { const X = w * (.1 + .2 * i + .06 * r()), g = x.createLinearGradient(X - 26, 0, X + 26, 0); g.addColorStop(0, css(hi, 0)); g.addColorStop(.5, css(hi, .34)); g.addColorStop(1, css(hi, 0)); x.fillStyle = g; x.fillRect(X - 26, 0, 52, h); }
  const u = c.toDataURL(); STR.set(k, u); return u; }
