# recorta la zona sin texto de cada tarjeta a 4:3 (y0,y1 en coordenadas de la hoja 400px; fx = foco horizontal)
from PIL import Image,ImageFilter
import sys,collections
P=sys.argv[1]
R=[(109,416,.5),(124,338,.42),(320,490,.5),(100,370,.5),(126,396,.5),(74,470,.5),(86,372,.5),(174,350,.5),(16,368,.5),(93,436,.5),(16,362,.5),(144,345,.5),(86,372,.5),(143,455,.5),(88,372,.55),(86,366,.6),(154,450,.5),(120,406,.5),(124,372,.5),None]
import numpy as np
OSCURAS={2,5,8,12,13,14,15,19}; CALIDAS={4,11,16,18}   # sombras / balance de blancos
def color(im,i):
    a=np.asarray(im).astype(float)/255
    if i in CALIDAS: a=a*np.array([.975,1,1.045])
    if i in OSCURAS: a=a+.10*a*(1-a)**3*4            # abre sombras sin tocar luces
    a=np.clip(a,0,1); a=a+.10*(a*a*(3-2*a)-a)*2       # contraste suave en S
    l=a.mean(2,keepdims=True); a=l+(a-l)*1.06          # saturación +6 %
    return Image.fromarray((np.clip(a,0,1)*255).astype('uint8'))
for i,r in enumerate(R,1):
    if i==20:   # foto original de Canóvanas enviada por la clienta
        o=Image.open(f'{P}/canovanas_original.png').convert('RGB').crop((60,40,940,700)).resize((1080,810),Image.LANCZOS)
        color(o,i).filter(ImageFilter.UnsharpMask(2,50,3)).save(f'{P}/fotos/20.jpg',quality=92); continue
    im=Image.open(f'f/{i:02d}.png').convert('RGB')
    if r is None: x0,x1,y0,y1,fx=330,690,436,602,.12
    else:
        y0,y1,fx=r[0]/.5797+182,r[1]/.5797+178,r[2]; x0,x1=33,687
    w,h=x1-x0,y1-y0
    if w/h>4/3: cw=h*4/3; a=x0+(w-cw)*fx; b=(a,y0,a+cw,y1)
    else: ch=w*3/4; a=y0+(h-ch)*.35; b=(x0,a,x1,a+ch)
    color(im.crop(tuple(map(int,b))).resize((1080,810),Image.LANCZOS),i).filter(ImageFilter.UnsharpMask(2,60,3)).save(f'{P}/fotos/{i:02d}.jpg',quality=90)
import glob
W=Image.new('RGB',(5*320,4*240))
for i in range(20): W.paste(Image.open(f'{P}/fotos/{i+1:02d}.jpg').resize((320,240)),(i%5*320,i//5*240))
W.save('crops.jpg')




