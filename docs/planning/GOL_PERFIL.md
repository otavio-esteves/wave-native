# Gol 1000 · Correção do perfil

**25 de dezembro de 2026 · Linux · Filament e Vulkan**

A [versão anterior](GOL_REFERENCIA.md) ficou 130 mm comprida demais. Os eixos já estavam na posição correta. A correção tirou 48 mm da extremidade dianteira e 82 mm da traseira. A soleira subiu e o para-choque traseiro passou a acompanhar o arco da roda. Cada par mostra a mesma pose, lente e iluminação no pátio, com a versão anterior acima.

![Perfil do Gol antes e depois da correção](images/gol-perfil/side-par.jpg)

[Perfil direito em 1080p](images/gol-perfil/side.jpg) · [Perfil esquerdo](images/gol-perfil/park.jpg)

## Medidas e referências

Usei a seção 7-06 do [manual do proprietário do Gol 1000](https://onlycars.com.br/wp-content/uploads/2025/09/manual-proprietario-vw-gol-1000-quadrado.pdf#page=62). Os valores estão em milímetros, arredondados após medir o modelo em repouso.

| Medida | Anterior | Corrigido | Manual |
| --- | ---: | ---: | ---: |
| Comprimento | 3.940 | 3.810 | 3.810 |
| Largura da chapa | 1.671 | 1.601 | 1.601 |
| Altura | 1.367 | 1.343 | 1.343 |
| Entre-eixos | 2.358 | 2.358 | 2.358 |
| Bitola dianteira | 1.350 | 1.350 | 1.350 |
| Bitola traseira | 1.370 | 1.370 | 1.370 |

O comprimento e a altura vêm dos extremos dos vértices indexados após aplicar a hierarquia do glTF. A largura da chapa é a extensão em X da malha pintada principal. Os para-choques cabem nessa largura. Com os espelhos, o conjunto ocupa 1.829 mm. Os centros dos quatro nós de roda definem as bitolas e a distância entre eixos.

Comparei os centros das rodas e a linha das janelas com as [fotos de perfil de um Gol 1000 de 1994](https://www.aircooledsales.com.br/produto/gol-1000-1994/614316) e a [prancha 21](../references/primary/Pasted%20image%20%2821%29.png). Isso orientou a inclinação das colunas, a altura dos frisos e a curva dos arcos. As fotos têm perspectiva. Os contornos e raios de dobra são aproximações visuais.

## Dianteira

O para-brisa ficou mais em pé. O capô desce até uma frente mais baixa e os pneus têm flancos mais estreitos. Mantive a pintura vermelha, o conjunto de faróis e setas e as rodas de aço da [referência 66](../references/primary/Pasted%20image%20%2866%29.png).

![Dianteira antes e depois](images/gol-perfil/front-par.jpg)

[Dianteira em 1080p](images/gol-perfil/front.jpg) · [Vista frontal](images/gol-perfil/headoff.jpg) · [Sob a cobertura](images/gol-perfil/dusk.jpg)

## Traseira

A queda do vidro lateral agora acompanha a diagonal da tampa. Reduzi a altura das lanternas e recuperei a faixa de chapa vermelha entre elas e o para-choque. As [fotos do carro branco](https://www.tomautomoveis.com.br/veiculo/414635/gol-1000-modelo-antigo) orientaram o volume. As inscrições e a placa seguem a [prancha do projeto](../references/primary/Pasted%20image.png).

![Traseira antes e depois](images/gol-perfil/back-par.jpg)

[Traseira em 1080p](images/gol-perfil/back.jpg) · [Lado esquerdo](images/gol-perfil/angle.jpg) · [Tampa e lanternas](images/gol-perfil/tail.jpg) · [Câmera de perseguição](images/gol-perfil/chase.jpg)

## Verificação

- Recalculei a [visibilidade do céu sob o carro](../../assets/yard/README.md#visibilidade-do-céu-sob-o-carro) e executei `python3 tools/wave.py build`. O GLB gerado foi idêntico ao da inspeção. `sha256sum -c assets/gol/inputs.sha256` confirmou as 90 entradas. Os cinco testes de `python3 tools/wave.py test` passaram no Linux.
- O glTF Validator registrou zero erros e zero avisos. A cena contém 646.248 triângulos contando as quatro rodas. A verificação de índices, áreas, normais e orientação das faces passou.
- O retrovisor central acompanhou o para-brisa. A [vista do motorista](images/gol-perfil/driver.jpg) usa o mesmo ponto de observação da revisão anterior. Na [grade de verificação das portas](GOL_PORTAS.md), a menor folga entre painel e forro foi de 3,31 mm nos dois lados, em 37.036 amostras à esquerda e 37.037 à direita.
- A cópia instrumentada de Yard registrou o terceiro quadro de cada pose em 1920 × 1080 na Intel HD Graphics 4400. As comparações usam recortes iguais. Os parâmetros e quadros locais desta sessão ficam em `artifacts/g1/finalposes` e `artifacts/g1/final/`. O Mesa HasVK avisou que o suporte Vulkan é incompleto.

A correção é visual. Os pivôs, a suspensão e a colisão continuam iguais. As capturas cobrem poses estáticas no Linux. O comportamento visual em movimento e o Windows ficaram fora desta verificação.
