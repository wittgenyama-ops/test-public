import sys
from lib import *
from PIL import ImageEnhance, ImageOps
DL='../dl/'; GSI='../gsi/'
rng=np.random.default_rng(1)
GRAIN=[np.asarray(Image.fromarray((128+rng.normal(0,6,(H//2,W//2))).clip(0,255).astype(np.uint8)).resize((W,H),Image.BILINEAR)).astype(np.int16)-128 for _ in range(6)]
VIG=Image.new('L',(W,H),0)
_v=np.fromfunction(lambda y,x: ((x-W/2)/(W/2))**2+((y-H/2)/(H/2))**2,(H,W)); VIG=Image.fromarray((np.clip(1-0.16*_v,0,1)*255).astype(np.uint8))

def load(name,box=None):
    im=ImageOps.exif_transpose(Image.open(name)).convert('RGB')
    if box: im=im.crop(box)
    # cover 1.15x for camera moves
    s=max(W*1.15/im.width,H*1.15/im.height); return im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS)
def cam(bg,t,dur,z0=1.0,z1=1.06,pan=(0,0),shake=1.0,c=(None,None)):
    u=t/dur; z=lerp(z0,z1,u)
    cw,ch=W/z,H/z
    sx=math.sin(t*1.7)*3*shake+math.sin(t*4.3)*1.5*shake; sy=math.cos(t*1.3)*2.5*shake+math.sin(t*5.1)*1.2*shake
    cx=(c[0] if c[0] is not None else bg.width/2)+pan[0]*u+sx; cy=(c[1] if c[1] is not None else bg.height/2)+pan[1]*u+sy
    cx=min(max(cx,cw/2),bg.width-cw/2); cy=min(max(cy,ch/2),bg.height-ch/2)
    return bg.crop((int(cx-cw/2),int(cy-ch/2),int(cx+cw/2),int(cy+ch/2))).resize((W,H),Image.BILINEAR)
def grade(im,warm=0,bright=1.0,sat=1.0):
    if bright!=1: im=ImageEnhance.Brightness(im).enhance(bright)
    if sat!=1: im=ImageEnhance.Color(im).enhance(sat)
    if warm:
        r,g,b=im.split(); r=r.point(lambda v:min(255,int(v*(1+0.25*warm)))); b=b.point(lambda v:int(v*(1-0.3*warm))); im=Image.merge('RGB',(r,g,b))
    return im
def finish(im,i):
    a=np.asarray(im).astype(np.int16)+GRAIN[(i//2)%6][...,None]
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    return Image.composite(im,Image.new('RGB',(W,H)),VIG)

def shadow(im,x,y,w,strength=110):
    sh=Image.new('L',(W,H),0); ImageDraw.Draw(sh).ellipse([x-w/2,y-w*0.09,x+w/2,y+w*0.09],fill=strength)
    sh=sh.filter(ImageFilter.GaussianBlur(18)); im.paste((10,10,15),(0,0),sh)
def creature(im,x,y,scale,rot=0,flip=False,sy=1.0,light=1.0,warm=0,sh=True):
    if sh: shadow(im,x,y,SPR.width*scale*0.9)
    s=SPRF if flip else SPR
    w=int(s.width*scale); h=int(s.height*scale*sy)
    t=s.resize((w,h),Image.BILINEAR)
    rgb=grade(t.convert('RGB'),warm=warm,bright=light); t=Image.merge('RGBA',(*rgb.split(),t.split()[3]))
    if rot: t=t.rotate(rot,expand=True,resample=Image.BICUBIC)
    im.paste(t,(int(x-t.width/2),int(y-t.height)),t)

def cutout_person(im,x,gy,h,col,mood,t,kid=False,wave=0,girl=False,light=1.0):
    lay=Image.new('RGBA',(int(h*1.2),int(h*1.5)),(0,0,0,0)); d=ImageDraw.Draw(lay)
    person(d,lay.width/2,lay.height-8,h,col,mood,t,kid=kid,wave=wave,girl=girl)
    a=lay.split()[3]; b=a.filter(ImageFilter.MaxFilter(9))
    out=Image.new('RGBA',lay.size,(255,255,255,0)); out.paste((250,250,245,255),(0,0),b); out.alpha_composite(lay)
    if light!=1:
        rgb=grade(out.convert('RGB'),bright=light); out=Image.merge('RGBA',(*rgb.split(),out.split()[3]))
    shadow(im,x,gy,h*0.45,90)
    im.paste(out,(int(x-lay.width/2),int(gy-lay.height+8)),out)
