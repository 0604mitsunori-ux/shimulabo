// 人：名簿（今夜、何部屋まで受けられるか・名札）／さがす（返事の来た人・求人）／働き方（休館日・中抜け・宿の1日）／あなた（体力・勉強）
import * as D from './data.js'; import * as G from './engine.js'; import { factCard } from './u2.js'; import { choose } from './yoyaku-ui.js';
import { esc, n0, man, pct, cl, last, PT, ownerFace, staffFace, moodOf, sec, h3, seg, subs, stp, ymN, sei } from './u.js';
const RK = ['naka', 'ita', 'fro', 'uke'], num = L => L.reduce((a, s) => a + (s.n || 1), 0);
/* 腕の帯。うすい印は、これから伸びる先 */
const ude = (t, s) => `<span class="mt">${t}<b>${Math.round(s.skill)}</b><i style="--w:${cl(s.skill, 0, 100)}%${s.tal ? `;--t:${cl(s.tal, 0, 100)}%` : ''}"></i></span>`, UN = { naka: 'もてなす腕', ita: '料理の腕', fro: '受付の腕', uke: 'そうじの腕' };
const grp = s => s.n > 1 ? `<small class="gr">と、ほか${s.n - 1}人</small>` : '';

/* ── 名簿 ── */
/* 今夜、何部屋まで受けられるか：灯りのついた窓が、手の足りる部屋 */
function mado(S) {
  const c = G.capacity(S), W = S.inn.rooms - S.inn.brk, T = ['平日', '休みの前の日', '連休'];
  return `<div class="mdr${W > 34 ? ' big' : ''}">${T.map((t, i) => { const v = Math.min(W, Math.max(0, Math.round(c.cap[i]))), ng = v < W; return `<div class="${ng ? 'ng' : ''}"><span>${t}</span><p aria-hidden="true">${`<i class="on"></i>`.repeat(v)}${'<i></i>'.repeat(W - v)}</p><b>${v}<small>／${W}室</small></b><em>${ng ? `${D.ROLES[c.why[i]].s}の手が足りない` : '全部、受けられる'}</em></div>`; }).join('')}</div>`;
}
const SRC = { hello: 'ハローワークから', site: '求人サイトから', resort: '季節のアルバイト', haken: '派遣の会社から', toku: '海外からの人を支える会社から', agent: '人材紹介から', friend: 'うちで働く人の紹介' };
function person(S, s, U) {
  const [mi, md] = moodOf(s.mood), wn = G.wageNow(S, s.role, s.yrs) * (D.HIRE[s.src]?.k || 1), lo = s.wage < wn * .97, nx = s.start > S.m, lf = s.to ? s.to - S.m : 99, off = S.flags['off_' + s.id] > S.m, op = U.pr === s.id, out = s.role === 'ita' && s.ind > 58, can = s.role === 'ita' && !nx && lf > 8 && !G.boss(S);
  return `<div class="pr${op ? ' op' : ''}${s.mood < 42 ? ' bad' : ''}" id="pr_${s.id}"><button class="p0" data-a="pr|${s.id}" aria-expanded="${op}">${PT(staffFace(s))}<span class="nm"><b>${esc(s.name)}</b>${grp(s)}<small>${s.age}歳・${s.yrs < 1 ? 'はじめて' : `${Math.round(s.yrs)}年め`}</small></span><span class="tgs">${s.boss ? '<em class="bs">板長</em>' : ''}${nx ? `<em>${ymN(s.start - S.m)}後から</em>` : ''}${lf < 9 ? `<em>あと${Math.max(0, lf)}か月まで</em>` : ''}${off ? '<em class="r">お休み中</em>' : ''}${s.src === 'haken' ? '<em>派遣</em>' : ''}</span><span class="md m${mi}">${md}</span></button>${op ? `<div class="bd">${ude(UN[s.role], s)}<span class="mt${s.mood < 42 ? ' lo' : ''}">気持ち<b>${Math.round(s.mood)}</b><i style="--w:${cl(s.mood, 0, 100)}%"></i></span><p>月給 <b>${man(s.wage)}</b>${s.n > 1 ? `（1人）` : ''}${lo ? `<span class="r">　この街のふつうは、約${man(wn)}</span>` : ''}</p>${out ? `<p class="wn">よく外を見ています。自分の店のことを、考えているようです。</p>` : ''}${s.mood < 42 ? '<p class="wn">やめたそうにしています。</p>' : ''}<div class="f"><button class="sub" data-a="raise|${s.id}|10000">月給を1万円上げる</button>${can ? `<button class="sub" data-a="boss|${s.id}">板長にする（給料2割ふえる）</button>` : ''}<button class="lk" data-a="fire|${s.id}">${U.fire === s.id ? 'もう一度押すと、やめてもらう（1か月分の給料をはらう）' : 'やめてもらう'}</button></div></div>` : ''}</div>`;
}
function team(S, U) {
  const L = S.staff, all = L.reduce((a, s) => a + s.wage * (s.n || 1), 0), l = last(S), up = 3 - (S.m - (S.flags.upAll ?? -9));
  return sec('今夜の手', `<p class="ld">いまの人数で、1晩に何部屋まで受けられるか。灯りのついた窓が、手の足りる部屋です。</p>${mado(S)}${l && l.ov > 1 ? `<p class="wn">先月は、手の足りない部屋が${n0(l.ov)}ありました。残業でこなしています。</p>` : ''}<button class="lk" data-a="go|hito|boshu">人をさがす</button>`)
    + RK.map(k => { const A = L.filter(s => s.role === k); return sec(D.ROLES[k].s, `<p class="ld">${D.ROLES[k].d}</p>${A.length ? A.sort((a, b) => (b.boss || 0) - (a.boss || 0) || b.skill - a.skill).map(s => person(S, s, U)).join('') : `<p class="wn">だれもいません。${k === 'ita' ? '夕食は、仕出し屋さんにたのんでいます。' : 'あなたと家族で、なんとかしています。'}</p>`}`, 'rs'); }).join('')
    + sec('給料', `<dl class="kv"><dt>働く人</dt><dd>${num(L)}人</dd><dt>給料の合計</dt><dd>月 ${man(all)}（ほかに、会社がはらう保険が約15%）</dd></dl><div class="f"><button class="sub" data-a="up|3"${up > 0 ? ' disabled' : ''}>全員、3%上げる<small>月 ＋${man(all * .03 * G.SOC)}</small></button><button class="sub" data-a="up|5"${up > 0 ? ' disabled' : ''}>全員、5%上げる<small>月 ＋${man(all * .05 * G.SOC)}</small></button></div>${up > 0 ? `<p class="nt">そろって上げられるのは、3か月に1回。あと${up}か月。</p>` : ''}${factCard('yameru1nen')}${factCard('saitei')}`);
}

