// Renderiza la intro cuadro a cuadro.
//   node src/render.js                 → frames/ (240 jpg) para ffmpeg
//   node src/render.js --stills 0.4,1.4  → stills/ con esos instantes (para revisar)
const { chromium } = require("playwright");
const http = require("http");
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const MIME = { ".html": "text/html", ".png": "image/png", ".jpg": "image/jpeg", ".ttf": "font/ttf", ".js": "text/javascript" };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split("?")[0]));
  if (!p.startsWith(ROOT) || !fs.existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { "Content-Type": MIME[path.extname(p)] || "application/octet-stream" });
  fs.createReadStream(p).pipe(res);
});

(async () => {
  await new Promise(ok => server.listen(0, ok));
  const port = server.address().port;
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on("pageerror", e => console.error("pageerror", e));
  await page.goto(`http://localhost:${port}/src/index.html?render`);
  await page.evaluate(() => window.ready);

  const si = process.argv.indexOf("--stills");
  const outDir = path.join(ROOT, si > 0 ? "stills" : "frames");
  fs.mkdirSync(outDir, { recursive: true });
  const list = si > 0 ? process.argv[si + 1].split(",").map(Number).map(t => Math.round(t * 30)) : [...Array(await page.evaluate(() => window.FRAMES)).keys()];
  for (const i of list) {
    const url = await page.evaluate(i => window.renderFrame(i), i);
    fs.writeFileSync(path.join(outDir, `f${String(i).padStart(4, "0")}.jpg`), Buffer.from(url.split(",")[1], "base64"));
  }
  console.log("ok", list.length, "→", outDir);
  await browser.close(); server.close();
})();
