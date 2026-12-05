# Contribuindo com o Wave

O Wave começa com contratos de desenvolvimento e uma stack selecionada para prova
de integração. A implementação avança pelos marcos de [ROADMAP](docs/planning/ROADMAP.md).
O estado efetivamente alcançado fica em [STATE](docs/planning/STATE.md).

## Por onde começar

Leia [AGENTS.md](AGENTS.md), mesmo quando a contribuição for humana: ele concentra
os invariantes e as regras de trabalho. Consulte o [índice](docs/INDEX.md) para encontrar
o contrato do domínio que pretende alterar.

Para verificar a documentação, execute:

```bash
python3 tools/docs/validate_docs.py
python3 tools/docs/validate_docs.py --schemas
```

A validação de schemas exige `jsonschema==4.26.0`; no Windows, o comando pode usar
`python`. A preparação de ambiente está em [BUILD](docs/engineering/BUILD.md). O [README](README.md) traz o build C++ do pátio e os testes de simulação. Consulte as capacidades disponíveis no [registro de comandos](docs/commands.json).

## Escolher um escopo útil

Prefira uma alteração com resultado observável: carregar um formato validado, completar
um caminho de input, reproduzir um defeito físico ou tornar um erro de asset diagnosticável.
Uma tarefa pode atravessar módulos quando isso entrega uma funcionalidade completa,
mas não deve adicionar infraestrutura especulativa.

Use o [modelo de tarefa](docs/templates/TASK.md) para mudanças significativas. Ajustes
simples podem usar uma descrição curta com comportamento esperado e verificação.
Trabalhos ligados a um marco devem preservar seus critérios de aceite.

## Implementação e estilo

- Siga [CODING_STANDARD](docs/engineering/CODING_STANDARD.md) e as fronteiras de
  [OVERVIEW](docs/architecture/OVERVIEW.md).
- Escreva identificadores de código e contratos técnicos em inglês; documentação e
  explicações do projeto usam português brasileiro.
- Explicite unidades, ownership, lifetime e erro esperado em interfaces públicas.
- Não misture mudanças de comportamento com uma reformatação ampla sem necessidade.
- Remova código morto criado pela própria alteração quando isso não apagar trabalho alheio.
- Não adicione wrappers que apenas renomeiam toda a API de uma biblioteca. Os adaptadores
  do Wave devem definir contratos de domínio e isolar dependências concretas.
- Não inclua binários grandes, caches, capturas e relatórios transitórios no Git por padrão.
  Preserve evidências necessárias pelo mecanismo definido para a tarefa.

## Dependências e decisões

Antes de adicionar ou atualizar uma dependência, registre propósito, origem oficial,
versão ou commit, licença, plataformas e impacto no build. Verifique os dados na fonte
oficial da versão adotada. Atualize [STACK](docs/engineering/STACK.md) e o mecanismo de
fixação de versões que existir na implementação.

Mudanças que alterem fronteiras de módulos, tecnologia central, formato persistente,
compatibilidade ou custo de manutenção precisam de uma decisão arquitetural registrada.
Refatorações locais não exigem um ADR novo. Não crie um processo de aprovação adicional:
respeite a autorização da tarefa e peça uma decisão somente quando ela for necessária.

## Validação

A verificação deve demonstrar o comportamento que mudou. Consulte
[TESTING](docs/engineering/TESTING.md) e [TASK_PLAYBOOKS](docs/ai/TASK_PLAYBOOKS.md).

| Tipo de contribuição | Evidência normalmente relevante |
| --- | --- |
| Documento ou link | Validador documental e revisão de consistência. |
| Schema e dados | Exemplos válidos/ inválidos e mensagens com localização do erro. |
| Simulação | Cenário headless com input, tick, seed e expectativas explícitas. |
| Renderização | Execução gráfica e capturas com configuração identificada. |
| Build ou dependência | Configuração e compilação no ambiente afetado. |
| Desempenho | Baseline comparável, distribuição das medidas e qualidade preservada. |

Documente o que não pôde verificar. Uma plataforma configurada em CI permanece sem
comprovação até haver execução correspondente. Não atualize expectativas para esconder
regressões; explique por que um comportamento esperado legitimamente mudou.

## Colaboração e integração

Inspecione alterações existentes antes de editar. Use uma branch ou worktree adequada
ao ambiente, sem descartar trabalho de outros. Para agentes trabalhando na mesma árvore,
combine ownership por arquivo e um responsável pela integração.

Integre alterações dependentes em ordem. Faça a verificação pertinente após integrar,
pois testes isolados não comprovam que as partes funcionam juntas. Conflitos devem ser
resolvidos preservando a intenção de ambos os trabalhos, sem escolher automaticamente
uma versão inteira do arquivo.

Commit e push seguem a autorização da sessão e as regras do repositório. Não reescreva
histórico compartilhado ou publique apenas porque terminou uma tarefa local.

## Descrição de pull request ou entrega

Explique primeiro o problema e por que ele importa; depois descreva o comportamento
resultante. Inclua apenas detalhes que ajudem a avaliar a alteração.

```markdown
## Problema
Qual comportamento faltava ou estava incorreto e qual era seu impacto.

## Alteração
O que mudou e como o jogo ou o fluxo de desenvolvimento passa a funcionar.

## Validação
Comandos realmente executados, resultados e ambiente relevante.

## Limitações
Aceite pendente, plataforma indisponível ou risco concreto, se houver.
```

Atualize o estado e a documentação afetados. Uma entrega parcial é válida como estado
intermediário quando identificada com clareza; ela não deve ser apresentada como marco
concluído.