/* ── さがす ── */
const SAY = {
  naka: ['着物を着て、働いてみたかったんです', '前の宿は、昼の休みに、行く所がありませんでした', '孫に、仕事をしている所を見せたくて', 'ふとんを敷くのは、早いほうです', '求人の文と、ほんとうの休みは、同じですか', '人の顔と名前は、すぐ覚えます', '朝は強いです。夜も、まあまあ', '「また来るね」と、言われてみたくて'],
  ita: ['だしのにおいがする朝が、好きです', '前の店は、夜の11時まででした', '若い人に、包丁のとぎ方を教えたいんです', '魚は、おろせます。山の物は、これから覚えます', '休みの日は、ちゃんと休めますか', 'いつか、自分の店を持ちたいんです', '朝の5時なら、もう起きています', '献立を、まかせてもらえますか'],
  fro: ['電話の声だけは、ほめられます', '前のホテルは、夜の番が月に10回でした', '定年まで、駅の窓口にいました', '予約の画面は、さわったことがあります', '求人の文と、ほんとうの休みは、同じですか', '送りむかえの車、運転できます', '怒っている人の話を聞くのは、苦手ではないです', 'この街の道なら、何を聞かれても答えられます'],
  uke: ['体を、動かしていたいんです', '子どもが学校にいる間だけ、働けます', '畳は、目にそって掃く。母に教わりました', '10時から3時なら、毎日来られます', '土曜は、休めますか', '髪の毛1本、見のがしません', '家が、すぐそこなんです', '前の所は、1人で12部屋でした'],
  gk: ['日本の旅館の本を、読みました', '朝ごはんの魚が、おいしかったので', '字は、これから覚えます。名前は、もう書けます', '家族に、宿の写真を送りたいです'],
};
const COND = { high: '月給を高めに', sat: '土曜は、休みたい', dorm: '住む部屋がほしい' };
const offers = (S, c) => { const L = []; for (const a of [0, 10000, 20000, 30000]) { const y = G.yes(S, c, a); if (!L.length || y - L[L.length - 1][1] >= .015) L.push([a, y]); } return L; };
function candCard(S, c) {
  const op = offers(S, c), poor = c.fee > S.cash, tm = c.mon ? `${c.mon}か月だけ` : '';
  return `<div class="cd"><div class="hd2">${PT(staffFace(c), 'l')}<div><p class="n"><b>${esc(c.name)}</b>${grp(c)}<small>${c.age}歳・${D.ROLES[c.role].n}${c.yrs >= 1 ? `・この仕事 ${Math.round(c.yrs)}年` : '・この仕事は、はじめて'}</small></p><q>${c.gk ? SAY.gk[c.say % 4] : SAY[c.role][c.say % 8]}</q><p class="nt">${SRC[c.src] || ''}${tm ? `・${tm}` : ''}${c.src === 'toku' ? '・来るのは、半年ほど先' : ''}</p></div></div>
${ude(UN[c.role], c)}<dl class="kv"><dt>月給</dt><dd><b>${man(c.wage)}</b>${c.n > 1 ? '（1人）' : ''}</dd>${c.cond ? `<dt>たのみたいこと</dt><dd>${COND[c.cond]}</dd>` : ''}${c.fee ? `<dt>紹介の会社へ</dt><dd class="r">${man(c.fee)}</dd>` : ''}${c.src === 'toku' ? `<dt>支える会社へ</dt><dd>はじめに ${man(D.HIRE.toku.once * (c.n || 1))}・毎月 ${man(D.HIRE.toku.keep * (c.n || 1))}</dd>` : ''}</dl>
<div class="ofr"><small>${poor ? '紹介の会社にはらうお金が、たりません' : op.length > 1 ? 'いくらで、来てほしいと伝える？（来てくれる見こみ）' : '来てほしいと、伝える？（来てくれる見こみ）'}</small>${op.map(([a, y]) => `<button data-a="take|${c.id}|${a}"${poor ? ' disabled' : ''}><b>${a ? '＋' + man(a) : op.length > 1 ? 'そのまま' : 'お願いする'}</b><i style="--w:${y * 100}%"></i><span>${pct(y)}</span></button>`).join('')}</div><button class="lk" data-a="no|${c.id}">見送る</button></div>`;
}
const FN = { pay: '月給', shift: '中抜けがあるか', close: '休館日があるか', rep: '働きやすさの評判', place: 'この街の、働く人の数', look: '写真と、ネットでの見え方', dorm: '住む部屋', month: '人が動く季節か', rival: 'ほかの宿の求人', year: '年々へる、働き手' };
function hireBox(S, U, k) {
  const R = D.ROLES[k], h = S.pol.hire[k] || 'off', on = h !== 'off', n = num(S.staff.filter(s => s.role === k)), w = S.pol.w[k], mw = G.wageNow(S, k), f = S.fun?.[k], op = U.hire === k, P = G.pull(S, k), ef = Object.entries(P).filter(x => Math.abs(x[1] - 1) > .03).sort((a, b) => a[1] - b[1]), W = Object.keys(D.HIRE).filter(x => D.HIRE[x].p[k]);
  return `<div class="hb2${on ? ' on' : ''}${op ? ' op' : ''}"><button class="h" data-a="hb|${k}" aria-expanded="${op}"><b>${R.n}</b><span>いま${n}人</span><em>${on ? D.HIRE[h].n.replace(/（.*/, '') + 'でさがす' : 'さがしていない'}</em></button>${op ? `<div class="bd">${seg([['off', 'さがさない', ''], ...W.map(x => [x, D.HIRE[x].n, `${D.HIRE[x].cost ? `月${man(D.HIRE[x].cost)}。` : ''}${D.HIRE[x].d}`])], h, 'hire|' + k, 'v')}
<div class="off"><span>求人に書く月給</span>${stp(man(w), 'offer|' + k, 5000)}<small>この街のふつうは、約${man(mw)}${w > mw * 1.02 ? `。${man(w - mw)}、高い` : w < mw * .98 ? `。<b class="r">${man(mw - w)}、安い</b>` : ''}</small></div>
${f && on ? `<div class="fun"><span><b>${n0(f.seen)}</b>見た人</span><i></i><span><b>${n0(f.open)}</b>くわしく見た人</span><i></i><span class="${f.n ? '' : 'z'}"><b>${f.n}</b>返事をくれた人</span></div><p class="nt">さがし始めて、${f.mon}か月め。</p>` : ''}
${h3('応募の来やすさに、きいているもの')}<div class="pul">${ef.map(([q, v]) => `<span>${FN[q]}</span><i class="${v < 1 ? 'm' : 'p'}" style="--w:${Math.min(48, Math.abs(v - 1) * 62)}%"></i><b class="${v < 1 ? 'r' : ''}">${v.toFixed(2)}倍</b>`).join('')}</div></div>` : ''}</div>`;
}
function boshu(S, U) {
  const sd = S.said;
  return (S.cand.length ? sec('返事が来た', `<p class="ld">待ってくれるのは、今月だけです。</p>${S.cand.map(c => candCard(S, c)).join('')}`, 'cds') : '') + (sd ? `<p class="sd ${sd.ok ? 'ok' : 'no'}">${sd.ok ? `${esc(sei(sd.name))}さんは、「よろしくお願いします」と言ってくれました。` : `${esc(sei(sd.name))}さんからは、「ほかに決まりました」と電話がありました。`}</p>` : '')
    + sec('人をさがす', `<p class="ld">接客の仕事をさがす人1人に、求人は2件より多くあります。</p>${mado(S)}${RK.map(k => hireBox(S, U, k)).join('')}${factCard('kyujin')}${factCard('tarinai')}`) + sec('来てもらうには', ['haken', 'gaikokujin', 'kiita_te'].map(k => factCard(k)).join(''));
}

