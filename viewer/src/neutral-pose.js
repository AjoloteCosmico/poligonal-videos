// Pose neutral (A-pose) del rig de 18 articulaciones, para inspección de personajes.
// Coordenadas en metros: Y arriba, pies en y=0, altura de cabeza ~1.70 m.
// Coincide con las proporciones del títere de demo (src/poligonal_videos/demo.py).
export const NEUTRAL_POSE = {
  pelvis: [0.0, 0.95, 0.0],
  chest: [0.0, 1.35, 0.0],
  neck: [0.0, 1.55, 0.0],
  head: [0.0, 1.7, 0.0],
  left_shoulder: [-0.28, 1.38, 0.0],
  left_elbow: [-0.42, 1.03, 0.0],
  left_wrist: [-0.46, 0.75, 0.0],
  right_shoulder: [0.28, 1.38, 0.0],
  right_elbow: [0.42, 1.03, 0.0],
  right_wrist: [0.46, 0.75, 0.0],
  left_hip: [-0.12, 0.95, 0.0],
  left_knee: [-0.13, 0.48, 0.0],
  left_ankle: [-0.14, 0.06, 0.0],
  left_foot: [-0.14, 0.0, 0.12],
  right_hip: [0.12, 0.95, 0.0],
  right_knee: [0.13, 0.48, 0.0],
  right_ankle: [0.14, 0.06, 0.0],
  right_foot: [0.14, 0.0, 0.12],
};
