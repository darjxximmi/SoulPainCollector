import numpy as np, math, random
from PIL import Image
from scipy import ndimage
rng=np.random.default_rng(7); random.seed(7)
def save(a,n): Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA').save(n)
def noise(h,w,scale,oct=4,seed=0):
    r=np.random.default_rng(seed); out=np.zeros((h,w))
    for o in range(oct):
        s=max(1,int(scale/(2**o))); g=r.random((h//s+2,w//s+2))
        up=ndimage.zoom(g,s,order=1)[:h,:w]; out+=up/(2**o)
    out=(out-out.min())/(out.max()-out.min()); return out
def hexc(s): return np.array([int(s[i:i+2],16) for i in (1,3,5)],float)
# ---------- background 800x450 ----------
W,H=800,450
y=np.linspace(0,1,H)[:,None]
bg=np.zeros((H,W,4)); bg[...,3]=255
base=hexc('#0a0918')*(1-y)+hexc('#110d26')*y
bg[...,:3]=base[:,None,:]
n1=noise(H//4+1,W//4+1,24,4,1); n1=np.kron(n1,np.ones((4,4)))[:H,:W]
n2=noise(H//4+1,W//4+1,16,4,2); n2=np.kron(n2,np.ones((4,4)))[:H,:W]
n3=noise(H//3+1,W//3+1,10,3,3); n3=np.kron(n3,np.ones((3,3)))[:H,:W]
bay=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.0
D=np.tile(bay,(H//4+1,W//4+1))[:H,:W]
q=lambda arr,p: np.percentile(arr,p)
dust=n1>q(n1,55)
bg[...,:3][dust]=bg[...,:3][dust]*0.6+hexc('#191334')*0.4
v1=n1+0.04*D
for p,col in [(80,'#1f1840'),(88,'#2a1f52'),(94,'#3a2a68')]:
    bg[...,:3][v1>q(n1,p)]=hexc(col)
pm=n2*(n1>q(n1,60))+0.04*D
for p,col in [(90,'#3a2258'),(95,'#552e78'),(98.3,'#7a3f96')]:
    bg[...,:3][pm>q(pm,p)]=hexc(col)
om=n3*(n2>q(n2,55))*(n1>q(n1,40))+0.04*D
for p,col in [(95,'#3e2020'),(97.5,'#6a3522'),(99.1,'#9a5228')]:
    bg[...,:3][om>q(om,p)]=hexc(col)
for i in range(520):
    x=rng.integers(0,W); yy=rng.integers(0,H); b=rng.choice([110,150,200,255],p=[.4,.3,.2,.1])
    tint=np.array([b,b,min(255,b+20)])
    bg[yy,x,:3]=tint
for i in range(14):
    x=rng.integers(3,W-3); yy=rng.integers(3,H-3)
    bg[yy-1:yy+1,x-1:x+1,:3]=255
    if i%3==0:
        for d in (2,3): 
            for dx,dy in ((d,0),(-d-1,0),(0,d),(0,-d-1)): bg[yy+dy,x+dx,:3]=[200,200,235]
save(bg,'sp_bg.png')
# ---------- sun 128 ----------
S=128; c=S/2
sun=np.zeros((S,S,4)); yy,xx=np.mgrid[0:S,0:S]; r=np.hypot(xx-c+.5,yy-c+.5); ang=np.arctan2(yy-c,xx-c)
glow=np.clip(1-r/62,0,1)**2
sun[...,:3]=hexc('#ff7a1a'); sun[...,3]=glow*150
rays=np.zeros((S,S))
for k in range(16):
    a0=k*2*math.pi/16+0.1; L=34+ (22 if k%2==0 else 8)+rng.integers(-4,5)
    da=np.angle(np.exp(1j*(ang-a0)))
    wid=(0.16 if k%2==0 else 0.12)*(1-np.clip((r-24)/(L-24),0,1))
    rays=np.maximum(rays,((np.abs(da)<wid)&(r<L)&(r>20)).astype(float)*(1-np.clip((r-24)/(L-24),0,1)))
mn=noise(S,S,6,3,9)
rm=rays>0.02
cols=[hexc('#ff6a10'),hexc('#ff9a1e'),hexc('#ffcf3a')]
idx=np.clip((rays*3).astype(int),0,2)
for i in range(3):
    m=rm&(idx==i); sun[...,:3][m]=cols[i]; sun[...,3][m]=255
core=r<26
v=(1-r/26)*0.8+mn*0.5
for t,col in [(0,'#ff8a1a'),(0.45,'#ffae22'),(0.7,'#ffd23a'),(0.95,'#fff07a')]:
    m=core&(v>t); sun[...,:3][m]=hexc(col); sun[...,3][m]=255
save(sun,'sp_sun.png')
# ---------- ringed planet 96x64 ----------
PW,PH=96,64; pl=np.zeros((PH,PW,4)); cx,cy,R=48,32,17
yy,xx=np.mgrid[0:PH,0:PW]
def ring(front):
    for rr,col in [(40,'#7a5a3a'),(37,'#e8d8b0'),(34,'#c9a878'),(31,'#efe2c0'),(28,'#a07850')]:
        e=((xx-cx)/rr)**2+((yy-cy)/(rr*0.32))**2
        # rotate a bit: tilt via shear
        m=(e<=1)&(e>((rr-3)/rr)**2*1.0)
        side=(yy-cy)+(xx-cx)*-0.18>0
        m=m&(side if front else ~side)
        pl[...,:3][m]=hexc(col); pl[...,3][m]=255
yy2=yy+(xx-cx)*0.18
ring(False)
d=np.hypot(xx-cx,yy-cy); sp=d<=R
band=np.sin((yy2-cy)/R*7.5+noise(PH,PW,5,2,4)*1.2)
lit=np.clip(((-(xx-cx))*0.6+(-(yy-cy))*0.5)/R+0.4,0,1)*np.sqrt(np.clip(1-(d/R)**2,0,1))
pal=[hexc(x) for x in ['#4a2a18','#7a4a24','#b06e32','#d9944a','#efc07a']]
val=np.clip(lit*0.8+band*0.15+0.1+0.08*np.tile(bay,(PH//4+1,PW//4+1))[:PH,:PW],0,0.999)
for i in range(5):
    m=sp&((val*5).astype(int)==i); pl[...,:3][m]=pal[i]; pl[...,3][m]=255
ring(True)
save(pl,'sp_planet.png')
# ---------- asteroids ----------
def asteroid(s,seed,col):
    r=np.random.default_rng(seed); a=np.zeros((s,s,4)); yy,xx=np.mgrid[0:s,0:s]; c=s/2-.5
    ang=np.arctan2(yy-c,xx-c); rad=np.hypot(xx-c,yy-c)
    rr=(s/2-1)*(0.82+0.18*np.cos(ang*r.integers(2,4)+r.random()*6)*r.random()+0.06*np.sin(ang*5+r.random()*6))
    m=rad<=rr
    nz=noise(s,s,max(2,s//5),2,seed)
    lit=np.clip(((-(xx-c))*0.6+(-(yy-c))*0.7)/(s/2)*0.5+0.5,0,1)
    v=np.clip(lit*0.75+nz*0.35-0.05,0,0.999)
    for k in range(max(1,s//8)):
        kx,ky,kr=r.integers(1,s-1),r.integers(1,s-1),r.integers(1,max(2,s//7))
        cm=np.hypot(xx-kx,yy-ky)<kr; v[cm]*=0.6
    pal=[hexc(x) for x in col]
    for i in range(len(pal)):
        mm=m&((v*len(pal)).astype(int)==i); a[...,:3][mm]=pal[i]; a[...,3][mm]=255
    edge=m&~ndimage.binary_erosion(m); a[...,:3][edge]=a[...,:3][edge]*0.6
    return a
brown=['#2e1d18','#4e3226','#72503a','#9a7050','#b88c66']
grey=['#2a2a30','#4a4a52','#6e6e78','#94949c','#b8b8c0']
for i,(s,cl) in enumerate([(48,brown),(40,grey),(34,brown),(28,grey),(22,brown),(18,grey)]):
    save(asteroid(s,100+i,cl),'sp_ast%d.png'%i)
# field 320x180 many small
F=np.zeros((180,320,4)); pts=[]
for i in range(34):
    s=int(rng.choice([6,8,10,12,14,16,18]))
    x=int(rng.integers(0,320-s)); yv=int(rng.integers(0,180-s))
    a=asteroid(s,200+i,brown if i%2 else grey)
    reg=F[yv:yv+s,x:x+s]; mm=a[...,3]>0; reg[mm]=a[mm]
save(F,'sp_field.png')
# ---------- station 180x170 ----------
SW,SH=180,170; st=np.zeros((SH,SW,4)); yy,xx=np.mgrid[0:SH,0:SW]
def put(m,col,a=255): st[...,:3][m]=hexc(col); st[...,3][m]=a
put((np.abs(xx-96)<6)&(yy>20)&(yy<160),'#3a3f4a'); put((np.abs(xx-94)<2)&(yy>20)&(yy<160),'#5a6070')
def disc(cx,cy,rx,ry,th):
    top=((xx-cx)/rx)**2+((yy-cy)/ry)**2<=1
    bot=((xx-cx)/rx)**2+((yy-cy-th)/ry)**2<=1
    sidem=(np.abs(xx-cx)<=rx*np.sqrt(np.clip(1-0,0,1)))&(yy>=cy)&(yy<=cy+th)&(np.abs(xx-cx)<rx)
    body=(bot|sidem)&~top
    put(body,'#4a505c')
    win=body&((yy-cy-th//2)%1==0)&(np.abs(yy-(cy+th*0.55+ry*np.sqrt(np.clip(1-((xx-cx)/rx)**2,0,1))))<1.2)
    put(win&((xx//3)%2==0),'#7ff4ff'); put(win&((xx//3)%2==1),'#2aa6b8')
    put(top,'#c9ccd4')
    inner=((xx-cx)/(rx*0.72))**2+((yy-cy)/(ry*0.72))**2<=1
    put(top&inner,'#8e939e')
    trim=top&~(((xx-cx)/(rx*0.86))**2+((yy-cy)/(ry*0.86))**2<=1)
    put(trim&((xx//4)%3==0),'#2bd1c8')
    hub=((xx-cx)/(rx*0.3))**2+((yy-cy)/(ry*0.3))**2<=1
    put(hub,'#5b6270')
    for k in range(6):
        px=int(cx-rx*0.5+k*rx*0.2); py=int(cy-ry*0.25+(k%2)*3)
        put((xx>=px)&(xx<px+4)&(yy>=py)&(yy<py+3),'#ffd98a' if k%2 else '#3a4a7a')
    edge=(top|body)&~ndimage.binary_erosion(top|body); put(edge,'#1c1f26')
disc(98,128,70,15,12); disc(92,88,72,16,13); disc(86,46,64,14,12)
for ax in (70,104):
    put((np.abs(xx-ax)<2)&(yy>8)&(yy<40),'#a0a6b2'); put((np.abs(xx-ax)<2)&(yy>5)&(yy<10),'#ff4a3a')
for px in (112,126):
    put((xx>=px)&(xx<px+12)&(yy>=24)&(yy<36),'#2a3f7a'); put((xx>=px)&(xx<px+12)&(yy>=24)&(yy<36)&((xx%3==0)|(yy%3==0)),'#4a6ab0')
save(st,'sp_station.png')
print('ok')
