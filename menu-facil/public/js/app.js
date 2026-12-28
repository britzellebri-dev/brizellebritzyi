import { ING, CATS, UNIDADES, PAQUETES, DIETAS, PAISES, paisesDe } from './ingredientes.js';
import { RECETAS } from './recetas.js';
import { CREDITOS } from './creditos.js';
import { generar, alternativas, compras, cobertura, existencias, permitida, enCocina, nombreCocina, MODOS, MOM, isoLocal, aFecha, masDias, cant } from './gen.js';
import { S, guardar, conectarNube, exportar, importar, borrarTodo, guardado } from './estado.js';
import * as ia from './ia.js';
import { leerReceta, leerMenu } from './ia-prompts.js';
import { esc, $, ico, foto, boton, icoBtn, chip, segmento, pasoNum, vacio, tarjetaReceta, credito, abrirHoja, cerrarHoja, aviso, quitarAviso } from './ui.js';

const V = { cat: '', buscaD: '', buscaR: '', filtro: '', veces: 24, vista: 'semana', sem: 0, dia: null, mes: null, ctx: null, porciones: null, gen: { dias: 7, modo: 'normal', inicio: null, pedido: '' }, resultado: null, undo: null, ocupado: false };
const recetas = () => ({ ...RECETAS, ...S.misRecetas });
const rec = id => S.misRecetas[id] || RECETAS[id];
const hoy = () => isoLocal();
const plata = n => '$' + (n >= 100 || Number.isInteger(n) ? Math.round(n) : n.toFixed(2));
const fecha = (s, o) => new Intl.DateTimeFormat('es', o).format(aFecha(s));
const may = s => s[0].toUpperCase() + s.slice(1);
const largo = s => may(fecha(s, { weekday: 'long', day: 'numeric', month: 'long' }));
const plural = (n, a, b) => `${n} ${n === 1 ? a : b}`;
const nDesp = () => Object.keys(S.despensa).length;
const disp = () => { const s = existencias(S.despensa); return i => s[i] || 0; };
const entrada = () => ({ recetas: recetas(), despensa: S.despensa, prefs: S.prefs, favs: S.favs, recientes: S.menu ? S.menu.dias.flatMap(d => ['d', 'a', 'c'].map(x => d[x]?.r).filter(Boolean)) : [], semilla: Math.floor(Math.random() * 1e9) });
const lista = () => S.menu ? compras(S.menu, recetas(), S.despensa, hoy()) : { items: [], total: 0, cubiertos: 0 };
const copia = o => JSON.parse(JSON.stringify(o));

/* ---------- navegación ---------- */
const RUTAS = [['inicio', 'Inicio'], ['despensa', 'Despensa'], ['menu', 'Menú'], ['recetas', 'Recetas'], ['compras', 'Compras']];
const ruta = () => decodeURIComponent(location.hash.slice(1)) || 'inicio';
function marco() {
  const r = ruta().startsWith('receta-') ? 'recetas' : ruta();
  const links = RUTAS.map(([id, n]) => `<a href="#${id}" ${r === id ? 'aria-current="page"' : ''}>${ico(id)}<span>${n}</span></a>`).join('');
  $('#barra').innerHTML = `<a class="marca" href="#inicio">Menú Fácil</a><nav aria-label="Secciones">${links}</nav><button type="button" class="btn lleno" data-a="resolver">${ico('chispa')}<span>Resuélvelo por mí</span></button><a class="ib" href="#ajustes" aria-label="Preferencias" title="Preferencias" ${r === 'ajustes' ? 'aria-current="page"' : ''}>${ico('ajustes')}</a>`;
  $('#tabs').innerHTML = links;
}
const VISTAS = { inicio, despensa, menu, recetas: vRecetas, compras: vCompras, generar: vGenerar, ajustes: vAjustes, historial: vHistorial, creditos: vCreditos };
let ultima = '';
function pinta() {
  const r = ruta(), nueva = r !== ultima;
  const foco = !nueva && document.activeElement?.closest?.('#vista') && document.activeElement;
  const clave = foco && (foco.id ? '#' + CSS.escape(foco.id) : foco.dataset.a && `[data-a="${foco.dataset.a}"]` + ['id', 'v', 'n', 'x'].filter(k => foco.dataset[k] != null).map(k => `[data-${k}="${CSS.escape(foco.dataset[k])}"]`).join(''));
  const chips = $('#vista .scroll')?.scrollLeft;
  marco();
  $('#vista').innerHTML = r.startsWith('receta-') ? vReceta(r.slice(7)) : (VISTAS[r] || inicio)();
  $('#vista').dataset.v = r.startsWith('receta-') ? 'receta' : r;
  if (chips && !nueva && $('#vista .scroll')) $('#vista .scroll').scrollLeft = chips;
  if (nueva) { ultima = r; scrollTo(0, 0); if (document.activeElement !== document.body) $('#vista').focus({ preventScroll: true }); }
  else if (clave) $(clave, $('#vista'))?.focus({ preventScroll: true });
}
addEventListener('hashchange', () => { if (ruta() === 'vista') return; if (!ruta().startsWith('receta-')) V.ctx = null; V.porciones = null; cerrarHoja(); quitarAviso(); pinta(); });
const ir = r => { if (ruta() === r) pinta(); else location.hash = r; };

