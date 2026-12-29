import json,numpy as np,soundfile as sf,subprocess
T=json.load(open('t.json'));SR=44100;N=int(T['TOT']*SR);t=np.arange(N)/SR
def L(f):
    subprocess.check_call(['ffmpeg','-v','error','-y','-i',f,'-ac','1','-ar',str(SR),'_x.wav']);x=sf.read('_x.wav')[0];x=x[:N];return np.pad(x,(0,N-len(x)))
v=np.zeros(N)
for i in range(4):
    x=sf.read(f'l{i}.wav')[0];s=int(T['st'][i]*SR);x=x[:N-s];v[s:s+len(x)]+=x
rms=lambda x:np.sqrt((x**2).mean())+1e-9
cr=L('crowd.mp3');dr=L('drums.mp3');cr*=.028/rms(cr);dr*=.030/rms(dr)
env=np.convolve(np.abs(v),np.ones(4410)/4410,'same');duck=1-.45*np.clip(env/.05,0,1)
sw=1+1.6*np.exp(-((t-T['zero']-.5)/.45)**2)+.9*np.exp(-(t/.35)**2)
b=(cr*sw+dr)*duck; rng=np.random.default_rng(1)
for c in T['cuts'][1:]:
    s=int((c-.16)*SR);n=int(.34*SR);u=np.arange(n)/n;z=rng.standard_normal(n);z=np.convolve(z,np.ones(9)/9,'same');b[s:s+n]+=.10*z*np.sin(np.pi*u)**2
s=int(T['zero']*SR);n=min(N-s,int(.6*SR));u=np.arange(n)/SR;b[s:s+n]+=.28*np.sin(2*np.pi*(48*u+ 6*(1-np.exp(-u*18))))*np.exp(-u*7)
m=v*1.15+b;m[-1300:]*=np.linspace(1,0,1300);sf.write('mix.wav',np.stack([m,m],1)*.7,SR)
