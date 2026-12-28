// ジムの名前の力。地図・検索・AI・人の話・続けやすさへの効き目（数字はゲームの設定）。「◯◯ジム」という、ふつうの名前を0とする
import { cutName, memoOf, coreOf, zOf } from './namae-core.js';
const NT = 'じむ|ふぃっとねす|すぽーつ|すたじお|くらぶ|とれーにんぐ|ぱーそなる|ぴらてぃす|道場|体操|運動|24', ny = s => new RegExp(s, 'y');
const NDICT = [
  [ny('(?:とれーにんぐ|すぽーつ|ふぃっとねす|ぼでぃめいく)?(?:じむ|gym)|(?:すぽーつ|ふぃっとねす|とれーにんぐ|健康)(?:くらぶ|club|すたじお|studio)?|fitness|きっくぼくしんぐ|体育館|運動(?:教室|どころ|場|部)|道場'), 't'],
  [ny('すたじお|studio|らぼ|lab|べーす|base|工房|こうぼう|はうす|house|の家|さろん|くらぶ|club|部屋|べや|小屋|ごや|倶楽部|同好会|広場|ひろば'), 'm'],
  [ny('筋肉|きんにく|まっちょ|だんべる|ばーべる|すくわっと|からだ|カラダ|体|姿勢|背中|せなか|ひざ|腹筋|ふっきん|力こぶ|ちからこぶ|汗|あせ|足腰|おなか|肩|せすじ|背筋'), 'k'],
  [ny('24(?:時間|h|じかん)?|24/7|365|深夜|無人'), 's', 'h24'], [ny('はじめて(?:の人)?|初心者|びぎなー|運動(?:が)?(?:苦手|にがて)|ゆるっ?と?|まいぺーす'), 's', 'hatsu'], [ny('女性(?:専用|限定|だけ)?|れでぃーす|女子|うーまん|lad(?:y|ies)|woman|women'), 's', 'josei'],
  [ny('ぱーそなる(?:とれーにんぐ)?|personal|個別|個室|まんつーまん|1対1|一対一'), 's', 'pers'], [ny('(?:ましん)?ぴらてぃす|pilates|よが|yoga'), 's', 'pila'], [ny('しにあ|60(?:歳|代)?(?:から)?|65歳?|介護予防|元気塾|いきいき'), 's', 'senior'],
  [ny('きっず|こども|子ども|子供|じゅにあ|体操(?:教室)?|kids|とび箱|さかあがり'), 's', 'kids'], [ny('ぱわー(?:らっく)?|power|すとろんぐ|strong|ばるく|bulk|重量|おもり|鉄|あいあん|iron'), 's', 'omo'],
  [ny('駅前|えきまえ|駅ちか|駅近|駅'), 'e'],
  // 店の名前には使えない・使わないほうがよい言葉（根拠のない一番、体がかならず変わるという約束、病院とまちがえる名前）
  [ny('国立|県立|市立|県営|市営|公営|政府|公認|認可|no\\.? ?1|なんばーわん|日本一|世界一|地域一番?|最高級?|最安|最強|絶対|必ず|確実|100[%％]|(?:病気が?)?治る|治療|治す|医療|病院|くりにっく|clinic|診療所?|整体|接骨院?|整骨院?|-?\\d+(?:kg|きろ|キロ)'), 'x'],
  [ny('おすすめ|お勧め|人気|近くの?|有名|評判|口こみ|話題|激安|格安|安い|無料|0円|やせる|痩せる|だいえっと|結果(?:が出る)?|本気'), 'a'],
];
export const SEGN = { p: '地名', P: '県の名前', e: '駅', t: '業種', m: '店らしい言葉', k: '体の言葉', s: 'だれの店か', a: '宣伝の言葉', x: '使えない言葉', o: 'よその街の名前', n: '呼び名' };
const NC = new Map(), ncl = (x, a, b) => x < a ? a : x > b ? b : x;
export function nameOf(name, mk) {
  const key = name + '|' + mk.code + '|' + mk.loc; if (NC.has(key)) return NC.get(key); if (NC.size > 400) NC.clear();
  const seg = cutName(name, mk, NDICT, NT), of = k => seg.filter(s => s[1] === k), pl = of('p').length ? 1 : of('P').length ? .5 : 0, st = of('e').length || seg.eki ? 1 : 0, eki = st && mk.loc === 'eki' ? 1 : 0, lie = st && !eki ? 1 : 0, sc = of('s').map(s => s[2]), ad = of('a').length, ng = of('x').map(s => s[0]), ot = of('o').length && !pl ? 1 : 0, tr = of('t').length ? 1 : of('m').length ? .86 : of('k').length || sc.length ? .62 : 0;
  const core = coreOf(seg), all = seg.reduce((a, s) => a + [...s[0]].length, 0), M = memoOf(core, all - 1), n = seg.filter(s => !'nk'.includes(s[1])).length, stf = Math.max(0, ad + Math.max(0, n - 3)), z = zOf(ncl(M.m - ad * 5, 2, 98)), t0 = (tr - 1) * 7, P = pl * (.5 + .5 * tr), h = k => sc.includes(k) ? 1 : 0;
  // だれの店かが決まった名前は、ほかの人が「わたしの店ではない」と思う
  const L = [h('josei') * 7, h('kids') * 5, h('senior') * 4.5, h('pila') * 4.5, h('omo') * 4, h('pers') * 3, h('h24') * .5, h('hatsu') * .5].filter(Boolean), g = L.length > 1 ? Math.min(...L) : L[0] || 0, b = t0 - g - ot, near = 3 * P + (eki ? 2.5 : 0);
  const pt = { gym: 9 * P + eki + b - 2 * ot + (of('t').some(s => /ジム|じむ|gym/i.test(s[0])) ? 1 : 0), near: near + b, osusume: 7 * P + b - 2 * ot + Math.min(1, ad) * 2 };
  for (const k of ['h24', 'hatsu', 'josei', 'pers', 'pila', 'senior', 'kids', 'omo', 'yasui']) pt[k] = 4 * P + t0 + (h(k) ? 9 : k === 'yasui' && ad ? 2 : 0);
  const walk = (tr >= .85 ? 1 : tr ? .95 : .85) * (1 - .012 * g) * (M.hard.length ? .97 : 1) * (1 - ncl((all - 12) * .008, 0, .05)) * (1 - .012 * ad) * (lie ? .98 : 1);
  const R = { seg, core, all, pl, ot, tr, eki, lie, sc, ad, ng, stf, M, mm: ncl(M.m - ad * 5, 2, 98), tm: ncl(56 + (walk - 1) * 360, 4, 96), z, pt, g, seo: 2.5 * P + (tr >= .85 ? 0 : -1.5), ai: 3 * z + 1.2 * P - (core ? 0 : 3) - (tr >= .85 ? 0 : 2), ref: (1 + .16 * z) * (1 - .01 * g), churn: 1 - .04 * z, walk };
  NC.set(key, R); return R;
}
