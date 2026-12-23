// Mundo 3D del tráiler: cordillera de noche, pueblo iluminado y ocho losas de hielo con el emblema de cada uno.
// Todo depende solo de t (segundos), para poder renderizar fotograma a fotograma.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { Reflector } from 'three/addons/objects/Reflector.js';

const V3 = (x, y, z) => new THREE.Vector3(x, y, z), cl = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), L = (t, a, b) => cl((t - a) / (b - a)), mix = (a, b, k) => a + (b - a) * k;
const suave = (x) => x * x * x * (x * (x * 6 - 15) + 10), H1 = (i, s) => { const x = Math.sin(i * 127.1 + s * 311.7) * 43758.5; return x - Math.floor(x); };
export const LOSAS = [['xPeris', 'emerald'], ['FesAo 11', 'platinum'], ['xALOzZ', 'emerald'], ['ArNOOBal', 'diamond'], ['Teyeno tuniña', 'master'], ['xPATQ', 'emerald'], ['El Desgracias v2', 'platinum'], ['MoReGankFr3man', 'platinum']];
const PX = (i) => (i - 3.5) * 7, PZ = (i) => -0.012 * PX(i) ** 2 + 3, PUEBLO = [175, 45], LADO = 1200, N = 1024;

// ---- Relieve
const P = new Uint8Array(512); { const p = [...Array(256).keys()]; for (let i = 255; i > 0; i--) { const j = Math.floor(H1(i, 5) * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } for (let i = 0; i < 512; i++) P[i] = p[i & 255]; }
const GR = (h, x, y) => { const u = h & 1 ? x : -x, v = h & 2 ? y : -y; return h & 4 ? u + v * 0.41 : v + u * 0.41; };
const ruido = (x, y) => { const X = Math.floor(x), Y = Math.floor(y), a = x - X, b = y - Y, u = a * a * a * (a * (a * 6 - 15) + 10), v = b * b * b * (b * (b * 6 - 15) + 10), i = X & 255, j = Y & 255; return mix(mix(GR(P[P[i] + j], a, b), GR(P[P[i + 1] + j], a - 1, b), u), mix(GR(P[P[i] + j + 1], a, b - 1), GR(P[P[i + 1] + j + 1], a - 1, b - 1), u), v); };
const cresta = (x, y, o) => { let s = 0, a = 0.5, f = 1, w = 1; for (let i = 0; i < o; i++) { let n = 1 - Math.abs(ruido(x * f, y * f) * 1.25); n *= n * w; w = cl(n * 1.9); s += n * a; a *= 0.5; f *= 2.03; } return s; };
const sm = (a, b, x) => { const k = L(x, a, b); return k * k * (3 - 2 * k); };
export function altura(x, z) {
  const r = Math.hypot(x, z), rp = Math.hypot(x - PUEBLO[0], z - PUEBLO[1]), m = cresta(x * 0.0062 + 3.1, z * 0.0062 + 7.7, 7);
  let h = (m * 118 - 34) * sm(40, 190, r) * mix(1, 0.75, sm(200, 500, z));
  const d = Math.hypot(x * 0.92, z + 330), cono = Math.max(0, 1 - d / 285); h = Math.max(h * (1 - cono * 0.8), 0) + 250 * Math.pow(cono, 1.42) * (0.62 + 0.62 * cresta(x * 0.011 + 9, z * 0.011 + 2, 6));
  h += (ruido(x * 0.05, z * 0.05) + 0.5) * 2.4 * sm(33, 62, r); h = mix(h, 9 + ruido(x * 0.06, z * 0.06) * 2.5, 1 - sm(26, 74, rp)); return h - 0.5 * (1 - sm(30, 44, r));
}

let R, S, C, K, comp, bloom, final, U, losas = [], fuegos = [], luces = [], agua, ventanas, arbol, nieve, llamas, cohetes, senda, andan = [], linea = [], luna, nubes, joya, caida, rayos, acum, actx;
const T0 = { value: 0 };

const COMUN = /* glsl */`
uniform float uT; uniform vec3 uLuna; uniform float uAurora; uniform float uLunaI;
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=p*2.03+vec2(13.1,7.7);a*=.5;}return s;}
vec3 aurora(vec3 d){ if(d.y<.02) return vec3(0); vec3 c=vec3(0); float jj=h21(gl_FragCoord.xy+fract(uT*7.)*61.); for(int i=0;i<40;i++){ float f=(float(i)+jj)/40.; vec2 p=d.xz/(d.y+.16)*(.55+f*.42); float w=fbm(p*1.1+vec2(uT*.025,uT*.011)); float b=smoothstep(.045,.0,abs(w-.5+.12*sin(p.x*1.3+uT*.09)))*(.45+.55*vn(p*vec2(9.,2.)+uT*.12)); c+=b*mix(vec3(.10,1.,.62),mix(vec3(.18,.55,1.),vec3(.75,.25,1.),smoothstep(.45,1.,f)),smoothstep(.0,.6,f))*(1.-f)*.072; } return c*smoothstep(.02,.22,d.y)*uAurora; }
vec3 cielo(vec3 d,float estrellas){ float y=max(d.y,0.); vec3 c=mix(vec3(.050,.082,.150),vec3(.006,.012,.032),pow(y,.45)); float l=max(dot(d,uLuna),0.); c+=uLunaI*(vec3(.32,.42,.60)*pow(l,9.)*.18+vec3(.75,.85,1.)*pow(l,160.)*.4+vec3(1.,.98,.93)*smoothstep(.99955,.9997,l)*5.*estrellas);
 if(estrellas>.5){ vec2 q=d.xz/(1.+d.y)*210.; vec2 g=floor(q); float r=h21(g); vec2 o=fract(q)-.5-(vec2(h21(g+3.),h21(g+7.))-.5)*.7; c+=step(.965,r)*smoothstep(.16,.0,length(o))*(.5+.5*sin(uT*(1.+r*3.)+r*90.))*vec3(.85,.92,1.)*smoothstep(.0,.25,y)*1.3*pow(fract(r*91.7),3.); }
 return c+aurora(d); }`;

function terreno(tex) {
  const g = new THREE.PlaneGeometry(LADO, LADO, 1000, 1000).rotateX(-Math.PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) p.setY(i, altura(p.getX(i), p.getZ(i)));
  return new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: U, vertexShader: 'varying vec3 w; void main(){ w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.); }',
    fragmentShader: COMUN + /* glsl */`varying vec3 w; uniform sampler2D uH; uniform vec4 uF[8]; uniform vec4 uPu; uniform float uSenda;
    float alt(vec2 p){return texture2D(uH,p/${LADO}.+.5).r;}
    void main(){ vec2 p=w.xz; float e=1.4,dist=length(w-cameraPosition); vec3 n=normalize(vec3(alt(p-vec2(e,0))-alt(p+vec2(e,0)),2.*e,alt(p-vec2(0,e))-alt(p+vec2(0,e))));
      float cerca=smoothstep(260.,10.,dist); vec2 q=p*.55; float d0=fbm(q),dx=fbm(q+vec2(.09,0))-d0,dy=fbm(q+vec2(0,.09))-d0; vec2 q2=p*3.1; float e0=vn(q2),ex=vn(q2+vec2(.12,0))-e0,ey=vn(q2+vec2(0,.12))-e0;
      vec3 nd=normalize(n+vec3(-dx,0,-dy)*mix(1.2,4.2,cerca)+vec3(-ex,0,-ey)*1.1*smoothstep(60.,4.,dist));
      float roca=smoothstep(.70,.52,n.y+ (fbm(p*.13)-.5)*.34); vec3 alb=mix(vec3(.80,.87,.97),vec3(.075,.085,.105)*(.6+fbm(p*.9)),roca);
      float so=1.; vec3 r=w+n*1.2; float k=1.5; for(int i=0;i<34;i++){ r+=uLuna*k; k*=1.11; float dd=r.y-alt(r.xz); if(dd<0.){so=0.;break;} so=min(so,.35+dd*5./(k*3.)); } so=clamp(so,0.,1.);
      float nl=max(dot(nd,uLuna),0.); vec3 vv=normalize(cameraPosition-w),hh=normalize(vv+uLuna);
      vec3 c=alb*(vec3(.62,.76,1.)*uLunaI*1.25*nl*so+vec3(.045,.075,.135)*(.55+.45*nd.y)*(1.-.4*roca)+vec3(.05,.42,.30)*uAurora*.13*max(nd.y,0.));
      c+=(1.-roca)*so*uLunaI*vec3(.8,.9,1.)*pow(max(dot(nd,hh),0.),26.)*.28;
      vec2 gl=floor(p*9.); float ch=h21(gl); c+=(1.-roca)*so*uLunaI*step(.992,ch)*pow(max(sin(ch*900.+dot(vv,vec3(60.,40.,50.))),0.),14.)*smoothstep(55.,4.,dist)*vec3(1.4,1.7,2.2);
      for(int i=0;i<8;i++){ vec3 l=uF[i].xyz-w; float dl=dot(l,l); c+=alb*uF[i].w*vec3(1.,.42,.12)*max(dot(nd,normalize(l)),0.)*26./(6.+dl*1.2); }
      { vec3 l=uPu.xyz-w; float dl=dot(l,l); c+=alb*uPu.w*vec3(1.,.55,.20)*(.35+.65*max(dot(nd,normalize(l)),0.))*230./(160.+dl); }
      vec3 dir=normalize(w-cameraPosition); float f=1.-exp(-pow(dist*.00205,1.35)); f=max(f,(1.-exp(-dist*.009))*.5*smoothstep(26.,0.,w.y)); vec3 fc=cielo(normalize(vec3(dir.x,max(dir.y,.015),dir.z)),0.)*.95+vec3(.008,.013,.022); c=mix(c,fc,clamp(f,0.,1.));
      gl_FragColor=vec4(c,1.); }` }));
}

