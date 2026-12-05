# Estado atual e continuidade

**Atualização de 04/12/2026.** M0 está em andamento. A primeira fatia jogável já permite dirigir o Gol 1000 no Linux e exercita parte de M1.

## O que está disponível

- Um pátio de 44 × 72 m com limites físicos, faixas de frenagem, vagas e círculo de manobra. O Gol vermelho usa a revisão local da carroceria e da cabine, com materiais de pintura, vidro, borracha e tecido. [Modelo e proveniência](../../assets/gol/README.md)
- A sessão começa no banco do motorista. O volante e o velocímetro respondem à condução, e o espelho central mostra a cena atrás do carro. A câmera externa acompanha o Gol e permite girar ao redor dele. [Execução e controles](../../README.md)
- W/S ou ↑/↓ freiam antes de trocar de sentido. A/D ou ←/→ esterçam. Espaço aciona o freio de mão nas rodas traseiras. O jogo e o cenário headless usam a mesma física Jolt. A janela opera com simulação a 120 Hz. O cenário pode selecionar de 30 a 480 Hz.
- A janela SDL3 e o renderer Filament Vulkan usam céu e luz capturados, sol com sombras e materiais de asfalto e concreto. [Fontes do pátio](../../assets/yard/README.md)
- Presets CMake Linux, wrapper Python e cenários JSON de entrada por tick. [Registro de comandos](../commands.json)

## Verificação e limites

O [teste da cabine, do exterior e dos controles](GOL_TEST.md) registra capturas do jogo e a comparação física da mesma curva com e sem freio de mão. O [relatório da primeira sessão](YARD_TEST.md) registra a base de condução e colisão no Linux. Os ajustes físicos são provisórios. Gravação de replay, telemetria completa, áudio e menu continuam no roteiro.

## Continuidade

Avaliar a legibilidade do painel, o enquadramento da cabine e a progressividade da derrapagem durante uma sessão de jogo. A homologação visual usa as referências fornecidas em `docs/references/primary/`. O primeiro build Windows com MSVC e o porte Android estão pendentes. Android requer NDK, SDK gráfico por ABI, controles por toque e tratamento de pausa/restauração. A decisão de plataforma, os pins usados no Linux e as condições de distribuição da arte estão na [decisão do pátio](../adr/0006-linux-yard.md) e no [registro do modelo](../../assets/gol/README.md).

A prova do gate M0 nas demais plataformas, implantação de CI do runtime e homologação de distribuição permanecem abertas. O [relatório documental](../VALIDATION_REPORT.md) descreve o pacote anterior ao runtime.
