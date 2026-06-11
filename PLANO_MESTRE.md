# Plano Mestre — Horda

*(nome provisório do projeto; renomeie à vontade)*

**Versão 1 — contém o Nível 0 (método) e o Nível 1 (arquitetura geral).**
Este documento é a raiz da árvore: ele viaja para todos os chats seguintes.

---

## Parte A — O método da árvore (Nível 0)

O sistema é especificado e construído por refinamento progressivo, em árvore,
**um nó por chat**. Cada chat recebe pouco contexto (este documento + o nó da
vez) e produz um documento autocontido. Assim nenhum chat estoura o contexto e
nenhum agente precisa conhecer o sistema inteiro.

### Os níveis

- **N0 — Método**: esta Parte A.
- **N1 — Arquitetura geral**: Partes B e C — módulos, fluxo e contratos de
  fronteira.
- **N2 — Especificação de nó** (um chat por nó, E1 a E6): produz `specs/Ex.md`
  descrevendo cada arquivo do nó até o nível de função.
- **N3 — Implementação** (um chat/agente por nó): codifica seguindo
  `specs/Ex.md`, em TDD.

### Modelo de toda spec N2

1. **Objetivo** do nó em uma frase.
2. **Arquivos do nó** (lista de posse exclusiva — código e testes).
3. **Para cada arquivo**: responsabilidade; assinaturas públicas com tipos;
   o que cada função recebe, faz e devolve; erros possíveis e suas mensagens;
   pseudocódigo quando ajudar a entender.
4. **Lista de testes (TDD)**: nome de cada teste e o que ele verifica —
   escrita antes de qualquer código.
5. **Critérios de aceite** verificáveis.
6. **Comandos de verificação**.

### Protocolo de abertura de chat

- **Chat de especificação (N2)** — enviar este `PLANO_MESTRE.md` + a frase:
  > "Especifique o nó **Ex** conforme o protocolo N2 do plano mestre.
  > Saída: `specs/Ex.md`."
- **Chat de implementação (N3)** — enviar este `PLANO_MESTRE.md` +
  `specs/Ex.md` + (para E2 a E6) os arquivos de `core/` entregues por E1.
  Frase:
  > "Implemente o nó **Ex** em TDD conforme `specs/Ex.md`."

### Regras globais (valem em todos os nós)

1. **TDD**: a spec lista os testes antes do código; o agente escreve o teste,
   vê falhar, implementa, vê passar. `pytest` verde é condição de entrega.
2. **Posse exclusiva de arquivos**: cada nó cria e edita somente os arquivos
   listados na sua spec — é isso que permite nós em paralelo sem conflito.
3. **Contratos congelados**: a Parte C é a fronteira entre os nós. Mudança de
   contrato acontece em chat próprio, que atualiza este documento e publica
   uma nova versão.
4. **Conteúdo inválido vira relatório**: ferramenta interativa mostra o
   problema e continua funcionando; CLI imprime em stderr e sai com código
   diferente de 0. Toda mensagem cita o arquivo e diz como corrigir.
5. **Autoverificação visual**: nó com saída gráfica gera um PNG, o agente abre
   a própria imagem, inspeciona e corrige antes de entregar.
6. **Testes com janela/GPU** levam o marker `display`
   (`pytest -m display`); o `pytest` padrão roda tudo que dispensa janela.
7. **Enxuto**: cada spec cabe em cerca de uma página por arquivo; capacidade
   nova entra na engine somente quando um jogo precisar dela.

---

## Parte B — Arquitetura geral (Nível 1)

**O que é**: engine enxuta para jogos de tiro em arena com estética low-poly
de era PS1/PS2, construída e operada por agentes de IA sob direção criativa
humana. Todo o conteúdo do jogo (modelos 3D, inimigos, níveis) é YAML
declarativo; toda criação é verificável por máquina (schemas, testes, PNG) e
visível ao diretor num viewer com hot reload.

**Estrela-guia da prova de conceito**:

> Com o viewer aberto, trocar o `color` de uma parte em
> `content/models/fiscal.yaml` e ver a cor mudar na tela em menos de 1 segundo.

**O ciclo**: diretor pede → agente escreve YAML/código → valida e tira
snapshot PNG, conferindo a própria imagem → viewer recarrega sozinho →
diretor vê e ajusta o pedido → o ciclo recomeça.

**Camadas e regra de dependência** (as setas de import apontam sempre para
baixo, em direção a `core/`):

```
content/      dados YAML — nenhuma linha de código
core/         contratos puros: schemas, cena, interfaces (depende só de pydantic)
content_io/   lê e valida content/        ─┐
engine/       render raylib + watcher      ├─ dependem somente de core/
tools/        CLIs: validate, snapshot, viewer — usa todas as camadas acima
```

**Árvore de nós** (cada nó = 1 chat de spec + 1 chat de implementação):

