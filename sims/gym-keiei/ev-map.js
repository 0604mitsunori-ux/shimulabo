// 出来事の、音・3Dの場面・数字カードの表（ev1〜ev5 の228個）。使うのは ui.js の events() と evFact()。点検＝evmapck.mjs
// 1つの行＝[音, 場面, 寄る所, 3Dに足す物, 合図]。音は sfx.js の名前。合図が見えるのは、ジムの中だけ
//   gym＝all run rack front mado mirror ghost（studio は、教室の部屋を作っていない店だと、ただの壁になる。mirror は、鏡とダンベルの棚とマット）
//   bar＝all men lamp と、重りの名前（lines.js の PLATE。その重りが無い月は、全体がうつる）　michi＝all と、門の番号 0〜5（1週間 1か月 3か月 半年 1年 3年。時間はいつも朝）
//   rokka＝all と、中身 shoes note towel photo medal letter kara（中身を書くと、0107番の扉がひらく。b1〜b10 だけで使う）　town＝all me
const N0 = { hatsu: 0, omo: 0, kaisha: 0, josei: 0, senior: 0, gaku: 0, kodomo: 0 }, S0 = { sensei: 0, uke: 0, souji: 0 };
/* いる人を、この人数だけにする（書かない種類は0人） */
const dake = o => ({ ...N0, ...o });
/* 朝の常連さん。10時に開ける店は、夜明けの人数が計算に無いので、朝の場面では、いつも人数を書く */
const ASA = dake({ kaisha: 1, josei: 1, senior: 3 });
/* 開ける前・閉めたあと。あなた1人 */
const KARA = { now: N0, staff: S0, far: 0, wait: 0 };
/* 旗を1つだけ立てる。前の出来事の旗は、下ろす（工事のコーンだけは、本当の工事のまま） */
const hata = k => ({ narabi: false, teiden: false, atsui: false, souji: false, kaigara: false, shimau: false, zenin: false, [k]: true });
/* 街：見せ方と時間 */
const mati = (view, time, o) => ({ view, time, ...o });

