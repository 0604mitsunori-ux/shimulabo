// お手本：うまくいっている店65軒が、やっていたこと（スタンプの紙で、うちとくらべる）／ほんとうにあった話／失敗した話／安い店が来た時。中身は tehon-data.js
import * as D from './data.js'; import * as G from './engine.js'; import * as V from './rivals.js'; import { factCard } from './u2.js'; import * as T from './tehon-data.js';
import { esc, n0, sec, seg } from './u.js';
import { card } from './town.js';

const N65 = 65, JA = 47, SY = T.STORY || [], SP = T.SHIPPAI || [], KT = T.KITA || [];
/* 15この手の、短い名前（スタンプの紙で使う）。c＝65軒のうち何軒か・t＝くわしい名前・d＝ひとこと */
const KN = { nerau: 'だれの店か、決めた', nedan: '値段の形を、直した', shokai: '紹介と口コミを、ふやした', hajime: 'はじめに、手をかけた', basho: '場所を、えらんだ', dougu: '道具や部屋を、変えた', tetsuzuki: '手つづきを、軽くした', koukoku: 'ネット広告を、使った', sns: 'SNSに、力を入れた', site: 'サイトと地図を、直した', chirashi: 'チラシを、まいた', soudan: '国や県に、相談した', taiken: '体験を、変えた', sagenai: '安売りで、戦わない', nakama: '仲間を、作った' };
export const NINE = T.COMMON.filter(x => KN[x.k]).map(x => ({ k: x.k, c: x.c, t: x.n, d: x.d })).sort((a, b) => b.c - a.c);
export const NAVG = (NINE.reduce((a, x) => a + x.c, 0) / N65).toFixed(1);
/* あなたの店は：2＝できている 1＝とちゅう 0＝まだ。[何番, いまのようす, 行き先, 押す字] */
const on = (S, id) => !!S.pol.ms[id]?.mode || G.isTr(S, id);
const JD = {
  nerau: S => { const k = S.pol.kata; return [k ? (S.kt >= 50 ? 2 : 1) : 0, k ? `いまは「${D.KATA[k].s || D.KATA[k].n}」。街での知られ方は、${Math.round(S.kt)}点です。` : 'いまは、だれでも来てよい店です。', 'mise|kata', '店の型を、見る']; },
  nedan: S => { const L = Object.keys(D.PLAN).filter(k => S.pol[k]).map(k => `「${D.PLAN[k].n}」`), u = S.flags.up != null; return [L.length || u ? 2 : 0, L.length ? `${L.join('と')}があります。` : u ? '会費を、上げました。' : `会費は、みんな同じ、月\u2060${n0(S.pol.fee)}円です。`, 'kaiin|kaihi', '会費を、見る']; },
  shokai: S => { const a = on(S, 'shokai'), b = on(S, 'review'); return [a && b ? 2 : a || b ? 1 : 0, a && b ? '友だちの日も、口コミのお願いも、つづけています。' : a ? '友だちの日は、つづけています。口コミのお願いは、まだです。' : b ? '口コミは、お願いしています。友だちをさそう日は、まだです。' : 'すすめたい人がいても、きっかけがありません。', 'net|shikake|' + (a ? 'review' : 'shokai'), a && b ? 'しかけを、見る' : 'やってみる']; },
  hajime: S => { const a = S.pol.ban >= 2, b = S.pol.koe >= 1; return [a && b ? 2 : S.pol.ban || b ? 1 : 0, `入会した日は、「${D.BAN[S.pol.ban].n}」。来なくなった人には、「${D.KOE[S.pol.koe].n}」。`, 'kaiin|tsuzuku', a && b ? 'しかけを、見る' : 'やってみる']; },
  basho: S => [2, S.cfg.keep?.includes('meibo') ? '前の店を、会員さんごと、引きつぎました。' : '前の店の場所を、引きつぎました。', 'machi|wa', '通える人を、見る'],
  dougu: S => { const L = ['rack', 'run', 'studio', 'pila', 'kids', 'kobeya', 'shower', 'sauna'].filter(k => S.gym.gear[k]), a = S.gym.lv > 0 || L.length || S.pol.open === 2, b = S.koji?.length; return [a ? 2 : b ? 1 : 0, S.gym.lv > 0 ? 'マシンを、入れかえました。' : L.length ? `「${D.EQUIP[L[0]].n}」${L.length > 1 ? `など、${L.length}つ` : ''}を、すませました。` : S.pol.open === 2 ? '24時間、あけています。' : b ? 'いま、工事をしています。' : `前の会社の時のままです。マシンの古さは、${Math.round(S.gym.wear)}点。`, 'mise|dougu', '道具と工事を、見る']; },
  tetsuzuki: S => { const a = S.pol.quit === 2, g = S.gym.gear, b = !!(g.kagi || g.kiroku); return [a && b ? 2 : a || b ? 1 : 0, `やめ方は、「${D.QUIT[S.pol.quit].n}」。${b ? `入口や記録は、${g.kagi ? '鍵' : 'タブレット'}で軽くなりました。` : '入会は、紙に名前を書いてもらいます。'}`, a ? 'mise|dougu' : 'kaiin|kaihi', a && b ? 'いまの決まりを、見る' : 'やってみる']; },
  koukoku: S => { const L = ['search', 'meta', 'gptads'].filter(k => S.pol.ms[k]?.mode); return [L.length ? 2 : 0, L.length ? `${L.map(k => D.MEAS[k].n).join('と')}を、出しています。やめると、その月から止まります。` : 'いまは、出していません。1人ふやすのに、1万円ほどかかった、という調べがあります（2016年）。', 'net|shikake|' + (S.lv.hp > 3 ? 'search' : 'meta'), L.length ? '広告を、見る' : 'やってみる']; },
  sns: S => { const a = on(S, 'sns'); return [a && S.lv.sns >= 35 ? 2 : a || S.lv.sns > 12 ? 1 : 0, a ? `つづけています。いまの強さは、${Math.round(S.lv.sns)}点。` : S.lv.sns > 12 ? `前の投稿は、のこっています。強さは、${Math.round(S.lv.sns)}点。` : '店の中のようすは、まだ、来た人しか知りません。', 'net|shikake|sns', a ? 'SNSを、見る' : 'やってみる']; },
  site: S => { const h = S.lv.hp, m = on(S, 'meo'); return [h >= 30 && (m || S.lv.meo >= 45) ? 2 : h > 3 || m ? 1 : 0, `${h > 3 ? `店のページは、あります（できばえ${Math.round(h)}点）。` : '店のページは、まだありません。'}${m ? '地図も、手を入れています。' : '地図は、そのままです。'}`, 'net|shikake|' + (h > 3 ? 'meo' : 'hp'), h >= 30 && m ? 'しかけを、見る' : 'やってみる']; },
  chirashi: S => { const a = !!S.pol.ms.chira?.mode; return [a ? 2 : 0, a ? `毎月、${n0(D.MEAS.chira.sheets[S.pol.ms.chira.plan] || 0)}枚を、近くの家へ。` : 'いまは、まいていません。40代から上と、子どものいる家に、とどきやすい道です。', 'net|shikake|chira', a ? 'チラシを、見る' : 'やってみる']; },
  soudan: S => { const a = !!S.own.u.saisei, h = S.flags.hojo != null, p = S.proj.some(p => p.k === 'saisei') || S.flags.hojoW != null; return [a || h ? 2 : p ? 1 : 0, h ? '国の補助金に、えらばれました。' : a ? '専門の人と、立て直しの計画を書きました。' : p ? 'いま、計画を書いています。' : '1人で、考えています。相談だけなら、お金はかかりません。', 'hito|me', a || h ? '学んだことを、見る' : 'やってみる']; },
  taiken: S => { const t = S.pol.tri, u = !!S.own.u.outai; return [t >= 2 ? 2 : u || S.proj.some(p => p.k === 'outai') ? 1 : 0, `いまは、「${D.TRI[t].n}」。${u ? 'むかえ方の練習も、すませました。' : ''}`, 'net|taiken', t >= 2 ? '体験を、見る' : 'やってみる']; },
  sagenai: S => [S.pol.camp === 0 ? 2 : S.pol.camp === 1 ? 1 : 0, S.pol.camp ? `いまは、「${D.CAMP[S.pol.camp].n}」をしています。` : '割引は、していません。', 'kaiin|kaihi', S.pol.camp ? '割引を、見直す' : '会費を、見る'],
  nakama: S => { const L = [S.pol.cls > 0 && `教室が、${D.CLS[S.pol.cls].n}`, S.gym.gear.plant && '運動のあとに、すわれる場所', S.pol.st.shoten && '商店会の手伝い'].filter(Boolean); return [L.length > 1 ? 2 : L.length, L.length ? `${L.join('・')}があります。` : '運動が終わると、みんな、すぐ帰ります。', S.gym.gear.plant || !S.pol.cls ? 'mise|kimari' : 'mise|dougu', L.length > 1 ? '決まりを、見る' : 'やってみる']; },
};
const jd = (S, k) => JD[k](S), STN = ['まだ', 'とちゅう', 'できている'];
export const nineOf = S => NINE.filter(x => jd(S, x.k)[0] === 2).length;
/* 見ている所は U.tg に「t_面_手_ページ」で入れる。面＝k くらべる・s うまくいった・d 失敗した・y 安い店が来た */
const to = (v, k = '', p = 0) => `tg|t_${v}_${k}_${p}`, kiji = x => `<small class="k-sr">${x.u ? `<a href="${esc(x.u)}" target="_blank" rel="noopener">${esc(x.s)}</a>` : `<span>${esc(x.s)}</span>`}${x.u2 ? `<a href="${esc(x.u2[0])}" target="_blank" rel="noopener">もう1つの記事</a>` : ''}</small>`;
/* 1つの手の、くわしい札 */
const panel = (S, z) => { const [s, t, go, b] = jd(S, z.k); return `<div class="k-pn s${s}"><p class="t"><b>${esc(z.t)}</b><span>${N65}軒のうち <i class="n">${z.c}</i>軒</span></p><i class="k-br" style="--w:${(z.c / N65 * 100).toFixed(1)}%"></i><p class="d">${esc(z.d)}</p><p class="u"><em class="k-st s${s}">${STN[s]}</em><span>${t}</span></p><div class="row"><button class="${s === 2 ? 'sub' : 'go'}" data-a="go|${go}">${b}</button>${of(z.k).length ? `<button class="sub" data-a="${to('s', z.k)}">この手の話（${of(z.k).length}）</button>` : ''}</div></div>`; };
const of = k => SY.filter(x => x.tg.includes(k));
/* ほんとうにあった話。下の札を押すと、うちはどうかを見られる */
const story = (S, x) => `<article class="k-sy"><p class="p">${esc(x.p)}</p><h4>${esc(x.r)}</h4><p><i>はじめ</i><span>${esc(x.q)}</span></p><p><i>やったこと</i><span>${esc(x.d)}</span></p>${x.w ? `<p><i>わけ</i><span>${esc(x.w)}</span></p>` : ''}<div class="k-tg">${x.tg.filter(k => KN[k]).slice(0, 4).map(k => { const s = jd(S, k)[0]; return `<button data-a="${to('k', k)}" aria-label="${KN[k]}（うちは、${STN[s]}）"><span class="s${s}">${KN[k]}<em>${['まだ', 'とちゅう', 'うちも'][s]}</em></span></button>`; }).join('')}</div>${kiji(x)}</article>`;
const mini = x => `<article class="k-mi"><h4>${esc(x.t)}</h4><p>${esc(x.d)}</p>${kiji(x)}</article>`;
export function tehon(S, U) {
  const [, vw = 'k', k = '', p = 0] = /^t_([ksdy])_([a-z]*)_(\d+)$/.exec(U.tg || '') || [], cur = NINE.find(z => z.k === k), v = S.rv.find(r => r.id === U.riv), L = NINE.map(z => ({ z, s: jd(S, z.k)[0] }));
  const top = (v ? card(S, v) : '') + `<div class="k-sg">${seg([[`t_k_${k}_0`, 'くらべる', `${NINE.length}の手`], ['t_s__0', 'うまくいった', `${SY.length}の話`], ['t_d__0', '失敗した', `${SP.length}の話`], ['t_y__0', '安い店が来た', `${KT.length}の話`]], { k: `t_k_${k}_0`, s: 't_s__0', d: 't_d__0', y: 't_y__0' }[vw], 'tg')}</div>`;
  if (vw === 's') {
    const A = cur ? of(k) : SY, P = 4, pn = Math.max(1, Math.ceil(A.length / P)), g = +p % pn;
    return top + sec(cur ? `「${KN[k]}」店の話` : 'ほんとうに、あった話', `${cur ? `<p><button class="lk" data-a="${to('s')}">ぜんぶの話を見る</button></p>` : ''}${A.slice(g * P, g * P + P).map(x => story(S, x)).join('')}${pn > 1 ? `<div class="k-pg"><button class="sub" data-a="${to('s', k, (g + pn - 1) % pn)}">前へ</button><span>${g + 1}／${pn}</span><button class="sub" data-a="${to('s', k, (g + 1) % pn)}">つぎへ</button></div>` : ''}`, '', '', `${A.length}の話`);
  }
  if (vw === 'd') return top + sec('うまくいかなかった、話', `<p class="ld">同じ所で、つまずかないために。</p><div class="k-2">${SP.map(mini).join('')}</div>`);
  if (vw === 'y') {
    const near = V.open(S).concat(S.rv.filter(r => r.st === 'new')).filter(r => (r.k === 'conv' || r.k === 'h24') && r.fee < S.pol.fee).sort((a, b) => a.d - b.d)[0];
    return top + sec('安い店が近くに来た時', `${near ? `<p class="ld">うちより安い、いちばん近くの店は、${n0(near.d)}m先。会費は、<span class="nw">月${n0(near.fee)}円</span>です。<button class="lk" data-a="riv|${near.id}">店のカードを見る</button></p>` : '<p class="ld">いま、まわりに、うちより安いチェーンの店はありません。</p>'}<div class="k-2">${KT.map(mini).join('')}</div>`);
  }
  const n = L.filter(a => a.s === 2).length, m = L.filter(a => a.s === 1).length, next = L.filter(a => a.s < 2 && a.z !== cur).slice(0, 3);
  return top + sec('うまくいっている65軒とくらべる', `<p class="p-big"><b>うちは、${NINE.length}個のうち <i class="n">${n}</i>個</b><span>${m ? `とちゅうが、${m}個。` : ''}65軒の記事に書いてあった数は、平均${NAVG}個</span></p><div class="k-cd">${L.map(({ z, s }) => `<button class="s${s}${cur === z ? ' on' : ''}" data-a="${to('k', cur === z ? '' : z.k)}" aria-pressed="${cur === z}" aria-label="${KN[z.k]}（${STN[s]}・65軒のうち${z.c}軒）"><small>${z.c}軒</small><b>${KN[z.k]}</b><i class="st">${s === 2 ? '<u>できた</u>' : s ? '<u>とちゅう</u>' : ''}</i></button>`).join('')}</div>${cur ? panel(S, cur) : ''}<p class="nt">「うまくいった」と記事や事例に出た65軒（国内${JA}・海外${N65 - JA}）を、書いてある手で数えました。やれば、うまくいくと決まった数字ではありません。書いていないだけの手も、あります。</p>`)
    + (next.length ? sec('まだのうち、多くの店がしたこと', next.map(a => panel(S, a.z)).join('')) : '') + ['mijika', 'tada_nagasa'].map(k => factCard(k)).join('');
}
