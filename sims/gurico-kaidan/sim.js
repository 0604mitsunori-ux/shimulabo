// じゃんけんグリコを一生つづけたら：段数と高さの計算（めやす）
export const STEP = .16, PT = [3, 6, 6], N = ['グー', 'チョキ', 'パー'], W = ['グリコ', 'チヨコレイト', 'パイナツプル'];   // 0=グー 1=チョキ 2=パー
export const LIFE = { m: 81.09, f: 87.13 };                // 平均寿命（2024年・厚生労働省）
export const MIX = { even: [1 / 3, 1 / 3, 1 / 3], best: [.4, .4, .2] };
export const win = (a, b) => a === b ? 0 : (a + 1) % 3 === b ? 1 : -1;    // 1=aの勝ち
export const pick = (m, r) => { const q = MIX[m]; return r < q[0] ? 0 : r < q[0] + q[1] ? 1 : 2; };
export const per = m => { const [g, c, p] = MIX[m]; return PT[0] * g * c + PT[1] * c * p + PT[2] * p * g; };   // 1回あたり、1人が進む平均の段数
export function life({ age, sex, hours, sec, mix }) { const years = Math.max(0, LIFE[sex] - age), days = years * 365.25, day = hours * 3600 / sec, rounds = days * day, steps = rounds * per(mix); return { years, days, day, rounds, steps, stepsDay: day * per(mix), km: steps * STEP / 1000 }; }
export const MARK = [[.333, '東京タワー', '🗼', '333m'], [.634, '東京スカイツリー', '🗼', '634m'], [3.776, '富士山のてっぺん', '🗻', '3,776m'], [8.849, 'エベレストのてっぺん', '🏔️', '8,849m'], [10, '旅客機が飛ぶ高さ', '✈️', '約10km'], [100, '宇宙の入口', '🌌', '100km'], [400, '国際宇宙ステーション', '🛰️', '約400km'], [1000, '高さ1000km', '🌍', '1,000km'], [3000, '高さ3000km', '🌍', '3,000km'], [10000, '高さ1万km', '🌍', '10,000km']];
export const num = n => n >= 1e8 ? (n / 1e8).toFixed(2) + '億' : n >= 1e5 ? Math.round(n / 1e4).toLocaleString() + '万' : n >= 1e4 ? (n / 1e4).toFixed(1) + '万' : Math.round(n).toLocaleString();
export const alt = km => km < 1 ? Math.round(km * 1000).toLocaleString() + 'm' : km < 100 ? km.toFixed(1) + 'km' : Math.round(km).toLocaleString() + 'km';
