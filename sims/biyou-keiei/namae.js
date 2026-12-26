// 美容室の名前の力。地図・検索・AI・口づて・通りがかりへの効き目（数字はゲームの設定）。「◯◯美容室」という、ふつうの名前を0とする
import { cutName, memoOf, coreOf, zOf } from './namae-core.js';
const NT = '美容|びよう|へあ|めんず|かっと|ぱーま|さろん', ny = s => new RegExp(s, 'y');
const NDICT = [
  [ny('美容(?:室|院|所)|びよう(?:しつ|いん)|へあ ?さろん|hair ?salon|ぱーま(?:屋|や)(?:さん)?'), 't'],
  [ny('へあ(?:めいく|ー|りぞーと|でざいん|わーくす)?|hair(?: ?(?:make|design|works|room|resort))?|びゅーてぃー?(?:さろん)?|beauty(?: ?salon)?|かっと(?:はうす|るーむ|すたじお|屋)?|cut|ぱーま(?:はうす)?'), 'm'],
  [ny('さろん|salon|あとりえ|atelier|すたじお|studio|るーむ|room|はうす|house|でざいん|design'), 'k'],
  [ny("めんず|men'?s|男(?:の人|性)?(?:の|専門)?"), 's', 'mens'], [ny('縮毛矯正|すとれーと|くせ毛|くせっ毛'), 's', 'shuku'], [ny('髪質改善|とりーとめんと|つや髪|艶髪'), 's', 'kami'], [ny('白髪(?:染め|ぼかし)?|ぐれいへあ|gr[ae]y'), 's', 'gray'], [ny('へっど ?すぱ|すぱ|head ?spa|spa'), 's', 'spa'], [ny('まつ(?:げ|毛|えく)|あいらっしゅ|eye ?lash|lash'), 's', 'lash'], [ny('着付け?|きもの|着物|成人式'), 's', 'kimono'], [ny('(?:[0-9]+|千)円(?:かっと)?|安い|格安|激安|ぷちぷら'), 's', 'cheap'], [ny('きっず|こども|子ども|子供|親子|ふぁみりー'), 's', 'kids'], [ny('深夜|ないと|night|夜の|夜まで'), 's', 'night'],
  [ny('駅前|えきまえ|駅ちか|駅近|駅'), 'e'],
  // 美容室の名前には使えない・使わないほうがよい言葉（べつの免許の店、病院とまちがえる名前、根拠のない一番）
  [ny('理容(?:室|院|所|店)?|床屋(?:さん)?|とこや|ばーばー|barber|病院|医院|くりにっく|診療所|治療院?|治る|生える|大学|国立|県立|市立|no\\.? ?1|なんばーわん|日本一|世界一|地域一番?|最高|最安|絶対|必ず|無料|公認'), 'x'],
  [ny('おすすめ|お勧め|人気|近くの?|有名|評判|口こみ|上手(?:い|な)?|うまい|当日予約|話題'), 'a'],
];
export const SEGN = { p: '地名', P: '県の名前', e: '駅', t: '業種', m: '業種', k: '店の言葉', s: '得意なこと', a: '宣伝の言葉', x: '使えない言葉', o: 'よその街の名前', n: '呼び名' };
const NC = new Map(), ncl = (x, a, b) => x < a ? a : x > b ? b : x;
export function nameOf(name, mk) {
  const key = name + '|' + mk.code + '|' + mk.loc; if (NC.has(key)) return NC.get(key); if (NC.size > 400) NC.clear();
  const seg = cutName(name, mk, NDICT, NT), of = k => seg.filter(s => s[1] === k), pl = of('p').length ? 1 : of('P').length ? .5 : 0, st = of('e').length || seg.eki ? 1 : 0, eki = st && (mk.loc === 'ekimae' || mk.loc === 'bldg') ? 1 : 0, lie = st && !eki ? 1 : 0, sc = of('s').map(s => s[2]), ad = of('a').length, ng = of('x').map(s => s[0]), ot = of('o').length && !pl ? 1 : 0, tr = of('t').length ? 1 : of('m').length ? .85 : of('k').length ? .4 : 0;
  const core = coreOf(seg), all = seg.reduce((a, s) => a + [...s[0]].length, 0), M = memoOf(core, all - 1), n = seg.filter(s => !'nk'.includes(s[1])).length, stf = Math.max(0, ad + Math.max(0, n - 3)), z = zOf(ncl(M.m - ad * 5, 2, 98)), t0 = (tr - 1) * 7, P = pl * (.5 + .5 * tr), h = k => sc.includes(k) ? 1 : 0;
  // 専門の言葉だけの名前は、ふつうのカットの人が入りにくい（2つ以上なら、何でもやる店に見える）
  const L = [h('mens') * 6, h('spa') * 4, h('lash') * 6, h('shuku') * 3, h('kami') * 3, h('gray') * 4, h('kimono') * 4, h('cheap') * 2, h('kids') * 3].filter(Boolean), g = L.length > 1 ? Math.min(...L) : L[0] || 0, b = t0 - g - ot;
  const pt = { near: 3 * P + 1.2 * eki + b, city: 9 * P + eki + b - 2 * ot, rec: 7.5 * P + eki + b - 2 * ot + Math.min(1, ad) * 2 };
  for (const k of ['cheap', 'mens', 'gray', 'shuku', 'kami', 'spa', 'lash', 'night', 'kimono']) pt[k] = 4 * P + t0 + (h(k) ? 9 : k === 'shuku' && h('kami') || k === 'kami' && h('shuku') ? 4 : 0);
  const walk = (tr >= .85 ? 1 : tr ? .95 : .88) * (1 - .012 * g) * (M.hard.length ? .97 : 1) * (1 - ncl((all - 12) * .008, 0, .05)) * (1 - .012 * ad) * (lie ? .98 : 1);
  const R = { seg, core, all, pl, ot, tr, eki, lie, sc, ad, ng, stf, M, mm: ncl(M.m - ad * 5, 2, 98), tm: ncl(56 + (walk - 1) * 360, 4, 96), z, pt, g, seo: 2.5 * P + (tr >= .85 ? 0 : -1.5), ai: 3 * z + 1.2 * P - (core ? 0 : 3) - (tr >= .85 ? 0 : 2), ref: (1 + .16 * z) * (1 - .01 * g), churn: 1 - .05 * z, walk };
  NC.set(key, R); return R;
}
