# Build, ambiente e integração contínua

## 1. O que existe neste pacote

O pátio do Gol possui dois presets Linux, `linux-yard` e `linux-headless`. Consulte as instruções de build e execução no [README](../../README.md) e as versões locais na [decisão do pátio](../adr/0006-linux-yard.md). As tabelas abaixo descrevem também as próximas etapas do marco M0.

Os comandos disponíveis para verificar a documentação são:

```bash
python3 tools/docs/validate_docs.py
python3 tools/docs/validate_docs.py --schemas
```

A verificação com schemas requer `jsonschema==4.26.0` no ambiente Python. Instalar ferramentas num ambiente virtual do projeto, sem alterar a instalação global. O relatório de validação deve distinguir links/estrutura de documentação, schemas e testes do runtime; passar no primeiro não demonstra os demais.

## 2. Ambiente escolhido

| Componente | Linux x64 | Windows x64 |
|---|---|---|
| Compilador | Clang/LLVM 18, patch fixado no M0 | MSVC VS2022, toolset fixado no M0 |
| Build | CMake ≥ 3.28 + Ninja ≥ 1.10 | CMake ≥ 3.28 + Ninja, ambiente MSVC x64 |
| Ferramentas | Python 3.12+ | Python 3.12+ |
| Janela inicial | X11; XWayland identificado no relatório | Win32 |
| Backend gráfico candidato | Vulkan | Vulkan |
| Sanitizer inicial | AddressSanitizer + UndefinedBehaviorSanitizer | Gate específico se adotado posteriormente |

Congelar versão exata do compilador, biblioteca padrão, linker, CMake, Ninja, Python e SDK após construir os candidatos. Não declarar que “qualquer Clang 18” ou “qualquer VS2022” produz o mesmo artefato.

