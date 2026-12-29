"""Guion de «Briti y las tres casitas». Junta las voces y calcula los tiempos de toda la escena.
Para poner una grabación nueva: reemplaza voces/<id>.wav y vuelve a correr este archivo y el render."""
import json, os, numpy as np
from scipy.io import wavfile
A=os.path.dirname(os.path.abspath(__file__))
# id, quién habla, texto, pausa después (los soplidos «fu» no tienen voz: su número es lo que duran)
G=[('hola','B','¡Hola, hola, destellitos!',.25),('a1','B','Mi estrellita no tiene casita.',.25),('a2','B','¡Vamos a hacerle una!',.35),
('b1','B','¡Uno! Una casita de hojas.',.45),('b2','B','Pero llegó Vientito, y…',.1),('fu1','V','¡FUUU!',1.7),('b4','B','¡Oh, oh! ¡Salió volando!',.35),
('c1','B','¡Dos! Una casita de palitos.',.45),('c2','B','Y Vientito sopló…',.1),('fu2','V','¡FUUU!',1.7),('c3','B','¡Ay, otra vez!',.35),
('d1','B','¡Tres! Una casita de piedras.',.5),('d2','B','¡Sopla tú también!',.15),('fu3','V','¡FUUU!',2.5),('d3','B','¡No se cayó!',.5),
('e1','B','Vientito, ¿por qué soplas tanto?',.35),('e2','V','Tengo frío. Y no tengo casita.',.55),('f1','B','¡Entonces pasa, amigo!',1.5),('f2','B','¡Donde hay amigos, hay casita!',1.3),('soy','B','Soy Briti',.9)]
if __name__=='__main__':
    R=48000;t=.35;L=[];pista=[]
    for i,q,x,p in G:
        if i[:2]=='fu': d,p=p,.2
        else:
            r,v=wavfile.read(f'{A}/voces/{i}.wav');assert r==R;v=v/32768;d=len(v)/R;pista.append((t,v,q))
        L.append(dict(id=i,q=q,x=x,a=round(t,3),b=round(t+d,3)));t+=d+p
    D=round(t,2);m=np.zeros(int(D*R)+R);bo={'B':np.zeros(int(D*30)+2),'V':np.zeros(int(D*30)+2)}
    for a,v,q in pista:
        k=int(a*R);m[k:k+len(v)]+=v;n=int(len(v)/R*30);e=np.array([np.sqrt((v[max(0,int((j/30-.025)*R)):int((j/30+.025)*R)]**2).mean()) for j in range(n)]);e=np.clip(e/np.percentile(e,85),0,1)**.8;e[e<.15]=0;bo[q][round(a*30):round(a*30)+n]=e
    wavfile.write(f'{A}/voz.wav',R,(m[:int(D*R)]/np.abs(m).max()*.85*32767).astype(np.int16))
    json.dump(dict(dur=D,L=L,boca={k:[round(float(z),2) for z in v] for k,v in bo.items()}),open(f'{A}/tiempos.json','w'),ensure_ascii=False)
    for l in L: print(l['id'],l['a'],l['b'],l['x'])
    print('DURACIÓN',D)
