# Gol 1000 do pátio

O Gol usa a carroceria, as quatro rodas e a cabine do Wave. A origem fica no chão, entre os eixos, com +Y para cima e −Z para frente. O modelo mede 3,891 m de comprimento, 1,879 m de largura com os retrovisores e 1,379 m de altura. Cada roda gira em torno do centro do pneu, a 0,284 m do piso em repouso.

A base é o commit `d8374de68c2f42a1da254d03858b81a301c85aa9` do Wave. A revisão de arte local de 04/12/2026 forneceu a carroceria com teto abaulado e porta-luvas fechado, rodas, volante, atlas do console e tecido canelado. Os bytes dessas revisões acompanham este diretório para permitir a regeneração a partir de um checkout limpo do commit. Os demais materiais e texturas vêm do commit. A licença de distribuição da arte está pendente no projeto de origem. [Cena original](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/scenes/cars/player_car.tscn) · [Proveniência do Wave](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/docs/assets.md) · [Manifesto do GLB](manifest.json)

## Aparência e pontos de montagem

- A pintura combina pigmento vermelho, verniz PBR e a sonda de luz do pátio. Uma camada leve de poeira aumenta a rugosidade junto à soleira e aos arcos das rodas. As bacias prateadas dos faróis conservam os prismas sob a lente transparente. As setas e lanternas têm difusores texturizados a partir das fotografias da óptica original. A seção traseira do teto forma uma dobra contínua até a tampa. A chapa estampada inclui o rebaixo da placa, a borda inferior, os cantos das colunas e os arcos dos paralamas. O para-choque tem superfície moldada, estrias no piso e retorno lateral. O braço, a articulação e a palheta traseira têm geometria própria sobre o vidro com oito filamentos do desembaçador. O rádio e os controles de ventilação usam as inscrições do console local.
- O painel tem uma escala central de 0 a 200 km/h, ponteiro em relevo e dois indicadores laterais ilustrativos. O mostrador e as inscrições traseiras foram desenhados para esta versão, com tipos DejaVu Sans Condensed. A receita está em [print_gol_cluster.py](../../tools/assets/print_gol_cluster.py).
- A visibilidade do céu gravada no alfa dos vértices da cabine alimenta a oclusão da luz indireta. Tecidos, vinil, aro e lentes preservam os relevos correspondentes em espaço tangente. As áreas centrais dos bancos usam malha canelada e as abas laterais usam courvin grafite.
- `DriverEye` localiza o motorista. `SteeringWheel` gira sobre a coluna inclinada e `SpeedNeedle` gira a partir da posição de zero da escala. `MirrorCenter` posiciona a imagem do retrovisor central. Os dois espelhos externos refletem a sonda de ambiente. Os nós `BrakeLamps` e `ReverseLamps` contêm os refletores de freio e ré sob as lentes. `GlassInner` e `GlassOuter` permitem regular a vista da cabine e o reflexo exterior.
- `FrontLeft`, `FrontRight`, `RearLeft` e `RearRight` posicionam as quatro rodas. O disco de aço tem nove janelas oblongas estampadas e quatro parafusos, conforme a prancha de estúdio. As coordenadas, os materiais e as texturas estão embutidos no GLB.

## Regeneração

O jogo lê o GLB pronto. Para reproduzir a conversão, execute na raiz do Wave Native com Python 3.12+, Git e o editor Godot 4.7.2. O comando usa um projeto temporário e extrai os dados fixados do repositório legado.

```sh
sha256sum -c assets/gol/inputs.sha256
python3 tools/assets/rebuild_gol.py --legacy ../Wave --godot godot --output /tmp/gol.glb
sha256sum /tmp/gol.glb assets/gol/gol.glb
```

O campo `recipe_sha256` do manifesto identifica os bytes de [inputs.sha256](inputs.sha256), que lista as fontes locais e os scripts de preparo. A regeneração das estampas, opcional para quem edita o desenho, usa Pillow e a família DejaVu instalada. A licença da fonte acompanha a distribuição DejaVu. [Licença DejaVu](https://dejavu-fonts.github.io/License.html)

O glTF Validator do Khronos 2.0.0-dev.3.10 verificou o GLB no Linux com zero erros e zero avisos. As mensagens informativas tratam de tangentes fornecidas sem mapa normal, UVs sem textura, imagens de proporções livres e pontos de montagem sem geometria. A condução e a câmera dependem do runtime.
