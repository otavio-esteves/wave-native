# Gol 1000 · Dianteira e cabine

**12 de dezembro de 2026 · Linux, Filament e Vulkan, 1920 × 1080**

![Gol na saída da baia, com faróis acesos e a cobertura refletida no capô](images/gol-luzes/gol.jpg)

Para inspecionar o carro, execute `python3 tools/wave.py play`. Segure o botão esquerdo e arraste até ver a grade. **L** alterna os faróis, as lanternas de posição e a iluminação dos instrumentos. **C** leva ao banco do motorista. Dentro da cabine, arraste para olhar para os lados e use a roda do mouse para ver o painel de perto.

## O que mudou na carroceria

A prancha 21 orientou o perfil e a 66, o encontro da grade com a óptica e o para-choque. A faixa vermelha sob os faróis estava muito larga. A borda do para-choque subiu 27 mm na frente e conserva a altura anterior junto ao arco da roda. Os frisos laterais ficaram mais estreitos, com ressalto longitudinal. As linhas das portas e do capô acompanham melhor a curvatura da chapa.

![A mesma pose antes e depois, com friso mais fino, dianteira revista e rodas de aço](images/gol-luzes/dianteira.jpg)

A referência 65 mostra o desenho dos prismas com a lâmpada apagada. A 66 mostra a luz quente nas lentes. O conjunto agora tem vedação em torno do farol, refletor com relevo, vidro com três faixas de prismas e um mapa de emissão próprio. O pisca ganhou uma cápsula atrás da lente âmbar. A pintura tem vermelho mais profundo e verniz com reflexo mais definido. A correção de cor externa também mudou, com sombras mais claras e balanço de branco mais quente.

![A mesma óptica, primeiro apagada e depois acesa](images/gol-luzes/farol.jpg)

A lanterna de posição compartilha a câmara vermelha com o freio. O freio tem prioridade e a luz de ré é independente. Os quatro recortes usam a mesma câmera. O ensaio acionou os estados de freio e ré na pose enviada ao renderer.

![Lanterna apagada, em posição, sob frenagem e em ré](images/gol-luzes/lanterna.jpg)

## Do banco do motorista

As referências 22, 63 e 65 guiaram o volante de dois raios, o quadro de instrumentos, a manopla e o tecido dos bancos. A revisão incorpora o trabalho local da cabine iniciado em 05/12. As hastes dos apoios de cabeça agora chegam aos encaixes. A coifa do câmbio tem seis dobras e a manopla acompanha o eixo da haste. A nova guarnição fecha os vãos internos entre os vidros e o forro.

![Antes e depois do painel, da porta do passageiro e do banco traseiro](images/gol-luzes/interior.jpg)

Os espelhos laterais agora mostram o pátio e a própria carroceria quando vistos da cabine. O motorista pode olhar para o passageiro e ver o outro lado do carro. [Vista do motorista em Full HD](images/gol-luzes/cabine.jpg) · [Contrato dos retrovisores](../architecture/RENDERING.md)

![Velocímetro na pose de 50 km/h, comandos de ventilação e câmbio](images/gol-luzes/detalhes.jpg)

## Como foi verificado

- Debian 13.8 x86-64, Radeon R7 M260, Mesa RADV 25.0.7, qualidade padrão. O comparativo usa o GLB de 04/12 (`cfdc4bef`) e o novo (`6cc7c6ac`). A [etapa seguinte](GOL_FORMA.md) usa esse GLB como base de comparação. As [referências locais](../references/primary/) orientaram a modelagem e não entraram nas texturas.
- A ferramenta local de inspeção leu os pixels da vista principal do Filament após 18 quadros por pose. Os pares usam as mesmas poses e exposições. Os recortes receberam escala e legendas. A vista de comparação da dianteira usa X = 4 m, Z = −8 m, rumo −2,2 rad, órbita −2,55 rad, inclinação adicional −0,17 rad e zoom 1,33. A vista do motorista usa X = 0 m, Z = 17 m, rumo zero e câmera centralizada.
- `python3 tools/wave.py build` preparou o jogo e `python3 tools/wave.py test` passou nos cinco testes. O glTF Validator 2.0.0-dev.3.10 registrou 402.681 triângulos, zero erros e zero avisos no glTF e no GLB. O arquivo do build coincidiu byte a byte com o empacotamento separado. `sha256sum -c assets/gol/inputs.sha256` conferiu as 81 entradas.
- As receitas `print_gol_cluster.py` e `print_gol_front_indicators.py` reproduziram os pixels dos 12 PNGs com Pillow 13.0.0 e NumPy 2.5.5. Os arquivos das inscrições na tampa (`hatch_script.png` e `model_1000.png`) diferiram na codificação dos bytes. A fonte conserva os originais dessas duas imagens.
- Na janela SDL3 de 1600 × 900, conferi a mudança para a cabine com C, a iluminação dos instrumentos com L, o retorno à perseguição e a saída com Esc.

## Custo gráfico em repouso

A primeira versão aplicava o brilho dos faróis até na cabine. O efeito agora se restringe à inspeção da dianteira e diminui quando a câmera se aproxima da lateral. O ensaio final comparou os dois modelos parados em X = 0 m, Z = 17 m, com rumo zero. O temporizador do Filament mediu o tempo da GPU em 1080p. As medianas usam as últimas 36 amostras de cada sequência de 54 quadros, com a mesma qualidade e sem apresentação da janela.

| Vista | 04/12 | 12/12 com luzes ligadas |
| --- | ---: | ---: |
| Perseguição | 56,10 ms | 58,26 ms |
| Cabine | 94,35 ms | 95,96 ms |

O comparativo inclui as mudanças de malha, materiais e retrovisores. O ensaio não isola o custo de cada espelho nem mede a condução. Ambas as versões ultrapassam a meta de 16,67 ms por quadro nessa GPU.

## Limites visuais

Os faróis iluminam as lentes e ainda não projetam um facho no chão. Na inspeção da dianteira, o brilho também afeta outros reflexos intensos no quadro. O pátio usa luz diurna fixa. A cena ao entardecer da referência 66 tem outra iluminação e outra distância de câmera. A quina do para-lama dianteiro junto ao para-choque ainda pede ajuste. A validação desta rodada cobre o Linux.
