// 実データのカード：数字・どこの調査か・出どころのページ
import { FACTS } from './facts.js'; import { esc } from './u.js';
const M = new Map(FACTS.map(f => [f.k, f]));
export const fact = k => M.get(k);
export const factCard = (k, c = '') => { const f = fact(k); return f ? `<button class="fc ${c}" data-a="src|${k}"><i class="c">実データ</i><span class="q"><b>${esc(f.big)}<small>${esc(f.unit)}</small></b><span>${esc(f.t)}</span></span><small class="o">${esc(f.org)}・${esc(f.y)}</small></button>` : ''; };
export const factDlg = k => { const f = fact(k); return f ? `<div class="sh"><div class="dlg fd" role="dialog" aria-label="${esc(f.t)}"><button class="x" data-a="close" data-f aria-label="とじる">×</button><i class="c">実データ${f.sure ? '（計算した数字）' : ''}</i><h2>${esc(f.t)}</h2><p class="big"><b>${esc(f.big)}</b>${esc(f.unit)}</p><p>${esc(f.note)}</p><dl class="ef"><dt>調べた所</dt><dd>${esc(f.org)}</dd><dt>資料</dt><dd>${esc(f.src)}</dd><dt>いつの数字</dt><dd>${esc(f.y)}</dd></dl>${f.u ? `<p><a href="${esc(f.u)}" target="_blank" rel="noopener">元のページを開く</a>${[f.u2, f.u3].filter(Boolean).map(x => `　<a href="${esc(x[0])}" target="_blank" rel="noopener">${esc(x[1])}</a>`).join('')}</p>` : ''}</div></div>` : ''; };
/* その月に見せる1枚（同じ月なら同じ、できるだけまだ見ていないもの） */
export const factOf = (m, cats, seen = {}) => { const L = FACTS.filter(f => (!cats || cats.includes(f.cat)) && !f.hide); if (!L.length) return null; const N = L.filter(f => !seen[f.k]), P = N.length ? N : L; return P[(m * 7 + 3) % P.length]; };
export const factsBy = c => FACTS.filter(f => f.cat === c);
