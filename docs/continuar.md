# Continuar

Estado curto. Atualize ao fim de cada PR ou sessão. Em outro computador: `scripts/setup` e depois `/retomar`.

## Onde parei (2026-12-07)
- `main` = 8fae6a3. Mesclados e com CI verde: #21 a #24 e #25 (API do modo Montar: `GET /exercicios` sem `codigo` de
  `montar_blocos`, filtro `tipo=montar_blocos`, fora do "Todos"; `POST /respostas` corrige linha a linha).
  Tag `mvp-estavel` = produção antes do modo Montar código. Produção intacta.
- Contrato da API para a tela (aprovado): resposta é lista de linhas `[nível, índice de bloco, ...]` (só inteiros,
  nível 0 a 3, cada bloco uma vez). Retorno: `{correta, explicacao, linhas: [bool por linha enviada], dica: str|null}`.
  `GET /exercicios?tipo=montar_blocos[&tema=..&nivel=..]` traz `opcoes` = blocos e `codigo` nulo.
- Próximo (08/12): PR da tela do modo Montar, branch `feat/web-tela-montar-codigo`: lista de trilhas (um tema cada,
  REQ-050), toque nos blocos, nova linha, indentar, desfazer, limpar (REQ-051), envio e feedback por linha com dica
  (REQ-049). Atrás da flag `NEXT_PUBLIC_MODO_BLOCOS` (desligada = app idêntico). Testes novos antes, em commit separado.
- Travas antes do lote real no Neon (09/12): o subagente revisor (só leitura) confere se algum teste de REQ-047 a 051
  foi afrouxado (git log/diff de `test_montar_blocos_*`: asserção removida, skip, xfail, condição mais frouxa). O commit
  `09efb9e` já foi explicado. Não gerar lote real antes disso.
- Atenção: o validador executa até 400 montagens alternativas por exercício (1 s de timeout cada).
- Plano restante: 09/12 lote real + revisão, 10/12 ligar a flag em produção (clique do dono, exige redeploy) + e2e,
  11/12 explicações/enunciados (cortável), 12/12 evals reais, 13/12 design, 14/12 congelar, 15/12 guia + vídeo,
  18 a 21/12 relatório individual.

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
