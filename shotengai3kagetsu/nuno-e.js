// 布にのせる絵：maku＝題の横断幕（生成りの布に、朱の字）／ito＝反物の糸（40軒×120か月）
const KT = '"Kaisei Tokumin","Zen Kaku Gothic New",serif';
export function maku(w, h, sp, d = Math.min(2, window.devicePixelRatio || 1) * (sp ? 1.3 : 1.25)) {
  const c = document.createElement('canvas'); c.width = Math.min(2048, Math.round(w * d)); const k = c.width / w; c.height = Math.round(h * k); const x = c.getContext('2d'); x.scale(k, k); x.fillStyle = '#f4e6c6'; x.fillRect(0, 0, w, h);
  const bar = h * (sp ? .055 : .07); x.fillStyle = '#c8341f'; x.fillRect(0, 0, w, bar); x.fillRect(0, h - bar, w, bar); x.fillRect(0, bar * 1.28, w, bar * .16); x.fillRect(0, h - bar * 1.44, w, bar * .16);
  x.textBaseline = 'alphabetic'; const f = s => `800 ${s}px ${KT}`, mid = w / 2;
  /* 字を1つずつ。3だけ大きく、墨で */
  const line = (t, s, y, cx = mid, gap = .02) => { let W = 0; const m = [...t].map(ch => { const z = ch === '3' ? 1.55 : 1; x.font = f(s * z); const a = x.measureText(ch).width * (ch === '、' || ch === '。' ? .55 : 1) + s * gap; W += a; return [ch, z, a]; }); let p = cx - W / 2; for (const [ch, z, a] of m) { x.font = f(s * z); x.fillStyle = ch === '3' ? '#1f2328' : '#c8341f'; x.textAlign = 'left'; x.fillText(ch, p + s * gap / 2, y + (ch === '3' ? s * .17 : 0)); p += a; } return W; };
  if (sp) { line('この商店街、', w * .108, h * .285); line('あと3ヶ月で', w * .152, h * .575); line('なくなります。', w * .132, h * .835); }
  else { line('この商店街、', h * .20, h * .335); line('あと3ヶ月でなくなります。', Math.min(h * .335, w * .0665), h * .765); }
  // ペンキのむら
  x.globalCompositeOperation = 'source-atop'; for (let i = 0; i < 260; i++) { const a = Math.random(); x.fillStyle = `rgba(244,230,198,${.05 + .1 * a})`; x.beginPath(); x.ellipse(Math.random() * w, Math.random() * h, 1 + 9 * a, .6 + 2 * a, Math.random() * 3, 0, 7); x.fill(); }
  // ひもを通す、金の輪
  x.globalCompositeOperation = 'source-over'; const n = sp ? 3 : 4; for (const sx of [0, 1]) for (let i = 0; i < n; i++) { const r = Math.max(3.4, h * .017), px = sx ? w - r * 2.7 : r * 2.7, py = h * (.09 + .82 * i / (n - 1)); x.fillStyle = '#b08a3a'; x.beginPath(); x.arc(px, py, r, 0, 7); x.fill(); x.fillStyle = '#54452a'; x.beginPath(); x.arc(px, py, r * .52, 0, 7); x.fill(); }
  return c;
}
/* 糸の色。0 閉まっている／1 食べ物を売る／2 食べる／3 着る／4 くらしの物／5 本・時計／6 髪や体／7 みんなの場所／a 貸してもいい／b 工事／. 無い */
export const IRO = { 0: '#626a78', 1: '#3f9f6b', 2: '#e4552f', 3: '#3b9fd0', 4: '#2f7fb4', 5: '#6db7d8', 6: '#f2b83a', 7: '#8f73bd', a: '#8a919d', b: '#a9aeb6', '.': '#3a4152' };
export function ito(rows) {
  const c = document.createElement('canvas'); c.width = 40; c.height = 120; const x = c.getContext('2d'), I = x.createImageData(40, 120); for (let m = 0; m < 120; m++) { const r = rows[Math.min(m, rows.length - 1)]; for (let i = 0; i < 40; i++) { const h = IRO[r[i]] || IRO[0], o = (m * 40 + i) * 4; I.data[o] = parseInt(h.slice(1, 3), 16); I.data[o + 1] = parseInt(h.slice(3, 5), 16); I.data[o + 2] = parseInt(h.slice(5, 7), 16); I.data[o + 3] = r[i] === '.' ? 120 : 255; } } x.putImageData(I, 0, 0); return c;
}
