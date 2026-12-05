# Acabamento do Gol 1000 no pátio

![Gol na vista externa baixa, com o sol de lado e a copa das árvores refletida no para-brisa](images/gol-acabamento/gol-1080p.jpg)

A mudança mais visível em movimento é a faixa de luz que percorre o paralama e a porta quando o Gol faz uma curva. O novo abaulamento do capô chega a 12,5 mm no centro. O verniz acompanha a orientação de cada painel, enquanto a poeira junto à soleira interrompe parte do brilho. O centro do para-brisa avançou 19 mm, mantendo as bordas nas guarnições. Com isso, o céu e as árvores aparecem em partes diferentes do vidro conforme o carro vira. [Veja os reflexos mudarem em uma órbita de oito segundos no jogo.](images/gol-acabamento/orbita.mp4)

![Mesma vista antes e depois. Os recortes mostram chapa e para-brisa, roda e para-choque traseiros, painel e volante.](images/gol-acabamento/comparacao.jpg)

O grão do para-choque, do painel e do volante agora se repete pela superfície. O mapeamento anterior prendia a amostragem à borda da textura em grande parte dessas peças. O disco de aço tem um lábio mais polido que a face pintada e os rebaixos dos parafusos. Na dianteira, a lente deixa passar luz até o refletor, as cinco lâminas da grade ganham uma borda legível na sombra e o pisca combina uma face clara com uma lateral âmbar. A vista externa usa o mapeamento de tons PBR Neutral do Filament com uma curva para recuperar detalhe nas sombras. [Fontes do modelo, texturas e receitas](../../assets/gol/README.md)

## Condições da comparação

O par compara o commit `3e0abd6` com o GLB da primeira revisão de acabamento, SHA-256 `3cc8c8d2f44c617c342d879a18cbc4d5d1b44972767ee496b3ba2e43a41e4f50`. Os quadros vieram do renderer Vulkan do jogo com pose fixa, alvo de leitura RGBA e 23 quadros por vista. Em cada par, o carro está em (0, 0, 17) m, com a mesma câmera, iluminação do pátio, exposição e qualidade padrão a 1920 × 1080. No primeiro par o rumo é 45°, a órbita é 2,38 rad, a inclinação adicional é −0,17 rad e o zoom é 1,30. Os recortes receberam apenas redimensionamento e rótulos. As referências 1, 4 e 10 em `docs/references/primary/` orientaram a leitura da forma, das ópticas e dos materiais.

## Custo de GPU em 1080p

Radeon R7 M260, Debian 13, Mesa RADV 25.0.7 e Filament 1.56.0. O ensaio percorreu a mesma curva de perseguição por 200 quadros em cada versão. O temporizador do renderer forneceu 167 amostras distintas após o aquecimento. O custo medido exclui a apresentação da janela e a leitura de pixels.

| Qualidade padrão | Mediana | Percentil 95 |
| --- | ---: | ---: |
| Antes | 46,26 ms | 46,58 ms |
| Atual | 46,49 ms | 47,40 ms |

A taxa de 60 quadros por segundo exigiria 16,67 ms por quadro. A iluminação refletida ainda vem de uma sonda fixa do pátio, o que limita a mudança dos reflexos ao passar perto de uma mureta.

## Verificação

`python3 tools/wave.py build` preparou o GLB. Os cinco testes de `python3 tools/wave.py test` passaram. O glTF Validator 2.0.0-dev.3.10 apontou 305.295 triângulos, zero erros e zero avisos tanto para a fonte quanto para o GLB. O empacotamento isolado com `python3 -I -S tools/assets/rebuild_gol.py` produziu os mesmos bytes do build.

Na sessão interativa com SDL3 e XWayland, o jogo abriu em 1920 × 1080. Foram conferidas a vista inicial de perseguição, a inspeção externa, a cabine, uma curva a 21 km/h e a frenagem.

Para inspecionar no jogo, execute `python3 tools/wave.py play`. Segure o botão esquerdo e arraste para observar a lateral contra o sol. Use a roda do mouse para aproximar os pneus e as lentes. Pressione C para ver o painel e o volante.
