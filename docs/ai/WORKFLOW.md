# Fluxo de trabalho para agentes de IA

Este guia detalha o contrato de [AGENTS.md](../../AGENTS.md). Seu objetivo é permitir
que um agente encontre o estado real, implemente uma mudança e produza evidências
suficientes para a próxima decisão. Ele também serve a colaboradores humanos.

## 1. Identificar o estado antes de agir

No início da sessão, leia [STATE](../planning/STATE.md), o marco de
[ROADMAP](../planning/ROADMAP.md) e a especificação relevante. Inspecione arquivos e
alterações locais. Não confunda o desenho descrito neste pacote com uma implementação.

Responda a cinco perguntas:

1. Qual resultado o usuário ou a tarefa solicita?
2. Qual parte já está implementada?
3. Qual parte foi efetivamente verificada, e em qual ambiente?
4. Quais contratos limitam a mudança?
5. Qual é a menor próxima alteração capaz de produzir evidência útil?

Use [INDEX](../INDEX.md) para localizar contexto. Leia arquivos de código diretamente
envolvidos e suas interfaces antes de ampliar a busca. Prefira buscas específicas a
carregar grandes quantidades de arquivos sem um objetivo.

### Estados de capacidade

| Estado conceitual | O que permite afirmar |
| --- | --- |
| Planejado | Existe uma intenção ou contrato; nenhum executável é presumido. |
| Implementado | A implementação existe; sua validação deve ser consultada separadamente. |
| Verificado | Há execução identificada que comprova o resultado no ambiente informado. |
| Bloqueado | Uma condição concreta impede implementar ou verificar o próximo passo. |

Use os valores literais definidos em [commands.json](../commands.json) ao editar esse
registro. Não crie grafias alternativas. Um comando pode estar implementado e ainda
não ter sido verificado em uma das plataformas suportadas.

## 2. Transformar a intenção em uma tarefa

Defina um comportamento observável, escopo e critérios de aceite. Use o
[modelo de tarefa](../templates/TASK.md) quando houver múltiplos passos ou colaboração.
Para uma correção pequena, uma descrição curta é suficiente.

Os critérios precisam permitir distinguir sucesso e falha. “Melhorar a arquitetura”
não é um aceite. “O carregamento de veículo rejeita massa não positiva com o caminho
do campo no erro” é um resultado verificável.

Faça distinção entre:

- **Requisito confirmado:** comportamento solicitado ou aprovado no projeto.
- **Decisão técnica:** escolha adotada e documentada para cumprir o requisito.
- **Hipótese:** ponto que precisa de protótipo, medição ou feedback.
- **Evidência:** resultado de uma execução identificada.

Não transforme uma hipótese em requisito definitivo apenas porque ela apareceu em
um exemplo. Parâmetros de veículo, frequência física e metas gráficas precisam manter
sua classificação e origem.

### Autonomia

Continue nas decisões locais e reversíveis compatíveis com a tarefa. Escolha defaults
razoáveis quando puder documentá-los e alterá-los depois sem prejuízo. Não peça uma
confirmação adicional para algo que a sessão já autorizou.

Peça esclarecimento quando uma decisão ausente impedir prosseguir corretamente e não
houver alternativa reversível apropriada. Antes disso, conclua o trabalho independente
dessa decisão. Descreva o bloqueio concreto e a decisão necessária, sem interromper por
preferências de implementação que você pode resolver.

## 3. Planejar a alteração

Para tarefas relevantes, faça um plano curto com sequência, interfaces afetadas e
evidência esperada. Prefira uma fatia funcional pequena: entrada, processamento e saída
suficientes para demonstrar o comportamento.

Não antecipe sistemas de marcos posteriores. Uma janela com renderização comprovada
não exige implementar tráfego, clima, um editor ou um gerenciador universal de entidades.
Uma função simples não exige um framework de eventos.

Antes de alterar uma fronteira, consulte [OVERVIEW](../architecture/OVERVIEW.md). Antes
de adicionar uma dependência, consulte [STACK](../engineering/STACK.md). Mudanças de
formato devem seguir [DATA_CONTRACTS](../engineering/DATA_CONTRACTS.md).

## 4. Investigar e implementar

