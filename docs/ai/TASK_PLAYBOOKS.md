# Procedimentos por tipo de tarefa

Use estes procedimentos junto de [WORKFLOW](WORKFLOW.md) e do contrato do subsistema.
Eles orientam investigação e evidência; não substituem o aceite definido no marco.
Escolha somente as etapas pertinentes ao risco da mudança.

## 1. Implementar uma funcionalidade

**Entrada:** comportamento desejado, módulo dono do estado e critérios de aceite.

1. Localize o contrato e um caminho existente semelhante, se houver.
2. Defina entradas, saídas e falhas esperadas antes de alterar interfaces.
3. Implemente uma fatia que produza resultado observável de ponta a ponta.
4. Valide os casos que distinguem funcionamento correto, erro e regressão provável.
5. Atualize os dados, comandos e documentos realmente afetados.

**Evidência:** cenário reproduzível e comportamento correspondente ao aceite.

**Não antecipar:** frameworks genéricos, migração ampla de módulos e sistemas futuros
que não são necessários para concluir a funcionalidade.

## 2. Corrigir um defeito na simulação

Consulte [SIMULATION](../architecture/SIMULATION.md) e
[TESTING](../engineering/TESTING.md).

1. Reproduza com cenário, seed, taxa física e inputs por tick identificados.
2. Registre o primeiro tick em que o estado se afasta da expectativa.
3. Compare unidades, ordem das operações, contatos e estado anterior.
4. Investigue o módulo que possui o estado: veículo, mundo ou adaptador de física.
5. Altere uma causa identificada e repita o cenário.
6. Verifique um cenário próximo que possa revelar efeito colateral.

**Evidência:** estados/telemetria antes e depois, expectativa independente e resultado
do cenário original. Uma simulação mais curta sem reproduzir o problema não comprova
a correção.

**Evitar:** usar dt variável para ocultar instabilidade, aplicar correção visual ao
estado físico ou ajustar diversos coeficientes simultaneamente sem atribuição causal.

## 3. Ajustar dirigibilidade ou parâmetros do veículo

1. Identifique a referência: dado real, meta de design ou hipótese a avaliar.
2. Registre configuração original, unidades e objetivo do ajuste.
3. Escolha manobra controlada: aceleração, frenagem, curva ou passagem por obstáculo.
4. Observe as grandezas pertinentes ao sistema alterado.
5. Mude parâmetros de forma rastreável e compare sob as mesmas entradas.
6. Apresente resultado quantitativo e impacto perceptível separadamente.

**Evidência:** configuração comparada, telemetria e comportamento observável.

**Limite:** uma métrica melhor não autoriza física implausível. A aceitação da sensação
de dirigir depende do objetivo do jogo e do feedback do usuário.

## 4. Corrigir um problema de renderização

Consulte [RENDERING](../architecture/RENDERING.md) e
[ASSETS](../architecture/ASSETS.md).

1. Fixe câmera, asset, tick, backend, resolução, preset e exposição.
2. Reduza a cena sem remover a condição que provoca o defeito.
3. Verifique transformações, convenção de eixos, escala, normais, tangentes e winding.
4. Verifique espaço de cor, canais de textura, material e iluminação.
5. Use captura de GPU ou visualização de debug quando isso esclarecer a causa.
6. Repita a captura com a correção e compare elementos relevantes.

**Evidência:** imagem produzida pelo runtime, metadados, erros de validação e explicação
da causa. Use uma referência artística como objetivo, nunca como prova de execução.

**Evitar:** compensar geometria incorreta com câmera, normal incorreta com iluminação
ou erro de espaço de cor com exposição arbitrária.

## 5. Implementar ou verificar retrovisores

Esta prova ocorre no gate definido em [ROADMAP](../planning/ROADMAP.md), depois da
integração gráfica básica.

1. Confirme a API da versão de Filament e o caminho escolhido para render target.
2. Defina pose/campo de visão da câmera, resolução e frequência de atualização.
3. Defina culling e visibilidade para impedir recursão e conteúdo inadequado.
4. Verifique orientação da imagem, UVs e apresentação no material do espelho.
5. Compare cena correta e custo de renderização sob uma configuração identificada.
6. Documente limitações e degradação de qualidade antes de generalizar o sistema.

**Evidência:** cena controlada com objetos identificáveis à frente/atrás e movimento
que permita detectar direção, posição ou atualização incorretas.

**Evitar:** declarar compatibilidade apenas porque há API de render target ou simular
um espelho com uma textura estática durante o aceite funcional.

## 6. Integrar assets e geração procedural

1. Identifique origem, licença, unidade, orientação e ferramentas usadas no asset.
2. Valide o arquivo de origem e as referências externas necessárias.
3. Execute o pipeline aprovado e registre configuração/hash de entrada.
4. Verifique materiais, texturas, colisão e nomes/IDs esperados.
5. Carregue no runtime e inspecione escala, orientação e resultado visual.
6. Repita a geração para verificar estabilidade do resultado dentro do contrato.

