// Visor/editor 360° de personajes (character@2).
// Carga uno o dos personajes desde JSON, los muestra en pose neutral y permite
// orbitar, hacer zoom y saltar a vistas predefinidas. Expone `window.__pvCharacter`
// para capturas deterministas (render headless / Playwright).
import * as THREE from "three";
import { OrbitControls } from "three/addons/OrbitControls.js";
import { buildPuppet } from "./puppet.js";
import { NEUTRAL_POSE } from "./neutral-pose.js";

const DEFAULT_CHARACTER = "../examples/character_mexica.json";

// Vistas predefinidas: posición de cámara (relativa al objetivo en y=1.1).
const VIEWS = {
  front: { label: "Frontal", pos: [0, 1.5, 4.2] },
  side: { label: "Lateral", pos: [-4.2, 1.5, 0] },
  back: { label: "Trasera", pos: [0, 1.5, -4.2] },
  three_quarter: { label: "Tres cuartos", pos: [-3.0, 1.9, 3.0] },
};

// Animación de prueba "idle": respiración suave + balanceo sutil de brazos.
// Determinista (función suave del tiempo), en la línea de demo.py.
function idlePose(t) {
  const bob = 0.02 * Math.sin((2 * Math.PI * t) / 3);
  const sway = 0.03 * Math.sin((2 * Math.PI * t) / 3);
  const pose = {};
  for (const [name, v] of Object.entries(NEUTRAL_POSE)) {
    const p = [v[0], v[1], v[2]];
    if (name === "pelvis" || name === "chest" || name === "neck" || name === "head") {
      p[1] += bob;
    }
    if (name === "left_wrist") p[0] += sway;
    if (name === "right_wrist") p[0] -= sway;
    pose[name] = p;
  }
  return pose;
}

function parseQuery() {
  const params = new URLSearchParams(window.location.search);
  const a = params.get("character") || params.get("a") || DEFAULT_CHARACTER;
  const b = params.get("b") || params.get("compare") || null;
  return { a, b };
}

// Cuenta triángulos renderizables de un subárbol three.js (índices o vértices).
function countTriangles(object) {
  let tris = 0;
  object.traverse((obj) => {
    if (!obj.isMesh) return;
    const geo = obj.geometry;
    const count = geo.index ? geo.index.count : geo.attributes.position.count;
    tris += Math.floor(count / 3);
  });
  return tris;
}

function hudLine(char, side) {
  if (!char) return "";
  const tag = side ? `[${side}] ` : "";
  const culture = char.appearance?.culture ?? "—";
  const glyph = char.appearance?.glyph ?? char.appearance?.headdress?.glyph ?? "—";
  return `${tag}${char.name} · ${char.id} v${char.version} · ${culture} · glifo ${glyph}`;
}

