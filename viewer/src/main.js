// Punto de entrada del visor low-poly.
// Expone la API determinista `window.__pv` (ver docs/ARCHITECTURE.md) y soporta
// parametros de consulta: ?clip=url&frame=N&w=...&h=...&autoplay=1
import * as THREE from "three";
import { OrbitControls } from "three/addons/OrbitControls.js";
import { buildCourt } from "./court.js";
import { buildPuppet } from "./puppet.js";

const DEFAULT_CLIP = "../examples/skeleton_sample.json";

function parseQuery() {
  const params = new URLSearchParams(window.location.search);
  return {
    clip: params.get("clip") || DEFAULT_CLIP,
    frame: parseInt(params.get("frame") || "0", 10),
    width: parseInt(params.get("w") || "960", 10),
    height: parseInt(params.get("h") || "540", 10),
    autoplay: params.get("autoplay") !== "0",
  };
}

async function main() {
  const q = parseQuery();
  const container = document.getElementById("app");
  const hud = document.getElementById("hud");

  // Renderer.
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.setPixelRatio(1); // determinismo en capturas
  renderer.setSize(q.width, q.height);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  container.appendChild(renderer.domElement);

  // Escena, camara y luces.
  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x2a2630);

  const camera = new THREE.PerspectiveCamera(50, q.width / q.height, 0.1, 200);
  camera.position.set(0, 6, 14);
  camera.lookAt(0, 1.2, 0);

  const hemi = new THREE.HemisphereLight(0xffffff, 0xd9b36c, 0.7);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xfff8e0, 1.0);
  sun.position.set(5, 10, 5);
  sun.castShadow = true;
  sun.shadow.mapSize.set(1024, 1024);
  const d = 25;
  sun.shadow.camera.left = -d;
  sun.shadow.camera.right = d;
  sun.shadow.camera.top = d;
  sun.shadow.camera.bottom = -d;
  sun.shadow.camera.far = 60;
  scene.add(sun);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.target.set(0, 1.2, 0);
  controls.enableDamping = true;

  // Cancha y titere.
  const court = buildCourt();
  scene.add(court);

  const puppet = buildPuppet(null);
  scene.add(puppet.group);

  // Carga del clip (skeleton-clip@1).
  let frames = [];
  let fps = 30;
  let frameIndex = q.frame;

  function setFrame(n) {
    if (!frames.length) return;
    frameIndex = ((n % frames.length) + frames.length) % frames.length;
    const frame = frames[frameIndex];
    const joints = frame.joints ?? {};
    if (joints && Object.keys(joints).length) {
      puppet.update(joints);
      puppet.group.visible = true;
    } else {
      puppet.group.visible = false;
    }
    if (hud) {
      hud.textContent = `frame ${frameIndex}/${frames.length} · ${fps} fps`;
    }
  }

  async function loadClip(url) {
    const res = await fetch(url);
    if (!res.ok) throw new Error(`no se pudo cargar ${url}: ${res.status}`);
    const data = await res.json();
    const people = data.people ?? [];
    const first = people[0];
    frames = first?.frames ?? [];
    fps = data.fps ?? 30;
    if (frameIndex >= frames.length) frameIndex = 0;
    setFrame(frameIndex);
  }

  // Bucle de reproduccion (determinista: avanza 1 frame por tick a fps).
  let playing = q.autoplay;
  let lastTick = 0;
  const frameDuration = 1000 / 30; // ticks de animacion nominales

  function animate(now) {
    requestAnimationFrame(animate);
    if (playing && frames.length > 1) {
      const elapsed = now - lastTick;
      const target = Math.floor(elapsed / (1000 / fps));
      if (target >= 1) {
        setFrame(frameIndex + target);
        lastTick = now;
      }
    } else {
      lastTick = now;
    }
    controls.update();
    renderer.render(scene, camera);
  }

  // API determinista para scripts externos (render headless, Playwright, etc.).
  window.__pv = {
    ready: loadClip(q.clip),
    setFrame(n) {
      playing = false;
      setFrame(n);
    },
    play() {
      playing = true;
      lastTick = performance.now();
    },
    pause() {
      playing = false;
    },
    get frameCount() {
      return frames.length;
    },
    get frame() {
      return frameIndex;
    },
    get fps() {
      return fps;
    },
    captureDataURL() {
      renderer.render(scene, camera);
      return renderer.domElement.toDataURL("image/png");
    },
  };

  await window.__pv.ready;
  setFrame(frameIndex);
  requestAnimationFrame(animate);
  hud.textContent = `listo · ${frames.length} frames`;
}

main().catch((err) => {
  console.error(err);
  const hud = document.getElementById("hud");
  if (hud) hud.textContent = `error: ${err.message}`;
});
