// 腕相撲の計算（めやす）。両ひじを結ぶ線のまわりに、2人の腕が1つになって回る、と考える
export const R_HAND = .29, END = 1.3, G = 9.8; const cl = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const BASE = 48; // ふつうの大人の、腕を内側へ回す力（N·m）。めやす
// phi：0=まっすぐ、+で青が勝つ向き
export const place = p => p >= 0 ? 1 - .12 * cl(p / END) : 1 - .5 * cl(-p / END) ** 1.3;   // 押しこまれた側は、力が出しにくい
export const torque = (str, phi, pull, tired) => BASE * str / 100 * place(phi) * (1 + .22 * pull) * (1 - .55 * tired);
export class Match {
  constructor(o) { Object.assign(this, { a: 100, b: 100, pull: 0, seed: 1 }, o); this.reset(); }
  reset() { this.phi = 0; this.w = 0; this.t = 0; this.fa = this.fb = 0; this.on = false; this.end = 0; this.Ta = this.Tb = 6; this.log = []; this._l = 0; this.s = Math.floor(this.seed * 9731) % 2147483647 || 1; for (let i = 0; i < 4; i++) this.rnd(); this.da = 1 + (this.rnd() + this.rnd() - 1) * .11; this.db = 1 + (this.rnd() + this.rnd() - 1) * .11; }
  rnd() { this.s = (this.s * 16807) % 2147483647; return this.s / 2147483647; }
  step(dt) {
    const { a, b, pull } = this; if (!this.on || this.end) { const k = Math.min(1, dt * 5), q = this.end ? .15 : .12; this.Ta += (BASE * q - this.Ta) * k; this.Tb += (BASE * q - this.Tb) * k; if (this.end) this.w = 0; return; }
    this.t += dt; const up = cl(this.t / .35), wa = 1 + .05 * Math.sin(this.t * 2.1 + this.seed) + .03 * Math.sin(this.t * 5.3), wb = 1 + .05 * Math.sin(this.t * 1.7 + this.seed * 2.3) + .03 * Math.sin(this.t * 6.1 + 1);
    this.Ta = torque(a, this.phi, pull, this.fa) * up * wa * this.da; this.Tb = torque(b, -this.phi, -pull, this.fb) * up * wb * this.db; const da = .034 * dt * up, ka = cl(this.Tb / Math.max(1, this.Ta), .6, 1.5), kb = cl(this.Ta / Math.max(1, this.Tb), .6, 1.5); this.fa = cl(this.fa + da * ka); this.fb = cl(this.fb + da * kb);
    this.w += ((this.Ta - this.Tb) / 1.1 - this.w * 15) * dt; this.phi += this.w * dt; if (this.hold) { this.phi = Math.max(-.2, Math.min(.2, this.phi)); this.fa = Math.min(this.fa, .2); this.fb = Math.min(this.fb, .2); } if (Math.abs(this.phi) >= END) { this.phi = Math.sign(this.phi) * END; this.end = Math.sign(this.phi); } if (this.t >= 40 && !this.end) this.end = 2; this._l += dt; if (this._l > .2 || this.end) { this._l = 0; this.log.push([this.t, this.Ta / R_HAND / G, this.Tb / R_HAND / G, this.phi * 57.3]); }
  }
}
export const run = o => { const m = new Match(o); m.on = true; while (!m.end) m.step(1 / 120); return m; };
