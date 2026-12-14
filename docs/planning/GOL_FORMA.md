# Gol 1000 · Proporções e carroceria

**12 de dezembro de 2026 · Linux · Filament Vulkan · 1920 × 1080**

![Gol visto de três quartos, com os faróis acesos e as rodas de aço](images/gol-forma/gol.jpg)

## O efeito da câmera

De frente, o para-choque escondia quase todo o pneu e a cabine parecia estreita. A sequência abaixo mantém o Gol no mesmo ponto do pátio, com o mesmo ângulo de órbita e o mesmo comando de zoom. A imagem central usa o modelo anterior com a câmera nova. Boa parte da diferença vinha da perspectiva.

![Antes, com a câmera nova e com a câmera e a chapa revistas](images/gol-forma/frente.jpg)

Na vista frontal acima, a câmera ficava a 3,74 m do centro do carro. Agora ela fica a 8,25 m e fecha o campo de visão. O zoom preserva essa perspectiva na inspeção baixa em espaço aberto. Soltar o botão esquerdo devolve a câmera à perseguição. A posição das rodas, a distância entre eixos e a física permanecem iguais.

![Antes e depois na dianteira e na traseira](images/gol-forma/comparativo.jpg)

## O efeito da modelagem

Os recortes abaixo usam a nova câmera nas duas colunas. As [pranchas locais](../references/primary/) 1 e 21 orientaram a silhueta, a altura dos para-choques e o desenho da portinhola do tanque. As vistas 4 e 66 guiaram a faixa de chapa sob a grade e o encontro das luzes com os para-lamas.

![Com a mesma câmera, detalhes do para-choque, da grade, do tanque, da tampa e do escapamento](images/gol-forma/encaixes.jpg)

- A dianteira tem tomada de ar com cantos inclinados, placa mais alta, emblema mais espesso e para-choque com a parte inferior recuada. A proteção do motor e a travessa preenchem a vista entre as rodas nos ângulos baixos.
- Os cantos da tampa traseira acompanham as lanternas. A portinhola acompanha a pintura da lateral. A ponteira do escapamento recuou 50 mm e subiu 47 mm. A saia do para-choque cobre parte do silencioso.
- As setas têm uma área mais clara junto ao farol e prismas âmbar no retorno. A emissão fica mais concentrada no centro do farol e deixa visíveis as estrias do vidro. A tecla **L** alterna as luzes.

![Detalhe dos faróis apagados e acesos na mesma pose](images/gol-forma/lentes.jpg)

## Verificação

O ensaio local leu os pixels da vista principal do Filament no nono quadro de cada pose, em qualidade padrão, na Radeon R7 M260 com Mesa RADV 25.0.7. O GLB da [etapa anterior](GOL_LUZES.md) começa por `6cc7c6ac` e o desta etapa, usado como base na [revisão dos encaixes](GOL_ENCAIXES.md), por `cc8ee45d`. As pranchas usam recortes, redução de escala e legendas. A primeira imagem está em resolução integral. As referências ficaram fora do GLB.

| Vista | X, Z (m) | Rumo (rad) | Órbita (rad) | Inclinação adicional (rad) | Zoom |
| --- | --- | --- | --- | --- | --- |
| Abertura e luzes | 5, −10 | −0,57 | 2,41 | −0,113 | 1,45 |
| Frontal | 2, −8 | −2,0 | 3,14159 | −0,195 | 1,47 |
| Dianteira em três quartos | 4, −8 | −2,2 | −2,55 | −0,17 | 1,33 |
| Traseira em três quartos | 2, −8 | −0,45 | 0,62 | −0,05 | 1,30 |

- `python3 tools/wave.py build` gerou um GLB idêntico ao empacotamento separado. `sha256sum -c assets/gol/inputs.sha256` conferiu 81 entradas. A [receita das ópticas](../../tools/assets/print_gol_front_indicators.py) reproduziu os oito PNGs byte a byte.
- O glTF Validator 2.0.0-dev.3.10 registrou 409.421 triângulos, zero erros e zero avisos tanto na fonte quanto no GLB.
- Os cinco testes de `python3 tools/wave.py test` passaram. O [teste de câmera](../../tests/game/chase_camera_test.cpp) cobre a projeção dos pneus e do teto, o zoom frontal, a passagem sobre a mureta e o campo de visão junto à oficina.

Ainda há uma pequena ondulação no reflexo da coluna acima da lanterna. A luz do pátio é diurna e os faróis ainda não projetam um facho no asfalto. As capturas são estáticas. Esta verificação cobre Linux.
