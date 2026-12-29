// 出来事を1つにまとめる。物語と、わけのある物が先（列の先にある物が、先に出る）
import { EV1 } from './ev1.js'; import { EV4 } from './ev4.js'; import { EV2 } from './ev2.js'; import { EV5 } from './ev5.js'; import { EV3 } from './ev3.js';
export const EVENTS = { ...EV1, ...EV4, ...EV2, ...EV5, ...EV3 };