/* ---------- piezas del menú ---------- */
function plato(d, n, x) {
  const c = d[x]; if (!c) return `<div class="plato nada"><small>${MOM[x]}</small><span>Sin plato</span></div>`;
  const r = rec(c.r); if (!r) return `<div class="plato nada"><small>${MOM[x]}</small><span>Receta eliminada</span>${icoBtn('cambio', 'Escoger otro plato', 'cambiar', { n, x })}</div>`;
  return `<div class="plato ${c.ok ? 'hecho' : ''}"><a href="#receta-${esc(r.id)}" data-a="verplato" data-n="${n}" data-x="${x}">${foto(r)}<small>${MOM[x]}${c.ok ? ' · Cocinado' : ''}</small><span>${esc(r.n)}</span></a>${c.ok ? '' : icoBtn('cambio', `Cambiar ${MOM[x].toLowerCase()}: ${r.n}`, 'cambiar', { n, x })}</div>`;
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
  if (n < 0) return `<section class="portada"><div><h1>¿Qué comemos esta semana?</h1><p>Marca lo que tienes en casa. Menú Fácil organiza el desayuno, el almuerzo y la cena de los próximos siete días.</p>${boton('Resuélvelo por mí', 'resolver', { c: 'lleno grande', i: 'chispa' })}<p class="nota">${nDesp() ? `Usaré ${plural(nDesp(), 'ingrediente', 'ingredientes')} de tu despensa.` : 'Empieza por tocar lo que tienes, aquí abajo.'}</p></div><img src="img/chillo-frito.webp" alt="Chillo frito con tostones, limón y ensalada" width="800" height="600"></section>
  ${cocinaHTML()}
  <section class="banda"><h2>¿Qué hay en tu nevera y despensa?</h2><div class="chips">${RAPIDOS.map(i => chip(ING[i].n, 'ing', S.despensa[i], { id: i })).join('')}</div><h3>O llénala de un toque</h3>${paquetesHTML()}<a class="btn" href="#despensa"><span>Ver todos los ingredientes</span>${ico('der')}</a></section>
  ${modosHTML()}${favHTML()}`;
  const d = S.menu.dias[n], l = lista(), man = S.menu.dias[n + 1];
  return `<section class="hoy"><header><h1>Hoy, ${fecha(hoy(), { weekday: 'long', day: 'numeric', month: 'long' })}</h1><a class="btn" href="#menu"><span>Ver el menú completo</span>${ico('der')}</a></header>${platos(d, n)}</section>
  ${cocinaHTML()}
  <section class="banda par"><div><h2>${l.items.length ? `Te ${l.items.length === 1 ? 'falta' : 'faltan'} ${plural(l.items.length, 'ingrediente', 'ingredientes')}` : 'Tienes todo lo que necesitas'}</h2><p>${l.items.length ? `Unos ${plata(l.total)} en compras para lo que queda del menú.` : 'No hace falta ir al supermercado para este menú.'}</p><a class="btn claro" href="#compras"><span>Abrir la lista de compras</span></a></div><div><h2>¿Quieres otra semana?</h2><p>Creo un menú nuevo con tu despensa y tus gustos. El actual queda en el historial.</p>${boton('Resuélvelo por mí', 'resolver', { c: 'claro', i: 'chispa' })}</div></section>
  ${man ? `<section class="hoy"><h2>Mañana</h2>${platos(man, n + 1)}</section>` : ''}${modosHTML()}${favHTML()}`;
}
const favHTML = () => { const f = S.favs.map(rec).filter(Boolean).slice(0, 4); return f.length ? `<section><h2>Tus favoritas</h2><div class="rejilla">${f.map(r => tarjetaReceta(r, '', true)).join('')}</div></section>` : ''; };
const paquetesHTML = () => `<div class="paquetes">${PAQUETES.map(p => { const t = p.ids.every(i => S.despensa[i]); return `<button type="button" data-a="paquete" data-id="${p.id}" aria-pressed="${t}">${ico(t ? 'check' : 'mas')}<span><b>${esc(p.n)}</b><small>${esc(p.d)}</small></span></button>`; }).join('')}</div>`;

/* ---------- despensa ---------- */
const quitaTildes = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
function fila(i) {
  const x = S.despensa[i.id], q = x && (x.q == null ? 'Suficiente' : cant(x.q, x.u || i.u) + ((x.u || i.u) === 'ud' ? ' ud' : ''));
  return `<li class="${x ? 'on' : ''}"><button type="button" class="ing" data-a="ing" data-id="${esc(i.id)}" aria-pressed="${!!x}"><i>${x ? ico('check') : ''}</i><span>${esc(i.n)}</span></button>${x ? `<button type="button" class="cantidad" data-a="editar" data-id="${esc(i.id)}" aria-label="Editar ${esc(i.n)}: ${esc(q)}">${esc(q)}${ico('lapiz')}</button>` : ''}</li>`;
}
function listaDespensa() {
  const q = quitaTildes(V.buscaD.trim()), propios = Object.values(S.despensa).filter(x => x.propio);
  const todos = [...Object.values(ING), ...propios.map(x => ({ ...x, cat: x.cat || 'Otros' }))].filter(i => !q || quitaTildes(i.n).includes(q));
  const cats = V.cat === 'tengo' ? CATS : V.cat ? [V.cat] : CATS;
  const h = cats.map(c => { const l = todos.filter(i => i.cat === c && (V.cat !== 'tengo' || S.despensa[i.id])); return l.length ? `<section><h2>${esc(c)}</h2><ul class="ings">${l.map(fila).join('')}</ul></section>` : ''; }).join('');
  return h || (V.cat === 'tengo' && !q ? vacio('Tu despensa está vacía', 'Toca un ingrediente para marcarlo, o usa uno de los paquetes de arriba.') : vacio(`No encontré “${V.buscaD.trim()}”`, 'Puedes añadirlo como ingrediente tuyo.', boton('Añadir este ingrediente', 'nuevo', { i: 'mas', c: 'lleno' })));
}
function despensa() {
  return `<header class="cab"><div><h1>Mi despensa</h1><p>${nDesp() ? `${plural(nDesp(), 'ingrediente marcado', 'ingredientes marcados')}. Si no anotas la cantidad, asumo que tienes suficiente.` : 'Toca todo lo que tienes en casa. La cantidad es opcional.'}</p></div>${boton('Añadir ingrediente', 'nuevo', { i: 'mas' })}</header>
  ${paquetesHTML()}
  <div class="filtros"><label class="busca">${ico('buscar')}<input id="busca-d" type="search" placeholder="Buscar un ingrediente" aria-label="Buscar un ingrediente" value="${esc(V.buscaD)}" autocomplete="off"></label>
  <div class="scroll">${chip('Todos', 'cat', !V.cat, { v: '' })}${chip('Lo que tengo', 'cat', V.cat === 'tengo', { v: 'tengo' })}${CATS.map(c => chip(c, 'cat', V.cat === c, { v: c })).join('')}</div></div>
  <div id="lista-d">${listaDespensa()}</div>
  <div class="fija">${boton('Resuélvelo por mí', 'resolver', { c: 'lleno grande', i: 'chispa' })}${nDesp() ? boton('Vaciar despensa', 'vaciar', { c: 'texto' }) : ''}</div>`;
}
function hojaIngrediente(id) {
  const x = id && S.despensa[id], cat = id && ING[id], propio = !id || x?.propio;
  const u = x?.u || cat?.u || 'ud', us = cat ? [cat.u, ...Object.keys(cat.alt)] : UNIDADES;
  abrirHoja(id ? (x?.n || cat.n) : 'Añadir ingrediente', `<form data-f="ingrediente" data-id="${esc(id || '')}">
  ${propio ? `<label>Nombre<input id="f-n" name="n" required maxlength="50" value="${esc(x?.n || V.buscaD.trim())}" autocomplete="off"></label><label>Categoría<select id="f-cat" name="cat">${CATS.map(c => `<option ${c === (x?.cat || 'Otros') ? 'selected' : ''}>${esc(c)}</option>`).join('')}</select></label>` : ''}
  <div class="dos"><label>Cantidad (opcional)<input id="f-q" name="q" type="number" inputmode="decimal" min="0" step="any" placeholder="Suficiente" value="${x?.q ?? ''}"></label>
  <label>Unidad<select id="f-u" name="u">${us.map(k => `<option value="${k}" ${k === u ? 'selected' : ''}>${k === 'ud' ? 'unidad' : k}</option>`).join('')}</select></label></div>
  ${propio ? `<label>En las recetas, úsalo como<select id="f-como" name="como"><option value="">Nada parecido</option>${CATS.map(c => `<optgroup label="${esc(c)}">${Object.values(ING).filter(i => i.cat === c).map(i => `<option value="${i.id}" ${x?.como === i.id ? 'selected' : ''}>${esc(i.n)}</option>`).join('')}</optgroup>`).join('')}</select></label><p class="nota">Así el menú lo aprovecha. Por ejemplo, “Pollo de ayer” puede contar como pollo. Sin equivalente, solo lo toma en cuenta la IA cuando está activa.</p>` : ''}
  <button class="btn lleno" type="submit"><span>Guardar</span></button>${x ? boton('Quitar de mi despensa', 'quitar', { c: 'texto', i: 'basura', d: { id } }) : ''}</form>`);
}

