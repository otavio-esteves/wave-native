# ADR 0002 — Renderização e plataforma

**Data:** 04/12/2026. **Estado:** aceita para prova M0.

## Decisão

Filament controla GPU, renderer e apresentação. SDL3 controla janela, input e eventos. O Wave implementa uma ponte estreita de plataforma. `gltfio` é o importador glTF do runtime. Não adicionar SDL_GPU/SDL_Renderer, bgfx ou Vulkan direto como um segundo renderer concorrente.

Vulkan é o primeiro backend a provar; OpenGL é uma alternativa explícita para a matriz que for testada, sem fallback silencioso. Linux X11/XWayland e Windows Win32 são a primeira matriz; Wayland nativo tem gate separado. Tools Filament e runtime compartilham o mesmo pin.

## Motivos

Filament fornece a base gráfica que o jogo precisa investigar sem construir seu próprio pipeline PBR completo. SDL permite resolver input e plataforma sem adotar o game loop de um framework de samples. A documentação upstream exige cuidado com handles, build e backends; ver [fontes](../references/SOURCES.md).

## Consequências

A integração não está pronta por ambas as bibliotecas serem C++. O projeto assume ownership/lifetime, compatibilidade do SDK e validação dos materiais/retrovisores. O renderer recebe `PresentationState` já interpolado pelo coordenador e não escreve na simulação.

## Gate de validação

Janela e GLB renderizados em ambas as plataformas; resize/DPI/close corretos; readback demonstrado; mesma toolchain/CRT; backend identificado. Se um gate falhar, isolar a reprodução antes de propor substituição.
