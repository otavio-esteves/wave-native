# JSON Schemas do Wave

Este diretório contém nove schemas Draft 2020-12: oito documentos de domínio e um conjunto de definições comuns. São contratos iniciais da fixture v1, prontos para validação estrutural. O runtime C++ ainda será implementado.

| Arquivo | Papel |
| --- | --- |
| [common.schema.json](common.schema.json) | IDs, números, poses, ações e identidade |
| [vehicle.schema.json](vehicle.schema.json) | Veículo inicial com quatro rodas e FWD |
| [map.schema.json](map.schema.json) | Colisores em caixa, superfícies e spawns |
| [scenario.schema.json](scenario.schema.json) | Cenário e keyframes de ação |
| [replay.schema.json](replay.schema.json) | Ações explícitas por tick e hashes de checkpoint |
| [telemetry.schema.json](telemetry.schema.json) | Amostra física |
| [asset-manifest.schema.json](asset-manifest.schema.json) | Recursos e proveniência |
| [settings.schema.json](settings.schema.json) | Configuração do jogador |
| [capture.schema.json](capture.schema.json) | Frame e metadados de readback |

Os identificadores `https://wave.invalid/…` são nomes locais. Eles não indicam um servidor de schemas; o validador usa registro em memória com os arquivos do pacote e não faz requisições externas.

Execute, na raiz, `python3 tools/docs/validate_docs.py --schemas`, com a dependência de [requirements](../tools/docs/requirements.txt) instalada. A ferramenta checa os schemas, os oito [exemplos](../examples/README.md), referências e invariantes semânticas documentadas, além de casos negativos que devem ser rejeitados. Ela não executa o jogo nem prova comportamento físico.

Leia [DATA_CONTRACTS](../docs/engineering/DATA_CONTRACTS.md) antes de estender um formato. Os contratos evoluem junto aos loaders; um schema presente não comprova suporte de runtime.
