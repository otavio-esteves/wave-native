# Gol 1000 na baia de inspeção

![Gol no pátio, com a dianteira no sol e a lateral sob a cobertura](images/gol-baia/gol-1080p.jpg)

A quina do para-choque chega ao arco da roda, a porta tem um vinco contínuo até o paralama e o pisca mostra o refletor através da lente. Na saída da baia, a faixa clara no capô muda de largura conforme o Gol passa sob as chapas e chega ao sol. [Gravação de 12 segundos no jogo, em Full HD](images/gol-baia/saida.mp4)

## Forma e materiais

![Referência 4 do Gol, modelo da entrega anterior, primeira revisão do para-choque e modelo final sob a iluminação anterior](images/gol-baia/comparacao.jpg)

Os três quadros do jogo acima usam o mesmo pátio aberto da entrega anterior, a mesma exposição, a mesma pose e o mesmo recorte. A abertura inferior com três lâminas e o retorno do para-choque mudaram a silhueta na primeira rodada. Nessa captura apareceu um bico de chapa vermelha sobre o pisca. A revisão seguinte corrigiu o encontro do paralama com o capô e o farol.

Na primeira versão sob a cobertura, a sujeira formava manchas na metade inferior da porta e o pisca dianteiro parecia maciço. A poeira agora acompanha a soleira e o arco. A lente tem peças separadas para a tampa, a junta e o refletor. A primeira tampa abafou o âmbar. Comparações na sombra e sob sol direto orientaram a separação do retorno colorido e das lâminas prateadas internas. [Fonte do modelo e receitas das ópticas](../../assets/gol/README.md)

A referência 4 do projeto guia a forma do Gol. Para o acabamento da chapa, a foto do Alfa 75 em Assetto Corsa EVO mostra a fachada refletida no capô e uma linha de luz estreita no paralama. Na imagem de Forza Horizon 6, a faixa larga e clara do capô termina na junta, acima da lente do farol. Esses dois detalhes orientaram a avaliação da continuidade do verniz e da distinção entre chapa e óptica. [Alfa Romeo 75 em Assetto Corsa EVO](https://assettocorsa.gg/wp-content/uploads/Alfa-Romeo-75-Turbo-Evoluzione-1080x608.jpg) · [Carros em Forza Horizon 6](https://cdn.forza.net/strapi-uploads/assets/large_FH_6_GTM_Car_Features_Forza_Aero_01_16x9_WM_34bfb79f79.jpg)

![Lanterna e roda antes e depois sob luz idêntica, seguidas da lanterna em repouso e durante a frenagem](images/gol-baia/traseira.jpg)

Na traseira, o retorno do para-choque deixa ver a roda estampada e os sulcos do ombro do pneu. As primeiras cavidades das lanternas encontravam o suporte, o que deixava manchas escuras dentro das lentes. O formato final respeita a profundidade disponível. Na frenagem, é possível localizar a câmara que acende sob a tampa contínua. As pranchas 1 e 9 do projeto orientaram o conjunto. [Referências do Gol](../references/primary/)

## Luz e posição do motorista

![Mesmo Gol e mesma cobertura com sonda fixa e com reflexão por posição, sob o telhado e além do beiral](images/gol-baia/reflexos.jpg)

A primeira cobertura já projetava sombra direta, mas o capô e o para-brisa ainda refletiam o céu aberto. A baia agora tem treliças, uma abertura de sol e faixas opalinas. A luz especular usa nove amostras preparadas com a geometria da cobertura e da oficina. A comparação acima mantém a cena, o veículo e a exposição e troca somente a fonte de reflexão. Nas linhas, o Gol está a X = 4 m, primeiro em Z = 12 m e depois em Z = 28 m. A mistura entre amostras suaviza as bordas refletidas. O céu difuso ainda é o do pátio, e a paisagem distante vem de um panorama fixo. [Iluminação e preparo das sondas](../../assets/yard/README.md)

![Referência 12 e vistas anterior e atual da cabine. O aro inteiro e o velocímetro cabem no quadro atual](images/gol-baia/cabine.jpg)

A referência 12 deixa o aro à vista e o retrovisor junto ao alto do para-brisa. Na câmera anterior, o forro e o para-sol ocupavam cerca de um terço da altura, e parte do volante ficava fora do quadro. Três ensaios orientaram o ajuste da posição do olho e da inclinação de repouso. A vista final preserva o campo vertical de 61°, mostra o aro inteiro, o velocímetro, a pista e o retrovisor. Na câmera externa, a órbita alta se acomoda sob o telhado e a distância diminui junto às colunas.

## Verificação em 1080p

As capturas externas usam o renderer do jogo no Linux, Filament 1.56.0 e Vulkan, no modo padrão. A prancha de forma usa a posição (4, 0, 18) m, rumo −60°, órbita 2,37 rad, inclinação adicional −0,15 rad e zoom 1,45. Cada vista estática recebeu 23 quadros. Os recortes só receberam escala e rótulos. O GLB da entrega anterior tem SHA-256 iniciado por `3cc8c8d2`. O atual começa por `cfdc4bef`. [Manifesto do Gol](../../assets/gol/manifest.json)

Em tela cheia SDL3/XWayland, o jogo abriu em 1920 × 1080. A sessão cobriu inspeção externa, troca para a cabine, curva a 21 km/h e luzes de freio. Na gravação da saída da baia, o Gol chegou a 43 km/h.

O ensaio de GPU repetiu a mesma curva de perseguição por 200 quadros na Radeon R7 M260, com Mesa RADV 25.0.7. Após aquecimento, o temporizador do Filament forneceu 167 quadros distintos por versão. A medição exclui a apresentação da janela e a leitura de pixels.

| Qualidade padrão | Mediana da GPU | Percentil 95 |
| --- | ---: | ---: |
| Entrega anterior, pátio aberto | 46,97 ms | 48,70 ms |
| Gol e baia atuais | 49,54 ms | 50,27 ms |

A revisão acrescentou 2,57 ms à mediana da GPU nesse percurso. O orçamento de 60 FPS é 16,67 ms por quadro. Na CPU, 56 das 168 chamadas medidas prepararam uma nova mistura de reflexos. Nessas atualizações, a mediana foi 2,04 ms e o percentil 95 foi 3,29 ms.

`python3 tools/wave.py build` preparou o jogo e os cinco testes de `python3 tools/wave.py test` passaram. O glTF Validator 2.0.0-dev.3.10 reportou zero erros e zero avisos para a fonte do Gol, o GLB do Gol (360.817 triângulos) e o pátio (14.546). O empacotamento isolado com `python3 -I -S tools/assets/rebuild_gol.py` reproduziu o GLB do build byte a byte. Uma segunda execução da receita da baia reproduziu os dez KTX byte a byte. A validação gráfica desta revisão cobre o Linux.

Para ver a transição durante a condução, execute `python3 tools/wave.py play`. No ponto de partida, segure o botão esquerdo e arraste até ver o capô. Solte e acelere com W para sair da sombra. C alterna para a cabine.
