# Escenarios a partir de fotos

Sí, con JSON. La IA **no genera la malla**: mira las fotos y llena `court@1`; un constructor
escrito una vez crea la geometría. Así el resultado es ligero, editable en el navegador,
comparable en git y con estilo uniforme.

## 1. Fotos que se piden
4–8: cada extremo, ambos costados, una esquina en alto, detalles de marcador y textura; alguna
con una persona u objeto de medida conocida. Anotar lugar, fecha, autor y permiso.

## 2. Flujo
1. La IA identifica el tipo de cancha (en I, con o sin cabezales, con o sin marcadores).
2. Estima medidas usando la referencia de escala y marca cada una como `medida`, `estimada`
   o `inventada`.
3. Escribe `court.json`.
4. `validate` y `preview` desde la cámara de cada foto.
5. La IA compara render y foto, corrige (máximo 3 rondas).
6. Una persona ajusta en el editor y aprueba.

## 3. Reglas
- No inventar marcadores, templos ni relieves que no estén, salvo declararlo ficción.
- Medidas en metros; origen al centro; Z es el eje largo.
- Los detalles únicos (un relieve) van como textura pintada o pieza aparte (`props`).
- La fotogrametría queda como referencia opcional, no como flujo: produce mallas pesadas y con
  otro estilo.

## 4. Prompt para la IA
> Con estas fotos, produce un `court@1` válido según `ESQUEMAS_V2.md`. Indica para cada medida
> su origen y confianza. Lista lo que no se ve en las fotos y no lo inventes. Aplica
> `IDENTIDAD_VISUAL.md`.
