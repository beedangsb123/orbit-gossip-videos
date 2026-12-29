import json,subprocess,sys,math,numpy as np,cairo,soundfile as sf
W,H,FPS=1080,1920,30
M=json.load(open('meta.json')); st=[0]
for m in M: st.append(st[-1]+m['dur'])
TOT=st[-1]; w=lambda i,j:st[i]+M[i]['words'][j][1]
O,S='dl/oly.mp4','dl/sw.mp4'
c1=w(0,3)-.05; c2=w(1,2)-.05; c3=w(3,2)-.06; e0=77.02
# file, out start,end, src start, speed, crop centre x (0..1) start/end, zoom start/end, centre y
SH=[(O,0,c1,10.02,1,.50,.455,1.0,1.03,.5),(S,c1,st[1],38.3,1,.34,.62,1.0,1.0,.5),
(O,st[1],c2,64.25,1,.50,.50,1.0,1.03,.5),(O,c2,st[2],64.25+c2-st[1],1,.50,.50,1.16,1.24,.56),
(O,st[2],st[3],e0-.62,1,.50,.50,1.0,1.0,.5),(O,st[3],c3,e0-.62+st[3]-st[2],1,.51,.51,1.0,1.10,.42),
(O,c3,TOT,24.85,1,.50,.50,1.12,1.0,.35)]
INK=(.04,.05,.09); CY=(.24,.96,1); PK=(1,.24,.60); YE=(1,.88,.30)
def face(c,b,sz,it=False): c.select_font_face("Poppins" ,cairo.FONT_SLANT_ITALIC if it else 0,cairo.FONT_WEIGHT_BOLD if b else 0); c.set_font_size(sz)
def tx(c,s,x,y,sz,col=(1,1,1),al='l',a=1,b=1,it=False,sh=True):
    face(c,b,sz,it); e=c.text_extents(s); x-= {'l':0,'c':e.x_advance/2,'r':e.x_advance}[al]
    if sh:
        for k in (7,4): c.move_to(x,y); c.text_path(s); c.set_source_rgba(0,0,0,.35*a); c.set_line_width(k*1.6); c.set_line_join(1); c.stroke()
    c.move_to(x,y); c.set_source_rgba(*col,a); c.show_text(s); return e.x_advance
def rr(c,x,y,ww,h,r):
    c.new_path()
    for ax,ay,s in((x+ww-r,y+r,-90),(x+ww-r,y+h-r,0),(x+r,y+h-r,90),(x+r,y+r,180)): c.arc(ax,ay,r,math.radians(s),math.radians(s+90))
    c.close_path()
eo=lambda u:1-(1-min(1,max(0,u)))**4
def lower(c,t,t0,t1,big,lab,val,vc=YE):
    if not t0<=t<t1:return
    k=eo((t-t0)/.35)*(1-eo((t-t1+.18)/.18) if t>t1-.18 else 1); x=60-1100*(1-k); y=1350
    rr(c,x,y,820,150,18); c.set_source_rgba(*INK,.86); c.fill(); c.set_source_rgb(*PK); c.rectangle(x,y+18,10,114); c.fill()
    tx(c,big,x+38,y+66,50,sh=False,it=True); v=eo((t-t0-.2)/.3)
    a=tx(c,lab,x+38,y+122,34,(.75,.8,.9),sh=False,b=0); tx(c,val,x+38+a+14,y+122,38,vc,sh=False,a=v)
def caps():
    out=[]
    for i,m in enumerate(M):
        ws=m['words'];cur=[]
        for j,x in enumerate(ws):
            cur.append(j)
            if len(cur)==3 or x[0][-1] in '.!?' : out.append([st[i]+ws[cur[0]][1]-.05,' '.join(ws[q][0] for q in cur),m['speaker']]);cur=[]
        if cur: out.append([st[i]+ws[cur[0]][1]-.05,' '.join(ws[q][0] for q in cur),m['speaker']])
    return out