Para um defeito, estabeleça reprodução, expectativa e observação. Inspecione o módulo
dono do estado incorreto. Formule uma causa que possa ser confirmada ou rejeitada.
Implemente a correção e repita o cenário original.

Em física, não ajuste vários parâmetros ao mesmo tempo sem identificar seus efeitos.
Em gráficos, não mude geometria, câmera, exposição e material simultaneamente para
“melhorar” uma captura sem saber qual componente estava errado.

### Práticas que enfraquecem a evidência

- Introduzir atrasos arbitrários para ocultar condições de corrida.
- Desativar validação, assertivas ou testes para destravar a tarefa.
- Capturar uma exceção e continuar com estado parcial sem contrato de recuperação.
- Substituir assets ausentes silenciosamente por placeholders.
- Atualizar uma imagem de referência automaticamente após uma divergência.
- Mudar um benchmark e usar a nova medida como se a carga fosse idêntica.
- Reescrever um subsistema sem demonstrar por que a correção localizada é insuficiente.

Um placeholder pode existir em modo explícito de desenvolvimento, com indicação e
telemetria. Ele não deve fazer um carregamento incompleto parecer bem-sucedido.

## 5. Verificar conforme o risco

[TESTING](../engineering/TESTING.md) define a estratégia geral. Escolha as verificações
que demonstram a mudança e satisfazem o gate do marco.

| Mudança | Evidência adequada |
| --- | --- |
| Documento | Links válidos e consistência com código, estado e contratos. |
| Schema | Aceitação de casos válidos, rejeição dos inválidos e erros localizáveis. |
| Regra da simulação | Cenário controlado com inputs por tick e expectativa independente. |
| Carregamento de asset | Asset identificado, validação, erro e resultado observável. |
| Renderização | Execução gráfica e captura com configurações conhecidas. |
| Build e dependência | Configuração e compilação no ambiente pertinente. |
| Otimização | Comparação controlada e manutenção do comportamento/qualidade. |

Não crie testes que apenas reproduzem as mesmas expressões usadas na implementação.
Não amplie uma bateria de testes depois que o risco concreto estiver coberto, salvo
exigência do gate. Para mudanças triviais de documentação, o validador e a revisão de
consistência bastam.

Comandos que existem no pacote inicial:

```bash
python3 tools/docs/validate_docs.py
python3 tools/docs/validate_docs.py --schemas
```

O segundo requer `jsonschema==4.26.0`. Use `python` no Windows quando apropriado. O
wrapper futuro `tools/wave.py` segue [CLI](../engineering/CLI.md); confira o registro e
o arquivo antes de usar qualquer subcomando.

## 6. Produzir evidências reproduzíveis

Resultados importantes devem carregar metadados suficientes para outra execução.
As ferramentas devem produzir esse manifesto automaticamente quando forem implementadas.

| Grupo | Informações relevantes |
| --- | --- |
| Código | Commit, estado sujo e identificação do diff quando necessário. |
| Build | Compilador, configuração, flags relevantes e dependências. |
| Dados | Versão dos schemas e identidade/hash dos assets e configurações. |
| Execução | Cenário, seed, inputs, ticks, taxa física e opções. |
| Máquina | Sistema, CPU, memória e configuração relevante. |
| Gráficos | GPU, driver, backend, resolução, preset, vsync e limitador. |
| Resultado | Código de saída, medidas, falhas, logs e localização dos artefatos. |

Nem toda tarefa exige todos os campos. Uma correção de texto não exige GPU ou manifesto
de hardware. Uma comparação de renderização exige as informações gráficas.

Não afirme que CI rodou porque o arquivo de workflow existe. Não conclua que Windows
funciona após compilar apenas Linux. Não afirme que o modo gráfico funciona com base
somente em testes headless.

## 7. Headless e replay

O headless deve executar a mesma `WaveSim` utilizada pelo jogo. Ele não pode conter
uma implementação simplificada que apenas imite o resultado esperado.

O contrato de simulação em [SIMULATION](../architecture/SIMULATION.md) governa:

- Inputs atribuídos a ticks e aplicados em ordem definida.
- Passo fixo configurado e registrado; interpolação apenas na apresentação.
- RNG com seed e estado explícitos quando participa do resultado.
- Ordenação de eventos e publicação de resultados de jobs quando afetam a simulação.
- Ausência de dependência do relógio de parede no estado autoritativo.
- Identificação de build, formatos, veículo, cenário e assets no replay.
- Rejeição de incompatibilidade, sem conversão silenciosa.

