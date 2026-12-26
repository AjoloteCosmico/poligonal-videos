# Assets de personajes (fuentes versionadas)

Cada personaje vive en `assets/characters/<id>/` y contiene la fuente editable y el
intercambio generado a partir de un `character@2`:

- `<id>.blend` — fuente editable de Blender (malla + armature), versionada vía Git LFS.
- `<id>.glb` — formato de intercambio/ejecución (visor Three.js), versionado vía Git LFS.
- `<id>.atlas.png` — atlas de textura 256×256 (una celda por material), fuente del color
  de cada pieza.

Estos archivos se (re)generan con:

```bash
poligonal-videos generate examples/character_<id>.json -o out --glb --render
```

y luego se copian manualmente a `assets/characters/<id>/` antes de versionar. La
especificación `character@2` vive en `examples/` y es la única fuente declarativa de
verdad para el diseño; los archivos de `assets/` son derivados reproducibles.

No se suben aquí fotos ni referencias personales (regla 9 de AGENTS.md): las
referencias autorizadas permanecen en `ref/<id>/` sin versionar.
