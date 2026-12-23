# Zeichnet image_00.tga (320 x 180) fuer die Mod-Liste: drei Zuege hintereinander,
# der vorderste rot. Ohne Zusatzpakete.
import os
W,H=320,180
px=[[(34,42,50)]*W for _ in range(H)]
def rect(x0,y0,x1,y1,c):
    for y in range(max(0,y0),min(H,y1)):
        for x in range(max(0,x0),min(W,x1)): px[y][x]=c
for x in range(0,W,14): rect(x,128,x+7,136,(92,78,64))
rect(0,124,W,128,(170,176,182))
for x,c in((14,(214,168,48)),(104,(214,168,48)),(194,(200,58,46))):
    rect(x,82,x+78,118,c); rect(x+8,90,x+58,102,(38,52,66)); rect(x+64,90,x+78,102,(38,52,66))
    for w in(10,26,46,62): rect(x+w,116,x+w+9,124,(18,20,22))
rect(290,60,294,124,(120,126,132)); rect(282,34,302,64,(18,20,22)); rect(287,39,297,49,(230,60,48))
rect(228,22,238,56,(244,246,248)); rect(228,62,238,71,(244,246,248))
head=bytes([0,0,2]+[0]*9+[W%256,W//256,H%256,H//256,24,0])
out=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'stau_melder_1/image_00.tga')
open(out,'wb').write(head+b''.join(bytes((b,g,r)) for row in reversed(px) for r,g,b in row))