C=caps()
def overlay(c,t):
    for y0,y1,a0,a1 in((0,430,.55,0),(1050,1920,0,.62)):
        g=cairo.LinearGradient(0,y0,0,y1);g.add_color_stop_rgba(0,0,0,0,a0);g.add_color_stop_rgba(1,0,0,0,a1);c.set_source(g);c.rectangle(0,y0,W,y1-y0);c.fill()
    rr(c,60,190,330,62,31); c.set_source_rgba(*INK,.85); c.fill(); a=tx(c,"ORBIT ",88,233,34,sh=False); tx(c,"GOSSIP",88+a,233,34,PK,sh=False)
    tx(c,"SPACE GAMES",60,306,40,YE,it=True); tx(c,"Real footage: NASA",60,346,25,(.9,.92,.96),b=0)
    tx(c,f"{5*t:04.1f} MI",1020,240,58,CY,'r'); tx(c,"flown since you hit play",1020,280,26,(1,1,1),'r',b=0)
    lower(c,t,c1+.05,st[1],"SPACE STATION","SPEED","5 MILES PER SECOND",CY)
    lower(c,t,st[1]+.15,st[2],"WEIGHTLIFTING","TOTAL WEIGHT","0 LB" if t>=c2 else "...")
    lower(c,t,st[2]+.1,st[3],"GYMNASTICS","LANDING","STILL WAITING")
    if t>=c3:
        k=eo((t-c3)/.3); c.save(); c.translate(540,1370); s=1+.5*(1-k); c.scale(s,s); rr(c,-330,-105,660,200,26); c.set_source_rgba(*INK,.88*k); c.fill()
        tx(c,"FINAL SCORE",0,-42,36,(.75,.8,.9),'c',k,sh=False); tx(c,"ZERO G",0,65,108,YE,'c',k,sh=False,it=True); c.restore()
    cur=[x for x in C if x[0]<=max(t,.09)]
    if cur:
        x=cur[-1]; k=eo((t-x[0])/.12) if t>.15 else 1; tx(c,x[1],540,1580,66,(1,1,1) if x[2]=='M' else (1,.78,.88),'c',k)
def frames(sh):
    f,a,b,s,sp,x0,x1,z0,z1,cy=sh; n0,n1=round(a*FPS),round(b*FPS); n=n1-n0
    vf=(f"minterpolate=fps={FPS/sp:.3f}:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if sp<.9 else "")+f"setpts=(PTS-STARTPTS)/{sp},fps={FPS},tpad=stop_mode=clone:stop_duration=1,scale=3413:1920:flags=lanczos,unsharp=5:5:0.5,eq=contrast=1.05:saturation=1.10:gamma=1.06,format=bgra"
    p=subprocess.Popen(["ffmpeg","-v","error","-ss",str(s),"-t",str((b-a)*sp+.3 if sp>.9 else (b-a)*sp),"-i",f,"-an","-vf",vf,"-frames:v",str(n),"-f","rawvideo","-"],stdout=subprocess.PIPE)
    for i in range(n):
        d=p.stdout.read(3413*1920*4)
        if len(d)<3413*1920*4: print("SHORT",f,s,i,n); d=last
        last=d; u=i/max(1,n-1); yield n0+i,d,x0+(x1-x0)*u,z0+(z1-z0)*u,cy,i
want=[round(float(v)*FPS) for v in sys.argv[2:]] if sys.argv[1]=='stills' else None
if not want: p=subprocess.Popen(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","bgra","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-preset","veryfast","-crf","17","-pix_fmt","yuv420p","v.mp4"],stdin=subprocess.PIPE)
for sh in SH:
    if want and not any(round(sh[1]*FPS)<=q<round(sh[2]*FPS) for q in want): continue
    for n,d,cx,z,cy,i in frames(sh):
        if want and n not in want: continue
        src=cairo.ImageSurface.create_for_data(bytearray(d),cairo.FORMAT_RGB24,3413,1920)
        im=cairo.ImageSurface(cairo.FORMAT_RGB24,W,H); c=cairo.Context(im); z*=1+.05*math.exp(-i/2.5) if n else 1
        c.save(); c.translate(W/2,H*cy); c.scale(z,z); c.translate(-min(3413-W/2,max(W/2,cx*3413)),-H*cy); c.set_source_surface(src); c.paint(); c.restore()
        overlay(c,n/FPS); im.flush()
        if want: im.write_to_png(f"q_{n/FPS:.2f}.png")
        else: p.stdin.write(im.get_data())
if not want: p.stdin.close();p.wait()
json.dump({'TOT':TOT,'cuts':[s[1] for s in SH],'zero':c3,'st':st},open('t.json','w')); print(TOT,[round(s[1],2) for s in SH])