/* ---------- menú y calendario ---------- */
function menu() {
  if (!S.menu) return vacio('Todavía no hay menú', 'Toca el botón y en un segundo tienes la semana resuelta.', boton('Resuélvelo por mí', 'resolver', { c: 'lleno grande', i: 'chispa' }) + `<a class="btn" href="#generar"><span>Escoger días y opciones</span></a>` + (S.historial.length ? `<a class="btn texto" href="#historial"><span>Ver menús anteriores</span></a>` : ''));
  const M = S.menu, sem = Math.ceil(M.dias.length / 7);
  V.sem = Math.min(V.sem, sem - 1);
  const ult = M.dias.at(-1).f, res = V.resultado;
  return `<header class="cab"><div><h1>Tu menú</h1><p>${may(fecha(M.dias[0].f, { day: 'numeric', month: 'long' }))}${M.dias.length > 1 ? ' al ' + fecha(ult, { day: 'numeric', month: 'long' }) : ''} · ${plural(M.personas, 'persona', 'personas')} · ${M.paises ? esc(nombreCocina(M.paises)) + ' · ' : ''}${MODOS[M.modo].n}</p></div><div class="acc">${segmento('Vista', [['semana', 'Semana', 'vista'], ['mes', 'Mes', 'vista']], V.vista)}<a class="btn lleno" href="#generar"><span>Nuevo menú</span></a></div></header>
  ${res && V.vista !== 'mes' ? `<div class="listo"><div><h2>Listo. No tienes que pensar más.</h2><p>${esc(res.t)}</p>${res.avisos.map(a => `<p>${esc(a)}</p>`).join('')}</div><a class="btn claro" href="#compras"><span>Ver qué comprar</span></a>${icoBtn('cerrar', 'Cerrar mensaje', 'cerrar-res')}</div>` : ''}
  ${V.vista === 'mes' ? mes() : semana(sem)}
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
const opcion = (a, x) => `<li><button type="button" data-a="poner" data-id="${esc(a.r.id)}">${foto(a.r, 1)}<span><b>${esc(a.r.n)}</b><small>${a.r.min} min · Tienes el ${Math.round(a.cob * 100)} % de los ingredientes</small></span></button><a class="ib" href="#receta-${esc(a.r.id)}" aria-label="Ver receta: ${esc(a.r.n)}">${ico('der')}</a></li>`;
let ops = [];
function hojaCambiar(n, x) {
  V.cambio = { n, x };
  ops = alternativas({ ...entrada(), modo: S.menu.modo, recientes: [] }, S.menu.dias, n, x);
  const r = rec(S.menu.dias[n][x]?.r);
  abrirHoja(`Cambiar ${MOM[x].toLowerCase()}`, `<p>${largo(S.menu.dias[n].f)}${r ? `. Ahora: ${esc(r.n)}.` : '.'} El resto del menú se queda igual.</p>${boton('Escoge tú por mí', 'poner', { c: 'lleno', i: 'chispa', d: { id: ops[0]?.r.id }, off: !ops.length })}<label class="busca">${ico('buscar')}<input id="busca-c" type="search" placeholder="Buscar un plato" aria-label="Buscar un plato" autocomplete="off"></label><ul class="ops" id="ops">${ops.slice(0, 12).map(opcion).join('')}</ul>`);
}

/* ---------- recetas ---------- */
const FILTROS = [['', 'Todas'], ['fav', 'Favoritas'], ['puedo', 'Con lo que tengo'], ...Object.entries(PAISES), ['d', 'Desayunos'], ['ac', 'Almuerzos y cenas'], ['sano', 'Saludables'], ['eco', 'Económicas'], ['30', '30 minutos o menos'], ['ia', 'Creadas con IA']];
function filtradas() {
  const q = quitaTildes(V.buscaR.trim()), f = V.filtro, d = disp();
  let l = Object.values(recetas()).filter(r => permitida(r, S.prefs) && (!q || quitaTildes(r.n + ' ' + r.ing.map(([i]) => ING[i].n).join(' ')).includes(q)));
  if (f === 'fav') l = l.filter(r => S.favs.includes(r.id));
  else if (f === 'd') l = l.filter(r => r.mom.includes('d'));
  else if (f === 'ac') l = l.filter(r => r.mom.includes('a'));
  else if (f === '30') l = l.filter(r => r.min <= 30);
  else if (f === 'ia') l = l.filter(r => r.ia);
  else if (f === 'puedo') l = l.map(r => [cobertura(r, d, S.prefs.personas / 4), r]).filter(x => x[0] >= .6).sort((a, b) => b[0] - a[0]).map(x => x[1]);
  else if (PAISES[f]) l = l.filter(r => paisesDe(r).includes(f));
  else if (f) l = l.filter(r => r.tags.includes(f));
  if (!f && !q) l.sort((a, b) => (b.ia || 0) - (a.ia || 0) || enCocina(b, S.prefs) - enCocina(a, S.prefs));
  return l;
}
function listaRecetas() {
  const l = filtradas();
  if (!l.length) return V.buscaR.trim() ? vacio('No encontré ese plato', 'Prueba otra palabra o quita el filtro. Solo muestro recetas que cumplen tus preferencias.') : V.filtro === 'fav' ? vacio('Aún no tienes favoritas', 'Toca el corazón de cualquier receta para guardarla aquí.') : V.filtro === 'puedo' ? vacio('Marca más ingredientes', 'Con lo que hay en tu despensa todavía no completo ninguna receta.', `<a class="btn lleno" href="#despensa"><span>Ir a mi despensa</span></a>`) : V.filtro === 'ia' ? vacio('Todavía no has creado recetas con IA', ia.estado().via ? 'Pide una con el botón de arriba.' : 'La IA no está conectada en este momento.') : vacio('No encontré recetas', 'Prueba con otro nombre, un ingrediente o menos restricciones en tus preferencias.');
  return `<p class="nota">${plural(l.length, 'receta', 'recetas')}</p><div class="rejilla">${l.slice(0, V.veces).map(r => tarjetaReceta(r, r.ia ? ' · IA' : '', S.favs.includes(r.id))).join('')}</div>${l.length > V.veces ? `<div class="pie">${boton('Ver más recetas', 'masrec')}</div>` : ''}`;
}
function vRecetas() {
  return `<header class="cab"><div><h1>Recetas</h1><p>Boricuas y de otros seis países, con cantidades y pasos.</p></div>${ia.estado().via ? boton('Crear receta con IA', 'ia-receta', { i: 'chispa' }) : ''}</header>
  <div class="filtros"><label class="busca">${ico('buscar')}<input id="busca-r" type="search" placeholder="Buscar por plato o ingrediente" aria-label="Buscar recetas" value="${esc(V.buscaR)}" autocomplete="off"></label><div class="scroll">${FILTROS.filter(([v]) => v !== 'ia' || ia.estado().via || Object.keys(S.misRecetas).length).map(([v, t]) => chip(t, 'filtro', V.filtro === v, { v })).join('')}</div></div><div id="lista-r">${listaRecetas()}</div>`;
}
function vReceta(id) {
  const r = rec(id); if (!r) return vacio('No encontré esa receta', 'Puede que la hayas eliminado.', `<a class="btn lleno" href="#recetas"><span>Ver recetas</span></a>`);
  const p = V.porciones ??= V.ctx ? S.menu.personas : S.prefs.personas, e = p / 4, d = disp(), c = V.ctx && S.menu?.dias[V.ctx.n]?.[V.ctx.x], enMenu = c?.r === id;
  const faltan = r.ing.filter(([i, q]) => d(i) + 1e-6 < q * e), fav = S.favs.includes(id);
  return `<article class="ficha"><div class="ficha-f">${foto(r)}<a class="ib" href="#${enMenu ? 'menu' : 'recetas'}" data-a="volver" aria-label="Volver">${ico('izq')}</a>${icoBtn('corazon', fav ? 'Quitar de favoritas' : 'Guardar en favoritas', 'fav', { id }, 'fav' + (fav ? ' on' : ''))}</div>
  <div class="ficha-c"><h1>${esc(r.n)}</h1><p class="lead">${esc(r.desc)}</p><ul class="meta"><li>${paisesDe(r).map(p => PAISES[p]).join(', ')}</li><li>${ico('reloj')}${r.min} minutos</li><li>${ico('gente')}${plural(p, 'porción', 'porciones')}</li><li>${plata(Math.max(.25, Math.round(r.costo * 4) / 4))} por porción, aprox.</li>${r.ia ? '<li>Creada con IA: revisa cantidades y alergias</li>' : ''}</ul>
  <div class="acc">${enMenu ? boton(c.ok ? 'Marcar como pendiente' : 'Ya lo cociné', 'cocinado', { c: c.ok ? '' : 'lleno', i: 'check' }) + (c.ok ? '' : boton('Cambiar este plato', 'cambiar', { i: 'cambio', d: V.ctx })) : boton('Poner en mi menú', 'ponermenu', { c: 'lleno', i: 'menu', d: { id } })}</div>
  <section><header><h2>Ingredientes</h2><div class="porc"><span>Porciones</span>${pasoNum('Porciones', p, 'porc')}</div></header><ul class="lista-i">${r.ing.map(([i, q]) => { const t = d(i) + 1e-6 >= q * e, ct = cant(q * e, ING[i].u); return `<li class="${t ? 'si' : ''}"><i>${t ? ico('check') : ''}</i><span>${esc(ING[i].n)}${t ? '' : ' <small>Falta</small>'}</span><b>${esc(ct)}</b></li>`; }).join('')}</ul>${faltan.length ? boton(`Añadir ${plural(faltan.length, 'faltante', 'faltantes')} a compras`, 'faltantes', { i: 'compras', d: { id } }) : '<p class="nota">Tienes todo para esta receta.</p>'}</section>
  <section><h2>Preparación</h2><ol class="pasos">${r.pasos.map(t => `<li>${esc(t)}</li>`).join('')}</ol>${p !== 4 ? '<p class="nota">Los tiempos y las cantidades de agua de los pasos son para 4 porciones. Ajústalos a tu olla.</p>' : ''}</section>
  ${credito(r)}${r.ia ? boton('Eliminar esta receta', 'borrar-receta', { c: 'texto', i: 'basura', d: { id } }) : ''}</div></article>`;
}

/* ---------- compras ---------- */
function compraTxt(i) { const g = ING[i.id]; return `${i.paq > 1 ? i.paq + ' × ' : ''}${g.pk}`; }
function vCompras() {
  const l = lista(), pend = l.items.filter(i => !S.marcadas[i.id]), n = l.items.length + S.extras.length, hechos = n - pend.length - S.extras.filter(x => !x.ok).length;
  const extra = `<form data-f="extra" class="linea"><label class="busca">${ico('mas')}<input id="extra" name="n" maxlength="60" placeholder="Añadir algo más a la lista" aria-label="Añadir algo más a la lista" autocomplete="off" required></label><button class="btn" type="submit"><span>Añadir</span></button></form>`;
  if (!n) return `<header class="cab"><div><h1>Lista de compras</h1></div></header>${S.menu ? vacio('No te falta nada', 'Tu despensa cubre todo lo que queda del menú.') : vacio('Tu lista se crea sola', 'Cuando tengas un menú, aquí aparece solo lo que falta en tu despensa.', boton('Resuélvelo por mí', 'resolver', { c: 'lleno grande', i: 'chispa' }))}${extra}`;
  const li = (a, d, on, t, s, b, u) => `<li class="${on ? 'on' : ''}"><button type="button" data-a="${a}" data-id="${esc(d)}" aria-pressed="${on}"><i>${on ? ico('check') : ''}</i><span><b>${esc(t)}</b>${s ? `<small>${esc(s)}</small>` : ''}</span>${b ? `<em>${b}</em>` : ''}</button>${u || ''}</li>`;
  const rest = pend.reduce((t, i) => t + i.precio, 0), lim = S.prefs.presup && S.menu ? S.prefs.presup * S.menu.dias.filter(d => d.f >= hoy()).length / 7 : 0;
  return `<header class="cab"><div><h1>Lista de compras</h1><p>${l.cubiertos ? `Tu despensa ya cubre ${plural(l.cubiertos, 'ingrediente', 'ingredientes')} del menú.` : 'Comparé tu menú con tu despensa. Esto es lo que falta.'}</p></div><div class="acc">${boton('Copiar', 'copiar-lista')}<a class="btn" target="_blank" rel="noopener" href="https://wa.me/?text=${encodeURIComponent(textoLista())}"><span>Enviar por WhatsApp</span></a></div></header>
  <div class="total"><div><b>${plata(l.total)}</b><span>total aproximado${lim ? ` de ${plata(lim)} de presupuesto` : ''}</span></div><div><b>${hechos} de ${n}</b><span>en el carrito${rest < l.total ? `, faltan ${plata(rest)}` : ''}</span></div><progress max="${n}" value="${hechos}" aria-label="Progreso de compras"></progress></div>
  ${CATS.map(c => { const g = l.items.filter(i => ING[i.id].cat === c); return g.length ? `<section class="cat"><h2>${esc(c)}</h2><ul class="lista-c">${g.map(i => li('marcar', i.id, !!S.marcadas[i.id], ING[i.id].n, `${compraTxt(i)}. Necesitas ${cant(i.falta, ING[i.id].u)} para ${i.usos.slice(0, 2).join(' y ')}${i.usos.length > 2 ? ` y ${i.usos.length - 2} más` : ''}`, plata(i.precio))).join('')}</ul></section>` : ''; }).join('')}
  ${S.extras.length ? `<section class="cat"><h2>Añadido por ti</h2><ul class="lista-c">${S.extras.map((x, k) => li('marcar-x', k, !!x.ok, x.n, '', '', icoBtn('basura', 'Quitar ' + x.n, 'quitar-x', { id: k }))).join('')}</ul></section>` : ''}${extra}
  ${hechos ? `<div class="fija">${boton('Guardar lo comprado en mi despensa', 'comprado', { c: 'lleno grande', i: 'despensa' })}</div>` : ''}<p class="nota">Los precios son estimados para planificar. Cambian según la tienda y la semana.</p>`;
}
function textoLista() {
  const l = lista(); let t = 'Lista de compras · Menú Fácil\n';
  for (const c of CATS) { const g = l.items.filter(i => ING[i.id].cat === c && !S.marcadas[i.id]); if (g.length) t += `\n${c}\n` + g.map(i => `- ${ING[i.id].n}: ${compraTxt(i)}`).join('\n') + '\n'; }
  const x = S.extras.filter(e => !e.ok); if (x.length) t += '\nOtros\n' + x.map(e => '- ' + e.n).join('\n') + '\n';
  return t + `\nTotal aproximado: ${plata(l.total)}`;
}

/* ---------- generar y preferencias ---------- */
const paisesHTML = () => { const l = S.prefs.paises; return `<div class="chips">${Object.entries(PAISES).map(([k, n]) => chip(n, 'pais', l.includes(k), { v: k })).join('')}${chip('Mixto: todos', 'pais', !l.length, { v: '' })}</div><p class="nota">${l.length === 1 ? 'Toca otro país para combinarlos.' : l.length ? 'Reparto los platos entre los países que marcaste.' : 'Mezclo platos de todas las cocinas.'}</p>`; };
const cocinaHTML = () => `<section class="banda"><h2>¿De qué país quieres comer?</h2>${paisesHTML()}${S.menu && S.menu.dias.at(-1).f >= hoy() && S.menu.paises?.join() !== S.prefs.paises.join() ? `<p>Tu menú actual no cambia hasta que crees uno nuevo.</p>${boton('Crear menú con esta cocina', 'resolver', { c: 'lleno', i: 'chispa' })}` : ''}</section>`;
function prefsHTML() {
  const p = S.prefs, L = [0, 20, 30, 45, 60, 90];
  return `<fieldset class="ancho"><legend>¿De qué país quieres comer?</legend>${paisesHTML()}</fieldset>
  <fieldset><legend>¿Para cuántas personas?</legend>${pasoNum('Personas', p.personas, 'personas')}</fieldset>
  <fieldset><legend>Presupuesto semanal de compras</legend><label class="dinero">$<input id="presup" type="number" inputmode="numeric" min="0" step="5" placeholder="Sin límite" value="${p.presup || ''}" aria-label="Presupuesto semanal en dólares"></label></fieldset>
  <fieldset><legend>Tiempo máximo para cocinar</legend><div class="chips">${L.map(m => chip(m ? m + ' min' : 'Sin límite', 'tiempo', p.tiempo === m, { v: m })).join('')}</div>${p.tiempo ? `<label class="check"><input id="finde" type="checkbox" ${p.finde ? 'checked' : ''}> Los fines de semana puedo cocinar con calma</label>` : ''}</fieldset>
  <fieldset><legend>Comidas que quieres planificar</legend><div class="chips">${Object.entries(MOM).map(([k, n]) => chip(n, 'momento', p.momentos.includes(k), { v: k })).join('')}</div></fieldset>
  <fieldset><legend>Alimentación</legend><div class="chips">${DIETAS.map(d => chip(d.n, 'dieta', p.dietas.includes(d.id), { v: d.id })).join('')}</div><p class="nota">Si hay una alergia en casa, confirma siempre las etiquetas de los productos.</p></fieldset>
  <fieldset><legend>No me gusta o no puedo comer</legend>${p.excluir.length ? `<div class="chips">${p.excluir.map(i => `<button type="button" class="chip" data-a="incluir" data-v="${i}" aria-pressed="true" aria-label="Volver a incluir ${esc(ING[i]?.n)}">${esc(ING[i]?.n)}${ico('cerrar')}</button>`).join('')}</div>` : ''}<select id="excluir" aria-label="Excluir un ingrediente"><option value="">Escoge un ingrediente para excluirlo</option>${CATS.map(c => `<optgroup label="${esc(c)}">${Object.values(ING).filter(i => i.cat === c && !p.excluir.includes(i.id)).map(i => `<option value="${i.id}">${esc(i.n)}</option>`).join('')}</optgroup>`).join('')}</select></fieldset>`;
}
function vGenerar() {
  const g = V.gen, via = ia.estado().via; g.inicio ||= hoy();
  return `<header class="cab"><div><h1>Crear un menú</h1><p>Escoge los días y el estilo. Lo demás ya lo recuerdo de la última vez.</p></div></header><div class="form">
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
  <section class="info"><h2>Tu información</h2><p>${guardado === 'cuenta' ? 'Se guarda en este dispositivo y en tu espacio privado de claude.ai.' : guardado === 'memoria' ? 'Este navegador no permite guardar datos. Haz una copia antes de cerrar.' : 'Se guarda en este dispositivo y en este navegador.'} ${plural(nDesp(), 'ingrediente', 'ingredientes')}, ${plural(S.favs.length, 'favorita', 'favoritas')} y ${plural(S.historial.length, 'menú anterior', 'menús anteriores')}.</p><div class="acc"><a class="btn" href="#historial"><span>Menús anteriores</span></a>${boton('Hacer una copia', 'copia')}${boton('Restaurar una copia', 'restaurar')}${boton('Borrar todo', 'borrar', { c: 'texto', i: 'basura' })}</div></section>
  <section class="info"><h2>Acerca de</h2><p>Los precios son estimados y las fotos tienen licencia libre. <a href="#creditos">Créditos de las fotos</a></p></section>`;
}
function vHistorial() {
  return `<header class="cab"><div><h1>Menús anteriores</h1><p>Vuelve a usar una semana que te gustó.</p></div></header>${S.historial.length ? `<div class="hist">${S.historial.map((m, k) => { const rs = [...new Set(m.dias.flatMap(d => [d.a?.r, d.c?.r]))].map(rec).filter(Boolean); return `<article><div>${rs.slice(0, 5).map(r => foto(r, 1)).join('')}</div><h2>${may(fecha(m.dias[0].f, { day: 'numeric', month: 'long', year: 'numeric' }))}</h2><p>${plural(m.dias.length, 'día', 'días')} · ${MODOS[m.modo].n} · ${esc(rs.slice(0, 3).map(r => r.n).join(', '))}</p><div class="acc">${boton('Usar desde hoy', 'reusar', { c: 'lleno', d: { id: k } })}${boton('Eliminar', 'borrar-hist', { c: 'texto', d: { id: k } })}</div></article>`; }).join('')}</div>` : vacio('Aún no hay menús anteriores', 'Cuando crees un menú nuevo, el que tenías se guarda aquí.')}`;
}
function vCreditos() {
  return `<header class="cab"><div><h1>Créditos de las fotos</h1><p>Todas vienen de Flickr con licencia libre. Las recortamos y comprimimos.</p></div></header><ul class="cred">${Object.values(RECETAS).map(r => { const c = CREDITOS[r.foto]; return `<li><b>${esc(r.n)}</b><span><a href="${esc(c.u)}" target="_blank" rel="noopener">${esc(c.t || 'Foto original')}</a>, ${esc(c.a)}. <a href="${esc(c.lu)}" target="_blank" rel="noopener">${esc(c.l)}</a></span></li>`; }).join('')}</ul>`;
}

/* ---------- lógica ---------- */
function archivar() {
  V.undo = { menu: copia(S.menu), historial: copia(S.historial), marcadas: copia(S.marcadas), claves: ['menu', 'historial', 'marcadas'] };
  if (S.menu && S.menu.dias.length > 1) S.historial = [S.menu, ...S.historial].slice(0, 12);
}
function estrenar(dias, modo, avisos, nota = '') {
  archivar();
  S.menu = { id: Date.now(), modo, personas: S.prefs.personas, paises: [...S.prefs.paises], dias }; S.marcadas = {};
  guardar('menu', 'historial', 'marcadas');
  const l = lista(), t = dias.reduce((a, d) => a + ['d', 'a', 'c'].filter(x => d[x]).length, 0);
  V.vista = 'semana'; V.sem = 0; V.dia = null; V.mes = null;
  V.resultado = { avisos, t: `${nota}${plural(t, 'comida planificada', 'comidas planificadas')}. ${l.items.length ? `${l.cubiertos ? `Ya tienes ${plural(l.cubiertos, 'ingrediente', 'ingredientes')}; faltan` : 'Faltan'} ${l.items.length}, unos ${plata(l.total)} en compras.` : 'Tienes todos los ingredientes.'}` };
  cerrarHoja(); ir('menu'); if (V.undo.menu) aviso('Menú listo', true);
}
function crear(dias, modo, inicio = hoy()) {
  if (!S.prefs.momentos.length) { S.prefs.momentos = ['d', 'a', 'c']; guardar('prefs'); }
  const g = generar({ ...entrada(), dias, modo, inicio });
  if (!g.dias.some(d => d.d || d.a || d.c)) return aviso('Tus restricciones no dejan ninguna receta disponible. Quita alguna y prueba otra vez.');
  estrenar(g.dias, modo, g.avisos);
}
function resolver(modo = 'normal') {
  if (!nDesp()) return abrirHoja('Un detalle antes de empezar', `<p>No has marcado ingredientes. Puedo usar los que tienes en casa o crear la semana completa con todo por comprar.</p><div class="col">${boton('Marcar lo que tengo', 'ir-despensa', { c: 'lleno grande' })}${boton('Resolver de todos modos', 'resolver-ya', { c: 'grande', d: { v: modo } })}</div>`);
  crear(7, modo);
}
// Plan para hoy sin tocar los demás días.
function soloHoy(modo) {
  const n = S.menu?.dias.findIndex(d => d.f === hoy()) ?? -1;
  if (n < 0) return crear(1, modo);
  V.undo = { menu: copia(S.menu), claves: ['menu'] };
  const g = generar({ ...entrada(), dias: 1, modo, inicio: hoy() }), d = S.menu.dias[n];
  for (const x of 'dac') if (g.dias[0][x] && !d[x]?.ok) d[x] = g.dias[0][x];
  guardar('menu'); cerrarHoja(); V.resultado = null; ir('inicio'); aviso(g.avisos[0] || 'Cambié las comidas de hoy', true);
}
function cocinado() {
  const c = S.menu.dias[V.ctx.n][V.ctx.x], r = rec(c.r);
  if (c.ok) {
    for (const [id, q] of Object.entries(c.uso || {})) if (S.despensa[id]?.q != null) S.despensa[id].q = +(S.despensa[id].q + q).toFixed(3);
    delete c.ok; delete c.uso; aviso('Lo devolví a pendientes');
  } else {
    c.ok = 1; c.uso = {};
    for (const [i, q] of r.ing) {
      let resta = q * S.menu.personas / 4;
      for (const [id, x] of Object.entries(S.despensa)) {
        if ((x.como || x.id) !== i || x.q == null || resta <= 0) continue;
        const u = Math.min(x.q, resta); x.q = +(x.q - u).toFixed(3); resta -= u; c.uso[id] = u;
      }
    }
    aviso(Object.keys(c.uso).length ? 'Buen provecho. Descontamos lo usado de tu despensa.' : 'Buen provecho.');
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
  resolver: () => resolver(), 'resolver-ya': d => crear(7, d.v), 'ir-despensa': () => { cerrarHoja(); ir('despensa'); }, cerrar: cerrarHoja,
  modo: d => abrirHoja(MODOS[d.v].n, `<p>${MODOS[d.v].d}. ¿Para cuándo?</p><div class="col">${boton('Solo para hoy', 'solo-hoy', { c: 'lleno grande', d: { v: d.v } })}${boton('Para toda la semana', 'semana-modo', { c: 'grande', d: { v: d.v } })}</div>${S.menu ? '<p class="nota">“Solo para hoy” deja igual los demás días.</p>' : ''}`),
  'solo-hoy': d => soloHoy(d.v), 'semana-modo': d => crear(7, d.v), barajar: () => crear(S.menu.dias.length, S.menu.modo, S.menu.dias[0].f < hoy() ? hoy() : S.menu.dias[0].f),
  deshacer: () => { const u = V.undo; if (!u) return; u.claves.forEach(k => S[k] = u[k]); guardar(...u.claves); V.undo = null; V.resultado = null; aviso('Listo, como estaba'); pinta(); },
  ing: d => {
    const x = S.despensa[d.id];
    if (x && (x.propio || x.q != null)) { V.undo = { despensa: copia(S.despensa), claves: ['despensa'] }; delete S.despensa[d.id]; aviso(`Quité ${x.n || ING[d.id].n}`, true); }
    else if (x) delete S.despensa[d.id]; else S.despensa[d.id] = { id: d.id, q: null };
    guardar('despensa'); pinta();
  },
  paquete: d => { const p = PAQUETES.find(x => x.id === d.id), t = p.ids.every(i => S.despensa[i]); V.undo = { despensa: copia(S.despensa), claves: ['despensa'] }; p.ids.forEach(i => { if (t) delete S.despensa[i]; else S.despensa[i] ||= { id: i, q: null }; }); guardar('despensa'); pinta(); aviso(t ? `Quité ${p.n}` : `Añadí ${p.n}. Desmarca lo que no tengas.`, true); },
  editar: d => hojaIngrediente(d.id), nuevo: () => hojaIngrediente(), quitar: d => { V.undo = { despensa: copia(S.despensa), claves: ['despensa'] }; delete S.despensa[d.id]; guardar('despensa'); cerrarHoja(); pinta(); aviso('Ingrediente eliminado', true); },
  vaciar: () => { V.undo = { despensa: copia(S.despensa), claves: ['despensa'] }; S.despensa = {}; guardar('despensa'); pinta(); aviso('Vacié tu despensa', true); },
  cat: d => { V.cat = d.v; pinta(); }, filtro: d => { V.filtro = d.v; V.veces = 24; pinta(); }, masrec: () => { V.veces += 24; pinta(); },
  vista: d => { V.vista = d.v; pinta(); }, sem: d => { V.sem = Math.max(0, V.sem + +d.v); pinta(); }, dia: d => { V.dia = d.v; pinta(); if (innerWidth < 760) $('.detalle')?.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); },
  mes: d => { const b = aFecha((V.mes || (S.menu.dias.some(x => x.f === hoy()) ? hoy() : S.menu.dias[0].f).slice(0, 7)) + '-01'); b.setMonth(b.getMonth() + +d.v); V.mes = isoLocal(b).slice(0, 7); pinta(); },
  'cerrar-res': () => { V.resultado = null; pinta(); },
  verplato: d => { V.ctx = { n: +d.n, x: d.x }; }, cambiar: d => hojaCambiar(+d.n, d.x),
  poner: d => {
    const { n, x } = V.cambio; V.undo = { menu: copia(S.menu), claves: ['menu'] };
    S.menu.dias[n][x] = { r: d.id }; guardar('menu'); cerrarHoja(); V.resultado = null; aviso(`${MOM[x]}: ${rec(d.id).n}`, true);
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
  faltantes: d => {
    const r = rec(d.id), e = V.porciones / 4, h = disp(); let k = 0;
    for (const [i, q] of r.ing) if (h(i) + 1e-6 < q * e) { const n = `${ING[i].n} (${cant(q * e - h(i), ING[i].u)})`; if (!S.extras.some(x => x.n === n)) { S.extras.push({ n, id: i, q: +(q * e - h(i)).toFixed(3) }); k++; } }
    guardar('extras'); aviso(k ? `Añadí ${plural(k, 'ingrediente', 'ingredientes')} a tu lista` : 'Ya estaban en tu lista');
  },
  'borrar-receta': d => { V.undo = { misRecetas: { ...S.misRecetas }, favs: [...S.favs], claves: ['misRecetas', 'favs'] }; delete S.misRecetas[d.id]; S.favs = S.favs.filter(x => x !== d.id); guardar('misRecetas', 'favs'); ir('recetas'); aviso('Receta eliminada', true); },
  marcar: d => { if (S.marcadas[d.id]) delete S.marcadas[d.id]; else S.marcadas[d.id] = 1; guardar('marcadas'); pinta(); },
  'marcar-x': d => { const x = S.extras[d.id]; x.ok = !x.ok; guardar('extras'); pinta(); }, 'quitar-x': d => { V.undo = { extras: copia(S.extras), claves: ['extras'] }; S.extras.splice(+d.id, 1); guardar('extras'); pinta(); aviso('Quitado de la lista', true); },
  'copiar-lista': () => copiar(textoLista(), 'Lista copiada'),
  comprado: () => {
    V.undo = { despensa: copia(S.despensa), marcadas: copia(S.marcadas), extras: copia(S.extras), claves: ['despensa', 'marcadas', 'extras'] };
    const mete = (i, q) => { const x = S.despensa[i]; if (!x) S.despensa[i] = { id: i, q: +q.toFixed(3) }; else if (x.q != null) x.q = +(x.q + q).toFixed(3); };
    let k = 0;
    for (const i of lista().items) if (S.marcadas[i.id]) { mete(i.id, i.paq * ING[i.id].q); k++; }
    for (const x of S.extras) if (x.ok) { if (x.id) mete(x.id, x.q); k++; }
    S.extras = S.extras.filter(x => !x.ok); S.marcadas = {};
    guardar('despensa', 'marcadas', 'extras'); pinta(); aviso(`Guardé ${plural(k, 'compra', 'compras')}`, true);
  },
  gdias: d => { V.gen.dias = +d.v; pinta(); }, gmodo: d => { V.gen.modo = d.v; pinta(); }, generar: () => crear(V.gen.dias, V.gen.modo, V.gen.inicio),
  personas: d => pref('personas', Math.min(20, Math.max(1, S.prefs.personas + +d.v))), tiempo: d => pref('tiempo', +d.v), pais: d => pref('paises', d.v ? alterna(S.prefs.paises, d.v) : []),
  dieta: d => pref('dietas', alterna(S.prefs.dietas, d.v)), incluir: d => pref('excluir', S.prefs.excluir.filter(x => x !== d.v)),
  momento: d => { const m = alterna(S.prefs.momentos, d.v); if (!m.length) return aviso('Deja al menos una comida'); pref('momentos', ['d', 'a', 'c'].filter(x => m.includes(x))); },
  copia: () => copiar(exportar(), 'Copia lista. Pégala en una nota para guardarla.'),
  restaurar: () => abrirHoja('Restaurar una copia', `<form data-f="restaurar"><label>Pega aquí tu copia<textarea id="rest" name="t" rows="6" required></textarea></label><p class="nota">Reemplaza la información actual.</p><button class="btn lleno" type="submit"><span>Restaurar</span></button></form>`),
  borrar: () => abrirHoja('¿Borrar toda tu información?', `<p>Se eliminan tu despensa, menús, favoritas, recetas y preferencias. No se puede deshacer.</p><div class="col">${boton('Borrar todo', 'borrar-si', { c: 'peligro grande' })}${boton('Mejor no', 'cerrar', { c: 'grande' })}</div>`),
  'borrar-si': () => { borrarTodo(); V.undo = null; V.resultado = null; cerrarHoja(); ir('inicio'); aviso('Todo borrado'); },
  reusar: d => { const m = S.historial[d.id]; estrenar(copia(m.dias).map((x, n) => { const y = { f: masDias(hoy(), n) }; for (const k of 'dac') if (x[k] && rec(x[k].r)) y[k] = { r: x[k].r }; return y; }), m.modo, []); S.menu.paises = m.paises; guardar('menu'); pinta(); },
  'borrar-hist': d => { V.undo = { historial: copia(S.historial), claves: ['historial'] }; S.historial.splice(+d.id, 1); guardar('historial'); pinta(); aviso('Menú eliminado', true); },
  'ia-receta': () => abrirHoja('Crear receta con IA', `<form data-f="ia-receta"><label>¿Qué se te antoja?<textarea id="ia-p" name="t" rows="3" maxlength="300" placeholder="Por ejemplo: algo cremoso con pollo y maduros"></textarea></label><p class="nota">Uso tu despensa y tus restricciones. Si lo dejas en blanco, invento algo con lo que tienes.</p><button id="ia-b" class="btn lleno" type="submit">${ico('chispa')}<span>Crear receta</span></button><p id="ia-e" role="status"></p></form>`),
  'ia-menu': () => conIA(async () => {
    pinta(); const g = V.gen, base = generar({ ...entrada(), dias: g.dias, modo: g.modo, inicio: g.inicio });
    const j = await ia.pedir({ tipo: 'menu', dias: g.dias, estilo: MODOS[g.modo].n, pedido: g.pedido, prefs: S.prefs, despensa: despTxt() });
    const { dias, cambios } = leerMenu(j, base.dias, S.prefs);
    estrenar(dias, g.modo, cambios ? [`${plural(cambios, 'plato lo escogió', 'platos los escogió')} el motor local porque la IA no dio una opción válida.`] : [], 'Creado con IA. ');
  }),
};
function pref(k, v) { S.prefs[k] = v; guardar('prefs'); pinta(); }

const FORM = {
  ingrediente(f, d) {
    const n = (d.n || '').trim(), id = f.dataset.id, q = d.q === '' ? null : Math.max(0, +d.q);
    const igual = !id && Object.values(ING).find(i => quitaTildes(i.n) === quitaTildes(n));
    if (id && !S.despensa[id]?.propio) S.despensa[id] = { id, q: q == null ? null : +(q * (ING[id].alt[d.u] || 1)).toFixed(3) };
    else if (igual) S.despensa[igual.id] = { id: igual.id, q: d.u === igual.u ? q : igual.alt[d.u] && q != null ? q * igual.alt[d.u] : null };
    else {
      if (!n) return;
      const k = id || 'mio-' + Date.now().toString(36), como = d.como || undefined;
      // Con equivalente, solo se descuenta la cantidad si la unidad es la misma.
      if (como && q != null && d.u !== ING[como].u) { const c = ING[como].alt[d.u]; if (!c) { aviso(`Para usarlo como ${ING[como].n.toLowerCase()}, anota la cantidad en ${ING[como].u === 'ud' ? 'unidades' : ING[como].u}, o déjala vacía.`); return; } S.despensa[k] = { id: k, n, cat: d.cat, u: ING[como].u, q: q * c, como, propio: 1 }; }
      else S.despensa[k] = { id: k, n, cat: d.cat, u: d.u, q, como, propio: 1 };
    }
    V.buscaD = ''; guardar('despensa'); cerrarHoja(); pinta(); aviso(igual ? `${igual.n} ya estaba en el catálogo. Lo marqué.` : 'Guardado');
  },
  extra(f, d) { const n = d.n.trim(); if (!n) return; S.extras.push({ n }); guardar('extras'); pinta(); $('#extra').value = ''; $('#extra').focus(); },
  ponermenu(f, d) { V.cambio = { n: +d.n, x: d.x }; ACC.poner({ id: f.dataset.id }); },
  restaurar(f, d) { try { importar(d.t); cerrarHoja(); ir('inicio'); aviso('Copia restaurada'); } catch { aviso('Ese texto no es una copia válida de Menú Fácil'); } },
  'ia-receta': (f, d) => conIA(async () => {
    $('#ia-b').disabled = true; $('#ia-e').textContent = 'Pensando la receta. Puede tardar hasta un minuto.';
    const r = leerReceta(await ia.pedir({ tipo: 'receta', pedido: d.t, prefs: S.prefs, despensa: despTxt() }), S.prefs);
    S.misRecetas[r.id] = r; guardar('misRecetas'); cerrarHoja(); ir('receta-' + r.id); aviso('Receta creada y guardada');
  }),
};

document.addEventListener('click', e => {
  if (e.target.id === 'hoja') return cerrarHoja();
  const b = e.target.closest('[data-a]'); if (b && !b.disabled) ACC[b.dataset.a]?.({ ...b.dataset });
});
document.addEventListener('submit', e => { const f = e.target.closest('[data-f]'); if (!f) return; e.preventDefault(); FORM[f.dataset.f](f, Object.fromEntries(new FormData(f))); });
document.addEventListener('input', e => {
  const { id, value: v } = e.target;
  if (id === 'busca-d') { V.buscaD = v; $('#lista-d').innerHTML = listaDespensa(); }
  if (id === 'busca-r') { V.buscaR = v; V.veces = 24; $('#lista-r').innerHTML = listaRecetas(); }
  if (id === 'busca-c') { const q = quitaTildes(v.trim()); $('#ops').innerHTML = ops.filter(a => quitaTildes(a.r.n).includes(q)).slice(0, 12).map(opcion).join('') || '<li class="nota">No hay platos con ese nombre para esta comida.</li>'; }
  if (id === 'pedido') V.gen.pedido = v;
  if (id === 'presup') { S.prefs.presup = Math.max(0, +v || 0); guardar('prefs'); }
});
document.addEventListener('change', e => {
  const { id, value: v } = e.target;
  if (id === 'excluir' && v) pref('excluir', [...S.prefs.excluir, v]);
  if (id === 'finde') pref('finde', e.target.checked);
  if (id === 'inicio-g') V.gen.inicio = v >= hoy() ? v : hoy();
});

pinta();
conectarNube(nuevo => { if (nuevo || ruta() === 'ajustes') pinta(); });
ia.detectar().then(v => { if (v && ['recetas', 'generar', 'ajustes'].includes(ruta()) && !document.activeElement?.matches('input,textarea,select')) pinta(); });
if (!window.claude && 'serviceWorker' in navigator && self === top) navigator.serviceWorker.register('sw.js').catch(() => {});
