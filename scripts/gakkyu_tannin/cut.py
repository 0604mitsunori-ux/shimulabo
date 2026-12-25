# 緑の背景の絵（3つの表情が横にならぶ 1536×1024）を、切りぬいて1枚ずつにする
import sys, os, glob, numpy as np, cv2
from PIL import Image
RAW='E:/担任シミュ/raw/'; OUT='sims/gakkyu-tannin/img/c/'; os.makedirs(OUT,exist_ok=True); W,H=600,1024
MO={'a':'njs','b':'acw'}
def key(im):
    x=np.asarray(im.convert('RGB')).astype(np.float32); b=np.concatenate([x[:12].reshape(-1,3),x[:,:6].reshape(-1,3),x[:,-6:].reshape(-1,3)]); bg=np.median(b,0)
    d=x[...,1]-np.maximum(x[...,0],x[...,2]); D=bg[1]-max(bg[0],bg[2]); k=np.clip(d/D,0,1)
    a=1-np.clip((k-.10)/(.72-.10),0,1); a=a*a*(3-2*a)
    # 小さなごみを消す
    m=(a>.3).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(m,connectivity=8)
    for i in range(1,n):
        if s[i,4]<900: a[l==i]=0
    # 緑のにじみを取る：背景の色をさし引く
    A=np.maximum(a,.02)[...,None]; f=(x-bg*(1-A))/A; f=np.where(a[...,None]>.02,f,x); f=np.clip(f,0,255); mx=np.maximum(f[...,0],f[...,2]); near=cv2.dilate((a<.98).astype(np.uint8),np.ones((9,9)))>0; f[...,1]=np.where(near,np.minimum(f[...,1],mx*1.0+2),np.minimum(f[...,1],mx+40)); return f,a,bg
def seam(a,f,x0,w=130):
    # となりの人と、うでが重なっているところは、すきま→線（こい色）の順にたどって切る
    h=a.shape[0]; l=max(0,x0-w); A=a[:,l:x0+w]; dark=f[:,l:x0+w].max(2)<95; c=np.where(A<.5,A*.6,np.where(dark,.55,2.2))+np.abs(np.arange(A.shape[1])-w)[None]*.0006
    d=c.copy(); n=A.shape[1]
    for y in range(1,h):
        p=np.pad(d[y-1],2,constant_values=1e9); d[y]+=np.minimum.reduce([p[2:-2],p[1:-3]+.02,p[3:-1]+.02,p[:-4]+.05,p[4:]+.05])
    s=np.zeros(h,int); s[-1]=int(np.argmin(d[-1]))
    for y in range(h-2,-1,-1):
        j=s[y+1]; q=range(max(0,j-2),min(n,j+3)); s[y]=min(q,key=lambda t:d[y,t]+(.0,.02,.05)[abs(t-j)])
    return s+l
def kuma(im):  # 寝不足のくま：こすぎて、けがに見えるので、うすくする
    q=np.asarray(im).astype(np.float32).copy(); r=q[318:392,195:445]; c=r[...,:3]; m=(c.min(2)>105)&(c[...,0]<246)&(c[...,2]>c[...,1]-14)&(c.max(2)-c.min(2)<75); w=cv2.GaussianBlur(cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_OPEN,np.ones((4,4))).astype(np.float32),(0,0),2.2)[...,None]*.72; yy=np.arange(74)[:,None,None]; w=w*(yy>30); r[...,:3]=c*(1-w)+np.array([252,226,210])*w; q[318:392,195:445]=r; return Image.fromarray(q.clip(0,255).astype(np.uint8),'RGBA')
def cut(p,verbose=1):
    n=os.path.basename(p).split('.')[0]; id_,ab=n.rsplit('_',1); f,a,bg=key(Image.open(p)); hh,ww=a.shape; X=np.arange(ww)[None]; S=[np.zeros(hh,int)]+[seam(a,f,int(ww*t)) for t in (1/3,2/3)]+[np.full(hh,ww)]; r=[]
    for i,m in enumerate(MO[ab]):
        al=np.where((X>=S[i][:,None])&(X<S[i+1][:,None]),a,0); mm=(al>.3).astype(np.uint8); q,l,s,_=cv2.connectedComponentsWithStats(mm,connectivity=4); big=1+int(np.argmax(s[1:,4]))
        for j in range(1,q):
            if j!=big and (s[j,4]<0.03*s[big,4]): al[(l==j)]=0
        keep=cv2.dilate((al>.3).astype(np.uint8),np.ones((7,7)))>0; al=np.where(keep,al,0)
        # まっすぐ切れた所（画像のはし・となりとの境）は、少し丸めて、りんかく線を引く
        g=f.copy()
        for side in (0,1):
            e=np.full(hh,-1)
            for y in range(hh):
                x=S[i][y] if side==0 else S[i+1][y]-1; o=x-1 if side==0 else x+1
                if al[y,x]>.5 and (o<0 or o>=ww or a[y,o]>.5): e[y]=x
            y=0
            while y<hh:
                if e[y]<0: y+=1; continue
                z=y; gap=0; last=y
                while z<hh and gap<10:
                    if e[z]>=0: last=z; gap=0
                    else: gap+=1
                    z+=1
                L=last-y+1
                if L>=20:
                    xs=np.array([e[t] if e[t]>=0 else (S[i][t] if side==0 else S[i+1][t]-1) for t in range(y,last+1)],float); pd=min(12,L//2); xs=np.convolve(np.pad(xs,pd,mode='edge'),np.ones(2*pd+1)/(2*pd+1),'valid'); 
                    for t in range(y,last+1):
                        x=int(round(xs[t-y]))
                        if side==0: x=max(x,int(S[i][t])); al[t,:x]=0; g[t,x:x+4]=(38,34,48)
                        else: x=min(x,int(S[i+1][t])-1); al[t,x+1:]=0; g[t,x-3:x+1]=(38,34,48)
                y=last+1
        ys=np.where((al>.5).sum(1)>8)[0]; top=int(ys[0]); hd=(al[top:top+330]>.5).sum(0); cx=int((hd*np.arange(ww)).sum()/hd.sum()); k=H/hh; cw=int(W/k)
        al=cv2.GaussianBlur(al.astype(np.float32),(0,0),.6); rgba=np.dstack([g,al*255]).clip(0,255).astype(np.uint8); cv=Image.new('RGBA',(cw,hh),(0,0,0,0)); cv.paste(Image.fromarray(rgba,'RGBA'),(cw//2-cx,0)); cv=cv.resize((W,H),Image.LANCZOS) if k!=1 else cv
        if id_=='shun' and m=='n': cv=kuma(cv)
        xs=np.where((al>.5).any(0))[0]; cv.save(f'{OUT}{id_}_{m}.webp',quality=86,method=6,alpha_quality=92); r.append((m,top,int(xs[0]-cx),int(xs[-1]-cx)))
    if verbose: print(n,r)
if __name__=='__main__':
    for p in (sys.argv[1:] or sorted(glob.glob(RAW+'*_[ab].webp'))): cut(p)
