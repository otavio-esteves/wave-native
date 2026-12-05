# Arquitetura do runtime

## Decisão central

O Wave será uma aplicação especializada. A lógica de jogo e a simulação não conhecerão janela, câmera gráfica, dispositivo de áudio ou estruturas de cena da Godot. Filament, Jolt e SDL3 serão usados por adapters pequenos com responsabilidades explícitas. Não haverá ECS genérico, reflexão de propriedades, sistema de plugins ou editor no primeiro ciclo.

Esta é a arquitetura alvo. A fatia do Gol implementa os targets de núcleo, dados, simulação, renderização e os dois executáveis. O loop da sessão e a entrada SDL3 ficam no executável interativo. A interpolação fica em `src/game`.

## Módulos e dependências permitidas

| Target proposto | Responsabilidade | Pode depender de | Não pode depender de |
| --- | --- | --- | --- |
| `wave_core` | IDs, unidades, relógio de ticks, erros, structs de contrato | Biblioteca padrão, GLM | Janelas, renderer, Jolt, áudio |
| `wave_data` | Parse tipado, validação semântica, manifests, formatos | `wave_core`, nlohmann-json | Renderizador, áudio, estado global do jogo |
| `wave_sim` | Mundo autoritativo, veículos, eventos e adapter Jolt | `wave_core`, `wave_data`, Jolt | SDL, Filament, miniaudio, UI |
| `wave_platform` | Janela, eventos, gamepad, caminhos do usuário | `wave_core`, SDL3 | Regras de pneus, renderizador próprio |
| `wave_render` | Filament, gltfio, câmeras, materiais, views e readback | `wave_core`, `wave_data`, Filament | Mutação da física, entrada bruta |
| `wave_audio` | Dispositivo, vozes e parâmetros sonoros | `wave_core`, miniaudio | Escrita no mundo físico |
| `wave_ui` | HUD, menus e ações de interface | `wave_core`, adapter visual, RmlUi se aprovado | Chamadas diretas ao Jolt |
| `wave_game` | Coordenação da sessão e regras de apresentação | Interfaces dos módulos | Duplicar a simulação |
| `wave_app` | Executável interativo e composição dos módulos | `wave_game` e adapters | Um segundo loop físico |
| `wave_cli` | Executável headless e inspeção offline | `wave_sim`, `wave_data`, `wave_core` | Bibliotecas que exijam janela/GPU/áudio |

Dependências privadas das bibliotecas ficam no módulo responsável. Tipos `filament::*`, `SDL_*` e `ma_*` não entram nos headers de `wave_sim`. Tipos Jolt ficam na implementação do adapter físico e não no formato de replay. Os aliases de vetores/quaternions de GLM são permitidos no domínio, com ordem de serialização documentada.

```mermaid
flowchart TD
    Input["SDL3 / replay / cenário"] --> Cmd["Comandos por tick"]
    Data["Dados validados"] --> Sim["WaveSim + Jolt"]
    Cmd --> Sim
    Sim --> Snap["Snapshot imutável + eventos"]
    Snap --> Render["Filament e câmeras"]
    Snap --> Audio["Áudio e HUD"]
    Snap --> Evidence["Telemetria e inspeção"]
    Render --> Capture["Capturas com metadados"]
```

O diagrama expressa fluxo de dados, não dependências de link. O módulo `wave_game` realiza a composição.

## Estado autoritativo

`SimulationState` contém `state_tick`, IDs, estado de veículos e corpos, estado do controlador, eventos relevantes, RNG e estado de cenário. O Jolt detém seus corpos/constraints; o Wave detém a associação entre IDs de domínio e handles transitórios. O renderer mantém uma associação própria entre esses IDs e entidades Filament.

IDs persistentes são strings estáveis nos arquivos, como `vehicle.player` e `chunk.street.start`. O runtime pode interná-los em índices ou IDs inteiros. O índice da tabela, a ordem de alocação e um ponteiro nunca se tornam identidade persistente. Para coleções dinâmicas, usar handles com geração e detectar referências expiradas.

`InputCommand` descreve intenção normalizada: throttle, brake, steering, handbrake, seleção de marcha e ações discretas. A camada de entrada resolve teclado/gamepad e remapeamento; a simulação não conhece scancodes. Replay armazena a intenção já resolvida por tick, não o dispositivo.

`SimulationSnapshot` contém poses e valores autoritativos. O coordenador `wave_game` é o único dono da interpolação: combina dois snapshots com alpha e produz `PresentationState` imutável, identificando o par de `state_tick` e o alpha. `wave_render` somente aplica esse estado, sem interpolá-lo outra vez e sem escrever no corpo físico. Rodas, volante, câmera e indicadores visuais usam a mesma referência temporal. Telemetria física e eventos de áudio usam o estado autoritativo; suavização sonora não retorna à simulação.

