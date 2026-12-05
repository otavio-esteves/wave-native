# Linha de comando e automação

## Estado real

O [registro de comandos](../commands.json) é a fonte de estado. O wrapper oferece `doctor`, `configure`, `build`, `test`, `play` e `simulate` para o pátio. `test` executa todos os testes. Use `--suite sim` para selecionar os de simulação, `--suite presentation` para o posicionamento da câmera ou `--suite assets` para a preparação do Gol no preset gráfico. O preset padrão é `linux-yard`. A variante `linux-headless` permite compilar e testar em CPU. A tabela adiante inclui opções e comandos para fases futuras. Consulte `python3 tools/wave.py COMANDO --help` para a interface disponível.

O comando `play` abre na resolução do monitor. A opção `--windowed` inicia em janela, e F11 alterna os modos durante a condução.

O wrapper Python será a interface comum de desenvolvimento. Ele chama CMake, ferramentas de assets e os executáveis certos sem esconder logs e códigos de saída. O jogo distribuído será `wave_app`; simulações usam `wave_cli`. Python não integra o runtime instalado.

## Regras transversais

- `--help` e `--version` não inicializam GPU, áudio ou downloads.
- Argumento desconhecido, arquivo inválido, modo indisponível ou feature não compilada falha explicitamente.
- O wrapper resolve a raiz pelo próprio arquivo, usa subprocessos com argumentos separados e funciona com caminhos contendo espaços.
- Um comando só faz downloads quando for explicitamente de preparação/configuração; `play`, `simulate`, `capture` e o jogo instalado não baixam dependências.
- Logs humanos vão para stderr; `--format json` produz somente um objeto JSON final em stdout. JSONL só é usado quando esse formato for solicitado.
- Uma execução longa publica progresso e pode ser interrompida. Resultado cancelado não é `passed`.
- Saídas usam `--output`; diretório existente com resultado final causa erro, salvo `--overwrite` explícito. Promover resultados atomicamente após sucesso; preservar relatório parcial de falha em nome distinto.
- `--dry-run` só existe onde tiver implementação real e informa o plano sem apresentá-lo como execução.
- Dados com `example_only: true` são aceitos somente em contexto de fixture/teste identificado; o pacote de distribuição deve rejeitá-los no conteúdo de produto.

## Interface proposta por comando

| Comando | Contrato e efeito | Marco |
| --- | --- | --- |
| `doctor` | Diagnostica SO, toolchain, pins, assets e capacidades; sem instalar automaticamente | M0 |
| `configure --preset NAME` | Prepara configuração CMake e SDKs fixados, se autorizado pelo modo de preparação | M0 |
| `build --preset NAME [--target NAME]` | Compila o target/artefato especificado; propaga falha | M0 |
| `test --suite NAME [--preset NAME]` | Executa checks reais e agrega relatório; suite desconhecida falha | M0/M1 |
| `play [--scenario PATH] [--preset medium]` | Inicia a aplicação interativa com dados validados | M0/M1 |
| `simulate --scenario PATH --ticks N --output DIR` | Executa `wave_cli`, sem apresentação, por N ticks exatos | M0/M1 |
| `replay --input PATH --output DIR` | Valida identidade e reproduz inputs; relata primeiro desvio | M1 |
| `inspect --input PATH --format json` | Inspeciona um snapshot/replay/manifest offline; não implica controle remoto | M1 |
| `capture --scenario PATH --camera ID --state-tick N --output DIR` | Executa renderer, captura estado solicitado e gera PNG + metadata | M2 |
| `cook --manifest PATH --output DIR` | Prepara assets offline e publica manifesto com hashes | M2 |
| `benchmark --scenario PATH --preset medium --resolution WxH --output DIR` | Faz warmup/repetições controladas e gera relatório de frametime | M4 |
| `package --platform NAME --output DIR` | Monta pacote a partir de builds/contents verificados | M4 |

O primeiro `test` poderá executar apenas CPU; registrar suites disponíveis. Não criar uma implementação vazia que imprime sucesso para todos os nomes previstos.

## Exemplo de sequência após implementação

**Exemplo de evolução da CLI.** Para os comandos e o cenário disponíveis hoje, veja o [README](../../README.md).

