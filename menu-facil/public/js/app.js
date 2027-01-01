import { ING, CATS, UNIDADES, PAQUETES, DIETAS, PAISES, paisesDe, registrar, buscaIng } from './ingredientes.js';
import { RECETAS, preparar } from './recetas.js';
import * as cuenta from './cuenta.js';
import { COMP, PARTES } from './complementos.js';
import { CREDITOS } from './creditos.js';
import { generar, alternativas, imposibles, completar, incompletos, otrosLados, partesTxt, CORTO, faltanA, posibles, preguntas, plan, existencias, permitida, enCocina, nombreCocina, MODOS, MOM, isoLocal, aFecha, masDias, cant } from './gen.js';
import { S, guardar, conectarNube, exportar, importar, borrarTodo, guardado, limpiarAqui, subirTodo, conectada, desconectar } from './estado.js';
import * as ia from './ia.js';
import { leerReceta, leerMenu } from './ia-prompts.js';
import { esc, $, ico, foto, boton, icoBtn, chip, segmento, pasoNum, vacio, tarjetaReceta, credito, FOTOS, abrirHoja, cerrarHoja, aviso, quitarAviso } from './ui.js';

const V = { cat: '', buscaD: '', buscaR: '', filtro: null, momR: '', tipoR: '', veces: 24, vista: 'semana', sem: 0, dia: null, mes: null, ctx: null, porciones: null, gen: { dias: 7, modo: 'normal', inicio: null, pedido: '' }, resultado: null, undo: null, ocupado: false };
const recetas = () => ({ ...RECETAS, ...S.misRecetas });
const rec = id => S.misRecetas[id] || RECETAS[id];
const hoy = () => isoLocal();
const ctd = (q, u) => q ? cant(q, u) : 'Al gusto';
const fecha = (s, o) => new Intl.DateTimeFormat('es', o).format(aFecha(s));
const may = s => s[0].toUpperCase() + s.slice(1);
const largo = s => may(fecha(s, { weekday: 'long', day: 'numeric', month: 'long' }));
const plural = (n, a, b) => `${n} ${n === 1 ? a : b}`;
const nDesp = () => Object.keys(S.despensa).length;
const planDe = (r, personas) => plan(r, existencias(S.despensa), personas / 4, S.prefs);
const entrada = () => ({ recetas: recetas(), despensa: S.despensa, prefs: S.prefs, favs: S.favs, recientes: S.menu ? S.menu.dias.flatMap(d => ['d', 'a', 'c'].map(x => d[x]?.r).filter(Boolean)) : [], semilla: Math.floor(Math.random() * 1e9) });
// Platos por hacer que ya no salen con la despensa, y comidas sin plato.
const malos = () => S.menu ? imposibles(S.menu, { ...entrada(), prefs: { ...S.prefs, personas: S.menu.personas } }, hoy()) : [];
const huecos = () => S.menu ? S.menu.dias.reduce((t, d) => t + (d.f < hoy() ? 0 : S.prefs.momentos.filter(x => !d[x]).length), 0) : 0;
const conMenu = () => ({ ...entrada(), modo: S.menu.modo, prefs: { ...S.prefs, personas: S.menu.personas } });
const sinCompletar = () => S.menu ? incompletos(conMenu(), S.menu.dias, hoy()) : [];
// Los menús de antes no traían complementos: se los pone una sola vez.
function ponerLados() {
  if (S.menu?.dias.some(d => d.f >= hoy() && [d.a, d.c].some(c => c && !c.ok && !c.con && rec(c.r)))) { completar(conMenu(), S.menu.dias, hoy()); guardar('menu'); }
}
const copia = o => JSON.parse(JSON.stringify(o));

/* ---------- navegación ---------- */
const RUTAS = [['inicio', 'Inicio'], ['despensa', 'Mi cocina'], ['menu', 'Menú'], ['recetas', 'Recetas'], ['mios', 'Mis platos']];
const ruta = () => decodeURIComponent(location.hash.slice(1)) || 'inicio';
const enForm = () => /^(nueva$|editar-|version-)/.test(ruta());
function marco() {
  const r = ruta().startsWith('receta-') ? 'recetas' : enForm() ? 'mios' : ruta();
  const links = RUTAS.map(([id, n]) => `<a href="#${id}" ${r === id ? 'aria-current="page"' : ''}>${ico(id)}<span>${n}</span></a>`).join('');
  $('#barra').innerHTML = `<a class="marca" href="#inicio"><img src="logo.webp" alt="" width="152" height="192"><span>Kcocino</span></a><nav aria-label="Secciones">${links}</nav><button type="button" class="btn lleno" data-a="resolver">${ico('chispa')}<span>Resuélvelo por mí</span></button><a class="ib" href="#ajustes" aria-label="Preferencias" title="Preferencias" ${r === 'ajustes' ? 'aria-current="page"' : ''}>${ico('ajustes')}</a>`;
  $('#tabs').innerHTML = links;
}
const VISTAS = { inicio, despensa, menu, recetas: vRecetas, mios: vMios, nueva: () => vForm(), generar: vGenerar, ajustes: vAjustes, historial: vHistorial, creditos: vCreditos, privacidad: vPrivacidad };
let ultima = '';
function pinta() {
  const r = ruta(), nueva = r !== ultima;
  const foco = !nueva && document.activeElement?.closest?.('#vista') && document.activeElement;
  const clave = foco && (foco.id ? '#' + CSS.escape(foco.id) : foco.dataset.a && `[data-a="${foco.dataset.a}"]` + ['id', 'v', 'n', 'x'].filter(k => foco.dataset[k] != null).map(k => `[data-${k}="${CSS.escape(foco.dataset[k])}"]`).join(''));
  const chips = $('#vista .scroll')?.scrollLeft;
  for (const k in FOTOS) delete FOTOS[k];
  Object.assign(FOTOS, S.fotos);
  // Con el registro activado, primero hay que entrar.
  const fuera = cuenta.activa && !cuenta.sesion();
  document.body.classList.toggle('fuera', fuera);
  if (fuera && r !== 'privacidad') { marco(); $('#vista').innerHTML = vEntrar(); $('#vista').dataset.v = 'entrar'; ultima = ''; return; }
  marco();
  $('#vista').innerHTML = r.startsWith('receta-') ? vReceta(r.slice(7)) : r.startsWith('editar-') ? vForm(r.slice(7)) : r.startsWith('version-') ? vForm(r.slice(8), true) : (VISTAS[r] || inicio)();
  $('#vista').dataset.v = r.startsWith('receta-') ? 'receta' : r;
  if (chips && !nueva && $('#vista .scroll')) $('#vista .scroll').scrollLeft = chips;
  if (nueva) { ultima = r; scrollTo(0, 0); if (document.activeElement !== document.body) $('#vista').focus({ preventScroll: true }); }
  else if (clave) $(clave, $('#vista'))?.focus({ preventScroll: true });
}
addEventListener('hashchange', () => { if (ruta() === 'vista') return; if (!ruta().startsWith('receta-')) V.ctx = null; V.porciones = null; cerrarHoja(); quitarAviso(); pinta(); });
const ir = r => { if (ruta() === r) pinta(); else location.hash = r; };

/* ---------- piezas del menú ---------- */
function plato(d, n, x) {
  const c = d[x]; if (!c) return `<div class="plato nada"><small>${MOM[x]}</small><span>Sin plato</span>${d.f >= hoy() ? icoBtn('mas', `Escoger ${MOM[x].toLowerCase()}`, 'cambiar', { n, x }) : ''}</div>`;
  const r = rec(c.r); if (!r) return `<div class="plato nada"><small>${MOM[x]}</small><span>Receta eliminada</span>${icoBtn('cambio', 'Escoger otro plato', 'cambiar', { n, x })}</div>`;
  return `<div class="plato ${c.ok ? 'hecho' : ''}"><a href="#receta-${esc(r.id)}" data-a="verplato" data-n="${n}" data-x="${x}">${foto(r)}<small>${MOM[x]}${c.ok ? ' · Cocinado' : ''}</small><span>${esc(r.n)}</span>${ladosTxt(c, r, x)}</a>${c.ok ? '' : icoBtn('cambio', `Cambiar ${MOM[x].toLowerCase()}: ${r.n}`, 'cambiar', { n, x })}</div>`;
}
const enOrden = c => ['p', 'a', 'v'].filter(p => COMP[c?.con?.[p]]).map(p => [p, COMP[c.con[p]]]);
function ladosTxt(c, r, x) {
  if (x === 'd' || !c.con) return '';
  const l = enOrden(c).map(([, k]) => k.n.toLowerCase()), f = c.ok ? [] : faltanA(r, S.prefs).filter(p => !COMP[c.con[p]]);
  return `${l.length ? `<small class="con-l">con ${esc(l.join(' y '))}</small>` : ''}${f.length ? `<small>Falta ${f.map(p => CORTO[p]).join(' y ')}</small>` : ''}`;
}
const platos = (d, n) => `<div class="platos">${['d', 'a', 'c'].filter(x => d[x] || S.prefs.momentos.includes(x)).map(x => plato(d, n, x)).join('')}</div>`;

