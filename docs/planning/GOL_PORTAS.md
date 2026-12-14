# Gol 1000 · Encaixe das portas com o painel

**13 de dezembro de 2026 · Linux · Radeon R7 M260 · Filament Vulkan · 1920 × 1080**

[Motorista](images/gol-portas/left.jpg) · [Passageiro](images/gol-portas/right.jpg) · [Vista central de inspeção](images/gol-portas/whole.jpg) · [Ao volante](images/gol-portas/driver.jpg) · [Frente](images/gol-portas/redoff.jpg) · [Perfil](images/gol-portas/port.jpg) · [Traseira](images/gol-portas/low.jpg)

## Onde a porta atravessava o painel

Na [referência 12](../references/primary/Pasted%20image%20%2812%29.png), o forro segue a canaleta do vidro até a base do retrovisor. Na [vista de frente da cabine](../references/primary/Pasted%20image%20%282%29.png), o painel termina junto a esse forro, com uma junta estreita nos dois lados.

No [modelo anterior](GOL_REVISAO.md), uma aba plana atravessava a parte arredondada do forro. O painel também avançava até 11,75 mm para dentro dele. Na primeira linha abaixo, observe o canto junto à saída de ar do motorista. Na segunda, veja a faixa que saía por cima da maçaneta do passageiro.

![Cantos do motorista e do passageiro e perfil da porta esquerda](images/gol-portas/encaixe.jpg)

Refiz o perfil superior de ambos os forros, assentei a aba sob a vedação do vidro e recuei os cantos do painel, incluindo difusores e interruptores. A segunda passagem corrigiu a altura da canaleta e do pino da trava. A moldura triangular do espelho, o pé do quebra-vento e o acabamento junto aos pés fecham as extremidades. As últimas capturas revelaram uma sombra antiga em volta da maçaneta e uma grade saliente. Corrigi a sombra e inclinei a grade para seguir o bolso inferior.

### Medição com as portas fechadas

| Lado | Amostras com sobreposição antes | Depois | Menor folga depois | Mediana depois |
| --- | ---: | ---: | ---: | ---: |
| Motorista | 6.654 de 37.312 | 0 de 37.267 | 2,70 mm | 6,45 mm |
| Passageiro | 6.653 de 37.312 | 0 de 37.265 | 2,70 mm | 6,45 mm |

![Mapa do contato em vermelho e das folgas em verde e azul](images/gol-portas/folgas.png)

A grade tem passo de 1 mm e ocupa Y de 260 a 435 e Z de −520 a −309 mm no espaço local de `Body`. Em cada ponto, um raio parte do centro em direção à porta e outro parte de |X| = 800 mm em direção ao painel. A folga é a diferença entre os módulos das coordenadas X dos primeiros contatos com o forro (acessores de posição 100 e 560) e a pele do painel (417). Entram no cálculo os pares com |X| do painel acima de 650 mm e |X| do forro abaixo de 760 mm. O recuo dos cantos muda a quantidade de pares. A faixa superior entre Y = 385 e 431 mm tem mediana de 3,26 mm nos dois lados. As curvas inferiores se afastam mais. O teste cobre essas superfícies e essa região em repouso.

## Conjunto da cabine

A primeira linha usa uma câmera de inspeção entre os bancos para conferir a simetria. Só nessa vista o ensaio desloca o olho para (334, 22, 113) mm em relação a `DriverEye`. A câmera de jogo continua na posição da revisão anterior.

![Conjunto do painel, instrumentos e porta em luz lateral](images/gol-portas/cabine.jpg)

A moldura dos instrumentos fica sob a cobertura do painel. A revisão também ajusta os raios do volante, os comandos de ventilação e rádio, a tampa do porta-luvas, os aros das manivelas e o contorno contínuo do puxador. Os bancos receberam novos contornos, tecido central mais largo, suportes dos encostos de cabeça e trilhos. As peças das portas e os botões novos são detalhes fixos.

[Volante em curva](images/gol-portas/turn.jpg) · [Porta do passageiro](images/gol-portas/door.jpg) · [Bancos](images/gol-portas/seats.jpg)

![Banco traseiro, tecido, console e tapetes](images/gol-portas/bancos.jpg)

