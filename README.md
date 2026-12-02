# Python no Bolso

App web mobile-first para praticar lógica de Python em tempo picado.

**Para quem:** dev júnior em busca de vaga que estuda na fila e no ônibus, muitas vezes só com o celular, e precisa manter a lógica afiada sem digitar código.
**Como:** exercícios de 4 tipos (prever a saída, completar a lacuna, ordenar linhas, achar o bug) resolvidos só com toques. Um agente de IA gera os exercícios, e eles só entram no banco depois de **validados por execução real do código**. Quem errou pode pedir "explicar meu erro".

- Demo: https://python-no-bolso.vercel.app (API: https://python-no-bolso-api.onrender.com/health)
- Regras e comandos: [CLAUDE.md](CLAUDE.md) · Requisitos (EARS): [SPEC.md](SPEC.md) · Arquitetura: [docs/arquitetura.md](docs/arquitetura.md) · Segurança: [SECURITY.md](SECURITY.md)

## Onde está a IA
- **Gerador** (`apps/api/app/agent/loop.py`): loop escrito por nós, sem framework. Tools, modelo e limite de passos explícitos, um log por passo. Só recebe valores de enum (tipo, nível, tema). A única tool é `executar_python`, rodada em sandbox.
- **Validador** (`app/validador.py`): reexecuta o código e confere schema, saída e unicidade. A afirmação do modelo nunca basta.
- **Explicador** (`app/agent/explicador.py`): recebe só o id do exercício e índices numéricos, **sem tools**. Se falhar ou passar de 5 s, volta a explicação armazenada.
- **Provedores** (`app/agent/provedores.py`): Gemini e Groq (tier gratuito) atrás de uma interface única.

## Defesa contra prompt injection
Texto do usuário é dado, nunca instrução: a API só aceita números inteiros como resposta, o gerador só recebe enums e qualquer agente que veja dados do usuário não tem tool de execução. Testes em `apps/api/tests/test_prompt_injection.py` (REQ-036 a 038).

## Evals
`evals/` roda a mesma bateria em 2 ou mais modelos e compara a ação (aprovado, rejeitado, tools chamadas). O CI roda a versão determinística; com modelos reais, ver [evals/README.md](evals/README.md). Rodada real de 30/11/2026 (10 casos por modelo, Gemini; Groq fica para depois): `gemini-3.1-flash-lite` aprovou 5/10 e `gemini-3.5-flash-lite` 8/10. As reprovações vêm do validador por execução (ordem de linhas ambígua, bug que não falha) e de erros HTTP do provedor (cota), exatamente o que o loop existe para barrar. Detalhes em [evals/results/2026-11-30-gemini](evals/results/2026-11-30-gemini/resumo.md).

## Stack
Next.js (Vercel) · FastAPI + SQLAlchemy + Alembic · Postgres (Neon) · CI no GitHub Actions (ruff, pytest, Vitest, build, evals determinísticos, gitleaks) · Husky no pre-commit.

## Rodando localmente
`scripts\setup.ps1` (Windows) ou `scripts/setup.sh`, depois preencha o `.env`. API: `cd apps/api && .venv/Scripts/python -m alembic upgrade head && .venv/Scripts/python -m uvicorn app.main:app`. Web: `npm run dev:web`. Testes: `pytest` na API, `npm run test:web`, `npm run e2e:web` (com `python -m app.cli semear-e2e --so-prever-saida`). Gerar exercícios: `python -m app.cli gerar --tipo prever_saida --nivel iniciante --tema variaveis --minimo 5`.

## Rodando em outro computador
1. Instale Git, Node 22 e uv (Docker é opcional). `scripts/doctor` diz o que falta.
2. `git clone <repo>` (branch `main`).
3. Rode `scripts\setup.ps1` (Windows) ou `scripts/setup.sh` (Linux/macOS); ele cria o `.env` a partir do `.env.example`.
4. Preencha no `.env` as variáveis que o setup listar como vazias (chaves e banco; nunca commitar).
5. Para a sessão de testes: `scripts/worktree-testes`. Depois abra o Claude Code e rode `/retomar`.

## Variáveis de ambiente: `TRUST_PROXY`
O rate limit por IP (REQ-040) usa o IP da conexão. Atrás de proxy ou balanceador (Render, Fly), esse IP seria sempre o do proxy,
e todos os usuários dividiriam o mesmo limite. Nesse caso defina `TRUST_PROXY=1` para ler o IP real de `X-Forwarded-For`.
- **Padrão:** vazio (desligado). Use assim em desenvolvimento local.
- **Risco:** com `TRUST_PROXY=1` sem proxy confiável na frente, qualquer cliente forja `X-Forwarded-For` e escapa do limite por IP.
  Ligue só quando a API estiver realmente atrás de um proxy que sobrescreve esse header.
- Veja também [SECURITY.md](SECURITY.md) e o `.env.example`.
