// 生徒のページ：学年の階段・3月のがけ・名ぼと1人ずつの札・受け入れる学年・講習・志望校・コース
import * as D from './data.js'; import * as G from './engine.js'; import { cliff, feeOf } from './advise.js'; import { factCard } from './u2.js';
import { esc, n0, yen, man, cl, last, PT, kidFace, seg, h2, bar, ymN, sei, CH } from './u.js'; import { stair, han } from './lamp.js';
const GN = g => D.GR[g].n, dv = v => (Math.round(v * 10) / 10).toFixed(1);
export const openG = S => ['e', 'e', 'e', 'j', 'j', 'j', 'h', 'h', 'h'].map(b => G.teach(S, b) ? 1 : 0);
export const kaidan = (S, o = {}) => stair(G.nG(S), { open: openG(S), ak: G.akari(S)?.gr, lastG: 5, town: .3, ...o });
/* 3月に、いなくなる子。棒＝いまの人数と、4月に残る人数 */
export function gakeBox(S) {
  const c = cliff(S), n = S.st.length; if (!c || !c.n) return ''; const stay = n - c.n, mx = Math.max(n, 1), lost = S.st.filter(s => s.gr === 8 || s.gr === 5).reduce((a, s) => a + feeOf(S, s), 0), mo = G.month(S.m);
  return `<div class="gake"><h3>${c.left ? `3月まで、あと${c.left}か月` : 'この3月に'}</h3><div class="gk"><span>いま</span><i style="--w:${n / mx * 100}%;--v:${c.n / mx * 100}%"></i><b>${n}人</b><span>4月</span><i class="a" style="--w:${stay / mx * 100}%"></i><b>${stay}人</b></div><p class="le">卒業するのは、<b>${c.j3 ? `中3の${c.j3}人` : ''}${c.j3 && c.n - c.j3 ? 'と、' : ''}${c.n - c.j3 ? `高3の${c.n - c.j3}人` : ''}</b>。だれも入らなければ、4月からの月謝は、<b class="r">毎月 ${man(lost)}</b>へります。${c.ko ? '中3の何割かは、高校の部に残ってくれます。' : ''}${mo >= 9 || mo <= 3 ? '' : '春に入る子を、いまから考えておきましょう。'}</p></div>`;
}
const FL = { '': 'みんな', z: '気になる子', g5: '中3', new: '入ったばかり' };
const SG = ['', '返事が、みじかくなりました。やめたい気持ちが、出てきているのかもしれません。', 'おうちの人から、「少し考えていて」と言われました。このままだと、来月やめそうです。'];
const src = s => s.src === 'koe' ? 'はじめの日から' : s.sp === 'akari' ? '雨の夜、窓の灯りを見て' : CH[s.src] ? CH[s.src] + (s.src === 'near' ? '' : /^(map|seo|ai|por|flyer|sns|open)$/.test(s.src) ? 'で知って' : 'から') : '近所で聞いて';
export const teacher = (S, s) => s.t === 'me' ? 'あなた' : S.staff.find(t => t.id === s.t)?.name.concat('先生') || 'まだ決まっていない';
const chip = (S, s, sel) => { const k = G.signK(S, s), up = s.lv - s.v0; return `<button class="kd ${k ? 'w' + k : ''} ${sel ? 'sel' : ''} ${s.sp === 'akari' ? 'ak' : ''}" data-a="kid|${s.i}" aria-pressed="${sel}">${PT(kidFace(s), 's')}<b>${esc(s.n)}</b><small>${GN(s.gr)}</small><em class="${up >= .5 ? 'p' : up <= -.5 ? 'm' : ''}">${up >= .5 ? '↑' : up <= -.5 ? '↓' : '→'}${Math.abs(up).toFixed(1)}</em></button>`; };
/* 1人の札 */
function kidCard(S, s) {
  const k = G.signK(S, s), up = s.lv - s.v0, mn = S.flags.mm === S.m ? S.flags.mn : 0, did = s.mm === S.m, full = mn >= 4, X = v => cl((v - 28) / 50 * 100, 0, 100), fr = s.fr && G.byKid(S, s.fr), mo = G.month(S.m), gp = s.gr === 5 && s.goal != null, p = gp ? G.passP(s) : 0;
  return `<div class="kc ${s.sp === 'akari' ? 'ak' : ''}" id="kc"><div class="hd2">${PT(kidFace(s), 'l')}<div class="x"><b class="n">${s.sp === 'akari' ? '月野 あかり' : esc(s.n) + 'さん'}</b>　${GN(s.gr)}${s.chu ? '　<em class="tg">中学受験</em>' : ''}<br><span class="nz">${ymN(Math.max(1, S.m - s.m0))}・${src(s)}</span>
<div class="hv1"><small>学力（偏差値）</small><span class="rg"><i style="left:${X(Math.min(s.v0, s.lv))}%;width:${Math.max(1, X(Math.max(s.v0, s.lv)) - X(Math.min(s.v0, s.lv)))}%" class="${up < 0 ? 'm' : ''}"></i><u style="left:${X(s.v0)}%"></u><s style="left:${X(s.lv)}%"></s></span><span>入った時 ${dv(s.v0)} → いま <b>${dv(s.lv)}</b>${Math.abs(up) >= .1 ? `<em class="${up < 0 ? 'r' : 'g'}">${up > 0 ? '＋' : '−'}${Math.abs(up).toFixed(1)}</em>` : ''}</span></div>${bar('やる気', s.mot * 100, s.mot < .35 ? 'lo' : '')}${bar('満足', s.sat, s.sat < 45 ? 'lo' : '')}</div></div>
<div class="kv c3"><div>教えている先生<b>${esc(teacher(S, s))}</b></div><div>週の授業<b>${s.k}コマ</b></div><div>月謝<b>${yen(feeOf(S, s))}</b></div></div>${fr ? `<p class="s nz">${esc(fr.n)}さんの友だちです。いっしょに来て、いっしょにやめることがあります。</p>` : ''}${k ? `<p class="sgn">${SG[k]}</p>` : ''}
${gp ? `<div class="goal"><div>${han(G.hantei(p), 'l')}</div><div><small>志望校</small><b>${G.goalN(s.goal)}</b><span class="nz">このままで、受かる見こみ ${Math.round(p * 100)}%</span></div>${mo === 3 ? '' : `<div class="f"><button class="sub" data-a="goal|${s.i}|-3"${s.goal <= 36 ? ' disabled' : ''}>1つ下げる</button><button class="sub" data-a="goal|${s.i}|3"${s.goal >= 71 ? ' disabled' : ''}>1つ上げる</button></div>`}</div>` : s.gr === 5 && mo >= 4 && mo < 11 ? '<p class="s nz">志望校は、11月に決めます。</p>' : ''}
<div class="f"><button class="sub go2" data-a="men|${s.i}"${did || full ? ' disabled' : ''}>${did ? '今月、もう話しました' : full ? '今月は、4人と話しました' : `${s.sp === 'akari' ? 'あかりさん' : esc(s.n) + 'さん'}と、10分話す`}</button><span class="nz s">体力 −1.6。やる気と満足が上がる。月に4人まで（あと${4 - mn}人）</span></div></div>`;
}
function meibo(S, U) {
  const f = U.kf || '', gr = U.gr, L = [...S.st].filter(s => gr != null ? s.gr === gr : f === 'z' ? G.signK(S, s) > 0 || s.sat < 45 : f === 'g5' ? s.gr === 5 : f === 'new' ? S.m - s.m0 <= 2 : 1).sort((a, b) => (b.sp === 'akari') - (a.sp === 'akari') || G.signK(S, b) - G.signK(S, a) || b.gr - a.gr || a.i - b.i), cut = U.kall ? L : L.slice(0, 36), z = S.st.filter(s => G.signK(S, s) > 0).length, sel = L.find(s => s.i === U.kid);
  return h2('名ぼ', gr != null ? `${GN(gr)}　${L.length}人` : `${S.st.length}人`) + `<div class="fl">${Object.entries(FL).map(([k, t]) => `<button data-a="kf|${k}" aria-pressed="${gr == null && f === k}">${t}${k === 'z' && z ? `<em>${z}</em>` : ''}</button>`).join('')}</div>${L.length ? `<div class="kds">${cut.map(s => chip(S, s, s.i === U.kid)).join('')}</div>${L.length > cut.length ? `<p class="ctr"><button class="lk" data-a="kall">のこり${L.length - cut.length}人も見る</button></p>` : ''}` : `<p class="le">${gr != null ? `${GN(gr)}の子は、まだいません。` : f === 'z' ? '気になる子は、いまはいません。' : 'まだ、だれもいません。'}</p>`}${sel ? kidCard(S, sel) : L.length ? '<p class="s nz ctr">名前を押すと、その子の札がひらきます。矢じるしは、入った時からの、学力ののび。</p>' : ''}`;
}
/* 受け入れる学年・コース */
const tgl = (on, a, l) => `<button class="tgl" data-a="${a}" aria-pressed="${!!on}" aria-label="${l}"></button>`;
export const lack = (S, k) => { const M = D.MENU[k]; return [M.need && !S.own.u[M.need] ? D.COURSE[M.need].n : '', M.gear && !S.shop.gear[M.gear] ? D.EQUIP[M.gear].n : ''].filter(Boolean); };
function kosu(S, k) {
  const M = D.MENU[k], ok = G.can(S, k), on = ok && (k === 'teiki' ? S.pol.menu.teiki : S.pol.menu[k] !== 0), n = k === 'chu' ? S.st.filter(s => s.chu).length : k === 'ko' ? S.st.filter(s => s.gr > 5).length : k === 'hiru' ? Math.round(S.side.hiru) : k === 'prog' ? Math.round(S.side.prog) : 0;
  return `<div class="shopit ${on ? 'on' : ok ? '' : 'ng'}"><div><b>${M.n}</b>${on && n ? `<em class="tg">${n}人</em>` : ''}<br><span class="nz">${M.d}</span>${M.price ? `<br><span class="s">1人 月${n0(M.price)}円</span>` : ''}${ok ? '' : `<br><span class="s r">${lack(S, k).join('・')}が、いります。</span>`}</div>${ok ? tgl(on, `menu|${k}`, `${M.n}を${on ? 'やめる' : '始める'}`) : `<button class="lk s" data-a="${M.need ? 'crsgo|' + M.need : 'tab|room'}">${M.need ? '学びに行く' : '教室へ'}</button>`}</div>`;
}
function how(S) {
  const P = S.pol, mo = G.month(S.m), nx = [3, 7, 8, 12, 1].map(m => [(m - mo + 12) % 12, m]).sort((a, b) => a[0] - b[0])[0];
  return h2('教える学年') + [['e', '小学生', '月謝は安いけれど、長くいてくれる'], ['j', '中学生', '塾にいちばん来る年ごろ。中3は、3月に卒業']].map(([b, n, d]) => `<div class="shopit ${P.open[b] ? 'on' : ''}"><div><b>${n}</b><br><span class="nz">${d}</span></div>${tgl(P.open[b], 'grade|' + b, n)}</div>`).join('') + kosu(S, 'ko') + factCard('tsuujuku')
    + h2('講習のすすめ方', `次は${nx[1]}月${nx[0] ? `（${nx[0]}か月後）` : ''}`) + seg(D.KOSHU.map((k, i) => [i, k.n, k.d]), P.koshu, 'pol|koshu', 'n3 tall') + `<p class="le">講習は、春・夏・冬にあります。中学生のふつうのコマ数は、7月に${D.KOMA[7]}、8月に${D.KOMA[8]}、12月に${D.KOMA[12]}、1月に${D.KOMA[1]}、3月に${D.KOMA[3]}。売上がふえる月ですが、先生もたくさん必要です。</p>${factCard('kaki_hi')}`
    + h2('志望校の決めかた', '11月に、中3の全員と決める') + seg(D.SHIBO.map((k, i) => [i, k.n, k.t]), P.shibo, 'pol|shibo', 'n3 tall')
    + h2('おうちの人との面談') + seg([[0, 'しない', '体力は、へりにくい'], [1, '学期に1回', 'ふつうの塾'], [2, '毎月、全員と', 'やめたい気持ちに、早く気づく。体力 −']], P.men, 'pol|men', 'n3 tall')
    + h2('コース') + ['chu', 'hiru', 'eiken', 'prog', 'teiki'].map(k => kosu(S, k)).join('') + factCard('futoko') + factCard('chu_juken');
}
export function pKids(S, U) {
  const l = last(S), c = U.ks || 'list';
  return `<div class="stb">${[['list', '階段と、名ぼ'], ['how', '学年・講習・コース']].map(([k, t]) => `<button data-a="ks|${k}" aria-pressed="${c === k}">${t}</button>`).join('')}</div>` + (c === 'how' ? how(S) : h2('学年の階段', '灯り1つが、生徒1人') + kaidan(S) + `<p class="le">4月になると、全員が1段あがります。${D.GR[5].n}（ピンクの段）は、3月に卒業します。段を押すと、その学年の子だけを見られます。</p>` + gakeBox(S) + (l ? '' : factCard('yameru_riyu')) + meibo(S, U) + (l ? factCard('yameru_riyu') : ''));
}
