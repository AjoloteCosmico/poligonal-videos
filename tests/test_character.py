"""Pruebas del contrato character@2 (identidad y especificación de personaje)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from poligonal_videos.character import CHARACTER_SCHEMA, Character

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def _character_dict() -> dict:
    return {
        "schema": CHARACTER_SCHEMA,
        "id": "jugador-tepoz",
        "version": 1,
        "name": "Jugador de Tepoztlán",
        "references": [
            {"path": "referencias/tepox/frente.jpg", "view": "front", "license": "autorizado"}
        ],
        "observed": {"hair": "negro, recogido"},
        "inferred": [
            {"trait": "skin_tone", "value": "#c98a5b", "confidence": 0.6}
        ],
        "decisions": {"stylization": "low-poly 2004"},
        "doubts": ["¿lleva arete en la oreja izquierda?"],
        "appearance": {
            "culture": "mexica",
            "colors": {"skin": "#c98a5b"},
            "wardrobe": {"maxtlatl": True},
            "headdress": {"feathers": 6, "glyph": "ollin"},
            "glyph": "ollin",
        },
        "generation": {"template": "player_base", "generator_version": "0.1.0"},
        "assets": {"blend": "assets/jugador-tepoz_v1.blend", "glb": "assets/jugador-tepoz_v1.glb"},
        "animations": ["idle"],
        "voice": "voz_jugador_tepox",
        "continuity": {"team": "tepoztlan"},
    }


def test_character_roundtrip():
    character = Character.from_dict(_character_dict())
    assert character.id == "jugador-tepoz"
    assert character.name == "Jugador de Tepoztlán"
    assert character.appearance.culture == "mexica"
    assert character.generation is not None
    assert character.generation.template == "player_base"
    again = Character.from_dict(character.to_dict())
    assert again.id == character.id
    assert again.appearance.glyph == "ollin"
    assert again.inferred[0].confidence == 0.6


def test_character_rejects_wrong_schema():
    data = _character_dict()
    data["schema"] = "poligonal-videos/character@1"
    with pytest.raises(ValueError):
        Character.from_dict(data)


def test_character_rejects_bad_id():
    data = _character_dict()
    data["id"] = "Jugador Tepoz"
    with pytest.raises(ValueError):
        Character.from_dict(data)


def test_character_rejects_bad_version():
    data = _character_dict()
    data["version"] = 0
    with pytest.raises(ValueError):
        Character.from_dict(data)


def test_character_rejects_missing_name():
    data = _character_dict()
    del data["name"]
    with pytest.raises(ValueError):
        Character.from_dict(data)


def test_character_rejects_bad_culture():
    data = _character_dict()
    data["appearance"]["culture"] = "romana"
    with pytest.raises(ValueError):
        Character.from_dict(data)


def test_character_rejects_bad_color():
    data = _character_dict()
    data["appearance"]["colors"]["skin"] = "c98a5b"
    with pytest.raises(ValueError):
        Character.from_dict(data)


def test_character_rejects_bad_headdress_feathers():
    data = _character_dict()
    data["appearance"]["headdress"]["feathers"] = 9
    with pytest.raises(ValueError):
        Character.from_dict(data)


def test_character_rejects_bad_glyph():
    data = _character_dict()
    data["appearance"]["glyph"] = "anubis"
    with pytest.raises(ValueError):
        Character.from_dict(data)


def test_character_rejects_bad_confidence():
    data = _character_dict()
    data["inferred"][0]["confidence"] = 1.5
    with pytest.raises(ValueError):
        Character.from_dict(data)


def test_character_rejects_unknown_wardrobe():
    data = _character_dict()
    data["appearance"]["wardrobe"]["capa"] = True
    with pytest.raises(ValueError):
        Character.from_dict(data)


def test_character_accepts_valid_mandatory_features():
    data = _character_dict()
    data["decisions"]["mandatory_features"] = ["skull_mask", "dreadlocks", "beard", "headpiece"]
    character = Character.from_dict(data)
    assert character.decisions["mandatory_features"] == [
        "skull_mask",
        "dreadlocks",
        "beard",
        "headpiece",
    ]


def test_character_rejects_unknown_mandatory_feature():
    data = _character_dict()
    data["decisions"]["mandatory_features"] = ["skull_mask", "alas"]
    with pytest.raises(ValueError):
        Character.from_dict(data)


def test_character_rejects_nonlist_mandatory_features():
    data = _character_dict()
    data["decisions"]["mandatory_features"] = "skull_mask"
    with pytest.raises(ValueError):
        Character.from_dict(data)


def test_character_loads_example():
    path = EXAMPLES / "character_sample.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    character = Character.from_dict(data)
    assert character.schema == CHARACTER_SCHEMA
    assert character.references[0].view == "front"
    assert character.inferred[0].trait == "skin_tone"
    # El ejemplo completo debe sobrevivir un roundtrip sin perder identidad.
    assert Character.from_dict(character.to_dict()).id == character.id


def test_character_minimal_is_valid():
    data = {
        "schema": CHARACTER_SCHEMA,
        "id": "jugador-x",
        "version": 1,
        "name": "Jugador X",
    }
    character = Character.from_dict(data)
    assert character.references == []
    assert character.appearance.colors == {}
    assert character.generation is None
    assert character.assets is None
