# Etape 5 : modules de batterie sous l'ecran, vue du dessus. Usage : python batterie.py dossier
import sys
from PIL import Image, ImageDraw, ImageFont
P=38; MX,MY=90,190
F=lambda s: ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',s)
x=lambda c:MX+c*P          # c = numero imprime sur la plaque (01 a gauche, vue du dessus)
y=lambda r:MY+(r-1)*P
R,K,O,B='#d62f2f','#222222','#e07b00','#1f6fd6'
# (colonne 1, ligne 1, colonne 2, ligne 2) ; 1 trou = 2,54 mm
TP=(18.6,3,29.6,9.7)       # TP4056 28 x 17 mm, USB-C au bord droit
MT=(13.4,11.5,20.1,26.1)   # MT3608 37 x 17 mm
SD=(22.3,12.5,29.2,23.5)   # lecteur SD au dos de l'ecran
def libre(a,b): return a[2]<=b[0] or b[2]<=a[0] or a[3]<=b[1] or b[3]<=a[1]
broches=[(12.5,.4,28,1.6),(18,28.4,23,29.6)]   # barrettes de l'ecran
z=[TP,MT,SD]+broches
assert all(libre(a,b) for i,a in enumerate(z) for b in z[i+1:])
W,H=1420,MY+37*P+330
im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
def t(X,Y,s,n=24,c='black',a='mm'): d.text((X,Y),s,font=F(n),fill=c,anchor=a)
def box(b,f,o='black',w=3): d.rounded_rectangle([x(b[0]),y(b[1]),x(b[2]),y(b[3])],8,fill=f,outline=o,width=w)
t(W/2,40,'Étape 5 : batterie, modules cachés SOUS l\'écran',42)
t(W/2,92,'VUE DU DESSUS, écran retiré, USB du DevKit en haut',28,R)
box((-.5,0,29.7,39),'#f3e3cf')
for c in range(1,30):
    for r in range(1,39): d.ellipse([x(c)-5,y(r)-5,x(c)+5,y(r)+5],outline='#cf9d63',width=2)
    t(x(c),y(39)+18,str(c),17,R)
for r in range(1,39): t(x(-.5)-22,y(r),str(r),17,R)
box((.3,.3,11.7,22.6),'#dddddd','#777777'); t(x(5.5),y(12),'DevKit',34,'#555555')
box((0,29.2,12,39),'#e4d5ee','#777777'); t(x(6),y(35),'DAC',34,'#555555')
for c in(14,19,24):
    for r in(32,36): box((c-.4,r-.5,c+3.4,r+2.5),'#eeeeee','#777777')
d.rectangle([x(12.5),y(.1),x(29.2),y(30.2)],outline='#c62828',width=5)
t(x(17),y(27.3),'contour de l\'écran',22,'#c62828')
for b in broches: box(b,'#f7c9c9','#c62828',2)
box(SD,'#cccccc','#777777'); t(x(25.8),y(17.5),'lecteur SD',24,'#555555'); t(x(25.8),y(18.6),'(au dos de l\'écran)',18,'#555555')
box(TP,'#2458a6'); t(x(24),y(6.3),'TP4056',30,'white')
d.rounded_rectangle([x(27.2),y(5.2),x(29.8),y(7.5)],8,fill='#bbbbbb',outline='black',width=2); t(x(28.5),y(6.35),'USB-C',17)
box(MT,'#2458a6'); t(x(16.75),y(18.8),'MT3608',30,'white'); t(x(16.75),y(20.2),'réglé à 5 V',20,'white')
p={}
for n,c,r,a in(('OUT+',19.2,3.7,'lm'),('B+',19.2,5.3,'lm'),('B-',19.2,7.4,'lm'),('OUT-',19.2,9.0,'lm')):
    p[n]=(c,r); t(x(c)+16,y(r),n,18,'white',a)
for n,c,r in(('VOUT+',14.1,12.2),('VOUT-',19.4,12.2),('VIN+',14.1,25.4),('VIN-',19.4,25.4)):
    p[n]=(c,r); t(x(c),y(r)+(24 if r<20 else -24),n,16,'white')
for c,r in p.values(): d.ellipse([x(c)-9,y(r)-9,x(c)+9,y(r)+9],fill='#ffd76a',outline='black',width=2)
for n,c,r in(('5V',11,2),('GND',11,1)):
    p[n]=(c,r); d.ellipse([x(c)-10,y(r)-10,x(c)+10,y(r)+10],fill=R if n=='5V' else K,outline='black',width=2); t(x(c)-18,y(r),n,20,a='rm')
Y=y(39)+58
t(x(0),Y,'Liaisons, toutes en fil isolé :',26,a='lm')
L=[(R,'Batterie +  →  B+'),(K,'Batterie -  →  B-'),(R,'OUT+  →  interrupteur  →  VIN+'),(K,'OUT-  →  VIN-'),(R,'VOUT+  →  5V du DevKit (trou 11, ligne 2)'),(K,'VOUT-  →  GND du DevKit (trou 11, ligne 1)')]
for i,(c,s) in enumerate(L):
    X=x(0)+(i%2)*560; yy=Y+42+i//2*40
    d.ellipse([X,yy-10,X+20,yy+10],fill=c); t(X+32,yy,s,23,a='lm')
t(x(0),Y+172,'Batterie : sous la plaque, avec une feuille isolante rigide entre les soudures et elle.',22,R,'lm')
im.save(f'{sys.argv[1]}/batterie_5.png')
