# Exemplos sintéticos

Todos os JSON deste diretório contêm `example_only: true`. Números de massa, torque, suspensão e dimensões foram escolhidos para ilustrar a estrutura. **Não são especificações do Gol nem resultados de simulação.**

Arquivos de replay/captura incluem hashes zerados e identidade `example.not_executed` deliberadamente fictícios. O manifesto menciona um GLB não incluído. Nenhuma imagem, replay executado, perfil de asserção ou build de runtime acompanha estes exemplos. Eles não devem entrar num pacote de produto como dados homologados.

| Exemplo | Serve para |
| --- | --- |
| [vehicle](vehicle.example.json) | Mostrar relações entre massa, rodas, transmissão e curvas |
| [map](map.example.json) | Mostrar piso, superfície, spawn e direção −Z |
| [scenario](scenario.example.json) | Mostrar keyframes e duração em ticks |
| [replay](replay.example.json) | Mostrar inputs completos e identidade de comparação |
| [telemetry](telemetry.example.json) | Mostrar estado inicial e campos indisponíveis como `null` |
| [asset-manifest](asset-manifest.example.json) | Mostrar proveniência e dependências |
| [settings](settings.example.json) | Mostrar configuração do jogador |
| [capture](capture.example.json) | Mostrar layout RGBA8 e metadata |

Os exemplos formam um pequeno conjunto coerente de IDs. A validação documental testa essa coerência; quando forem transformados em fixtures executáveis, a tarefa deve gerar os assets/perfis necessários e medir o comportamento.

O exemplo de replay usa apenas quatro ticks para manter a leitura simples. Ele pode representar um prefixo do cenário de 1.200 ticks, desde que a execução registre a duração efetiva e derive o hash de configuração correto. Esses hashes serão gerados pela implementação, nunca copiados dos placeholders.
