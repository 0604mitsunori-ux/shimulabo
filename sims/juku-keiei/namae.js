// 塾の名前の力。地図・検索・AI・口づて・通りがかりへの効き目（数字はゲームの設定）。「◯◯塾」という、ふつうの名前を0とする
import { cutName, memoOf, coreOf, zOf } from './namae-core.js';
const NT = '塾|学習|個別|進学|教室|学院|すくーる|ぜみ|じゅく', ny = s => new RegExp(s, 'y');
const NDICT = [
  [ny('(?:個別(?:指導)?|総合|進学|学習|受験)?(?:塾|じゅく)|進学(?:教室|会|ぜみ)|学習教室|学院|予備校'), 't'],
  [ny('学習(?:室|会|館|舎)?|教室|すくーる|school|あかでみー|academy|ぜみ(?:なーる)?|zemi|学舎|学び舎|まなびや|すたでぃ(?:ー)?|study|勉強(?:部屋|室|会)?|寺子屋'), 'm'],
  [ny('らぼ|labo?|るーむ|room|はうす|house|くらぶ|club|べーす|base|めそっど|こーちんぐ|coaching|義塾'), 'k'],
  [ny('個別(?:指導|学習)?|(?:1|一)(?:対|:|たい)(?:1|2|一|二)|まんつーまん'), 's', 'kobe'], [ny('高校受験|高校入試|合格|進学'), 's', 'koko'], [ny('定期てすと(?:対策)?|てすと対策|内申(?:点)?'), 's', 'teiki'], [ny('中学受験|中受|中高一貫'), 's', 'chu'], [ny('大学受験|難関大|医学部'), 's', 'dai'],
  [ny('不登校|ふりーすくーる|居場所'), 's', 'futoko'], [ny('英語|英検|えいご|いんぐりっしゅ|english'), 's', 'eiken'], [ny('自習(?:室)?|自学|自立(?:学習)?'), 's', 'jishu'], [ny('安い|格安|激安|月謝半額'), 's', 'yasui'], [ny('小学生|こども|子ども|子供|きっず|kids'), 's', 'kids'], [ny('ぷろぐらみんぐ|ろぼっと'), 's', 'prog'], [ny('数学|算数|理数|理系'), 's', 'suu'],
  [ny('駅前|えきまえ|駅ちか|駅近|駅'), 'e'],
  // 塾の名前には使えない・使わないほうがよい言葉（学校とまちがえる名前、根拠のない約束）
  [ny('大学(?!受験)(?:院)?|高等学校|高校(?!受験|入試|生)|中学校|小学校|学校|国立|県立|市立|公立|文部科学省|公認|認可|no\\.? ?1|なんばーわん|日本一|世界一|地域一番?|最高|最安|絶対|必ず|確実|100[%％]|全員合格|合格保証|成績保証|無料'), 'x'],
  [ny('おすすめ|お勧め|人気|近くの?|有名|評判|口こみ|話題|成績あっぷ|成績up|点数あっぷ|よくわかる|当たる'), 'a'],
];
export const SEGN = { p: '地名', P: '県の名前', e: '駅', t: '業種', m: '業種', k: '塾らしい言葉', s: '得意なこと', a: '宣伝の言葉', x: '使えない言葉', o: 'よその街の名前', n: '呼び名' };
const NC = new Map(), ncl = (x, a, b) => x < a ? a : x > b ? b : x;
export function nameOf(name, mk) {
  const key = name + '|' + mk.code + '|' + mk.loc; if (NC.has(key)) return NC.get(key); if (NC.size > 400) NC.clear();
  const seg = cutName(name, mk, NDICT, NT), of = k => seg.filter(s => s[1] === k), pl = of('p').length ? 1 : of('P').length ? .5 : 0, st = of('e').length || seg.eki ? 1 : 0, eki = st && mk.loc === 'ekimae' ? 1 : 0, lie = st && !eki ? 1 : 0, sc = of('s').map(s => s[2]), ad = of('a').length, ng = of('x').map(s => s[0]), ot = of('o').length && !pl ? 1 : 0, tr = of('t').length ? 1 : of('m').length ? .85 : of('k').length || sc.length ? .4 : 0;
  const core = coreOf(seg), all = seg.reduce((a, s) => a + [...s[0]].length, 0), M = memoOf(core, all - 1), n = seg.filter(s => !'nk'.includes(s[1])).length, stf = Math.max(0, ad + Math.max(0, n - 3)), z = zOf(ncl(M.m - ad * 5, 2, 98)), t0 = (tr - 1) * 7, P = pl * (.5 + .5 * tr), h = k => sc.includes(k) ? 1 : 0;
  // 専門の言葉だけの名前は、ほかの子が入りにくい（2つ以上なら、何でも教える塾に見える）
  const L = [h('chu') * 6, h('dai') * 6, h('futoko') * 5, h('eiken') * 4, h('suu') * 3, h('prog') * 5, h('kids') * 4, h('koko') * 1.5, h('jishu') * 2, h('yasui') * 2].filter(Boolean), g = L.length > 1 ? Math.min(...L) : L[0] || 0, b = t0 - g - ot;
  const pt = { near: 3 * P + 1.2 * eki + b, city: 9 * P + eki + b - 2 * ot, rec: 7.5 * P + eki + b - 2 * ot + Math.min(1, ad) * 2 };
  for (const k of ['kobe', 'koko', 'teiki', 'chu', 'dai', 'futoko', 'eiken', 'jishu', 'yasui']) pt[k] = 4 * P + t0 + (h(k) ? 9 : k === 'dai' && h('koko') || k === 'teiki' && h('koko') ? 3 : 0);
  const walk = (tr >= .85 ? 1 : tr ? .95 : .87) * (1 - .012 * g) * (M.hard.length ? .97 : 1) * (1 - ncl((all - 12) * .008, 0, .05)) * (1 - .012 * ad) * (lie ? .98 : 1);
  const R = { seg, core, all, pl, ot, tr, eki, lie, sc, ad, ng, stf, M, mm: ncl(M.m - ad * 5, 2, 98), tm: ncl(56 + (walk - 1) * 360, 4, 96), z, pt, g, seo: 2.5 * P + (tr >= .85 ? 0 : -1.5), ai: 3 * z + 1.2 * P - (core ? 0 : 3) - (tr >= .85 ? 0 : 2), ref: (1 + .16 * z) * (1 - .01 * g), churn: 1 - .05 * z, walk };
  NC.set(key, R); return R;
}
