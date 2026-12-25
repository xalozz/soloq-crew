// node render.cjs <escena|trailer> fotos 1.3 5 7.5   |   node render.cjs <escena|trailer> video   (deja ../out/<nombre>-mudo.mp4)
const { chromium } = require('../node_modules/playwright');
const { spawn, execFileSync } = require('child_process');
const http = require('http'), fs = require('fs'), path = require('path');
const RAIZ = path.join(__dirname, '..'), OUT = path.join(RAIZ, 'out'), FPS = 30, PARTES = 8;
const NOMBRE = process.argv[2], MODO = process.argv[3], EXTRA = `?${new URLSearchParams({ ...(process.env.BLENDER && { blender: process.env.BLENDER, paso: process.env.PASO || 1 }), ...(process.env.CAMPEONES && { campeones: process.env.CAMPEONES }), ...(process.env.LARGO && { largo: 1 }) })}`; // BLENDER=<carpeta> usa las imágenes de Blender
const MIME = { '.html': 'text/html', '.png': 'image/png', '.js': 'text/javascript', '.json': 'application/json', '.woff2': 'font/woff2' };
(async () => {
  const srv = http.createServer((q, r) => {
    const u = decodeURIComponent(q.url.split('?')[0]), f = u.startsWith('/three/') ? path.join(RAIZ, '../web/node_modules', u) : path.join(RAIZ, u);
    if (!f.startsWith(path.dirname(RAIZ)) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
    r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
  });
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
  const b = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] });
  const abre = async () => {
    const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
    p.on('console', (m) => ['error', 'warning'].includes(m.type()) && console.log(m.text().slice(0, 700)));
    p.on('pageerror', (e) => console.log('ERROR', e.message));
    await p.goto(`http://127.0.0.1:${srv.address().port}/enero/${NOMBRE}.html${EXTRA}`);
    await p.waitForFunction(() => window.prepara); await p.evaluate(() => window.prepara()); return p;
  };
  if (MODO === 'fotos') {
    const p = await abre();
    for (const t of process.argv.slice(4)) { await p.evaluate((x) => pinta(x), +t); await p.screenshot({ path: `${OUT}/tmp/f-${String(t).padStart(6, "0")}.jpg`, type: 'jpeg', quality: 80 }); }
  } else if (MODO === 'tramo') { // tramo <fotograma inicial> <final>: imágenes sueltas en ../out/tmp/tramo-<fotograma>.png
    const [a, z] = process.argv.slice(4).map(Number); await Promise.all(Array.from({ length: 4 }, async (_, k) => { const p = await abre(); for (let i = a + k; i <= z; i += 4) { await p.evaluate((x) => pinta(x), i / FPS); await p.screenshot({ path: `${OUT}/tmp/tramo-${String(i).padStart(5, '0')}.png` }); } }));
  } else {
    const p0 = await abre(), n = Math.round(await p0.evaluate(() => DUR) * FPS); await p0.close();
    const trozos = await Promise.all(Array.from({ length: PARTES }, async (_, k) => {
      const p = await abre(), f = `${OUT}/${NOMBRE}-${k}.mp4`;
      const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', FPS, '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', f].map(String), { stdio: ['pipe', 'inherit', 'inherit'] });
      for (let i = Math.floor(k * n / PARTES); i < Math.floor((k + 1) * n / PARTES); i++) {
        await p.evaluate((x) => pinta(x), i / FPS);
        if (!ff.stdin.write(await p.screenshot({ type: 'jpeg', quality: 93 }))) await new Promise((r) => ff.stdin.once('drain', r));
      }
      ff.stdin.end(); const c = await new Promise((r) => ff.on('close', r)); if (c) throw Error('ffmpeg ' + c); return f;
    }));
    fs.writeFileSync(`${OUT}/${NOMBRE}.txt`, trozos.map((f) => `file '${path.basename(f)}'`).join('\n'));
    execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-i', `${OUT}/${NOMBRE}.txt`, '-c', 'copy', `${OUT}/${NOMBRE}-mudo.mp4`]);
    trozos.forEach((f) => fs.unlinkSync(f)); fs.unlinkSync(`${OUT}/${NOMBRE}.txt`);
  }
  await b.close(); srv.close(); console.log('FIN');
})().catch((e) => { console.log('FALLO', e.message); process.exit(1); });
