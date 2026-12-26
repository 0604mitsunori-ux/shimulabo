// 全国らーめん番付：受け取り・順位の名前・表をかく（ゲームの終わりの画面と、特設ページの両方で使う）
export const LOCAL = /^(localhost|127\.0\.0\.1)$/.test(location.hostname), MOCK = LOCAL && localStorage.getItem('tkgas');   // 手元で試すときだけ、にせの受け口につなぐ
export const GAS = MOCK || 'https://script.google.com/macros/s/AKfycbxg5snkJV7L1IQYQvzHdZT2EbcqYvpQh4NqsI4swyCFN_M3-XH-ttjnB_gX1x32azU/exec'; const LIVE = /(^|\.)shimulabo\.com$/.test(location.hostname);
const K = '〇一二三四五六七八九', TOP = ['横綱', '大関', '関脇', '小結'], $ = (q, el) => el.querySelector(q), esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c])), n0 = v => Math.round(v).toLocaleString('ja-JP');
export const kan = n => n >= 100 ? (n >= 200 ? K[Math.floor(n / 100)] : '') + '百' + (n % 100 ? kan(n % 100) : '') : n >= 10 ? (n >= 20 ? K[Math.floor(n / 10)] : '') + '十' + (n % 10 ? K[n % 10] : '') : K[n];
// 順位 → 番付の名前（1番＝東の横綱、2番＝西の横綱、9番＝東の前頭筆頭…）
export function rankName(i) {
  const s = i % 2 ? '東の' : '西の', k = Math.ceil(i / 2); if (k <= 4) return s + TOP[k - 1];
  let j = k - 4; for (const [n, c] of [['前頭', 16], ['十両', 14], ['幕下', 60], ['三段目', 90], ['序二段', 100], ['序ノ口', 1e9]]) { if (j <= c) return s + n + (j === 1 ? '筆頭' : j > 199 ? j + '枚目' : kan(j) + '枚目'); j -= c; }
}
export const basho = m => kan(+m.slice(5)) + '月場所', reiwa = m => '令和' + kan(+m.slice(0, 4) - 2018) + '年';

/* ── 受け取る（公開ページでは、近くの控えを先に見る） ── */
const KB = 'tkbz', keep = o => { try { sessionStorage.setItem(KB, JSON.stringify(o)); } catch (e) {} }, kept = () => { try { return JSON.parse(sessionStorage.getItem(KB)); } catch (e) { return null; } };
async function get(p) {
  const ask = async u => { const r = await fetch(u); if (!r.ok) throw new Error(r.status); return r.json(); };
  if (LIVE) try { return await ask('/api/rank?p=' + p); } catch (e) {}
  return ask(`${GAS}?g=tenpo&p=${p}`);
}
let bd = null, tw = null;
export const setBoard = b => { bd = Promise.resolve(b); tw = null; keep(b); };
export const board = again => (bd && !again) ? bd : bd = get('board').then(b => { if (!b.L) throw new Error('形'); const o = kept(); return o && o.mon === b.mon && o.at > b.at ? o : b; }).catch(e => { bd = null; throw e; });
export const towns = () => tw ||= get('town').then(t => t.T || {}).catch(() => { tw = null; return null; });
// この端末からのせた店の印
export const mine = () => { try { return new Set(JSON.parse(localStorage.getItem('tk1b')) || []); } catch (e) { return new Set(); } };
export const addMine = id => { try { const s = [...mine()].filter(x => x !== id); s.push(id); localStorage.setItem('tk1b', JSON.stringify(s.slice(-60))); } catch (e) {} };

/* ── 筆の字（Potta One）と、足りない明朝（Noto Serif JP Black）を、使う字だけ受け取る。どちらも OFL ── */
const got = { TKB: new Set(), TKN: new Set() };
async function face(name, fam, w, t, now) {
  const ch = [...new Set(t)].filter(c => c > ' ' && c !== '　' && !got[name].has(c)); if (!ch.length) return; ch.forEach(c => got[name].add(c));
  const css = await (await fetch(`https://fonts.googleapis.com/css2?family=${fam}&text=${encodeURIComponent(ch.join(''))}`)).text(), src = css.match(/url\((https:\/\/fonts\.gstatic\.com\/[^)]+)\)/); if (!src) return;
  const f = new FontFace(name, `url(${src[1]})`, { weight: w, unicodeRange: ch.map(c => 'U+' + c.codePointAt(0).toString(16)).join(',') }); document.fonts.add(f); if (now) await f.load();
}
export const fonts = (brush, min) => Promise.allSettled([brush && face('TKB', 'Potta+One', '400 900', brush, 1), face('TKN', 'Noto+Serif+JP:wght@900', '900', min + brush)]);

