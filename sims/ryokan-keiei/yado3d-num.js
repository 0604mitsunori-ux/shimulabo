// 宿の3D：数の道具と、模様・印・灯りの番号（three を読まないので、裏の作業者からも使える）
export const rng = s => { let a = s * 2654435761 >>> 0 || 1; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
export const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, k) => a + (b - a) * k, smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
// 模様の番号
export const TN = ['flat', 'plank', 'grain', 'plaster', 'mortar', 'kawara', 'copper', 'ishi', 'pave', 'gravel', 'moss', 'grass', 'bark', 'tatami', 'bamboo', 'cloth', 'rock', 'snow', 'forest', 'asphalt', 'tile', 'noise', 'goods', 'namako', 'birch', 'yaki', 'sudare', 'suna'];
export const T = Object.fromEntries(TN.map((n, i) => [n, i])), LAYERS = TN.length;
// 印：0 ふつう 1 切りぬき 2 布（ゆれる） 3 雪のかぶさり 4 ぬれると光る地面 5 部屋の中（部屋の灯りだけで光る） 6 動く戸（id の部屋の「あき」だけ横へ。w=幅） 7 山 8 灯りをともした紙（提灯・行灯） 9 雨戸（閉めた部屋だけ、のびて窓をふさぐ）
export const K = { NONE: 0, CUT: 1, SWAY: 2, SNOW: 3, WET: 4, ROOM: 5, SLIDE: 6, FAR: 7, PAPER: 8, AMADO: 9, KOI: 10, MOVE: 11, NOREN: 12 };   // KOI 鯉のぼり MOVE 左右に行き来する物 NOREN しまえる暖簾
// 灯りの番号：1〜60 客室（1＝松の間）、64〜 まとまり
export const G = { EAVE: 62, ON: 64, GATE: 65, ROAD: 66, NEI: 67, NIWA: 68, SIGN: 69, KIT: 70, BATH: 71, HALL: 72, CANDLE: 73, FULL: 74, BUS: 75, BOAT: 76, SHOP: 77, YUYA: 78, DAY: 79 };
