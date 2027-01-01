// Recetario. Cantidades para 4 porciones.
// # id | nombre | momentos (d desayuno, a almuerzo, c cena) | minutos | etiquetas | descripción
// Etiquetas: país (pr, do, mx, co, es, it, us; sin país = otras cocinas), sano, eco económica, nc casi sin cocinar
// > ingrediente cantidad, ...   - paso
import { ING, OMISIBLES } from './ingredientes.js';
const TEXTO = `
# avena | Avena cremosa con fresas | d | 10 | sano eco do pr us | Cremosa, tibia y lista antes de que cuele el café.
> avena 2, leche 4, fresas 1.5, canela 1, miel 2, sal 0.25
- Calienta la leche con la canela y la sal a fuego medio hasta que empiece a humear.
- Añade la avena y cocina 5 minutos, moviendo, hasta que espese.
- Sirve y termina con las fresas picadas y la miel.
# avena-berries | Avena con berries y leche vegetal | d | 10 | sano eco us | Sin lácteos y con mucha fibra.
> avena 2, leche-vegetal 4, berries 1.5, azucar 2, canela 1, sal 0.25
- Calienta la leche vegetal con la canela y la sal.
- Añade la avena y cocina 5 minutos, moviendo.
- Endulza, sirve y termina con los berries.
# batida-tropical | Batida tropical de mango y piña | d | 5 | sano nc pr | Vegana, dulce y con sabor a isla.
> mango 2, pina 1, china 2, guineos 2, leche-coco 1
- Pela el mango y los guineos. Exprime las chinas.
- Licúa todo con una taza de hielo 1 minuto.
- Sirve enseguida.
# revoltillo | Revoltillo con jamón y tostadas | d | 12 | pr eco do | El desayuno de siempre, suave y rendidor.
> huevos 8, jamon 4, queso 0.5, leche 0.25, mantequilla 2, pan 8, sal 0.5, pimienta 0.25
- Bate los huevos con la leche, la sal y la pimienta. Pica el jamón.
- Derrite la mantequilla a fuego medio-bajo y dora el jamón 2 minutos.
- Añade los huevos y mueve despacio hasta que cuajen, unos 4 minutos.
- Incorpora el queso, apaga y sirve sobre el pan tostado.
# tostadas-francesas | Tostadas francesas | d | 20 | us | Doradas por fuera, suaves por dentro.
> pan 8, huevos 3, leche 0.75, canela 1, vainilla 1, mantequilla 2, fresas 1.5, miel 3
- Bate los huevos con la leche, la canela y la vainilla.
- Remoja cada rebanada de pan unos segundos por lado.
- Dora en mantequilla a fuego medio, 3 minutos por lado.
- Sirve con las fresas y un hilo de miel.
# pancakes-guineo | Pancakes de avena y guineo | d | 20 | sano eco us | Sin harina: solo guineo, avena y huevo.
> guineos 4, avena 2, huevos 3, leche 0.5, polvo-hornear 2, canela 1, mantequilla 1, miel 2
- Licúa 3 guineos con la avena, los huevos, la leche, el polvo de hornear y la canela.
- Deja reposar la mezcla 5 minutos para que espese.
- Cocina porciones de un cuarto de taza en sartén con mantequilla, 2 minutos por lado.
- Sirve con el guineo restante en ruedas y miel.
# sandwich-desayuno | Sándwich de huevo, jamón y queso | d | 12 | eco pr us | Para comer en la mesa o de camino al trabajo.
> pan 8, huevos 4, jamon 4, queso-lonjas 4, tomate 1, mantequilla 2
- Tuesta el pan con un poco de mantequilla.
- Fríe los huevos y calienta el jamón en la misma sartén.
- Coloca el queso sobre el huevo caliente para que se derrita.
- Arma los sándwiches con el tomate en ruedas.
# crema-maiz | Crema de maíz de la abuela | d | 15 | pr eco do | Dulce, con canela: sabor de casa.
> harina-maiz 1, leche 4, azucar 4, canela 1, vainilla 1, mantequilla 1, sal 0.25
- Mezcla la harina de maíz con 1 taza de leche fría hasta que no haya grumos.
- Calienta el resto de la leche con la sal, el azúcar y la canela.
- Añade la mezcla de maíz y mueve sin parar unos 8 minutos, hasta que espese.
- Apaga, incorpora la mantequilla y la vainilla, y sirve.
# mallorca | Mallorca con jamón y queso | d | 10 | pr | Como en la panadería, con su azúcar por encima.
> pan-mallorca 4, jamon 8, queso-lonjas 4, huevos 4, mantequilla 2, azucar 1
- Abre las mallorcas y unta mantequilla por dentro.
- Fríe los huevos y calienta el jamón.
- Rellena con jamón, queso y huevo.
- Presiona en la plancha 2 minutos por lado y espolvorea el azúcar.
# tortilla-espanola | Tortilla española | dc | 35 | eco es | Papas y huevo: poco dinero, mucho sabor.
> papas 1.5, huevos 8, cebolla 1, aceite-oliva 5, sal 1
- Pela y corta las papas en láminas finas y la cebolla en tiras.
- Cocínalas en el aceite a fuego medio-bajo 15 minutos, sin dorar. Escurre.
- Bate los huevos con la sal, mezcla con las papas y reposa 5 minutos.
- Cuaja en la sartén 5 minutos, voltea con un plato y cocina 3 minutos más.
# omelette | Omelette con aguacate y tomate | d | 15 | sano us | Proteína y vegetales para arrancar con energía.
> huevos 8, aguacate 1, tomate 2, queso 0.5, mantequilla 1, sal 0.5, pimienta 0.25
- Bate los huevos con sal y pimienta.
- Cuaja un cuarto de la mezcla en sartén con mantequilla, 2 minutos.
- Añade queso, dobla y cocina 1 minuto más. Repite con el resto.
- Sirve con el aguacate y el tomate en lascas.
# frittata | Frittata de espinaca y tomate | dc | 25 | sano it | Todo en una sartén, del fogón a la mesa.
> huevos 8, espinaca 3, tomate 1, cebolla 0.5, queso 0.75, leche 0.25, aceite-oliva 1, sal 0.5
- Sofríe la cebolla en el aceite 3 minutos y añade la espinaca hasta que baje.
- Bate los huevos con la leche, la sal y el queso, y vierte en la sartén.
- Coloca el tomate en ruedas por encima.
- Tapa y cocina a fuego bajo 12 minutos, hasta que cuaje el centro.
# yogur-granola | Parfait de yogur, granola y berries | d | 5 | sano nc us | Cinco minutos, cero fogones.
> yogur 3, granola 1.5, berries 2, miel 2
- Reparte la mitad del yogur en cuatro vasos.
- Añade una capa de granola y otra de berries.
- Repite las capas y termina con la miel.
# batida-frutas | Batida de fresa y guineo | d | 5 | sano nc eco pr us | Desayuno en un vaso.
> guineos 3, fresas 2, leche 3, avena 0.5, miel 1
- Pon todos los ingredientes en la licuadora.
- Licúa 1 minuto, hasta que quede cremosa.
- Sirve bien fría.
# tostada-aguacate | Tostada de aguacate con huevo | d | 12 | sano us | Crujiente, cremosa y completa.
> pan 4, aguacate 2, huevos 4, limon 0.5, aceite-oliva 1, sal 0.5, pimienta 0.25
- Tuesta el pan.
- Maja el aguacate con el limón, la sal y la pimienta.
- Cocina los huevos fritos o escalfados.
- Unta el aguacate y corona cada tostada con un huevo.
# huevos-rancheros | Huevos rancheros | d | 20 | mx | Con habichuelas negras, maíz y salsa.
> tortillas-maiz 8, huevos 8, habichuelas-negras 1, salsa-mexicana 1, maiz 0.5, tomate 1, queso 0.5, aceite 2, cilantro 0.25
- Calienta las habichuelas con el maíz y la mitad de la salsa.
- Dora las tortillas en un poco de aceite, 30 segundos por lado.
- Fríe los huevos.
- Arma: tortilla, habichuelas, huevo, tomate, salsa, queso y cilantro.
# mangu | Mangú con cebolla y queso | d | 30 | eco do | Plátano majado y cebollitas curtidas.
> platanos 4, cebolla 1, vinagre 3, mantequilla 3, queso-pais 6, aceite 1, sal 1
- Hierve los plátanos pelados en agua con sal 20 minutos, hasta que ablanden.
- Mientras, sofríe la cebolla en aceite 3 minutos, añade el vinagre y apaga.
- Maja los plátanos con la mantequilla y un poco del agua de cocción.
- Sirve con la cebolla y el queso dorado en la sartén.
# burrito-desayuno | Burrito de desayuno | d | 20 | mx us | Hazlos el domingo y congela para la semana.
> tortillas 4, huevos 6, papas 0.75, pimiento 1, tomate 1, queso 0.75, aceite 2, adobo 0.5
- Corta la papa en cubos pequeños y dórala con el adobo en aceite, 10 minutos.
- Añade el pimiento y el tomate picados, 3 minutos.
- Incorpora los huevos batidos y mueve hasta que cuajen.
- Rellena las tortillas con la mezcla y el queso, y enrolla.
# arepas | Arepas de maíz con queso | d | 25 | eco co | Masa, plancha y queso derretido.
> masarepa 2, queso 1, mantequilla 2, sal 1
- Mezcla la masarepa con 2½ tazas de agua tibia y la sal. Reposa 5 minutos.
- Forma 8 arepas de media pulgada de grueso.
- Cocina en plancha engrasada a fuego medio, 6 minutos por lado.
- Abre y rellena con el queso y la mantequilla.
# chia | Pudín de chía y coco con guineo | d | 5 | sano nc | Lo dejas hecho de noche y amaneces con el desayuno resuelto.
> chia 8, leche-coco 1, guineos 2, azucar 2, canela 0.5
- Mezcla la chía con la leche de coco, 1 taza de agua, el azúcar y la canela.
- Refrigera al menos 4 horas, mejor toda la noche.
- Sirve con el guineo en ruedas.
# papas-huevo | Papas salteadas con jamón y huevo | d | 25 | eco us | Una sartén, desayuno completo.
> papas 1.5, jamon 6, cebolla 1, pimiento 1, huevos 4, aceite 3, adobo 0.5
- Corta las papas en cubos pequeños y cocínalas tapadas con aceite 12 minutos.
- Añade la cebolla, el pimiento y el jamón picados, y el adobo. Dora 6 minutos.
- Fríe los huevos aparte.
- Sirve las papas con el huevo encima.
# shakshuka | Shakshuka | dc | 25 | sano eco | Huevos escalfados en salsa de tomate con especias.
> tomate-triturado 1, huevos 6, espinaca 2, cebolla 1, pimiento 1, ajo 3, comino 1, aceite-oliva 2, sal 0.5
- Sofríe la cebolla, el pimiento y el ajo en el aceite 5 minutos.
- Añade el comino, el tomate y la sal. Cocina 8 minutos.
- Incorpora la espinaca, haz huecos y echa un huevo en cada uno.
- Tapa y cocina 6 minutos, hasta que cuajen las claras.
# tostada-mani | Tostada de maní y guineo | d | 5 | nc eco us | Dulce, saladita y lista en cinco minutos.
> pan 8, mani 8, guineos 2, canela 0.5
- Tuesta el pan.
- Unta la mantequilla de maní.
- Coloca el guineo en ruedas y espolvorea la canela.
# quesadilla-huevo | Quesadilla de huevo y chorizo | d | 15 | mx | Crujiente y con mucho queso.
> tortillas 4, huevos 5, chorizo 4, queso 1, tomate 1, aceite 1
- Dora el chorizo picado 3 minutos.
- Añade los huevos batidos y cuájalos.
- Rellena media tortilla con la mezcla, el queso y el tomate, y dobla.
- Dora 2 minutos por lado.
# bowl-frutas | Bowl de frutas con yogur | d | 5 | sano nc us | Fresco y ligero, con la fruta que haya.
> guineos 2, fresas 1.5, manzana 1, yogur 2, miel 1
- Lava y pica las frutas.
- Reparte el yogur en cuatro platos hondos.
- Coloca las frutas por encima y termina con la miel.
# muffins-guineo | Muffins de avena y guineo | d | 35 | eco us | Aprovecha los guineos que se están pasando.
> guineos 3, avena 1.5, harina 1, huevos 2, leche 0.5, aceite 4, azucar 5, polvo-hornear 2, canela 1
- Precalienta el horno a 375 °F y engrasa un molde de 12 muffins.
- Maja los guineos y mezcla con huevos, leche, aceite y azúcar.
- Añade la avena, la harina, el polvo de hornear y la canela sin batir de más.
- Hornea 18 a 20 minutos.
# arroz-habichuelas | Arroz con habichuelas guisadas | ac | 40 | pr eco sano do | El plato de la casa, con papa y calabaza.
> arroz 2, habichuelas 2, calabaza 0.5, papas 0.5, sofrito 3, salsa-tomate 1, sazon 1, aceitunas 2, aceite 3, sal 1.5
- Calienta 1 cucharada de aceite, añade el arroz lavado, 3 tazas de agua y 1 cdta de sal. Cuando seque, tapa y cocina a fuego bajo 20 minutos.
- En otra olla sofríe el sofrito en el aceite restante 3 minutos.
- Añade la salsa, el sazón, las aceitunas, las habichuelas con su líquido, la papa, la calabaza y 1 taza de agua.
- Cocina 20 minutos a fuego medio, hasta que espese, y sirve con el arroz.
# bistec-encebollado | Bistec encebollado con tostones | ac | 35 | pr | Mucha cebolla y ese toque de vinagre.
> bistec 1.5, cebolla 2, ajo 4, vinagre 4, aceite 8, adobo 1, oregano 1, platanos 3, sal 0.5
- Adoba el bistec con ajo, adobo, orégano y vinagre. Reposa 10 minutos.
- Dora la carne en 2 cucharadas de aceite, 2 minutos por lado. Reserva.
- Cocina la cebolla en ruedas en la misma sartén 5 minutos, devuelve la carne con ¼ taza de agua y tapa 8 minutos.
- Fríe los plátanos en trozos, aplástalos y fríelos otra vez hasta dorar.
- Sirve el bistec bajo la cebolla con los tostones y sal.
# pollo-guisado | Pollo guisado con papas | ac | 50 | pr eco do | Salsa espesa para bañar el arroz.
> pollo 2.5, papas 1, zanahoria 2, sofrito 4, salsa-tomate 1, sazon 1, aceitunas 2, adobo 1, aceite 2, arroz 2
- Adoba el pollo y dóralo en el aceite, 4 minutos por lado.
- Añade el sofrito, la salsa, el sazón y las aceitunas. Cocina 3 minutos.
- Echa 1½ taza de agua, las papas y la zanahoria en trozos.
- Tapa y cocina 30 minutos, hasta que el pollo llegue a 165 °F.
- Mientras, prepara el arroz blanco y sirve juntos.
# chuletas | Chuletas fritas con arroz | ac | 30 | pr | Bien adobadas y doraditas.
> chuletas 2, adobo 1, ajo 3, limon 1, harina 0.5, aceite 6, arroz 2, habichuelas-tiernas 2, sal 1
- Adoba las chuletas con ajo, adobo y limón. Reposa 10 minutos.
- Pon a hacer el arroz blanco con la sal.
- Pasa las chuletas por harina y fríelas 4 minutos por lado, hasta 145 °F. Reposa 3 minutos.
- Saltea las habichuelas tiernas 4 minutos y sirve.
# mamposteao | Arroz mamposteao | ac | 25 | pr eco | El segundo aire del arroz con habichuelas.
> arroz 1.5, habichuelas 1, tocineta 4, cebolla 0.5, pimiento 1, sofrito 2, ajo 2, sazon 0.5, cilantro 0.25, aceite 1
- Cocina el arroz, o usa 4 tazas del que sobró.
- Dora la tocineta picada. Añade cebolla, pimiento, ajo y sofrito, 4 minutos.
- Incorpora las habichuelas con un poco de su líquido y el sazón.
- Añade el arroz y mezcla a fuego alto 5 minutos. Termina con cilantro.
# mofongo-pollo | Mofongo con pollo criollo | ac | 45 | pr | Plátano, ajo y salsita criolla.
> platanos 5, ajo 6, pechuga 1.25, sofrito 3, salsa-tomate 1, pimiento 1, aceite 8, caldo-pollo 1, adobo 1, aceite-oliva 2
- Dora el pollo en cubos con adobo 6 minutos. Añade sofrito, pimiento, salsa y ½ taza de caldo; cocina 12 minutos.
- Corta los plátanos en ruedas de 1 pulgada y fríelos a fuego medio 10 minutos, sin tostar.
- Maja el ajo con el aceite de oliva en el pilón.
- Maja los plátanos con el ajo y el resto del caldo, dales forma y sirve con el pollo encima.
# mofongo-camarones | Mofongo relleno de camarones | ac | 45 | pr | Para darse un gusto sin salir de casa.
> platanos 5, ajo 7, camarones 1.25, salsa-tomate 1, sofrito 3, pimiento 1, aceite 8, aceite-oliva 2, sal 1, cilantro 0.25
- Fríe los plátanos en ruedas a fuego medio 10 minutos.
- Májalos con ajo, aceite de oliva y sal, y forma cuatro canastas.
- Sofríe sofrito y pimiento, añade la salsa y ½ taza de agua, 8 minutos.
- Cocina los camarones en la salsa 4 minutos, hasta que estén rosados.
- Rellena el mofongo y termina con cilantro.
# pastelon | Pastelón de plátano maduro | ac | 60 | pr do | Dulce y salado en capas. Rinde para mañana.
> maduros 5, carne-molida 1, sofrito 3, salsa-tomate 1, aceitunas 2, sazon 1, huevos 3, queso 1.5, aceite 5
- Corta los maduros en lascas largas y dóralos en aceite.
- Dora la carne, añade sofrito, salsa, sazón y aceitunas, y cocina 12 minutos.
- Engrasa un molde: capa de maduros, carne, queso y otra de maduros.
- Vierte los huevos batidos y cubre con queso.
- Hornea a 350 °F por 30 minutos y reposa 10 antes de cortar.
# pescado-viandas | Pescado con viandas | ac | 40 | pr sano | Ligero, de playa, con aceite de oliva y limón.
> pescado 1.5, yuca 1, batata 1, platanos 2, limon 2, ajo 4, aceite-oliva 4, cebolla 1, lechuga 0.5, sal 1.5
- Hierve la yuca, la batata y los plátanos en agua con sal, 25 minutos.
- Adoba el pescado con ajo, limón y sal.
- Cocínalo en 2 cucharadas de aceite, 4 minutos por lado, hasta que se desmenuce.
- Calienta el aceite restante con la cebolla y baña las viandas.
- Sirve con lechuga y limón.
# carne-molida-papas | Carne molida con papas | ac | 30 | pr eco | Rápida, rendidora y a todos les gusta.
> carne-molida 1.25, papas 1, zanahoria 2, sofrito 3, salsa-tomate 1, sazon 1, aceitunas 3, pimiento 1, aceite 1, arroz 2
- Pon a hacer el arroz blanco.
- Dora la carne en el aceite 6 minutos y escurre el exceso de grasa.
- Añade sofrito, pimiento, salsa, sazón y aceitunas.
- Incorpora papas y zanahoria en cubos pequeños y 1 taza de agua.
- Tapa y cocina 15 minutos, hasta que la papa ablande.
# arroz-con-pollo | Arroz con pollo | ac | 55 | pr eco do co | Todo en un caldero. Domingo cualquier día.
> pollo 2, arroz 2.5, sofrito 4, salsa-tomate 1, sazon 2, aceitunas 3, guisantes 1, pimiento 1, adobo 1, aceite 2
- Adoba el pollo y dóralo en el caldero, 4 minutos por lado.
- Añade sofrito, pimiento, salsa, sazón y aceitunas, 3 minutos.
- Echa el arroz y 3½ tazas de agua. Hierve destapado hasta que seque.
- Mueve una vez, tapa y cocina a fuego bajo 25 minutos.
- Añade los guisantes los últimos 5 minutos.
# arroz-gandules | Arroz con gandules y pernil | ac | 180 | pr | Sabor a fiesta: el pernil se hace solo en el horno.
> pernil 3, arroz 2.5, gandules 1, sofrito 4, salsa-tomate 1, sazon 1, ajo 8, adobo 2, oregano 1, vinagre 2, aceitunas 2, aceite 3
- Haz cortes al pernil y adóbalo con ajo, adobo, orégano, vinagre y 1 cucharada de aceite.
- Hornéalo tapado a 325 °F por 2 horas y destapado 40 minutos más, hasta 190 °F para que se deshaga.
- Sofríe el sofrito en 2 cucharadas de aceite; añade salsa, sazón, aceitunas y gandules con su líquido.
- Añade el arroz y 3 tazas de agua. Cuando seque, tapa y cocina 25 minutos a fuego bajo.
- Desmenuza el pernil y sirve.
# carne-guisada | Carne guisada con vegetales | ac | 90 | pr do | Se cocina lento y sin que la vigiles.
> carne-guisar 1.5, papas 1, zanahoria 3, sofrito 4, salsa-tomate 1, sazon 1, aceitunas 2, adobo 1, aceite 2, pan-criollo 0.5
- Adoba la carne y dórala en el aceite por tandas.
- Añade sofrito, salsa, sazón y aceitunas, 3 minutos.
- Cubre con 3 tazas de agua, tapa y cocina a fuego bajo 55 minutos.
- Añade papas y zanahorias, 20 minutos más, hasta que espese.
- Sirve con pan.
# asopao | Asopao de pollo | ac | 45 | pr eco do | Abrazo en plato hondo para días de lluvia.
> pollo 1.75, arroz 1, sofrito 4, salsa-tomate 1, caldo-pollo 4, guisantes 0.75, aceitunas 2, cilantro 0.5, adobo 1, aceite 1
- Adoba el pollo y dóralo en el aceite.
- Añade sofrito y salsa, 3 minutos.
- Echa el caldo y 3 tazas de agua. Cocina tapado 20 minutos.
- Añade el arroz y las aceitunas, 18 minutos, moviendo de vez en cuando.
- Incorpora guisantes y cilantro, y sirve enseguida.
# sancocho | Sancocho | ac | 90 | pr do co | Viandas, carne y maíz. Una olla para dos días.
> carne-guisar 1.25, yuca 0.75, yautia 0.5, calabaza 0.75, platanos 1, mazorca 2, sofrito 4, salsa-tomate 1, cilantro 0.5, adobo 1, aceite 1
- Adoba y dora la carne en el aceite.
- Añade el sofrito, la salsa y 8 tazas de agua. Cocina 40 minutos.
- Añade yuca, yautía, plátano y mazorca en trozos, 20 minutos.
- Añade la calabaza y cocina 15 minutos más, hasta que espese el caldo.
- Termina con cilantro.
# serenata | Serenata de bacalao | ac | 40 | pr sano | Ensalada criolla fresca con papa, huevo y aguacate.
> bacalao 1, papas 1, huevos 3, tomate 2, cebolla 1, aguacate 1, lechuga 0.5, aceite-oliva 5, vinagre 2
- Desala el bacalao: hiérvelo 15 minutos, bota el agua y repite.
- Hierve las papas en cubos y los huevos 12 minutos.
- Desmenuza el bacalao y quítale las espinas.
- Mezcla con papas, tomate, cebolla y huevo; aliña con aceite y vinagre.
- Sirve sobre lechuga con el aguacate.
# arroz-salchichas | Arroz con salchichas | ac | 35 | pr eco | El salvavidas de cuando queda poco en la alacena.
> arroz 2, salchichas 2, sofrito 3, salsa-tomate 1, sazon 1, maiz 1, aceitunas 2, aceite 2
- Sofríe el sofrito en el aceite 2 minutos y añade las salchichas en trozos.
- Añade salsa, sazón, aceitunas y maíz escurrido.
- Echa el arroz y 2¾ tazas de agua. Hierve hasta que seque.
- Mueve, tapa y cocina a fuego bajo 20 minutos.
# canoas | Canoas de plátano maduro | ac | 45 | pr | Maduros rellenos de carne con queso derretido.
> maduros 4, carne-molida 0.75, sofrito 2, salsa-tomate 1, aceitunas 2, queso 1, aceite 2, adobo 0.5
- Hornea los maduros pelados y untados con aceite a 400 °F por 25 minutos.
- Dora la carne con el adobo; añade sofrito, salsa y aceitunas, 10 minutos.
- Abre los plátanos a lo largo y rellénalos.
- Cubre con queso y hornea 6 minutos más.
# pollo-horno | Pollo al horno con papas | ac | 60 | eco us | Una bandeja y el horno hace el trabajo.
> pollo 3, papas 1.5, ajo 5, limon 1, adobo 1, oregano 1, aceite-oliva 3, cebolla 1
- Precalienta el horno a 425 °F.
- Mezcla el pollo, las papas en trozos y la cebolla con ajo, limón, adobo, orégano y aceite.
- Acomoda en una bandeja con la piel del pollo hacia arriba.
- Hornea 45 minutos, hasta que el pollo llegue a 165 °F.
# corned-beef | Corned beef con papas y huevo | ac | 25 | pr eco | De lata, pero con cariño.
> corned-beef 1, papas 1, cebolla 1, pimiento 1, sofrito 2, huevos 4, aceite 3, cilantro 0.25
- Dora las papas en cubos pequeños en el aceite, 12 minutos.
- Añade cebolla, pimiento y sofrito, 4 minutos.
- Incorpora el corned beef y desmenúzalo hasta que se dore.
- Fríe los huevos, colócalos encima y termina con cilantro.
# camarones-ajillo | Camarones al ajillo | ac | 25 | pr es | Ajo, mantequilla y listo.
> camarones 1.5, ajo 8, mantequilla 3, aceite-oliva 2, limon 1, cilantro 0.25, arroz 2, sal 1
- Pon a hacer el arroz blanco.
- Calienta la mantequilla y el aceite y cocina el ajo picado 1 minuto, sin quemar.
- Añade los camarones con sal, 2 minutos por lado.
- Termina con limón y cilantro, y sirve con el arroz.
# tostones-pollo | Pollo frito con tostones | ac | 45 | pr do | Crujiente por partida doble.
> pollo 2.5, platanos 3, adobo 1, ajo 3, harina 1, aceite 12, limon 1, mayonesa 3, ketchup 2
- Adoba el pollo con ajo, adobo y limón. Reposa 10 minutos.
- Pásalo por harina y fríelo a 350 °F unos 14 minutos, hasta 165 °F por dentro.
- Fríe los plátanos en trozos, aplástalos y vuelve a freír.
- Mezcla mayonesa y ketchup para la salsa.
# chillo-frito | Chillo frito con tostones | ac | 40 | pr do | Como en el kiosko, frente al mar.
> chillo 2, platanos 3, ajo 5, limon 2, adobo 1, harina 0.5, aceite 14, lechuga 0.5, tomate 1
- Haz cortes al pescado y adóbalo con ajo, adobo y limón.
- Seca, pasa por harina y fríe en aceite caliente 6 minutos por lado.
- Fríe los plátanos, aplástalos y vuelve a freír hasta dorar.
- Sirve con lechuga, tomate y limón.
# yuca-cerdo | Masitas de cerdo con yuca al mojo | ac | 50 | pr | Yuca suave bañada en mojo de ajo.
> cerdo 1.5, yuca 2, ajo 7, limon 2, cebolla 1, aceite-oliva 4, aceite 3, adobo 1, oregano 1, sal 1
- Adoba el cerdo con adobo, orégano, ajo y 1 limón.
- Hierve la yuca en agua con sal 25 minutos.
- Dora el cerdo en el aceite 12 a 15 minutos, hasta 145 °F.
- Calienta el aceite de oliva con ajo y cebolla 3 minutos, y añade limón.
- Baña la yuca con el mojo y sirve.
# sopa-pollo-fideos | Sopa de pollo con fideos | ac | 40 | pr sano eco | Lo cura todo.
> pechuga 1, fideos 6, zanahoria 3, papas 0.5, ajo 3, cilantro 0.5, caldo-pollo 4, sofrito 2, sal 1
- Sofríe el ajo y el sofrito 2 minutos.
- Añade caldo, 3 tazas de agua, pollo, papas y zanahorias. Cocina 20 minutos.
- Saca el pollo, desmenúzalo y devuélvelo.
- Añade los fideos, 7 minutos, y termina con cilantro.
# garbanzos-guisados | Garbanzos guisados con chorizo | ac | 30 | pr eco es | Cucharón, pan y silencio en la mesa.
> garbanzos 2, chorizo 6, papas 0.5, calabaza 0.5, sofrito 3, salsa-tomate 1, sazon 1, pan-criollo 0.5
- Dora el chorizo en ruedas 3 minutos.
- Añade sofrito, salsa y sazón, 3 minutos.
- Incorpora garbanzos con su líquido, papa, calabaza y 1 taza de agua.
- Cocina 20 minutos y sirve con pan.
# bandeja-criolla | Arroz, habichuelas, huevo y maduros | ac | 35 | pr eco | Económico y completo.
> arroz 2, habichuelas 2, huevos 4, maduros 3, aguacate 1, sofrito 3, salsa-tomate 1, aceite 5, sal 1
- Pon a hacer el arroz blanco con la sal.
- Sofríe el sofrito, añade salsa y habichuelas con su líquido, 15 minutos.
- Fríe los maduros en lascas, 2 minutos por lado.
- Fríe los huevos y sirve todo con el aguacate.
# pernil-papas | Pernil asado con ensalada de papas | ac | 180 | pr | Cocina una vez y come dos.
> pernil 3, papas 2, ajo 8, adobo 2, oregano 1, vinagre 3, huevos 3, mayonesa 5, cebolla 0.5, lechuga 0.5
- Adoba el pernil con ajo, adobo, orégano y vinagre; mejor desde la noche antes.
- Hornéalo tapado a 325 °F por 2 horas y destapado 40 minutos más, hasta 190 °F.
- Hierve las papas en cubos y los huevos 12 minutos. Enfría.
- Mezcla papas, huevo, cebolla y mayonesa.
- Corta el pernil y sirve con lechuga.
# salmon-esparragos | Salmón al horno con espárragos | ac | 30 | sano us | Elegante, sano y en una sola bandeja.
> salmon 1.5, esparragos 1, papas 1, limon 1, ajo 3, aceite-oliva 3, sal 1, pimienta 0.5
- Hornea las papas en cubos pequeños con 1 cucharada de aceite a 425 °F por 15 minutos.
- Añade a la bandeja el salmón y los espárragos con ajo, sal, pimienta y aceite.
- Hornea 12 minutos, hasta que el salmón llegue a 145 °F.
- Termina con limón.
# ensalada-cesar | Ensalada César con pollo | ac | 20 | sano us | Fresca y con proteína.
> pechuga 1.25, lechuga 2, aderezo-cesar 8, parmesano 0.5, pan 3, aceite-oliva 2, adobo 0.5
- Sazona el pollo con adobo y cocínalo 6 minutos por lado, hasta 165 °F.
- Tuesta el pan en cubos con el aceite.
- Mezcla la lechuga con el aderezo y el parmesano.
- Corta el pollo y sírvelo encima con los crutones.
# tacos-carne | Tacos de carne | ac | 20 | mx | Noche de tacos: cada cual arma el suyo.
> carne-molida 1.25, tortillas-maiz 12, tomate 2, lechuga 0.5, queso 1, aguacate 1, comino 1, adobo 1, salsa-mexicana 0.5
- Dora la carne con comino y adobo, 8 minutos, hasta 160 °F.
- Calienta las tortillas en sartén seca.
- Pica la lechuga, el tomate y el aguacate.
- Lleva todo a la mesa y arma los tacos con queso y salsa.
# bolonesa | Espagueti a la boloñesa | ac | 35 | eco it | Clásico que nunca falla.
> pasta 1, carne-molida 1, salsa-pasta 3, cebolla 1, ajo 3, zanahoria 1, aceite-oliva 1, parmesano 0.25, sal 1
- Sofríe la cebolla, el ajo y la zanahoria rallada 4 minutos.
- Añade la carne y dórala 6 minutos.
- Incorpora la salsa y cocina 15 minutos a fuego bajo.
- Hierve la pasta en agua con sal, escurre, mezcla y sirve con parmesano.
# pasta-marinara | Espagueti con tomate y albahaca | ac | 20 | eco it | Cuando no hay ganas ni presupuesto.
> pasta 1, salsa-pasta 2.5, tomate 2, ajo 4, albahaca 0.5, aceite-oliva 3, parmesano 0.5, sal 1
- Hierve la pasta en agua con sal. Guarda ½ taza del agua.
- Dora el ajo en el aceite 1 minuto y añade el tomate en cubos, 4 minutos.
- Añade la salsa y cocina 5 minutos.
- Mezcla con la pasta y un poco del agua. Termina con albahaca y parmesano.
# alfredo-brocoli | Fettuccine Alfredo con brócoli | ac | 25 | it | Cremoso y con su vegetal incluido.
> pasta 1, crema 1, parmesano 1, mantequilla 3, brocoli 3, ajo 3, sal 1, pimienta 0.25
- Hierve la pasta en agua con sal y añade el brócoli los últimos 3 minutos. Escurre.
- Derrite la mantequilla con el ajo 1 minuto.
- Añade la crema y cocina a fuego bajo 4 minutos.
- Apaga, incorpora el parmesano y mezcla con la pasta.
# curry-garbanzos | Curry de garbanzos y papa | ac | 30 | sano eco | Vegano, especiado y muy barato.
> garbanzos 2, papas 1, leche-coco 1, cebolla 1, ajo 3, curry 2, tomate 2, cilantro 0.5, arroz 2, aceite 2, sal 1
- Pon a hacer el arroz blanco.
- Sofríe cebolla y ajo 4 minutos; añade el curry 1 minuto.
- Añade tomate, papa en cubos, garbanzos escurridos y la leche de coco.
- Cocina tapado 18 minutos, ajusta la sal y termina con cilantro.
# salteado-pollo | Salteado de pollo y vegetales | ac | 20 | sano | Colorido y más rápido que pedir delivery.
> pechuga 1.25, espinaca 2, zanahoria 2, pimiento 1, brocoli 2, soya 4, ajo 3, maicena 1, aceite 2, arroz 1.5
- Pon a hacer el arroz.
- Mezcla la soya con la maicena y ¼ taza de agua.
- Saltea el pollo en tiras a fuego alto 6 minutos y reserva.
- Saltea ajo, zanahoria, pimiento y brócoli 4 minutos.
- Devuelve el pollo con la espinaca y la salsa, 2 minutos.
# arroz-frito | Arroz frito con pollo y piña | ac | 25 | eco | El mejor destino del arroz de ayer.
> arroz 1.5, pechuga 0.75, huevos 2, guisantes 1.5, pina 1, soya 4, cebolla 0.5, ajo 2, aceite 3
- Cocina el arroz y enfríalo, o usa 4 tazas del que sobró.
- Dora el pollo en cubos 6 minutos y reserva.
- Revuelve los huevos y reserva.
- Saltea cebolla, ajo y guisantes 3 minutos; añade arroz, soya, piña, pollo y huevo, 4 minutos.
# chili | Chili con carne y queso | ac | 40 | eco us | Rinde, se congela y sabe mejor al otro día.
> carne-molida 1, habichuelas 2, tomate-triturado 1, cebolla 1, pimiento 1, ajo 3, comino 2, queso 0.5, aceite 1, sal 1
- Dora la carne en el aceite 6 minutos.
- Añade cebolla, pimiento, ajo y comino, 4 minutos.
- Incorpora tomate, habichuelas escurridas, sal y 1 taza de agua.
- Cocina 25 minutos a fuego bajo y sirve con queso.
# lentejas | Sopa de lentejas | ac | 40 | sano eco es | Hierro, fibra y casi ningún gasto.
> lentejas 1.5, zanahoria 2, papas 0.5, cebolla 1, ajo 3, tomate-triturado 0.5, comino 1, caldo-vegetal 4, aceite-oliva 2, sal 1
- Sofríe cebolla, ajo y zanahoria en el aceite 5 minutos.
- Añade comino, tomate y lentejas lavadas.
- Echa el caldo y 2 tazas de agua. Cocina 20 minutos.
- Añade la papa en cubos, 12 minutos más, y ajusta la sal.
# quesadillas-pollo | Quesadillas de pollo | ac | 15 | eco mx | Con pollo asado del supermercado salen en 15 minutos.
> tortillas 6, pollo-asado 0.5, queso 2, pimiento 1, salsa-mexicana 0.75, aguacate 1, aceite 1
- Desmenuza el pollo y pica el pimiento.
- Rellena media tortilla con pollo, queso y pimiento, y dobla.
- Dora en sartén con un poco de aceite, 2 minutos por lado.
- Corta y sirve con salsa y aguacate.
# hamburguesas | Hamburguesas caseras | ac | 25 | us | Mejores que las de la calle.
> carne-molida 1.25, pan-hamburguesa 4, queso-lonjas 4, lechuga 0.25, tomate 1, cebolla 0.5, ketchup 4, mostaza 2, adobo 1, papas 1.5, aceite 3
- Hornea las papas en bastones con aceite a 425 °F por 25 minutos.
- Sazona la carne con adobo y forma 4 hamburguesas.
- Cocínalas 4 minutos por lado, hasta 160 °F, y derrite el queso encima.
- Arma con lechuga, tomate, cebolla, ketchup y mostaza.
# pizza | Pizza casera de jamón y aceitunas | ac | 25 | it | Viernes resuelto.
> masa-pizza 1, salsa-pasta 0.75, mozzarella 2, jamon 5, aceitunas 4, oregano 1, aceite-oliva 1
- Precalienta el horno a 475 °F.
- Estira la masa en una bandeja aceitada.
- Cubre con salsa, queso, jamón y aceitunas.
- Hornea 13 minutos, hasta que dore, y termina con orégano.
# sopa-vegetales | Minestrone de vegetales | ac | 35 | sano eco it | Para vaciar la gaveta de los vegetales.
> habichuelas 1, zanahoria 2, papas 0.5, calabacin 1, repollo 1, cebolla 1, ajo 3, tomate-triturado 0.5, caldo-vegetal 4, macarrones 0.25, aceite-oliva 2, sal 1
- Sofríe cebolla, ajo y zanahoria 5 minutos.
- Añade papa, repollo, tomate, caldo y 2 tazas de agua. Cocina 12 minutos.
- Añade calabacín, habichuelas y pasta, 10 minutos más.
- Ajusta la sal y sirve.
# bowl-quinoa | Bowl de quinoa y aguacate | ac | 25 | sano | Fresco, vegano y saciante.
> quinoa 1.5, habichuelas-negras 1, aguacate 2, tomate 2, maiz 1, lechuga 0.5, limon 2, aceite-oliva 3, cilantro 0.5, sal 1
- Lava la quinoa y cocínala tapada con 3 tazas de agua y sal, 15 minutos.
- Escurre las habichuelas y el maíz.
- Mezcla limón, aceite y sal para el aderezo.
- Arma los bowls y termina con aguacate y cilantro.
# ensalada-atun | Ensalada verde con atún | ac | 10 | sano nc eco es | Abrir, mezclar y comer.
> atun 3, lechuga 1.5, tomate 2, pepino 1, cebolla 0.25, limon 1, aceite-oliva 3, sal 0.5
- Lava y trocea la lechuga.
- Pica tomate, pepino y cebolla.
- Escurre el atún y repártelo por encima.
- Aliña con limón, aceite y sal.
# wrap-pollo | Wrap de pollo y vegetales | ac | 10 | sano nc us | Con pollo asado ya hecho.
> tortillas 4, pollo-asado 0.5, lechuga 0.5, tomate 1, zanahoria 1, queso 0.5, mayonesa 3, limon 0.5
- Desmenuza el pollo y mezcla con mayonesa y limón.
- Pica la lechuga y el tomate, y ralla la zanahoria.
- Reparte todo sobre las tortillas con el queso.
- Enrolla apretado y corta a la mitad.
# lasagna | Lasaña de carne | ac | 70 | it | Hazla un día y come dos.
> lasagna 9, carne-molida 1, salsa-pasta 3, ricotta 2, mozzarella 2, parmesano 0.25, huevos 1, cebolla 1, ajo 3, aceite-oliva 1
- Dora la carne con cebolla y ajo; añade la salsa, 10 minutos.
- Hierve las láminas según el paquete.
- Mezcla la ricotta con el huevo.
- Arma capas de salsa, pasta, ricotta y mozzarella.
- Hornea tapada a 375 °F por 30 minutos y destapada 15 más.
# tacos-pescado | Tacos de pescado | ac | 25 | sano mx | Con repollo crujiente y limón.
> pescado 1.25, tortillas-maiz 12, repollo 2, limon 2, cilantro 0.5, mayonesa 3, comino 1, adobo 1, aceite 2
- Sazona el pescado con comino y adobo.
- Cocínalo en el aceite 4 minutos por lado.
- Mezcla repollo, limón, cilantro y mayonesa.
- Arma los tacos en tortillas calientes.
# pollo-limon | Pechuga al limón con brócoli | ac | 25 | sano us | Ligera pero con sabor.
> pechuga 1.5, brocoli 4, habichuelas-tiernas 1.5, limon 2, ajo 4, aceite-oliva 3, oregano 1, sal 1
- Sazona las pechugas con ajo, orégano, sal y la ralladura de 1 limón.
- Cocínalas en el aceite 6 minutos por lado, hasta 165 °F.
- Cocina el brócoli y las habichuelas tiernas al vapor 5 minutos.
- Exprime limón sobre todo y sirve.
# pimientos-rellenos | Pimientos rellenos | ac | 50 | sano us | Arroz, carne y vegetales en su propio envase.
> pimiento 4, pavo-molido 1, arroz 0.75, sofrito 2, salsa-tomate 1, queso 0.5, cebolla 0.5, adobo 1, aceite 1
- Cocina el arroz. Precalienta el horno a 375 °F.
- Dora el pavo con cebolla, sofrito y adobo, 8 minutos.
- Mezcla con el arroz y la salsa.
- Rellena los pimientos, hornéalos tapados 25 minutos y destapados con queso 8 más.
# crema-calabaza | Crema de calabaza | ac | 30 | sano eco co us | Sedosa, ligera y reconfortante.
> calabaza 2, cebolla 1, ajo 3, leche-coco 1, caldo-vegetal 3, aceite-oliva 2, sal 1, pan-criollo 0.5
- Sofríe cebolla y ajo 4 minutos.
- Añade calabaza en cubos y caldo. Cocina 18 minutos.
- Licúa con la leche de coco hasta que quede sedosa.
- Ajusta la sal y sirve con pan tostado.
# fajitas | Fajitas de pollo | ac | 25 | sano mx us | Pimientos, cebolla y pollo al sartén.
> pechuga 1.25, pimiento 3, cebolla 1, tortillas 8, limon 1, comino 1, adobo 1, aceite 2, salsa-mexicana 0.5
- Corta pollo, pimientos y cebolla en tiras.
- Dora el pollo con comino y adobo, 7 minutos, y reserva.
- Saltea los vegetales a fuego alto 5 minutos.
- Junta todo con limón y sirve en tortillas calientes con salsa.
# macarrones-queso | Macarrones con queso al horno | ac | 45 | eco us | El favorito de los chicos de la casa.
> macarrones 1, queso 3, leche 2.5, mantequilla 3, harina 0.25, empanizador 0.5, sal 1, pimienta 0.25
- Hierve la pasta 2 minutos menos de lo que dice el paquete.
- Derrite la mantequilla, añade la harina 1 minuto y la leche poco a poco hasta espesar.
- Apaga e incorpora el queso, la sal y la pimienta.
- Mezcla con la pasta, cubre con pan rallado y hornea a 375 °F por 25 minutos.
# ensalada-griega | Ensalada griega con hummus | ac | 10 | sano nc | Mediterránea, sin prender la estufa.
> lechuga 1, tomate 3, pepino 2, feta 1, aceitunas 5, cebolla 0.25, aceite-oliva 4, vinagre 2, oregano 1, hummus 1, pan-criollo 0.5
- Pica tomate, pepino, cebolla y lechuga.
- Mezcla aceite, vinagre y orégano.
- Junta todo con las aceitunas y el feta.
- Sirve con hummus y pan.
# sandwich-club | Sándwich club de pavo | ac | 12 | nc us | Tres pisos, cero complicaciones.
> pan 12, pavo 8, tocineta 6, queso-lonjas 4, lechuga 0.25, tomate 2, mayonesa 4
- Cocina la tocineta en el microondas entre papel toalla, 5 minutos.
- Tuesta el pan y unta mayonesa.
- Arma: pan, pavo, queso, pan, tocineta, lechuga, tomate y pan.
- Corta en triángulos.
# ensalada-garbanzos | Ensalada de garbanzos y feta | ac | 10 | sano nc eco | De lata a plato en diez minutos.
> garbanzos 2, espinaca 3, feta 0.75, tomate 2, pepino 1, limon 1, aceite-oliva 3, sal 0.5
- Escurre y lava los garbanzos.
- Pica el tomate y el pepino.
- Mezcla todo con la espinaca y el feta.
- Aliña con limón, aceite y sal.
# caprese | Sándwich caprese | ac | 8 | nc it | Tomate, mozzarella y albahaca.
> pan-criollo 1, mozzarella 1.5, tomate 3, albahaca 0.5, aceite-oliva 3, vinagre 1, sal 0.5
- Abre el pan y rocía con aceite y vinagre.
- Coloca el tomate en ruedas con sal.
- Añade la mozzarella y la albahaca.
- Corta en cuatro y sirve.
# sopa-tomate | Sopa de tomate con sándwich de queso | ac | 25 | eco us | Comida de consuelo por poquito.
> tomate-triturado 1, cebolla 1, ajo 3, crema 0.5, caldo-vegetal 2, pan 8, queso-lonjas 8, mantequilla 4, sal 1
- Sofríe cebolla y ajo en 1 cucharada de mantequilla 5 minutos.
- Añade tomate, caldo y sal. Cocina 12 minutos.
- Licúa y añade la crema.
- Dora los sándwiches de queso con mantequilla, 3 minutos por lado.
# berenjena | Berenjena a la parmesana | ac | 55 | it | Tan buena que nadie pregunta por la carne.
> berenjena 2, salsa-pasta 3, mozzarella 2, parmesano 0.5, empanizador 1.5, huevos 2, aceite-oliva 4, sal 1
- Corta la berenjena en ruedas, sálala 10 minutos y sécala.
- Pásala por huevo y pan rallado; hornéala con aceite a 425 °F por 20 minutos.
- Arma capas de salsa, berenjena y quesos.
- Hornea a 375 °F por 20 minutos.
# pasta-camarones | Pasta con camarones en salsa roja | ac | 25 | it | Sabor de restaurante en un ratito.
> macarrones 1, camarones 1, salsa-pasta 2.5, ajo 4, cebolla 0.5, aceite-oliva 2, parmesano 0.25, sal 1
- Hierve la pasta en agua con sal.
- Sofríe ajo y cebolla 3 minutos y añade la salsa, 6 minutos.
- Incorpora los camarones, 4 minutos, hasta que estén rosados.
- Mezcla con la pasta y sirve con parmesano.
# albondigas | Albóndigas en salsa | ac | 40 | eco es | Haz el doble y congela la mitad.
> carne-molida 1.25, empanizador 0.5, huevos 1, ajo 3, salsa-pasta 3, cebolla 0.5, adobo 1, aceite 2, arroz 2
- Pon a hacer el arroz blanco.
- Mezcla carne, pan rallado, huevo, ajo, cebolla rallada y adobo. Forma 16 bolitas.
- Dóralas en el aceite 6 minutos.
- Añade la salsa y cocina tapado 15 minutos, hasta 160 °F.
# tofu-salteado | Tofu salteado con vegetales | ac | 25 | sano | Vegano, crujiente y con salsita.
> tofu 14, brocoli 2, habichuelas-tiernas 2, pimiento 1, soya 4, ajo 3, maicena 2, aceite 3, arroz 1.5
- Pon a hacer el arroz.
- Seca el tofu, córtalo en cubos y pásalo por la maicena.
- Dóralo en el aceite 8 minutos y reserva.
- Saltea los vegetales con el ajo 5 minutos, devuelve el tofu y añade la soya.
# burrito-bowl | Burrito bowl con bistec | ac | 30 | mx us | Todo lo del burrito, sin la tortilla.
> bistec 1.25, arroz 1.5, habichuelas-negras 2, tomate 2, aguacate 1, yogur 0.5, limon 1, comino 1, adobo 1, aceite 2
- Pon a hacer el arroz y calienta las habichuelas.
- Sazona el bistec con comino y adobo, y dóralo 3 minutos por lado.
- Córtalo en cubos.
- Arma los bowls y termina con tomate, aguacate, yogur y limón.
# pavo-lechuga | Tacos de lechuga con pavo | ac | 20 | sano | Bajos en carbohidratos y llenos de sabor.
> pavo-molido 1.25, lechuga 1, setas 2, zanahoria 2, soya 3, ajo 3, aceite 1, limon 1
- Dora el pavo en el aceite con el ajo, 7 minutos, hasta 165 °F.
- Añade setas y zanahoria picaditas, 5 minutos.
- Incorpora la soya y cocina 2 minutos.
- Sirve en hojas de lechuga con limón.
# farina | Farina cremosa con canela | d | 10 | pr do eco | Calientita y suave, como la servía abuela.
> farina 0.75, leche 4, azucar 3, canela 1, vainilla 1, mantequilla 1, sal 0.25
- Calienta la leche con la sal, el azúcar y la canela hasta que empiece a humear.
- Echa la farina en forma de lluvia sin dejar de mover para que no haga grumos.
- Cocina a fuego bajo 3 minutos, hasta que espese.
- Apaga, añade la mantequilla y la vainilla, y sirve.
# pan-queso-huevo | Pan sobao con huevo y queso del país | d | 12 | pr do eco | El desayuno de panadería, hecho en casa.
> pan-criollo 1, huevos 6, queso-pais 6, mantequilla 2, sal 0.5, pimienta 0.25
- Corta el pan en cuatro, ábrelo y tuéstalo con la mantequilla.
- Bate los huevos con la sal y la pimienta y cuájalos en la sartén 4 minutos.
- Dora el queso en lascas 1 minuto por lado.
- Rellena el pan y presiónalo un minuto en la plancha.
# tortilla-amarillos | Tortilla de amarillos | d | 25 | pr eco | Dulce y salada: maduros dentro de la tortilla.
> maduros 2, huevos 8, cebolla 0.5, queso 0.5, aceite 3, sal 0.5
- Pela los maduros, córtalos en ruedas y dóralos en el aceite 3 minutos por lado. Escurre.
- Sofríe la cebolla picada 3 minutos.
- Bate los huevos con la sal, une los maduros, la cebolla y el queso.
- Cuaja a fuego bajo 5 minutos, voltea con un plato y cocina 3 minutos más.
# moro | Moro de habichuelas negras | ac | 40 | do eco sano | Arroz y habichuelas en una sola olla.
> arroz 2, habichuelas-negras 2, cebolla 1, pimiento 1, ajo 4, cilantro 0.5, oregano 1, salsa-tomate 0.5, aceite 3, aguacate 1, sal 1.5
- Sofríe la cebolla, el pimiento y el ajo en el aceite 4 minutos.
- Añade la salsa de tomate, el orégano, el cilantro y las habichuelas con su líquido.
- Echa el arroz y 2½ tazas de agua con la sal. Hierve hasta que seque.
- Tapa y cocina a fuego bajo 20 minutos. Sirve con aguacate.
# bandera-do | La bandera dominicana | ac | 55 | do | Arroz blanco, habichuelas guisadas, pollo y ensalada.
> arroz 2, habichuelas 2, pollo 2.5, cebolla 1, pimiento 1, ajo 5, cilantro 0.5, salsa-tomate 1, oregano 1, repollo 2, tomate 1, limon 1, aceite 4, sal 2
- Sazona el pollo con limón, orégano, la mitad del ajo y la sal. Dóralo en 2 cucharadas de aceite.
- Añade media cebolla, medio pimiento, media lata de salsa y 1 taza de agua. Guisa tapado 35 minutos, hasta 165 °F.
- Pon a hacer el arroz blanco con 3 tazas de agua.
- Sofríe el resto de los vegetales, añade las habichuelas y la salsa, y guisa 15 minutos con el cilantro.
- Sirve con ensalada de repollo y tomate.
# locrio | Locrio de pollo | ac | 50 | do eco | El arroz con pollo dominicano, con todo el sabor en la olla.
> arroz 2, pollo 2.5, cebolla 1, pimiento 1, ajo 4, cilantro 0.5, salsa-tomate 1, oregano 1, aceitunas 2, limon 1, azucar 1, aceite 3, sal 2
- Sazona el pollo con limón, ajo, orégano y sal.
- Derrite el azúcar en el aceite hasta que se ponga ámbar y dora el pollo 8 minutos.
- Añade cebolla, pimiento, salsa, aceitunas y cilantro. Cocina 5 minutos.
- Echa el arroz y 3 tazas de agua. Hierve hasta que seque.
- Tapa y cocina a fuego bajo 25 minutos, hasta que el pollo llegue a 165 °F.
# bacalao-guisado | Bacalao guisado con papas | ac | 40 | do pr | Jugoso, para acompañar con arroz blanco.
> bacalao 1, papas 1.25, arroz 2, cebolla 1, pimiento 1, ajo 3, salsa-tomate 1, aceitunas 2, cilantro 0.5, aceite-oliva 3
- Desala el bacalao: hiérvelo 15 minutos, bota el agua y desmenúzalo sin espinas.
- Pon a hacer el arroz blanco.
- Sofríe cebolla, pimiento y ajo en el aceite 4 minutos.
- Añade salsa, aceitunas, papas en cubos y 1½ tazas de agua. Cocina 15 minutos.
- Incorpora el bacalao y el cilantro, 8 minutos más. Prueba antes de echar sal.
# espagueti-do | Espagueti a la dominicana con salami | ac | 30 | do eco | El de los paseos a la playa.
> pasta 1, salami 8, cebolla 1, pimiento 1, ajo 3, salsa-tomate 2, crema 0.5, oregano 1, aceite 2, queso 0.5, sal 1
- Hierve el espagueti en agua con sal y guarda 1 taza del agua.
- Dora el salami en cubos en el aceite 5 minutos.
- Añade cebolla, pimiento, ajo y orégano, 4 minutos.
- Echa la salsa y el agua de la pasta. Cocina 6 minutos.
- Apaga, une la crema, la pasta y el queso.
# berenjena-do | Berenjenas guisadas con arroz | ac | 35 | do sano eco | Sin carne y con mucho sazón.
> berenjena 2, arroz 2, cebolla 1, pimiento 1, tomate 2, ajo 4, salsa-tomate 1, cilantro 0.5, oregano 1, aceite 3, sal 1.5
- Pon a hacer el arroz blanco.
- Pela las berenjenas a medias, córtalas en cubos y dóralas en el aceite 8 minutos.
- Añade cebolla, pimiento, ajo y tomate, 5 minutos.
- Echa la salsa, el orégano, la sal y media taza de agua. Guisa 12 minutos.
- Termina con cilantro y sirve con el arroz.
# calentado | Calentado paisa con huevo | d | 20 | co eco | Arroz y frijoles del día anterior, con huevo encima.
> arroz 1, habichuelas 2, huevos 4, cebolla 0.5, tomate 1, comino 0.5, aceite 3, maduros 1, sal 0.5
- Cocina el arroz, o usa 3 tazas del que sobró.
- Fríe el maduro en ruedas y resérvalo.
- Sofríe la cebolla y el tomate con el comino 4 minutos.
- Une las habichuelas escurridas y el arroz. Deja tostar 5 minutos.
- Sirve con un huevo frito y el maduro.
# pericos | Huevos pericos con arepa | d | 25 | co | Huevo suave con tomate y cebolla.
> huevos 8, tomate 2, cebolla 1, masarepa 1.5, mantequilla 2, aceite 1, sal 1
- Mezcla la masarepa con 1¾ tazas de agua tibia y media cucharadita de sal. Reposa 5 minutos.
- Forma 4 arepas y ásalas en sartén engrasada, 6 minutos por lado.
- Sofríe la cebolla y el tomate picados en la mantequilla, 5 minutos.
- Añade los huevos batidos con sal y mueve hasta que cuajen.
# changua | Changua bogotana | d | 15 | co eco | Caldo de leche con huevo, cilantro y pan.
> leche 4, huevos 4, cebolla 0.5, cilantro 0.5, pan 4, queso-pais 4, sal 1
- Calienta la leche con 2 tazas de agua, la cebolla en ruedas y la sal.
- Cuando empiece a hervir, baja el fuego y echa los huevos sin romperlos.
- Cocina 5 minutos, hasta que cuajen.
- Sirve sobre el pan tostado con el queso y el cilantro.
# ajiaco | Ajiaco santafereño | ac | 60 | co | Sopa espesa de pollo, papa y mazorca.
> pechuga 1.5, papas 3, mazorca 2, cebolla 1, ajo 3, cilantro 1, caldo-pollo 4, crema 0.5, aguacate 1, oregano 1, sal 1
- Cocina la pechuga en el caldo y 4 tazas de agua con la cebolla, el ajo y la sal, 25 minutos, hasta 165 °F.
- Saca el pollo y desmenúzalo.
- Añade las papas en ruedas, el orégano y la mazorca en trozos. Hierve 25 minutos, hasta que espese.
- Devuelve el pollo y calienta 5 minutos.
- Sirve con crema, aguacate y cilantro. El original lleva guascas; el orégano las sustituye aquí.
# bandeja-paisa | Bandeja paisa | ac | 50 | co | Un plato completo para un hambre grande.
> arroz 1.5, habichuelas 2, carne-molida 1, chorizo 8, huevos 4, maduros 2, aguacate 1, cebolla 1, tomate 1, ajo 2, comino 1, aceite 4, sal 1.5
- Pon a hacer el arroz.
- Sofríe la mitad de la cebolla con el tomate y el ajo. Añade las habichuelas y guisa 12 minutos.
- Dora la carne con el resto de la cebolla y el comino, 10 minutos, hasta 160 °F.
- Cocina el chorizo 10 minutos y fríe los maduros en tajadas.
- Fríe los huevos y sirve todo con aguacate.
# lentejas-co | Lentejas guisadas con arroz | ac | 45 | co sano eco | Con hogao, papa y zanahoria.
> lentejas 1.5, arroz 1.5, papas 0.75, zanahoria 2, cebolla 1, tomate 2, ajo 3, comino 1, cilantro 0.5, aceite 2, sal 1.5
- Haz el hogao: sofríe cebolla, tomate, ajo y comino en el aceite, 8 minutos.
- Añade las lentejas y 5 tazas de agua. Hierve 20 minutos.
- Pon a hacer el arroz.
- Echa la papa y la zanahoria en cubos con la sal, 15 minutos más.
- Termina con cilantro y sirve con el arroz.
# sudado | Sudado de pollo | ac | 50 | co eco | Pollo tierno con papa y yuca en su jugo.
> pollo 2.5, papas 1, yuca 1, cebolla 1, tomate 3, ajo 3, comino 1, cilantro 0.5, sazon 1, aceite 2, sal 1.5
- Sazona el pollo con comino, sazón y sal. Dóralo en el aceite 8 minutos.
- Añade cebolla, tomate y ajo picados, 5 minutos.
- Suma la yuca y las papas en trozos con 2 tazas de agua.
- Tapa y cocina 30 minutos, hasta que el pollo llegue a 165 °F.
- Termina con cilantro.
# arroz-coco | Pescado con arroz de coco | ac | 40 | co | Del Caribe colombiano, con patacones.
> pescado 1.5, arroz 2, leche-coco 1, platanos 2, limon 2, ajo 2, azucar 1, harina 0.25, aceite 5, sal 1.5
- Hierve la leche de coco con el azúcar 5 minutos. Añade el arroz, 1½ tazas de agua y sal.
- Tapa y cocina a fuego bajo 20 minutos.
- Fríe los plátanos en trozos, májalos y fríelos otra vez.
- Sazona el pescado con ajo, limón y sal, pásalo por harina y dóralo 4 minutos por lado, hasta 145 °F.
# papas-chorreadas | Bistec con papas chorreadas | ac | 35 | co | Papas bañadas en salsa de queso y tomate.
> bistec 1.25, papas 2, tomate 3, cebolla 1, crema 0.5, queso 1, comino 0.5, aceite 3, cilantro 0.25, sal 1.5
- Hierve las papas enteras en agua con sal 25 minutos.
- Sofríe la cebolla y el tomate con el comino, 8 minutos.
- Añade la crema y el queso a fuego bajo hasta que derrita.
- Dora el bistec 3 minutos por lado, hasta 145 °F, y déjalo reposar 3 minutos.
- Baña las papas con la salsa y termina con cilantro.
# frijoles-co | Frijoles antioqueños con arroz | ac | 35 | co eco | Espesos, con tocineta y plátano.
> habichuelas 3, arroz 1.5, tocineta 4, platanos 1, cebolla 1, tomate 1, zanahoria 1, comino 1, aguacate 1, aceite 1, sal 1
- Pon a hacer el arroz.
- Dora la tocineta picada y sofríe ahí la cebolla, el tomate y el comino, 6 minutos.
- Añade las habichuelas con su líquido, la zanahoria rallada, el plátano en cubitos y 1 taza de agua.
- Cocina 20 minutos y maja algunas para espesar.
- Sirve con arroz y aguacate.
# chilaquiles | Chilaquiles rojos con queso | d | 20 | mx eco | Tortilla crujiente bañada en salsa.
> tortillas-maiz 12, salsa-mexicana 2, huevos 4, queso 1, cebolla 0.5, yogur 0.5, cilantro 0.25, aceite 5
- Corta las tortillas en triángulos y fríelos en el aceite hasta que estén crujientes.
- Calienta la salsa con media taza de agua, 4 minutos.
- Mezcla las tortillas con la salsa justo antes de servir.
- Termina con huevo frito, queso, cebolla, yogur y cilantro.
# enchiladas | Enchiladas de pollo | ac | 40 | mx | Al horno, con salsa roja y queso derretido.
> pechuga 1.25, tortillas-maiz 12, salsa-mexicana 2, tomate-triturado 0.5, queso 2, cebolla 1, comino 1, ajo 2, aceite 2, sal 1
- Hierve la pechuga 20 minutos, hasta 165 °F, y desmenúzala.
- Cocina la salsa mexicana con el tomate, el comino y el ajo, 8 minutos.
- Calienta las tortillas, rellénalas con pollo y cebolla, y enróllalas en un molde engrasado.
- Cubre con la salsa y el queso. Hornea a 375 °F por 15 minutos.
# tinga | Tostadas de tinga de pollo | ac | 35 | mx eco | Pollo deshebrado en salsa sobre tortilla crujiente.
> pechuga 1.25, tortillas-maiz 8, tomate-triturado 0.5, salsa-mexicana 0.5, cebolla 2, ajo 3, lechuga 0.5, queso-pais 4, aguacate 1, aceite 3, sal 1
- Hierve la pechuga 20 minutos, hasta 165 °F, y desmenúzala.
- Sofríe la cebolla en tiras y el ajo, 6 minutos.
- Añade el tomate, la salsa y el pollo. Cocina 8 minutos.
- Tuesta las tortillas en el horno a 400 °F, 8 minutos.
- Sirve la tinga encima con lechuga, queso desmenuzado y aguacate.
# sopa-tortilla | Sopa de tortilla | ac | 35 | mx sano | Caldo de tomate con tiras crujientes.
> pechuga 1, tortillas-maiz 6, tomate-triturado 0.5, caldo-pollo 4, cebolla 1, ajo 3, comino 1, aguacate 1, limon 1, queso 0.5, cilantro 0.25, aceite 3
- Sofríe la cebolla y el ajo con el comino, 4 minutos. Licúa con el tomate.
- Hierve con el caldo y la pechuga 20 minutos, hasta 165 °F. Desmenuza el pollo.
- Corta las tortillas en tiras y tuéstalas con el aceite.
- Sirve la sopa con las tiras, aguacate, queso, limón y cilantro.
# bistec-mexicana | Bistec a la mexicana | ac | 25 | mx | Con tomate, cebolla y pimiento; rápido y jugoso.
> bistec 1.5, tomate 3, cebolla 1, pimiento 1, ajo 2, cilantro 0.25, tortillas-maiz 8, habichuelas-negras 1, aceite 2, sal 1
- Corta el bistec en tiras, sazona y dóralo en el aceite 4 minutos, hasta 145 °F. Retira y deja reposar.
- Sofríe la cebolla, el pimiento y el ajo, 5 minutos.
- Añade el tomate picado y cocina 5 minutos.
- Devuelve la carne, mezcla 1 minuto y termina con cilantro.
- Sirve con habichuelas negras y tortillas calientes.
# pan-tomate | Pan con tomate y jamón | d | 8 | es nc eco | Cuatro ingredientes y listo.
> pan-criollo 1, tomate 3, jamon 8, ajo 1, aceite-oliva 4, sal 0.5
- Corta el pan en rebanadas y tuéstalo.
- Frota el ajo por el pan caliente.
- Ralla los tomates, escurre un poco y échales sal.
- Unta el tomate, añade el aceite de oliva y cubre con jamón.
# torrijas | Torrijas con canela | d | 25 | es eco | Pan dorado empapado en leche con canela.
> pan-criollo 1, leche 3, huevos 3, azucar 4, canela 2, aceite 5
- Entibia la leche con la mitad del azúcar y de la canela.
- Corta el pan en rebanadas gruesas y empápalas en la leche.
- Pásalas por huevo batido y dóralas en el aceite, 3 minutos por lado.
- Escurre y espolvorea con el resto del azúcar y la canela.
# huevos-rotos | Huevos rotos con jamón | dc | 30 | es eco | Papas, huevo de yema suave y jamón.
> papas 2, huevos 6, jamon 6, ajo 2, aceite-oliva 5, sal 1
- Corta las papas en bastones finos y dóralas en el aceite 18 minutos con el ajo.
- Escurre y échales sal.
- Fríe los huevos en la misma sartén. Cuece bien la yema para niños, embarazadas y personas mayores.
- Ponlos sobre las papas, añade el jamón y rómpelos al servir.
# paella | Paella de pollo y vegetales | ac | 55 | es | Dorada, con arroz suelto. Sin mover.
> arroz 2, pollo 2, habichuelas-tiernas 2, pimiento 1, tomate 2, ajo 3, caldo-pollo 4, sazon 1, limon 1, aceite-oliva 4, sal 1
- Dora el pollo en trozos con sal en el aceite, 12 minutos.
- Añade pimiento y habichuelas tiernas, 5 minutos. Suma el ajo y el tomate rallado.
- Echa el arroz y el sazón, mezcla un minuto y añade el caldo caliente.
- Cocina 20 minutos sin mover, hasta que seque y el pollo llegue a 165 °F.
- Reposa 5 minutos tapada y sirve con limón.
# gazpacho | Gazpacho con huevo y jamón | ac | 15 | es sano nc | Sopa fría para días de calor.
> tomate 8, pepino 1, pimiento 1, ajo 1, pan 2, huevos 4, jamon 4, aceite-oliva 4, vinagre 2, sal 1
- Hierve los huevos 10 minutos, enfría y pica.
- Licúa el tomate, el pepino, el pimiento, el ajo, el pan, el vinagre y la sal.
- Añade el aceite poco a poco mientras licúas.
- Sirve bien frío con el huevo y el jamón picados.
# pollo-ajillo | Pollo al ajillo con papas | ac | 45 | es eco | Mucho ajo, limón y piel dorada.
> pollo 2.5, papas 1.5, ajo 10, limon 1, vinagre 2, aceite-oliva 4, pimienta 0.5, sal 1.5
- Sazona el pollo y dóralo en el aceite 15 minutos por todos lados.
- Añade el ajo en láminas y cocina 2 minutos.
- Echa el vinagre, el limón y media taza de agua. Tapa 15 minutos, hasta 165 °F.
- Mientras, hierve o dora las papas y sírvelas con la salsa.
# bacalao-tomate | Bacalao con tomate | ac | 40 | es sano | Lomos suaves en salsa de tomate casera.
> bacalao 1, tomate-triturado 1, cebolla 1, pimiento 1, ajo 3, pan-criollo 0.5, azucar 0.5, aceite-oliva 4
- Desala el bacalao en agua fría en la nevera desde el día anterior, cambiando el agua 3 veces.
- Sofríe la cebolla, el pimiento y el ajo, 8 minutos.
- Añade el tomate y el azúcar. Cocina 15 minutos.
- Pon el bacalao en la salsa 8 minutos, hasta que se separe en lascas. Sirve con pan.
# pisto | Pisto manchego con huevo | ac | 40 | es sano eco | Vegetales a fuego lento y un huevo encima.
> calabacin 2, berenjena 1, pimiento 2, cebolla 1, tomate-triturado 0.5, ajo 2, huevos 4, aceite-oliva 4, sal 1
- Sofríe la cebolla, el pimiento y el ajo en el aceite 8 minutos.
- Añade la berenjena y el calabacín en cubos, 10 minutos.
- Echa el tomate y la sal. Cocina 15 minutos a fuego bajo.
- Sirve con un huevo frito por persona.
# ensaladilla | Ensaladilla rusa con atún | ac | 35 | es eco | Fría, cremosa y rendidora.
> papas 2, guisantes 1.5, huevos 4, atun 2, mayonesa 6, aceitunas 3, vinagre 1, sal 1
- Hierve las papas en cubos 12 minutos. Añade los guisantes y zanahorias los últimos 4.
- Hierve los huevos 10 minutos y pícalos.
- Escurre y enfría todo.
- Mezcla con el atún, la mayonesa, el vinagre y las aceitunas. Guarda en la nevera hasta servir.
# ricotta-miel | Tostadas de ricotta y miel | d | 8 | it nc | Cremosas, dulces y sin cocinar.
> pan-criollo 0.75, ricotta 1.5, miel 3, canela 0.5, fresas 1
- Corta el pan en rebanadas y tuéstalo.
- Bate la ricotta con la canela hasta que quede cremosa.
- Unta el pan, añade las fresas en láminas y termina con la miel.
# bruschetta-huevo | Bruschetta de tomate con huevo | d | 15 | it sano | Tomate fresco y albahaca para empezar el día.
> pan-criollo 0.75, tomate 3, albahaca 0.5, ajo 1, huevos 4, aceite-oliva 3, sal 0.5
- Pica el tomate y mézclalo con la albahaca, el aceite y la sal.
- Tuesta el pan y frótalo con el ajo.
- Cocina los huevos revueltos 4 minutos.
- Sirve el huevo sobre el pan y cubre con el tomate.
# purgatorio | Huevos en salsa de tomate | dc | 20 | it eco | "Uova in purgatorio": huevos en salsa con parmesano.
> huevos 8, tomate-triturado 1, ajo 3, albahaca 0.5, parmesano 0.5, pan-criollo 0.75, aceite-oliva 2, sal 0.75
- Dora el ajo en el aceite 1 minuto.
- Añade el tomate y la sal. Cocina 8 minutos.
- Abre huecos, echa los huevos y tapa 6 minutos, hasta que cuajen.
- Termina con parmesano y albahaca. Sirve con pan tostado.
# carbonara | Espagueti a la carbonara | ac | 25 | it | Huevo, queso y tocineta; sin crema.
> pasta 1, tocineta 8, huevos 4, parmesano 1, ajo 1, pimienta 1, sal 1
- Hierve el espagueti y guarda 1 taza del agua.
- Dora la tocineta con el ajo entero y luego saca el ajo.
- Bate los huevos con el parmesano y la pimienta.
- Fuera del fuego, mezcla la pasta con la tocineta y la salsa. Añade agua caliente poco a poco.
- Vuelve a fuego muy bajo y mueve hasta que la salsa llegue a 160 °F, sin que cuaje.
# risotto | Risotto de setas | ac | 40 | it | Cremoso y sin carne.
> arroz 1.5, setas 4, cebolla 1, ajo 2, caldo-vegetal 5, parmesano 0.75, mantequilla 3, aceite-oliva 1, sal 0.5
- Dora las setas en el aceite 6 minutos y resérvalas.
- Sofríe la cebolla y el ajo en 1 cucharada de mantequilla. Añade el arroz y mueve 2 minutos.
- Echa el caldo caliente, un cucharón a la vez, moviendo unos 22 minutos.
- Apaga y une las setas, el parmesano y el resto de la mantequilla.
# pollo-parmesana | Pollo a la parmesana | ac | 40 | it us | Empanado crujiente con salsa y queso.
> pechuga 1.5, empanizador 1, huevos 2, salsa-pasta 1.5, mozzarella 1.5, parmesano 0.25, pasta 0.75, aceite 4, sal 1
- Abre las pechugas en filetes, pásalas por huevo y luego por el pan rallado.
- Dóralas en el aceite 3 minutos por lado.
- Cubre con la salsa y los quesos. Hornea a 400 °F por 15 minutos, hasta 165 °F.
- Sirve con el espagueti hervido.
# pozole | Pozole rojo de cerdo | ac | 80 | mx | Caldo rojo con maíz y cerdo tierno.
> cerdo 1.5, maiz-pozolero 1, salsa-mexicana 1, tomate-triturado 0.5, cebolla 1, ajo 4, oregano 1, repollo 2, limon 2, tortillas-maiz 8, sal 2
- Hierve el cerdo en 8 tazas de agua con media cebolla, el ajo y la sal, 50 minutos, hasta que esté tierno.
- Licúa la salsa con el tomate y añádela al caldo con el orégano.
- Echa el maíz enjuagado y cocina 20 minutos.
- Sirve con repollo, cebolla picada, limón y tortillas tostadas.
# camarones-diabla | Camarones a la diabla con arroz | ac | 30 | mx | Picantes a tu gusto, listos en media hora.
> camarones 1.5, arroz 1.5, habichuelas-negras 1, salsa-mexicana 1, ketchup 2, cebolla 1, ajo 4, limon 1, mantequilla 2, aceite 1, sal 1
- Pon a hacer el arroz y calienta las habichuelas.
- Sofríe la cebolla y el ajo en la mantequilla y el aceite, 4 minutos.
- Añade la salsa mexicana y el ketchup. Cocina 6 minutos. Si te gusta picante, usa salsa picante.
- Echa los camarones y cocina 4 minutos, hasta que estén rosados y firmes.
- Termina con limón y sirve.
# arroz-huevo | Arroz blanco con huevo frito | ac | 25 | pr do eco | El que siempre resuelve. | bandeja-criolla
> arroz 2, huevos 8, ajo 2, aceite 4, ketchup 2, sal 1.5
- Sofríe el ajo, si tienes, en 2 cucharadas de aceite.
- Añade el arroz, 3 tazas de agua y la sal. Hierve hasta que seque, tapa y cocina a fuego bajo 20 minutos.
- Fríe los huevos en el resto del aceite y sírvelos sobre el arroz.
# arroz-atun | Arroz con atún | ac | 35 | pr eco | De la alacena a la mesa. | arroz-frito
> arroz 2, atun 3, sofrito 3, salsa-tomate 0.5, maiz 1, cebolla 0.5, sazon 1, aceite 2, sal 1
- Sofríe el sofrito o la cebolla en el aceite 3 minutos con la salsa y el sazón.
- Añade el arroz, 3 tazas de agua y la sal. Hierve hasta que seque.
- Echa el atún escurrido y el maíz, mezcla, tapa y cocina a fuego bajo 20 minutos.
# espagueti-atun | Espagueti con atún | ac | 25 | pr eco | Rápido, rendidor y con sabor a casa. | espagueti-do
> pasta 1, atun 3, salsa-pasta 2, sofrito 2, ajo 2, cebolla 0.5, queso 0.5, aceite 2, sal 1
- Hierve la pasta en agua con sal y guarda media taza del agua.
- Sofríe el ajo, la cebolla y el sofrito en el aceite 3 minutos.
- Añade la salsa, el atún escurrido y el agua de la pasta. Cocina 6 minutos.
- Mezcla con la pasta y termina con queso.
# espagueti-pollo | Espagueti con pollo | ac | 40 | pr eco | El de los cumpleaños y los domingos. | pollo-parmesana
> pasta 1, pollo 1.5, salsa-pasta 2, sofrito 3, adobo 1, ajo 3, pimiento 0.5, queso 0.5, aceite 2, sal 1
- Corta el pollo en trozos, sazónalo y dóralo en el aceite 8 minutos.
- Añade el sofrito, el ajo y el pimiento, 3 minutos.
- Echa la salsa y media taza de agua. Tapa y cocina 15 minutos, hasta que el pollo llegue a 165 °F.
- Hierve la pasta, mézclala con la salsa y termina con queso.
# arroz-carne-molida | Carne molida guisada con arroz | ac | 35 | pr eco | Con lo básico y mucho sazón. | carne-molida-papas
> carne-molida 1, arroz 2, sofrito 3, salsa-tomate 1, cebolla 0.5, aceitunas 2, adobo 1, sazon 1, aceite 2, sal 1
- Pon a hacer el arroz con 3 tazas de agua, la mitad de la sal y 1 cucharada de aceite.
- Dora la carne en el resto del aceite 6 minutos y escurre la grasa.
- Añade el sofrito, la cebolla, la salsa, las aceitunas y los sazones con media taza de agua.
- Guisa 15 minutos, hasta 160 °F, y sirve con el arroz.
# pollo-arroz | Pollo guisado con arroz blanco | ac | 45 | pr do eco | Salsa suficiente para mojar el arroz. | pollo-guisado
> pollo 2, arroz 2, sofrito 3, salsa-tomate 1, cebolla 0.5, ajo 2, adobo 1, sazon 1, aceite 3, sal 1.5
- Sazona el pollo y dóralo en 2 cucharadas de aceite, 8 minutos.
- Añade el sofrito, la cebolla, el ajo, la salsa, el sazón y 1 taza de agua.
- Tapa y guisa 30 minutos, hasta que el pollo llegue a 165 °F.
- Mientras, haz el arroz con 3 tazas de agua y sal.
# tostones-huevo | Tostones con huevo frito | dac | 20 | pr do eco | Crujientes por fuera, con yema encima. | mangu
> platanos 3, huevos 8, ajo 1, queso-pais 4, aceite 6, sal 1
- Pela los plátanos, córtalos en trozos y fríelos 3 minutos por lado.
- Májalos y fríelos otra vez hasta que doren. Échales sal y ajo.
- Fríe los huevos y sírvelos con los tostones y el queso.
# vianda-huevo | Viandas con huevo hervido | dac | 35 | pr do eco sano | Sencillo, con mojito de ajo. | serenata
> yuca 2, huevos 8, cebolla 1, ajo 2, aguacate 1, aceite-oliva 4, sal 1.5
- Pela la vianda y hiérvela en agua con sal 25 minutos, hasta que esté blanda.
- Hierve los huevos 10 minutos y pélalos.
- Calienta el aceite con el ajo y la cebolla 3 minutos.
- Sirve todo bañado con el aceite.
# pan-huevo | Pan tostado con huevo | d | 10 | pr us eco | Listo antes de que cuele el café. | revoltillo
> pan 8, huevos 6, mantequilla 2, queso 0.5, sal 0.5
- Tuesta el pan con la mantequilla.
- Bate los huevos con la sal y cuájalos en la sartén 4 minutos con el queso.
- Sirve el huevo sobre el pan.
# pan-queso | Sándwich de queso a la plancha | d | 8 | pr us eco | Tostado y derretido. | mallorca
> pan 8, queso-lonjas 8, mantequilla 2
- Unta la mantequilla por fuera del pan.
- Rellena con el queso.
- Tuesta en la sartén a fuego medio 3 minutos por lado, hasta que derrita.
# avena-canela | Avena caliente con canela | d | 10 | pr do us eco sano | Lo básico, bien hecho. | avena
> avena 2, leche 4, azucar 3, canela 1, sal 0.25
- Hierve la leche con la canela y la sal. Si no tienes leche suficiente, completa con agua.
- Añade la avena y cocina 5 minutos moviendo.
- Endulza a gusto y sirve.
# batida-guineo | Batida de guineo | d | 5 | pr us eco nc | Dos ingredientes y la licuadora. | batida-frutas
> guineos 4, leche 3, vainilla 1, canela 0.5
- Pela los guineos y ponlos en la licuadora.
- Añade la leche, la vainilla y la canela.
- Licúa un minuto con hielo, si te gusta fría.
# avena-calabaza | Avena con calabaza y canela | d | 20 | pr sano eco | Cremosa, con el dulce natural de la calabaza. | avena
> avena 2, calabaza 0.75, leche 4, canela 1, miel 2, sal 0.25
- Hierve la calabaza pelada en cubos 12 minutos, hasta que ablande. Májala.
- Calienta la leche con la canela y la sal. Añade la avena y cocina 5 minutos moviendo.
- Mezcla con la calabaza y endulza con la miel.
# revoltillo-espinaca | Revoltillo con espinaca y tomate | d | 12 | pr sano eco | Huevos suaves con mucho vegetal. | revoltillo
> huevos 8, espinaca 3, tomate 2, cebolla 0.5, aceite-oliva 1, sal 0.5, pimienta 0.25
- Sofríe la cebolla picada en el aceite 2 minutos. Añade el tomate en cubos.
- Agrega la espinaca y mueve hasta que baje.
- Echa los huevos batidos con sal y pimienta y cocina a fuego bajo hasta que cuajen.
# batata-huevo | Batata con huevo y aguacate | d | 25 | pr sano eco | Llena, sin pan y sin freír. | papas-huevo
> batata 1.5, huevos 4, aguacate 1, aceite-oliva 1, sal 0.5, pimienta 0.25
- Hierve la batata pelada en trozos 15 a 18 minutos, hasta que esté blanda.
- Hierve los huevos 10 minutos, enfríalos y pélalos.
- Sirve la batata con el huevo, el aguacate, el aceite, sal y pimienta.
# panqueques-platano | Panqueques de plátano verde | d | 25 | pr sano eco | Sin harina: solo plátano, huevo y canela. | pancakes-guineo
> platanos 2, huevos 3, leche 0.5, polvo-hornear 2, canela 1, miel 2, aceite 1, sal 0.25
- Pela los plátanos y licúalos con los huevos, la leche, el polvo de hornear, la canela y la sal.
- Deja reposar la mezcla 5 minutos.
- Cocina porciones pequeñas en sartén aceitada, 2 a 3 minutos por lado. Sirve con la miel.
# muffins-huevo | Muffins de huevo y vegetales | d | 30 | pr us sano eco | Se hacen de una vez y sirven para varios días. | frittata
> huevos 8, calabacin 1, pimiento 1, cebolla 0.5, aceite-oliva 1, sal 0.5, pimienta 0.25
- Ralla el calabacín y exprímelo bien. Pica el pimiento y la cebolla.
- Bate los huevos con la sal y la pimienta y mezcla con los vegetales.
- Reparte en un molde de muffins aceitado y hornea a 350 °F 18 a 20 minutos, hasta que cuajen.
- En la nevera aguantan hasta 3 días.
# chia-mango | Pudín de chía con mango | d | 5 | pr sano nc | Se deja hecho la noche antes. Sin lácteos. | chia
> chia 8, leche-vegetal 3, mango 1, vainilla 1, miel 1
- Mezcla la chía con la leche vegetal, la vainilla y la miel. Mueve otra vez a los 5 minutos.
- Déjalo en la nevera al menos 4 horas.
- Sirve con el mango picado.
# batida-verde | Batida verde de piña y espinaca | d | 5 | pr sano nc eco | Fresca y sin azúcar añadida. | batida-tropical
> espinaca 2, pina 2, guineos 2, china 2
- Pela los guineos y exprime las chinas.
- Licúa todo con una taza de hielo 1 minuto.
- Sirve enseguida.
# pan-calabacin | Pan de avena, calabacín y zanahoria | d | 55 | pr us sano eco | Húmedo y poco dulce. Se corta en rebanadas. | muffins-guineo
> avena 2.5, calabacin 1, zanahoria 2, huevos 3, miel 4, polvo-hornear 2, canela 2, aceite 3, sal 0.25
- Licúa la avena en seco hasta hacerla harina. Ralla el calabacín y la zanahoria y exprime el calabacín.
- Mezcla los huevos, la miel y el aceite. Añade la avena, el polvo de hornear, la canela, la sal y los vegetales.
- Hornea en molde de pan a 350 °F 40 a 45 minutos, hasta que un palillo salga limpio.
# yogur-tropical | Yogur con piña, guineo y avena | d | 5 | pr sano nc | Listo en lo que cuela el café. | yogur-granola
> yogur 3, pina 1, guineos 2, avena 0.5, miel 1
- Tuesta la avena en una sartén seca 3 minutos, si quieres que cruja.
- Reparte el yogur en vasos.
- Termina con la piña, el guineo en ruedas, la avena y la miel.
# panqueques | Panqueques de siempre | d | 20 | pr us eco | Esponjosos, para un domingo en casa. | pancakes-guineo
> harina 1.5, leche 1.25, huevos 1, azucar 2, polvo-hornear 3, mantequilla 3, vainilla 1, sal 0.25, miel 4
- Mezcla la harina, el azúcar, el polvo de hornear y la sal.
- Añade la leche, el huevo, la vainilla y 2 cucharadas de mantequilla derretida. Mezcla solo hasta unir.
- Cocina porciones de un cuarto de taza en sartén con mantequilla, 2 minutos por lado. Sirve con miel.
# huevos-salchichas | Huevos con salchichas y pan | d | 15 | pr eco | De lata, rápido y con sabor a sofrito. | revoltillo
> huevos 6, salchichas 1, sofrito 1, pan 8, aceite 1, sal 0.25
- Corta las salchichas en ruedas y sofríelas con el sofrito 3 minutos.
- Añade los huevos batidos con la sal y muévelos hasta que cuajen.
- Sirve con el pan tostado.
# domplines | Domplines con queso del país | d | 30 | pr eco | Masa frita, dorada por fuera y suave por dentro. | arepas
> harina 2, polvo-hornear 2, mantequilla 2, sal 0.5, aceite 8, queso-pais 6
- Mezcla la harina, el polvo de hornear y la sal. Une con la mantequilla y unas 2/3 taza de agua hasta formar una masa suave.
- Déjala reposar 10 minutos. Forma 8 discos.
- Fríelos a fuego medio 3 a 4 minutos por lado, hasta dorar. Escúrrelos.
- Ábrelos y rellénalos con el queso.
# amarillos-queso-huevo | Amarillos con huevo y queso | d | 20 | pr eco | Dulce y salado en el mismo plato. | tortilla-amarillos
> maduros 3, huevos 4, queso-pais 4, aceite 4, sal 0.25
- Corta los maduros en tajadas y fríelos a fuego medio 2 a 3 minutos por lado.
- Fríe los huevos con una pizca de sal.
- Sirve con el queso en lonjas.
# arroz-leche | Arroz con leche y canela | d | 35 | pr es eco | Tibio o frío, para desayuno o merienda. | farina
> arroz 1, leche 4, azucar 5, canela 1, vainilla 1, sal 0.25
- Hierve el arroz en 2 tazas de agua con la sal y la canela 12 minutos.
- Añade la leche y cocina a fuego bajo 20 minutos, moviendo a menudo.
- Incorpora el azúcar y la vainilla y apaga.
# yuca-huevo | Yuca con huevo frito y cebolla | d | 30 | pr do eco | Desayuno de campo. | mangu
> yuca 2, huevos 4, cebolla 1, vinagre 1, aceite 3, sal 1
- Hierve la yuca pelada en agua con sal 20 a 25 minutos, hasta que ablande. Quítale la hebra del centro.
- Sofríe la cebolla en ruedas 4 minutos y apaga con el vinagre.
- Fríe los huevos y sírvelos sobre la yuca con la cebolla.
# pechuga-guineitos | Pechuga con guineítos en escabeche | ac | 40 | pr sano | A la plancha, con el escabeche fresco. | pollo-limon
> pechuga 1.5, guineos-verdes 6, cebolla 1, aceitunas 4, vinagre 3, aceite-oliva 4, adobo 1, sal 1
- Hierve los guineos verdes con cáscara en agua con sal 15 minutos. Pélalos y córtalos en ruedas.
- Cocina la cebolla en el aceite a fuego bajo 5 minutos. Apaga y añade el vinagre, las aceitunas y los guineítos.
- Sazona la pechuga en filetes y cocínala a la plancha 4 a 5 minutos por lado, hasta 165 °F por dentro.
- Sirve con los guineítos tibios o fríos.
# salmon-yuca | Salmón con yuca al mojo | ac | 35 | pr sano | Al horno o en freidora de aire. | salmon-esparragos
> salmon 1.5, yuca 2, ajo 5, limon 2, aceite-oliva 4, cilantro 0.25, adobo 1, sal 1
- Hierve la yuca en agua con sal 20 a 25 minutos.
- Sazona el salmón con adobo y limón. Hornéalo a 400 °F 12 a 14 minutos, hasta 145 °F por dentro.
- Calienta el ajo picado en el aceite 1 minuto y mézclalo con limón y cilantro.
- Baña la yuca con el mojo y sirve con el salmón.
# sopa-calabaza-pollo | Sopa de calabaza con pollo | ac | 40 | pr sano eco | Espesa con la misma calabaza, sin crema. | crema-calabaza
> pechuga 1, calabaza 2, cebolla 1, ajo 3, caldo-pollo 4, cilantro 0.25, aceite-oliva 1, sal 0.5
- Sofríe la cebolla y el ajo en el aceite. Añade la calabaza en cubos, el caldo y la pechuga. Si no tienes caldo, usa agua.
- Hierve a fuego bajo 20 a 25 minutos. Saca la pechuga cuando llegue a 165 °F por dentro y desmenúzala.
- Licúa la sopa, devuelve el pollo y termina con cilantro.
# sopa-platano | Sopa de plátano verde | ac | 35 | pr sano eco | Reconforta y cuesta poco. | crema-calabaza
> platanos 3, sofrito 2, ajo 2, caldo-pollo 6, cilantro 0.25, aceite 1, limon 0.5, sal 0.5
- Sofríe el sofrito y el ajo en el aceite 2 minutos. Añade el caldo y hierve. Si no tienes caldo, usa agua.
- Ralla o licúa los plátanos con un poco de caldo y échalos poco a poco, moviendo.
- Cocina a fuego bajo 20 minutos, moviendo, hasta que espese. Termina con limón y cilantro.
# pollo-batata | Pollo al horno con batata y cebolla | ac | 55 | pr sano eco | Todo en una sola bandeja. | pollo-horno
> pollo 2.5, batata 2, cebolla 1, ajo 4, adobo 1.5, oregano 1, aceite-oliva 2
- Sazona el pollo con el adobo, el ajo y el orégano.
- Ponlo en una bandeja con la batata en trozos, la cebolla y el aceite.
- Hornea a 425 °F 40 a 45 minutos, hasta que el pollo llegue a 165 °F por dentro.
# calabacin-carne | Espirales de calabacín con pavo molido | ac | 30 | pr us sano | Como una pasta, pero de vegetal. | bolonesa
> calabacin 4, pavo-molido 1, salsa-pasta 2, cebolla 1, ajo 3, aceite-oliva 1, parmesano 0.25, sal 0.5
- Corta el calabacín en tiras finas con un pelador. Échale sal, espera 10 minutos y sécalo.
- Dora el pavo con la cebolla y el ajo hasta que no quede rosado. Añade la salsa y cocina 10 minutos.
- Saltea el calabacín 2 minutos, sirve con la carne y termina con el queso.
# pescado-escabeche | Pescado en escabeche con yautía | ac | 40 | pr sano | Con cebolla, vinagre y aceitunas. | pescado-viandas
> pescado 1.5, yautia 2, cebolla 2, pimiento 1, aceitunas 4, vinagre 3, aceite-oliva 4, adobo 1, sal 1
- Hierve la yautía pelada en agua con sal 20 a 25 minutos.
- Cocina la cebolla y el pimiento en el aceite a fuego bajo 8 minutos. Apaga y añade el vinagre y las aceitunas.
- Sazona el pescado y cocínalo a la plancha 3 a 4 minutos por lado, hasta 145 °F por dentro.
- Cúbrelo con el escabeche y sirve con la yautía.
# ensalada-gandules | Ensalada de gandules y aguacate | ac | 12 | pr sano eco nc | Fría y con mucha fibra. | ensalada-garbanzos
> gandules 2, aguacate 1, tomate 2, cebolla 0.5, pimiento 1, cilantro 0.25, limon 2, aceite-oliva 3, sal 0.5
- Escurre y enjuaga los gandules.
- Pica el tomate, la cebolla, el pimiento y el cilantro.
- Mezcla todo con el limón, el aceite y la sal. Añade el aguacate al final.
# pavo-calabaza | Pavo molido guisado con calabaza | ac | 30 | pr sano eco | El guiso de siempre, más liviano. | carne-molida-papas
> pavo-molido 1.25, calabaza 1.5, sofrito 3, salsa-tomate 1, aceitunas 3, sazon 1, adobo 0.5, aceite 1
- Dora el pavo en el aceite hasta que no quede rosado. Añade el sofrito, el sazón y el adobo.
- Agrega la salsa, las aceitunas, la calabaza en cubos y media taza de agua.
- Tapa y cocina a fuego bajo 15 a 18 minutos, hasta que la calabaza ablande.
# ensalada-pollo-aguacate | Ensalada de pollo y aguacate | ac | 15 | pr us sano nc | Aprovecha el pollo que quedó de ayer. | ensalada-cesar
> pollo-asado 0.5, lechuga 1, aguacate 1, tomate 2, cebolla 0.25, limon 2, aceite-oliva 3, sal 0.5
- Desmenuza el pollo.
- Corta la lechuga, el tomate y la cebolla.
- Mezcla con el limón, el aceite y la sal. Sirve con el pollo y el aguacate.
# berenjena-carne | Berenjena guisada con carne molida | ac | 35 | pr do sano eco | Rinde mucho con poca carne. | berenjena-do
> berenjena 2, carne-molida 1, sofrito 3, salsa-tomate 1, pimiento 1, adobo 1, aceite 2
- Corta la berenjena en cubos y dórala en el aceite 6 minutos. Sácala.
- Dora la carne hasta que no quede rosada. Añade el sofrito, el pimiento, el adobo y la salsa.
- Devuelve la berenjena con un cuarto de taza de agua, tapa y cocina 12 minutos.
# camarones-guisados | Camarones guisados | ac | 25 | pr sano | En salsa criolla, listos en minutos. | camarones-diabla
> camarones 1.5, sofrito 3, salsa-tomate 1, pimiento 1, ajo 3, aceitunas 3, sazon 1, aceite-oliva 2
- Sofríe el sofrito, el ajo y el pimiento en el aceite 3 minutos.
- Añade la salsa, el sazón, las aceitunas y media taza de agua. Cocina 8 minutos.
- Echa los camarones y cocina 3 a 4 minutos, hasta que estén rosados y firmes.
# sopon-pescado | Sopón de pescado con viandas | ac | 45 | pr sano | Caldo criollo con yuca, yautía y calabaza. | sancocho
> pescado 1.5, yuca 1, yautia 1, calabaza 1, sofrito 3, caldo-vegetal 6, cilantro 0.25, limon 1, aceite 1, sal 1
- Sofríe el sofrito en el aceite. Añade el caldo, las viandas en trozos y la sal. Si no tienes caldo, usa agua.
- Cocina a fuego medio 25 minutos, hasta que ablanden.
- Añade el pescado en trozos y cocina 6 a 8 minutos, hasta que se desmenuce fácil.
- Termina con limón y cilantro.
# churrasco-mofongo | Mofongo con churrasco | ac | 40 | pr | El plato grande del fin de semana. | bistec-encebollado
> churrasco 1.5, platanos 4, ajo 6, tocineta 4, aceite 10, adobo 1, sal 0.5
- Sazona el churrasco. Cocínalo en sartén muy caliente 3 a 5 minutos por lado, hasta 145 °F por dentro. Déjalo reposar 5 minutos y córtalo contra la hebra.
- Fríe la tocineta y pícala. Fríe los plátanos en trozos a fuego medio 10 a 12 minutos, sin dorarlos demasiado.
- Maja los plátanos calientes con el ajo, la tocineta, la sal y un poco de aceite.
- Forma el mofongo y sirve con el churrasco.
# churrasco-setas | Churrasco en salsa de setas | ac | 30 | pr | Salsa cremosa hecha en la misma sartén. | bistec-encebollado
> churrasco 1.5, setas 3, cebolla 0.5, ajo 3, crema 1, mantequilla 2, adobo 1, pimienta 0.5
- Sazona el churrasco. Cocínalo en sartén muy caliente 3 a 5 minutos por lado, hasta 145 °F por dentro, y sácalo a reposar.
- En la misma sartén sofríe las setas, la cebolla y el ajo en la mantequilla 6 minutos.
- Añade la crema y cocina 4 minutos. Sirve sobre la carne cortada contra la hebra.
# chuletas-pina | Chuletas en salsa de piña | ac | 30 | pr | Agridulces y jugosas. | chuletas
> chuletas 2, pina 1.5, cebolla 0.5, ajo 2, soya 1, azucar 1, adobo 1, aceite 2
- Sazona las chuletas y dóralas en el aceite 4 minutos por lado. Sácalas.
- Sofríe la cebolla y el ajo. Añade la piña con su jugo, la soya y el azúcar y cocina 6 minutos.
- Devuelve las chuletas y cocina unos minutos, hasta 145 °F por dentro. Déjalas reposar 3 minutos.
# carne-frita-escabeche | Carne frita con yuca en escabeche | ac | 55 | pr | Cerdo dorado y yuca con cebolla. | yuca-cerdo
> cerdo 2, yuca 2, cebolla 2, vinagre 3, aceitunas 4, ajo 4, adobo 2, aceite-oliva 4, aceite 8, sal 1
- Sazona el cerdo con adobo y ajo. Hierve la yuca en agua con sal 20 a 25 minutos.
- Cocina la cebolla en el aceite de oliva a fuego bajo 8 minutos. Apaga, añade el vinagre y las aceitunas y mezcla con la yuca.
- Fríe el cerdo a fuego medio 12 a 15 minutos, hasta que dore y llegue a 145 °F por dentro.
- Sirve con la yuca.
# arroz-tocineta | Arroz con tocineta y cebolla | ac | 35 | pr eco | Con pocos ingredientes y mucho sabor. | mamposteao
> arroz 2, tocineta 8, cebolla 2, ajo 2, sal 1
- Dora la tocineta picada en el caldero. Deja unas 2 cucharadas de la grasa.
- Añade la cebolla y el ajo y cocina 6 minutos, hasta que la cebolla dore.
- Echa el arroz, la sal y 3 tazas de agua. Cuando baje el agua, tapa y cocina a fuego bajo 20 minutos.
# arroz-chorizo | Arroz con chorizo a la criolla | ac | 35 | pr eco | Al estilo del arroz con longaniza. | arroz-salchichas
> arroz 2, chorizo 8, sofrito 3, salsa-tomate 0.5, sazon 1, aceitunas 3, aceite 1, sal 0.5
- Dora el chorizo en ruedas en el caldero. Añade el sofrito, el sazón y las aceitunas.
- Agrega la salsa, el arroz, la sal y 3 tazas de agua.
- Cuando baje el agua, mueve una vez, tapa y cocina a fuego bajo 20 minutos.
# asopao-camarones | Asopao de camarones | ac | 40 | pr | Caldoso, para servir bien caliente. | asopao
> camarones 1.5, arroz 1, sofrito 3, salsa-tomate 1, pimiento 1, ajo 3, aceitunas 3, sazon 1, cilantro 0.25, aceite 2, sal 1
- Sofríe el sofrito, el ajo y el pimiento en el aceite. Añade la salsa, el sazón y las aceitunas.
- Agrega 7 tazas de agua, la sal y el arroz. Cocina a fuego medio 20 minutos.
- Echa los camarones y cocina 3 a 4 minutos, hasta que estén rosados. Sirve con cilantro.
# asopao-gandules | Asopao de gandules con bollitas de plátano | ac | 50 | pr eco | Sin carne y bien llenador. | asopao
> gandules 2, arroz 0.75, platanos 2, sofrito 3, salsa-tomate 0.5, calabaza 0.5, sazon 1, cilantro 0.25, ajo 2, aceite 2, sal 1
- Sofríe el sofrito en el aceite. Añade la salsa, el sazón, los gandules, la calabaza en cubos, 7 tazas de agua y la sal.
- Ralla los plátanos, mézclalos con el ajo y una pizca de sal y forma bolitas.
- Cuando hierva, echa las bolitas y cocina 10 minutos. Añade el arroz y cocina 20 minutos más.
- Termina con cilantro.
# relleno-papa | Rellenos de papa | ac | 60 | pr eco | Dorados, con carne molida adentro. | albondigas
> papas 2.5, carne-molida 0.75, sofrito 2, salsa-tomate 0.5, huevos 1, maicena 4, adobo 1, aceite 10, sal 1
- Hierve las papas 18 minutos, escúrrelas bien y májalas con la sal, el huevo y 2 cucharadas de maicena. Enfría la masa.
- Dora la carne hasta que no quede rosada. Añade el sofrito, el adobo y la salsa y cocina hasta que seque.
- Forma bolas con la masa, rellénalas con la carne y pásalas por maicena.
- Fríelas a fuego medio-alto 4 a 5 minutos, volteándolas, hasta dorar.
# coditos-atun | Ensalada de coditos con atún | ac | 25 | pr eco | Fría, de fiesta o de playa. | ensaladilla
> macarrones 0.75, atun 2, mayonesa 6, pimiento 1, cebolla 0.5, huevos 2, aceitunas 3, sal 1
- Hierve la pasta en agua con sal según el paquete. Enjuágala con agua fría y escúrrela.
- Hierve los huevos 10 minutos, enfríalos y pícalos.
- Mezcla todo con el atún escurrido y la mayonesa. Enfría antes de servir.
# pinon | Piñón con habichuelas tiernas | ac | 60 | pr | Capas de amarillo, carne y huevo. | pastelon
> maduros 5, carne-molida 1, habichuelas-tiernas 1.5, huevos 4, sofrito 3, salsa-tomate 1, queso 1, adobo 1, aceite 6
- Corta los maduros en tajadas a lo largo y fríelos hasta dorar.
- Dora la carne hasta que no quede rosada. Añade el sofrito, el adobo, la salsa y las habichuelas tiernas y cocina 10 minutos.
- En un molde pon huevo batido, maduros, carne y queso. Repite las capas y termina con maduros y huevo.
- Hornea a 350 °F 30 minutos, hasta que el huevo cuaje.
# ropa-vieja | Ropa vieja boricua | ac | 130 | pr | Carne que se deshace, en salsa criolla. | carne-guisada
> carne-guisar 2, sofrito 3, salsa-tomate 1, pimiento 2, cebolla 1, ajo 4, aceitunas 4, adobo 1, sazon 1, aceite 2
- Cubre la carne con agua y cocínala tapada a fuego bajo 1 hora y 45 minutos, hasta que se deshebre. Guarda una taza del caldo.
- Desmenuza la carne con dos tenedores.
- Sofríe la cebolla, el pimiento, el ajo y el sofrito en el aceite. Añade la salsa, el sazón, el adobo y las aceitunas.
- Mezcla con la carne y el caldo y cocina 15 minutos.
# alcapurrias | Alcapurrias de carne | ac | 75 | pr | Como las del friquitín, hechas en casa. | tostones-pollo
> guineos-verdes 8, yautia 1, carne-molida 0.75, sofrito 3, salsa-tomate 0.5, sazon 2, adobo 1, aceite 12, sal 1
- Pela y ralla los guineos y la yautía. Mezcla con un sobre de sazón, la sal y 2 cucharadas de aceite. Enfría la masa 30 minutos.
- Dora la carne hasta que no quede rosada. Añade el sofrito, el adobo, el otro sazón y la salsa y cocina hasta que seque.
- Extiende masa en papel aceitado, rellena con carne y dale forma alargada.
- Fríelas a 350 °F 8 a 10 minutos, volteándolas, hasta que la masa esté cocida por dentro.
# pastel-caldero | Pastel al caldero | ac | 90 | pr | Sabor a pasteles sin amarrar ninguno. | sancocho
> guineos-verdes 8, yautia 1, calabaza 0.5, cerdo 1.5, garbanzos 1, sofrito 4, aceitunas 4, sazon 2, adobo 1, caldo-pollo 2, aceite 4, sal 1
- Dora el cerdo sazonado en el aceite. Añade el sofrito, las aceitunas, los garbanzos y el caldo. Tapa y cocina 35 minutos, hasta que ablande. Si no tienes caldo, usa agua.
- Ralla o licúa los guineos, la yautía y la calabaza con el sazón y la sal.
- Echa la masa al caldero y mezcla. Tapa y cocina a fuego bajo 35 a 40 minutos, moviendo a menudo, hasta que espese y cambie de color.
# pechuga-empanada | Pechuga empanada con papas fritas | ac | 40 | pr eco | Crujiente, favorita de los nenes. | tostones-pollo
> pechuga 1.5, empanizador 1.5, huevos 2, papas 2, adobo 1, aceite 12, sal 0.5
- Abre la pechuga en filetes finos y sazónala. Pásala por huevo batido y pan rallado.
- Corta las papas en palitos, sécalas y fríelas 8 a 10 minutos.
- Fríe la pechuga a fuego medio 3 a 4 minutos por lado, hasta 165 °F por dentro.
# bistec-empanado | Bistec empanado | ac | 25 | pr eco | Fino, dorado y con limón. | bistec-encebollado
> bistec 1.25, empanizador 1.5, huevos 2, ajo 2, limon 1, adobo 1, aceite 8
- Aplana el bistec y sazónalo con adobo y ajo.
- Pásalo por huevo batido y pan rallado.
- Fríelo 3 a 4 minutos por lado, hasta 145 °F por dentro. Sirve con limón.
# fricase-pollo | Fricasé de pollo | ac | 60 | pr eco | Con papas, aceitunas y salsa espesa. | pollo-guisado
> pollo 3, papas 1.5, sofrito 4, salsa-tomate 1, pimiento 1, cebolla 1, aceitunas 5, vinagre 1, oregano 1, adobo 1.5, aceite 2
- Sazona el pollo con adobo, orégano y vinagre. Dóralo en el aceite 4 minutos por lado.
- Añade el sofrito, la cebolla y el pimiento y cocina 3 minutos. Agrega la salsa, las aceitunas y una taza de agua.
- Tapa y cocina a fuego bajo 20 minutos. Añade las papas y cocina 20 a 25 minutos más, hasta que el pollo llegue a 165 °F por dentro.
`;
const PROTE = [['pollo', ['pollo', 'pechuga', 'pollo-asado']], ['res', ['carne-molida', 'bistec', 'churrasco', 'carne-guisar', 'corned-beef']], ['cerdo', ['chuletas', 'pernil', 'cerdo', 'salchichas', 'chorizo', 'salami']],
  ['mar', ['pescado', 'chillo', 'salmon', 'bacalao', 'camarones', 'atun']], ['pavo', ['pavo-molido', 'pavo']], ['granos', ['habichuelas', 'habichuelas-negras', 'garbanzos', 'lentejas', 'gandules', 'tofu']], ['huevo', ['huevos']]];

