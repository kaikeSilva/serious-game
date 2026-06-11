"""Testes dos tipos e protocolos de fronteira (TDD — seção 4.3 de E1)."""
from pathlib import Path
from typing import Callable

from core.interfaces import ContentIndex, FileWatcher, LoadIssue, SceneRenderer
from core.schemas import EnemyDef, LevelDef, ModelDef
from core.scene import Scene


# ---------------------------------------------------------------------------
# LoadIssue e ContentIndex
# ---------------------------------------------------------------------------

def test_content_index_e_load_issue():
    issue = LoadIssue(file="models/fiscal.yaml", message="campo inválido")
    assert issue.file == "models/fiscal.yaml"
    assert issue.message == "campo inválido"

    index = ContentIndex(models={}, enemies={}, levels={})
    assert index.models == {}
    assert index.enemies == {}
    assert index.levels == {}


# ---------------------------------------------------------------------------
# FileWatcher — verificação estrutural
# ---------------------------------------------------------------------------

def test_file_watcher_estrutural():
    class DummyWatcher:
        def poll(self) -> set[Path]:
            return set()

    obj = DummyWatcher()
    assert isinstance(obj, FileWatcher)


# ---------------------------------------------------------------------------
# SceneRenderer — verificação estrutural
# ---------------------------------------------------------------------------

def test_scene_renderer_estrutural():
    class DummyRenderer:
        def run(
            self,
            get_scene: Callable[[], Scene],
            on_frame: Callable[[], None],
            title: str,
            width: int = 1024,
            height: int = 768,
        ) -> None:
            pass

        def render_to_png(
            self,
            scene: Scene,
            out_path: Path,
            width: int = 800,
            height: int = 600,
        ) -> None:
            pass

    obj = DummyRenderer()
    assert isinstance(obj, SceneRenderer)
