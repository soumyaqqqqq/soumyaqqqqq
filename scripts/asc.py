import numpy as np, math, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FP="/System/Library/Fonts/Menlo.ttc" if sys.platform == "darwin" else "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
CH=" .,:;'`-_=+*/\\|()[]{}<>^~!?ilcvxoszaeunXYUJCLQ0OZmwqpdbkhaoMW#%&8B@$"
def asciify(im,cw,ch,bg=(14,20,38),under=.22,gain=1.5,detail=.55,floor=10,norm=None):
    """im: RGB image whose size is a multiple of (cw,ch); picks best-fitting glyph for each cell"""
    W,H=im.size; a=np.asarray(im.convert("RGB")).astype(np.float32); C,R=W//cw,H//ch
    a=a[:R*ch,:C*cw]; d=np.abs(a-np.array(bg)).max(2)/255.
    f=ImageFont.truetype(FP,round(cw/.602)); G=[]
    for c in CH:
        g=Image.new("L",(cw,ch)); ImageDraw.Draw(g).text((0,ch*.5),c,font=f,fill=255,anchor="lm"); G.append(np.asarray(g)/255.)
    G=np.array(G,np.float32); bl=lambda x:np.asarray(Image.fromarray((x*255).astype('uint8')).filter(ImageFilter.GaussianBlur(cw*.16)))/255.
    Gb=np.array([bl(g) for g in G],np.float32).reshape(len(G),-1)
    dens=Gb.mean(1); Gd=dens/dens.max()
    cells=d.reshape(R,ch,C,cw).transpose(0,2,1,3).reshape(R*C,-1)
    L=np.clip(cells*gain,0,1); m=L.mean(1)
    # score = shape distance + density distance
    pk=L.max(1,keepdims=True)+1e-3; S=L/pk
    sh=((S**2).sum(1)[:,None]-2*S@Gb.T+(Gb**2).sum(1)[None])/S.shape[1]
    dn=(m[:,None]-Gd[None])**2
    idx=(detail*sh+(1.6-detail)*dn).argmin(1); idx[m*255<floor]=0
    col=a.reshape(R,ch,C,cw,3).transpose(0,2,1,3,4).reshape(R*C,-1,3)
    w=(cells+.02)[...,None]; mc=(col*w).sum(1)/w.sum(1); avg=col.mean(1)
    lum=mc.max(1,keepdims=True)+1; fg=np.clip(mc*np.clip((lum*.5+110)/lum,1,2.6),0,255)
    g=G[idx][...,None]; b=np.array(bg)+(avg-np.array(bg))*under
    o=(b[:,None,None]*(1-g)+fg[:,None,None]*g).reshape(R,C,ch,cw,3).transpose(0,2,1,3,4).reshape(R*ch,C*cw,3)
    return Image.fromarray(o.clip(0,255).astype('uint8'))
