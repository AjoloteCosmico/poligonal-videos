# Plan del proyecto poligonal-videos

> **Versión 3.0** (25 de diciembre de 2026). Sustituye a la 2.0.
> Estado por fase: [`ROADMAP.md`](ROADMAP.md). Reglas para quien continúe: [`../AGENTS.md`](../AGENTS.md).

## 1. Visión
Un estudio pequeño para difundir el juego de pelota: series explicativas, promocionales e
historias cortas, en 9:16 y 16:9. Una persona sin código diseña personajes y escenas en el
navegador; una IA puede escribir un guion y llevarlo hasta el MP4; el render lo hace el equipo
técnico en sus computadoras.

## 2. Cambio de enfoque respecto a la 2.0
| Antes | Ahora |
| --- | --- |
| Todo video sale de un video real | Los videos alimentan una **biblioteca de movimientos** que se combina libremente |
| Color plano sin texturas | Técnica de 2004: malla continua, huesos, texturas pequeñas, niebla y color cálido |
| Sin audio ni pelota | Voz, subtítulos y pelota son parte del producto |
| Cancha programada a mano | Canchas descritas en JSON, generables a partir de fotos |
| Códice y relieve | Códice **urbano** (ver `IDENTIDAD_VISUAL.md`) |

## 3. Arquitectura

```text
videos ─▶ captura ─▶ motion@1 (biblioteca) ─┐
fotos  ─▶ IA/persona ─▶ court@1 ────────────┤
editor ─▶ character@2 + style@1 ────────────┼─▶ story@1 ─▶ visor ─▶ render ─▶ MP4
guion (persona o IA) ───────────────────────┘
```

Principios:
1. **JSON como contrato.** La IA y los editores escriben JSON; nunca mallas ni código.
2. **Constructores paramétricos.** El código convierte JSON en geometría.
3. **Determinismo.** El mismo JSON produce el mismo video.
4. **Todo se valida** con JSON Schema (`schemas/`) antes de renderizar.
5. **Todo se puede ver.** Cada objeto tiene una vista previa en imagen.
6. **Lo pesado corre local; editar corre en el navegador.**

## 4. Fases

| Fase | Nombre | Depende de | Lo visible al terminar |
| --- | --- | --- | --- |
| [F0](fases/F0-base.md) | Reparar la base y primer MP4 | — | MP4 y galería en línea |
| [F1](fases/F1-personaje.md) | Personaje de prueba y estilo | F0 | Giro 360° y comparativa |
| [F2](fases/F2-captura.md) | Capturar un golpe desde video | F0 | Video lado a lado con pelota |
| [F3](fases/F3-biblioteca.md) | Biblioteca de movimientos | F1, F2 | Catálogo animado |
| [F4](fases/F4-escenarios.md) | Canchas desde fotos | F1 | Foto junto a render |
| [F5](fases/F5-historias.md) | Guion, pelota y primer corto | F3, F4 | Reel de 15 s |
| [F6](fases/F6-editores-deploy.md) | Editores web para no técnicos | F5 | Sitio donde otros editan |
| [F7](fases/F7-series.md) | Voz, subtítulos y series | F5 | Episodio piloto |
| [F8](fases/F8-ia-autonoma.md) | Producción por IA | F7 | Video hecho desde una idea |

F1 y F2 pueden avanzar en paralelo y son los dos **riesgos mayores**: se prueban antes de
construir editores.

## 5. Definición de "terminada" (todas las fases)
- [ ] Sus casillas propias están marcadas con evidencia.
- [ ] `pytest` y `ruff check .` pasan.
- [ ] Hay una muestra en `showcase/FN/` con un `README.md` que dice cómo se generó.
- [ ] La documentación coincide con el código.
- [ ] **(humano)** El responsable vio la muestra y la aprobó.

## 6. Repositorio y publicación
Un solo repo, rama `main`, sin rama permanente de deploy. GitHub Actions publica en GitHub
Pages el visor, los editores y la galería. Ver `adr/0007-deploy.md`.

## 7. Riesgos
| Riesgo | Mitigación |
| --- | --- |
| La captura con cámara en movimiento sale temblorosa | Probar 5 clips en F2 antes de escalar; corrección manual de cuadros clave |
| La pelota no se detecta (chica, borrosa, tapada) | Marcado asistido; la física reconstruye la trayectoria |
| Licencias que impiden uso promocional | `LICENCIAS.md` obligatorio; ver `adr/0006-captura.md` |
| Sin GPU adecuada | Verificar en F2.1; alternativa MediaPipe de menor calidad |
| El estilo no convence | F1 se aprueba con comparativa antes de producir más assets |
| Errores históricos en material de difusión | Fuentes por dato y revisión humana |
| Personas grabadas sin permiso | Consentimiento registrado; solo se publican datos de movimiento autorizados |
| Apropiación de una tradición viva | Crédito y contacto con comunidades de ulama |

## 8. Fuera de alcance
Videojuego jugable, captura en tiempo real, reconstrucción arqueológica exacta y render en la nube.
