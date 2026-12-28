// 毎月の出来事（しくみは engine.js の genEvents）。人も宿も会社も架空。トリニアスだけは実在の会社（PR）。
import { EV1 } from './ev1.js';
import { EV2 } from './ev2.js';
import { EV3 } from './ev3.js';
import { EV4 } from './ev4.js';
import { EV5 } from './ev5.js';
export const EVENTS = { ...EV1, ...EV2, ...EV3, ...EV4, ...EV5 };
/* 宿の名前の力を使わない設定のときは、名前の出来事を出さない */
for (const k in EVENTS) if (EVENTS[k].nv) { const p = EVENTS[k].p; EVENTS[k].p = S => S.cfg.nv ? p(S) : 0; }
