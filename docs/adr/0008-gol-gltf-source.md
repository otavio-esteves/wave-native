# 0008 — Autoria e preparo do Gol sem Godot

O plano inicial permitia usar a Godot temporariamente para exportar o carro do Wave anterior. As fontes passaram a depender desse editor também para modelar peças do Gol. A revisão de 04/12/2026 encerra essa etapa. [Estratégia de transferência](../planning/MIGRATION.md) · [Decisões de stack](../engineering/STACK.md)

## Decisão

A cena glTF passa a ser a fonte de autoria do carro. Ela referencia um buffer externo de geometria e imagens PNG identificadas pelo uso. Os dados versionados conservam as malhas e os materiais editáveis, as relações entre as peças e os pontos de montagem usados pelo jogo. A forma produzida pelas antigas receitas de chapa e estampagem das rodas está registrada nas malhas. Os parâmetros e as etapas históricas de construção dessas peças podem ser consultados no commit `04d5fda`.

O build gráfico usa Python para empacotar as fontes locais em um GLB autocontido. Uma textura ausente interrompe o preparo, identifica o caminho e preserva o último modelo válido. O jogo continua carregando o GLB com Filament. [Fontes e receita](../../assets/gol/README.md)

## Evidência no Linux

- A conversão preservou os 33 nós, 25 malhas, 56 materiais, 300 acessores e os bytes das 62 imagens do GLB anterior. Imagens idênticas compartilham o mesmo arquivo, totalizando 53 PNGs de autoria. O glTF Validator do Khronos 2.0.0-dev.3.10 registrou zero erros e zero avisos tanto na fonte externa como no GLB empacotado.
- Com posição, iluminação e câmera fixas, comparei o modelo anterior e o novo no renderer do Wave. As cinco capturas de 1024 × 640 tiveram pixels RGBA idênticos na Radeon R7 M260 com RADV Mesa 25.0.7. O teste cobre cabine, perseguição com as lanternas apagadas, freio, ré e ambos os circuitos ligados.
- Em um build limpo com espaços no caminho, editar uma textura, renomeá-la e alterar sua URI regenerou o carro. Removê-la manteve íntegro o GLB anterior, e restaurá-la recuperou seu hash. Uma segunda geração sem mudanças produziu o mesmo arquivo. O preset headless compilou sem a pasta de arte.
