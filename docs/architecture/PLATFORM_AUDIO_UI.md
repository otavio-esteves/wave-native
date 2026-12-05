# Plataforma, entrada, áudio e interface

**Estado:** contratos para implementação; o pacote documental não contém uma integração executável. **Fases:** M0 fundação, M1 direção, M2 integração visual/UI, M3 experiência completa do recorte e M4 distribuição.

## 1. Responsabilidades e dependências

| Subsistema | Tecnologia escolhida | Responsabilidade Wave |
|---|---|---|
| Janela, eventos e dispositivos de entrada | SDL3 | Inicialização, tradução de eventos e estado de plataforma |
| Gráficos e apresentação | Filament | Integração da janela, cena, views e composição |
| Áudio | miniaudio | Eventos sonoros, mixagem do jogo e lifetime |
| Ferramentas de diagnóstico | Dear ImGui | Painéis, inspeção e comandos de desenvolvimento |
| HUD e menus finais | RmlUi, condicionado ao gate M2 | Adapter Filament, documentos, estilos e navegação |

O coordenador mantém a autoridade sobre o estado do jogo. Entrada produz ações; UI produz intenções; áudio consome eventos; rendering consome snapshots. Nenhum desses consumidores modifica corpos físicos por uma referência escondida.

O alvo headless de simulação não depende de SDL3, Filament, RmlUi nem de um dispositivo de áudio. Separar isso em targets e dependências de compilação; um `if (headless)` depois de inicializar todos os subsistemas não atende ao contrato.

## 2. Plataforma desktop

M0 demonstra Windows x64/Win32 e Linux x64/X11. XWayland pode executar o caminho X11, mas o relatório precisa identificá-lo corretamente. Wayland nativo permanece um gate posterior, validando um preset/artefato específico quando necessário.

