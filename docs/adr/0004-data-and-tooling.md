# ADR 0004 — Dados, CLI e evidências

**Data:** 04/12/2026. **Estado:** aceita para implementação.

## Decisão

JSON com schema/versionamento é o formato de autoria inicial. Python/jsonschema valida estrutura offline; loaders C++ tipados validam os campos/invariantes suportados. Assets usam IDs, manifests e hashes. Build fixa dependências em commits/artefatos e registra toolchain/flags.

Um wrapper Python expõe os workflows realmente implementados; capacidades são registradas como `planned`, `implemented`, `verified` ou `blocked`. O pacote documental começa com apenas seu próprio validador. Nenhum comando de jogo é considerado existente por estar descrito.

Evidências têm identidade, cenário, parâmetros, ambiente, status e artefatos. Headless, captura gráfica, benchmark e aprovação visual são provas diferentes. Comandos falham de maneira acionável; dados ausentes não são substituídos silenciosamente.

## Consequências

Há trabalho inicial de contratos e tooling, limitado à primeira fatia útil. Não criar servidor remoto, banco de assets ou painel web antes de precisar deles. Testes validam resultados e invariantes, não meramente repetem a implementação. A documentação deve evoluir com o código para não virar uma descrição fictícia.

## Revisão

Introduzir formato binário, banco, protocolo remoto ou schema adicional quando um consumidor ou custo medido justificar. Preservar formatos fonte e migrations explícitas. Imutabilidade do conteúdo usado por replay importa mais que um formato sofisticado.
