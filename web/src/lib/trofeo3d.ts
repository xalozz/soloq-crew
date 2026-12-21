// Escena 3D del trofeo del Bingo. Va en su propio fichero (con three.js dentro) y solo se descarga al verlo.
import {
  CanvasTexture, DirectionalLight, Group, Mesh, MeshStandardMaterial, NeutralToneMapping, PerspectiveCamera, PlaneGeometry,
  PMREMGenerator, Scene, SRGBColorSpace, WebGLRenderer,
} from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';

const MODELO = new URL('../assets/trofeo-bingo.glb', import.meta.url).href;
const FOV = 26.6;
const ORO = '#f3c752';

/** Rótulo dorado pintado en un lienzo; la letra encoge hasta que cabe. Medidas en unidades del modelo (10 cm). */
function rotulo(lineas: { t: string; alto: number }[], ancho: number, alto: number, fondo?: string) {
  const px = 1000, c = document.createElement('canvas');
  c.width = Math.round(ancho * px); c.height = Math.round(alto * px);
  const g = c.getContext('2d')!;
  if (fondo) { g.fillStyle = fondo; g.fillRect(0, 0, c.width, c.height); }
  g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = fondo ? '#7a1d1d' : ORO;
  const total = lineas.reduce((s, l) => s + l.alto, 0);
  let y = (c.height - total * px) / 2;
  for (const l of lineas) {
    let f = l.alto * px * 0.8;
    const fuente = () => { g.font = `800 ${f}px Montserrat, "Segoe UI", system-ui, sans-serif`; };
    fuente();
    while (g.measureText(l.t).width > c.width * 0.92 && f > 10) { f *= 0.94; fuente(); }
    g.fillText(l.t, c.width / 2, y + (l.alto * px) / 2);
    y += l.alto * px;
  }
  const map = new CanvasTexture(c);
  map.colorSpace = SRGBColorSpace; map.anisotropy = 8;
  return new Mesh(new PlaneGeometry(ancho, alto), new MeshStandardMaterial({ map, transparent: !fondo, metalness: 0.55, roughness: 0.4 }));
}

export interface Grabado { nombre: string; detalle?: string }

/** Monta el trofeo en `caja` y devuelve cómo quitarlo. Falla (rechaza) si no hay WebGL. */
export async function montar(caja: HTMLElement, { nombre, detalle }: Grabado, vivo: () => boolean): Promise<() => void> {
  const gltf = await new GLTFLoader().loadAsync(MODELO);
  if (!vivo()) return () => {};
  const renderer = new WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' });
  renderer.toneMapping = NeutralToneMapping; // respeta el rojo y el verde del esmalte
  renderer.toneMappingExposure = 0.9;
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));

  const scene = new Scene();
  const pmrem = new PMREMGenerator(renderer);
  const sala = new RoomEnvironment();
  const env = pmrem.fromScene(sala, 0.03);
  scene.environment = env.texture;
  scene.environmentIntensity = 1.1;
  sala.dispose(); pmrem.dispose();
  const foco = new DirectionalLight('#fff1d0', 1.5);
  foco.position.set(3, 6, 5);
  scene.add(foco);

  const trofeo = new Group();
  trofeo.add(gltf.scene);
  // El nombre, al frente del zócalo y en grande en la placa de detrás de la peana
  const frente = rotulo([{ t: nombre, alto: 0.115 }], 1.2, 0.09);
  frente.position.set(0, 0.046, 0.712);
  const dorso = rotulo([{ t: nombre, alto: 0.15 }, ...(detalle ? [{ t: detalle, alto: 0.07 }] : [])], 0.96, 0.28, '#e6b43c');
  dorso.position.set(0, 0.31, -0.584); dorso.rotation.y = Math.PI;
  trofeo.add(frente, dorso);
  trofeo.position.y = -1.72;
  scene.add(trofeo);

  const camera = new PerspectiveCamera(FOV, 1, 0.1, 40);
  camera.position.set(1.9, 1.5, 8.2);
  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableZoom = false; controls.enablePan = false; controls.enableDamping = true;
  controls.minPolarAngle = 0.7; controls.maxPolarAngle = 1.62;
  controls.autoRotate = !matchMedia('(prefers-reduced-motion: reduce)').matches;
  controls.autoRotateSpeed = 2.4;
  // En el móvil, el dedo en vertical sigue moviendo la página; en horizontal gira el trofeo
  renderer.domElement.style.touchAction = 'pan-y';

  const mide = () => {
    const w = caja.clientWidth, h = caja.clientHeight;
    if (!w || !h) return;
    camera.aspect = w / h;
    // Que quepa entero también en huecos estrechos
    camera.fov = camera.aspect < 0.78 ? FOV * (0.78 / camera.aspect) : FOV;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
    controls.update(); renderer.render(scene, camera);
  };
  caja.append(renderer.domElement);
  const ro = new ResizeObserver(mide);
  ro.observe(caja);
  mide();

  // Solo pinta mientras se ve
  const io = new IntersectionObserver(([e]) => renderer.setAnimationLoop(e.isIntersecting ? () => { controls.update(); renderer.render(scene, camera); } : null));
  io.observe(caja);

  return () => {
    io.disconnect(); ro.disconnect(); renderer.setAnimationLoop(null); controls.dispose(); env.dispose();
    scene.traverse((o) => {
      if (!(o instanceof Mesh)) return;
      o.geometry.dispose();
      const m = o.material as MeshStandardMaterial;
      m.map?.dispose(); m.dispose();
    });
    renderer.dispose(); renderer.forceContextLoss(); renderer.domElement.remove();
  };
}
