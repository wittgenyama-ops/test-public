from real import *
from aerial import aerial_view, cloudlayer
PH={}
def photo(name):
    if name not in PH:
        im=ImageOps.exif_transpose(Image.open(DL+name)).convert('RGB')
        s=max(W*1.12/im.width,H*1.12/im.height); PH[name]=(im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS),s)
    return PH[name]
class Shot:
    def __init__(s,name,t,dur,center,z0,z1,pan=(0,0),shake=1.0):
        bg,sc=photo(name); s.sc=sc
        u=t/dur; s.z=lerp(z0,z1,u); cw,ch=W/s.z,H/s.z
        sx=math.sin(t*1.7)*3*shake+math.sin(t*4.3)*1.5*shake; sy=math.cos(t*1.3)*2.5*shake+math.sin(t*5.1)*1.2*shake
        cx=center[0]*sc+pan[0]*u+sx; cy=center[1]*sc+pan[1]*u+sy
        cx=min(max(cx,cw/2),bg.width-cw/2); cy=min(max(cy,ch/2),bg.height-ch/2)
        s.x0,s.y0=cx-cw/2,cy-ch/2
        s.img=bg.crop((int(s.x0),int(s.y0),int(s.x0+cw),int(s.y0+ch))).resize((W,H),Image.BILINEAR)
    def p(s,x,y): return ((x*s.sc-s.x0)*s.z,(y*s.sc-s.y0)*s.z)
    def k(s): return s.sc*s.z
PPM={'p0.jpg':lambda y:max(5,(y-950)*0.42),'p1.jpg':lambda y:max(5,(y-1020)*0.43)}
def raicorn_at(im,sh,name,x,y,height_m=2.7,**kw):
    fx,fy=sh.p(x,y); scale=height_m*PPM[name](y)/BASE_H*sh.k()
    creature(im,fx,fy,scale,**kw); return fx,fy,scale
def human_at(im,sh,name,x,y,height_m,col,mood,t,**kw):
    fx,fy=sh.p(x,y); h=height_m*PPM[name](y)*sh.k()/1.05
    cutout_person(im,fx,fy,h,col,mood,t,**kw)

FR=[0]
def out(im,src):
    FR[0]+=1; im.paste(finish(src,FR[0]))

def title(im,d,t,dur):
    v=grade(aerial_view(lerp(1.0,1.3,t/dur)),bright=0.95,sat=1.05); cloudlayer(v,t,seed=5,alpha=120)
    d=ImageDraw.Draw(v)
    bigtext(d,'らいこーん',170,110,(230,50,60))
    bigtext(d,'だいいちわ',320,46,(40,60,120))
    bigtext(d,'あながわを あるく',390,60,(40,60,120))
    d.text((W-330,H-36),'しゃしん：こくどちりいん',font=F(20),fill=(255,255,255))
    out(im,v)
def walk(im,d,t,dur):
    sh=Shot('p0.jpg',t,dur,(960,800),1.0,1.08)
    v=sh.img
    u=ease(t/(dur-1)); x=lerp(2050,1150,u); y=lerp(1235,1215,u)
    bob=abs(math.sin(t*5))*12
    raicorn_at(v,sh,'p0.jpg',x,y-bob/sh.k(),height_m=3.0,rot=math.sin(t*5)*2)
    out(im,v)
def adults(im,d,t,dur):
    sh=Shot('p0.jpg',t,dur,(800,850),1.15,1.22,shake=1.6)
    v=sh.img
    raicorn_at(v,sh,'p0.jpg',1150,1215-abs(math.sin(t*3))*4,height_m=3.0)
    for x,y,c in ((470,1150,(60,70,110)),(640,1165,(150,60,60)),(1550,1200,(70,110,80)),(1720,1210,(120,100,60))):
        human_at(v,sh,'p0.jpg',x+(-1 if x<1000 else 1)*min(t,1)*40,y,1.7,c,'shock',t)
    dd=ImageDraw.Draw(v)
    if t>0.5: bubble(v,120,110,'えええっ！？')
    if t>1.5: bubble(v,930,140,'なにあれ！？')
    if t>2.5: bubble(v,380,40,'らいおん…？ ゆにこーん…？',28)
    out(im,v)
