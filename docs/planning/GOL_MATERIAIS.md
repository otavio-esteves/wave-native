# Gol 1000 · Pintura e materiais externos

**12 de dezembro de 2026 · Linux · Filament Vulkan · 1920 × 1080**

À esquerda está a [revisão dos encaixes](GOL_ENCAIXES.md). À direita está o Gol atual. Cada par mantém a mesma câmera, posição, iluminação e exposição. Observe o reflexo no centro da porta sob a cobertura e o encontro do para-lama com a porta ao sol.

![Gol antes e depois, ao sol e na baia de inspeção](images/gol-cor/comparacao.jpg)

[Ver o Gol em Full HD](images/gol-cor/gol.jpg)

## Chapa, vidros e acabamento

Nas referências 4 e 66 de `docs/references/primary/`, o reflexo acompanha a chapa entre os arcos de roda. No jogo, uma ondulação no meio da porta interrompia o brilho. As normais agora seguem o perfil do vinco dos dois lados. O capô e o teto têm curvatura mais regular, e a coluna ao lado do vidro traseiro deixou de refletir o sol em zigue-zague.

As pranchas 10 e 18 orientaram a escolha de cor e textura. A tinta vermelha tem uma camada de verniz com microrrelevo. Dois mapas de 2048 × 384 amostras registram cor e acabamento ao longo do carro. A poeira reduz o brilho perto da soleira e das rodas. As sombras de contato acompanham os frisos, as maçanetas e as juntas. O vidro externo tem um tom discreto e permite ver os bancos. A vista interna mantém o material da cabine.

O plástico moldado ganhou grão com pequenas depressões. O aço tem uma borda mais polida e cavidades escuras nos parafusos. Um ajuste de até 0,23 mm fechou a fresta no anel interno da roda. O flanco do pneu tem nervuras e inscrições em relevo.

![Reflexos na coluna e no vinco, aro, parede do pneu e grão do para-choque](images/gol-cor/detalhes.jpg)

## Ópticas

As estrias do vidro repartem o foco quente. O pisca combina uma faixa clara com uma seção âmbar de células menores. Na vista de frente com a luz apagada, a área quase branca na metade inferior da lente caiu de 13,3% para 4,7%. Essa medida descreve somente esse reflexo. No quadro de 1920 × 1080, o recorte usa as colunas 803 a 1434 e as linhas 590 a 729, a partir do canto superior esquerdo, com os três canais RGB acima de 230 em 255.

![Antes e depois em detalhe, com o farol aceso e apagado](images/gol-cor/opticas.jpg)

As câmaras traseiras combinam a textura das fotos originais com o relevo dos prismas. Na mesma posição da baia, o freio acende a câmara vermelha interna e a ré acende a branca.

![Vidro traseiro na perseguição e sob a cobertura, luzes de freio e de ré](images/gol-cor/traseira.jpg)

## Verificação local

- O ensaio leu a vista do Filament fora da janela na Radeon R7 M260, com Mesa RADV 25.0.7. Foram 21 vistas com a câmera do jogo e três detalhes com a câmera de diagnóstico da [revisão anterior](GOL_ENCAIXES.md) em cada versão. As imagens receberam apenas recorte, redução e legenda.
- A primeira linha do comparativo usa posição X = 2 m, Z = −9 m, rumo −2,12 rad, órbita −2,42 rad, inclinação −0,106 rad e zoom 1,44. A segunda usa X = 4 m, Z = 17 m, rumo −1,8 rad, órbita −2,48 rad, inclinação −0,2 rad e zoom 1,31. O ensaio leu o nono e o oitavo quadros, respectivamente.
- Outras 18 poses do GLB gerado pelo build cobriram a saída da baia em intervalos de 20° de órbita. As poses são estáticas. O sol ainda pode tomar grande parte do capô em contraluz, e a lente apagada ainda reflete pontos claros. O facho no piso continua pendente.
- `python3 tools/wave.py build` gerou o mesmo GLB da comparação, byte a byte. O SHA-256 passou de `ed148d4f` a `6121bce8` em prefixos de oito dígitos. O arquivo passou de 38.707.236 para 40.771.928 bytes. [Manifesto completo](../../assets/gol/manifest.json)
- `sha256sum -c assets/gol/inputs.sha256` conferiu 81 entradas. As [receitas das ópticas](../../assets/gol/README.md) reproduziram os 19 PNGs byte a byte em uma pasta separada. Os cinco testes de `python3 tools/wave.py test` passaram. O glTF Validator registrou 421.487 triângulos, zero erros e zero avisos na fonte e no GLB. A comparação local das faces alteradas com as normais não encontrou novas inversões.
