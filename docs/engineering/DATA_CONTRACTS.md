# Contratos de dados e compatibilidade

## Objetivo e status

JSON é o formato de autoria e intercâmbio inicial. Os arquivos em [schemas](../../schemas/README.md) são JSON Schema Draft 2020-12 e já permitem verificar a estrutura dos [exemplos](../../examples/README.md). O loader C++ do pátio aceita o subconjunto de cenário que esse veículo executa (drive/ré/hold, aceleração, freio de serviço, freio de mão traseiro de 0 a 1, volante e reset). Ele identifica os campos inválidos e rejeita marcha neutra. As demais famílias de loaders permanecem planejadas. `nlohmann/json` faz parse/manipulação de JSON; ele não valida automaticamente estes schemas.

A validação completa de autoria usa Python/jsonschema. O runtime terá loaders tipados que checam os campos e invariantes necessários ao formato aceito. Casos válidos/inválidos compartilhados testam concordância entre os dois caminhos. Não implementar um interpretador genérico de JSON Schema no Wave. Se depois for necessário um validador C++ de schema, ele exige compatibilidade comprovada com Draft 2020-12 e uma decisão de dependência.

Fonte do padrão: [JSON Schema 2020-12](https://json-schema.org/draft/2020-12). Os schemas Wave são decisões do projeto; a aprovação pelo validador não prova que o carro foi simulado ou que um asset exista.

## Arquivos de contrato

| Schema | Responsabilidade | Exemplo |
| --- | --- | --- |
| `common` | IDs, hashes, vetores, quaternion, pose, ações e identidade de build | Reutilizado pelos demais |
| `vehicle` | Chassi, massa/COM, motor, câmbio, rodas e curvas de aderência | [veículo](../../examples/vehicle.example.json) |
| `map` | Piso/colisores, superfícies, spawns e rota | [mapa](../../examples/map.example.json) |
| `scenario` | Referências, duração, frequência, seed e ações | [cenário](../../examples/scenario.example.json) |
| `replay` | Identidade da simulação, estado inicial, ações expandidas e checkpoints | [replay](../../examples/replay.example.json) |
| `telemetry` | Uma amostra física por `state_tick` | [telemetria](../../examples/telemetry.example.json) |
| `asset-manifest` | IDs, caminhos, hashes, dependências e proveniência | [manifesto](../../examples/asset-manifest.example.json) |
| `settings` | Opções de apresentação, áudio e controles | [configurações](../../examples/settings.example.json) |
| `capture` | Identificação do frame, câmera, render e layout bruto | [captura](../../examples/capture.example.json) |

O catálogo de dependências e o registro de comandos têm `schema_version` próprio e checks documentais. O lockfile final será produzido após o build real e poderá receber schema quando o conteúdo de integração estiver fixado.

## Perfil v1: escopo intencional

Os schemas entregues representam a fundação da primeira fixture: quatro rodas, tração dianteira, câmbio automático e colisores em caixa. Isso limita deliberadamente os primeiros casos. Malha estática de rua, compound convex, barras estabilizadoras, perfis avançados de diferencial e hardpoints completos exigem extensão **antes** de serem usados em produção. Não espalhar campos extras sem atualizar o contrato.

As informações que não cabem na versão atual ficam numa tarefa de extensão, não em propriedades ignoradas. `additionalProperties: false` detecta erros de digitação e configuração antiga. Ao evoluir, atualizar schema, loader, exemplos, testes e migração juntos. Isso evita que “campos opcionais” se tornem uma segunda especificação invisível.

## Regras gerais

- UTF-8, newline final, números finitos, sem comentários JSON e sem chaves duplicadas.
- Cada documento tem `$schema`, `schema_version` e `example_only`.
- Os `$id` usam `https://wave.invalid/…` como identificadores locais, não como serviço ou endereço para download. Os validadores resolvem schemas no próprio repositório, sem rede.
- `example_only: true` indica fixture/documentação. Não promover isso a conteúdo de release sem substituir placeholders, validar origem e recalcular hashes.
- IDs seguem `^[a-z][a-z0-9_.-]*$` e são únicos no escopo declarado. Tabelas relacionam IDs, nunca índices incidentais.
- Caminhos de pacotes são relativos, usam `/`, não contêm `..`, drive ou barras invertidas. O runtime resolve abaixo da raiz autorizada e verifica o destino normalizado.
- Hashes SHA-256 são hexadecimal minúsculo de 64 caracteres. Hash de arquivo significa bytes exatos, não conteúdo JSON reformatado.
- Quaternion serializado `[x,y,z,w]` deve ter norma 1 com tolerância declarada; zero é inválido. O exemplo/validador usa tolerância absoluta de `1e-6` para a norma.
- SI por padrão. Campos de parâmetros têm unidade no nome. Torque real da curva de autoria é convertido pelo adapter para o formato normalizado que o controller exigir.

Chaves duplicadas devem falhar antes da validação de schema; caso contrário, um parser pode ignorar silenciosamente um dos valores. A opção de objeto JSON do C++ deve preservar/checar essa condição no parser ou callback, não depois de perder a informação.

## Veículo e mapa: invariantes semânticas

A validação de schema verifica tipos/faixas. O loader também precisa verificar:

1. Quatro rodas com IDs e papéis únicos, uma de cada posição.
2. Curso mínimo de suspensão menor ou igual ao máximo; massa, dimensões e raios positivos.
3. RPM da curva estritamente crescente, `idle_rpm < max_rpm`, domínio compatível com limites do motor.
4. Curvas de slip estritamente ordenadas; unidade angular convertida uma única vez para a API Jolt.
5. Rodas do diferencial existem, são distintas e correspondem ao eixo declarado.
6. Cada colisor usa superfície existente; cada spawn possui pose válida.
7. As referências de visual/colisão/hardpoints existem no manifesto efetivo, quando o asset for parte da execução.

O schema não garante que inércia e frequência de mola tenham comportamento desejável; esse é trabalho de simulação. O validador documental verifica as invariantes que pode resolver nos exemplos. Ele não verifica arquivos GLB ausentes, estabilidade física ou limite de frenagem.

## Cenários, tick e ações

`S[0]` é o estado inicial. `actions[tick=k]` avança `S[k]` para `S[k+1]`. Telemetria, captura e checkpoints usam `state_tick`, o número de avanços concluídos. Para duração N, os inputs são 0…N−1 e estados observáveis 0…N.

Cenários usam keyframes estritamente crescentes, primeiro em tick 0 e último menor que `duration_ticks`. Throttle/brake/steering/handbrake persistem até o próximo keyframe. `reset_vehicle` e requisição discreta de marcha são pulsos no tick do keyframe; ao expandir, neutralizá-los nos ticks seguintes (`reset_vehicle=false`, `gear_request=hold`). Um replay v1 contém uma ação explícita em cada tick, sem lacunas/duplicatas.

Os exemplos identificam um perfil de simulação e de asserções fictícios. Esses perfis ainda não existem como código. A primeira implementação deve criar perfis reais, definir RNG e algoritmo de distribuição de forma estável quando houver aleatoriedade e registrar tudo na identidade de simulação.

## Replay e estado

O replay v1 referencia um cenário inicial imutável e seu hash de estado, junto com identidade de build/config/assets. Ele não contém ainda um formato genérico completo de checkpoint reidratável. Retomar do meio de uma sessão exige um contrato adicional para estado de gameplay/controlador/RNG e compatibilidade do estado Jolt. A primeira implementação pode reiniciar do cenário e reproduzir desde o tick 0.

No replay v1, configuração física é imutável durante a sessão; ajustes de tuning geram novo cenário/perfil e iniciam nova gravação. Resets são ações explícitas já previstas. Checkpoints deste schema armazenam hashes para detectar divergências, não o conteúdo necessário para restaurar a simulação. Não chamar `StateRecorder` de “save completo do jogo”. O comparador deve conseguir apontar primeiro campo/tick divergente usando a serialização autoritativa explícita.

`source_commit` mais `dirty` não identifica sozinho uma build local: com `dirty=true`, `diff_sha256` precisa estar presente e identificar o diff efetivo. `simulation_build_id` inclui os pins, flags e serialização escolhida. Um replay de outra identidade falha por padrão. O conteúdo original não deve ser regravado para caber num replay incompatível.

## Telemetria e relatórios

Cada linha JSONL de telemetria segue o schema `telemetry`; CSV é uma projeção dos mesmos campos com cabeçalhos/unidades. `simulation_time_s` deriva de `state_tick / physics_hz`, não do relógio de parede. A frequência está no manifesto da execução. `last_input_tick` e `actions_applied` são nulos em `state_tick=0`; nos estados seguintes, identificam a ação aplicada em `state_tick-1`. Campo indisponível, como slip não exposto, é `null` e recebe nota de capacidade; zero significaria medição real.

Um relatório agregado segue o contrato de [observabilidade](OBSERVABILITY.md), incluindo identidade, comandos, ambiente, status, métricas e caminhos de evidência. A primeira implementação poderá estabilizar um schema específico de relatório quando houver consumidores. Não inventar métricas para preencher uma tabela.

## Captura e cor

O metadata identifica cenário/câmera/estado, dimensão, backend, preset, exposição, pós-processamento, warmup e ambiente (SO/CPU/GPU/driver/Filament). `presentation_mode=authoritative_state` indica captura exata do estado, sem interpolação entre estados; capturas interativas interpoladas exigirão extensão desse perfil. O perfil inicial é RGBA8/uint8 já em sRGB, com stride de no mínimo `width*4`, origem explícita e alpha opaco (`A=255`) no perfil v1. Capturas com alpha transparente/premultiplicado exigirão outro perfil com tratamento definido. A conversão para PNG deve conferir `row_stride_bytes*height` bytes, remover padding e corrigir origem. Buffer linear/HDR não é esse formato; requer outro contrato e conversão apropriada. A captura se liga inequivocamente ao manifesto da run por `run_id`, caminho e hash. `frame_index` identifica a apresentação; `capture_status=complete` exige hashes do bruto, PNG e manifesto. Exemplos usam `not_run` e hashes nulos; arquivos reais devem ter hashes calculados depois de concluir readback/encoding.

## Assets e hashes

O manifesto referencia source URI, caminho preparado, bytes, SHA-256, dependências, gerador e licença. As referências `generated:` dos exemplos são rótulos sintéticos e não arquivos existentes. Hashes compostos incluem receitas, fontes, opções e versões. Não usar timestamp como única invalidação de cache. Detectar ciclos nas dependências e IDs duplicados.

## Presets e aproximação de espelho

`settings.graphics.mirror_quality=environment` significa uma aproximação visual de ambiente, identificada ao jogador/preset. Ela não satisfaz o gate de retrovisor funcional, que precisa mostrar a cena atrás do carro. `low` e `high` terão resolução/frequência explicitamente definidas após a prova M2; não inventar budgets já homologados.

## Evolução e compatibilidade

Formato novo incrementa versão quando uma mudança rompe leitura/semântica. O leitor recusa versões desconhecidas com erro acionável. Conversões têm fonte/destino explícitos, escrevem cópia e são verificadas. Não migrar automaticamente replays físicos para uma nova dinâmica e declarar equivalência. Settings podem migrar com defaults definidos; preservar a versão anterior para recuperação.

Manter schemas pequenos, exemplos reais e documentação de cada campo. Referências de domínio resolvidas por IDs, intervalos e ownership importam mais que um sistema genérico de serialização.
