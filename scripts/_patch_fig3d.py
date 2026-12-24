# -*- coding: utf-8 -*-
"""解説の中に「3Dの図解」を差し込む（2026-12-24〜）。何度実行しても同じ結果
   使い方: python -X utf8 scripts/_patch_fig3d.py <slug> [slug ...]      … 定義 scripts/fig3d_pages/<slug>.json を読む
   {"figs":[{"id":"fig3d-1","after":"この文字列のすぐ後ろに入れる（ページ内に1回だけある見出しや段落の終わりなどのHTML）","title":"図の題（言い切り）","aria":"図の内容を1文で","caption":"見方と注意（模式図・大きさは誇張 など）"}]}
   図の中身は sims/<slug>/figs.js（assets/three/fig3d.js の figure(id, {...}) を呼ぶ）。見える位置に近づいてから読み込む
   gen_*.py でページを作り直したら、このスクリプトも必ずもう一度実行する"""
import io, os, re, sys, json, html
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSS = '<link rel="stylesheet" href="../../assets/three/fig3d.css?v=1">'
LOADER = """<!-- fig3d-loader:start -->
<script>(()=>{const el=[...document.querySelectorAll('.fig3d')];if(!el.length)return;let d=0;const go=()=>{if(d)return;d=1;import('./figs.js?v=%s').catch(e=>{console.error(e);el.forEach(x=>{const l=x.querySelector('.load');if(l)l.textContent='3Dの図を読み込めませんでした';});});};if('IntersectionObserver' in window){const io=new IntersectionObserver(es=>{if(es.some(e=>e.isIntersecting)){io.disconnect();go();}},{rootMargin:'500px'});el.forEach(x=>io.observe(x));}else go();})();</script>
<!-- fig3d-loader:end -->
"""
def patch(slug):
    d = json.load(io.open(os.path.join(ROOT, 'scripts', 'fig3d_pages', slug + '.json'), encoding='utf-8'))
    p = os.path.join(ROOT, 'sims', slug, 'index.html'); js = os.path.join(ROOT, 'sims', slug, 'figs.js')
    assert os.path.isfile(js), 'figs.js がありません: ' + slug
    h = io.open(p, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in h else '\n'; h = h.replace('\r\n', '\n')
    h = re.sub(r'\n?<!-- fig3d:start -->.*?<!-- fig3d:end -->', '', h, flags=re.S)
    h = re.sub(r'<!-- fig3d-loader:start -->.*?<!-- fig3d-loader:end -->\n?', '', h, flags=re.S).replace(CSS + '\n', '')
    e = lambda s: html.escape(s, quote=True)
    for f in d['figs']:
        assert f['id'] in io.open(js, encoding='utf-8').read(), (slug, f['id'], 'figs.js に figure() がない')
        n = h.count(f['after']); assert n == 1, (slug, f['id'], 'after が %d 回見つかりました（1回だけの文字列にする）' % n, f['after'][:60])
        b = '\n<!-- fig3d:start --><figure class="fig3d" id="%s"><p class="fig3d-t">🧊 %s</p><div class="fig3d-stage" role="img" aria-label="%s"><div class="load">3Dの図を準備中…</div></div><figcaption>%s</figcaption></figure><!-- fig3d:end -->' % (e(f['id']), e(f['title']), e(f['aria']), e(f['caption']))
        i = h.index(f['after']) + len(f['after']); h = h[:i] + b + h[i:]
    m = re.search(r'<link rel="stylesheet" href="\.\./\.\./assets/style\.css[^>]*>\n?', h); assert m, (slug, 'style.css の行がない')
    h = h[:m.end()].rstrip('\n') + '\n' + CSS + '\n' + h[m.end():]
    k = h.rfind('</body>'); assert k > 0, slug
    import hashlib; ver = hashlib.md5(io.open(js, 'rb').read()).hexdigest()[:8]
    h = h[:k] + LOADER % ver + h[k:]
    io.open(p, 'w', encoding='utf-8', newline='').write(h.replace('\n', nl)); print('patched', slug, len(d['figs']), '枚')
for s in sys.argv[1:]: patch(s)
