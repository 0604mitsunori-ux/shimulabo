// 学会の名簿：だれでも見られるページに、医院の名前がのっているか。申しこみ・名前の直し・AIと信頼と牽制
import * as D from './data.js'; import * as G from './engine.js'; import { factCard } from './u2.js';
import { esc, n0, h2, last, ymN } from './u.js';
const F = { perio: ['歯周病', 'perio.jp/roster', 'https://www.perio.jp/roster/', '日本歯周病学会', '歯周病科'], imp: ['インプラント', '', 'https://www.shika-implant.org/certification/list/search/', '日本口腔インプラント学会', 'インプラント科'], ortho: ['矯正', '', 'https://www.jos.gr.jp/roster', '日本矯正歯科学会', '矯正歯科'], kids: ['小児歯科', '', 'https://www.jspd.or.jp/facility_search/', '日本小児歯科学会', '小児歯科'] };
/* いまの状態。no＝入っていない kai＝会員だけ none＝資格があるのに申しこんでいない wait＝手続き中 mae＝前の勤め先 old＝前の名前 on1＝認定医 on2＝専門医 */
export function liState(S, k) {
  const c = G.certOn(S, k), l = S.li?.[k], n = G.liName(S, k); if (!c) return S.pol.st[k] ? 'kai' : 'no';
  if (l?.at2 > S.m && l.nm2 === G.nm(S)) return 'wait'; return !n ? 'none' : n === '*' ? 'mae' : n !== G.nm(S) ? 'old' : c > 1 ? 'on2' : 'on1';
}
const left = (S, k) => Math.max(1, (S.li?.[k]?.at2 ?? S.m) - S.m), rest = (S, k) => Math.max(0, (S.cup?.[k] ?? S.m + 60) - S.m);
const ROW = {
  no: () => ['学会の名簿に、のっていない', 'のるのは、認定医になってから', ''], kai: () => ['まだ、名簿にはのらない', '会員だけでは、名前は出ない。認定医になると、申しこめる', ''],
  none: () => ['名簿に、あなたの名前がない', '資格をとっただけでは、のらない。自分で申しこむ', 'bad'], wait: (S, k) => [`申しこみずみ。あと${left(S, k)}か月でのる`, '学会の人が、書類をたしかめている', 'wait'],
  mae: () => ['名簿の医院の名前が、前の勤め先のまま', 'AIも患者さんも、この医院だと気づかない', 'bad'], old: () => ['名簿の医院の名前が、前の名前のまま', '同じ医院だと、気づかれにくい', 'bad'],
  on1: (S, k) => ['認定医として、名簿にのっている', `資格の更新まで ${ymN(rest(S, k))}`, 'ok'], on2: (S, k) => ['専門医として、名簿にのっている', `資格の更新まで ${ymN(rest(S, k))}`, 'ok'] };