/* ── 働き方 ── */
/* 宿の1日：上は宿の仕事、下は1人の仲居さんの1日 */
function ichinichi(S) {
  const X = h => (h - 5) / 17.5 * 100, B = (a, b, t, c = '') => `<i class="${c}" style="--x:${X(a)}%;--w:${X(b) - X(a)}%">${t}</i>`, s = S.pol.shift, din = S.pol.din;
  return `<div class="ich"><div class="rw tk"><span></span><div>${[6, 9, 12, 15, 18, 21].map(h => `<b style="--x:${X(h)}%">${h}時</b>`).join('')}</div></div><div class="rw"><span>宿の仕事</span><div>${B(7, 9, '朝食', 'a')}${B(9, 10.5, '送り', 'b')}${B(10.5, 15, 'そうじ', 'c')}${B(15, 18, 'むかえ', 'b')}${B(18, din ? 20 : 21, '夕食', 'a')}</div></div>${s ? `<div class="rw"><span>早番の人</span><div>${B(6, 15, '続けて8時間', 'me')}</div></div><div class="rw"><span>おそ番の人</span><div>${B(13, 22, '続けて8時間', 'me')}</div></div>` : `<div class="rw"><span>1人の仲居さん</span><div>${B(6.5, 10, '3時間半', 'me')}${B(10, 15, '昼の5時間（中抜け）', 'gap')}${B(15, din ? 20 : 21, din ? '5時間' : '6時間', 'me')}</div></div>`}</div>${s ? '' : `<p class="nt">働く時間は、合わせて${din ? '8時間半' : '9時間半'}。1日8時間をこえた分には、残業のお金がいります。</p>`}`;
}
const has = (S, k) => G.can(S, k);
function kata2(S, U) {
  const L = k => D[k].map((x, i) => [i, x.n, x.d]);
  return sec('休館日', `<p class="ld">空いている夜を閉めて、全員で休む。その分の人手が、開ける夜にまわるので、人の足りない宿では、かえって多くの部屋を開けられます（週に2日まで。3日からは、それ以上ふえません）。</p>${choose(S, U, 'close', '', L('CLOSE'))}${factCard('kyukan')}${factCard('yameru_heru')}`)
    + sec('宿の1日', `${ichinichi(S)}${choose(S, U, 'shift', '働く時間', L('SHIFT'))}${factCard('nakanuke')}`)
    + sec('夕食の時間', `${choose(S, U, 'din', '', L('DIN'))}${factCard('heyashoku_yame')}`)
    + sec('話を聞く', `${choose(S, U, 'meet', '', [[0, 'とくに、しない', '言いたいことは、やめる日に聞くことになる'], [1, '毎月、1人ずつと話す', 'あなたの体力を2.5つかう。気持ちが、下がりにくくなる']], { no: 1 })}`)
    + sec('働きやすさ', `<div class="wr0"><i style="--x:${cl(S.wr, 2, 98)}%"><b>${Math.round(S.wr)}</b></i></div><p class="nt">まわりの宿の人は、だいたい50。休館日・中抜け・給料・住む部屋で、変わります。高いほど、応募が来て、やめる人がへります。</p>${factCard('kyukan35')}`);
}

