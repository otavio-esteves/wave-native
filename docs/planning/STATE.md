# Estado atual e continuidade

**Atualização de 04/12/2026.** M0 está em andamento. A primeira fatia jogável já permite dirigir o Gol 1000 no Linux e exercita parte de M1.

## O que está disponível

- Um pátio de 44 × 72 m com limites físicos, faixas de frenagem, vagas e círculo de manobra. O Gol vermelho usa a revisão local da carroceria e da cabine, com materiais de pintura, vidro, borracha e tecido. [Modelo e proveniência](../../assets/gol/README.md)
- A sessão começa com a câmera centralizada atrás do Gol. Ela acompanha o rumo da carroceria em curva e em ré. Arrastar com o botão esquerdo permite inspecionar o carro e soltar traz a visão de volta à pista. C leva ao banco do motorista, com volante, velocímetro e retrovisor central funcionais. [Execução e controles](../../README.md)
- W/S ou ↑/↓ freiam antes de trocar de sentido. A/D ou ←/→ esterçam. Espaço aciona o freio de mão nas rodas traseiras. O jogo e o cenário headless usam a mesma física Jolt. A janela opera com simulação a 120 Hz. O cenário pode selecionar de 30 a 480 Hz.
- A janela SDL3 e o renderer Filament Vulkan usam céu e luz capturados, sol com sombras e materiais de asfalto e concreto. Na baia de inspeção, o telhado e as vigas se refletem no carro conforme ele se desloca. [Fontes do pátio](../../assets/yard/README.md)
- A autoria do Gol usa glTF com geometria, materiais, pontos de montagem e texturas editáveis. O build gráfico prepara o GLB com Python a partir deste checkout. [Decisão e verificação da migração](../adr/0008-gol-gltf-source.md)
- Presets CMake Linux, wrapper Python e cenários JSON de entrada por tick. [Registro de comandos](../commands.json)

## Verificação e limites

A [revisão do Gol na baia](GOL_BAIA.md) compara a dianteira, as lanternas e o enquadramento da cabine com as referências do projeto. O [comparativo do acabamento](GOL_ACABAMENTO.md) registra a pintura, a curvatura da chapa e do para-brisa, as rodas e os materiais da cabine em 1080p. A [verificação gráfica em 1920 × 1080](GOL_1080P.md) registra os contornos, os materiais do Gol e o custo de cada modo na GPU de teste. O [teste de perseguição no Linux](PERSEGUICAO.md) registra a nova traseira, as luzes de freio e de ré e a câmera em movimento. O [teste anterior da cabine, do exterior e dos controles](GOL_TEST.md) registra capturas do jogo e a comparação física da mesma curva com e sem freio de mão. O [relatório da primeira sessão](YARD_TEST.md) registra a base de condução e colisão no Linux. Os ajustes físicos são provisórios. Gravação de replay, telemetria completa, áudio e menu continuam no roteiro.

## Continuidade

Avaliar a legibilidade do painel, o enquadramento da cabine e a progressividade da derrapagem durante uma sessão de jogo. As imagens 11 e 15 em `docs/references/primary/` mostram o enquadramento de perseguição desejado. As pranchas de estúdio e de materiais orientam a avaliação das superfícies do Gol. O primeiro build Windows com MSVC e o porte Android estão pendentes. Android requer NDK, SDK gráfico por ABI, controles por toque e tratamento de pausa/restauração. A decisão de plataforma, os pins usados no Linux e as condições de distribuição da arte estão na [decisão do pátio](../adr/0006-linux-yard.md) e no [registro do modelo](../../assets/gol/README.md).

A prova do gate M0 nas demais plataformas, implantação de CI do runtime e homologação de distribuição permanecem abertas. O [relatório documental](../VALIDATION_REPORT.md) descreve o pacote anterior ao runtime.
