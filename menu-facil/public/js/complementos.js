// Lo que completa un almuerzo o una cena: proteína, acompañante y vegetal o vianda.
// # id | nombre | partes | minutos | etiquetas   (cantidades para 4; "?" = se puede dejar fuera)
import { ING, PAISES } from './ingredientes.js';

export const PARTES = { p: 'Proteína', a: 'Acompañante', v: 'Vegetal o vianda' };
const TEXTO = `
# c-chuletas | Chuletas fritas | p | 20 | pr do
> chuletas 1.5, adobo? 1, ajo? 2, aceite 4
- Sazona las chuletas con adobo y ajo.
- Fríelas en aceite caliente 4 a 5 minutos por lado, hasta 145 °F por dentro. Déjalas reposar 3 minutos.
# c-pechuga | Pechuga a la plancha | p | 18 | sano
> pechuga 1.5, adobo? 1, limon? 0.5, aceite 1
- Abre la pechuga en filetes finos y sazónala.
- Cocínala en sartén caliente 4 a 5 minutos por lado, hasta 165 °F por dentro. Termina con limón.
# c-pollo-frito | Pollo frito | p | 35 | pr do us
> pollo 2.5, adobo? 1.5, ajo? 3, harina? 0.5, aceite 8
- Sazona el pollo y pásalo por harina.
- Fríelo a fuego medio 20 a 25 minutos, volteándolo, hasta 165 °F por dentro.
# c-bistec | Bistec a la plancha | p | 15 | pr do mx co
> bistec 1.25, cebolla? 1, adobo? 1, ajo? 2, aceite 2
- Sazona el bistec y sécalo bien.
- Séllalo en sartén muy caliente 2 a 3 minutos por lado, hasta 145 °F por dentro. Saltea la cebolla en el mismo sartén.
# c-carne-molida | Carne molida guisada | p | 25 | pr do mx co
> carne-molida 1, sofrito? 2, salsa-tomate 0.5, sazon? 1, adobo? 0.5, aceite 1
- Dora la carne y bota el exceso de grasa.
- Añade sofrito, salsa y sazón. Cocina tapado 12 minutos, hasta 160 °F.
# c-masitas | Carne frita | p | 35 | pr do
> cerdo 1.5, adobo? 1, ajo? 3, oregano? 1, limon? 1, aceite 4
- Sazona las masitas de cerdo.
- Cúbrelas con ½ taza de agua y cocina hasta que se seque. Añade el aceite y dóralas, hasta 145 °F por dentro.
# c-pernil | Pernil asado | p | 180 | pr
> pernil 3, ajo 6, adobo? 2, oregano? 2, vinagre? 2, aceite 2
- Maja el ajo con los condimentos y unta el pernil. Mejor si reposa de un día para otro.
- Hornéalo tapado a 325 °F unas 2½ horas, hasta 190 °F para que se deshaga. Destápalo al final para el cuerito.
# c-pescado | Pescado a la plancha | p | 15 | sano pr es
> pescado 1.25, limon? 1, ajo? 2, adobo? 0.5, aceite 2
- Seca y sazona el pescado.
- Cocínalo 3 a 4 minutos por lado, hasta 145 °F. Sirve con limón.
# c-salmon | Salmón al sartén | p | 15 | sano us
> salmon 1.25, limon? 1, ajo? 2, aceite 1, sal 0.5
- Sazona el salmón y ponlo con la piel hacia abajo.
- Cocínalo 5 minutos, voltéalo y cocina 3 más, hasta 145 °F.
# c-camarones | Camarones al ajillo | p | 12 | pr es it
> camarones 1.25, ajo 4, mantequilla 2, limon? 0.5, cilantro? 0.25
- Dora el ajo picado en la mantequilla 1 minuto.
- Añade los camarones y cocina 2 a 3 minutos por lado, hasta que estén rosados y firmes.
# c-bacalao | Bacalao guisado | p | 35 | pr do es
> bacalao 1, cebolla? 1, ajo? 3, salsa-tomate 1, aceite-oliva 3
- Hierve el bacalao 15 minutos, bota el agua y desmenúzalo sin espinas.
- Guísalo con cebolla, ajo y salsa 12 minutos.
# c-atun | Atún guisado | p | 15 | pr do eco
> atun 3, cebolla? 1, sofrito? 2, salsa-tomate 0.5, aceite 1
- Sofríe la cebolla y el sofrito 3 minutos.
- Añade la salsa y el atún escurrido. Cocina 7 minutos.
# c-huevos | Huevos fritos | p | 8 | eco pr do co es
> huevos 8, aceite 3, sal 0.25
- Fríe los huevos a fuego medio hasta que la clara y la yema estén firmes.
# c-corned-beef | Corned beef guisado | p | 15 | pr eco
> corned-beef 2, cebolla? 1, sofrito? 2, salsa-tomate 0.5
- Sofríe la cebolla y el sofrito 3 minutos.
- Añade el corned beef y la salsa. Cocina 8 minutos.
# c-salchichas | Salchichas guisadas | p | 15 | pr eco
> salchichas 3, cebolla? 1, sofrito? 2, salsa-tomate 0.5
- Sofríe la cebolla y el sofrito 3 minutos.
- Añade las salchichas en ruedas y la salsa. Cocina 8 minutos.
# c-salami | Salami frito | p | 10 | do eco
> salami 12, aceite 2
- Corta el salami en ruedas y fríelo 2 a 3 minutos por lado, hasta dorar.
# c-chorizo | Chorizo salteado | p | 12 | es mx co
> chorizo 10, cebolla? 1, aceite 1
- Saltea el chorizo en ruedas con la cebolla 8 minutos, hasta que esté bien cocido.
# c-pollo-asado | Pollo asado | p | 5 | nc pr us
> pollo-asado 1
- Corta el pollo en piezas y caliéntalo hasta que esté humeante.
# c-jamon | Jamón a la plancha | p | 8 | nc us es
> jamon 8, aceite 0.5
- Dora las lonjas 2 minutos por lado.
# c-queso-frito | Queso del país frito | p | 8 | pr do co eco
> queso-pais 12, aceite 3
- Corta el queso en lonjas gruesas.
- Fríelo 1 a 2 minutos por lado, hasta dorar.
# c-tofu | Tofu dorado | p | 15 | sano
> tofu 14, soya? 2, aceite 2
- Seca el tofu y córtalo en cubos.
- Dóralo 8 minutos y termina con la soya.
# c-arroz | Arroz blanco | a | 25 | pr do co mx eco
> arroz 2, aceite 1, sal 1
- Hierve 3 tazas de agua con sal y aceite. Añade el arroz y cocina destapado hasta que seque.
- Tapa y cocina a fuego bajo 18 minutos.
# c-mamposteao | Arroz mamposteao | a | 30 | pr eco
> arroz 2, habichuelas 1, sofrito 3, cebolla? 0.5, pimiento? 0.5, sazon? 1, aceite 2
- Cocina el arroz blanco, o usa el que quedó de ayer.
- Sofríe sofrito, cebolla y pimiento. Añade las habichuelas con un poco de su líquido y el sazón, 4 minutos.
- Mezcla con el arroz hasta que quede húmedo y con sabor.
# c-arroz-gandules | Arroz con gandules | a | 40 | pr
> arroz 2, gandules 1, sofrito 3, salsa-tomate? 0.5, sazon? 1, aceitunas? 2, aceite 2
- Sofríe sofrito, salsa, sazón y aceitunas 4 minutos.
- Añade gandules, arroz y 2½ tazas de agua. Cocina destapado hasta que seque, tapa y deja 20 minutos a fuego bajo.
# c-arroz-maiz | Arroz con maíz | a | 30 | pr do eco
> arroz 2, maiz 1, sofrito? 2, sazon? 1, aceite 2, sal 1
- Sofríe el sofrito y el maíz 3 minutos.
- Añade arroz, sazón y 2½ tazas de agua. Cocina hasta que seque, tapa y deja 18 minutos a fuego bajo.
# c-moro | Moro de habichuelas negras | a | 35 | do eco
> arroz 2, habichuelas-negras 1, cebolla? 0.5, ajo? 3, oregano? 1, aceite 2, sal 1
- Sofríe cebolla, ajo y orégano. Añade las habichuelas con su líquido.
- Añade arroz y 2 tazas de agua. Cocina hasta que seque, tapa y deja 20 minutos a fuego bajo.
# c-habichuelas | Habichuelas guisadas | ap | 20 | pr do eco sano
> habichuelas 2, sofrito 2, salsa-tomate? 0.5, sazon? 1, aceite 1
- Sofríe sofrito, salsa y sazón 3 minutos.
- Añade las habichuelas con su líquido y ½ taza de agua. Cocina 12 minutos.
# c-garbanzos | Garbanzos guisados | ap | 20 | pr es eco sano
> garbanzos 2, sofrito 2, salsa-tomate? 0.5, sazon? 1, aceite 1
- Sofríe sofrito, salsa y sazón 3 minutos.
- Añade los garbanzos y ½ taza de agua. Cocina 12 minutos.
# c-lentejas | Lentejas guisadas | ap | 35 | co es eco sano
> lentejas 1.5, cebolla? 1, ajo? 2, comino? 1, aceite 2, sal 1
- Sofríe cebolla, ajo y comino.
- Añade las lentejas y 4½ tazas de agua. Cocina 28 minutos, hasta que estén blandas.
# c-pasta | Espagueti al ajo | a | 15 | it us eco
> pasta 0.75, ajo 4, aceite-oliva 4, parmesano? 0.25, sal 1
- Hierve la pasta según el paquete y guarda ½ taza del agua.
- Dora el ajo en el aceite y mezcla con la pasta y un poco del agua.
# c-pasta-mantequilla | Espagueti con mantequilla | a | 15 | us it eco
> pasta 0.75, mantequilla 3, parmesano? 0.25, sal 1
- Hierve la pasta según el paquete y guarda ½ taza del agua.
- Mézclala con la mantequilla y un poco del agua.
# c-coditos | Ensalada de coditos | a | 20 | pr us eco
> macarrones 0.5, mayonesa 5, pimiento? 0.5, jamon? 3, sal 0.5
- Hierve los coditos, enjuágalos con agua fría y escúrrelos.
- Mézclalos con lo demás y sirve frío.
# c-pan-ajo | Pan tostado con ajo | a | 8 | it us es pr nc
> pan-criollo 0.5, ajo? 2, mantequilla 3
- Unta el pan con mantequilla y ajo majado.
- Tuéstalo hasta que esté dorado.
# c-tortillas | Tortillas de maíz calientes | a | 5 | mx nc
> tortillas-maiz 8
- Calienta las tortillas en un sartén seco 30 segundos por lado. Mantenlas tapadas con un paño.
# c-tortillas-harina | Tortillas de harina calientes | a | 5 | mx nc us
> tortillas 8
- Calienta las tortillas en un sartén seco 30 segundos por lado.
# c-quinoa | Quinoa | a | 20 | sano
> quinoa 1.5, limon? 0.5, aceite 1, sal 0.5
- Enjuaga la quinoa. Cocínala tapada en 3 tazas de agua 15 minutos.
- Déjala reposar 5 minutos y suéltala con un tenedor.
# c-arepitas | Arepitas de maíz | a | 25 | co
> masarepa 2, sal 1, aceite 2
- Mezcla la masarepa con 2½ tazas de agua tibia y la sal. Déjala reposar 5 minutos.
- Forma arepitas y cocínalas 6 minutos por lado.
# c-tostones | Tostones | v | 20 | pr do co
> platanos 4, ajo? 2, aceite 8, sal 0.5
- Corta los plátanos en ruedas de 1 pulgada y fríelos 6 minutos a fuego medio.
- Aplástalos y fríelos otra vez 3 minutos, hasta que estén crujientes. Échales sal.
# c-amarillos | Amarillos | v | 12 | pr do co eco
> maduros 3, aceite 5
- Corta los maduros en lonjas diagonales.
- Fríelos a fuego medio 2 a 3 minutos por lado, hasta dorar.
# c-yuca | Yuca al mojo | v | 30 | pr do
> yuca 2, ajo 4, cebolla? 1, aceite-oliva 4, vinagre? 1, sal 1
- Hierve la yuca pelada en agua con sal 20 a 25 minutos, hasta que esté blanda. Bota el agua y saca la vena.
- Sofríe ajo y cebolla en el aceite, añade el vinagre y échalo por encima.
# c-yuca-hervida | Yuca hervida | v | 25 | pr do co eco
> yuca 2, aceite-oliva? 2, sal 1
- Hierve la yuca pelada en agua con sal 20 a 25 minutos, hasta que esté blanda.
- Bota el agua, saca la vena y échale el aceite.
# c-papas-fritas | Papas fritas | v | 25 | us pr es
> papas 2, aceite 8, sal 1
- Corta las papas en palitos y sécalas bien.
- Fríelas 8 a 10 minutos, hasta que estén doradas. Échales sal.
# c-pure | Puré de papas | v | 25 | us it
> papas 2, leche 0.5, mantequilla 3, sal 1
- Hierve las papas en cubos 15 minutos.
- Escúrrelas y májalas con la leche y la mantequilla.
# c-papas-horno | Papas al horno | v | 40 | us es
> papas 2, aceite-oliva 3, oregano? 1, sal 1
- Mezcla las papas en cubos con aceite, orégano y sal.
- Hornéalas a 425 °F 30 a 35 minutos.
# c-batata | Batata hervida | v | 25 | pr do sano eco
> batata 2, mantequilla? 2, sal 1
- Hierve la batata pelada en trozos con sal 18 a 20 minutos.
- Sirve con mantequilla.
# c-ensalada | Ensalada verde | v | 8 | nc sano pr do us it es mx co
> lechuga 0.5, tomate? 2, cebolla? 0.25, aceite-oliva 2, vinagre? 1, sal 0.25
- Lava y seca la lechuga. Córtala con lo demás.
- Aliña justo antes de servir.
# c-tomate | Ensalada de tomate | v | 6 | nc sano pr do es it
> tomate 4, cebolla? 0.25, aceite-oliva 2, vinagre? 1, sal 0.25
- Corta el tomate y la cebolla en ruedas.
- Aliña con aceite, vinagre y sal.
# c-pepino | Ensalada de pepino | v | 6 | nc sano
> pepino 2, cebolla? 0.25, limon? 1, aceite-oliva 1, sal 0.25
- Corta el pepino en ruedas finas.
- Aliña con limón, aceite y sal.
# c-aguacate | Aguacate en lonjas | v | 3 | nc sano pr do co mx
> aguacate 2, sal 0.25
- Corta el aguacate en lonjas y échale sal.
# c-repollo | Ensalada de repollo | v | 10 | nc sano pr do mx eco
> repollo 4, zanahoria? 1, limon? 1, aceite-oliva 1, sal 0.5
- Pica el repollo bien fino y ralla la zanahoria.
- Aliña con limón, aceite y sal.
# c-brocoli | Brócoli al ajo | v | 10 | sano us it
> brocoli 4, ajo? 2, aceite-oliva 2, sal 0.5
- Cocina el brócoli al vapor 4 minutos.
- Saltéalo con ajo y aceite 2 minutos.
# c-habichuelas-tiernas | Habichuelas tiernas salteadas | v | 12 | sano pr us
> habichuelas-tiernas 4, ajo? 2, mantequilla 1, sal 0.5
- Hierve las habichuelas tiernas 5 minutos y escúrrelas.
- Saltéalas con mantequilla y ajo 3 minutos.
# c-zanahorias | Zanahorias a la mantequilla | v | 15 | sano us eco
> zanahoria 6, mantequilla 2, sal 0.5
- Hierve las zanahorias en ruedas 8 minutos y escúrrelas.
- Saltéalas con mantequilla 2 minutos.
# c-calabaza | Calabaza asada | v | 35 | sano pr eco
> calabaza 2, aceite-oliva 2, ajo? 2, sal 0.5
- Mezcla la calabaza en cubos con aceite, ajo y sal.
- Hornéala a 400 °F unos 28 minutos, hasta que esté blanda.
# c-maiz | Maíz salteado | v | 8 | eco us mx pr
> maiz 2, mantequilla 1, cilantro? 0.25, sal 0.25
- Escurre el maíz y saltéalo con mantequilla 5 minutos.
# c-mazorca | Mazorca hervida | v | 15 | us mx pr eco
> mazorca 4, mantequilla 2, sal 0.5
- Hierve las mazorcas 8 minutos.
- Sírvelas con mantequilla y sal.
# c-guisantes | Guisantes y zanahorias | v | 8 | sano us eco
> guisantes 3, mantequilla 1, sal 0.25
- Cocina los vegetales congelados con 2 cucharadas de agua 5 minutos.
- Termina con mantequilla y sal.
# c-espinaca | Espinaca al ajo | v | 6 | sano it es
> espinaca 6, ajo? 3, aceite-oliva 2, sal 0.25
- Dora el ajo en el aceite 1 minuto.
- Añade la espinaca y mueve 2 minutos, hasta que baje.
# c-esparragos | Espárragos al sartén | v | 10 | sano us es
> esparragos 1, ajo? 2, aceite-oliva 2, sal 0.5
- Corta la parte dura de los espárragos.
- Saltéalos con aceite y ajo 6 minutos.
# c-calabacin | Calabacín salteado | v | 10 | sano it es
> calabacin 2, ajo? 2, aceite-oliva 2, sal 0.5
- Corta el calabacín en medias lunas.
- Saltéalo a fuego alto con ajo 5 minutos.
# c-berenjena | Berenjena al sartén | v | 20 | sano it es do
> berenjena 2, ajo? 3, aceite-oliva 4, sal 0.5
- Corta la berenjena en ruedas, échales sal y sécalas a los 10 minutos.
- Dóralas 3 a 4 minutos por lado con el ajo.
# c-setas | Setas al ajillo | v | 10 | sano es it
> setas 4, ajo 3, aceite-oliva 2, sal 0.5
- Saltea las setas a fuego alto 6 minutos, hasta que suelten el agua y doren.
- Añade el ajo y cocina 1 minuto más.
# c-guineitos | Guineítos en escabeche | v | 30 | pr sano eco
> guineos-verdes 6, cebolla? 1, aceitunas? 4, vinagre? 2, aceite-oliva 4, sal 1
- Hierve los guineos verdes con cáscara en agua con sal 15 minutos. Pélalos y córtalos en ruedas.
- Cocina la cebolla en el aceite a fuego bajo 5 minutos. Añade el vinagre y las aceitunas.
- Mezcla con los guineítos y sirve tibio o frío.
# c-churrasco | Churrasco a la plancha | p | 20 | pr
> churrasco 1.25, adobo? 1, ajo? 2, aceite 1
- Sazona el churrasco.
- Cocínalo en sartén muy caliente 3 a 5 minutos por lado, hasta 145 °F por dentro. Déjalo reposar 5 minutos y córtalo contra la hebra.
`;
export const COMP = {};
for (const b of TEXTO.trim().split(/^# /m).filter(Boolean)) {
  const [cab, ing, ...pasos] = b.trim().split('\n'), [id, n, t, min, tags] = cab.split('|').map(s => s.trim()), omite = [];
  const l = ing.slice(2).split(', ').map(x => { const [k, q] = x.split(' '), i = k.replace('?', ''); if (!ING[i]) throw Error(`${id}: ingrediente ${i}`); if (k.endsWith('?')) omite.push(i); return [i, +q]; });
  COMP[id] = { id, n, t, min: +min, tags: tags.split(' '), ing: l, omite, base: l.filter(([i]) => !omite.includes(i) && !ING[i].b && i !== 'ajo').map(([i]) => i),
    marcas: [...new Set(l.map(([i]) => ING[i].m).join(''))].join('').replace('b', ''), costo: l.reduce((s, [i, q]) => s + q / ING[i].q * ING[i].p, 0) / 4, pasos: pasos.map(p => p.slice(2)) };
}

// Qué partes trae ya cada plato por sí solo, contando solo lo que lleva siempre.
const LLEVA = {}, pon = (p, l) => l.split(' ').forEach(i => LLEVA[i] = p);
pon('pav', 'pollo-guisado carne-molida-papas bacalao-guisado salteado-pollo curry-garbanzos tofu-salteado pimientos-rellenos wrap-pollo bandeja-criolla bandeja-paisa');
pon('pa', 'chuletas arroz-con-pollo arroz-gandules asopao arroz-salchichas camarones-ajillo sopa-pollo-fideos tacos-carne bolonesa quesadillas-pollo hamburguesas pizza lasagna tacos-pescado fajitas sandwich-club pasta-camarones burrito-bowl arroz-frito paella bandera-do locrio espagueti-do arroz-coco enchiladas tinga sopa-tortilla bistec-mexicana carbonara pozole camarones-diabla arroz-huevo arroz-atun espagueti-atun espagueti-pollo arroz-carne-molida pollo-arroz');
pon('pv', 'bistec-encebollado mofongo-pollo mofongo-camarones pastelon pescado-viandas carne-guisada sancocho serenata canoas pollo-horno corned-beef tostones-pollo chillo-frito yuca-cerdo pernil-papas salmon-esparragos ensalada-cesar ensalada-atun pollo-limon ensalada-garbanzos pavo-lechuga ajiaco sudado papas-chorreadas gazpacho pollo-ajillo pisto ensaladilla tostones-huevo vianda-huevo tortilla-espanola frittata huevos-rotos');
pon('p', 'garbanzos-guisados chili albondigas bacalao-tomate purgatorio shakshuka pollo-parmesana');
pon('a', 'arroz-tocineta arroz-habichuelas mamposteao pasta-marinara lentejas moro frijoles-co lentejas-co macarrones-queso risotto');
pon('av', 'alfredo-brocoli bowl-quinoa berenjena-do sopa-tomate caprese');
pon('v', 'crema-calabaza ensalada-griega berenjena sopa-vegetales');
const SOLO_SABOR = ['cebolla', 'ajo', 'pimiento', 'cilantro', 'tomate', 'albahaca', 'maicena', 'harina', 'empanizador', 'chia'];
export const LEGUMBRES = ['habichuelas', 'habichuelas-negras', 'garbanzos', 'gandules', 'lentejas', 'tofu'];
const parteDe = i => { const x = ING[i]; return SOLO_SABOR.includes(i) ? '' : /Carnes|Pescados/.test(x.cat) || ['huevos', 'tofu'].includes(x.como || i) ? 'p' : /Granos|Panadería/.test(x.cat) ? 'a' : /Viandas|Vegetales/.test(x.cat) || i === 'aguacate' ? 'v' : ''; };
export const lleva = r => LLEVA[r.id] ?? [...new Set(r.ing.map(([i]) => i).filter(i => !r.omite.includes(i)).map(parteDe).join(''))].join('');

// Combinaciones de toda la vida: tienen preferencia si salen.
export const CLASICOS = {
  mamposteao: 'c-chuletas c-tostones c-masitas c-amarillos', 'arroz-habichuelas': 'c-chuletas c-bistec c-pollo-frito c-amarillos c-tostones', 'arroz-con-pollo': 'c-amarillos c-ensalada c-aguacate', 'arroz-gandules': 'c-ensalada c-amarillos c-yuca', chuletas: 'c-tostones c-ensalada', asopao: 'c-tostones c-aguacate', sancocho: 'c-arroz',
  'bistec-encebollado': 'c-arroz c-mamposteao c-habichuelas', 'mofongo-pollo': 'c-habichuelas c-arroz', 'mofongo-camarones': 'c-habichuelas c-arroz', pastelon: 'c-arroz c-habichuelas', canoas: 'c-arroz', 'tostones-pollo': 'c-mamposteao c-arroz-gandules', 'chillo-frito': 'c-mamposteao c-arroz-gandules', 'yuca-cerdo': 'c-arroz-gandules c-mamposteao', moro: 'c-bistec c-pollo-frito c-amarillos', bolonesa: 'c-ensalada', lasagna: 'c-ensalada', pizza: 'c-ensalada', hamburguesas: 'c-papas-fritas',
};
export const paisesComp = c => c.tags.filter(t => PAISES[t]);
