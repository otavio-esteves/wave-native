# 0009 — Reflexos do Gol na baia de inspeção

**Decisão de 04/12/2026.** Ao cobrir parte do pátio, o para-brisa ainda refletia céu aberto mesmo com o telhado sobre o carro. Preparar a reflexão especular em nove pontos da baia usando os triângulos que o jogo desenha. Manter no adaptador do Filament uma única textura de reflexão atualizada pela posição interpolada do veículo.

O preparo usa a radiância do panorama diurno, o sombreamento da estrutura e a luz transmitida pelas chapas opalinas. Os pontos estão em X = −18, 0 e 18 m e Z = 8, 17 e 26 m. O cmgen do SDK produz cubemaps de 128 px por face, com quatro níveis para a rugosidade. O checkout inclui os resultados para que o jogador possa compilar com as dependências existentes. [Preparo dos recursos](../../assets/yard/README.md)

O adaptador mistura os quatro vizinhos em luz linear. Entre a borda da grade e a área aberta, mistura também uma amostra do ambiente externo. O sol ainda projeta as sombras da geometria a cada quadro. Um deslocamento inferior a 12 cm reutiliza a última mistura. Girar o carro ou a câmera muda a direção amostrada pelo material.

A aproximação atende um jogador e uma estrutura fixa. A cena inteira compartilha a mesma reflexão. A mistura entre pontos suaviza as arestas das vigas e a irradiância difusa usa o céu do pátio. Veículos próximos entre si ou objetos móveis que precisem aparecer nos reflexos exigem outra solução. [Verificação no jogo](../planning/GOL_BAIA.md)
