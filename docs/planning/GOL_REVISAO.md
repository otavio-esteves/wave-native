# Gol 1000 · Carroceria e cabine em movimento

**13 de dezembro de 2026 · Linux · Filament Vulkan · 1920 × 1080**

[Frente](images/gol-revisao/front.jpg) · [Traseira esquerda](images/gol-revisao/low.jpg) · [Traseira direita](images/gol-revisao/back.jpg) · [Perfil](images/gol-revisao/port.jpg) · [Perseguição](images/gol-revisao/chase.jpg) · [Motorista](images/gol-revisao/driver.jpg) · [Painel](images/gol-revisao/dash.jpg) · [Porta](images/gol-revisao/door.jpg) · [Bancos](images/gol-revisao/seats.jpg)

A coluna da esquerda mostra o [Gol após o ajuste das lanternas](GOL_SERIE.md#encaixe-das-lanternas-traseiras). A da direita mostra a revisão seguinte. Os pares usam a mesma pose do carro e os mesmos comandos de câmera. As mudanças de enquadramento, luz, materiais e geometria aparecem juntas. As imagens receberam apenas corte, redução, legendas e compressão JPEG.

## O que se vê ao dirigir

Nas referências [11](../references/primary/Pasted%20image%20%2811%29.png) e [15](../references/primary/Pasted%20image%20%2815%29.png), as rodas aparecem sob o para-choque e há espaço acima do teto para ler a via. O para-choque do jogo escondia quase todo o pneu. Baixei a câmera de 1,81 para 1,42 m, aumentei o raio de 5,50 para 6,45 m e reduzi o campo vertical de 45° para 37° em repouso com zoom neutro. A projeção do teto fica a 45% da altura da imagem, a partir do topo, e a do contato do pneu a 83%. O ângulo mais baixo reduz a visão do piso logo à frente do carro. A órbita alta continua disponível.

Na [referência 12](../references/primary/Pasted%20image%20%2812%29.png), o volante deixa ver os instrumentos e o motorista vê o capô, a pista e os espelhos à esquerda e no centro. A nova vista desloca o olho 7 mm à direita e 11 mm à frente e inclina o olhar mais 0,044 rad para baixo. O modelo continua sem motorista.

![Curva, frenagem e cabine no modo adaptativo](images/gol-revisao/movimento.jpg)

## Chapa, rodas e luzes

O [perfil de estúdio](../references/primary/Pasted%20image%20%2821%29.png) orientou a relação entre soleira, para-lamas, flanco do pneu e disco de aço. Uma primeira versão ainda deixava uma faixa arredondada demais em torno dos parafusos. A segunda mudou a profundidade da peça, o anel de reforço e a posição das janelas. A roda mantém o centro e o raio de rolamento. A sombra no piso foi recalculada com o modelo final.

![Frente, perfil e traseira com o novo perfil das rodas e da chapa](images/gol-revisao/exterior.jpg)

A ampliação da quina revelou frestas sob os vidros laterais traseiros. As duas malhas seguiam a mesma curva com divisões diferentes. A chapa agora compartilha os vértices ao longo da junção. Na faixa inspecionada, a contagem de arestas de um só triângulo caiu de 63 para zero por lado. O recorte usa o ponto médio da aresta no espaço local de Body, com |X| acima de 685 mm, Y entre 325 e 455 mm e Z entre 1.050 e 1.650 mm. A contagem considera posições coincidentes na malha pintada.

A [prancha de detalhes](../references/primary/Pasted%20image.png) orientou a curva das lentes, as bordas dos refletores e a divisão entre a parte clara e a âmbar da seta. Há novas calhas, pestanas, esguichos e entradas de ar. O reflexo do para-lama foi revisto depois de aparecer ondulado na primeira captura. [Faróis apagados](images/gol-revisao/headoff.jpg) · [Vista oblíqua](images/gol-revisao/redoff.jpg) · [Sob a cobertura](images/gol-revisao/shade.jpg) · [Contraluz](images/gol-revisao/gold.jpg)

![Ópticas, roda, junção sob o vidro e acabamento da coluna](images/gol-revisao/detalhes.jpg)

## Interior

Na [prancha 2](../references/primary/Pasted%20image%20%282%29.png), a parte superior do painel dobra suavemente para a frente e o volante tem a base dos raios arredondada. A revisão ajusta essas curvas, a moldura dos difusores, o grão da buzina e o reflexo sobre os instrumentos. O console ficou mais baixo e a coifa mais estreita. A empunhadura do freio de mão tem reentrâncias. [Volante esterçado](images/gol-revisao/turn.jpg) · [Alça, forro e cinto](images/gol-revisao/grip.jpg)

![Vista do motorista, console central e porta do passageiro](images/gol-revisao/cabine.jpg)

O tecido recebeu ajuste de brilho e escala. O encosto traseiro agora tem dobras mais suaves. A revisão também inclui os suportes dos encostos de cabeça, a guia do cinto, o acabamento da coluna e a luminária do teto. Os comandos de ventilação, o rádio e a luminária são detalhes visuais.

![Bancos e túnel central](images/gol-revisao/bancos.jpg)

## Verificação no Linux

A cópia de ensaio de [Yard](../../src/render/yard.cpp) usa um alvo fora da janela e lê os pixels após o desenho. O teste em movimento usou uma Radeon R7 M260 com RADV e Mesa 25.0.7, resolução adaptativa e faróis ligados. Para cada câmera, Drive avançou dois passos de 1/120 s por quadro durante 180 quadros, com acelerador até o quadro 144, esterço de 0,33 nos quadros 87 a 135 e freio de 0,65 a partir do 155. As imagens mostram os quadros 121, 169 e 75. A posição e a velocidade registradas coincidiram antes e depois nos três pontos.

| Vista | Mediana antes | Mediana depois | P95 antes | P95 depois |
| --- | ---: | ---: | ---: | ---: |
| Perseguição | 13,62 ms | 14,35 ms | 16,35 ms | 14,70 ms |
| Cabine | 19,34 ms | 19,50 ms | 25,86 ms | 22,13 ms |

Os tempos de GPU vêm do histórico do Filament, com 133 amostras por execução. Entram os IDs 32 a 179, exceto as capturas e dois quadros de cada lado. A espera de sincronização, a resolução variável e a duração curta limitam a comparação. A cabine ainda excede 16,67 ms na mediana. Testei também uma variante com reconstrução em qualidade média e nitidez de 0,43. Ela custou 16,23 ms e 22,12 ms nas duas vistas, com pouco ganho de leitura, e ficou fora do jogo.

A tecla F8 alterna entre os modos. Estes recortes de 1.000 × 600 pixels da Radeon mostram a mesma revisão e as mesmas poses. À esquerda estão os quadros 121 e 75 do ensaio adaptativo. À direita, o terceiro desenho em qualidade alta de cada uma dessas poses, após repetir os passos da simulação e da câmera.

![Contraste das inscrições na tampa e leitura do velocímetro com as duas configurações](images/gol-revisao/amostragem.jpg)

As imagens de inspeção usam a Intel HD 4400 com HasVK, Mesa 25.0.7 e amostragem alta. O driver avisa que o suporte Vulkan é incompleto. A maioria das poses usa o terceiro quadro da [série anterior](GOL_SERIE.md#verificação). Os recortes adicionais da traseira esquerda, perfil oblíquo e alça usam o segundo quadro. Os arquivos locais de ensaio ficam em `artifacts/gol-evo/`. O comando público de captura segue planejado.

- `python3 tools/wave.py build` gerou o [GLB registrado no manifesto](../../assets/gol/manifest.json), idêntico ao empacotado durante a inspeção. O arquivo passou de 44.698.820 para 46.421.420 bytes e de 499.125 para 579.607 triângulos.
- O glTF Validator da Khronos registrou zero erros e zero avisos na fonte e no GLB. A verificação geométrica ainda encontra 45 faces com normal média oposta à orientação dos vértices, como na versão anterior, e 17 triângulos com produto vetorial de módulo abaixo de 10⁻¹⁰ m², antes 18.
- `sha256sum -c assets/gol/inputs.sha256` conferiu as 89 entradas. Os cinco testes de `python3 tools/wave.py test` passaram, incluindo a verificação da faixa de pneu visível a 0, 10 e 20 m/s. O mesmo teste falhou ao recompilar com a câmera anterior.

A iluminação do pátio e a paisagem continuam diferentes das cenas urbanas. Há reflexos fortes no capô e no vidro traseiro em alguns ângulos. A resolução adaptativa ainda suaviza a escala do velocímetro, o rádio e as letras da tampa. Falta avaliar uma sessão longa junto às muretas e verificar o jogo no Windows.
