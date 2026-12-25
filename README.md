# Wave Native

**Jogo de direção em C++20, com runtime próprio especializado e desenvolvimento orientado a agentes de IA.**

O Wave Native será a nova implementação do Wave, independente de uma engine de jogos e de um editor de cenas. O projeto usará bibliotecas especializadas para renderização, física, plataforma e áudio. O objetivo é entregar um jogo melhor e facilitar o ciclo de implementar, executar, observar e corrigir.

## Estado deste repositório

A sessão jogável contém o **Gol 1000 do Wave** e um pátio de manobras de 44 × 72 m. A sessão começa atrás do Gol. A câmera acompanha o rumo do carro e conserva a pista à vista durante a curva. C leva ao banco do motorista, com volante, velocímetro e três retrovisores funcionais. [Compare a silhueta do Gol e a perspectiva da câmera antes e depois.](docs/planning/GOL_FORMA.md) [Veja a revisão da cabine e dos faróis em 1080p.](docs/planning/GOL_LUZES.md) A apresentação usa Filament e SDL3, e a física de tração dianteira, suspensão e colisão usa Jolt. [Compare o Gol com as referências e veja a saída da baia em Full HD.](docs/planning/GOL_BAIA.md)

[Compare o perfil corrigido do Gol 1000 com a versão anterior e confira as medidas do manual.](docs/planning/GOL_PERFIL.md) [Veja a revisão da iluminação âmbar e da cabine.](docs/planning/GOL_REFERENCIA.md) [Compare a primeira remodelagem de 25/12 com o Gol de 13/12, por fora e no banco do motorista.](docs/planning/GOL_25.md)

## Dirigir no Linux

Com o build local pronto, execute da raiz:

```sh
python3 tools/wave.py play
```

| Ação | Controle |
| --- | --- |
| Ir para a frente | W ou ↑ |
| Frear e, mantendo pressionado, dar ré | S ou ↓ |
| Esterçar | A/D ou ←/→ |
| Puxar o freio de mão traseiro | Segurar espaço |
| Alternar entre cabine e câmera externa | C |
| Ligar ou desligar faróis, lanternas de posição e iluminação do painel | L |
| Alternar entre tela cheia e janela | F11 |
| Alternar entre resolução interna adaptativa e amostragem alta | F8 |
| Inspecionar o Gol na vista externa | Segurar o botão esquerdo e arrastar. Soltar para voltar à perseguição |
| Olhar dentro da cabine | Arrastar com o botão esquerdo |
| Aproximar ou afastar a visão | Roda do mouse |
| Reposicionar o Gol e centralizar a câmera | R |
| Sair | Esc |

O jogo abre em tela cheia na resolução do monitor, com os faróis acesos. O modo padrão ajusta a resolução interna à carga da GPU. F8 ativa a amostragem alta para inspecionar detalhes. A iluminação dos faróis é visível nas lentes e ainda não projeta um facho sobre a pista. Para iniciar em janela, use `python3 tools/wave.py play --windowed`.

Em ré, segurar W ou ↑ freia o Gol e volta a avançar. A simulação pausa quando a janela perde o foco. A [origem da iluminação e das superfícies](assets/yard/README.md) está registrada junto aos assets do pátio.

### Primeiro build

O preset gráfico usa Linux x86-64, Clang 18, CMake ≥ 3.28, Ninja, Python 3.12+, SDL3 e libc++/libc++abi 18. O jogo abre uma janela X11 (inclusive via XWayland) e usa Vulkan. Em Debian 13, os pacotes de desenvolvimento são `clang-18 cmake ninja-build libsdl3-dev libc++-18-dev libc++abi-18-dev`. A configuração inicial obtém os arquivos fixados de Jolt, nlohmann/json e do SDK Filament quando necessário.

```sh
python3 tools/wave.py configure
python3 tools/wave.py build
python3 tools/wave.py test
python3 tools/wave.py play
```

Para testar o cenário de aceleração e frenagem sem janela, execute:

```sh
python3 tools/wave.py simulate --scenario data/scenarios/yard.json --ticks 720
```