/* ── あなた ── */
function mine(S) {
  const hp = G.hpPlan(S), o = S.own, rows = [], VB = /（業者と打ち合わせ）$/; for (const x of hp.it) { const g = VB.test(x[0]) && rows.find(r => r.g); if (g) { g.n = Math.round((g.n + x[1]) * 10) / 10; g.g++; } else rows.push({ t: x[0], n: x[1], g: VB.test(x[0]) ? 1 : 0 }); }
  const mx = Math.max(...rows.map(r => Math.abs(r.n)), 1), left = 6 - (S.m - (S.flags.rest ?? -9)), bz = [8, 12, 1, 5].includes(G.month(S.m)), down = (S.sick || []).filter(x => x > S.m - 30).length;
  return sec('あなたの体力', `<div class="me1">${PT(ownerFace(S), 'l')}<div><p class="hpv"><b class="${o.hp < 30 ? 'r' : ''}">${Math.round(o.hp)}</b><u></u><span>来月 <b class="${hp.end < 25 ? 'r' : ''}">${Math.round(hp.end)}</b></span></p><i class="hb0 l"><i style="--w:${o.hp}%"></i></i></div></div><ul class="hpl">${rows.sort((a, b) => a.n - b.n).map(r => `<li><span>${r.g > 1 ? `業者との打ち合わせ（${r.g}件）` : esc(r.t)}</span><i class="${r.n > 0 ? 'p' : ''}" style="--w:${Math.abs(r.n) / mx * 100}%"></i><b>${r.n > 0 ? '＋' : '−'}${Math.abs(r.n)}</b></li>`).join('')}</ul>${down ? `<p class="wn">この2年半で、${down}回倒れています。3回目になると、宿をつづけられません。</p>` : ''}<div class="rst"><p><b>3日だけ、どこかへ行く</b><small>体力が24もどる。働く人の気持ちも、少しほぐれる。半年に1回だけ</small></p><button class="sub" data-a="rest"${left > 0 || bz ? ' disabled' : ''}>${left > 0 ? `あと${left}か月は休めない` : bz ? 'この月は休めない' : '休む'}</button></div><p class="nt">休館日を作ると、あなたの体力も、毎月もどるようになります。<button class="lk" data-a="go|hito|kata2">働き方へ</button></p>`)
    + sec('あなたの腕', `<div class="mts">${[['もてなし', o.omo, '口コミと、常連さん'], ['人をまとめる力', o.mng * 100, '働く人の育ち方・続き方'], ['ネットの腕', o.web * 100, '自分でやる集客の、仕上がり'], ['宿の知られ方', S.fame * 100, '名前で調べる人・取材・求人']].map(([t, v, d]) => `<span class="mt" data-tip="${d}|${t}">${t}<b>${Math.round(v)}</b><i style="--w:${cl(v, 0, 100)}%"></i></span>`).join('')}</div>`)
    + sec('毎月つづける', Object.keys(D.STUDY).map(k => { const A = D.STUDY[k], on = S.pol.st[k], paid = S.flags['in_' + k]; return `<div class="itm${on ? ' on' : ''}"><p><b>${A.n}</b><small>${A.d}</small><span>${A.once && !paid ? `はじめに ${man(A.once)}・` : ''}${A.mon ? `毎月 ${n0(A.mon)}円・` : 'お金はかからない・'}体力 ${A.hp < 0 ? '＋' + -A.hp : '−' + A.hp}</span></p><button class="sub" data-a="st|${k}"${!on && A.once && !paid && S.cash < A.once ? ' disabled' : ''}>${on ? 'やめる' : 'はじめる'}</button></div>`; }).join(''))
    + sec('みんなで学ぶ', `<p class="ld">同時にできるのは、2つまで。</p>${Object.keys(D.COURSE).map(k => { const C = D.COURSE[k], done = S.own.u[k], p = S.proj.find(p => p.k === k), poor = S.cash < C.cost; return `<div class="itm${done ? ' done' : p ? ' on' : ''}"><p><b>${C.n}</b><small>${C.d}</small><span>${C.cost ? man(C.cost) : 'お金はかからない'}・${C.mon}か月・体力 −${C.hp}</span>${p ? `<i class="prg" style="--w:${cl(100 - (p.end - S.m) / C.mon * 100, 4, 100)}%"></i>` : ''}</p>${done ? '<em>できた</em>' : `<button class="sub" data-a="crs|${k}"${p || poor || S.proj.length > 1 ? ' disabled' : ''}>${p ? `あと${Math.max(1, p.end - S.m)}か月` : poor ? 'お金がたりない' : S.proj.length > 1 ? 'いまは2つまで' : 'はじめる'}</button>`}</div>`; }).join('')}`) + factCard('kasuhara');
}
export const pHito = (S, U) => { const s = U.sub.hito; return subs('sub', s, [['team', '名簿'], ['boshu', 'さがす', S.cand.length], ['kata2', '働き方'], ['me', 'あなた']]) + (s === 'boshu' ? boshu(S, U) : s === 'kata2' ? kata2(S, U) : s === 'me' ? mine(S) : team(S, U)); };
