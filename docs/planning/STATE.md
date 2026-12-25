# Estado atual e continuidade

**Atualização de 25/12/2026.** M0 está em andamento. A primeira fatia jogável já permite dirigir o Gol 1000 no Linux e exercita parte de M1.

## O que está disponível

- Um pátio de 44 × 72 m com limites físicos, faixas de frenagem, vagas e círculo de manobra. O Gol vermelho usa a revisão local da carroceria e da cabine, com materiais de pintura, vidro, borracha e tecido. [Modelo e proveniência](../../assets/gol/README.md)
- A sessão começa com a câmera centralizada atrás do Gol. Ela acompanha o rumo da carroceria em curva e em ré. Arrastar com o botão esquerdo permite inspecionar o carro e soltar traz a visão de volta à pista. C leva ao banco do motorista, com volante, velocímetro e três retrovisores funcionais. L alterna os faróis, as lanternas de posição e o painel. [Execução e controles](../../README.md)
- W/S ou ↑/↓ freiam antes de trocar de sentido. A/D ou ←/→ esterçam. Espaço aciona o freio de mão nas rodas traseiras. O jogo e o cenário headless usam a mesma física Jolt. A janela opera com simulação a 120 Hz. O cenário pode selecionar de 30 a 480 Hz.
- A janela SDL3 e o renderer Filament Vulkan usam céu e luz capturados, sol com sombras e materiais de asfalto e concreto. Na baia de inspeção, o telhado e as vigas se refletem no carro conforme ele se desloca. [Fontes do pátio](../../assets/yard/README.md)
- A autoria do Gol usa glTF com geometria, materiais, pontos de montagem e texturas editáveis. O build gráfico prepara o GLB com Python a partir deste checkout. [Decisão e verificação da migração](../adr/0008-gol-gltf-source.md)
- Presets CMake Linux, wrapper Python e cenários JSON de entrada por tick. [Registro de comandos](../commands.json)

## Verificação e limites

A [correção do perfil de 25/12](GOL_PERFIL.md) ajustou o Gol às medidas externas do manual. A chapa tem 1,601 m de largura e o modelo mede 3,810 m de comprimento e 1,343 m de altura. As capturas comparam os mesmos ângulos antes e depois. O build Linux passou nos cinco testes. A colisão e as alturas de suspensão continuam com a configuração anterior.

A [segunda revisão de 25/12](GOL_REFERENCIA.md) muda a posição das colunas, os para-lamas, as rodas, os instrumentos, o volante e os bancos. A tecla L acende também as luzes de posição dianteiras âmbar. As verificações no Linux incluem as vistas do jogo e a folga entre painel e portas. A física foi preservada.

A [primeira remodelagem de 25/12](GOL_25.md) traz comparações da carroceria e da cabine com a versão de 13/12. O build gráfico do Linux passou nos cinco testes. As capturas mostram poses estáticas, inclusive com esterço e velocidade indicada de 68,4 km/h. A avaliação visual em movimento ainda está pendente.

Após a correção da lentidão, o modo padrão ajusta a resolução interna conforme a carga da GPU. No teste em 1080p com a Radeon R7 M260, o tempo mediano de GPU na posição inicial caiu de 56,6 para 19,1 ms. A Intel HD 4400 ainda apresenta picos. [Medição da correção](GOL_1080P.md#correção-da-lentidão-de-12122026)

A [revisão do encaixe das portas](GOL_PORTAS.md) corrige a sobreposição dos forros com as extremidades do painel. Na região amostrada dos dois lados, a menor folga passou de −11,75 para 2,70 mm. O relatório mostra a cabine, os bancos, os vincos da chapa e a dianteira em 1080p.

A [comparação anterior do Gol](GOL_REVISAO.md) mostra as mudanças no painel, nos bancos, nas rodas, nas ópticas dianteiras e nas junções da chapa. A câmera de perseguição está mais baixa e o motorista enxerga mais do painel. A física permanece igual. Na Radeon R7 M260, em uma manobra curta com saída adaptativa em 1080p, as medianas de GPU foram 14,35 ms na perseguição e 19,50 ms na cabine.

A [revisão de 13/12](GOL_SERIE.md) ajusta o perfil das janelas, a estampagem dos para-lamas, a relação visual entre pneu e roda, as lentes e a cabine. A correção do [encaixe das lanternas traseiras](GOL_SERIE.md#encaixe-das-lanternas-traseiras) fecha a quina e alinha a guarnição à chapa dos dois lados. O rádio AM/FM, a chave e os componentes sob o assoalho são visuais.

A [revisão de 12/12](GOL_FIDELIDADE.md) registra os encaixes e o acabamento do painel, o tecido dos bancos, os forros de porta, a iluminação dos instrumentos, a pintura e as ópticas. A verificação usou poses estáticas no Linux com Filament Vulkan.

A [revisão de pintura e materiais](GOL_MATERIAIS.md) mostra os reflexos nos vincos da chapa, o grão dos plásticos, as rodas e as ópticas sob a mesma luz em cada comparação. O [comparativo dos encaixes](GOL_ENCAIXES.md) mostra a junção do capô com as ópticas, o retorno dos piscas no para-lama e o alinhamento das portas com os frisos. A [comparação de proporções e carroceria](GOL_FORMA.md) separa o efeito da câmera de inspeção das mudanças nos para-choques, faróis e tampa traseira. A [revisão da dianteira e da cabine](GOL_LUZES.md) mostra a comparação com o modelo de 04/12, a emissão das ópticas e o interior. A [revisão do Gol na baia](GOL_BAIA.md) compara a dianteira, as lanternas e o enquadramento da cabine com as referências do projeto. O [comparativo do acabamento](GOL_ACABAMENTO.md) registra a pintura, a curvatura da chapa e do para-brisa, as rodas e os materiais da cabine em 1080p. A [verificação gráfica em 1920 × 1080](GOL_1080P.md) registra os contornos, os materiais do Gol e o custo de cada modo na GPU de teste. O [teste de perseguição no Linux](PERSEGUICAO.md) registra a nova traseira, as luzes de freio e de ré e a câmera em movimento. O [teste anterior da cabine, do exterior e dos controles](GOL_TEST.md) registra capturas do jogo e a comparação física da mesma curva com e sem freio de mão. O [relatório da primeira sessão](YARD_TEST.md) registra a base de condução e colisão no Linux. Os ajustes físicos são provisórios. Gravação de replay, telemetria completa, áudio e menu continuam no roteiro.

## Continuidade

Conferir em movimento o brilho do capô em contraluz e os pontos claros que ainda aparecem nos faróis apagados. Conferir a transição da câmera em movimento junto às muretas. O facho dos faróis no piso ainda está pendente. Avaliar o custo dos retrovisores em movimento e a progressividade da derrapagem durante uma sessão de jogo. As imagens 11 e 15 em `docs/references/primary/` mostram o enquadramento de perseguição desejado. As pranchas de estúdio e de materiais orientam a avaliação das superfícies do Gol. O primeiro build Windows com MSVC e o porte Android estão pendentes. Android requer NDK, SDK gráfico por ABI, controles por toque e tratamento de pausa/restauração. A decisão de plataforma, os pins usados no Linux e as condições de distribuição da arte estão na [decisão do pátio](../adr/0006-linux-yard.md) e no [registro do modelo](../../assets/gol/README.md).

A prova do gate M0 nas demais plataformas, implantação de CI do runtime e homologação de distribuição permanecem abertas. O [relatório documental](../VALIDATION_REPORT.md) descreve o pacote anterior ao runtime.
