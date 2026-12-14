# Renderização e identidade visual

O pátio roda no Linux x86-64 com SDL3, X11/XWayland e Filament Vulkan. A perseguição é a vista inicial. A sessão também oferece cabine e três retrovisores. As seções abaixo também descrevem o trabalho previsto para outros mapas, plataformas e ferramentas. [Teste da câmera e do Gol no pátio](../planning/PERSEGUICAO.md)

A janela do jogo abre em tela cheia na resolução do monitor. No modo padrão, o Filament mira 60 quadros/s ajustando a resolução interna da vista principal entre 50% e 100% por eixo, com FXAA. Sem temporização de GPU, o modo padrão usa 75% por eixo. F8 alterna para amostragem fixa de até 2× por eixo. Ambos os modos limitam a resolução interna a 3840 × 2160. [Medição em Full HD](../planning/GOL_1080P.md)

O pátio prepara a reflexão especular em nove pontos sob a cobertura. O adaptador gráfico interpola essas amostras em função da posição do veículo apresentado. [Decisão sobre reflexos locais](../adr/0009-inspection-probes.md)

## 1. Decisão e fronteira

O Wave usa Filament como biblioteca de renderização. O jogo controla seu ciclo de execução, conteúdo, câmera e apresentação; Filament controla a execução gráfica. Esta escolha reduz o trabalho necessário para obter materiais e iluminação utilizáveis, preservando a operação por código e terminal.

