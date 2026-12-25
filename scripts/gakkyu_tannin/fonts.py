# ゲームで使う字だけの Klee One（Google Fonts の text= ）を、style.css の先頭に書きこむ
import glob, re, urllib.parse, urllib.request, sys
D='sims/gakkyu-tannin/'; s=''
for f in sorted(glob.glob(D+'*.js')+glob.glob(D+'data/*.js')+glob.glob(D+'*.html')):
    if '_test' in f or f.endswith(('geo.js','world.js','scenes.js','font.js')): 
        if f.endswith('scenes.js'): s+=open(f,encoding='utf-8').read()
        continue
    s+=open(f,encoding='utf-8').read()
s+=''.join(chr(c) for c in range(0x21,0x7f))+''.join(chr(c) for c in range(0x3041,0x3097))+''.join(chr(c) for c in range(0x30a1,0x30fd))+'　、。・「」『』（）！？…―〜％＋−×：／０１２３４５６７８９'
cs=sorted({c for c in s if ord(c)>0x20 and not (0x1f000<=ord(c)) and c not in '▶◀●★①②③④⑤'}); print(len(cs),'字')
n=int(sys.argv[1]) if len(sys.argv)>1 else 420; out=[]
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36'
for i in range(0,len(cs),n):
    t=''.join(cs[i:i+n]); u='https://fonts.googleapis.com/css2?family=Klee+One:wght@600&display=swap&text='+urllib.parse.quote(t); r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':UA})).read().decode(); print(len(u),len(r),re.findall(r'src: url\((.{60})',r)); out.append((t,u))
open(D+'font.js','w',encoding='utf-8',newline='\n').write('// 使う字だけの Klee One（scripts/gakkyu_tannin/fonts.py が作る。文を直したら作り直す）\nconst L = '+repr([u.split('text=')[1] for _,u in out]).replace("'",'"')+";\nexport const addFont = () => { if (document.querySelector('link[data-gt]')) return; for (const t of L) { const e = document.createElement('link'); e.rel = 'stylesheet'; e.dataset.gt = 1; e.href = 'https://fonts.googleapis.com/css2?family=Klee+One:wght@600&display=swap&text=' + t; document.head.append(e); } };\n")
