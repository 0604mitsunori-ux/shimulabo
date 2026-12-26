// 合格発表の場面：掲示板に番号がならび、1人ずつ、受かった子に赤い花がつく。／4月：階段を1段ずつ上がる場面の札
import * as D from './data.js'; import * as G from './engine.js'; import { esc, n0, PT, kidFace, ymN, sei } from './u.js'; import { mark } from './lamp.js'; import { fact } from './u2.js';
const no = (S, i) => 1001 + (i * 7919 + (S.seed || 1) * 31) % 8000;   // 受験番号（つくりもの）
/* 掲示板。塾の子の番号だけ、はっきり見える。まわりの番号は、うすく。上から順にたどって、あかりの番号は、さいごに */
const scanT = n => Math.min(3.2, n * .065);
export function scan(root) {
  const b = root.querySelector('.kei>div'); if (!b) return; const H = b.scrollHeight - b.clientHeight, a = b.querySelector('.ak'), at = a ? Math.max(0, Math.min(H, a.offsetTop - b.clientHeight / 2 + a.offsetHeight / 2)) : H; if (H < 4) return;
  if (matchMedia('(prefers-reduced-motion:reduce)').matches) { b.scrollTop = at; return; }
  const T = scanT(+b.dataset.n) * 1000, t0 = performance.now(); let on = 1; for (const k of ['pointerdown', 'wheel', 'touchstart']) b.addEventListener(k, () => on = 0, { once: true, passive: true });
  const f = now => { if (!on || !b.isConnected) return; const t = now - t0 - 400; if (t < T) b.scrollTop = H * Math.max(0, t / T); else { const q = Math.min(1, (t - T) / 450); b.scrollTop = H + (at - H) * (1 - (1 - q) ** 3); if (q >= 1) return; } requestAnimationFrame(f); }; requestAnimationFrame(f);
}
function board(S, L) {
  const ok = L.filter(x => x.p).map(x => no(S, x.i)), ak = L.find(x => x.p && x.sp === 'akari'), akn = ak ? no(S, ak.i) : 0, all = new Set(ok); let k = 1; while (all.size < Math.max(24, Math.ceil(ok.length * 1.8 / 6) * 6) && k < 400) all.add(1001 + (k++ * 5171 + (S.seed || 1) * 13) % 8000); return `<div class="kei" role="img" aria-label="合格者の番号の掲示板"><h3>合格者 受験番号</h3><div data-n="${all.size}">${[...all].sort((a, b) => a - b).map((n, j) => `<i class="${n === akn ? 'me ak' : ok.includes(n) ? 'me' : ''}" style="--d:${(n === akn ? .9 + scanT(all.size) : .4 + j / all.size * scanT(all.size)).toFixed(2)}s">${n}</i>`).join('')}</div></div>`;
}
export function examCard(S, R) {
  const X = R.exam, chu = X.k === 'chu', L = [...X.list].sort((a, b) => (b.sp === 'akari') - (a.sp === 'akari') || b.p - a.p || (b.up || 0) - (a.up || 0)), ng = X.n - X.pass, one = L.length === 1, face = x => { const s = S.st.find(s => s.i === x.i) || S.grad.find(g => g.i === x.i) || {}; return kidFace({ ...s, g: x.g || s.g, sp: x.sp, gr: chu ? 2 : x.h ? 8 : 5 }); }, ak = L.find(x => x.sp === 'akari'), f = fact(chu ? 'chu_juken' : 'kaki_hi');
  return `<div class="sh"><div class="exam" role="dialog" aria-label="合格発表"><div class="exh"><small>${G.year(R.m)}年${R.mo}月　${chu ? '中学入試' : L.every(x => x.h) ? '大学入試' : L.some(x => x.h) ? '高校・大学入試' : '高校入試'}</small><h2>合格発表の日。</h2><p>${X.n}人が、受けました。</p></div>${board(S, L)}
<div class="exl">${L.map((x, i) => `<div class="${x.p ? 'ok' : 'ng'} ${x.sp === 'akari' ? 'ak' : ''}" style="--d:${(x.sp === 'akari' ? 1.3 + scanT(Math.max(24, Math.ceil(X.pass * 1.8 / 6) * 6)) : .5 + i * .16).toFixed(2)}s">${PT(x.sp === 'akari' ? (x.p ? 'ak_3' : 'ak_2') : face(x))}<div><b>${x.sp === 'akari' ? '月野 あかり' : esc(x.n)}<small>${no(S, x.i)}</small></b><span>${chu ? '中学受験' : esc(x.goal || '')}${x.up >= .1 ? `・入ってから ＋${x.up.toFixed(1)}` : ''}</span></div>${x.p ? mark(3) : '<em>べつの学校へ</em>'}</div>`).join('')}</div>
<div class="exb"><p class="big">${X.pass ? `<b>${X.pass}</b>人が、合格。` : '番号は、ありませんでした。'}${ng ? `<br>${ng}人は、べつの学校で春をむかえます。` : one ? '' : '<br>全員です。'}</p><p class="le">${chu ? '中学受験は、小6の2月に終わります。受かった子も、落ちた子も、4月からは中学生です。' : `看板に書ける合格の数には、3か月以上通った子だけを数えます。結果は、この街のおうちの人にも、伝わっていきます。`}${ak && ak.p ? '<br><b>あかりさんの番号が、ありました。</b>' : ''}</p><button class="go" data-a="nextcard" data-f>${chu ? 'おめでとう' : '卒業の日へ'}</button></div></div></div>`;
}
/* 卒業と進級：3月のおわり。灯りが消えて、4月に、みんなが1段上がる */
export function springCard(S, R) {
  const o = R.out, n = S.st.length, g = S.st.filter(s => s.gr === 5).length;
  return `<div class="spr"><div class="prn"><p>${o.length ? `<span class="nw"><b>${o.length}</b>人</span>が、この教室を卒業しました。` : 'この春は、卒業する子がいません。'}</p><p>${n ? `4月。のこった<span class="nw"><b>${n}</b>人</span>が、1段ずつ上がります。` : '4月。教室に、生徒はいません。'}${g ? `<br>中3の段には、<span class="nw"><b>${g}</b>人</span>。<br>来年の3月に、いなくなる子の数です。` : ''}</p><button class="go" data-a="nextcard" data-f>つぎへ</button></div></div>`;
}
