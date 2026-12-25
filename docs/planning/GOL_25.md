# Gol 1000 em 25 de dezembro de 2026

À esquerda, o modelo de 13/12. À direita, a remodelagem de 25/12. Cada par usa a mesma posição do carro, orientação, luz, zoom e entrada de câmera. O ponto de vista do motorista faz parte do modelo e mudou na revisão.

## Carroceria

A [prancha de estúdio](../references/primary/Pasted%20image.png) e o [perfil 21](../references/primary/Pasted%20image%20%2821%29.png) orientaram o desenho. A coluna central ficou mais vertical. A janela traseira se alonga em direção à tampa, e a travessa acima do para-brisa agora encontra a borracha. A linha do capô, o volume dos para-lamas e a curvatura das portas mudam o caminho do reflexo ao longo da chapa.

![Dianteira nas duas versões](images/gol-25/front.jpg)

O novo perfil dos para-choques acrescenta 48 mm ao comprimento visual. O centro das rodas tem tampa preta, ressalto circular e quatro parafusos sextavados. Os retrovisores laterais têm carcaça e suporte próprios. O vidro de cada espelho acompanha o tamanho da abertura.

![Perfil direito e rodas nas duas versões](images/gol-25/side.jpg)

![Traseira nas duas versões](images/gol-25/back.jpg)

[Faróis apagados](images/gol-25/headoff.jpg) · [Câmera de perseguição na baia](images/gol-25/chase.jpg) · [Vista baixa sob a cobertura](images/gol-25/low.jpg)

## Cabine

Usei a [prancha 2](../references/primary/Pasted%20image%20%282%29.png) para o desenho do volante e dos forros, a [vista 12](../references/primary/Pasted%20image%20%2812%29.png) para o enquadramento e a [prancha 65](../references/primary/Pasted%20image%20%2865%29.png) para a variante com rádio.

O aro contínuo tem 382 mm de diâmetro externo. Os raios descem do botão da buzina e voltam a subir junto à empunhadura. A moldura dos instrumentos foi refeita com uma borda curva e recesso para a lente. O novo ponto de vista aproxima o aro da borda inferior da tela e deixa a escala visível acima da buzina.

![Vista do motorista nas duas versões](images/gol-25/driver.jpg)

Os forros têm uma faixa superior acolchoada, dois vincos, maçaneta embutida, manivela, puxador com vão para os dedos e porta-objetos. Os bancos dianteiros têm abas mais planas na região dos ombros. A luz indireta nos tecidos, nos plásticos e na chapa usa a oclusão recalculada em repouso.

![Banco dianteiro, console e porta do passageiro](images/gol-25/door.jpg)

![Encosto dianteiro e banco traseiro](images/gol-25/seats.jpg)

[Porta do motorista](images/gol-25/left.jpg) · [Painel e rádio](images/gol-25/dash.jpg) · [Volante esterçado e velocímetro a 68,4 km/h](images/gol-25/turn.jpg)

## Verificação

Linux x86-64, Filament Vulkan, Intel HD Graphics 4400 com HasVK. O driver avisou que o suporte Vulkan no Haswell é incompleto. Uma cópia instrumentada de `Yard` capturou o terceiro quadro de cada pose em 1920 × 1080 com amostragem alta. Os pares foram reduzidos e receberam legendas. As imagens individuais estão em resolução integral. Os arquivos locais do ensaio e os parâmetros de câmera estão em `artifacts/gol-25/`.

- `python3 tools/wave.py build` gerou os dois GLBs. O GLB do Gol é idêntico ao usado nas capturas. A geometria tem 628.847 triângulos na cena, contando as quatro rodas. A verificação dos índices, das normais e da orientação das faces encontrou zero triângulos degenerados ou com orientação oposta à média das normais dos vértices.
- `python3 tools/wave.py test` passou nos cinco testes de empacotamento, câmera e simulação. `sha256sum -c assets/gol/inputs.sha256` confirmou as 89 entradas.
- A visibilidade do céu sob o carro foi recalculada com `tools/assets/bake_ground_visibility.py`. O modelo usa a física do pátio com os mesmos pontos de suspensão e raio de rolamento.

O ensaio visual usou poses estáticas. A vista com esterço usa 0,24 rad nas rodas dianteiras e velocidade de 19 m/s. A condução em movimento, o custo de renderização e o Windows ainda precisam de verificação nesta revisão. A iluminação do pátio e a ausência de motorista visível deixam diferenças para as cenas de rua das referências.
