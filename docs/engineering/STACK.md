# Stack técnica e política de dependências

**Decisão inicial, 04/12/2026:** runtime especializado em C++20, bibliotecas nativas e ferramentas offline em Python. A arquitetura foi escolhida; a combinação ainda será compilada e homologada em M0. O [catálogo de dependências](../../deps/catalog.json) registra candidatos e procedência, não substitui um lockfile validado.

## 1. Linguagens e formatos

| Elemento | Escolha | Uso |
|---|---|---|
| Runtime e simulação | C++20 | Código do jogo, adapters, executáveis e testes |
| Dependências em C | C compilado conforme upstream | SDL3/miniaudio e bibliotecas transitivas; sem reescrita artificial |
| Ferramentas | Python 3.12+ | Orquestração, geração, validação e transformação de evidências |
| Build | CMake + Ninja | Targets, presets, configuração e compilação |
| Configuração e contratos | JSON UTF-8 + JSON Schema 2020-12 | Veículos, cenários, manifests e resultados |
| Conteúdo 3D | glTF 2.0/GLB | Intercâmbio de malhas, materiais e hierarquias |
| Materiais | Filament Material Language | Fontes `.mat`, compiladas offline pelo `matc` do pin |
| UI final, condicionada | RML + RCSS | Documentos e estilos RmlUi |
| Documentação | Markdown + Mermaid | Instruções versionadas e diagramas |
| Automação de CI | YAML de GitHub Actions | Workflows a implementar conforme os marcos |

Não introduzir uma segunda linguagem de gameplay no início. Python não controla o tick da simulação. C++23 não faz parte do contrato: `std::expected` não está disponível em C++20; usar erro explícito ou um `Result<T>` pequeno quando necessário.

## 2. Bibliotecas do produto

As versões abaixo são **candidatas verificadas por release/tag**, não combinações aprovadas por build. O commit completo e a fonte ficam no catálogo. O lock real de M0 registra os pins efetivamente usados e as opções que passaram nos alvos previstos.

