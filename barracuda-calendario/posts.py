"""Contenido del calendario (24 dic 2026 – 15 ene 2027). Un post por día."""
IG = "https://www.instagram.com/p/%s/"
# clave: (cuenta, país, código, vistas, compartidos, idea que tomamos)
REF = {
 "comelones": ("@comelones_mx", "México", "Dcq5yBausIp", 3469146, 114691, "Un plato que se antoja, datos claros y la pregunta «¿vas a ir?»"),
 "ohhya": ("@ohhya.mx", "México", "DhKbBDbzd_B", 2750431, 50147, "Los tres Reyes como «los más buscados»: humor que todos entienden"),
 "gaby": ("@imgabycontre", "México", "DLVYEaauBSS", 1076010, 32605, "Lugar + plan concreto + «¿a quién llevarías?»"),
 "estefania": ("@estefaniamarroquinl", "México", "DTJgWYEkbN5", 814578, 10262, "Nostalgia de Reyes: los recuerdos de infancia"),
 "motek": ("@motekcafe", "Estados Unidos (Miami)", "DMiqek8umIw", 734475, 17314, "Enseñar el proceso: «lo hacemos con amor»"),
 "fio": ("@fioremedina", "Puerto Rico", "DR2W6GSgNZy", 558624, 19097, "Reseña sencilla: lugar perfecto pa’ pareja y familia"),
 "chef": ("@chefdesala", "Portugal (Algarve)", "DXTzTHRkkW2", 446990, 11526, "Pescado como protagonista, sin adornos"),
 "hungry": ("@hungrypursuit", "Portugal", "DQ9zLaFDZ4V", 371410, 13234, "Lista numerada con «guarda esto»"),
 "ana": ("@anagrova", "Portugal", "DSIeS_Jgj1j", 340473, 16283, "Información útil que la gente guarda pa’ después"),
 "oyster": ("@theoystershed", "Restaurante, en inglés", "DfRyzJ_soUP", 199567, 5069, "«Que la decisión más difícil de hoy sea qué pedir»"),
}
DRIVE = "https://drive.google.com/file/d/%s/view"
P = []
def add(**k): P.append(k)
R, C, F, X = "Reel", "Carrusel", "Foto", "Diseño"

add(d="2026-12-24", tipo=R, t="¿A quién le debes una cena?", src="reel:Le-debes-una-cena", hora="12:00 PM", meta="Compartir", ref="gaby",
 cap=["¿A quién le debes una cena? 👀", "Tú sabes quién es. Esa persona que siempre dice presente.", "Este año el regalo no se envuelve, se sirve. 🎁"], cta="Mándale este video y que se dé por entera’o. 😂 ¡Feliz Nochebuena, familia!",
 tags="#BarracudaGastrobar #Nochebuena #Aguadilla #NavidadBoricua",
 why="Todo el mundo le debe una salida a alguien. Mandar el video ya es la invitación.", nota="Falta tu voz. Si van a decir que están abiertos, confirma el horario.")
add(d="2026-12-25", tipo=X, t="Feliz Navidad", src="pieza:2026-12-25_Feliz-Navidad", drive=["1owZttQplIhf0UPtCjeXkn8Xq0JVyxq0b"], hora="9:00 AM", meta="Comentar", ref=None,
 cap=["¡Feliz Navidad, familia! 🎄❤️", "Que hoy no falte la comida, la música ni ese tío que hace el mismo chiste to’s los años."], cta="Etiqueta a quien te alegra la Navidad.",
 tags="#BarracudaGastrobar #FelizNavidad #NavidadBoricua #Aguadilla",
 why="Saludo corto con un detalle que pasa en todas las casas. Es fácil pensar en alguien y etiquetarlo.", nota="Confirma si abren hoy. El caption no dice que están abiertos.")
