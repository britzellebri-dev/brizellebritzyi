/* Buzón de Reyes · Tambor Media */
(() => {
  'use strict';
  const CFG = window.REYES_CONFIG || {};
  const DEMO = !CFG.SUPABASE_URL;
  const APERTURA = new Date(CFG.APERTURA || '2027-01-06T00:00:00+01:00');
  const MAX_VISIBLES = 47;
  const $ = (s, el = document) => el.querySelector(s);
  const params = new URLSearchParams(location.search);

  // En modo demo, ?fecha=2027-01-06 simula otro día para probar la apertura.
  let desfase = 0;
  if (DEMO && params.get('fecha')) {
    const f = new Date(params.get('fecha') + 'T12:00:00+01:00');
    if (!isNaN(f)) desfase = f - Date.now();
  }
  const ahora = () => new Date(Date.now() + desfase);
  const abierto = () => ahora() >= APERTURA;

  /* ---------- Almacenamiento ---------- */
  const leer = (k, d) => { try { return JSON.parse(localStorage.getItem(k)) ?? d; } catch { return d; } };
  const guardar = (k, v) => localStorage.setItem(k, JSON.stringify(v));
  const hex = n => Array.from(crypto.getRandomValues(new Uint8Array(n)), b => b.toString(16).padStart(2, '0')).join('');

  const demo = {
    datos: () => leer('reyes-demo', { buzones: {} }),
    async crearBuzon(nombre) {
      const d = this.datos(), id = hex(5), llave = hex(12);
      d.buzones[id] = { nombre, llave, regalos: [] };
      guardar('reyes-demo', d);
      return { id, llave };
    },
    async verBuzon(id) {
      const b = this.datos().buzones[id];
      return b ? { nombre: b.nombre, total: b.regalos.length } : null;
    },
    async dejarRegalo(id, r) {
      const d = this.datos(), b = d.buzones[id];
      if (!b) throw new Error('buzon');
      b.regalos.push({ id: Date.now(), ...r });
      try { guardar('reyes-demo', d); }
      catch { throw new Error('Este dispositivo no tiene espacio para más imágenes en modo demo.'); }
      return b.regalos.length;
    },
    async abrirRegalos(id, llave) {
      const b = this.datos().buzones[id];
      if (!b || b.llave !== llave) throw new Error('llave');
      if (!abierto()) throw new Error('cerrado');
      return b.regalos;
    },
  };

  async function rpc(fn, args) {
    const r = await fetch(`${CFG.SUPABASE_URL.replace(/\/$/, '')}/rest/v1/rpc/${fn}`, {
      method: 'POST',
      headers: { apikey: CFG.SUPABASE_ANON_KEY, Authorization: `Bearer ${CFG.SUPABASE_ANON_KEY}`, 'Content-Type': 'application/json' },
      body: JSON.stringify(args),
    });
    const data = await r.json().catch(() => null);
    if (!r.ok) throw new Error((data && data.message) || 'red');
    return data;
  }
  const nube = {
    crearBuzon: nombre => rpc('crear_buzon', { p_nombre: nombre }),
    verBuzon: id => rpc('ver_buzon', { p_id: id }),
    dejarRegalo: (id, r) => rpc('dejar_regalo', {
      p_buzon: id, p_de: r.de, p_texto: r.texto, p_imagen: r.imagen || null,
      p_causa: r.donativo_causa || null, p_importe: r.donativo_importe || null, p_enlace: r.donativo_enlace || null,
    }),
    abrirRegalos: (id, llave) => rpc('abrir_regalos', { p_id: id, p_llave: llave }),
  };
  const almacen = DEMO ? demo : nube;

  // Llaves privadas de los buzones propios, guardadas en este dispositivo.
  const llaves = leer('reyes-llaves', {});
  const vistosDe = id => new Set(leer('reyes-vistos-' + id, []));

  /* ---------- Utilidades de interfaz ---------- */
  let toastT;
  function toast(msg) {
    const t = $('#toast'); t.textContent = msg; t.classList.add('ver');
    clearTimeout(toastT); toastT = setTimeout(() => t.classList.remove('ver'), 2800);
  }
  const plural = (n, uno, varios) => n === 1 ? uno : varios;
  const enlacePublico = id => `${location.origin}${location.pathname}?b=${id}`;
  const enlacePrivado = (id, llave) => `${enlacePublico(id)}#k=${llave}`;
  const euros = n => new Intl.NumberFormat('es-ES', { style: 'currency', currency: 'EUR', maximumFractionDigits: Number.isInteger(+n) ? 0 : 2 }).format(n);
  const fechaLarga = APERTURA.toLocaleDateString('es-ES', { day: 'numeric', month: 'long', timeZone: 'Europe/Madrid' });

  function compartirWhatsApp(nombre, total, id) {
    const cuantos = total > 0 ? `ya tiene ${total} ${plural(total, 'regalo', 'regalos')} de Reyes esperando` : 'ya tiene su buzón de Reyes';
    const texto = `👑 ${nombre} ${cuantos}. Déjale el tuyo aquí (nadie puede abrirlos hasta el ${fechaLarga}): ${enlacePublico(id)}`;
    window.open(`https://wa.me/?text=${encodeURIComponent(texto)}`, '_blank', 'noopener');
  }

  async function copiar(texto) {
    try { await navigator.clipboard.writeText(texto); toast('Enlace copiado'); }
    catch { prompt('Copia este enlace:', texto); }
  }

  function mostrar(vista) {
    for (const v of document.querySelectorAll('.vista')) v.hidden = v.id !== vista;
  }

  /* ---------- Cuenta atrás ---------- */
  function pintarCuenta() {
    const ms = APERTURA - ahora();
    for (const el of document.querySelectorAll('[data-cuenta]')) {
      if (ms <= 0) { el.innerHTML = '<span class="abierta">¡Ya es Día de Reyes!</span>'; continue; }
      const s = Math.floor(ms / 1000);
      const partes = [[Math.floor(s / 86400), 'días'], [Math.floor(s / 3600) % 24, 'horas'], [Math.floor(s / 60) % 60, 'min'], [s % 60, 'seg']];
      el.innerHTML = partes.map(([n, u]) => `<div class="celda"><b>${String(n).padStart(2, '0')}</b><small>${u}</small></div>`).join('');
    }
  }

  /* ---------- Contador ---------- */
  function animarContador(hasta) {
    const el = $('#contador'), desde = +el.textContent || 0, t0 = performance.now(), dur = 900;
    $('#contador-txt').textContent = plural(hasta, 'regalo recibido', 'regalos recibidos');
    const paso = t => {
      const p = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      el.textContent = Math.round(desde + (hasta - desde) * e);
      if (p < 1) requestAnimationFrame(paso);
    };
    requestAnimationFrame(paso);
  }

  /* ---------- Regalos ---------- */
  const LAZO = '<svg class="lazo" viewBox="0 0 60 30" aria-hidden="true"><path d="M30 26C22 10 6 2 4 12c-2 9 14 12 26 14Zm0 0C38 10 54 2 56 12c2 9-14 12-26 14Z"/><path d="M26 22h8v8h-8z"/></svg>';
  const CANDADO = '<span class="candado" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M17 10V7A5 5 0 0 0 7 7v3H5v12h14V10h-2Zm-8-3a3 3 0 0 1 6 0v3H9V7Z"/></svg></span>';

  function pintarArbol(estado) {
    const { id, total, esDueno, regalos } = estado;
    const vistos = vistosDe(id);
    const ul = $('#arbol'); ul.innerHTML = '';
    $('#vacio').hidden = total > 0;
    const n = Math.min(total, MAX_VISIBLES);
    for (let i = 0; i < n; i++) {
      const li = document.createElement('li'); li.style.setProperty('--i', i);
      const b = document.createElement('button');
      const r = regalos && regalos[i];
      const visto = r && vistos.has(String(r.id));
      b.type = 'button';
      b.className = `regalo v${(i * 7 + 3) % 5} ${r ? (visto ? 'visto' : 'listo') : 'cerrado'}`;
      b.innerHTML = `<span class="tapa"></span><span class="caja"></span>${LAZO}${r ? '' : CANDADO}<span class="numero">${String(i + 1).padStart(2, '0')}</span>`;
      b.setAttribute('aria-label', r ? `Abrir regalo ${i + 1}, de ${r.de}` : `Regalo ${i + 1}, cerrado hasta el ${fechaLarga}`);
      b.addEventListener('click', () => tocarRegalo(b, r, estado));
      li.append(b); ul.append(li);
    }
    if (total > MAX_VISIBLES) {
      const li = document.createElement('li');
      li.innerHTML = `<div class="mas">+${total - MAX_VISIBLES}</div>`;
      ul.append(li);
    }
    const nombre = estado.nombre;
    $('#estado-apertura').textContent = !abierto()
      ? (esDueno ? `Cerrados hasta el ${fechaLarga}. Vuelve ese día con tu enlace privado.` : `Nadie puede abrirlos hasta el ${fechaLarga}.`)
      : esDueno ? 'Toca un regalo para abrirlo.' : `Solo ${nombre} puede abrir sus regalos.`;
  }

  function tocarRegalo(boton, regalo, estado) {
    if (!regalo) {
      boton.classList.remove('agitar'); void boton.offsetWidth; boton.classList.add('agitar');
      if (navigator.vibrate) navigator.vibrate(40);
      toast(abierto() ? `Solo ${estado.nombre} puede abrirlo` : `Paciencia: se abre el ${fechaLarga} 👑`);
      return;
    }
    boton.classList.add('abriendo');
    setTimeout(() => {
      boton.classList.remove('abriendo', 'listo'); boton.classList.add('visto');
      const vistos = vistosDe(estado.id); vistos.add(String(regalo.id));
      guardar('reyes-vistos-' + estado.id, [...vistos]);
      verRegalo(regalo);
    }, 550);
  }

  function verRegalo(r) {
    $('#abierto-de').textContent = r.de;
    $('#abierto-texto').textContent = r.texto;
    const img = $('#abierto-imagen');
    const okImg = typeof r.imagen === 'string' && r.imagen.startsWith('data:image/');
    img.hidden = !okImg; if (okImg) img.src = r.imagen; else img.removeAttribute('src');
    const hayDon = r.donativo_importe || r.donativo_causa;
    $('#abierto-donativo').hidden = !hayDon;
    if (hayDon) {
      $('#donativo-importe').textContent = r.donativo_importe ? euros(r.donativo_importe) : 'Un donativo';
      $('#donativo-causa').textContent = r.donativo_causa ? `para ${r.donativo_causa}` : '';
      const a = $('#donativo-enlace');
      const okEnlace = typeof r.donativo_enlace === 'string' && /^https:\/\//.test(r.donativo_enlace);
      a.hidden = !okEnlace; if (okEnlace) a.href = r.donativo_enlace;
    }
    $('#hoja-abierto').showModal();
  }

  /* ---------- Imagen: se reduce en el móvil antes de enviarla ---------- */
  function reducirImagen(file) {
    return new Promise((res, rej) => {
      const url = URL.createObjectURL(file), img = new Image();
      img.onload = () => {
        URL.revokeObjectURL(url);
        let lado = 1000, calidad = .82, data;
        do {
          const k = Math.min(1, lado / Math.max(img.width, img.height));
          const c = document.createElement('canvas');
          c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
          const ctx = c.getContext('2d'); ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, c.width, c.height);
          ctx.drawImage(img, 0, 0, c.width, c.height);
          data = c.toDataURL('image/jpeg', calidad);
          lado *= .8; calidad = Math.max(.6, calidad - .06);
        } while (data.length > 300000 && lado > 300);
        res(data);
      };
      img.onerror = () => { URL.revokeObjectURL(url); rej(new Error('No se ha podido leer la imagen.')); };
      img.src = url;
    });
  }

  /* ---------- Vistas ---------- */
  function iniciarPortada() {
    mostrar('vista-inicio');
    $('#form-crear').addEventListener('submit', async e => {
      e.preventDefault();
      const nombre = $('#crear-nombre').value.trim();
      if (!nombre) return;
      const btn = e.submitter; btn.disabled = true;
      try {
        const { id, llave } = await almacen.crearBuzon(nombre);
        llaves[id] = llave; guardar('reyes-llaves', llaves);
        location.href = enlacePrivado(id, llave);
      } catch {
        toast('No se ha podido crear el buzón. Inténtalo de nuevo.'); btn.disabled = false;
      }
    });
  }

  async function iniciarBuzon(id) {
    const k = new URLSearchParams(location.hash.slice(1)).get('k');
    if (k) { llaves[id] = k; guardar('reyes-llaves', llaves); }
    const llave = llaves[id];

    let info;
    try { info = await almacen.verBuzon(id); } catch { info = null; }
    if (!info) { mostrar('vista-error'); return; }

    const estado = { id, nombre: info.nombre, total: Number(info.total) || 0, esDueno: !!llave, regalos: null };
    document.title = `Buzón de Reyes de ${info.nombre} · Tambor Media`;
    $('#buzon-nombre').textContent = info.nombre;
    for (const el of document.querySelectorAll('[data-nombre]')) el.textContent = info.nombre;
    $('#aviso-dueno').hidden = !estado.esDueno || abierto();
    $('#btn-dejar').textContent = estado.esDueno ? 'Probar a dejar un regalo' : 'Dejar un regalo';
    mostrar('vista-buzon');
    animarContador(estado.total);

    if (estado.esDueno && abierto() && estado.total > 0) {
      try { estado.regalos = await almacen.abrirRegalos(id, llave); }
      catch (e) { if (e.message === 'llave') toast('Este enlace privado no es válido para este buzón.'); }
    }
    pintarArbol(estado);

    $('#copiar-privado').onclick = () => copiar(enlacePrivado(id, llave));
    $('#btn-compartir').onclick = () => compartirWhatsApp(estado.nombre, estado.total, id);
    for (const b of document.querySelectorAll('[data-compartir]')) b.onclick = () => compartirWhatsApp(estado.nombre, estado.total, id);
    $('#btn-dejar').onclick = () => abrirFormulario();

    /* Formulario de regalo */
    const form = $('#form-regalo'), hoja = $('#hoja-regalo');
    let imagen = null;
    function abrirFormulario() {
      form.reset(); imagen = null; $('#error-regalo').textContent = '';
      $('#vista-imagen').hidden = true; $('#subir').classList.remove('con-imagen'); $('#subir-txt').textContent = 'Toca para elegir una foto';
      $('#campos-donativo').hidden = true; $('#campos-donativo').disabled = true;
      form.hidden = false; $('#regalo-hecho').hidden = true;
      hoja.showModal();
    }
    form.imagen.onchange = async () => {
      const f = form.imagen.files[0]; if (!f) return;
      $('#subir-txt').textContent = 'Preparando la imagen…';
      try {
        imagen = await reducirImagen(f);
        const v = $('#vista-imagen'); v.src = imagen; v.hidden = false;
        $('#subir').classList.add('con-imagen'); $('#subir-txt').textContent = 'Cambiar foto';
      } catch (e) { imagen = null; $('#subir-txt').textContent = e.message; }
    };
    $('#con-donativo').onchange = e => {
      $('#campos-donativo').hidden = !e.target.checked; $('#campos-donativo').disabled = !e.target.checked;
    };
    form.onsubmit = async e => {
      e.preventDefault();
      const err = $('#error-regalo'); err.textContent = '';
      const fd = new FormData(form);
      const regalo = { de: String(fd.get('de')).trim(), texto: String(fd.get('texto')).trim(), imagen };
      if (!regalo.de || !regalo.texto) { err.textContent = 'Escribe tu nombre y un mensaje.'; return; }
      if ($('#con-donativo').checked) {
        const importe = parseFloat(String(fd.get('importe') || '').replace(',', '.'));
        const causa = String(fd.get('causa') || '').trim(), enlace = String(fd.get('enlace') || '').trim();
        if (!causa && !(importe > 0)) { err.textContent = 'Indica la causa o el importe del donativo.'; return; }
        if (enlace && !/^https:\/\//.test(enlace)) { err.textContent = 'El enlace del donativo debe empezar por https://'; return; }
        Object.assign(regalo, { donativo_causa: causa || null, donativo_importe: importe > 0 ? Math.round(importe * 100) / 100 : null, donativo_enlace: enlace || null });
      }
      const btn = $('#enviar-regalo'); btn.disabled = true; btn.textContent = 'Envolviendo…';
      try {
        estado.total = Number(await almacen.dejarRegalo(id, regalo)) || estado.total + 1;
        if (estado.regalos) estado.regalos = await almacen.abrirRegalos(id, llave).catch(() => estado.regalos);
        animarContador(estado.total); pintarArbol(estado);
        form.hidden = true; $('#regalo-hecho').hidden = false;
        $('#hecho-txt').textContent = `${estado.nombre} ya tiene ${estado.total} ${plural(estado.total, 'regalo', 'regalos')} bajo el árbol. Lo podrá abrir el ${fechaLarga}.`;
      } catch (e2) {
        err.textContent = e2.message && e2.message.length > 12 ? e2.message : 'No se ha podido dejar el regalo. Inténtalo de nuevo.';
      } finally { btn.disabled = false; btn.textContent = 'Envolver y dejar bajo el árbol'; }
    };

    // Al llegar la hora con la página abierta, se recarga para poder abrir.
    if (!abierto()) setTimeout(() => location.reload(), Math.min(APERTURA - ahora() + 1000, 2 ** 31 - 1));
  }

  /* ---------- Arranque ---------- */
  for (const d of document.querySelectorAll('dialog')) {
    d.addEventListener('click', e => { if (e.target === d || e.target.closest('[data-cerrar]')) d.close(); });
  }
  $('#modo-demo').hidden = !DEMO;
  // Abrir el enlace privado desde el público solo cambia el «#»: recargamos para leer la llave.
  window.addEventListener('hashchange', () => location.reload());
  pintarCuenta(); setInterval(pintarCuenta, 1000);
  const id = (params.get('b') || '').replace(/[^a-z0-9]/gi, '');
  id ? iniciarBuzon(id) : iniciarPortada();
})();