```sh
python3 tools/wave.py doctor
python3 tools/wave.py configure --preset linux-clang-debug
python3 tools/wave.py build --preset linux-clang-debug
python3 tools/wave.py test --suite sim --preset linux-clang-debug
python3 tools/wave.py simulate --scenario data/scenarios/braking.json --ticks 1200 --output artifacts/braking-001
python3 tools/wave.py capture --scenario data/scenarios/cockpit.json --camera cockpit --state-tick 600 --output artifacts/cockpit-001
```

O registry mantém o comando base; a implementação de `--help` e este documento definem opções. As mesmas opções não podem ter significados diferentes no wrapper e no binário.

## Tempo, cenário e replay

`--ticks N` executa exatamente N transições físicas. `state_tick=0` é o estado inicial; ação `tick=0` produz `state_tick=1`. A captura `--state-tick 600` representa o estado depois de 600 avanços. Um modo em segundos, se adicionado, deve converter para ticks com regra explícita e mostrar o número efetivo.

Um cenário usa keyframes de **ações completas**: o estado persiste até o próximo keyframe. Ações discretas como reset e mudança explícita de marcha são pulsos, aplicados apenas no tick do keyframe. Ao expandir para replay, gerar um registro de ação por tick, zerando pulsos nos ticks seguintes. A ação contínua `gear_request=hold` preserva a seleção anterior; não alternar drive/reverse em cada repetição. O loader e o expansor precisam de casos para essa distinção.

Se `--ticks` ou outro parâmetro sobrescrever o cenário, produzir configuração efetiva e novo hash no relatório. Não comparar runs com overrides diferentes como se fossem idênticos. O modo de teste não aceita descarte de tick nem troca silenciosa de frequência.

Replay, por padrão, exige versão, build de simulação, perfil, estado inicial e conteúdo compatíveis. Uma futura opção exploratória para mismatch deve marcar o resultado como incompatível para validação. `inspect` é leitura offline; nenhum socket de controle, servidor HTTP ou acesso a memória de processo integra o escopo inicial.

## Capturas

`capture` requer capacidade gráfica real, embora possa usar renderização offscreen validada. Headless de simulação não produz imagem. O renderer entrega RGBA8 com stride, origem e espaço de cor documentados; Python/Pillow remove padding, corrige orientação quando necessário e codifica PNG. No perfil v1, a imagem final é opaca e todos os valores de alpha são 255; capturas com transparência precisam de um contrato próprio. Não aplicar uma segunda conversão sRGB ou tone mapping.

O comando valida número de bytes, aguarda readback assíncrono e grava metadata. Warmup temporal não altera secretamente o tick solicitado: avançar simulação até o estado, congelá-lo e renderizar o número definido de frames para estabilização, ou registrar outro método explícito. Identificar câmera por ID estável e resolver o alias humano `cockpit` para `camera.cockpit` no relatório.

## Códigos de saída propostos

| Código | Significado |
| --- | --- |
| 0 | Operação concluída; critérios solicitados atendidos |
| 1 | Erro de runtime ou falha de teste |
| 2 | Argumentos/dados inválidos |
| 3 | Dependência, asset ou capacidade necessária indisponível |
| 4 | Formato/build/conteúdo incompatível |
| 5 | Operação cancelada, com resultado parcial quando disponível |

O wrapper pode preservar códigos nativos adicionais de compiler/subprocesso no relatório, mas os mapeia para um status público documentado. `blocked` e `not_run` não produzem sucesso quando um gate obrigatório foi solicitado. Sinais do SO têm tratamento próprio e não devem ser fingidos como conclusão normal.

## Formato de erro

Exemplo **sintético**, não saída coletada:

```json
{
  "status": "failed",
  "error_code": "INVALID_VEHICLE_DATA",
  "path": "data/vehicles/hatch.json",
  "field": "/wheels/0/radius_m",
  "message": "Expected a positive radius in meters."
}
```

## Contrato de conclusão

O comando imprime status, identificação da run, arquivos gerados e escopo verificado. Relatórios usam `passed`, `failed`, `blocked`, `not_run` ou `not_applicable`; capacidades usam `planned`, `implemented`, `verified` ou `blocked`. São dois eixos diferentes. Veja [observabilidade](OBSERVABILITY.md), [contratos](DATA_CONTRACTS.md) e [testes](TESTING.md).
