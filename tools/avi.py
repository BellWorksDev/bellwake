"""python tools/avi.py FILE.avi OUT.png [frame ...] : pictures and sound level of a recorded clip, to see that it is real."""
import sys, struct, io, array
from PIL import Image
b = open(sys.argv[1], "rb").read()
pics, snd, i = [], bytearray(), b.find(b"movi") + 4
while i + 8 < len(b):
    k, n = b[i:i+4], struct.unpack("<I", b[i+4:i+8])[0]
    if k == b"00db" or k == b"00dc": pics.append((i + 8, n))
    elif k == b"01wb": snd += b[i+8:i+8+n]
    elif k == b"idx1": break
    i += 8 + n + (n & 1)
at = b.find(b"auds"); f = b.find(b"strf", at) + 8
kind, ch, rate, _, _, bits = struct.unpack("<HHIIHH", b[f:f+16])
s = array.array("h" if bits == 16 else "i", bytes(snd[:len(snd) // 4 * 4]))
top = 2 ** (bits - 1)
print(len(pics), "pictures,", ch, "ch", rate, "Hz", bits, "bit, %.2f s of sound, loudest %.3f" % (len(s) / ch / rate, max(map(abs, s), default=0) / top))
want = [int(x) for x in sys.argv[3:]] or [len(pics) * q // 6 for q in range(6)]
im = [Image.open(io.BytesIO(b[p:p+n])).convert("RGB") for p, n in (pics[min(q, len(pics) - 1)] for q in want)]
print("size", im[0].size, "brightest", [m.convert("L").getextrema()[1] for m in im])
w, h = 200, 200 * im[0].height // im[0].width
o = Image.new("RGB", (w * 3, h * ((len(im) + 2) // 3)))
for q, m in enumerate(im): o.paste(m.resize((w, h)), (q % 3 * w, q // 3 * h))
o.save(sys.argv[2])
