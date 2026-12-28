// ジムの3D：人の部品の番号・骨の番号・色の番号（ほかの hito の部品が、みんなここを見る）
import { clamp } from './gym3d-num.js';
// 骨：-x がわ＝その人の右（L と書く）、+x がわ＝その人の左（R と書く）。前は +z、身長1.7m、足もとが原点
export const B = { pel: 0, che: 1, head: 2, uaL: 3, faL: 4, uaR: 5, faR: 6, thL: 7, shL: 8, thR: 9, shR: 10, itR: 11, wld: 12, itL: 13, elL: 14, elR: 15, knL: 16, knR: 17, sdL: 18, sdR: 19, hpL: 20, hpR: 21, ftL: 22, ftR: 23, hdL: 24, hdR: 25, spi: 26, grL: 27, grR: 28 };
export const NB = 29, TX = 96, META = 88;   // 1行＝1人の画素数。骨29本×3 ＋ 88:出方・大きさ・顔・灯り 89:うすさ・幽霊・くじ・消えかけ 90:足し光・汗・柄・よび 91〜94:色16個
// 色の番号：0肌 1髪 2上着 3ズボン 4くつ 5長いそで 6えり・そで口 7さし色 8手 9荷物・持ち物 10ひざ下 11短いそで 12髪のかげ 13首のタオル 14髪のすじ 15柄の色／ 16〜 決まった色
export const HS = 12, HL = 14;
export const PAL = { white: 16, steel: 17, dark: 18, sole: 19, paper: 20, lime: 21, rubber: 22, red: 23, blue: 24, yellow: 25, green: 26, wood: 27, scr: 28, grey: 29, lgrey: 30, brown: 31, orange: 32, water: 33, pink: 34, navy: 35 };
// 模様の番号（人の絵の重ね）：0〜19 顔、20〜 布と髪
export const LY = { none: 0, cloth: 1, hair: 2, face: 3, pat: 4, card: 5, knit: 6 };
export const LAY = { cloth: 24, hair: 25, card: 26, white: 27, knit: 28, pat0: 20, N: 32 };
const names = (...a) => Object.fromEntries(a.join(' ').split(' ').map((k, i) => [k, i + 1]));
// 部品：髪・服・持ち物
export const PT = names('head short crop side slick mash bob flip long wolf bun pony half braid kid twin old',
  'tee teef hoo jac polo ssl slv arm hnd fst legs shorts tra sock foot hood belt',
  'cap band hpn glass towl pack bag lany wrist card phone botl dbs clip tabl spr clo mop mat wch whis broom bucket tank',
  'bar pl25 pl20 pl15 pl10 pl5 kett medb icebx x0 x1 x2 x3 x4 x5 x6 x7 x8 x9 x10 x11 x12 x13 x14 x15');
export const HAIRS = ['short', 'crop', 'side', 'slick', 'mash', 'bob', 'flip', 'long', 'wolf', 'bun', 'pony', 'half', 'braid', 'kid', 'twin', 'old'];
export const HY = 1.612, HZ = .012;
export const yr = rows => rows.map(([x, y, z, a, b, p]) => [x, y, z, a, 0, 0, 0, 0, b, p]);
export const sm = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); };
