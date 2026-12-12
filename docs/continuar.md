# Continuar

Estado curto. Atualize ao fim de cada PR ou sessão. Em outro computador: `scripts/setup` e depois `/retomar`.

## Trilhas vazias (2026-12-12, branch `feat/trilhas-disponiveis`)
- REQ-052: `GET /trilhas` (contagem de `montar_blocos` validados por tema e nível) e a tela do modo Montar só mostra
  trilhas com exercício no nível escolhido (com a contagem); nível sem nada avisa; se a consulta falhar, mostra todas.
- A faixa de feedback agora é fixa no rodapé (antes cobria o botão "Voltar às trilhas").
- Visto rodando no celular (API local em SQLite semeado fora do repo + `NEXT_PUBLIC_MODO_BLOCOS=1`). API: 264 passam.
- Falta: ligar a flag na Vercel (clique do dono) e gerar mais exercícios (variáveis, erros, avançado estão vazios).

## Design (2026-12-12, branch `feat/web-visual-duolingo`)
- Visual do web trocado para tema claro estilo Duolingo (Nunito, botões 3D, mascote cobrinha, faixa de feedback,
  tiles de progresso). Só estilo e marcação; `data-testid` mantidos, sem mudança de comportamento.
- Verificado: lint, vitest e build. NÃO verificado: e2e Playwright e as telas de exercício no navegador.
- Fora de escopo (exigiria REQ na SPEC): barra de progresso da lição, meta diária. Modo escuro também ficou de fora.

