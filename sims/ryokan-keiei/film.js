// 題名の映像：雪の夜。上は満室の宿、水にうつる宿だけが、3か月後。波の輪が広がって、うつった窓の灯りが1つずつ消えていく。はじめに絵を出し、用意ができたら動かす。
// 映像は、ゲームの宿と同じ形を、光を1本ずつ追いかけて描いたもの
import { fact } from './u2.js';
export const FILM = 1;   // 0にすると、宿の3Dを題名の絵に使う
const DIR = new URL('./film/', import.meta.url).href, W = 'w1';
// [何秒から, 何秒まで, 実データの札, みじかい言いかた]
export const CAP = [
  [.5, 3.5, 'ryokan_kazu', '日本の、旅館の数'],
  [3.9, 6.4, 'ota_wari', '予約サイトから来る、泊まり客'],
  [6.8, 9.3, 'fee_zenbu', '広告やポイントまで足した、予約サイトのお金'],
  [9.7, 12.2, 'atotsugi', 'あとつぎが決まっている旅館'],
  [12.6, 99, 'tousan', '2025年に、なくなった宿'],
];
const calm = () => matchMedia('(prefers-reduced-motion:reduce)').matches || navigator.connection?.saveData;
export class FilmView {
  constructor(el) {
    this.el = el; this.ok = true; this.k = ''; this.ci = -1; el.classList.add('fm');
    el.innerHTML = `<img alt="雪の夜の、満室の温泉旅館。川の水にうつる宿だけが、3か月後のまっくらな姿に変わっていく。" decoding="async"><video muted playsinline preload="none" tabindex="-1" aria-hidden="true"></video><button class="fcp" type="button" hidden></button><button class="ib fps" type="button">とめる</button>`;
    const q = s => el.querySelector(s); this.im = q('img'); this.v = q('video'); this.c = q('.fcp'); this.b = q('.fps'); this.v.muted = true;
    this.im.addEventListener('error', () => { this.im.hidden = true; }); this.im.addEventListener('load', () => { this.im.hidden = false; });
    this.b.addEventListener('click', e => { e.stopPropagation(); this.hold = !this.v.paused; this.hold ? this.v.pause() : this.go(); this.lab(); });
    this.v.addEventListener('playing', () => { el.classList.add('pl'); this.lab(); }); this.v.addEventListener('pause', () => this.lab()); this.v.addEventListener('ended', () => this.again());
    this.v.addEventListener('timeupdate', () => this.cap(this.v.currentTime)); this.pick(); this.ready = this.im.decode?.().catch(() => {}) || Promise.resolve();
  }
  pick() { const k = innerWidth >= 900 ? 'pc' : 'sp'; if (k === this.k) return; this.k = k; this.im.src = calm() ? `${DIR}${W}-end.webp` : `${DIR}${W}-${k}.webp`; }   // 形は正方形1つ。動きを止めている人には、さいごの絵
  src() { const a = this.v.canPlayType('video/mp4; codecs="av01.0.05M.08"') === 'probably' && !/iPhone|iPad/.test(navigator.userAgent); return `${DIR}${W}-${this.k}${a ? '-av1' : ''}.mp4`; }
  lab() { this.b.textContent = this.v.paused ? '動かす' : 'とめる'; }
  go() { const u = this.src(); if (this.v.src !== u) this.v.src = u; this.v.play().catch(e => { if (e.name === 'NotSupportedError' && u.includes('-av1')) { this.v.src = u.replace('-av1', ''); this.v.play().catch(() => this.lab()); } else this.lab(); }); }
  start() { clearTimeout(this.un); if (this.on) return; this.on = 1; this.pick(); this.cap(1); if (calm() || this.hold) return this.lab(); this.st = setTimeout(() => this.on && this.go(), 250); }
  stop() { this.on = 0; clearTimeout(this.st); clearTimeout(this.ag); this.v.pause(); this.un = setTimeout(() => { this.el.classList.remove('pl'); this.v.removeAttribute('src'); this.v.load(); }, 1500); }
  // さいごまで見たら、はじめの絵にもどって、もう一度
  again() { this.ag = setTimeout(() => { this.el.classList.remove('pl'); this.ag = setTimeout(() => { if (!this.on || this.hold) return; this.v.currentTime = 0; this.v.play().catch(() => {}); }, 1100); }, 1600); }
  cap(t) {
    const i = CAP.findIndex(c => t >= c[0] && t < c[1]); if (i === this.ci) return; this.ci = i; this.el.classList.toggle('z', i === CAP.length - 1); if (i < 0) { this.c.classList.remove('on'); return; }
    const [, , k, l] = CAP[i], f = fact(k); if (!f) return; const show = () => { this.c.hidden = false; this.c.dataset.a = 'src|' + k; this.c.innerHTML = `<span>${l}</span><b>${f.big}<i>${f.unit}</i></b><small>${f.org}　${f.y}</small>`; void this.c.offsetWidth; this.c.classList.add('on'); };
    if (this.c.classList.contains('on')) { this.c.classList.remove('on'); setTimeout(() => this.ci === i && show(), 380); } else show();
  }
  set() {} focus() {} safe() { this.pick(); }
}