## Unidades e eixos

| Convenção Wave | Valor |
| --- | --- |
| Sistema | Destro |
| Eixo lateral | +X à direita |
| Vertical | +Y para cima |
| Frente local do veículo | −Z |
| Distância / tempo / massa | metro / segundo / quilograma |
| Ângulos armazenados | radianos, salvo campo com sufixo `_deg` explicitamente documentado |
| Quaternions JSON | `[x, y, z, w]`, normalizados |
| Velocidade interna | m/s; HUD converte para km/h |
| Tempo autoritativo | contador de ticks inteiro |

Adapters convertem convenções de cada biblioteca explicitamente. Construtores de quaternion podem receber ordem diferente da serialização. glTF e o controlador veicular não devem receber uma conversão implícita baseada na aparência de um asset. Os detalhes estão em [simulação](SIMULATION.md) e [assets](ASSETS.md).

## Loop de aplicação

O coordenador usa um relógio monotônico para acumular tempo real. A taxa inicial proposta é 120 ticks/s, configurável por perfil de simulação e registrada no replay. Para cada tick, aplica comandos ordenados, avança `WaveSim`, coleta eventos e publica snapshot. Na apresentação, interpola e atualiza câmeras/áudio/UI. A UI que altera a simulação envia comando para um tick futuro; não executa mutações em callbacks.

No modo interativo, o limite inicial de recuperação é oito ticks por frame. Se houver sobrecarga persistente, o jogo registra o atraso e reduz o ritmo de tempo simulado de forma explícita, em vez de aplicar um `dt` maior. Política exata e contadores ficam em [simulação](SIMULATION.md). Replay de validação e benchmark físico executam todos os ticks e não descartam trabalho para caber no relógio de parede.

Pausar interrompe o avanço autoritativo, limpa o acumulador ao retomar e mantém UI responsiva. Reset é uma operação coerente de simulação: recria estado do veículo, velocidades, rodas/controlador e câmera no limite do tick, com evento registrado. Captura de foco impede o carro de acelerar enquanto o usuário opera menus.

## Threads e ownership

Começar com um coordenador principal. Ele controla SDL, mutations da cena Filament na ordem permitida pela API e início/fim de passos Jolt. Jolt pode usar seu job system internamente. Áudio tem seu callback próprio. Não implementar um scheduler genérico do Wave inicialmente.

Jobs de asset podem decodificar/preparar dados CPU; submissões GPU e publicação do recurso ocorrem pelo dono da renderização. Mensagens carregam valores/handles válidos, não ponteiros para objetos mutáveis do mundo. Callbacks Jolt registram dados mínimos em buffers adequados; efeitos de jogo são aplicados ordenadamente depois do passo.

Não pressupor que RAII resolve o lifetime de uploads assíncronos: os buffers precisam sobreviver até o callback de liberação documentado. Encerrar a aplicação na ordem inversa das dependências, aguardando trabalho pendente antes de destruir recursos, engine e janela. O [documento de plataforma](PLATFORM_AUDIO_UI.md) especifica casos de teardown.

## Estrutura prevista após M0

| Caminho | Conteúdo |
| --- | --- |
| `src/core`, `src/data`, `src/sim` | Contratos, loaders e simulação |
| `src/platform`, `src/render`, `src/audio`, `src/ui` | Adapters e apresentação |
| `src/game`, `apps` | Coordenação e pontos de entrada |
| `data/vehicles`, `data/maps`, `data/scenarios` | Fontes declarativas versionadas |
| `assets/source` | Fontes autorais e metadados |
| `assets/cooked` | Saída derivada, fora do Git normal |
| `tools` | Wrapper Python, geração, preparação e análise |
| `tests/unit`, `tests/sim`, `tests/integration`, `tests/visual` | Testes associados a contratos |
| `artifacts` | Evidências locais, fora do Git; relatórios selecionados podem ser anexados às tarefas |
| `cmake`, `deps` | Integração, pins e manifests |

Não criar dezenas de arquivos vazios para simular progresso. Introduzir cada diretório com sua primeira implementação útil.

## Evolução

Só extrair uma abstração quando houver consumidores concretos ou uma fronteira externa a isolar. Uma nova dependência, backend, linguagem de runtime, formato persistente ou mudança de ownership requer [ADR](../adr/README.md). Atualizar uma decisão com evidência é parte do trabalho; a arquitetura não é imutável, mas alterações não podem ocorrer silenciosamente.