/* 学会の札につく、名簿の1行 */
export function liRow(S, k) { if (!S.cfg.nv) return ''; const st = liState(S, k), [t, s, c] = ROW[st](S, k); return `<div class="mbr ${c}"><i></i><span><b>${t}</b><small>${s}</small></span><button class="sub" data-a="meibo|${k}">${c === 'bad' ? (st === 'none' ? '申しこむ' : '直してもらう') : '名簿を見る'}</button></div>`; }
/* 名簿のページに並ぶ、ほかの医院（作りもの） */
const FAR = ['かみあわせ峠歯科', '糸ようじ通り歯科医院', '入れ歯橋歯科', 'うがい川歯科クリニック', '歯みがき山歯科医院', 'おやしらず岬歯科医院', '歯ブラシ町デンタルオフィス', 'つめもの坂歯科'], FP = ['となりの市', '県の北', '県の南', '電車で40分'];
function rows(S, k) {
  const r = (...a) => G.rnd(S.seed, 'mb', k, ...a), L = [{ t: 2, n: `市民病院 ${F[k][4]}`, p: '県庁のある市' }], used = {};
  for (let i = 0; i < 2; i++) { let j = Math.floor(r(i) * FAR.length); while (used[j]) j = (j + 1) % FAR.length; used[j] = 1; L.push({ t: r('t', i) < .4 ? 2 : 1, n: FAR[j], p: FP[Math.floor(r('p', i) * FP.length)] }); }
  const rv = S.rv.filter(x => x.li && x.st === 'open' && x.foc.includes(G.LW[k])).slice(0, 3).map(x => ({ t: x.k === 'spec' ? 2 : 1, n: x.n, p: `あなたから${n0(x.d)}m`, rv: 1 })); return [L[0], L[1], ...rv, null, L[2]];
}
const page = (S, k, st) => { const c = Math.max(1, G.certOn(S, k)), T = ['', '認定医', '専門医'], me = { no: ['', 'ここに、あなたの医院の名前はない'], kai: ['', 'ここに、あなたの医院の名前はない'], none: ['', 'ここに、あなたの医院の名前はない'], wait: [T[c], esc(G.nm(S))], mae: [T[c], `大学病院 ${F[k][4]}`], old: [T[c], esc(G.liName(S, k))], on1: [T[1], esc(G.nm(S))], on2: [T[2], esc(G.nm(S))] }[st], nt = { none: '資格はあるのに、申しこんでいない', wait: `手続き中。あと${left(S, k)}か月`, mae: '前の勤め先のまま', old: `いまの名前は「${esc(G.nm(S))}」`, on1: 'あなたの医院', on2: 'あなたの医院' }[st] || '認定医になると、申しこめる';
  return `<div class="mbp"><div class="bw"><i></i><i></i><i></i><span>${D.STUDY[k].n} ＞ 専門医・認定医の名簿 ＞ ${esc(S.mk.pref)}</span></div><div class="tb"><div class="hd0"><span>種別</span><span>医院・病院の名前</span><span>場所</span></div>${rows(S, k).map(x => x ? `<div class="${x.rv ? 'rv' : ''}"><em class="t${x.t}">${T[x.t]}</em><b>${esc(x.n)}</b><small>${esc(x.p)}</small></div>` : `<div class="me ${st}">${me[0] ? `<em class="t${c}">${me[0]}</em>` : '<em></em>'}<b>${me[1]}</b><small>${nt}</small></div>`).join('')}</div></div>`; };
