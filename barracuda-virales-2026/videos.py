"""Guion de montaje. Cada toma: (clip de Drive, segundo de entrada, duración en pulsos, velocidad, sonido 0-1, zoom, centro_x, centro_y)
Textos: (pulso inicio, pulso fin, estilo, texto, y). *palabra* va resaltada en rojo Barracuda."""
V = {
 "Manos": dict(bpm=96, mood="groove", tomas=[
   ("9555",0.0,4,1,0),("9660",0.0,2,1,0),("9661",2.9,2,1,0),("6180",9.0,2,1,1),("9651",2.2,2,1,0),
   ("6114",3.0,2,1,1),("6217",0.4,2,1,1),("6193",6.0,2,1,1),("6109",3.2,4,1,1),("6228",0.6,3,1,.7),
   ("9555",6.4,3,1,0),("6110",0.0,2,.8,0),("9641",0.0,2,.8,0),("6233",3.4,3,1,0),("6115",1.75,3,1,0),
   ("9542",1.9,5,.35,0)],
  textos=[(0,3.8,"hook","Esto no lo hizo una *inteligencia artificial*",330),
   (4,9.8,"sub","Lo hicieron estas manos",1290),(10,17.8,"sub","Manos que limpian, mueven y sirven",1290),
   (18,24.8,"sub","Que le ponen cariño a lo que te vas a comer",1290),
   (25,37.8,"sub","Detrás de cada plato hay *alguien*",1290),
   (38.3,43,"fin","Hecho por gente, para *gente*|Ven a conocerlos",1010)]),
 "Con-o-sin-cabeza": dict(bpm=80, mood="minimo", silencio=(13,19), tomas=[
   ("6205",2.2,4,1,1),("6180",8.6,3,1,1),("6182",1.05,2,.75,1),("6184",8.5,3,1,1),("6184",19.4,2,1,.6),
   ("6186",15.0,2,1,1),("6203",1.0,3,1,1),("6205",0.0,2,1,1),("6205",4.4,2,.9,1),("6207",1.0,3,1,1),
   ("6207",5.8,3,1,1),("foto:f6211",0,5,1,0)],
  textos=[(0,3.8,"hook","¿Tú te comes el pescado *con cabeza*?",1180),
   (4,8.8,"sub","Se limpia a mano, sin prisa",1290),(9,13.8,"sub","Unos cortes pa’ que coja sabor",1290),
   (14,17,"sub","Shhh… *escucha*",1290),(21,23.8,"sub","Crujiente hasta la cola",1290),
   (24,28.8,"sub","Como en casa: con las manos y con los tuyos",1290),
   (29.3,34,"fin","¿Con o *sin cabeza*?|Dilo en los comentarios",1250)]),
 "No-grabes-el-atardecer": dict(bpm=72, mood="lofi", tomas=[
   ("1440",3.9,4,.8,.5),("6149",0.9,3,1,0),("6160",5.0,3,1,1),("6161",2.2,3,1,1),("6146",0.2,2,1,0),
   ("9645",3.4,4,1,0),("6122",4.3,3,1,0),("6121",0.2,2,.8,0),("1439",0.1,3,.6,.4),("1440",5.2,5,.5,.4)],
  textos=[(0,3.8,"hook","No grabes este *atardecer*",330),(4,6.8,"sub","En serio. Baja el celular.",330),
   (7,14.8,"sub","Pide algo frío",1400),(15,18.8,"sub","Mira a quien tienes al frente",430),
   (19,23.8,"sub","Ríete. Brinda.",330),(24,26.8,"sub","Hay momentos que no se suben. *Se quedan.*",330),
   (27.3,32,"fin","Mañana hay *otro*|Ven a vivirlo",330)]),
 "Le-debes-una-cena": dict(bpm=84, mood="calido", tomas=[
   ("6233",0.0,4,.9,0),("6137",0.1,3,1,0),("9669",1.2,3,.8,0),("9685",2.6,3,1,0),("6228",0.6,4,1,.7),
   ("6229",0.3,3,1,1),("6226",1.0,2,1,.6),("9645",6.6,3,1,0),("6147",0.0,3,1,0),("6135",0.0,2,1,0),
   ("6003",0.3,2,1,0),("6003",2.6,5,.4,0)],
  textos=[(0,3.8,"hook","¿A quién le debes *una cena*?",290),
   (4,6.8,"sub","Al amigo de “tenemos que vernos”",660),(7,12.8,"sub","A quien te crió cocinándote",330),
   (13,21.8,"sub","A quien estuvo cuando nadie más",1330),
   (22,27.8,"sub","Este año el regalo no se envuelve…",430),(28,31.8,"sub","…se *sirve*",660),
   (32.3,37,"fin","Regala *mesa*|Mándale este video",1010)]),
}
