# Continuar

Estado curto. Atualize ao fim de cada PR ou sessão. Em outro computador: `scripts/setup` e depois `/retomar`.

## Design (2026-12-12, branch `feat/web-visual-duolingo`)
- Visual do web trocado para tema claro estilo Duolingo (Nunito, botões 3D, mascote cobrinha, faixa de feedback,
  tiles de progresso). Só estilo e marcação; `data-testid` mantidos, sem mudança de comportamento.
- Verificado: lint, vitest e build. NÃO verificado: e2e Playwright e as telas de exercício no navegador.
- Fora de escopo (exigiria REQ na SPEC): barra de progresso da lição, meta diária. Modo escuro também ficou de fora.

## Onde parei (2026-12-08, sessão encerrada)
- `main` = eb9f7eb. Mesclados e com CI verde: #21 a #24, #25 (API do modo Montar), #26 (docs) e #27 (tela do modo
  Montar: trilhas, blocos, nova linha, indentar, desfazer, limpar, correção por linha com dica). Tag `mvp-estavel` =
  produção antes do modo Montar código. Produção intacta; a flag `NEXT_PUBLIC_MODO_BLOCOS` segue desligada.
- A tela NÃO foi vista rodando no navegador (só testes, lint e build). Antes de ligar a flag: subir API + banco
  semeado e abrir com `NEXT_PUBLIC_MODO_BLOCOS=1`.
- Nada em andamento. `.env` local ainda sem `DATABASE_URL`, `MODEL_PROVIDER` e `MODEL_NAME` (chaves Gemini/Groq ok).
- Próximo (09/12), lote real no Neon, NESTA ORDEM:
  1. Subagente revisor (só leitura) confere se algum teste de REQ-047 a 051 foi afrouxado: git log/diff de
     `test_montar_blocos_*` e `montagem.test.ts` (asserção removida, skip, xfail, condição mais frouxa). O commit
     `09efb9e` já foi explicado. Só depois disso gerar o lote.
  2. Gerar o lote real (`python -m app.cli gerar ...`, tipo `montar_blocos`), por tema e nível; revisar os aprovados.
     O validador executa até 400 montagens alternativas por exercício (1 s cada): leva alguns segundos por exercício.
- Plano restante: 10/12 ligar a flag em produção (clique do dono, exige redeploy) + e2e, 11/12 explicações/enunciados
  (cortável), 12/12 evals reais, 13/12 design, 14/12 congelar, 15/12 guia + vídeo, 18 a 21/12 relatório individual.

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
