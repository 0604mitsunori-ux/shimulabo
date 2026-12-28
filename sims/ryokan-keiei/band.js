// 30の夜の帯：窓1つが、1晩の1部屋。色は、どの道から来た予約か。灯りのない窓は、売れなかった部屋（明日には、もう売れない）
import * as D from './data.js'; import * as Y from './yoyaku.js'; import * as G from './engine.js'; import { CHC, CHO, CHK, CHS, esc, n0 } from './u.js';
const W = 520, WD = '日月火水木金土', IX = k => 2 + CHK.indexOf(k);
/* 1晩の内わけ：うまった部屋・売れ残り・人手が足りずに閉めた部屋 */
export const split = (a, R) => { const tot = a.slice(2).reduce((p, q) => p + q, 0); if (a[1]) return { tot, free: 0, lack: 0 }; const r = R.inn.rooms - (R.inn.brk || 0), c = Math.max(tot, Math.min(r, Math.floor(R.cap?.[a[0]] ?? r))); return { tot, free: c - tot, lack: Math.max(0, r - c) }; };
export const sumNt = R => (R.nt || []).reduce((q, a) => { const x = split(a, R); q.free += x.free; q.lack += x.lack; return q; }, { free: 0, lack: 0 });
/* 人手が足りない月：何部屋閉めたか、1晩に何部屋まで開けられたか、いちばん足りない係 */
export const lackOf = R => { if (!R?.nt) return null; const n = sumNt(R).lack; if (n < 4) return null; const T = [...new Set(R.nt.filter(a => !a[1]).map(a => a[0]))], w = {}, r = R.inn.rooms - (R.inn.brk || 0); T.forEach(t => { if (R.cap[t] < r) w[R.why[t]] = (w[R.why[t]] || 0) + (t === 1 ? 1.5 : 1); }); const c = T.map(t => Math.min(r, R.cap[t])), role = Object.entries(w).sort((a, b) => b[1] - a[1])[0]?.[0]; return role ? { n, role, lo: Math.min(...c), hi: Math.max(...c) } : null; };
export const lackN = K => K.lo === K.hi ? `${K.lo}部屋` : `${K.lo}〜${K.hi}部屋`;
/* nt＝夜ごと [種類, 休館, 予約サイト, 海外, 旅行会社, 電話, ページ, 常連]　o.R＝その月（あれば、人手が足りずに閉めた部屋を、板戸で見せる） */
export function band(nt, m, rooms, o = {}) {
  const H = o.h || 132, T = 6, B = 19, ph = H - T - B, n = nt.length, cw = W / n, u = ph / rooms, N = Y.nightsOf(m), mo = G.month(m); let g = '';
  nt.forEach((a, d) => {
    const x = d * cw + 1.2, w = cw - 2.4, tot = a.slice(2).reduce((p, q) => p + q, 0); let y = T + ph;
    const tip = `${mo}月${d + 1}日（${WD[N[d].w]}）|${a[1] ? '休館日' : `${tot}部屋${tot ? '：' + CHO.filter(k => a[IX(k)]).map(k => CHS[k] + a[IX(k)]).join('・') : ''}${o.R && split(a, o.R).lack ? `／人手が足りず、${split(a, o.R).lack}部屋を閉めた` : ''}`}`;
    g += `<g data-tip="${esc(tip)}"><rect x="${x.toFixed(1)}" y="${T}" width="${w.toFixed(1)}" height="${ph}" fill="${a[1] ? 'url(#bh)' : '#3a2b22'}"/>`;
    const cl0 = o.R && !a[1] ? split(a, o.R).lack : 0; if (cl0) g += `<rect x="${x.toFixed(1)}" y="${T}" width="${w.toFixed(1)}" height="${(cl0 * u).toFixed(1)}" fill="#8a7054"/>`;
    for (const k of CHO) { const v = a[IX(k)]; if (!v) continue; const h = v * u; y -= h; g += `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" fill="${CHC[k]}"/>`; }
    g += `</g>`; if (N[d].w === 6 || N[d].t === 2) g += `<text x="${(x + w / 2).toFixed(1)}" y="${H - 5}" text-anchor="middle" class="${N[d].t === 2 ? 'pk' : ''}">${N[d].t === 2 && N[d].w !== 6 ? '連' : '土'}</text>`;
  });
  const st = rooms > 40 ? 2 : 1, ln = []; for (let i = st; i < rooms; i += st) ln.push(`M0 ${(T + ph - i * u).toFixed(1)}H${W}`);
  return `<div class="band"><svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${mo}月の、夜ごとのうまり方"><defs><pattern id="bh" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="5" height="5" fill="#2a1e17"/><path d="M0 0V5" stroke="#5a463a" stroke-width="1.6"/></pattern></defs>${g}<path d="${ln.join('')}" stroke="#211611" stroke-width="${rooms > 40 ? .7 : rooms > 20 ? 1 : 1.7}" pointer-events="none"/>${o.live ? `<rect id="cov" x="0" y="0" width="${W}" height="${T + ph + .5}" fill="#211611"/>` : ''}</svg></div>`;
}
export const cover = (d, n) => { const c = document.getElementById('cov'); if (!c) return; const x = W * d / n; c.setAttribute('x', x.toFixed(1)); c.setAttribute('width', Math.max(0, W - x).toFixed(1)); };
/* 道ごとの数の札 */
export const legend = (cnt, o = {}) => `<ul class="lgn">${CHK.map(k => `<li class="${cnt?.[k] ? '' : 'zr'}"><i style="background:${CHC[k]}"></i>${CHS[k]}<b id="${o.id ? 'lg_' + k : ''}">${cnt ? n0(cnt[k] || 0) : ''}</b></li>`).join('')}<li class="fr"><i></i>売れ残り<b id="${o.id ? 'lg_free' : ''}">${cnt ? n0(cnt.free || 0) : ''}</b></li>${cnt?.lack || o.lack ? `<li class="cl"><i></i>人手が足りず、閉めた部屋<b id="${o.id ? 'lg_lack' : ''}">${cnt?.lack ? n0(cnt.lack) : ''}</b></li>` : ''}</ul>`;
/* 先の月の宿帳：どれだけ、もう書かれているか */
export function ahead(S, k = 4) {
  return `<div class="ahd">${Array.from({ length: k }, (_, a) => { const q = Y.pageFill(S, S.m + a), n = q.cap || 1; return `<div data-tip="${G.month(S.m + a)}月の宿帳|${n0(q.n)}部屋 ／ ${n0(q.cap)}部屋"><span>${a ? `${G.month(S.m + a)}月` : '今月'}</span><i class="tr">${CHO.map(c => { const v = q.by[CHK.indexOf(c)]; return v ? `<i style="--w:${v / n * 100}%;--c:${CHC[c]}"></i>` : ''; }).join('')}</i><b>${Math.round(q.fill * 100)}<small>%</small></b></div>`; }).join('')}</div>`;
}
