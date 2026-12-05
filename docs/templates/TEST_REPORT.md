# Modelo de relatório de verificação

Preencha somente com execuções efetivamente realizadas. Para planos de teste, use
a [tarefa](TASK.md). Consulte [TESTING](../engineering/TESTING.md).

## Identificação

- **Objetivo:** [comportamento ou risco verificado]
- **Data e responsável:** [dados reais]
- **Commit ou estado do código:** [commit, diff ou descrição identificável]
- **Tipo de verificação:** [documental / unitária / integração / headless / visual / desempenho]

## Ambiente

| Item | Valor observado |
| --- | --- |
| Sistema e arquitetura | [Preencher.] |
| Compilador e configuração | [Preencher quando pertinente.] |
| Dependências relevantes | [Versões efetivamente utilizadas.] |
| CPU e memória | [Quando pertinentes.] |
| GPU, driver e backend | [Para execução gráfica; “não aplicável” quando correto.] |
| Resolução, preset e vsync | [Para execução gráfica.] |
| Cenário, assets e schemas | [Versões/hashes ou identificação suficiente.] |
| Seed, taxa física e ticks | [Para simulação/replay.] |

## Execuções

| Comando real ou procedimento | Resultado | Código de saída | Artefato |
| --- | --- | --- | --- |
| [Texto exato relevante, sem credenciais.] | [Passou/falhou/interrompido.] | [Valor real ou não aplicável.] | [Path ou referência.] |

## Expectativa e observação

[Descreva o critério de aceite e o comportamento observado. Identifique qualquer
divergência, mesmo quando o processo encerrou sem erro.]

## Medições

[Somente quando houver: baseline, condições equivalentes, repetições, aquecimento,
valores, dispersão e unidades. Não preencha metas como resultados.]

## Inspeção visual

[Somente quando realizada: captura, câmera, tick, configuração e o que foi observado.
Não confunda uma imagem de referência com uma captura do runtime.]

## Limitações

[Plataformas não executadas, hardware ausente, dados incompletos, variação ou limites
da conclusão. “Não aplicável” quando de fato não houver limitação relevante.]

## Conclusão

[Diga precisamente o que a evidência comprova e qual aceite permanece pendente.
Se houve falha, registre a próxima investigação ou correção necessária.]
