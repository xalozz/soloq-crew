// Dónde está en pantalla cada cosa que suena, fotograma a fotograma. Deja ../out/sonda.json; lo lee sonido.py.
// node sonda.cjs   (x: -1 izquierda, 1 derecha; d: distancia a la cámara; v: fuerza de la llama)
const { chromium } = require('../node_modules/playwright');
const http = require('http'), fs = require('fs'), path = require('path'), RAIZ = path.join(__dirname, '..');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
(async () => {
  const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u.startsWith('/three/') ? path.join(RAIZ, '../web/node_modules', u) : path.join(RAIZ, u); if (!f.startsWith(path.dirname(RAIZ)) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
  const b = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  p.on('pageerror', (e) => console.log('ERROR', e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/enero/trailer.html`); await p.waitForFunction(() => window.prepara); await p.evaluate(() => window.prepara());
  const d = await p.evaluate(() => { const r = { fuegos: [], punta: [], anicos: [] }; for (let i = Math.round(17.3 * 30); i < 24 * 30; i++) r.fuegos.push([i / 30, ...MUNDO.sonda(i / 30).fuegos]); for (let i = Math.ceil(40.6 * 30); i < 65.09 * 30; i++) { const s = MUNDO.sonda(i / 30).punta; if (s) r.punta.push([i / 30, ...s]); } for (let i = Math.ceil(CENTRO.T.CORTE * 30); i < 114.8 * 30; i++) r.anicos.push([i / 30, ...CENTRO.sonda(i / 30)]); return r; });
  fs.writeFileSync(path.join(RAIZ, 'out/sonda.json'), JSON.stringify(d, (k, v) => typeof v === 'number' ? +v.toFixed(3) : v)); console.log('sonda', d.fuegos.length, d.punta.length, d.anicos.length); await b.close(); srv.close();
})().catch((e) => { console.log('FALLO', e.message); process.exit(1); });