| Nó | Responsabilidade | Arquivos previstos | Depende de |
|---|---|---|---|
| **E1 — Contratos e conteúdo** | Schemas pydantic (modelo por primitivas, inimigo, nível), estruturas de cena puras, Protocols de fronteira, conteúdo de exemplo (fiscal e arena_01) e os testes do core | `core/schemas.py`, `core/scene.py`, `core/interfaces.py`, `content/models/fiscal.yaml`, `content/enemies/fiscal.yaml`, `content/levels/arena_01.yaml`, `tests/test_schemas.py`, `tests/test_scene.py`, `tests/test_content_examples.py` | — (raiz; vai primeiro) |
| **E2 — Loader e validate** | Carrega todo o `content/` validando schema e referências cruzadas; CLI `python -m tools.validate` | `content_io/loader.py`, `tools/validate.py`, `tests/test_loader.py`, `tests/test_validate_cli.py` | E1 |
| **E3 — Render** | Desenha uma `Scene` (chão + modelos por primitivas) em janela com câmera orbital e fora da tela para PNG | `engine/render.py`, `tests/test_render_units.py`, `tests/test_render_display.py` | E1 |
| **E4 — Watcher** | Detecta arquivos criados, alterados ou removidos por comparação de mtime, sem threads (uma chamada por frame) | `engine/watch.py`, `tests/test_watch.py` | E1 |
| **E5 — Snapshot** | CLI que renderiza qualquer modelo ou nível para PNG — os olhos do agente | `tools/snapshot.py`, `tests/test_snapshot_cli.py`, `tests/test_integration_display.py` | E1 (executa de verdade após E2 e E3; desenvolve antes, com dublês) |
| **E6 — Viewer** | A janela do diretor, com hot reload; cumpre a estrela-guia | `tools/viewer.py`, `tests/test_viewer_state.py` | E1, E2, E3 e E4 |

**Ordem de execução**: E1 primeiro; E2, E3, E4 e E5 em paralelo; E6 fecha a
integração.

---

## Parte C — Contratos de fronteira (congelado)

### Convenções de mundo

Unidades em metros; eixo Y = altura (chão em y=0); `pos` é sempre o **centro
geométrico**; ângulos em graus; cores `#rrggbb` ou `#rrggbbaa`; ids em slug
(`a-z`, `0-9`, `_`); o `id` declarado num arquivo é igual ao nome do arquivo
sem extensão.

### Conceitos de dados (E1 detalha campo a campo)

- **ModelDef** — `content/models/<nome>.yaml`. Campo `parts`: dicionário de
  primitivas; cada parte tem `shape` (`box` | `sphere` | `cylinder`), `pos`,
  `rot`, `color` e os parâmetros do shape (`size` para box; `radius` para
  sphere; `radius` + `height` para cylinder, eixo Y).
- **EnemyDef** — `content/enemies/<id>.yaml`: `id`, `display_name`, `model`
  (referencia um ModelDef pelo nome), `behavior` (padrão `idle`), `scale`,
  `params`.
- **LevelDef** — `content/levels/<id>.yaml`: `id`, `display_name`, `arena`
  (`size` [largura, profundidade], `floor_color`), `player_start`,
  `player_facing_deg`, `spawns` (lista de `enemy`, `pos`, `facing_deg`).
- **Validação estrita** (`extra="forbid"` no pydantic): campo desconhecido ou
  com erro de digitação gera erro apontando o campo — é assim que o agente se
  autocorrige.

### Assinaturas de fronteira (E1 as materializa em `core/`)

```python
# core.scene (E1) — lógica pura, sem dependência gráfica
build_model_scene(name: str, model: ModelDef) -> Scene
build_level_scene(level: LevelDef, enemies: dict[str, EnemyDef],
                  models: dict[str, ModelDef]) -> Scene
# Scene: ground (tamanho + cor) e tupla de ModelInstance
# ModelInstance: name, model, pos, facing_deg, scale

# content_io (E2)
load_content(root: Path) -> tuple[ContentIndex, list[LoadIssue]]
# ContentIndex: dicts models/enemies/levels indexados por id
# LoadIssue: (file: str, message: str) — conteúdo ruim vira issue, nunca exceção

# engine.watch (E4)
PollingWatcher(root: Path, exts: tuple[str, ...] = (".yaml",))
PollingWatcher.poll() -> set[Path]   # criados/alterados/removidos desde o último poll

# engine.render (E3)
Renderer.run(get_scene: Callable[[], Scene], on_frame: Callable[[], None],
             title: str, width: int = 1024, height: int = 768) -> None
Renderer.render_to_png(scene: Scene, out_path: Path,
                       width: int = 800, height: int = 600) -> None
# run(): bloqueia até fechar; a cada frame chama on_frame() e desenha get_scene()
# render_to_png(): janela oculta, câmera fixa em 3/4, salva PNG
```

### Stack e comandos canônicos

```
Python 3.11+ · raylib (binding pyray) · pydantic v2 · PyYAML · pytest

pytest                                        # tudo que dispensa janela
pytest -m display                             # testes com janela/GPU
python -m tools.validate
python -m tools.snapshot model fiscal -o out/fiscal.png
python -m tools.viewer model fiscal
python -m tools.viewer level arena_01
```

---

## Parte D — Estado da descida

Marque conforme avança e envie este arquivo atualizado nos próximos chats.

- [x] N0 + N1 — este documento
- [ ] E1 spec · [ ] E1 código
- [ ] E2 spec · [ ] E2 código
- [ ] E3 spec · [ ] E3 código
- [ ] E4 spec · [ ] E4 código
- [ ] E5 spec · [ ] E5 código
- [ ] E6 spec · [ ] E6 código → **estrela-guia cumprida**

---

## Crescimento (depois da prova de conceito)

Animação por keyframes de partes; registry de behaviors; paredes e obstáculos
na arena; armas e projéteis; modo play em primeira pessoa; spawner de hordas;
áudio. Cada item vira um novo galho desta árvore quando chegar a sua hora.