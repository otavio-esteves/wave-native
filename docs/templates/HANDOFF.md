# Modelo de passagem de trabalho

Use quando outro agente ou sessão precisar continuar. Preserve contexto suficiente
para agir, sem copiar toda a conversa. Consulte [WORKFLOW](../ai/WORKFLOW.md).

## Objetivo e estado

- **Tarefa:** [identificador ou descrição]
- **Resultado solicitado:** [comportamento esperado]
- **Estado real:** [concluído / parcial / bloqueado]
- **Última etapa comprovada:** [resultado e evidência]

## Local de trabalho

- **Branch/worktree:** [se houver]
- **Commit:** [se houver; não inventar em diretório sem Git]
- **Alterações locais:** [resumo do diff ainda não integrado]
- **Arquivos com ownership ativo:** [responsável e paths]

## O que mudou

[Descreva mudanças relevantes e a razão de cada uma. Indique interfaces afetadas.]

## Decisões e hipóteses

- **Decisões aplicadas:** [link para o contrato/ADR quando existir]
- **Hipóteses ainda por validar:** [condição e verificação necessária]
- **Informações que faltam:** [somente as relevantes ao próximo passo]

## Verificações realizadas

| Comando ou inspeção real | Ambiente | Resultado | Evidência |
| --- | --- | --- | --- |
| [Execução realizada.] | [Plataforma/configuração.] | [Passou/falhou/parcial.] | [Artefato ou resumo.] |

## O que ainda não foi verificado

[Diferencie ausência de implementação, ausência de ambiente e falha conhecida.]

## Próxima ação concreta

[Indique o arquivo, comportamento e comando real que permitem continuar. Se o comando
ainda não existe, descreva a implementação necessária sem apresentá-lo como executável.]

## Bloqueios

[Condição exata, tentativas relevantes e trabalho independente que ainda pode avançar.
Use “nenhum” se não houver bloqueio.]

## Cuidados de continuidade

[Processos, arquivos temporários importantes ou mudanças de outros agentes que precisam
ser preservados. Não inclua credenciais nem suponha que processos continuarão vivos.]
