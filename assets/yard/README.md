# Luz e superfícies do pátio

A sonda fotográfica ilumina a pintura, os vidros e a cabine e também fornece o horizonte. O cubemap visual de 1024 px por face e o mapa especular pré-filtrado de 256 px são gerados com o cmgen do SDK Filament do projeto. O Sol direcional usa a posição do disco solar na sonda. O mapa para luz indireta usa o céu ao redor para preencher o disco e mantém a vegetação refletida nas superfícies. A [receita offline](prepare_probe.py) reproduz esse derivado de 1024 × 512 com NumPy e OpenCV. O original fornece a imagem visível do céu.

| Fonte | Autor | Arquivos de entrada |
| --- | --- | --- |
| [Park Parking](https://polyhaven.com/a/park_parking) | Andreas Mischok | Panorama HDR Radiance 4K |
| [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Sergej Majboroda e Jenelle van Heerden | Cor, normal OpenGL, oclusão/rugosidade/metallic, JPEG 1K |
| [Precast Concrete Wall](https://polyhaven.com/a/precast_concrete_wall) | Dimitrios Savva | Cor, normal OpenGL, oclusão/rugosidade/metallic, JPEG 1K |

Os arquivos acima são cópias dos downloads da Poly Haven. Os nomes locais identificam o uso no pátio. As texturas de asfalto cobrem 4,04 m e as de concreto cobrem 1,59 m por repetição. A geometria dirigível e as marcações continuam na receita do Wave. [Licença CC0 dos assets](https://polyhaven.com/license)

A regeneração local com NumPy 2.5.5 e OpenCV 5.1.0 reproduziu os mesmos bytes de `park_parking_indirect.hdr`. O build do jogo consome esse arquivo pronto.
