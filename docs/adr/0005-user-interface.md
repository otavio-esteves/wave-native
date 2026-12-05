# ADR 0005 — Interface do jogador e debug

**Data:** 04/12/2026. **Estado:** candidato selecionado para M2.

## Decisão

Usar Dear ImGui para diagnóstico, com uma única versão compatível com o pin Filament. A interface do jogador será construída com RmlUi e FreeType se passar pela prova do adapter Filament. RML/RCSS ficam como dados de UI; C++ recebe eventos. Não adicionar navegador embarcado, JavaScript ou Lua no primeiro ciclo.

## Contexto

O Wave precisa de HUD, pausa, opções e navegação por gamepad. Implementar um sistema completo de fontes/layout por conta própria criaria um projeto paralelo. RmlUi fornece estrutura declarativa, mas sua integração com Filament é responsabilidade do Wave.

## Gate

Texto pt-BR, DPI, alpha, scissor/clipping, textures, foco, teclado/gamepad, ciclo de vida e composição após a imagem do jogo precisam funcionar. Não usar um renderer Vulkan separado do RmlUi como se compartilhasse automaticamente o dispositivo Filament.

## Consequências e revisão

RmlUi/FreeType não bloqueiam M0/M1. A prova de M2 define os recursos de RCSS suportados; a UI não pode solicitar efeitos que o adapter ignore silenciosamente. Se o gate falhar, registrar uma alternativa concreta e sua complexidade antes de iniciar uma implementação própria ampla. ImGui temporário de debug não é evidência de HUD final concluído.
