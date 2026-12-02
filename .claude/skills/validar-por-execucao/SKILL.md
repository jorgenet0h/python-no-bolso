---
name: validar-por-execucao
description: Use ao criar ou mudar qualquer tipo de exercício, gerador, validador ou correção. Garante que nada que o modelo afirma entra no banco sem execução real (CLAUDE.md, regra 3).
---

# Validar por execução

1. O modelo só escreve enunciado e solução. Tudo que for derivável (blocos, saída, gabarito) é calculado por código nosso.
2. O validador (`apps/api/app/validador.py`) executa a solução no sandbox (`app/sandbox.py`) e compara a saída real com a afirmada. Divergiu: rejeita e registra o motivo.
3. Exercício com mais de uma resposta razoável é rejeitado (ver REQ-026).
4. A correção das respostas do usuário compara com o gabarito. O que o usuário envia nunca é executado.
5. Texto do usuário é dado, nunca instrução (regra 6): o gerador só recebe enums.
6. Novo tipo: acrescentar de forma aditiva em `evals/exercicio.schema.json` e no contrato, com testes novos em arquivos novos. Nunca editar testes existentes.

Prova no repositório: `apps/api/tests/test_req_validacao.py`, `test_sandbox_adversarial.py`.