/* ---------- inicio ---------- */
const RAPIDOS = ['pollo', 'carne-molida', 'bistec', 'chuletas', 'pescado', 'huevos', 'arroz', 'habichuelas', 'pasta', 'papas', 'platanos', 'yuca', 'leche', 'queso', 'pan', 'atun', 'brocoli', 'guineos'];
function modosHTML() {
  const F = { nococinar: 'ensalada-griega', barato: 'arroz-habichuelas', sano: 'salmon-esparragos', rapido: 'tacos-carne', sorpresa: 'curry-garbanzos', aprovecha: 'arroz-frito' };
  return `<section class="modos"><h2>¿Cómo está el día hoy?</h2><div>${Object.entries(F).map(([m, f]) => `<button type="button" data-a="modo" data-v="${m}">${foto({ foto: f }, 1)}<span><b>${MODOS[m].n}</b><small>${MODOS[m].d}</small></span></button>`).join('')}</div></section>`;
}
function inicio() {
  const n = S.menu?.dias.findIndex(d => d.f === hoy()) ?? -1;
  if (n < 0) return `<section class="portada"><div><img class="marca-g" src="logo.webp" alt="" width="152" height="192"><h1>¿Qué comemos esta semana?</h1><p>Marca lo que tienes en casa. Kcocino organiza la semana solo con eso, sin comprar nada.</p>${boton('Resuélvelo por mí', 'resolver', { c: 'lleno grande', i: 'chispa' })}<p class="nota">${nDesp() ? saleTxt() : 'Empieza por tocar lo que tienes, aquí abajo.'}</p></div><img src="img/chillo-frito.webp" alt="Chillo frito con tostones, limón y ensalada" width="800" height="600"></section>
  ${cocinaHTML()}
  <section class="banda"><h2>¿Qué tienes en tu cocina?</h2><p class="nota">${SUPUESTO}</p><div class="chips">${RAPIDOS.map(i => chip(ING[i].n, 'ing', S.despensa[i], { id: i })).join('')}</div><h3>O llénala de un toque</h3>${paquetesHTML()}<a class="btn" href="#despensa"><span>Ver todos los ingredientes</span>${ico('der')}</a></section>
  ${modosHTML()}${tuyoHTML()}${favHTML()}${instalarHTML()}`;
  const d = S.menu.dias[n], man = S.menu.dias[n + 1];
  return `<section class="hoy"><header><h1>Hoy, ${fecha(hoy(), { weekday: 'long', day: 'numeric', month: 'long' })}</h1><a class="btn" href="#menu"><span>Ver el menú completo</span>${ico('der')}</a></header>${platos(d, n)}</section>
  ${cocinaHTML()}
  ${arregloHTML()}
  <section class="banda par"><div><h2>Tu cocina manda</h2><p>${saleTxt()}</p><a class="btn claro" href="#despensa"><span>Actualizar mi cocina</span></a></div><div><h2>¿Quieres otra semana?</h2><p>Creo un menú nuevo solo con lo que tienes. El actual queda en el historial.</p>${boton('Resuélvelo por mí', 'resolver', { c: 'claro', i: 'chispa' })}</div></section>
  ${man ? `<section class="hoy"><h2>Mañana</h2>${platos(man, n + 1)}</section>` : ''}${modosHTML()}${tuyoHTML()}${favHTML()}${instalarHTML()}`;
}
// Instalar en el teléfono o la computadora. Dentro de claude.ai no aplica: allí la página no tiene dirección propia.
const instalable = () => !window.claude && self === top && !matchMedia('(display-mode: standalone)').matches && !navigator.standalone;
const instalarHTML = () => instalable() ? `<section class="banda"><h2>Lleva Kcocino en tu teléfono</h2><p>Se abre con su icono, en pantalla completa y sin internet.</p>${boton('Instalar Kcocino', 'instalar', { c: 'lleno', i: 'mas' })}</section>` : '';
function hojaInstalar() {
  const ios = /iPhone|iPad|iPod/.test(navigator.userAgent) || navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1;
  const l = ios ? ['Abre esta página en Safari.', 'Toca el botón de compartir: el cuadrado con una flecha hacia arriba.', 'Baja y toca “Añadir a pantalla de inicio”.', 'Toca “Añadir”. Desde ahora ábrela desde su icono.'] : ['Abre el menú del navegador, arriba a la derecha.', 'Toca “Instalar aplicación” o “Añadir a pantalla de inicio”.', 'Confirma. Desde ahora ábrela desde su icono.'];
  abrirHoja('Instalar Kcocino', `<ol class="pasos">${l.map(t => `<li><span>${t}</span></li>`).join('')}</ol>${ios && nDesp() ? `<p>En iPhone, la app instalada empieza vacía. Haz una copia aquí y restáurala allá en Preferencias.</p>${boton('Hacer una copia', 'copia')}` : ''}${boton('Listo', 'cerrar', { c: 'lleno grande' })}`);
}
const SUPUESTO = 'Doy por hecho que tienes agua, sal y aceite. Todo lo demás, márcalo.';
function saleTxt() {
  const l = posibles(entrada()), d = l.filter(r => r.mom.includes('d')).length, a = l.filter(r => r.mom.includes('a')).length;
  return l.length ? `Con lo que marcaste salen ${plural(d, 'desayuno', 'desayunos')} y ${plural(a, 'plato', 'platos')} de almuerzo o cena.` : nDesp() ? 'Con lo que marcaste todavía no completo ningún plato.' : 'Marca lo que tienes y te digo qué puedes cocinar.';
}
const preguntasHTML = (t = '¿También tienes algo de esto?') => { const l = preguntas(entrada()); return l.length ? `<section class="banda"><h2>${t}</h2><p class="nota">Marca solo lo que ya está en tu casa. Con eso salen más platos.</p><div class="chips">${l.map(i => chip(ING[i].n, 'ing', false, { id: i })).join('')}</div></section>` : ''; };
function arregloHTML() {
  const m = malos().length, h = huecos(), inc = sinCompletar(), k = inc.length; if (!m && !h && !k) return '';
  const ideas = SUGERIR(inc);
  const t = [m && `${plural(m, 'plato', 'platos')} del menú ya no ${m === 1 ? 'sale' : 'salen'} con tu cocina`, h && `${plural(h, 'comida', 'comidas')} sin plato`, k && `${plural(k, 'plato', 'platos')} sin ${partesTxt(inc)}`].filter(Boolean).join(', ').replace(/, ([^,]*)$/, ' y $1');
  return `<section class="banda"><h2>${may(t)}</h2><p>${m || h ? 'Marca algo más en tu cocina, o busco otro plato con lo que hay.' : 'Marca lo que tengas de esto y completo tus platos.'}</p>${ideas.length ? `<div class="chips">${ideas.map(i => chip(ING[i].n, 'ing', false, { id: i })).join('')}</div>` : ''}${boton('Arreglar mi menú', 'arreglar', { c: 'lleno', i: 'chispa' })}</section>`;
}
// Ingredientes sin marcar que más fácil completan un plato.
const IDEAS = { p: ['huevos', 'chuletas', 'pollo', 'bistec', 'pescado', 'atun'], a: ['arroz', 'habichuelas', 'pasta', 'pan-criollo'], v: ['platanos', 'maduros', 'lechuga', 'papas', 'yuca', 'brocoli', 'aguacate'] };
const SUGERIR = inc => [...'pav'].filter(p => inc.some(f => f.partes.includes(p))).flatMap(p => IDEAS[p]).filter(i => !S.despensa[i] && permitida({ id: i, ing: [[i, 1]], marcas: ING[i].m }, S.prefs));
const tuyoHTML = () => `<section class="banda"><h2>Añade lo tuyo</h2><p>Tus platos favoritos y tus recetas salen más en el menú, siempre que tengas los ingredientes.</p><div class="acc">${anadirHTML()}</div></section>`;
const anadirHTML = () => `${boton('Plato que me gusta', 'gustos', { i: 'corazon' })}<a class="btn" href="#nueva">${ico('mas')}<span>Receta mía</span></a>${boton('Ingrediente', 'nuevo', { i: 'mas' })}`;
const favHTML = () => { const f = S.favs.map(rec).filter(Boolean).slice(0, 4); return f.length ? `<section><h2>Tus favoritas</h2><div class="rejilla">${f.map(r => tarjetaReceta(r, '', true)).join('')}</div></section>` : ''; };
const paquetesHTML = () => `<div class="paquetes">${PAQUETES.map(p => { const t = p.ids.every(i => S.despensa[i]); return `<button type="button" data-a="paquete" data-id="${p.id}" aria-pressed="${t}">${ico(t ? 'check' : 'mas')}<span><b>${esc(p.n)}</b><small>${esc(p.d)}</small></span></button>`; }).join('')}</div>`;

