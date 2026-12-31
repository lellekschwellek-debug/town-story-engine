import sys,numpy as np,soundfile as sf,sherpa_onnx as so,parselmouth as pm
from scipy.signal import resample_poly
A='/tmp/claude-0/s/706690698919/scratchpad/asr/sherpa-onnx-whisper-small.en/small.en-'
R=so.OfflineRecognizer.from_whisper(encoder=A+'encoder.int8.onnx',decoder=A+'decoder.int8.onnx',tokens=A+'tokens.txt',num_threads=2)
def hear(y,sr):
    st=R.create_stream();st.accept_waveform(16000,resample_poly(y,2,3).astype('float32') if sr==24000 else resample_poly(y,1,3).astype('float32'));R.decode_stream(st);return st.result.text.strip()
def pitch(y,sr):
    f=pm.Sound(np.asarray(y,float),sr).to_pitch(None,75,500).selected_array['frequency'];f=f[f>0];return (np.median(f),12*np.std(np.log2(f))) if len(f) else (0,0)
if __name__=='__main__':
    for f in sys.argv[1:]:y,sr=sf.read(f);print(f.split('/')[-1],'%.1fs'%(len(y)/sr),'%d Hz +-%.1f st'%pitch(y,sr),hear(y,sr))
