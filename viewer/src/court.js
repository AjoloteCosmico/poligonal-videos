// Cancha low-poly "juego de pelota en I" (tlachtli).
// Construida con primitivas three.js, siguiendo las cotas del instructivo_diseno.md (seccion 7).
import * as THREE from "three";

// Paleta de colores (instructivo_diseno.md, seccion 4).
export const PALETTE = {
  arena: 0xd9b36c, // suelo de la losa central
  piedra: 0xb9a88a, // muros, taludes, bancas
  estuco: 0x9e3b2f, // acentos de muros, cabeceras
  jade: 0x2f7a5b, // plumas, pectoral
  turquesa: 0x2c7a8c, // vestuario
  obsidiana: 0x2a2630, // detalles oscuros, pelota
  oro: 0xe0a83a, // glifos, anillos
  hueso: 0xf0e6d2, // tela clara
  piel: 0xc98a5b, // piel de personaje
};

// Cotas del perfil transversal (eje X), en metros (mundo: y arriba, suelo = 0).
const COURT = {
  halfWidth: 6.5, // ancho total 13 m
  halfLength: 10, // largo total 20 m
  alleyHalf: 1.5, // pasillo central (ancho 3 m)
  taludInner: 1.5, // x donde arranca el talud
  taludOuter: 5.5, // x donde termina el talud
  plazaTop: 6.5, // borde exterior de la plaza
  taludTop: 3.0, // altura del talud (y)
  bardaHeight: 3.6, // alto de la barda exterior
};

// Perfil transversal (poligono cerrado en el plano X-Y) para extruir a lo largo de Z.
// Una sola pieza solida con forma de "artesa": pasillo central bajo + taludes + plaza.
function crossSectionShape() {
  const s = new THREE.Shape();
  const hw = COURT.halfWidth;
  const top = COURT.taludTop;
  s.moveTo(-hw, 0); // base exterior izquierda
  s.lineTo(-hw, top); // muro exterior izquierdo (plaza)
  s.lineTo(-COURT.taludOuter, top); // techo de plaza, hacia el centro
  s.lineTo(-COURT.alleyHalf, 0); // talud bajando al pasillo
  s.lineTo(COURT.alleyHalf, 0); // suelo del pasillo
  s.lineTo(COURT.taludOuter, top); // talud subiendo
  s.lineTo(hw, top); // techo de plaza derecha
  s.lineTo(hw, 0); // muro exterior derecho
  s.closePath();
  return s;
}

function box(w, h, d, color, x, y, z) {
  const geo = new THREE.BoxGeometry(w, h, d);
  const mat = new THREE.MeshStandardMaterial({ color, flatShading: true });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(x, y, z);
  return mesh;
}

// Cuerpo principal: extruir el perfil a lo largo del eje Z (largo de la cancha).
function buildBody() {
  const shape = crossSectionShape();
  const depth = COURT.halfLength * 2; // 20 m
  const geo = new THREE.ExtrudeGeometry(shape, {
    depth,
    bevelEnabled: false,
  });
  // ExtrudeGeometry extruye a lo largo de +Z; centramos en el origen.
  geo.translate(0, 0, -depth / 2);
  const mat = new THREE.MeshStandardMaterial({ color: PALETTE.piedra, flatShading: true });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  mesh.receiveShadow = true;
  return mesh;
}

// Suelo del pasillo central (arena), a y=0.
function buildAlleyFloor() {
  const w = COURT.alleyHalf * 2;
  const d = COURT.halfLength * 2;
  const geo = new THREE.PlaneGeometry(w, d);
  geo.rotateX(-Math.PI / 2);
  const mat = new THREE.MeshStandardMaterial({ color: PALETTE.arena, flatShading: true });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(0, 0.01, 0);
  mesh.receiveShadow = true;
  return mesh;
}

// Suelo de la plaza (bancas elevadas) sobre los taludes, en piedra caliza.
function buildPlazaTops() {
  const group = new THREE.Group();
  const w = COURT.plazaTop - COURT.taludOuter; // 1.0 m
  const d = COURT.halfLength * 2;
  for (const side of [-1, 1]) {
    const geo = new THREE.PlaneGeometry(w, d);
    geo.rotateX(-Math.PI / 2);
    const mat = new THREE.MeshStandardMaterial({ color: PALETTE.piedra, flatShading: true });
    const mesh = new THREE.Mesh(geo, mat);
    const cx = side * (COURT.taludOuter + w / 2);
    mesh.position.set(cx, COURT.taludTop + 0.01, 0);
    mesh.receiveShadow = true;
    group.add(mesh);
  }
  return group;
}

// Bardas exteriores: muros bajos en los bordes de la plaza.
function buildBardas() {
  const group = new THREE.Group();
  const d = COURT.halfLength * 2;
  const h = COURT.bardaHeight - COURT.taludTop;
  for (const side of [-1, 1]) {
    const mesh = box(0.5, h, d, PALETTE.estuco, side * (COURT.halfWidth - 0.25), COURT.taludTop + h / 2, 0);
    mesh.castShadow = true;
    group.add(mesh);
  }
  return group;
}

// Cabeceras (bloques en los extremos del eje Z), en estuco rojo.
function buildCabeceras() {
  const group = new THREE.Group();
  const w = COURT.halfWidth * 2;
  const depth = 2.0;
  const h = 1.5;
  for (const side of [-1, 1]) {
    const z = side * (COURT.halfLength - depth / 2);
    const mesh = box(w, h, depth, PALETTE.estuco, 0, h / 2, z);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    group.add(mesh);
  }
  return group;
}

// Anillos de piedra (marcadores) sobre cada talud.
function buildRings() {
  const group = new THREE.Group();
  const geo = new THREE.TorusGeometry(0.4, 0.12, 10, 16);
  const mat = new THREE.MeshStandardMaterial({ color: PALETTE.oro, flatShading: true });
  for (const side of [-1, 1]) {
    const ring = new THREE.Mesh(geo, mat);
    const x = side * ((COURT.alleyHalf + COURT.taludOuter) / 2);
    // Altura interpolada sobre el talud.
    const t = (Math.abs(x) - COURT.alleyHalf) / (COURT.taludOuter - COURT.alleyHalf);
    const y = COURT.taludTop * t + 0.4;
    ring.position.set(x, y, 0);
    // El anillo mira hacia el pasillo.
    ring.rotation.y = side < 0 ? Math.PI / 2 : -Math.PI / 2;
    ring.castShadow = true;
    group.add(ring);
  }
  return group;
}

// Plano de suelo (arena) que rodea la cancha, para contexto.
function buildGround() {
  const geo = new THREE.PlaneGeometry(60, 60);
  geo.rotateX(-Math.PI / 2);
  const mat = new THREE.MeshStandardMaterial({ color: PALETTE.arena, flatShading: true });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.position.set(0, -0.02, 0);
  mesh.receiveShadow = true;
  return mesh;
}

export function buildCourt() {
  const group = new THREE.Group();
  group.add(buildGround());
  group.add(buildBody());
  group.add(buildAlleyFloor());
  group.add(buildPlazaTops());
  group.add(buildBardas());
  group.add(buildCabeceras());
  group.add(buildRings());
  return group;
}