async function main() {
  const q = parseQuery();
  const container = document.getElementById("app");
  const hud = document.getElementById("hud");
  const viewsBar = document.getElementById("views");

  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1);
  renderer.setSize(window.innerWidth, window.innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  container.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x2a2630);

  const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 200);
  camera.position.set(0, 1.5, 4.2);

  // Iluminación suave + sol direccional con sombras.
  scene.add(new THREE.HemisphereLight(0xffffff, 0xd9b36c, 0.8));
  const sun = new THREE.DirectionalLight(0xfff8e0, 1.2);
  sun.position.set(5, 10, 5);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  const d = 20;
  sun.shadow.camera.left = -d;
  sun.shadow.camera.right = d;
  sun.shadow.camera.top = d;
  sun.shadow.camera.bottom = -d;
  sun.shadow.camera.far = 60;
  scene.add(sun);

  // Suelo de referencia (rejilla tenue + plano).
  const grid = new THREE.GridHelper(8, 16, 0x9e3b2f, 0x2a2630);
  grid.position.y = 0.001;
  scene.add(grid);
  const floor = new THREE.Mesh(
    new THREE.PlaneGeometry(20, 20),
    new THREE.MeshStandardMaterial({ color: 0x2a2630, roughness: 1 }),
  );
  floor.rotation.x = -Math.PI / 2;
  floor.position.y = -0.01;
  floor.receiveShadow = true;
  scene.add(floor);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 1.1, 0);
  controls.enableDamping = true;
  controls.minDistance = 1.5;
  controls.maxDistance = 20;

  // Carga de personajes (uno o dos, modo comparación).
  async function loadCharacter(url) {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`no se pudo cargar ${url}: ${res.status}`);
    return res.json();
  }

  const charA = await loadCharacter(q.a);
  const charB = q.b ? await loadCharacter(q.b) : null;

  const puppets = [];
  const roots = [];
  {
    const puppet = buildPuppet(charA);
    puppet.update(NEUTRAL_POSE);
    const root = new THREE.Group();
    root.add(puppet.group);
    root.position.x = charB ? -1.1 : 0;
    scene.add(root);
    puppets.push(puppet);
    roots.push(root);
  }
  if (charB) {
    const puppet = buildPuppet(charB);
    puppet.update(NEUTRAL_POSE);
    const root = new THREE.Group();
    root.add(puppet.group);
    root.position.x = 1.1;
    scene.add(root);
    puppets.push(puppet);
    roots.push(root);
    controls.target.set(0, 1.1, 0);
    camera.position.set(0, 1.5, 5.5);
  }

  const triangles = puppets.reduce((sum, p) => sum + countTriangles(p.group), 0);

  // Animación idle (prueba de movimiento), activable por API o con la tecla "Espacio".
  let idlePlaying = false;
  let idleStart = 0;

  // Barra de vistas (solo en modo de un personaje).
  function applyView(name) {
    const view = VIEWS[name];
    if (!view) return;
    if (charB) {
      // En comparación las vistas orbitan al conjunto (cámara centrada).
      controls.target.set(0, 1.1, 0);
    } else {
      controls.target.set(0, 1.1, 0);
      camera.position.set(...view.pos);
    }
    controls.update();
  }

  if (viewsBar) {
    for (const [name, view] of Object.entries(VIEWS)) {
      const btn = document.createElement("button");
      btn.textContent = view.label;
      btn.type = "button";
      btn.dataset.view = name;
      btn.addEventListener("click", () => applyView(name));
      viewsBar.appendChild(btn);
    }
  }

  function updateHud() {
    if (!hud) return;
    const lines = [hudLine(charA, null)];
    if (charB) lines.push(hudLine(charB, "b"));
    lines.push(
      `triángulos: ${triangles} · atlas 256×256 · ${
        idlePlaying ? "animación idle" : "pose neutral"
      } · arrastra para orbitar, rueda para zoom, Espacio para animar`,
    );
    hud.textContent = lines.join("\n");
  }
  updateHud();

  function setIdle(on) {
    idlePlaying = on;
    if (on) {
      idleStart = performance.now();
    } else {
      for (const p of puppets) p.update(NEUTRAL_POSE);
    }
  }

  window.addEventListener("keydown", (ev) => {
    if (ev.code === "Space") {
      ev.preventDefault();
      setIdle(!idlePlaying);
      updateHud();
    }
  });

  // API determinista para scripts externos.
  window.__pvCharacter = {
    ready: Promise.resolve(true),
    setView(name) {
      applyView(name);
    },
    setIdle(on) {
      setIdle(Boolean(on));
      updateHud();
    },
    captureDataURL() {
      renderer.render(scene, camera);
      return renderer.domElement.toDataURL("image/png");
    },
    get triangles() {
      return triangles;
    },
    get name() {
      return charA?.name ?? "";
    },
  };

  function animate() {
    requestAnimationFrame(animate);
    if (idlePlaying) {
      const t = (performance.now() - idleStart) / 1000;
      const pose = idlePose(t);
      for (const p of puppets) p.update(pose);
    }
    controls.update();
    renderer.render(scene, camera);
  }
  requestAnimationFrame(animate);
}

main().catch((err) => {
  console.error(err);
  const hud = document.getElementById("hud");
  if (hud) hud.textContent = `error: ${err.message}`;
});