/* ---------- despensa ---------- */
const quitaTildes = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
function fila(i) {
  const x = S.despensa[i.id], q = x && (x.q == null ? 'Suficiente' : cant(x.q, x.u || i.u) + ((x.u || i.u) === 'ud' ? ' ud' : ''));
  return `<li class="${x ? 'on' : ''}"><button type="button" class="ing" data-a="ing" data-id="${esc(i.id)}" aria-pressed="${!!x}"><i>${x ? ico('check') : ''}</i><span>${esc(i.n)}</span></button>${x ? `<button type="button" class="cantidad" data-a="editar" data-id="${esc(i.id)}" aria-label="Editar ${esc(i.n)}: ${esc(q)}">${esc(q)}${ico('lapiz')}</button>` : ''}</li>`;
}
function listaDespensa() {
  const q = quitaTildes(V.buscaD.trim());
  const todos = Object.values(ING).filter(i => !q || quitaTildes(i.n).includes(q));
  const cats = V.cat === 'tengo' ? CATS : V.cat ? [V.cat] : CATS;
  const h = cats.map(c => { const l = todos.filter(i => i.cat === c && (V.cat !== 'tengo' || S.despensa[i.id])); return l.length ? `<section><h2>${esc(c)}</h2><ul class="ings">${l.map(fila).join('')}</ul></section>` : ''; }).join('');
  return h || (V.cat === 'tengo' && !q ? vacio('Tu cocina está vacía', 'Toca un ingrediente para marcarlo, o usa uno de los paquetes de arriba.') : vacio(`No encontré “${V.buscaD.trim()}”`, 'Puedes añadirlo como ingrediente tuyo.', boton('Añadir este ingrediente', 'nuevo', { i: 'mas', c: 'lleno' })));
}
function despensa() {
  return `<header class="cab"><div><h1>Mi cocina</h1><p>${nDesp() ? `${plural(nDesp(), 'ingrediente marcado', 'ingredientes marcados')}. ${saleTxt()}` : 'Toca todo lo que tienes en casa. El menú sale solo de aquí.'}</p></div>${boton('Añadir ingrediente', 'nuevo', { i: 'mas' })}</header>
  <p class="nota">${SUPUESTO} Si no anotas la cantidad, asumo que tienes suficiente para todo el menú.</p>
  ${paquetesHTML()}${nDesp() ? preguntasHTML() : ''}
  <div class="filtros"><label class="busca">${ico('buscar')}<input id="busca-d" type="search" placeholder="Buscar un ingrediente" aria-label="Buscar un ingrediente" value="${esc(V.buscaD)}" autocomplete="off"></label>
  <div class="scroll">${chip('Todos', 'cat', !V.cat, { v: '' })}${chip('Lo que tengo', 'cat', V.cat === 'tengo', { v: 'tengo' })}${CATS.map(c => chip(c, 'cat', V.cat === c, { v: c })).join('')}</div></div>
  <div id="lista-d">${listaDespensa()}</div>
  <div class="fija">${boton('Resuélvelo por mí', 'resolver', { c: 'lleno grande', i: 'chispa' })}${nDesp() ? boton('Vaciar mi cocina', 'vaciar', { c: 'texto' }) : ''}</div>`;
}
const CONTIENE = [['c', 'Carne o ave'], ['k', 'Cerdo'], ['f', 'Pescado'], ['m', 'Mariscos'], ['h', 'Huevo'], ['l', 'Lácteos'], ['g', 'Gluten'], ['n', 'Maní o nueces'], ['a', 'Miel u otro producto animal']];
const usadoEn = id => Object.values(S.misRecetas).filter(r => r.ing.some(([i]) => i === id));
function hojaIngrediente(id) {
  const x = id && S.despensa[id], cat = id && ING[id], mio = !id || cat?.mio, d = S.misIng[id] || {}, fijo = id && mio && usadoEn(id).length;
  const u = cat?.u || 'ud', us = fijo ? [u] : cat && !cat.mio ? [cat.u, ...Object.keys(cat.alt)] : UNIDADES;
  abrirHoja(id ? cat.n : 'Añadir ingrediente', `<form data-f="ingrediente" data-id="${esc(id || '')}">
  ${mio ? `<label>Nombre<input id="f-n" name="n" required maxlength="50" value="${esc(id ? cat.n : V.buscaD.trim())}" autocomplete="off"></label><label>Categoría<select id="f-cat" name="cat">${CATS.map(c => `<option ${c === (cat?.cat || 'Otros') ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select></label>` : ''}
  <div class="dos"><label>Cantidad (opcional)<input id="f-q" name="q" type="number" inputmode="decimal" min="0" step="any" placeholder="Suficiente" value="${x?.q ?? ''}"></label>
  <label>Unidad<select id="f-u" name="u">${us.map(k => `<option value="${k}" ${k === u ? 'selected' : ''}>${k === 'ud' ? 'unidad' : k}</option>`).join('')}</select></label></div>
  ${mio ? `<label class="check"><input type="checkbox" name="tengo" ${!id || x ? 'checked' : ''}> Lo tengo en casa ahora</label>
  ${fijo ? '' : `<label>En las recetas, úsalo como<select id="f-como" name="como"><option value="">Nada parecido</option>${CATS.map(c => `<optgroup label="${esc(c)}">${Object.values(ING).filter(i => i.cat === c && !i.mio).map(i => `<option value="${i.id}" ${d.como === i.id ? 'selected' : ''}>${esc(i.n)}</option>`).join('')}</optgroup>`).join('')}</select></label><p class="nota">Así el menú lo aprovecha. Por ejemplo, “Pollo de ayer” puede contar como pollo. También puedes usarlo en tus propias recetas.</p>`}
  <details ${d.m ? 'open' : ''}><summary>¿Contiene algo de esto? Importa si hay dietas o alergias</summary><div>${CONTIENE.map(([k, n]) => `<label class="check"><input type="checkbox" name="m-${k}" ${(d.m || '').includes(k) ? 'checked' : ''}> ${n}</label>`).join('')}</div></details>` : ''}
  <button class="btn lleno" type="submit"><span>Guardar</span></button>${x ? boton('Quitar de mi cocina', 'quitar', { c: 'texto', d: { id } }) : ''}${id && mio ? boton('Eliminar este ingrediente', 'borrar-ing', { c: 'texto', i: 'basura', d: { id } }) : ''}</form>`);
}

/* ---------- menú y calendario ---------- */
function menu() {
  if (!S.menu) return vacio('Todavía no hay menú', 'Toca el botón y en un segundo tienes la semana resuelta.', boton('Resuélvelo por mí', 'resolver', { c: 'lleno grande', i: 'chispa' }) + `<a class="btn" href="#generar"><span>Escoger días y opciones</span></a>` + (S.historial.length ? `<a class="btn texto" href="#historial"><span>Ver menús anteriores</span></a>` : ''));
  const M = S.menu, sem = Math.ceil(M.dias.length / 7);
  V.sem = Math.min(V.sem, sem - 1);
  const ult = M.dias.at(-1).f, res = V.resultado;
  return `<header class="cab"><div><h1>Tu menú</h1><p>${may(fecha(M.dias[0].f, { day: 'numeric', month: 'long' }))}${M.dias.length > 1 ? ' al ' + fecha(ult, { day: 'numeric', month: 'long' }) : ''} · ${plural(M.personas, 'persona', 'personas')} · ${M.paises ? esc(nombreCocina(M.paises)) + ' · ' : ''}${MODOS[M.modo].n}</p></div><div class="acc">${segmento('Vista', [['semana', 'Semana', 'vista'], ['mes', 'Mes', 'vista']], V.vista)}<a class="btn lleno" href="#generar"><span>Nuevo menú</span></a></div></header>
  ${res && V.vista !== 'mes' ? `<div class="listo"><div><h2>Listo. No tienes que pensar más.</h2><p>${esc(res.t)}</p>${res.avisos.map(a => `<p>${esc(a)}</p>`).join('')}</div>${icoBtn('cerrar', 'Cerrar mensaje', 'cerrar-res')}</div>` : ''}
  ${arregloHTML()}
  ${V.vista === 'mes' ? mes() : semana(sem)}
  ${huecos() ? preguntasHTML() : ''}
  <div class="pie">${boton('Barajar otra vez', 'barajar', { i: 'cambio' })}<a class="btn" href="#historial"><span>Menús anteriores</span></a></div>`;
}
function semana(sem) {
  const ini = V.sem * 7, ds = S.menu.dias.slice(ini, ini + 7);
  return `${sem > 1 ? `<div class="pag">${icoBtn('izq', 'Semana anterior', 'sem', { v: -1 }, V.sem ? '' : 'inv')}<b>Semana ${V.sem + 1} de ${sem}</b>${icoBtn('der', 'Semana siguiente', 'sem', { v: 1 }, V.sem < sem - 1 ? '' : 'inv')}</div>` : ''}<div class="semana" style="--n:${ds.length}">${ds.map((d, k) => `<section class="${d.f === hoy() ? 'eshoy' : ''}"><h2>${d.f === hoy() ? 'Hoy' : may(fecha(d.f, { weekday: 'long' }))} <small>${fecha(d.f, { day: 'numeric', month: 'short' })}</small></h2>${platos(d, ini + k)}</section>`).join('')}</div>`;
}
function mes() {
  const M = S.menu, por = Object.fromEntries(M.dias.map((d, n) => [d.f, n]));
  const m0 = V.mes || (por[hoy()] != null ? hoy() : M.dias[0].f).slice(0, 7), a = aFecha(m0 + '-01');
  const huecos = a.getDay(), total = new Date(a.getFullYear(), a.getMonth() + 1, 0).getDate();
  const sel = V.dia && por[V.dia] != null ? V.dia : por[hoy()] != null ? hoy() : M.dias[0].f;
  const celdas = Array.from({ length: total }, (_, k) => {
    const f = `${m0}-${String(k + 1).padStart(2, '0')}`, n = por[f];
    if (n == null) return `<div class="dia"><b>${k + 1}</b></div>`;
    const rs = ['d', 'a', 'c'].map(x => rec(M.dias[n][x]?.r)).filter(Boolean);
    return `<button type="button" class="dia con ${f === sel ? 'sel' : ''}" data-a="dia" data-v="${f}" aria-pressed="${f === sel}" aria-label="${largo(f)}: ${esc(rs.map(r => r.n).join(', '))}"><b>${k + 1}</b><span>${rs.map(r => foto(r, 1)).join('')}</span></button>`;
  }).join('');
  return `<div class="pag">${icoBtn('izq', 'Mes anterior', 'mes', { v: -1 })}<b>${may(fecha(m0 + '-01', { month: 'long', year: 'numeric' }))}</b>${icoBtn('der', 'Mes siguiente', 'mes', { v: 1 })}</div>
  <div class="mes"><div class="dow">${['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb'].map(d => `<span>${d}</span>`).join('')}</div><div class="celdas">${'<i></i>'.repeat(huecos)}${celdas}</div></div>
  <section class="detalle"><h2>${largo(sel)}</h2>${platos(M.dias[por[sel]], por[sel])}</section>`;
}
const opcion = (a, x) => `<li><button type="button" data-a="poner" data-id="${esc(a.r.id)}">${foto(a.r, 1)}<span><b>${esc(a.r.n)}</b><small>${a.r.min} min · ${a.sin.length ? 'Sin ' + a.sin.slice(0, 3).map(i => ING[i].n.toLowerCase()).join(', ') : 'Lo tienes todo'}</small></span></button><a class="ib" href="#receta-${esc(a.r.id)}" aria-label="Ver receta: ${esc(a.r.n)}">${ico('der')}</a></li>`;
let ops = [];
function hojaCambiar(n, x) {
  V.cambio = { n, x };
  ops = alternativas({ ...entrada(), modo: S.menu.modo, recientes: [], prefs: { ...S.prefs, personas: S.menu.personas } }, S.menu.dias, n, x, hoy());
  const r = rec(S.menu.dias[n][x]?.r);
  abrirHoja(`Cambiar ${MOM[x].toLowerCase()}`, `<p>${largo(S.menu.dias[n].f)}${r ? `. Ahora: ${esc(r.n)}.` : '.'} El resto del menú se queda igual.</p>${ops.length ? '' : vacio('No sale otro plato', 'Con lo que queda en tu cocina no puedo hacer otra cosa para esta comida. Marca algo más y prueba otra vez.', boton('Ir a mi cocina', 'ir-despensa'))}${ops.length ? boton('Escoge tú por mí', 'poner', { c: 'lleno', i: 'chispa', d: { id: ops[0]?.r.id }, off: !ops.length }) : ''}${ops.length ? `<label class="busca">${ico('buscar')}<input id="busca-c" type="search" placeholder="Buscar un plato" aria-label="Buscar un plato" autocomplete="off"></label><ul class="ops" id="ops">${ops.slice(0, 12).map(opcion).join('')}</ul>` : ''}`);
}

/* ---------- recetas ---------- */
const FILTROS = [['puedo', 'Con lo que tengo'], ['', 'Todas'], ['mia', 'Mis recetas'], ['fav', 'Favoritas'], ...Object.entries(PAISES), ['eco', 'Económicas'], ['30', '30 minutos o menos'], ['ia', 'Creadas con IA']];
// Con despensa, la lista abre en lo que se puede cocinar.
const filtroR = () => V.filtro ?? (nDesp() ? 'puedo' : '');
function filtradas() {
  const q = quitaTildes(V.buscaR.trim()), f = filtroR(), si = new Set(posibles(entrada()).map(r => r.id));
  let l = Object.values(recetas()).filter(r => permitida(r, S.prefs) && (!q || quitaTildes(r.n + ' ' + r.ing.map(([i]) => ING[i].n).join(' ')).includes(q)));
  if (f === 'fav') l = l.filter(r => S.favs.includes(r.id));
  else if (f === '30') l = l.filter(r => r.min <= 30);
  else if (f === 'ia') l = l.filter(r => r.ia);
  else if (f === 'mia') l = l.filter(r => r.mia);
  else if (f === 'puedo') l = l.filter(r => si.has(r.id));
  else if (PAISES[f]) l = l.filter(r => paisesDe(r).includes(f));
  else if (f) l = l.filter(r => r.tags.includes(f));
  if (V.momR) l = l.filter(r => r.mom.includes(V.momR));
  if (V.tipoR) l = l.filter(r => r.tags.includes('sano') === (V.tipoR === 'sano'));
  if (!q) l.sort((a, b) => si.has(b.id) - si.has(a.id) || (b.ia || 0) - (a.ia || 0) || enCocina(b, S.prefs) - enCocina(a, S.prefs));
  return l;
}
function listaRecetas() {
  const l = filtradas();
  if (!l.length && (V.momR || V.tipoR)) return vacio('No hay recetas con esos filtros', 'Quita el momento o el tipo de comida para ver más.', boton('Quitar filtros', 'sin-filtros'));
  if (!l.length) return V.buscaR.trim() ? vacio('No encontré ese plato', 'Prueba otra palabra o toca “Todas”. Solo muestro recetas que cumplen tus preferencias.') : filtroR() === 'mia' ? vacio('Aún no tienes recetas tuyas', 'Añade las que haces en casa y entran al menú.', `<a class="btn lleno" href="#nueva"><span>Añadir mi receta</span></a>`) : filtroR() === 'fav' ? vacio('Aún no tienes favoritas', 'Toca el corazón de cualquier receta para guardarla aquí.') : filtroR() === 'puedo' ? vacio('Marca más ingredientes', 'Con lo que hay en tu cocina todavía no completo ninguna receta.', `<a class="btn lleno" href="#despensa"><span>Ir a mi cocina</span></a>`) : filtroR() === 'ia' ? vacio('Todavía no has creado recetas con IA', ia.estado().via ? 'Pide una con el botón de arriba.' : 'La IA no está conectada en este momento.') : vacio('No encontré recetas', 'Prueba con otro nombre, un ingrediente o menos restricciones en tus preferencias.');
  return `<p class="nota">${plural(l.length, 'receta', 'recetas')}</p><div class="rejilla">${l.slice(0, V.veces).map(r => tarjetaReceta(r, r.mia ? ' · Mía' : r.ia ? ' · IA' : '', S.favs.includes(r.id))).join('')}</div>${l.length > V.veces ? `<div class="pie">${boton('Ver más recetas', 'masrec')}</div>` : ''}`;
}
function vRecetas() {
  return `<header class="cab"><div><h1>Recetas</h1><p>Boricuas y de otros seis países, con cantidades y pasos.</p></div><div class="acc"><a class="btn lleno" href="#nueva">${ico('mas')}<span>Añadir mi receta</span></a>${ia.estado().via ? boton('Crear receta con IA', 'ia-receta', { i: 'chispa' }) : ''}</div></header>
  <div class="filtros"><label class="busca">${ico('buscar')}<input id="busca-r" type="search" placeholder="Buscar por plato o ingrediente" aria-label="Buscar recetas" value="${esc(V.buscaR)}" autocomplete="off"></label><div class="scroll">${FILTROS.filter(([v]) => v !== 'ia' || ia.estado().via || Object.keys(S.misRecetas).length).map(([v, t]) => chip(t, 'filtro', filtroR() === v, { v })).join('')}</div><div class="segs">${segmento('Momento', [['', 'Todo el día', 'momr'], ['d', 'Desayuno', 'momr'], ['a', 'Almuerzo y cena', 'momr']], V.momR)}${segmento('Tipo de comida', [['', 'Todas', 'tipor'], ['sano', 'Saludables', 'tipor'], ['normal', 'De siempre', 'tipor']], V.tipoR)}</div></div><div id="lista-r">${listaRecetas()}</div>`;
}
// Las tres partes del plato que está en el menú, y cada complemento con su receta.
function completoHTML(c, r) {
  if (V.ctx.x === 'd' || !c.con) return '';
  const falta = faltanA(r, S.prefs), suyas = [...'pav'].filter(p => !falta.includes(p));
  return `<section><h2>Tu plato completo</h2><ul class="partes"><li><span><small>${suyas.map(p => PARTES[p]).join(' y ') || 'Plato'}</small><b>${esc(r.n)}</b></span></li>${falta.map(p => { const l = COMP[c.con[p]]; return `<li><span><small>${PARTES[p]}</small><b>${l ? esc(l.n) : 'No encontré con qué'}</b></span>${c.ok ? '' : icoBtn(l ? 'cambio' : 'mas', `Cambiar ${PARTES[p].toLowerCase()}${l ? ': ' + l.n : ''}`, 'lado', { p })}</li>`; }).join('')}</ul></section>`;
}
function ladoHTML(k, l, personas) {
  const pl = planDe(l, personas);
  return `<section class="lado"><h2>${esc(l.n)}</h2><p class="nota">${PARTES[k]} · ${l.min} minutos</p><ul class="lista-i">${pl.partes.filter(x => !x.sin).map(x => `<li class="${x.falta ? '' : 'si'}"><i>${x.falta ? '' : ico('check')}</i><span>${esc(ING[x.j || x.i].n)}${x.falta ? ' <small>No lo tienes</small>' : ''}</span><b>${esc(x.j && x.j !== x.i ? ctd(x.n, ING[x.j].u) : ctd(x.q, ING[x.i].u))}</b></li>`).join('')}</ul><ol class="pasos">${l.pasos.map(t => `<li><span>${esc(t)}</span></li>`).join('')}</ol></section>`;
}
function hojaLado(p) {
  const { n, x } = V.ctx, id = S.menu.dias[n][x].con?.[p], l = otrosLados(conMenu(), S.menu.dias, n, x, p, hoy());
  abrirHoja(`Cambiar ${PARTES[p].toLowerCase()}`, l.length ? `<p>${id ? `Ahora: ${esc(COMP[id].n)}. ` : ''}Todo esto sale con lo que tienes.</p><ul class="ops lados">${l.map(o => `<li><button type="button" data-a="poner-lado" data-p="${p}" data-id="${o.r.id}"><span><b>${esc(o.r.n)}</b><small>${o.r.min} min</small></span></button></li>`).join('')}</ul>` : vacio('No sale otra opción', 'Marca algo más en tu cocina y prueba otra vez.', boton('Ir a mi cocina', 'ir-despensa')));
}
function vReceta(id) {
  const r = rec(id); if (!r) return vacio('No encontré esa receta', 'Puede que la hayas eliminado.', `<a class="btn lleno" href="#recetas"><span>Ver recetas</span></a>`);
  const p = V.porciones ??= V.ctx ? S.menu.personas : S.prefs.personas, pl = planDe(r, p), c = V.ctx && S.menu?.dias[V.ctx.n]?.[V.ctx.x], enMenu = c?.r === id;
  const nom = i => ING[i].n.toLowerCase(), sin = pl.partes.filter(x => x.sin).map(x => nom(x.i)), falta = pl.falta.map(nom), fav = S.favs.includes(id);
  return `<article class="ficha"><div class="ficha-f">${foto(r)}<a class="ib" href="#${enMenu ? 'menu' : 'recetas'}" data-a="volver" aria-label="Volver">${ico('izq')}</a>${icoBtn('corazon', fav ? 'Quitar de favoritas' : 'Guardar en favoritas', 'fav', { id }, 'fav' + (fav ? ' on' : ''))}</div>
  <div class="ficha-c"><h1>${esc(r.n)}</h1><p class="lead">${esc(r.desc)}</p><ul class="meta"><li>${paisesDe(r).map(p => PAISES[p]).join(', ')}</li><li>${ico('reloj')}${r.min} minutos</li><li>${ico('gente')}${plural(p, 'porción', 'porciones')}</li>${r.ia ? '<li>Creada con IA: revisa cantidades y alergias</li>' : ''}${r.mia ? '<li>Receta tuya</li>' : ''}</ul>
  <div class="acc">${enMenu ? boton(c.ok ? 'Marcar como pendiente' : 'Ya lo cociné', 'cocinado', { c: c.ok ? '' : 'lleno', i: 'check' }) + (c.ok ? '' : boton('Cambiar este plato', 'cambiar', { i: 'cambio', d: V.ctx })) : pl.ok ? boton('Poner en mi menú', 'ponermenu', { c: 'lleno', i: 'menu', d: { id } }) : ''}</div>
  ${enMenu ? completoHTML(c, r) : ''}
  <section><header><h2>Ingredientes</h2><div class="porc"><span>Porciones</span>${pasoNum('Porciones', p, 'porc')}</div></header><ul class="lista-i">${pl.partes.map(x => { const t = !x.sin && !x.falta, ct = x.j && x.j !== x.i ? ctd(x.n, ING[x.j].u) : ctd(x.q, ING[x.i].u); return `<li class="${t ? 'si' : ''}"><i>${t ? ico('check') : ''}</i><span>${esc(ING[x.j || x.i].n)}${x.falta ? ' <small>No lo tienes</small>' : x.sin ? ' <small>Opcional, se hace sin esto</small>' : x.j !== x.i ? ` <small>En vez de ${esc(nom(x.i))}</small>` : ''}</span><b>${esc(ct)}</b></li>`; }).join('')}</ul><p class="nota">${pl.ok ? (sin.length ? `La puedes hacer hoy sin ${esc(sin.join(', '))}. Salta ese ingrediente en los pasos.` : 'Tienes todo para esta receta.') : `Con tu cocina no sale: hace falta ${esc(falta.join(', '))}. Si lo tienes en casa, márcalo.`}</p>${pl.ok ? '' : `<div class="chips">${pl.falta.map(i => chip(ING[i].n, 'ing', false, { id: i })).join('')}</div>`}</section>
  <section><h2>Preparación</h2>${r.pasos.length ? `<ol class="pasos">${r.pasos.map(t => `<li><span>${esc(t)}</span></li>`).join('')}</ol>` : `<p class="nota">No anotaste la preparación. Puedes añadirla cuando quieras.</p>`}${r.pasos.length && p !== (r.para || 4) ? `<p class="nota">Los tiempos y las cantidades de agua de los pasos son para ${r.para || 4} porciones. Ajústalos a tu olla.</p>` : ''}</section>
  ${enMenu ? enOrden(c).map(([k, l]) => ladoHTML(k, l, p)).join('') : ''}
  <div class="acc">${r.mia ? `<a class="btn" href="#editar-${esc(id)}">${ico('lapiz')}<span>Editar mi receta</span></a>` : `<a class="btn" href="#version-${esc(id)}">${ico('lapiz')}<span>Hacer mi versión</span></a>${boton(S.prefs.noPlatos.includes(id) ? 'Volver a incluir este plato' : 'No me gusta, no lo pongas', 'nogusta', { c: 'texto', d: { id } })}`}${r.ia || r.mia ? boton('Eliminar esta receta', 'borrar-receta', { c: 'texto', i: 'basura', d: { id } }) : ''}</div>${credito(r)}</div></article>`;
}

/* ---------- lo mío: gustos, recetas e ingredientes propios ---------- */
function vMios() {
  const mias = Object.values(S.misRecetas), favs = S.favs.map(rec).filter(r => r && !r.mia), no = S.prefs.noPlatos.map(rec).filter(Boolean), ings = Object.values(ING).filter(i => i.mio);
  const tarj = l => `<div class="rejilla">${l.map(r => tarjetaReceta(r, r.ia ? ' · IA' : '', S.favs.includes(r.id))).join('')}</div>`;
  return `<header class="cab"><div><h1>Mis platos</h1><p>Lo que añades aquí sale más en tus menús, siempre que tengas los ingredientes.</p></div></header>
  <section class="banda"><h2>Platos que me gustan</h2>${favs.length ? tarj(favs) : '<p>Escoge los que más comen en tu casa y los pongo más a menudo.</p>'}${boton('Añadir platos que me gustan', 'gustos', { c: 'lleno', i: 'corazon' })}</section>
  <section class="banda"><h2>Mis recetas</h2>${mias.length ? tarj(mias) : '<p>Guarda las recetas que haces en casa. Con el nombre y los ingredientes basta.</p>'}<a class="btn lleno" href="#nueva">${ico('mas')}<span>Añadir mi receta</span></a></section>
  <section class="banda"><h2>Mis ingredientes</h2>${ings.length ? `<div class="chips">${ings.map(i => `<button type="button" class="chip" data-a="editar" data-id="${esc(i.id)}">${esc(i.n)}${ico('lapiz')}</button>`).join('')}</div>` : '<p>Si algo que usas no está en la lista, añádelo.</p>'}${boton('Añadir ingrediente', 'nuevo', { c: 'lleno', i: 'mas' })}</section>
  ${no.length ? `<section class="banda"><h2>No me los pongas</h2><p>Toca uno para que vuelva a salir.</p><div class="chips">${no.map(r => `<button type="button" class="chip" data-a="nogusta" data-id="${esc(r.id)}" aria-label="Volver a incluir ${esc(r.n)}">${esc(r.n)}${ico('cerrar')}</button>`).join('')}</div></section>` : ''}`;
}
function listaGustos(t) {
  const q = quitaTildes(t.trim()), si = new Set(posibles(entrada()).map(r => r.id));
  const l = Object.values(recetas()).filter(r => permitida(r, S.prefs) && (!q || quitaTildes(r.n).includes(q))).sort((a, b) => enCocina(b, S.prefs) - enCocina(a, S.prefs) || si.has(b.id) - si.has(a.id)).slice(0, q ? 20 : 40);
  return `${q ? `<li><button type="button" data-a="crear-plato"><span class="mas">${ico('mas')}</span><span><b>Añadir “${esc(t.trim())}” como plato mío</b><small>Pones los ingredientes y entra al menú</small></span></button></li>` : ''}${l.map(r => { const f = S.favs.includes(r.id); return `<li><button type="button" data-a="gusta" data-id="${esc(r.id)}" aria-pressed="${f}">${foto(r, 1)}<span><b>${esc(r.n)}</b><small>${r.min} min · ${si.has(r.id) ? 'Sale con tu cocina' : 'Te falta algún ingrediente'}</small></span><i class="fav-i">${ico('corazon')}</i></button></li>`; }).join('')}`;
}
const hojaGustos = () => abrirHoja('Platos que me gustan', `<p>Toca los que te gustan. Si no está, escribe el nombre y añádelo.</p><label class="busca">${ico('buscar')}<input id="busca-g" type="search" placeholder="Escribe un plato" aria-label="Escribe un plato" maxlength="70" autocomplete="off"></label><ul class="ops gustos" id="gustos">${listaGustos('')}</ul>${boton('Listo', 'cerrar', { c: 'lleno grande' })}`);

const unidades = (i, u) => { const l = i ? [i.u, ...Object.keys(i.alt)] : UNIDADES; return l.map(k => `<option value="${k}" ${k === u ? 'selected' : ''}>${k === 'ud' ? 'unidad' : k}</option>`).join(''); };
const filaIng = (i, q, op) => `<li class="fi"><label>Ingrediente<input name="ri" list="dl-ing" maxlength="50" autocomplete="off" value="${esc(i ? i.n : '')}"></label><label>Cantidad<input name="rq" type="number" inputmode="decimal" min="0" step="any" placeholder="Al gusto" value="${q || ''}"></label><label>Unidad<select name="ru">${unidades(i, i?.u)}</select></label><label class="check"><input name="ro" type="checkbox" ${op ? 'checked' : ''}> Se puede hacer sin esto</label>${icoBtn('basura', 'Quitar ingrediente', 'quitar-fila')}<p class="nota" role="status"></p></li>`;
function vForm(id, version) {
  const r = id && rec(id); if (id && (!r || !version && !r.mia)) return vacio('No encontré esa receta', 'Puede que la hayas eliminado.', `<a class="btn lleno" href="#mios"><span>Ver mis platos</span></a>`);
  const para = r?.para || (r ? 4 : S.prefs.personas), k = para / 4, pais = r ? paisesDe(r)[0] : S.prefs.paises[0] || 'otros', nombre = r ? r.n + (version ? ' a mi manera' : '') : V.nombre || '';
  V.nombre = ''; V.foto = r && !version ? S.fotos[id] || null : null;
  const filas = r ? r.ing.map(([i, q]) => filaIng(ING[i], +(q * k).toFixed(3), r.omite.includes(i))).join('') : filaIng() + filaIng() + filaIng();
  return `<header class="cab"><div><h1>${r && !version ? 'Editar mi receta' : version ? 'Mi versión' : 'Añadir mi receta'}</h1><p>Con el nombre y los ingredientes basta. Lo demás es opcional.</p></div></header>
  <form class="receta-f" data-f="receta" data-id="${esc(r && !version ? id : '')}">
  <label>Nombre del plato<input id="r-n" name="n" required maxlength="70" value="${esc(nombre)}" autocomplete="off"></label>
  <fieldset><legend>¿Cuándo lo comes?</legend><div class="acc"><label class="check"><input type="checkbox" name="d" ${r?.mom.includes('d') ? 'checked' : ''}> Desayuno</label><label class="check"><input type="checkbox" name="ac" ${!r || r.mom.includes('a') ? 'checked' : ''}> Almuerzo o cena</label></div></fieldset>
  <div class="tres"><label>Porciones<input name="para" type="number" inputmode="numeric" min="1" max="50" required value="${para}"></label><label>Minutos<input name="min" type="number" inputmode="numeric" min="1" max="600" value="${r?.min || 30}"></label><label>País<select name="pais">${Object.entries(PAISES).map(([c, n]) => `<option value="${c}" ${c === pais ? 'selected' : ''}>${n}</option>`).join('')}</select></label></div>
  <fieldset><legend>Ingredientes</legend><p class="nota">Escribe cualquier cosa. Si no está en el catálogo, la añado a tus ingredientes. Sin cantidad, solo reviso que lo tengas.</p><ul id="filas">${filas}</ul>${boton('Añadir otro ingrediente', 'otra-fila', { i: 'mas' })}<datalist id="dl-ing">${Object.values(ING).map(i => `<option value="${esc(i.n)}">`).join('')}</datalist></fieldset>
  <label>Preparación (opcional)<textarea name="pasos" rows="5" maxlength="4000" placeholder="Escribe un paso en cada línea">${esc((r?.pasos || []).join('\n'))}</textarea></label>
  <fieldset><legend>Foto (opcional)</legend><div id="r-foto">${V.foto ? `<img src="${esc(V.foto)}" alt="Tu foto" width="240" height="180">` : ''}</div><label class="btn archivo">${ico('mas')}<span>Escoger una foto</span><input id="r-img" type="file" accept="image/*"></label><p class="nota">Tu foto se guarda solo en este dispositivo. Sin foto, uso la de un plato parecido.</p></fieldset>
  ${r && !version ? '' : '<label class="check"><input type="checkbox" name="tengo"> Tengo todos estos ingredientes en casa</label>'}
  <p id="r-e" class="error" role="alert"></p>
  <div class="fija"><button class="btn lleno grande" type="submit"><span>Guardar receta</span></button><a class="btn" href="#${r && !version ? 'receta-' + esc(id) : 'mios'}"><span>Cancelar</span></a></div></form>`;
}
// La foto del catálogo que más se parece, por nombre e ingredientes.
function fotoParecida(n, ids) {
  const w = quitaTildes(n).split(/\W+/).filter(x => x.length > 3), p = r => { const t = quitaTildes(r.n), k = r.ing.map(([i]) => i).filter(i => !ING[i].b), c = k.filter(i => ids.includes(i) || ids.some(j => ING[j].como === i)).length; return w.filter(x => t.includes(x)).length * .5 + c / (k.length + ids.length - c || 1) * 2; };
  return Object.values(RECETAS).reduce((a, b) => p(b) > p(a) ? b : a).foto;
}
async function leerFoto(f) {
  const b = await createImageBitmap(f), W = 640, H = 480, e = Math.max(W / b.width, H / b.height), c = Object.assign(document.createElement('canvas'), { width: W, height: H });
  c.getContext('2d').drawImage(b, (W - b.width * e) / 2, (H - b.height * e) / 2, b.width * e, b.height * e);
  return c.toDataURL('image/jpeg', .72);
}

/* ---------- generar y preferencias ---------- */
const paisesHTML = () => { const l = S.prefs.paises; return `<div class="chips">${Object.entries(PAISES).map(([k, n]) => chip(n, 'pais', l.includes(k), { v: k })).join('')}${chip('Mixto: todos', 'pais', !l.length, { v: '' })}</div><p class="nota">${l.length === 1 ? 'Toca otro país para combinarlos.' : l.length ? 'Reparto los platos entre los países que marcaste.' : 'Mezclo platos de todos los países.'}</p>`; };
const cocinaHTML = () => `<section class="banda"><h2>¿De qué país quieres comer?</h2>${paisesHTML()}${S.menu && S.menu.dias.at(-1).f >= hoy() && S.menu.paises?.join() !== S.prefs.paises.join() ? `<p>Tu menú actual no cambia hasta que crees uno nuevo.</p>${boton('Crear menú con esta selección', 'resolver', { c: 'lleno', i: 'chispa' })}` : ''}</section>`;
function prefsHTML() {
  const p = S.prefs, L = [0, 20, 30, 45, 60, 90];
  return `<fieldset class="ancho"><legend>¿De qué país quieres comer?</legend>${paisesHTML()}</fieldset>
  <fieldset><legend>¿Para cuántas personas?</legend>${pasoNum('Personas', p.personas, 'personas')}</fieldset>
  <fieldset><legend>Tiempo máximo para cocinar</legend><div class="chips">${L.map(m => chip(m ? m + ' min' : 'Sin límite', 'tiempo', p.tiempo === m, { v: m })).join('')}</div>${p.tiempo ? `<label class="check"><input id="finde" type="checkbox" ${p.finde ? 'checked' : ''}> Los fines de semana puedo cocinar con calma</label>` : ''}</fieldset>
  <fieldset><legend>Comidas que quieres planificar</legend><div class="chips">${Object.entries(MOM).map(([k, n]) => chip(n, 'momento', p.momentos.includes(k), { v: k })).join('')}</div></fieldset>
  <fieldset><legend>Alimentación</legend><div class="chips">${DIETAS.map(d => chip(d.n, 'dieta', p.dietas.includes(d.id), { v: d.id })).join('')}</div><p class="nota">Si hay una alergia en casa, confirma siempre las etiquetas de los productos.</p></fieldset>
  <fieldset><legend>No me gusta o no puedo comer</legend>${p.excluir.length ? `<div class="chips">${p.excluir.map(i => `<button type="button" class="chip" data-a="incluir" data-v="${i}" aria-pressed="true" aria-label="Volver a incluir ${esc(ING[i]?.n)}">${esc(ING[i]?.n)}${ico('cerrar')}</button>`).join('')}</div>` : ''}<select id="excluir" aria-label="Excluir un ingrediente"><option value="">Escoge un ingrediente para excluirlo</option>${CATS.map(c => `<optgroup label="${esc(c)}">${Object.values(ING).filter(i => i.cat === c && !p.excluir.includes(i.id)).map(i => `<option value="${i.id}">${esc(i.n)}</option>`).join('')}</optgroup>`).join('')}</select></fieldset>`;
}
function vGenerar() {
  const g = V.gen, via = ia.estado().via; g.inicio ||= hoy();
  return `<header class="cab"><div><h1>Crear un menú</h1><p>Sale solo de tu cocina, sin comprar nada. ${saleTxt()}</p></div></header><div class="form">
  <fieldset><legend>¿Cuántos días?</legend>${segmento('Días', [[7, '7 días', 'gdias'], [15, '15 días', 'gdias'], [30, '30 días', 'gdias']], g.dias)}</fieldset>
  <fieldset><legend>Empieza el</legend><input id="inicio-g" type="date" value="${g.inicio}" min="${hoy()}" aria-label="Fecha de inicio"></fieldset>
  <fieldset class="ancho"><legend>Estilo</legend><div class="estilos">${Object.entries(MODOS).map(([k, m]) => `<button type="button" data-a="gmodo" data-v="${k}" aria-pressed="${g.modo === k}"><b>${m.n}</b><small>${m.d}</small></button>`).join('')}</div></fieldset>
  ${prefsHTML()}
  ${via ? `<fieldset class="ancho"><legend>Petición para la IA (opcional)</legend><textarea id="pedido" rows="2" maxlength="300" placeholder="Por ejemplo: el viernes quiero algo especial">${esc(g.pedido)}</textarea></fieldset>` : ''}</div>
  <div class="fija">${boton('Crear menú', 'generar', { c: 'lleno grande', i: 'chispa', off: V.ocupado })}${via ? boton(V.ocupado ? 'La IA está pensando…' : 'Crear con IA', 'ia-menu', { off: V.ocupado }) : ''}</div>${S.menu ? '<p class="nota">Tu menú actual se guarda en el historial.</p>' : ''}`;
}
function vAjustes() {
  const via = ia.estado().via;
  return `<header class="cab"><div><h1>Preferencias</h1><p>Se guardan solas y se aplican a cada menú nuevo.</p></div></header><div class="form">${prefsHTML()}</div>
  <section class="info"><h2>Inteligencia artificial</h2><p>${via === 'claude' ? 'Conectada con Claude. Puedes crear recetas y menús personalizados; la primera vez te pide permiso.' : via === 'servidor' ? 'Conectada con la API de Claude configurada en tu servidor.' : 'No hay una API de IA conectada. Los menús se crean con el motor local, que funciona completo y sin costo.'}</p></section>
  ${cuenta.sesion() ? `<section class="info"><h2>Tu cuenta</h2><p>Entraste con el ${esc(cuenta.bonito(cuenta.sesion().tel))}.</p><div class="acc">${boton('Cerrar sesión', 'salir')}<a class="btn" href="#privacidad"><span>Privacidad</span></a>${boton('Eliminar mi cuenta', 'eliminar-cuenta', { c: 'texto', i: 'basura' })}</div></section>` : ''}
  ${instalarHTML()}
  <section class="info"><h2>Tu información</h2><p>${guardado === 'cuenta' ? cuenta.activa ? 'Se guarda en este dispositivo y en tu cuenta. Tus fotos, solo en este dispositivo.' : 'Se guarda en este dispositivo y en tu espacio privado de claude.ai.' : guardado === 'memoria' ? 'Este navegador no permite guardar datos. Haz una copia antes de cerrar.' : 'Se guarda en este dispositivo y en este navegador.'} ${plural(nDesp(), 'ingrediente', 'ingredientes')}, ${plural(S.favs.length, 'favorita', 'favoritas')} y ${plural(S.historial.length, 'menú anterior', 'menús anteriores')}.</p><div class="acc"><a class="btn" href="#historial"><span>Menús anteriores</span></a>${boton('Hacer una copia', 'copia')}${boton('Restaurar una copia', 'restaurar')}${boton('Borrar todo', 'borrar', { c: 'texto', i: 'basura' })}</div></section>
  <section class="info"><h2>Acerca de</h2><p>Las fotos tienen licencia libre. <a href="#creditos">Créditos de las fotos</a></p></section>`;
}
/* ---------- cuenta ---------- */
function vEntrar() {
  const e = V.entrar ||= { paso: 'tel', tel: '' };
  return `<section class="entrar"><img class="marca-g" src="logo.webp" alt="" width="152" height="192">${e.paso === 'tel' ? `<h1>Entra a Kcocino</h1><p>Escribe tu número y te enviamos un código. Si es tu primera vez, así creas tu cuenta.</p>
  <form data-f="tel"><label>Número de teléfono<input id="e-tel" name="tel" type="tel" inputmode="tel" autocomplete="tel" required placeholder="787 555 1234" value="${esc(e.tel)}"></label><p id="e-e" class="error" role="alert"></p><button class="btn lleno grande" type="submit"><span>Enviarme el código</span></button></form>
  <p class="nota">Al continuar aceptas recibir un mensaje de texto con tu código. Tu compañía puede cobrarte el mensaje. Usamos tu número solo para que entres. <a href="#privacidad">Privacidad</a></p>` : `<h1>Escribe el código</h1><p>Lo enviamos por mensaje al ${esc(cuenta.bonito(e.tel))}.</p>
  <form data-f="codigo"><label>Código de 6 números<input id="e-cod" name="cod" inputmode="numeric" autocomplete="one-time-code" pattern="[0-9 ]*" maxlength="8" required></label><p id="e-e" class="error" role="alert"></p><button class="btn lleno grande" type="submit"><span>Entrar</span></button></form>
  <div class="acc">${boton('Enviar otro código', 'otro-codigo', { c: 'texto' })}${boton('Cambiar el número', 'otro-tel', { c: 'texto' })}</div>`}</section>`;
}
function vPrivacidad() {
  return `<header class="cab"><div><h1>Privacidad</h1><p>Qué guarda Kcocino y para qué.</p></div></header>
  <section class="info"><h2>Tu número de teléfono</h2><p>Sirve solo para que entres a tu cuenta con un código. No lo usamos para enviarte promociones ni lo vendemos.</p></section>
  <section class="info"><h2>Lo que guardas en la app</h2><p>Tus ingredientes, preferencias (también dietas y alergias), menús, favoritas y recetas se guardan en tu cuenta para que las veas en cualquier teléfono. Otras personas que usan la app no pueden verlas. Tus fotos no salen de tu dispositivo.</p></section>
  <section class="info"><h2>Quién nos ayuda</h2><p>Supabase guarda las cuentas y la información. El proveedor de mensajes recibe tu número para enviarte el código.</p></section>
  <section class="info"><h2>Eliminar tu cuenta</h2><p>En Preferencias, toca “Eliminar mi cuenta”. Se borran tu número y todo lo que guardaste. No se puede deshacer.</p></section>
  <a class="btn" href="#${cuenta.activa && !cuenta.sesion() ? 'inicio' : 'ajustes'}">${ico('izq')}<span>Volver</span></a>`;
}
// Envía un formulario de la cuenta: evita el doble toque y muestra el error en su lugar.
async function tramite(tarea) {
  if (V.ocupado) return; V.ocupado = true;
  const b = $('.entrar button[type=submit]'); if (b) b.disabled = true; if ($('#e-e')) $('#e-e').textContent = '';
  try { await tarea(); } catch (e) { if ($('#e-e')) $('#e-e').textContent = e.message; else aviso(e.message); } finally { V.ocupado = false; if (b) b.disabled = false; }
}
async function codigoNuevo(tel) {
  const falta = Math.ceil(((V.entrar.envio || 0) + 60000 - Date.now()) / 1000);
  if (falta > 0 && V.entrar.a === tel) throw Error(`Espera ${falta} segundos para pedir otro código.`);
  await cuenta.pedirCodigo(tel); V.entrar = { paso: 'codigo', tel, a: tel, envio: Date.now() };
}
const enlazar = () => conectarNube(nuevo => { ponerLados(); if (!enForm() && (nuevo || ruta() === 'ajustes')) pinta(); });
function vHistorial() {
  return `<header class="cab"><div><h1>Menús anteriores</h1><p>Vuelve a usar una semana que te gustó.</p></div></header>${S.historial.length ? `<div class="hist">${S.historial.map((m, k) => { const rs = [...new Set(m.dias.flatMap(d => [d.a?.r, d.c?.r]))].map(rec).filter(Boolean); return `<article><div>${rs.slice(0, 5).map(r => foto(r, 1)).join('')}</div><h2>${may(fecha(m.dias[0].f, { day: 'numeric', month: 'long', year: 'numeric' }))}</h2><p>${plural(m.dias.length, 'día', 'días')} · ${MODOS[m.modo].n} · ${esc(rs.slice(0, 3).map(r => r.n).join(', '))}</p><div class="acc">${boton('Usar desde hoy', 'reusar', { c: 'lleno', d: { id: k } })}${boton('Eliminar', 'borrar-hist', { c: 'texto', d: { id: k } })}</div></article>`; }).join('')}</div>` : vacio('Aún no hay menús anteriores', 'Cuando crees un menú nuevo, el que tenías se guarda aquí.')}`;
}
function vCreditos() {
  return `<header class="cab"><div><h1>Créditos de las fotos</h1><p>Todas vienen de Flickr con licencia libre. Las recortamos y comprimimos.</p></div></header><ul class="cred">${Object.values(RECETAS).map(r => { const c = CREDITOS[r.foto]; return `<li><b>${esc(r.n)}</b><span><a href="${esc(c.u)}" target="_blank" rel="noopener">${esc(c.t || 'Foto original')}</a>, ${esc(c.a)}. <a href="${esc(c.lu)}" target="_blank" rel="noopener">${esc(c.l)}</a></span></li>`; }).join('')}</ul>`;
}

/* ---------- lógica ---------- */
function archivar() {
  V.undo = { menu: copia(S.menu), historial: copia(S.historial), claves: ['menu', 'historial'] };
  if (S.menu && S.menu.dias.length > 1) S.historial = [S.menu, ...S.historial].slice(0, 12);
}
function estrenar(dias, modo, avisos, nota = '') {
  archivar();
  S.menu = { id: Date.now(), modo, personas: S.prefs.personas, paises: [...S.prefs.paises], dias };
  guardar('menu', 'historial');
  const t = dias.reduce((a, d) => a + ['d', 'a', 'c'].filter(x => d[x]).length, 0);
  V.vista = 'semana'; V.sem = 0; V.dia = null; V.mes = null;
  V.resultado = { avisos, t: `${nota}${plural(t, 'comida planificada', 'comidas planificadas')} solo con lo que tienes. No hay que comprar nada.` };
  cerrarHoja(); ir('menu'); if (V.undo.menu) aviso('Menú listo', true);
}
function noSale() {
  const l = preguntas(entrada());
  abrirHoja('Todavía no sale ningún plato', `<p>${nDesp() ? 'Con lo que marcaste no completo ninguna receta que cumpla tus preferencias.' : 'Primero marca lo que hay en tu casa. El menú sale solo de ahí.'}</p>${nDesp() && l.length ? `<p>¿Tienes algo de esto? Márcalo y prueba otra vez.</p><div class="chips">${l.map(i => chip(ING[i].n, 'ing', false, { id: i })).join('')}</div>` : ''}<div class="col">${nDesp() ? boton('Probar otra vez', 'resolver', { c: 'lleno grande', i: 'chispa' }) : ''}${boton(nDesp() ? 'Ver toda mi cocina' : 'Marcar lo que tengo', 'ir-despensa', { c: nDesp() ? 'grande' : 'lleno grande' })}</div>`);
}
// Quita los platos que ya no salen y llena los huecos, sin tocar los demás.
function reparar(dias, modo, personas, base = {}) {
  const o = { ...entrada(), ...base, prefs: { ...S.prefs, personas } };
  dias = copia(dias); imposibles({ dias }, o, hoy()).forEach(([n, x]) => delete dias[n][x]);
  return generar({ ...o, previos: dias, modo, inicio: hoy() });
}
function arreglar() {
  V.undo = { menu: copia(S.menu), claves: ['menu'] };
  const g = reparar(S.menu.dias, S.menu.modo, S.menu.personas); S.menu.dias = g.dias;
  guardar('menu'); V.resultado = null; pinta(); const f = sinCompletar(); aviso(g.huecos ? 'Todavía hay comidas sin plato. Marca algo más en tu cocina.' : f.length ? `Todavía falta ${partesTxt(f)} en ${plural(f.length, 'plato', 'platos')}. Marca algo más en tu cocina.` : 'Tu menú ya sale completo con lo que tienes', true);
}
function crear(dias, modo, inicio = hoy()) {
  if (!S.prefs.momentos.length) { S.prefs.momentos = ['d', 'a', 'c']; guardar('prefs'); }
  const g = generar({ ...entrada(), dias, modo, inicio });
  if (!g.dias.some(d => d.d || d.a || d.c)) return noSale();
  estrenar(g.dias, modo, g.avisos);
}
function resolver(modo = 'normal') {
  if (!nDesp()) return noSale();
  crear(7, modo);
}
// Plan para hoy sin tocar los demás días.
function soloHoy(modo) {
  const n = S.menu?.dias.findIndex(d => d.f === hoy()) ?? -1;
  if (n < 0) return crear(1, modo);
  V.undo = { menu: copia(S.menu), claves: ['menu'] };
  const previos = copia(S.menu.dias), d = previos[n];
  for (const x of 'dac') if (d[x] && !d[x].ok) delete d[x];
  const g = generar({ ...entrada(), prefs: { ...S.prefs, personas: S.menu.personas }, previos, modo, inicio: hoy() });
  if (!'dac'.split('').some(x => g.dias[n][x])) return noSale();
  S.menu.dias = g.dias;
  guardar('menu'); cerrarHoja(); V.resultado = null; ir('inicio'); aviso(g.avisos[0] || 'Cambié las comidas de hoy', true);
}
function cocinado() {
  const c = S.menu.dias[V.ctx.n][V.ctx.x], r = rec(c.r);
  if (c.ok) {
    for (const [id, q] of Object.entries(c.uso || {})) if (S.despensa[id]?.q != null) S.despensa[id].q = +(S.despensa[id].q + q).toFixed(3);
    delete c.ok; delete c.uso; aviso('Lo devolví a pendientes');
  } else {
    c.ok = 1; c.uso = {};
    for (const parte of [r, ...enOrden(c).map(([, l]) => l)]) for (const [i, q] of Object.entries(planDe(parte, S.menu.personas).usa)) {
      let resta = q;
      for (const [id, x] of Object.entries(S.despensa)) {
        if ((x.como || x.id) !== i || x.q == null || resta <= 0) continue;
        const u = Math.min(x.q, resta); x.q = +(x.q - u).toFixed(3); resta -= u; c.uso[id] = +((c.uso[id] || 0) + u).toFixed(3);
      }
    }
    aviso(Object.keys(c.uso).length ? 'Buen provecho. Descontamos lo usado de tu cocina.' : 'Buen provecho.');
  }
  guardar('menu', 'despensa'); pinta();
}
const alterna = (l, v) => l.includes(v) ? l.filter(x => x !== v) : [...l, v];
async function copiar(t, ok) {
  try { await navigator.clipboard.writeText(t); aviso(ok); }
  catch { abrirHoja('Copia este texto', `<textarea id="copia-t" rows="10" readonly>${esc(t)}</textarea>`); $('#copia-t').select(); }
}
async function conIA(tarea) {
  if (V.ocupado) return; V.ocupado = true;
  try { await tarea(); } catch (e) { if ($('#ia-e')) $('#ia-e').textContent = e.message; else aviso(e.message); } finally { V.ocupado = false; if ($('#ia-b')) $('#ia-b').disabled = false; if (ruta() === 'generar') pinta(); }
}
const despTxt = () => Object.values(S.despensa).map(x => (x.n || ING[x.id]?.n) + (x.q != null ? ` (${cant(x.q, x.u || ING[x.id]?.u || 'ud')})` : ''));

const ACC = {
  resolver: () => resolver(), arreglar, 'ir-despensa': () => { cerrarHoja(); ir('despensa'); }, cerrar: cerrarHoja,
  modo: d => abrirHoja(MODOS[d.v].n, `<p>${MODOS[d.v].d}. ¿Para cuándo?</p><div class="col">${boton('Solo para hoy', 'solo-hoy', { c: 'lleno grande', d: { v: d.v } })}${boton('Para toda la semana', 'semana-modo', { c: 'grande', d: { v: d.v } })}</div>${S.menu ? '<p class="nota">“Solo para hoy” deja igual los demás días.</p>' : ''}`),
  'solo-hoy': d => soloHoy(d.v), 'semana-modo': d => crear(7, d.v), barajar: () => crear(S.menu.dias.length, S.menu.modo, S.menu.dias[0].f < hoy() ? hoy() : S.menu.dias[0].f),
  deshacer: () => { const u = V.undo; if (!u) return; u.claves.forEach(k => S[k] = u[k]); registrar(S.misIng); guardar(...u.claves); V.undo = null; V.resultado = null; aviso('Listo, como estaba'); pinta(); },
  ing: d => {
    const x = S.despensa[d.id];
    if (x && x.q != null) { V.undo = { despensa: copia(S.despensa), claves: ['despensa'] }; delete S.despensa[d.id]; aviso(`Quité ${x.n || ING[d.id].n}`, true); }
    else if (x) delete S.despensa[d.id]; else S.despensa[d.id] = { id: d.id, q: null };
    guardar('despensa'); pinta();
    document.querySelectorAll(`#hoja [data-a="ing"][data-id="${CSS.escape(d.id)}"]`).forEach(b => b.setAttribute('aria-pressed', !!S.despensa[d.id]));
  },
  paquete: d => { const p = PAQUETES.find(x => x.id === d.id), t = p.ids.every(i => S.despensa[i]); V.undo = { despensa: copia(S.despensa), claves: ['despensa'] }; p.ids.forEach(i => { if (t) delete S.despensa[i]; else S.despensa[i] ||= { id: i, q: null }; }); guardar('despensa'); pinta(); aviso(t ? `Quité ${p.n}` : `Añadí ${p.n}. Desmarca lo que no tengas.`, true); },
  editar: d => hojaIngrediente(d.id), nuevo: () => hojaIngrediente(), quitar: d => { V.undo = { despensa: copia(S.despensa), claves: ['despensa'] }; delete S.despensa[d.id]; guardar('despensa'); cerrarHoja(); pinta(); aviso('Ingrediente eliminado', true); },
  'borrar-ing': d => {
    const l = usadoEn(d.id); if (l.length) return aviso(`Lo usa tu receta “${l[0].n}”. Quítalo de ahí primero.`);
    V.undo = { misIng: copia(S.misIng), despensa: copia(S.despensa), prefs: copia(S.prefs), claves: ['misIng', 'despensa', 'prefs'] };
    delete S.misIng[d.id]; delete S.despensa[d.id]; S.prefs.excluir = S.prefs.excluir.filter(x => x !== d.id); registrar(S.misIng);
    guardar('misIng', 'despensa', 'prefs'); cerrarHoja(); pinta(); aviso('Ingrediente eliminado', true);
  },
  gustos: hojaGustos, 'crear-plato': () => { V.nombre = may($('#busca-g').value.trim()); cerrarHoja(); ir('nueva'); },
  gusta: d => { S.favs = alterna(S.favs, d.id); guardar('favs'); $(`#gustos [data-id="${CSS.escape(d.id)}"]`).setAttribute('aria-pressed', S.favs.includes(d.id)); pinta(); },
  nogusta: d => {
    const p = S.prefs, pon = !p.noPlatos.includes(d.id), n = rec(d.id).n;
    V.undo = { prefs: copia(p), favs: [...S.favs], menu: copia(S.menu), claves: ['prefs', 'favs', 'menu'] };
    p.noPlatos = alterna(p.noPlatos, d.id); if (pon) S.favs = S.favs.filter(x => x !== d.id);
    // Si estaba en el menú, pone otro en su lugar.
    if (pon && S.menu) { let k = 0; const dias = copia(S.menu.dias); dias.forEach(x => { for (const m of 'dac') if (x[m]?.r === d.id && !x[m].ok && x.f >= hoy()) { delete x[m]; k++; } }); if (k) S.menu.dias = reparar(dias, S.menu.modo, S.menu.personas).dias; }
    guardar('prefs', 'favs', 'menu'); V.ctx = null; if (ruta() === 'receta-' + d.id && pon) ir('recetas'); else pinta();
    aviso(pon ? `No pongo más “${n}”` : `“${n}” vuelve a salir`, true);
  },
  'otra-fila': () => { $('#filas').insertAdjacentHTML('beforeend', filaIng()); $('#filas li:last-child input').focus(); },
  'quitar-fila': (d, b) => { b.closest('li').remove(); if (!$('#filas li')) $('#filas').innerHTML = filaIng(); },
  vaciar: () => { V.undo = { despensa: copia(S.despensa), claves: ['despensa'] }; S.despensa = {}; guardar('despensa'); pinta(); aviso('Vacié tu cocina', true); },
  cat: d => { V.cat = d.v; pinta(); }, filtro: d => { V.filtro = d.v; V.veces = 24; pinta(); }, masrec: () => { V.veces += 24; pinta(); },
  vista: d => { V.vista = d.v; pinta(); }, sem: d => { V.sem = Math.max(0, V.sem + +d.v); pinta(); }, dia: d => { V.dia = d.v; pinta(); if (innerWidth < 760) $('.detalle')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); },
  mes: d => { const b = aFecha((V.mes || (S.menu.dias.some(x => x.f === hoy()) ? hoy() : S.menu.dias[0].f).slice(0, 7)) + '-01'); b.setMonth(b.getMonth() + +d.v); V.mes = isoLocal(b).slice(0, 7); pinta(); },
  'cerrar-res': () => { V.resultado = null; pinta(); },
  momr: d => { V.momR = d.v; V.veces = 24; pinta(); },
  tipor: d => { V.tipoR = d.v; V.veces = 24; pinta(); },
  'sin-filtros': () => { V.momR = V.tipoR = ''; pinta(); },
  instalar: async () => { const e = V.instala; if (!e) return hojaInstalar(); V.instala = null; e.prompt(); if ((await e.userChoice).outcome === 'accepted') aviso('Kcocino se está instalando'); },
  'otro-tel': () => { V.entrar.paso = 'tel'; pinta(); $('#e-tel').focus(); },
  'otro-codigo': () => tramite(async () => { await codigoNuevo(V.entrar.tel); pinta(); aviso('Te enviamos otro código'); }),
  salir: () => abrirHoja('Cerrar sesión', `<p>Tu cocina, tus menús y tus recetas quedan guardados en tu cuenta. ${Object.keys(S.fotos).length ? 'Las fotos que subiste están solo en este dispositivo y se borran.' : ''}</p><div class="col">${boton('Cerrar sesión', 'salir-si', { c: 'lleno grande' })}${boton('Cancelar', 'cerrar', { c: 'grande' })}</div>`),
  'salir-si': () => tramite(async () => {
    if (!await subirTodo()) throw Error('Hay cambios sin guardar en tu cuenta. Conéctate a internet y prueba otra vez.');
    await cuenta.salir(); fueraDeAqui('Cerraste la sesión');
  }),
  'eliminar-cuenta': () => abrirHoja('¿Eliminar tu cuenta?', `<p>Se borran tu número, tu cocina, tus menús, tus recetas y tus fotos. No se puede deshacer.</p><div class="col">${boton('Sí, eliminar mi cuenta', 'eliminar-si', { c: 'lleno grande' })}${boton('Cancelar', 'cerrar', { c: 'grande' })}</div>`),
  'eliminar-si': () => tramite(async () => { await cuenta.eliminar(); fueraDeAqui('Tu cuenta se eliminó'); }),
  lado: d => hojaLado(d.p),
  'poner-lado': d => {
    V.undo = { menu: copia(S.menu), claves: ['menu'] };
    const c = S.menu.dias[V.ctx.n][V.ctx.x]; c.con = { ...c.con, [d.p]: d.id };
    guardar('menu'); cerrarHoja(); pinta(); aviso(`${PARTES[d.p]}: ${COMP[d.id].n}`, true);
  },
  verplato: d => { V.ctx = { n: +d.n, x: d.x }; }, cambiar: d => hojaCambiar(+d.n, d.x),
  poner: d => {
    const { n, x } = V.cambio; V.undo = { menu: copia(S.menu), claves: ['menu'] };
    S.menu.dias[n][x] = { r: d.id }; completar(conMenu(), S.menu.dias, hoy()); guardar('menu'); cerrarHoja(); V.resultado = null; aviso(`${MOM[x]}: ${rec(d.id).n}`, true);
    if (ruta().startsWith('receta-')) { V.ctx = null; ir('menu'); } else pinta();
  },
  fav: d => { S.favs = alterna(S.favs, d.id); guardar('favs'); pinta(); },
  porc: d => { V.porciones = Math.max(1, V.porciones + +d.v); pinta(); }, cocinado,
  volver: () => {},
  ponermenu: d => {
    const r = rec(d.id);
    if (!S.menu || S.menu.dias.at(-1).f < hoy()) return abrirHoja('Primero crea un menú', `<p>Cuando tengas un menú activo podrás colocar esta receta en el día que quieras.</p>${boton('Resuélvelo por mí', 'resolver', { c: 'lleno', i: 'chispa' })}`);
    abrirHoja('Poner en mi menú', `<form data-f="ponermenu" data-id="${esc(d.id)}"><label>Día<select id="pm-n" name="n">${S.menu.dias.map((x, n) => x.f >= hoy() ? `<option value="${n}">${largo(x.f)}</option>` : '').join('')}</select></label><label>Comida<select id="pm-x" name="x">${[...r.mom].map(x => `<option value="${x}">${MOM[x]}</option>`).join('')}</select></label><button class="btn lleno" type="submit"><span>Poner “${esc(r.n)}”</span></button></form>`);
  },
  'borrar-receta': d => { V.undo = { misRecetas: { ...S.misRecetas }, favs: [...S.favs], fotos: { ...S.fotos }, claves: ['misRecetas', 'favs', 'fotos'] }; delete S.fotos[d.id]; delete S.misRecetas[d.id]; S.favs = S.favs.filter(x => x !== d.id); guardar('misRecetas', 'favs', 'fotos'); ir('mios'); aviso('Receta eliminada', true); },
  gdias: d => { V.gen.dias = +d.v; pinta(); }, gmodo: d => { V.gen.modo = d.v; pinta(); }, generar: () => crear(V.gen.dias, V.gen.modo, V.gen.inicio),
  personas: d => pref('personas', Math.min(20, Math.max(1, S.prefs.personas + +d.v))), tiempo: d => pref('tiempo', +d.v), pais: d => pref('paises', d.v ? alterna(S.prefs.paises, d.v) : []),
  dieta: d => pref('dietas', alterna(S.prefs.dietas, d.v)), incluir: d => pref('excluir', S.prefs.excluir.filter(x => x !== d.v)),
  momento: d => { const m = alterna(S.prefs.momentos, d.v); if (!m.length) return aviso('Deja al menos una comida'); pref('momentos', ['d', 'a', 'c'].filter(x => m.includes(x))); },
  copia: () => copiar(exportar(), 'Copia lista. Pégala en una nota para guardarla.'),
  restaurar: () => abrirHoja('Restaurar una copia', `<form data-f="restaurar"><label>Pega aquí tu copia<textarea id="rest" name="t" rows="6" required></textarea></label><p class="nota">Reemplaza la información actual.</p><button class="btn lleno" type="submit"><span>Restaurar</span></button></form>`),
  borrar: () => abrirHoja('¿Borrar toda tu información?', `<p>Se eliminan tu cocina, menús, favoritas, recetas, ingredientes, fotos y preferencias. No se puede deshacer.</p><div class="col">${boton('Borrar todo', 'borrar-si', { c: 'peligro grande' })}${boton('Mejor no', 'cerrar', { c: 'grande' })}</div>`),
  'borrar-si': () => { borrarTodo(); V.undo = null; V.resultado = null; cerrarHoja(); ir('inicio'); aviso('Todo borrado'); },
  reusar: d => { const m = S.historial[d.id]; estrenar(copia(m.dias).map((x, n) => { const y = { f: masDias(hoy(), n) }; for (const k of 'dac') if (x[k] && rec(x[k].r)) y[k] = { r: x[k].r }; return y; }), m.modo, []); S.menu.paises = m.paises; const g = reparar(S.menu.dias, m.modo, S.menu.personas); S.menu.dias = g.dias; V.resultado.avisos = g.avisos; guardar('menu'); pinta(); },
  'borrar-hist': d => { V.undo = { historial: copia(S.historial), claves: ['historial'] }; S.historial.splice(+d.id, 1); guardar('historial'); pinta(); aviso('Menú eliminado', true); },
  'ia-receta': () => abrirHoja('Crear receta con IA', `<form data-f="ia-receta"><label>¿Qué se te antoja?<textarea id="ia-p" name="t" rows="3" maxlength="300" placeholder="Por ejemplo: algo cremoso con pollo y maduros"></textarea></label><p class="nota">Solo uso lo que marcaste en tu cocina y respeto tus restricciones. Si lo dejas en blanco, invento algo.</p><button id="ia-b" class="btn lleno" type="submit">${ico('chispa')}<span>Crear receta</span></button><p id="ia-e" role="status"></p></form>`),
  'ia-menu': () => conIA(async () => {
    pinta(); const g = V.gen, base = generar({ ...entrada(), dias: g.dias, modo: g.modo, inicio: g.inicio });
    if (!base.dias.some(d => d.d || d.a || d.c)) return noSale();
    const j = await ia.pedir({ tipo: 'menu', dias: g.dias, estilo: MODOS[g.modo].n, pedido: g.pedido, prefs: S.prefs, despensa: despTxt(), gustan: S.favs.map(i => rec(i)?.n).filter(Boolean), posibles: posibles({ ...entrada(), recetas: RECETAS }).map(r => r.id) });
    const { dias, cambios } = leerMenu(j, base.dias, entrada()), f = generar({ ...entrada(), previos: dias, modo: g.modo, inicio: g.inicio });
    estrenar(f.dias, g.modo, cambios ? [...f.avisos, `${plural(cambios, 'plato lo escogió', 'platos los escogió')} el motor local porque la opción de la IA no salía con tu cocina.`] : f.avisos, 'Creado con IA. ');
  }),
};
function pref(k, v) { S.prefs[k] = v; guardar('prefs'); pinta(); }

