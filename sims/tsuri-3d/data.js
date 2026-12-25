// 釣りシミュレーター 3D：魚の来やすさ・引く力・道具の値（ぜんぶ、このページの「設定（めやす）」。本文の表も gen_tsuri_3d.py がここを読む）
export const BAIT = { neri: { n: 'ねりえ', s: '粉をねって丸めたえさ' }, mimi: { n: 'ミミズ', s: 'においと動きでさそう' }, mushi: { n: '小さな虫', s: '川の虫やサシなど' } };
export const TANA = { asa: { n: '浅い', k: .3 }, naka: { n: '中ほど', k: .6 }, soko: { n: '底の近く', k: .9 } };
export const WHEN = { morning: '朝', day: '昼', evening: '夕方', night: '夜' };
export const PLACE = { dock: { n: 'さんばしの先', x: -.35, z: -4.7 }, weed: { n: '水草のそば', x: -3.7, z: -6.3 }, deep: { n: '深い所', x: .55, z: -13.2 } };
// 来やすさ（0〜1）。かけ算して、いちばん大きい魚ほど来やすい。力=引く力の最大N、sta=つかれにくさ秒、nib=つつく回数
export const FISH = {
  oikawa: { bait: { neri: .5, mimi: .12, mushi: 1 }, tana: { asa: 1, naka: .45, soko: .12 }, when: { morning: .8, day: 1, evening: .9, night: .04 }, place: { dock: 1, weed: .7, deep: .3 }, F: 2.2, sta: 10, nib: [2, 4], fact: 'しりびれが大きい、小さな魚。水面に落ちた虫も、藻も食べます。' },
  funa: { bait: { neri: 1, mimi: .8, mushi: .25 }, tana: { asa: .12, naka: .7, soko: 1 }, when: { morning: 1, day: .7, evening: .9, night: .3 }, place: { dock: .8, weed: 1, deep: .35 }, F: 6, sta: 14, nib: [2, 4], fact: '銀色のフナ。4〜5年で25cmほどに育ちます。ひげは、ありません。' },
  ugui: { bait: { neri: .45, mimi: .8, mushi: .9 }, tana: { asa: .5, naka: 1, soko: .5 }, when: { morning: .9, day: .9, evening: .9, night: .3 }, place: { dock: .8, weed: .4, deep: .9 }, F: 9, sta: 15, nib: [1, 3], fact: '春になると、体に赤いすじが出る魚。何でもよく食べます。' },
  niji: { bait: { neri: .15, mimi: .8, mushi: 1 }, tana: { asa: .6, naka: 1, soko: .4 }, when: { morning: 1, day: .35, evening: .9, night: .2 }, place: { dock: .35, weed: .15, deep: 1 }, F: 17, sta: 17, nib: [1, 2], fact: '黒い点と、体の横の赤い帯。もとは北アメリカの魚で、1877年に卵が日本へ来ました。' },
  koi: { bait: { neri: 1, mimi: .8, mushi: .06 }, tana: { asa: .05, naka: .3, soko: 1 }, when: { morning: 1, day: .45, evening: 1, night: .6 }, place: { dock: .5, weed: .9, deep: .8 }, F: 42, sta: 20, nib: [2, 5], fact: '口のわきに、ひげが2対（4本）。泥の中のえさを、ひげで感じて吸いこみます。' },
  namazu: { bait: { neri: .1, mimi: 1, mushi: .1 }, tana: { asa: .05, naka: .25, soko: 1 }, when: { morning: .1, day: .03, evening: .45, night: 1.2 }, place: { dock: .5, weed: 1, deep: .5 }, F: 30, sta: 18, nib: [1, 2], fact: 'うろこのない、ぬるっとした体。長いひげと大きな口を持っています。' },
  nushi: { bait: { neri: 1, mimi: .85, mushi: 0 }, tana: { asa: 0, naka: .04, soko: 1 }, when: { morning: .5, day: .04, evening: .45, night: .2 }, place: { dock: .02, weed: .12, deep: 1 }, F: 66, sta: 26, nib: [3, 4], fact: '長く生きたコイ。体に残った古い跡が、この湖でくらした年月を語ります。' },
};
export const ORDER = ['oikawa', 'funa', 'ugui', 'niji', 'koi', 'namazu', 'nushi'];
// 道具：糸の強さN・糸が出はじめる力N・巻く速さm/s・さおのばねN/m・ゆるみの限界秒・あわせの時間秒
export const GEAR = { brk: 46, drag: 9, reel: .7, k: 15, stall: 40, slack: 2.4, hook: 1.7 };
export const odds = o => { const w = {}; let s = 0; for (const k of ORDER) { const f = FISH[k]; w[k] = f.bait[o.bait] * f.tana[o.tana] * f.when[o.when] * f.place[o.place]; s += w[k]; } for (const k of ORDER) w[k] /= s || 1; return w; };
