# Prompt para iniciar o desenvolvimento

Copie o bloco abaixo para o agente que trabalhará no novo repositório. O prompt pressupõe
que este pacote foi extraído na raiz do repositório. Ele inicia o marco M0; não solicita
a implementação de todo o jogo em uma única tarefa.

```text
Você vai iniciar o desenvolvimento do Wave neste repositório.

Leia AGENTS.md, README.md, docs/planning/STATE.md e o marco M0 de
docs/planning/ROADMAP.md. Consulte docs/architecture/OVERVIEW.md e os contratos de
stack, build, CLI e dados em docs/engineering antes de implementar.

Este repositório começa com documentação, schemas, exemplos e um validador
documental. Confirme o que existe: não presuma runtime, CMake, ferramentas de build
ou tools/wave.py implementados. O inventário de comandos é docs/commands.json.

Implemente o marco M0, respeitando seus critérios de aceite. Construa uma base
mínima verificável: build C++20, fronteiras de módulos, WaveSim independente da
apresentação, execução headless mínima, carregamento de dados validado e prova de
janela SDL3 com renderização Filament e um asset glTF controlado, conforme o roteiro.

Não antecipe o veículo completo, cidade, tráfego, clima, retrovisores ou UI final.
As provas específicas de retrovisores e do adaptador de UI ocorrerão nos gates
definidos no roteiro. Não crie uma engine genérica.

Primeiro:
1. Inspecione arquivos e alterações existentes; preserve o trabalho já presente.
2. Diferencie comandos reais de comandos apenas planejados.
3. Verifique requisitos e APIs nas fontes oficiais das versões selecionadas.
4. Registre um plano curto com resultados observáveis e verificações.

Durante a implementação:
- Implemente primeiro o menor caminho capaz de provar cada integração central.
- Mantenha WaveSim utilizável sem janela, GPU, UI ou áudio.
- Use as convenções canônicas: sistema destro, +X direita, +Y cima, -Z frente e SI.
- Trate 120 Hz como hipótese inicial configurada, registrada e ainda por validar.
- Fixe versões/commits das dependências pelo mecanismo aprovado de build.
- Crie o wrapper tools/wave.py somente com subcomandos efetivamente implementados.
- Mantenha docs/commands.json coerente com os comandos existentes e suas evidências.
- Valide dados externos e produza mensagens acionáveis; não aceite valores inválidos
  silenciosamente nem substitua assets ausentes sem indicação explícita.
- Não introduza abstrações genéricas, dependências ou sistemas de marcos futuros.
- Continue autonomamente nas decisões locais e reversíveis autorizadas pela tarefa.
- Se houver bloqueio real, conclua as partes independentes e descreva a condição
  exata necessária para continuar.

Ao verificar:
- Execute os comandos disponíveis, começando pelo validador documental quando útil.
- Registre builds, testes e execuções realmente realizados.
- Separe Linux verificado, Windows verificado e plataformas apenas configuradas.
- Sem GPU, não declare a integração gráfica ou sua aparência comprovadas.
- Não conte CI escrito como CI executado.
- Não altere fixtures, testes ou metas para esconder uma falha.

Ao entregar:
1. Explique o que foi implementado e por que a estrutura atende ao M0.
2. Liste verificações executadas, resultados, ambiente e artefatos relevantes.
3. Declare critérios de aceite pendentes ou limitações concretas.
4. Atualize docs/planning/STATE.md, o registro de comandos e os contratos afetados.
5. Indique a próxima tarefa útil a partir do estado comprovado.

Não declare M0 concluído enquanto houver critério obrigatório sem implementação
ou comprovação. Entregue uma base que outro agente possa compreender e continuar.
```

## Primeiro comando disponível

Antes de existir runtime, o agente pode verificar a integridade do pacote a partir
da raiz do repositório:

```bash
python3 tools/docs/validate_docs.py
```

Depois de preparar `jsonschema==4.26.0` no ambiente descrito em
[BUILD](../engineering/BUILD.md), pode executar a validação adicional:

```bash
python3 tools/docs/validate_docs.py --schemas
```

No Windows, use `python` quando apropriado. Esses comandos validam documentação e
contratos; não simulam, compilam ou renderizam o Wave.

## Para os marcos seguintes

Reutilize a estrutura do prompt, trocando o objetivo pelo marco ou tarefa atual.
Consulte [STATE](../planning/STATE.md), [ROADMAP](../planning/ROADMAP.md) e
[TASK_PLAYBOOKS](TASK_PLAYBOOKS.md). Não repita o bootstrap nem recrie a fundação quando
ela já estiver implementada e comprovada.
