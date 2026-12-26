# M&Aシミュレーションゲーム「買った会社、全員辞めました。」
- 本体：`sims/ma-simulation/`（data=人・仲介・文章、events=出来事、core=計算、world=3D、game=進行、result=結果画面、sound=音）
- 直したら：`python -X utf8 scripts/ma_sim/build.py`（play.html の番号を付け直す）→ `python -X utf8 scripts/ma_sim/site.py`（入口ページ）
- 計算（core・data・events）を変えたら：`node scripts/ma_sim/replay_test.mjs`、`bash scripts/ma_sim/all.sh 200 フォルダ` → `node scripts/ma_sim/ai.mjs フォルダ 200`（作戦別の結果 ai.json）
- 記事リンクの対応表は `data.js` の末尾 ART。予約記事は公開日になると自動で切りかわる
- 特設ページ・案内帯：`自社サイト/uru-mae-ma/ma_game/`（このリポジトリの外）。絵と開く部品は `assets/ma-top/`
- `play.html?keep` 隠れていても動く、`?fast` 早送り、`?seed=数字`、`#r=` だれかの結果
