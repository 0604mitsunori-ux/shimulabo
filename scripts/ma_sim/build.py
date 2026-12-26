# play.src.html → play.html（各ファイルに ?v= をつける）。 python scripts/ma_sim/build.py
import hashlib,json,pathlib
D=pathlib.Path(__file__).parents[2]/'sims/ma-simulation';h=lambda f:hashlib.md5((D/f).read_bytes()).hexdigest()[:8]
m={'./'+f:f'./{f}?v={h(f)}' for f in ['data.js','core.js','events.js','world.js','sound.js','result.js','game.js']}
s=(D/'play.src.html').read_text('utf-8').replace('<!--MAP-->','<script type="importmap">'+json.dumps({'imports':m})+'</script>\n'+''.join(f'<link rel="modulepreload" href="{v[2:]}">' for v in m.values())).replace('"style.css"',f'"style.css?v={h("style.css")}"')
(D/'play.html').write_text(s,'utf-8',newline='\n');print('ok')
