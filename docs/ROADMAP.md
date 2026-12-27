# Roadmap: tablero de estado

Actualizado: 2026-12-26. La visión está en [PLAN.md](PLAN.md) y el diseño de producción en [PRODUCCION_NARRATIVA.md](PRODUCCION_NARRATIVA.md).

**Fase activa: F0 → F1.** No se inicia el primer episodio hasta completar los cimientos de personajes, escenarios, animación, narrativa y audio.

| Fase | Estado | Entregable verificable | Bloquea |
| --- | --- | --- | --- |
| F0 Base técnica | 🟨 en curso | Instalación reproducible, CLI base, validadores, visor y render técnico de prueba | Todas |
| F1 Estudio de personajes | 🟨 en curso | Especificación desde fotos, generación Blender, rig, GLB, visor 360° y aprobación | F2, F3, F4 |
| F2 Estudio de escenarios | ⬜ pendiente | Escenario editable, utilería, GLB, cámaras de referencia y aprobación | F4 |
| F3 Biblioteca de animaciones | ⬜ pendiente | Clips reutilizables y catálogo por rig; captura MediaPipe opcional | F4 |
| F4 Motor narrativo | ⬜ pendiente | story@1, validación, timeline, planos, acciones y cámaras | F5 |
| F5 Audio y render de episodio | ⬜ pendiente | Voces persistentes, música/SFX, subtítulos y pipeline MP4 | F6 |
| F6 Primer episodio | ⬜ bloqueado por F1–F5 | Dos personajes aprobados, escenario aprobado, historia y un comando reproducible | F7 |
| F7 Producción por lotes | ⬜ pendiente | Cola de render, manifiestos, recuperación y continuidad de serie | F8 |
| F8 IA asistida | ⬜ pendiente | Propuestas de personajes/escenarios/historias con validación y aprobación humana | — |

Estados: ⬜ pendiente · 🟨 en curso · 🟦 esperando aprobación humana · ✅ aprobada · ⛔ bloqueada.

## Reglas de avance

- No marcar una fase como terminada por tener solo documentación o un prototipo aislado.
- Cada fase debe producir evidencia funcional y visual en showcase/FN/.
- Las aprobaciones de apariencia, identidad y calidad corresponden a una persona.
- F6 no se adelanta: el primer video es consecuencia de una base aprobada, no un atajo para construirla.
- No crear ramas adicionales: el desarrollo continúa sobre main.

## Hardware de producción

Inventario de la máquina de render (levantado 2026-12-26):

