# Progresso

Números da suíte e andamento por PR. O estado curto da sessão fica em `docs/continuar.md`.

## Linha de base (2026-12-02, tag `mvp-estavel` em fd52512)
| Camada | Resultado |
|---|---|
| API (pytest) | 191 passam, 2 pulados (memória e fork bomb: só Linux) |
| Ruff | limpo |
| Web (Vitest) | 8 passam |
| Evals determinísticos | gemini-3.1-flash-lite 10/10; gemini-3.5-flash-lite 6/10 |
| Produção | `/health` ok com banco; site 200 |

## Log por PR
- **chore/correcoes-pequenas (03/12):** `prepare` do husky tolerante; Demo no README; CI roda `test:web`;
  DISP-002 recuperada em `docs/disputas.md`; rastreabilidade do REQ-045; congelamento em 14/12;
  `.claude/skills` com 2 skills. O log por passo do loop é o REQ-020 (teste `test_req_020_log_estruturado_por_passo`);
  o REQ-023 é a troca de provedor por configuração.
- **feat/web-modos (04/12):** menu de modos atrás de `NEXT_PUBLIC_MODO_BLOCOS` (desligada: app idêntico);
  spec EARS REQ-046 a 051 (`montar_blocos`); `apps/web/lib/modos.ts` e teste novo `modos.test.ts`.
  Web: 10 testes passam.
- **feat/api-contrato-montar-blocos (05/12):** tipo `montar_blocos` no `exercicio.schema.json` (aditivo),
  `contrato.py`/`contrato.ts` (constantes e exemplo), 12 testes novos. Sem migração de esquema; job `api-postgres` no CI.
  API: 203 passam e 2 pulados.

## Limitações conhecidas
- Explicações geradas não são validadas (uma citou a linha errada). Correção cortável.
