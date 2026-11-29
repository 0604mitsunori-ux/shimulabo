"""GA4（シミュラボ properties/542391428）に、YouTube クリックの内訳を見るためのカスタムディメンションを登録する（2026-11-26）。
何度実行しても同じ結果（すでにある項目はとばす）。

登録する項目（どれも「イベント」範囲）:
  link_type … yt_outbound_click の種類（watch＝動画／subscribe＝チャンネル登録／channel＝チャンネル）
  video_id  … 動画のID（yt_outbound_click・yt_promo_click・yt_play・yt_popular_click）
  place     … 押された場所（sim_embed／top／douga／request_done／footer、yt_play・yt_subscribe_click の place も同じ項目）
  from_sim  … タイトル下の案内を押して来た人の、元のシミュの名前

接続は scripts/build_ranking.py と同じサービスアカウント（GA4_SA_JSON、なければ既定の場所）。
使い方： python -X utf8 scripts/ga4_register_yt_dims.py          （登録）
         python -X utf8 scripts/ga4_register_yt_dims.py --list   （いまの一覧を見るだけ）
"""
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
SA = os.environ.get("GA4_SA_JSON", r"C:\Users\社員\.config\gcloud_sa\ga4-sa.json")
PROPERTY = "properties/542391428"

from google.oauth2 import service_account  # noqa: E402
from google.analytics.admin_v1beta import AnalyticsAdminServiceClient  # noqa: E402
from google.analytics.admin_v1beta.types import CustomDimension  # noqa: E402

WANT = [
    ("link_type", "YT link type", "YouTubeへのリンクの種類（watch=動画 / subscribe=チャンネル登録 / channel=チャンネル）"),
    ("video_id", "YT video id", "YouTubeの動画ID（yt_outbound_click・yt_promo_click・yt_play・yt_popular_click）"),
    ("place", "YT place", "押された場所（sim_embed / top / douga / request_done / footer など）"),
    ("from_sim", "YT from sim", "タイトル下の案内を押して来た人の、元のシミュの名前"),
]

cred = service_account.Credentials.from_service_account_file(SA, scopes=["https://www.googleapis.com/auth/analytics.edit"])
client = AnalyticsAdminServiceClient(credentials=cred)

have = {d.parameter_name: d for d in client.list_custom_dimensions(parent=PROPERTY)}
print("いまある項目:", ", ".join(sorted(have)) or "（なし）")
if "--list" in sys.argv:
    for d in have.values():
        print(f"  {d.parameter_name} / {d.display_name} / {d.scope.name}")
    sys.exit(0)

for param, name, desc in WANT:
    if param in have:
        print("すでにある:", param)
        continue
    d = client.create_custom_dimension(
        parent=PROPERTY,
        custom_dimension=CustomDimension(parameter_name=param, display_name=name, description=desc,
                                         scope=CustomDimension.DimensionScope.EVENT),
    )
    print("登録した:", d.parameter_name, "/", d.display_name)

have = {d.parameter_name: d for d in client.list_custom_dimensions(parent=PROPERTY)}
print("登録後:", ", ".join(f"{k}（{v.display_name}）" for k, v in sorted(have.items())))
