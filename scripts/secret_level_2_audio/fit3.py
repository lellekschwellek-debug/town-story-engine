import sys,json,glob,numpy as np,soundfile as sf,parselmouth as pm
from parselmouth.praat import call;from scipy.signal import resample_poly
sys.path[:0]=['/tmp/claude-0/s/706690698919/scratchpad','/home/user/town-story-engine/audio_tools']
from plan3 import *;import narrate as NA
T='/tmp/claude-0/s/706690698919/scratchpad/';al=NA.aligner();LV=dict(panic=1.5,hype=1.5,anger=1.2,shock=.8,alarm=.5,dread=-2.5,sad=-1.2,fear=-.5,awe=-.5)
say={'S-rank':'S rank','3.':'three.'};start=lambda n:TT[S[n][0]][0]
def lens(j):
    out=[]
    for f in sorted(glob.glob(T+f'tk/{j}_*.json')):out.append((f[:-5],json.load(open(f))))
    return out
def rmsa(y):a=abs(y)>.1*abs(y).max();return np.sqrt((y[a]**2).mean())
out=np.zeros(int(tm['duration']*48000)+48000);T2=[];end=-1.;late=[]
for j,(a,b,em) in enumerate(G):
    win=(start(b+1) if b+1<len(S) else tm['duration']-.4)-start(a);tk=lens(j);best=None
    for f,d in tk:
        y,q=sf.read(f+'.wav');g=np.where(abs(y)>.02*abs(y).max())[0];L=(g[-1]-g[0])/q
        hot=(d['p']-140)/25 if em in('panic','fear','shock') else 0
        s=-4*d['e']+min(d['r'],6)*.5+min(hot,3)-14*max(0,L/(win-.12)-1.0)-6*max(0,.6-L/win)
        if best is None or s>best[0]:best=(s,f,d,y,q,L)
    s,f,d,y,q,L=best;ids=[i for n in range(a,b+1) for i in S[n]];w=[say.get(W[i],W[i]) for i in ids]
    z=resample_poly(y,NA.SR,q).astype(np.float32);A=al(z,w);miss=sum(x is None for x in A);A=[list(x) for x in NA.fill(A,w,len(y)/q)]
    y=y*.085/rmsa(y)*10**(LV.get(em,0)/20);E=np.array([np.sqrt((y[i:i+240]**2).mean()) for i in range(0,len(y)-240,240)])
    # cut between sentences at the quietest spot
    k=0;cut=[0.]
    for n in range(a,b):
        k+=len(S[n]);u,v=A[k-1][0]+.5*(A[k-1][1]-A[k-1][0]),A[k][0]+.12;iu,iv=int(u*100),max(int(v*100),int(u*100)+2);seg=np.convolve(E,np.ones(5)/5,'same')[iu:iv];cut.append((iu+int(np.argmin(seg))+.5)/100)
    cut.append(len(y)/q);k=0;info=[]
    for m,n in enumerate(range(a,b+1)):
        c0,c1=int(cut[m]*q),int(cut[m+1]*q);p=y[c0:c1];g=np.where(abs(p)>.012)[0];g0,g1=max(0,g[0]-int(.02*q)),min(len(p),g[-1]+int(.09*q));p=p[g0:g1];du=len(p)/q
        t0=max(start(n),end+.07);nx=start(n+1) if n+1<len(S) else tm['duration']-.4;ol=TT[S[n][-1]][1]-start(n)
        want=du;av=nx-t0-.1
        if du>av:want=max(av,du*.82)
        elif du<ol*.85:want=min(du*1.12,ol)
        r=want/du
        if abs(r-1)>.03:
            M=call(pm.Sound(p,q),'To Manipulation',.01,75,500);D=call('Create DurationTier','d',0,du);call(D,'Add point',0.,float(r));call([D,M],'Replace duration tier');p=call(M,'Get resynthesis (overlap-add)').values[0]
        else:r=1
        off0=(c0+g0)/q;add=np.zeros(len(S[n]))
        for h in range(1,len(S[n])):          # breathe at commas so each clause meets its picture
            if W[S[n][h-1]].rstrip('"')[-1]!=',' :continue
            now=t0+(A[k+h][0]-off0)*r+add[h];gapv=min(TT[S[n][h]][0]-now,nx-.15-(t0+len(p)/q+add[h]),.6)
            if gapv>.12:
                iu,iv=int(((A[k+h-1][1]-off0-.12)*r+add[h])*q),int(((A[k+h][0]-off0+.06)*r+add[h])*q);e2=np.convolve(p**2,np.ones(240)/240,'same')[max(0,iu):iv];c=max(0,iu)+int(np.argmin(e2));fd=np.linspace(1,0,120)
                p=p.copy();p[c-120:c]*=fd;p[c:c+120]*=fd[::-1];p=np.concatenate([p[:c],np.zeros(int(gapv*q)),p[c:]]);add[h:]+=gapv
        x=resample_poly(p,48000//q,1);x[:200]*=np.linspace(0,1,200);x[-1200:]*=np.linspace(1,0,1200);x=np.where(abs(x)>.6,np.sign(x)*(.6+.35*np.tanh((abs(x)-.6)/.35)),x)
        o=int(t0*48000);out[o:o+len(x)]+=x;end=t0+len(x)/48000;off=(c0+g0)/q
        ws=[[t0+max(0,(A[k+h][0]-off))*r+add[h],t0+max(.05,(A[k+h][1]-off))*r+add[h]] for h in range(len(S[n]))];ws[0][0]=t0;k+=len(S[n]);T2+=ws
        dr=max(abs(u[0]-TT[i][0]) for u,i in zip(ws,S[n]));info.append('%d r%.2f late%.2f drift%.2f'%(n,r,t0-start(n),dr))
    print(j,em,f.split('/')[-1],'e%d %dHz %.1f'%(d['e'],d['p'],d['r']),'miss',miss,info,d['h'] if d['e'] else '')
T2[0][0]=0.
for i in range(1,len(T2)):T2[i][0]=max(T2[i][0],T2[i-1][0]+.09);T2[i][1]=max(T2[i][1],T2[i][0]+.05)
sf.write(B+'audio/vo.wav',np.clip(out[:int(round(tm['duration']*48000))],-.97,.97),48000,subtype='PCM_16')
json.dump(dict(words=W,times=[[round(float(a),3),round(float(b),3)] for a,b in T2],duration=tm['duration']),open(B+'timings_v2.json','w'));print('last end',end,'of',tm['duration'])
