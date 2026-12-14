// Visor 3D de las razas en la ficha de la web (servidor/web/visor3d.js es este archivo empaquetado con three.js).
// Carga servidor/web/modelos/<raza>.glb (herramientas/modelos_web.mjs): 5 nodos, uno por cuadro del juego
// (quieto, camina1, camina2, ataque1, ataque2), y muestra uno a la vez, igual que el juego.
// Arrastrar = girar. Tocar = ataque (ataque1 = preparación, ataque2 = golpe). Botones: Atacar / Caminar.
//
// Empaquetar:  cd /tmp/gt && npm i three esbuild
//   npx esbuild <repo>/herramientas/visor3d/visor.js --bundle --minify --format=esm --outfile=<repo>/servidor/web/visor3d.js
import {
  WebGLRenderer, Scene, PerspectiveCamera, ShaderMaterial, Box3, Vector3, Group, Mesh, CircleGeometry,
  MeshBasicMaterial, CanvasTexture, SRGBColorSpace, MathUtils,
} from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { MeshoptDecoder } from 'three/examples/jsm/libs/meshopt_decoder.module.js';

const CUADROS = ['quieto', 'camina1', 'camina2', 'ataque1', 'ataque2'];

// Sonidos del juego (juego/audio/efectos, pasados a mp3 en servidor/web/sonidos): el arma de cada raza
// (juego3d/combate/ataque_basico.gd ARMA + juego3d/audio/son.gd BLANDIR); sin arma, el zarpazo suena a puños.
const ARMA = {
  gato_maine_coon: 'mandoble', gato_esfinge: 'baston', gato_mau_egipcio: 'arco', gato_angora: 'baston',
  gato_gato_negro: 'dagas', gato_siames: 'punos', gato_gato_rubio: 'katana',
  perro_mastin_tibetano: 'maza_escudo', perro_golden_retriever: 'totem', perro_labrador: 'baculo',
  perro_beagle: 'ballesta', perro_rottweiler: 'hachas', perro_pastor_aleman: 'lanza_escudo', perro_husky_siberiano: 'ninja',
};
const DOS_ARMAS = ['dagas', 'punos', 'hachas'];
const BLANDIR = {
  mandoble: 'blandir_espada', dagas: 'blandir_dagas', punos: 'blandir_punos', maza_escudo: 'blandir_maza',
  hachas: 'blandir_hacha', lanza_escudo: 'blandir_lanza', ninja: 'blandir_espada', katana: 'blandir_espada',
  baculo: 'lanzar_magia', arco: 'disparo_arco', ballesta: 'disparo_ballesta', baston: 'lanzar_magia', totem: 'lanzar_totem',
};
let audio = null;
const buferes = {};
function sonar(nombre, volumen = 0.6, tono = 1) {
  try {
    if (!audio) audio = new (window.AudioContext || window.webkitAudioContext)();
    if (audio.state === 'suspended') audio.resume();
    if (!buferes[nombre]) {
      buferes[nombre] = fetch(`/sonidos/${nombre}.mp3?v=1`).then((r) => r.arrayBuffer())
        .then((b) => new Promise((ok, mal) => audio.decodeAudioData(b, ok, mal)));
    }
    buferes[nombre].then((b) => {
      const f = audio.createBufferSource();
      f.buffer = b;
      f.playbackRate.value = tono;
      const g = audio.createGain();
      g.gain.value = volumen;
      f.connect(g).connect(audio.destination);
      f.start();
    }).catch(() => {});
  } catch (e) { /* sin audio */ }
}