add(d="2026-12-26", tipo=X, t="Retro Party 80’s", src="pieza:2026-12-26_Retro-Party-80s", drive=["1QVNuofYvV_qCkPTtn1dGm-Ro0weCrS3o"], hora="11:00 AM", meta="Compartir", ref=None,
 cap=["Hoy se saca la ropa de los 80 del clóset. 🪩", "Retro Party 80’s: Bye Bye 2026, Welcome 2027.\nDJ Baron Lopez II · Desde las 8:00 PM · Entrada gratis", "¿Qué canción no puede faltar? Te leemos. 👇"], cta="Mándaselo a quien se sabe to’s los pasos.",
 tags="#BarracudaGastrobar #RetroParty #Aguadilla #PuertoRico",
 why="La pregunta es fácil de contestar y los datos están claros pa’ mandarlo al grupo.", nota="Los datos salen del flyer que ya publicaron el 21 de diciembre. Confirma que el evento sigue igual.")
add(d="2026-12-27", tipo=F, t="Chillo con tostones", src="foto:IMG_5337:.5:.5", drive=["1sWsXxLdSsdmjScoxCgKzayZk_uJS9oDJ"], hora="11:30 AM", meta="Comentar", ref="chef",
 cap=["POV: ya no puedes ver más pernil. 😅", "Chillo entero, tostones y limón. Hoy es domingo de cambiar de tema. 🐟"], cta="Etiqueta a quien lleva tres días comiendo lo mismo.",
 tags="#BarracudaGastrobar #ComidaBoricua #Aguadilla #Chillo",
 why="Después de Navidad todo el mundo está en sobras. El chiste llega justo a tiempo.", nota=None)
add(d="2026-12-28", tipo=R, t="Solo puedes pedir uno", src="reel:Solo-puedes-pedir-uno", hora="6:00 PM", meta="Comentar", ref="oyster",
 cap=["Hoy es Día de los Inocentes, pero esto va en serio: solo puedes pedir uno. 😈", "1. El del atardecer 🌅\n2. El de la nube ☁️\n3. El de la piña 🍍\n4. El de la espuma de vino 🍷"], cta="Comenta tu número y mándaselo a quien nunca se decide.",
 tags="#BarracudaGastrobar #Cocteles #Aguadilla #PuertoRico",
 why="Contestar toma un segundo: solo hay que poner un número.", nota="Falta tu voz. Es de alcohol: solo mayores de 18.")
add(d="2026-12-29", tipo=C, t="6 platos que tienes que pedir", src="car:carrusel-1", drive=["1FPyAmHLuOOe3qPVW-qVSVpmImBrRcpW4","1YJ3mdpZL9PogsZgV6WCawQo84ujrsz__","1sWsXxLdSsdmjScoxCgKzayZk_uJS9oDJ","1AhTHgdENd-g7qngpUdMKhLNktpqGrEA0","1RcLGUM9OPVlSW6iuQ-5Mo8s4YSNHyYyy","1dcKTPVXcDM6H0szkqAn5Tan0hOWtSaxD"], hora="12:00 PM", meta="Guardar", ref="hungry",
 cap=["Guarda esto pa’ cuando alguien diga: «¿y qué pedimos?» 📌", "6 platos pa’ tu próxima visita. El 2 se roba la mesa. 🦞"], cta="Comenta cuál va primero y mándaselo a quien siempre pide lo mismo.",
 tags="#BarracudaGastrobar #DondeComerPR #Aguadilla #ComidaBoricua",
 why="Las listas numeradas se guardan porque sirven después, en la mesa.", nota="Confirma con cocina el nombre de cada plato, sobre todo el 5 (tartar con mango y aguacate).")
add(d="2026-12-30", tipo=R, t="No grabes este atardecer", src="reel:No-grabes-el-atardecer", hora="5:00 PM", meta="Compartir", ref="gaby",
 cap=["No grabes este atardecer. 🌅", "En serio. Baja el celular, pide algo frío y mira a quien tienes al frente."], cta="Mándaselo a quien vive pega’o al celular. Mañana hay otro.",
 tags="#BarracudaGastrobar #AtardecerPR #Aguadilla #PuertoRico",
 why="Decir «no grabes» en Instagram para a la gente. Y todos conocemos a alguien así.", nota="Falta tu voz.")
