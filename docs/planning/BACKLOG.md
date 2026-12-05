# Backlog inicial

Todos os itens de runtime começam **planejados**. IDs são estáveis. Dependências indicam resultados necessários; não impedem trabalho independente em paralelo. O integrador mantém os contratos compartilhados.

| ID | Marco | Resultado | Depende de | Evidência de saída |
| --- | --- | --- | --- | --- |
| WAVE-001 | M0 | Targets CMake, presets e doctor | Documentação | Build limpo e diagnóstico útil |
| WAVE-002 | M0 | Pins das dependências e SDK Filament reproduzíveis, em partes independentes | 001 | Manifest de versões/flags e hash |
| WAVE-003 | M0 | Loaders de fixture e erros tipados | 001 | Casos válido/inválido, caminho do campo |
| WAVE-004 | M0 | Física de corpo/piso no headless | 003 e pins CPU de 002; não espera SDK gráfico | Ticks e estado sem GPU/SDL |
| WAVE-005 | M0 | Janela SDL3 e Filament no Linux | 002 | Imagem, resize, fechar, backend |
| WAVE-006 | M0 | Janela e build Windows | 002 | Execução Win32 equivalente |
| WAVE-007 | M0 | GLB e readback mínimos | 005 ou 006 | Arquivo de imagem válido e lifecycle |
| WAVE-008 | M0 | CI docs/CPU e registro real de comandos | 001, 003, 004 | Jobs executados com resultados |
| WAVE-009 | M1 | Chassi e quatro rodas Jolt | 004 | Repouso, curso e contato estáveis |
| WAVE-010 | M1 | Ações lógicas, gamepad, pausa e reset | 005, 009 | Inputs por tick, foco e reset |
| WAVE-011 | M1 | Motor/transmissão/freios integrados | 009, 010 | Reta, frenagem, ré e telemetria |
| WAVE-012 | M1 | Câmeras externa e cockpit provisório | 007, 009 | Interpolação e eixos corretos |
| WAVE-013 | M1 | Replay e inspeção autoritativa | 010, 011 | Repetição e primeiro desvio |
| WAVE-014 | M1 | Suíte física e baseline | 011, 013 | Cenários e custo/tick |
| WAVE-015 | M2 | Inventário/exportação legado | 007 | Mapa de origem e perdas conhecidas |
| WAVE-016 | M2 | Cook, manifests e hardpoints | 003, 015 | Build de assets reproduzido |
| WAVE-017 | M2 | Carro/cockpit e materiais | 012, 016 | Capturas em pontos fixos |
| WAVE-018 | M2 | Rua e iluminação | 016 | Rota, colisão, escala e aparência |
| WAVE-019 | M2 | Retrovisores funcionais | 017, 018 | Objeto atrás, latência e custo |
| WAVE-020 | M2 | Captura reproduzível completa | 013, 017 | PNG + metadata, warmup e seed |
| WAVE-021 | M2 | Gate RmlUi/Filament | 007 | Texto pt-BR, scissor, alpha, gamepad |
| WAVE-022 | M3 | HUD/menus/settings | 021, 010 | Operação completa e persistência |
| WAVE-023 | M3 | miniaudio e eventos sonoros | 011 | Mix, pause/reset e escuta |
| WAVE-024 | M3 | Presets e robustez desktop | 018, 019, 022 | Foco, hotplug, DPI e qualidade |
| WAVE-025 | M4 | Profiling e melhoria medida | 014, 020, 024 | Comparação equivalente |
| WAVE-026 | M4 | Pacotes Linux/Windows e notices | 008, 022, 023 | Instalação limpa/offline |
| WAVE-027 | M4 | Comparação com legado e produtividade | 025, 026 | Relatório limitado pela evidência |

## Próxima tarefa recomendada

**WAVE-001**, junto à investigação necessária para WAVE-002. Entregar uma base mínima real antes de expandir funcionalidades. Use o [prompt de início](../ai/BOOTSTRAP_PROMPT.md). Não declarar todos os itens do mesmo marco concluídos quando apenas o primeiro target compilar.

## Como adicionar itens

Registrar problema de produto, resultado, dependências e evidência de saída. Tasks pequenas não precisam de um documento longo; uma issue com esses quatro elementos basta. Investigações devem terminar em evidência ou decisão com um caminho de implementação, não numa lista indefinida de alternativas.
