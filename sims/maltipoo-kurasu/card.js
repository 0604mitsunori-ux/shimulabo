// 画像づくり：ふたりの記録（1080×1350）
const F = '"Zen Maru Gothic","Hiragino Maru Gothic ProN","Yu Gothic UI",sans-serif', img = u => new Promise((ok, ng) => { const i = new Image(); i.onload = () => ok(i); i.onerror = ng; i.src = u; });
export async function card(cv, { s, R, C, face }) {
  const g = cv.getContext('2d'), W = cv.width = 1080, H = cv.height = 1350, INK = '#43302a'; try { await document.fonts.load('900 60px "Zen Maru Gothic"', s.name + '点万円しあわせ'); } catch (e) { }
  const T = (t, z, x, y, c = INK, w = 900, a = 'left', mx = 0) => { do { g.font = `${w} ${z}px ${F}`; } while (mx && g.measureText(t).width > mx && z-- > 14); g.textAlign = a; g.fillStyle = c; g.fillText(t, x, y); return g.measureText(t).width; };
  g.fillStyle = '#bfe3ec'; g.fillRect(0, 0, W, H); const P = s.snaps.map(x => x[2]), big = P[P.length - 1 - (P.length > 3 ? 1 : 0)] || P[0]; if (big) try { const m = await img(big), h = 720, w = h * m.width / m.height, x = (W - Math.max(W, w)) / 2; g.drawImage(m, x, 0, Math.max(W, w), Math.max(W, w) * m.height / m.width); } catch (e) { }
  g.fillStyle = '#fffdf8'; g.beginPath(); g.roundRect(44, 640, W - 88, 646, 44); g.fill(); g.fillStyle = '#1f8fb6'; g.beginPath(); g.roundRect(44, 44, 560, 66, 33); g.fill(); T('マルプーと、暮らしたら。', 38, 84, 91, '#fff');
  const rc = { S: '#f0b12d', A: '#f2705e', B: '#1f8fb6', C: '#58a877', D: '#9a8a7e' }[R.rank]; g.fillStyle = rc; g.beginPath(); g.arc(190, 800, 100, 0, 7); g.fill(); T(R.rank, 128, 190, 846, '#fff', 900, 'center');
  T(`${s.name}と、あなたの しあわせスコア`, 34, 326, 736, '#80675c', 700, 'left', 420); const w = T(String(R.pt), 128, 322, 858); T('点', 44, 334 + w, 856); T(R.title, 36, 326, 912, INK, 900, 'left', 440);
  try { const m = await img(face), h = 300, k = h / m.height; g.drawImage(m, 900 - m.width * k / 2, 640, m.width * k, h); } catch (e) { }
  g.strokeStyle = '#ecdfd0'; g.lineWidth = 3; g.beginPath(); g.moveTo(90, 960); g.lineTo(W - 90, 960); g.stroke();
  [['わんこの幸せ度', String(R.D), '#f2705e'], ['あなたの幸せ度', String(R.H), '#d98e12'], ['いっしょの日々', R.days.toLocaleString() + '日', INK]].forEach((q, i) => { const x = 90 + i * 306; T(q[0], 28, x, 1012, '#80675c', 700); T(q[1], 60, x, 1078, q[2], 900, 'left', 290); });
  g.fillStyle = '#fff1cf'; g.beginPath(); g.roundRect(84, 1112, W - 168, 124, 24); g.fill(); T('生涯にかかったお金', 34, 118, 1188, INK, 700); T(C.man(R.total), 72, W - 118, 1200, '#a8362a', 900, 'right');
  T('#マルプーと暮らしたら　lattemille.com', 28, W / 2, 1328, '#1c4c5c', 700, 'center');
}