| Componente | Valor |
| --- | --- |
| Sistema operativo | Windows 11 Pro (build 26300), 64 bits |
| CPU | Intel Core i5-14400F, 10 núcleos / 16 hilos |
| GPU | AMD Radeon RX 9060 (RDNA4) — VRAM por confirmar |
| RAM | ~16 GB |
| Python | 3.12.5 |
| FFmpeg | presente (gyan.dev essentials) |
| Git LFS | 3.7.1 |
| Blender | 5.3.1 (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`) |

## Bloqueos y decisiones pendientes

- [x] Inventario de sistema operativo, GPU y VRAM de las computadoras de producción (ver arriba; VRAM de la RX 9060 por confirmar).
- [x] Instalar Blender (necesario para F1: generación, rig y exportación GLB). Instalado 5.3.1; `bpy` verificado en modo headless.
- [x] Reconciliar `docs/fases/FN-*.md` con el roadmap vigente: la numeración de fases cambió (ver bitácora).
- [ ] Elegir estrategia técnica de generación 3D asistida por IA y validar licencias antes de adoptarla.
- [ ] Determinar si se usará TTS local, remoto o ambos; comparar calidad, costo y derechos de uso.
- [ ] Definir ubicación privada de fotografías y referencias personales. (Hay 4 fotos autorizadas de un jugador en `ref/jugador1/`; permanecen sin versionar por la regla 9.)
- [ ] Elegir escenario y personajes iniciales para la primera producción.
- [ ] Confirmar licencias de modelos, texturas, animaciones, música y tipografías.
- [ ] Identificar quién aprueba referencias históricas/culturales cuando el contenido lo requiera.

## Cambio de rumbo en F1

El cuerpo generado por script no sirve. F1 usa MakeHuman/MPFB
([ESQUELETO_PARAMETRIZABLE.md](ESQUELETO_PARAMETRIZABLE.md), ADR-0009). Siguiente paso: F1.4a.

- [ ] Confirmar que MPFB funciona en Blender 5.3.1.
- [ ] Encontrar o hacer la malla de baja densidad que conserve los morfos.

## Bitácora

| Fecha | Quién | Qué |
| --- | --- | --- |
| 2026-12-25 | Claude | Plan 3.0, identidad visual y diseño de captura y escenarios. Sin cambios de código. |
| 2026-12-26 | ChatGPT | Reestructuración documental hacia estudio de personajes, Blender como autoría 3D, escenarios, motor narrativo y producción por comando. Sin cambios de código. |
| 2026-12-26 | Copilot | Verificación de F0: 23/23 pruebas verdes y ruff limpio; corregido test de animación del demo y anotación de tipo en `render.py`. Inventario de hardware (RX 9060, sin Blender). Detectada discrepancia de numeración entre `docs/fases/` y el roadmap. |
| 2026-12-26 | Copilot | Inicio de F1: reescrito `F1-personaje.md` al nuevo "Estudio de personajes" e implementado el contrato `character@2` (`src/poligonal_videos/character.py`) con ejemplo, 13 pruebas y validación. Reconciliada la numeración de `docs/fases/` con el roadmap (F2 escenarios, F3 animaciones, F4 narrativo, F5 audio/render, F6 episodio, F7 producción, F8 IA asistida; eliminados captura y editores como fases independientes). |
| 2026-12-26 | Copilot | Blender 5.3.1 instalado y verificado en modo headless (`bpy` 5.3.1). Detectados 3 videos de referencia en `inputs/` (gitignored). Añadidos ejemplos `character_mexica.json` y `character_maya.json`. Correcciones F0.9/F0.10: README (18 articulaciones, enlace ADR), `docs/LICENCIAS.md` y referencia rota a `instructivo_diseno.md` en DATA_FORMAT. Documentado `character@2` implementado en DATA_FORMAT §8. |
| 2026-12-26 | Copilot | F1.7 visor 360° de personajes: `viewer/character.html` (órbita, zoom, vistas frontal/lateral/trasera/tres cuartos, pose neutral, idle, comparación `?a=&b=`). `buildPuppet` ahora lee `appearance` de `character@2` y activa vestuario (maxtlatl, yugo, sandalias, pectoral, brazaletes, tocado). Pruebas `tests/test_viewer.py`. Evidencia renderizada en `showcase/F1/`. Decisión de versionado: artefactos de `showcase/` se versionan vía Git LFS. |
| 2026-12-26 | Copilot | F1.4 generador versionado: `src/poligonal_videos/generator.py` (malla `character-mesh@1` determinista, 1 886 triángulos, 18 grupos de peso), driver Blender `blender/generate_character.py` (malla + armature 17 huesos + `.blend` + GLB + render front/side/back), comando CLI `generate` con resolución automática de Blender. Rasgos obligatorios leídos de `decisions.mandatory_features` (máscara de cráneo, rastas, barba, tocado). 45 pruebas verdes, ruff limpio. Primera rebanada: topología no soldada aún. Evidencia `showcase/F1/jugador1_generated_*.png` y fuentes versionadas en `assets/characters/jugador1/`. |
| 2026-12-26 | Copilot | `mandatory_features` formalizado en el contrato `character@2` (lista validada contra `{skull_mask, dreadlocks, beard, headpiece}`). Corregida la cámara de render (apuntaba a la espalda; ahora frontal/lateral/trasera + primer plano de cabeza muestran la máscara de cráneo y las rastas). Materiales migrados a nodos Principled BSDF (sin deprecación). 49 pruebas, ruff limpio. Commit `9ec99b9`. |
| 2026-12-26 | Copilot | F1.5 materiales y atlas de textura: `src/poligonal_videos/texture.py` (atlas 256×256 determinista, celda por material, sombreado "pintado a mano" + grano + contorno, PNG con stdlib). UVs empaquetadas por celda en la malla; esquema `character-mesh@1` → `@2` con ADR-0008. Driver Blender carga el atlas y lo conecta al Principled BSDF. Comando `generate` emite `<id>.atlas.png` junto al mesh. 56 pruebas, ruff limpio. Evidencia `showcase/F1/jugador1_atlas.png` y `jugador1_generated_*.png` actualizadas. |
| 2026-12-27 | Claude | Revisión de F1: visor sin GLB, armature sin jerarquía, malla de tubos. Plan de cuerpo MPFB y retargeting MediaPipe. Sin cambios de código. |
