// 実データのカードと、出どころの紙。どの場面で、どのカードを出すか
import { FACTS, WF } from './facts.js'; import { esc } from './u.js';
const M = Object.fromEntries(FACTS.map(f => [f.k, f]));
export const fact = k => M[k] || null;
export const factCard = (k, c = '') => { const f = fact(k); return f ? `<button class="fc ${c}" data-a="src|${k}"><i class="c">実データ</i><span class="q"><b>${esc(f.big)}<small>${esc(f.unit)}</small></b><span>${esc(f.t)}</span></span><small class="o">${esc(f.org)}・${esc(f.y)}</small></button>` : ''; };
export function factDlg(k) {
  const f = fact(k); if (!f) return ''; const U = [[f.u, f.src], ...(f.u2 ? [f.u2] : [])].filter(x => x[0]);
  return `<div class="mk"><div class="dlg fd" role="dialog" aria-modal="true" aria-label="実データの出どころ"><button class="x" data-a="close" data-f aria-label="とじる">×</button><span class="tag">実データ</span><p class="big"><b>${esc(f.big)}<small>${esc(f.unit)}</small></b></p><h2>${esc(f.t)}</h2>${f.note ? `<p>${esc(f.note)}</p>` : ''}<dl class="kv s"><div><dt>だれが調べたか</dt><dd><small class="b">${esc(f.org)}</small></dd></div><div><dt>いつの数字か</dt><dd><small class="b">${esc(f.y)}</small></dd></div></dl>${U.map(([u, n]) => `<p class="lnk"><a href="${esc(u)}" target="_blank" rel="noopener">${esc(n)}</a></p>`).join('')}<p class="nt">いまは、変わっているかもしれません。元のページを、たしかめてください。</p></div></div>`;
}
/* その月に出す1枚。まだ見ていない物から */
export function factOf(m, cats, seen = {}) { const L = FACTS.filter(f => !f.hide && (!cats || cats.includes(f.cat))), N = L.filter(f => !seen[f.k]), P = N.length ? N : L; return P.length ? P[(m * 7 + 3) % P.length] : null; }
/* シャッターのわけ・場面ごとの1枚 */
export const whyFact = (k, n = 0) => { const L = (WF[k] || []).filter(x => M[x]); return L.length ? L[Math.abs(n) % L.length] : ''; };
