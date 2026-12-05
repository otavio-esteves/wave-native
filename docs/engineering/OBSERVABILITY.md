# Observabilidade e evidências reproduzíveis

**Estado:** interfaces e formatos a implementar. Este documento não é um relatório de resultados já obtidos.

Uma IA precisa conseguir responder “qual estado mudou, em qual tick, por qual ação e com qual resultado?”. Logs, telemetria, replay e capturas atendem a perguntas diferentes e devem compartilhar identificadores suficientes para serem correlacionados.

Consultar [CLI](CLI.md), [contratos de dados](DATA_CONTRACTS.md), [testes](TESTING.md), [build](BUILD.md) e o [modelo de relatório](../templates/TEST_REPORT.md). O registro `docs/commands.json` informa quais comandos existem e o que cada um realmente produz.

## 1. Identidade de uma execução

Toda execução automatizada cria um diretório próprio de evidências. Um manifesto de sessão registra ID, comando e argumentos efetivos, commit, estado sujo da árvore, build, configuração, cenário, seeds, hashes de conteúdo, versões de dependências e horário. Data ajuda a localizar o relatório, mas não é entrada da simulação.

Registrar separadamente SO, arquitetura, CPU, GPU, driver, backend gráfico, resolução, preset, VSync e limite de FPS quando relevantes. Um campo indisponível é nulo ou explicitamente indisponível conforme o schema, acompanhado de motivo; não preencher com zero ou “default” sem saber o valor efetivo.

Não sobrescrever a evidência anterior para reutilizar um nome. Escrita incompleta fica identificada como tal. O manifesto final informa sucesso, falha ou bloqueio, código de saída, arquivos produzidos e se houve perda de dados. Hashes permitem identificar artefatos; não provam que a execução atingiu seus critérios.

## 2. Quatro fluxos complementares

| Fluxo | Pergunta respondida | Frequência típica |
|---|---|---|
| Log estruturado | O que aconteceu e por quê? | Eventos |
| Telemetria física | Como o veículo evoluiu? | Tick ou amostragem declarada |
| Trace de desempenho | Onde tempo/recursos foram gastos? | Spans, frames e ticks |
| Captura visual | O que o renderer apresentou naquele estado? | Pontos selecionados |

Replay registra entradas e condições para repetir a execução; não substitui telemetria ou vídeo. Um dump de estado ajuda a inspecionar um instante; não substitui a sequência necessária para alcançá-lo.

Arquivos JSON/JSONL são o registro estruturado inicial; CSV é uma exportação para análise, com nomes de coluna e unidades preservados. Não depender exclusivamente de texto colorido de terminal ou screenshots de tabelas.

## 3. Logs úteis sem contaminar comandos

Cada evento inclui severidade, categoria, código estável, mensagem legível e contexto específico. Eventos físicos informam `state_tick` ou `tick` com a semântica correta; eventos de plataforma usam tempo monotônico e, quando possível, o estado simulado relacionado.

Exemplos de categorias planejadas: carregamento, schema, física, renderização, entrada, áudio, recursos e desempenho. Exemplos de eventos necessários: asset incompatível, perda de foco, controle desconectado, dispositivo de áudio indisponível, queda de tempo interativo, falha de readback e frame de benchmark inválido.

No modo de saída de máquina, stdout contém apenas o contrato documentado; mensagens de progresso e diagnóstico usam stderr ou arquivos. Um erro de JSON inclui arquivo, campo e expectativa. Uma falha de recurso inclui ID lógico, etapa e versão esperada/observada.

Não registrar cada contato como texto em todos os frames. Permitir níveis e filtros por categoria/entidade. A observabilidade não pode criar a sobrecarga que pretende investigar sem registrar seu próprio custo. Dados pessoais, caminhos privados e credenciais não pertencem aos artefatos; o runtime do jogo não precisa deles.

## 4. Telemetria física e causalidade

O snapshot inicial é `state_tick=0`. A ação `tick=k` gera `state_tick=k+1`; conservar a associação nos dados exportados. Tempo simulado é derivado do contador e da frequência fixa, não do tempo de renderização.

Campos mínimos por veículo, quando disponíveis:

- ID, posição, orientação e velocidades linear/angular.
- Acelerador, freio, freio de mão, esterço e seleção de marcha efetivos.
- Marcha, RPM e parâmetros relevantes de transmissão.
- Contato, curso/compressão e velocidade angular por roda.
- Medidas de slip e superfície de contato disponibilizadas pelo modelo.
- Estado de assistência, reset e eventos que alteraram a sessão.

Indicar convenção e unidade no schema/coluna: velocidade interna em m/s, angular em rad/s e distância em metros. A conversão do HUD para km/h não altera o registro autoritativo. Um campo não medido não recebe um número plausível.

Identificar início e fim de fases como assentamento, aceleração, frenagem e intervalo medido. Métricas derivadas conservam a regra usada: distância percorrida não é automaticamente distância longitudinal; pico de uma série amostrada não é necessariamente seu pico real.

Amostragem reduzida informa razão e política. Para diagnóstico exato de replay, capturar todos os ticks do intervalo relevante. Uma fila de escrita pode descarregar dados fora da thread física, mas perda/overflow deve aparecer em contador e invalidar conclusões que exigiam completude.

## 5. Inspeção e comparação de estado

A inspeção exporta dados de domínio com IDs estáveis, incluindo o necessário para entender diferenças. Não vazar ponteiros, handles transitórios ou layout interno de Jolt como formato público.

Comparação canônica ordena entidades e serializa campos definidos. Não aplicar hash aos bytes de structs. Para uma falha, produzir primeiro tick divergente, ID/campo, valores e diferença. Hashes por estado podem acelerar a localização, mas o diagnóstico precisa chegar ao campo divergente.

