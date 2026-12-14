# Gol 1000 · Chapa, ópticas e interior

**13 de dezembro de 2026 · Linux · Filament Vulkan · 1920 × 1080**

[Frente](images/gol-serie/front.jpg) · [Traseira](images/gol-serie/back.jpg) · [Vista alta](images/gol-serie/roof.jpg) · [Baia](images/gol-serie/shade.jpg) · [Motorista](images/gol-serie/driver.jpg) · [Painel](images/gol-serie/dash.jpg) · [Porta](images/gol-serie/door.jpg) · [Bancos](images/gol-serie/seats.jpg) · [Console](images/gol-serie/gear.jpg)

As colunas comparam o [Gol de 12/12](GOL_FIDELIDADE.md) que estava no checkout com a revisão de 13/12. A câmera, a posição do carro, a direção do sol e a qualidade alta são iguais em cada par. A revisão inclui mudanças na exposição, na cor do sol, na intensidade da luz indireta e nas curvas de sombra do pátio. As imagens mostram o efeito conjunto dessas mudanças e da nova arte.

## Carroceria

Na [prancha de estúdio](../references/primary/Pasted%20image.png) e no perfil da prancha 21, o vidro acompanha a linha da carroceria até perto da tampa e a roda de aço ocupa uma parte menor do pneu. O Gol do jogo tinha a coluna central mais inclinada e a roda parecia grande dentro do arco.

A nova janela lateral termina mais atrás. A coluna central ficou mais vertical e as superfícies do vidro, da borracha e da chapa acompanham o mesmo contorno. Os para-lamas têm um ressalto mais pronunciado e o capô tem duas nervuras mais altas. O diâmetro externo do aro diminuiu cerca de 4,5% e o pneu ficou mais largo, preservando o contato com o piso. A física não mudou.

![Frente, traseira e perfil do Gol nas duas versões](images/gol-serie/carroceria.jpg)

## Encaixe das lanternas traseiras

Na primeira revisão de 13/12, a lente passava da base na quina. Pela traseira dava para ver o pátio entre as duas fileiras de lentes. A moldura fazia uma ponta junto à placa e deixava uma faixa preta larga acima do para-choque.

O detalhe inferior da [prancha de estúdio](../references/primary/Pasted%20image.png) orientou a largura da ré, a faixa âmbar contínua e a faixa de chapa pintada sob a lanterna. Os dois conjuntos agora seguem a mesma curva nas lentes, nos refletores e na guarnição. A chapa abaixo da base acompanha a curva até a lateral. A tampa termina junto à borda superior da guarnição.

![Antes e depois na quina direita, de trás com as luzes apagadas, junto à placa e na quina esquerda com o freio acionado](images/gol-serie/lanternas.jpg)

As duas colunas usam o segundo quadro de cada pose, com a mesma luz e câmera em cada par. Para inspecionar as junções, a câmera local aponta para o centro da lanterna a cerca de um metro, com campo vertical de 24°. A última linha mostra o freio. Também há capturas da [ré acesa](images/gol-serie/re.jpg) e da [câmera de perseguição](images/gol-serie/chase.jpg). Os arquivos locais do ensaio ficam em `artifacts/gol-real/tail/`.

## Vista do motorista e do passageiro

A [prancha 2](../references/primary/Pasted%20image%20%282%29.png) mostra o porta-luvas, as saídas de ar e os forros. Para a variante com rádio, usei a prancha 65. A alça da porta e o desenho da manivela agora se destacam sobre os canais do vinil. Há costura dupla nos bancos dianteiros e uma dobra abaixo do apoio lombar.

As aletas têm cursores, o interruptor à esquerda recebeu o símbolo do farol e o painel tem um apoio estriado sobre o porta-luvas. O rádio tem escala AM/FM, seletor e teclas em relevo. A tecla L continua controlando as luzes. Rádio, chaveiro e ventilação são apenas visuais.

![Posto do motorista, painel central e porta do passageiro](images/gol-serie/cabine.jpg)

## Luz e superfície

