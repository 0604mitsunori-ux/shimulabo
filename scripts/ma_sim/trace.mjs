import {play,STR} from './play.mjs'; import * as C from '../../sims/ma-simulation/core.js';
const s=play(+process.argv[3]||62,STR[process.argv[2]||'tei']); for(const l of s.log.slice(0,+process.argv[4]||60)) console.log(l.d,l.k,l.t);
console.log(s.over,s.d,'cash',s.cash|0,'debt',s.debt|0,'gross',s.gross|0,'hqc',s.hqc|0,'eb',s.eb|0,'mult',s.mult.toFixed(1),'T',s.T|0,'F',s.F|0,C.yen(s.cap)); console.log(s.hist.filter((_,i)=>i%13==0).map(h=>h[0]+':'+C.yen(h[1])).join(' '));
