// 宿の名前の力。地図・検索・AI・人の話・もう一度来てもらうことへの効き目（数字はゲームの設定）。「◯◯旅館」という、ふつうの名前を0とする
import { cutName, memoOf, coreOf, zOf } from './namae-core.js';
const NT = '旅館|宿|温泉|ほてる|荘|館|湯|旅籠|民宿', ny = s => new RegExp(s, 'y');
const NDICT = [
  [ny('(?:温泉|湯の?|料理|観光|割烹)?旅館|(?:観光|温泉)?ほてる|hotel|旅籠|はたご|民宿|(?:御|お)?宿|(?:湯|温泉)宿|ryokan'), 't'],
  [ny('温泉郷|温泉|おんせん|onsen'), 'k', 'on'],
  [ny('別館|本館|山荘|荘|館|亭|閣|楼|苑|庵|inn|の里|りぞーと|resort|ゔぃら|villa'), 'm'],
  [ny('の湯|湯|離れ|隠れ|庭|露天|縁側|囲炉裏|炉端'), 'k'],
  [ny('露天風呂(?:付き?)?(?:客室)?|部屋風呂'), 's', 'roten'], [ny('こども|子ども|子供|子連れ|赤ちゃん|べびー|ふぁみりー|家族|きっず'), 's', 'kodomo'], [ny('わんこ|犬|いぬ|どっぐ|ぺっと|dog'), 's', 'inu'], [ny('おひとり(?:さま)?|ひとり旅|一人旅|ひとり|一人'), 's', 'hitori'],
  [ny('料理|美食|会席|懐石|おーべるじゅ|食|割烹'), 's', 'heya'], [ny('ばりあふりー|車(?:いす|椅子)|段差'), 's', 'barrier'], [ny('湯治|長逗留|連泊'), 's', 'toji'], [ny('日帰り|立ち?寄り'), 's', 'higa'], [ny('じゃぱん|japan|さむらい|ふじやま|zen'), 's', 'gai'],
  [ny('駅前|えきまえ|駅ちか|駅近|駅'), 'e'],
  // 宿の名前には使えない・使わないほうがよい言葉（根拠のない一番、体が治るという約束）
  [ny('国立|県営|市営|公営|政府|環境省|公認|認可|no\\.? ?1|なんばーわん|日本一|世界一|地域一番?|最高級?|最安|絶対|必ず|確実|100[%％]|(?:病気が?)?治る|治療|効能|若返り|万病'), 'x'],
  [ny('おすすめ|お勧め|人気|近くの?|有名|評判|口こみ|話題|絶景|名湯|秘湯|美肌|美人|激安|格安|安い'), 'a'],
];
export const SEGN = { p: '地名', P: '県の名前', e: '駅', t: '業種', m: '宿らしい言葉', k: '湯と景色の言葉', s: '得意なこと', a: '宣伝の言葉', x: '使えない言葉', o: 'よその街の名前', n: '呼び名' };
const NC = new Map(), ncl = (x, a, b) => x < a ? a : x > b ? b : x;
export function nameOf(name, mk) {
  const key = name + '|' + mk.code + '|' + mk.loc; if (NC.has(key)) return NC.get(key); if (NC.size > 400) NC.clear();
  const seg = cutName(name, mk, NDICT, NT), of = k => seg.filter(s => s[1] === k), pl = of('p').length ? 1 : of('P').length ? .5 : 0, st = of('e').length || seg.eki ? 1 : 0, eki = st && mk.loc === 'machi' ? 1 : 0, lie = st && !eki ? 1 : 0, sc = of('s').map(s => s[2]), ad = of('a').length, onw = seg.some(s => s[2] === 'on' || /温泉|おんせん|onsen/i.test(s[0]) && s[1] !== 'o' && s[1] !== 'p'), ng = of('x').map(s => s[0]), ot = of('o').length && !pl ? 1 : 0, tr = of('t').length ? 1 : of('m').length ? .92 : of('k').length || sc.length ? .55 : 0;
  if (onw && !mk.on) ng.push('温泉');                                                     // この街のお湯は、温泉ではない（わかし湯）
  const core = coreOf(seg), all = seg.reduce((a, s) => a + [...s[0]].length, 0), M = memoOf(core, all - 1), n = seg.filter(s => !'nk'.includes(s[1])).length, stf = Math.max(0, ad + Math.max(0, n - 3)), z = zOf(ncl(M.m - ad * 5, 2, 98)), t0 = (tr - 1) * 7, P = pl * (.5 + .5 * tr), h = k => sc.includes(k) ? 1 : 0;
  // 型の言葉だけの名前は、ほかのお客さんが「わたしの宿ではない」と思う
  const L = [h('inu') * 6, h('kodomo') * 5, h('hitori') * 5, h('barrier') * 4, h('toji') * 3, h('higa') * 5, h('gai') * 3, h('heya') * 1.5, h('roten') * 1.5].filter(Boolean), g = L.length > 1 ? Math.min(...L) : L[0] || 0, b = t0 - g - ot, on = onw && mk.on ? 1 : 0;
  const pt = { ryokan: 9 * P + eki + b - 2 * ot, onsen: 8 * P + 3 * on + eki + b - 2 * ot, osusume: 7 * P + b - 2 * ot + Math.min(1, ad) * 2 };
  for (const k of ['roten', 'kodomo', 'inu', 'hitori', 'heya', 'barrier', 'toji', 'gai', 'higa']) pt[k] = 4 * P + t0 + (h(k) ? 9 : k === 'gai' && /[a-z]{4}/i.test(name) ? 4 : k === 'higa' && on ? 2 : 0);
  const walk = (tr >= .85 ? 1 : tr ? .95 : .87) * (1 - .012 * g) * (M.hard.length ? .97 : 1) * (1 - ncl((all - 12) * .008, 0, .05)) * (1 - .012 * ad) * (lie ? .98 : 1);
  const R = { seg, core, all, pl, ot, tr, eki, lie, on, sc, ad, ng, stf, M, mm: ncl(M.m - ad * 5, 2, 98), tm: ncl(56 + (walk - 1) * 360, 4, 96), z, pt, g, seo: 2.5 * P + (tr >= .85 ? 0 : -1.5), ai: 3 * z + 1.2 * P - (core ? 0 : 3) - (tr >= .85 ? 0 : 2), ref: (1 + .16 * z) * (1 - .01 * g), churn: 1 + .06 * z, walk };
  NC.set(key, R); return R;
}
