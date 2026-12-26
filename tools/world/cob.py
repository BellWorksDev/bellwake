"""Lists what Cob would say while he is missing. Run: python tools/world/cob.py
Vane takes Cob in act 15; Nell wins him back halfway up the Carillon (act 18, flag `cob_back`). In between he cannot speak.
A line here is a fault unless its state cannot be reached then for another reason (an earlier step of the story, or `if=` on the map).
Known to be fine: burrow_thornwick, logs_deep, seam_deep, post_thornwick, tamsin_arrow. Scenes are not looked at."""
import re,glob
def ev(c,act):
    # returns certain(1) possible(.5) no(0)
    best=0
    for alt in c.split('|'):
        v=1
        for w in alt.split():
            m=re.match(r'act(>=|<=|<|>|=)(\d+)$',w)
            if m:
                o,n=m[1],int(m[2]); t={'>=':act>=n,'<=':act<=n,'<':act<n,'>':act>n,'=':act==n}[o]
                v=min(v,1 if t else 0)
            elif w=='cob_back': v=0
            else: v=min(v,.5)
        best=max(best,v)
    return best
for f in sorted(glob.glob('tools/world/text/*.txt')):
    name=None;done=0;on=0
    for i,l in enumerate(open(f,encoding='utf-8'),1):
        if l.startswith('## '): name=l[3:].strip();done=0;on=name.startswith('talk') and 0;kind=name.split()[0];continue
        if name and kind=='talk' and l.startswith('?'):
            v=ev(l[1:],17) if l[1:].strip() else 1
            on=v>0 and not done
            if v==1: done=1
        elif name and on and re.match(r'\s*(ask )?cob\b.*:',l): print(f[17:],i,name.split()[1],l.strip()[:75])
