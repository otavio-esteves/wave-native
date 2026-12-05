# ADR 0001 — Runtime especializado

**Data:** 04/12/2026. **Estado:** aceita para implementação.

## Contexto

O novo Wave deverá ser desenvolvido e operado por código e automação. O usuário decidiu iniciar um repositório independente de Godot. O objetivo é controlar o fluxo de estado e tornar comportamento, assets e testes inspecionáveis por agentes.

## Decisão

Usar C++20 no runtime e bibliotecas especializadas. A aplicação fornece domínio, composição e ferramentas de jogo. Iniciar com dados e sistemas simples, sem engine genérica, ECS, linguagem de scripting, editor, reflexão ampla ou framework de plugins.

Python é ferramenta de preparação e desenvolvimento; não integra o binário instalado. Linux/Windows x86-64 são alvos iniciais. Diretórios e abstrações surgem com uma necessidade concreta.

## Consequências

Há trabalho próprio de integração, build, assets, UI, diagnóstico e distribuição. Mais controle não garante ganho de FPS nem de produtividade. Medir ambos em cenários comparáveis e registrar custo de manutenção. Não transportar automaticamente conceitos de cena/nó/sinal de Godot para nomes novos.

## Alternativas e revisão

Continuar Godot reduziria a integração inicial; a decisão do projeto é investigar o runtime novo. Raylib/bgfx/SDL GPU exigiriam decisões gráficas diferentes. Reavaliar uma escolha quando uma prova identificar um custo incompatível com o produto, preservando o trabalho e a evidência obtidos.
