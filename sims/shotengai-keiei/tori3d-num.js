// 通りの3D：数の道具・通りの寸法・模様と印の番号（three を読まないので、裏の作業者からも使える）
export const rng = s => { let a = s * 2654435761 >>> 0 || 1; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
export const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, k) => a + (b - a) * k, smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); }, hash = (a, b = 0) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
// 通りの寸法（m）。x=駅側→住宅側、z=-3 が北の店の顔、z=+3 が南の店の顔。1丁目 0〜54、広場 54〜62、2丁目 62〜116
export const W1 = 5.4, SQ = 8, HZ = 3, LEN = 20 * W1 + SQ, XC = 10 * W1 + SQ / 2;
export const LX = i => i * W1 + (i >= 10 ? SQ : 0);            // 店 i の左はし
export const xOf = u => u <= 9 ? u * W1 : u >= 10 ? u * W1 + SQ : lerp(9 * W1, 10 * W1 + SQ, u - 9), uOf = x => x <= 9 * W1 ? x / W1 : x >= 10 * W1 + SQ ? (x - SQ) / W1 : 9 + (x - 9 * W1) / (W1 + SQ);
export const lotAt = (x, z) => { const s = z < 0 ? 0 : 20; if (x < 0 || x > LEN) return -1; if (x < 10 * W1) return s + Math.floor(x / W1); if (x < 10 * W1 + SQ) return -1; return s + Math.min(19, Math.floor((x - SQ) / W1)); };
export const PIL = [0, 2, 4, 6, 8, 10].flatMap(i => [i * W1]).concat([10, 12, 14, 16, 18, 20].map(i => i * W1 + SQ)).map(v => v), LAMPX = k => k * 2 * W1 + (k >= 5 ? SQ : 0) + .0;
// 屋根：軒6m・てっぺん8.5m。横に8枚、たてに2.7mごと（1つの丁に20ずつ）
export const RE = 6, RT = 8.5, RW = 3.25, BAY = 2.7, roofY = z => { const r = (RW * RW + (RT - RE) ** 2) / (2 * (RT - RE)), c = RT - r; return c + Math.sqrt(Math.max(0, r * r - z * z)); }, bayX = i => i * BAY + (i >= 20 ? SQ : 0);
// 模様（色と、でこぼこの高さ）
export const TN = ['flat', 'plank', 'grain', 'mortar', 'tileS', 'brick', 'kawara', 'copper', 'conc', 'steel', 'tin', 'cloth', 'wicker', 'asphalt', 'noise', 'leafy', 'ice', 'fur', 'stone', 'grass', 'nami'];
export const T = Object.fromEntries(TN.map((n, i) => [n, i])), LAYERS = TN.length;
// 印：0 ふつう 1 切りぬき（葉） 2 店の中（店の灯りで光る） 3 字の板（看板の絵） 4 店の中の棚の絵 5 2階の窓 6 光る看板 7 のれん・のぼり（ゆれる） 8 街灯のたま 9 動く部品 10 遠くの景色 11 蛍光灯（店の灯り） 12 屋根の骨 13 回る（さいんぽーる） 14 水 15 地面（道のほか）
export const K = { NONE: 0, CUT: 1, ROOM: 2, SIGN: 3, TANA: 4, MADO: 5, NEON: 6, SWAY: 7, LAMP: 8, MOVE: 9, FAR: 10, TUBE: 11, BONE: 12, POLE: 13, WATER: 14, GND: 15, STEAM: 16 };
