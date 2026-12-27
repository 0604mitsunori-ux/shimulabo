// 心臓の形を、画面を止めずに別の場所で計算する
import { geoOuter, geoCut } from './heart.js';
onmessage = e => { for (const k of ['o', 'c']) { const g = (k === 'o' ? geoOuter : geoCut)(e.data.q), A = {}, B = []; for (const n in g.attributes) { const a = g.attributes[n]; A[n] = [a.array, a.itemSize]; B.push(a.array.buffer); } const I = g.index.array; B.push(I.buffer); postMessage({ k, A, I }, B); } };
