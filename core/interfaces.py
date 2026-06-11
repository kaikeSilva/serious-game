"""Tipos e protocolos da fronteira entre camadas."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from typing import Protocol, runtime_checkable

from core.schemas import EnemyDef, LevelDef, ModelDef
from core.scene import Scene

# ---------------------------------------------------------------------------
# Tipos de dados
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class LoadIssue:
    file: str     # caminho relativo à raiz de content/
    message: str  # o que está errado e como corrigir


@dataclass(frozen=True)
class ContentIndex:
    models: dict[str, ModelDef]
    enemies: dict[str, EnemyDef]
    levels: dict[str, LevelDef]


# ---------------------------------------------------------------------------
# Tipo de callable
# ---------------------------------------------------------------------------

# implementado por content_io.loader.load_content
LoadContent = Callable[[Path], tuple[ContentIndex, list[LoadIssue]]]

# ---------------------------------------------------------------------------
# Protocolos
# ---------------------------------------------------------------------------


@runtime_checkable
class FileWatcher(Protocol):  # implementado por engine.watch.PollingWatcher
    def poll(self) -> set[Path]: ...


@runtime_checkable
class SceneRenderer(Protocol):  # implementado por engine.render.Renderer
    def run(
        self,
        get_scene: Callable[[], Scene],
        on_frame: Callable[[], None],
        title: str,
        width: int = 1024,
        height: int = 768,
    ) -> None: ...

    def render_to_png(
        self,
        scene: Scene,
        out_path: Path,
        width: int = 800,
        height: int = 600,
    ) -> None: ...