Filament expõe opções separadas de plataforma, incluindo Wayland desabilitado por padrão no arquivo consultado. Não presumir que SDL3 escolher Wayland automaticamente é compatível com o Filament compilado para X11. O bootstrap deve detectar e explicar a combinação incompatível, sem falhar depois com um handle incorreto. Consulte o [CMakeLists.txt do Filament](https://github.com/google/filament/blob/main/CMakeLists.txt).

O adapter usa propriedades nativas documentadas do [SDL3](https://wiki.libsdl.org/SDL3/SDL_GetWindowProperties). Manter a janela viva enquanto o backend precisa de seu handle. SDL não apresenta o frame do Filament; não chamar uma segunda operação de swap para a mesma janela.

Distinguir tamanho lógico da janela e resolução real em pixels. O viewport e as capturas usam pixels; layout e entrada consideram escala/DPI. Verificar mudança de monitor, resize, fullscreen e minimizar/restaurar. O estado de janela minimizada não pode produzir consumo CPU ilimitado.

Arquivos instalados são recursos somente de leitura. Saves, preferências e logs usam diretórios de usuário adequados à plataforma, obtidos pela camada de plataforma. Não depender do diretório corrente nem gravar ao lado do executável instalado. Mensagens de erro apresentam o recurso e a ação necessária de forma compreensível.

### Inicialização e encerramento

Inicializar em etapas que possam falhar independentemente: configuração, plataforma, renderer, conteúdo, UI e áudio. Registrar o que foi iniciado e desmontar em ordem inversa. Um erro parcial não pode executar destrutores sobre objetos nunca inicializados.

Encerramento sinaliza fim aos produtores, deixa consumidores finalizar trabalho necessário e só então libera dispositivos, recursos e janela. Callbacks assíncronos não podem capturar referências já destruídas. O jogo deve encerrar tanto pelo menu quanto pelo evento de fechar janela.

## 3. Entrada e ações do jogador

O mapa de entrada é declarativo e independente do dispositivo. O primeiro conjunto contém aceleração, freio, direção, freio de mão, troca de marcha, câmera, pausa e navegação de UI. Embreagem manual entra quando o comportamento veicular a usar de fato.

Definir para cada ação tipo, faixa, unidade, contexto e comportamento ao perder foco. Eixos de aceleração/freio usam valores normalizados de 0 a 1; direção, de −1 a 1. Teclado pode aplicar uma curva temporal configurável. Curvas e smoothing que afetam o carro avançam no relógio fixo de resolução de comandos, antes de cada tick; nunca usam o delta variável de render. SDL coleta eventos, e a camada de entrada calcula a intenção efetiva por tick. Um gamepad não deve receber a mesma suavização duplicada sem necessidade.

SDL3 oferece APIs de gamepad e joystick; a [categoria Gamepad](https://wiki.libsdl.org/SDL3/CategoryGamepad) é a referência de implementação. Um controle reconhecido como gamepad tem mapeamento distinto de um volante/joystick genérico. Não declarar suporte universal a volantes porque o dispositivo apareceu na enumeração.

M1 exige teclado e um caminho documentado de gamepad. Deadzone, inversão e sensibilidade são persistidos em configuração versionada mínima, com escrita atômica. Remapeamento de binds entra junto à extensão do contrato de input antes de ser oferecido; o schema de settings inicial ainda não contém uma tabela de binds. M3 acrescenta menus de configuração completos e recuperação de corrupção. Hotplug remove referências inválidas e neutraliza comandos contínuos; reconectar não pode manter aceleração presa.

Eventos físicos são traduzidos para ações antes de entrar na simulação. Registrar no replay o comando efetivamente consumido por tick, depois de curvas, deadzones e resolução de contextos. Replay não reproduz eventos de janela do sistema operacional.

Ao perder foco, neutralizar ações contínuas e aplicar a política de pausa do jogo local. Ao retomar, exigir estado coerente de entrada; não reaplicar uma tecla que deixou de ser observada. Um evento de pressionar difere de uma ação mantida: definir os dois casos para impedir múltiplas trocas de marcha involuntárias.

## 4. Roteamento entre UI, debug e direção

O roteamento tem contextos explícitos: gameplay, menu/modal e ferramenta de desenvolvimento. Modal recebe navegação exclusiva; campos de texto recebem texto, não atalhos de condução. O mesmo botão não pode confirmar um menu e acelerar o carro no mesmo evento.

Captura de mouse/teclado pelo ImGui ou RmlUi influencia o roteador, mas não deve impedir observar eventos de fechar janela, perda de foco ou desconexão de dispositivo. Eventualmente consumir gameplay não significa descartar o evento de plataforma por completo.

Um painel de ajuste de suspensão produz uma intenção identificada. No replay v1, a configuração física é imutável: validar o ajuste e iniciar nova sessão/configuração para registrá-lo. Uma futura edição ao vivo só entra depois de existir formato de evento e replay correspondente. Um slider nunca altera diretamente o estado físico a partir da thread de desenho.

Alterações exploratórias ficam claramente marcadas como não salvas. Persistir um ajuste gera ou modifica o arquivo de dados correspondente; não escrever uma segunda configuração oculta no estado da interface.

## 5. Áudio e miniaudio

miniaudio é o único proprietário do dispositivo de áudio. Não inicializar SDL_AUDIO para outra mixagem paralela. O projeto começa com assets WAV/FLAC; Vorbis/Ogg exige uma decisão posterior sobre decoder, build e licença. O [upstream](https://github.com/mackron/miniaudio) documenta reprodução, mixagem e espacialização, mas o desenho sonoro do carro continua responsabilidade do Wave.

Para o candidato miniaudio 0.11.26, compilar o `miniaudio.c` fornecido pelo upstream ou criar uma única unidade de tradução que defina `MINIAUDIO_IMPLEMENTATION` antes de incluir o header. Não usar os dois caminhos simultaneamente, pois isso duplica a implementação. Conferir o pin ao atualizar a biblioteca. O [manual](https://miniaud.io/docs/manual/index.html) também exige endereço estável para objetos e alerta para mudanças de ABI entre versões.

Guardar objetos de áudio em armazenamento estável, com owner explícito. Não mover um `ma_sound` vivo porque um vetor realocou. Carregar/decodificar antecipadamente sons curtos e organizar streaming quando os assets justificarem. O callback em tempo real não faz leitura de arquivos, logging síncrono, alocação arbitrária nem espera por mutex da simulação.

Eventos transportam ID do som, emissor, `state_tick`, posição e parâmetros suficientes. Evitar emitir uma nova instância de loop do motor a cada frame. O subsistema mantém vozes persistentes para sons contínuos e aplica envelopes/parâmetros suavizados. Colisões usam política de prioridade e limitação de vozes; uma pilha de contatos não deve produzir centenas de sons idênticos.

### Motor, pneus e ambiente

RPM, carga do motor e posição do acelerador são sinais distintos. A primeira implementação pode combinar poucos loops por faixas de rotação/carga, com transições verificadas. Não usar somente velocidade do carro para determinar a rotação sonora.

Pneus recebem sinais adequados de escorregamento/contato; velocidade sozinha não representa derrapagem. Marcha, partida e colisões usam eventos discretos. Som dentro do cockpit pode ter ganho e filtragem próprios, preservando a mesma fonte de estado do veículo.

Unidades e orientação seguem +X direita, +Y cima, −Z frente. O listener acompanha a câmera de escuta escolhida. Fazer um teste com emissores identificáveis à esquerda, à direita, à frente e atrás antes de ajustar mixagem espacial.

Definir buses iniciais de master, motor, efeitos e música, coerentes com o schema de settings. Sons de ambiente e UI usam efeitos inicialmente; novos grupos exigem extensão do contrato. Volume é ajustável e persistido. Ausência de dispositivo permite continuar silenciosamente com diagnóstico claro; falha de asset essencial é registrada como defeito de conteúdo. Modo headless dispensa o subsistema de reprodução.

### Verificação sonora

Testar entrada/saída de pausa, troca de dispositivo quando suportada, mute, retomada e encerramento. Medições detectam clipping, silêncio inesperado e descontinuidades; percepção de timbre, conforto e identidade precisa de escuta humana. Não afirmar que o som do carro ficou realista somente porque um arquivo foi gerado ou os testes passaram.

## 6. Dear ImGui para diagnóstico

ImGui concentra telemetria, inspeção de assets, depuração de controles e parâmetros temporários. Não deve tornar-se pré-requisito para configurar o jogo ou executar testes. As mesmas informações essenciais precisam estar disponíveis por comando/artefato textual.

Filament inclui [ImGuiHelper](https://github.com/google/filament/blob/main/libs/filagui/src/ImGuiHelper.cpp), e Dear ImGui mantém [backend SDL3](https://github.com/ocornut/imgui/blob/master/backends/imgui_impl_sdl3.cpp). Essas peças são referências de integração, não garantia de compatibilidade automática.

M0/M1 verifica uma combinação única de versão ImGui, renderer e plataforma. Preferir o helper do pin quando sua API estiver disponível e sua integração estiver validada. Não compilar duas cópias incompatíveis de ImGui nem herdar o loop SDL2 dos samples Filament por conveniência.

Provar texto, imagem, scissor, redimensionamento e entrada antes de construir painéis complexos. Builds de distribuição desativam ferramentas de desenvolvimento por configuração explícita; funções de jogo não podem depender de um painel invisível.

## 7. RmlUi: escolha condicionada para HUD e menus

RmlUi é a opção selecionada para avaliar em M2. Os documentos RML e estilos RCSS permitem descrever a apresentação em texto. Isso não significa executar um navegador nem adotar toda a semântica de HTML/CSS. Usar somente os recursos documentados da biblioteca.

A [matriz upstream de backends](https://github.com/mikke89/RmlUi) consultada não lista Filament. O Wave precisa de um adapter `RenderInterface`. O backend Vulkan autônomo do RmlUi não pode assumir o dispositivo/swapchain Filament sem uma integração explícita.

O gate M2 valida geometria indexada, texturas, alpha premultiplicado, transforms, clipping, escala de DPI, resize, texto UTF-8 e navegação. Ler o [contrato da render interface](https://github.com/mikke89/RmlUi/blob/master/Include/RmlUi/Core/RenderInterface.h) e o changelog da versão selecionada antes de implementá-la.

Compor HUD com cores previsíveis sobre a imagem final. Garantir que tone mapping e exposição da cena não escureçam o texto ou mudem a cor dos ícones. A ordem e o espaço de cor precisam corresponder ao contrato definido no renderer.

O primeiro documento contém velocidade, RPM, marcha e pausa. Layout responde à resolução, respeita área segura e mantém leitura confortável. Menus funcionam com teclado e controle; mouse não é o único caminho. Usar fonte distribuível com cobertura de acentos portugueses, registrar sua licença e validar “Configurações”, “áudio” e outros textos reais.

O pipeline de fontes adotado e suas dependências, como FreeType quando usado, entram no inventário de terceiros. Não habilitar Lua, SVG, animações vetoriais ou outra integração apenas porque aparecem entre as opções upstream. A lógica de jogo continua em C++; UI publica intenções tipadas.

Se o gate falhar, registrar causa, custo e alternativa concreta antes de estender o HUD. Não resolver a dificuldade construindo silenciosamente uma engine própria de texto, layout e fontes. ImGui pode servir como apresentação provisória de diagnóstico; não declarar a experiência final entregue com base nisso.

## 8. Critérios de entrega por marco

| Marco | Resultado verificável |
|---|---|
| M0 | Janela/eventos em Windows e Linux previstos; teardown; headless sem dependência gráfica/áudio |
| M1 | Direção por teclado/gamepad; perda de foco e hotplug coerentes; inspeção de entrada |
| M2 | Gate RmlUi/Filament; texto, clipping, alpha, DPI e navegação; fontes identificadas |
| M3 | HUD/menus integrados; loops/eventos de áudio; pausa, volumes e preferências persistidos |
| M4 | Execução instalada fora do checkout; recursos e licenças incluídos; logs/saves em local adequado |

## 9. Orientação para agentes

Antes de alterar um dispositivo, UI ou áudio, identificar proprietário, thread e fronteira do estado. Separar ausência de recurso do ambiente de um defeito do jogo: sem gamepad disponível, relatar o caminho não testado; sem GPU, não declarar integração gráfica aprovada.

Não inserir APIs de memória sem consultar o pin. Não ampliar escopo para volantes, force feedback, acessibilidade de plataforma, dispositivos móveis ou multiplayer sem tarefa correspondente. Melhorar o caminho em escopo até estar utilizável.

Uma conclusão deve informar cenário reproduzido, plataforma, dispositivos efetivamente usados, resultado observado e limitação restante. Manter paridade entre mensagens para o jogador e logs técnicos: o usuário recebe uma ação compreensível; o agente recebe contexto suficiente para diagnosticar.