// El mismo aspecto que juego3d/materiales/voxel.gdshader: luz cálida arriba, sombra fría a los lados,
// borde oscuro en cada cara de vóxel (UV de 0 a n), color más vivo y luz de borde (rim).
const VERT = `
varying vec3 vN; varying vec2 vUv; varying vec4 vC; varying vec3 vVista;
void main() {
  vUv = uv;
  #ifdef USE_COLOR_ALPHA
    vC = color;
  #elif defined(USE_COLOR)
    vC = vec4(color, 1.0);
  #else
    vC = vec4(1.0);
  #endif
  vN = normalize(transpose(inverse(mat3(modelMatrix))) * normal);
  vec4 pm = modelMatrix * vec4(position, 1.0);
  vVista = normalize(cameraPosition - pm.xyz);
  gl_Position = projectionMatrix * viewMatrix * pm;
}`;
const FRAG = `
uniform float tiempo; uniform vec3 colorRim; uniform float flash;
varying vec3 vN; varying vec2 vUv; varying vec4 vC; varying vec3 vVista;
vec3 ajustar(vec3 c) {
  float l = dot(c, vec3(0.299, 0.587, 0.114));
  c = mix(vec3(l), c, 1.16);
  c = (c - 0.5) * 1.08 + 0.5;
  return clamp(c, 0.0, 1.0);
}
void main() {
  vec3 n = normalize(vN);
  float arriba = clamp(n.y * 0.5 + 0.5, 0.0, 1.0);
  float frente = clamp(n.z * 0.5 + 0.5, 0.0, 1.0);
  vec3 tono = mix(vec3(0.72, 0.88, 0.96), vec3(1.12, 0.96, 0.78), arriba);
  tono = mix(tono, vec3(0.82, 0.95, 0.86), frente * 0.18);
  tono *= 1.0 - abs(n.x) * 0.05;
  vec3 L = normalize(vec3(0.45, 0.85, 0.55));
  float luz = 0.62 + 0.48 * max(dot(n, L), 0.0);
  vec3 c = vC.rgb * tono * luz;
  vec2 f = fract(vUv);
  vec2 e = min(f, 1.0 - f);
  float d = min(e.x, e.y);
  float fw = fwidth(d);
  float borde = 1.0 - smoothstep(0.045 - fw, 0.045 + fw, d);
  c *= mix(1.0, 0.78, borde * 0.22);
  c = ajustar(c);
  float rim = pow(1.0 - clamp(dot(vVista, n), 0.0, 1.0), 2.0);
  c += colorRim * rim * 0.45;
  if (vC.a < 0.99) {
    float p = 1.0 + sin(tiempo * 3.0 + vUv.y * 0.8) * 0.35;
    c += mix(vC.rgb, vec3(1.0, 0.92, 0.65), 0.35) * 0.3 * p;
  }
  c = mix(c, vec3(1.0), flash);
  gl_FragColor = vec4(c, 1.0);
}`;

function sombraSuelo() {
  const cv = document.createElement('canvas');
  cv.width = cv.height = 128;
  const g = cv.getContext('2d');
  const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(0,0,0,0.55)');
  gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr;
  g.fillRect(0, 0, 128, 128);
  const t = new CanvasTexture(cv);
  t.colorSpace = SRGBColorSpace;
  const m = new Mesh(new CircleGeometry(1, 40), new MeshBasicMaterial({ map: t, transparent: true, depthWrite: false }));
  m.rotation.x = -Math.PI / 2;
  return m;
}

