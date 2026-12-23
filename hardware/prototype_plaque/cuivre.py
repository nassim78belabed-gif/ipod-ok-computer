import sys
from PIL import Image, ImageDraw, ImageFont
P=38; MX,MY=150,260
F=lambda s: ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',s)
x=lambda c:MX+(30-c)*P          # colonne vue de dessus -> miroir côté cuivre
y=lambda r:MY+(r-1)*P
pins={}
g=['GND','GND','19','20','21','47','48','45','0','35','36','37','38','39','40','41','42','2','1','RX','TX','GND']
q=['GND','5V','14','13','12','11','10','9','46','3','8','18','17','16','15','7','6','5','4','RST','3V3','3V3']
for i in range(22): pins['L%d'%(i+1)]=(2,i+1,g[i]); pins['R%d'%(i+1)]=(12,i+1,q[i])
J2=['VCC','GND','CS','RESET','DC','MOSI','SCK','LED','MISO','T_CLK','T_CS','T_DIN','T_DO','T_IRQ']
for i,n in enumerate(J2): pins['E_'+n]=(28-i,1,n)
for i,n in enumerate(['CS','MOSI','MISO','SCK']): pins['SD_'+n]=(23-i,29,n)
for i,n in enumerate(['XMT','FMT','LCK','DIN','BCK','SCL','DMP','FLT','GND','3.3V','VCC']): pins['D_'+n]=(2+i,30,n)   # ligne 30 : prise jack au bord
B={'PREV':(15,32),'PLAY':(20,32),'NEXT':(25,32),'VOL-':(15,36),'MENU':(20,36),'VOL+':(25,36)}
gp=lambda n:next((c,r) for c,r,t in (pins[k] for k in pins if k[0] in'LR' and k[1:].isdigit()) if t==n)
p=lambda k:pins[k][:2]
def sig(b): c,r=B[b]; return (c+3,r if r==32 else r+2)
def gnd(b): c,r=B[b]; return (c,r+2 if r==32 else r)
R,K,BL,V,O,M='#d62f2f','#222222','#1f6fd6','#1b9e4b','#e07b00','#8e44ad'
def via(a,b,col): return [a,(3.6,a[1]),(3.6,a[1]+.5),(col,a[1]+.5),(col,b[1]),b]
# cote DAC : GND ligne 31, 3V3 ligne 32 ; cote ecran : GND ligne 30, 3V3 ligne 31 (la ligne 32 a les boutons)
S1=[(K,[(2,31),(13,31),(13,30),(28,30)]),(R,[(2,32),(14,32),(14,31),(29,31)]),(K,[(2,22),(1,22),(1,31),(2,31)]),(R,[(12,22),(13,22),(13,29),(14,29),(14,31)])]
S2=[(R,[p('E_VCC'),(29,1),(29,31)]),(K,[p('E_GND'),(27,30)]),(R,[p('E_LED'),(21,2.5),(28,2.5),p('E_VCC')])]
for n,k,c in(('11','E_CS',BL),('10','E_RESET',V),('9','E_DC',O),('8','E_SCK',M),('17','E_MOSI','#0aa5a5'),
             ('8','SD_SCK',M),('17','SD_MOSI','#0aa5a5'),('18','SD_MISO','#a0522d'),('16','SD_CS','#e84393')):
    a=gp(n); b=p(k); S2.append((c,[a,(b[0],a[1]),b]))
S3=[(c,[gp(n),(vc,gp(n)[1]),(vc,vr),(p(k)[0],vr),p(k)]) for n,k,vc,vr,c in(('5','D_LCK',14,26,BL),('6','D_DIN',15,27,V),('7','D_BCK',16,28,M))]
S3+=[(K,[p('D_'+n),(p('D_'+n)[0],31)]) for n in('FMT','SCL','DMP','FLT','GND')]
S3+=[(R,[p('D_'+n),(p('D_'+n)[0],32)]) for n in('XMT','3.3V')]
S4=[(K,[(13,31),(13,35),(25,35)])]+[(K,[gnd(b),(gnd(b)[0],35)]) for b in B]
for b,n,vc,c in(('PREV','40',18,BL),('PLAY','41',23.4,O),('NEXT','39',28,V),('VOL-','1',19,'#e84393'),('MENU','42',24.2,M),('VOL+','38',29.5,'#0aa5a5')):
    S4.append((c,via(gp(n),sig(b),vc)))