A meta inicial de reprodutibilidade deve declarar seu escopo. Não prometa igualdade
bit a bit entre arquiteturas, compiladores ou versões de Jolt sem configuração e
comprovação correspondentes. Comparações por tolerância precisam definir a grandeza,
unidade e justificativa, sem mascarar divergências crescentes.

## 8. Evidência visual

Uma captura precisa identificar cenário, câmera, `state_tick`, resolução, backend, preset,
exposição, configurações temporais e assets. Defina a preparação de efeitos temporais
antes de capturar, para que imagens em estados diferentes não sejam comparadas como
equivalentes.

Inspecione o resultado visual real. Renderização concluída sem erro não comprova
normais corretas, materiais fiéis, interior visível, retrovisor funcional ou escala
coerente. Métricas de diferença de imagens ajudam a detectar alterações; a aceitação
estética depende da intenção visual do projeto.

Sem GPU disponível, execute validação de assets, build e testes possíveis. Marque
a captura como não executada. Não fabrique uma imagem ou use uma referência artística
como se ela tivesse sido produzida pelo runtime.

## 9. Medir desempenho

Mantenha iguais cena, input, câmera, duração, tipo de build, backend, resolução, preset
e máquina. Registre aquecimento, repetição, vsync e limitador. Separe carregamento,
compilação de materiais e execução estabilizada.

Priorize distribuição de frametime, p95/p99, tempo de CPU/GPU quando disponível e
consumo de memória. Informe variação entre execuções. Não use um único FPS médio
para concluir que uma alteração eliminou engasgos.

Se a qualidade ou a carga mudou, apresente isso como mudança de configuração. Não
compare Debug com Release, nem uma cena vazia com a cidade completa. Limiares de
regressão precisam de baseline e orçamento aprovados; não invente metas cumpridas.

## 10. Validar física e dirigibilidade

Defina expectativas antes de ajustar o veículo. Diferencie referência medida, meta de
design, aproximação e identidade matemática. Use unidades SI e registre a origem
dos parâmetros.

Nos cenários relevantes, observe contatos, velocidade, aceleração, orientação, rodas,
suspensão e comandos aplicados. Uma curva visualmente suave não comprova aderência,
transferência de peso ou comportamento de frenagem adequados.

Evite otimizar exclusivamente uma pontuação que permita resultados fisicamente
implausíveis. Testes automáticos detectam erros e tornam mudanças comparáveis; a
sensação de dirigir ainda exige feedback do usuário e referências do projeto.

## 11. Colaboração entre agentes

Uma delegação deve conter objetivo, arquivos, interfaces, dependências, aceite e forma
de devolução. Prefira tarefas independentes: pesquisa de API, schema, teste de domínio
ou documentação de um subsistema.

Use worktrees para escrita paralela quando houver suporte. Se todos compartilham a
mesma árvore, cada arquivo deve ter um responsável por vez. Build, manifests, contratos
e documentação de estado precisam de ownership explícito.

Um agente não deve editar arquivos de outro para resolver um conflito sem coordenação.
O integrador recebe resultados, resolve dependências e verifica a integração. Preserve
mudanças locais e não use operações destrutivas para obter uma árvore limpa.

Use [HANDOFF](../templates/HANDOFF.md) quando o trabalho trocar de responsável. O
handoff deve incluir resultado real e limitações; “feito” não é suficiente.

## 12. Encerrar e retomar

Antes de entregar, revise o diff para identificar alterações acidentais, credenciais,
artefatos transitórios e inconsistências. Atualize contratos afetados e o estado do
marco quando ele mudar.

A resposta de conclusão precisa informar o resultado, a motivação, a verificação e
as limitações materiais. Use [TEST_REPORT](../templates/TEST_REPORT.md) para evidências
que precisam ser preservadas. Não repita longos logs no chat quando um resumo e um
artefato identificado bastarem.

Se houver interrupção, registre a última etapa comprovada, alterações ainda não
verificadas, comando seguinte e bloqueios. Na retomada, confira esses fatos no código;
não reinicie o projeto nem presuma que um processo da sessão anterior continua vivo.
