# done.py <track> <row after> <row text>: build, measure, list in AUDIO.md, tick in the baton
import sys,subprocess as P,re
n,after,row=sys.argv[1:4]
for c in ('build','check'):
    print(P.run([sys.executable,f'tools/audio/{c}.py',n],capture_output=True,text=True).stdout.strip()[-190:])
p='docs/AUDIO.md'; t=open(p,encoding='utf-8').read()
if f'| {n} |' not in t:
    t,k=re.subn(rf'(\| {after}[^\n]*\n)',lambda m:m.group(1)+f'| {n} | {row} |\n',t,count=1); assert k
    open(p,'w',encoding='utf-8',newline='\n').write(t)
p='docs/handoff/audio.md'; t=open(p,encoding='utf-8').read(); t=t.replace(f'- [ ] `{n}`',f'- [x] `{n}`'); open(p,'w',encoding='utf-8',newline='\n').write(t)
