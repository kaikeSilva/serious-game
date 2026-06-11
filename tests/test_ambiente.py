"""Smoke tests do ambiente — Passo 0.

Garantem que a base (venv, dependencias, pipeline grafico) esta pronta
para os nos E1 a E6 do plano mestre.
"""
import sys
from pathlib import Path

import pytest


def test_python_311_ou_superior():
    assert sys.version_info >= (3, 11), (
        f"Python {sys.version.split()[0]} encontrado; o projeto exige 3.11+"
    )


def test_rodando_dentro_de_venv():
    assert sys.prefix != getattr(sys, "base_prefix", sys.prefix), (
        "rode o pytest com o .venv ativado"
    )


def test_pydantic_serie_2():
    import pydantic

    assert pydantic.VERSION.startswith("2."), (
        f"pydantic {pydantic.VERSION} instalado; o projeto exige a serie 2.x"
    )


def test_pyyaml_funciona():
    import yaml

    assert yaml.safe_load("a: 1") == {"a": 1}


def test_pyray_importa():
    import pyray  # noqa: F401


@pytest.mark.display
def test_raylib_gera_png():
    """Ensaio do pipeline grafico completo: janela oculta, cena 3D, PNG.

    E o mesmo caminho que os nos E3 (render) e E5 (snapshot) usarao.
    """
    import pyray as rl

    out_dir = Path("out")
    out_dir.mkdir(exist_ok=True)
    out = out_dir / "smoke.png"

    rl.set_config_flags(rl.ConfigFlags.FLAG_WINDOW_HIDDEN)
    rl.init_window(320, 240, "smoke")
    try:
        cam = rl.Camera3D(
            rl.Vector3(4.0, 3.0, 4.0),
            rl.Vector3(0.0, 0.5, 0.0),
            rl.Vector3(0.0, 1.0, 0.0),
            50.0,
            rl.CameraProjection.CAMERA_PERSPECTIVE,
        )
        rt = rl.load_render_texture(320, 240)
        rl.begin_texture_mode(rt)
        rl.clear_background(rl.Color(26, 26, 30, 255))
        rl.begin_mode_3d(cam)
        rl.draw_cube(rl.Vector3(0.0, 0.5, 0.0), 1.0, 1.0, 1.0,
                     rl.Color(216, 90, 48, 255))
        rl.draw_grid(8, 1.0)
        rl.end_mode_3d()
        rl.end_texture_mode()

        img = rl.load_image_from_texture(rt.texture)
        rl.image_flip_vertical(img)
        rl.export_image(img, str(out))
        rl.unload_render_texture(rt)
    finally:
        rl.close_window()

    assert out.exists() and out.stat().st_size > 1000, (
        "PNG nao gerado — pipeline grafico com problema"
    )