/* ── 表 ── */
const PRE = /^(麺屋|麺や|麺処|めん処|中華そば|中華蕎麦|支那そば|ラーメン|らーめん|らぁめん|らあめん|拉麺|つけ麺)[\s　]*(.+)$/, split = n => { const m = n.match(PRE); return m ? [m[1], m[2]] : ['', n]; }, up = s => esc(s).replace(/[A-Za-z0-9]+/g, '<u>$&</u>');
const man = v => Math.round(v / 1e4), num = (r, d) => d ? r[7] : r[5];
export const label = (r, i, d) => `${rankName(i + 1)}　${d ? (r[1] ? '店主 ' + r[1] : r[3] + 'の店') : r[0]}　${r[3]}　${d ? '残した借金' : '10年目の売上'} ${n0(man(num(r, d)))}万円`;
function cell(B, ids, i, d, me) {
  const k = i >> 1, id = ids[i], r = id && B.R[id], lab = k < 4 ? TOP[k] : k === 4 ? '前頭' : '同'; if (!r) return `<li class="bz-x"><small class="bz-a">${lab}</small>${k < 4 ? '<span class="bz-n"><b>空位</b></span>' : ''}</li>`;
  const [pf, ct0] = r[3].split(' '), ct = ct0.replace(/^(.{2,})[市町村]$/, '$1'), [p, m, z] = d ? (r[1] ? ['', r[1]] : ['', ct.slice(0, 5), 'の店']) : split(r[0]);
  return `<li${me.has(id) ? ' class="bz-me"' : ''}><button type="button" data-bz="${id}|${i}" aria-label="${esc(label(r, i, d))}"><small class="bz-a">${lab}</small><small class="bz-pl">${esc(pf)}${k < 4 ? `<i>${esc(ct.slice(0, 6))}</i>` : ''}</small><span class="bz-n"><b>${p ? `<i>${esc(p)}</i>` : ''}${up(m)}${z ? `<i>${z}</i>` : ''}</b></span><small class="bz-y">${n0(man(num(r, d)))}<i>万</i></small></button></li>`;
}
export function sheet(B, key, me = mine()) {
  const [n, ids] = B.L[key], d = key[0] === 'd', all = key[1] === 'a', side = s => [[0, 4], [4, 12], [12, 20]].map(([a, b], t) => `<ol class="bz-${t + 1}${s ? ' bz-we' : ''}">${Array.from({ length: b - a }, (_, j) => cell(B, ids, (a + j) * 2 + s, d, me)).join('')}</ol>`).join('');
  const T = d ? ['全国らーめん', '借金番付'] : ['全国', 'らーめん番付'], when = all ? ['令和八年', '十二月から通算'] : [reiwa(B.mon), basho(B.mon)];
  return `<div class="bz ${d ? 'bz-debt' : 'bz-sale'}" data-nosnippet><div class="bz-p"><div class="bz-i"><div class="bz-c"><span class="bz-ew">東</span><p class="bz-ti"><i>${T[0]}</i><b>${T[1]}</b></p><p class="bz-wh"><span>${when[0]}</span><span>${when[1]}</span></p><p class="bz-by"><span>${d ? '残した借金の順' : '十年目の売上の順'}</span></p><p class="bz-kj"><i>勧進元</i><b>シミュラボ</b></p><span class="bz-ew">西</span></div>${side(0)}${side(1)}</div>${n ? '' : `<p class="bz-0">${d ? '借金の横綱は、<br>まだいません。' : '横綱の席が、<br>空いています。'}</p>`}</div></div>`;
}
// 名前の字を、ますの高さと幅いっぱいに伸ばす（番付の字の組み方）
export function fit(el) {
  const L = [...el.querySelectorAll('.bz-n>b')].map(b => { b.style.transform = b.style.letterSpacing = ''; return b; }).map(b => ({ b, h: b.offsetHeight, w: b.offsetWidth, H: b.parentNode.clientHeight, W: b.parentNode.clientWidth, n: [...b.textContent].length }));
  for (const { b, h, w, H, W, n } of L) { if (!h || !H) continue; let y = H / h, x = Math.min(1.3, W / w); if (y > 1.75) { b.style.letterSpacing = ((H / 1.75 - h) / n).toFixed(2) + 'px'; y = 1.75; } else if (y < .74) x *= Math.max(.62, y / .74); b.style.transform = `scale(${x.toFixed(3)},${y.toFixed(3)})`; }
}
export const WAIT = '<div class="bz-w">番付を刷っています…</div>', FAIL = '<div class="bz-w"><p>番付を受け取れませんでした。</p><button type="button" data-bzr>もう一度、受け取る</button></div>';
// 表に出る字を集めて、筆の字を受け取ってから出す（print＝刷る動き、hot＝いまのせた店）
export async function draw(el, B, key, o = {}) {
  const ids = B.L[key][1], no = el._no = (el._no || 0) + 1, F = fonts('横綱大関脇小結前頭同空位東西全国らーめん借金番付勧進元シミュラボの店' + ids.map(id => B.R[id][0] + (B.R[id][1] || B.R[id][3])).join(''), ids.map(id => B.R[id][3]).join(''));
  if (!el.firstChild) el.innerHTML = WAIT; await Promise.race([F, new Promise(r => setTimeout(r, 3500))]); if (el._no !== no) return;
  el.innerHTML = sheet(B, key, o.me); fit(el); el.classList.remove('bz-pr'); if (o.print) { void el.offsetWidth; el.classList.add('bz-pr'); } if (o.hot) $(`[data-bz^="${o.hot}|"]`, el)?.classList.add('bz-hot'); F.then(() => el._no === no && fit(el));
  if (!el._ro) { let w = el.clientWidth; el._ro = new ResizeObserver(() => { if (Math.abs(el.clientWidth - w) > 1) { w = el.clientWidth; fit(el); } }); el._ro.observe(el); }
}
export const mark = (el, id) => { for (const b of el.querySelectorAll('[data-bz]')) b.classList.toggle('bz-on', b.dataset.bz.startsWith(id + '|')); };
// はじめに見せる表：今月の売上 → 通算の売上 → 今月の借金
export const first = B => B.L.sm[0] ? 'sm' : B.L.sa[0] ? 'sa' : B.L.dm[0] ? 'dm' : B.L.da[0] ? 'da' : 'sm';