// Por receta: qué más se puede dejar fuera (LIBRE) y qué condimento o vegetal sí hace falta (CLAVE).
const LIBRE = { 'avena-berries': 'canela', 'batida-tropical': 'china guineos', 'batida-frutas': 'avena', 'revoltillo': 'leche', 'tostadas-francesas': 'fresas', 'mallorca': 'huevos', 'frittata': 'leche', 'huevos-rancheros': 'habichuelas-negras', 'burrito-desayuno': 'papas', 'bowl-frutas': 'manzana', 'shakshuka': 'espinaca', 'arroz-habichuelas': 'papas', 'mamposteao': 'tocineta', 'pescado-viandas': 'batata platanos', 'sancocho': 'yautia', 'carne-guisada': 'pan-criollo', 'serenata': 'huevos', 'sopa-pollo-fideos': 'papas', 'garbanzos-guisados': 'papas pan-criollo', 'pernil-papas': 'huevos', 'salmon-esparragos': 'papas', 'ensalada-cesar': 'pan', 'salteado-pollo': 'espinaca', 'lentejas': 'papas tomate-triturado', 'hamburguesas': 'papas queso-lonjas', 'sopa-vegetales': 'calabacin macarrones habichuelas', 'crema-calabaza': 'pan-criollo', 'sandwich-club': 'queso-lonjas', 'albondigas': 'huevos arroz', 'tofu-salteado': 'habichuelas-tiernas', 'ensalada-griega': 'pan-criollo', 'frijoles-co': 'tocineta platanos', 'arroz-coco': 'platanos', 'lentejas-co': 'papas', 'sudado': 'yuca', 'gazpacho': 'pan', 'bacalao-tomate': 'pan-criollo', 'purgatorio': 'pan-criollo', 'pollo-parmesana': 'pasta', 'bistec-mexicana': 'habichuelas-negras', 'sopa-tortilla': 'tomate-triturado', 'enchiladas': 'tomate-triturado', 'tinga': 'tomate-triturado', 'pozole': 'tomate-triturado', 'camarones-diabla': 'habichuelas-negras', 'ricotta-miel': 'fresas' };
const CLAVE = { 'avena-calabaza': 'calabaza', 'revoltillo-espinaca': 'tomate', 'batata-huevo': 'aguacate', 'panqueques-platano': 'polvo-hornear', 'pan-calabacin': 'zanahoria miel polvo-hornear', 'yogur-tropical': 'yogur', 'panqueques': 'harina polvo-hornear', 'domplines': 'harina polvo-hornear queso-pais', 'amarillos-queso-huevo': 'queso-pais', 'arroz-leche': 'azucar', 'yuca-huevo': 'cebolla',
  'pechuga-guineitos': 'cebolla vinagre', 'salmon-yuca': 'ajo', 'sopa-calabaza-pollo': 'calabaza', 'pescado-escabeche': 'cebolla vinagre', 'ensalada-gandules': 'aguacate', 'pavo-calabaza': 'calabaza', 'pollo-batata': 'cebolla', 'ensalada-pollo-aguacate': 'lechuga aguacate', 'churrasco-mofongo': 'ajo', 'churrasco-setas': 'setas crema', 'carne-frita-escabeche': 'cebolla vinagre', 'arroz-tocineta': 'cebolla', 'coditos-atun': 'mayonesa', 'pinon': 'habichuelas-tiernas', 'relleno-papa': 'maicena',
  'omelette': 'aguacate tomate', 'frittata': 'tomate', 'yogur-granola': 'yogur', 'bowl-frutas': 'yogur', 'muffins-guineo': 'harina polvo-hornear', 'crema-maiz': 'azucar', 'farina': 'azucar canela', 'mangu': 'cebolla queso-pais', 'arepas': 'queso', 'tostada-aguacate': 'aguacate', 'quesadilla-huevo': 'queso', 'quesadillas-pollo': 'queso', 'crema-calabaza': 'calabaza', 'pimientos-rellenos': 'pimiento', 'alfredo-brocoli': 'crema parmesano', 'macarrones-queso': 'queso', 'ensalada-cesar': 'lechuga', 'ensalada-griega': 'lechuga', 'ensalada-atun': 'lechuga', 'wrap-pollo': 'lechuga', 'caprese': 'tomate', 'bowl-quinoa': 'aguacate', 'pan-tomate': 'tomate', 'gazpacho': 'tomate', 'bruschetta-huevo': 'tomate', 'risotto': 'setas parmesano', 'carbonara': 'parmesano', 'pavo-lechuga': 'lechuga', 'curry-garbanzos': 'curry', 'salteado-pollo': 'soya', 'tofu-salteado': 'soya', 'arroz-frito': 'soya', 'pollo-ajillo': 'ajo', 'camarones-ajillo': 'ajo', 'mofongo-pollo': 'ajo', 'mofongo-camarones': 'ajo', 'pollo-limon': 'limon', 'bistec-encebollado': 'cebolla', 'papas-chorreadas': 'queso tomate', 'pericos': 'tomate cebolla', 'bistec-mexicana': 'tomate', 'torrijas': 'azucar canela', 'ensaladilla': 'mayonesa guisantes', 'espagueti-do': 'salsa-tomate', 'pasta-marinara': 'tomate albahaca', 'pan-queso-huevo': 'queso-pais', 'ricotta-miel': 'miel', 'chilaquiles': 'queso', 'paella': 'pimiento', 'chili': 'queso', 'pizza': 'aceitunas', 'avena-canela': 'canela' };

