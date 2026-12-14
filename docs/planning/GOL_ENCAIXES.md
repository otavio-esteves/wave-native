# Gol 1000 · Encaixes das ópticas e das portas

**12 de dezembro de 2026 · Linux · Filament Vulkan · 1920 × 1080**

Na vista baixa, a folga entre o capô e o farol deixava ver as árvores do outro lado do carro. Na vista de cima, a borda do pisca atravessava o para-lama. A imagem da esquerda usa o [modelo anterior](GOL_FORMA.md). A da direita usa a nova geometria, com a mesma câmera e a mesma iluminação em cada par.

![O farol direito aceso e o esquerdo apagado, antes e depois do ajuste do capô, da grade e das lentes](images/gol-ajuste/encaixe.jpg)

## Encontro do capô com as luzes

O detalhe do farol na [prancha de estúdio](../references/primary/Pasted%20image.png) orientou o contorno da abertura. A chapa agora dobra para dentro acima e abaixo das lentes. Os aros, as borrachas, os refletores e os vidros acompanham a mesma curva até a lateral. A junta do capô alcança o encontro do farol com o pisca. As lâminas superior e inferior da grade ficam alinhadas à moldura. O refletor e o relevo do vidro também receberam ajustes para a vista apagada.

![De perfil e de cima, a lente âmbar encaixada no retorno da chapa](images/gol-ajuste/pisca.jpg)

## Portas e frisos

A linha de cada porta atravessa os vincos e encontra os cortes do friso. A soleira cobre a faixa de borracha que aparecia por baixo da porta. A maçaneta e o miolo da fechadura ficam alinhados ao rebaixo. As juntas são visuais e as portas permanecem fixas.

![Juntas, maçaneta e soleira antes e depois](images/gol-ajuste/portas.jpg)

[Ver o carro inteiro em Full HD](images/gol-ajuste/gol.jpg)

## Verificação

- O ensaio local usou a vista principal do Filament na Radeon R7 M260 com Mesa RADV 25.0.7. Para os detalhes, uma câmera de diagnóstico com campo vertical de 24° apontou para a óptica a 0,632 m do chão, 0,592 m de cada lado do centro e 1,875 m à frente da origem do veículo. O ensaio leu o sexto quadro de cada pose. As imagens receberam recorte, redução e legenda.
- As distâncias até o alvo foram 1,02 m na vista com luz acesa, 0,88 m na vista de baixo, 0,80 m no perfil e 0,96 m na vista superior. A lateral e o carro inteiro usam a câmera do jogo, respectivamente com zoom 1,8 e 1,45. A câmera e a física do jogo permaneceram iguais às da etapa anterior.
- `python3 tools/wave.py build` produziu um GLB idêntico ao empacotamento separado. O SHA-256 passou de `cc8ee45d` para `ed148d4f` em prefixos de oito dígitos. O [manifesto](../../assets/gol/manifest.json) identifica a revisão completa. `sha256sum -c assets/gol/inputs.sha256` conferiu as 81 entradas.
- Os cinco testes de `python3 tools/wave.py test` passaram. O glTF Validator 2.0.0-dev.3.10 registrou 421.487 triângulos e zero erros ou avisos na fonte e no GLB. A verificação local da dianteira também conferiu a orientação das faces em relação às normais e a área dos triângulos na região das ópticas.

O reflexo do céu ainda ocupa boa parte da metade inferior do farol apagado em alguns ângulos. Os faróis continuam sem facho no piso. As capturas cobrem poses estáticas no Linux.
