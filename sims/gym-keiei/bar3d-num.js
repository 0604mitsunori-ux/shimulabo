// バーベルと続く道：数字の決まり（2026-12-27 担当B）。仮の版と本番で、同じ時間・同じ数え方にするためのファイル
// 重りの種類：c 色 ／ big 大きい重り（1）・小さい重り（0）
export const KIND = {
  yachin: { t: '家賃', c: 0xd7263d, big: 1 }, jinken: { t: '人', c: 0x1f5fbf, big: 1 }, machine: { t: 'マシン', c: 0xf2b705, big: 1 }, konetsu: { t: '電気と水', c: 0x2e9e4f, big: 1 }, koukoku: { t: '集客', c: 0xeef0ee, big: 1 },
  hensai: { t: '借金の返済', c: 0xd7263d, big: 0 }, zei: { t: '税金', c: 0x1f5fbf, big: 0 }, tesuryo: { t: '決済とシステム', c: 0xf2b705, big: 0 }, shuzen: { t: '修理とそうじ', c: 0x2e9e4f, big: 0 }, sonota: { t: 'そのほか', c: 0xeef0ee, big: 0 } };
export const KEYS = Object.keys(KIND);
export const PLATES0 = [['yachin', 420000], ['jinken', 510000], ['machine', 260000], ['konetsu', 180000], ['koukoku', 60000], ['shuzen', 40000], ['tesuryo', 50000], ['hensai', 150000], ['zei', 30000], ['sonota', 40000]].map(([k, yen]) => ({ k, t: KIND[k].t, yen }));
// 金額の書き方：42万円・5,000円・1.5万円
export const yenT = y => { y = Math.round(+y || 0); if (y >= 100000) return Math.round(y / 10000).toLocaleString('ja-JP') + '万円'; if (y >= 10000) { const m = Math.round(y / 1000) / 10; return (m % 1 ? m.toFixed(1) : m) + '万円'; } return y.toLocaleString('ja-JP') + '円'; };
// 持ち上がる高さの段：0 ほとんど動かない 1 浮いてふるえる 2 ひざ 3 腰 4 胸 5 頭の上
export const liftLv = r => !(r >= .85) ? 0 : r < 1 ? 1 : r < 1.08 ? 2 : r < 1.2 ? 3 : r < 1.35 ? 4 : 5;
// 1回の持ち上げにかかる時間（ミリ秒）と、その中の区切り：かまえ・上げる・止まる・下ろす・灯り
export const LT = [[700, 900, 500, 350, 750], [700, 900, 1000, 500, 750], [700, 1000, 600, 0, 900], [700, 1250, 600, 0, 900], [700, 1600, 600, 0, 900], [700, 2300, 900, 0, 1000]];   // 1倍以上は、上げた高さで止まったまま灯りがつく
export const liftMs = r => LT[liftLv(r)].reduce((a, b) => a + b, 0);
export const whiteOf = (r, w) => w === undefined || w === null ? (r >= 1 ? 3 : 0) : Math.max(0, Math.min(3, Math.round(w)));
export const fadeMs = n => 1500 + Math.min(24, Math.max(0, n)) * 60;
// 会員の人数を、絵の人数（合計 mx 人まで）にちぢめる。割合は正しく、1人でもいれば1人は出す
export const menN = (m, mx = 120) => { const a = [m?.reg || 0, m?.far || 0, m?.ghost || 0].map(v => Math.max(0, Math.round(+v || 0))), s = a[0] + a[1] + a[2]; if (s <= mx) return a; const f = a.map(v => v * mx / s), r = f.map((v, i) => a[i] ? Math.max(1, Math.floor(v)) : 0); let d = mx - r[0] - r[1] - r[2]; const o = [0, 1, 2].filter(i => a[i]).sort((p, q) => (f[q] - Math.floor(f[q])) - (f[p] - Math.floor(f[p]))); for (let i = 0; d > 0 && o.length; i++, d--) r[o[i % o.length]]++; while (d < 0) { r[r.indexOf(Math.max(...r))]--; d++; } return r; };
// 続く道
export const GATES0 = [['1週間', 30], ['1か月', 26], ['3か月', 17], ['半年', 13], ['1年', 9], ['3年', 4]].map(([t, n]) => ({ t, n }));
export const nap = t => new Promise(r => setTimeout(r, t));
