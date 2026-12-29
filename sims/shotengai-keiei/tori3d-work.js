// 通りの3D：裏の作業者。模様の絵を、画面を止めずに描いて、できた物から渡す
import { paint } from './tori3d-tex.js';
onmessage = e => { for (const p of e.data) { for (const _ of paint(p, (k, i, d) => postMessage([k, i, d], [d.buffer]))); postMessage(['end', p]); } };
