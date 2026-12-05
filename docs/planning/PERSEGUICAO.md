# Gol 1000 · câmera de perseguição e carroceria

Revisão de 04/12/2026 no pátio de 44 × 72 m. Nas imagens 11 e 15 das referências do Wave, a traseira fica no centro e a pista permanece visível à frente do teto. Esse é o enquadramento usado para dirigir. A prancha de peças 9 orientou a junção entre teto, colunas e tampa. A prancha 10 orientou a distinção entre verniz da carroceria, plástico do para-choque e lentes. [Referências do projeto](../references/primary/)

## Câmera ao dirigir

A perseguição abre no eixo longitudinal do Gol. O rumo da carroceria orienta a câmera inclusive em ré. Durante uma curva, a vista acompanha o esterço com até 12° de atraso e conserva o horizonte nivelado. A velocidade aumenta um pouco a distância e o campo de visão. Segurar o botão esquerdo e arrastar permite olhar ao redor do carro. Ao soltar, a vista volta gradualmente para trás dele. C alterna para o banco do motorista.

Na janela de 1280 × 720, a chapa vermelha ocupou 27,5% da largura. O centro ficou a 50,0% da largura e o teto a 43,1% da altura, deixando as rodas e uma faixa de asfalto visíveis. À esquerda está a referência 11 fornecida para o projeto. À direita, a janela do Wave no pátio.

![Referência de câmera do Gol na rua ao lado da captura de perseguição no pátio](images/gol-camera-referencia.jpg)

A gravação percorre uma curva a 28 km/h, mostra a frenagem e a entrada em ré, o retorno da câmera depois de olhar para o lado e a passagem para a cabine. Foi capturada no Linux em uma janela XWayland, com Vulkan na Radeon R7 M260 e RADV Mesa 25.0.7. O arquivo contém 21 segundos em H.264, 960 × 540, a 24 quadros por segundo. [Assistir à condução no pátio](images/gol-perseguicao.mp4)

## O Gol sob a mesma luz

Cada linha abaixo compara duas versões da carroceria, com pose, ponto de vista, exposição e luz idênticos. Na vista de trás, observe o arco do teto sobre o vidro, o limpador e o rebaixo da placa. Nos três quartos, a luz acompanha a dobra da tampa e a curva do para-choque até as laterais.

![Versões anterior e revisada do Gol em três ângulos, com o mesmo enquadramento em cada linha](images/gol-traseira-comparada.jpg)

A face inferior da carroceria recebe luz refletida do asfalto e das muretas. A oclusão da luz sob o Gol vem da malha do próprio carro e acompanha a manobra. O retrovisor central da cabine mostra a cena em tempo real. O pátio desta medição tem iluminação diurna fixa e piso seco. [Preparação da iluminação](../../assets/yard/README.md)

As lentes traseiras têm refletor recuado, divisórias e estrias. Frear acende a lâmpada vermelha de cada lado. Selecionar ré acende o par branco. O teste combina os dois comandos para conferir que cada circuito responde de forma independente.

![Detalhe das lentes e da traseira inteira com as luzes apagadas, freio, ré e ambos os circuitos acesos](images/gol-lanternas.jpg)

## Verificação no Linux

| Verificação | Resultado |
| --- | --- |
| Câmera | O teste de apresentação cobre partida, curva, mudança de rumo atravessando ±180°, ré, arrastar e soltar, preservação do olhar na cabine, reposicionamento e altura junto às muretas. |
| Física e apresentação | Os quatro testes CTest passaram em cada preset, `linux-yard` e `linux-headless`. No cenário de frenagem, o Gol chegou ao tick 720 com velocidade inferior a 0,001 m/s. |
| Modelo distribuído | A reconstrução em projeto limpo reproduziu os 26.706.376 bytes do GLB. O glTF Validator do Khronos 2.0.0-dev.3.10 reportou zero erros e zero avisos para o Gol e o pátio. [Manifesto e hash do modelo](../../assets/gol/manifest.json) |
| Lanterna no renderer | Os quatro estados foram renderizados em Vulkan com o GLB distribuído. A fileira inferior de cada quadro mostra os dois lados na exposição de perseguição. |

Para repetir os testes e dirigir no Linux, execute da raiz após a configuração do preset.

```sh
python3 tools/wave.py build
python3 tools/wave.py test
python3 tools/wave.py play
```

O teste da cabine, do espelho e da diferença entre fazer a mesma curva com e sem freio de mão está na [revisão anterior](GOL_TEST.md). A validação visual desta revisão cobre o pátio no Linux. Chuva, iluminação noturna e execução em Windows e Android seguem em aberto.
