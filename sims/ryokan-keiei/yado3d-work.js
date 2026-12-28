// 宿の3D：裏の作業者。模様・葉・木の絵を、画面を止めずに描いて、できた物から渡す
import { paint } from './yado3d-tex.js';
onmessage = e => { for (const p of e.data) { for (const _ of paint(p, (k, i, d) => postMessage([k, i, d], Array.isArray(d) ? d.map(l => l.data.buffer) : [d.buffer]))); postMessage(['end', p]); } };
