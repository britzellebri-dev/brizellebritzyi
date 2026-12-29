// node render.cjs <pagina.html> <carpeta three> <salida.mp4 | carpeta> <duración> [ancho alto fps] [--fotos t1,t2] [--desde n --hasta m]
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),P=require('path'),os=require('os'),{execFileSync}=require('child_process');
(async()=>{let v=process.argv.slice(2);const op=n=>{const i=v.indexOf(n);return i<0?null:v.splice(i,2)[1]};
 const fotos=op('--fotos'),[pag,three,sal,dur,w=1080,h=1920,fps=30]=v,tipos={'.html':'text/html','.js':'text/javascript','.json':'application/json'};
 const s=http.createServer((q,r)=>{const u=q.url.split('?')[0],f=u.startsWith('/three/')?P.join(three,u.slice(7)):P.join(__dirname,u);fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':tipos[P.extname(f)]||'application/octet-stream'});r.end(d)})}).listen(0,'127.0.0.1');await new Promise(r=>s.on('listening',r));
 const dst=fotos?sal:fs.mkdtempSync(P.join(os.tmpdir(),'briti3d-'));fs.mkdirSync(dst,{recursive:true});
 const ts=fotos?fotos.split(',').map(Number):Array.from({length:Math.round(dur*fps)},(_,i)=>i/fps),N=Math.min(os.cpus().length,4,ts.length);let k=0;
 const b=await chromium.launch({args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 await Promise.all(Array.from({length:N},async()=>{const g=await b.newPage({viewport:{width:+w,height:+h}});g.on('pageerror',e=>console.log('ERROR',e.message));g.on('console',m=>m.type()=='error'&&console.log(m.text()));
  await g.goto(`http://127.0.0.1:${s.address().port}/${pag}?w=${w}&h=${h}`);await g.waitForFunction('window.listo',null,{timeout:40000});
  while(k<ts.length){const n=k++,d=await g.evaluate(t=>{dibujar(t);return document.querySelector('canvas').toDataURL('image/jpeg',.95)},ts[n]);fs.writeFileSync(P.join(dst,String(n).padStart(5,'0')+'.jpg'),Buffer.from(d.split(',')[1],'base64'))}}));
 await b.close();s.close();if(!fotos){execFileSync('ffmpeg',['-v','error','-y','-framerate',String(fps),'-i',P.join(dst,'%05d.jpg'),'-c:v','libx264','-crf','17','-pix_fmt','yuv420p',sal]);fs.rmSync(dst,{recursive:true})}
})().catch(e=>{console.error(e.message);process.exit(1)});