## Onde parei (2026-12-09, noite)
- PR #29 (`feat/prompt-montar-blocos`, commits 93d23a5 e 50a1b97) MESCLADO na `main` com CI verde: só o texto do prompt do
  `montar_blocos` em `apps/api/app/agent/loop.py`. A `main` já gera lote com o prompt novo (não precisa mais da branch).
  Este PR de docs (#30) é o seguinte; depois dele a `main` = último merge. Conferir com `git log origin/main`.
- Revisão de testes de REQ-047 a 051 FEITA: nada afrouxado (ver `docs/progresso.md`). DISP-003 (schema de evals alterado de
  forma aditiva) aguarda confirmação do dono.
- Tela do modo Montar vista rodando (API local em SQLite + `NEXT_PUBLIC_MODO_BLOCOS=1`); os servidores foram encerrados.
  Para rever: banco local semeado por script fora do repo, ou gerar no Neon e usar a API de produção.
- Ambiente local pronto neste computador: clone em `C:\Users\jorge\python-no-bolso`, venv 3.12, `.env` preenchido (Neon,
  Gemini, Groq). O código NÃO carrega o `.env` sozinho: exportar as variáveis no processo antes de `python -m app.cli ...`.
- Lote real no Neon (modelo `openai/gpt-oss-120b`, provedor groq; o flash-lite do Gemini deu 0/12 e o 3.5-flash dava 503):
  20 exercícios `montar_blocos` validados, sem duplicatas exatas: iniciante/strings 4; intermediário: condicionais 3,
  dicionários 3, funções 3, laços 3, listas 4. Vazios: variáveis e erros (alternativa de montagem quase sempre existe, REQ-048)
  e condicionais/iniciante (1 linha não comporta a condição). Arquivados (status `arquivado`, nada apagado): `a = 5; print(a)`,
  `else: print(...)`, 2x `print(x:=5)` e 3 duplicatas (2x `quadrado`, `range(5)`): 7 no total.
- Limites aprendidos: Groq 8000 tokens/min (429 em rajada: pausar 30 s entre combinações); no modo JSON do Groq a frase
  "confira com executar_python" no prompt gera JSON inválido (HTTP 400); o teste `test_req_021_...so_recebe_enums` proíbe o
  texto `range(3)` no prompt. `gerar_lote` não deduplica (DISP-002): conferir duplicatas depois de cada lote.
- Próximo, NESTA ORDEM:
  1. FEITO: #29 mesclado, a `main` gera com o prompt novo. Em outro computador: `git pull` na `main` antes de gerar.
  2. Ligar `NEXT_PUBLIC_MODO_BLOCOS` em produção (clique do dono na Vercel, exige redeploy) e rodar o e2e.
  3. Opcional: mais exercícios (mínimo 4 por combinação), duplicatas conferidas; variáveis/erros só se o prompt melhorar.
  4. Possível PR futuro: deduplicar no `gerar_lote` e proibir `:=`/`;` no validador (hoje só o prompt).
- Plano restante: 10/12 ligar a flag em produção + e2e, 11/12 explicações/enunciados (cortável), 12/12 evals reais,
  13/12 design, 14/12 congelar, 15/12 guia + vídeo, 17/12 entrega, 18 a 21/12 relatório individual.
## Estado atual (2026-12-04)
- Fase final: modo "Montar código" (tipo `montar_blocos`) atrás da flag `NEXT_PUBLIC_MODO_BLOCOS`. Tag `mvp-estavel` = produção antes dele.
- Feitos: PR #21 (correções), PR de modos (spec REQ-046 a 051). Próximo: testes novos, contrato aditivo, gerador, API, tela. Ver `docs/progresso.md`.

## Histórico (2026-11-26)
- Branch de trabalho: `ci/lint-testes-hooks` (ainda sem PR aberto na `main`).
- Testes escritos: 44 REQ mais o REQ-045 proposto. Já mesclados na branch atual (`tests/suite` é ancestral dela).
- Implementação em andamento por PRs; falhas de categoria A restantes são esperadas (ver `docs/reviews/estado-inicial-testes.md`).
- Decisões do contrato em `docs/decisoes-contrato.md` (vetos do usuário: D-06, D-12, D-14, D-17, D-23; D-11 e D-24 mantidas).
- PR 1 (docs, #4): SPEC, arquitetura, SECURITY.md e TRUST_PROXY. Aprovado.
- PR 2 (#5): `app.errors`, `app.db`, `app.models`, handler global e `/health`. Aprovado.
- PR 3 (#6): `GET /exercicios` e `device_id`. Aprovado.
- PR 4 (#7): `POST /respostas`. Aprovado.
- PR 5 (#8): `GET /progresso`. Aprovado.
- PR 6 (#9): rate limit e CORS. Aprovado.
- PR 7 (#10): sandbox (REQ-027), confirmado no CI Linux. Aprovado.
- PR 8 (#11): validador. Aprovado.
- PR 9 (`feat/api-loop-agente`): `app/agent/loop.py` (REQ-019 a 023, 025, 028, 029), `app/agent/provedores.py` (Gemini e Groq
  reais, ainda não exercitados com chave), `app/config.py` (`carregar_provedor`) e `app/cli.py` (`gerar_lote`; comando
  `python -m app.cli gerar ...`). `gerar_lote` não deduplica exercícios idênticos. 
  PR 10 (`feat/cli-listar-modelos`): `python -m app.cli modelos` lista modelos do provedor (chave só no header, erro só com tipo e
  HTTP); `GeminiProvider` remove o prefixo `models/` do `MODEL_NAME`; motivo de falha do provedor inclui o status HTTP.
  Geração real validada (3/3 aprovados) com `gemini-3.1-flash-lite`. `gemini-2.5-flash` e `-flash-lite` dão 404 com a chave atual;
  `gemini-flash-latest` deu 503. O `.env` do usuário deve usar um modelo que responda 200.
  PR 11 (#16): explicador e `POST /explicacoes`, mesclado. PR 12 (`feat/api-migracoes`): Alembic (0001), `semear-e2e` e Dockerfile roda `alembic upgrade head`.
  Faltam: front, evals com modelos reais, deploy (Neon, Render, Vercel), README, vídeo.

## Sessão 2026-11-30
- Mesclados: #16 (explicador), #17 (Alembic, semear-e2e), #18 (front). #3 a #14 fechados (já estavam na `main`).
- Evals reais rodados com 2 modelos Gemini (`evals/results/2026-11-30-gemini`); Groq indisponível, voltar depois (bloco comentado em `evals/models.yaml`).
- Falta: deploy (Render Postgres + API, Vercel com Root Directory `apps/web`), `DATABASE_URL` no `.env`, gerar estoque de exercícios no banco de produção, vídeo, ensaio.
- Datas: congelar em 14/12; entrega 17/12.

## Pendências
- Testes de memória e fork bomb rodando no CI em Linux (D-23): confirmar que não ficam `skipped`.
- Conferir o `package-lock.json` (dependências inesperadas).
- Abrir os PRs na `main`; mínimo de 2 PRs por pessoa.
- Ambiente local: o venv da API está em Python 3.13; o projeto e o CI usam 3.12 (apagar `apps/api/.venv` e rodar `scripts/setup`).

## Próximos passos
1. `/construir` (começa pelo PR de documentação do SPEC).
2. `/revisar` a cada 2 ou 3 PRs; depois `/corrigir`.
3. Sessão de testes separada: `scripts/worktree-testes` e `/testar <requisitos>` na pasta `../python-no-bolso-testes`.

## Datas
- 14/12: congelar funcionalidades.
- 17/12: entrega e apresentação.