export function montar(caja, opciones = {}) {
  const renderer = new WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'low-power' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.domElement.className = 'visor3d-lienzo';
  caja.appendChild(renderer.domElement);

  const escena = new Scene();
  const camara = new PerspectiveCamera(30, 1, 0.05, 50);
  const controles = new OrbitControls(camara, renderer.domElement);
  controles.enableZoom = false;
  controles.enablePan = false;
  controles.enableDamping = true;
  controles.dampingFactor = 0.12;
  controles.rotateSpeed = 0.9;
  controles.minPolarAngle = 0.95;
  controles.maxPolarAngle = 1.72;
  controles.autoRotateSpeed = 1.2;

  const material = new ShaderMaterial({
    vertexShader: VERT, fragmentShader: FRAG, vertexColors: true,
    uniforms: { tiempo: { value: 0 }, colorRim: { value: new Vector3(0.9, 1.0, 0.78) }, flash: { value: 0 } },
  });
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const cache = {};
  const soporte = new Group();      // gira y salta con la animación; los controles giran la cámara
  escena.add(soporte);
  const suelo = sombraSuelo();
  escena.add(suelo);

  let cuadros = null;
  let raza = null;
  let anim = null;                   // {tipo, t}
  let caminando = false;
  let vivo = true;
  let visible = true;
  let ultimo = performance.now();
  let quieto = 0;                    // segundos sin tocar (vuelve a girar solo)
  let altura = 1;
  let sinArma = false;
  let pasoAnterior = -1;

  function mostrar(i) {
    if (!cuadros) return;
    cuadros.forEach((c, k) => { c.visible = k === i; });
  }

  function medir() {
    const w = caja.clientWidth || 1, h = caja.clientHeight || 1;
    renderer.setSize(w, h, false);
    camara.aspect = w / h;
    camara.updateProjectionMatrix();
  }
  const ro = new ResizeObserver(medir);
  ro.observe(caja);

  function encuadrar(nodo, camaraTambien) {
    const b = new Box3().setFromObject(nodo);
    const tam = b.getSize(new Vector3());
    const centro = b.getCenter(new Vector3());
    altura = tam.y;
    soporte.position.set(-centro.x, -b.min.y, -centro.z);
    suelo.scale.setScalar(Math.max(tam.x, tam.z) * 0.75);
    suelo.position.y = 0.002;
    if (!camaraTambien) return;
    const objetivo = new Vector3(0, tam.y * 0.47, 0);
    const dist = (Math.max(tam.y, tam.x * 1.1) * 0.8) / Math.tan(MathUtils.degToRad(camara.fov / 2));
    const giro = opciones.giro ?? -0.7;
    camara.position.set(Math.sin(giro) * dist, tam.y * 0.47 + dist * 0.2, Math.cos(giro) * dist);
    controles.target.copy(objetivo);
    controles.update();
  }

  // sin: el animal sin armadura ni arma (<raza>_sin.glb), que ataca con el zarpazo
  async function cargar(r, colorRim, sin = false) {
    const misma = raza === r && cuadros;
    raza = r;
    const clave = r + (sin ? '_sin' : '');
    sinArma = sin;
    if (colorRim) material.uniforms.colorRim.value.set(...colorRim);
    caja.classList.remove('listo', 'fallo');
    caja.classList.add('cargando');
    try {
      if (!cache[clave]) cache[clave] = loader.loadAsync(`/modelos/${clave}.glb?v=1`);
      const gltf = await cache[clave];
      if (raza !== r) return;
      soporte.clear();
      const raiz = gltf.scene;
      raiz.traverse((o) => { if (o.isMesh) o.material = material; });
      cuadros = CUADROS.map((n) => raiz.getObjectByName(n));
      soporte.add(raiz);
      anim = null;
      caminando = false;
      mostrar(0);
      encuadrar(cuadros[0], !misma);
      caja.classList.remove('cargando');
      caja.classList.add('listo');
    } catch (e) {
      caja.classList.remove('cargando');
      caja.classList.add('fallo');
    }
  }

  function atacar() {
    if (!cuadros) return;
    caminando = false;
    anim = { tipo: 'ataque', t: 0, segundo: false };
    const arma = sinArma ? 'punos' : (ARMA[raza] || 'mandoble');
    sonar(BLANDIR[arma] || 'blandir_punos', 0.7, 0.95 + Math.random() * 0.1);
    // dos armas: el golpe de la otra mano suena en el cuadro ataque2, como en el juego
    anim.dos = sinArma || DOS_ARMAS.includes(arma);
    quieto = 0;
    opciones.alCambiar?.(false);
  }
  function caminar(si) {
    caminando = si ?? !caminando;
    pasoAnterior = -1;
    if (caminando) anim = null;
    else mostrar(0);
    quieto = 0;
    opciones.alCambiar?.(caminando);
    return caminando;
  }

  // tocar sin arrastrar = ataque
  let abajo = null;
  renderer.domElement.addEventListener('pointerdown', (e) => { abajo = { x: e.clientX, y: e.clientY, t: performance.now() }; quieto = 0; });
  renderer.domElement.addEventListener('pointerup', (e) => {
    if (!abajo) return;
    const mov = Math.hypot(e.clientX - abajo.x, e.clientY - abajo.y);
    if (mov < 8 && performance.now() - abajo.t < 450) atacar();
    abajo = null;
  });

  function cuadro(ahora) {
    if (!vivo) return;
    requestAnimationFrame(cuadro);
    if (!visible) { ultimo = ahora; return; }
    const dt = Math.min(0.05, (ahora - ultimo) / 1000);
    ultimo = ahora;
    material.uniforms.tiempo.value += dt;
    quieto += dt;
    controles.autoRotate = quieto > 4 && !caminando && !anim;
    let y = 0, z = 0, esc = 1, flash = 0;
    if (cuadros) {
      if (anim) {
        anim.t += dt;
        const t = anim.t;
        // preparación (ataque1) 0,16 s, golpe (ataque2) 0,26 s, vuelta a quieto
        if (t < 0.16) { mostrar(3); z = -0.04 * altura * (t / 0.16); }
        else if (t < 0.42) {
          mostrar(4);
          if (anim.dos && !anim.segundo) { anim.segundo = true; sonar(BLANDIR[sinArma ? 'punos' : ARMA[raza]] || 'blandir_punos', 0.55, 1.08); }
          const k = (t - 0.16) / 0.26;
          z = altura * (0.12 * Math.sin(Math.min(1, k * 2) * Math.PI / 2) - 0.12 * Math.max(0, k * 2 - 1));
          esc = 1 + 0.05 * Math.sin(k * Math.PI);
          flash = Math.max(0, 0.35 - k * 1.2);
        } else { mostrar(0); anim = null; }
      } else if (caminando) {
        const fase = material.uniforms.tiempo.value * 7;
        const paso = Math.floor(fase / Math.PI) % 2 === 0 ? 1 : 2;
        mostrar(paso);
        if (paso !== pasoAnterior) { pasoAnterior = paso; sonar('paso_pasto_' + (1 + Math.floor(Math.random() * 3)), 0.45, 0.95 + Math.random() * 0.1); }
        y = Math.abs(Math.sin(fase)) * 0.035 * altura;
      } else {
        esc = 1 + Math.sin(material.uniforms.tiempo.value * 2.2) * 0.008;   // respira
      }
    }
    // el golpe va hacia donde mira el personaje (+z del modelo)
    soporte.children[0]?.position.set(0, y, z);
    soporte.scale.set(1, esc, 1);
    material.uniforms.flash.value = flash;
    controles.update();
    renderer.render(escena, camara);
  }
  requestAnimationFrame(cuadro);

  return {
    cargar, atacar, caminar,
    pausar(si) { visible = !si; },
    destruir() { vivo = false; ro.disconnect(); controles.dispose(); renderer.dispose(); renderer.domElement.remove(); },
  };
}
