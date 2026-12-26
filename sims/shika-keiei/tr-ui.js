// コンサルタント 長澤（株式会社トリニアス）。実在の会社の商材は、ここにだけ出てくる（PRと書く）。効き目はゲームの設定
import * as D from './data.js'; import * as G from './engine.js';
import { strength } from './name-ui.js'; import { liState } from './meibo.js';
import { esc, n0, yen, cl, PT, h2, ymN } from './u.js';
const T = D.TR, pubFee = { meo: '公式ページにある、固定プランの月の金額', llmo: '公式ページにある目安で、月9万8千円から。ほかに初期費用がかかりますが、ゲームには入れていません' };
const SP = { meo: [14, 20, 83], review: [28, 43, 100], llmo: [4, 6, 58], sns: [7, 11, 61], hp: [25, 68, 100] };   // 船橋市・はじめの3か月をこのゲームで計算（_analysis/shika-game/trspeed.mjs）
export const has = (S, id) => !!S.cfg.nv && !!T.ms[id];
const note = id => `<p class="nt">実在の会社のサービスです。${pubFee[id] ? `料金は、${pubFee[id]}。` : '料金は公開されていないので、ゲームの設定。'}効き目もゲームの設定で、実際の成果を約束するものではありません。<a href="${T.ms[id].u}" target="_blank" rel="sponsored nofollow noopener">公式ページ</a></p>`;
const LEAD = { meo: '地図の対策を、まるごと引き受けます', hp: '自費の相談にも、求人の応募にも効きます', llmo: '地図・検索・AIを、まとめて引き受けます', sns: 'ふだんの顔をとどけます。衛生士の応募にも効きます', review: '治療のあとの「よかった」を、毎月あつめます' };
const CALL = { meo: ['3番目までに、', '入れましょう。'], hp: ['先生の顔が、', '見えるページに。'], llmo: ['AIに、名前で', 'よばれる医院へ。'], sns: ['ふだんの顔が、', 'いちばん効く。'], review: ['「よかった」を、', 'ためていこう。'] };
/* 業者えらびの、いちばん上に出る大きな名刺 */
export function trCard(S, id, cur) {
  const m = T.ms[id], by = G.eff(S, id)?.by, once = id === 'hp', lv = S.lv[id], on = cur || by, poor = once && S.cash < m.fee;
  return `<div class="nzc ${on ? 'now' : ''}"><div class="ph0"><i class="im" style="background-image:url(img/nz_${on ? 2 : { meo: 0, hp: 3, llmo: 1, sns: 5, review: 5 }[id]}.webp)"></i><i class="prl">PR</i><q>${CALL[id].join('<br>')}</q><span>${T.job}<b>${T.who}</b></span></div><div class="x"><small>${T.full}</small><h4>${m.p}</h4><p>${m.d}</p><ul>${m.k.map(x => `<li>${x}</li>`).join('')}</ul>
${SP[id] ? `<div class="pw"><small>${once ? '公開した時の、仕上がり' : '仕上がり0から始めて、3か月後'}</small>${[['自分で', SP[id][0]], ['ほかの業者', SP[id][1]], ['長澤', SP[id][2]]].map(([t, v], i) => `<span>${t}</span><i class="${i > 1 ? 'n' : ''}" style="--w:${v}%"></i><b>${v}</b>`).join('')}</div>` : ''}
<div class="fe"><b>${once ? '' : '月 '}${yen(m.fee)}</b><small>${once ? `公開したあとは 月${yen(m.mon)}` : 'ゲームの中では、いつでもやめられる'}</small></div>${by ? '<p class="on">LLMO primeに入っているので、もう動いています。</p>' : cur ? `<p class="on">${ymN(S.m - cur.since)}たのんでいる。いまの仕上がり <b style="white-space:nowrap">${Math.round(lv || 0)}／100</b></p>` : `<button class="go" data-a="hire3|${id}|t"${poor ? ' disabled' : ''}>${poor ? 'お金がたりない' : '長澤にたのむ'}</button>`}${note(id)}</div></div>`;
}
/* まだたのんでいない時の、細い案内 */
export const trStrip = (S, id) => `<button class="nzt" data-a="vend|${id}">${PT('nz_1')}<span><small><i class="prl">PR</i>トリニアス・コンサルタント 長澤</small><b>${T.ms[id].p}</b><em>${LEAD[id]}</em></span><u>見る ▶</u></button>`;
/* 次の一手（いちばん足りないもの） */
function next(S) {
  const a = S.hist.at(-1), w = a.W.find(x => x.k === 'city') || a.W[0], c = '『' + G.wordName(S, w.k) + '』', B = Object.keys(G.LW).map(k => [k, liState(S, k)]), late = B.find(x => ['none', 'old', 'mae'].includes(x[1]));
  if (S.own.hp < 34) return ['先生、顔色がよくないです。集めるほうはこちらで動かします。診療の日を、1日へらしてください。', 'tab|me', '自分へ'];
  if (a.wait > 9 || a.lostN > a.nw * .12) return [`予約が${n0(a.wait)}日先までうまって、${n0(a.lostN)}人がよそへ行きました。集めるほうは足りています。次は、衛生士か診療台です。`, a.cap.by === 'chair' ? 'tab|shop' : 'tab|staff', a.cap.by === 'chair' ? '医院へ' : '人へ'];
  if (S.flags.stop > S.m) return ['地図の登録が止まっています。名前から、宣伝の言葉を外しましょう。', 'tab|shop', '医院へ'];
  if (!G.isTr(S, 'meo')) return [`${c}の地図で、いま${w.map}番目です。${w.map > 3 ? 'ここを3番目までに上げると、来る人が変わります。' : 'この順位を、守りつづけましょう。'}`, 'nz|meo', 'MEO prime'];
  if (late) return [late[1] === 'none' ? '資格があるのに、学会の名簿に名前がありません。申しこむだけで、AIにも、よその先生にも見つけてもらえます。' : '学会の名簿が、前の名前のままです。いまの医院に、つながっていません。', 'tab|me', '名簿を直す'];
  if (S.rev.n < 40) return [`口コミが、まだ${n0(S.rev.n)}件です。会計のときの「感想を書いてもらえませんか」が、いちばん効きます。`, 'nz|review', '口コミ'];
  if (!S.lv.hp && !S.flags.hpNew) return ['地図で気になった人は、次に院長の顔をさがします。でも、ページがまだありません。', 'nz|hp', 'ホームページ'];
  if (!S.pol.ms.line?.mode && !S.pol.ms.hagaki?.mode) return ['新しい人は来ています。次は、治ったあとも通ってもらう知らせです。', 'open|line', 'LINEへ'];
  if (S.lv.hp && !G.isTr(S, 'llmo') && w.ai < .5) return [`AIに${c}と聞くと、うちの名前が出るのは、100回のうち${Math.round(w.ai * 100)}回。ここが、まだ空いています。`, 'nz|llmo', 'AIの対策'];
  if (!Object.keys(G.LW).some(k => S.auth[k]?.on)) return ['AIは、医院のページだけを信じません。学会のような「外のサイト」に、同じ名前があるかも見ます。資格をとる道を、いまから始めませんか。', 'tab|me', '学会を見る'];
  if (!G.isTr(S, 'sns') && S.fol < 1500) return ['Instagramは、患者さんより先に、衛生士さんが見ています。求人にも効きますよ。', 'nz|sns', 'Instagram'];
  return ['いい形です。来月も、この調子でいきましょう。', '', ''];
}
/* 今月のページ：長澤メモ */
export function trMemo(S) {
  const h = S.hist, a = h.at(-1), b = h.at(-2); if (!S.cfg.nv || !a) return ''; const on = ['meo', 'review', 'llmo', 'sns'].filter(k => G.isTr(S, k)), N = next(S);
  const f = a.W.filter(w => w.f).map(w => ({ ...w, o: b?.W.find(x => x.k === w.k)?.map ?? w.map })).sort((x, y) => (y.o - y.map) - (x.o - x.map)), w = f[0], d = w ? w.o - w.map : 0;
  const top = !on.length ? '<p>「無料の診断だけでも、いつでもどうぞ」</p>' : w && G.isTr(S, 'meo') ? `<div class="rk2 ${d > 0 ? 'up' : ''}"><span>『${esc(G.wordName(S, w.k))}』の地図</span>${d ? `<b>${w.o}<i>番目</i></b><u></u>` : ''}<b class="n">${w.map}<i>番目</i></b></div><p>${d > 0 ? `先月より、${d}つ上がりました。${w.map <= 3 ? '3番目までに入ると、見られる回数が大きく変わります。' : ''}` : w.map === 1 ? '1番目を、守っています。' : d < 0 ? 'ほかの医院も、力を入れてきました。写真を足して、取りかえします。' : '先月と同じ順位です。来月、もう一段いきます。'}</p>` : '';
  return `${h2('長澤メモ', 'トリニアスのコンサルタント<i class="prl">PR</i>')}<div class="nzm">${PT('nz_' + (d > 0 || (w?.map === 1 && on.length) ? 2 : on.length ? 1 : 3))}<div class="bb">${top}<p>${esc(N[0])}</p><div class="f">${N[1] ? `<button class="sub" data-a="${N[1]}">${N[2]}</button>` : ''}<button class="lk" data-a="nzdiag">医院を診断する（無料）</button></div></div></div>`;
}
/* 名簿の点数と、ひとこと */
const LIV = { no: [0, '学会に入っていない'], kai: [12, '会員だけ。名簿には、まだのらない'], none: [30, '資格があるのに、申しこんでいない'], wait: [48, '申しこみずみ。もうすぐのる'], mae: [30, '前の勤め先のまま、のっている'], old: [42, '前の名前のまま、のっている'], on1: [78, '認定医として、のっている'], on2: [100, '専門医として、のっている'] };
export const liScore = S => Object.keys(G.LW).map(k => LIV[liState(S, k)]).sort((a, b) => b[0] - a[0])[0];
/* 医院の診断（いまの数字から、そのまま出す） */
export function trDiag(S) {
  const T3 = G.wordTable(S), w = T3.find(x => x.k === 'city'), rv = cl(Math.log10(1 + S.rev.n) / 2.6 * 70 + (S.rev.avg - 3) * 20 * (S.rev.n > 3), 0, 100), rep = Math.max(S.lv.line || 0, S.lv.hagaki || 0), li = liScore(S);
  const L = [['地図の対策', S.lv.meo, `『${G.wordName(S, 'city')}』で${w.map}番目`, 'meo'], ['口コミ', rv, S.rev.n >= 1 ? `★${S.rev.avg.toFixed(1)}・${n0(S.rev.n)}件` : 'まだない', 'review'], ['医院の名前', strength(G.nameFx(S)), w.m0 && w.m0 !== w.map ? `名前のぶんで ${w.m0}番目→${w.map}番目` : 'ふつう', 'name'], ['ホームページ', S.lv.hp, S.lv.hp ? (S.lv.hp < 35 ? '古くなっている' : '公開中') : 'まだない', 'hp'], ['検索（記事）', G.isTr(S, 'seo') ? Math.max(S.lv.seo, 60) : S.lv.seo, w.seo ? `検索で${w.seo}位` : '出てこない', 'seo'], ['AIの対策', S.lv.llmo, `100回のうち${Math.round(w.ai * 100)}回、名前が出る`, 'llmo'], ['学会の名簿', li[0], li[1], 'li'], ['Instagram', S.lv.sns, `見ている人 ${n0(S.fol)}人`, 'sns'], ['検診に通う仕掛け', rep, `検診に通う人 ${n0(S.fans)}人`, 'line']];
  const bad = [...L].sort((a, b) => a[1] - b[1]).find(x => x[3] !== 'li' || x[1] > 0) || L[0], go = { name: 'tab|shop', seo: 'open|seo', line: 'open|line', li: 'tab|me' };
  return `<div class="sh"><div class="dlg dg" role="dialog" aria-label="医院の診断"><div class="top">${PT('nz_3')}<div><small>コンサルタント 長澤（トリニアス）<i class="prl">PR</i></small><h2>${esc(G.nm(S))}の診断</h2><p>「いちばん先に手をつけるなら、<b>${bad[0]}</b>です。${bad[1] < 20 ? 'ほとんど、何も始まっていません。' : 'まだ、伸ばせます。'}」</p></div></div>
<ul class="dgl">${L.map(([t, v, s, k]) => `<li class="${k === bad[3] ? 'bad' : ''}"><b>${t}</b><i style="--w:${cl(v, 0, 100)}%"></i><em>${Math.round(v)}</em><span>${esc(s)}</span><button class="lk" data-a="${go[k] || 'nz|' + k}">${k === 'name' || k === 'li' ? '見る' : '手をうつ'}</button></li>`).join('')}</ul><p class="nt">点数は、いまの医院の数字から出した、ゲームの設定です。</p>
<div class="mk"><b>自分で勉強するなら「マケスク」</b><p>トリニアスがやっている、お店や医院の集客の記事サイトです。無料で読めます。<a href="https://media.meo-taisaku.com/llmo-shindan/" target="_blank" rel="sponsored nofollow noopener">本物のAI対策の診断（無料）</a></p></div><p class="mt16"><button class="go" data-a="close" data-f>とじる</button></p></div></div>`;
}
/* 集客のページ：マケスクで勉強する */
export function mkBox(S) {
  if (!S.cfg.nv) return ''; const on = S.pol.mk, w = Math.round(S.own.web * 100);
  return `${h2('自分でやる力をつける', `いまのネットの腕 ${w}`)}<div class="shopit ${on ? 'on' : ''}"><div><b>マケスクで勉強する</b><i class="prl">PR</i><br><span class="nz">お店や医院の集客の記事を、毎日ひとつ読む。トリニアスの無料のサイト（<a href="https://media.meo-taisaku.com/" target="_blank" rel="sponsored nofollow noopener">実物を見る</a>）。0円・体力 −2。自分でやる集客の腕が、少しずつ上がる。</span></div><button class="sub" data-a="pol|mk|${on ? 0 : 1}">${on ? 'やめる' : 'はじめる'}</button></div>`;
}
