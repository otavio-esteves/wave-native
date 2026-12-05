# Fontes e rastreabilidade

**Consulta:** 04/12/2026. As fontes abaixo foram usadas para verificar capacidades, requisitos e riscos. Os contratos Wave são decisões deste pacote; documentação de uma biblioteca não comprova a integração entre elas. Em implementação, ler a documentação e headers do **pin escolhido**, pois links `main`/`master` e páginas estáveis podem mudar.

## Projeto de referência

| Fonte | Uso nesta documentação |
| --- | --- |
| [Wave no commit d8374de](https://github.com/otavio-esteves/Wave/tree/d8374de68c2f42a1da254d03858b81a301c85aa9) | Baseline da migração |
| [README](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/README.md) | Controles, cenas, geração e workflow de benchmark |
| [project.godot](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/project.godot) | Renderer Compatibility e física Jolt configurados |
| [Arte e áudio](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/docs/assets.md) | Materiais, cabine, atributos customizados e proveniência |
| [Referências](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/docs/design-references.md) | Identidade visual declarada pelo projeto |
| [Chassi](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/scripts/vehicle/road_chassis.gd) e [pneus](https://github.com/otavio-esteves/Wave/blob/d8374de68c2f42a1da254d03858b81a301c85aa9/scripts/vehicle/tire_dynamics.gd) | Existência de lógica própria de handling |

A consulta foi de arquivos selecionados pela API/arquivos raw do GitHub. Não foi uma execução do projeto nem uma auditoria de todos os assets.

## Renderização e plataforma

- [Filament — repositório](https://github.com/google/filament), [build](https://github.com/google/filament/blob/main/BUILDING.md), [CMake](https://github.com/google/filament/blob/main/CMakeLists.txt) e [releases](https://github.com/google/filament/releases): requisitos, backends, opções e candidatos.
- [Filament — materiais](https://google.github.io/filament/main/materials.html) e [gltfio](https://google.github.io/filament/dup/gltfio.html): interfaces de materiais e carga de glTF.
- [Filament — render target sample](https://github.com/google/filament/blob/main/samples/rendertarget.cpp): referência para views/targets; não implementação pronta de espelhos Wave.
- [Filament — VulkanPlatform](https://github.com/google/filament/blob/main/filament/backend/include/backend/platforms/VulkanPlatform.h): fronteira de janela nativa.
- [SDL3 — propriedades de janela](https://wiki.libsdl.org/SDL3/SDL_GetWindowProperties), [gamepad](https://wiki.libsdl.org/SDL3/CategoryGamepad) e [releases](https://github.com/libsdl-org/SDL/releases): handles, input e candidatos.

## Física e conteúdo

- [Jolt — arquitetura](https://github.com/jrouwe/JoltPhysics/blob/master/Docs/Architecture.md), [build](https://github.com/jrouwe/JoltPhysics/blob/master/Build/README.md), [releases](https://github.com/jrouwe/JoltPhysics/releases): lifetime, determinismo, flags e versões.
- [VehicleConstraintSettings](https://jrouwe.github.io/JoltPhysics/class_vehicle_constraint_settings.html), [WheeledVehicleControllerSettings](https://jrouwe.github.io/JoltPhysics/class_wheeled_vehicle_controller_settings.html), [WheeledVehicleController](https://jrouwe.github.io/JoltPhysics/class_wheeled_vehicle_controller.html) e [WheelSettingsWV](https://jrouwe.github.io/JoltPhysics/class_wheel_settings_w_v.html): sistema veicular e unidades específicas.
- [glTF 2.0 — especificação](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html): convenções, materiais e estrutura do formato.
- [meshoptimizer/gltfpack](https://github.com/zeux/meshoptimizer/blob/master/gltf/README.md): transformações na otimização e preservação de metadados.
- [Khronos glTF-Validator](https://github.com/KhronosGroup/glTF-Validator): validação do formato.
- [Blender — glTF exporter](https://docs.blender.org/manual/en/latest/addons/import_export/scene_gltf2.html): opção de preparação/exportação offline.

## Interface e áudio

- [RmlUi](https://github.com/mikke89/RmlUi) e [RenderInterface](https://github.com/mikke89/RmlUi/blob/master/Include/RmlUi/Core/RenderInterface.h): UI declarativa e responsabilidades do adapter.
- [Dear ImGui](https://github.com/ocornut/imgui), [SDL3 backend](https://github.com/ocornut/imgui/blob/master/backends/imgui_impl_sdl3.cpp) e [filagui](https://github.com/google/filament/blob/main/libs/filagui/src/ImGuiHelper.cpp): diagnóstico, plataforma e renderer de referência.
- [miniaudio](https://github.com/mackron/miniaudio) e [manual](https://miniaud.io/docs/manual/index.html): formatos, lifetime, device e API.
- [FreeType — licenças](https://freetype.org/license.html): opção de licença e avisos.

## Dados, ferramentas e build

- [CMake — FetchContent](https://cmake.org/cmake/help/latest/module/FetchContent.html), [presets](https://cmake.org/cmake/help/latest/manual/cmake-presets.7.html) e [CTest](https://cmake.org/cmake/help/latest/manual/ctest.1.html): aquisição e workflow.
- [JSON Schema 2020-12](https://json-schema.org/draft/2020-12) e [python-jsonschema](https://github.com/python-jsonschema/jsonschema): dialeto e verificação offline.
- [nlohmann/json](https://github.com/nlohmann/json) e [GLM](https://github.com/g-truc/glm): dados e matemática.
- [Catch2](https://github.com/catchorg/Catch2), [Tracy](https://github.com/wolfpld/tracy) e [RenderDoc](https://renderdoc.org/docs/): testes e medição.
- [Pillow — documentação/licença](https://pillow.readthedocs.io/en/stable/about.html): conversão de imagem nas ferramentas e licença MIT-CMU observada.
- [Git LFS](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage) e [GitHub Actions](https://docs.github.com/en/actions): gestão de binários e CI a implementar.

## Versões consultadas e limites

O [catálogo](../../deps/catalog.json) registra tags e SHAs resolvidos nos repositórios oficiais. Trata-se de uma seleção inicial, não lockfile homologado. Filament 1.81.1, Jolt 5.7.0 e SDL 3.4.22 foram localizados durante a consulta; não se afirma que foram compilados juntos. A única dependência executada pelo validador documental é jsonschema 4.26.0, conforme [relatório](../VALIDATION_REPORT.md).

Fontes externas fundamentam capacidades; metas de FPS, divisão de módulos, marcos, convenções de dados e processo dos agentes são decisões propostas para o Wave. Resultados experimentais devem ser adicionados aos relatórios após sua execução.
