// Renders film/index.html frame by frame (draw(t)) with Playwright → ffmpeg.  node render.mjs [out.mp4] [fps] [t0] [t1] [--stills t,t,...]
import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright'); import { spawn } from 'child_process'; import http from 'http'; import fs from 'fs'; import path from 'path';
const args = process.argv.slice(2), stills = args.includes('--stills') ? args[args.indexOf('--stills') + 1].split(',').map(Number) : null;
const out = stills ? null : (args[0] || 'out/picture.mp4'), fps = +(args[1] || 30);
const root = path.resolve('film'), types = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.ttf': 'font/ttf' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); }).listen(0);
const port = srv.address().port, b = await chromium.launch({ args: ['--disable-gpu-vsync'] }), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
p.on('console', m => { if (m.type() === 'warning' || m.type() === 'error') console.log('[page]', m.text()); }); p.on('pageerror', e => console.log('[pageerror]', e.message));
await p.goto(`http://localhost:${port}/index.html?render`); await p.waitForFunction('window.ready === true');
const DUR = await p.evaluate('window.DUR'), t0 = +(args[2] ?? 0), t1 = +(args[3] ?? DUR);
const grab = t => p.evaluate(t => { window.draw(t); return document.getElementById('c').toDataURL('image/jpeg', .93).split(',')[1]; }, t);
if (stills) { fs.mkdirSync('out/stills', { recursive: true }); for (const t of stills) fs.writeFileSync(`out/stills/${t.toFixed(2)}.jpg`, Buffer.from(await grab(t), 'base64')); }
else {
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round((t1 - t0) * fps);
  for (let i = 0; i < n; i++) { const buf = Buffer.from(await grab(t0 + i / fps), 'base64'); if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r)); if (i % 300 === 0) console.log(`${i}/${n}`); }
  ff.stdin.end(); await new Promise(r => ff.on('close', r));
}
await b.close(); srv.close(); console.log('done', DUR);
