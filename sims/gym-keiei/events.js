// 出来事を、1つにまとめる。月に1つだけの話（x）は、ならびの早い物から選ばれる：0107の話と引きつぎの話 → お金と契約 → 人 → 集客 → あるある
import { EV1 } from './ev1.js'; import { EV2 } from './ev2.js'; import { EV3 } from './ev3.js'; import { EV4 } from './ev4.js'; import { EV5 } from './ev5.js';
export const EVENTS = { ...EV1, ...EV4, ...EV2, ...EV5, ...EV3 };
