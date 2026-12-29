import sys,os,math,subprocess
sys.path.insert(0,"/home/claude/orbit-gossip-videos/pipeline")
import numpy as np,cv2,cairo,cine as K
from photoplanet import Planet
from engine import text,ease
W,H,FPS,T=1080,1920,30,9.0
P=Planet("jup.jpg"); 
if not os.path.isdir("sf"): os.makedirs("sf"); subprocess.check_call("ffmpeg -v error -ss 17 -t 10 -i sun.mp4 -vf crop=1700:1080:110:0,scale=2720:-1:flags=lanczos -q:v 2 sf/%04d.jpg",shell=True)
S=sorted(os.listdir("sf")); rng=np.random.default_rng(3); st=np.zeros((H,W),np.float32)
for x,y,b in rng.random((520,3)): cv2.circle(st,(int(x*W),int(y*H)),1 if b<.93 else 2,float(60+190*b**4),-1,cv2.LINE_AA)
CAP=[(0.0,2.0,"This planet is being stretched"),(2.0,4.2,"into a FOOTBALL."),(4.2,6.6,"Its star is pulling that hard."),(6.6,9,"One lap: 22 hours.")]
def frame(t):
    f=np.repeat(st[...,None],3,2)*np.float32((1,.93,.85))*.8
    i=min(int(t*FPS*0.6),len(S)-1); s=cv2.imread("sf/"+S[i])[:,:,::-1].astype(np.float32)
    z=1.0+.05*t/T; sh,sw=s.shape[:2]
    # real Sun fills the bottom; screen blend over the stars
    M=np.float32([[z,0,W/2-sw/2*z],[0,z,H-sh*z*0.62]])
    s=cv2.warpAffine(s,M,(W,H),flags=cv2.INTER_LINEAR); 
    ramp=(np.clip((np.arange(H)-(H-sh*z*0.62))/460,0,1)**1.3)[:,None,None]
    g=np.clip((s.max(2)*.6+s.mean(2)*.4-10)/175,0,1.25)
    s=np.stack([255*np.clip(g*1.75,0,1),255*np.clip(g*1.25-.10,0,1)**1.35,190*np.clip(g*1.3-.55,0,1)**1.5],2)*ramp
    f=255-(255-np.clip(f*(1-np.clip(s.mean(2,keepdims=True)/60,0,1)),0,255))*(255-np.clip(s,0,255))/255
    k=ease(min(1,max(0,(t-.3)/3.2)))
    r=285*(1+.10*t/T); stv=1+.34*k
    f=P.draw(f.astype(np.float32),W*.5+18*math.sin(t*.5),640,r/ (stv**.4),t*.16+1.0,light=(-.35,.86,.42),stretch=stv,angle=math.pi/2-.22,tint=(1.18,.80,.62),rim=(255,140,70),gain=1.75,flow=.05,ambient=.045)
    b=cv2.GaussianBlur(cv2.resize(np.clip(f-150,0,255).astype(np.float32),(W//4,H//4)),(0,0),14); f=f+cv2.resize(b,(W,H))*.55
    f=K.grade(f,t,lift=30,tint=(150,95,70))
    a=np.zeros((H,W,4),np.uint8); sf=cairo.ImageSurface.create_for_data(a,cairo.FORMAT_ARGB32,W,H); c=cairo.Context(sf)
    for x,y,s_ in CAP:
        if x<=t<y: text(c,s_,W/2,1430,min(66,66*930/max(1,K.text_w(c,s_,66))),stroke=8,alpha=min(1,(t-x)/.12+.2) if x else 1)
    text(c,"Illustration · real NASA Sun footage + Jupiter map · stretch exaggerated",W/2,1545,25,stroke=4,alpha=.85)
    sf.flush(); al=a[...,3:4]/255.; return np.clip(f*(1-al)+a[...,2::-1].astype(np.float32),0,255).astype(np.uint8)
if len(sys.argv)>1:
    cv2.imwrite("s.jpg",np.hstack([cv2.resize(frame(float(x)),(540,960),interpolation=cv2.INTER_AREA) for x in sys.argv[1:]])[:,:,::-1])
else:
    p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -movflags +faststart photoreal-proof-shot.mp4",shell=True,stdin=subprocess.PIPE)
    for i in range(int(T*FPS)): p.stdin.write(frame(i/FPS).tobytes())
    p.stdin.close(); p.wait()
