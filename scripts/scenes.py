"""Drawing helpers for the castle, the friends and the train."""
from asc import *
BG=(14,20,38); random.seed(7); rng=np.random.default_rng(7)
def mix(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def shaded(im,poly,c0,c1,x0,x1):
    m=Image.new("L",im.size); ImageDraw.Draw(m).polygon(poly,fill=255)
    g=np.zeros((im.size[1],im.size[0],3)); t=np.clip((np.arange(im.size[0])-x0)/max(1,x1-x0),0,1)[:,None]
    g[:]=np.array(c0)*(1-t)+np.array(c1)*t; im.paste(Image.fromarray(g.astype('uint8')),(0,0),m)
DK=(38,50,88); LT=(120,142,190); RD=(58,70,116); RL=(168,186,222); GOLD=(255,196,92)
def tower(im,x,w,top,base,roof,win=3,cren=False):
    d=ImageDraw.Draw(im); shaded(im,[(x,top),(x+w,top),(x+w,base),(x,base)],DK,LT,x,x+w)
    e=w*.14
    if cren:
        n=max(3,int(w/26))
        d.rectangle((x-e,top-8,x+w+e,top+8),fill=LT)
        for i in range(n): u=x-e+(w+2*e)*i/n; d.rectangle((u,top-26,u+(w+2*e)/n*.55,top-8),fill=LT)
    else:
        shaded(im,[(x-e,top),(x+w+e,top),(x+w/2,top-roof)],RD,RL,x-e,x+w+e)
        d.line((x+w/2,top-roof-26,x+w/2,top-roof),fill=RL,width=5)
    for i in range(win):
        y=top+34+i*62
        if y+30<base:
            for k in ([.5] if w<70 else [.3,.7]):
                if random.random()<.8:
                    X=x+w*k; d.rectangle((X-6,y,X+6,y+26),fill=GOLD); d.ellipse((X-6,y-7,X+6,y+7),fill=GOLD)
def stars(im,n,y1,avoid=None):
    d=ImageDraw.Draw(im)
    for _ in range(n):
        x,y=random.randrange(im.size[0]),random.randrange(y1); b=random.choice([.25,.4,.6,1]); c=mix(BG,(237,230,214),b); r=random.choice([2,2,3])
        d.ellipse((x-r,y-r,x+r,y+r),fill=c)
        if b==1 and random.random()<.5: d.line((x-13,y,x+13,y),fill=c,width=3); d.line((x,y-22,x,y+22),fill=c,width=3)
def figure(im,x,base,h,hair,style,wand=False,scarf=True):
    w=h*.42; top=base-h; hr=h*.098; cy=top+hr*1.2; sh=cy+hr*1.25
    P=lambda px,py:(x+px*w,sh+(base-sh)*py)
    if wand:
        d=ImageDraw.Draw(im); a,b=P(.2,.12),P(.86,.02); d.line((*a,*b),fill=(150,160,200),width=int(h*.075)); d.ellipse((b[0]-11,b[1]-11,b[0]+11,b[1]+11),fill=(236,190,160)); tip=(b[0]+h*.13,b[1]-h*.2); d.line((*b,*tip),fill=(214,170,104),width=8)
    shaded(im,[P(-.15,0),P(.15,0),P(.36,.07),P(.42,.3),P(.46,.7),P(.66,1),P(.2,1.03),P(-.2,1.03),P(-.7,1),P(-.46,.7),P(-.40,.3),P(-.34,.07)],(34,40,72),(142,152,196),x-w*.5,x+w*.55)
    d=ImageDraw.Draw(im)
    for a,b in((-.18,-.42),(-.02,-.1),(.16,.26)): d.line((*P(a,.4),*P(b,1)),fill=(20,26,48),width=9)
    d.polygon([P(-.24,.07),P(.24,.07),P(.0,.34)],fill=(134,30,48)) # hood lining
    d.line((*P(-.24,.07),*P(0,.34),*P(.24,.07)),fill=(150,160,200),width=7)
    if style=="big":
        for dx,dy,q in((0,0,1.3),(-.8,.7,.8),(.8,.7,.8),(-.95,1.5,.85),(.95,1.5,.85),(0,1.4,1.3),(-.5,2.3,.8),(.5,2.3,.8),(0,2.7,.7)): d.ellipse((x+dx*hr-q*hr,cy+dy*hr-q*hr,x+dx*hr+q*hr,cy+dy*hr+q*hr),fill=hair)
        for k in(-1.1,-.5,.1,.7,1.2): d.line((x+k*hr*.5,cy-hr*.6,x+k*hr,cy+hr*2.6),fill=mix(hair,(255,214,160),.35) if k>0 else mix(hair,BG,.5),width=6)
    else:
        d.ellipse((x-hr,cy-hr*1.05,x+hr,cy+hr*1.15),fill=hair)
        for a in range(-165,-10,22):
            A=math.radians(a); q=1.55 if (a//22)%2 else 1.25; d.polygon([(x+math.cos(A-.25)*hr*.9,cy+math.sin(A-.25)*hr*.9),(x+math.cos(A)*hr*q,cy+math.sin(A)*hr*q),(x+math.cos(A+.25)*hr*.9,cy+math.sin(A+.25)*hr*.9)],fill=hair)
        for k in(-.5,.0,.5): d.line((x+k*hr*.5,cy-hr*.8,x+k*hr*1.2,cy+hr*.8),fill=mix(hair,(255,240,220),.3) if k>0 else mix(hair,BG,.45),width=6)
        if scarf:
            C=[(196,48,66),(232,182,88)]
            for i in range(6): d.rectangle((x-w*.27+i*w*.09,sh-h*.03,x-w*.27+(i+1)*w*.09,sh+h*.035),fill=C[i%2])
            for i in range(6): d.rectangle((x-w*.26,sh+h*.035+i*h*.05,x-w*.08,sh+h*.035+(i+1)*h*.05),fill=C[(i+1)%2])
    if wand: return tip
def noise(im,poly,amt):
    m=Image.new("L",im.size); ImageDraw.Draw(m).polygon(poly,fill=255); m=np.asarray(m)[...,None]/255.
    n=np.asarray(Image.fromarray((rng.random((im.size[1]//14,im.size[0]//8))*255).astype('uint8')).resize(im.size,Image.BILINEAR))[...,None]/255.
    a=np.asarray(im).astype(float); return Image.fromarray((a*(1-m*amt*n)).clip(0,255).astype('uint8'))
def glow(im,x,y,r,c,s=.9):
    a=np.asarray(im).astype(float); Y,X=np.ogrid[:a.shape[0],:a.shape[1]]
    t=(np.clip(1-np.hypot(X-x,Y-y)/r,0,1)**2.2*s)[...,None]; return Image.fromarray((a+(np.array(c)-a)*t).clip(0,255).astype('uint8'))
def train(dx=0, t=0, flood=0, W=1800, H=968, y=600, sky=430):
    """The express, shifted dx px, at time t (drives the smoke). flood 0..1 fills the frame with smoke."""
    random.seed(7); global rng; rng=np.random.default_rng(7)
    im=Image.new("RGB",(W,H),BG); stars(im,90,sky); d=ImageDraw.Draw(im); o0=y-372
    for o,c in((0,(20,27,50)),(1,(27,35,63))):
        p=[(0,H)]+[(x,o0+330+o*70-70*math.sin(x/(210-o*40)+o*2)-34*math.sin(x/83)) for x in range(0,W+20,20)]+[(W,H)]; d.polygon(p,fill=c)
    im=noise(im,p,.8); d=ImageDraw.Draw(im)
    d.rectangle((0,y,W,y+30),fill=(120,130,162)); m=Image.new("L",(W,H)); md=ImageDraw.Draw(m); md.rectangle((0,y+30,W,H),fill=255)
    for i in range(13): x=i*150-50; md.pieslice((x,y+50,x+118,y+168),180,360,fill=0); md.rectangle((x,y+108,x+118,H),fill=0)
    im.paste((82,94,130),(0,0),m); d=ImageDraw.Draw(im)
    R=(150,36,54); RL2=(206,74,88); G=(226,176,84); K=(74,80,112); LIT=(255,206,110)
    d.line((0,y-4,W,y-4),fill=(170,176,196),width=5)
    for k in range(3):
        x=dx+60+k*340; d.rounded_rectangle((x,y-150,x+316,y-34),12,fill=R); d.rectangle((x-4,y-166,x+320,y-148),fill=K); d.rectangle((x,y-64,x+316,y-54),fill=G)
        for i in range(6): d.rectangle((x+20+i*48,y-130,x+52+i*48,y-84),fill=LIT)
        for wx in(50,100,216,266): d.ellipse((x+wx-20,y-42,x+wx+20,y-2),fill=(132,138,166))
        d.rectangle((x+316,y-60,x+340,y-46),fill=K)
    x=dx+1080; d.rectangle((x,y-110,x+120,y-34),fill=R); d.rectangle((x,y-64,x+120,y-54),fill=G)
    x=dx+1220; d.rectangle((x,y-176,x+110,y-34),fill=R); d.rectangle((x-12,y-194,x+124,y-174),fill=K); d.rectangle((x+24,y-150,x+84,y-104),fill=LIT)
    d.rounded_rectangle((x+110,y-134,x+430,y-46),20,fill=RL2); d.rectangle((x+110,y-60,x+430,y-46),fill=R)
    for b in(190,280,370): d.rectangle((x+b,y-134,x+b+9,y-46),fill=G)
    d.polygon([(x+362,y-134),(x+366,y-204),(x+352,y-218),(x+412,y-218),(x+398,y-204),(x+402,y-134)],fill=(120,126,156)); d.ellipse((x+225,y-160,x+275,y-110),fill=G)
    d.rectangle((x+426,y-128,x+446,y-52),fill=K); d.polygon([(x+430,y-44),(x+486,y-6),(x+430,y-6)],fill=G)
    for wx,r in((40,34),(140,36),(225,36),(330,22),(390,22)):
        d.ellipse((x+wx-r,y-4-2*r,x+wx+r,y-4),fill=(150,156,182)); d.ellipse((x+wx-r*.5,y-4-1.5*r,x+wx+r*.5,y-4-.5*r),fill=R)
    rod=math.sin(t*2.1)*12; d.line((x+140,y-36+rod,x+225,y-36+rod),fill=G,width=8)
    sx=x+382; rs=random.Random(3); n=46
    for i in range(n):
        u=((i+t*1.7)%n)/n; px=sx-u*1250+rs.uniform(-14,14); py=y-232-70*math.sqrt(u)+rs.uniform(-16,16); r=20+48*u
        d.ellipse((px-r,py-r*.62,px+r,py+r*.62),fill=mix((226,224,220),BG,.1+.82*u))
    im=glow(im,x+470,y-90,190,LIT,.6)
    if flood:
        d=ImageDraw.Draw(im)
        for i in range(70):
            px=rs.uniform(0,W); py=rs.uniform(0,H); r=max(0,flood*1.5-rs.random()*.5)*230
            if r>4: d.ellipse((px-r,py-r*.7,px+r,py+r*.7),fill=mix((206,206,210),BG,rs.uniform(.55,.8)))
    return im


TOWERS=[(1010,60,650,150,3,0),(1090,150,720,0,2,1),(1200,72,520,170,5,0),(1270,130,640,0,3,1),(1370,96,360,250,7,0),(1330,44,520,110,4,0),(1466,44,470,130,5,0),(1500,170,640,0,3,1),(1560,64,500,170,5,0),(1665,84,590,150,4,0),(1745,60,690,120,2,0)]
def castle(lit):
    """The lake, castle and shore, with windows glowing in the first `lit` towers from the left."""
    global rng, GOLD
    random.seed(7); rng=np.random.default_rng(7); W,H,wl=1800,1288,930; on=GOLD
    im=Image.new("RGB",(W,H),BG); stars(im,150,860); im=glow(im,1390,330,520,(70,92,150),.55); d=ImageDraw.Draw(im)
    d.ellipse((1185,125,1595,535),fill=(236,226,196))
    for x,y,r in((1330,250,42),(1450,300,30),(1360,400,54),(1480,420,24),(1420,200,22)): d.ellipse((x-r,y-r,x+r,y+r),fill=(196,186,164))
    pts=[(860,wl)]
    for i in range(24): x=880+i*40; pts.append((x,wl-min(1,(i+1)/7)*min(1,(26-i)/5)*120-random.randrange(0,34)))
    pts+=[(W,wl-90),(W,wl)]; order=sorted(TOWERS)
    def draw(c):
        global GOLD
        for T in TOWERS:
            if T[5]==c:
                GOLD=on if order.index(T)<lit else (30,38,68); x,w,t,r,n,_=T; tower(im,x,w,t,880,r,n,bool(c))
        GOLD=on
    draw(1); shaded(im,[(1080,722),(1250,722),(1222,650),(1108,650)],RD,RL,1080,1250); draw(0)
    shaded(im,pts,(30,38,66),(84,98,138),880,1700); d=ImageDraw.Draw(im)
    for _ in range(110):
        x=random.randrange(900,W); y=random.randrange(wl-120,wl)
        if im.getpixel((x,y))[0]<100: d.line((x,y,x+random.randrange(-26,26),y+random.randrange(10,44)),fill=random.choice([(24,30,54),(112,126,168)]),width=4)
    a=np.asarray(im).astype(float).copy(); hgt=H-wl
    for y in range(hgt):
        s=int(wl-1-y*1.55); row=np.roll(a[max(s,0)],int(math.sin(y*.42)*(4+y*.09)),axis=0); k=.62*(1-y/hgt*.55)*(1 if (y//9)%2 else .45)
        a[wl+y]=np.array(BG)+(row-np.array(BG))*k
    im=Image.fromarray(a.clip(0,255).astype('uint8')); d=ImageDraw.Draw(im)
    for _ in range(70):
        x=random.randrange(0,W); y=random.randrange(wl,H-60); l=random.randrange(20,110); d.line((x,y,x+l,y),fill=random.choice([(48,62,104),(70,88,134),(34,44,78)]),width=3)
    sh=[(0,H),(0,1080)]+[(x,1086+(x/900)**2*150+random.randrange(-7,7)) for x in range(30,1130,30)]+[(1180,H)]
    shaded(im,sh,(62,72,102),(30,38,66),0,1100); im=noise(im,sh,.85); d=ImageDraw.Draw(im)
    for _ in range(190):
        x=random.randrange(0,1080); y=1090+(x/900)**2*150; l=random.randrange(8,34); d.line((x,y+4,x+random.randrange(-9,9),y-l),fill=random.choice([(86,98,128),(60,72,104),(112,122,146)]),width=4)
    return im
