// ラーメン店の名前の力。地図・検索・AI・口づて・通りがかりへの効き目（数字はゲームの設定）。「ラーメン ◯◯」という、ふつうの名前を0とする
import { cutName, memoOf, coreOf, zOf } from './namae-core.js';
import * as D from './data.js';
const NR = 'ら(?:ー|ぁ|あ|〜|~|-)*めん', NT = NR + '|中華|拉|つけ|油そば|めん|麺|そば|味噌|みそ|塩|しお|豚骨|とんこつ|醤油', ny = s => new RegExp(s, 'y');
const NDICT = [
  [ny(NR + '|拉[麺麵]|らうめん|らーめ(?=ず)|ramen|ra-men'), 't'],
  [ny('中華(?:そば|蕎麦)|支那そば|油そば|まぜそば|汁なし担[々担]麺|[担坦][々担坦]麺|たんたんめん|たんめん|ちゃんぽん|麺屋|麺処|麺家|麺や|麺匠|麺房|麺道|製麺所?|めん処|めんや|麺|麵|めん|中華(?!街)|飯店|(?:そば|蕎麦)(?!かす)'), 'm'],
  [ny('醤油|しょうゆ|しょう油|正油'), 'f', 'shoyu'], [ny('味噌|みそ(?=ら[ーぁあ〜~-]*めん|や|屋|処|の|専|$|\\s)'), 'f', 'miso'], [ny('豚骨|とんこつ'), 'f', 'tonkotsu'], [ny('塩(?=ら|そば|専|の|や|屋|処|$|\\s)|しお(?=ら[ーぁあ〜~-]*めん|そば|や|屋|処|専|$|\\s)'), 'f', 'shio'], [ny('つけ(?:麺|めん)'), 'f', 'tsuke'], [ny('大盛り?|でか盛り?|めが盛り?|特盛り?|山盛り?|がっつり|満腹'), 'f', 'gattsuri'],
  [ny('深夜|真夜中|夜中|夜[鳴泣な]き|24時間?|二十四時|朝まで|みっどないと|midnight'), 's', 'late'], [ny('子ども|こども|子供|きっず|親子|ふぁみりー|家族'), 's', 'family'], [ny('らんち|昼めし|昼ごはん|昼だけ|食堂|定食'), 's', 'lunch'], [ny('どらいぶいん|国道(?:沿い|ぞい)?|街道|ばいぱす|ろーどさいど|駐車場'), 's', 'parking'], [ny('おひとり(?:さま|様)?|お一人(?:さま|様)?|ひとり|一人|独り|かうんたー'), 's', 'solo'],
  [ny('駅前|えきまえ|駅ちか|駅近|駅'), 'e'],
  [ny('おすすめ|お勧め|人気|近く|最強|最高|日本一|世界一|地域一|no\\.? ?1|なんばーわん|激安|格安|安い|口こみ|行列|有名|話題|絶品|予約|無料|求人'), 'a'],
  [ny('札幌|さっぽろ'), 'g', 'miso'], [ny('博多|長浜|久留米|熊本|鹿児島|和歌山|徳島|横浜家系|家系'), 'g', 'tonkotsu'], [ny('旭川|喜多方|白河|佐野|高山|富山ぶらっく|尾道|燕三条|米沢|京都|東京'), 'g', 'shoyu'], [ny('函館'), 'g', 'shio'],
];
export const SEGN = { p: '地名', P: '県の名前', e: '駅', t: '業種', m: '業種', f: '味', s: '場面', a: '宣伝の言葉', g: 'ご当地の味', o: 'よその街の名前', n: '呼び名' };
const NC = new Map(), ncl = (x, a, b) => x < a ? a : x > b ? b : x;
export function nameOf(name, mk, menu) {
  const key = name + '|' + mk.code + '|' + menu + '|' + mk.loc; if (NC.has(key)) return NC.get(key); if (NC.size > 200) NC.clear();
  const seg = cutName(name, mk, NDICT, NT), of = k => seg.filter(s => s[1] === k), pl = of('p').length ? 1 : of('P').length ? .5 : 0, st = of('e').length || seg.eki ? 1 : 0, eki = st && mk.loc === 'ekimae' ? 1 : 0, lie = st && !eki ? 1 : 0, fl = of('f').map(s => s[2]), go = of('g').map(s => s[2]), sc = of('s').map(s => s[2]), ad = of('a').length, ot = of('o').length && !pl ? 1 : 0, tr = of('t').length ? 1 : of('m').length || fl.length ? .8 : 0;
  const core = coreOf(seg), all = seg.reduce((a, s) => a + [...s[0]].length, 0), M = memoOf(core, all), n = seg.filter(s => s[1] !== 'n').length, stf = Math.max(0, ad + Math.max(0, n - 3)), z = zOf(ncl(M.m - ad * 5, 2, 98)), t0 = (tr - 1) * 6, P = pl * (.5 + .5 * tr), fm = fl.includes(menu), fx = fl.length && !fm, gm = go.includes(menu), gx = go.length && !gm, h = (k, v) => sc.includes(k) ? v : 0;
  // 検索の言葉ごとに、名前がどれだけ当てはまるか（地図の点に足す）
  const pt = { near: 4 * P + 1.5 * eki + t0 - ot, city: 11 * P + eki + t0 - 3 * ot, osusume: 9 * P + eki + t0 - 3 * ot + Math.min(1, ad) * 2, type: 7 * P + (fm ? 10 : fx ? -5 : 0) + (gm ? 4 : gx ? -3 : 0) + t0 * .6, lunch: 5 * P + h('lunch', 8) + t0 * .3, late: 5 * P + h('late', 10) + t0 * .6, family: 5 * P + h('family', 10) + t0 * .6, parking: 5 * P + h('parking', 8) + t0 * .6, solo: 5 * P + h('solo', 10) + t0 * .3 };
  const walk = (tr ? 1 : .93) * (gm ? 1.02 : 1) * (M.hard.length ? .97 : 1) * (1 - ncl((all - 10) * .008, 0, .05)) * (1 - .012 * ad) * (lie ? .98 : 1);
  const R = { seg, core, all, pl, ot, tr, eki, lie, fl, fm, fx, go, gm, gx, sc, ad, stf, M, mm: ncl(M.m - ad * 5, 2, 98), tm: ncl(56 + (walk - 1) * 420, 4, 96), z, pt, seo: 3 * P + (tr ? 0 : -1.5) + (fm ? 1 : 0), ai: 3 * z + 1.2 * P - (core ? 0 : 3) - (tr ? 0 : 2), ref: 1 + .2 * z, sns: 1 + .12 * z + (M.hard.length ? .12 : 0), churn: 1 - .035 * z, walk };
  NC.set(key, R); return R;
}
