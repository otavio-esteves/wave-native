# 0007 — Oclusão do Gol sobre o pátio

**Decisão de 04/12/2026.** Calcular offline quanto da luz difusa do céu alcança cada ponto do chão em volta do Gol. Na câmera baixa, as rodas e o escapamento escondem parte desse céu mesmo quando o asfalto já está na sombra direta da carroceria. A oclusão em espaço de tela perde parte desses oclusores quando ficam fora da vista.

A receita lança 384 raios por texel contra as peças opacas do GLB em posição de repouso. O resultado é uma textura linear de 192 × 256 amostras que cobre 6 × 8 metros. O material do asfalto e das faixas lê essa textura pelo segundo conjunto de UV. A transformação da textura segue a posição e o rumo interpolados do veículo. A altura e a inclinação do chassi reduzem a contribuição quando a carroceria se afasta do piso. O sol continua usando o mapa de sombras do Filament.

O preparo opcional usa Python com NumPy, Pillow, trimesh e Embree via embreex. O PNG acompanha os recursos de autoria. A configuração, o build e a execução do jogo usam as dependências existentes. A projeção assume o chão plano deste pátio e uma pose de suspensão próxima do repouso. Um mapa com rampas ou superfícies sobrepostas exige rever essa aproximação. [Receita e fontes](../../assets/yard/README.md)
