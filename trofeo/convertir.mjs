// Convierte el trofeo del Bingo (un STL por pieza, exportado del diseño de 3D Builds) en el GLB ligero de la web.
//   node trofeo/convertir.mjs <carpeta con los .stl> <carpeta de node_modules con meshoptimizer> [salida.glb]
// Sin compresión que pida WebAssembly (la CSP no lo deja): posiciones y normales cuantizadas (KHR_mesh_quantization).
import { readFileSync, writeFileSync } from 'node:fs';
import { join, dirname, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const AQUI = dirname(fileURLToPath(import.meta.url));
const [, , STL, MODS, OUT = join(AQUI, '../web/src/assets/trofeo-bingo.glb')] = process.argv;
const { MeshoptSimplifier } = await import(pathToFileURL(resolve(MODS, 'meshoptimizer/index.js')).href);
await MeshoptSimplifier.ready;

const MATS = { // [metal, rugosidad]
  oro: [1, 0.24], oroMate: [1, 0.4], esmalte: [0.05, 0.22], marmol: [0, 0.18], nieve: [0, 0.95],
};
// pieza: material, error máximo al simplificar (mm)
const PIEZAS = {
  peana: ['marmol', 0], placa: ['oroMate', 0.02], copa: ['oro', 0.06], carton: ['oro', 0.03], rojas: ['esmalte', 0.02],
  verdes: ['esmalte', 0.02], cabecera: ['esmalte', 0.02], tachones: ['oroMate', 0.03], estrella: ['oro', 0],
  asas: ['oro', 0.06], nieve: ['nieve', 0.12], bola5: ['esmalte', 0.04], bola24: ['esmalte', 0.04], bola31: ['esmalte', 0.04],
  letras: ['esmalte', 0.03], num5: ['esmalte', 0.04], num24: ['esmalte', 0.04], num31: ['esmalte', 0.04],
};
const K = 64; // unidades por mm

function leerStl(f) {
  const b = readFileSync(f), n = b.readUInt32LE(80), ids = new Map(), pos = [], idx = [];
  for (let t = 0; t < n; t++) {
    const v = [];
    for (let c = 0; c < 3; c++) {
      const o = 84 + t * 50 + 12 + c * 12, p = [0, 4, 8].map((d) => b.readFloatLE(o + d));
      const k = p.map((x) => Math.round(x * 1e3)).join();
      if (!ids.has(k)) { ids.set(k, pos.length / 3); pos.push(...p); }
      v.push(ids.get(k));
    }
    if (v[0] !== v[1] && v[1] !== v[2] && v[0] !== v[2]) idx.push(...v);
  }
  return { pos: new Float32Array(pos), idx: new Uint32Array(idx) };
}

// Normales suaves salvo en las aristas de más de `ang` grados
function normales({ pos, idx }, ang = 38) {
  const lim = Math.cos((ang * Math.PI) / 180), nt = idx.length / 3, fn = [], por = new Map();
  for (let t = 0; t < nt; t++) {
    const [a, b, c] = [0, 1, 2].map((i) => idx[t * 3 + i] * 3);
    const u = [0, 1, 2].map((i) => pos[b + i] - pos[a + i]), w = [0, 1, 2].map((i) => pos[c + i] - pos[a + i]);
    const n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
    const l = Math.hypot(...n) || 1;
    fn.push({ n, u: n.map((x) => x / l) });
    for (let i = 0; i < 3; i++) { const v = idx[t * 3 + i]; (por.get(v) ?? por.set(v, []).get(v)).push(t); }
  }
  const verts = [], tri = [], ids = new Map();
  for (let t = 0; t < nt; t++) for (let i = 0; i < 3; i++) {
    const v = idx[t * 3 + i], me = fn[t].u, s = [0, 0, 0];
    for (const o of por.get(v)) {
      const f = fn[o];
      if (f.u[0] * me[0] + f.u[1] * me[1] + f.u[2] * me[2] >= lim) for (let d = 0; d < 3; d++) s[d] += f.n[d];
    }
    const l = Math.hypot(...s) || 1, n = s.map((x) => Math.round((x / l) * 127)), k = `${v},${n}`;
    if (!ids.has(k)) { ids.set(k, verts.length); verts.push({ p: [pos[v * 3], pos[v * 3 + 1], pos[v * 3 + 2]], n }); }
    tri.push(ids.get(k));
  }
  return { verts, tri };
}

const color = (p) => /color "#(\w{6})"/.exec(readFileSync(join(AQUI, 'diseno', `${p}.part.txt`), 'utf8'))[1];
const grupos = new Map();
let antes = 0, despues = 0;
for (const linea of readFileSync(join(AQUI, 'diseno/posiciones.txt'), 'utf8').split('\n')) {
  const m = /^main\.asm#(\w+)(?:\[\d\])? .*origin \[(.*?)\] mm, x \[(.*?)\], y \[(.*?)\], z \[(.*?)\]/.exec(linea);
  if (!m) continue;
  const [, pieza] = m, [o, x, y, z] = m.slice(2).map((s) => s.split(',').map(Number));
  const [mat, err] = PIEZAS[pieza];
  let malla = leerStl(join(STL, `${pieza}${/^(bola5|bola31|num5|num31)$/.test(pieza) ? '[0]' : ''}.stl`));
  antes += malla.idx.length / 3;
  if (err) {
    const [idx] = MeshoptSimplifier.simplify(malla.idx, malla.pos, 3, 0, err, ['ErrorAbsolute']);
    malla = { ...malla, idx };
  }
  const { verts, tri } = normales(malla);
  despues += tri.length / 3;
  const clave = `${mat}-${color(pieza)}`;
  const g = grupos.get(clave) ?? grupos.set(clave, { mat, color: color(pieza), pos: [], nor: [], idx: [] }).get(clave);
  const base = g.pos.length;
  const gira = (v) => [0, 1, 2].map((i) => x[i] * v[0] + y[i] * v[1] + z[i] * v[2]);
  for (const v of verts) { g.pos.push(gira(v.p).map((c, i) => Math.round((c + o[i]) * K))); g.nor.push(gira(v.n).map((c) => Math.max(-127, Math.min(127, Math.round(c))))); }
  for (const i of tri) g.idx.push(base + i);
}

const trozos = [], vistas = [], acc = [], mats = [], prims = [];
let off = 0;
const mete = (buf, target, stride) => {
  vistas.push({ buffer: 0, byteOffset: off, byteLength: buf.length, target, ...(stride ? { byteStride: stride } : {}) });
  const pad = Buffer.alloc((4 - (buf.length % 4)) % 4);
  trozos.push(buf, pad); off += buf.length + pad.length;
  return vistas.length - 1;
};
const lineal = (h) => [0, 2, 4].map((i) => { const c = parseInt(h.slice(i, i + 2), 16) / 255; return +(c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4).toFixed(4); });
for (const [nombre, g] of grupos) {
  const n = g.pos.length, P = Buffer.alloc(n * 8), N = Buffer.alloc(n * 4), ancho = n > 65535 ? 4 : 2, I = Buffer.alloc(g.idx.length * ancho);
  const min = [1e9, 1e9, 1e9], max = [-1e9, -1e9, -1e9];
  g.pos.forEach((p, i) => p.forEach((c, d) => { P.writeInt16LE(c, i * 8 + d * 2); min[d] = Math.min(min[d], c); max[d] = Math.max(max[d], c); }));
  g.nor.forEach((p, i) => p.forEach((c, d) => N.writeInt8(c, i * 4 + d)));
  g.idx.forEach((v, i) => (ancho === 4 ? I.writeUInt32LE(v, i * 4) : I.writeUInt16LE(v, i * 2)));
  acc.push({ bufferView: mete(P, 34962, 8), componentType: 5122, count: n, type: 'VEC3', min, max },
    { bufferView: mete(N, 34962, 4), componentType: 5120, normalized: true, count: n, type: 'VEC3' },
    { bufferView: mete(I, 34963), componentType: ancho === 4 ? 5125 : 5123, count: g.idx.length, type: 'SCALAR' });
  const a = acc.length - 3, [metallicFactor, roughnessFactor] = MATS[g.mat];
  mats.push({ name: nombre, pbrMetallicRoughness: { baseColorFactor: [...lineal(g.color), 1], metallicFactor, roughnessFactor } });
  prims.push({ attributes: { POSITION: a, NORMAL: a + 1 }, indices: a + 2, material: mats.length - 1 });
}
// 1 unidad = 10 cm, Y hacia arriba
const s = 0.01 / K;
const gltf = {
  asset: { version: '2.0', generator: 'trofeo/convertir.mjs' },
  extensionsUsed: ['KHR_mesh_quantization'], extensionsRequired: ['KHR_mesh_quantization'],
  scene: 0, scenes: [{ nodes: [0] }], nodes: [{ name: 'trofeo', mesh: 0, matrix: [s, 0, 0, 0, 0, 0, -s, 0, 0, s, 0, 0, 0, 0, 0, 1] }],
  meshes: [{ primitives: prims }], materials: mats, accessors: acc, bufferViews: vistas, buffers: [{ byteLength: off }],
};
let j = Buffer.from(JSON.stringify(gltf)); j = Buffer.concat([j, Buffer.alloc((4 - (j.length % 4)) % 4, 32)]);
const cab = (l, t) => { const b = Buffer.alloc(8); b.writeUInt32LE(l, 0); b.writeUInt32LE(t, 4); return b; };
const head = Buffer.alloc(12); head.writeUInt32LE(0x46546c67, 0); head.writeUInt32LE(2, 4); head.writeUInt32LE(28 + j.length + off, 8);
const glb = Buffer.concat([head, cab(j.length, 0x4e4f534a), j, cab(off, 0x004e4942), ...trozos]);
writeFileSync(OUT, glb);
console.log(`${antes} → ${despues} triángulos, ${Math.round(glb.length / 1024)} KB, ${prims.length} materiales`);
