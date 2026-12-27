// グラデーションネイル：色の組み合わせ。c=[根もと,まん中,先]（null=色なし） sh=透け感 fin=仕上げ dark=背景を暗く
export const PAL = [
  { k: 'yuuyake', n: '夕やけ', c: ['#ffd68a', '#ff7d62', '#8a4a9c'], sh: .30, fin: 'gloss', dir: 0 },
  { k: 'sakura', n: 'さくら', c: [null, '#fbc6d2', '#ea6f98'], sh: .55, fin: 'gloss', dir: 0 },
  { k: 'yoake', n: '夜明け', c: ['#26357a', '#9a6cc0', '#ffb79c'], sh: .20, fin: 'gloss', dir: 0, dark: 1 },
  { k: 'umi', n: '深い海', c: ['#d5f3ea', '#35b1c0', '#123c7c'], sh: .50, fin: 'gloss', dir: 0 },
  { k: 'aurora', n: 'オーロラ', c: ['#fdeef6', '#e6dcff', '#cfe9ff'], sh: .45, fin: 'aurora', dir: 0 },
  { k: 'yozora', n: '夜空', c: ['#0d1440', '#2d3488', '#8f83dc'], sh: .15, fin: 'glitter', dir: 0, dark: 1 },
  { k: 'neko', n: '猫の目', c: ['#1a1030', '#3a2160', '#136070'], sh: .10, fin: 'magnet', dir: 4, dark: 1 },
  { k: 'soda', n: 'レモンソーダ', c: ['#fff0a0', '#9fe3c4', '#4ab6ea'], sh: .65, fin: 'gloss', dir: 2 },
  { k: 'budou', n: 'ぶどうゼリー', c: [null, '#b48be0', '#5b2a96'], sh: .85, fin: 'gloss', dir: 0 },
  { k: 'milktea', n: 'ミルクティー', c: ['#fbf0e2', '#dcb08c', '#8a5a3c'], sh: .20, fin: 'matte', dir: 0 },
  { k: 'cheek', n: 'ほっぺ', c: [null, '#ffd3cf', '#ff7f8c'], sh: .60, fin: 'gloss', dir: 3 },
  { k: 'ichigo', n: 'いちごみるく', c: ['#fff7f3', '#ffb4bf', '#e43d5a'], sh: .35, fin: 'glitter', dir: 0 },
];
export const DIRS = ['たて', 'よこ', 'ななめ', 'まん中', '5本つづき'];
export const SHAPES = [['round', 'ラウンド'], ['oval', 'オーバル'], ['almond', 'アーモンド'], ['square', 'スクエア'], ['ballerina', 'バレリーナ']];
export const FINS = [['gloss', 'つや'], ['matte', 'マット'], ['aurora', 'オーロラ'], ['magnet', 'マグネット'], ['glitter', 'ラメ']];
