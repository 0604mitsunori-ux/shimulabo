// 医院の名前の力。地図・検索・AI・口づて・通りがかりへの効き目（数字はゲームの設定）。「◯◯歯科」という、ふつうの名前を0とする
import { cutName, memoOf, coreOf, zOf } from './namae-core.js';
const NT = '歯|でんた|こども|子ども|小児|きっず|矯正|ふぁみり|いんぷら|くりに', ny = s => new RegExp(s, 'y');
const NDICT = [
  [ny('歯医者(?:さん)?|歯科(?:医院|くりにっく|診療所|おふぃす|室)?(?!医師会)'), 't'],
  [ny('でんたる(?:くりにっく|おふぃす|けあ|はうす|さろん|るーむ|らぼ)?|dental ?(?:clinic|office|care)?'), 'm'], [ny('くりにっく|clinic|医院|診療所|おふぃす'), 'k'],
  [ny('こども|子ども|子供|きっず|小児(?:歯科)?'), 's', 'kids'], [ny('ふぁみりー|家族|親子'), 's', 'fam'], [ny('矯正(?:歯科)?|歯(?:並び|ならび)'), 's', 'ortho'], [ny('いんぷらんと'), 's', 'imp'], [ny('ほわいと(?:にんぐ)?'), 's', 'white'], [ny('審美(?:歯科)?|せらみっく'), 's', 'cera'], [ny('予防(?:歯科)?|くりーにんぐ'), 's', 'clean'], [ny('夜間|ないと|夜の|24時間?'), 's', 'night'], [ny('訪問(?:歯科)?|おうち'), 's', 'visit'],
  [ny('駅前|えきまえ|駅ちか|駅近|駅'), 'e'],
  // 医療法と医療広告のきまりで、医院の名前には使えない言葉
  [ny('(?:歯科)?病院|大学|国立|県立|都立|府立|市立|日本赤十字|せんたー|no\\.? ?1|なんばーわん|日本一|世界一|地域一番?|最高|最良|最先端|最新|名医|無痛|痛くない|絶対|必ず|完治|安全|激安|格安|安い|無料|きゃんぺーん'), 'x'],
  [ny('おすすめ|お勧め|人気|近くの?|有名|評判|口こみ|安心|やさしい'), 'a'],
];
export const SEGN = { p: '地名', P: '県の名前', e: '駅', t: '業種', m: '業種', k: '医院の言葉', s: '得意なこと', a: '宣伝の言葉', x: '使えない言葉', o: 'よその街の名前', n: '呼び名' };
const NC = new Map(), ncl = (x, a, b) => x < a ? a : x > b ? b : x;
export function nameOf(name, mk) {
  const key = name + '|' + mk.code + '|' + mk.loc; if (NC.has(key)) return NC.get(key); if (NC.size > 400) NC.clear();
  const seg = cutName(name, mk, NDICT, NT), of = k => seg.filter(s => s[1] === k), pl = of('p').length ? 1 : of('P').length ? .5 : 0, st = of('e').length || seg.eki ? 1 : 0, eki = st && (mk.loc === 'ekimae' || mk.loc === 'bldg') ? 1 : 0, lie = st && !eki ? 1 : 0, sc = of('s').map(s => s[2]), ad = of('a').length, ng = of('x').map(s => s[0]), ot = of('o').length && !pl ? 1 : 0, tr = of('t').length || seg.some(s => s[1] === 's' && /歯科/.test(s[0])) ? 1 : of('m').length ? .85 : of('k').length ? .3 : 0;
  const core = coreOf(seg), all = seg.reduce((a, s) => a + [...s[0]].length, 0), M = memoOf(core, all - 1), n = seg.filter(s => !'nk'.includes(s[1])).length, stf = Math.max(0, ad + Math.max(0, n - 3)), z = zOf(ncl(M.m - ad * 5, 2, 98)), t0 = (tr - 1) * 7, P = pl * (.5 + .5 * tr), h = k => sc.includes(k) ? 1 : 0;
  // 専門の言葉だけの名前は、ふつうの虫歯の人が入りにくい（2つ以上なら、何でも診る医院に見える）
  const L = [h('ortho') * 5, h('imp') * 4, (h('white') || h('cera')) * 4, h('kids') * 2, h('visit') * 4].filter(Boolean), g = (L.length > 1 ? Math.min(...L) : L[0] || 0) * (h('fam') ? .5 : 1), b = t0 - g - ot;
  const pt = { near: 3 * P + 1.2 * eki + b, city: 9 * P + eki + b - 2 * ot, rec: 7.5 * P + eki + b - 2 * ot + Math.min(1, ad) * 2, pain: 3.5 * P + b, clean: 3.5 * P + b + h('clean') * (9 + g), kids: 4 * P + t0 + (h('kids') ? 9 : h('fam') ? 5 : -g), night: 3.5 * P + b + h('night') * 9 };
  for (const k of ['white', 'cera', 'imp', 'ortho', 'visit']) pt[k] = 4 * P + t0 + (h(k) ? 9 : k === 'cera' && h('white') || k === 'white' && h('cera') ? 4 : 0);
  const walk = (tr >= .85 ? 1 : .88) * (1 - .015 * g) * (M.hard.length ? .97 : 1) * (1 - ncl((all - 12) * .008, 0, .05)) * (1 - .012 * ad) * (lie ? .98 : 1);
  const R = { seg, core, all, pl, ot, tr, eki, lie, sc, ad, ng, stf, M, mm: ncl(M.m - ad * 5, 2, 98), tm: ncl(56 + (walk - 1) * 360, 4, 96), z, pt, g, seo: 2.5 * P + (tr >= .85 ? 0 : -1.5), ai: 3 * z + 1.2 * P - (core ? 0 : 3) - (tr >= .85 ? 0 : 2), ref: (1 + .16 * z) * (1 - .012 * g), churn: 1 - .05 * z, walk, kid: h('kids') ? 1.12 : h('fam') ? 1.05 : g ? .94 : 1 };
  NC.set(key, R); return R;
}