/* ── 1軒の中身 ── */
const LOC = { ekimae: '駅前', shotengai: '商店街', jutaku: '住宅地', road: '大きな道ぞい', roji: '路地裏' }, MS = { meo: '地図', review: '口コミ', seo: '検索', llmo: 'AI', sns: 'SNS', line: 'お店のLINE', stamp: 'スタンプカード', portal: 'グルメサイト', search: 'リスティング広告', meta: 'Instagram広告', lineads: 'LINE広告', gptads: 'ChatGPT広告', flyer: 'チラシ', press: '取材のお願い', dev: '味の研究' };
const ym = m => m >= 12 ? Math.floor(m / 12) + '年' + (m % 12 ? m % 12 + 'か月' : '') : m + 'か月';
export function detail(B, key, i, go) {
  const d = key[0] === 'd', id = B.L[key][1][i], r = B.R[id]; if (!r) return ''; const w = r[8], me = mine().has(id);
  return `<div class="bz-d" data-nosnippet><p class="bz-k">${rankName(i + 1)}${me ? '<span>あなたの店</span>' : ''}</p><h3>${esc(d ? r[3] + 'の店' : r[0])}</h3><p class="bz-co">${d ? '' : esc(r[3])}${r[1] ? `${d ? '' : '　'}店主 ${esc(r[1])}` : ''}</p>
<dl class="bz-v"><div><dt>${d ? '残した借金' : '10年目の売上'}</dt><dd${d ? ' class="bz-r"' : ''}>${n0(man(num(r, d)))}<i>万円</i></dd></div><div><dt>${d ? '閉店まで' : '通帳の残り'}</dt><dd>${d ? ym(r[4]) : n0(man(r[6])) + '<i>万円</i>'}</dd></div></dl>
${w ? `<dl class="bz-h"><dt>どんな店</dt><dd><span>${LOC[w[0]]}・${w[1]}席・1杯${n0(w[3])}円　</span><span>借りたお金 ${n0(w[2])}万円</span></dd><dt>長くつづけた集客</dt><dd>${(w[4] ? ['ホームページ'] : []).concat(w[5].map(x => `${MS[x[0]]} ${ym(x[1])}`)).map((x, j, a) => `<span>${x}${j < a.length - 1 ? '、' : ''}</span>`).join('') || 'なし'}</dd><dt>人と体力</dt><dd><span>${w[6] ? `スタッフ 最大${w[6]}人　` : 'ずっと1人　'}</span><span>たおれた回数 ${w[7]}回</span></dd></dl>` : ''}${go ? go(r[2], w?.[0]) : ''}</div>`;
}
export const tabs = (B, key) => { const d = key[0], p = key[1], b = (k, t, on) => `<button type="button" data-bzk="${k}" aria-pressed="${on}">${t}</button>`; return `<div class="bz-t"><div role="group" aria-label="番付の種類">${b('s' + p, '売上番付', d === 's')}${b('d' + p, '借金番付', d === 'd')}</div><div role="group" aria-label="期間">${b(d + 'm', basho(B.mon), p === 'm')}${b(d + 'a', '通算', p === 'a')}</div></div>`; };
