# Simulação, veículos e reprodução

**Estado:** especificação para implementação; o runtime descrito ainda não existe neste pacote.
**Consulta das fontes:** 04/12/2026.

Este documento define a autoridade sobre o estado do jogo, a integração com Jolt e a evidência necessária para afirmar que o veículo funciona. Leia também [arquitetura geral](OVERVIEW.md), [contratos de dados](../engineering/DATA_CONTRACTS.md), [testes](../engineering/TESTING.md) e [CLI](../engineering/CLI.md).

## 1. Uma simulação utilizável sem apresentação

`WaveSim` é uma biblioteca C++20 que depende das bibliotecas de dados/matemática aprovadas e de Jolt. Ela não inclui SDL, Filament, miniaudio, ImGui, RmlUi, janelas, relógio de parede ou dispositivos. Seu estado muda por comandos associados a um tick e por `step()`, cujo delta vem da configuração imutável da sessão.

O executável interativo traduz eventos de plataforma em ações. O executável de simulação entrega as mesmas ações sem inicializar vídeo ou áudio. Ambos chamam a mesma implementação de veículo e mundo. Um segundo modelo físico simplificado exclusivo dos testes é proibido: produziria evidência sobre outro jogo.

Contrato conceitual, a implementar:

```cpp
// Esboço de responsabilidades; não é uma API já disponível.
Simulation create_simulation(const ValidatedScenario& scenario);
void enqueue_actions(Simulation&, Tick tick, const DriverActions&);
void step(Simulation&);  // Usa o passo fixo da sessão, não recebe frametime.
SimulationSnapshot snapshot(const Simulation&);
```

A simulação possui os corpos, constraints, identificadores e RNG. A apresentação recebe cópias ou snapshots imutáveis. Ela não guarda ponteiros para objetos internos de Jolt e não devolve transforms interpolados à física. A camada de integração destrói constraints e listeners antes dos recursos de que dependem; RAII deve tornar a ordem de encerramento verificável.

## 2. Espaço, unidades e referência do veículo

| Grandeza | Convenção Wave |
|---|---|
| Base espacial | Sistema destro; +X direita, +Y cima, −Z frente |
| Distância, tempo, massa | Metro, segundo, quilograma |
| Velocidade e força | m/s e newton |
| Torque e inércia | N·m e kg·m² |
| Ângulos internos | Radianos; nomes de campos devem explicitar exceções |
| Quaternion serializado | `[x, y, z, w]`, normalizado |
| Transform | Vetores coluna; `world = parent * local` |
| Gravidade da fixture | `[0, -9.81, 0]` m/s²; configuração versionada |
| Esterço normalizado | −1 esquerda, 0 centro, +1 direita |

