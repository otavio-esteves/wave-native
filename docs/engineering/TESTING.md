# Estratégia de testes e critérios de qualidade

**Estado:** contratos para implementação. As suítes e comandos de runtime descritos aqui ainda não estão implementados neste pacote.

O objetivo dos testes é encontrar defeitos relevantes e produzir evidência reproduzível. A cobertura necessária depende do comportamento alterado. Não criar testes que apenas repitam a implementação, aprovem constantes arbitrárias ou existam para elevar uma porcentagem.

Consultar [build](BUILD.md), [CLI](CLI.md), [contratos](DATA_CONTRACTS.md), [observabilidade](OBSERVABILITY.md) e o [modelo de relatório](../templates/TEST_REPORT.md). A existência de um comando e seu estado real pertencem a `docs/commands.json`.

## 1. Evidência proporcional à mudança

| Mudança | Verificação mínima pertinente |
|---|---|
| Texto, documentação ou comentário | Links, consistência e formato; não exigir build completo |
| Parser, schema ou migração de dados | Casos válidos, inválidos e compatibilidade afetada |
| Transformações, unidades ou algoritmo puro | Testes unitários de fronteira e invariantes |
| Física, controle ou ordem de execução | Cenário reproduzível, telemetria e replay |
| Importação/material/câmera/retrovisor | Fixture gráfica, captura e inspeção visual |
| Lifetime, threading ou recursos | Exercício repetido do ciclo afetado e diagnóstico pertinente |
| Otimização | Mesmo cenário e qualidade, medições antes/depois e verificação de comportamento |
| Empacotamento | Execução a partir de diretório limpo no ambiente declarado |

Uma alteração pequena não precisa rodar toda a matriz de release. Uma mudança no loop, em Jolt ou no compilador pode afetar várias suítes. Explicar a escolha no relatório. Repetir medições apenas para resolver incerteza concreta; parar quando os critérios relevantes estiverem suficientemente verificados.

## 2. Organização das suítes

Catch2 expressa os testes C++ e CTest os organiza por labels e execução. Python verifica contratos de dados e processa evidência. Essas são decisões do projeto; nomes finais precisam acompanhar o registro de comandos.

| Suíte proposta | Responsabilidade |
|---|---|
| `unit` | Conversões, IDs, regras puras, serialização e validação semântica |
| `sim` | Veículo e mundo usando Jolt real, sem apresentação |
| `integration` | Carregamento, lifecycle, adaptadores e fronteiras entre módulos |
| `visual` | Câmeras, materiais, iluminação, UI e readback com GPU |
| `assets` | Formato, IDs, hardpoints, dependências e compatibilidade do consumidor |

Construir fixtures pequenas, legíveis e estáveis. Um hatch fictício e uma pista sintética servem para verificar software sem alegar fidelidade a um automóvel real. Valores de exemplo com `example_only: true` nunca se tornam resultados de validação do produto.

## 3. Headless precisa ser uma fronteira real

A suíte de simulação deve linkar `wave_sim`, dados/core, Jolt e infraestrutura de teste permitida. Não deve importar SDL, Filament, miniaudio ou UI transitivamente. Inspecionar o grafo CMake e dependências efetivas; apenas passar `--headless` a um executável que inicializa tudo não satisfaz o contrato.

Executar a suíte em ambiente sem display e sem dispositivo de áudio. Sua ausência não pode modificar resultados físicos ou causar falha de inicialização. Não substituir Jolt por uma física falsa para fazer o teste rodar. O modelo veicular é o mesmo do executável interativo.

Comando **planejado**, depois de implementado e marcado disponível:

```bash
python3 tools/wave.py test --suite sim
```

A suíte visual pode precisar de uma GPU e de uma integração de plataforma funcional. Sem esses recursos, marcar a verificação correspondente como bloqueada. Sucesso da suíte física não permite declarar aprovação visual; um renderer por software deve ser identificado e não representar desempenho de GPU dedicada.

## 4. Cenários físicos e definição das medições

Cada cenário versionado especifica estado inicial, controles por tick, preparação, intervalo medido e critérios. `S[0]` precede o primeiro avanço. Ação `tick=k` produz estado `state_tick=k+1`. Relatórios identificam em qual estado começa e termina cada medição.

| Cenário | Critérios a definir na fixture |
|---|---|
| Repouso após queda | Estados finitos, penetração limitada e estabilidade após assentamento |
| Aceleração | Direção correta, sequência de marchas e velocidade sem saltos inexplicáveis |
| Frenagem | Distância, duração, desvio lateral e comportamento de slip |
| Curva | Sinal do esterço, raio, yaw rate, inclinação e contato |
| Lombada/rampa | Curso de suspensão, perda de contato e recuperação |
| Colisão | Resposta, ausência de tunneling na condição testada e estabilidade posterior |
| Reset | Pose, velocidades, rodas/controlador e eventos reiniciados coerentemente |
| Replay | Primeira divergência de estado, incluindo sistemas além da pose |

Assentamento inicial pode ser excluído da medição de comportamento ou desempenho, mas seus ticks e duração aparecem no relatório. Falhas ocorridas nessa fase continuam sendo falhas. “Warmup” não pode ocultar explosões físicas ou colisões ausentes.

