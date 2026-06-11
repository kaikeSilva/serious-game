"""Testes das estruturas de cena e funções build_* (TDD — seção 4.2 de E1)."""
import pytest
from dataclasses import FrozenInstanceError

from core.schemas import BoxPart, EnemyDef, LevelDef, ModelDef
from core.scene import (
    MODEL_VIEW_GROUND_COLOR,
    MODEL_VIEW_GROUND_SIZE,
    Scene,
    ModelInstance,
    build_level_scene,
    build_model_scene,
)


# ---------------------------------------------------------------------------
# Fixtures auxiliares
# ---------------------------------------------------------------------------

def _make_model() -> ModelDef:
    return ModelDef(parts={"corpo": {"shape": "box", "size": (1.0, 1.0, 1.0)}})


def _make_enemy(model_name: str = "cubo") -> EnemyDef:
    return EnemyDef(id="goblin", display_name="Goblin", model=model_name, scale=2.0)


def _make_level(spawns=None) -> LevelDef:
    data = {
        "id": "arena_01",
        "display_name": "Arena 01",
        "arena": {"size": (20.0, 20.0), "floor_color": "#4a4f57"},
    }
    if spawns is not None:
        data["spawns"] = spawns
    return LevelDef(**data)


# ---------------------------------------------------------------------------
# build_model_scene
# ---------------------------------------------------------------------------

def test_build_model_scene_padrao():
    model = _make_model()
    scene = build_model_scene("cubo", model)

    assert scene.ground.size == MODEL_VIEW_GROUND_SIZE
    assert scene.ground.color == MODEL_VIEW_GROUND_COLOR
    assert len(scene.instances) == 1

    inst = scene.instances[0]
    assert inst.name == "cubo"
    assert inst.model is model
    assert inst.pos == (0.0, 0.0, 0.0)
    assert inst.facing_deg == 0.0
    assert inst.scale == 1.0


# ---------------------------------------------------------------------------
# build_level_scene
# ---------------------------------------------------------------------------

def test_build_level_scene_monta_instancias():
    model = _make_model()
    enemy = _make_enemy("cubo")
    level = _make_level(
        spawns=[
            {"enemy": "goblin", "pos": (1.0, 0.0, 2.0), "facing_deg": 90.0},
            {"enemy": "goblin", "pos": (3.0, 0.0, 4.0), "facing_deg": 45.0},
        ]
    )
    scene = build_level_scene(level, {"goblin": enemy}, {"cubo": model})

    assert len(scene.instances) == 2

    i0 = scene.instances[0]
    assert i0.name == "goblin_0"
    assert i0.pos == (1.0, 0.0, 2.0)
    assert i0.facing_deg == 90.0
    assert i0.scale == 2.0
    assert i0.model is model

    i1 = scene.instances[1]
    assert i1.name == "goblin_1"
    assert i1.pos == (3.0, 0.0, 4.0)
    assert i1.facing_deg == 45.0

    assert scene.ground.size == (20.0, 20.0)
    assert scene.ground.color == "#4a4f57"


def test_build_level_scene_sem_spawns():
    model = _make_model()
    level = _make_level(spawns=[])
    scene = build_level_scene(level, {}, {})

    assert scene.instances == ()
    assert scene.ground is not None


def test_inimigo_inexistente():
    level = _make_level(
        spawns=[{"enemy": "goblin", "pos": (0.0, 0.0, 0.0)}]
    )
    with pytest.raises(LookupError, match="spawn 0: inimigo 'goblin' inexistente"):
        build_level_scene(level, {}, {})


def test_modelo_inexistente():
    enemy = EnemyDef(id="fiscal", display_name="Fiscal", model="robo")
    level = _make_level(
        spawns=[{"enemy": "fiscal", "pos": (0.0, 0.0, 0.0)}]
    )
    with pytest.raises(
        LookupError,
        match="spawn 0: modelo 'robo' do inimigo 'fiscal' inexistente",
    ):
        build_level_scene(level, {"fiscal": enemy}, {})


def test_estruturas_imutaveis():
    model = _make_model()
    scene = build_model_scene("cubo", model)

    with pytest.raises(FrozenInstanceError):
        scene.ground = None  # type: ignore[assignment]

    inst = scene.instances[0]
    with pytest.raises(FrozenInstanceError):
        inst.name = "outro"  # type: ignore[assignment]

    assert isinstance(scene.instances, tuple)
