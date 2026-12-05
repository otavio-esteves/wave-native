# Luz e superfícies do pátio

O céu e as árvores vêm do panorama HDR *Park Parking*. Para a iluminação indireta, a receita lança raios a partir do centro do pátio, a 0,90 m do chão. Os raios que atingem o piso de 44 × 72 m ou as muretas de 1 m amostram as texturas de asfalto e concreto usadas no jogo, com a mesma escala e cor. As direções livres preservam as copas das árvores e o céu fotografado. A área aberta usa essa sonda. Na baia de inspeção, a posição do Gol também determina quais superfícies aparecem no reflexo. [Receita da sonda](prepare_probe.py)

A receita integra a radiância do disco solar e da sua vizinhança no HDR antes de preencher o disco com o céu adjacente. Com essa medição e a luz do céu, calcula a luz que o piso e cada face das muretas devolvem ao Gol. No runtime, o Sol direcional cuida das altas luzes e das sombras. O cmgen do SDK Filament gera o mapa especular de 256 px por face e os coeficientes de irradiância a partir do panorama derivado de 1024 × 512. O céu visível usa a fotografia original a 1024 px por face.

| Fonte | Autor | Arquivos de entrada |
| --- | --- | --- |
| [Park Parking](https://polyhaven.com/a/park_parking) | Andreas Mischok | Panorama HDR Radiance 4K |
| [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Sergej Majboroda e Jenelle van Heerden | Cor, normal OpenGL, oclusão/rugosidade/metallic, JPEG 1K |
| [Precast Concrete Wall](https://polyhaven.com/a/precast_concrete_wall) | Dimitrios Savva | Cor, normal OpenGL, oclusão/rugosidade/metallic, JPEG 1K |

Os arquivos acima são cópias dos downloads da Poly Haven. Os nomes locais identificam o uso no pátio. As texturas de asfalto cobrem 4,04 m e as de concreto cobrem 1,59 m por repetição. A geometria dirigível e as marcações continuam na receita do Wave. [Licença CC0 dos assets](https://polyhaven.com/license)

Para regenerar `park_parking_indirect.hdr`, execute `python3 assets/yard/prepare_probe.py` com NumPy e OpenCV. O build do jogo consome o arquivo pronto.

## Reflexos sob a cobertura

As vigas, as telhas, os painéis opalinos e a oficina usam a mesma geometria no pátio e no preparo da iluminação. A receita mede a luz em nove posições a 0,90 m do chão. Calcula a parte do céu escondida pelas telhas, o sol sobre as faces expostas e a sombra sobre o piso. O cmgen prepara quatro níveis de rugosidade para cada posição e uma amostra da área aberta. O renderer interpola os mapas HDR conforme o carro atravessa a baia. [Geometria da cobertura](../../src/render/inspection_canopy.py) · [Receita das sondas](bake_inspection_probes.py)

Para atualizar os arquivos KTX após editar a estrutura, execute na raiz com NumPy, OpenCV e embreex no ambiente de autoria e o SDK Filament do projeto extraído em `deps/sdk/filament`.

```sh
python3 assets/yard/bake_inspection_probes.py --cmgen deps/sdk/filament/bin/cmgen
```

O build copia as sondas prontas para a pasta de recursos do jogo. [Decisão e limites da aproximação](../../docs/adr/0009-inspection-probes.md)

## Visibilidade do céu sob o carro

O preparo offline usa o GLB completo para medir a fração de céu visível do asfalto e das faixas. Para regenerar a textura depois de editar a geometria, execute na raiz com NumPy, Pillow, trimesh 5.2.2 e embreex 4.4.0.post1 instalados no ambiente de autoria.

```sh
python3 tools/assets/bake_ground_visibility.py build/linux-yard/assets/gol.glb assets/yard/gol_ground_visibility.png
```

O pátio inclui o resultado no seu GLB. A projeção acompanha o Gol inclusive durante uma derrapagem. [Decisão de renderização](../../docs/adr/0007-ground-visibility.md)