| Componente | Candidato / origem | Entrada | Papel | Licença principal |
|---|---|---|---|---|
| [Filament](https://github.com/google/filament) | 1.81.1 | M0 | Renderer e apresentação | Apache-2.0 |
| `gltfio`, `math`, `image` e `imageio` | Mesmo pin Filament | M0, conforme target | Importação/apoio gráfico; ferramentas de imagem offline | Filament e notices transitivos |
| [SDL3](https://github.com/libsdl-org/SDL) | 3.4.22 | M0 | Janela, eventos, teclado e controles | zlib |
| [Jolt Physics](https://github.com/jrouwe/JoltPhysics) | 5.7.0 | M0 | Corpos, colisão e veículo | MIT |
| [GLM](https://github.com/g-truc/glm) | 1.0.3 | M0 | Matemática dos contratos Wave/adapters | Opção MIT |
| [nlohmann/json](https://github.com/nlohmann/json) | 3.12.0 | M0 | Leitura e escrita de JSON nas bordas | MIT |
| [miniaudio](https://github.com/mackron/miniaudio) | 0.11.26 | M3; spike antes se necessário | Reprodução, mixagem e espacialização | Opção MIT-0 |
| [Dear ImGui](https://github.com/ocornut/imgui) | Cópia vendorizada no pin Filament | M0/M1, desenvolvimento | Telemetria e inspeção | MIT |
| [RmlUi](https://github.com/mikke89/RmlUi) | 6.3 | Condicionada ao gate M2 | HUD e menus finais | MIT |
| [FreeType](https://freetype.org/license.html) | Pin a resolver com RmlUi | Condicionada ao gate M2 | Fontes da UI | Opção FTL |

GLM não muda a convenção Wave nem autoriza reinterpretar layouts de Jolt/Filament. Conversões são explícitas. `nlohmann/json` não é um validador completo de JSON Schema; o loader C++ ainda valida tipos, faixas e invariantes do domínio, enquanto Python valida os schemas no pipeline.

Não buscar a versão mais recente de ImGui independentemente. Usar exatamente a cópia esperada pelo pin Filament, inclusive em seu backend de plataforma. A presença de um release mais recente no levantamento não altera essa decisão.

O carregamento glTF usa `UbershaderProvider` e materiais preparados offline do pin, não `JitShaderProvider` no produto. `uberz`, quando necessário para o arquivo de materiais, acompanha as ferramentas Filament. Filament é o único dono da GPU. Não adicionar SDL_GPU, bgfx ou outro renderer para resolver uma tela isolada. RmlUi precisa de adapter próprio e gate; a matriz upstream não fornece uma integração Filament pronta. Detalhes em [renderização](../architecture/RENDERING.md) e [plataforma, áudio e UI](../architecture/PLATFORM_AUDIO_UI.md).

## 3. Ferramentas de engenharia e conteúdo

| Ferramenta | Seleção | Obrigatoriedade | Uso/licença de referência |
|---|---|---|---|
| CMake / CTest / CPack | CMake ≥ 3.28; patch fixado em M0 | Build/teste; pacote quando necessário | BSD-3-Clause; [documentação](https://cmake.org/documentation/) |
| Ninja | ≥ 1.10; pin M0 | Build | Apache-2.0; [upstream](https://github.com/ninja-build/ninja) |
| Clang, clang-format, clang-tidy | LLVM 18 no Linux; patch M0 | Compilador e qualidade | Apache-2.0 com exceção LLVM; [LLVM](https://llvm.org/) |
| MSVC + Windows SDK | VS2022; versões exatas M0 | Build Windows | Termos Microsoft; [documentação](https://learn.microsoft.com/en-us/cpp/build/building-on-the-command-line) |
| Catch2 | 3.16.1 candidato | Testes C++ | BSL-1.0; [upstream](https://github.com/catchorg/Catch2) |
| Python | 3.12+; patch M0 | Ferramentas | PSF; [documentação](https://docs.python.org/3.12/) |
| jsonschema | 4.26.0 | Validação de schemas | MIT; [upstream](https://github.com/python-jsonschema/jsonschema) |
| Pillow | 13.0.0 candidato | Conversão/comparação de capturas | MIT-CMU; [licença](https://pillow.readthedocs.io/en/stable/about.html#license) |
| Tracy | 0.15.0 candidato | Opcional por investigação | Profiler; BSD-3-Clause; [upstream](https://github.com/wolfpld/tracy) |
| RenderDoc | Versão fixada quando usado | Opcional por investigação | Captura GPU; MIT; [upstream](https://github.com/baldurk/renderdoc) |
| meshoptimizer / gltfpack | 1.3 candidato | Offline, condicionado à prova de importação | Otimização de malhas; MIT; [upstream](https://github.com/zeux/meshoptimizer) |
| glTF-Validator Khronos | CLI com pin/hash M0/M2 | Validação de assets glTF | Apache-2.0; [upstream](https://github.com/KhronosGroup/glTF-Validator) |
| Blender | Versão fixada por pipeline | Opcional, offline | Modelagem/exportação/bake; GPL; [licença](https://www.blender.org/about/license/) |
| Git e GitHub Actions | Ferramenta e serviço | Versionamento/CI | Git GPL-2.0; serviço conforme seus termos |

O validator Khronos será consumido como CLI com versão e hash registrados. Usar o binário apropriado evita introduzir Node/Dart no runtime; se sua construção exigir outra ferramenta, ela passa a ser dependência offline registrada.

`image`/`imageio` permanecem disponíveis no SDK Filament para processamento que os justifique. O caminho inicial de captura é **RGBA bruto + metadados no executável e PNG produzido por Pillow na ferramenta**. Não adicionar outro encoder runtime. Um screenshot para o jogador pode ganhar uma implementação específica posteriormente, com a decisão registrada.

O gltfpack só entra depois de verificar que extensões, atributos, nomes e precision do asset transformado continuam compatíveis com o loader. Otimizar não permite apagar sockets, canais de bake ou informação necessária à simulação.

## 4. Dependências deliberadamente ausentes no M0

Sem engine completa, ECS genérico, editor de cenas próprio, linguagem de script de gameplay, ORM, banco de dados, networking, sistema universal de plugins ou job system novo. Os jobs internos de bibliotecas são permitidos e não obrigam a criar um scheduler do Wave.

Não adicionar `fmt`, `spdlog` ou CLI11 na fundação. Logging inicial usa um formato estruturado pequeno e saída padrão apropriada. O parser de CLI aceita um conjunto restrito e documentado de comandos/argumentos, com testes de entradas inválidas. Se complexidade real justificar uma biblioteca, registrar a mudança, reduzir o código substituído e atualizar o catálogo.

Essa restrição é de escopo, não uma afirmação de inferioridade dessas bibliotecas. Não reimplementar uma biblioteca grande sob outro nome apenas para cumprir a lista curta.

## 5. Aquisição, pinagem e atualização

O mecanismo único das dependências C++ controladas pelo projeto é CMake `FetchContent` com **SHA completo**. Filament usa build isolado e instalação em um prefixo SDK; a aplicação importa esse resultado. Não misturar aquisição por submodules, vcpkg e Conan em paralelo. Dependências vendorizadas por upstream são registradas na revisão que efetivamente as contém.

Uma tag serve como referência humana. O build consome commit imutável; arquivos binários externos têm hash de integridade. A [documentação de FetchContent](https://cmake.org/cmake/help/latest/module/FetchContent.html) orienta a implementação, sem substituir a revisão de flags do upstream escolhido.

M0 cria o lock verdadeiro das dependências efetivamente necessárias e verificadas nesse marco. Dependências condicionais entram ao serem integradas, com pins explícitos durante cada prova; não antecipar RmlUi/áudio/otimização só para preencher o lock. Ele inclui repositório, commit, tag de referência, licença, opções, dependências transitivas, compiler/SDK, arquitetura, CRT e hashes de artefatos quando aplicável. Registrar o conjunto completo no relatório de build. Não preencher hashes inventados nem renomear o catálogo para aparentar homologação.

Atualizar uma dependência é uma tarefa específica: explicar motivo, ler breaking changes, reconstruir ferramentas e dados afetados, executar verificações pertinentes e registrar resultado. Runtime, `matc` e `cmgen` Filament são atualizados juntos.

Downloads ocorrem no preparo do ambiente; builds, geração e validação ocorrem antes do pacote. **O jogo distribuído não baixa bibliotecas, não compila shaders de autoria nem invoca CMake/Python para iniciar.** Caches de driver controlados pelo renderer são uma questão distinta do pipeline offline de autoria.

## 6. Licenças e inventário real

As tabelas indicam licenças principais observadas nos projetos oficiais. O inventário de distribuição deve considerar o que foi realmente compilado, assets, fontes, codecs e dependências transitivas; não basta copiar a licença da biblioteca superior.

Preservar os textos/notices aplicáveis e registrar as opções escolhidas quando há licença alternativa, como MIT para GLM, MIT-0 para miniaudio e FTL para FreeType. A licença do código e da arte Wave é decisão do proprietário; nenhuma licença de terceiros decide isso automaticamente.
