# Roteiro de desenvolvimento

## Como utilizar

Os marcos abaixo são entregas com critérios de saída, não estimativas de calendário. Implementar em fatias pequenas e manter cada uma executável. Um marco permanece parcial quando a implementação ou evidência obrigatória faltar. Verificar uma plataforma não homologa a outra. O [backlog](BACKLOG.md) transforma os marcos em tarefas; o [estado](STATE.md) é atualizado ao concluir uma capacidade.

A primeira fatia jogável tem prioridade no Linux. Windows x86-64 e Android são os próximos destinos de portabilidade. O gate Windows continua pendente e Android requer uma prova própria de toolchain NDK, janela, entrada por toque e ciclo de vida. O [estado](STATE.md) registra o que já foi executado.

## M0 — Fundação e prova da stack

**Resultado:** conseguir compilar uma base mínima, abrir uma janela com um objeto renderizado, executar física sem GPU e provar os contratos de automação.

### M0.1 — Projeto, dados e build

Criar `CMakeLists.txt`, presets, targets `wave_core`, `wave_data`, `wave_sim`, `wave_cli` e o wrapper `tools/wave.py` com `doctor`, `configure`, `build` e `test`. Adicionar subcomandos apenas quando houver código real. Congelar dependências de M0 com commits completos e artefatos/flags identificados; registrar compiler, runtime C++ e SDK. Implementar parse tipado de uma fixture e diagnósticos com caminho do campo. Implantar CI documental/CPU, com falha real propagada.

**Aceite:** configuração limpa e build reproduzidos no ambiente disponível; um arquivo inválido falha com código de saída e contexto; fixtures válidas são carregadas; testes podem ser executados por CTest; registry de comandos atualizado. Relatórios distinguem ambiente local e execução de CI.

### M0.2 — Caminho físico sem apresentação

Integrar Jolt com um corpo simples e piso. `wave_cli` avança um número fixo de ticks e emite snapshot/JSON. O mesmo núcleo é linkável pelo executável interativo. Não implementar o carro completo ainda.

**Aceite:** execução sem inicializar SDL, GPU ou dispositivo de áudio; corpo finito, colide e assenta; repetição no mesmo executável, conteúdo e configuração produz estado autoritativo serializado idêntico, campo a campo; número de ticks e timestep registrados; encerramento limpo. Dependências de link confirmam o isolamento.

### M0.3 — Caminho gráfico e plataforma

Integrar SDL3 + Filament num adapter de janela. Criar um triângulo/mesh simples e carregar um GLB pequeno pela versão escolhida de `gltfio`. Provar shadow, material básico, resize, DPI e fechar. Gerar readback de imagem e metadados mínimos; separar esta prova de uma captura visual reproduzível completa, prevista em M2.

**Aceite:** Linux X11/XWayland e Windows Win32 têm evidências próprias; backend gráfico explícito; nenhuma API gráfica concorrente gerencia a janela; transforms e destruição de recursos estão corretos. Quando a plataforma não estiver disponível, manter o item pendente e continuar trabalho independente.

### Gate M0

M0 só fecha com os caminhos CPU e gráficos demonstrados nas plataformas alvo iniciais e os pins testados registrados. A ordem prática permite desenvolver M1 no ambiente já funcional enquanto a validação da segunda plataforma permanece aberta, desde que isso esteja explícito. Se a integração Filament/SDL3 falhar, produzir uma reprodução mínima e avaliar o adapter antes de trocar renderer. Não implementar um renderer completo como reação automática.

## M1 — Primeiro veículo dirigível

**Resultado:** dirigir um hatch provisório numa pista de teste usando a mesma simulação no jogo e em cenários headless.

Implementar `VehicleConstraint`/`WheeledVehicleController`, quatro rodas, controles lógicos, câmbio inicial, reset, câmera externa e câmera de cabine simples. Expandir loaders para veículo, mapa e cenário. Persistir configuração mínima de input por escrita atômica, ainda sem menus completos. Implementar telemetria por tick, registro/reprodução de inputs e cenários de repouso, aceleração, frenagem, curva, rampa, obstáculo e colisão. Não calibrar o Gol real com números da fixture.

