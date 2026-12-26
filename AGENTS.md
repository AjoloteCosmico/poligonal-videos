# AGENTS.md: cómo continuar este proyecto

Para cualquier modelo de IA o persona que tome una tarea. Léelo completo antes de tocar algo.

## Qué es
Videos del juego de pelota mesoamericano con personajes y canchas 3D de pocos polígonos
(técnica de 2004, estética prehispánica urbana). Usos: series explicativas, promocionales e
historias cortas.

## Orden de lectura
1. `docs/ROADMAP.md`: tablero de estado. Aquí ves qué fase toca.
2. `docs/PLAN.md`: visión, reglas y arquitectura.
3. `docs/fases/FN-*.md`: la fase en la que vas a trabajar, **solo esa**.
4. Según la tarea: `docs/IDENTIDAD_VISUAL.md`, `docs/CAPTURA_MOVIMIENTO.md`,
   `docs/ESCENARIOS.md`, `docs/ESQUEMAS_V2.md`.

## Reglas de trabajo
1. Toma una tarea sin marcar de la fase activa. Respeta sus dependencias.
2. Una tarea = un cambio pequeño con su prueba.
3. Marca `[x]` solo si lo comprobaste, y anota debajo la evidencia (comando, archivo o imagen).
4. Toda fase deja algo **visible** en `showcase/FN/`. Sin eso no está terminada.
5. Las casillas marcadas **(humano)** las aprueba una persona. Una IA no las marca.
6. No cambies un esquema sin subir su versión y escribir un ADR.
7. Si una decisión es cara de revertir o falta un dato, anótalo en la sección "Bloqueos" del
   ROADMAP y pregunta. No inventes.
8. No subas videos originales, fotos de terceros, pesos de modelos ni llaves de API.
9. Antes de agregar un modelo o asset externo, registra su licencia en `docs/LICENCIAS.md`.
10. Los datos históricos que aparezcan en un video llevan fuente (ver F7).

## Comandos actuales
```bash
pip install -e ".[dev]"
pytest
ruff check .
python -m http.server 8000   # visor: /viewer/index.html
```
Los demás comandos que mencionan las fases **todavía no existen**; crearlos es parte de la tarea.
