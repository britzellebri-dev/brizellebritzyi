// node render.cjs <salida> hoja|video|png [con-fotos|base]
const{chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path'),{spawn,execFileSync}=require('child_process');
const[,,OUT,MODO,V='con-fotos']=process.argv,FPS=30,N=900,J=4;fs.mkdirSync(OUT,{recursive:true});
const mime={'.html':'text/html','.js':'text/javascript','.json':'application/json','.jpg':'image/jpeg','.woff2':'font/woff2'};
(async()=>{const srv=http.createServer((q,r)=>{const f=path.join(__dirname,path.normalize(q.url.split('?')[0]));fs.readFile(f,(e,d)=>{r.writeHead(e?404:200,{'content-type':mime[path.extname(f)]||'text/plain'});r.end(d)})}).listen(0);
await new Promise(r=>srv.on('listening',r));const b=await chromium.launch();
const abre=async()=>{const p=await b.newPage();p.on('pageerror',e=>console.log('ERR',e.message));await p.goto(`http://localhost:${srv.address().port}/film.html`);await p.evaluate(f=>init(f),V!=='base');return p};
if(MODO==='hoja'){const ts=(process.argv[5]||'').split(',').map(Number),p=await abre();for(let i=0;i<ts.length;i++)fs.writeFileSync(`${OUT}/h${String(i).padStart(2,'0')}.jpg`,Buffer.from(await p.evaluate(t=>frame(t),ts[i]),'base64'))}
else if(MODO==='png'){const p=await abre();const LOC=require('./datos.js');fs.writeFileSync(`${OUT}/mapa_transparente.png`,Buffer.from(await p.evaluate(()=>png('mapa')),'base64'));
 for(let i=0;i<20;i++)fs.writeFileSync(`${OUT}/rotulo_${String(i+1).padStart(2,'0')}_${LOC[i][0].normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ /g,'-')}.png`,Buffer.from(await p.evaluate(i=>png(i),i),'base64'))}
else{const segs=await Promise.all([...Array(J).keys()].map(async j=>{const p=await abre(),f=`${OUT}/seg_${V}_${j}.mp4`,ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-vf','scale=out_range=tv:out_color_matrix=bt709','-c:v','libx264','-preset',process.env.PRESET||'veryfast','-crf',process.env.CRF||'16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-threads','1',f],{stdio:['pipe','inherit','inherit']});
 for(let n=N*j/J;n<N*(j+1)/J;n++){if(!ff.stdin.write(Buffer.from(await p.evaluate(t=>frame(t),n/FPS),'base64')))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r));return f}));
 fs.writeFileSync(`${OUT}/l_${V}.txt`,segs.map(s=>`file '${path.resolve(s)}'`).join('\n'));execFileSync('ffmpeg',['-v','error','-y','-f','concat','-safe','0','-i',`${OUT}/l_${V}.txt`,'-c','copy',`${OUT}/${V}_mudo.mp4`])}
await b.close();srv.close()})();
