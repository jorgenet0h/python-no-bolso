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
- **feat/api-gerador-montar-blocos (06/12):** `app/blocos.py` (tokenize, iscas fixas, candidato),
  validação por execução com prova de unicidade (`validador._validar_montar`), `gerar_montagem` (troca iscas
  ruins), loop aceita `montar_blocos` (`TIPOS_GERADOR`; `TIPOS` intacto). 26 testes novos; API 229 passam, 2 pulados.
  Commits de teste separados: `96b4fac` (testes antes do código) e `09efb9e` (correção de dados e do helper,
  autorizada; nenhuma asserção enfraquecida).
- **feat/api-montar-blocos-correcao (07/12):** `GET /exercicios` não devolve a solução de `montar_blocos`, aceita
  `tipo=montar_blocos` e deixa o tipo fora de "Todos"; `POST /respostas` corrige linha a linha pelo texto dos blocos
  (`correcao.corrigir_montagem`), com `linhas` e `dica` fixas, sem executar nada. Spec do REQ-049 detalhada.
  Teste novo `test_montar_blocos_api.py` (commit `cd49497`, antes do código); nenhum teste existente editado.
  API: 259 passam e 2 pulados.
- **feat/web-tela-montar-codigo (08/12):** tela do modo Montar atrás da flag: lista de trilhas (tema) com escolha de
  nível, toque nos blocos, nova linha, indentar, desfazer, limpar, correção por linha com dica (REQ-049 a 051).
  Lógica pura em `lib/montagem.ts`, tela em `app/montar-codigo.tsx`, `obterMontagem`/`responderMontagem` em `lib/api.ts`.
  Teste novo `montagem.test.ts` (commit `42014ec`, antes do código); nenhum teste existente editado. Web: 29 passam.
- **feat/prompt-montar-blocos (09/12, PR #29):** prompt do `montar_blocos` com a contagem de blocos (chamada de 1 argumento = 1
  bloco; `range(1, 6)` estoura o limite de 8), proibição de `;`, de corpo na mesma linha e de `:=`, exemplos e regra de `>`/`<`
  para condicionais. Antes: 0/12 (gemini-3.1-flash-lite) e 2/7 com truques de estilo (gpt-oss-120b). Depois: condicionais 3/8;
  variáveis 0/9 (montagem alternativa, REQ-048). A/B no Groq: a frase "confira com executar_python" dava HTTP 400 em 4 de 6
  chamadas. Só texto do prompt; spec e validador não mudam. API: 259 passam e 2 pulados.
- **Lote real (09/12, só dados no Neon):** 20 exercícios `montar_blocos` validados (detalhes em `docs/continuar.md`); 7
  arquivados por estilo ruim ou duplicata. Nenhuma linha de código nem de teste mudou.

## Travas antes do lote real no Neon (09/12)
1. PR de 07/12 mesclado: a API não entrega `codigo` de `montar_blocos` ao cliente e `montar_blocos` fica fora do
   filtro "Todos" do `GET /exercicios`.
2. **FEITA (09/12):** revisão (só leitura) de `test_montar_blocos_*`, `montagem.test.ts` e `modos.test.ts` contra a tag
   `mvp-estavel`: nenhum skip, xfail, `.only` ou `.todo`; só inclusões em `contrato.py`, `contrato.ts` e `modos.test.ts`;
   `test_montar_blocos_api.py` e `montagem.test.ts` nunca foram editados depois de criados; a única remoção é o
   `09efb9e` (dados e helper, asserções mantidas). Resíduo: o caso de atribuições independentes antes de prints
   mudou de programa (`x=3`, `y=4`, `for`), mas testa a mesma regra. `evals/exercicio.schema.json` foi alterado de
   forma aditiva (ver DISP-003).

## Limitações conhecidas
- Explicações geradas não são validadas (uma citou a linha errada). Correção cortável.
