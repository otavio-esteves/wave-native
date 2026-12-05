# ADR 0003 — Simulação única e verificável

**Data:** 04/12/2026. **Estado:** aceita para implementação e medição.

## Decisão

`wave_sim` usa Jolt e não depende de SDL, Filament, miniaudio ou UI. Interativo, teste e replay chamam a mesma simulação. O primeiro modelo veicular utiliza `VehicleConstraint` e `WheeledVehicleController`; Wave configura e observa os sistemas existentes, sem duplicar forças de pneus/motor/suspensão.

O passo da sessão é fixo, inicialmente 120 Hz, e pertence à configuração imutável da simulação. Coordenadas canônicas são destras, +X direita, +Y cima, −Z frente. Estado inicial é `state_tick=0`; ação `tick=k` produz `state_tick=k+1`. O coordenador de apresentação interpola sem alterar o estado autoritativo.

## Consequências

Teste e replay podem funcionar sem GPU. Estado completo inclui dados fora do Jolt; checkpoint físico isolado não restaura todo o jogo. O build/configuração/ordem de eventos fazem parte da comparação determinística. Não prometer equivalência bit a bit entre plataformas sem prova própria.

A frequência inicial pode mudar após medir custo e estabilidade. Uma mudança de tick/modelo/flags invalida comparações que pressupunham identidade da simulação e exige novos baselines.

## Revisão

Um modelo próprio de pneu ou transmissão exige necessidade de comportamento demonstrada, dono único das forças, cenários comparativos e plano de substituição do componente correspondente. Não adicionar um modelo em paralelo ao existente para corrigir sintomas sem diagnóstico.