**Evidência:** manifest de geração, diagnóstico de asset e captura quando houver GPU.

**Evitar:** depender de estado não versionado do editor, caminhos absolutos locais,
downloads implícitos em runtime ou fallback silencioso para asset ausente.

## 7. Alterar schema ou formato persistente

Consulte [DATA_CONTRACTS](../engineering/DATA_CONTRACTS.md).

1. Identifique quem escreve e quem lê o formato.
2. Determine se a alteração preserva compatibilidade ou exige nova versão.
3. Atualize schema, documentação e exemplos coerentemente.
4. Verifique casos válidos, campos desconhecidos, limites e referências inválidas.
5. Defina tratamento de versões antigas: migração explícita ou rejeição acionável.
6. Valide invariantes semânticas que o schema estrutural não expressa.

**Evidência:** execução do validador e casos que demonstrem a nova regra.

**Evitar:** mudar o significado de um campo sem versionar, aceitar unidade ambígua ou
atualizar fixtures inválidas para que deixem de testar o erro pretendido.

## 8. Investigar desempenho

1. Reproduza a carga e registre a configuração de execução.
2. Meça o baseline em build apropriado, com aquecimento e repetições.
3. Identifique o gargalo com evidência de CPU, GPU, memória ou I/O.
4. Faça uma alteração relacionada à causa medida.
5. Repita o experimento sob condições equivalentes.
6. Verifique se aparência e comportamento continuam atendendo ao contrato.

**Evidência:** valores antes/depois, p95/p99 quando pertinentes, variabilidade,
configuração, commit e impacto de qualidade. Informe quando o ganho é inconclusivo.

**Evitar:** micro-otimizar sem gargalo demonstrado, comparar builds diferentes ou obter
mais FPS reduzindo a carga sem declarar a mudança.

## 9. Alterar build ou dependência

Consulte [BUILD](../engineering/BUILD.md) e [STACK](../engineering/STACK.md).

1. Confirme origem oficial, versão/commit, requisitos, licença e plataformas.
2. Registre a necessidade e o impacto na superfície de manutenção.
3. Fixe a versão no mecanismo adotado; evite referências móveis como `latest`.
4. Configure e compile em ambiente limpo ou identifique precisamente caches utilizados.
5. Execute a prova de integração afetada pela mudança.
6. Atualize documentação, inventário e evidências das plataformas verificadas.

**Evidência:** comandos reais, versões, compilação e execução relevante.

**Evitar:** tratar cross-compilation como teste nativo, afirmar portabilidade pela
linguagem em comum ou esconder flags especiais apenas na máquina do agente.

## 10. Implementar input, áudio ou UI

Consulte [PLATFORM_AUDIO_UI](../architecture/PLATFORM_AUDIO_UI.md).

1. Identifique o contrato: ações, parâmetros de áudio ou estado de interface.
2. Mantenha a tradução de eventos/dispositivos na camada de plataforma.
3. Defina perda de foco, desconexão, pausa e encerramento conforme o escopo da tarefa.
4. Garanta que chamadas de UI/áudio não alterem a simulação fora do caminho de comandos.
5. Verifique o dispositivo ou backend real quando disponível.
6. Declare emulação, ausência de hardware e verificações ainda pendentes.

Para RmlUi, prove o adaptador e seu gate antes de construir a UI final. Não apresente
um backend Filament como pronto sem implementá-lo ou verificar uma integração oficial.
ImGui permanece uma ferramenta de diagnóstico.

**Evidência:** ação reproduzível, estado resultante e prova do dispositivo/backend
pertinente. Ausência de erro no log não comprova saída audível ou interação correta.

## 11. Corrigir apenas documentação

1. Confira o código ou a fonte oficial que fundamenta a correção.
2. Atualize o documento dono do contrato e seus links necessários.
3. Evite copiar uma regra para vários arquivos; prefira uma referência.
4. Execute `python3 tools/docs/validate_docs.py` a partir da raiz.
5. Se schemas ou exemplos mudaram, execute também a opção `--schemas` no ambiente
   com `jsonschema==4.26.0`.

**Evidência:** validador executado e revisão da distinção entre planejado e implementado.
Não escreva testes de runtime para uma correção exclusivamente textual.

## 12. Retomar uma tarefa interrompida

1. Leia [STATE](../planning/STATE.md) e o handoff da tarefa, se existir.
2. Confira alterações locais, arquivos realmente presentes e contratos afetados.
3. Identifique a última etapa comprovada e o trabalho apenas iniciado.
4. Verifique processos e artefatos sem presumir continuidade da sessão anterior.
5. Reexecute somente o necessário para restabelecer confiança no próximo passo.
6. Continue do ponto comprovado e atualize o registro ao terminar.

**Evidência:** distinção entre trabalho preservado, revalidado e ainda pendente.
Não reinicie o projeto ou recrie infraestrutura já funcional por falta de contexto.
