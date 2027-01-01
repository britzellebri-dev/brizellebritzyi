// Catálogo de ingredientes.
// id | nombre | categoría | unidad base | cantidad por paquete | precio estimado US$ | paquete | marcas | otras unidades
// marcas: c carne/ave, k cerdo, f pescado, m mariscos, h huevo, l lácteo, g gluten, n maní/nueces, a otro origen animal, b básico de cocina
const DATOS = `
pollo|Pollo (piezas)|Carnes y aves|lb|3|7.5|paquete 3 lb|c
pechuga|Pechuga de pollo|Carnes y aves|lb|2|8|paquete 2 lb|c
pollo-asado|Pollo asado listo|Carnes y aves|ud|1|9|1 pollo|c
carne-molida|Carne molida|Carnes y aves|lb|1|5.5|paquete 1 lb|c
pavo-molido|Pavo molido|Carnes y aves|lb|1|5.5|paquete 1 lb|c
bistec|Bistec|Carnes y aves|lb|1|7.5|paquete 1 lb|c
churrasco|Churrasco|Carnes y aves|lb|1.5|15|paquete 1.5 lb|c
carne-guisar|Carne de res para guisar|Carnes y aves|lb|1.5|10|paquete 1.5 lb|c
chuletas|Chuletas de cerdo|Carnes y aves|lb|2|7|paquete 2 lb|ck
pernil|Pernil de cerdo|Carnes y aves|lb|4|10|pieza 4 lb|ck
cerdo|Masitas de cerdo|Carnes y aves|lb|1.5|6|paquete 1.5 lb|ck
jamon|Jamón|Carnes y aves|lonja|12|4.5|paquete 12 lonjas|ck
tocineta|Tocineta|Carnes y aves|lonja|12|6|paquete 12 lonjas|ck
chorizo|Chorizo|Carnes y aves|oz|8|4.5|paquete 8 oz|ck
salami|Salami dominicano|Carnes y aves|oz|16|5.5|pieza 16 oz|ck
salchichas|Salchichas de lata|Carnes y aves|lata|2|2.5|2 latas|ck
pavo|Pechuga de pavo en lonjas|Carnes y aves|lonja|12|5|paquete 12 lonjas|c
corned-beef|Corned beef de lata|Carnes y aves|lata|1|5|1 lata|c
pescado|Filete de pescado blanco|Pescados y mariscos|lb|1|8|paquete 1 lb|f
chillo|Chillo entero|Pescados y mariscos|ud|1|9|1 pescado|f
salmon|Salmón|Pescados y mariscos|lb|1|12|paquete 1 lb|f
bacalao|Bacalao salado|Pescados y mariscos|lb|1|10|paquete 1 lb|f
camarones|Camarones|Pescados y mariscos|lb|1|10|paquete 1 lb|m
atun|Atún de lata|Pescados y mariscos|lata|4|5|4 latas|f
huevos|Huevos|Lácteos y huevos|ud|12|4|docena|h
leche|Leche|Lácteos y huevos|taza|16|6|galón|l|galón=16,litro=4.2
leche-vegetal|Leche vegetal|Lácteos y huevos|taza|8|4|cartón 64 oz|
queso|Queso rallado|Lácteos y huevos|taza|2|3.5|bolsa 8 oz|l
queso-lonjas|Queso en lonjas|Lácteos y huevos|lonja|12|4|paquete 12 lonjas|l
queso-pais|Queso del país|Lácteos y huevos|oz|12|5|paquete 12 oz|l
mozzarella|Mozzarella|Lácteos y huevos|taza|2|3.5|bolsa 8 oz|l
parmesano|Queso parmesano|Lácteos y huevos|taza|1|4|pote 8 oz|l
feta|Queso feta|Lácteos y huevos|taza|1|4.5|paquete 6 oz|l
ricotta|Ricotta|Lácteos y huevos|taza|2|4|pote 15 oz|l
yogur|Yogur natural|Lácteos y huevos|taza|4|5|pote 32 oz|l
mantequilla|Mantequilla|Lácteos y huevos|cda|32|5|4 barras|lb
crema|Crema de leche|Lácteos y huevos|taza|1|2.5|cartón 8 oz|l
arroz|Arroz|Granos y pastas|taza|6.75|3.5|bolsa 3 lb||lb=2.25
habichuelas|Habichuelas rosadas o coloradas|Granos y pastas|lata|1|1.25|1 lata|
habichuelas-negras|Habichuelas negras|Granos y pastas|lata|1|1.25|1 lata|
garbanzos|Garbanzos|Granos y pastas|lata|1|1.25|1 lata|
gandules|Gandules|Granos y pastas|lata|1|1.75|1 lata|
lentejas|Lentejas secas|Granos y pastas|taza|2.25|2|bolsa 1 lb||lb=2.25
pasta|Espagueti|Granos y pastas|lb|1|1.75|caja 1 lb|g
macarrones|Pasta corta|Granos y pastas|lb|1|1.75|caja 1 lb|g
lasagna|Láminas de lasaña|Granos y pastas|ud|18|3|caja 18 láminas|g
fideos|Fideos|Granos y pastas|oz|8|1.25|paquete 8 oz|g
quinoa|Quinoa|Granos y pastas|taza|2.5|5|bolsa 1 lb|
avena|Avena|Granos y pastas|taza|13|4|pote 42 oz|g
maicena|Maicena|Granos y pastas|cda|48|2.5|caja 1 lb|b
harina-maiz|Harina de maíz|Granos y pastas|taza|4|2.5|bolsa 24 oz|
masarepa|Masarepa|Granos y pastas|taza|7|4|bolsa 2 lb|
harina|Harina de trigo|Granos y pastas|taza|16|3.5|bolsa 5 lb|gb
empanizador|Pan rallado|Granos y pastas|taza|3.5|2.5|pote 15 oz|g
farina|Farina (crema de trigo)|Granos y pastas|taza|4|4|caja 28 oz|g
granola|Granola|Granos y pastas|taza|3|4.5|bolsa 12 oz|gn
chia|Semillas de chía|Granos y pastas|cda|32|6|bolsa 12 oz|
pan|Pan de sándwich|Panadería|rebanada|18|3.5|1 paquete|g
pan-criollo|Pan sobao o criollo|Panadería|lb|1|2.5|1 libra|g
pan-mallorca|Pan de Mallorca|Panadería|ud|4|5|4 unidades|ghl
pan-hamburguesa|Pan de hamburguesa|Panadería|ud|8|3.5|paquete de 8|g
tortillas|Tortillas de harina|Panadería|ud|10|3.5|paquete de 10|g
tortillas-maiz|Tortillas de maíz|Panadería|ud|20|3|paquete de 20|
masa-pizza|Masa de pizza|Panadería|ud|1|3.5|1 masa|g
platanos|Plátanos verdes|Viandas y papas|ud|1|0.75|1 unidad|
guineos-verdes|Guineos verdes|Viandas y papas|ud|6|2|6 unidades|
maduros|Plátanos maduros|Viandas y papas|ud|1|0.75|1 unidad|
papas|Papas|Viandas y papas|lb|5|5|bolsa 5 lb|
yuca|Yuca|Viandas y papas|lb|2|3.5|2 lb|
batata|Batata|Viandas y papas|lb|1|1.5|1 lb|
yautia|Yautía|Viandas y papas|lb|1|2.5|1 lb|
calabaza|Calabaza|Viandas y papas|lb|2|3|2 lb|
cebolla|Cebolla|Vegetales|ud|3|2.5|3 unidades|
ajo|Ajo|Vegetales|diente|12|0.75|1 cabeza||cabeza=12
pimiento|Pimientos|Vegetales|ud|3|3.5|3 unidades|
tomate|Tomates|Vegetales|ud|4|3|4 unidades|
lechuga|Lechuga|Vegetales|ud|1|2.5|1 unidad|
zanahoria|Zanahorias|Vegetales|ud|8|1.75|bolsa 1 lb|
brocoli|Brócoli|Vegetales|taza|4|3|bolsa 12 oz|
espinaca|Espinaca|Vegetales|taza|6|3|bolsa 8 oz|
pepino|Pepino|Vegetales|ud|1|1|1 unidad|
maiz|Maíz en grano|Vegetales|lata|1|1.25|1 lata|
maiz-pozolero|Maíz pozolero|Vegetales|lata|1|3|lata 25 oz|
mazorca|Mazorcas de maíz|Vegetales|ud|2|2|2 unidades|
guisantes|Guisantes y zanahorias congelados|Vegetales|taza|3|2|bolsa 12 oz|
esparragos|Espárragos|Vegetales|lb|1|4|1 mazo|
setas|Setas|Vegetales|taza|3|3|paquete 8 oz|
berenjena|Berenjena|Vegetales|ud|1|2|1 unidad|
calabacin|Calabacín|Vegetales|ud|2|2.5|2 unidades|
repollo|Repollo|Vegetales|taza|8|2.5|1 unidad|
habichuelas-tiernas|Habichuelas tiernas|Vegetales|taza|4|2.5|bolsa 12 oz|
cilantro|Cilantro o recao|Vegetales|mazo|1|1.25|1 mazo|
albahaca|Albahaca|Vegetales|mazo|1|2.5|1 mazo|
aguacate|Aguacate|Frutas|ud|1|1.75|1 unidad|
guineos|Guineos maduros|Frutas|ud|5|1.75|5 unidades|
fresas|Fresas|Frutas|taza|3|4|paquete 1 lb|
berries|Arándanos y moras|Frutas|taza|2|4.5|2 cajitas|
limon|Limones|Frutas|ud|4|2|4 unidades|
china|Chinas|Frutas|ud|4|3|4 unidades|
mango|Mango|Frutas|ud|1|1.5|1 unidad|
pina|Piña en trozos|Frutas|taza|2|2|lata 20 oz|
manzana|Manzanas|Frutas|ud|4|4|4 unidades|
sofrito|Sofrito|Salsas y condimentos|cda|24|3.5|pote 12 oz|b
salsa-tomate|Salsa de tomate|Salsas y condimentos|lata|1|0.75|lata 8 oz|b
tomate-triturado|Tomates triturados|Salsas y condimentos|lata|1|2|lata 28 oz|
adobo|Adobo|Salsas y condimentos|cda|14|2.5|pote 8 oz|b
sazon|Sazón con achiote|Salsas y condimentos|sobre|8|1.75|caja de 8|b
aceitunas|Aceitunas|Salsas y condimentos|cda|20|3|frasco|b
aceite|Aceite de cocinar|Salsas y condimentos|cda|64|5|botella 32 oz|b
aceite-oliva|Aceite de oliva|Salsas y condimentos|cda|34|8|botella 17 oz|b
vinagre|Vinagre|Salsas y condimentos|cda|32|2|botella 16 oz|b
sal|Sal|Salsas y condimentos|cdta|120|1|1 pote|b
pimienta|Pimienta|Salsas y condimentos|cdta|24|2.5|1 pote|b
oregano|Orégano|Salsas y condimentos|cdta|15|1.5|1 pote|b
comino|Comino|Salsas y condimentos|cdta|15|1.75|1 pote|b
curry|Curry en polvo|Salsas y condimentos|cda|6|2.5|1 pote|b
canela|Canela|Salsas y condimentos|cdta|20|1.75|1 pote|b
vainilla|Vainilla|Salsas y condimentos|cdta|24|3|1 botella|b
azucar|Azúcar|Salsas y condimentos|cda|140|3.5|bolsa 4 lb|b
miel|Miel|Salsas y condimentos|cda|16|5|frasco 12 oz|a
polvo-hornear|Polvo de hornear|Salsas y condimentos|cdta|48|2|1 pote|b
caldo-pollo|Caldo de pollo|Salsas y condimentos|taza|4|2.5|cartón 32 oz|c
caldo-vegetal|Caldo de vegetales|Salsas y condimentos|taza|4|2.5|cartón 32 oz|
mayonesa|Mayonesa|Salsas y condimentos|cda|30|4|frasco 15 oz|hb
ketchup|Ketchup|Salsas y condimentos|cda|40|3|botella 20 oz|b
mostaza|Mostaza|Salsas y condimentos|cda|24|2|botella|b
soya|Salsa de soya|Salsas y condimentos|cda|20|2.5|botella 10 oz|gb
salsa-mexicana|Salsa mexicana|Salsas y condimentos|taza|2|3|frasco 16 oz|
salsa-pasta|Salsa marinara|Salsas y condimentos|taza|3|2.5|frasco 24 oz|
aderezo-cesar|Aderezo César|Salsas y condimentos|cda|24|3.5|botella|fhl
leche-coco|Leche de coco|Salsas y condimentos|lata|1|2|1 lata|
mani|Mantequilla de maní|Salsas y condimentos|cda|28|3|frasco 16 oz|n
hummus|Hummus|Salsas y condimentos|taza|1|4|pote 10 oz|
tofu|Tofu firme|Otros|oz|14|2.75|paquete 14 oz|
`;
export const ING = {};
for (const l of DATOS.trim().split('\n')) {
  const [id, n, cat, u, q, p, pk, m = '', alt = ''] = l.split('|');
  ING[id] = { id, n, cat, u, q: +q, p: +p, pk, m, b: m.includes('b'),
    alt: Object.fromEntries(alt.split(',').filter(Boolean).map(a => { const [k, v] = a.split('='); return [k, +v]; })) };
}
export const CATS = [...new Set(Object.values(ING).map(i => i.cat))];
export const UNIDADES = ['ud', 'lb', 'oz', 'taza', 'cda', 'cdta', 'lata', 'paquete', 'botella', 'mazo'];