export function preparar(r) {
  const libre = (LIBRE[r.id] || '').split(' '), clave = (CLAVE[r.id] || '').split(' ');
  // En las recetas de la IA todo es necesario, salvo los condimentos.
  if (r.mia) r.omite = (r.op || []).filter(i => r.ing.some(x => x[0] === i));
  else r.omite = r.ing.map(([i]) => i).filter(i => !clave.includes(i) && (ING[i].b || libre.includes(i) || (!r.ia && OMISIBLES.includes(i))));
  r.marcas = [...new Set(r.ing.map(([i]) => ING[i].m).join(''))].join('').replace('b', '');
  r.prot = PROTE.find(([, l]) => r.ing.some(([i]) => l.includes(i)))?.[0] || 'vegetal';
  r.costo = r.ing.reduce((s, [i, q]) => s + q / ING[i].q * ING[i].p, 0) / 4;
  return r;
}
export const RECETAS = {};
for (const b of TEXTO.trim().split(/^# /m).filter(Boolean)) {
  const [cab, ing, ...pasos] = b.trim().split('\n');
  const [id, n, mom, min, tags, desc, foto = id] = cab.split('|').map(s => s.trim());
  RECETAS[id] = preparar({ id, n, mom, min: +min, tags: tags.split(' ').filter(Boolean), desc, foto,
    ing: ing.slice(2).split(', ').map(x => { const i = x.lastIndexOf(' '); const k = x.slice(0, i); if (!ING[k]) throw Error(`${id}: ingrediente ${k}`); return [k, +x.slice(i + 1)]; }),
    pasos: pasos.map(p => p.slice(2)) });
}