function fueraDeAqui(t) { limpiarAqui(); V.entrar = null; V.undo = null; V.resultado = null; V.ctx = null; cerrarHoja(); ir('inicio'); pinta(); aviso(t); }

const FORM = {
  tel: (f, d) => tramite(async () => {
    const tel = cuenta.telefono(d.tel); if (!tel) throw Error('Escribe los 10 números de tu teléfono, con el código de área. Por ahora aceptamos números de Puerto Rico, Estados Unidos y República Dominicana.');
    V.entrar.tel = tel; if (V.entrar.a === tel && Date.now() - V.entrar.envio < 60000) V.entrar.paso = 'codigo'; else await codigoNuevo(tel);
    pinta(); $('#e-cod').focus();
  }),
  codigo: (f, d) => tramite(async () => {
    const c = d.cod.replace(/\D/g, ''); if (c.length !== 6) throw Error('El código tiene 6 números.');
    await cuenta.entrar(V.entrar.tel, c); V.entrar = null; await enlazar(); location.hash = 'inicio'; pinta(); scrollTo(0, 0);
    aviso(conectada() ? 'Ya entraste' : 'Entraste, pero no pude cargar tu información. Revisa tu internet.');
  }),
  ingrediente(f, d) {
    const id = f.dataset.id, n = (d.n || '').trim(), q = d.q === '' ? null : Math.max(0, +d.q);
    const pon = i => S.despensa[i.id] = { id: i.id, q: q == null ? null : +(q * (d.u === i.u ? 1 : i.alt[d.u] || 1)).toFixed(3) };
    if (id && !ING[id].mio) pon(ING[id]);
    else {
      if (!n) return;
      const igual = buscaIng(n);
      if (!id && igual) {
        if (q != null && d.u !== igual.u && !igual.alt[d.u]) return aviso(`${igual.n} ya existe y se mide en ${igual.u === 'ud' ? 'unidades' : igual.u}. Anota la cantidad así o déjala vacía.`);
        if (d.tengo) pon(igual); V.buscaD = ''; guardar('despensa'); cerrarHoja(); pinta(); return aviso(`${igual.n} ya estaba en el catálogo.${d.tengo ? ' Lo marqué.' : ''}`);
      }
      const k = id || 'mio-' + Date.now().toString(36), viejo = S.misIng[id] || {}, fijo = id && usadoEn(id).length, como = fijo ? viejo.como : d.como || undefined, c = ING[como];
      if (c && q != null && d.u !== c.u && !c.alt[d.u]) return aviso(`Para usarlo como ${c.n.toLowerCase()}, anota la cantidad en ${c.u === 'ud' ? 'unidades' : c.u}, o déjala vacía.`);
      S.misIng[k] = { id: k, n, cat: d.cat, u: fijo ? ING[id].u : c ? c.u : d.u, como, m: CONTIENE.map(([m]) => m).filter(m => d['m-' + m]).join('') || undefined };
      registrar(S.misIng); Object.values(S.misRecetas).forEach(preparar);
      if (d.tengo) pon(ING[k]); else delete S.despensa[k];
    }
    V.buscaD = ''; guardar('misIng', 'despensa'); cerrarHoja(); pinta(); aviso('Guardado');
  },
  receta(f, d) {
    const error = t => { $('#r-e').textContent = t; $('#r-e').scrollIntoView({ block: 'center' }); }, id = f.dataset.id || 'mia-' + Date.now().toString(36);
    const filas = [...f.querySelectorAll('.fi')].map(l => ({ n: $('[name=ri]', l).value.trim(), q: Math.max(0, +$('[name=rq]', l).value || 0), u: $('[name=ru]', l).value, op: $('[name=ro]', l).checked })).filter(x => x.n);
    if (!d.n.trim()) return error('Escribe el nombre del plato.');
    if (!filas.length) return error('Añade al menos un ingrediente.');
    if (filas.every(x => x.op)) return error('Al menos un ingrediente tiene que ser necesario.');
    if (!d.d && !d.ac) return error('Marca si es para desayuno, almuerzo o cena.');
    const para = Math.max(1, +d.para || 4), ing = [], op = []; let nuevos = 0;
    for (const x of filas) {
      let i = buscaIng(x.n);
      if (!i) { const k = 'mio-' + Date.now().toString(36) + nuevos++; S.misIng[k] = { id: k, n: may(x.n), cat: 'Otros', u: x.u }; registrar(S.misIng); i = ING[k]; }
      const q = +(x.q * (x.u === i.u ? 1 : i.alt[x.u] || 1) * 4 / para).toFixed(4), ya = ing.find(y => y[0] === i.id);
      if (ya) ya[1] += q; else { ing.push([i.id, q]); if (x.op) op.push(i.id); }
    }
    S.misRecetas[id] = preparar({ id, mia: 1, n: d.n.trim(), desc: S.misRecetas[id]?.desc || 'Receta de tu casa.', mom: (d.d ? 'd' : '') + (d.ac ? 'ac' : ''), min: Math.min(600, Math.max(1, Math.round(+d.min) || 30)), para, tags: d.pais === 'otros' ? [] : [d.pais], ing, op, pasos: d.pasos.split('\n').map(p => p.replace(/^\s*(\d+[.)]|[-•])\s*/, '').trim()).filter(Boolean).slice(0, 30), foto: fotoParecida(d.n, ing.map(x => x[0])) });
    if (d.tengo) ing.forEach(([i]) => S.despensa[i] ||= { id: i, q: null });
    if (!f.dataset.id) S.favs = [...S.favs, id];
    const antes = S.fotos[id]; if (V.foto) S.fotos[id] = V.foto;
    guardar('misIng', 'misRecetas', 'favs', 'despensa');
    let nota = nuevos ? `Guardada, con ${plural(nuevos, 'ingrediente nuevo', 'ingredientes nuevos')}` : 'Receta guardada';
    if (V.foto && V.foto !== antes && !guardar('fotos')) { if (antes) S.fotos[id] = antes; else delete S.fotos[id]; guardar('fotos'); nota += '. La foto no cupo en este dispositivo.'; }
    ir('receta-' + id); aviso(nota);
  },
  ponermenu(f, d) {
    const n = +d.n, id = f.dataset.id;
    if (S.menu.dias[n][d.x]?.r !== id && !alternativas({ ...entrada(), prefs: { ...S.prefs, personas: S.menu.personas } }, S.menu.dias, n, d.x, hoy()).some(a => a.r.id === id)) { cerrarHoja(); return aviso('Otros platos del menú ya usan esos ingredientes. Cambia uno primero o sube la cantidad.'); }
    V.cambio = { n, x: d.x }; ACC.poner({ id });
  },
  restaurar(f, d) { try { importar(d.t); cerrarHoja(); ir('inicio'); aviso('Copia restaurada'); } catch { aviso('Ese texto no es una copia válida de Kcocino'); } },
  'ia-receta': (f, d) => conIA(async () => {
    $('#ia-b').disabled = true; $('#ia-e').textContent = 'Pensando la receta. Puede tardar hasta un minuto.';
    const r = leerReceta(await ia.pedir({ tipo: 'receta', pedido: d.t, prefs: S.prefs, despensa: despTxt(), gustan: S.favs.map(i => rec(i)?.n).filter(Boolean), tengo: Object.keys(existencias(S.despensa)) }), S.prefs, S.despensa);
    S.misRecetas[r.id] = r; guardar('misRecetas'); cerrarHoja(); ir('receta-' + r.id); aviso('Receta creada y guardada');
  }),
};