// Paquetes de un toque para llenar la despensa sin pensar.
export const PAQUETES = [
  { id: 'basicos', n: 'Básicos de cocina', d: 'Sal, aceite, ajo, sofrito, sazón y condimentos', ids: Object.values(ING).filter(i => i.b && !['curry', 'comino', 'vainilla', 'polvo-hornear', 'maicena', 'mostaza'].includes(i.id)).map(i => i.id).concat('ajo', 'cebolla') },
  { id: 'criolla', n: 'Cocina criolla', d: 'Arroz, habichuelas, pollo, plátanos y viandas', ids: ['arroz', 'habichuelas', 'gandules', 'pollo', 'carne-molida', 'chuletas', 'platanos', 'maduros', 'yuca', 'papas', 'huevos', 'pimiento', 'cilantro', 'caldo-pollo'] },
  { id: 'nevera', n: 'Nevera típica', d: 'Huevos, leche, queso, pan, vegetales y frutas', ids: ['huevos', 'leche', 'queso', 'queso-lonjas', 'jamon', 'mantequilla', 'pan', 'lechuga', 'tomate', 'zanahoria', 'pimiento', 'guineos', 'limon', 'yogur'] },
  { id: 'alacena', n: 'Alacena surtida', d: 'Pasta, latas, granos y avena', ids: ['arroz', 'pasta', 'macarrones', 'atun', 'habichuelas', 'habichuelas-negras', 'garbanzos', 'lentejas', 'avena', 'salsa-pasta', 'maiz', 'tomate-triturado', 'harina'] },
];
// Lo único que la app da por hecho que hay en cualquier cocina (además de agua).
export const SUPUESTOS = ['sal', 'aceite'];
// Si falta uno, se usa otro de la despensa. [ingrediente, factor para convertir la cantidad]
export const SUST = Object.fromEntries(Object.entries({
  pollo: 'pechuga', pechuga: 'pollo', 'carne-molida': 'pavo-molido', 'pavo-molido': 'carne-molida', pavo: 'jamon',
  pasta: 'macarrones', macarrones: 'pasta', pan: 'pan-criollo:.08', 'pan-criollo': 'pan:12', leche: 'leche-vegetal', 'leche-vegetal': 'leche',
  queso: 'mozzarella queso-lonjas:4', mozzarella: 'queso queso-lonjas:4', 'queso-lonjas': 'queso:.25 mozzarella:.25', parmesano: 'queso', 'queso-pais': 'queso-lonjas mozzarella:.25',
  mantequilla: 'aceite', 'aceite-oliva': 'aceite', 'salsa-tomate': 'tomate-triturado:.3 salsa-pasta', 'salsa-pasta': 'tomate-triturado:.3 salsa-tomate:1.2', 'tomate-triturado': 'salsa-pasta:3.3 salsa-tomate:3.5 tomate:6',
  yuca: 'yautia batata', yautia: 'yuca batata', batata: 'yautia yuca', fresas: 'berries guineos:1.5', berries: 'fresas guineos:1.5', azucar: 'miel', miel: 'azucar', limon: 'vinagre', vinagre: 'limon:.5', crema: 'leche',
}).map(([k, v]) => [k, v.split(' ').map(x => { const [i, f] = x.split(':'); return [i, +(f || 1)]; })]));
// Suma al catálogo los ingredientes creados por la persona. Con equivalente (`como`), sustituyen a ese ingrediente
// en las recetas y heredan sus alérgenos.
export function registrar(mios, sumar) {
  if (!sumar) {
    for (const k in SUST) SUST[k] = SUST[k].filter(([i]) => !ING[i]?.mio);
    for (const k in ING) if (ING[k].mio) delete ING[k];
  }
  for (const x of Object.values(mios || {})) {
    if (!x?.id || !x.n || (ING[x.id] && !ING[x.id].mio)) continue;
    const c = ING[x.como]?.mio ? null : ING[x.como];
    ING[x.id] = { id: x.id, n: x.n, cat: CATS.includes(x.cat) ? x.cat : 'Otros', u: c ? c.u : x.u || 'ud', q: 1, p: 1, pk: '', m: [...new Set(((c?.m || '') + (x.m || '')).replace('b', ''))].join(''), b: false, alt: c ? c.alt : {}, como: c?.id, mio: 1 };
    if (c && !SUST[c.id]?.some(([i]) => i === x.id)) (SUST[c.id] ||= []).unshift([x.id, 1]);
  }
}
// Encuentra un ingrediente por como la gente lo escribe: "huevo", "Habichuelas", "pollo".
const llano = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim().replace(/\s+/g, ' ');
const singular = s => s.split(' ').map(p => p.replace(/(?<=[aeiou])s$/, '').replace(/(?<=[lnrd])es$/, '')).join(' ');
export function buscaIng(t) {
  const q = singular(llano(t)); if (!q) return null;
  const l = Object.values(ING);
  return l.find(i => singular(llano(i.n)) === q) || l.find(i => singular(llano(i.n.replace(/\(.*?\)/, ''))) === q) || l.find(i => !i.mio && singular(i.id.replace(/-/g, ' ')) === q) || null;
}
// Se pueden dejar fuera y el plato sigue saliendo. Los condimentos básicos (marca b) también.
export const OMISIBLES = 'ajo cebolla pimiento cilantro albahaca limon tomate zanahoria aguacate lechuga pepino miel caldo-pollo caldo-vegetal crema parmesano queso queso-pais setas yogur maiz mazorca calabaza repollo guisantes habichuelas-tiernas'.split(' ');
// Un guiso sin ninguno de estos no sabe a nada.
export const SABOR = ['sofrito', 'ajo', 'cebolla', 'salsa-tomate', 'tomate', 'tomate-triturado', 'salsa-pasta', 'salsa-mexicana', 'adobo', 'sazon', 'limon', 'curry', 'soya'];
// Cocinas que se pueden escoger. El código es la etiqueta que llevan las recetas.
export const PAISES = { pr: 'Puerto Rico', do: 'República Dominicana', mx: 'México', co: 'Colombia', es: 'España', it: 'Italia', us: 'Estados Unidos', otros: 'Otras cocinas' };
export const paisesDe = r => { const l = r.tags.filter(t => PAISES[t]); return l.length ? l : ['otros']; };
export const DIETAS = [
  ['vegetariano', 'Vegetariano', 'cfm'], ['vegano', 'Vegano', 'cfmhla'], ['sin-gluten', 'Sin gluten', 'g'], ['sin-lacteos', 'Sin lácteos', 'l'],
  ['sin-cerdo', 'Sin cerdo', 'k'], ['sin-mariscos', 'Sin mariscos', 'm'], ['sin-pescado', 'Sin pescado', 'f'], ['sin-huevo', 'Sin huevo', 'h'], ['sin-nueces', 'Sin maní ni nueces', 'n'],
].map(([id, n, m]) => ({ id, n, m }));