**Aceite:** dirigir, frear, engatar ré, esterçar e recolocar o carro; rodas/corpo alinhados; sem NaN ou energia claramente espúria; replay no mesmo build encontra o primeiro campo divergente quando provocado; FPS da apresentação não modifica o resultado físico sob inputs iguais. Criar baseline de custo por tick e sensibilidade 60/120 Hz; decidir a frequência com dados.

**Saída de produto:** sessão curta de avaliação da direção com registro de ajustes desejados. A IA pode concluir os testes técnicos e continuar o trabalho; não apresenta sensação de direção como aprovada pelo usuário sem esse retorno.

## M2 — Rua, veículo e prova visual

**Resultado:** uma fatia reconhecível de Jabuticabeiras com carroceria, cockpit e materiais corretos.

Inventariar e converter conteúdos do commit de referência. Implementar manifests, preparação offline, colisão independente da malha visual, marcações de hardpoints e materiais. Validar iluminação da cabine, canais customizados e sombras sem duplicação. Implementar retrovisores com views/targets próprios e presets de qualidade medidos. Capturas passam a ter câmera, `state_tick`, resolução, exposure e warmup temporal fixados. Fazer a prova de integração RmlUi/Filament: texto pt-BR, alpha, clipping, foco e navegação.

**Aceite:** fontes/derivados rastreáveis; referências de escala e eixo corretas; pontos de comparação visual identificados; retrovisor mostra objetos realmente atrás do carro; captura determinística de cenário dentro das limitações do backend; UI de prova sem segundo dispositivo gráfico. Diferenças de bake/renderer documentadas, sem afirmar equivalência automática com Godot.

**Decisão:** otimização gltfpack, KTX2 ou outro processamento só entra após demonstrar preservação visual e benefício. O mapa continua inteiro em memória até existir evidência que justifique streaming.

## M3 — Experiência completa da fatia

**Resultado:** um jogador abre o jogo, dirige, ajusta opções e sai sem depender de ferramentas de desenvolvimento.

Finalizar HUD/menus no sistema aprovado; configurações e save atômicos; volume por grupo; áudio de motor/rodas/impacto; câmera e olhar para trás; feedback de controle; suporte a desconexão de gamepad, perda de foco, pausa, resize e restauração. Implementar presets econômicos e de qualidade com capacidades declaradas, não fallback silencioso. Remover debug da experiência padrão.

**Aceite:** controles equivalentes aos comportamentos essenciais da referência; menus operáveis com teclado/gamepad; UI legível nos DPIs testados; reset completo e seguro; ausência de áudio mantido indevidamente após pause/reset; persistência e recuperação de settings corrompidos testadas.

## M4 — Desempenho, distribuição e decisão de continuidade

**Resultado:** pacotes Linux/Windows testados fora do ambiente de desenvolvimento e relatório comparativo honesto.

Construir perfis Release, pacote de assets, notices e manifesto de build. Executar benchmark em hardware identificado, com aquecimento e repetições. Medir frametime, CPU/GPU, memória e carregamento. Confirmar dependências de sistema e GPU mínimas observadas. Realizar instalação limpa, execução offline, paths com espaços e persistência. Revisar crashes e limitações.

**Aceite:** binário distribuído não precisa de Godot, Python, Blender, código fonte nem download de dependências; pacotes realmente executados nos dois SOs; hardware/driver e qualidade declarados. A comparação com Godot mantém rota, câmera, resolução e efeitos equivalentes ou explica diferenças. Relatório de produtividade usa tarefas concretas, tempo e intervenções, sem deduzir ganho de LOC.

## Ordem de prioridade quando houver conflito

Corrigir corrupção de estado/crash → recuperar capacidade de construir e reproduzir → fazer o jogador dirigir → preservar legibilidade e identidade visual → atender o budget medido → expandir conteúdo. Não otimizar um cenário inválido nem produzir mais ferramentas quando o carro básico continua sem controle.

## Depois de M4

Somente com evidência do que limita o produto: mapas maiores, tráfego, veículos adicionais, modelo de pneu próprio, novos backends, Wayland nativo consolidado ou plataformas adicionais. Cada expansão recebe uma tarefa de produto, um custo de manutenção e critérios de aceite.