O [BUILDING.md do Filament](https://github.com/google/filament/blob/main/BUILDING.md) consultado exige Clang ≥ 17 no Linux e apresenta suporte MSVC no Windows. O pin selecionado pode mudar requisitos. Comparar seus arquivos de build antes de implementar presets. Não usar MSYS2/MinGW como substituição silenciosa do caminho MSVC previsto.

No Linux, instalar dependências de desenvolvimento de janela/driver exigidas pelo preset escolhido e registrar os pacotes usados. Não publicar uma lista `apt` como se servisse para todas as distribuições. Driver gráfico funcional é necessário para verificar apresentação, mas não para a suíte CPU/headless.

## 3. Grafo de targets e fronteira headless

Criar targets coesos e com dependências explícitas. O domínio e a simulação usam apenas as bibliotecas necessárias a dados, matemática e física. O renderer e a plataforma não transitam por headers públicos do núcleo.

| Target proposto | Responsabilidade | Pode exigir janela/GPU? |
|---|---|---|
| Núcleo/simulação Wave | Estado, ticks, veículo, cenário e replay | Não |
| Adapters gráficos/plataforma | SDL3, Filament e recursos visuais | Sim |
| `wave_cli` | Simulação sem janela, telemetria e replay de verificação | Não |
| `wave_app` | Jogo interativo e capturas gráficas | Sim |
| Testes C++ | Catch2 registrados no CTest | Conforme label; CPU separado de GPU |

Os nomes das bibliotecas internas seguem a tabela de [OVERVIEW](../architecture/OVERVIEW.md), incluindo `wave_core`, `wave_data` e `wave_sim`; criar cada target com sua primeira implementação útil. Os executáveis têm os nomes acima. Desativar gráficos deve remover dependências gráficas do link do alvo headless, não apenas evitar abrir uma janela.

Não transformar `wave_cli` num executável que instancia Filament para simular. Capturas pertencem ao caminho gráfico controlado pelo wrapper. O script de desenvolvimento orquestra executáveis; não duplica a implementação da física em Python.

## 4. Dependências e SDK Filament

Resolver os candidatos de [STACK.md](STACK.md) e `deps/catalog.json` para seus commits completos. Usar `FetchContent` para fontes sob controle do projeto, sem branches flutuantes nem busca automática da release mais recente.

Filament é compilado em árvore separada e instalado num prefixo SDK local/cacheado. A aplicação importa targets/artefatos desse SDK pela configuração gerada, sem `add_subdirectory` indiscriminado que espalhe flags globais por todo o projeto. Conferir nomes reais dos targets exportados no pin; não inventá-los a partir de exemplos antigos.

O SDK contém bibliotecas, headers e as ferramentas necessárias, incluindo `matc` e `cmgen` compatíveis. Usar o mesmo compiler/ABI, arquitetura, configuração de runtime C/C++ e opções relevantes no SDK e no jogo. No Windows, misturar `/MD`, `/MDd`, `/MT`, iterators de Debug e bibliotecas incompatíveis é erro de configuração, não problema a esconder com flags de linker.

Samples e dependências SDL2 de exemplo devem ser excluídos quando o pin permitir, preservando ferramentas necessárias. Ler as opções reais antes de desabilitar targets. Compilar `filagui` com sua única cópia ImGui compatível; não trazer uma segunda versão via FetchContent.

Caches usam chave com commit de dependência, compiler/toolset, plataforma, arquitetura, tipo de build e flags relevantes. Um cache de Release não satisfaz automaticamente Debug. Em M0, reconstruir uma vez a partir de ambiente limpo para confirmar que o resultado não depende de arquivos locais invisíveis.

## 5. Presets e comandos propostos

**Todos os comandos desta seção dependem da implementação de M0.** O wrapper deve delegar ao CMake/CTest, preservar códigos de saída e mostrar o comando real. Não pode imprimir sucesso após subprocesso falhar.

Presets previstos:

- `linux-clang-debug`;
- `linux-clang-release`;
- `linux-clang-asan`;
- `windows-msvc-debug`;
- `windows-msvc-release`.

Exemplo Linux proposto:

```bash
python3 tools/wave.py configure --preset linux-clang-debug
python3 tools/wave.py build --preset linux-clang-debug
python3 tools/wave.py test --suite cpu --preset linux-clang-debug
```

No Windows, executar o equivalente com `python` no ambiente de ferramentas nativas x64 do MSVC e o preset `windows-msvc-debug`. Nenhum passo requer abrir um editor visual.

Equivalentes CMake/CTest a disponibilizar, também propostos:

```bash
cmake --preset linux-clang-debug
cmake --build --preset linux-clang-debug
ctest --preset linux-clang-debug --output-on-failure
```

Criar `configurePresets`, `buildPresets` e `testPresets` correspondentes; a existência de um configure preset não cria os outros automaticamente. As árvores de saída são separadas por preset. `CMakeUserPresets.json` guarda preferências locais e não é a fonte oficial de configuração.

O wrapper resolve paths em relação ao repositório, aceita diretórios com espaços e usa subprocessos com lista de argumentos. Detecta ferramenta ausente e aponta o passo correto. Não baixa dependências ou instala pacotes escondido durante `play`.

## 6. Flags, testes e diagnóstico

C++20 é obrigatório, extensões não portáveis ficam isoladas e documentadas. Warnings estritos aplicam-se ao Wave, não indiscriminadamente a dependências. Exportar compile commands quando o gerador permitir para clangd/clang-tidy. Não ligar `fast-math` globalmente.

Fixar opções relevantes Jolt, incluindo SIMD e determinismo, e registrar no relatório. Uma simulação reproduzível no mesmo build é o primeiro contrato; comparar Windows/Linux exige verificação adicional. Não usar um preset de sanitizer como baseline de performance.

Catch2 cobre regras, parser restrito de CLI e invariantes úteis. CTest organiza labels como CPU, headless e GPU; os nomes efetivos são documentados quando implementados. Um job sem GPU executa a suíte CPU/headless e marca a gráfica como não executada, nunca como aprovada por omissão.

Ao depurar build, capturar o primeiro erro relevante e o comando que o produziu. Corrigir causa ou configuração antes de ampliar suppressions. Não desabilitar assertions, sanitizers ou testes para obter uma marca verde sem registrar uma mudança de requisito legítima.

### Abertura do pátio no Linux

Depois de `python3 tools/wave.py build`, o executável `build/linux-yard/wave_app` pode ser aberto diretamente no checkout. Quando o build usa as bibliotecas extraídas em `deps/sdk/linux-tools`, o executável guarda o caminho do SDK para carregar também dependências indiretas como `libsndio.so.7` e `libunwind.so.1`.

Se a janela ficar vazia ao abrir, `timeout 10s vulkaninfo --summary` ajuda a verificar se a inicialização do Vulkan também trava fora do Wave. Em Debian 13.8 com Intel HD 4400 e Radeon R7 M260, a espera ocorreu durante a retomada da Radeon. Nessa combinação, `VK_LOADER_DRIVERS_DISABLE='radeon*' python3 tools/wave.py play` permite testar a abertura pela Intel. [Filtros do loader Vulkan](https://github.com/KhronosGroup/Vulkan-Loader/blob/main/docs/LoaderDriverInterface.md#driver-disable-filtering)

Para usar esse filtro nas próximas aberturas, configure e recompile o build local. O comando `play` e a abertura direta passam a usar o filtro automaticamente.

```bash
cmake --preset linux-yard -DWAVE_VULKAN_DRIVERS_DISABLE='radeon*'
python3 tools/wave.py build
```

Para iniciar pela Radeon quando o driver está operacional, configure o manifesto RADV instalado nesta máquina e recompile.

```bash
cmake --preset linux-yard -DWAVE_VULKAN_DRIVER_FILES=/usr/share/vulkan/icd.d/radeon_icd.json \
  -DWAVE_VULKAN_DRIVERS_DISABLE=
python3 tools/wave.py build
```

As opções ficam no cache CMake desse build. `WAVE_VULKAN_DRIVER_FILES` tem precedência sobre o filtro de exclusão. Uma seleção explícita no ambiente do processo tem precedência sobre a configuração do build, por exemplo `VK_DRIVER_FILES=/usr/share/vulkan/icd.d/intel_hasvk_icd.json` nesta máquina. Para voltar à detecção padrão, esvazie ambas as opções do CMake e recompile. [Seleção de drivers no loader Vulkan](https://github.com/KhronosGroup/Vulkan-Loader/blob/main/docs/LoaderDriverInterface.md#overriding-the-default-driver-discovery)

## 7. Plano de CI

**Estes jobs são especificação; não se presume que workflows já existam.** Cada job publica logs e identifica commit, ambiente e comando.

| Job planejado | Execução | Evidência |
|---|---|---|
| Documentação e schemas | CPU, toda alteração pertinente | Links locais, JSON, schemas/exemplos |
| Linux build + CPU/headless | Runner Linux | Build, CTest e replay mínimo |
| Windows build + CPU/headless | Runner Windows/MSVC | Portabilidade, CTest e artefato |
| Sanitizers | Linux, alterações relevantes | Ausência de falhas nos cenários selecionados |
| Gráficos | Runner com GPU/driver ou teste manual registrado | Cena, backend, captura, resize e teardown |
| Conteúdo | Alterações em assets/pipeline | Validator glTF, hashes e manifests |
| Pacote | Marcos de distribuição | Instalação/execução fora do checkout |

Compilação gráfica em runner sem GPU não prova funcionamento gráfico. Driver por software pode ajudar na verificação funcional, desde que identificado; não substitui benchmark no hardware alvo. GPUs dedicadas e verificações manuais precisam de relatório versionado com o mesmo rigor das automáticas.

## 8. Conteúdo, capturas e distribuição

No preset gráfico, o target `wave_gol` empacota a cena glTF de autoria do Gol e suas dependências em `build/<preset>/assets/gol.glb`. O Ninja acompanha o buffer de geometria e as imagens referenciadas pela cena. O preset headless pode compilar a simulação sem esses arquivos. [Receita do Gol](../../assets/gol/README.md)

Assets são preparados antes de executar o produto. `matc`/`cmgen` vêm do SDK fixado, e o hash de suas entradas/opções entra no manifesto. Captura de desenvolvimento grava RGBA bruto com metadados; Python/Pillow converte para PNG e verifica dimensões/orientação. A biblioteca `imageio` do SDK só entra nos targets que a utilizem.

O pacote M4 contém executável, assets processados, bibliotecas dinâmicas realmente necessárias e notices. Escolher layout e formato de distribuição depois de testar o alvo; CPack está disponível como ferramenta, sem exigir um instalador complexo na fundação.

Executar o pacote em diretório separado e sem acesso ao source/build tree. O produto não depende de Python, compilador, CMake, cache do desenvolvedor ou download no primeiro início. Saves e logs ficam no diretório do usuário.

## 9. Critério de conclusão do bootstrap

M0 termina com comandos implementados e documentados, pins reais, build limpo reproduzido, teste CPU/headless, janela/captura nos alvos efetivamente disponíveis e limitações registradas. Uma plataforma indisponível permanece pendente com justificativa; não substituir sua evidência por inferência.

O relatório separa: configurado, compilado, testado e observado em execução. Atualizar os contratos propostos desta página somente quando a implementação correspondente existir. Não deixar exemplos antigos sugerindo capacidades que foram renomeadas, removidas ou nunca concluídas.
