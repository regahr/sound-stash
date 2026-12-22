"""Where the hits are in a file: prints the strong onsets, with their strength from 0 to 1.
    python3 tools/onsets.py take.wav"""
import os
import numpy as np, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rc_lib import load
sr=48000
def onsets(x, hop=480, n=2048, thr=None):
    w=np.hanning(n); fr=[]
    for i in range(0,len(x)-n,hop):
        fr.append(np.abs(np.fft.rfft(x[i:i+n]*w)))
    S=np.log1p(10*np.array(fr)); f=np.maximum(S[1:]-S[:-1],0).sum(1)
    t=(np.arange(len(f))+1)*hop/sr+n/2/sr*0
    return t,f
def peaks(t,f,k=12):
    m=np.median(f); out=[]
    for i in range(2,len(f)-2):
        if f[i]==f[i-2:i+3].max() and f[i]>m*3: out.append((t[i],f[i]))
    return out
if __name__=='__main__':
    for n in sys.argv[1:]:
        x=load(n); t,f=onsets(x); p=peaks(t,f)
        mx=max(v for _,v in p)
        print(n,'strong:',' '.join(f'{a:.2f}({b/mx:.1f})' for a,b in p if b>0.45*mx))
