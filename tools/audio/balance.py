# How many dB each part lies under the loudest one, section by section: python tools/audio/balance.py <song> [voices]
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode=True
import numpy as np, songs, synth as S
o=S.lufs; caught=[]
def f(x,R):
    if getattr(x,'ndim',2)==1: caught.append(x)
    return o(x,R)
S.lufs=f
n=sys.argv[1]; s=songs.ALL[n]()
if len(sys.argv)>2: s.voices=int(sys.argv[2])
s.render(True); R=S.MIXRATE; k=list(s.tracks); print(n,'steals',s.steals)
mk=[m[0] for m in s.marks]+[s.beats]
for j,nm in enumerate(s.order):
    a0=int(s.sec_at(mk[j])*R); a1=int(s.sec_at(mk[j+1])*R)
    lv={q:10*np.log10((caught[i][a0:a1]**2).mean()+1e-9) for i,q in enumerate(k)}
    top=max(lv.values()); print(f'{str(nm)[:6]:6s}{a0/R:6.1f}s ',' '.join(f'{q}{v-top:.0f}' for q,v in sorted(lv.items(),key=lambda z:-z[1]) if v-top>-18))
