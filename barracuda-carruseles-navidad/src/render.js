// node src/render.js  -> exporta las láminas a 1080x1350
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
const N={1:'1-que-coctel-eres',2:'2-esto-te-serviriamos',3:'3-rincones-para-tu-foto'};
(async()=>{const b=await chromium.launch();await Promise.all(Object.entries(N).map(async([k,n])=>{
 const p=await b.newPage({viewport:{width:1200,height:1400}});
 await p.goto('file://'+path.join(__dirname,'carruseles.html')+'?c='+k);await p.waitForSelector('body[data-ok]');
 await p.evaluate(()=>document.fonts.ready);await p.waitForLoadState('networkidle');await p.waitForTimeout(500);
 const d=path.join(__dirname,'..',n);fs.mkdirSync(d,{recursive:true});let i=0;
 for(const s of await p.$$('.s'))await s.screenshot({path:`${d}/${String(++i).padStart(2,'0')}.png`});
}));await b.close()})();
