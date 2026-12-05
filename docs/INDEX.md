# Índice da documentação

## Roteiros de leitura

| Situação | Leia nesta ordem |
| --- | --- |
| Primeiro agente no repositório | [AGENTS](../AGENTS.md) → [estado](planning/STATE.md) → [visão](product/VISION.md) → [arquitetura](architecture/OVERVIEW.md) → [M0](planning/ROADMAP.md) → [prompt](ai/BOOTSTRAP_PROMPT.md) |
| Implementar funcionalidade | [workflow](ai/WORKFLOW.md) → documento de domínio → [aceite](product/ACCEPTANCE.md) → [testes](engineering/TESTING.md) |
| Mexer em build/dependência | [stack](engineering/STACK.md) → [build](engineering/BUILD.md) → [catálogo](../deps/catalog.json) → [ADRs](adr/README.md) |
| Mexer em física | [simulação](architecture/SIMULATION.md) → [contratos](engineering/DATA_CONTRACTS.md) → [observabilidade](engineering/OBSERVABILITY.md) |
| Mexer em arte/renderização | [renderização](architecture/RENDERING.md) → [assets](architecture/ASSETS.md) → [migração](planning/MIGRATION.md) |
| Retomar sessão | [estado](planning/STATE.md) → último relatório da tarefa → [backlog](planning/BACKLOG.md) |

## Produto e planejamento

- [Visão e escopo](product/VISION.md)
- [Critérios de aceite](product/ACCEPTANCE.md)
- [Marcos M0–M4](planning/ROADMAP.md)
- [Backlog inicial](planning/BACKLOG.md)
- [Estado e continuidade](planning/STATE.md)
- [Riscos técnicos e decisões em aberto](planning/RISK_REGISTER.md)
- [Migração do Wave anterior](planning/MIGRATION.md)

## Arquitetura

- [Módulos, responsabilidades e fluxo de estado](architecture/OVERVIEW.md)
- [Simulação e física veicular](architecture/SIMULATION.md)
- [Renderização, materiais, iluminação e retrovisores](architecture/RENDERING.md)
- [Assets, geração e preparação](architecture/ASSETS.md)
- [Plataforma, entrada, áudio e interface](architecture/PLATFORM_AUDIO_UI.md)

## Engenharia

- [Stack e dependências](engineering/STACK.md)
- [Build, toolchains e integração contínua](engineering/BUILD.md)
- [Padrões de código](engineering/CODING_STANDARD.md)
- [CLI e automação](engineering/CLI.md)
- [Contratos e schemas](engineering/DATA_CONTRACTS.md)
- [Testes e comparação](engineering/TESTING.md)
- [Logs, telemetria, capturas e profiling](engineering/OBSERVABILITY.md)
- [Empacotamento e release](engineering/RELEASE.md)

## Trabalho com IA

- [Contrato obrigatório](../AGENTS.md)
- [Workflow completo](ai/WORKFLOW.md)
- [Prompt para começar](ai/BOOTSTRAP_PROMPT.md)
- [Playbooks de diagnóstico](ai/TASK_PLAYBOOKS.md)
- [Contribuição](../CONTRIBUTING.md)
- Templates: [tarefa](templates/TASK.md), [handoff](templates/HANDOFF.md), [relatório](templates/TEST_REPORT.md), [ADR](templates/ADR.md)

## Contratos executáveis e referências

- [Esquemas e exemplos](../schemas/README.md)
- [Registro de comandos](commands.json)
- [Catálogo de dependências](../deps/catalog.json)
- [Decisões arquiteturais](adr/README.md)
- [Fontes oficiais e referência do projeto anterior](references/SOURCES.md)
- [Relatório de validação deste pacote](VALIDATION_REPORT.md)

## Convenção de status

**Planejado:** contrato aprovado, código ausente. **Implementado:** código existe. **Verificado:** execução documentada para um ambiente e revisão identificados. **Bloqueado:** condição impeditiva identificada. Uma capacidade pode estar implementada no Linux e continuar sem verificação no Windows. Documentos normativos definem o comportamento pretendido; o status nunca é deduzido da presença de uma especificação.
