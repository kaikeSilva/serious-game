"""Estruturas de cena imutáveis e funções build_model_scene / build_level_scene."""
from __future__ import annotations

from dataclasses import dataclass

from core.schemas import EnemyDef, LevelDef, ModelDef, Vec3

# ---------------------------------------------------------------------------
# Estruturas imutáveis
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Ground:
    size: tuple[float, float]
    color: str


@dataclass(frozen=True)
class ModelInstance:
    name: str
    model: ModelDef
    pos: Vec3
    facing_deg: float
    scale: float


@dataclass(frozen=True)
class Scene:
    ground: Ground
    instances: tuple[ModelInstance, ...]


# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

MODEL_VIEW_GROUND_SIZE: tuple[float, float] = (10.0, 10.0)
MODEL_VIEW_GROUND_COLOR: str = "#404040"

# ---------------------------------------------------------------------------
# Funções puras
# ---------------------------------------------------------------------------


def build_model_scene(name: str, model: ModelDef) -> Scene:
    """Monta uma cena de visualização para um único modelo."""
    ground = Ground(size=MODEL_VIEW_GROUND_SIZE, color=MODEL_VIEW_GROUND_COLOR)
    instance = ModelInstance(
        name=name,
        model=model,
        pos=(0.0, 0.0, 0.0),
        facing_deg=0.0,
        scale=1.0,
    )
    return Scene(ground=ground, instances=(instance,))


def build_level_scene(
    level: LevelDef,
    enemies: dict[str, EnemyDef],
    models: dict[str, ModelDef],
) -> Scene:
    """Monta a cena completa de um nível resolvendo spawns em instâncias."""
    ground = Ground(size=level.arena.size, color=level.arena.floor_color)
    instances: list[ModelInstance] = []

    for i, spawn in enumerate(level.spawns):
        if spawn.enemy not in enemies:
            raise LookupError(f"spawn {i}: inimigo '{spawn.enemy}' inexistente")
        enemy = enemies[spawn.enemy]

        if enemy.model not in models:
            raise LookupError(
                f"spawn {i}: modelo '{enemy.model}' do inimigo '{enemy.id}' inexistente"
            )
        model = models[enemy.model]

        instances.append(
            ModelInstance(
                name=f"{spawn.enemy}_{i}",
                model=model,
                pos=spawn.pos,
                facing_deg=spawn.facing_deg,
                scale=enemy.scale,
            )
        )

    return Scene(ground=ground, instances=tuple(instances))
