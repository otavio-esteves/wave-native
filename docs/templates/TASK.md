# Modelo de tarefa

Copie este modelo para o registro da tarefa ou descrição de issue. Remova campos que
não ajudem a executar e avaliar o trabalho. Os textos entre colchetes são instruções
de preenchimento, não evidências. Consulte [WORKFLOW](../ai/WORKFLOW.md).

## Identificação

- **Título:** [ação e resultado observável]
- **Marco:** [marco do roadmap]
- **Estado:** [planejada / em andamento / bloqueada / concluída]
- **Responsável pela integração:** [pessoa ou agente]

## Problema e objetivo

[Descreva o comportamento ausente ou incorreto, seu impacto e o resultado desejado.]

## Contexto confirmado

[Requisitos, código existente, evidências disponíveis e documentos aplicáveis.]

## Hipóteses e decisões pendentes

[Separe hipóteses reversíveis de decisões que realmente bloqueiam o trabalho. Indique
como cada hipótese será validada. Use “nenhuma” quando não houver.]

## Escopo

- **Inclui:** [funcionalidade e módulos necessários]
- **Limites relevantes:** [contratos que a tarefa deve preservar]
- **Arquivos sob responsabilidade:** [paths ou divisão por agente]
- **Dependências de outras tarefas:** [ordem e interface esperada, se houver]

## Critérios de aceite

| Critério observável | Forma de comprovação | Estado |
| --- | --- | --- |
| [Resultado que distingue sucesso e falha.] | [Cenário, comando ou inspeção.] | [Pendente.] |

Não use “sem bugs” ou “qualidade alta” como critério isolado. Não transforme um alvo
de desempenho ainda não medido em resultado garantido.

## Plano curto

1. [Investigar ou definir o contrato necessário.]
2. [Implementar a fatia funcional.]
3. [Verificar o comportamento e revisar efeitos relacionados.]
4. [Atualizar o estado e entregar evidências.]

## Verificação prevista

[Liste somente comandos reais, ou marque explicitamente o comando como parte a
implementar. Identifique hardware, dados ou plataforma necessários.]

## Resultado

[Preencher após executar: o que mudou, por quê e quais critérios foram atendidos.]

## Evidências e limitações

[Comandos executados, resultados, ambiente, artefatos e aceite pendente. Não registre
uma execução prevista como se tivesse ocorrido.]

## Continuidade

[Estado final, bloqueio concreto ou próxima ação útil.]
