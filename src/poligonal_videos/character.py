"""Contrato `character@2`: identidad y especificación de un personaje 3D.

Describe la intención de un personaje sin almacenar vértices ni código: rasgos
observados e inferidos, decisiones artísticas, apariencia paramétrica, referencias
autorizadas, decisión de generación y activos asociados (GLB/.blend). Un generador
versionado convierte esta especificación en geometría.

El campo `schema` identifica la versión. Los colores son hex de 6 dígitos; los
valores enumerados (cultura, glifos, vistas) se validan para detectar errores
temprano, en la línea de `pose-clip@1` y `skeleton-clip@1`.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

CHARACTER_SCHEMA = "poligonal-videos/character@2"

# Valores enumerados compartidos con character@1 / instructivo_diseno.md.
VALID_CULTURES = frozenset({"mexica", "maya", "totonaca"})
VALID_GLYPHS = frozenset(
    {
        "ollin",
        "calli",
        "atl",
        "coatl",
        "quetzal",
        "cuauhtli",
        "ocelotl",
        "xitlali",
        "tonalli",
    }
)
VALID_VIEWS = frozenset({"front", "side", "back", "three_quarter"})
VALID_WARDROBE = frozenset(
    {"maxtlatl", "yoke", "sandalias", "pectoral", "headpiece", "armbands"}
)
# Rasgos de silueta que el generador debe construir de forma obligatoria cuando
# aparecen en `decisions.mandatory_features` (no son piezas de vestuario opcionales,
# sino rasgos de identidad que no pueden omitirse).
VALID_MANDATORY_FEATURES = frozenset(
    {"skull_mask", "dreadlocks", "beard", "headpiece"}
)

_HEX_COLOR = re.compile(r"^#[0-9a-fA-F]{6}$")
_ID = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _is_hex_color(value: Any) -> bool:
    return isinstance(value, str) and bool(_HEX_COLOR.match(value))


@dataclass
class Reference:
    """Una imagen autorizada del personaje (no se versiona en el repo)."""

    path: str
    view: str
    license: str | None = None
    source: str | None = None


@dataclass
class InferredTrait:
    """Un rasgo no observable directamente en la foto, con nivel de confianza."""

    trait: str
    value: str
    confidence: float
    note: str | None = None


@dataclass
class Appearance:
    """Apariencia paramétrica (estilo low-poly 2004), separada de la identidad."""

    culture: str | None = None
    proportions: dict[str, float] = field(default_factory=dict)
    colors: dict[str, str] = field(default_factory=dict)
    wardrobe: dict[str, bool] = field(default_factory=dict)
    headdress: dict[str, Any] | None = None
    glyph: str | None = None


@dataclass
class Generation:
    """Decisión de generación: plantilla y versión del generador Blender."""

    template: str
    generator_version: str
    params: dict[str, Any] = field(default_factory=dict)


@dataclass
class Assets:
    """Activos asociados: fuente editable (.blend) y entregable (GLB)."""

    blend: str | None = None
    glb: str | None = None


@dataclass
class Character:
    """Especificación versionada de un personaje 3D."""

    id: str
    version: int
    name: str
    references: list[Reference] = field(default_factory=list)
    observed: dict[str, Any] = field(default_factory=dict)
    inferred: list[InferredTrait] = field(default_factory=list)
    decisions: dict[str, Any] = field(default_factory=dict)
    doubts: list[str] = field(default_factory=list)
    appearance: Appearance = field(default_factory=Appearance)
    generation: Generation | None = None
    assets: Assets | None = None
    animations: list[str] = field(default_factory=list)
    voice: str | None = None
    continuity: dict[str, Any] = field(default_factory=dict)
    schema: str = CHARACTER_SCHEMA

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "id": self.id,
            "version": self.version,
            "name": self.name,
            "references": [
                {
                    "path": r.path,
                    "view": r.view,
                    **({"license": r.license} if r.license else {}),
                    **({"source": r.source} if r.source else {}),
                }
                for r in self.references
            ],
            "observed": self.observed,
            "inferred": [
                {
                    "trait": t.trait,
                    "value": t.value,
                    "confidence": t.confidence,
                    **({"note": t.note} if t.note else {}),
                }
                for t in self.inferred
            ],
            "decisions": self.decisions,
            "doubts": self.doubts,
            "appearance": {
                **({"culture": self.appearance.culture} if self.appearance.culture else {}),
                **(
                    {"proportions": self.appearance.proportions}
                    if self.appearance.proportions
                    else {}
                ),
                **({"colors": self.appearance.colors} if self.appearance.colors else {}),
                **(
                    {"wardrobe": self.appearance.wardrobe}
                    if self.appearance.wardrobe
                    else {}
                ),
                **(
                    {"headdress": self.appearance.headdress}
                    if self.appearance.headdress is not None
                    else {}
                ),
                **({"glyph": self.appearance.glyph} if self.appearance.glyph else {}),
            },
            **(
                {
                    "generation": {
                        "template": self.generation.template,
                        "generator_version": self.generation.generator_version,
                        "params": self.generation.params,
                    }
                }
                if self.generation
                else {}
            ),
            **(
                {
                    "assets": {
                        **({"blend": self.assets.blend} if self.assets.blend else {}),
                        **({"glb": self.assets.glb} if self.assets.glb else {}),
                    }
                }
                if self.assets
                else {}
            ),
            "animations": self.animations,
            **({"voice": self.voice} if self.voice else {}),
            "continuity": self.continuity,
        }

    @classmethod
    def from_dict(cls, data: Any) -> Character:
        if not isinstance(data, dict):
            raise ValueError("character@2 inválido: se esperaba un objeto JSON")
        schema = data.get("schema")
        if schema != CHARACTER_SCHEMA:
            raise ValueError(
                f"schema no soportado: {schema!r} (se esperaba {CHARACTER_SCHEMA!r})"
            )

        character_id = data.get("id")
        if not isinstance(character_id, str) or not _ID.match(character_id):
            raise ValueError("character@2 inválido: 'id' debe ser kebab-case (ej. jugador-tepoz)")

        version = data.get("version")
        if not isinstance(version, int) or isinstance(version, bool) or version < 1:
            raise ValueError("character@2 inválido: 'version' debe ser un entero >= 1")

        name = data.get("name")
        if not isinstance(name, str) or not name.strip():
            raise ValueError("character@2 inválido: 'name' (visible) es obligatorio")

        references = _parse_references(data.get("references", []))
        inferred = _parse_inferred(data.get("inferred", []))
        appearance = _parse_appearance(data.get("appearance", {}))
        decisions = _parse_decisions(data.get("decisions", {}))

        generation = None
        if data.get("generation") is not None:
            generation = _parse_generation(data["generation"])

        assets = None
        if data.get("assets") is not None:
            assets = _parse_assets(data["assets"])

        animations = data.get("animations", [])
        if not isinstance(animations, list) or not all(isinstance(a, str) for a in animations):
            raise ValueError("character@2 inválido: 'animations' debe ser una lista de strings")

        voice = data.get("voice")
        if voice is not None and not isinstance(voice, str):
            raise ValueError("character@2 inválido: 'voice' debe ser un string")

        return cls(
            id=character_id,
            version=version,
            name=name.strip(),
            references=references,
            observed=data.get("observed", {}) if isinstance(data.get("observed"), dict) else {},
            inferred=inferred,
            decisions=decisions,
            doubts=data.get("doubts", [])
            if isinstance(data.get("doubts"), list)
            else [],
            appearance=appearance,
            generation=generation,
            assets=assets,
            animations=animations,
            voice=voice,
            continuity=data.get("continuity", {})
            if isinstance(data.get("continuity"), dict)
            else {},
        )


def _parse_references(raw: Any) -> list[Reference]:
    if not isinstance(raw, list):
        raise ValueError("character@2 inválido: 'references' debe ser una lista")
    refs: list[Reference] = []
    for i, item in enumerate(raw):
        if not isinstance(item, dict) or not isinstance(item.get("path"), str):
            raise ValueError(f"references[{i}]: falta 'path' (string)")
        view = item.get("view", "front")
        if view not in VALID_VIEWS:
            raise ValueError(f"references[{i}]: vista desconocida {view!r}")
        refs.append(
            Reference(
                path=item["path"],
                view=view,
                license=item.get("license"),
                source=item.get("source"),
            )
        )
    return refs


def _parse_decisions(raw: Any) -> dict[str, Any]:
    """Valida `decisions` (dict libre) y tipa `mandatory_features` como rasgos de silueta."""
    if not isinstance(raw, dict):
        raise ValueError("character@2 inválido: 'decisions' debe ser un objeto")
    mandatory = raw.get("mandatory_features", [])
    if not isinstance(mandatory, list) or not all(isinstance(f, str) for f in mandatory):
        raise ValueError(
            "character@2 inválido: 'decisions.mandatory_features' debe ser una lista de strings"
        )
    for feature in mandatory:
        if feature not in VALID_MANDATORY_FEATURES:
            raise ValueError(
                f"decisions.mandatory_features: rasgo desconocido {feature!r} "
                f"(válidos: {sorted(VALID_MANDATORY_FEATURES)})"
            )
    return raw


def _parse_inferred(raw: Any) -> list[InferredTrait]:
    if not isinstance(raw, list):
        raise ValueError("character@2 inválido: 'inferred' debe ser una lista")
    traits: list[InferredTrait] = []
    for i, item in enumerate(raw):
        if not isinstance(item, dict):
            raise ValueError(f"inferred[{i}]: debe ser un objeto")
        trait = item.get("trait")
        value = item.get("value")
        if not isinstance(trait, str) or not isinstance(value, str):
            raise ValueError(f"inferred[{i}]: 'trait' y 'value' deben ser strings")
        confidence = item.get("confidence", 0.0)
        if not isinstance(confidence, (int, float)) or not 0.0 <= confidence <= 1.0:
            raise ValueError(f"inferred[{i}]: 'confidence' debe estar en [0,1]")
        traits.append(
            InferredTrait(
                trait=trait,
                value=value,
                confidence=float(confidence),
                note=item.get("note"),
            )
        )
    return traits


def _parse_appearance(raw: Any) -> Appearance:
    if not isinstance(raw, dict):
        raise ValueError("character@2 inválido: 'appearance' debe ser un objeto")

    culture = raw.get("culture")
    if culture is not None and culture not in VALID_CULTURES:
        raise ValueError(f"appearance.culture desconocida: {culture!r}")

    colors = raw.get("colors", {})
    if not isinstance(colors, dict):
        raise ValueError("appearance.colors debe ser un objeto")
    for key, value in colors.items():
        if not _is_hex_color(value):
            raise ValueError(f"appearance.colors.{key} debe ser hex de 6 dígitos: {value!r}")

    wardrobe = raw.get("wardrobe", {})
    if not isinstance(wardrobe, dict):
        raise ValueError("appearance.wardrobe debe ser un objeto")
    for key, value in wardrobe.items():
        if key not in VALID_WARDROBE:
            raise ValueError(f"appearance.wardrobe.{key} no es una pieza válida")
        if not isinstance(value, bool):
            raise ValueError(f"appearance.wardrobe.{key} debe ser booleano")

    headdress = raw.get("headdress")
    if headdress is not None:
        if not isinstance(headdress, dict):
            raise ValueError("appearance.headdress debe ser un objeto")
        feathers = headdress.get("feathers")
        if feathers is not None and (not isinstance(feathers, int) or not 5 <= feathers <= 7):
            raise ValueError("appearance.headdress.feathers debe estar en [5,7]")

    glyph = raw.get("glyph")
    if glyph is not None and glyph not in VALID_GLYPHS:
        raise ValueError(f"appearance.glyph desconocido: {glyph!r}")

    proportions = raw.get("proportions", {})
    if not isinstance(proportions, dict):
        raise ValueError("appearance.proportions debe ser un objeto")

    return Appearance(
        culture=culture,
        proportions=proportions,
        colors=colors,
        wardrobe=wardrobe,
        headdress=headdress,
        glyph=glyph,
    )


def _parse_generation(raw: Any) -> Generation:
    if not isinstance(raw, dict) or not isinstance(raw.get("template"), str):
        raise ValueError("generation: 'template' (string) es obligatorio")
    if not isinstance(raw.get("generator_version"), str):
        raise ValueError("generation: 'generator_version' (string) es obligatorio")
    params = raw.get("params", {})
    if not isinstance(params, dict):
        raise ValueError("generation.params debe ser un objeto")
    return Generation(
        template=raw["template"],
        generator_version=raw["generator_version"],
        params=params,
    )


def _parse_assets(raw: Any) -> Assets:
    if not isinstance(raw, dict):
        raise ValueError("assets debe ser un objeto")
    return Assets(blend=raw.get("blend"), glb=raw.get("glb"))
