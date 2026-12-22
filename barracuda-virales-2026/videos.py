"""Guion de montaje. Cada toma: (clip de Drive, segundo de entrada, duración en pulsos, velocidad, volumen del sonido real)
Textos: (pulso inicio, pulso fin, estilo, texto, y). *palabra* va resaltada en rojo. Estilo "chat": burbuja de mensaje."""
V = {
 "Voy-por-ahi": dict(bpm=90, mood="groove", tomas=[
   ("1440",3.9,4,.8,.5),("1439",0.1,4,.9,.4),("6109",3.2,4,1,1),("6115",0.9,3,1,0),("6122",4.2,4,1,0),
   ("6149",0.0,3,.7,0),("6149",1.4,3,1,0),("6152",0.2,4,1,.4),("6153",0.0,2,1,0),("6034",1.2,6,1,0)],
  textos=[(0,3.9,"sub","Mi amiga me dijo:",300),(0,3.9,"chat","voy por ahí",410),
   (4.2,7.8,"sub","Mentira. *Se estaba bañando.*",330),(8.2,14.8,"sub","Pues yo pedí lo mío",1330),
   (19,21.8,"sub","Este era el de ella…",330),(22.2,24.8,"hook","*Era.*",330),
   (25.2,30.8,"sub","El sol no espera por nadie, mi amor",330),
   (31.4,37,"fin","Sal ya, que *te conozco*|Te esperamos",1130)]),
 "Yo-no-tengo-hambre": dict(bpm=92, mood="groove", tomas=[
   ("6233",0.0,4,1,0),("6181",0.0,3,1,0),("6228",0.0,5,1,.7),("6233",2.7,3,1,0),("6229",0.3,4,1,1),
   ("6226",0.6,2,1,.6),("6201",2.2,4,1,.4),("6189",0.0,2,1,0),("6233",5.3,5,1,0)],
  textos=[(0,3.9,"chat","Pide tú, que yo no tengo hambre",300),(4.3,6.8,"hook","*Ajá.*",420),
   (7.2,11.8,"sub","Llega el mofongo…",330),(12.1,14.8,"sub","…y *ya está mirando*",330),
   (15.2,18.8,"chat","Déjame probar un chin",1330),(19,20.9,"hook","¿Un chin?",300),
   (21.1,26.8,"sub","¡Se comió *la langosta!*",1330),
   (27.3,32,"fin","Pide *dos*|Hazme caso",1130)]),
 "La-mesa-calla": dict(bpm=80, mood="minimo", silencio=[(11.5,17),(22,25)], tomas=[
   ("6205",2.2,4,1,1),("6180",8.6,3,1,1),("6182",1.05,2,.75,1),("6184",8.5,3,1,1),("6186",15.0,2,1,1),
   ("6203",1.0,3,1,1),("6205",0.0,2,1,1),("6207",1.0,3,1,1),("6207",5.8,3,1,.5),("foto:f6211",0,6,1,0)],
  textos=[(0,3.8,"hook","¿Tú sabes cuándo el pescao *está bueno?*",1130),
   (4.2,8.8,"sub","No es cuando lo limpian",1290),(9.2,11.8,"sub","Ni cuando lo cortan",1290),
   (19.2,21.8,"sub","Es cuando llega a la mesa…",330),(22.2,24.8,"sub","…y to’ el mundo *se calla*",1330),
   (25.6,31,"fin","Ven a *callarte* un ratito|Te esperamos",1250)]),
 "Esto-esta-empezando": dict(bpm=94, mood="calido", tomas=[
   ("6137",0.1,5,1,0),("9669",1.2,5,.8,0),("9685",2.3,6,1,0),("9645",3.4,4,1,0),("9645",6.5,3,1,0),
   ("6147",0.0,4,1,0),("6226",1.0,3,1,.6),("6003",2.3,6,.4,0)],
  textos=[(0,4.8,"hook","El 26, en otros sitios *recogen el árbol*",600),(5.2,6.6,"sub","¿Aquí?",330),
   (6.8,9.8,"sub","Aquí estamos *empezando*",330),(10.2,12.8,"sub","Falta despedir el año",300),
   (13,15.8,"sub","Faltan *los Reyes*",300),(16.2,19.3,"sub","Y faltan *las octavitas*",430),
   (19.5,22.8,"sub","…que nadie sabe cuándo se acaban",430),(23.2,26.8,"sub","Así que la dieta…",660),
   (27.1,29.8,"hook","en *febrero*",1330),(30.4,36,"fin","Aquí la Navidad es *larga*|Te esperamos",1010)]),
}