E=[('1','Alimentation (GND et 3V3)',S1),('2','Écran + SD',S2),('3','DAC',S3),('4','Boutons',S4)]
def dessine(k,out):
    W,H=MX*2+29*P,MY+37*P+120
    im=Image.new('RGB',(W,H),'white'); d=ImageDraw.Draw(im)
    d.text((W/2,40),f'Étape {E[k][0]}/4 : {E[k][1]}',font=F(44),fill='black',anchor='mm')
    d.text((W/2,92),'CÔTÉ CUIVRE, USB en haut (gauche et droite inversées)',font=F(28),fill=R,anchor='mm')
    d.rounded_rectangle([x(30.6),y(0),x(0),y(39)],8,fill='#f3e3cf',outline='black',width=3)
    for (a,b,c,e,t,tx,ty) in((12.7,.3,1.3,22.6,'DevKit',7,10),(30,0.1,13.5,30.2,'ÉCRAN',22,19),(13,29.2,1,39,'DAC',7,38)):
        d.rectangle([x(a),y(b),x(c),y(e)],outline='#b08a5a',width=3); d.text((x(tx),y(ty)),t,font=F(34),fill='#c9a67a',anchor='mm')
    # colonne c du script = numero c-1 imprime sur la plaque (01 a droite, cote cuivre)
    for c in range(2,31): d.text((x(c),y(38)+56),str(c-1),font=F(17),fill=R,anchor='mm')
    for r in range(1,39): d.text((x(0)+22,y(r)),str(r),font=F(17),fill=R,anchor='mm')
    for c in range(2,31):
        for r in range(1,39): d.ellipse([x(c)-6,y(r)-6,x(c)+6,y(r)+6],outline='#cf9d63',width=2)
    for i in range(k+1):
        for col,pts in E[i][2]:
            L=[(x(c),y(r)) for c,r in pts]; cur=i==k
            d.line(L,fill=col if cur else '#bdbdbd',width=8 if cur else 4,joint='curve')
    bouts={pt:c for c,pts in E[k][2] for pt in(pts[0],pts[-1])}
    def lab(X,Y,t,on,rot=0,a='mm'):
        f=F(20 if on else 16); b=f.getbbox(t); w,h=b[2]+6,24
        m=Image.new('RGB',(w,h),'white' if on else '#f3e3cf'); ImageDraw.Draw(m).text((w/2,h/2),t,font=f,fill='black' if on else '#9a7b52',anchor='mm')
        if rot: m=m.rotate(90,expand=True)
        w,h=m.size; im.paste(m,(int(X-(w/2 if a=='mm' else 0 if a=='lm' else w)),int(Y-(h/2 if not rot or a!='up' else h))))
    for key,(c,r,t) in pins.items():
        on=(c,r) in bouts; col=bouts.get((c,r),'#ffffff'); X,Y=x(c),y(r)
        d.ellipse([X-10,Y-10,X+10,Y+10],fill=col,outline='black',width=2)
        if key[0]=='L': lab(X-15,Y,t,on,a='rm')
        elif key[0]=='R': lab(X+15,Y,t,on,a='lm')
        elif key[0]=='E': 
            m=F(20 if on else 16).getbbox(t)[2]+6; lab(X,Y-46-m/2,t,on,1)
        elif key[0]=='S': lab(X,Y+50 if k==1 else Y-42,t,on,1)
        else: lab(X,Y+(108 if k<3 else 112),t,on,1)
    for b,(c,r) in B.items():
        d.rectangle([x(c+3.4),y(r-.5),x(c-.4),y(r+2.5)],outline='#b08a5a',width=3)
        for pt in((c,r),(c+3,r),(c,r+2),(c+3,r+2)):
            d.ellipse([x(pt[0])-9,y(pt[1])-9,x(pt[0])+9,y(pt[1])+9],fill=bouts.get(pt,'white'),outline='black',width=2)
        lab(x(c+1.5),y(r+1),b,k==3)
    if k==3: lab(x(11),y(35.6),'fil isolé',1)
    if k==0: lab(x(16.5),y(30)-24,'ligne GND',1); lab(x(16.5),y(31)+22,'ligne 3V3',1); lab(x(10),y(25.5),'fil isolé',1); d.line([x(11.6),y(25.5),x(13),y(25.5)],fill='black',width=2)
    if k==2:
        for c,t,X2 in((10,'100 nF',10.2),(6,'10 µF (- sur GND)',5.2)):
            d.line([x(c),y(31),x(c),y(32)],fill=O,width=16)
            lab(x(X2),y(35),t,1)
        lab(x(7),y(36.2),'traits orange = condensateurs',1)
        lab(x(7),y(37.2),'3.3V et XMT : fil isolé',1)
    im.save(out)
nu=lambda L:{(c,l) for (a,l),(b,m) in zip(L,L[1:]) if l==m for c in range(min(a,b),max(a,b)+1)}|set(L)
occupe={p(k) for k in pins}|{(c+i,l+j) for c,l in B.values() for i in(0,3) for j in(0,2)}
assert not nu(S1[0][1])&nu(S1[1][1]) and not (nu(S1[0][1])|nu(S1[1][1]))&occupe
for k in range(4): dessine(k,f'{sys.argv[1]}/cuivre_{k+1}.png')
