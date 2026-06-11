"""Testes dos schemas pydantic e do utilitário color_rgba (TDD — seção 4.1 de E1)."""
import pytest
from pydantic import ValidationError

from core.schemas import (
    BoxPart,
    CylinderPart,
    EnemyDef,
    LevelDef,
    ModelDef,
    SpherePart,
    color_rgba,
)


# ---------------------------------------------------------------------------
# Partes — defaults e validações
# ---------------------------------------------------------------------------

def test_box_minima_aplica_defaults():
    part = BoxPart(shape="box", size=(1.0, 1.0, 1.0))
    assert part.pos == (0.0, 0.0, 0.0)
    assert part.rot == (0.0, 0.0, 0.0)
    assert part.color == "#808080"


def test_pos_exige_tres_componentes():
    with pytest.raises(ValidationError) as exc_info:
        BoxPart(shape="box", size=(1.0, 1.0, 1.0), pos=(1.0, 2.0))
    locs = [e["loc"] for e in exc_info.value.errors()]
    assert any("pos" in loc for loc in locs)


def test_box_size_positiva():
    with pytest.raises(ValidationError) as exc_info:
        BoxPart(shape="box", size=(1.0, 0.0, 1.0))
    msgs = [e["msg"] for e in exc_info.value.errors()]
    assert any("greater than 0" in m for m in msgs)


def test_sphere_radius_positivo():
    with pytest.raises(ValidationError) as exc_info:
        SpherePart(shape="sphere", radius=-1.0)
    locs = [e["loc"] for e in exc_info.value.errors()]
    assert any("radius" in loc for loc in locs)


def test_cylinder_exige_height():
    with pytest.raises(ValidationError) as exc_info:
        CylinderPart(shape="cylinder", radius=0.5)
    locs = [e["loc"] for e in exc_info.value.errors()]
    assert any("height" in loc for loc in locs)


def test_shape_desconhecida_aponta_shape():
    with pytest.raises(ValidationError) as exc_info:
        ModelDef(parts={"p": {"shape": "cone", "radius": 1.0}})
    errors = exc_info.value.errors()
    # pydantic coloca o discriminador 'shape' na mensagem (union_tag_invalid)
    assert any(
        "shape" in str(e["loc"]) or "shape" in e["msg"]
        for e in errors
    )


def test_campo_extra_aponta_o_campo():
    with pytest.raises(ValidationError) as exc_info:
        BoxPart(shape="box", size=(1.0, 1.0, 1.0), colour="#fff000")
    errors = exc_info.value.errors()
    assert any(
        "Extra inputs are not permitted" in e["msg"] and "colour" in e["loc"]
        for e in errors
    )


def test_color_normaliza_e_aceita_alpha():
    part = BoxPart(shape="box", size=(1.0, 1.0, 1.0), color="#FFAA00")
    assert part.color == "#ffaa00"
    part2 = BoxPart(shape="box", size=(1.0, 1.0, 1.0), color="#11223344")
    assert part2.color == "#11223344"


def test_color_invalida_aponta_color():
    with pytest.raises(ValidationError) as exc_info:
        BoxPart(shape="box", size=(1.0, 1.0, 1.0), color="azul")
    locs = [e["loc"] for e in exc_info.value.errors()]
    assert any("color" in loc for loc in locs)


# ---------------------------------------------------------------------------
# ModelDef
# ---------------------------------------------------------------------------

def test_model_def_exige_parte():
    with pytest.raises(ValidationError):
        ModelDef(parts={})


def test_nome_de_parte_segue_slug():
    with pytest.raises(ValidationError):
        ModelDef(parts={"Perna 1": {"shape": "box", "size": (1.0, 1.0, 1.0)}})


# ---------------------------------------------------------------------------
# EnemyDef
# ---------------------------------------------------------------------------

def test_enemy_defaults():
    enemy = EnemyDef(id="goblin", display_name="Goblin", model="goblin_model")
    assert enemy.behavior == "idle"
    assert enemy.scale == 1.0
    assert enemy.params == {}


def test_enemy_scale_positiva():
    with pytest.raises(ValidationError):
        EnemyDef(id="goblin", display_name="Goblin", model="goblin_model", scale=0.0)


def test_enemy_id_segue_slug():
    with pytest.raises(ValidationError) as exc_info:
        EnemyDef(id="Fiscal-1", display_name="Fiscal", model="fiscal")
    locs = [e["loc"] for e in exc_info.value.errors()]
    assert any("id" in loc for loc in locs)


# ---------------------------------------------------------------------------
# LevelDef / Arena / Spawn
# ---------------------------------------------------------------------------

def test_level_defaults():
    level = LevelDef(
        id="arena_01",
        display_name="Arena 01",
        arena={"size": (20.0, 20.0)},
    )
    assert level.player_start == (0.0, 0.0, 0.0)
    assert level.player_facing_deg == 0.0
    assert level.spawns == []
    assert level.arena.floor_color == "#404040"


def test_arena_size_positiva():
    with pytest.raises(ValidationError):
        LevelDef(
            id="arena_01",
            display_name="Arena 01",
            arena={"size": (0.0, 10.0)},
        )


def test_spawn_pos_obrigatoria():
    with pytest.raises(ValidationError):
        LevelDef(
            id="arena_01",
            display_name="Arena 01",
            arena={"size": (20.0, 20.0)},
            spawns=[{"enemy": "fiscal"}],
        )
    # com pos, facing_deg deve ter default 0.0
    level = LevelDef(
        id="arena_01",
        display_name="Arena 01",
        arena={"size": (20.0, 20.0)},
        spawns=[{"enemy": "fiscal", "pos": (0.0, 0.0, 4.0)}],
    )
    assert level.spawns[0].facing_deg == 0.0


# ---------------------------------------------------------------------------
# color_rgba
# ---------------------------------------------------------------------------

def test_color_rgba_sem_alpha():
    assert color_rgba("#ff8000") == (255, 128, 0, 255)


def test_color_rgba_com_alpha():
    assert color_rgba("#0080FF80") == (0, 128, 255, 128)


def test_color_rgba_invalida():
    with pytest.raises(ValueError) as exc_info:
        color_rgba("ff0000")
    assert "cor inválida" in str(exc_info.value)
    assert "ff0000" in str(exc_info.value)
    assert "esperado #rrggbb ou #rrggbbaa" in str(exc_info.value)
