# Luz e superfícies do pátio

O céu e as árvores vêm do panorama HDR *Park Parking*. Para a iluminação indireta, a receita lança raios a partir do centro do pátio, a 0,90 m do chão. Os raios que atingem o piso de 44 × 72 m ou as muretas de 1 m amostram as texturas de asfalto e concreto usadas no jogo, com a mesma escala e cor. As direções livres preservam as copas das árvores e o céu fotografado. A sonda é fixa e os reflexos acompanham a orientação da carroceria. [Receita da sonda](prepare_probe.py)

A receita integra a radiância do disco solar e da sua vizinhança no HDR antes de preencher o disco com o céu adjacente. Com essa medição e a luz do céu, calcula a luz que o piso e cada face das muretas devolvem ao Gol. No runtime, o Sol direcional cuida das altas luzes e das sombras. O cmgen do SDK Filament gera o mapa especular de 256 px por face e os coeficientes de irradiância a partir do panorama derivado de 1024 × 512. O céu visível usa a fotografia original a 1024 px por face.

| Fonte | Autor | Arquivos de entrada |
| --- | --- | --- |
| [Park Parking](https://polyhaven.com/a/park_parking) | Andreas Mischok | Panorama HDR Radiance 4K |
| [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Sergej Majboroda e Jenelle van Heerden | Cor, normal OpenGL, oclusão/rugosidade/metallic, JPEG 1K |
| [Precast Concrete Wall](https://polyhaven.com/a/precast_concrete_wall) | Dimitrios Savva | Cor, normal OpenGL, oclusão/rugosidade/metallic, JPEG 1K |

Os arquivos acima são cópias dos downloads da Poly Haven. Os nomes locais identificam o uso no pátio. As texturas de asfalto cobrem 4,04 m e as de concreto cobrem 1,59 m por repetição. A geometria dirigível e as marcações continuam na receita do Wave. [Licença CC0 dos assets](https://polyhaven.com/license)

Para regenerar `park_parking_indirect.hdr`, execute `python3 assets/yard/prepare_probe.py` com NumPy e OpenCV. O build do jogo consome o arquivo pronto.

## Visibilidade do céu sob o carro

O preparo offline usa o GLB completo para medir a fração de céu visível do asfalto e das faixas. Para regenerar a textura depois de editar a geometria, execute na raiz com NumPy, Pillow, trimesh 5.2.2 e embreex 4.4.0.post1 instalados no ambiente de autoria.

```sh
python3 tools/assets/bake_ground_visibility.py build/linux-yard/assets/gol.glb assets/yard/gol_ground_visibility.png
```

O pátio inclui o resultado no seu GLB. A projeção acompanha o Gol inclusive durante uma derrapagem. [Decisão de renderização](../../docs/adr/0007-ground-visibility.md)
