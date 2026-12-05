# Referência e migração do Wave em Godot

## Baseline consultado

Repositório: [otavio-esteves/Wave](https://github.com/otavio-esteves/Wave). Commit de referência: **`d8374de68c2f42a1da254d03858b81a301c85aa9`**, consultado em 04/12/2026. Foram lidos README, configuração, documentação de arte/referências, scripts selecionados de veículo/layout/benchmark e testes. Não foi feita compilação, execução ou medição do projeto anterior.

As observações abaixo são de arquivos naquele commit. Não presumir que descrevem a branch atual depois da consulta. Ao mudar a referência, criar uma nova linha de baseline e explicar o motivo.

## Observações que afetam o projeto novo

O README descreve Jabuticabeiras e um Gol 1000; `project.godot` seleciona o renderer Compatibility e Jolt. Há geração antecipada de cenário/veículo e benchmark dirigível. Isso oferece referências de comportamento e automação, sem provar que o modelo veicular seja o controlador Jolt nativo. [README](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/README.md) · [configuração](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/project.godot).

Há scripts próprios para chassi, pneus e câmbio. Logo, integrar `WheeledVehicleController` no runtime novo representa uma **nova implementação do comportamento**, que precisa ser comparada, e não uma ligação direta que preserva automaticamente o handling. [chassi](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/scripts/vehicle/road_chassis.gd) · [pneus](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/scripts/vehicle/tire_dynamics.gd) · [câmbio](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/scripts/vehicle/arcade_gearbox.gd).

A documentação de arte registra iluminação da cabine em atributos/UV, reflexos preparados e modos distintos de retrovisor. Esses dados têm semântica própria e não serão preservados automaticamente por exportar GLB. A mesma documentação distingue licença do código/documentação e licença ainda pendente da arte original. [Arte e áudio](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/docs/assets.md).

## Matriz de migração

| Origem no legado | Decisão no projeto novo | Evidência necessária |
| --- | --- | --- |
| Traçado, posições e spawn | Converter para dados canônicos de mapa/rota | Escala, inclinação, extensão e pontos reconhecíveis |
| Geometria procedural | Exportação inicial de intermediários; portar receitas gradualmente | Regeneração a partir das fontes |
| Materiais/shaders Godot | Reimplementar semântica em materiais Filament | Fixture e comparação sob câmera/luz fixas |
| UV/atributos de luz da cabine | Inventariar campos e preservar em sidecar/canais aprovados | Ausência de perda e aplicação única |
| Panoramas/reflexos | Reavaliar IBL e vistas necessárias | Correspondência espacial e ausência de dupla exposição |
| Retrovisores | Views/targets específicos, com modo econômico definido | Objeto atrás, orientação e custo |
| Chassi/pneus/câmbio próprios | Reproduzir objetivos usando controlador Jolt inicial | Cenários e avaliação de handling |
| Input e câmeras | Preservar ações lógicas, não códigos internos de dispositivos | Teclado/gamepad/foco/olhar para trás |
| Testes de comportamento | Reescrever como cenários WaveSim/CTest | Detectam a falha correspondente |
| Benchmark de percurso | Definir cenário equivalente com controle de qualidade | Rota, entradas, câmera e métricas comparáveis |
| Áudio e texturas | Reutilizar apenas com origem/licença identificadas | Manifest, créditos e validação no consumidor |

## Comportamentos a preservar na primeira comparação

Acelerar, frear e entrar em ré; esterçar; freio de mão; alternar câmera; olhar em volta e olhar para trás; faróis; reset; ajuda de controles e pausa. Os binds podem começar próximos do legado, mas a nova implementação deve oferecer uma camada lógica e não depender da marca do controle. O menu consome eventos de navegação sem acelerar o carro.

Uma afirmação como “mesma rua” precisa verificar o layout efetivo, não apenas uma medida copiada do README. A rota de benchmark deve registrar pontos em coordenadas e hash do mapa. Se README, gerador e cena pronta divergirem, identificar qual artefato foi executado e registrar a diferença.

## Estratégia de transferência

1. Trabalhar a partir de uma cópia identificada pelo commit, sem modificar o repositório anterior.
2. Criar inventário de fonte, formato, material, atributo custom, dependência, licença e destino.
3. Exportar um carro e um trecho de rua como prova; comparar eixos, escala, pivôs, hardpoints, transparência e colisão.
4. Separar geometria, dados físicos, materiais e informação pré-calculada. Não importar `.scn`, `.tres` ou recursos Godot no runtime final.
5. Portar receitas de geração gradualmente. Uma exportação via Godot pode ser uma ferramenta temporária da migração; o build final e o jogo novo não podem exigir Godot.
6. Recriar capturas de referência com o executável legado, quando disponível. Não confundir imagem de inspiração com screenshot de baseline.
7. Remover passos transitórios apenas depois de provar que o conteúdo se regenera com ferramentas do novo projeto.

A exportação transitória do Gol terminou. O checkout do Wave Native contém a cena de autoria glTF, as texturas e a geometria necessárias para gerar o carro. [Decisão e verificação](../adr/0008-gol-gltf-source.md)

## Comparação controlada

Comparar builds Release, mesmo computador, driver, resolução, rota e câmera. Registrar diferenças nos modelos de iluminação, sombras, anti-aliasing, retrovisores e resolução interna. Uma comparação com efeitos diferentes é válida como comparação de configuração/experiência, não como prova isolada de overhead de engine.

Não copiar números de torque, massa ou aderência dos scripts como se fossem especificações reais do veículo. Eles podem conter escolhas de design e aproximações. Classificar cada parâmetro antes de usá-lo como referência.

## Proveniência

Os links apontam para arquivos públicos do proprietário do projeto. Reutilização de código/documentação deve conservar os avisos aplicáveis; arte, fontes, áudio e materiais de terceiros possuem inventário próprio. Este pacote não redistribui conteúdo do legado nem atribui a ele uma licença nova. Resolver distribuição de assets no marco correspondente, sem interromper o bootstrap com fixtures originais.