Filament documenta materiais PBR, suporte a glTF por `gltfio` e exemplos desktop. Essas capacidades sustentam a escolha; não demonstram que a integração Wave já funciona. Consulte o [repositório oficial](https://github.com/google/filament) e a [documentação de gltfio](https://google.github.io/filament/dup/gltfio.html).

O módulo de renderização é o único proprietário do dispositivo, swapchain, views, texturas e recursos GPU. SDL3 fornece a janela. Não criar simultaneamente `SDL_Renderer`, dispositivo SDL_GPU, outro swapchain ou um contexto OpenGL concorrente para desenhar o HUD. A integração da UI deve passar pelo proprietário do frame.

Nenhum tipo Filament entra nos contratos da simulação, nos dados de veículo ou no formato de replay. Uma cena Filament é uma representação visual derivada, e não a fonte de verdade do jogo. Os handles gráficos ficam em tabelas internas associadas a IDs estáveis do Wave.

## 2. Contrato de entrada e propriedade dos recursos

O renderer consome um `PresentationState` imutável, já interpolado pelo coordenador `wave_game`. Ele identifica os `state_tick` de origem, alpha de apresentação, transforms finais, visibilidade, estado das luzes, câmera e parâmetros visuais necessários. O renderer não faz uma segunda interpolação. Ele não contém ponteiros para corpos físicos mutáveis. O renderer não decide colisões, marcha, velocidade ou resultado de uma interação.

Recursos têm um proprietário claro e estados explícitos: solicitado, carregando, pronto, falhou e liberando. O consumidor não recebe um handle aparentemente válido antes do upload terminar. Uma falha de asset obrigatório gera diagnóstico com ID, caminho, etapa e causa; uma textura de substituição só é permitida quando a política do asset a autoriza.

O carregamento de disco e a preparação de dados podem ocorrer em workers. A submissão de operações Filament ocorre no contexto e na ordem permitidos pelo pin adotado. Não espalhar chamadas gráficas arbitrárias em callbacks de carregamento, física ou áudio.

Buffers fornecidos a uploads permanecem vivos até a biblioteca liberar sua propriedade conforme a API usada. RAII coordena a ordem de destruição, mas não torna automaticamente seguro liberar memória ainda referenciada pela GPU. Destruir dependentes antes de seus recursos e finalizar trabalho pendente antes de destruir engine e janela. Evitar uma espera global por frame; usar sincronização apenas nas fronteiras que a exigem.

## 3. Coordenadas, câmera e conversões

O espaço Wave é destro: **+X à direita, +Y para cima e −Z à frente**. Distância é expressa em metros; ângulos internos, em radianos. Não interpretar a orientação de cada asset por tentativa visual.

O contrato de importação normaliza a frente de assets glTF de veículo convencionados em +Z para −Z por uma transformação no root de importação. Uma rotação de 180 graus em torno de Y mantém a orientação destra; inverter somente um eixo introduziria uma reflexão. Registrar a transformação aplicada no manifesto e aplicá-la também aos sockets e referências de colisão. Assets já normalizados não recebem a conversão novamente. A [especificação glTF 2.0](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) é a referência para interpretar transforms do arquivo.

Não copiar componentes de matrizes e quaternions entre bibliotecas presumindo layout igual. Usar funções pequenas de conversão com convenções documentadas e verificar um conjunto simples de poses conhecidas.

A câmera do cockpit nasce de um socket do veículo. Ajustes de altura, distância, FOV e amortecimento ficam em dados versionados. O atraso visual da câmera não altera a física. Câmeras de captura fixam pose e exposição; câmera de jogo pode ter conforto e resposta próprios. A perseguição usa o rumo horizontal da carroceria como referência mesmo em ré. Em curva, o atraso angular é limitado. Largar o arrasto do mouse devolve a câmera à traseira. O afastamento leva em conta as muretas do pátio.

Na [perseguição do Gol](../planning/GOL_REVISAO.md), com o carro parado, zoom neutro e espaço livre, o raio é de 6,45 m e o campo vertical é de 37°. O olho fica a cerca de 1,42 m do piso para deixar os pneus visíveis sob o para-choque. Até 20 m/s, a distância aumenta em até 0,42 m e o campo abre até 40°.

Na [inspeção externa do Gol](../planning/GOL_FORMA.md), baixar a câmera ou girar para a lateral e a frente aumenta gradualmente o raio da órbita até 8,25 m. Em espaço livre, o zoom passa a variar o campo de visão para preservar a perspectiva. A órbita alta volta ao raio de 5,50 m em repouso com zoom neutro. A câmera sobe perto das muretas considerando a projeção da carroceria sobre a normal da parede. As vigas limitam essa subida. Se os pilares ou a oficina encurtam a distância até o carro, o campo de visão volta a abrir.

A [vista da cabine](../planning/GOL_REVISAO.md) parte de uma inclinação de −0,224 rad em relação ao carro e usa balanço de branco e curva de sombras próprios para compensar o azul da luz indireta. A oclusão de ambiente em espaço de tela usa raio de 0,235 m na cabine e 0,39 m na câmera externa. O raio menor limita o escurecimento ao redor dos comandos pequenos.

## 4. Backends, versão e prova de integração

O candidato inicial é Vulkan nos dois sistemas. OpenGL é uma alternativa de diagnóstico/compatibilidade, adotada somente após build e teste específicos. Não anunciar suporte a todos os backends que Filament oferece se o Wave testou apenas um.

Fixar uma única revisão Filament para headers, bibliotecas, `gltfio`, `matc`, `cmgen` e auxiliares. O produto usa `UbershaderProvider` com materiais pré-compilados, ou um provider Wave de materiais preparados offline. Excluir `JitShaderProvider`/compilação de material em runtime do produto. O arquivo de ubershaders e, quando necessário, `uberz` vêm do mesmo pin; conferir os recursos glTF suportados pelo pacote de materiais. Ver [providers gltfio](https://google.github.io/filament/dup/gltfio.html). Artefatos de material e ambiente registram o pin e as opções do compilador de assets. Mudança de versão invalida caches pertinentes. Não carregar pacotes de material produzidos por uma instalação global desconhecida.

O adapter de janela é parte do Wave. Os exemplos oficiais Filament usam SDL2; o Wave usa a API SDL3 de propriedades nativas. A prova deve verificar formato de handle, lifetime e configuração específica do backend. Fontes: [BUILDING.md](https://github.com/google/filament/blob/main/BUILDING.md), [SDL_GetWindowProperties](https://wiki.libsdl.org/SDL3/SDL_GetWindowProperties) e [VulkanPlatform.h](https://github.com/google/filament/blob/main/filament/backend/include/backend/platforms/VulkanPlatform.h).

M0 precisa abrir janela, desenhar uma primitiva e um glTF mínimo, redimensionar, minimizar/restaurar, capturar um frame e encerrar corretamente. Uma captura por software permite verificar funcionalidade; não substitui o teste no driver/GPU alvo nem serve como benchmark de desempenho.

## 5. Materiais e iluminação

No pátio diurno, a tecla L controla um estado de apresentação da sessão. A luz começa ligada e persiste durante a troca de câmera e o reposicionamento. O adaptador procura cada material pelo nome no nó glTF. A emissão das lentes dianteiras e dos instrumentos acompanha o interruptor. A intensidade do freio prevalece sobre a de posição na mesma câmara vermelha. A ré permanece independente. Freio e ré vêm da pose apresentada. O brilho ao redor das altas luzes usa o efeito de bloom durante a inspeção da dianteira com os faróis ligados. A intensidade cai até zero na lateral. A perseguição normal e a cabine dispensam esse passe. A emissão não projeta um facho no piso. [Verificação no Gol](../planning/GOL_LUZES.md)

O primeiro conjunto visual contém pintura, metal, borracha, asfalto, vidro e emissivo. Cada material tem parâmetros legíveis e unidades/faixas documentadas. Preferir o modelo padrão e clear coat onde apropriado. Um shader novo exige um efeito concreto que os materiais existentes não atendam.

Texturas de cor e emissivas têm interpretação de cor explícita. Dados de normal, roughness, metallic e oclusão são tratados como dados lineares. Não tentar corrigir uma imagem escura multiplicando arbitrariamente exposição, albedo e intensidade de luz ao mesmo tempo. Identificar a etapa responsável. A [documentação de materiais](https://google.github.io/filament/main/materials.html) descreve as convenções do Filament.

Definir presets visuais versionados com exposição, tone mapping, antialiasing, sombras e pós-processamento. A calibração inicial usa uma cena pequena com materiais conhecidos, luz direcional e ambiente. Evitar autoexposição durante comparação visual; quando implementada para jogar, ela permanece desligável para captura reproduzível.

Sombras devem ser dimensionadas pelo conteúdo e pela distância útil. Primeiro provar contato de pneus, interior e carroceria. Qualidade maior não justifica cascatas e resoluções indiscriminadas. Medir a contribuição de cada view e preset antes de aumentar custos.

Transparência merece uma cena de teste própria: para-brisa, painel visto através dele, carroceria, reflexos e ordem de desenho. Documentar se o vidro usa transparência simples ou transmissão/refração e quais limitações foram aceitas. Não prometer vidro fisicamente completo sem demonstrar o caso do cockpit.

## 6. Preservação do Wave anterior

A migração visual começa por um inventário do commit de referência: geometrias, UVs, vertex colors, atributos customizados, máscaras, materiais, ambientes e iluminação pré-calculada. Registrar imagem de referência e significado de cada canal antes de exportar.

glTF é formato de intercâmbio; ele não transporta automaticamente a semântica de shaders, lightmaps e atributos específicos da Godot. Um asset exportado que abre sem erro pode estar visualmente incorreto. Usar metadados auxiliares e um adapter de material quando necessário.

Para iluminação pré-calculada, descrever o que o dado representa: oclusão, irradiância, cor final, máscara ou outro sinal. Não adicionar uma cor já iluminada a um material iluminado novamente. Um campo chamado `bake` sem unidade e significado não é um contrato aceitável.

M2 inclui um recorte pequeno da cabine e da rua. Comparar referência e novo renderer com câmera equivalente. Se a semântica não for reproduzível com o modelo disponível, registrar a diferença, investigar um material específico e decidir a estratégia com evidências. Não remover o efeito silenciosamente nem preservar nomes de arquivos enquanto se descarta seu conteúdo.

## 7. Retrovisores

Na cabine do Gol, cada espelho visível reflete o olho do motorista no plano do respectivo nó (`MirrorCenter`, `LeftMirror` ou `RightMirror`). A projeção assimétrica passa pelas bordas do vidro. O renderer testa a visibilidade de uma esfera que envolve cada espelho antes de renderizar a vista correspondente. Os alvos lineares RGBA16F medem 448 × 108 px no centro e 256 × 128 px em cada lateral. As vistas excluem as próprias superfícies de reflexão, sombras e refração de tela. A câmera externa dispensa esses passes e mantém a sonda do ambiente nas laterais. [Implementação](../../src/render/rear_mirror.cpp)

A prova M2 começa com um único espelho e objetos assimétricos identificáveis. Validar o lado esquerdo/direito, movimento relativo e comportamento quando a cabeça muda de posição. Não aplicar simultaneamente uma câmera refletida e uma inversão UV sem justificar ambas: isso pode inverter a imagem duas vezes. Uma câmera traseira aproximada pode ajudar a investigar, mas deve ser identificada como aproximação.

Excluir da view do espelho os próprios espelhos e outras superfícies que possam causar recursão ou leitura da textura durante sua escrita. Definir explicitamente camadas visíveis, clipping e visibilidade do interior/carroceria. Não presumir que usar o mesmo scene resolve essas escolhas.

Estabelecer ordem de produção e consumo dos render targets conforme a API do pin e verificar o resultado. A textura amostrada não pode estar sendo usada como destino da mesma passagem. Se houver necessidade de histórico ou buffers alternados, documentar o frame efetivamente mostrado.

O tratamento de cor do espelho é parte do contrato: escolher se seu target contém radiância linear ou imagem já processada e garantir que a superfície não aplique iluminação/tone mapping duplicados. Testar um patch de cor, texto assimétrico e luz intensa.

Resolução, frequência e distância de renderização são ajustáveis por preset. Registrar custo incremental por espelho. SSR e IBL continuam úteis para materiais, mas não substituem uma vista traseira funcional.

## 8. Ordem do frame e capturas

O coordenador processa entrada, avança ticks necessários, produz estado interpolado e solicita apresentação. O renderer recebe esse estado, resolve recursos prontos, atualiza câmeras/views, executa alvos auxiliares, desenha a cena principal e compõe HUD/debug na ordem validada.

Se a API indicar que não é possível iniciar um frame, respeitar essa condição e registrar a ocorrência relevante. Não avançar a simulação artificialmente para compensar uma falha de apresentação. Resize com dimensão zero não deve gerar divisão por zero ou uma cadeia infinita de recriação.

Captura é uma operação explícita. A leitura de pixels pode ser assíncrona; concluir o comando somente após confirmar que os bytes foram produzidos e o arquivo escrito. Registrar largura, altura, orientação, formato, espaço de cor e canal alpha. Para screenshot final, compor fundo e alpha conforme o contrato e não produzir uma imagem invisível no visualizador por alpha incorreto.

O caminho inicial grava RGBA bruto e metadados no executável gráfico. A ferramenta Python converte para PNG com Pillow e confere dimensões, stride e orientação. A captura de produto v1 usa frame RGBA8 opaco; ela não trata alpha premultiplicado como straight. Metadata inclui `run_id`, `frame_index`, hashes dos arquivos/manifesto e conclusão do readback. Não adicionar um encoder de imagens ao runtime somente para essa tarefa de desenvolvimento.

Metadados de captura incluem commit, pins, hash do conteúdo, cenário, seed, `state_tick`, câmera, resolução, backend, driver, exposição, preset e opções temporais. TAA, jitter e efeitos com histórico exigem aquecimento definido ou modo estável de captura. Nunca comparar capturas de cenas diferentes como se fossem regressão de renderização.

## 9. Desempenho e aceitação

Medir CPU e GPU separadamente, frametimes p50/p95/p99, uso de memória e custo das views auxiliares. Média de FPS isolada não descreve travamentos. O benchmark fixa percurso, duração, resolução, preset, conteúdo e máquina. Informar VSync e limitação de FPS. RenderDoc e Tracy são ferramentas de investigação; não precisam executar em todo teste.

Não usar números de orçamento como resultados obtidos. Uma melhoria só é atribuída à alteração depois de reproduzir condições comparáveis e explicar diferenças de qualidade.

| Marco | Entrega gráfica exigida |
|---|---|
| M0 | Janela e bridge provados; primitiva/glTF; captura e teardown |
| M1 | Carro e pista simples sincronizados com a física; cockpit utilizável |
| M2 | Materiais e iluminação representativos; prova de bake, espelho e UI |
| M3 | Integração visual completa do recorte jogável e presets consistentes |
| M4 | Recursos empacotados; ausência de dependência do checkout e dos compiladores de assets |

## 10. Instruções específicas para agentes

Antes de alterar rendering, identificar a view, o material e o estágio envolvidos. Reproduzir com uma cena mínima e guardar evidência. Mudar uma hipótese por vez. Consultar headers e samples do pin, não completar APIs de memória.

Não resolver erro visual alterando física, coordenadas ou assets globais sem provar a causa. Não introduzir renderer paralelo, framework gráfico novo ou fork Filament para contornar uma dificuldade local sem registrar a decisão arquitetural.

Ao concluir, informar cenário, frame observado, backend real, comparação produzida e o que permaneceu sem validação. Um build bem-sucedido não demonstra qualidade visual; uma imagem correta não demonstra estabilidade, desempenho ou funcionamento de todas as câmeras.
