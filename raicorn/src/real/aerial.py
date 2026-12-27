from real import *
A16=Image.open(GSI+'aerial16.jpg').convert('RGB')   # 1792px, ~2.4m/px
A14=Image.open(GSI+'aerial14.jpg').convert('RGB')
def aerial_view(z):
    # z: 1 = close (zoom16 crop), grows -> zoom out; crossfade to zoom14 when wide
    src=A16; span=lerp(700,1792,clamp((z-1)/1.5))
    if z>2.5:
        src=A14; span=lerp(448,1792,clamp((z-2.5)/2))
    c=src.width/2
    v=src.crop((int(c-span/2),int(c-span*H/W/2),int(c+span/2),int(c+span*H/W/2))).resize((W,H),Image.BILINEAR)
    return v
def cloudlayer(im,t,alpha=150,n=7,speed=260,seed=0):
    lay=Image.new('L',(W,H),0); d=ImageDraw.Draw(lay); r=random.Random(seed)
    for i in range(n):
        x=(r.randint(0,W)-t*speed*r.uniform(0.6,1.2))%(W+600)-300; y=r.randint(0,H)
        for k in range(6): d.ellipse([x+k*50-r.randint(0,30),y-r.randint(20,70),x+k*50+160,y+r.randint(20,60)],fill=alpha)
    lay=lay.filter(ImageFilter.GaussianBlur(30)); im.paste((255,250,245),(0,0),lay)
