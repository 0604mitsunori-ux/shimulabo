# 緑の背景の人物絵（3つの表情）を切りぬいて1枚ずつにする。python scripts/ma_sim/cut.py [名前…]（リポジトリの一番上で）
import sys,os,glob,numpy as np,cv2
from PIL import Image
sys.path.insert(0,'scripts/gakkyu_tannin'); from cut import key,seam
RAW='E:/MAゲーム/raw/';OUT='sims/ma-simulation/img/c/';os.makedirs(OUT,exist_ok=True);W,H=520,720
def one(p):
    n=os.path.basename(p)[:-5];f,a,bg=key(Image.open(p));h,w=a.shape;X=np.arange(w)[None];S=[np.zeros(h,int)]+[seam(a,f,int(w*t),90) for t in (1/3,2/3)]+[np.full(h,w)]
    for i,m in enumerate('nsw'):
        al=np.where((X>=S[i][:,None])&(X<S[i+1][:,None]),a,0);q,l,s,_=cv2.connectedComponentsWithStats((al>.3).astype(np.uint8),connectivity=4);b=1+int(np.argmax(s[1:,4]))
        for j in range(1,q):
            if j!=b and s[j,4]<.03*s[b,4]: al[l==j]=0
        al=np.where(cv2.dilate((al>.3).astype(np.uint8),np.ones((5,5)))>0,al,0)
        ys=np.where((al>.5).sum(1)>8)[0];t,bt=int(ys[0]),int(ys[-1])-3;hd=(al[t:t+230]>.5).sum(0);cx=int((hd*np.arange(w)).sum()/hd.sum())
        bt=min(bt,t+800);k=(H-14)/(bt-t);cw=int(W/k);im=Image.fromarray(np.dstack([f,cv2.GaussianBlur(al.astype(np.float32),(0,0),.6)*255]).clip(0,255).astype(np.uint8),'RGBA').crop((cx-cw//2,t-int(14/k),cx-cw//2+cw,bt)).resize((W,H),Image.LANCZOS);im.save(f'{OUT}{n}_{m}.webp',quality=84,method=6)
    print(n,t,bt)
for p in ([RAW+x+'.webp' for x in sys.argv[1:]] or sorted(glob.glob(RAW+'*.webp'))): one(p)
