import sys, json, os
from pix import *
"""look.py out.png scale cols name[:anim,...] ... : contact sheet of finished sprites"""
def frames(n, an=None):
    m = json.load(open(os.path.join(OUT,'sprites.json')))[n]
    im = np.array(Image.open(os.path.join(OUT,'spr',n+'.png')).convert('RGBA'))
    c = Canvas(im.shape[1], im.shape[0], im)
    tot = max(max(a['f']) for a in m['a'].values())+1
    ids = sum([m['a'][a]['f'] for a in an],[]) if an else range(tot)
    return [c.crop(i%m['cols']*m['w'], i//m['cols']*m['h'], m['w'], m['h']) for i in ids]
if __name__=='__main__':
    o,s,cols=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); L=[]
    for a in sys.argv[4:]:
        n,_,an=a.partition(':'); f=frames(n, an.split(',') if an else None)
        L+=f
    preview(L,o,s,cols=cols)