Estado de câmera e renderização é inspecionado separadamente do estado físico. Uma pose visual interpolada não pode aparecer como se fosse uma medição do corpo rígido. Ao capturar os dois, informar `state_tick`, snapshots usados e fator de interpolação.

Comando **planejado**, a disponibilizar somente após implementação:

```bash
python3 tools/wave.py simulate --scenario data/scenarios/vehicle_fixture.json --ticks 1200 --output artifacts/simulation
```

O resultado registra exatamente quantos ticks foram solicitados e concluídos. Se a execução termina antes, explicar a causa e preservar evidência parcial, sem classificá-la como cenário completo.

## 6. Captura do renderer até o PNG

O runtime solicita readback ao Filament no ponto apropriado e mantém buffers vivos até a conclusão. A captura deve vir do target renderizado real. O caminho inicial proposto exporta RGBA bruto e metadados; a ferramenta Python com Pillow interpreta layout, orientação e cor e grava PNG. Não inventar uma imagem ilustrativa para representar um frame não capturado.

O primeiro contrato admite componentes de oito bits sem sinal, RGBA8, provenientes da saída final apropriada para exibição. Buffers HDR/float exigem um contrato de conversão separado; não podem ser interpretados como bytes RGBA8 apenas para obter um PNG.

Metadados mínimos:

| Grupo | Conteúdo |
|---|---|
| Sessão | Run ID, build, hashes de cenário/conteúdo/configuração |
| Estado | `state_tick`, câmera, pose e parâmetros de projeção |
| Renderização | Backend, GPU/driver, preset, resolução e tamanho do viewport |
| Temporal | Frame capturado, frames de estabilização, AA e interpolação |
| Imagem | Largura, altura, RGBA8/uint8, ordem de canais, bytes por pixel e stride |
| Orientação/cor | Origem superior/inferior, alpha, espaço/transferência de cor, exposição e tonemapping |
| Integridade | Arquivo bruto/PNG, hashes e estado de conclusão do readback |

O conversor não presume que o buffer esteja compactado ou com a primeira linha no topo. Verifica comprimento, stride e formato antes de ler. Registra conversões de orientação ou cor; não aplica gamma duas vezes. O PNG final identifica sua codificação e preserva dimensões.

Uma captura em um estado exato congela o avanço físico enquanto o renderer estabiliza quando necessário. Autoexposição e efeitos temporais exigem sequência controlada e registrada. Se a opção não for controlável, declarar a limitação na comparação.

Ausência de display/GPU/backend funcional torna a captura bloqueada. Um arquivo vazio, um framebuffer não inicializado ou uma tela do editor não demonstram renderização do jogo. Usar uma fixture com marcadores e cores conhecidas para validar readback, orientação, alpha e transformações antes de confiar no pipeline.

## 7. Desempenho: medir populações diferentes

| Métrica | Unidade e população |
|---|---|
| Tempo CPU de frame | ms por frame concluído, escopo definido |
| Tempo GPU | ms por trabalho/frame medido por mecanismo disponível |
| Tempo de simulação | ms por tick completo |
| Intervalo de apresentação | ms entre apresentações observadas |
| Throughput headless | ticks completos por segundo real |
| FPS médio | frames concluídos / segundos do intervalo medido |
| Carregamento | ms por etapa e por recurso; cache frio/quente separado |

Não somar cegamente CPU e GPU: partes podem se sobrepor. Não apresentar tempo de submissão CPU como duração GPU. Consultas GPU podem retornar depois; correlacionar resultados com seus frames e marcar amostras indisponíveis.

Relatórios incluem quantidade de amostras, p50/p95/p99 e intervalo de medição, além de min/max quando úteis. Percentis são calculados sobre a população explicitada. Não converter `p99 ms` em “FPS médio”. Execuções repetidas ficam separadas, com uma síntese de dispersão; não misturar dados de hardwares diferentes.

Para resumos iniciais, usar o método nearest-rank: ordenar `n > 0` amostras e selecionar o índice `ceil(p * n) - 1`, com `p` em `(0, 1]`. Registrar o método. Sem amostras, o resultado é indisponível, não zero. Uma mudança de método precisa aparecer na comparação.

Warmup, VSync, limitadores, resolução dinâmica e instrumentação são registrados. Benchmarks de capacidade removem limites artificiais ou os explicitam como objetivo do teste. Frames descartados, sobrecarga de recuperação e falhas de coleta invalidam comparações que dependiam de condições iguais.

Tracy e RenderDoc complementam os relatórios quando integrados e pertinentes. Trace explica custo; captura de GPU explica recursos/passagens. Nenhum deles substitui um cenário estável nem comprova automaticamente uma melhoria.

## 8. Evidência consumível por agentes

Um diretório de execução deve permitir navegar do resumo para os dados originais sem adivinhar nomes. O relatório referencia manifest, logs, telemetria, comparação, capturas e traces que realmente existem. Arquivos ausentes são marcados como ausentes.

Ao investigar, começar pelo menor caso que reproduz o problema, identificar a hipótese e coletar apenas os sinais necessários. Depois da correção, executar a verificação correspondente e anexar antes/depois compatíveis. Guardar um resumo curto na tarefa; artefatos grandes ficam no local apropriado, com referência durável quando necessário.

Uma IA relata o que observou: comando, retorno, cenário, ambiente e critério. Não transforma um schema válido em aprovação funcional, uma imagem bonita em validação física ou um benchmark limitado a FPS em prova de ganho. Se uma ferramenta não estiver disponível, registrar o bloqueio e continuar apenas com as verificações independentes que possam ser concluídas com honestidade.
