// ジムの3D：数の道具と、模様・印の番号（three を読まないので、裏の作業者からも使える）
export const rng = s => { let a = s * 2654435761 >>> 0 || 1; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
export const clamp = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v, lerp = (a, b, k) => a + (b - a) * k, smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
// 模様の番号（色と、でこぼこの高さ）
export const TN = ['flat', 'gomu', 'conc', 'steel', 'vinyl', 'wood', 'belt', 'brick', 'knurl', 'tile', 'mat', 'cloth', 'noise', 'asphalt', 'leafy', 'shut'];
export const T = Object.fromEntries(TN.map((n, i) => [n, i])), LAYERS = TN.length;
// 印（材質のはたらき）：0 ふつう 1 切りぬき 2 灯り（天井の列ごとに消える） 3 ランニングマシンのベルト（流れる） 4 画面 5 床 6 外（部屋の灯りを受けない） 7 看板の光 8 うすい布 9 外の窓の灯り 10 ライムの線の灯り 11 動く部品（場所と向きを uRm から） 12 古い壁（はがれ・しみ） 13 外を通る物（電車・車）
export const K = { NONE: 0, CUT: 1, LAMP: 2, BELT: 3, SCR: 4, FLOOR: 5, OUT: 6, SIGN: 7, DRAPE: 8, WINL: 9, ACC: 10, MOV: 11, WALL: 12, RIDE: 13, WASH: 14 };
