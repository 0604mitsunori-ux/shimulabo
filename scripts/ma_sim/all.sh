#!/bin/bash
# 6つの作戦を同時に回す: bash scripts/ma_sim/all.sh 回数 出力フォルダ
cd "$(dirname "$0")/../.."; O="${2:-$TEMP}"; for k in tei roll bak yasu shin jin; do node scripts/ma_sim/play.mjs $1 "$O/ma_$k.json" $k > "$O/ma_$k.txt" & done; wait
node -e "const o={};for(const k of ['tei','roll','bak','yasu','shin','jin'])Object.assign(o,JSON.parse(require('fs').readFileSync(process.argv[1]+'/ma_'+k+'.json')));for(const k in o)console.log(k,JSON.stringify(o[k]))" "$(cygpath -w "$O")"
