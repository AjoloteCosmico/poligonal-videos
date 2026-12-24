// Titere low-poly: esqueleto visual construido con primitivas.
// Sigue el rig de 18 articulaciones / 17 huesos de instructivo_diseno.md (seccion 5).
import * as THREE from "three";
import { PALETTE } from "./court.js";

// Huesos que se dibujan como segmentos de extremidad (cada par origen->destino).
const LIMB_BONES = [
  ["left_shoulder", "left_elbow"],
  ["left_elbow", "left_wrist"],
  ["right_shoulder", "right_elbow"],
  ["right_elbow", "right_wrist"],
  ["left_hip", "left_knee"],
  ["left_knee", "left_ankle"],
  ["right_hip", "right_knee"],
  ["right_knee", "right_ankle"],
  ["left_ankle", "left_foot"],
  ["right_ankle", "right_foot"],
];

const UP = new THREE.Vector3(0, 1, 0);

function cylinder(radius, color) {
  const geo = new THREE.CylinderGeometry(radius, radius, 1, 6);
  const mat = new THREE.MeshStandardMaterial({ color, flatShading: true });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  return mesh;
}

function sphere(radius, color, detail = 0) {
  const geo = new THREE.IcosahedronGeometry(radius, detail);
  const mat = new THREE.MeshStandardMaterial({ color, flatShading: true });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  return mesh;
}

function cone(radius, height, color) {
  const geo = new THREE.ConeGeometry(radius, height, 5);
  const mat = new THREE.MeshStandardMaterial({ color, flatShading: true });
  const mesh = new THREE.Mesh(geo, mat);
  mesh.castShadow = true;
  return mesh;
}

// Colores por defecto de un personaje (character@1, paleta mexica).
const DEFAULT_COLORS = {
  skin: PALETTE.piel ?? 0xc98a5b,
  fabric: PALETTE.turquesa,
  feathers: PALETTE.jade,
  accent: PALETTE.oro,
  yoke: PALETTE.estuco,
};

function resolveColors(character) {
  const colors = { ...DEFAULT_COLORS, ...(character?.colors ?? {}) };
  return colors;
}

export function buildPuppet(character = null) {
  const group = new THREE.Group();
  const colors = resolveColors(character);

  // Cabeza (icosaedro detalle 0) + tocado de plumas.
  const head = sphere(0.14, colors.skin);
  const headAnchor = new THREE.Group();
  headAnchor.add(head);
  head.position.y = 0.05;

  // Penacho: plumas conicas sobre la cabeza.
  const featherCount = character?.headdress?.feathers ?? 5;
  const featherColor = character?.headdress?.feather_color
    ? parseInt(character.headdress.feather_color.replace("#", ""), 16)
    : colors.feathers;
  for (let i = 0; i < featherCount; i++) {
    const feather = cone(0.03, 0.35, featherColor);
    const angle = (i / featherCount) * Math.PI * 2;
    feather.position.set(Math.cos(angle) * 0.08, 0.22, Math.sin(angle) * 0.08);
    feather.rotation.z = Math.cos(angle) * 0.35;
    feather.rotation.x = Math.sin(angle) * 0.35;
    headAnchor.add(feather);
  }
  group.add(headAnchor);

  // Torso: prisma entre pelvis y pecho.
  const torso = cylinder(0.16, colors.fabric);
  torso.userData.bone = ["pelvis", "chest"];
  torso.userData.taper = 0.6; // mas ancho en hombros
  group.add(torso);

  // Extremidades (cilindros de 6 caras).
  const limbs = [];
  for (const [a, b] of LIMB_BONES) {
    const isLeg = a.includes("hip") || a.includes("knee") || a.includes("ankle");
    const color = isLeg ? colors.fabric : colors.skin;
    const mesh = cylinder(isLeg ? 0.06 : 0.045, color);
    mesh.userData.bone = [a, b];
    group.add(mesh);
    limbs.push(mesh);
  }

  // Manos y pies (cajas pequenas en las puntas).
  const hands = new THREE.Group();
  const feet = new THREE.Group();
  const handGeo = new THREE.BoxGeometry(0.09, 0.09, 0.12);
  const footGeo = new THREE.BoxGeometry(0.09, 0.06, 0.16);
  for (const side of ["left", "right"]) {
    const hand = new THREE.Mesh(handGeo, new THREE.MeshStandardMaterial({ color: colors.skin, flatShading: true }));
    hand.userData.joint = `${side}_wrist`;
    hands.add(hand);
    const foot = new THREE.Mesh(footGeo, new THREE.MeshStandardMaterial({ color: colors.yoke, flatShading: true }));
    foot.userData.joint = `${side}_foot`;
    feet.add(foot);
  }
  group.add(hands);
  group.add(feet);

  // Maxtlatl / taparrabos (caja en la pelvis) y yugo de cadera.
  const maxtlatl = new THREE.Mesh(
    new THREE.BoxGeometry(0.22, 0.1, 0.14),
    new THREE.MeshStandardMaterial({ color: colors.accent, flatShading: true }),
  );
  maxtlatl.userData.joint = "pelvis";
  group.add(maxtlatl);

  const parts = {
    head: headAnchor,
    torso,
    limbs,
    hands,
    feet,
    maxtlatl,
  };

  function update(joints) {
    // Cabeza.
    const h = joints.head;
    if (h) headAnchor.position.set(h[0], h[1] + 0.02, h[2]);

    // Torso y extremidades: colocar cilindro a lo largo del hueso.
    positionBone(torso, joints, torso.userData.taper);
    for (const mesh of limbs) {
      positionBone(mesh, joints, 1);
    }

    // Manos y pies: fijar a sus articulaciones.
    for (const mesh of hands.children) {
      const p = joints[mesh.userData.joint];
      if (p) mesh.position.set(p[0], p[1], p[2]);
    }
    for (const mesh of feet.children) {
      const p = joints[mesh.userData.joint];
      if (p) mesh.position.set(p[0], p[1] + 0.03, p[2]);
    }

    // Maxtlatl en la pelvis.
    const pelvis = joints.pelvis;
    if (pelvis) maxtlatl.position.set(pelvis[0], pelvis[1] - 0.02, pelvis[2]);
  }

  function positionBone(mesh, joints, taper) {
    const [aName, bName] = mesh.userData.bone;
    const a = joints[aName];
    const b = joints[bName];
    if (!a || !b) {
      mesh.visible = false;
      return;
    }
    mesh.visible = true;
    const pa = new THREE.Vector3(a[0], a[1], a[2]);
    const pb = new THREE.Vector3(b[0], b[1], b[2]);
    const dir = pb.clone().sub(pa);
    const length = dir.length();
    if (length < 1e-4) {
      mesh.visible = false;
      return;
    }
    const mid = pa.clone().add(pb).multiplyScalar(0.5);
    mesh.position.copy(mid);
    mesh.scale.set(1, length, 1);
    const q = new THREE.Quaternion().setFromUnitVectors(UP, dir.normalize());
    mesh.quaternion.copy(q);
  }

  return { group, update, parts };
}