const texto = (s, px = 90, col = '#dff1ff') => { const c = document.createElement('canvas'); c.width = 1024; c.height = 160; const g = c.getContext('2d'); g.font = `600 ${px}px Cinzel`; while (g.measureText(s).width > 980) g.font = `600 ${--px}px Cinzel`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = col; g.fillText(s, 512, 84); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; };
const brillo = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d'), q = g.createRadialGradient(64, 64, 0, 64, 64, 64); q.addColorStop(0, '#fff'); q.addColorStop(.25, '#ffffff90'); q.addColorStop(1, '#fff0'); g.fillStyle = q; g.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();

function losa(i, tex) {
  const g = new THREE.CylinderGeometry(1.55, 1.95, 7.4, 6, 9, false), p = g.attributes.position;
  for (let k = 0; k < p.count; k++) { const x = p.getX(k), y = p.getY(k), z = p.getZ(k), q = Math.round((y + 3.7) * 10) + i * 71, a = Math.atan2(z, x), c = Math.round(a * 3); const j = 1 + (H1(q + c * 13, 3) - .5) * .13; p.setXYZ(k, x * j, y + (y > 3.6 ? (H1(c + i * 9, 8) - .3) * 1.5 : 0), z * j * .62); }
  const geo = g.toNonIndexed(); geo.computeVertexNormals();
  const gr = new THREE.Group(); gr.position.set(PX(i), 3.35, PZ(i)); gr.rotation.set((H1(i, 21) - .5) * .06, -PX(i) * .012 + (H1(i, 22) - .5) * .12, (H1(i, 23) - .5) * .07);
  const m = new THREE.MeshPhysicalMaterial({ color: 0xb9dcf5, roughness: .13, metalness: 0, transmission: .93, thickness: 1.5, ior: 1.24, attenuationColor: new THREE.Color(0x86bede), attenuationDistance: 5.5, specularIntensity: 1, envMapIntensity: 1.5, clearcoat: .6, clearcoatRoughness: .25 });
  m.onBeforeCompile = (s) => { s.uniforms.uG = m.userData.g; s.vertexShader = s.vertexShader.replace('void main() {', 'varying vec3 vo; void main() { vo=position;'); s.fragmentShader = s.fragmentShader.replace('void main() {', `varying vec3 vo; uniform float uG;
    float hh(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float vv(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hh(i),hh(i+vec2(1,0)),f.x),mix(hh(i+vec2(0,1)),hh(i+vec2(1,1)),f.x),f.y);}
    float vor(vec2 p){vec2 i=floor(p),f=fract(p);float a=9.,b=9.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y);float d=length(g+vec2(hh(i+g),hh(i+g+19.))-f);if(d<a){b=a;a=d;}else if(d<b)b=d;}return b-a;}
    void main() {`).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n float esc=smoothstep(.42,.75,vv(vo.xy*2.3+vo.z*3.)*.6+vv(vo.xy*9.)*.4+max(0.,vo.y-2.4)*.16+max(0.,-vo.y-2.6)*.22); roughnessFactor=mix(roughnessFactor,.75,esc);').replace('#include <color_fragment>', '#include <color_fragment>\n').replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
    { vec2 q=vo.xy*vec2(.95,.8)+(vec2(vv(vo.xy*3.),vv(vo.xy*3.+9.))-.5)*.35; float g=vor(q),alc=uG*7.5-length(vo.xy*vec2(1.,.8)); float gr=smoothstep(.055,.0,g)*smoothstep(0.,.9,alc)+smoothstep(.02,.0,vor(q*2.7))*smoothstep(1.2,2.6,alc)*.7; totalEmissiveRadiance+=vec3(.35,.75,1.)*gr*(uG*2.6+uG*uG*3.); totalEmissiveRadiance+=vec3(.55,.68,.8)*.022*smoothstep(.45,.8,vv(vo.xy*2.3+vo.z*3.)); }`); };
  m.userData.g = { value: 0 };
  const h = new THREE.Mesh(geo, m); gr.add(h);
  const im = tex.image, an = 2.35, em = new THREE.Mesh(new THREE.PlaneGeometry(an, an * im.height / im.width), new THREE.MeshBasicMaterial({ map: tex, transparent: true, side: THREE.DoubleSide, depthWrite: false })); em.position.set(0, .55, 0); em.renderOrder = -1; em.material.transparent = false; em.material.alphaTest = .28; gr.add(em);
  const ha = new THREE.Sprite(new THREE.SpriteMaterial({ map: brillo, blending: THREE.AdditiveBlending, depthWrite: false, color: { emerald: 0x2fe08a, platinum: 0x35d6cf, diamond: 0x5a8bff, master: 0xb757ff }[LOSAS[i][1]] })); ha.scale.set(6, 6, 1); ha.position.set(0, .5, -1.2); gr.add(ha);
  const fr = new THREE.Mesh(em.geometry, new THREE.MeshBasicMaterial({ map: tex, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); fr.position.set(0, .55, 1.12); fr.renderOrder = 3; gr.add(fr);
  const no = new THREE.Mesh(new THREE.PlaneGeometry(4.3, .67), new THREE.MeshBasicMaterial({ map: texto(LOSAS[i][0]), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false })); no.position.set(0, -1.75, 1.34); { const g2 = document.createElement('canvas').getContext('2d'); g2.font = '600 90px Cinzel'; no.userData.w = Math.min(980, g2.measureText(LOSAS[i][0]).width) / 1024 * 4.3 / 2 + .06; } gr.add(no); S.add(gr);
  return { gr, m, em, ha, no, fr };
}

const puntos = (n, vs, fs, u, at = {}) => { const g = new THREE.BufferGeometry(), a = new Float32Array(n * 4); for (let i = 0; i < n; i++) for (let k = 0; k < 4; k++) a[i * 4 + k] = H1(i, 40 + k * 7); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); g.setAttribute('a', new THREE.BufferAttribute(a, 4)); for (const k in at) g.setAttribute(k, at[k]); const m = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: { uT: T0, uPx: { value: 1080 }, ...u }, vertexShader: 'attribute vec4 a; uniform float uT,uPx; varying float o; varying vec3 col;' + vs, fragmentShader: 'varying float o; varying vec3 col; void main(){ float d=length(gl_PointCoord-.5); ' + fs + ' }', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending })); m.frustumCulled = false; return m; };

export async function crea(lienzo, lp) {
  R = new THREE.WebGLRenderer({ canvas: lienzo, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); R.setPixelRatio(1); R.setSize(1920, 1080, false); R.toneMapping = THREE.ACESFilmicToneMapping; R.toneMappingExposure = 1.25;
  S = new THREE.Scene(); C = new THREE.PerspectiveCamera(38, 1920 / 1080, .1, 2600);
  const h = new Float32Array(N * N); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) h[j * N + i] = altura(((i + .5) / N - .5) * LADO, ((j + .5) / N - .5) * LADO);
  const th = new THREE.DataTexture(h, N, N, THREE.RedFormat, THREE.FloatType); th.minFilter = th.magFilter = THREE.LinearFilter; th.needsUpdate = true;
  U = { uT: T0, uLuna: { value: V3(.52, .40, -.76).normalize() }, uLunaI: { value: 1 }, uAurora: { value: 0 }, uH: { value: th }, uF: { value: LOSAS.map((_, i) => new THREE.Vector4(PX(i), 1.6, PZ(i) + 4.6, 0)) }, uPu: { value: new THREE.Vector4(PUEBLO[0], 24, PUEBLO[1], 0) }, uSenda: { value: 0 } };
  S.add(terreno(th));
  const ci = new THREE.Mesh(new THREE.SphereGeometry(2000, 48, 32), new THREE.ShaderMaterial({ uniforms: U, side: THREE.BackSide, depthWrite: false, vertexShader: 'varying vec3 d; void main(){ d=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: COMUN + 'varying vec3 d; void main(){ gl_FragColor=vec4(cielo(normalize(d),1.),1.); }' })); S.add(ci);
  { const s2 = new THREE.Scene(); s2.add(ci.clone()); U.uAurora.value = .25; const pm = new THREE.PMREMGenerator(R); S.environment = pm.fromScene(s2, 0, .1, 2500).texture; S.environmentIntensity = 1.3; U.uAurora.value = 0; }
  const lu = luna = new THREE.DirectionalLight(0xbcd4ff, 2.6); lu.position.copy(U.uLuna.value).multiplyScalar(60); S.add(lu); S.add(new THREE.HemisphereLight(0x33507f, 0x0a1220, .7));
  // lago helado que refleja
  agua = new Reflector(new THREE.CircleGeometry(41, 96), { textureWidth: 1920, textureHeight: 1080, clipBias: .002, multisample: 4, shader: { name: 'hielo', uniforms: { color: { value: null }, tDiffuse: { value: null }, textureMatrix: { value: null }, uT: T0 }, vertexShader: 'uniform mat4 textureMatrix; varying vec4 vU; varying vec3 w; void main(){ vU=textureMatrix*vec4(position,1.); w=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `uniform sampler2D tDiffuse; varying vec4 vU; varying vec3 w; float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);} float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);} float fb(vec2 p){return vn(p)*.5+vn(p*2.1+3.)*.3+vn(p*4.7+9.)*.2;}
      float grieta(vec2 p){ p+=(vec2(fb(p*.7),fb(p*.7+5.))-.5)*2.2; float a=abs(fb(p*.33)-.5),b=abs(fb(p*.8+20.)-.5); return smoothstep(.010,.0,a)+.5*smoothstep(.008,.0,b); }
      void main(){ vec2 p=w.xz; vec2 o=(vec2(fb(p*1.7),fb(p*1.7+31.))-.5)*.05; vec4 u=vU; u.xy+=o*u.w; vec3 v=normalize(cameraPosition-w); float fr=mix(.30,1.,pow(1.-max(v.y,0.),4.)); vec3 s=vec3(0); for(int i=-2;i<=2;i++) s+=texture2D(tDiffuse,u.xy/u.w+vec2(0,float(i)*.0035)).rgb*.2;
      float ni=smoothstep(.50,.78,fb(p*.16+4.)*.72+fb(p*1.3)*.28)*.85+smoothstep(33.,40.5,length(p)); vec3 c=vec3(.010,.022,.040)+s*fr*.85; c+=grieta(p)*vec3(.10,.17,.25)*.55; c=mix(c,vec3(.13,.19,.30)+s*.12,clamp(ni,0.,1.)*.8); gl_FragColor=vec4(c,1.); }` } });
  agua.rotation.x = -Math.PI / 2; agua.position.y = .02; S.add(agua);
  const ld = new THREE.TextureLoader(), te = {}; for (const r of ['emerald', 'platinum', 'diamond', 'master', 'iron']) { te[r] = await ld.loadAsync(`img/${r}.png`); te[r].colorSpace = THREE.SRGBColorSpace; te[r].anisotropy = 8; }
  losas = LOSAS.map((l, i) => losa(i, te[l[1]]));
  // braseros con fuego
  const pie = new THREE.LatheGeometry([[0, 0], [.42, 0], [.34, .1], [.1, .2], [.08, .85], [.2, .95], [.52, 1.12], [.62, 1.35], [.55, 1.35], [.4, 1.16], [0, 1.1]].map((q) => new THREE.Vector2(...q)), 28), hm = new THREE.MeshStandardMaterial({ color: 0x1b1d22, roughness: .5, metalness: .85 });
  LOSAS.forEach((_, i) => { const b = new THREE.Mesh(pie, hm); b.position.set(PX(i), 0, PZ(i) + 4.6); S.add(b); const l = new THREE.PointLight(0xff7a2a, 0, 26, 1.7); l.position.set(PX(i), 2.1, PZ(i) + 4.6); S.add(l); fuegos.push({ l, i }); });
  const nf = 8 * 150, fi = new Float32Array(nf); for (let i = 0; i < nf; i++) fi[i] = i % 8;
  llamas = puntos(nf, `attribute float fi; uniform float uI[8]; uniform vec3 uP[8]; void main(){ int k=int(fi+.5); float I=uI[k]; float v=.55+a.x*.7,f=fract(uT*v+a.y); vec3 p=uP[k]; float r=.40*(1.-f*.85)*sqrt(a.z); float an=a.w*6.283+uT*1.3; p+=vec3(cos(an)*r+sin(uT*6.+a.y*20.)*.07*f,1.22+f*(1.15+a.x*.85)*mix(.4,1.,I),sin(an)*r); bool chispa=a.z>.93; if(chispa){ float g=fract(uT*.33+a.y); p=uP[k]+vec3(sin(uT*2.+a.x*30.)*.5*g+(a.x-.5)*1.4*g,1.3+g*5.5,cos(uT*1.7+a.w*30.)*.5*g); f=g; } o=I*(chispa?(1.-f)*1.6:(1.-f)*smoothstep(0.,.12,f)*.34); col=chispa?vec3(1.,.5,.14)*3.:mix(vec3(1.,.72,.28),vec3(1.,.20,.03),f)*1.5; vec4 m=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*m; gl_PointSize=uPx*(chispa?.035:mix(.95,.42,f))/-m.z; }`, 'if(d>.5||o<=0.) discard; gl_FragColor=vec4(col*o*pow(1.-d*2.,1.6),1.);', { uI: { value: new Float32Array(8) }, uP: { value: LOSAS.map((_, i) => V3(PX(i), 0, PZ(i) + 4.6)) } }, { fi: new THREE.BufferAttribute(fi, 1) }); S.add(llamas);
  // pueblo: casas, ventanas que se encienden y un árbol en la plaza
  const Y = (x, z) => altura(x, z), casas = [], tj = new THREE.MeshStandardMaterial({ color: 0xb9cbe2, roughness: .9 }), pa = new THREE.MeshStandardMaterial({ color: 0x2a2126, roughness: .95 }), vt = [];
  for (let i = 0, k = 0; k < 74 && i < 600; i++) { const a = H1(i, 61) * 6.283, r = 9 + Math.sqrt(H1(i, 62)) * 34, x = PUEBLO[0] + Math.cos(a) * r, z = PUEBLO[1] + Math.sin(a) * r; if (casas.some((c) => Math.hypot(c[0] - x, c[1] - z) < 5.6)) continue; casas.push([x, z]); const w = 2.6 + H1(i, 63) * 1.8, d = 2.8 + H1(i, 64) * 2, h = 2.1 + H1(i, 65) * 1.6, g = new THREE.Group(), ro = Math.round(H1(i, 66) * 4) * .4 + a; g.position.set(x, Y(x, z) - .3, z); g.rotation.y = ro;
    const c = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), pa); c.position.y = h / 2; g.add(c); const t = new THREE.Mesh(new THREE.CylinderGeometry(.01, w * .78, w * .62, 4, 1), tj); t.scale.z = d / w * 1.05; t.rotation.y = Math.PI / 4; const tt = new THREE.Group(); tt.add(t); t.position.y = h + w * .3; g.add(tt); S.add(g);
    for (const [s, ax] of [[1, 0], [-1, 0], [1, 1], [-1, 1]]) for (let q = 0; q < 2; q++) { if (H1(i * 9 + q, 67 + s + ax * 3) < .3) continue; const f = (q - .5) * (ax ? d : w) * .5, l = V3(ax ? s * (w / 2 + .03) : f, h * .5, ax ? f : s * (d / 2 + .03)).applyAxisAngle(V3(0, 1, 0), ro).add(g.position); vt.push([l, ro + (ax ? s * Math.PI / 2 : s > 0 ? 0 : Math.PI), H1(vt.length, 70)]); } k++; }
  ventanas = new THREE.InstancedMesh(new THREE.PlaneGeometry(.62, .8), new THREE.MeshBasicMaterial({ color: 0xffffff }), vt.length); ventanas.userData = vt; const o3 = new THREE.Object3D(); vt.forEach(([p, r], i) => { o3.position.copy(p); o3.rotation.set(0, r, 0); o3.updateMatrix(); ventanas.setMatrixAt(i, o3.matrix); ventanas.setColorAt(i, new THREE.Color(0)); }); S.add(ventanas);
  arbol = new THREE.Group(); arbol.position.set(PUEBLO[0], Y(...PUEBLO) - .2, PUEBLO[1]); for (let i = 0; i < 6; i++) { const c = new THREE.Mesh(new THREE.ConeGeometry(2.9 - i * .42, 2.5, 18), new THREE.MeshStandardMaterial({ color: 0x0f2a1c, roughness: 1 })); c.position.y = 1.6 + i * 1.25; arbol.add(c); }
  const lucA = puntos(420, `uniform vec3 uO; uniform float uE; void main(){ float h=a.x; float r=(1.-h)*2.75+.12,an=a.y*6.283; vec3 p=uO+vec3(cos(an)*r,.7+h*8.4,sin(an)*r); o=step(h,uE*1.05)*(.45+.55*sin(uT*3.+a.z*40.)); col=a.w<.45?vec3(1.,.62,.2):a.w<.65?vec3(1.,.16,.1):a.w<.85?vec3(.2,.55,1.):vec3(.25,1.,.4); vec4 m=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*m; gl_PointSize=uPx*.42/-m.z; }`, 'if(d>.5||o<=0.) discard; gl_FragColor=vec4(col*3.2*o*pow(1.-d*2.,2.2),1.);', { uO: { value: arbol.position.clone() }, uE: { value: 0 } }); arbol.userData.l = lucA; const es = new THREE.Sprite(new THREE.SpriteMaterial({ map: brillo, color: 0xffd890, blending: THREE.AdditiveBlending, depthWrite: false })); es.position.y = 10; es.scale.set(3.4, 3.4, 1); arbol.add(es); arbol.userData.e = es; S.add(arbol, lucA);
  // fuegos artificiales sobre el pueblo
  cohetes = puntos(14 * 170, `uniform float uC; void main(){ float id=floor(a.x*13.999); float ini=uC+id*.42+fract(id*.377)*.5,v=uT-ini; float s=fract(sin(id*91.7)*4375.5),s2=fract(sin(id*47.3)*951.3); vec3 c=vec3(${PUEBLO[0]}.+(s-.5)*70.,58.+s2*30.,${PUEBLO[1]}.+(s2-.5)*60.); float th=a.y*6.283,ph=acos(2.*a.z-1.); vec3 d=vec3(sin(ph)*cos(th),cos(ph),sin(ph)*sin(th)); float e=max(v-.9,0.); vec3 p; if(v<.9){ p=vec3(c.x,mix(12.,c.y,1.-pow(1.-clamp(v/.9,0.,1.),2.)),c.z)-vec3(0,a.w*3.,0); o=step(0.,v)*step(a.y,.12)*.9; } else { p=c+d*(13.+s*7.)*(1.-exp(-e*2.4))*(.86+.14*a.w)-vec3(0,2.4*e*e,0); o=exp(-e*1.5)*step(e,3.)*(1.-.5*step(1.,e)*step(.5,fract(uT*9.+a.w*7.))); } col=(s<.3?vec3(1.,.45,.15):s<.55?vec3(.3,.6,1.):s<.8?vec3(1.,.8,.4):vec3(1.,.25,.4))*2.4; vec4 m=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*m; gl_PointSize=max(2.,uPx*.75/-m.z); }`, 'if(d>.5||o<=0.01) discard; gl_FragColor=vec4(col*o*pow(1.-d*2.,1.3),1.);', { uC: { value: 1e6 } }); S.add(cohetes);
  // nieve alrededor de la cámara
  nieve = puntos(16000, `uniform vec3 uCa; uniform float uDen; uniform vec3 uVi; void main(){ vec3 b=vec3(60.,34.,60.)*(a.w<.35?.28:1.); vec3 p=(a.xyz-.5)*b; p+=vec3(uT*uVi.x+sin(uT*.8+a.w*40.)*.5,-uT*(1.1+a.w*1.4),uT*uVi.z+cos(uT*.7+a.x*40.)*.5); p=mod(p-uCa+b*.5,b)-b*.5+uCa; vec4 m=viewMatrix*vec4(p,1.); float z=-m.z; o=step(a.w*.97,uDen)*smoothstep(.35,1.6,z)*smoothstep(30.,14.,z)*(a.w<.35?.8:.62); col=vec3(.62,.76,1.)*.62; gl_Position=projectionMatrix*m; gl_PointSize=clamp(uPx*(.030+a.x*.035)/z,1.2,34.); }`, 'if(d>.5||o<=0.) discard; gl_FragColor=vec4(col*o*smoothstep(.5,.12,d),1.);', { uCa: { value: V3(0, 0, 0) }, uDen: { value: 1 }, uVi: { value: V3(1.6, 0, .7) } }); S.add(nieve);
  // la subida: senda de luz hasta la cumbre y ocho antorchas al pie
  const cur = []; for (let i = 0; i <= 260; i++) { const k = i / 260, z = mix(-82, -322, k), x = Math.sin(k * 15) * mix(34, 5, k) * (1 - k * .3); cur.push(V3(x, altura(x, z) + 1.1, z)); }
  senda = new THREE.CatmullRomCurve3(cur); const np = 1500, k = new Float32Array(np), ps = new Float32Array(np * 3); for (let i = 0; i < np; i++) { const q = senda.getPointAt(i / (np - 1)); k[i] = i / np; ps.set([q.x, q.y, q.z], i * 3); }
  const se = puntos(np, 'attribute float k; attribute vec3 q; uniform float uS; void main(){ vec3 p=q+(a.xyz-.5)*vec3(1.4,.9,1.4); o=smoothstep(uS,uS-.02,k)*(.35+.65*exp(-(uS-k)*7.))*(.7+.3*sin(uT*4.+a.w*30.)); col=mix(vec3(1.,.62,.25),vec3(.55,.85,1.),k)*2.; vec4 m=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*m; gl_PointSize=max(2.2,uPx*1.7/-m.z); }', 'if(d>.5||o<=0.) discard; gl_FragColor=vec4(col*o*pow(1.-d*2.,2.),1.);', { uS: { value: -1 } }, { k: new THREE.BufferAttribute(k, 1), q: new THREE.BufferAttribute(ps, 3) }); senda.p = se; S.add(se);
  LOSAS.forEach((_, i) => { const a = new THREE.Sprite(new THREE.SpriteMaterial({ map: brillo, color: 0xff9a45, blending: THREE.AdditiveBlending, depthWrite: false })), e = new THREE.Sprite(new THREE.SpriteMaterial({ map: te.iron, transparent: true, depthWrite: false })); S.add(a, e); andan.push([a, e]); });
  // la season de Nacho: su curva de LP real, primero hacia el cielo y luego en picado
  if (lp) {
    const tubo = (d, n, xz, alto, col, suelo = 0) => { const mn = Math.min(...d), mx = Math.max(...d), q = [], s = []; for (let i = 0; i <= n; i++) { const k = i / n, a = k * (d.length - 1), j = Math.min(d.length - 2, Math.floor(a)), h = (mix(d[j], d[j + 1], a - j) - mn) / (mx - mn), [x, z] = xz(k); q.push(V3(x, 1.2 + Math.pow(h, 1.12) * alto * (1 - suelo * suave(L(k, .8, 1))), z)); }
      const alisa = (an, de) => { const o = []; for (let i = 0; i <= n; i++) { const v = V3(0, 0, 0); let w = 0; for (let j = -an; j <= an; j++) { const e = i + j < 0 ? 0 : i + j > n ? n : i + j, g = Math.exp(-j * j / de); v.addScaledVector(q[e], g); w += g; } o.push(v.divideScalar(w)); } o[0].copy(q[0]); o[n].copy(q[n]); return new THREE.CatmullRomCurve3(o, false, 'centripetal'); }, su = alisa(3, 5), ba = alisa(Math.round(n * .3), (n * .13) ** 2 * 2);
      const cu = new THREE.CatmullRomCurve3(q, false, 'centripetal'), u = { uK: { value: 0 }, uC: { value: new THREE.Color(...col) }, uT: T0, uO: { value: 1 } }, m = new THREE.Mesh(new THREE.TubeGeometry(cu, 1400, .85, 8), new THREE.ShaderMaterial({ uniforms: u, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'uniform float uK,uT,uO; uniform vec3 uC; varying vec2 v; void main(){ if(v.x>uK) discard; float e=exp(-(uK-v.x)*26.); gl_FragColor=vec4((uC*(1.1+.35*sin(v.x*260.-uT*14.))+vec3(1.4)*e)*uO,1.); }' })); m.frustumCulled = false; S.add(m); const c = new THREE.Sprite(new THREE.SpriteMaterial({ map: brillo, blending: THREE.AdditiveBlending, depthWrite: false })); S.add(c); const le = cu.getLengths(600), arco = (k) => { const a = cl(k) * 600, i = Math.min(599, Math.floor(a)); return mix(le[i], le[i + 1], a - i) / le[600]; }; return { cu, su, ba, arco, u, m, c, col }; };
    linea = [tubo(lp[0], 64, (k) => [mix(PX(3), 40, k) - Math.sin(k * 3.14) * 46, mix(7, -150, k)], 268, [.35, 1.0, 2.2]), tubo(lp[1], 90, (k) => [mix(40, 0, k) - Math.sin(k * 3.14) * 40, mix(-150, 17, k ** 1.2)], 268, [2.4, .34, .16], 1)];
    joya = new THREE.Group(); const td = te.diamond.image, al = td.height / td.width; for (let i = 0; i < 16; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(64, 64 * al), new THREE.MeshBasicMaterial({ map: te.diamond, transparent: true, alphaTest: .3, side: THREE.DoubleSide, fog: false })); m.position.z = i * .42; m.material.color.setScalar(i === 15 ? 1.7 : .3); joya.add(m); } joya.position.copy(linea[0].cu.getPointAt(1)).add(V3(0, 34, -26)); S.add(joya);
    rayos = new THREE.Mesh(new THREE.PlaneGeometry(330, 330), new THREE.ShaderMaterial({ uniforms: { uT: T0, uO: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 v; void main(){ v=uv-.5; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'uniform float uT,uO; varying vec2 v; void main(){ float d=length(v)*2.,a=atan(v.y,v.x); float r=pow(.5+.5*sin(a*11.+uT*.5)*sin(a*7.-uT*.37+1.),1.5); float o=pow(max(1.-d,0.),2.)*(.35+1.3*r*smoothstep(.05,.4,d)); gl_FragColor=vec4(vec3(.22,.48,1.25)*o*uO,1.); }' })); rayos.position.copy(joya.position).add(V3(0, 0, -5)); S.add(rayos);
    nubes = puntos(620, 'uniform vec3 uC1; void main(){ float r=sqrt(a.x)*330.,g=a.y*6.283; vec3 p=vec3(20.+cos(g)*r,212.+(a.z-.5)*20.+sin(g*3.+r*.03)*7.,-150.+sin(g)*r); p.x+=sin(uT*.05+a.w*9.)*8.; vec4 m=viewMatrix*vec4(p,1.); float z=-m.z; o=smoothstep(8.,60.,z)*(.5+.5*a.w)*.085; float l=exp(-distance(p,uC1)*.013); col=vec3(.20,.29,.46)*(.6+a.z*.9)+vec3(.35,.7,1.6)*l*.7; gl_Position=projectionMatrix*m; gl_PointSize=min(1000.,uPx*(46.+a.w*46.)*1.35/z); }', 'float n=smoothstep(.5,.05,d); if(o<=0.) discard; gl_FragColor=vec4(col,o*n);', { uC1: { value: joya.position.clone() } }); nubes.material.blending = THREE.NormalBlending; S.add(nubes);
    const i2 = te.platinum.image; caida = new THREE.Group(); for (let i = 0; i < 12; i++) { const m = new THREE.Mesh(new THREE.PlaneGeometry(5.2, 5.2 * i2.height / i2.width), new THREE.MeshBasicMaterial({ map: te.platinum, transparent: true, alphaTest: .3, side: THREE.DoubleSide })); m.position.z = i * .03; m.material.color.setScalar(i === 11 ? .95 : .2); caida.add(m); } caida.position.set(0, 1.75, 17); caida.rotation.set(-.16, .28, -.13); S.add(caida);
  }
  const rt = new THREE.WebGLRenderTarget(1920, 1080, { type: THREE.HalfFloatType, samples: 4 }); comp = new EffectComposer(R, rt); comp.addPass(new RenderPass(S, C)); bloom = new UnrealBloomPass(new THREE.Vector2(1920, 1080), .62, .72, .82); comp.addPass(bloom);
  // destello anamórfico y aberración en los bordes
  final = new ShaderPass({ uniforms: { tDiffuse: { value: null }, uFl: { value: 0 }, uAb: { value: .0012 } }, vertexShader: 'varying vec2 v; void main(){ v=uv; gl_Position=vec4(position.xy,0.,1.); }', fragmentShader: `uniform sampler2D tDiffuse; uniform float uFl,uAb; varying vec2 v; void main(){ vec2 d=(v-.5)*dot(v-.5,v-.5)*4.*uAb; vec3 c=vec3(texture2D(tDiffuse,v+d).r,texture2D(tDiffuse,v).g,texture2D(tDiffuse,v-d).b); vec3 s=vec3(0); float j=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453); for(int i=-24;i<24;i++){ float k=(float(i)+j)/24.; s+=min(max(texture2D(tDiffuse,v+vec2(k*.2,0)).rgb-2.6,0.),vec3(4.))*exp(-k*k*5.); } c+=s*.014*vec3(.45,.7,1.); float y=dot(c,vec3(.2126,.7152,.0722)); c*=mix(.62,1.12,smoothstep(.0,.30,y)); c=mix(vec3(y),c,1.08); c+=uFl*vec3(.86,.94,1.1); gl_FragColor=vec4(c,1.); }` }); comp.addPass(final); comp.addPass(new OutputPass());
  acum = document.createElement('canvas'); acum.width = 1920; acum.height = 1080; actx = acum.getContext('2d');
}

// ---- Cámara. Cada plano: [inicio, fin, función(k 0-1, t) -> {p, m, fov, giro}]
const sobre = (x, z, d) => Math.max(altura(x, z), altura(x + 4, z), altura(x - 4, z), altura(x, z + 4), altura(x, z - 4)) + d;
const camino = (pts, k) => { const c = new THREE.CatmullRomCurve3(pts.map((q) => V3(...q)), false, 'catmullrom', .5); return c.getPoint(cl(k)); };
const NA = 40.6, NB = 57.07, NC = 61.09, ND = 65.09, NE = 69.1, SUBE = (t) => mix(.004, 1, L(t, NA, NB) ** 1.75), BAJA = (t) => mix(.01, 1, L(t, NC, ND) ** 1.6);
const PLANOS = [
  // vuelo rasante entre las montañas hacia el valle
  [0, 12.1, (k, t) => { const u = L(t, 3.5, 12.3), e = mix(u, suave(u), .35), q = camino([[330, 0, 380], [285, 0, 300], [215, 0, 235], [165, 0, 165]], e); q.y = mix(150, 62, e); q.y = Math.max(q.y, sobre(q.x, q.z, 14)); return { p: q, m: V3(mix(70, 40, e), mix(70, 40, e), mix(-90, -160, e)), fov: 42, giro: mix(.10, -.05, e) }; }],
  // grúa que baja sobre el pueblo mientras se encienden las ventanas
  [12.1, 17.3, (k) => { const e = mix(k, suave(k), .4), a = mix(.35, 1.05, e), r = mix(74, 33, e), x = PUEBLO[0] + Math.cos(a) * r, z = PUEBLO[1] + Math.sin(a) * r; return { p: V3(x, Math.max(mix(52, 15.5, e), sobre(x, z, 2)), z), m: V3(PUEBLO[0], mix(11, 27, suave(L(k, .35, 1))), PUEBLO[1]), fov: 38, giro: mix(-.03, .03, e) }; }],
  // desde el primer fuego la cámara retrocede: los ocho a la vista mientras la oscuridad se los lleva de izquierda a derecha
  [17.3, 24, (k) => { const e = mix(k, suave(k), .6); return { p: V3(mix(-35, -19.7, e), mix(2.2, 9, e), mix(14, 30, e)), m: V3(mix(-14.8, -8.7, e), mix(2.5, 1.75, e), mix(-1.75, 5.7, e)), fov: mix(42, 48, e), giro: mix(.025, -.01, e) }; }],
  // travelling pegado a las losas
  [24, 28.1, (k) => { const e = mix(k, suave(k), .35), x = mix(-24.2, -10.2, e), z = -.012 * x * x + 3; return { p: V3(x + mix(2.6, -2.2, e), mix(2.1, 2.7, e), z + 11.1), m: V3(x, 2.92, z), fov: 31, giro: mix(-.03, .02, e) }; }],
  // retroceso con grúa: aparecen las ocho y, detrás, la montaña
  [28.1, 33.5, (k) => { const e = 1 - (1 - k) ** 2.6; return { p: V3(0, mix(1.8, 8.6, e), mix(14.5, 43.5, e)), m: V3(0, mix(2.9, 6.2, e), mix(0, -40, e)), fov: mix(36, 41, e), giro: 0 }; }],
  // empuje hacia la losa de Nacho, que se resquebraja desde dentro
  [33.5, 40.6, (k, t) => { const e = k ** 2.1, i = 3, te = Math.max(0, t - 37.6) / 3, s = te * te * .055; return { p: V3(PX(i) + mix(3.0, .1, e) + Math.sin(t * 41) * s, mix(2.3, 3.9, e) + Math.sin(t * 53) * s, PZ(i) + mix(12.6, 3.9, e)), m: V3(PX(i) + Math.sin(t * 37) * s, mix(2.62, 3.9, e), PZ(i)), fov: mix(31, 30, e), giro: mix(.04, 0, e) + Math.sin(t * 47) * s * .2 }; }],
  // Nacho: la cámara persigue su curva hasta atravesar las nubes
  // a) de la losa rota sale un hilo de luz
  [NA, 45.05, (k, t) => { const h = linea[0].su.getPoint(SUBE(t)); return { p: V3(mix(-19, -13, k), mix(1.3, 2.6, k), mix(31, 24, k)), m: V3(mix(PX(3), h.x, .6), mix(3.5, Math.max(4, h.y * .55), suave(k)), mix(6, h.z, .4)), fov: mix(40, 52, k), giro: mix(-.04, .03, k) }; }],
  // b) de lado y de lejos: se ve que es su gráfica de LP
  [45.05, 49.09, (k, t) => { const u = SUBE(t), h = linea[0].su.getPoint(u), q = V3(mix(-128, -104, k), mix(58, 78, k), mix(64, 34, k)); q.y = Math.max(q.y, sobre(q.x, q.z, 10)); return { p: q, m: V3(mix(0, h.x, .6), mix(38, h.y, .45), mix(-20, h.z, .7)), fov: 46, giro: mix(.05, .01, k) }; }],
  // c) girando alrededor de la punta
  [49.09, 53.06, (k, t) => { const u = SUBE(t), h = linea[0].su.getPoint(u), b = linea[0].ba.getPoint(u), g = mix(-1.5, -.2, suave(k)), d = mix(128, 112, k), q = b.clone().add(V3(Math.sin(g) * d, mix(16, -10, k), Math.cos(g) * d)); q.y = Math.max(q.y, sobre(q.x, q.z, 9)); return { p: q, m: b.lerp(h, .6), fov: 50, giro: mix(.09, -.05, k) }; }],
  // d) en vertical, cada vez más deprisa, hacia dentro de las nubes
  [53.06, NB, (k, t) => { const u = SUBE(t), h = linea[0].su.getPoint(u), b = linea[0].ba.getPoint(u), g = mix(.5, -.12, k), d = mix(74, 40, k), s = k * k * .5; const q = b.clone().add(V3(Math.sin(g) * d + Math.sin(t * 43) * s, mix(-30, -46, k) + Math.sin(t * 51) * s, Math.cos(g) * d)); q.y = Math.max(q.y, sobre(q.x, q.z, 6)); return { p: q, m: b.lerp(h, mix(.6, .9, k)).add(V3(0, mix(0, 14, k), 0)), fov: mix(52, 74, k * k), giro: mix(-.05, .12, k) }; }],
  // e) primera cima: por encima de las nubes, el emblema
  [NB, NC, (k) => { const e = sal2(k), j = joya.position; return { p: V3(j.x + mix(-52, 26, e * .75 + k * .25), j.y + mix(-46, -8, e), j.z + mix(118, 78, e)), m: V3(j.x, j.y + mix(-4, -5, e), j.z), fov: 44, giro: mix(.12, -.03, e) }; }],
  // f) la caída
  [NC, ND, (k, t) => { const u = BAJA(t), h = linea[1].su.getPoint(u), b = linea[1].ba.getPoint(u), q = b.clone().add(V3(mix(-66, 12, k), mix(26, 6, k), mix(82, 26, k))); q.y = Math.max(q.y, sobre(q.x, q.z, 3.5)); return { p: q, m: b.lerp(h, .7), fov: mix(50, 60, k), giro: mix(-.06, .14, k) }; }],
  // g) en el hielo, lo que queda
  [ND, NE, (k, t) => { const s = Math.exp(-(t - ND) * 4) * .3, e = sal2(k); return { p: V3(mix(-2.6, -5.2, e) + Math.sin(t * 61) * s, mix(.55, 2.3, suave(k)) + Math.sin(t * 47) * s, mix(24.2, 29.5, e)), m: V3(mix(0, -.3, k), mix(1.9, 2.3, k), 17), fov: 38, giro: mix(.09, .01, e) }; }],
  // título: la montaña y la aurora
  [114.8, 119, (k) => ({ p: V3(mix(-34, -22, k), mix(46, 54, k), mix(196, 172, k)), m: V3(0, mix(84, 92, k), -300), fov: 42, giro: 0 })],
  // al pie de la cuesta, la cámara se aleja y sube
  [119, 132.1, (k, t) => { const e = suave(L(t, 119, 131)), q = camino([[13, 0, -62], [22, 0, -34], [44, 0, 28], [58, 0, 96]], e); q.y = Math.max(mix(6, 58, e), sobre(q.x, q.z, 1.9)); return { p: q, m: V3(mix(2, 0, e), mix(altura(0, -86) + 2.2, 112, suave(L(t, 120.5, 131))), mix(-87, -300, e)), fov: mix(34, 47, e), giro: mix(-.04, 0, e) }; }],
];
export const activo = (t) => PLANOS.some(([a, b]) => t >= a && t < b);
const sal2 = (x) => 1 - (1 - cl(x)) ** 3;
const APAGA = (i) => 20 + i * .5; // el primero, con «se apagan»

function estado(t, tc) {
  T0.value = t; const pl = PLANOS.find(([a, b]) => tc >= a && tc < b), k = L(t, pl[0], pl[1]), c = pl[2](k, t), pulso = (a, s) => (Math.sin(t * a + s) + Math.sin(t * a * 1.73 + s * 2.1)) * .5;
  C.position.copy(c.p).add(V3(pulso(1.1, 1), pulso(.9, 2), pulso(1, 3)).multiplyScalar(.018)); C.up.set(Math.sin(c.giro), Math.cos(c.giro), 0); C.fov = c.fov; C.updateProjectionMatrix(); C.lookAt(c.m); C.updateMatrixWorld();
  const fin = tc > 100, nac = tc >= NA && tc < NE; U.uAurora.value = fin ? mix(.12, .95, L(t, 114.85, 116.4)) * mix(1, .75, L(t, 121, 131)) : tc < 12.1 ? .16 : nac ? mix(.10, .6, L(t, 54, 57.3)) * (1 - L(t, 61.5, 64.5) * .85) : .10; U.uLunaI.value = fin ? .9 : 1;
  luna.intensity = pl[0] === 17.3 ? .35 : 2.6; // sin destellos en el canto de las losas mientras se apagan los fuegos
  // fuegos
  const I = llamas.material.uniforms.uI.value; fuegos.forEach(({ l, i }) => { const v = fin || nac ? 0 : 1 - L(t, APAGA(i), APAGA(i) + .28), f = v * (.82 + .18 * Math.sin(t * 11 + i * 5) * Math.sin(t * 7.3 + i)); I[i] = v; l.intensity = f * 60; U.uF.value[i].w = f * 1.3; });
  // pueblo
  const en = pl[0] === 12.1, enc = tc < 12.1 ? .16 : L(t, 12.4, 16.4), col = new THREE.Color(); ventanas.userData.forEach(([, , r], i) => { const o = r < enc ? 1 : 0; ventanas.setColorAt(i, col.setRGB(3.6 * o, 1.75 * o, .52 * o).multiplyScalar(.65 + .5 * H1(i, 77)).addScalar(.004)); }); ventanas.instanceColor.needsUpdate = true; U.uPu.value.w = (.08 + enc * .55) * (fin ? .6 : 1); arbol.userData.l.material.uniforms.uE.value = tc < 12.1 ? 0 : L(t, 13.2, 15.2); arbol.userData.e.material.opacity = tc < 12.1 ? 0 : L(t, 15.1, 15.5) * (.9 + .1 * Math.sin(t * 5));
  cohetes.material.uniforms.uC.value = tc < 24 ? 13.4 : 1e6; cohetes.visible = en || pl[0] === 17.3;
  // losas
  losas.forEach(({ m, em, ha, no, fr }, i) => { const g = i === 3 && tc < 41 ? L(t, 35.6, 40.3) ** 2 : 0, pasa = Math.exp(-((((C.position.x + (pl[0] === 24 ? mix(-2.6, 2.2, k) : 0)) - PX(i)) / 4.2) ** 2)), base = tc < 24 ? .30 : pl[0] === 24 ? .28 + 1.3 * pasa : pl[0] === 28.1 ? mix(.3, 1.15, L(t, 28.5 + Math.abs(i - 3.5) * .5, 29.2 + Math.abs(i - 3.5) * .5)) : i === 3 ? .8 + g * 1.7 : .5; m.userData.g.value = g; fr.material.color.setScalar(cl(base, 0, 3) * 1.15); em.material.color.setScalar(base * 1.25 + .1); ha.material.opacity = cl(base * .22 + g * .4); ha.scale.setScalar(6 + g * 6); no.material.opacity = pl[0] === 17.3 ? .7 : pl[0] === 24 ? cl(.45 + pasa) : pl[0] === 33.5 && i === 3 ? 1 : cl(base * .95); });
  { // ningún nombre a medias: se desvanece antes de tocar el borde del cuadro o de quedar tapado por otra losa
    const am = pl[0] === 28.1 ? mix(1, 1.45, L(k, 0, .5)) : 1, pr = losas.map(({ gr, no }) => { const es = Math.min(am, Math.max(1, 1.95 / no.userData.w), pl[0] === 28.1 ? 1.95 / no.userData.w : 9); no.scale.setScalar(es); gr.updateMatrixWorld(); const w = no.userData.w * es, q = [[-w, .3], [w, .3], [-w, -.3], [w, -.3]].map(([x, y]) => V3(x, y - 1.75, 1.34).applyMatrix4(gr.matrixWorld)), z = q.map((v) => -v.clone().applyMatrix4(C.matrixWorldInverse).z), n = q.map((v) => v.clone().project(C)), c = [-1.95, 1.95].map((x) => V3(x, -1.75, 0).applyMatrix4(gr.matrixWorld).project(C).x); return { z: Math.min(...z), x0: Math.min(...n.map((v) => v.x)), x1: Math.max(...n.map((v) => v.x)), y0: Math.min(...n.map((v) => v.y)), y1: Math.max(...n.map((v) => v.y)), c0: Math.min(...c), c1: Math.max(...c) }; });
    losas.forEach(({ no }, i) => { const a = pr[i]; let m = a.z < .5 ? 0 : Math.min(L(Math.min(a.x0 + 1, 1 - a.x1), .012, .06), L(Math.min(a.y0 + .755, .755 - a.y1), .012, .06)); pr.forEach((b, j) => { if (j !== i && losas[j].gr.visible && b.z > .5 && b.z < a.z) m = Math.min(m, L(Math.max(a.x0 - b.c1, b.c0 - a.x1), 0, .025), Math.max(a.y0 - b.y1, b.y0 - a.y1) > 0 ? 1 : L(Math.max(a.x0 - b.x1, b.x0 - a.x1), .01, .04)); }); if (pl[0] === 17.3) m *= L(t, APAGA(i) + .1, APAGA(i) + .5); if (nac && tc >= ND) m = 0; no.material.opacity *= m; no.visible = m > 0; }); }
  nieve.material.uniforms.uCa.value.copy(C.position); nieve.material.uniforms.uDen.value = tc < 12.1 ? .22 : nac && tc > 45 && tc < ND ? .07 : en ? .5 : .75;
  // la curva de Nacho
  losas[3].gr.visible = tc < NA; if (joya) { const [a, b] = linea, sb = tc >= NA && tc < NC, bj = tc >= NC && tc < ND; a.m.visible = sb; b.m.visible = b.c.visible = bj; joya.visible = rayos.visible = tc > 53 && tc < ND; nubes.visible = nac && tc > 45; caida.visible = tc >= ND && tc < NE;
    if (sb) { const u = SUBE(t), k = L(t, NA, NB); a.u.uK.value = a.arco(u); a.c.position.copy(a.cu.getPoint(u)); a.c.scale.setScalar(mix(2.2, 9, L(t, 43, 47)) + Math.sin(t * 30) * .5 + k ** 6 * 5); a.c.material.color.setRGB(1.2, 2.4, 5); a.c.visible = tc < NB; a.u.uO.value = tc < NB ? mix(.45, 1, L(t, 43, 47)) : .5 * Math.exp(-(t - NB)); } else a.c.visible = false;
    if (bj) { const u = BAJA(t); b.u.uK.value = b.arco(u); b.c.position.copy(b.cu.getPoint(u)); b.c.scale.setScalar(10 + Math.sin(t * 34)); b.c.material.color.setRGB(5, 1.1, .4); }
    const ya = tc >= NB, x = ya ? Math.exp(-(t - NB) * 2.6) : 0; joya.scale.setScalar(ya ? 1 + .16 * Math.exp(-(t - NB) * 4) : 1); joya.rotation.set(-.05, Math.sin((t - 59) * .3) * .34, bj ? L(t, NC, NC + 2) * -.3 : 0); joya.children.forEach((m, i) => m.material.color.setScalar((i === 15 ? 1.55 : .28 + i * .02) * (bj ? .5 : ya ? 1 + .55 * x : .5))); rayos.material.uniforms.uO.value = bj ? .25 : ya ? .75 + .7 * x : mix(.05, .6, L(t, 54.5, NB) ** 2); caida.children[11].material.color.setScalar(1.9 * (.7 + .3 * Math.sin(t * 23) * Math.sin(t * 7.1)) * mix(1, .35, L(t, 67, 69.1))); }
  // subida
  andan.forEach(([a, e], i) => { a.visible = e.visible = fin; if (!fin) return; const s = .004 + (7 - i) * .0042 + Math.max(0, t - 124) * .0032, q = senda.getPointAt(cl(s)), d = C.position.distanceTo(q); a.position.copy(q).add(V3(0, .25 + Math.abs(Math.sin(t * 5 + i)) * .12, 0)); a.scale.setScalar(mix(1.1, 4.6, L(d, 20, 330)) * (.88 + .12 * Math.sin(t * 9 + i * 3))); a.material.color.setRGB(5, 2.1, .6); e.position.copy(q).add(V3(0, 1.75, 0)); e.scale.set(1.25, .82, 1); e.material.opacity = L(t, 119.8 + i * .16, 120.3 + i * .16) * (1 - L(d, 45, 90)); });
  senda.p.visible = fin; senda.p.material.uniforms.uS.value = fin ? mix(-.05, 1.05, suave(L(t, 123.6, 130.2))) : -1;
  final.uniforms.uFl.value = tc < 40.6 ? L(t, 40.15, 40.55) ** 3 * 6 : nac ? 3 * Math.exp(-(t - NA) * 14) + (tc >= NB ? 1.4 * Math.exp(-(t - NB) * 22) : 0) + (tc >= ND ? .8 * Math.exp(-(t - ND) * 24) : 0) : 0; bloom.strength = fin ? .75 : nac ? .5 : .62 + (tc > 35 && tc < 41 ? L(t, 36, 40.4) * .5 : 0);
}
// desenfoque de movimiento: media de varias muestras dentro del obturador (180°)
export function pinta(t, ctx, muestras = 6) { for (let i = 0; i < muestras; i++) { estado(t + (i / muestras) / 60, t); comp.render(); actx.globalAlpha = 1 / (i + 1); actx.drawImage(R.domElement, 0, 0); } ctx.globalAlpha = 1; ctx.drawImage(acum, 0, 0); }
// para el sonido: posición en pantalla y distancia de los fuegos y de la punta de la curva (mismo cálculo que la imagen, sin pintarla)
export function sonda(t) {
  estado(t, t); const en = (p) => { const z = -p.clone().applyMatrix4(C.matrixWorldInverse).z, n = p.clone().project(C); return [z > 0 ? n.x : Math.sign(p.clone().applyMatrix4(C.matrixWorldInverse).x) * 9, n.y, C.position.distanceTo(p) * (z > 0 ? 1 : -1)]; }, f = llamas.material.uniforms.uI.value;
  const c = t < NC ? linea[0]?.cu.getPoint(SUBE(t)) : t < ND ? linea[1]?.cu.getPoint(BAJA(t)) : null; return { fuegos: fuegos.map(({ i }) => [...en(V3(PX(i), 1.9, PZ(i) + 4.6)), f[i]]), punta: c && t >= NA && t < ND ? [...en(c), c.y] : null };
}
// para Blender: cámara de un instante (posición, cuaternión, campo de visión) y sitio de cada losa y cada brasero
export function camara(t) { estado(t, t); const q = C.getWorldQuaternion(new THREE.Quaternion()); return [C.position.x, C.position.y, C.position.z, q.x, q.y, q.z, q.w, C.fov]; }
export const sitios = () => LOSAS.map(([n, r], i) => ({ n, r, x: PX(i), z: PZ(i), rot: losas[i].gr.rotation.toArray().slice(0, 3), apaga: APAGA(i) }));
// para Blender: el trazado de la curva de Nacho (subida y bajada), por dónde va la punta en cada fotograma, el Diamante y la senda de la cuesta
export function trazos() {
  const P = (q) => [q.x, q.y, q.z], [a, b] = linea, pun = []; for (let i = Math.ceil(NA * 30); i <= Math.ceil(ND * 30); i++) { const t = Math.min(i / 30, ND - 1e-3), s = t < NC; pun.push([i, s ? 0 : 1, s ? a.arco(SUBE(t)) : b.arco(BAJA(t)), ...P(s ? a.cu.getPoint(SUBE(t)) : b.cu.getPoint(BAJA(t)))]); }
  const an = []; for (let i = 119 * 30 - 1; i <= 132 * 30; i++) { estado(i / 30, i / 30); an.push([i, ...andan.map(([q]) => P(q.position))]); }
  return { subida: a.cu.getSpacedPoints(1400).map(P), bajada: b.cu.getSpacedPoints(1400).map(P), punta: pun, joya: P(joya.position), senda: senda.getSpacedPoints(900).map(P), andan: an };
}
