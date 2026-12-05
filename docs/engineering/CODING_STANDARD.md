# Padrões de código

## Linguagem e organização

C++20 no runtime. Python 3.12+ nas ferramentas. Identificadores, nomes de arquivos e mensagens estruturadas em inglês; documentação, comentários explicativos e comunicação de projeto em português. Texto visível ao jogador começa em pt-BR e fica separado do código para futura localização.

Usar `namespace wave`. Tipos em `PascalCase`, funções/variáveis/campos em `snake_case`, constantes locais descritivas. Arquivos C++ em `snake_case.cpp/.hpp`. Um header declara um conjunto coeso; não impor um arquivo por tipo trivial. Evitar headers agregadores globais, macros de fluxo, metaprogramação decorativa e APIs com dezenas de bools sem nome.

`#pragma once` é aceito. Headers incluem o que utilizam. Headers públicos não vazam dependências que o consumidor não precisa. Não adicionar `using namespace` em headers. Usar namespaces explícitos nos adapters para distinguir vetores/quaternions das bibliotecas.

## Ownership, memória e erro

- Valores e referências para dados simples; `std::unique_ptr` para ownership exclusivo; `shared_ptr` somente com lifetime compartilhado demonstrado.
- RAII para recursos, com deleters que chamem a API correta do dono. Não destruir um objeto Jolt/Filament com `delete` por suposição.
- `std::span` e views não transferem ownership. Documentar lifetime em interfaces assíncronas.
- Buffers de simulação, eventos e snapshots têm capacidade inicial explícita. Medir antes de criar allocators próprios.
- Dados externos são validados na borda; um erro contém código, arquivo e caminho do campo.
- Exceções podem ser usadas em carregamento/ferramentas e capturadas no entrypoint. Não usar exceções como fluxo normal do tick ou callback de áudio.
- C++20 não possui `std::expected`. Se necessário, adotar um `Result<T>` pequeno ou retorno/erro explícito; não inserir uma biblioteca funcional inteira só para isso.
- Assertions identificam invariantes de programação; não substituem a validação de arquivos em release.

## Tipos e determinismo

Usar inteiros de largura explícita em formatos binários, floats com unidades claras e ticks de 64 bits no domínio. IDs não são ponteiros. Campos físicos usam nomes como `mass_kg`, `speed_mps` e `steering_rad`. Não usar `delta` sem esclarecer a unidade.

Não habilitar `fast-math` globalmente. Não introduzir dependência de `unordered_map` iteration, relógio, endereços de memória ou ordem de callback na simulação. Ordenar eventos quando sua ordem alterar o estado. O algoritmo de RNG e o estado precisam ser explícitos; não usar `std::random_device` no caminho de replay. Escolher algoritmo e versão em M1 e registrar uma sequência conhecida de referência.

Validar finitude antes de enviar valores ao Jolt. Normalizar quaternion com tratamento explícito de comprimento zero; nunca esconder um arquivo inválido com identidade silenciosa. Matrizes, transforms de parent e escala são inspecionáveis nos testes de importação.

## APIs e alterações

Preferir funções que deixem o efeito visível: `apply_driver_input`, `step_simulation`, `publish_snapshot`. Evitar singletons mutáveis e service locators. Não criar interfaces virtuais para cada struct; usar polimorfismo quando houver substituição real, como uma fonte de comandos ou um sink de evidências.

Uma função de teste não deve reproduzir o mesmo algoritmo como expectativa. Escrever invariantes, valores de referência ou cenários que detectem uma falha plausível. Não aumentar tolerâncias, mudar golden images ou desativar asserts para fechar uma tarefa sem explicar a mudança de requisito.

## Formatação e análise

M0 cria `.clang-format` a partir de uma base LLVM, quatro espaços, linhas em torno de 100 colunas, alinhamento consistente e sem reformatar dependências. Fixar a versão da ferramenta no ambiente de CI. Clang-tidy inicia com verificações de bug, performance e portabilidade úteis, não milhares de avisos ignorados.

Warnings estritos no código Wave; dependências são `SYSTEM` ou targets externos e não recebem indiscriminadamente `-Werror`. Sanitizers entram em builds de desenvolvimento apropriadas. A supressão precisa apontar uma causa concreta, escopo pequeno e condição de remoção.

Python usa tipos nas interfaces, `pathlib`, `subprocess.run` com lista de argumentos e `check=True` quando aplicável. Não construir comandos com concatenação de entradas do usuário. Sempre definir encoding UTF-8. Usar diretórios temporários e substituição atômica para saídas; uma falha não deve deixar um arquivo final parcialmente escrito.

## Comentários e documentação

Comentar o motivo, unidade, ownership e limitação que não são óbvios no código. Referenciar uma issue/ADR quando houver workaround. Documentar comandos junto ao registro de capacidades. Atualizar schemas, exemplos e loaders juntos quando um campo mudar.

Não inserir credenciais, caminhos absolutos de uma máquina ou dependências obtidas de um download pessoal. Ferramentas aceitam caminhos com espaços e não dependem do diretório atual, exceto quando o contrato da CLI explicitamente exigir a raiz do projeto.