A escolha de −Z é nossa. Jolt permite definir a frente do veículo; o valor padrão de `VehicleConstraintSettings::mForward` é +Z. Definir explicitamente `mForward`, `mWheelForward` e os eixos auxiliares, sem depender de defaults. A documentação de [`VehicleConstraintSettings`](https://jrouwe.github.io/JoltPhysics/class_vehicle_constraint_settings.html) e [`WheelSettings`](https://jrouwe.github.io/JoltPhysics/class_wheel_settings.html) descreve esses campos.

Separar `body_origin`, centro de massa e origem visual. O centro de massa não é uma translação cosmética. Um offset deve alterar o modelo físico com massa/inércia coerentes; a malha recebe a transformação correspondente para continuar alinhada. Testar isso com eixos e marcadores visíveis antes de calibrar suspensão. Não corrigir um erro de eixo com torque, massa, inversão de controles ou rotação arbitrária em outro módulo.

Os dados de autoria usam radianos. Há uma exceção na API upstream: o eixo horizontal de `WheelSettingsWV::mLateralFriction` usa **graus**. O adaptador converte radianos para graus uma única vez; o teste da conversão deve usar um valor não nulo. Ver [referência da roda](https://jrouwe.github.io/JoltPhysics/class_wheel_settings_w_v.html).

## 3. Tick fixo e ordem de atualização

A configuração inicial propõe **120 Hz**, portanto `dt = 1/120 s`. Isso é uma hipótese de qualidade/custo, não uma propriedade já medida. Alterar a frequência modifica o contrato de replay e exige novos resultados de estabilidade e desempenho. Nunca ajustar `dt` para acompanhar FPS.

Definir os índices sem ambiguidade: `S[0]` é o estado inicial; as ações `A[k]` conduzem `S[k]` a `S[k+1]`. No arquivo de ações, `tick=k` identifica a entrada; no snapshot, `state_tick=k+1` identifica quantos avanços foram concluídos. O snapshot inicial usa `state_tick=0`. Essa distinção deve aparecer nos schemas e no relatório do primeiro desvio.

Ordem de cada tick:

1. Aplicar comandos de criação, remoção, reset e configuração previstos para o tick, em ordem estável.
2. Consumir o estado de ações daquele tick; validar valores finitos e intervalos.
3. Atualizar controles do veículo e demais regras anteriores à física.
4. Executar um avanço de Jolt com duração fixa e a configuração de collision steps registrada.
5. Reunir eventos para gameplay, ordenar e resolver seus efeitos no ponto definido pelo contrato.
6. Incrementar o contador de avanços concluídos e publicar snapshot, telemetria e estado para comparação com o novo `state_tick`.

Listeners de contato podem calcular parâmetros locais exigidos pelo solver a partir de dados imutáveis. Não podem fazer I/O, acessar UI, alterar coleções globais ou consumir RNG compartilhado. Efeitos de gameplay são enfileirados. A chave de ordenação deve ser total e documentada, incluindo IDs estáveis e subshapes quando necessário; não depender da ordem de chegada entre threads.

No modo interativo, acumular tempo monotônico e executar no máximo **oito ticks por frame**. Um atraso excedente deve produzir evento de sobrecarga com tempo e quantidade de ticks pendentes. A política inicial é limitar o acúmulo após esse teto, registrar explicitamente o tempo descartado e continuar com `dt` fixo. Pausa, janela minimizada e retomada zeram o acumulador por uma transição registrada, sem executar minutos de recuperação.

Replay de validação, teste e benchmark de simulação avançam um número exato de ticks, independentemente do relógio real. Não descartam ticks e não usam o limite interativo. Benchmark gráfico registra sobrecargas; uma execução com descarte não serve como comparação equivalente sem identificá-lo no resultado.

O coordenador `wave_game` interpola posição e orientação entre os dois snapshots concluídos; usar interpolação de quaternion pelo arco curto. Chassi, rodas, câmera e anexos devem usar a mesma referência temporal. Após teleport/reset, invalidar a interpolação anterior. O fator de interpolação nunca modifica a simulação.

## 4. Modelo veicular inicial

Adotar um único chassi rígido com forma convexa ou compound convexo, `VehicleConstraint` e `WheeledVehicleController`. O controlador upstream já reúne motor, transmissão e diferenciais; ver [`WheeledVehicleControllerSettings`](https://jrouwe.github.io/JoltPhysics/class_wheeled_vehicle_controller_settings.html). Wave configura esse sistema e coleta seu estado. Não somar outro modelo de tração, frenagem ou suspensão à mesma roda.

As rodas visuais seguem o estado da constraint. Elas não recebem quatro corpos rígidos adicionais como substituto implícito das rodas consultadas pelo controlador. Começar com um collision tester documentado, comparar ray e sphere/cylinder em degrau e meio-fio e fixar a escolha com evidência. Não alternar o algoritmo conforme FPS.

Cada definição validada de veículo deve resolver:

- Massa, inércia, centro de massa e geometria de colisão.
- Posições de fixação, raio/largura e curso de cada roda.
- Mola, amortecimento e barras estabilizadoras, com unidades explícitas.
- Curva de torque, limites de rotação, relações de marcha e diferencial.
- Curvas de aderência, freios de serviço e estacionamento.
- Limites de esterço e filtragem de entrada por dispositivo.
- Ligações entre IDs de rodas, nós visuais e pontos de câmera.

Os valores iniciais são **fixtures fictícias**, nunca especificações comprovadas de um Gol ou outro carro real. Dados reais precisam de origem e finalidade registradas. Não rotular o resultado como simulador fiel antes de comparar com referências apropriadas.

Usar rodas dianteiras motrizes na fixture inicial se essa for a configuração declarada; definir diferencial e índices explicitamente. O contrato de entrada separa acelerador, freio e seleção de marcha. Uma política de teclado que usa freio para entrar em ré pertence à adaptação de controles, não deve surgir acidentalmente do sinal de um eixo.

Escolher massa/inércia e aderência para comportamento observável. Proibir travas invisíveis de capotagem, forças de estabilização e correções de posição sem configuração identificada como assistência. Uma assistência pode ser legítima, mas deve aparecer na telemetria e nos testes.

## 5. Colisão, materiais de superfície e mundo

Usar malhas estáticas simplificadas para vias e construções e formas convexas para objetos móveis. A política Wave evita malha côncava dinâmica no veículo. Não inferir colisão da transparência ou do material visual.

IDs de superfície identificam asfalto, concreto ou outra fixture, vinculando atrito e resposta sonora por dados. Uma consulta de roda não deve tocar seu próprio chassi. Definir camadas e pares permitidos antes de adicionar tráfego; manter uma tabela testável de colisão entre mundo, veículo, objetos e sensores.

No primeiro percurso, manter o mundo inteiro residente. Streaming entra quando um limite medido de memória/carregamento justificar sua complexidade. Quando implementado, os chunks físicos necessários chegam antes de o carro alcançá-los; nunca retirar colisão sob um corpo ativo. A ordem de aplicação das cargas pertence ao tick. O replay registra decisões de ativação ou as deriva de regras determinísticas, jamais da conclusão arbitrária de I/O.

Manter o primeiro mapa próximo da origem. Precisão dupla e origem móvel são decisões futuras, não requisitos automáticos de uma cidade. Uma mudança de precisão invalida caches e exige revisar compatibilidade de replay.

## 6. Reprodução e níveis de garantia

Jolt condiciona o determinismo à ordem das mutações e ao código executado; consultas e callbacks exigem cuidado com ordenação. Seu modo entre plataformas possui requisitos adicionais. A serialização física também depende de versão e defines. Fonte: [arquitetura de Jolt](https://github.com/jrouwe/JoltPhysics/blob/master/Docs/Architecture.md). Wave deve provar suas próprias garantias.

| Comparação | Evidência exigida |
|---|---|
| Mesmo executável, conteúdo e configuração | Igualdade exata do estado autoritativo serializado por tick |
| Build diferente no mesmo ambiente | Relatório de divergências; não presumir equivalência |
| Compilador, SO ou arquitetura diferentes | Métricas e tolerâncias versionadas; garantia exata apenas após suíte específica |
| Captura gráfica | Comparação visual tolerante, separada da física |

O replay contém versão de formato, ID de build, hashes de conteúdo/configuração, frequência, cenário, estado inicial, seed e ações efetivas por tick. Registrar resets e eventos externos relevantes. No replay v1, a configuração física permanece imutável; ajustes de tuning exigem reiniciar uma sessão com nova identidade. Adicionar comandos de configuração ao vivo exigirá uma extensão do formato antes de gravá-los. O leitor rejeita incompatibilidades por padrão; um modo exploratório precisa identificá-las no resultado.

Identificadores persistentes são definidos nos dados ou derivados por regra estável e documentada. Endereços, ordem de `unordered_map`, `std::hash`, nomes de thread e timestamps não são identidade. A sequência de RNG autoritativa é serializada; distribuições precisam de algoritmo definido. Aleatoriedade visual não consome a sequência da física.

Não calcular hash de memória bruta de structs: padding, ponteiros e ordem de containers invalidam a comparação. Serializar campos explicitamente, ordenar entidades por ID e definir representação numérica. Comparar também estado de motor/transmissão/rodas, RNG e eventos pendentes; posição final sozinha não demonstra repetibilidade. Um checkpoint Jolt isolado não substitui o estado de gameplay.

## 7. Cenários mínimos e evidência

| Cenário | O que medir/observar |
|---|---|
| Queda e repouso | Finiteza, penetração, assentamento, estabilidade |
| Aceleração em reta | Velocidade longitudinal, RPM, marcha, torque e slip |
| Frenagem | Distância e tempo, travamento, deriva e desaceleração |
| Curva constante e mudança de faixa | Raio, yaw rate, roll e saturação de aderência |
| Rampa, lombada e meio-fio | Curso, contato por roda, impacto e recuperação |
| Colisão frontal/lateral | Resposta, persistência, tunneling e energia anormal |
| Reset durante movimento | Estado completo reiniciado; ausência de salto de interpolação |
| Render 30/60/144 FPS | Mesma sequência de ticks/ações produz mesmo estado físico |
| Replay repetido | Primeiro tick e primeiro campo divergentes, se houver |

Cada cenário possui duração em ticks, fixture versionada e limites numéricos próprios. Não copiar uma distância de frenagem arbitrária como requisito de realismo. Primeiro fixar invariantes e registrar baseline; calibrar metas de comportamento com justificativa. Não afrouxar limites só para fazer uma alteração passar.

Telemetria mínima: `state_tick`, tempo simulado, ID, pose, velocidade linear/angular, marcha, RPM, ações, contatos, compressão por roda e indicadores de slip disponíveis. Métricas ausentes são declaradas indisponíveis; zero não substitui uma medição ausente. Medir custo por tick, p50/p95/p99, corpos ativos, contatos e backlog separadamente do FPS.

M1 conclui quando o mesmo veículo percorre a fixture em modo interativo e sem GPU, reproduz uma sessão e gera evidência legível de estabilidade. Fidelidade gráfica, áudio e uma cidade extensa não compensam uma simulação que não pode ser reproduzida.