/* のると、何が変わるか（ゲームの計算と同じ式） */
export function liGain(S, k) {
  const li = { ...S.li }; delete li[k]; const c = Math.max(1, G.certOn(S, k)), T = { ...S, cert: { ...S.cert, [k]: c } }, on = { ...li, [k]: { nm: G.nm(S) } }, W = l => { const w = G.wordTable({ ...T, li: l }); return w.find(x => x.k === G.LW[k]) || w.find(x => x.k === 'rec') || w[0]; }, a = W(li), b = W(on), l0 = G.liTop({ ...T, li }), l1 = G.liTop({ ...T, li: on });
  return { name: G.wordName(S, b.k), a: Math.round(a.ai * 100), b: Math.round(b.ai * 100), ref: Math.round(9 * l1), job: Math.round(10 * l1), jh: Math.round(8 * c / (1 + .16 * c) + 5 * l1), sg: Math.round(30 * l1), nw: Math.round(18 * l1), l0, l1 };
}
const dots = (a, b) => `<div class="d100" role="img" aria-label="100回のうち、${a}回から${b}回へ">${Array.from({ length: 100 }, (_, i) => `<i class="${i < a ? 'a' : i < b ? 'b' : ''}"></i>`).join('')}</div>`;
export function meiboDlg(S, k, done) {
  const st = liState(S, k), g = liGain(S, k), can = ['none', 'mae', 'old'].includes(st), tr = G.isTr(S, 'llmo'), ch = last(S)?.ch.list || 0, on = st === 'on1' || st === 'on2';
  return `<div class="sh"><div class="dlg mbd" role="dialog" aria-label="学会の名簿"><h2>${D.STUDY[k].n}の名簿<small>だれでも見られるページ</small></h2>${page(S, k, st)}
${can ? `<div class="mba"><p>${st === 'none' ? '資格をとっただけでは、名簿にのりません。先生が自分で申しこみます。' : '医院の名前がちがうと、AIにも患者さんにも、あなたの医院だと伝わりません。'}</p><button class="go" data-a="li|${k}" data-f>${st === 'none' ? '名簿にのせてもらう' : 'いまの名前に直してもらう'}<small>${tr ? '長澤さんが、書類をぜんぶ用意してくれる。来月のる' : '書類を書く（体力 −1）。のるのは2か月後'}</small></button></div>` : done || st === 'wait' ? `<div class="mba ok"><b>${done ? '申しこみました。' : '手続き中です。'}</b><p>あと${left(S, k)}か月で、名簿に「${esc(G.nm(S))}」がのります。</p></div>` : ''}
<h2>${on ? 'のっているおかげで' : 'ここにのると'}<small>いまの医院の数字で計算</small></h2><div class="mb3"><div class="w"><h3>AIに選ばれやすくなる</h3><p>『${esc(g.name)}』と100回聞かれて、AIが医院の名前を出す回数</p><div class="ab">${dots(g.a, g.b)}<div><span>名簿なし<b>${g.a}<i>回</i></b></span><u></u><span class="n">名簿あり<b>${g.b}<i>回</i></b></span></div></div><p class="nt">地図・口コミ・ホームページがそろっている医院ほど、大きくふえます。</p></div>
<div><h3>信頼される</h3><ul><li><span>自費の相談が、まとまる</span><b>＋${g.jh}%</b></li><li><span>知り合い・先生からの紹介</span><b>＋${g.ref}%</b></li><li><span>衛生士・勤務医の応募</span><b>＋${g.job}%</b></li>${ch >= .5 ? `<li><span>先月、名簿を見て来た人</span><b>${n0(ch)}人</b></li>` : ''}</ul></div>
<div><h3>となりへの牽制</h3><ul><li><span>まわりの歯医者が、同じ専門で勝負をしかけてくる回数</span><b>−${g.sg}%</b></li><li><span>近くに、新しい歯医者ができる回数</span><b>−${g.nw}%</b></li></ul><p class="nt">「あそこには、名簿の先生がいる」と思わせる力です。</p></div></div>
${factCard('meibo_perio')}${factCard('ai_gyokai')}<p class="nt">効き目の大きさは、海外の専門家への調査を手がかりにした、ゲームの設定です。名簿の医院は、作りものです。本物の名簿も、だれでも見られます（<a href="${F[k][2]}" target="_blank" rel="noopener">${F[k][3]}</a>）。</p>
<p class="mt16"><button class="${can ? 'sub' : 'go'}" data-a="close"${can ? '' : ' data-f'}>とじる</button></p></div></div>`;
}
/* 学会の章のはじめに出す、まとめの札 */
export function liHead(S) {
  if (!S.cfg.nv) return ''; const L = Object.keys(G.LW).map(k => [k, liState(S, k)]), bad = L.find(x => ['none', 'mae', 'old'].includes(x[1])), on = L.filter(x => x[1][0] === 'o' && x[1] !== 'old');
  return `<div class="mbh ${bad ? 'bad' : on.length ? 'ok' : ''}"><b>${bad ? '名簿のもれがあります' : on.length ? `${on.length}つの学会の名簿に、のっています` : '資格をとったら、学会の名簿へ'}</b><p>${bad ? '資格があっても、名簿に正しい名前がないと、AIにも患者さんにも見つけてもらえません。' : 'AIは、医院のページの外にも同じ名前があるかを、手がかりにします。学会の名簿は、だれでも見られる、いちばん強い「外の証拠」です。'}</p></div>`;
}
/* 歯科医師会のページ（歯医者さがし） */
export const isiRow = S => { const l = S.li?.isikai; if (!S.cfg.nv || !S.pol.st.isikai || !l) return ''; const on = G.liOn(S, 'isikai'), w = l.at2 > S.m; return `<div class="mbr ${on === 1 ? 'ok' : 'wait'}"><i></i><span><b>${on === 1 ? '歯科医師会の「歯医者さがし」に、のっている' : w ? `「歯医者さがし」のページに、あと${l.at2 - S.m}か月で${l.nm ? '新しい名前がのる' : 'のる'}` : '「歯医者さがし」のページが、前の名前のまま'}</b></span></div>`; };
