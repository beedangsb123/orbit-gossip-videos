import sys; sys.path.insert(0,'/home/claude/w/f'); sys.path.insert(0,'/home/claude/w/b4')
from ft import *; from bhray import render,finish; import scipy.ndimage as nd
F7='/home/claude/w/f/orbitron.ttf'; os.makedirs('out4',exist_ok=True)
BG=(rd('carina.jpg')/255)**1.55*.80; Z=np.zeros_like(BG)
# astronaut (real NASA photo, tiny, in shadow with orange rim light)
a=rd('as_s84-27017.jpg'); a=cv2.resize(a,None,fx=.3,fy=.3,interpolation=cv2.INTER_AREA); H0,W0=a.shape[:2]; top=a[:int(H0*.60)]
m=(cv2.GaussianBlur(top.max(2),(0,0),1.2)>38).astype(np.uint8); bl=cv2.GaussianBlur(top,(0,0),1.5); m[(bl[...,2]>bl[...,0]*1.22+6)&(np.arange(top.shape[0])[:,None]>H0*.50)]=0; m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9))); l,n=nd.label(m); sz=nd.sum(m,l,range(1,n+1)); m=nd.binary_fill_holes(l==1+int(np.argmax(sz))).astype(np.float32); m=cv2.GaussianBlur(cv2.erode(m,np.ones((3,3))),(0,0),1)
ys_,xs_=np.where(m>.5); b=(slice(ys_.min(),ys_.max()+1),slice(xs_.min(),xs_.max()+1)); AM=m[b]; AI=top[b]; print('astro',AM.shape)
def astro(f,x,y,h,lx=-1,ly=-.6,ang=0,flip=False):
    """lx,ly = direction the light comes from"""
    k=h/AM.shape[0]; w=int(AM.shape[1]*k); im=cv2.resize(AI,(w,h),interpolation=cv2.INTER_AREA); mk=cv2.resize(AM,(w,h),interpolation=cv2.INTER_AREA); p=40; im=cv2.copyMakeBorder(im,p,p,p,p,0); mk=cv2.copyMakeBorder(mk,p,p,p,p,0)
    if flip: im,mk=im[:,::-1].copy(),mk[:,::-1].copy()
    M=cv2.getRotationMatrix2D((im.shape[1]/2,im.shape[0]/2),ang,1); im=cv2.warpAffine(im,M,im.shape[1::-1]);mk=cv2.warpAffine(mk,M,mk.shape[1::-1])
    d=h*.05; sh=cv2.warpAffine(mk,np.float32([[1,0,-lx*d],[0,1,-ly*d]]),mk.shape[1::-1]); rim=np.clip(mk-cv2.GaussianBlur(sh,(0,0),h*.018),0,1)
    g=im.mean(2,keepdims=True); c=g*np.float32((.34,.36,.50))*.85+rim[...,None]*np.float32((255,176,84))*1.25*(.35+g/255); hh,ww=mk.shape; y0,x0=int(y-hh/2),int(x-ww/2); Y0,Y1,X0,X1=max(0,y0),min(f.shape[0],y0+hh),max(0,x0),min(f.shape[1],x0+ww)
    q=mk[Y0-y0:Y1-y0,X0-x0:X1-x0,None]; f[Y0:Y1,X0:X1]=f[Y0:Y1,X0:X1]*(1-q)+np.clip(c[Y0-y0:Y1-y0,X0-x0:X1-x0],0,255)*q; return f
def bh(W,H,cx,cy,px,el,ro,bs,bx,by,ss=2,disk=4.2,bloom=1.0):
    A=(W*ss,H*ss,cx*ss,cy*ss,px*ss,np.radians(el),np.radians(ro)); o=render(*A,BG,bs*ss,bx,by)+render(*A,Z,bs*ss,bx,by)*(disk-1); o=cv2.resize(np.minimum(o,9),(W,H),interpolation=cv2.INTER_AREA); return finish(o,bloom)
save=lambda n,x:cv2.imwrite('out4/'+n,np.clip(x,0,255).astype(np.uint8)[:,:,::-1])
def contrast(f): f=np.clip(f,0,255)/255; f=f*.75+.25*(f*f*(3-2*f)); g=f.mean(2,keepdims=True); return np.clip(g+(f-g)*1.12,0,1)*255
if __name__=='__main__':
    p=bh(1080,1080,530,500,66,7,-19,1.5,700,300); p=astro(contrast(p),790,815,215,-.75,-.7,-8); save('profile-picture.png',p)
    y=bh(2560,1440,1735,712,62,6,-13,1.45,1060,430); y=contrast(y); y=gal(y,2405,595,300,20); y=put(y,np.dstack([BALL[...,:3]*np.float32((1.0,.86,.74)),BALL[...,3]]),95,850,620,glow=(255,140,60),ga=.5); y=astro(y,1968,842,128,-.8,-.6,0)
    X=np.arange(2560,dtype=np.float32);d=1-.45*np.exp(-((X-930)/520)**4);Y_=np.arange(1440,dtype=np.float32);y=y*(1-(1-d)[None,:,None]*np.exp(-((Y_-740)/190)**4)[:,None,None])
    save('youtube-banner.png',title(clip8(y),F7,(545,748,790),'ORBIT GOSSIP','orbitron.ttf'))
    f=bh(1640,624,1215,300,49,6,-13,.95,1060,470); f=contrast(f); f=gal(f,150,120,270); f=put(f,np.dstack([BALL[...,:3]*np.float32((1.0,.86,.74)),BALL[...,3]]),60,560,520,glow=(255,140,60),ga=.5); f=astro(f,1440,505,120,-.8,-.7,0)
    save('facebook-cover.png',title(clip8(f),F7,(268,400,600),'ORBIT GOSSIP','orbitron.ttf'))
    p=cv2.imread('out4/profile-picture.png');m=np.zeros((1080,1080,1),np.uint8);cv2.circle(m,(540,540),540,1,-1);q=p*m+(1-m)*255;S=np.full((1420,1700,3),255,np.uint8);r=lambda a,w,h:cv2.resize(a,(w,h),interpolation=3)
    y=cv2.imread('out4/youtube-banner.png');f=cv2.imread('out4/facebook-cover.png');S[10:510,10:510]=r(q,500,500);S[10:120,530:640]=r(q,110,110);S[130:178,530:578]=r(q,48,48);S[10:506,800:1682]=r(y,882,496);S[530:804,10:1670]=r(y[509:931],1660,274);S[820:1093,10:1010]=r(y[509:931,507:2053],1000,273);S[1105:1409,10:810]=r(f,800,304);cv2.imwrite('chk4.jpg',S)
