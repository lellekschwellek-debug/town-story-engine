"""Re-record a finished clip's narration with a feeling per sentence (Kokoro am_puck), keeping the picture timing.
    python audio_tools/emotion_voice.py <clip>        writes audio/vo.wav + timings.json (first take kept as *_v1)
    python audio_tools/emotion_voice.py <clip> -l     lists sentences with their feelings
Feelings: scripts/<clip>.feelings.txt, one word per sentence, in order (names = the keys of P below).
Needs: pip install kokoro-onnx praat-parselmouth pyworld"""
import json,os,sys,numpy as np,soundfile as sf
from concurrent.futures import ProcessPoolExecutor as PP
from scipy.signal import resample_poly,butter,sosfiltfilt
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));NAME=sys.argv[1];B=R+'/bounce/clips/'+NAME+'/';sys.path.insert(0,R+'/audio_tools')
SRC=B+'timings_v1.json'
if not os.path.exists(SRC):
    import shutil;shutil.copy(B+'timings.json',SRC);shutil.copy(B+'audio/vo.wav',B+'audio/vo_v1.wav')
tm=json.load(open(SRC));W,TT=tm['words'],tm['times'];S=[];c=[]
for i,w in enumerate(W):
    c.append(i)
    if w.strip('"”')[-1] in '.!?':S.append(c);c=[]
# st pitch shift (semitones), rg melody range, tr tremble (semitones), end pitch drift over the sentence, br breath, db level, ln length vs. before
# pro: whose melody (Kokoro prosody half of the style), nic: whispery share of the timbre
P=dict(
 neutral=dict(),
 scream =dict(st=4.0,rg=1.35,tr=.15,end=1.0,br=.10,db=2.5,ln=1.0,bright=4,pro={'am_fenrir':.5}),
 panic  =dict(st=3.2,rg=1.45,tr=.45,end=1.2,br=.22,db=1.0,ln=.96,bright=2,pro={'af_bella':.4},gasp=1),
 fear   =dict(st=2.2,rg=1.25,tr=.60,end=.8,br=.32,db=-.5,ln=1.03,pro={'af_bella':.3},nic=.15,gasp=1),
 dread  =dict(st=1.0,rg=.95,tr=.55,end=-.4,br=.60,db=-2.0,ln=1.10,pro={'af_nicole':.4},nic=.35,gasp=1),
 awe    =dict(st=1.2,rg=1.35,tr=.12,end=.4,br=.30,db=-.8,ln=1.07,pro={'af_heart':.4},nic=.12),
 shock  =dict(st=2.6,rg=1.5,tr=.35,end=.9,br=.25,db=.3,ln=1.05,pro={'af_bella':.4},nic=.08),
 nervous=dict(st=1.6,rg=1.2,tr=.40,end=.3,br=.22,db=-.6,ln=1.05),
 relief =dict(st=.3,rg=1.25,tr=.08,end=-.8,br=.28,db=-.8,ln=1.06,nic=.1),
 smug   =dict(st=-.4,rg=1.35,tr=0,end=-.5,br=.08,db=0,ln=1.05),
 hype   =dict(st=1.8,rg=1.55,tr=0,end=.6,br=.05,db=1.5,ln=.97,bright=2.5,pro={'am_fenrir':.5}),
 effort =dict(st=1.2,rg=1.5,tr=.1,end=1.2,br=.12,db=1.3,ln=.98,bright=2,pro={'am_fenrir':.4}),
 sad    =dict(st=-.6,rg=.85,tr=.25,end=-1.0,br=.35,db=-1.5,ln=1.10,nic=.15),
 anger  =dict(st=.6,rg=1.35,tr=.18,end=-.4,br=.12,db=1.2,ln=1.05,bright=3,pro={'am_fenrir':.5}),
 whisper=dict(st=.8,rg=1.0,tr=.2,end=0,br=1.0,db=-2.5,ln=1.06,nic=.5,pro={'af_nicole':.5}),
 system =dict(st=0,rg=.75,tr=0,end=0,br=0,db=0,ln=1.0),
 alarm  =dict(st=1.0,rg=.9,tr=0,end=.3,br=0,db=1.2,ln=1.0,bright=2.5),
 mayor  =dict(st=-3.2,rg=1.3,tr=0,end=-1.0,br=.15,db=.3,ln=1.10))