def kids(im,d,t,dur):
    sh=Shot('p1.jpg',t,dur,(520,1130),1.45,1.55,shake=1.2)
    v=sh.img
    raicorn_at(v,sh,'p1.jpg',470,1250-abs(math.sin(t*4))*10/1,height_m=3.6,rot=math.sin(t*4)*3)
    for i,(x0,y) in enumerate(((80,1350),(200,1330),(330,1370),(700,1290),(610,1310))):
        x=lerp(x0,470+(x0-470)*0.5,ease(t/2.5))
        human_at(v,sh,'p1.jpg',x,y,1.2,KIDCOLS[i],'joy',t,kid=True)
    dd=ImageDraw.Draw(v); hearts(dd,sh.p(470,1150)[0],t,n=7,spread=160,base=520)
    if t>0.6: bubble(v,40,60,'らいこーんだ！！')
    if t>1.8: bubble(v,820,90,'かっこいい〜！')
    if t>3.2: bubble(v,420,20,'いっしょに あそぼう！')
    out(im,v)
def wings(im,d,t,dur):
    sh=Shot('p1.jpg',t,dur,(700,1050),1.15,1.0,shake=0.8)
    v=grade(sh.img,warm=0.7,bright=0.85)
    lift=0 if t<2.5 else (t-2.5)**2*140
    fx,fy=sh.p(470,1250); scale=3.6*PPM['p1.jpg'](1250)/BASE_H*sh.k()*(1+max(0,t-2.5)*0.25)
    if lift<200: shadow(v,fx,fy,SPR.width*scale*0.9*max(0.2,1-lift/300),int(110*max(0,1-lift/250)))
    creature(v,fx,fy-lift,scale,sy=1+math.sin(t*14)*0.06*ease(t/1.2),warm=0.5,sh=False,rot=-6*clamp(t-2.5))
    for i,(x,y) in enumerate(((150,1370),(320,1380),(700,1310))):
        human_at(v,sh,'p1.jpg',x,y,1.2,KIDCOLS[i],'joy',t,kid=True,wave=1,light=0.85)
    if t>0.4: bubble(v,60,80,'つばさを ひろげた！')
    out(im,v)
def fly(im,d,t,dur):
    v=grade(aerial_view(lerp(1.0,4.6,ease(t/dur))),warm=0.75,bright=lerp(0.95,0.8,t/dur))
    cloudlayer(v,t,seed=3,alpha=160,speed=320)
    creature(v,W*0.5+math.sin(t*1.3)*40,H*0.62,lerp(0.9,0.45,ease(t/dur)),rot=10+math.sin(t*6)*5,sy=1+math.sin(t*14)*0.06,sh=False,warm=0.35)
    cloudlayer(v,t*1.4,seed=9,alpha=110,n=3,speed=520)
    out(im,v)
def ending(im,d,t,dur):
    v=grade(aerial_view(4.6+t*0.05),warm=0.9,bright=0.55); cloudlayer(v,t,seed=3,alpha=140)
    creature(v,W*0.78,320+math.sin(t*2)*10,0.25,rot=10,sh=False,warm=0.4)
    dd=ImageDraw.Draw(v); bigtext(dd,'またね、らいこーん！',250,76,(255,255,255),stroke=(200,60,90))
    for i,l in enumerate(['Photos: "Anagawa Station (Chiba) east 3 4 2024" by Archiroid21 (CC BY-SA 4.0),',
                          '"Anagawa Station" by 掬茶 (CC BY-SA 3.0), via Wikimedia Commons /',
                          'Aerial: 国土地理院 地理院タイル (シームレス空中写真)']):
        dd.text((40,600+i*30),l,font=F(20),fill=(255,255,255),stroke_width=2,stroke_fill=(0,0,0))
    out(im,v)
T=lambda s:(lambda t:s)
def seq(*pp):
    return lambda t: [s for t0,s in pp if t>=t0][-1]
SCENES=[(4.5,title,None),
 (9,walk,seq((0,'あるひ、ちばけんの あながわに…'),(4,'ふしぎな「らいこーん」が あらわれた！'))),
 (7,adults,T('おとなたちは びっくり！')),
 (9,kids,T('でも こどもたちは おおよろこび！')),
 (5.5,wings,T('らいこーんは おおきな つばさを ひろげて…')),
 (7,fly,T('おおぞらへ とびたっていった！')),
 (5,ending,None)]
if __name__=='__main__':
    import os; os.makedirs('out',exist_ok=True)
    print(render(SCENES,'out/raicorn_01_real.mp4',seed=11))