## Dianteira e lateral

As referências [4](../references/primary/Pasted%20image%20%284%29.png) e [6](../references/primary/Pasted%20image%20%286%29.png) mostram uma linha de luz na dobra da porta e uma mudança de inclinação ao redor das rodas. Ajustei as normais nessas áreas e a resposta do verniz. O rebaixo da maçaneta ficou mais profundo e o friso acompanha as juntas da porta. A soleira ganhou uma dobra inferior.

![Faróis apagados e acesos e vista traseira em três quartos](images/gol-portas/externa.jpg)

Na frente, a grade recebeu suportes, o para-choque ganhou volume nas pontas e a placa ficou mais recuada. Os refletores apagados apresentam menos brilho no centro. Os reflexos ainda variam bastante com o ângulo do capô e do vidro. A luz e os objetos refletidos no pátio diferem das cenas urbanas.

[Faróis acesos](images/gol-portas/front.jpg) · [Traseira direita](images/gol-portas/back.jpg)

![Perfil, faróis apagados e reflexo sob a cobertura](images/gol-portas/perfil.jpg)

## Verificação

Os pares usam o mesmo enquadramento, posição, luz e qualidade de cada lado. A coluna esquerda usa o GLB anterior (`c7076012`). A direita usa o GLB do build (`1c35634b`). A inspeção estática usou qualidade alta, no segundo ou terceiro quadro por pose, com Mesa 25.0.7. As capturas receberam corte, redução, legendas e compressão JPEG. Os programas locais de inspeção e os dados brutos ficam em `artifacts/gol-fit/`.

- `python3 tools/wave.py build` gerou um GLB idêntico ao da inspeção. O arquivo passou de 46.421.420 para 47.684.896 bytes e de 579.607 para 616.827 triângulos. O mapa de visibilidade sob o carro foi recalculado com `tools/assets/bake_ground_visibility.py`.
- O glTF Validator da Khronos registrou zero erros e zero avisos na fonte e no GLB. A checagem geométrica separada ainda encontrou 26 faces com normal média oposta à orientação dos vértices, antes 45, e os mesmos 17 triângulos com produto vetorial de módulo abaixo de 10⁻¹⁰ m².
- `sha256sum -c assets/gol/inputs.sha256` conferiu 89 entradas. Os cinco testes de `python3 tools/wave.py test` passaram.

### Em movimento

![Perseguição durante a curva e painel na aceleração](images/gol-portas/manobra.jpg)

O ensaio local conduz o carro com dois passos de física a 120 Hz por quadro, por 180 quadros. Acelera até o quadro 144, vira entre os quadros 87 e 135 e freia a partir do 155. As posições e velocidades coincidiram nas duas versões nos quadros 75, 121 e 169, à precisão de três casas decimais do registro. As velocidades foram 3,588, 4,872 e 3,512 m/s. A tabela usa a mediana do tempo de GPU em 133 quadros por vista, do 32 ao 179, excluindo os três quadros lidos e dois vizinhos de cada lado. A saída é adaptativa em 1080p.

A primeira série da Radeon deu 14,09 e 20,73 ms no modelo anterior e 43,02 e 58,14 ms no novo, em perseguição e cabine respectivamente. A frequência da placa na primeira execução ficou sem registro e houve demora ao retomar do estado de suspensão. Para conferir o custo do modelo, repeti a manobra alternando os dois GLBs por câmera, usando o mesmo binário e o mesmo pátio já atualizado.

| GPU e vista | Antes | Depois |
| --- | ---: | ---: |
| Intel HD 4400, perseguição | 122,61 ms | 125,30 ms |
| Intel HD 4400, cabine | 169,22 ms | 177,70 ms |
| Radeon R7 M260, perseguição | 42,09 ms | 43,02 ms |
| Radeon R7 M260, cabine | 56,21 ms | 58,10 ms |

Na repetição, todas as leituras disponíveis de frequência do núcleo da Radeon indicaram 300 MHz. A amostragem foi esparsa. A diferença de 1,89 ms na cabine dessa GPU é específica dessa série curta. A resolução interna varia com a carga. O driver Intel HasVK avisa que o suporte Vulkan é incompleto. Faltam uma sessão longa e verificação no Windows.