add(d="2026-12-31", tipo=X, t="El último atardecer del 2026", src="pieza:2026-12-31_Ultimo-atardecer", drive=["1dXL1VJR0YxXodiz0uEP2bMzzkyQWVRRl"], hora="4:00 PM", meta="Comentar", ref=None,
 cap=["Se va el 2026 y nosotros con el corazón llenito. 🧡", "Gracias por cada mesa, cada brindis y cada «uno más y nos vamos».", "¿Qué fue lo mejor de tu año? Cuéntanos. 👇"], cta="Celebra bonito, y si vas a tomar, no guíes. ¡Feliz despedida de año!",
 tags="#BarracudaGastrobar #DespedidaDeAño #Aguadilla #PuertoRico",
 why="Pedir un recuerdo del año abre conversación de verdad.", nota="La foto es de otro día. Si toman una del atardecer de hoy, queda mejor. Confirma el horario del 31.")
add(d="2027-01-01", tipo=X, t="Feliz 2027", src="pieza:2027-01-01_Feliz-2027", drive=["15Hbbz_b-zHB9KuLH4K5lLilzzLDbDgki"], hora="11:00 AM", meta="Comentar", ref=None,
 cap=["¡Feliz 2027, mi gente! 🥂", "Propósito #1: vernos más.\nEl gym que espere al lunes. 😂"], cta="Etiqueta a tu corillo y déjales aquí su deseo de Año Nuevo.",
 tags="#BarracudaGastrobar #FelizAñoNuevo #Feliz2027 #Aguadilla",
 why="Un propósito que da risa y que sí se puede cumplir.", nota="Confirma si abren hoy. El caption no lo dice.")
add(d="2027-01-02", tipo=X, t="Bingo de planes 2027", src="pieza:2027-01-02_Bingo-2027", hora="12:00 PM", meta="Guardar", ref="ana",
 cap=["Un bingo pa’ que el 2027 no se te vaya en «después cuadramos». ✅", "Haz screenshot, marca tus planes y súbelo a tu story. Etiquétanos, que queremos ver el tuyo."], cta="Guárdalo y reta a tu corillo. ¿Quién llena la línea primero?",
 tags="#BarracudaGastrobar #Planes2027 #Aguadilla #PuertoRico",
 why="Se guarda, se llena y se comparte en stories. Es la pieza más fácil de pasar de mano en mano.", nota="Compártelo también en la historia del restaurante, pa’ que lo llenen ahí mismo.")
add(d="2027-01-03", tipo=F, t="Paella en familia", src="foto:HM1A0127:.52:.5:cuadro", drive=["1k4K50ZCo5BwFpj22XJhoa4DOc9-hAPNO"], hora="11:30 AM", meta="Comentar", ref="comelones",
 cap=["Regla de la casa: el que llega tarde, come lo que quede. 🥘", "Primer domingo del año y la paella va en el medio."], cta="¿Quién en tu familia siempre llega tarde? Etiquétalo sin miedo. 😂",
 tags="#BarracudaGastrobar #Paella #DomingoEnFamilia #Aguadilla",
 why="El domingo se decide en grupo, y en toda familia hay alguien que llega tarde.", nota=None)
add(d="2027-01-04", tipo=R, t="Hecho por gente, para gente", src="reel:Manos", hora="12:00 PM", meta="Comentar", ref="motek",
 cap=["Esto no lo hizo una inteligencia artificial. 🤎", "Lo hicieron manos que limpian, cocinan, sirven y le ponen cariño."], cta="¿Quién cocina rico en tu casa? Etiquétalo, que se lo merece.",
 tags="#BarracudaGastrobar #HechoAMano #Aguadilla #PuertoRico",
 why="Enseña al equipo. En su propia cuenta, los posts con gente han ido mejor que las fotos de comida sola.", nota="Falta tu voz. Avísale al equipo que sale en el video.")
add(d="2027-01-05", tipo=X, t="Se buscan: Melchor, Gaspar y Baltasar", src="pieza:2027-01-05_Se-buscan-Reyes", hora="10:00 AM", meta="Compartir", ref="ohhya",
 cap=["Se buscan: Melchor, Gaspar y Baltasar. 👑🐪", "Dicen que pasan esta noche. ¿Ya tienes la caja con la yerba?"], cta="Mándaselo a quien todavía la pone debajo de la cama. Aquí no juzgamos. 😂",
 tags="#BarracudaGastrobar #VísperaDeReyes #ReyesMagos #Aguadilla",
 why="Humor de víspera de Reyes, con la yerba y la caja de zapatos que aquí todos conocen.", nota="Va hoy sí o sí: mañana ya no tiene gracia.")