Em máquinas sem dependências gráficas, passe `--preset linux-headless` a configure, build, test e simulate. Os executáveis e os recursos preparados ficam em `build/<preset>/`. O build gráfico gera o GLB do Gol com Python a partir da cena glTF, da malha e das texturas versionadas. [Fonte e receita do carro](assets/gol/README.md) Windows e Android são destinos futuros. O [estado do projeto](docs/planning/STATE.md) registra plataformas verificadas e limites da fatia.

## Comece aqui

1. Leia [AGENTS.md](AGENTS.md), inclusive se estiver usando uma IA em outro editor ou serviço.
2. Leia a [visão do produto](docs/product/VISION.md) e a [arquitetura](docs/architecture/OVERVIEW.md).
3. Consulte a [stack](docs/engineering/STACK.md), o [roteiro M0–M4](docs/planning/ROADMAP.md) e o [estado](docs/planning/STATE.md).
4. Entregue a um agente o [prompt de início](docs/ai/BOOTSTRAP_PROMPT.md).
5. Consulte os documentos de domínio conforme a tarefa. O [índice completo](docs/INDEX.md) oferece rotas de leitura.

## Stack decidida

| Responsabilidade | Escolha |
| --- | --- |
| Runtime e simulação | C++20 |
| Renderização | Filament, seus materiais e `gltfio` |
| Física | Jolt, inicialmente com o controlador veicular existente |
| Janela, eventos e controles | SDL3 |
| Áudio | miniaudio |
| Matemática / dados | GLM / nlohmann-json |
| HUD e menus | RmlUi + FreeType, condicionados à prova do adapter Filament |
| Debug | Dear ImGui, com uma única versão compatível com Filament |
| Ferramentas de projeto | Python 3.12+, JSON Schema 2020-12, jsonschema e Pillow |
| Build e testes | CMake + Ninja, Clang no Linux, MSVC no Windows, Catch2 + CTest |
| Medição | Tracy, RenderDoc e telemetria do Wave |
| Assets | glTF 2.0/GLB, PNG, WAV/FLAC; materiais e ambiente compilados offline |

As bibliotecas são escolhas arquiteturais; a combinação completa ainda será homologada em M0/M2. Versões candidatas e fontes estão no [catálogo](deps/catalog.json). Um pin consultado não significa uma integração compilada.

## Princípios que orientam implementação

- A simulação funciona sem janela, GPU e dispositivo de áudio; o jogo usa essa mesma simulação.
- O estado físico é autoritativo; a apresentação interpola snapshots e não altera a física.
- Dados e assets possuem versão, identidade e origem; entradas inválidas geram erros úteis.
- Agentes trabalham por tarefas observáveis e apresentam evidências reais de conclusão.
- Um carro dirigível e uma rua reconhecível vêm antes de infraestrutura genérica.
- Qualidade visual, sensação de direção e desempenho são critérios separados.

## Verificação que já pode ser executada

Na raiz, em Python 3.12 ou superior:

```sh
python3 tools/docs/validate_docs.py
```

Para validar também os esquemas e exemplos, instale a dependência documental em um ambiente virtual e execute:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r tools/docs/requirements.txt
.venv/bin/python tools/docs/validate_docs.py --schemas
```

No Windows, use `python` e `.venv\Scripts\python.exe`. Esses dois comandos verificam a documentação.

## Relação com o Wave anterior

A referência de migração é o [Wave em Godot](https://github.com/otavio-esteves/Wave/tree/d8374de68c2f42a1da254d03858b81a301c85aa9). O Gol do pátio combina os recursos desse commit com a revisão local da carroceria, rodas e cabine. A fonte de autoria atual acompanha este projeto em glTF. A origem, os materiais e as condições de uso estão no [registro do modelo](assets/gol/README.md). A [matriz de migração](docs/planning/MIGRATION.md) descreve a relação com o jogo anterior.

## Licenciamento

A licença do novo repositório deverá ser definida pelo responsável pelo projeto antes de sua distribuição. Dependências mantêm suas próprias licenças; materiais e áudio precisam de proveniência individual. O [plano de distribuição](docs/engineering/RELEASE.md) explica como registrar os notices efetivamente necessários. Este pacote não redefine a licença de assets do Wave anterior.
