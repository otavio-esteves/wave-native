# Riscos técnicos e decisões pendentes

Este registro serve para orientar provas pequenas e concretas. Não cria um processo de autorização adicional. O responsável pela tarefa resolve escolhas reversíveis e registra o resultado.

| Risco | Consequência | Prova / mitigação | Quando decidir |
| --- | --- | --- | --- |
| Filament + SDL3 sem adapter pronto | Janela/swapchain/lifetime incorretos | Exemplo mínimo com resize/close em Win32 e X11; consultar pin | M0 |
| Toolchain/CRT/ABI divergentes | Link ou crash; diagnóstico difícil | SDK isolado do mesmo compiler/CRT; manifest de flags | M0 |
| Materiais e tools Filament incompatíveis | Assets recusados ou imagem incorreta | Runtime, `matc`, `cmgen` e gltfio no mesmo pin | M0/M2 |
| Modo headless depende do renderer | CI e agentes precisam de GPU para lógica | Target/link sem SDL/Filament/áudio, mesmo `wave_sim` | M0 |
| Controle Jolt difere do handling legado | Direção perde características desejadas | Cenários e avaliação M1; parâmetros com origem | M1 |
| Duplicação de forças/modelos | Física instável ou impossível de calibrar | Um dono para motor, pneus e suspensão | M1 |
| Replay incompleto | Falha não reproduzível | Estado de gameplay/RNG/controlador e inputs por tick | M1 |
| Baseline visual perde atributos custom | Cabine lavada ou escura; reflexos errados | Inventário semântico e fixture de atributo antes da conversão ampla | M2 |
| Retrovisores custam várias views | Picos de frametime | Medir visibilidade, resolução e frequência; presets explícitos | M2 |
| RmlUi exige adapter de render | UI demora mais que previsto | Gate de texto, clipping/alpha e gamepad; protótipo debug isolado | M2 |
| Otimização altera IDs/hardpoints | Rodas/câmeras/anexos quebram | Sidecars estáveis, validadores após gltfpack | M2 |
| Agente cresce infraestrutura genérica | Muito código sem avanço do jogo | Fatias, escopo explícito e ADR para nova abstração relevante | Sempre |
| Testes mascaram regressão | Métricas verdes sem qualidade | Proibir atualizar baseline apenas para aprovar mudança | Sempre |
| Ambiente sem GPU/Windows | Homologação incompleta | Continuar CPU, registrar plataforma não verificada; gate externo específico | M0–M4 |
| Licença/proveniência incompleta | Pacote não tem inventário de conteúdo | Registrar desde a importação; resolver antes da distribuição | M2/M4 |

## Alternativas em caso de falha de integração

Uma dificuldade localizada não autoriza substituir toda a stack. Produzir primeiro um exemplo mínimo e verificar a configuração fixada. Se a combinação SDL3/Filament não atender o objetivo, avaliar bridge próprio e suporte de plataforma antes de um ADR de substituição. SDL2 é uma alternativa de compatibilidade a investigar, não uma segunda dependência de plataforma instalada silenciosamente. bgfx/SDL GPU são alternativas de outra categoria: demandam pipeline gráfico maior e só entram mediante reavaliação explícita de escopo.

Se RmlUi não passar o gate, manter o protótipo de interação em ferramenta de debug enquanto se decide uma solução de HUD. Não começar a implementar shaping de fontes, layout CSS e acessibilidade próprios como efeito colateral de uma tarefa de menu.

## Pendências que precisam de decisão do produto

O hardware alvo definitivo, a sensação de direção pretendida, o nível de fidelidade visual e a licença da nova distribuição serão definidos com evidências dos marcos apropriados. Não inventar uma especificação física real, uma promessa de FPS ou uma licença em nome do responsável. Apresentar opções concretas quando a decisão for necessária.
