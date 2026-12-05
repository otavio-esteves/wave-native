# Teste local do Gol no pátio

Execução em 04/12/2026 no Debian 13.8 x86-64, kernel 6.12.118+deb13-amd64. Build Release com Clang 18.1.8, CMake 3.31.6, Ninja 1.12.1 e Python 3.13.5. A janela abriu em XWayland na sessão Wayland. O log do Filament identificou Vulkan na AMD Radeon R7 M260, driver RADV Mesa 25.0.7. A árvore de trabalho recebida não tinha metadados Git.

## Reprodução

Na raiz do projeto:

```sh
python3 tools/wave.py doctor
python3 tools/wave.py configure
python3 tools/wave.py build
python3 tools/wave.py test --suite sim
python3 tools/wave.py simulate --ticks 720
python3 tools/wave.py play
```

O modelo, os requisitos e os controles estão no [README](../../README.md). A primeira configuração pode acessar a rede. Nesta máquina, ferramentas Debian foram extraídas em `deps/sdk/linux-tools` e o SDK Filament em `deps/sdk/filament`. O wrapper também encontra ferramentas instaladas no sistema. O SDK e as razões da versão escolhida estão na [ADR 0006](../adr/0006-linux-yard.md).

## Resultados

| Verificação | Resultado observado |
| --- | --- |
| Build gráfico e CPU | Os presets `linux-yard` e `linux-headless` configuraram e compilaram. O segundo produz o simulador sem janela. |
| Condução e colisões | Na suíte `sim`, o Gol assentou sobre os pneus, acelerou em −Z, freou, deu ré, fez uma curva à direita e parou contra a mureta. Os casos passaram a 60 e 120 Hz. Dois mundos no mesmo build produziram poses idênticas de carroceria e rodas por 600 ticks a 120 Hz. |
| Cenário | `data/scenarios/yard.json` terminou no tick 720 a 120 Hz com z ≈ 8,945 m, partindo de z = 17 m. A velocidade longitudinal final foi cerca de 0,00001 m/s. A suíte verifica também duplicata de campo inválida, duração de um pulso de reset e persistência da marcha. |
| Isolamento | `ldd build/linux-headless/wave_cli` listou as bibliotecas do sistema libc, libm, libstdc++ e libgcc_s. Dois processos podem rodar o cenário sem display. |
| Janela e controles | Eventos de teclado enviados à janela via X11 produziram movimento e curva com W e D. A barra de título mostrou 25 km/h em D, 0 após frear, 15 km/h com a ré selecionada e 0 em D após R. O redimensionamento de 1024 × 640 para 800 × 500 recriou a swapchain e Esc encerrou o processo com saída 0. |
| Ausência de recurso | Uma cópia isolada do executável sem o pátio retornou código 1 com o caminho de `assets/yard.glb` no erro. |
| Modelo e dados | O relatório do modelo registra zero erros/avisos do glTF Validator. Os schemas do cenário e do manifesto aceitaram os arquivos locais. [Registro do Gol](../../assets/gol/README.md) |
| Documentação | O validador passou com `--schemas` usando jsonschema 4.26.0. |

As imagens de inspeção local ficam em `artifacts/yard-linux/patio.png` e `artifacts/yard-linux/dirigindo.png`. São capturas da janela via X11. A suíte de capturas reproduzíveis pelo renderer continua planejada. O cenário de frenagem pode ser registrado com `simulate --ticks 720 --output DIRETORIO_NOVO`.

A sessão permite avaliar a sensação de direção. A aprovação pelo jogador, um benchmark de desempenho, execução em Windows e execução em Android seguem pendentes.