add(d="2027-01-06", tipo=X, t="Feliz Día de Reyes", src="pieza:2027-01-06_Feliz-Dia-de-Reyes", drive=["1O4RtAbCellubuzCrlwvZYr6Ep47AfLiQ"], hora="9:00 AM", meta="Comentar", ref="estefania",
 cap=["¡Feliz Día de Reyes! 👑👑👑", "La caja de zapatos, la yerba y no dormir de la emoción. Si lo viviste, lo sentiste."], cta="¿Cuál fue el regalo de Reyes que nunca se te olvida? Te leemos. 👇",
 tags="#BarracudaGastrobar #DíaDeReyes #ReyesMagos #NavidadBoricua #Aguadilla",
 why="La nostalgia hace que la gente cuente su historia en los comentarios.", nota="Confirma si abren hoy. El caption no lo dice.")
add(d="2027-01-07", tipo=R, t="¿Con cabeza o sin cabeza?", src="reel:Con-o-sin-cabeza", hora="12:00 PM", meta="Comentar", ref="chef",
 cap=["Esto divide familias: ¿con cabeza o sin cabeza? 🐟", "Comenta CON o SIN."], cta="Mándaselo a quien deja el plato limpiecito.",
 tags="#BarracudaGastrobar #PescadoFrito #Aguadilla #ComidaBoricua",
 why="Un debate chiquito que se contesta con una palabra.", nota="Falta tu voz.")
add(d="2027-01-08", tipo=R, t="Sorpréndeme", src="reel:POV-Sorprendeme", hora="6:00 PM", meta="Compartir", ref="oyster",
 cap=["POV: le dices al bartender «sorpréndeme». 👀", "Y te hace un BQN: acerola, jengibre y cilantro. 🍒", "¿Tú te atreves o vas a lo seguro?"], cta="Mándaselo a quien pide sin mirar la carta.",
 tags="#BarracudaGastrobar #BQN #Cocteles #Aguadilla",
 why="Pone a la persona dentro de la escena, y el nombre BQN es del área.", nota="Falta tu voz. Es de alcohol: solo mayores de 18.")
add(d="2027-01-09", tipo=C, t="Plan de sábado: atardecer y cócteles", src="car:carrusel-2", drive=["1368FiRwRnHhw0LWRQFYcX_b4foiYFJgZ","1dXL1VJR0YxXodiz0uEP2bMzzkyQWVRRl","18Iz8cCFPdKSuGYqDRj0lB7_i9po4F62i","1TEKaIin4pzm8_1ttQDf8VWHAy1jLe3Pp","1zBwwixGwJOlKi2xSsJzz-M48-XzaSHJL","1QVNuofYvV_qCkPTtn1dGm-Ro0weCrS3o"], hora="1:00 PM", meta="Guardar", ref="gaby",
 cap=["Plan fácil pa’ hoy: atardecer, cóctel y buena compañía. 🌅🍹", "Adentro te dejamos la carta de cócteles completa."], cta="Guárdalo y mándaselo a la persona que vas a traer.",
 tags="#BarracudaGastrobar #AtardecerPR #Rooftop #Aguadilla",
 why="Resuelve el sábado completo y trae la carta, que es lo que la gente guarda.", nota="Confirma que la carta sigue igual. Solo mayores de 18.")
add(d="2027-01-10", tipo=F, t="Ceviche de octavitas", src="foto:HM1A1062:.5:.5:cuadro", drive=["1AhTHgdENd-g7qngpUdMKhLNktpqGrEA0"], hora="11:30 AM", meta="Comentar", ref="comelones",
 cap=["Se acabaron los Reyes, pero quedan las octavitas. 🎶", "Y un ceviche con chips pa’ picar en lo que se decide quién paga."], cta="Etiqueta a quien se hace el loco cuando llega la cuenta. 😂",
 tags="#BarracudaGastrobar #Octavitas #Ceviche #Aguadilla",
 why="Aprovecha las octavitas, que son bien de aquí, y un chiste que pasa en todas las mesas.", nota=None)
