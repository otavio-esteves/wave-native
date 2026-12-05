# Assets, geração e carregamento

O Gol do pátio já possui fonte glTF editável e empacotamento em Python integrado ao build gráfico. As seções abaixo também descrevem requisitos para os recursos que virão nas próximas etapas. [Autoria do Gol](../../assets/gol/README.md)
**Consulta das fontes:** 04/12/2026.

O pipeline deve permitir que uma IA encontre a origem de um recurso, altere seus dados, reconstrua apenas o necessário e verifique o resultado. A integração visual segue [renderização](RENDERING.md); estruturas declarativas seguem [contratos de dados](../engineering/DATA_CONTRACTS.md). O inventário do projeto anterior está no [plano de migração](../planning/MIGRATION.md).

## 1. Três estados explícitos de um recurso

| Estado | Exemplos | Regra |
|---|---|---|
| Fonte | JSON de autoria, GLB de intercâmbio, textura original, WAV, receita procedural | Versionado e suficiente para reconstrução |
| Intermediário | Malha normalizada, relatório do validador, textura convertida | Reproduzível; não editar como fonte |
| Preparado para runtime | GLB validado, pacote de material, colisão compilada, manifesto | Imutável por hash; compatível com a build consumidora |

Uma saída gerada nunca pode ser a única cópia de geometria, colisão ou iluminação relevante. Uma ferramenta escreve em diretório temporário, valida as saídas e promove o conjunto completo de forma atômica. Falha preserva o último conjunto válido e retorna erro; não deixa metade de um carro atualizado.

O MVP usa arquivos comuns e um manifesto. Não criar formato de arquivo compactado próprio, banco de assets, servidor de recursos ou sistema universal de importação antes de demonstrar uma necessidade. Os caminhos definitivos acompanham a estrutura do repositório; IDs lógicos não dependem de nomes absolutos da máquina.

## 2. Formatos e responsabilidade de cada ferramenta

| Recurso | Decisão inicial |
|---|---|
| Geometria renderizável | glTF 2.0, preferencialmente GLB autocontido |
| Importador em runtime | Filament `gltfio`; nenhum segundo importador concorrente |
| Dados de jogo e manifests | JSON UTF-8, JSON Schema Draft 2020-12 e validação semântica |
| Materiais específicos | Fontes de material Filament, compiladas com ferramentas compatíveis |
| Imagens de autoria | PNG para LDR, formato HDR aprovado para iluminação |
| Texturas distribuídas | PNG inicial; KTX2 após teste do consumidor e perfil de compressão |
| Áudio de autoria | WAV; derivados definidos pelo pipeline de áudio |
| Colisão | Dados geométricos preservados e cache Jolt regenerável |
| Otimização geométrica | `meshoptimizer/gltfpack` offline, introduzido quando medido |
| Geração procedural | Python para autoria/ferramentas; C++ para preparação que exija APIs nativas |
| Modelagem e baking | Blender opcional; operações recorrentes automatizáveis por CLI |

