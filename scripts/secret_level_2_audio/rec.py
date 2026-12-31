import sys,os,re,json;sys.path.insert(0,'/tmp/claude-0/s/706690698919/scratchpad');from plan3 import *;from cbx import *;from hear import hear,pitch
T='/tmp/claude-0/s/706690698919/scratchpad/';k,m=int(sys.argv[1]),int(sys.argv[2])
D={'1':'one','3':'three','50':'fifty','100':'one hundred','900':'nine hundred','2':'two'}
N=lambda s:re.sub('[^a-z ]','',re.sub(r'\d+',lambda m:D.get(m[0],m[0]),s.lower().replace('-',' '))).split()
from difflib import SequenceMatcher as SM
def err(a,b):return sum(max(o[2]-o[1],o[4]-o[3]) for o in SM(None,N(a),N(b),autojunk=False).get_opcodes() if o[0]!='equal')
if __name__=='__main__':
    c=CB(m)
    todo=list(range(len(G)));todo.sort(key=lambda j:-len(text(G[j])))
    for j in todo[k::2]:
        x=text(G[j]);ex,cf,te=F[G[j][2]];ok=0
        for sd in range(7):
            f=T+f'tk/{j}_{sd}'
            if not os.path.exists(f+'.json'):
                w,_=c.say(x,T+'cb/ref3.wav',ex,cf,te,sd*100+j,maxs=11);h=hear(w,24000);p=pitch(w,24000);sf.write(f+'.wav',w,24000)
                json.dump(dict(e=err(x,h),h=h,p=p[0],r=p[1],d=len(w)/24000),open(f+'.json','w'))
            ok+=json.load(open(f+'.json'))['e']==0
            if ok>=3:break
        print(j,G[j][2],'takes',sd+1,'good',ok,flush=True)