E=open(R+'/scripts/'+NAME+'.feelings.txt').read().split()
if __name__=='__main__' and (len(E)!=len(S) or '-l' in sys.argv):
    for n in range(max(len(E),len(S))):print(n,E[n] if n<len(E) else '??',' '.join(W[i]for i in S[n]) if n<len(S) else '')
    sys.exit()
SAY={'15':'fifteen','S-rank':'S rank','3.':'three.'}
def db(x):return 10**(x/20)
def act_rms(z):a=abs(z)>.1*abs(z).max();return np.sqrt((z[a]**2).mean())
def smooth_noise(rng,n,fps,hz):
    k=max(2,int(n/fps*hz)+3);return np.interp(np.arange(n)/fps*hz,np.arange(k),rng.normal(0,1,k))
def work(k):
    import narrate as NA,parselmouth as pm,pyworld as pw;from parselmouth.praat import call;from kokoro_onnx import Kokoro
    C=os.path.expanduser('~/.cache/kokoro/');K=Kokoro(C+'kokoro-v1.0.onnx',C+'voices-v1.0.bin');al=NA.aligner();puck=K.get_voice_style('am_puck');out=[]
    for n in range(k,len(S),3):
        s=S[n];p={**dict(st=0,rg=1.15,tr=0,end=0,br=0,db=0,ln=1,bright=0,pro={},nic=0,gasp=0),**P[E[n]]};rng=np.random.default_rng(n)
        w=[SAY.get(W[i],W[i]) for i in s];v=puck.copy()
        for a,m in p['pro'].items():v[...,128:]=(1-m)*v[...,128:]+m*K.get_voice_style(a)[...,128:]
        if p['nic']:v[...,:128]=(1-p['nic'])*v[...,:128]+p['nic']*K.get_voice_style('af_nicole')[...,:128]
        o=[TT[i] for i in s];o0=o[0][0];wind=(TT[s[-1]+1][0] if s[-1]+1<len(W) else tm['duration']-.9)-o0
        olen=o[-1][1]-o0
        y,q=K.create(' '.join(w),voice=v,speed=.95,lang='en-us');y=np.asarray(y,float)
        H=np.array([np.sqrt((y[i:i+120]**2).mean())for i in range(0,len(y)-120,120)]);g=np.where(H>.02*H.max())[0];y=y[max(0,g[0]-2)*120:(g[-1]+8)*120]
        A=al(resample_poly(y,NA.SR,q).astype(np.float32)if NA.SR!=q else y.astype(np.float32),w);miss=sum(x is None for x in A);A=[list(x)for x in NA.fill(A,w,len(y)/q)]
        Ln=len(y)/q;L=min(max(olen,.35)*p['ln'],wind-.2);L=max(L,.3)
        nat=np.array([a[0] for a in A]);nat[0]=0;org=np.array([a[0]-o0 for a in o])
        for lam in np.linspace(.35,1,14):
            t=lam*org*(L/olen if L<olen else 1)+(1-lam)*nat*L/Ln
            if abs(t-org).max()<.2:break
        kn=np.maximum.accumulate(np.r_[nat,Ln]+np.arange(len(s)+1)*1e-6);kt=np.r_[t,L]
        for i in range(1,len(kn)):          # no word squeezed or dragged too far
            r0=kn[i]-kn[i-1];kt[i]=kt[i-1]+np.clip(kt[i]-kt[i-1],.68*r0,1.5*r0)
        if kt[-1]>wind-.12:kt*=(wind-.12)/kt[-1]
        # pitch + tempo with Praat (keeps the natural voice)
        snd=pm.Sound(y,q);M=call(snd,'To Manipulation',.005,75,420);PT=call(M,'Extract pitch tier');N=call(PT,'Get number of points')
        if N>1:
            tt=np.array([call(PT,'Get time from index',i+1)for i in range(N)]);f=np.array([call(PT,'Get value at index',i+1)for i in range(N)])
            med=np.median(np.log2(f));x=np.log2(f)-med;x=np.clip(x,-.75,.75)*p['rg'];real=np.interp(tt,kn,kt);u=real/kt[-1]
            m=int(kt[-1]*100)+2;j=smooth_noise(rng,m,100,9);vib=np.sin(2*np.pi*np.cumsum(6.2+.8*smooth_noise(rng,m,100,3))/100)
            trem=np.interp(real,np.arange(m)/100,(.65*vib+.35*j)*(.6+.4*np.linspace(0,1,m)))
            ff=2**(med+x+(p['st']+p['end']*(u-.5)*2+p['tr']*trem)/12);call(PT,'Remove points between',0,Ln)
            for a,b in zip(tt,np.clip(ff,70,480)):call(PT,'Add point',float(a),float(b))
            call([PT,M],'Replace pitch tier')
        DT=call('Create DurationTier','d',0,Ln)
        for i in range(1,len(kn)):
            r=float((kt[i]-kt[i-1])/max(kn[i]-kn[i-1],1e-3));a,b=kn[i-1],kn[i]
            if b-a>.01:call(DT,'Add point',float(a+.002),r);call(DT,'Add point',float(b-.002),r)
        call([DT,M],'Replace duration tier');z=call(M,'Get resynthesis (overlap-add)').values[0].astype(float)
        # breath: the same words as pure air, mixed under (or over) the voice
        if p['br']:
            f0,tx=pw.harvest(z,q);sp=pw.cheaptrick(z,f0,tx,q);air=pw.synthesize(np.zeros_like(f0),sp,np.ones_like(sp),q)[:len(z)];air=np.pad(air,(0,len(z)-len(air)))
            air=sosfiltfilt(butter(2,900,'hp',fs=q,output='sos'),air);air*=act_rms(z)/max(act_rms(air),1e-9);z=z*(1-.45*p['br'])+air*.42*p['br']
        if p['tr']>.3:z*=1+.12*np.interp(np.arange(len(z))/q,np.arange(int(len(z)/q*100)+2)/100,smooth_noise(rng,int(len(z)/q*100)+2,100,8))
        if p['bright']:z=z+(db(p['bright'])-1)*sosfiltfilt(butter(1,[1800,5200],'bp',fs=q,output='sos'),z)
        z=resample_poly(z,48000//q,1);z*=.085/act_rms(z)*db(p['db'])
        h=max(abs(z).max()/.8,1);z=np.tanh(z/.8/1)*.8 if h>1 else z
        z[:200]*=np.linspace(0,1,200);z[-600:]*=np.linspace(1,0,600)
        aw=[[o0+float(np.interp(a[0],kn,kt)),o0+float(np.interp(a[1],kn,kt))] for a in A]
        dr=max(abs(a[0]-b[0])for a,b in zip(aw,o));out.append((n,z,aw,miss,dr,wind))
    return out
def gasp(rng,d=.26):
    n=int(d*48000);x=rng.normal(0,1,n);e=np.linspace(0,1,n)**1.6*np.minimum(1,np.linspace(8,0,n));a=sosfiltfilt(butter(2,[700,2300],'bp',fs=48000,output='sos'),x)+.5*sosfiltfilt(butter(2,[3000,6500],'bp',fs=48000,output='sos'),x);return a/np.sqrt((a**2).mean())*e*.016
if __name__=='__main__':
    with PP(3) as pp:r=sorted(sum(pp.map(work,range(3)),[]),key=lambda t:t[0])
    out=np.zeros(int(tm['duration']*48000)+48000);T2=[];last=0
    for n,z,aw,miss,dr,wind in r:
        a=int(TT[S[n][0]][0]*48000);out[a:a+len(z)]+=z;T2+=aw
        if P[E[n]].get('gasp') and a/48000-last>.42:g=gasp(np.random.default_rng(100+n));b=a-len(g)-1200;out[b:b+len(g)]+=g
        last=(a+len(z))/48000
        if miss or dr>.24:print(n,'missing',miss,'drift %.2f'%dr,' '.join(W[i]for i in S[n]))
    T2[0][0]=0.
    for i in range(1,len(T2)):T2[i][0]=max(T2[i][0],T2[i-1][0]+.09);T2[i][1]=max(T2[i][1],T2[i][0]+.05)
    out=out[:int(round(tm['duration']*48000))];sf.write(B+'audio/vo.wav',np.clip(out,-.98,.98),48000,subtype='PCM_16')
    json.dump(dict(words=W,times=[[round(a,3),round(b,3)]for a,b in T2],duration=tm['duration']),open(B+'timings.json','w'));print('ok',len(S),abs(out).max())