`gltfio` produz objetos Filament a partir de glTF/GLB e oferece provedores para texturas e materiais. A implementação deve escolher e registrar seus provedores e extensões suportadas; consultar a [documentação do loader](https://google.github.io/filament/dup/gltfio.html). Não assumir que uma extensão reconhecida pelo formato é suportada pela versão fixada do consumidor.

Blender não é exigido para executar ou compilar o jogo com assets preparados. Quando uma receita depender dele, registrar versão, script, parâmetros e arquivos fonte. O editor visual pode ajudar a autoria, mas não deve conter o único registro de uma configuração necessária ao build.

## 3. Coordenadas e unidades na fronteira de importação

Wave usa sistema destro, +Y cima, +X direita e −Z frente. glTF define unidades em metros, ângulos em radianos, +Y cima e frente do asset em +Z; consulte a [especificação Khronos](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html).

O manifesto de origem declara a orientação efetivamente utilizada na autoria. A preparação aplica uma conversão única para a convenção Wave, incluindo colisão, rodas, câmeras e pontos de montagem. Para uma frente local +Z, uma rotação de 180° em Y é uma conversão possível. Não aplicar essa rotação novamente a um recurso já normalizado, nem reinterpretar toda malha importada como veículo.

Validar escala física com uma fixture de um metro e eixos assimétricos. As posições do chassi e dos hardpoints devem concordar com os dados de simulação. Recusar escalas negativas ou não uniformes em colisores dinâmicos até existir caminho explícito e testado de preparação.

Testar quaternion `[x,y,z,w]`, normal/tangent e orientação de face na importação. Uma malha que aparece corretamente de frente ainda pode ter eixos locais incompatíveis com esterço, retrovisor ou normal map.

## 4. IDs, hardpoints e integração do veículo

O asset de um carro expõe IDs lógicos estáveis para chassi, quatro rodas, volante, câmera do motorista e superfícies de retrovisores quando presentes. Um sidecar JSON liga esses IDs a nós do recurso e aos IDs da simulação.

Um nome glTF isolado não é prova suficiente de identidade. A preparação valida unicidade dos nomes usados pelo contrato ou resolve um identificador explícito em `extras`; grava a ligação resultante no manifesto. Não vincular rodas por índice de array que uma ferramenta de otimização possa reordenar.

O contrato distingue:

- Posição de fixação física da suspensão.
- Pivô visual da roda e seu eixo de rotação.
- Pivô do volante e razão visual de esterço.
- Origem da câmera e limites de movimento permitidos.
- Plano/superfície do retrovisor e sua câmera virtual.

Esses elementos têm transform local documentado, nunca correções dispersas em código. Um teste de importação verifica IDs obrigatórios, dimensões, eixos e distância entre hardpoint visual e físico. O teste visual inclui esterço total, compressão e expansão da suspensão, não apenas o carro parado.

## 5. Geometria e otimização verificável

Começar com GLB sem compressão geométrica especial. Otimizar quando carregamento, memória ou desenho representarem custo observado. Fixar versão e argumentos da ferramenta na receita.

`gltfpack` pode combinar malhas, podar nós e quantizar dados. As opções `-kn`, `-km` e `-ke` preservam certos nomes, materiais e extras; não garantem retenção de atributos personalizados desconhecidos. Fonte: [manual upstream](https://github.com/zeux/meshoptimizer/blob/master/gltf/README.md).

Por isso, a etapa de otimização deve:

1. Validar a entrada e guardar um inventário de IDs e transformações essenciais.
2. Executar uma receita específica para a classe do recurso: cidade estática e veículo articulado não têm as mesmas permissões.
3. Validar o GLB de saída e as extensões produzidas.
4. Revalidar hardpoints, materiais, dimensões, orientação e canais necessários.
5. Carregar o resultado no consumidor real e produzir uma captura comparável.
6. Comparar tamanho, tempo de carga, memória e custo gráfico antes de adotar a receita.

Extensões de compressão exigem prova de suporte na versão Filament fixada. O validador de formato não substitui esse teste. Instancing e simplificação também precisam preservar IDs de gameplay e não podem modificar colisores silenciosamente.

LOD visual não governa colisão física. Os materiais e hardpoints necessários devem sobreviver a todos os LODs aplicáveis. Não implementar sistema complexo de LOD antes de haver cenas suficientes para verificar transições e benefício.

## 6. Materiais, texturas e iluminação

O contrato distingue cor e dados: base color e emissive são interpretados com a codificação apropriada para cor; normal, roughness, metallic e occlusion são dados lineares conforme o material. Registrar canal, orientação e semântica de cada textura. Um normal map incorreto não deve ser compensado aumentando exposição.

Preservar fontes de material e parâmetros utilizados pelo jogo. Artefatos `.filamat` e arquivos de ambiente são derivados de uma versão conhecida das ferramentas Filament. A mesma família de build deve preparar e consumir esses recursos; não misturar material compilado por uma ferramenta recente com runtime antigo sem teste explícito.

Fontes e outputs de iluminação precisam registrar espaço de cor, orientação do ambiente e parâmetros de exposição usados na captura de referência. A transformação de um bake do Wave anterior não é automática. Atlas, UV adicionais, cores por vértice e atributos próprios devem ser inventariados antes de propor equivalência visual.

Reflexo de ambiente, reflexão de carroceria e retrovisor são recursos distintos. A imagem de um retrovisor depende de uma câmera/render target no runtime; ela não se torna funcional apenas porque o material é metálico. A comprovação visual usa objetos identificáveis atrás do carro e oclusões previsíveis.

## 7. Colisão e preparação para Jolt

Manter a geometria de colisão independente da malha detalhada. Para vias, a receita deve preservar lombadas, rampas, bordas e material de superfície. Para o veículo, usar primitivas ou compound convexo. Um parafuso visual não precisa gerar contato físico.

Validar triângulos degenerados, dimensões, winding, buracos inesperados e ligações de materiais antes da preparação. A remoção automática de dados defeituosos precisa aparecer no relatório, porque pode eliminar uma superfície dirigível.

O cache preparado por Jolt é derivado, não formato mestre. A documentação upstream alerta para incompatibilidades de serialização entre versões e configurações; ver [serialização de shapes](https://github.com/jrouwe/JoltPhysics/blob/master/Docs/Architecture.md#saving-shapes). A chave do cache inclui hashes da fonte, receita, versão/commit de Jolt, defines relevantes, plataforma/arquitetura quando aplicáveis e versão do preparador.

Ao encontrar cache incompatível, o ambiente de desenvolvimento reconstrói com diagnóstico. O pacote distribuído rejeita o recurso com mensagem clara; não tenta cozinhar uma cidade inteira inesperadamente na thread de apresentação.

## 8. Geração procedural, chunks e carga

Uma receita procedural recebe parâmetros explícitos, seed e versão do gerador. Ela não depende de hora atual, caminhos absolutos, ordem do filesystem ou randomização implícita de hashes. A mesma entrada deve produzir conteúdo equivalente e IDs estáveis; exigir igualdade byte a byte apenas quando o exportador também a garantir.

A saída inclui geometria, colisão, materiais de superfície, pontos de spawn e manifesto. O validador cruza as fronteiras: rua visível precisa de colisão correspondente, spawn precisa de área carregada e ID de superfície precisa existir.

No MVP, carregar um mapa finito completo. Preparar a organização por unidades de conteúdo sem implementar streaming antecipadamente. Quando streaming for necessário, separar três estados: bytes disponíveis, recurso pronto na GPU e colisão ativa. Um chunk não está jogável só porque sua fachada apareceu.

Jobs de arquivo/decodificação podem rodar em background; criação/destruição de recursos Filament passa pelo proprietário definido na arquitetura. Mutações do mundo físico ocorrem no limite de tick. Descarregar exige não haver consumidores, corpo ativo dependente ou comando pendente. Registrar falhas e latências de transição.

## 9. Manifesto e validação

Cada recurso preparado registra no mínimo ID, tipo, versão de schema, caminho relativo, tamanho, hash de conteúdo, dependências, fonte, receita e versões das ferramentas. Campos de plataforma existem somente quando alterarem a compatibilidade. Referências não resolvidas impedem a promoção do pacote.

JSON Schema valida estrutura, intervalos e enumerações. Validação semântica verifica existência de arquivos, IDs únicos, coerência entre arquivos, unidades, compatibilidade de materiais e extensões. Não declarar o asset aprovado apenas porque o JSON foi parseado.

Usar o [glTF Validator oficial](https://github.com/KhronosGroup/glTF-Validator) como uma etapa do pipeline. Falhas são bloqueantes; avisos são classificados e registrados, com justificativa específica para os aceitos. O relatório conserva ferramenta, versão, entrada e código de saída.

Arquivos referenciados devem permanecer sob as raízes de conteúdo autorizadas. O manifesto não busca URLs arbitrárias em runtime e não transforma `extras` em comandos executáveis. Scripts de geração são código revisado do projeto.

## 10. Critérios por marco

| Marco | Evidência de conteúdo necessária |
|---|---|
| M0 | Primitivas e fixture visual carregáveis sem acervo legado |
| M1 | Hatch fictício, quatro rodas identificadas e colisão alinhada |
| M2 | Primeiro conjunto de arte real, iluminação e retrovisores com capturas comparáveis |
| M3 | Recursos de UI/áudio preparados, IDs resolvidos e fallback explícito |
| M4 | Pacote reproduzível, licenças/origens inventariadas e carga verificada em máquina limpa |

Uma IA que modifica o pipeline entrega a receita, a identificação dos recursos afetados, o relatório de validação e evidência no consumidor real. Imagem de referência, render do Blender e screenshot do jogo são evidências diferentes e devem ser identificadas corretamente.

Não chamar um recurso de “migrado” quando só existir sua malha. Declarar quais partes foram preservadas: geometria, materiais, iluminação, colisão, animação, pontos de câmera e comportamento. A implementação de CLI prevista para acionar essas etapas está em [CLI](../engineering/CLI.md); nenhuma ferramenta `tools/wave.py` deve ser apresentada como existente antes de sua criação e verificação.
