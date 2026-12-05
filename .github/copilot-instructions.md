# Instruções para GitHub Copilot

Leia e siga [AGENTS.md](../AGENTS.md), a fonte única das instruções de agentes neste
repositório. Consulte [STATE](../docs/planning/STATE.md) e a especificação do domínio
afetado antes de implementar.

Este arquivo apenas encaminha para o contrato principal. Não crie regras concorrentes
aqui. Confirme em [docs/commands.json](../docs/commands.json) quais comandos já existem;
o pacote inicial não contém o runtime nem `tools/wave.py`.
