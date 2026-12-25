# Gol 1000 · Carroceria e cabine

**25 de dezembro de 2026 · Segunda revisão do dia · Linux, Filament e Vulkan**

![Gol com os faróis e as luzes de posição acesos](images/gol-referencia/hero.jpg)

A [referência 66](../references/primary/Pasted%20image%20%2866%29.png) orientou a dianteira, as proporções da roda e o contraste da pintura com os plásticos. A [prancha 21](../references/primary/Pasted%20image%20%2821%29.png) serviu de guia para as colunas e as janelas. As pranchas variam entre si. Mantive o Gol vermelho de duas portas, as rodas de aço e o painel com rádio da [prancha 65](../references/primary/Pasted%20image%20%2865%29.png).

A vista abaixo reproduz o ângulo da [prancha 2](../references/primary/Pasted%20image%20%282%29.png). Para inspecionar as duas portas, desloquei apenas o ponto de vista para o centro em uma cópia do modelo. A câmera de jogo continua à esquerda.

![Cabine vista do centro, com os dois forros de porta, os bancos e o painel](images/gol-referencia/cabine.jpg)

## Comparação com a primeira revisão de 25/12

À esquerda está o [Gol que já estava no projeto](GOL_25.md). À direita, a nova versão. Cada par mantém a pose do carro, a iluminação e a entrada de câmera. A posição do olho mudou na cabine. Os pares foram reduzidos e receberam legendas. Os links individuais abrem capturas de 1920 × 1080.

### Carroceria

O para-brisa e a coluna central avançaram. A linha inferior dos vidros sobe em direção à tampa. A chapa em torno das rodas ganhou um retorno mais curto, e o novo perfil dos aros ocupa mais do diâmetro do pneu. A portinhola do tanque acompanha a curvatura da lateral. O modelo mede 3,940 × 1,829 × 1,367 m com retrovisores, na ordem comprimento, largura e altura.

![Perfil antes e depois](images/gol-referencia/side.jpg)

A grade ficou mais estreita e escura. As lentes maiores têm emissão distinta no farol e na seção âmbar. L alterna as duas luzes, as lanternas traseiras e a iluminação do painel. A luz âmbar é contínua.

![Dianteira antes e depois](images/gol-referencia/front.jpg)

[Dianteira](images/gol-referencia/front-1080.jpg) · [Sob a cobertura](images/gol-referencia/dusk.jpg) · [Luzes acesas](images/gol-referencia/head.jpg) · [Luzes apagadas](images/gol-referencia/headoff.jpg)

![Traseira antes e depois](images/gol-referencia/back.jpg)

[Traseira](images/gol-referencia/back-1080.jpg) · [Perseguição](images/gol-referencia/chase.jpg) · [Freio](images/gol-referencia/brake.jpg) · [Ré](images/gol-referencia/reverse.jpg)

### Cabine

O volante tem 380 mm de diâmetro, raios curvos e botão trapezoidal. A nova cobertura dos instrumentos envolve o mostrador, que recuou 25 mm. O painel tem saídas de ar laterais, grelhas de desembaçamento e bandeja sobre o porta-luvas. A [vista 12](../references/primary/Pasted%20image%20%2812%29.png) orientou o enquadramento.

![Motorista antes e depois](images/gol-referencia/driver.jpg)

[Visão de jogo](images/gol-referencia/driver-1080.jpg) · [Volante esterçado](images/gol-referencia/turn.jpg) · [Painel](images/gol-referencia/dash.jpg) · [Porta esquerda](images/gol-referencia/left.jpg)

Os bancos têm painéis de jacquard mais estreitos, abas laterais mais largas, apoios de cabeça mais altos e novas pregas no encosto traseiro. As tramas têm mapas próprios de cor, relevo e rugosidade.

![Banco do passageiro antes e depois](images/gol-referencia/door.jpg)

![Bancos antes e depois](images/gol-referencia/seats.jpg)

[Banco dianteiro e console](images/gol-referencia/door-1080.jpg) · [Assento traseiro e junção do teto](images/gol-referencia/rear.jpg)

## Verificação

- `python3 tools/wave.py build` gerou os GLBs do Gol e do pátio. A visibilidade sob o carro foi recalculada com [a receita do pátio](../../assets/yard/README.md#visibilidade-do-céu-sob-o-carro). `python3 tools/wave.py test` passou nos cinco testes. `sha256sum -c assets/gol/inputs.sha256` confirmou as 90 entradas.
- O GLB passou pelo glTF Validator sem erros ou avisos. A contagem passou de 628.847 para 646.254 triângulos com as quatro rodas. A verificação de índices, normais e orientação não encontrou triângulos degenerados nem faces invertidas em relação às normais médias.
- Repeti a [medição das portas](GOL_PORTAS.md) para as superfícies do painel e dos novos forros. Na grade de 1 mm, com Y de 260 a 435 mm e Z de −520 a −309 mm no espaço de Body, a primeira integração sobrepunha até 1,27 mm. Depois do ajuste, a folga mínima foi de 2,98 mm em ambos os lados, em 37.267 amostras à esquerda e 37.265 à direita. O ensaio cobre essa região com as portas fechadas.
- Uma cópia instrumentada de Yard registrou o terceiro quadro de cada pose com amostragem alta na Intel HD Graphics 4400, Mesa 25.0.7. O driver HasVK avisou que o suporte Vulkan é incompleto. Os parâmetros e os quadros brutos desta sessão estão em `artifacts/forma2/finalviews` e `artifacts/forma2/release/`. O esterço usa 0,24 rad nas rodas e velocidade indicada de 68,4 km/h.

A comparação usa poses estáticas. Os reflexos dependem do céu e da cobertura do pátio. Ainda há diferença de brilho na união dos raios com o aro, e o jogo não mostra as mãos do motorista nem projeta o facho no piso. O custo em movimento e o Windows continuam sem verificação nesta revisão.
