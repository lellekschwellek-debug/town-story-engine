"""Chatterbox (onnx) with cfg, sampling and an exaggeration dial. say(text, ref, ex, cfg, temp, seed) -> 24 kHz wave"""
import numpy as np,onnxruntime as ort,onnx,soundfile as sf
from onnx.numpy_helper import to_array
from tokenizers import Tokenizer
M='/home/user/cbx/'
class CB:
    def __init__(s,threads=2):
        o=ort.SessionOptions();o.intra_op_num_threads=threads;o.log_severity_level=3
        g=lambda n:ort.InferenceSession(M+f'onnx/{n}.onnx',o,providers=['CPUExecutionProvider'])
        s.enc,s.emb,s.lm,s.dec=g('speech_encoder'),g('embed_tokens'),g('language_model_q4'),g('conditional_decoder')
        m=onnx.load(M+'onnx/embed_tokens.onnx');s.txt=next(to_array(t) for t in m.graph.initializer if t.name=='text_emb.weight')
        s.tok=Tokenizer.from_file(M+'tokenizer.json');s.refs={}
        s.pk=[i.name for i in s.lm.get_inputs() if i.name.startswith('past')];s.pt=np.float16 if 'float16' in next(i.type for i in s.lm.get_inputs() if i.name.startswith('past')) else np.float32
    def ref(s,p):
        if p not in s.refs:
            y,q=sf.read(p);y=y if y.ndim==1 else y.mean(1);assert q==24000
            s.refs[p]=s.enc.run(None,{'audio_values':y[None].astype(np.float32)})
        return s.refs[p]
    def say(s,text,ref,ex=.7,cfg=.4,temp=.8,seed=0,minp=.05,rep=1.2,maxs=14):
        rng=np.random.default_rng(seed);cond,ptok,xv,pf=s.ref(ref);ids=np.array([s.tok.encode(text).ids],np.int64)
        pos=np.where(ids>=6561,0,np.arange(ids.shape[1])[None]-1);E=lambda i,p:s.emb.run(None,dict(input_ids=i,position_ids=p,exaggeration=np.array([ex],np.float32)))[0]
        a=E(ids,pos);b=a.copy();n=ids[0]<704;k=np.where(n)[0];off=a.shape[1]-ids.shape[1]
        b[0,k+max(off,0)]-=s.txt[ids[0][k]]            # no-text branch for guidance
        x=np.concatenate([np.concatenate([cond,a],1),np.concatenate([cond,b],1)],0).astype(np.float32);past={n:np.zeros((2,16,0,64),s.pt) for n in s.pk};L=x.shape[1];out=[6561]
        for i in range(maxs*25):
            r=s.lm.run(None,dict(inputs_embeds=x,attention_mask=np.ones((2,L),np.int64),**past));lg=r[0][:,-1].astype(np.float64);past=dict(zip(s.pk,r[1:]))
            z=lg[0]+cfg*(lg[0]-lg[1]);u=np.unique(out);z[u]=np.where(z[u]<0,z[u]*rep,z[u]/rep);z/=temp;p=np.exp(z-z.max());p[p<minp]=0;p[6563:]=0;p/=p.sum()
            t=int(rng.choice(len(p),p=p))
            if t==6562:break
            out.append(t);x=np.repeat(E(np.array([[t]]),np.array([[i+1]])),2,0).astype(np.float32);L+=1
        sp=np.array([[t for t in out[1:] if t<6561]],np.int64);w=s.dec.run(None,dict(speech_tokens=np.concatenate([ptok,sp],1),speaker_embeddings=xv,speaker_features=pf))[0]
        return np.asarray(w).squeeze(),i
