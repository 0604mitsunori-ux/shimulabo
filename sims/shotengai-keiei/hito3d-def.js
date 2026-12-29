// 商店街の3D：人の部品の番号・骨の番号・色の番号（ほかの hito3d-* が、みんなここを見る）
import { clamp } from './hito3d-geo.js';
// 骨：-x がわ＝その人の右（L と書く）、+x がわ＝その人の左（R と書く）。前は +z、身長1.7m、足もとが原点
// wld＝そばに置く物（自転車・シルバーカー・棒）、w1・w2＝その前の車輪・うしろの車輪、tmL・tmR＝着物のたもと
export const B = { pel: 0, che: 1, head: 2, uaL: 3, faL: 4, uaR: 5, faR: 6, thL: 7, shL: 8, thR: 9, shR: 10, itR: 11, wld: 12, itL: 13, elL: 14, elR: 15, knL: 16, knR: 17, sdL: 18, sdR: 19, hpL: 20, hpR: 21, ftL: 22, ftR: 23, hdL: 24, hdR: 25, spi: 26, grL: 27, grR: 28, w1: 29, w2: 30, tmL: 31, tmR: 32 };
export const NB = 33, META = 99, TX = 112;   // 1行＝1人の画素数。骨33本×3 ＋ 99:出方・大きさ・まばたき・光 100:目・口・しわ・ほお 101:柄・柄の場所・まゆの高さ・まゆのかたむき 102〜108:色28個 109:足もと・くじ 110・111:予備
// 色の番号：0肌 1髪 2上着 3ズボン・スカート・着物のすそ 4くつ 5長いそで 6えり・そで口 7さし色（帯・ネクタイ・ひも） 8手 9荷物 10ひざ下 11短いそで 12髪のかげ 13首に巻く物 14髪のすじ 15柄の色 16前かけ 17中のシャツ 18ぼうし 19荷物2 20しるしの色 21しるしの番号 22前かけの柄（番号） 23前かけの柄の色 24ねこ 25まゆ・ひげ 26・27予備
export const HS = 12, HL = 14, NC = 28;
export const PAL = Object.fromEntries('white steel dark sole paper red blue yellow green wood scr grey lgrey brown orange water pink navy mint sora shu kin tou cream negi rubber beige baby plum olive'.split(' ').map((k, i) => [k, NC + i]));
// 上の決まった色の、あかるさのままの色（リニア）
export const PALC = { white: [.80, .80, .78], steel: [.58, .60, .62], dark: [.022, .023, .026], sole: [.72, .70, .66], paper: [.84, .82, .76], red: [.62, .045, .035], blue: [.030, .12, .40], yellow: [.86, .46, .03], green: [.045, .27, .10], wood: [.46, .27, .13], scr: [.35, .60, .90], grey: [.26, .27, .28], lgrey: [.54, .55, .56], brown: [.16, .085, .045], orange: [.80, .25, .04], water: [.28, .52, .62], pink: [.80, .38, .42], navy: [.022, .036, .085], mint: [.35, .63, .54], sora: [.028, .35, .55], shu: [.68, .060, .024], kin: [.72, .50, .14], tou: [.52, .33, .15], cream: [.86, .78, .58], negi: [.10, .36, .07], rubber: [.035, .040, .046], beige: [.60, .48, .34], baby: [.86, .60, .46], plum: [.20, .07, .15], olive: [.18, .20, .08] };
// 模様のはたらき：1 布の目 2 髪 3 顔 4 服の柄 5 しるし（前かけ・はっぴの印） 6 あみ目 7 前かけの柄
export const LY = { none: 0, cloth: 1, hair: 2, face: 3, pat: 4, mark: 5, knit: 6, pat2: 7 };
// 絵の重ね（256×256を32枚）：0〜4 目（1枚に3本の帯） 5〜7 口（1枚に4本） 8〜13 しわ・ほお 14〜25 服の柄 26 布の目 27 髪のすじ 28 無地 29 大きなしわ 30 あみ目 31 しるし（4×4）
export const LAY = { eye: 0, mouth: 5, siwa: 8, pat0: 14, cloth: 26, hair: 27, white: 28, fold: 29, knit: 30, mark: 31, N: 32 };
// 服の柄（1〜12）：横じま・たてじま・小花・格子・水玉・ひしがた・かすり・ギンガム・波（青海波）・杢・大きな花・太いしま
export const PATS = ['yoko', 'tate', 'hana', 'koshi', 'mizu', 'hisi', 'kasuri', 'ging', 'nami', 'moku', 'ohana', 'futo'], PAT = Object.fromEntries(PATS.map((k, i) => [k, i + 1]));
export const PSC = [0, 2.6, 3.2, 3.6, 2.2, 4.2, 2.6, 2.8, 5.0, 3.4, 2.2, 1.7, 2.0];   // 柄の細かさ（1mに何回くり返すか）
// しるし（屋号の印・4×4）：まる・やま・ひし・星・魚・肉・豆・花・湯・時計・本・鋏・かんむり・さんかく・松・祭
export const MARKS = ['maru', 'yama', 'hisi', 'hosi', 'uo', 'niku', 'mame', 'hana', 'yu', 'tokei', 'hon', 'hasami', 'kome', 'uroko', 'matu', 'maturi'], MARK = Object.fromEntries(MARKS.map((k, i) => [k, i]));
// 目（帯の番号）と口
export const EYE = { fMaru: 0, fKire: 1, fTare: 2, mMaru: 3, mKiri: 4, mTare: 5, oHoso: 6, oTare: 7, kid: 8, joyF: 9, joyM: 10, neru: 11, wide: 12, fNaga: 13, mIto: 14 };
export const MOUTH = { soft: 0, warau: 1, hanasu: 2, line: 3, komaru: 4, o: 5, niko: 6, oSoft: 7, kidA: 8, muh: 9, aku: 10, hanasu2: 11 };
export const SIWA = { non: 0, s40: 1, s60: 2, s70: 3, s80: 4, kid: 5 };
// 部品：髪・服・持ち物
const names = (...a) => Object.fromEntries(a.join(' ').split(' ').map((k, i) => [k, i + 1]));
export const PT = names('head short crop side slick mash bob flip long wolf bun pony half braid kid twin old perm bald mage fsho',
  'tee teef shi shif jac polo ssl slv arm hnd fst legs shorts zub sock foot',   // 体と洋服
  'eri card vest down coat coath suit tie gaku sera hood kappo haku happi hanten kimo suso haori sode sodem sodeu obi obio obif skirt skl pre mon',   // 上に着る物・着物・スカート
  'naga geta zori sand kutu mae apr gomu markm marka markb',
  'cap hat hunt sank kokk itam hachi knitc glass rog hige ago loupe',
  'towl scarf pack rand bag tote brief cam lany wrist',
  'kago rezi negi phone cupi koro tsue bou hisha oke hose broom chiri uchi hako kami fude obon fuku mike uwagi',   // 手に持つ物
  'silver babyc chari chkid wch dai neko x0 x1 x2 x3 x4 x5 x6 x7');
export const HAIRS = ['short', 'crop', 'side', 'slick', 'mash', 'bob', 'flip', 'long', 'wolf', 'bun', 'pony', 'half', 'braid', 'kid', 'twin', 'old', 'perm', 'bald', 'mage', 'fsho'];
export const HY = 1.612, HZ = .012;
export const yr = rows => rows.map(([x, y, z, a, b, p]) => [x, y, z, a, 0, 0, 0, 0, b, p]);
export const sm = (a, b, v) => { v = clamp((v - a) / (b - a)); return v * v * (3 - 2 * v); };
