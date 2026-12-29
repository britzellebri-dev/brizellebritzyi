// Servidor local: node server.mjs  ->  http://localhost:4173
import { createServer } from 'node:http';
import { readFile } from 'node:fs/promises';
import { extname, join, normalize, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
const RAIZ = fileURLToPath(new URL('./public', import.meta.url)), PUERTO = +process.env.PORT || 4173;
const TIPOS = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json', '.webp': 'image/webp', '.png': 'image/png', '.woff2': 'font/woff2' };
let ia; try { ia = (await import('./netlify/functions/ia.mjs')).default; } catch { console.log('IA desactivada: ejecuta npm install para habilitarla.'); }
createServer(async (q, s) => {
  try {
    const url = new URL(q.url, `http://${q.headers.host}`);
    if (url.pathname === '/api/ia') {
      if (!ia) { s.writeHead(200, { 'content-type': 'application/json' }); return s.end('{"activa":false}'); }
      const trozos = []; for await (const t of q) trozos.push(t);
      const r = await ia(new Request(url, { method: q.method, headers: q.headers, body: q.method === 'POST' ? Buffer.concat(trozos) : undefined }));
      s.writeHead(r.status, Object.fromEntries(r.headers)); return s.end(await r.text());
    }
    const f = normalize(join(RAIZ, decodeURIComponent(url.pathname === '/' ? '/index.html' : url.pathname)));
    if (!f.startsWith(RAIZ + sep)) throw 0;
    const b = await readFile(f);
    s.writeHead(200, { 'content-type': TIPOS[extname(f)] || 'application/octet-stream', 'cache-control': 'no-cache' }); s.end(b);
  } catch { s.writeHead(404); s.end('No encontrado'); }
}).listen(PUERTO, () => console.log(`Qué Kcocino en http://localhost:${PUERTO}`));
