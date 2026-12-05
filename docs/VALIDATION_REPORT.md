# Relatório de validação do pacote documental

**Data:** 04/12/2026. **Resultado:** aprovado no escopo documental. **Versão do pacote:** 1.0.

## Ambiente e comandos executados

Ambiente Linux, Python **3.12.16**, `jsonschema` **4.26.0**. Execução local, sem CI e sem GPU. Os dois comandos abaixo foram realmente executados com código de saída 0:

```sh
python3 tools/docs/validate_docs.py
python3 tools/docs/validate_docs.py --schemas
```

O primeiro exige somente a biblioteca padrão. O segundo usa a dependência fixada em `tools/docs/requirements.txt`. Os arquivos foram lidos a partir da raiz do pacote.

## Resultados

| Verificação | Resultado |
| --- | --- |
| Documentos Markdown: UTF-8, newline e fences | 45 arquivos, sem erros |
| Destinos de links locais | 221 ocorrências verificadas, sem destino ausente |
| JSON: sintaxe, constantes finitas e chaves duplicadas | 19 arquivos, sem erros |
| Schemas Draft 2020-12 | 9 válidos |
| Exemplos positivos | 8 aprovados em estrutura e invariantes aplicáveis |
| Mutações inválidas | 14 corretamente rejeitadas |
| Registry de comandos | Entrypoints verificados existem; interfaces de runtime permanecem planejadas |
| Commits candidatos | Formato de 40 caracteres conferido; resolução upstream registrada no catálogo |

Os casos negativos cobrem massa inválida, ID de roda duplicado, curva desordenada, quaternion zero, ação inicial ausente, steering fora da faixa, campo desconhecido, versão desconhecida, lacuna de replay, stride inválido, caminho que sai do pacote, dependência ausente, captura completa sem hashes e ação anterior ao estado inicial.

## Revisão de consistência

Foram revisados os contratos de interpolação, nomes dos targets, isolamento headless, persistência inicial, smoothing de input por tick, timestep imutável, `tick` versus `state_tick`, pulsos de ações, captura opaca, vínculo de evidências, provider de materiais e versão única de ImGui. Ajustes foram incorporados aos documentos e exemplos.

## Limites da evidência

- Não houve compilação de C++, execução de Wave, benchmark, teste físico ou teste gráfico.
- Os exemplos são sintéticos. Arquivos de assets e imagens mencionados neles não foram produzidos.
- Links externos e fragments de headings não são verificados pelo script; fontes primárias relevantes foram consultadas na preparação.
- O catálogo não é um lockfile de integração. Nenhuma combinação de bibliotecas foi homologada por este relatório.
- Validação de schemas não comprova fidelidade física, qualidade visual ou suporte por um loader ainda inexistente.

O pacote serve para iniciar o desenvolvimento com contratos claros. As evidências do runtime começarão nos marcos M0–M4.
