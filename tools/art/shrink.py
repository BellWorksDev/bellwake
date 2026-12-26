"""python shrink.py  -> makes small copy of the scratch sheet for viewing"""
import sys
from PIL import Image
i=Image.open(sys.argv[1]).convert('RGB'); W=int(sys.argv[2]) if len(sys.argv)>2 else 1500
if len(sys.argv)>6: i=i.crop(tuple(int(v) for v in sys.argv[3:7]))
k=min(1,W/i.width); i.resize((int(i.width*k),int(i.height*k)),0).save(sys.argv[1][:-4]+'2.png')
