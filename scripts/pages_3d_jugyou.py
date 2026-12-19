# -*- coding: utf-8 -*-
"""授業向け3D（理科以外）10本のページの中身（gen_sims_3d_jugyou.py が読む）2026-12-12
   学年・単元は学習指導要領（小・中＝平成29年告示、高＝平成30年告示）の内容に合わせる。数字は記事に出典を書いたものだけ。
   本体は pages_3d_jugyou_a.py（数学4本＋等高線）と pages_3d_jugyou_b.py（社会3本・家庭・英語）。"""


def rng(id_, label, mn, mx, step, val):
    return '<div class="field"><div class="slider-head"><label for="%s">%s</label><span class="val" id="%sL"></span></div><input type="range" id="%s" min="%s" max="%s" step="%s" value="%s"></div>' % (id_, label, id_, id_, mn, mx, step, val)


def jugyou(rows, flow, note=""):
    """記事の「授業での使い方」。rows: [(学年・教科, 単元)], flow: 流れの例（3つ）"""
    t = '    <h2>授業での使い方（例）</h2>\n    <div class="tbl-scroll"><table class="seo-table"><tr><th>学年・教科</th><th>単元・内容</th></tr>' + "".join("<tr><td>%s</td><td>%s</td></tr>" % r for r in rows) + "</table></div>\n"
    t += "    <p><b>流れの例</b></p><ol>" + "".join("<li>%s</li>" % f for f in flow) + "</ol>\n"
    if note:
        t += "    <p>%s</p>\n" % note
    return t


SEL = 'style="width:100%;padding:9px;border:1px solid var(--line);border-radius:6px;font-size:15px"'
BIGTXT = "#big{font-size:clamp(24px,6vw,42px);line-height:1.3}"
MATH, SHAKAI, KATEI, EIGO = "算数・数学の授業向け", "社会の授業向け", "家庭科の授業向け", "英語の授業向け"

from pages_3d_jugyou_a import PAGES_A  # noqa: E402
from pages_3d_jugyou_b import PAGES_B  # noqa: E402

from pages_3d_jugyou_c import PAGES_C  # noqa: E402  （2026-12-19 追加：算数・数学9本）
from pages_3d_jugyou_d import PAGES_D  # noqa: E402  （2026-12-19 追加：社会6・美術2・体育2・英語1）

from pages_3d_jugyou_e import PAGES_E  # noqa: E402  （2026-12-19 追加：中学生向け・動きを豊かにした数学10本）
from pages_3d_jugyou_f import PAGES_F  # noqa: E402  （2026-12-19 追加：社会5・英語2・技術2・音楽1）

PAGES = PAGES_A + PAGES_B + PAGES_C + PAGES_D + PAGES_E + PAGES_F
