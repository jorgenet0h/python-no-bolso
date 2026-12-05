"""Validação e correção determinística da resposta (REQ-007 a 010). Nenhum texto livre, nenhum modelo."""

import json
import uuid

from app.enums import TIPO_MONTAR_BLOCOS
from app.errors import RespostaInvalida

MAX_INDENT = 3  # níveis de indentação em ordenar_linhas (D-06)


def _inteiro(x) -> bool:
    return type(x) is int  # bool é subclasse de int, mas não vale como número aqui


def _rejeitar_constante(_nome):
    raise ValueError("NaN e Infinity não são JSON válido")


def ler_corpo(bruto: bytes) -> dict:
    """Corpo JSON {exercicio_id, resposta} com formato geral válido; senão RESPOSTA_INVALIDA."""
    try:
        corpo = json.loads(bruto.decode("utf-8"), parse_constant=_rejeitar_constante)
    except (ValueError, RecursionError):  # inclui UnicodeDecodeError e JSONDecodeError
        raise RespostaInvalida() from None
    if not isinstance(corpo, dict):
        raise RespostaInvalida()
    resposta = corpo.get("resposta")
    if not isinstance(resposta, list) or not resposta:
        raise RespostaInvalida()
    if all(_inteiro(i) for i in resposta):
        pass  # índices
    elif all(isinstance(p, list) and len(p) >= 2 and all(_inteiro(n) for n in p) for p in resposta):
        pass  # pares [índice, indentação] ou linhas [nível, bloco, ...]; o tipo confere o resto
    else:
        raise RespostaInvalida()
    return {"exercicio_id": _uuid(corpo.get("exercicio_id")), "resposta": resposta}


def _uuid(valor) -> uuid.UUID:
    if not isinstance(valor, str) or len(valor) != 36:
        raise RespostaInvalida()
    try:
        return uuid.UUID(valor)
    except ValueError:
        raise RespostaInvalida() from None


def validar_resposta(tipo: str, n_opcoes: int, resposta: list) -> None:
    """Confere a resposta contra o tipo do exercício. Levanta RespostaInvalida."""
    if tipo == TIPO_MONTAR_BLOCOS:
        # Linhas [nível, bloco, ...]; cada bloco no máximo uma vez. Pode faltar ou sobrar linha:
        # isso é montagem errada (200), não formato inválido.
        if not all(isinstance(l, list) and len(l) >= 2 for l in resposta):
            raise RespostaInvalida()
        if not all(0 <= l[0] <= MAX_INDENT for l in resposta):
            raise RespostaInvalida()
        usados = [i for l in resposta for i in l[1:]]
        if len(set(usados)) != len(usados) or not all(0 <= i < n_opcoes for i in usados):
            raise RespostaInvalida()
        return
    if tipo == "ordenar_linhas":
        if len(resposta) != n_opcoes or not all(isinstance(p, list) and len(p) == 2 for p in resposta):
            raise RespostaInvalida()
        indices = [p[0] for p in resposta]
        if sorted(indices) != list(range(n_opcoes)):
            raise RespostaInvalida()
        if not all(0 <= p[1] <= MAX_INDENT for p in resposta):
            raise RespostaInvalida()
        return
    if len(resposta) != 1 or not _inteiro(resposta[0]) or not 0 <= resposta[0] < n_opcoes:
        raise RespostaInvalida()


def esta_correta(gabarito: list, resposta: list) -> bool:
    return [list(x) if isinstance(x, list) else x for x in gabarito] == resposta


# Dicas fixas (REQ-049): dizem o que olhar na linha, nunca o texto da solução.
DICA_INDENTACAO = "Confira a indentação desta linha."
DICA_ORDEM = "Os blocos desta linha estão certos, mas fora de ordem."
DICA_BLOCO = "Há um bloco desta linha que não pertence a ela, ou falta um."
DICA_FALTAM_LINHAS = "Faltam linhas na sua montagem."
DICA_LINHAS_A_MAIS = "Há linhas a mais na sua montagem."


def corrigir_montagem(opcoes: list, gabarito: list, resposta: list) -> dict:
    """Corrige linha a linha comparando o TEXTO dos blocos (blocos de texto igual são
    intercambiáveis). Não executa nada. Devolve {correta, linhas, dica}; `dica` é da primeira
    linha errada."""
    def texto(linha):
        return [opcoes[i] for i in linha[1:]]

    linhas = []
    dica = None
    for k, linha in enumerate(resposta):
        if k >= len(gabarito):
            linhas.append(False)
            continue
        certa = gabarito[k]
        ok = linha[0] == certa[0] and texto(linha) == texto(certa)
        linhas.append(ok)
        if not ok and dica is None:
            if texto(linha) == texto(certa):
                dica = DICA_INDENTACAO
            elif sorted(texto(linha)) == sorted(texto(certa)):
                dica = DICA_ORDEM
            else:
                dica = DICA_BLOCO
    if dica is None and len(resposta) < len(gabarito):
        dica = DICA_FALTAM_LINHAS
    elif dica is None and len(resposta) > len(gabarito):
        dica = DICA_LINHAS_A_MAIS
    correta = len(resposta) == len(gabarito) and all(linhas)
    return {"correta": correta, "linhas": linhas, "dica": dica}