add(d="2027-01-11", tipo=X, t="En todo corillo hay uno que…", src="pieza:2027-01-11_Etiqueta-a-quien", drive=["1sWsXxLdSsdmjScoxCgKzayZk_uJS9oDJ"], hora="12:00 PM", meta="Compartir", ref="ohhya",
 cap=["En todo corillo hay uno así.", "Y si no sabes quién es… eres tú. 😂"], cta="Etiqueta a cada cual y mándalo al grupo de WhatsApp.",
 tags="#BarracudaGastrobar #Corillo #Aguadilla #PuertoRico",
 why="Cinco personajes conocidos son cinco razones pa’ etiquetar. Está hecho pa’ pasarse por el chat.", nota=None)
add(d="2027-01-12", tipo=C, t="Lo que pasa antes de que llegue a tu mesa", src="car:carrusel-3", drive=["1Xq9OQmDgMa5728uYr4G-6mJjeNmxg5DR","1TUPN_NGwFV0g50l1E6un4lcWdt9qJnvz","1neKnWmnkWqnkf6MNov-4EAoZrTjGo_9X","1UmK1lzJdfj-M34pY6a65h_tv2-JyAwYh"], hora="12:00 PM", meta="Compartir", ref="motek",
 cap=["Lo que pasa antes de que llegue a tu mesa. 🔥", "Parrilla, fuego alto y un equipo que no para."], cta="¿Conoces a alguien que trabaja en cocina? Mándaselo. Ese aplauso es pa’ esa persona. 👏",
 tags="#BarracudaGastrobar #DetrásDeCámaras #Aguadilla #PuertoRico",
 why="La gente que trabaja en cocina lo comparte porque se ve reflejada.", nota="Pídele el visto bueno a quien sale en las fotos.")
add(d="2027-01-13", tipo=R, t="Así se hace nuestro pulpo", src="reel:pulpo", hora="12:00 PM", meta="Comentar", ref="motek",
 cap=["Así se hace nuestro pulpo. 🐙", "Con calma, que lo bueno no se apura."], cta="Etiqueta a quien dice «eso no me gusta»… sin haberlo probado. 😂",
 tags="#BarracudaGastrobar #Pulpo #Aguadilla #Mariscos",
 why="Enseña el proceso real y toca una pelea que hay en todas las familias.", nota="Los primeros 4 segundos no tienen sonido: ponle tu voz o una canción desde Instagram.")
add(d="2027-01-14", tipo=R, t="Niuyorrican Sour", src="reel:Niuyorrican-Sour", hora="6:00 PM", meta="Compartir", ref="gaby",
 cap=["¿Vino tinto… en espuma? 🍷", "Niuyorrican Sour: bourbon, lima y una nube de vino tinto. Pa’ los de aquí y los de allá. 🇵🇷"], cta="Mándaselo a esa persona que vive afuera y siempre dice «este año voy».",
 tags="#BarracudaGastrobar #Niuyorrican #Cocteles #Aguadilla",
 why="El nombre conecta con la gente que vive fuera de la isla. Todos tenemos a alguien allá.", nota="Falta tu voz. Es de alcohol: solo mayores de 18.")
add(d="2027-01-15", tipo=R, t="Así suena un viernes", src="reel:Sonidos-de-la-barra", hora="5:00 PM", meta="Compartir", ref="oyster",
 cap=["Sube el volumen. 🔊", "Así suena un viernes en la barra.", "Enero tiene como 84 días, pero el viernes llegó. 🙌"], cta="Mándaselo a quien necesita un break. Sin decir nada. Esa persona entiende.",
 tags="#BarracudaGastrobar #ViernesPR #Cocteles #Aguadilla",
 why="Los sonidos de la barra atrapan, y mandar el video es una invitación sin escribir nada.", nota="No le pongas música encima: el sonido real es la gracia. Solo mayores de 18.")
