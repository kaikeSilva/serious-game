"""Validação dos YAML de exemplo reais (TDD — seção 4.4 de E1)."""
from pathlib import Path

import pytest
import yaml

from core.schemas import EnemyDef, LevelDef, ModelDef
from core.scene import build_level_scene

CONTENT = Path(__file__).resolve().parents[1] / "content"


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _load(path: Path):
    with open(path, encoding="utf-8") as f:
        return yaml.safe_load(f)


# ---------------------------------------------------------------------------
# fiscal model
# ---------------------------------------------------------------------------

def test_modelo_fiscal_valida_e_usa_os_tres_shapes():
    data = _load(CONTENT / "models" / "fiscal.yaml")
    model = ModelDef.model_validate(data)
    shapes = {part.shape for part in model.parts.values()}
    assert {"box", "sphere", "cylinder"} <= shapes


def test_modelo_fiscal_apoiado_no_chao():
    data = _load(CONTENT / "models" / "fiscal.yaml")
    model = ModelDef.model_validate(data)
    for name, part in model.parts.items():
        pos_y = part.pos[1]
        if part.shape == "box":
            half = part.size[1] / 2
        elif part.shape == "sphere":
            half = part.radius
        elif part.shape == "cylinder":
            half = part.height / 2
        else:
            half = 0.0
        assert pos_y - half >= -1e-6, (
            f"parte '{name}': pos.y={pos_y}, meia-altura={half} — base abaixo do chão"
        )


# ---------------------------------------------------------------------------
# fiscal enemy
# ---------------------------------------------------------------------------

def test_inimigo_fiscal_valida_e_referencia_existe():
    path = CONTENT / "enemies" / "fiscal.yaml"
    data = _load(path)
    enemy = EnemyDef.model_validate(data)
    assert enemy.id == path.stem
    assert (CONTENT / "models" / f"{enemy.model}.yaml").exists()


# ---------------------------------------------------------------------------
# arena_01 level
# ---------------------------------------------------------------------------

def test_nivel_arena_01_valida_e_referencias_existem():
    path = CONTENT / "levels" / "arena_01.yaml"
    data = _load(path)
    level = LevelDef.model_validate(data)
    assert level.id == path.stem
    for spawn in level.spawns:
        assert (CONTENT / "enemies" / f"{spawn.enemy}.yaml").exists()


def test_cena_do_nivel_de_exemplo():
    model_data = _load(CONTENT / "models" / "fiscal.yaml")
    enemy_data = _load(CONTENT / "enemies" / "fiscal.yaml")
    level_data = _load(CONTENT / "levels" / "arena_01.yaml")

    model = ModelDef.model_validate(model_data)
    enemy = EnemyDef.model_validate(enemy_data)
    level = LevelDef.model_validate(level_data)

    scene = build_level_scene(
        level,
        enemies={enemy.id: enemy},
        models={enemy.model: model},
    )

    assert len(scene.instances) == 3
    assert scene.ground.size == (20.0, 20.0)
