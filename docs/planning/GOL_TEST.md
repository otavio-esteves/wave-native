# Gol 1000 no Linux · cabine, carroceria e controles

Sessão de 04/12/2026 no pátio de 44 × 72 m. A prancha de estúdio orientou a forma e o acabamento das rodas e das ópticas. As vistas externas em rua orientaram a leitura da pintura e a transparência dos vidros. Para a cabine, a comparação usou a prancha do interior e a imagem de condução em primeira pessoa. As referências estão em `docs/references/primary/`. As capturas do jogo foram feitas com o Gol carregado no Filament.

![Gol no pátio visto pela traseira, do banco do motorista, pela frente e por cima do ombro em direção ao banco traseiro](images/gol-no-patio.jpg)

## Reprodução

A revisão registrada neste relatório abria no banco do motorista. A versão atual abre atrás do Gol e usa C para entrar na cabine. [Teste de perseguição](PERSEGUICAO.md)

Para executar o pátio a partir da raiz, com o preset Linux configurado, use os comandos abaixo.

```sh
python3 tools/wave.py build
python3 tools/wave.py test --suite sim
python3 tools/wave.py play
```

A sessão gráfica usou Debian 13.8 x86-64, XWayland, SDL 3.2.10, Filament 1.56.0 e Vulkan na Radeon R7 M260 com RADV Mesa 25.0.7. As capturas da janela têm 1376 × 768 px. A simulação avançou a 120 Hz. Os arquivos PNG de inspeção e o registro dos hashes do build e das capturas (`sessao.json`) ficam em `artifacts/gol-linux/`.

## Verificações

| Ensaio | Resultado |
| --- | --- |
| Frente, ré e freio | Na janela real, ↑ acelerou o Gol. Manter ↓ freou e fez o carro recuar. Manter W em seguida freou e voltou a acelerar para a frente. R reposicionou o carro a 0 km/h. O histórico da barra de título está em `artifacts/gol-linux/controles.tsv`. |
| Freio de mão | O Gol estava a 32,1 km/h no início da comparação. As duas manobras usaram o mesmo esterço. Após cerca de meio segundo, a orientação em relação à saída chegou a 35,8° com as rodas soltas e 52,1° com o freio de mão. Com o freio de mão, as duas rodas traseiras travaram e as dianteiras continuaram girando. |
| Cabine | O volante acompanha o esterço e a agulha acompanha o módulo da velocidade. O olhar por cima do ombro revela o banco traseiro, os fechos e o desembaçador. O zoom permite ler a escala do velocímetro e inspecionar o acabamento dos bancos. |
| Retrovisor interno | Três placas coloridas, distribuídas de forma assimétrica 9 m atrás do Gol, aparecem no retrovisor. Deslocar o carro lateralmente em 0,5 m alterou a posição das placas em 34–41 px na imagem de diagnóstico de 1024 × 640 px. A cena de condução usa o mesmo espelho. |
| Exterior | A órbita permite inspecionar carroceria, inscrições, rodas e luzes. A pintura e os vidros respondem ao céu do pátio. Pelo vidro traseiro é possível distinguir os bancos. A sombra do carro e a dos pneus acompanham a manobra. |
| Acabamento | O disco de aço apresenta nove aberturas estampadas. As palhetas têm braços escuros. Mesmo com os faróis apagados, o refletor prateado pode ser distinguido do pisca âmbar. A faixa de poeira das soleiras reduz o brilho na parte baixa das portas. A comparação com a superfície limpa está em `artifacts/gol-linux/pintura-ab.png`. |
| Simulação | Os três testes CTest passaram tanto em `linux-yard` como em `linux-headless`. O cenário `scenario.yard.braking` terminou no tick 720, em z = 8,945 m, com velocidade longitudinal abaixo de 0,001 m/s. |
| Arte e dados | O glTF Validator 2.0.0-dev.3.10 retornou zero erros e zero avisos para o Gol e o pátio. A reconstrução do Gol em um projeto temporário limpo reproduziu os 25.446.176 bytes publicados. Os schemas aceitaram o manifesto e o cenário usados pelo jogo. |

A comparação de direção e o teste dos dois eixos estão em [drive_test.cpp](../../tests/sim/drive_test.cpp). Após o build, `build/linux-yard/wave_sim_tests` imprime os dois ângulos em graus. O [manifesto do modelo](../../assets/gol/manifest.json) identifica o GLB por SHA-256. A [receita de arte](../../assets/gol/README.md) registra as revisões de origem e a regeneração.

## Alcance visual

O aceite exercitado cobre o Gol fechado, por dentro e por fora, em um pátio seco. O espelho central mostra o pátio em tempo real. Os espelhos laterais refletem o ambiente pré-calculado. A prancha de chuva inclui gotas acumuladas, varredura do para-brisa e spray dos pneus, condições que o pátio atual ainda não simula. A equivalência visual em outras condições de luz, o desempenho em Android e a execução em Windows seguem em aberto.
