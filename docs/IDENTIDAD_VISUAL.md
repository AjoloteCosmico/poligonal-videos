# Identidad visual: "Códice de barrio"

Para toda persona o IA que diseñe personajes, canchas, rótulos o videos. Es una propuesta 1.0:
se confirma con los bocetos de F1. Si contradice a `instructivo_diseno.md` en estética, manda
este archivo.

## 1. La idea en una frase
Un códice que salió a la calle: atletas urbanos mexas con la actitud de una cascarita de barrio,
dibujados como un videojuego de 2004, siempre hay un toque hip hop, priorizando siempre atavios con rasgos sacados directamente de referencias arqueologicas aprobadas en la carpeta `ref/`.

## 2. Tres capas que no se confunden
| Capa | Qué aporta | Regla |
| --- | --- | --- |
| **Historia** | Cancha, equipo, pelota, iconografía | Con fuente; se declara la cultura |
| **Calle** | Actitud, encuadre, rótulo, color | Es estilización y se nota; caligrafía y hip-hop |
| **Técnica 2004** | Cómo se renderiza | Parametrizada en `style@1` |

## 3. Base histórica
- Pelota de hule macizo, hasta unos 3 kg; golpe sobre todo de cadera; equipos de 1 a 7; yugos,
  rodilleras y protectores de manos. Fuente: INAH,
  https://lugares.inah.gob.mx/es/fut-cultura/juego-pelota
- Hubo variantes (antebrazo, manopla, bastón): no mezclarlas en una misma jugada.
- El ulama sigue vivo en Sinaloa (cadera, antebrazo y mazo). Fuente:
  https://www.inah.gob.mx/images/boletines/2026/79/Boletin_79.pdf
- Cada episodio declara su referencia (p. ej. Clásico maya, Centro de Veracruz, mexica o ulama
  actual). La fantasía que mezcle culturas se rotula como ficción.

## 4. Técnica (look 2004)
| Parámetro | Valor inicial |
| --- | --- |
| Personaje | cuerpo ≤ 5,000 triángulos (≤ 8,000 con atavíos), malla continua con proporciones humanas realistas |
| Textura | 512×512, pintada a mano, con ojeras y sombras dibujadas |
| Sombreado | suave; sombra de contacto redonda y simple |
| Luz | sol bajo cálido + relleno violeta |
| Atmósfera | niebla anaranjada, horizonte lavado |
| Color | contraste medio-alto, altas luces cálidas, sombras azul-violeta |
| Imagen | render interno bajo y escalado; grano muy leve |
| Cámara | ligeramente gran angular, baja |

## 5. Paleta
| Nombre | Hex | Uso |
| --- | --- | --- |
| Obsidiana | `#1b1720` | contornos, texto, hule |
| Hueso | `#f0e6d2` | tela, rótulos |
| Grana | `#b3263a` | equipo A, impacto |
| Azul maya | `#3a86a8` | equipo B |
| Jade | `#1f8a62` | joyería, plumas |
| Cempasúchil | `#f28c28` | atardecer, acentos |
| Oro | `#e0a83a` | marcadores, logros |
| Estuco | `#a8452f` | arquitectura |
| Arena | `#d2ab6a` | suelo |
| Violeta noche | `#3d2b5a` | sombras, cielo |

Regla 60/30/10: piedra y arena / color de equipo / acento. Los equipos se distinguen también por
forma (tocado, patrón), no solo por color.

## 6. Personajes
- Cuerpo de atleta real: cadera y muslos fuertes; nada de héroe inflado.
- Anatomía realista (base MakeHuman); lo estilizado son la textura, el color, los atavíos y la
  actitud, no las proporciones. Ver `ESQUELETO_PARAMETRIZABLE.md`.
- Diversidad de edades, complexiones y tonos de piel morena; incluir jugadoras, rotuladas según
  el contexto (hoy juegan; no afirmar cosas del pasado sin fuente).
- Silueta primero: un rasgo grande por personaje (tocado, peinado, yugo).
- Capa urbana: pintura corporal con trazo de esténcil, numeración mesoamericana de puntos y
  barras como dorsal, apodos, gestos y poses de cancha.
- Nada de ropa moderna en escenas declaradas históricas; en "ficción urbana" sí.

## 7. Canchas
Piedra con desgaste, estuco despintado, restos de pigmento, humo de copal, mantas, público en los
taludes. En versión urbana: muro pintado, lámparas, malla y barrio al fondo, sin marcas reales.

## 8. Rótulos y movimiento
- Títulos como sello o cartel pegado; bloques gruesos; glifo simplificado de acompañante.
- Tipografías libres (registrar en `LICENCIAS.md`); máximo dos.
- Nombres de jugada como placa al impactar.
- Cortes al ritmo del golpe; congelado de 4–6 cuadros + sacudida leve en el impacto.
- Zona segura en 9:16: no poner texto en el 15 % superior ni el 20 % inferior.

## 9. Prohibido
- Copiar logos, tipografías, interfaz, personajes o nombres de GTA u otra franquicia. Se toma la
  **época técnica**, no la marca.
- Sangre o sacrificio como gancho.
- Penachos genéricos de disfraz, "tribal" inventado, glifos sin significado.
- Presentar ficción como hecho.

## 10. Lista de revisión de un asset
- [ ] ¿Se reconoce en miniatura?
- [ ] ¿Declara cultura o ficción?
- [ ] ¿Usa la paleta?
- [ ] ¿Cumple el presupuesto?
- [ ] ¿Tiene la capa de calle sin tapar la histórica?
- [ ] ¿Evita todo lo prohibido?

## 11. Prompt base para otra IA
> Diseña [personaje|cancha] para "Códice de barrio". Lee `IDENTIDAD_VISUAL.md` y
> `ESQUEMAS_V2.md`. Declara la referencia cultural, entrega solo JSON válido, marca qué es
> histórico (con fuente) y qué es estilización, y revisa la lista del punto 10.
