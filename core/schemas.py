"""Schemas pydantic de ModelDef, EnemyDef, LevelDef, tipos base e color_rgba."""
from __future__ import annotations

import re
from typing import Annotated, Any, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, model_validator

# ---------------------------------------------------------------------------
# Tipos base
# ---------------------------------------------------------------------------

Vec3 = tuple[float, float, float]
Positive = Annotated[float, Field(gt=0)]
Size2 = tuple[Positive, Positive]
Size3 = tuple[Positive, Positive, Positive]
Slug = Annotated[str, Field(pattern=r"^[a-z0-9_]+$")]
ColorHex = Annotated[
    str,
    Field(pattern=r"^#[0-9a-fA-F]{6}([0-9a-fA-F]{2})?$"),
    AfterValidator(str.lower),  # normaliza para minúsculas
]

# ---------------------------------------------------------------------------
# Base de parte
# ---------------------------------------------------------------------------


class _PartBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    pos: Vec3 = (0.0, 0.0, 0.0)
    rot: Vec3 = (0.0, 0.0, 0.0)
    color: ColorHex = "#808080"


# ---------------------------------------------------------------------------
# Partes concretas
# ---------------------------------------------------------------------------


class BoxPart(_PartBase):
    shape: Literal["box"]
    size: Size3


class SpherePart(_PartBase):
    shape: Literal["sphere"]
    radius: Positive


class CylinderPart(_PartBase):
    shape: Literal["cylinder"]
    radius: Positive
    height: Positive


Part = Annotated[BoxPart | SpherePart | CylinderPart, Field(discriminator="shape")]

# ---------------------------------------------------------------------------
# Documentos
# ---------------------------------------------------------------------------


class ModelDef(BaseModel):
    """content/models/<nome>.yaml"""

    model_config = ConfigDict(extra="forbid")

    parts: dict[Slug, Part]  # chaves validadas como Slug

    @model_validator(mode="after")
    def _exige_pelo_menos_uma_parte(self) -> "ModelDef":
        if not self.parts:
            raise ValueError("parts deve conter ao menos uma parte")
        return self


class EnemyDef(BaseModel):
    """content/enemies/<id>.yaml"""

    model_config = ConfigDict(extra="forbid")

    id: Slug
    display_name: str = Field(min_length=1)
    model: Slug  # referencia um ModelDef pelo nome
    behavior: Slug = "idle"
    scale: Positive = 1.0
    params: dict[str, Any] = Field(default_factory=dict)


class Arena(BaseModel):
    model_config = ConfigDict(extra="forbid")

    size: Size2  # [largura, profundidade] em metros
    floor_color: ColorHex = "#404040"


class Spawn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    enemy: Slug
    pos: Vec3
    facing_deg: float = 0.0


class LevelDef(BaseModel):
    """content/levels/<id>.yaml"""

    model_config = ConfigDict(extra="forbid")

    id: Slug
    display_name: str = Field(min_length=1)
    arena: Arena
    player_start: Vec3 = (0.0, 0.0, 0.0)
    player_facing_deg: float = 0.0
    spawns: list[Spawn] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Utilitário
# ---------------------------------------------------------------------------

_COLOR_RE = re.compile(r"^#([0-9a-fA-F]{6}([0-9a-fA-F]{2})?)$")


def color_rgba(color: str) -> tuple[int, int, int, int]:
    """Converte #rrggbb ou #rrggbbaa para (r, g, b, a) com a=255 se ausente."""
    m = _COLOR_RE.match(color)
    if not m:
        raise ValueError(
            f"cor inválida: '{color}' (esperado #rrggbb ou #rrggbbaa)"
        )
    hex_str = m.group(1)
    r = int(hex_str[0:2], 16)
    g = int(hex_str[2:4], 16)
    b = int(hex_str[4:6], 16)
    a = int(hex_str[6:8], 16) if len(hex_str) == 8 else 255
    return (r, g, b, a)
