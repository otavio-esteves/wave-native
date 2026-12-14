# Gol 1000 · Cabine, pintura e ópticas

**12 de dezembro de 2026 · Linux · Filament Vulkan · 1920 × 1080**

Cada par compara o [Gol que estava no pátio](GOL_MATERIAIS.md) com a nova revisão. A posição do carro, a câmera, a luz do pátio e a exposição são iguais dos dois lados. Na cabine, mudaram também o balanço de branco, a curva das sombras e a oclusão de ambiente.

[Cabine em 1080p](images/gol-fidelidade/cabine.jpg) · [Exterior em 1080p](images/gol-fidelidade/gol.jpg) · [Fonte e receitas](../../assets/gol/README.md)

## Vista do motorista

As pranchas [2](../references/primary/Pasted%20image%20%282%29.png), [12](../references/primary/Pasted%20image%20%2812%29.png) e 22 de `docs/references/primary/` mostram um painel grafite, uma borda fina ao redor das saídas de ar e uma faixa estreita de chapa vermelha no montante. No modelo anterior, a luz do céu deixava os plásticos azulados e os aros das saídas de ar pareciam soltos.

O painel e o volante agora têm grão e rugosidade próprios. As aletas, os cursores da ventilação e a tampa do rádio entram em recessos da moldura. O quadro ganhou uma aba curva sobre o velocímetro. As hastes da coluna têm pontas estriadas e símbolos. A guarnição interna encosta no quebra-vento, e o forro perfurado contorna o suporte do retrovisor. O ponto de vista do motorista foi preservado.

![Vista do motorista na baia e detalhe do painel ao sol, antes à esquerda e agora à direita](images/gol-fidelidade/painel.jpg)

## Bancos, portas e console

A prancha 2 e as referências locais 63 e 65 orientaram o perfil dos encostos, o desenho do tecido e a separação dos materiais. As laterais dos bancos ficaram mais retas na altura dos ombros. O tecido central tem listras finas alinhadas ao assento e ao encosto. Nas abas, uma trama mais fechada reduz o brilho. Um vivo acompanha a borda onde os tecidos se encontram.

A porta combina vinil escuro, forro cinza, moldura da maçaneta e manivela com roseta. Os cintos passam pelas guias das colunas. No console, a coifa tem dobras de borracha que acompanham a inclinação da alavanca. O freio de mão ganhou uma base, anéis e nervuras na empunhadura.

![Porta, console, banco do passageiro e banco traseiro, antes e agora](images/gol-fidelidade/bancos.jpg)

## Vermelho, chapa e acabamento externo

As [vistas de estúdio](../references/primary/Pasted%20image.png) e as imagens 4, 6, 10, 18, 21 e 66 orientaram o vermelho, o reflexo no ombro da porta e o acabamento em preto. A tinta conserva mais vermelho na sombra da baia. Os frisos terminam antes dos arcos de roda e têm pontas inclinadas. A calha do teto, as fechaduras, o lavador traseiro e as inscrições na tampa aparecem nas vistas próximas.

Na primeira integração, o retrovisor e o volante desapareciam por trás do para-brisa em certos ângulos. A comparação na mesma pose isolou o problema nos materiais opacos da cabine que receberam um ajuste extra de reflexão. Essas peças voltaram a usar o modelo padrão de metal e rugosidade do glTF.

![Frente e traseira ao sol e dianteira na sombra da baia, antes e agora](images/gol-fidelidade/exterior.jpg)

## Luzes e instrumentos

A grade tem sete lâminas, fundo escuro e emblema em relevo. Os prismas do vidro distribuem o brilho do farol em faixas. A seta tem uma câmara clara e um retorno âmbar. Na cabine, a máscara de iluminação acompanha a tinta do mostrador e as janelas do hodômetro. O efeito é discreto à luz do dia.

![Na versão nova, instrumentos e faróis com o interruptor desligado à esquerda e ligado à direita](images/gol-fidelidade/luzes.jpg)

## Verificação local

O ensaio leu a saída de [Yard](../../src/render/yard.cpp) em alvo fora da janela, na qualidade padrão, com poses estáticas e rodas a 0,284 m do chão. A exposição usa 1/125 s, ISO 100, f/8,5 na cabine e f/12 no exterior. As imagens receberam apenas recorte, redução, legenda e compressão JPEG. As duas versões foram capturadas na Intel HD Graphics 4400 com Mesa 25.0.7 no Debian 13. A Radeon R7 M260 travou ao inicializar algumas capturas auxiliares. O Mesa avisa que o suporte Vulkan em Haswell é incompleto.

Foram 13 vistas comuns e mais cinco na versão nova, com volante esterçado e os dois estados do interruptor. O ponteiro foi conferido em repouso e com velocidade de 13,8889 m/s na pose. A tabela usa metros para X e Z, radianos para os ângulos e o número do quadro dentro de cada pose.

| Vista | X, Z | Rumo | Giro da câmera | Inclinação | Zoom | Quadro |
| --- | --- | --- | --- | --- | --- | --- |
| Motorista na baia | 0, 17 | 0 | 0 | 0 | 1 | 7 |
| Painel ao sol | 0, −8 | −0,78 | −0,38 | −0,24 | 1,26 | 7 |
| Porta do passageiro | 0, 17 | −0,5 | −1,19 | −0,43 | 1 | 7 |
| Bancos | 0, −8 | −0,7 | −2,5 | −0,36 | 1 | 7 |
| Frente ao sol | 2, −9 | −2,12 | −2,42 | −0,106 | 1,44 | 9 |
| Traseira | 3, −9 | −0,45 | 0,74 | −0,106 | 1,38 | 8 |
| Frente na baia | 4, 17 | −1,8 | −2,48 | −0,2 | 1,31 | 8 |
| Instrumentos com e sem luz | 0, −8 | 0,31 | 0,05 | −0,17 | 1,8 | 5 |
| Faróis acesos e apagados | 3, −8 | −1,75 | 3,14159 | −0,086 | 1,52 | 5 |

- `python3 tools/wave.py build` produziu o mesmo GLB do ensaio de integração, byte a byte. O arquivo passou de 40.771.928 para 43.418.104 bytes. Os prefixos SHA-256 são `6121bce8` e `390865ea`. [Manifesto](../../assets/gol/manifest.json)
- O glTF Validator 2.0.0-dev.3.10 registrou 458.947 triângulos, zero erros e zero avisos tanto na fonte quanto no GLB. A revisão anterior tinha 421.487 triângulos. Na inspeção geométrica local, as faces com normal média contrária à orientação dos vértices caíram de 297 para 45. Três triângulos de área quase nula já existiam no volante.
- `sha256sum -c assets/gol/inputs.sha256` conferiu 88 entradas. As três receitas de impressão reproduziram os 24 PNGs em pasta separada com Pillow 13.0.0, NumPy 2.5.5 e DejaVu. Os cinco testes de `python3 tools/wave.py test` passaram.

O ensaio foi repetido em dois lotes de nove vistas. No primeiro lote os pixels coincidiram. No segundo, com outra ordem de quadros, a diferença máxima por canal RGB foi de 2 em 255.

A cor é uma aproximação visual sob a luz do pátio. O capô ainda pode refletir uma área grande do céu e há pontos claros no refletor com o farol apagado. O facho no piso segue pendente. A estabilidade das tramas e o custo de renderização em movimento precisam de avaliação em uma sessão de condução. O ensaio não cobre Windows.
