"""bhray.py (2027-01-02) - our own physically based black hole: light paths bent by Schwarzschild gravity (rs = 1), glowing gas disk with Doppler beaming, real Webb nebula as the lensed background.
python bhray.py out.npy W H cx cy scale(px per unit angle at 1 rs) elev roll bgscale bgcx bgcy [dim]"""
import numpy as np, cv2, sys
def fbm_disk():
    rng=np.random.default_rng(5); R,A=768,4096; t=np.zeros((R,A),np.float32)
    for o,(a,b,g) in enumerate(((10,5,1),(26,9,.8),(60,16,.65),(130,30,.5),(260,70,.38),(500,160,.25))):
        n=rng.random((a,b)).astype(np.float32); n=np.concatenate([n,n[:,:1]],1); u=cv2.resize(n,(A+1,R),interpolation=cv2.INTER_CUBIC)[:,:A]; t+=g*(u-.5)
    sh=np.zeros_like(t)                                                     # wind the streaks into spirals
    for i in range(R): sh[i]=np.roll(t[i],int(1500*(1-(i/R))**2))
    return (sh-sh.min())/np.ptp(sh)
def rm(t,x,y,bm=cv2.BORDER_REPLICATE):
    n=len(x);k=-(-n//1024);X=np.zeros(k*1024,np.float32);Y=X.copy();X[:n]=x;Y[:n]=y;r=cv2.remap(t,X.reshape(k,1024),Y.reshape(k,1024),cv2.INTER_LINEAR,borderMode=bm);return r.reshape(k*1024,-1)[:n]
def render(W,H,cx,cy,px,elev,roll,bg,bs,bcx,bcy,D=34.,rin=2.7,rout=13.,steps=420,ss=1,gain=1.0):
    TEX=fbm_disk(); Rn,An=TEX.shape; f=px*D
    out=np.zeros((H,W,3),np.float32); cr,sr=np.cos(roll),np.sin(roll); ce,se=np.cos(elev),np.sin(elev); rows=96
    for y0 in range(0,H,rows):
        y1=min(H,y0+rows); Y,X=np.mgrid[y0:y1,0:W].astype(np.float32); u=(X-cx)/f; v=-(Y-cy)/f; u,v=u*cr-v*sr,u*sr+v*cr
        d=np.stack([u,v,np.ones_like(u)],-1).reshape(-1,3); d/=np.linalg.norm(d,axis=1,keepdims=True)
        rot=lambda q:np.stack([q[:,0],q[:,1]*ce-q[:,2]*se,q[:,1]*se+q[:,2]*ce],1).astype(np.float32)
        p=np.repeat(rot(np.float32([[0,0,-D]])),len(d),0); v_=rot(d); h2=(np.cross(p,v_)**2).sum(1); col=np.zeros((len(d),3),np.float32); T=np.ones(len(d),np.float32); alive=np.ones(len(d),bool); idx=np.arange(len(d))
        for k in range(steps):
            r=np.sqrt((p*p).sum(1)); dt=np.clip(.10*(r-.55),.02,1.6)[:,None]
            a=lambda q:-1.5*h2[:,None]*q/((q*q).sum(1)[:,None]**2.5)
            vm=v_+a(p)*dt/2; pn=p+vm*dt; vn=vm+a(pn)*dt/2
            c=np.nonzero((p[:,1]*pn[:,1]<0))[0]
            if len(c):
                s=(p[c,1]/(p[c,1]-pn[c,1]))[:,None]; q=p[c]+(pn[c]-p[c])*s; rr=np.hypot(q[:,0],q[:,2]); m=(rr>rin)&(rr<rout)
                if m.any():
                    c=c[m];q=q[m];rr=rr[m]; x=(rr-rin)/(rout-rin); an=(np.arctan2(q[:,2],q[:,0])/(2*np.pi))%1
                    n=rm(TEX,an*(An-1),x*(Rn-1))[:,0]
                    vk=np.sqrt(.5/(rr-1)); vx,vz=-q[:,2]/rr*vk,q[:,0]/rr*vk; dv=v_[c]; los=-(vx*dv[:,0]+vz*dv[:,2])/np.linalg.norm(dv,axis=1); g=np.sqrt(np.clip(1-1.5/rr,.02,1))/(1-los*.85)
                    I=(rin/rr)**1.9*(.28+1.5*np.clip(n-.18,0,1)**1.7)*np.clip(x/.03,0,1)*np.clip((1-x)/.30,0,1)**1.3
                    t=np.clip((rin/rr)**.62*g,.15,2.2); B=I*g**2.7*3.4
                    C=np.stack([np.clip(1.15*t**.35,0,2),np.clip(.72*t**1.35,0,2),np.clip(.46*t**2.5,0,2)],1)*B[:,None]
                    al=np.clip((.35+1.0*n)*np.clip((1-x)/.35,0,1),0,.96); ii=idx[c]; col[ii]+=T[ii][:,None]*C; T[ii]*=1-al
            p,v_=pn,vn; r=np.sqrt((p*p).sum(1)); dead=r<1.02; esc=(r>D*1.15)&((p*v_).sum(1)>0); T[idx[dead]]=0
            if esc.any():
                e=np.nonzero(esc)[0]; dv=v_[e]; dv=np.stack([dv[:,0],dv[:,1]*ce+dv[:,2]*se,-dv[:,1]*se+dv[:,2]*ce],1); w=np.maximum(np.abs(dv[:,2]),.05); U,V=dv[:,0]/w,dv[:,1]/w; U,V=U*cr+V*sr,-U*sr+V*cr
                sx=cx+U*f; sy=cy-V*f; mx=bcx+(sx-W/2)/bs; my=bcy+(sy-H/2)/bs; s_=rm(bg,mx,my,cv2.BORDER_REFLECT); ii=idx[e]; col[ii]+=T[ii][:,None]*s_
            keep=~(dead|esc)
            if not keep.all(): p,v_,h2,idx=p[keep],v_[keep],h2[keep],idx[keep]
            if len(idx)==0: break
        out[y0:y1]=col.reshape(y1-y0,W,3)
    return out*gain
def finish(o,bloom=1.0):
    """wide glow + film curve"""
    b=np.zeros_like(o); hi=np.clip(o-.55,0,6); H,W=o.shape[:2]
    for s,g in ((4,.30),(14,.22),(45,.16),(130,.13)): sm=cv2.resize(hi,(max(1,W//4),max(1,H//4)),interpolation=cv2.INTER_AREA); b+=g*cv2.resize(cv2.GaussianBlur(sm,(0,0),s/4*W/1400+.3),(W,H))
    o=o+b*bloom; return 255*(1-np.exp(-1.55*o))**1.08
