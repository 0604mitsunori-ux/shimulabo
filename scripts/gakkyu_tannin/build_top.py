"""トップの大きな告知「担任、はじめました。」を作る。
  python -X utf8 scripts/gakkyu_tannin/build_top.py          … シミュラボの index.html に入れる（何度でも同じ結果）
  python -X utf8 scripts/gakkyu_tannin/build_top.py --piyo F … ひよっこ用のHTML（絵は shimulabo.com から読む）を F に書き出す
"""
import hashlib, html, json, re, sys, urllib.parse
from pathlib import Path
from PIL import Image
R = Path(__file__).resolve().parents[2]; A = R / 'assets/gakkyu-top'
KS = [('rio', 'n', 0, 80), ('natsuki', 'j', 71, 79), ('taiga', 'n', 17.5, 88), ('hayato', 'j', 54, 85), ('aoi', 'j', 35, 80)]
ALT = {'rio': '腕を組む神崎りおさん', 'taiga': '鬼塚たいがさん', 'aoi': '学級委員の水野あおいさん', 'hayato': '笑っている大森はやとさん', 'natsuki': '笑っている早川なつきさん'}
# 文と増減の向きは、ゲームの中の出来事（data/ev_chara.js）と同じ
Q = [
 dict(k='hayato', f='j', t='授業中の、すべらない話', s='「日本で一番長い川は？」「先生のおせっきょう！」クラスが、どっとわいた。', c=[
  ['「座布団1枚。で、次に長い川は？」と乗ってから戻す', '「利根川！ ……あれ、おれ、知ってた」', '信頼 ↑|学力 ↑|ギスギス ↓', 'w'],
  ['笑いがおさまるまで、だまって待つ', '20秒で静かになった。長い20秒だった。', '信頼 ↑|ギスギス ↓', 'n'],
  ['「ふざけるなら、ろうかに立っていなさい」', 'ろうかから、変な顔が、窓ごしに見えている。クラスは、そちらしか見ていない。', '信頼 ↓|学力 ↓|ギスギス ↑', 's']]),
 dict(k='rio', f='n', t='りおさんの、目くばせ', s='発表の声に、りおさんが横を見る。横の子が、くすっと笑う。発表の声が、小さくなった。', c=[
  ['「今の、見えてたよ」とだけ、静かに言う', 'りおさんは、少しだけ、まゆを上げた。――この先生、見てる。', '道徳 ↑|ギスギス ↓', 'w'],
  ['全員の前で「人を笑うのは最低だ」としかる', '昼休み、女子の3分の2が、私と目を合わせない。', '信頼 ↓|ギスギス ↑', 'a'],
  ['見なかったことにする', '次の日、発表する人が、2人へった。', '道徳 ↓|ギスギス ↑', 'c']]),
 dict(k='aoi', f='n', t='「だいじょうぶです」', s='配り物、日直の手伝い、けんかの仲裁。「先生、これも、わたしがやっておきますね」', c=[
  ['「ありがとう。今日は、別の人にたのんでみよう」', '「え。……いいんですか？」肩から、見えない荷物が一つ、おりた。', '信頼 ↑|道徳 ↑|ギスギス ↓', 'w'],
  ['「助かる！ さすが！」', '「だいじょうぶ」と言う回数が、今日だけで5回目だ。', '体力 ↑', 'j'],
  ['「あおいさんを見習って」と、みんなの前でほめる', 'だれかが小さく「また、あおい」と言った。', '信頼 ↓|ギスギス ↑', 's']]),
 dict(k='taiga', f='a', t='つくえが、たおれる音', s='「こいつが！ おれの弟のこと、バカにした！！」4時間目。机が、横だおしになっている。', c=[
  ['間に入り「弟さんのことで怒ったんだね」と言う', '「……うん」。にぎっていた手が、ほどけた。', '信頼 ↑|ギスギス ↓', 'n'],
  ['「机をたおすとは、何ごとだ！！」と大声を出す', '私の声のほうが、机の音より大きかった。', '信頼 ↓|体力 ↓|ギスギス ↑', 's'],
  ['となりのクラスの先生をよび、別々に話を聞く', '「こっちは見とく。少し歩こうか」。1人で、かかえない。', '信頼 ↑|道徳 ↑|ギスギス ↓', 'c']]),
]
def ver(p): return hashlib.md5(p.read_bytes()).hexdigest()[:8]
def sprites():
    use = {}
    for k, f, *_ in KS: use.setdefault(k, set()).add(f)
    for d in Q: use[d['k']] |= {d['f']} | {c[3] for c in d['c']}
    keep = set()
    for k, fs in use.items():
        for f in fs:
            p = A / f'{k}_{f}.webp'; keep.add(p.name)
            if not p.exists(): Image.open(R / f'sims/gakkyu-tannin/img/c/{k}_{f}.webp').convert('RGBA').resize((420, 717), Image.LANCZOS).save(p, quality=82, method=6)
    for p in A.glob('*_*.webp'):
        if p.name not in keep: p.unlink()
