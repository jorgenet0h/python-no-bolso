"""CLI administrativa (REQ-024): a geração em lote só acontece aqui, nunca por requisição de usuário.

Uso:  python -m app.cli gerar --tipo prever_saida --nivel iniciante --tema variaveis --minimo 5
"""

import argparse
import sys

from sqlalchemy import func, select

from app import sandbox
from app.agent.loop import gerar
from app.db import SessionLocal
from app.errors import ErroDominio
from app.models import Exercicio
from app.semente import SEMENTE_E2E

TENTATIVAS_POR_UNIDADE = 3  # no máximo `minimo` x 3 execuções por lote (D-21)


def _estoque(tipo: str, nivel: str, tema: str) -> int:
    with SessionLocal() as sessao:
        return sessao.scalar(
            select(func.count()).select_from(Exercicio).where(
                Exercicio.status == "validado", Exercicio.tipo == tipo,
                Exercicio.nivel == nivel, Exercicio.tema == tema)) or 0


def gerar_lote(tipo: str, nivel: str, tema: str, minimo: int, provedor, executor=None) -> dict:
    """Gera até o estoque validado de (tipo, nivel, tema) chegar a `minimo`. Estoque já no mínimo:
    não chama o modelo. Devolve um resumo {estoque, execucoes, aprovados}."""
    executor = executor or sandbox.executar
    execucoes = aprovados = 0
    limite = max(minimo, 0) * TENTATIVAS_POR_UNIDADE
    while _estoque(tipo, nivel, tema) < minimo and execucoes < limite:
        execucoes += 1
        if gerar(tipo, nivel, tema, provedor=provedor, executor=executor).status == "aprovado":
            aprovados += 1
    return {"estoque": _estoque(tipo, nivel, tema), "execucoes": execucoes, "aprovados": aprovados}


def semear_e2e(so_prever_saida: bool = False) -> int:
    """Cria 1 exercício de cada tipo para o e2e (D-31); com `so_prever_saida`, só o prever_saida
    (o e2e sorteia sem filtro e assume opção certa = índice 1). Idempotente."""
    criados = 0
    with SessionLocal() as sessao:
        for tipo, base in SEMENTE_E2E.items():
            if so_prever_saida and tipo != "prever_saida":
                continue
            existe = sessao.scalar(select(func.count()).select_from(Exercicio).where(
                Exercicio.tipo == tipo, Exercicio.nivel == "iniciante", Exercicio.tema == "variaveis",
                Exercicio.enunciado == base["enunciado"], Exercicio.status == "validado"))
            if existe:
                continue
            por_opcao = {str(i): f"A opção {i} não é a certa." for i in range(len(base["opcoes"]))}
            sessao.add(Exercicio(
                tipo=tipo, nivel="iniciante", tema="variaveis", status="validado",
                explicacao="Explicação geral do exercício de exemplo.",
                explicacoes_por_opcao=por_opcao, **base))
            criados += 1
        sessao.commit()
    print({"criados": criados})
    return 0


def _modelos() -> int:
    """Lista os modelos do provedor. Em falha mostra só o tipo do erro e o status HTTP."""
    from app.agent.provedores import ErroListagem
    from app.config import ConfiguracaoInvalida, listar_modelos

    try:
        nomes = listar_modelos()
    except ConfiguracaoInvalida as e:
        print(f"configuração inválida: {e}", file=sys.stderr)
        return 2
    except ErroListagem as e:
        print(f"falha ao listar modelos: {e}", file=sys.stderr)
        return 1
    print("\n".join(nomes))
    return 0


def main(argv: list[str] | None = None) -> int:
    from app.config import ConfiguracaoInvalida, carregar_provedor

    p = argparse.ArgumentParser(prog="app.cli")
    sub = p.add_subparsers(dest="comando", required=True)
    g = sub.add_parser("gerar", help="gera exercícios até o estoque mínimo")
    g.add_argument("--tipo", required=True)
    g.add_argument("--nivel", required=True)
    g.add_argument("--tema", required=True)
    g.add_argument("--minimo", type=int, required=True)
    sub.add_parser("modelos", help="lista os modelos do provedor configurado")
    se = sub.add_parser("semear-e2e", help="cria exercícios de exemplo para o teste e2e")
    se.add_argument("--so-prever-saida", action="store_true")
    args = p.parse_args(argv)
    if args.comando == "semear-e2e":
        return semear_e2e(args.so_prever_saida)
    if args.comando == "modelos":
        return _modelos()
    try:
        provedor = carregar_provedor()
    except ConfiguracaoInvalida as e:
        print(f"configuração inválida: {e}", file=sys.stderr)
        return 2
    try:
        resumo = gerar_lote(args.tipo, args.nivel, args.tema, args.minimo, provedor)
    except ErroDominio as e:
        print(f"{e.code}: {e.message}", file=sys.stderr)
        return 2
    print(resumo)
    return 0 if resumo["estoque"] >= args.minimo else 1


if __name__ == "__main__":
    sys.exit(main())
