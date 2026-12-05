# Decisões arquiteturais

Um ADR registra contexto, decisão, consequências e o que pode justificá-la mudar. Criar um ADR quando mudar uma fronteira de módulo, dependência importante, formato persistente, plataforma ou custo de manutenção significativo. Não exigir ADR para cada correção pequena.

| ID | Decisão | Estado |
| --- | --- | --- |
| [0001](0001-specialized-runtime.md) | Runtime especializado C++20 e bibliotecas | Aceita para implementação |
| [0002](0002-render-platform.md) | Filament + SDL3, GPU com um único dono | Aceita para prova M0 |
| [0003](0003-simulation.md) | WaveSim isolado, Jolt veicular e tick fixo | Aceita para implementação e medição |
| [0004](0004-data-and-tooling.md) | Dados versionados, CLI e evidências | Aceita para implementação |
| [0005](0005-user-interface.md) | RmlUi condicionado a adapter; ImGui para debug | Aceita como candidato M2 |
| [0006](0006-linux-yard.md) | Gol e pátio no Linux, SDK gráfico e portabilidade | Em uso na primeira fatia |
| [0007](0007-ground-visibility.md) | Visibilidade do céu sob o Gol no piso plano | Implementada no pátio |
| [0008](0008-gol-gltf-source.md) | Autoria do Gol em glTF e preparo em Python | Em uso no build gráfico |
| [0009](0009-inspection-probes.md) | Reflexos locais na baia do pátio | Implementada no Linux |

“Aceita” indica a direção do projeto, não integração já comprovada. O [estado](../planning/STATE.md) e os relatórios dizem o que foi verificado. Alterar a decisão vigente exige atualizar/superseder o ADR e os contratos afetados, com motivo e evidência. Use o [template](../templates/ADR.md).
