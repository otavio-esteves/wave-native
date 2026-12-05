# Distribuição e manutenção

## Resultado de release

Um pacote Linux/Windows deve conter executável, bibliotecas de runtime necessárias, assets preparados, configuração padrão, manifesto de build e avisos de terceiros. O jogador não instala Godot, Python, Blender, CMake ou ferramentas de autoria para jogar. Não compilar shaders de material ou gerar a rua a partir de receitas no primeiro lançamento do jogador; preparação de caches de driver, quando necessária, é identificada separadamente.

## Artefatos planejados

| Plataforma | Pacote inicial | Validação |
| --- | --- | --- |
| Windows x86-64 | ZIP com executável/DLLs e conteúdo | Máquina limpa, CRT correto, paths com espaços, controle e áudio |
| Linux x86-64 | TAR/ZIP com executável, conteúdo e instruções de dependências de sistema | Distro/base glibc declarada, X11/XWayland, drivers suportados |

Não adicionar instalador, assinatura comercial, Steam, Flatpak ou AppImage antes da necessidade de distribuição. A primeira release documenta precisamente o que foi testado. Não afirmar portabilidade universal de Linux porque uma única distribuição executou o binário.

## Manifesto de build

Registrar commit e diff quando dirty, versões/SHAs das dependências, compiler/SDK, configuração Release, flags de física/CPU, backends gráficos, hashes dos assets, formato de dados, data de build e versão do pacote. A identidade não depende somente do nome do arquivo. Debug symbols podem ser entregues separadamente, associados ao mesmo build ID.

## Conteúdo e cache

Assets preparados são derivados das fontes/receitas identificadas. O pacote usa caminhos relativos e não depende do diretório de trabalho. Cache e configurações do usuário ficam em diretórios de usuário apropriados, fora da pasta instalada. Respeitar ausência de permissão de escrita no diretório do programa. Atualizar settings por escrita temporária + rename; preservar cópia recuperável ao migrar formato.

Não incluir logs pessoais, caminhos de desenvolvimento, dados sintéticos `example_only`, dumps enormes, source archives de dependências ou caches de GPU específicos da máquina por acidente. Arquivos de evidência associados à release são produzidos pela build distribuída.

## Licenças e proveniência

O [catálogo](../../deps/catalog.json) registra licenças principais observadas; o inventário de distribuição inclui também dependências transitivas e fontes/áudio/texturas. Gerar `THIRD_PARTY_NOTICES` a partir do conteúdo realmente entregue, preservando avisos requeridos. A opção FTL de FreeType e MIT-0 de miniaudio são escolhas do projeto para seus respectivos notices; conferir os arquivos do pin.

A licença do novo código do Wave e da arte original é uma decisão do responsável. Não inserir uma licença MIT/Apache por conta própria apenas porque bibliotecas a utilizam. Na migração, distinguir código/documentação do legado e assets com licença própria. Essa pendência não bloqueia desenvolvimento local com fixtures, mas deve estar resolvida para o conteúdo distribuído.

## Validação de instalação

Executar o pacote fora da árvore de desenvolvimento, sem variáveis de SDK. Abrir, dirigir, trocar câmeras, alterar e recuperar settings, pausar, conectar/desconectar gamepad, verificar áudio, fechar e reabrir. Registrar versão de SO/driver/GPU e o backend efetivo. Teste CPU ou CI que apenas monta o ZIP não substitui esse ensaio.

## Atualizações

Mudar dependências uma por vez quando possível. Registrar motivo, incompatibilidades e evidência dos gates afetados. Preservar o pacote/manifest anterior para comparação. Mudança de Jolt/flags/frequência pode invalidar replay; mudança de Filament/matc pode exigir recook. Não atualizar automaticamente pins durante uma build normal.

## Falhas reportadas

Um relatório útil contém build ID, cenário, inputs/replay quando disponíveis, plataforma/driver, passos e resultado esperado/observado. Disponibilizar exportação local de logs/metadados sem upload automático. Antes de compartilhar artefatos, remover informação pessoal irrelevante. Telemetria de desenvolvimento é local; serviços remotos não integram o produto inicial.
