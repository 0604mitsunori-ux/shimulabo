// ゲーム本体の計算（data.js・namae-core.js・namae.js・engine.js・events.js）と、確かめる係（shop_judge.js）、受け口（shop_server.js）を1つにまとめて ShopEngine.gs を作る
// 使い方： node scripts/ranking_gas/build_shop.mjs   → できた ShopEngine.gs を Apps Script に貼る
// ゲームの計算を直したら、必ず作り直して貼り替える（古いままだと、番付にのせられなくなる）
import { readFileSync, writeFileSync } from 'fs'; import { createHash } from 'crypto';
const here = new URL('.', import.meta.url), rd = f => readFileSync(new URL(f, here), 'utf8').replace(/\r/g, ''), G = '../../sims/tenpo-keiei/';
const strip = s => s.replace(/^import .*$/gm, '').replace(/^export (const|function|let|class) /gm, '$1 ');
const d = rd(G + 'data.js'), e = rd(G + 'engine.js'), v = rd(G + 'events.js'), nc = rd(G + 'namae-core.js'), na = rd(G + 'namae.js'), names = [...d.matchAll(/^export const (\w+)/gm)].map(m => m[1]);
const ver = createHash('sha256').update(d + nc + na + e + v).digest('hex').slice(0, 8), C = JSON.parse(rd(G + 'cities.json'));
const city = C.rows.map(r => createHash('sha256').update(JSON.stringify(r), 'utf8').digest('base64url').slice(0, 10)).join('');
const code = `// 自動で作ったファイル（scripts/ranking_gas/build_shop.mjs）。ここは直さない。ゲームの計算の版 ${ver}
var TK1 = (function () {
const D = (function () {
${strip(d)}
return { ${names.join(', ')} };
})();
${strip(nc)}
${strip(na)}
${strip(e)}
${strip(v)}
${rd('shop_judge.js')}
return { ver: '${ver}', judge: judge, LOCN: LOCN };
})();
// 街の行が本物かを確かめる目印（1つ10文字 × ${C.rows.length}）と、県ごとの数字
var TK1_CITY = '${city}';
var TK1_PREF = ${JSON.stringify(C.pref)};

${rd('shop_server.js')}`;
writeFileSync(new URL('ShopEngine.gs', here), code); const rj = rd(G + 'rank.js'); writeFileSync(new URL(G + 'rank.js', here), rj.replace(/VER = '[0-9a-f]*'/, `VER = '${ver}'`)); console.log('ShopEngine.gs', Math.round(Buffer.byteLength(code) / 1024) + 'KB', '版', ver, '街', C.rows.length);