const T = {
  /* ── 会員番号0107と、大きな節目（ev1） ── */
  b1: ['quiet', 'rokka', 'all', { time: 'yoru' }], b2: ['locker', 'rokka', 'shoes', { time: 'hiru' }], b3: ['heart', 'gym', 'mirror', { time: 'hiru' }], b4: ['pen', 'rokka', 'kara', { time: 'hiru' }], b5: ['fade', 'rokka', 'all', { time: 'yoru' }],
  b6: ['pen', 'gym', 'ghost', { time: 'yoru' }], b7: ['paper', 'rokka', 'note', { time: 'yoru' }], b8: ['pen', 'michi', 'all'], b9: ['iron', 'gym', 'mirror', { time: 'yu' }], b10: ['heart', 'rokka', 'note', { time: 'yu' }],
  hajime: ['light', 'gym', 'all', { time: 'asa', now: N0, far: 0, wait: 0 }],
  kigen: ['bad', 'bar', 'hensai'],
  okosuna: ['quiet', 'rokka', 'all', { time: 'yu' }],
  hachi: ['paper', 'michi', 1],
  kyuryo: ['quiet', 'gym', 'mirror', { time: 'yoru', ...KARA, staff: { sensei: 1, uke: 0, souji: 0 } }], // 鏡に、2人だけ
  kazoku: ['quiet', 'bar', 'sonota'],
  kinen: ['lamp', 'gym', 'mirror', { time: 'yoru' }, 'star'],
  zennin: ['steps', 'gym', 'front', { time: 'hiru', flags: hata('narabi') }, 'wake'],
  meisai: ['fade', 'rokka', 'all', { time: 'yoru' }],
  kado: ['buzz', 'rokka', 'all', { time: 'hiru' }],
  yametai: ['phone', 'gym', 'front', { time: 'hiru' }, 'phone'],
  hoshi1: ['bad', 'town', 'me', mati('map', 'yoru')],
  zero: ['good', 'gym', 'mirror', { time: 'yoru' }, 'star'],
  kuro3: ['wake', 'gym', 'front', { time: 'yu' }, 'in'],
  undou: ['quiet', 'gym', 'mirror', { time: 'asa', ...KARA, tired: .8 }],
  lease: ['paper', 'bar', 'machine'],
  oya: ['knock', 'bar', 'yachin'],
  kaitori: ['steps', 'town', 'me', mati('ring', 'hiru')],
  two1: ['coin', 'town', 'me', mati('map', 'hiru')],
  two2: ['steps', 'town', 'all', mati('map', 'yu')],
  hagaki: ['pen', 'town', 'all', mati('ring', 'yu')],
  saigo1: ['paper', 'rokka', 'all', { time: 'yoru' }],
  saigo2: ['quiet', 'gym', 'front', { time: 'yoru', ...KARA }],

  /* ── 働く人・けがと体調（ev2） ── */
  h_kyujin: ['phone', 'gym', 'front', { time: 'hiru' }, 'phone'],
  h_jimu: ['knock', 'gym', 'rack', { time: 'hiru' }],
  h_itaku: ['paper', 'bar', 'jinken'],
  h_shiharai: ['pen', 'bar', 'jinken'],
  h_meishi: ['paper', 'town', 'all', mati('people', 'yu')], // 司会も、カレー屋も、この街の仕事
  h_test: ['pen', 'gym', 'front', { time: 'yu', staff: { uke: 0 } }], // 受付が、いない
  h_saitei: ['tap', 'bar', 'jinken'],
  h_sasoi: ['steps', 'town', 'all', mati('ring', 'hiru')],
  h_kaeri: ['wake', 'gym', 'front', { time: 'yu' }, 'in'],
  h_dokuritsu: ['quiet', 'town', 'me', mati('ring', 'yoru')], // 場所は、ここから歩いて行ける
  h_tabidachi: ['paper', 'rokka', 'all', { time: 'yu' }],
  h_hanaya: ['steps', 'town', 'all', mati('people', 'hiru')],
  h_modoru: ['knock', 'gym', 'front', { time: 'hiru' }],
  h_shinjin: ['phone', 'gym', 'front', { time: 'asa', now: ASA }, 'phone'],
  h_chigau: ['steps', 'gym', 'mirror', { time: 'asa', now: dake({ senior: 3 }) }],
  h_shikaku: ['paper', 'michi', 3], // 言い出すまでに、半年
  h_ato1: ['lift', 'gym', 'rack', { time: 'yoru' }],
  h_piza: ['pen', 'gym', 'all', { time: 'yu' }],
  h_chichi: ['steps', 'gym', 'all', { time: 'hiru' }, 'in'],
  h_yoso: ['steps', 'town', 'all', mati('people', 'hiru')],
  h_ninki: ['pen', 'gym', 'rack', { time: 'hiru' }], // 1対1で、教えている所
  h_kaete: ['quiet', 'gym', 'front', { time: 'yu' }],
  h_koe: ['whistle', 'gym', 'all', { time: 'hiru' }],
  h_orei: ['heart', 'michi', 'all'], // 駅の階段を、休まずにのぼれた
  h_papa: ['heart', 'gym', 'all', { time: 'yu' }, 'star'],
  h_atatame: ['lamp', 'gym', 'front', { time: 'yoru' }],
  h_pudding: ['paper', 'gym', 'front', { time: 'hiru' }],
  h_nippo: ['pen', 'gym', 'mado', { time: 'hiru', wx: 'ame' }],
  h_suzuki: ['phone', 'rokka', 'all', { time: 'hiru' }],
  h_mata: ['steps', 'gym', 'front', { time: 'yoru' }, 'out'],
  h_tadaima: ['steps', 'gym', 'front', { time: 'yu' }, 'in'],
  h_teinen: ['paper', 'gym', 'front', { time: 'asa', now: ASA }],
  h_sotsugyo: ['heart', 'michi', 'all'],
  h_yameru: ['tap', 'gym', 'front', { time: 'yoru' }, 'out'],
  h_gyaku: ['quiet', 'bar', 'jinken'],
  h_concert: ['paper', 'gym', 'front', { time: 'hiru', staff: S0 }],
  h_tshirt: ['paper', 'gym', 'mirror', { time: 'hiru' }],
  h_rusuban: ['pen', 'gym', 'front', { time: 'yoru', tired: .9 }],
  h_gikkuri: ['bad', 'gym', 'front', { time: 'asa', now: N0, far: 0, wait: 0, tired: 1 }],
  h_muri: ['lift', 'gym', 'rack', { time: 'yoru' }],
  h_koshi: ['drop', 'gym', 'rack', { time: 'yu' }],
  h_hoken: ['pen', 'bar', 'sonota'],
  h_aed: ['quiet', 'gym', 'front', { time: 'hiru' }],
  h_kunren: ['whistle', 'gym', 'all', { time: 'hiru' }],
  h_taoreta: ['bad', 'gym', 'front', { time: 'yoru' }],
  h_kansha: ['good', 'gym', 'front', { time: 'hiru' }, 'star'],
  h_tsumazuki: ['stop', 'gym', 'run', { time: 'yoru' }],
  h_bar: ['iron', 'gym', 'rack', { time: 'yoru', now: dake({ omo: 1 }), far: 0, wait: 0 }], // しめる10分前。奥に、1人だけ
  h_mizu: ['quiet', 'gym', 'mado', { time: 'hiru', wx: 'hare' }],
  h_ketsuatsu: ['steps', 'michi', 0],
  h_akachan: ['heart', 'gym', 'mado', { time: 'hiru' }],
  h_akachan2: ['belt', 'gym', 'run', { time: 'hiru' }],

  /* ── フロアの困りごと・季節・常連さん（ev3） ── */
  a_sumaho: ['tap', 'gym', 'all', { time: 'yoru', wait: 3 }],
  a_getsuyo: ['iron', 'gym', 'rack', { time: 'yoru', wait: 5 }],
  a_gonda1: ['lift', 'gym', 'rack', { time: 'yu' }],
  a_satsuei: ['lamp', 'gym', 'mirror', { time: 'yoru' }],
  a_doshin: ['drop', 'gym', 'rack', { time: 'yoru' }],
  a_atsui: ['paper', 'gym', 'all', { time: 'hiru' }],
  a_bgm: ['paper', 'gym', 'all', { time: 'yu' }],
  a_ase: ['quiet', 'gym', 'all', { time: 'hiru', dirt: .6 }],
  a_nioi: ['quiet', 'gym', 'run', { time: 'yoru' }], // となりの人
  a_kashi: ['lamp', 'gym', 'front', { time: 'yu' }, 'in'],
  a_ushiro: ['lamp', 'gym', 'front', { time: 'yoru' }, 'in'],
  a_saifu: ['bad', 'rokka', 'all', { time: 'yoru' }], // かぎの無い、荷物だな
  a_irezumi: ['phone', 'gym', 'front', { time: 'hiru' }, 'phone'],
  a_koekake: ['quiet', 'town', 'me', mati('people', 'yoru')], // 1人で帰る、夜の道
  a_kaidan: ['steps', 'town', 'me', mati('people', 'hiru')],
  a_tonari: ['belt', 'gym', 'run', { time: 'yoru' }, 'fade'],
  a_yuzuri: ['quiet', 'gym', 'rack', { time: 'yoru' }],
  a_shaker: ['stamp', 'gym', 'all', { time: 'yu', dirt: .5 }],
  a_taoru: ['locker', 'rokka', 'all', { time: 'yu' }],
  a_kataho: ['iron', 'gym', 'mirror', { time: 'yu' }],
  a_kane: ['bell', 'gym', 'front', { time: 'hiru', equip: { bell: true } }, 'bell'],
  a_kekkon: ['heart', 'gym', 'rack', { time: 'yoru' }, 'star'],
  a_kengaku: ['steps', 'gym', 'run', { time: 'hiru' }], // マシンの説明を聞く
  a_imo: ['good', 'gym', 'front', { time: 'asa', now: ASA }],
  a_tsubame: ['wake', 'town', 'me', mati('people', 'asa')],
  a_mikoshi: ['whistle', 'town', 'all', mati('people', 'yu')],
  a_wasure: ['locker', 'rokka', 'all', { time: 'hiru' }],
  a_ichigatsu: ['steps', 'gym', 'front', { time: 'hiru', flags: hata('narabi') }],
  a_nigatsu: ['fade', 'michi', 1],
  a_ame: ['quiet', 'gym', 'mado', { time: 'asa', wx: 'ame', now: dake({ senior: 3 }) }],
  a_natsu: ['steps', 'michi', 0],
  a_tanabata: ['bell', 'gym', 'front', { time: 'yu' }, 'star'],
  a_obon: ['quiet', 'gym', 'run', { time: 'hiru', wx: 'hare', flags: hata('kaigara') }],
  a_undokai: ['whistle', 'michi', 'all'],
  a_kenshin: ['steps', 'michi', 1],
  a_osoji: ['coin', 'gym', 'run', { time: 'hiru', flags: hata('souji') }],
  a_omisoka: ['bell', 'gym', 'all', { time: 'yoru', now: dake({ omo: 3, kaisha: 3, josei: 2, senior: 1, gaku: 2 }) }, 'bell'], // のこっていた11人
  a_gonda2: ['knock', 'town', 'me', mati('people', 'asa')], // あける30分前の、シャッターの前
  a_gonda3: ['plate', 'gym', 'rack', { time: 'hiru', now: dake({ omo: 1 }), far: 0, wait: 0 }], // だれも見ていない時間
  a_san1: ['belt', 'gym', 'mado', { time: 'asa', now: dake({ senior: 3 }), wait: 2 }],
  a_san2: ['quiet', 'gym', 'mado', { time: 'asa', now: dake({ senior: 2 }) }],
  a_san3: ['steps', 'gym', 'all', { time: 'asa', now: dake({ senior: 8 }) }],
  a_fuji1: ['steps', 'michi', 5],
  a_fuji2: ['steps', 'town', 'me', mati('people', 'hiru')],
  a_fuji3: ['lamp', 'bar', 'lamp'], // 力くらべの大会の、判定の灯り
  a_fuji4: ['steps', 'gym', 'front', { time: 'hiru' }, 'in'],
  a_haya1: ['steps', 'gym', 'front', { time: 'yoru' }, 'in'],
  a_haya2: ['phone', 'gym', 'run', { time: 'yu' }, 'phone'],
  a_haya3: ['good', 'gym', 'front', { time: 'yu' }, 'in'],
  a_oka1: ['tap', 'gym', 'rack', { time: 'yu' }],
  a_oni: ['steps', 'gym', 'all', { time: 'yu', equip: { kids: true }, staff: { sensei: 1 }, now: dake({ kaisha: 2, josei: 2, kodomo: 5 }) }], // 豆まきに来た、近所の子
  a_oka2: ['lift', 'bar', 'men'],
  a_oka3: ['quiet', 'gym', 'mirror', { time: 'asa', now: dake({ senior: 5, omo: 1 }) }],
  a_nogu1: ['pin', 'gym', 'mirror', { time: 'yoru' }],
  a_nogu3: ['heart', 'gym', 'mirror', { time: 'yu' }],
  a_mana1: ['pen', 'gym', 'mado', { time: 'yu' }],
  a_mana2: ['quiet', 'gym', 'mirror', { time: 'hiru' }],
  a_mana3: ['heart', 'gym', 'mirror', { time: 'yu' }],

  /* ── お金と契約・こわれる物・天気・街の人（ev4） ── */
  s_denki: ['paper', 'bar', 'konetsu'],
  s_vat: ['paper', 'bar', 'zei'],
  s_futsuka: ['coin', 'bar', 'jinken'],
  s_hojo: ['paper', 'bar', 'machine'],
  s_hojo2: ['paper', 'gym', 'all', { time: 'asa', now: N0, far: 0, wait: 0 }], // 通った時も、落ちた時もある。あける前の、だれもいないフロア
  s_ochinai: ['buzz', 'gym', 'run', { time: 'yu' }],
  s_yameta: ['phone', 'rokka', 'all', { time: 'hiru' }], // 名簿に、まだ残っている
  s_kaisu: ['paper', 'gym', 'front', { time: 'hiru' }],
  s_course: ['quiet', 'bar', 'all'],
  s_yomu: ['pen', 'gym', 'front', { time: 'hiru', flags: hata('narabi') }],
  s_chirashi: ['pen', 'bar', 'koukoku'],
  s_orei: ['tap', 'gym', 'front', { time: 'yu' }],
  s_juhachi: ['pen', 'gym', 'front', { time: 'yu' }],
  s_atesaki: ['bad', 'rokka', 'all', { time: 'yoru' }], // 全員の宛先が、見えている
  s_protein: ['coin', 'bar', 'sonota'],
  s_maebarai: ['coin', 'bar', 'all'],
  s_bank1: ['steps', 'gym', 'all', { time: 'hiru', now: dake({ senior: 2, josei: 1 }) }],
  s_bank2: ['locker', 'rokka', 'all', { time: 'yoru' }],
  s_bank3: ['pen', 'gym', 'all', { time: 'hiru' }],
  s_matte: ['quiet', 'bar', 'hensai'],
  s_hoken: ['paper', 'bar', 'sonota'],
  s_buhin: ['stop', 'gym', 'all', { time: 'hiru', broken: 1 }],
  s_shobo: ['steps', 'gym', 'all', { time: 'hiru' }],
  s_aircon: ['stop', 'gym', 'all', { time: 'hiru', wx: 'hare', flags: hata('atsui') }],
  s_run: ['stop', 'gym', 'run', { time: 'hiru', broken: 5 }], // 5台めまで止めると、走る機械が2台止まる
  s_shower: ['bad', 'rokka', 'all', { time: 'yoru' }],
  s_sento: ['pen', 'town', 'all', mati('people', 'yu')],
  s_taifu: ['bad', 'town', 'all', mati('people', 'yu')],
  s_teiden: ['dark', 'gym', 'all', { time: 'asa', wx: 'hare', flags: hata('teiden'), now: dake({ omo: 2, josei: 2, senior: 3 }) }], // いつもの人が、もう7人
  s_yuki: ['steps', 'gym', 'mado', { time: 'asa', wx: 'yuki', now: dake({ omo: 1, kaisha: 1, senior: 1 }) }],
  s_yukikaki: ['paper', 'town', 'me', mati('people', 'hiru', { snow: true })],
  s_jishin: ['drop', 'gym', 'rack', { time: 'asa', ...KARA }],
  s_shita1: ['drop', 'gym', 'rack', { time: 'yoru' }],
  s_shita2: ['good', 'town', 'me', mati('people', 'yoru')],
  s_shita3: ['steps', 'gym', 'front', { time: 'hiru', now: dake({ senior: 1 }) }, 'in'],
  s_otonari: ['paper', 'town', 'me', mati('people', 'yoru')],
  s_shatta: ['stop', 'town', 'me', mati('people', 'asa')],
  s_amamori: ['tap', 'gym', 'all', { time: 'asa', wx: 'ame', now: ASA }],
  s_soko: ['iron', 'gym', 'rack', { time: 'yoru' }],
  s_chusha: ['steps', 'town', 'me', mati('people', 'yoru')],
  s_ameyadori: ['steps', 'gym', 'mado', { time: 'yu', wx: 'ame' }],
  s_kagami: ['bad', 'gym', 'mirror', { time: 'asa', now: dake({ omo: 2, kaisha: 1, josei: 2, senior: 3 }) }], // だれか、知りませんか
  s_taiikukan: ['paper', 'town', 'all', mati('people', 'asa')],
  s_shacho1: ['paper', 'town', 'all', mati('people', 'hiru')],
  s_shacho2: ['steps', 'gym', 'front', { time: 'yu' }],
  s_kouminkan: ['pen', 'town', 'all', mati('people', 'hiru')],
  s_shitei: ['steps', 'michi', 0],
  s_bukatsu: ['paper', 'town', 'all', mati('people', 'yu')],
  s_tatekae: ['knock', 'gym', 'all', { time: 'hiru' }],
  s_tatekae2: ['paper', 'bar', 'yachin'],
  s_fukubiki: ['bell', 'town', 'all', mati('people', 'yu')],
  s_fukubiki2: ['stamp', 'michi', 4], // 1等の、1年
  s_akiten: ['locker', 'town', 'me', mati('people', 'hiru')],
  s_tabi: ['steps', 'gym', 'front', { time: 'hiru' }],
  s_tonkatsu: ['belt', 'gym', 'run', { time: 'yu' }],

  /* ── 地図・検索・AIと、営業の電話・長澤さん（ev5） ── */
  n_heigyo: ['phone', 'town', 'me', mati('map', 'asa')],
  n_shashin: ['lamp', 'gym', 'rack', { time: 'hiru' }], // 強い人のお店ですよね？
  n_taikai: ['tap', 'town', 'me', mati('seo', 'yoru')],
  n_aiuso: ['steps', 'town', 'me', mati('ai', 'hiru')],
  n_osusume: ['tap', 'town', 'me', mati('seo', 'yoru')],
  n_kako1: ['quiet', 'town', 'me', mati('map', 'yoru')],
  n_bazu: ['quiet', 'gym', 'rack', { time: 'yoru' }],
  n_kaiin: ['lamp', 'gym', 'mirror', { time: 'yu' }],
  n_konai: ['quiet', 'gym', 'front', { time: 'hiru' }],
  n_denwa: ['phone', 'gym', 'all', { time: 'hiru' }, 'phone'], // フロアで、手がはなせない
  n_reviewbuy: ['paper', 'town', 'me', mati('map', 'hiru')],
  n_fakeout: ['bad', 'town', 'me', mati('map', 'asa')],
  n_salescall: ['phone', 'gym', 'all', { time: 'asa', now: dake({ senior: 6, josei: 2 }) }, 'phone'],
  n_leasehp: ['paper', 'bar', 'koukoku'],
  n_30nin: ['paper', 'michi', 1], // 31日目は、どうなるんですか
  n_jissen: ['phone', 'gym', 'front', { time: 'hiru' }, 'phone'],
  n_shuzai: ['phone', 'gym', 'front', { time: 'yu' }, 'phone'],
  n_mekiki: ['tap', 'gym', 'all', { time: 'shinya', ...KARA }],
  n_namestop: ['bad', 'town', 'me', mati('map', 'asa')],
  n_nameread: ['steps', 'town', 'me', mati('people', 'hiru')],
  nagasawa: ['steps', 'town', 'me', mati('map', 'hiru')],
  trwin: ['good', 'town', 'me', mati('map', 'hiru')],
  trhp: ['paper', 'town', 'me', mati('seo', 'hiru')],
  trllmo: ['tap', 'town', 'me', mati('ai', 'hiru')],
  trai: ['good', 'town', 'me', mati('ai', 'yoru')],
  trstop: ['fade', 'michi', 2], // はじめの3か月で、7人
};

