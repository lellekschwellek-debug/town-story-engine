import numpy as np,soundfile as sf,subprocess,sys
from scipy.signal import butter,sosfiltfilt
sys.path.insert(0,'/tmp/claude-0/s/706690698919/scratchpad');from plan3 import *
SR=48000;D=tm['duration'];n=int(D*SR);x=np.zeros(n);M='/tmp/claude-0/s/706690698919/scratchpad/ov/mu/'
def w(q,k=0):
    h=[i for i in range(len(W)-len(q.split())+1) if [z.strip('".,!?:').lower() for z in W[i:i+len(q.split())]]==q.split()];return TT[h[k]][0]
def ld(i,a,d):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(d),'-i',M+i+'.mp3','-ac','1','-ar','48000','-f','f32le','-'],capture_output=True).stdout,np.float32).astype(float)
frz,go,slime,hit,day,night,vault,mayor,cold,end=w('then everything'),w('its claw'),w('in this town a'),w('so i hit'),w('when the dust'),w('that night'),w('and there'),w('then i hear'),w('my blood'),D
def put(i,a,t0,t1,g=0,fi=.05,fo=.5):
    y=ld(i,a,t1-t0+.01);y=y/np.sqrt((y**2).mean())*.1*10**(g/20);k=len(y);q=np.arange(k)/SR;y=y*np.minimum(1,q/fi)*np.minimum(1,(q[-1]-q)/fo);o=int(t0*SR);k=min(k,n-o);x[o:o+k]+=y[:k]
put('145632',0,0,slime-.15,0,.02,.12)
a,b=int(frz*SR),int((go-.05)*SR);seg=x[a:b].copy();lo=sosfiltfilt(butter(4,420,fs=SR,output='sos'),seg)*.8;k=int(.25*SR);r=np.ones(len(seg));r[:k]=np.linspace(0,1,k);r[-k//4:]=np.linspace(1,0,k//4);x[a:b]=seg*(1-r)+lo*r   # time stands still: muffled
put('145632',44,hit-.05,day-.1,1.5,.02,.8)
put('140390',2,day+.2,night-.2,-3,.6,1.2)
put('145630',20,night,vault,-1,1.2,1.5);put('145631',92,vault-.3,cold-.1,0,2,.4)
put('155175',165,cold,end,1.5,.1,1.0)
old,_=sf.read('/tmp/claude-0/s/706690698919/scratchpad/music_v1.wav');old=old[:n];s=int(night*SR);e=int(cold*SR);o=old[s:e];o=o/np.sqrt((o**2).mean())*.045;q=np.arange(len(o))/SR;x[s:e]+=o*np.minimum(1,q/1.5)*np.minimum(1,(q[-1]-q)/.5)
x=sosfiltfilt(butter(1,60,'hp',fs=SR,output='sos'),x);x=np.tanh(x/.45)*.45*1.9;sf.write(B+'audio/music.wav',x*.95/max(.95,abs(x).max()),SR);print([round(v,1) for v in(frz,go,slime,hit,day,night,vault,mayor,cold)],abs(x).max())
