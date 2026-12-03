# Continuar

Estado curto. Atualize ao fim de cada PR ou sessão. Em outro computador: `scripts/setup` e depois `/retomar`.

## Onde parei (2026-12-06)
- Branch `feat/api-gerador-montar-blocos` (PR de 06/12): gerador montar_blocos pronto e com suítes verdes
  (API 229 passam, 2 pulados; evals e web iguais). Commits: testes `96b4fac`, correção de dados/helper `09efb9e`, código.
- Falta: CI verde no PR, mesclar. Depois, PR de 07/12: API (1) não entrega `codigo` de montar_blocos ao cliente,
  (2) exclui montar_blocos do filtro "Todos", (3) correção linha a linha com dica (REQ-049), comparando por TEXTO
  do bloco (blocos de texto igual são intercambiáveis). Testes antes do código, em commit separado.
- Travas antes do lote real no Neon (09/12): PR de 07/12 mesclado; revisor confere se teste de REQ-047 a 051 foi
  afrouxado. Não gerar lote real antes disso.
- Atenção: `app/validador.py` executa até 400 montagens alternativas por exercício (timeout de 1 s cada); o lote real
  pode levar alguns segundos por exercício.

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