/* まわりの店の話：街の3Dで、その店に寄って、これが起きる（店は、出来事の e.r） */
export const RVE = { kuro1: 'ad', kuro2: 'open', s_heiten: 'close', n_rvsale: 'steal', n_rvmap: 'map', n_rvai: 'ai' };
/* 出てくる時の音 */
export const EVS = { kuro1: 'paper', kuro2: 'steps', s_heiten: 'close', n_rvsale: 'paper', n_rvmap: 'tap', n_rvai: 'tap' };
/* 場面：[どの3D, 寄る所, 3Dに足す物, 合図] */
export const EV3 = {};
for (const k in T) { const [s, ...v] = T[k]; EVS[k] = s; EV3[k] = v; }

/* 数字カード：facts.js の鍵。話の中身とじかに合う物だけ（うすい物は付けない）。
   いくつか書くと「月の番号 ÷ 数」のあまりで1つ選ばれる。出る月が決まっている出来事は、いつも同じ物になるので、1つだけ書く */
export const EVF = {
  // 会員番号0107と、大きな節目（ev1）
  hajime: 'yurei', b1: 'okureru', b5: 'sono_hito', b6: 'kaisuu', kigen: 'hikitsugi', okosuna: 'riyouritsu', hachi: 'hajime8', kyuryo: 'jinken', kazoku: ['mouke', 'akaji', 'tonton'], kinen: 'kaisuu', zennin: 'yasumi', meisai: 'kaihi_dake',
  kado: ['sono_hito', 'mare'], yametai: ['wake_hontou', 'okureru', 'wake_isogashii'], hoshi1: 'hoshi35', zero: 'yurei', kuro1: 'conveni', kuro2: 'erabu', kuro3: ['koe', 'dokuritsu'], undou: ['mendou', 'undou_shuukan'], lease: 'mashin', oya: 'keihi_wari', kaitori: 'hikitsugi', two1: 'kinri', two2: 'tousan_wake', hagaki: 'yamekata', saigo1: 'dokuritsu',
  // 働く人・けがと体調（ev2）
  h_kyujin: 'kyujin', h_itaku: 'gyomu', h_shiharai: 'gyomu', h_meishi: 'nenshu', h_saitei: 'saitei', h_sasoi: 'nenshu', h_dokuritsu: 'hyoujun60', h_hanaya: 'ookisa', h_modoru: 'tousan_chiisai', h_shinjin: 'muri', h_mata: 'koe', h_yameru: 'rishoku', h_gyaku: 'sen_kyuryo',
  h_muri: 'muri', h_koshi: 'jiko', h_hoken: 'hoken', h_aed: 'kyukyu', h_kunren: 'aed', h_taoreta: 'aed', h_kansha: 'kyukyu', h_ketsuatsu: 'taichou', h_akachan: 'taichou',
  // フロアの困りごと・季節・常連さん（ev3）
  a_sumaho: 'junban', a_getsuyo: ['junban', 'yoru'], a_ase: 'souji', a_tonari: 'tomodachi', a_kekkon: 'tomodachi', a_kengaku: 'taiken_nashi', a_ichigatsu: 'shu_sankai', a_nigatsu: 'ichigatsu', a_natsu: 'shuukan', a_tanabata: 'mokuhyou', a_undokai: 'undou_shuukan', a_kenshin: 'mendou', a_omisoka: 'tanoshii',
  a_gonda2: 'senior', a_san1: 'josei60', a_san3: 'tomodachi', a_fuji1: 'senior', a_fuji4: 'mijika', a_haya1: 'wake_isogashii', a_haya3: 'issho', a_mana2: 'kaihi_dake',
  // お金と契約・こわれる物・天気・街の人（ev4）
  s_denki: ['denki', 'club187'], s_kaisu: 'soudan', s_course: 'per_nedan', s_yomu: 'soudan', s_chirashi: 'chirashi', s_orei: 'hoshi35', s_protein: 'protein', s_maebarai: 'shibari', s_bank1: 'kinri', s_matte: 'matte', s_run: 'mashin', s_taifu: 'teiden', s_teiden: 'teiden', s_yuki: 'go_kilo',
  s_heiten: ['tousan', 'tousan_wake', 'tousan_hasan', 'tousan_chiisai', 'akaji'], s_taiikukan: 'shi_ikkai', s_shacho1: 'sanka', s_kouminkan: 'kayoi_no_ba',
  // 地図・検索・AIと、営業の電話・長澤さん（ev5）
  n_heigyo: 'kensaku', n_shashin: 'taiken_nashi', n_aiuso: 'ai_sagasu', n_osusume: 'kensaku', n_kako1: 'koe', n_bazu: 'go_kilo', n_konai: ['tada_nagasa', 'tada_uriage'], n_denwa: 'denwa_nashi', n_reviewbuy: 'hoshi35', n_salescall: 'hitori_koukoku', n_leasehp: 'tenshu_hp', n_30nin: ['hitori_koukoku', 'tada_uriage'], n_mekiki: 'tenshu_hp',
  n_rvsale: ['tada_uriage', 'tada_nagasa'], n_rvmap: 'mijika', n_rvai: ['ai_hp', 'ai_sagasu'], nagasawa: 'basho_zure', trwin: 'hajime8', trhp: 'taiken_nashi', trllmo: 'ai_hp', trai: 'ai_sagasu', trstop: ['futatsu_yama', 'nihon_yameta'],
};
