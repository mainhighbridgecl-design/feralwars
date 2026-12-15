// Modelos 3D de las 14 razas para la ficha de la web: servidor/web/modelos/<raza>.glb
// Junta los 5 cuadros del juego (quieto, camina1, camina2, ataque1, ataque2, con la ropa de siempre y la cara 0)
// en un solo glb con un nodo por cuadro, y lo comprime (cuantizado + meshopt) para que pese poco.
//
// Uso (las dependencias no van en el repo):
//   cd /tmp/gt && npm i @gltf-transform/core @gltf-transform/functions @gltf-transform/extensions meshoptimizer
//   NODE_PATH=/tmp/gt/node_modules node herramientas/modelos_web.mjs
import { createRequire } from 'module';
import path from 'path';
import fs from 'fs';
const require = createRequire(path.join(process.env.NODE_PATH || '/tmp/gt/node_modules', 'x.js'));
const { NodeIO } = require('@gltf-transform/core');
const { ALL_EXTENSIONS } = require('@gltf-transform/extensions');
const { mergeDocuments, dedup, prune, quantize, meshopt, weld } = require('@gltf-transform/functions');
const { MeshoptEncoder, MeshoptDecoder } = require('meshoptimizer');

const RAIZ = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const SALIDA = path.join(RAIZ, 'servidor/web/modelos');
const CUADROS = ['quieto', 'camina1', 'camina2', 'ataque1', 'ataque2'];
const RAZAS = fs.readdirSync(path.join(RAIZ, 'arte3d/personajes')).filter((c) => !c.endsWith('_hembra')).sort();

await MeshoptEncoder.ready;
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS)
  .registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
fs.mkdirSync(SALIDA, { recursive: true });

// con: la ropa de siempre (<cuadro>.glb + cara "vestida"); sin: el cuerpo desnudo, sin arma, que ataca con el zarpazo
const VARIANTES = [
  { sufijo: '', cuerpo: (r, c) => `arte3d/personajes/${r}/${c}.glb`, cara: 'vestida_' },
  { sufijo: '_sin', cuerpo: (r, c) => `arte3d/personajes/${r}/cuerpo_${c.replace('ataque', 'zarpazo')}.glb`, cara: '' },
];
for (const v of VARIANTES) for (const raza of RAZAS) {
  const doc = await io.read(path.join(RAIZ, `arte3d/personajes/${raza}/quieto.glb`));
  const escena = doc.getRoot().getDefaultScene() || doc.getRoot().listScenes()[0];
  // vaciar y armar desde cero
  const piezas = [];
  for (const cuadro of CUADROS) {
    const rutas = [v.cuerpo(raza, cuadro),
      `arte3d/caras/${raza}/${v.cara}ojos_0.glb`, `arte3d/caras/${raza}/${v.cara}boca_0.glb`];
    const padre = doc.createNode(cuadro);
    for (const r of rutas) {
      const abs = path.join(RAIZ, r);
      if (!fs.existsSync(abs)) continue;
      const otro = await io.read(abs);
      const mapa = mergeDocuments(doc, otro);
      for (const s of otro.getRoot().listScenes()) {
        const s2 = mapa.get(s);
        for (const n of s2.listChildren()) { s2.removeChild(n); padre.addChild(n); }
        s2.dispose();
      }
    }
    piezas.push(padre);
  }
  for (const n of escena.listChildren()) { escena.removeChild(n); n.dispose(); }
  for (const p of piezas) escena.addChild(p);
  for (const s of doc.getRoot().listScenes()) if (s !== escena) s.dispose();
  // un solo material: el visor de la web pone el suyo
  const mats = doc.getRoot().listMaterials();
  for (const m of doc.getRoot().listMeshes()) for (const pr of m.listPrimitives()) pr.setMaterial(mats[0]);
  const bufs = doc.getRoot().listBuffers();
  for (const a of doc.getRoot().listAccessors()) a.setBuffer(bufs[0]);
  for (const b of bufs.slice(1)) b.dispose();
  await doc.transform(prune(), dedup(), weld(),
    quantize({ pattern: /^(POSITION|NORMAL|COLOR_0)$/, quantizePosition: 14, quantizeColor: 8, quantizeNormal: 8 }),
    meshopt({ encoder: MeshoptEncoder, level: 'high' }));
  const sal = path.join(SALIDA, `${raza}${v.sufijo}.glb`);
  await io.write(sal, doc);
  console.log(raza + v.sufijo, Math.round(fs.statSync(sal).size / 1024) + ' KB');
}
