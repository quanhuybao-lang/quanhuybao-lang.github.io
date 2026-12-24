"""Draws a cover: glowing circuit traces around a glass tile with an icon. Pillow only."""
import random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
W,H=1280,720; K=2
BLUE=(150,208,255); OR=(255,122,85); WHITE=(232,240,255)
ICONS=['chat','image','video','audio','code','search','document','agent','chart','globe']
def icon(d,name,cx,cy,s,c,a):
    w=int(s*.09)
    R=lambda x0,y0,x1,y1,r=.08,**k:d.rounded_rectangle([cx+x0*s,cy+y0*s,cx+x1*s,cy+y1*s],r*s,**k)
    P=lambda pts,col:d.polygon([(cx+x*s,cy+y*s) for x,y in pts],fill=col)
    L=lambda pts,col=c,q=w:(d.line([(cx+x*s,cy+y*s) for x,y in pts],fill=col,width=q,joint='curve'),
        [d.ellipse([cx+x*s-q/2,cy+y*s-q/2,cx+x*s+q/2,cy+y*s+q/2],fill=col) for x,y in pts])
    C=lambda x,y,r,**k:d.ellipse([cx+(x-r)*s,cy+(y-r)*s,cx+(x+r)*s,cy+(y+r)*s],**k)
    if name=='chat': R(-.5,-.42,.5,.24,.14,fill=c); P([(-.28,.2),(-.28,.5),(.05,.2)],c); [C(x,-.09,.065,fill=a) for x in(-.24,0,.24)]
    elif name=='image': R(-.5,-.4,.5,.4,.1,outline=c,width=w); C(.22,-.15,.1,fill=a); P([(-.38,.29),(-.12,-.1),(.08,.14),(.18,.03),(.38,.29)],c)
    elif name=='video': R(-.55,-.38,.55,.38,.14,outline=c,width=w); P([(-.15,-.22),(-.15,.22),(.24,0)],a)
    elif name=='audio': [L([(x,-h),(x,h)],a if i%3==1 else c) for i,(x,h) in enumerate(zip((-.48,-.29,-.1,.1,.29,.48),(.12,.3,.45,.24,.38,.15)))]
    elif name=='code': L([(-.25,-.3),(-.52,0),(-.25,.3)]); L([(.25,-.3),(.52,0),(.25,.3)]); L([(.1,-.4),(-.1,.4)],a)
    elif name=='search': C(-.1,-.1,.34,outline=c,width=w); L([(.17,.17),(.46,.46)],a,int(w*1.4))
    elif name=='document': R(-.36,-.5,.36,.5,.08,outline=c,width=w); [L([(-.18,y),(x,y)],a if i==0 else c,int(w*.8)) for i,(y,x) in enumerate(((-.24,.1),(0,.18),(.24,.18)))]
    elif name=='agent': R(-.45,-.25,.45,.42,.14,outline=c,width=w); L([(0,-.25),(0,-.45)]); C(0,-.48,.08,fill=a); C(-.18,.06,.075,fill=a); C(.18,.06,.075,fill=a); L([(-.13,.26),(.13,.26)],c,int(w*.6))
    elif name=='chart': [R(x,y,x+.2,.42,.04,fill=a if i==2 else c) for i,(x,y) in enumerate(((-.46,.08),(-.1,-.15),(.26,-.42)))]
    else: C(0,0,.46,outline=c,width=w); d.ellipse([cx-.2*s,cy-.46*s,cx+.2*s,cy+.46*s],outline=c,width=int(w*.7)); L([(-.44,0),(.44,0)],a,int(w*.7))
def draw(name,seed):
    assert name in ICONS,f'icon must be one of {ICONS}'
    r=random.Random(seed); w,h=W*K,H*K
    g=Image.new('L',(160,90)); g.putdata([max(0,int(150-((x-r0)**2*.03+(y-60)**2*.09))) for r0 in [r.randint(25,60)] for y in range(90) for x in range(160)])
    im=Image.composite(Image.new('RGB',(w,h),(24,74,190)),Image.new('RGB',(w,h),(4,8,28)),g.resize((w,h),Image.BICUBIC))
    tr=Image.new('RGB',(w,h)); d=ImageDraw.Draw(tr); cx,cy=w//2,h//2; t=230*K
    for side in (-1,1):
        for i in range(11):
            y=cy+int((i-5)*36*K); x=cx+side*(t-40*K); y2=y+r.choice((-1,0,1))*r.randint(1,4)*18*K; m=x+side*r.randint(90,260)*K
            e=x+side*r.randint(300,760)*K; c=OR if r.random()<.3 else BLUE
            pts=[(x,y),(m,y),(m+side*abs(y2-y),y2),(max(e*side,(m+side*abs(y2-y))*side+40*K)*side,y2)]
            d.line(pts,fill=c,width=5*K,joint='curve'); ex,ey=pts[-1]; d.ellipse([ex-9*K,ey-9*K,ex+9*K,ey+9*K],fill=c)
    def glow(l,k): return l.resize((W//2,H//2)).filter(ImageFilter.GaussianBlur(k)).resize((w,h),Image.BICUBIC)
    im=ImageChops.add(ImageChops.add(im,glow(tr,9)),tr)
    d=ImageDraw.Draw(im)
    d.rounded_rectangle([cx-t,cy-t,cx+t,cy+t],46*K,fill=(20,30,62),outline=(92,118,176),width=3*K)
    d.rounded_rectangle([cx-t+34*K,cy-t+34*K,cx+t-34*K,cy+t-34*K],34*K,fill=(6,10,26),outline=(58,84,150),width=3*K)
    ic=Image.new('RGB',(w,h)); icon(ImageDraw.Draw(ic),name,cx,cy,270*K,WHITE,OR)
    m=ic.convert('L').point(lambda v:255 if v>8 else v*30)
    im=ImageChops.add(im,glow(ic,12).point(lambda v:int(v*.55))); im.paste(ic,(0,0),m)
    return im.resize((W,H),Image.LANCZOS)
