# Gol 1000 do pátio

O Gol usa a carroceria, as quatro rodas e a cabine do Wave. A origem fica no chão, entre os eixos, com +Y para cima e −Z para frente. O modelo mede 3,892 m de comprimento, 1,879 m de largura com os retrovisores e 1,379 m de altura. Cada roda gira em torno do centro do pneu, a 0,284 m do piso em repouso.

A fonte de autoria é a [cena glTF](source/gol.gltf). Ela contém materiais, hierarquia e pontos de montagem. As referências da cena apontam para a [geometria](source/gol.bin) e as [texturas](source/textures/). É possível editar um material ou a posição do olho do motorista no JSON, substituir uma textura pelo nome ou abrir a cena em um modelador compatível com glTF para trabalhar na chapa.

O Gol veio do Wave no commit `d8374de68c2f42a1da254d03858b81a301c85aa9`. A revisão de 04/12/2026 trouxe a nova traseira, a cabine e as lanternas. O registro da exportação original permanece no histórico. A licença de distribuição da arte continua pendente no projeto de origem. [Exportador histórico](https://github.com/otavio-esteves/wave-native/tree/04d5fda4c39ed239e4f6985bae3ce7d317a15d7d/tools/assets) · [Proveniência do Wave](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/docs/assets.md) · [Manifesto do Gol](manifest.json)

## Aparência e pontos de montagem

- A pintura combina pigmento vermelho, verniz PBR e a sonda de luz do pátio. Uma camada leve de poeira aumenta a rugosidade junto à soleira e aos arcos das rodas. Cada farol tem um refletor parabólico de alumínio, uma lâmpada H4 com anteparo e uma lente separada com prismas moldados. O relevo do vidro e o reflexo da bacia mudam com o ângulo de observação. As setas e lanternas têm difusores texturizados a partir das fotografias da óptica original. A seção traseira do teto forma uma dobra contínua até a tampa. A chapa estampada inclui o rebaixo da placa, a borda inferior, os cantos das colunas e os arcos dos paralamas. O para-choque tem superfície moldada, estrias no piso e retorno lateral. O braço, a articulação e a palheta traseira têm geometria própria sobre o vidro com oito filamentos do desembaçador. O rádio e os controles de ventilação usam as inscrições do console local.
- O painel tem uma escala central de 0 a 200 km/h, ponteiro em relevo e dois indicadores laterais ilustrativos. O mostrador e as inscrições traseiras foram desenhados para esta versão, com tipos DejaVu Sans Condensed. A receita está em [print_gol_cluster.py](../../tools/assets/print_gol_cluster.py).
- A visibilidade do céu gravada no alfa dos vértices da cabine alimenta a oclusão da luz indireta. Tecidos, vinil, aro e lentes preservam os relevos correspondentes em espaço tangente. As áreas centrais dos bancos usam malha canelada e as abas laterais usam courvin grafite.
- `DriverEye` localiza o motorista. `SteeringWheel` gira sobre a coluna inclinada e `SpeedNeedle` gira a partir da posição de zero da escala. `MirrorCenter` posiciona a imagem do retrovisor central. Os dois espelhos externos refletem a sonda de ambiente. Os nós `BrakeLamps` e `ReverseLamps` contêm os refletores de freio e ré sob as lentes. `GlassInner` e `GlassOuter` permitem regular a vista da cabine e o reflexo exterior.
- `FrontLeft`, `FrontRight`, `RearLeft` e `RearRight` posicionam as quatro rodas. O disco de aço tem nove janelas com bordas curvas, quatro rebaixos de parafuso e um lábio enrolado. A banda de rodagem e a parede lateral do pneu têm coordenadas de textura, normais e rugosidade próprias. As coordenadas, os materiais e as texturas estão embutidos no GLB.

A chapa do capô tem duas nervuras e a junção do teto com a tampa descreve uma curva contínua. O vidro externo transmite a luz da cabine e reflete a sonda do pátio. As duas placas combinam chapa com borda prensada, letras em relevo e parafusos com arruelas. [Fotos no jogo e comparação das rodas](../../docs/planning/GOL_1080P.md)

## Regeneração

O build gráfico executa o [empacotador Python](../../tools/assets/rebuild_gol.py) e grava o GLB autocontido em `build/linux-yard/assets/gol.glb`. O Ninja acompanha as dependências que a cena referencia, inclusive quando a URI de uma textura muda. Para gerar o carro isoladamente em qualquer diretório, use Python 3.12 ou superior a partir da raiz do checkout.

```sh
python3 tools/assets/rebuild_gol.py --output build/linux-yard/assets/gol.glb
```

O preparo usa a biblioteca padrão de Python. O jogo lê o resultado pelo Filament. A opção `--source` permite empacotar outra cópia da cena enquanto se trabalha nela. A suíte `python3 tools/wave.py test --suite assets` altera, em uma cópia temporária, a tinta, a posição do motorista e os pixels de uma textura e confere o arquivo que o jogo receberá.

A geometria da carroceria, das rodas e da cabine está materializada em malhas glTF. Para redesenhar as estampas do painel e as inscrições da tampa, execute `python3 tools/assets/print_gol_cluster.py` com Pillow e as fontes DejaVu instaladas. Os PNGs escritos em `source/textures/` entram no próximo build. Use `--output-dir` para comparar uma regeneração em separado. [Licença das fontes DejaVu](https://dejavu-fonts.github.io/License.html)

As superfícies ópticas das quatro lanternas traseiras também têm uma [receita Python](../../tools/assets/print_gol_lamps.py). Execute `python3 tools/assets/print_gol_lamps.py` com NumPy e Pillow para redesenhar cor, relevo e emissão. Freio e pisca compartilham um mesmo mapa de relevo. O teste de migração reproduziu os pixels dos nove PNGs distintos e das três estampas do painel e da tampa.

O [inventário das entradas](inputs.sha256) registra os hashes das fontes, do empacotador e das duas receitas de desenho. O campo `recipe_sha256` do [manifesto](manifest.json) identifica esse inventário. `cooked_path` é relativo à pasta de assets do executável. No Linux, `sha256sum -c assets/gol/inputs.sha256` permite conferir a revisão publicada. [Comparação com a exportação anterior](../../docs/adr/0008-gol-gltf-source.md)