document.addEventListener('click', e => {
  if (e.target.id === 'hoja') return cerrarHoja();
  const b = e.target.closest('[data-a]'); if (b && !b.disabled) ACC[b.dataset.a]?.({ ...b.dataset }, b);
});
document.addEventListener('submit', e => { const f = e.target.closest('[data-f]'); if (!f) return; e.preventDefault(); FORM[f.dataset.f](f, Object.fromEntries(new FormData(f))); });
document.addEventListener('input', e => {
  const { id, value: v } = e.target;
  if (id === 'busca-d') { V.buscaD = v; $('#lista-d').innerHTML = listaDespensa(); }
  if (id === 'busca-r') { V.buscaR = v; V.veces = 24; $('#lista-r').innerHTML = listaRecetas(); }
  if (id === 'busca-c') { const q = quitaTildes(v.trim()); $('#ops').innerHTML = ops.filter(a => quitaTildes(a.r.n).includes(q)).slice(0, 12).map(opcion).join('') || '<li class="nota">Ese plato no sale con lo que queda en tu cocina.</li>'; }
  if (id === 'busca-g') $('#gustos').innerHTML = listaGustos(v);
  if (id === 'pedido') V.gen.pedido = v;
});
// En el formulario de receta, Enter pasa al siguiente ingrediente en vez de guardar a medias.
document.addEventListener('keydown', e => {
  if (e.key !== 'Enter' || !e.target.closest?.('.receta-f') || e.target.tagName !== 'INPUT') return;
  e.preventDefault(); const l = e.target.closest('.fi'); if (!l) return;
  if (l.nextElementSibling) $('input', l.nextElementSibling).focus(); else ACC['otra-fila']();
});
document.addEventListener('change', e => {
  const { id, value: v } = e.target;
  if (id === 'excluir' && v) pref('excluir', [...S.prefs.excluir, v]);
  if (e.target.name === 'ri') {
    const l = e.target.closest('.fi'), i = buscaIng(v), u = $('[name=ru]', l); u.innerHTML = unidades(i, u.value);
    $('.nota', l).textContent = !v.trim() ? '' : i ? (quitaTildes(i.n) !== quitaTildes(v.trim()) ? `Uso “${i.n}” del catálogo.` : '') : 'Nuevo: lo añado a tus ingredientes. Si hay alergias en casa, edítalo luego y marca qué contiene.';
  }
  if (id === 'r-img' && e.target.files[0]) leerFoto(e.target.files[0]).then(x => { V.foto = x; $('#r-foto').innerHTML = `<img src="${x}" alt="Tu foto" width="240" height="180">`; }).catch(() => aviso('No pude leer esa foto. Prueba con otra.'));
  if (id === 'finde') pref('finde', e.target.checked);
  if (id === 'inicio-g') V.gen.inicio = v >= hoy() ? v : hoy();
});

addEventListener('beforeinstallprompt', e => { e.preventDefault(); V.instala = e; });
addEventListener('appinstalled', () => { V.instala = null; if (!enForm()) pinta(); });
ponerLados(); pinta();
enlazar();
addEventListener('online', enlazar); addEventListener('sesion-vencida', () => { desconectar(); cerrarHoja(); pinta(); aviso('Tu sesión venció. Entra otra vez.'); });
ia.detectar().then(v => { if (v && ['recetas', 'generar', 'ajustes'].includes(ruta()) && !document.activeElement?.matches('input,textarea,select')) pinta(); });
if (!window.claude && 'serviceWorker' in navigator && self === top) navigator.serviceWorker.register('sw.js').catch(() => {});
