// Saca del mundo del tráiler lo que necesita Blender: la cámara de cada fotograma, el relieve y la posición de losas y fuegos.
// node exporta.cjs   -> ../out/blender/escena.json y ../out/blender/relieve-*.f32
const { chromium } = require('../node_modules/playwright');
const http = require('http'), fs = require('fs'), path = require('path'), RAIZ = path.join(__dirname, '..'), OUT = path.join(RAIZ, 'out/blender');
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json' };
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = u.startsWith('/three/') ? path.join(RAIZ, '../web/node_modules', u) : path.join(RAIZ, u); if (!f.startsWith(path.dirname(RAIZ)) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': MIME[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
  const b = await chromium.launch({ args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist'] }), p = await b.newPage({ viewport: { width: 640, height: 360 } });
  p.on('pageerror', (e) => console.log('ERROR', e.message));
  await p.goto(`http://127.0.0.1:${srv.address().port}/enero/trailer.html`); await p.waitForFunction(() => window.prepara); await p.evaluate(() => window.prepara());
  // cada plano lleva su propia cámara: un corte no puede emborronar el siguiente
  const PL = { vuelo: [0, 12.1], pueblo: [12.1, 17.3], lago: [17.3, 24], losas: [24, 28.1], ocho: [28.1, 33.5], grieta: [33.5, 40.6], hilo: [40.6, 45.05], curva1: [45.05, 49.09], curva2: [49.09, 53.06], curva3: [53.06, 57.07], diamante: [57.07, 61.09], caida: [61.09, 65.09], golpe: [65.09, 69.1], titulo: [114.8, 119], cuesta: [119, 132] };
  const d = await p.evaluate((PL) => { const planos = {}; for (const n in PL) { const [a, z] = PL[n], c = []; for (let i = Math.ceil(a * 30 - 1e-6); i <= Math.ceil(z * 30); i++) c.push([i, ...MUNDO.camara(Math.max(a + 1e-4, Math.min(i / 30, z - 1e-3)))]); planos[n] = { t: [a, z], cam: c }; } return { planos, cam: [...planos.pueblo.cam, ...planos.lago.cam], losas: MUNDO.sitios(), ...MUNDO.trazos() }; }, PL);
  fs.writeFileSync(path.join(OUT, 'escena.json'), JSON.stringify(d));
  // cuadrículas del relieve: [nombre, centro x, centro z, lado en metros, puntos]
  for (const [n, cx, cz, l, k] of [['grande', 0, -60, 1300, 1000], ['pueblo', 175, 45, 190, 760], ['lago', 0, 0, 150, 600]]) {
    const s = await p.evaluate(([cx, cz, l, k]) => { const a = new Float32Array(k * k); for (let j = 0; j < k; j++) for (let i = 0; i < k; i++) a[j * k + i] = MUNDO.altura(cx + (i / (k - 1) - .5) * l, cz + (j / (k - 1) - .5) * l); const u = new Uint8Array(a.buffer); let t = ''; for (let i = 0; i < u.length; i += 32768) t += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(t); }, [cx, cz, l, k]);
    fs.writeFileSync(path.join(OUT, `relieve-${n}.f32`), Buffer.from(s, 'base64')); console.log(n, k * k);
  }
  // nombres con la letra del tráiler (Cinzel), blanco sobre transparente
  const nom = await p.evaluate(() => MUNDO.sitios().map(({ n }) => { const c = document.createElement('canvas'); c.width = 2048; c.height = 320; const g = c.getContext('2d'); let px = 200; g.font = `900 ${px}px Cinzel`; while (g.measureText(n).width > 1960) g.font = `900 ${--px}px Cinzel`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#fff'; g.fillText(n, 1024, 168); return c.toDataURL('image/png').split(',')[1]; }));
  nom.forEach((x, i) => fs.writeFileSync(path.join(OUT, `nombre-${i}.png`), Buffer.from(x, 'base64')));
  console.log('planos', Object.entries(d.planos).map(([n, q]) => n + ' ' + q.cam.length).join(', ')); await b.close(); srv.close();
})().catch((e) => { console.log('FALLO', e.message); process.exit(1); });
