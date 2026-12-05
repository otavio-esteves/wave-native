# 0006 — Primeiro pátio jogável no Linux

**Decisão de 04/12/2026.** Priorizar um teste local com o Gol legado e um pátio fechado no Linux x86-64. Windows e Android são os próximos destinos. O preset gráfico desta fatia usa X11/XWayland e Vulkan. Os tipos de entrada e pose são C++20. A simulação e o cenário headless podem ser compilados sem SDL3 ou Filament.

O pátio usa o SDK binário Linux do Filament 1.56.0, commit `003e5005713cba55cbd3f3a423c472000b96b868`. As ferramentas do candidato 1.81.1 exigiram GLIBC_2.43 no sistema de desenvolvimento com glibc 2.41. O SDK gráfico usa libc++ em sua fronteira privada. SDL3 vem do pacote Debian 3.2.10+ds-1. O build verifica os arquivos baixados de Filament, Jolt 5.7.0 e nlohmann/json 3.12.0 por SHA-256. Os checksums e as opções de compilação estão nas declarações CMake de cada dependência. O [catálogo](../../deps/catalog.json) conserva os candidatos do planejamento.

A malha visual vem do Gol do Wave. A calibração de chassi, motor, pneus e suspensão é inicial. A geometria física do pátio e a configuração do carro estão no código da simulação. O teste headless usa um cenário JSON que identifica esses recursos por IDs fixos. A primeira sessão usa teclado e câmera externa. Os testes são executáveis C++ registrados no CTest. Portes, loaders para múltiplos veículos/mapas e menus podem evoluir após avaliar o carro no pátio.