Para frenagem, definir a condição de início: por exemplo, primeiro estado após aplicação de freio a uma velocidade inicial especificada. Definir parada por velocidade abaixo de um limite durante uma quantidade de ticks. Registrar velocidade inicial efetiva, limiar, duração de confirmação e se a distância é comprimento da trajetória ou projeção longitudinal. Não misturar as duas medidas.

Limites numéricos iniciais são hipóteses de engenharia. Uma fixture sintética pode exigir velocidade final inferior a `0.1 m/s` por `30 ticks` para classificar repouso; isso não demonstra qualidade ou realismo de um carro. Um critério só vira gate do produto após sua justificativa e baseline serem registrados. Não ajustar o limiar depois de ver o resultado apenas para obter aprovação.

## 5. Replay e invariantes

Com o mesmo executável, hashes de conteúdo, configuração e entrada, comparar o estado autoritativo explicitamente serializado por tick. Entidades são ordenadas por ID estável. Padding, endereços e bytes crus de structs não entram no digest. Comparar campos de motor, transmissão, rodas, RNG e eventos pendentes, além de poses.

Uma falha informa tick, entidade, campo, esperado, observado e diferença quando numérica. Guardar o menor intervalo reproduzível. Se apenas o hash final diferir, repetir com comparação por campo para localizar a origem; não usar tolerância para esconder uma quebra da garantia exata.

Para builds ou plataformas diferentes, distinguir igualdade exata de equivalência aproximada. Tolerâncias de posição, orientação e velocidade pertencem à fixture. Comparar trajetória e eventos ao longo do teste; estados finais próximos podem esconder comportamentos divergentes.

Invariantes gerais: valores finitos, IDs únicos, quaternions válidos, ações nos intervalos, recursos resolvidos e contador de ticks monotônico. Configuração inválida é rejeitada antes de executar, com diagnóstico específico.

## 6. Testes visuais

Uma captura de referência fixa cenário, câmera, estado simulado, resolução, preset, exposição e configuração temporal. Para `state_tick=600`, a simulação chega exatamente a esse estado. Se o renderer precisar de frames de estabilização, manter a física nesse estado e registrar quantos frames foram usados. Não chamar esses frames adicionais de avanços de simulação.

Comando **planejado**:

```bash
python3 tools/wave.py capture --scenario data/scenarios/vehicle_fixture.json --camera cockpit --state-tick 600 --output artifacts/cockpit
```

Verificar existência de pixels capturados pelo renderer real, dimensões, integridade do PNG e metadados. Uma imagem preta pode ser tecnicamente válida e funcionalmente errada. Incluir marcadores assimétricos, textos/objetos conhecidos ou regiões esperadas para detectar câmera invertida, eixos errados e readback fora de tempo.

Diferença de imagens usa baseline compatível. MAE e proporção de pixels acima de um limiar podem ajudar, mas não substituem inspeção de geometria, iluminação e legibilidade. Máscaras de exclusão precisam de justificativa. Não atualizar a imagem esperada automaticamente para fazer o teste passar.

TAA, dithering, autoexposição e drivers podem introduzir variação. Fixar a sequência quando possível; quando não, documentar tolerâncias e região de comparação. Exatidão de pixels entre GPUs não é requisito universal.

## 7. Desempenho com comparação válida

Meta inicial de produto: **60 FPS estáveis** no hardware de referência a declarar. **120 FPS** é objetivo adicional. Os orçamentos correspondentes são aproximadamente 16,67 ms e 8,33 ms por frame. Não são resultados obtidos nem gates rígidos antes do baseline de M1.

Separar tempo CPU de frame, tempo GPU, tempo de simulação por tick e intervalo de apresentação. `p95` de tick físico não é `p95` de frame. Informar unidades e população de amostras. Não estimar FPS médio pela média dos FPS instantâneos; usar frames concluídos divididos pelo intervalo medido.

Comando **planejado**:

```bash
python3 tools/wave.py benchmark --scenario data/scenarios/vehicle_fixture.json --preset medium --resolution 1280x720 --output artifacts/benchmark
```

Usar versão release, cenário fixo, qualidade constante, hardware e driver registrados. Definir warmup e intervalo medido previamente; começar com pelo menos três execuções válidas e reportar a dispersão. Comparar cache frio e quente separadamente. Identificar VSync, limite de FPS, resolução dinâmica e demais controles; medir capacidade sem um limite artificial que esconda diferenças.

## 8. Diagnóstico, gates e qualidade percebida

Sanitizers e análise estática entram conforme a classe de risco: lifetime, acesso inválido, overflow ou concorrência. Rodar uma ferramenta que não cobre o defeito provável não aumenta a evidência. Builds instrumentadas não são a referência de desempenho.

Resultados usam `passed`, `failed`, `blocked`, `not_run` ou `not_applicable`, com motivo. “Compilou” comprova compilação. “Abriu a janela” comprova inicialização observada. Nenhum deles, sozinho, comprova dirigibilidade, ausência de regressões ou qualidade visual.

Conforto da câmera, leitura do espaço, resposta dos controles e sensação de direção precisam também de avaliação humana. Registrar cenário e observações para que a revisão seja repetível; não transformar preferências em números inventados. Rotinas reversíveis de teste e correção seguem a autonomia já autorizada e não exigem nova aprovação a cada tentativa.

Uma tarefa termina quando seus critérios relevantes passam ou quando uma limitação real é declarada com precisão. Um marco não está concluído se um gate obrigatório permanece bloqueado. O relatório final diferencia explicitamente implementado, executado, observado e pendente.
