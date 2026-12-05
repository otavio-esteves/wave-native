# Critérios de aceite do produto e das tarefas

## Definição de concluído

Uma alteração está concluída quando seu comportamento observável existe, a verificação adequada foi executada e os contratos afetados refletem a implementação. Ter arquivos, compilar ou escrever um teste não satisfaz isoladamente esse critério. Uma limitação de ambiente precisa ser declarada e não renomeada como sucesso.

## Critérios por área

| Área | Aceite mínimo | Não constitui prova suficiente |
| --- | --- | --- |
| Build | Compilação e execução da revisão identificada, na plataforma declarada | Preset escrito ou screenshot de IDE |
| Dados | Arquivo válido carregado; inválido rejeitado com campo/causa | JSON sintaticamente válido |
| Física | Cenários reproduzíveis, estado finito e invariantes coerentes | Carro parado numa screenshot |
| Direção | Input previsível, ré/reset/freio consistentes e avaliação de comportamento | Só velocidade máxima |
| Render | Imagem real com câmera/luz/qualidade identificadas e inspeção | Mockup ou render externo |
| Retrovisor | Conteúdo da direção correta, máscara e atualização observadas | Reflexo bonito de ambiente |
| Áudio | Eventos corretos, níveis/continuidade e escuta | Arquivo decodificável |
| UI | Foco, navegação, contraste/legibilidade e persistência | Tela estática |
| Performance | Comparação equivalente, distribuições e variação | FPS pontual ou meta declarada |
| Release | Pacote executado numa instalação limpa da plataforma alvo | Arquivo ZIP criado |
| IA/autonomia | Tarefa concluída com reprodução/evidência e pouca intervenção desnecessária | Quantidade de commits ou linhas |

## Conclusão de marco

Usar os gates do [roteiro](../planning/ROADMAP.md). Itens planejados não ficam marcados como verificados por estarem descritos em documentação. A promoção exige referência a um relatório com comando, ambiente e artefato. Se Windows estiver pendente, escrever “Linux verificado; Windows pendente”, mesmo que o código pareça portável.

## Fidelidade e orçamento

Cada objetivo numérico deve indicar se é invariante física, meta de design, parâmetro sintético ou resultado medido. Limites definitivos de frenagem, aderência e desempenho serão calibrados em M1/M4. **60 FPS estáveis pode ser a primeira meta de trabalho e 120 FPS uma meta estendida**, ambas somente em hardware/resolução/preset especificados. Não tratar esses valores como capacidade existente nem como requisito universal.

Critérios visuais devem identificar o que não pode se perder: silhueta do carro, leitura do painel, posição do olho, contraste da pista, materiais reconhecíveis e coerência dos reflexos. Uma alteração estética intencional pode mudar uma baseline; registrar o motivo e manter a comparação anterior disponível.

## Revisão antes da entrega

O responsável confere o diff, os comandos realmente executados, erros conhecidos, atualização de schemas/catálogos e a ausência de arquivos gerados indevidamente versionados. A revisão é proporcional: uma correção de texto não exige rodar a simulação inteira. Uma alteração de pin/renderer, porém, exige os gates de integração que pode afetar.

## Produto e participação humana

O responsável pelo produto define direção artística, sensação desejada e prioridades quando há tradeoffs relevantes. Agentes devem apresentar uma versão concreta, comparação e opções quando isso for necessário. A necessidade de julgamento do produto não autoriza interromper continuamente implementações locais ou verificações já autorizadas.
