# 3Dから切り出した顔・姿（raw/p3_*.webp）を、余白を切って img/c/ へ（2Dの絵がそろったら cut.py の絵で置きかわる）
from PIL import Image; import glob,os
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../sims/maltipoo-kurasu/img/c/'); os.makedirs(O,exist_ok=True); n=0
for f in glob.glob('E:/マルプーゲーム/raw/p3_*.webp'):
    m=Image.open(f).convert('RGBA'); b=m.getchannel('A').point(lambda v:255 if v>40 else 0).getbbox(); m=m.crop(b); s=max(m.size); q=Image.new('RGBA',(s,s)); q.paste(m,((s-m.width)//2,s-m.height)); q.resize((400,400),Image.LANCZOS).save(O+os.path.basename(f)[3:],quality=86); n+=1
print(n)