def block(base, game, links, tag='h2', js=True):
    V = lambda n: f'{base}{n}?v={ver(A / n)}'
    e = html.escape; d0 = Q[0]
    ks = ''.join(f'<img data-k="{k}" src="{base}{k}_{f}.webp" alt="{ALT[k]}" width="420" height="717" loading="lazy" decoding="async" style="--x:{x}%;--h:{h}%;--b:0;z-index:{i + 1}">' for i, (k, f, x, h) in enumerate(KS))
    bs = ''.join(f'<button type="button" style="--n:{n};--r:{r}deg">{e(c[0])}</button>' for n, r, c in zip(('#ffef94', '#ffd3df', '#c6e6fb'), (-.7, .6, -.4), d0['c']))
    data = json.dumps(Q, ensure_ascii=False).replace('<', '\\u003c').replace('&', '\\u0026')
    out = f'''  <div class="gk" id="gakkyuTop" role="region" aria-labelledby="gakkyuTopT" data-base="{base}">
    <div class="gk-box">
      <picture class="gk-bg"><source media="(max-width:820px)" srcset="{V('bg-s.webp')}"><img src="{V('bg.webp')}" alt="" width="1800" height="900" decoding="async"></picture>
      <div class="gk-in"><p class="gk-k">学級担任シミュレーションゲーム</p>
        <{tag} id="gakkyuTopT">担任、<b>はじめました。</b></{tag}>
        <p class="gk-l">くじ引きで決まった30人。<br>学級崩壊させずに、3月まで行けるか。</p>
        <div class="gk-a"><a class="gk-go" href="{game}">ゲームをはじめる</a><small>無料・登録なし<br>{links}</small></div></div>
      <div class="gk-ks">{ks}</div>
      <div class="gk-q"><div><small>ためしに1問</small><h3>{e(d0['t'])}</h3><p class="gk-s">{e(d0['s'])}</p></div>
        <div class="gk-c">{bs}</div>
        <div class="gk-r" aria-live="polite"><div><p class="gk-o"></p><div class="gk-e"></div></div><div class="gk-b"><a href="{game}">この続きを、1年分</a><button type="button" class="gk-nx">べつの子の1問</button></div></div></div>
      <script type="application/json">{data}</script>
    </div>
  </div>'''
    return out + (f'\n  <script src="{V("top.js")}" defer></script>' if js else '')
def font_url():
    s = ''.join(re.findall(r'[^\x00-\x20]', '学級担任シミュレーションゲームはじめました。、くじ引きで決まった30人学級崩壊させずに月まで行けるか。をはじめるためしに1問この続きを、年分べつの子の' + json.dumps(Q, ensure_ascii=False)))
    return 'https://fonts.googleapis.com/css2?family=Klee+One:wght@600&display=swap&text=' + urllib.parse.quote(''.join(sorted(set(s))))
if __name__ == '__main__':
    sprites()
    if '--piyo' in sys.argv:
        Path(sys.argv[sys.argv.index('--piyo') + 1]).write_text(block('https://shimulabo.com/assets/gakkyu-top/', '/gakkyu-tannin-simulation/', 'スマホでも遊べる', js=False), encoding='utf-8', newline='\n')
        print(len(font_url())); sys.exit()
    p = R / 'index.html'; h = p.read_text(encoding='utf-8')
    h = re.sub(r'  <!-- gakkyu-top:start -->.*?<!-- gakkyu-top:end -->\n', '', h, flags=re.S); h = re.sub(r'<link rel="stylesheet" href="assets/gakkyu-top/top\.css[^>]*>\n<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?family=Klee[^>]*data-gk>\n', '', h)
    m = '  <!-- hatsukoi-top:start -->\n'; assert h.count(m) == 1
    h = h.replace(m, '  <!-- gakkyu-top:start -->\n' + block('assets/gakkyu-top/', 'sims/gakkyu-tannin/', 'スマホでも遊べる') + '\n  <!-- gakkyu-top:end -->\n' + m)
    c = '<link rel="stylesheet" href="assets/hatsukoi-top/top.css'; assert h.count(c) == 1
    h = h.replace(c, f'<link rel="stylesheet" href="assets/gakkyu-top/top.css?v={ver(A / "top.css")}">\n<link rel="stylesheet" href="{html.escape(font_url())}" media="print" onload="this.media=\'all\'" data-gk>\n' + c)
    if 'sims/gakkyu-tannin/"' not in h.split('<!-- gakkyu-top:end -->')[1]:
        card = '''    <a class="sim-card" data-cat="teacher" href="sims/gakkyu-tannin/">
      <div class="thumb" style="background:linear-gradient(135deg,#e8f3ea,#cfe3d4)"><span class="emoji">🏫</span></div>
      <div class="body"><div class="cat">教員・先生</div><h3>担任、はじめました。学級担任シミュレーションゲーム</h3><p>くじ引きで決まった30人のクラスを、1年間受けもつ。毎週の出来事と掲示物を選んで、学級崩壊させずに3月まで行けるか。3Dの教室つき。</p><span class="go">触ってみる →</span></div>
    </a>
'''
        k = '    <a class="sim-card" data-cat="love" href="sims/hatsukoi-school/">\n'; assert h.count(k) == 1; h = h.replace(k, card + k)
        k = "    { href: 'sims/hatsukoi-school/',"; assert h.count(k) == 1
        h = h.replace(k, "    { href: 'sims/gakkyu-tannin/', emoji: '🏫', title: '担任、はじめました。学級担任シミュレーションゲーム', cat: '教員・先生', score: 80 },\n" + k)
        h = re.sub(r'<span><b>(\d+)</b>本 公開中</span>', lambda m: f'<span><b>{int(m[1]) + 1}</b>本 公開中</span>', h, count=1)
    p.write_text(h, encoding='utf-8', newline='\n'); print('ok', len(font_url()))
