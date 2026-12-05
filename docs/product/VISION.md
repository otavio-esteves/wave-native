# Visão e limites do produto

## Resultado pretendido

Criar um jogo de direção 3D para desktop no qual a presença dentro do carro, a resposta dos controles e a identidade da rua sejam reconhecíveis. A primeira entrega jogável usa um hatch compacto, uma área de condução delimitada e câmeras externa e interna. A Rua das Jabuticabeiras e o veículo do Wave anterior são referências de migração, não uma obrigação de reproduzir cada detalhe técnico da Godot.

O novo runtime precisa permitir que uma IA altere um comportamento, reproduza um cenário, observe estado e imagem e comprove o resultado sem operar um editor. O objetivo não é eliminar abstrações úteis: é tornar os contratos e o estado acessíveis, estáveis e verificáveis.

## Pilares

| Pilar | Como aparece no jogo | Como será verificado |
| --- | --- | --- |
| Dirigir com controle | Aceleração, freio, ré e esterçamento previsíveis; suspensão estável | Cenários físicos e sessão jogável |
| Presença no carro | Cockpit legível, posição coerente do olho, volante e rodas sincronizados | Capturas identificadas e avaliação em movimento |
| Rua com identidade | Traçado, fachadas, vegetação e iluminação coerentes com referências | Pontos de comparação documentados |
| Resposta consistente | Input desacoplado do FPS e frametime controlado | Comparação em diferentes taxas de apresentação |
| Desenvolvimento observável | CLI, logs, replay, telemetria e erros úteis | Uma IA consegue reproduzir um defeito a partir do relatório |

## Alvo inicial

- Linux x86-64 e Windows x86-64.
- Linux X11/XWayland como primeira integração de janela; Wayland nativo recebe validação própria.
- Teclado, mouse e gamepad; remapeamento lógico, deadzones e sensibilidade persistentes.
- Um veículo controlado pelo jogador e um mapa pequeno carregado integralmente.
- Modos de câmera externa, cabine e olhar para trás.
- Pausa, reset seguro do veículo, controles e opções gráficas/áudio.
- Funcionamento offline. O jogo instalado não depende de Python nem de uma instalação de desenvolvimento.

Não há especificação de hardware mínimo aprovada nesta fase. Não transformar a GPU que eventualmente aparecer num benchmark em requisito do produto. M0 registra uma máquina de referência; M4 estabelece a matriz efetivamente testada.

## Primeira fatia jogável

Uma pista simples com plano, rampa e obstáculo; um veículo provisório; resposta às entradas; câmera; reset e telemetria. Essa fatia demonstra os fundamentos. A aceitação visual final ocorre depois da migração de conteúdo e materiais.

Valores numéricos dos exemplos JSON são **dados sintéticos para desenvolvimento**. Não representam medições do Gol, homologação de uma suspensão ou dimensões confirmadas de Jabuticabeiras. Cada parâmetro definitivo terá origem classificada como medição, referência publicada, decisão de design ou aproximação.

## Fora do primeiro ciclo

Multiplayer, tráfego complexo, pedestres, mundo aberto, deformação estrutural, combustível/desgaste completo, clima dinâmico, ciclo de dia/noite, suporte a consoles/mobile/web, editor de cenas, marketplace de plugins e engine reutilizável. O backlog poderá incorporar um desses itens quando houver objetivo do produto e custo demonstráveis; não criá-los preventivamente.

## Critério para ser melhor que a implementação anterior

O ganho será medido em três eixos independentes:

1. **Produto:** manter ou melhorar direção, legibilidade da cabine, composição visual e estabilidade.
2. **Execução:** comparar frametime, memória e carregamento em condições equivalentes.
3. **Desenvolvimento:** reduzir o tempo entre pedido e resultado comprovado, as intervenções humanas por tarefa e as regressões descobertas posteriormente.

Não basta aumentar FPS removendo qualidade, nem produzir mais código para afirmar maior produtividade. Quando uma comparação com a Godot não puder ser equivalente, descrever a diferença e limitar a conclusão.

## Referência e autoridade

O [plano de migração](../planning/MIGRATION.md) registra o commit observado do Wave anterior. As imagens de referência guiam composição e materiais, mas não provam FPS, geometria, fidelidade física ou capacidade de uma biblioteca. Mudanças de direção artística ou escopo substanciais devem ser levadas ao responsável pelo produto com uma comparação concreta; decisões locais e reversíveis seguem com autonomia.
