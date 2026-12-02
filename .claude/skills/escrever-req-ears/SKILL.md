---
name: escrever-req-ears
description: Use ao acrescentar ou mudar comportamento. A SPEC.md (EARS) é a fonte da verdade e muda no mesmo PR do código (CLAUDE.md, regra 1).
---

# Escrever requisito em EARS

Formatos usados em `SPEC.md`:
- Ubíquo: "O sistema deve <resposta>."
- Evento: "Quando <gatilho>, o sistema deve <resposta>."
- Condição: "Se <situação indesejada>, então o sistema deve <resposta>."
- Proibição: "O sistema não deve <resposta>."

Regras: um REQ-NNN por comportamento, numeração sequencial, testável por um teste.
Depois: escreva o teste em arquivo novo (`test_req_NNN_*.py`), atualize `docs/rastreabilidade.md` e cite o REQ no PR.
