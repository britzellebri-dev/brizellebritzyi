// Recetario. Cantidades para 4 porciones.
// # id | nombre | momentos (d desayuno, a almuerzo, c cena) | minutos | etiquetas | descripción
// Etiquetas: pr criolla, sano, eco económica, nc casi sin cocinar
// > ingrediente cantidad, ...   - paso
import { ING } from './ingredientes.js';
const TEXTO = `
# avena | Avena cremosa con fresas | d | 10 | sano eco | Cremosa, tibia y lista antes de que cuele el café.
> avena 2, leche 4, fresas 1.5, canela 1, miel 2, sal 0.25
- Calienta la leche con la canela y la sal a fuego medio hasta que empiece a humear.
- Añade la avena y cocina 5 minutos, moviendo, hasta que espese.
- Sirve y termina con las fresas picadas y la miel.
# avena-berries | Avena con berries y leche vegetal | d | 10 | sano eco | Sin lácteos y con mucha fibra.
> avena 2, leche-vegetal 4, berries 1.5, azucar 2, canela 1, sal 0.25
- Calienta la leche vegetal con la canela y la sal.
- Añade la avena y cocina 5 minutos, moviendo.
- Endulza, sirve y termina con los berries.
# batida-tropical | Batida tropical de mango y piña | d | 5 | sano nc | Vegana, dulce y con sabor a isla.
> mango 2, pina 1, china 2, guineos 2, leche-coco 1
- Pela el mango y los guineos. Exprime las chinas.
- Licúa todo con una taza de hielo 1 minuto.
- Sirve enseguida.
# revoltillo | Revoltillo con jamón y tostadas | d | 12 | pr eco | El desayuno de siempre, suave y rendidor.
> huevos 8, jamon 4, queso 0.5, leche 0.25, mantequilla 2, pan 8, sal 0.5, pimienta 0.25
- Bate los huevos con la leche, la sal y la pimienta. Pica el jamón.
- Derrite la mantequilla a fuego medio-bajo y dora el jamón 2 minutos.
- Añade los huevos y mueve despacio hasta que cuajen, unos 4 minutos.
- Incorpora el queso, apaga y sirve sobre el pan tostado.
# tostadas-francesas | Tostadas francesas con fresas | d | 20 | | Doradas por fuera, suaves por dentro.
> pan 8, huevos 3, leche 0.75, canela 1, vainilla 1, mantequilla 2, fresas 1.5, miel 3
- Bate los huevos con la leche, la canela y la vainilla.
- Remoja cada rebanada de pan unos segundos por lado.
- Dora en mantequilla a fuego medio, 3 minutos por lado.
- Sirve con las fresas y un hilo de miel.
# pancakes-guineo | Pancakes de avena y guineo | d | 20 | sano eco | Sin harina: solo guineo, avena y huevo.
> guineos 4, avena 2, huevos 3, leche 0.5, polvo-hornear 2, canela 1, mantequilla 1, miel 2
- Licúa 3 guineos con la avena, los huevos, la leche, el polvo de hornear y la canela.
- Deja reposar la mezcla 5 minutos para que espese.
- Cocina porciones de un cuarto de taza en sartén con mantequilla, 2 minutos por lado.
- Sirve con el guineo restante en ruedas y miel.
# sandwich-desayuno | Sándwich de huevo, jamón y queso | d | 12 | eco | Para comer en la mesa o de camino al trabajo.
> pan 8, huevos 4, jamon 4, queso-lonjas 4, tomate 1, mantequilla 2
- Tuesta el pan con un poco de mantequilla.
- Fríe los huevos y calienta el jamón en la misma sartén.
- Coloca el queso sobre el huevo caliente para que se derrita.
- Arma los sándwiches con el tomate en ruedas.
# crema-maiz | Crema de maíz de la abuela | d | 15 | pr eco | Dulce, con canela: sabor de casa.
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
# tortilla-espanola | Tortilla española | dc | 35 | eco | Papas y huevo: poco dinero, mucho sabor.
> papas 1.5, huevos 8, cebolla 1, aceite-oliva 5, sal 1
- Pela y corta las papas en láminas finas y la cebolla en tiras.
- Cocínalas en el aceite a fuego medio-bajo 15 minutos, sin dorar. Escurre.
- Bate los huevos con la sal, mezcla con las papas y reposa 5 minutos.
- Cuaja en la sartén 5 minutos, voltea con un plato y cocina 3 minutos más.
# omelette | Omelette con aguacate y tomate | d | 15 | sano | Proteína y vegetales para arrancar con energía.
> huevos 8, aguacate 1, tomate 2, queso 0.5, mantequilla 1, sal 0.5, pimienta 0.25
- Bate los huevos con sal y pimienta.
- Cuaja un cuarto de la mezcla en sartén con mantequilla, 2 minutos.
- Añade queso, dobla y cocina 1 minuto más. Repite con el resto.
- Sirve con el aguacate y el tomate en lascas.
# frittata | Frittata de espinaca y tomate | dc | 25 | sano | Todo en una sartén, del fogón a la mesa.
> huevos 8, espinaca 3, tomate 1, cebolla 0.5, queso 0.75, leche 0.25, aceite-oliva 1, sal 0.5
- Sofríe la cebolla en el aceite 3 minutos y añade la espinaca hasta que baje.
- Bate los huevos con la leche, la sal y el queso, y vierte en la sartén.
- Coloca el tomate en ruedas por encima.
- Tapa y cocina a fuego bajo 12 minutos, hasta que cuaje el centro.
# yogur-granola | Parfait de yogur, granola y berries | d | 5 | sano nc | Cinco minutos, cero fogones.
> yogur 3, granola 1.5, berries 2, miel 2
- Reparte la mitad del yogur en cuatro vasos.
- Añade una capa de granola y otra de berries.
- Repite las capas y termina con la miel.
# batida-frutas | Batida de fresa y guineo | d | 5 | sano nc eco | Desayuno en un vaso.
> guineos 3, fresas 2, leche 3, avena 0.5, miel 1
- Pon todos los ingredientes en la licuadora.
- Licúa 1 minuto, hasta que quede cremosa.
- Sirve bien fría.
# tostada-aguacate | Tostada de aguacate con huevo | d | 12 | sano | Crujiente, cremosa y completa.
> pan 4, aguacate 2, huevos 4, limon 0.5, aceite-oliva 1, sal 0.5, pimienta 0.25
- Tuesta el pan.
- Maja el aguacate con el limón, la sal y la pimienta.
- Cocina los huevos fritos o escalfados.
- Unta el aguacate y corona cada tostada con un huevo.
# huevos-rancheros | Huevos rancheros | d | 20 | | Con habichuelas negras, maíz y salsa.
> tortillas-maiz 8, huevos 8, habichuelas-negras 1, salsa-mexicana 1, maiz 0.5, tomate 1, queso 0.5, aceite 2, cilantro 0.25
- Calienta las habichuelas con el maíz y la mitad de la salsa.
- Dora las tortillas en un poco de aceite, 30 segundos por lado.
- Fríe los huevos.
- Arma: tortilla, habichuelas, huevo, tomate, salsa, queso y cilantro.
# mangu | Mangú con cebolla y queso | d | 30 | pr eco | Plátano majado y cebollitas curtidas.
> platanos 4, cebolla 1, vinagre 3, mantequilla 3, queso-pais 6, aceite 1, sal 1
- Hierve los plátanos pelados en agua con sal 20 minutos, hasta que ablanden.
- Mientras, sofríe la cebolla en aceite 3 minutos, añade el vinagre y apaga.
- Maja los plátanos con la mantequilla y un poco del agua de cocción.
- Sirve con la cebolla y el queso dorado en la sartén.
# burrito-desayuno | Burrito de desayuno | d | 20 | | Hazlos el domingo y congela para la semana.
> tortillas 4, huevos 6, papas 0.75, pimiento 1, tomate 1, queso 0.75, aceite 2, adobo 0.5
- Corta la papa en cubos pequeños y dórala con el adobo en aceite, 10 minutos.
- Añade el pimiento y el tomate picados, 3 minutos.
- Incorpora los huevos batidos y mueve hasta que cuajen.
- Rellena las tortillas con la mezcla y el queso, y enrolla.
# arepas | Arepas de maíz con queso | d | 25 | eco | Masa, plancha y queso derretido.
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
# papas-huevo | Papas salteadas con jamón y huevo | d | 25 | eco | Una sartén, desayuno completo.
> papas 1.5, jamon 6, cebolla 1, pimiento 1, huevos 4, aceite 3, adobo 0.5
- Corta las papas en cubos pequeños y cocínalas tapadas con aceite 12 minutos.
- Añade la cebolla, el pimiento y el jamón picados, y el adobo. Dora 6 minutos.
- Fríe los huevos aparte.
- Sirve las papas con el huevo encima.
# shakshuka | Shakshuka con espinaca | dc | 25 | sano eco | Huevos escalfados en salsa de tomate con especias.
> tomate-triturado 1, huevos 6, espinaca 2, cebolla 1, pimiento 1, ajo 3, comino 1, aceite-oliva 2, sal 0.5
- Sofríe la cebolla, el pimiento y el ajo en el aceite 5 minutos.
- Añade el comino, el tomate y la sal. Cocina 8 minutos.
- Incorpora la espinaca, haz huecos y echa un huevo en cada uno.
- Tapa y cocina 6 minutos, hasta que cuajen las claras.
# tostada-mani | Tostada de maní y guineo | d | 5 | nc eco | Dulce, saladita y lista en cinco minutos.
> pan 8, mani 8, guineos 2, canela 0.5
- Tuesta el pan.
- Unta la mantequilla de maní.
- Coloca el guineo en ruedas y espolvorea la canela.
# quesadilla-huevo | Quesadilla de huevo y chorizo | d | 15 | | Crujiente y con mucho queso.
> tortillas 4, huevos 5, chorizo 4, queso 1, tomate 1, aceite 1
- Dora el chorizo picado 3 minutos.
- Añade los huevos batidos y cuájalos.
- Rellena media tortilla con la mezcla, el queso y el tomate, y dobla.
- Dora 2 minutos por lado.
# bowl-frutas | Bowl de frutas con yogur | d | 5 | sano nc | Fresco y ligero, con la fruta que haya.
> guineos 2, fresas 1.5, manzana 1, yogur 2, miel 1
- Lava y pica las frutas.
- Reparte el yogur en cuatro platos hondos.
- Coloca las frutas por encima y termina con la miel.
# muffins-guineo | Muffins de avena y guineo | d | 35 | eco | Aprovecha los guineos que se están pasando.
> guineos 3, avena 1.5, harina 1, huevos 2, leche 0.5, aceite 4, azucar 5, polvo-hornear 2, canela 1
- Precalienta el horno a 375 °F y engrasa un molde de 12 muffins.
- Maja los guineos y mezcla con huevos, leche, aceite y azúcar.
- Añade la avena, la harina, el polvo de hornear y la canela sin batir de más.
- Hornea 18 a 20 minutos.
# arroz-habichuelas | Arroz con habichuelas guisadas | ac | 40 | pr eco sano | El plato de la casa, con papa y calabaza.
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
# pollo-guisado | Pollo guisado con papas | ac | 50 | pr eco | Salsa espesa para bañar el arroz.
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
# pastelon | Pastelón de plátano maduro | ac | 60 | pr | Dulce y salado en capas. Rinde para mañana.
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
# arroz-con-pollo | Arroz con pollo | ac | 55 | pr eco | Todo en un caldero. Domingo cualquier día.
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
# carne-guisada | Carne guisada con vegetales | ac | 90 | pr | Se cocina lento y sin que la vigiles.
> carne-guisar 1.5, papas 1, zanahoria 3, sofrito 4, salsa-tomate 1, sazon 1, aceitunas 2, adobo 1, aceite 2, pan-criollo 0.5
- Adoba la carne y dórala en el aceite por tandas.
- Añade sofrito, salsa, sazón y aceitunas, 3 minutos.
- Cubre con 3 tazas de agua, tapa y cocina a fuego bajo 55 minutos.
- Añade papas y zanahorias, 20 minutos más, hasta que espese.
- Sirve con pan.
# asopao | Asopao de pollo | ac | 45 | pr eco | Abrazo en plato hondo para días de lluvia.
> pollo 1.75, arroz 1, sofrito 4, salsa-tomate 1, caldo-pollo 4, guisantes 0.75, aceitunas 2, cilantro 0.5, adobo 1, aceite 1
- Adoba el pollo y dóralo en el aceite.
- Añade sofrito y salsa, 3 minutos.
- Echa el caldo y 3 tazas de agua. Cocina tapado 20 minutos.
- Añade el arroz y las aceitunas, 18 minutos, moviendo de vez en cuando.
- Incorpora guisantes y cilantro, y sirve enseguida.
# sancocho | Sancocho | ac | 90 | pr | Viandas, carne y maíz. Una olla para dos días.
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
# pollo-horno | Pollo al horno con papas | ac | 60 | eco | Una bandeja y el horno hace el trabajo.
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
# camarones-ajillo | Camarones al ajillo | ac | 25 | pr | Ajo, mantequilla y listo.
> camarones 1.5, ajo 8, mantequilla 3, aceite-oliva 2, limon 1, cilantro 0.25, arroz 2, sal 1
- Pon a hacer el arroz blanco.
- Calienta la mantequilla y el aceite y cocina el ajo picado 1 minuto, sin quemar.
- Añade los camarones con sal, 2 minutos por lado.
- Termina con limón y cilantro, y sirve con el arroz.
# tostones-pollo | Pollo frito con tostones | ac | 45 | pr | Crujiente por partida doble.
> pollo 2.5, platanos 3, adobo 1, ajo 3, harina 1, aceite 12, limon 1, mayonesa 3, ketchup 2
- Adoba el pollo con ajo, adobo y limón. Reposa 10 minutos.
- Pásalo por harina y fríelo a 350 °F unos 14 minutos, hasta 165 °F por dentro.
- Fríe los plátanos en trozos, aplástalos y vuelve a freír.
- Mezcla mayonesa y ketchup para la salsa.
# chillo-frito | Chillo frito con tostones | ac | 40 | pr | Como en el kiosko, frente al mar.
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
# garbanzos-guisados | Garbanzos guisados con chorizo | ac | 30 | pr eco | Cucharón, pan y silencio en la mesa.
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
# salmon-esparragos | Salmón al horno con espárragos | ac | 30 | sano | Elegante, sano y en una sola bandeja.
> salmon 1.5, esparragos 1, papas 1, limon 1, ajo 3, aceite-oliva 3, sal 1, pimienta 0.5
- Hornea las papas en cubos pequeños con 1 cucharada de aceite a 425 °F por 15 minutos.
- Añade a la bandeja el salmón y los espárragos con ajo, sal, pimienta y aceite.
- Hornea 12 minutos, hasta que el salmón llegue a 145 °F.
- Termina con limón.
# ensalada-cesar | Ensalada César con pollo | ac | 20 | sano | Fresca y con proteína.
> pechuga 1.25, lechuga 2, aderezo-cesar 8, parmesano 0.5, pan 3, aceite-oliva 2, adobo 0.5
- Sazona el pollo con adobo y cocínalo 6 minutos por lado, hasta 165 °F.
- Tuesta el pan en cubos con el aceite.
- Mezcla la lechuga con el aderezo y el parmesano.
- Corta el pollo y sírvelo encima con los crutones.
# tacos-carne | Tacos de carne | ac | 20 | | Noche de tacos: cada cual arma el suyo.
> carne-molida 1.25, tortillas-maiz 12, tomate 2, lechuga 0.5, queso 1, aguacate 1, comino 1, adobo 1, salsa-mexicana 0.5
- Dora la carne con comino y adobo, 8 minutos, hasta 160 °F.
- Calienta las tortillas en sartén seca.
- Pica la lechuga, el tomate y el aguacate.
- Lleva todo a la mesa y arma los tacos con queso y salsa.
# bolonesa | Espagueti a la boloñesa | ac | 35 | eco | Clásico que nunca falla.
> pasta 1, carne-molida 1, salsa-pasta 3, cebolla 1, ajo 3, zanahoria 1, aceite-oliva 1, parmesano 0.25, sal 1
- Sofríe la cebolla, el ajo y la zanahoria rallada 4 minutos.
- Añade la carne y dórala 6 minutos.
- Incorpora la salsa y cocina 15 minutos a fuego bajo.
- Hierve la pasta en agua con sal, escurre, mezcla y sirve con parmesano.
# pasta-marinara | Espagueti con tomate y albahaca | ac | 20 | eco | Cuando no hay ganas ni presupuesto.
> pasta 1, salsa-pasta 2.5, tomate 2, ajo 4, albahaca 0.5, aceite-oliva 3, parmesano 0.5, sal 1
- Hierve la pasta en agua con sal. Guarda ½ taza del agua.
- Dora el ajo en el aceite 1 minuto y añade el tomate en cubos, 4 minutos.
- Añade la salsa y cocina 5 minutos.
- Mezcla con la pasta y un poco del agua. Termina con albahaca y parmesano.
# alfredo-brocoli | Fettuccine Alfredo con brócoli | ac | 25 | | Cremoso y con su vegetal incluido.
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
# chili | Chili con carne y queso | ac | 40 | eco | Rinde, se congela y sabe mejor al otro día.
> carne-molida 1, habichuelas 2, tomate-triturado 1, cebolla 1, pimiento 1, ajo 3, comino 2, queso 0.5, aceite 1, sal 1
- Dora la carne en el aceite 6 minutos.
- Añade cebolla, pimiento, ajo y comino, 4 minutos.
- Incorpora tomate, habichuelas escurridas, sal y 1 taza de agua.
- Cocina 25 minutos a fuego bajo y sirve con queso.
# lentejas | Sopa de lentejas | ac | 40 | sano eco | Hierro, fibra y casi ningún gasto.
> lentejas 1.5, zanahoria 2, papas 0.5, cebolla 1, ajo 3, tomate-triturado 0.5, comino 1, caldo-vegetal 4, aceite-oliva 2, sal 1
- Sofríe cebolla, ajo y zanahoria en el aceite 5 minutos.
- Añade comino, tomate y lentejas lavadas.
- Echa el caldo y 2 tazas de agua. Cocina 20 minutos.
- Añade la papa en cubos, 12 minutos más, y ajusta la sal.
# quesadillas-pollo | Quesadillas de pollo | ac | 15 | eco | Con pollo asado del supermercado salen en 15 minutos.
> tortillas 6, pollo-asado 0.5, queso 2, pimiento 1, salsa-mexicana 0.75, aguacate 1, aceite 1
- Desmenuza el pollo y pica el pimiento.
- Rellena media tortilla con pollo, queso y pimiento, y dobla.
- Dora en sartén con un poco de aceite, 2 minutos por lado.
- Corta y sirve con salsa y aguacate.
# hamburguesas | Hamburguesas caseras | ac | 25 | | Mejores que las de la calle.
> carne-molida 1.25, pan-hamburguesa 4, queso-lonjas 4, lechuga 0.25, tomate 1, cebolla 0.5, ketchup 4, mostaza 2, adobo 1, papas 1.5, aceite 3
- Hornea las papas en bastones con aceite a 425 °F por 25 minutos.
- Sazona la carne con adobo y forma 4 hamburguesas.
- Cocínalas 4 minutos por lado, hasta 160 °F, y derrite el queso encima.
- Arma con lechuga, tomate, cebolla, ketchup y mostaza.
# pizza | Pizza casera de jamón y aceitunas | ac | 25 | | Viernes resuelto.
> masa-pizza 1, salsa-pasta 0.75, mozzarella 2, jamon 5, aceitunas 4, oregano 1, aceite-oliva 1
- Precalienta el horno a 475 °F.
- Estira la masa en una bandeja aceitada.
- Cubre con salsa, queso, jamón y aceitunas.
- Hornea 13 minutos, hasta que dore, y termina con orégano.
# sopa-vegetales | Minestrone de vegetales | ac | 35 | sano eco | Para vaciar la gaveta de los vegetales.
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
# ensalada-atun | Ensalada verde con atún | ac | 10 | sano nc eco | Abrir, mezclar y comer.
> atun 3, lechuga 1.5, tomate 2, pepino 1, cebolla 0.25, limon 1, aceite-oliva 3, sal 0.5
- Lava y trocea la lechuga.
- Pica tomate, pepino y cebolla.
- Escurre el atún y repártelo por encima.
- Aliña con limón, aceite y sal.
# wrap-pollo | Wrap de pollo y vegetales | ac | 10 | sano nc | Con pollo asado ya hecho.
> tortillas 4, pollo-asado 0.5, lechuga 0.5, tomate 1, zanahoria 1, queso 0.5, mayonesa 3, limon 0.5
- Desmenuza el pollo y mezcla con mayonesa y limón.
- Pica la lechuga y el tomate, y ralla la zanahoria.
- Reparte todo sobre las tortillas con el queso.
- Enrolla apretado y corta a la mitad.
# lasagna | Lasaña de carne | ac | 70 | | Hazla un día y come dos.
> lasagna 9, carne-molida 1, salsa-pasta 3, ricotta 2, mozzarella 2, parmesano 0.25, huevos 1, cebolla 1, ajo 3, aceite-oliva 1
- Dora la carne con cebolla y ajo; añade la salsa, 10 minutos.
- Hierve las láminas según el paquete.
- Mezcla la ricotta con el huevo.
- Arma capas de salsa, pasta, ricotta y mozzarella.
- Hornea tapada a 375 °F por 30 minutos y destapada 15 más.
# tacos-pescado | Tacos de pescado | ac | 25 | sano | Con repollo crujiente y limón.
> pescado 1.25, tortillas-maiz 12, repollo 2, limon 2, cilantro 0.5, mayonesa 3, comino 1, adobo 1, aceite 2
- Sazona el pescado con comino y adobo.
- Cocínalo en el aceite 4 minutos por lado.
- Mezcla repollo, limón, cilantro y mayonesa.
- Arma los tacos en tortillas calientes.
# pollo-limon | Pechuga al limón con brócoli | ac | 25 | sano | Ligera pero con sabor.
> pechuga 1.5, brocoli 4, habichuelas-tiernas 1.5, limon 2, ajo 4, aceite-oliva 3, oregano 1, sal 1
- Sazona las pechugas con ajo, orégano, sal y la ralladura de 1 limón.
- Cocínalas en el aceite 6 minutos por lado, hasta 165 °F.
- Cocina el brócoli y las habichuelas tiernas al vapor 5 minutos.
- Exprime limón sobre todo y sirve.
# pimientos-rellenos | Pimientos rellenos | ac | 50 | sano | Arroz, carne y vegetales en su propio envase.
> pimiento 4, pavo-molido 1, arroz 0.75, sofrito 2, salsa-tomate 1, queso 0.5, cebolla 0.5, adobo 1, aceite 1
- Cocina el arroz. Precalienta el horno a 375 °F.
- Dora el pavo con cebolla, sofrito y adobo, 8 minutos.
- Mezcla con el arroz y la salsa.
- Rellena los pimientos, hornéalos tapados 25 minutos y destapados con queso 8 más.
# crema-calabaza | Crema de calabaza | ac | 30 | sano eco | Sedosa, ligera y reconfortante.
> calabaza 2, cebolla 1, ajo 3, leche-coco 1, caldo-vegetal 3, aceite-oliva 2, sal 1, pan-criollo 0.5
- Sofríe cebolla y ajo 4 minutos.
- Añade calabaza en cubos y caldo. Cocina 18 minutos.
- Licúa con la leche de coco hasta que quede sedosa.
- Ajusta la sal y sirve con pan tostado.
# fajitas | Fajitas de pollo | ac | 25 | sano | Pimientos, cebolla y pollo al sartén.
> pechuga 1.25, pimiento 3, cebolla 1, tortillas 8, limon 1, comino 1, adobo 1, aceite 2, salsa-mexicana 0.5
- Corta pollo, pimientos y cebolla en tiras.
- Dora el pollo con comino y adobo, 7 minutos, y reserva.
- Saltea los vegetales a fuego alto 5 minutos.
- Junta todo con limón y sirve en tortillas calientes con salsa.
# macarrones-queso | Macarrones con queso al horno | ac | 45 | eco | El favorito de los chicos de la casa.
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
# sandwich-club | Sándwich club de pavo | ac | 12 | nc | Tres pisos, cero complicaciones.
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
# caprese | Sándwich caprese | ac | 8 | nc | Tomate, mozzarella y albahaca.
> pan-criollo 1, mozzarella 1.5, tomate 3, albahaca 0.5, aceite-oliva 3, vinagre 1, sal 0.5
- Abre el pan y rocía con aceite y vinagre.
- Coloca el tomate en ruedas con sal.
- Añade la mozzarella y la albahaca.
- Corta en cuatro y sirve.
# sopa-tomate | Sopa de tomate con sándwich de queso | ac | 25 | eco | Comida de consuelo por poquito.
> tomate-triturado 1, cebolla 1, ajo 3, crema 0.5, caldo-vegetal 2, pan 8, queso-lonjas 8, mantequilla 4, sal 1
- Sofríe cebolla y ajo en 1 cucharada de mantequilla 5 minutos.
- Añade tomate, caldo y sal. Cocina 12 minutos.
- Licúa y añade la crema.
- Dora los sándwiches de queso con mantequilla, 3 minutos por lado.
# berenjena | Berenjena a la parmesana | ac | 55 | | Tan buena que nadie pregunta por la carne.
> berenjena 2, salsa-pasta 3, mozzarella 2, parmesano 0.5, empanizador 1.5, huevos 2, aceite-oliva 4, sal 1
- Corta la berenjena en ruedas, sálala 10 minutos y sécala.
- Pásala por huevo y pan rallado; hornéala con aceite a 425 °F por 20 minutos.
- Arma capas de salsa, berenjena y quesos.
- Hornea a 375 °F por 20 minutos.
# pasta-camarones | Pasta con camarones en salsa roja | ac | 25 | | Sabor de restaurante en un ratito.
> macarrones 1, camarones 1, salsa-pasta 2.5, ajo 4, cebolla 0.5, aceite-oliva 2, parmesano 0.25, sal 1
- Hierve la pasta en agua con sal.
- Sofríe ajo y cebolla 3 minutos y añade la salsa, 6 minutos.
- Incorpora los camarones, 4 minutos, hasta que estén rosados.
- Mezcla con la pasta y sirve con parmesano.
# albondigas | Albóndigas en salsa | ac | 40 | eco | Haz el doble y congela la mitad.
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
# burrito-bowl | Burrito bowl con bistec | ac | 30 | | Todo lo del burrito, sin la tortilla.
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
`;
const PROTE = [['pollo', ['pollo', 'pechuga', 'pollo-asado']], ['res', ['carne-molida', 'bistec', 'carne-guisar', 'corned-beef']], ['cerdo', ['chuletas', 'pernil', 'cerdo', 'salchichas', 'chorizo']],
  ['mar', ['pescado', 'chillo', 'salmon', 'bacalao', 'camarones', 'atun']], ['pavo', ['pavo-molido', 'pavo']], ['granos', ['habichuelas', 'habichuelas-negras', 'garbanzos', 'lentejas', 'gandules', 'tofu']], ['huevo', ['huevos']]];

export function preparar(r) {
  r.marcas = [...new Set(r.ing.map(([i]) => ING[i].m).join(''))].join('').replace('b', '');
  r.prot = PROTE.find(([, l]) => r.ing.some(([i]) => l.includes(i)))?.[0] || 'vegetal';
  r.costo = r.ing.reduce((s, [i, q]) => s + q / ING[i].q * ING[i].p, 0) / 4;
  return r;
}
export const RECETAS = {};
for (const b of TEXTO.trim().split(/^# /m).filter(Boolean)) {
  const [cab, ing, ...pasos] = b.trim().split('\n');
  const [id, n, mom, min, tags, desc] = cab.split('|').map(s => s.trim());
  RECETAS[id] = preparar({ id, n, mom, min: +min, tags: tags.split(' ').filter(Boolean), desc, foto: id,
    ing: ing.slice(2).split(', ').map(x => { const i = x.lastIndexOf(' '); const k = x.slice(0, i); if (!ING[k]) throw Error(`${id}: ingrediente ${k}`); return [k, +x.slice(i + 1)]; }),
    pasos: pasos.map(p => p.slice(2)) });
}