Os novos prismas, a máscara de transmissão e o acabamento do alumínio mudam a distribuição da luz nas lentes. Sob a cobertura, o reflexo abaixo do vidro traseiro passava por uma sequência de picos. A correção das normais da chapa reduziu esse serrilhado. O cálculo de oclusão na malha reforçou a sombra nas junções dos bancos, nas molduras e sob as maçanetas. A projeção no asfalto foi recalculada com a nova geometria sob o carro. [Fonte do modelo e preparo dos materiais](../../assets/gol/README.md)

![Faróis ligados e desligados, reflexo na lateral e costuras dos bancos](images/gol-serie/detalhes.jpg)

## Nitidez no jogo

Também capturei cinco vistas no modo adaptativo. Estes recortes têm um pixel por pixel da saída em 1080p. Na Intel HD 4400, a resolução interna mais baixa deixa o texto dos mostradores e os vincos finos menos definidos. F8 alterna entre os dois modos. A qualidade alta pesa mais na GPU. [Histórico de desempenho](GOL_1080P.md)

![Modo adaptativo e amostragem alta na mesma versão do Gol](images/gol-serie/modos.jpg)

## Verificação

O ensaio leu a saída do [renderer do jogo](../../src/render/yard.cpp) fora da janela na Intel HD Graphics 4400, Mesa 25.0.7, com o driver HasVK. O Mesa avisa que o suporte Vulkan nessa GPU é incompleto. As pranchas de antes e depois usam o terceiro quadro de cada pose, com as rodas a 0,284 m, sem esterço e velocidade zero. No modo adaptativo, os recortes usam o sétimo quadro na cabine e o nono na frente. As imagens só receberam corte, redução, legenda e compressão JPEG. O ensaio local está em `artifacts/gol-real/` e usa uma cópia instrumentada de Yard. O comando de captura da CLI continua planejado.

| Vista | X e Z em metros | Rumo em rad | Giro em rad | Inclinação em rad | Zoom |
| --- | --- | --- | --- | --- | --- |
| Frente | 2, −9 | −2,12 | −2,42 | −0,106 | 1,44 |
| Traseira | 3, −9 | −0,45 | 0,74 | −0,106 | 1,38 |
| Perfil | 0, −9 | −1,4 | 1,5708 | −0,174 | 1,27 |
| Baia | 4, 17 | −1,8 | −2,48 | −0,2 | 1,31 |
| Faróis | 3, −8 | −1,75 | 3,14159 | −0,086 | 1,52 |
| Motorista | 0, 17 | 0 | 0 | 0 | 1 |
| Painel | 0, −8 | −0,78 | −0,38 | −0,24 | 1,26 |
| Porta | 0, 17 | −0,5 | −1,19 | −0,43 | 1 |
| Bancos | 0, −8 | −0,7 | −2,5 | −0,36 | 1 |

- `python3 tools/wave.py build` compilou o jogo e gerou o GLB registrado no [manifesto](../../assets/gol/manifest.json). O arquivo de 12/12 tinha 43.418.104 bytes e 458.947 triângulos (`390865ea`). A primeira revisão de 13/12 tinha 44.644.508 bytes e 493.813 triângulos (`4ad43e22`). Com as lanternas corrigidas, são 44.698.820 bytes e 499.125 triângulos (`d2745613`).
- O glTF Validator 2.0.0-dev.3.10 da Khronos encontrou zero erros e zero avisos na fonte e no GLB. Uma inspeção separada encontrou as mesmas 45 faces com normal média oposta à orientação dos vértices antes e depois do ajuste. A conferência das coordenadas confirmou a simetria das lentes, dos refletores e da guarnição em relação ao centro do carro.
- `sha256sum -c assets/gol/inputs.sha256` conferiu as 89 entradas. As receitas de instrumentos e ópticas reproduziram os 25 PNGs byte a byte em diretório separado. Os cinco testes de `python3 tools/wave.py test` passaram.

A luz do pátio difere das vistas urbanas das referências 4, 6 e 66. O reflexo do céu ainda pode ocupar boa parte do capô em contraluz. O modo adaptativo perde nitidez na escala do rádio e nas juntas da carroceria sob carga. O ensaio usa poses estáticas. O custo em movimento, a estabilidade dos reflexos ao dirigir e a versão Windows seguem sem verificação nesta revisão.
