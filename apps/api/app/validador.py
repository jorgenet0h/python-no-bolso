"""Validador de exercícios gerados por modelo (REQ-025, 026, 030).

Nunca confia no que o modelo afirma: confere o schema ANTES de qualquer execução e depois executa o
código por conta própria (via `executor`, injetado; em produção, `app.sandbox.executar`).
"""

import ast
from collections.abc import Callable, Iterator
from dataclasses import dataclass
from itertools import permutations

from jsonschema import Draft202012Validator

from app.blocos import (
    ISCAS,
    SolucaoInvalida,
    derivar_blocos,
    montar_candidato,
    programa,
    renderizar_linha,
)
from app.blocos import MAX_NIVEL as _MAX_NIVEL_BLOCOS
from app.enums import NIVEIS, TEMAS, TIPO_MONTAR_BLOCOS, TIPOS_GERADOR

MAX_PECAS = 6
MAX_NIVEL = 3  # níveis de indentação em ordenar_linhas (D-06)
MAX_EXECUCOES = 400  # teto de programas executados para provar a unicidade (D-08)
MAX_BLOCOS = 40  # blocos (solucao + iscas) em montar_blocos
VARIANTES_DE_ISCA = 5  # tentativas com iscas diferentes antes de desistir
PREFIXO_ISCA = "isca ambígua"
TIMEOUT_ALTERNATIVA_S = 1.0  # montagens alternativas que travam nao sao "razoaveis"
# Tamanho que o nivel define em montar_blocos (REQ-050): (min. de linhas, max. de linhas).
TAMANHO_POR_NIVEL = {"iniciante": (1, 1), "intermediario": (2, 4), "avancado": (5, 6)}

SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "required": ["tipo", "nivel", "tema", "enunciado", "codigo", "opcoes", "gabarito",
                 "saida_esperada", "explicacao", "explicacoes_por_opcao"],
    "properties": {
        "tipo": {"enum": list(TIPOS_GERADOR)},
        "nivel": {"enum": list(NIVEIS)},
        "tema": {"enum": list(TEMAS)},
        "enunciado": {"type": "string", "minLength": 5, "maxLength": 500},
        "codigo": {"type": "string", "maxLength": 2000},
        "codigo_corrigido": {"type": "string", "minLength": 1, "maxLength": 2000},
        "opcoes": {"type": "array", "minItems": 2,
                   "items": {"type": "string", "minLength": 1, "maxLength": 200}},
        "gabarito": {"type": "array", "minItems": 1, "maxItems": 6},
        "saida_esperada": {"type": "string", "maxLength": 500},
        "explicacao": {"type": "string", "minLength": 5, "maxLength": 1000},
        "explicacoes_por_opcao": {"type": "object",
                                  "additionalProperties": {"type": "string", "maxLength": 500}},
    },
    "allOf": [
        {"if": {"properties": {"tipo": {"const": "achar_bug"}}},
         "then": {"required": ["codigo_corrigido"]}},
        # montar_blocos (REQ-047, 049): ate 40 blocos; gabarito = linhas [nivel, indice de bloco, ...].
        # Nos demais tipos nada muda: ate MAX_PECAS opcoes e as regras de antes, dentro do else.
        {"if": {"properties": {"tipo": {"const": TIPO_MONTAR_BLOCOS}}},
         "then": {"properties": {"opcoes": {"maxItems": MAX_BLOCOS}, "gabarito": {"items": {
             "type": "array", "minItems": 2, "maxItems": 20,
             "prefixItems": [{"type": "integer", "minimum": 0, "maximum": _MAX_NIVEL_BLOCOS}],
             "items": {"type": "integer", "minimum": 0, "maximum": MAX_BLOCOS - 1}}}}},
         "else": {
             "properties": {"opcoes": {"maxItems": MAX_PECAS}},
             "allOf": [
                 {"if": {"properties": {"tipo": {"const": "ordenar_linhas"}}},
                  "then": {"properties": {"gabarito": {"minItems": 2, "items": {
                      "type": "array", "minItems": 2, "maxItems": 2,
                      "prefixItems": [{"type": "integer", "minimum": 0, "maximum": 5},
                                      {"type": "integer", "minimum": 0, "maximum": MAX_NIVEL}]}}}},
                  "else": {"properties": {"gabarito": {"items": {"type": "integer", "minimum": 0,
                                                                  "maximum": 5}}}}},
             ]}},
    ],
}
_VALIDADOR = Draft202012Validator(SCHEMA)

Executor = Callable[..., object]  # executor(codigo) -> objeto com ok, stdout, stderr, motivo


@dataclass
class Resultado:
    aprovado: bool
    motivo: str | None = None
    iscas_ruins: frozenset[str] = frozenset()  # montar_blocos: iscas que criam montagem alternativa


def _reprovar(motivo: str) -> Resultado:
    return Resultado(False, motivo)


def normalizar(saida: str) -> str:
    """Ignora espaço no fim de linha e linhas vazias no fim (D-22)."""
    return "\n".join(linha.rstrip() for linha in saida.splitlines()).rstrip("\n")


def montar_programa(pecas: list[str], pares: list) -> str:
    return "\n".join("    " * nivel + pecas[i] for i, nivel in pares)


def checar_schema(candidato: object) -> str | None:
    """Motivo da reprovação, ou None. Inclui as checagens que o JSON Schema não expressa."""
    if not isinstance(candidato, dict):
        return "schema: o candidato não é um objeto"
    try:
        erros = sorted(_VALIDADOR.iter_errors(candidato), key=lambda e: list(e.path))
    except Exception:  # noqa: BLE001 - candidato hostil nunca derruba o validador
        return "schema: candidato ilegível"
    if erros:
        erro = erros[0]
        return f"schema: {'/'.join(map(str, erro.path)) or 'raiz'}: {erro.message[:100]}"
    n, gab, tipo = len(candidato["opcoes"]), candidato["gabarito"], candidato["tipo"]
    if tipo == "ordenar_linhas":
        if sorted(p[0] for p in gab) != list(range(n)):
            return "schema: gabarito de ordenar_linhas não é uma permutação das peças"
    elif tipo == TIPO_MONTAR_BLOCOS:
        usados = [i for linha in gab for i in linha[1:]]
        if any(i >= n for i in usados) or len(set(usados)) != len(usados):
            return "schema: gabarito de montar_blocos usa bloco inexistente ou repetido"
    else:
        if len(gab) != 1 or not 0 <= gab[0] < n:
            return "schema: gabarito fora do intervalo das opções"
        if tipo == "completar_lacuna" and "___" not in candidato["codigo"]:
            return "schema: completar_lacuna sem a lacuna no código"
    return None


def _combinacoes(pecas: list[str]) -> Iterator[list[tuple[int, int]]]:
    """Combinações ordem+indentação plausíveis, podadas pela gramática do Python (D-08): 1ª linha
    sem indentar; depois de linha terminada em dois pontos o nível sobe 1; nas demais nunca sobe."""
    n = len(pecas)

    def rec(usadas: set[int], seq: list[tuple[int, int]]):
        if len(seq) == n:
            yield list(seq)
            return
        for i in range(n):
            if i in usadas:
                continue
            if not seq:
                niveis: range | list = [0]
            else:
                anterior, nivel_ant = seq[-1]
                if pecas[anterior].rstrip().endswith(":"):
                    niveis = [nivel_ant + 1] if nivel_ant + 1 <= MAX_NIVEL else []
                else:
                    niveis = range(nivel_ant + 1)
            for nivel in niveis:
                seq.append((i, nivel))
                usadas.add(i)
                yield from rec(usadas, seq)
                seq.pop()
                usadas.discard(i)

    yield from rec(set(), [])


def _rodar(executor: Executor, codigo: str, **kw):
    try:
        return executor(codigo, **kw)
    except Exception:  # noqa: BLE001 - falha do executor reprova, não derruba o chamador
        return None


def _confere(res, esperado: str) -> bool:
    return bool(res is not None and res.ok and normalizar(res.stdout) == esperado)


def _validar_ordenar(ex: dict, executor: Executor, esperado: str) -> Resultado:
    pecas = ex["opcoes"]
    if len(pecas) > MAX_PECAS:
        return _reprovar(f"mais de {MAX_PECAS} peças: não dá para provar a unicidade")
    vistos: dict[str, bool] = {}
    gab = montar_programa(pecas, ex["gabarito"])
    vistos[gab] = _confere(_rodar(executor, gab), esperado)
    if not vistos[gab]:
        return _reprovar("divergência: o gabarito não produz a saída afirmada")
    for combo in _combinacoes(pecas):
        codigo = montar_programa(pecas, combo)
        if codigo in vistos:
            continue
        try:
            ast.parse(codigo)
        except (SyntaxError, ValueError):
            continue  # não é programa; não precisa executar
        if len(vistos) >= MAX_EXECUCOES:
            return _reprovar(f"mais de {MAX_EXECUCOES} combinações executáveis: ambíguo demais")
        vistos[codigo] = _confere(_rodar(executor, codigo), esperado)
    validas = sum(vistos.values())
    if validas != 1:
        return _reprovar(
            f"{validas} combinações de ordem e indentação válidas (esperado exatamente 1)")
    return Resultado(True)


def _validar_montar(ex: dict, executor: Executor, esperado: str) -> Resultado:
    """montar_blocos (REQ-047, 048, 050): a solução executa e dá a saída afirmada, o tamanho bate com o
    nível e não existe outra montagem razoável (testada executando as alternativas)."""
    opcoes = ex["opcoes"]
    linhas = [(lin[0], [opcoes[i] for i in lin[1:]]) for lin in ex["gabarito"]]
    if linhas != derivar_blocos(ex["codigo"]):
        return _reprovar("os blocos não correspondem à solução")
    minimo, maximo = TAMANHO_POR_NIVEL[ex["nivel"]]
    if not minimo <= len(linhas) <= maximo:
        return _reprovar(
            f"nível {ex['nivel']} pede de {minimo} a {maximo} linha(s); a solução tem {len(linhas)}")
    if ex["nivel"] == "intermediario" and not any(nivel for nivel, _ in linhas):
        return _reprovar("nível intermediario exige pelo menos uma linha com indentação")

    base = programa(linhas)
    for codigo in (ex["codigo"], base):
        if not _confere(_rodar(executor, codigo), esperado):
            return _reprovar("divergência: a solução não produz a saída afirmada")

    usados = {i for lin in ex["gabarito"] for i in lin[1:]}
    iscas = [opcoes[i] for i in range(len(opcoes)) if i not in usados]
    vistos = {_chave(base)}
    executados = 0

    def veredito(codigo: str) -> Resultado | None:
        """None: não é outra montagem válida. Resultado: reprova (alternativa válida ou ambíguo demais)."""
        nonlocal executados
        chave = _chave(codigo)
        if chave is None or chave in vistos:
            return None
        vistos.add(chave)
        executados += 1
        if executados > MAX_EXECUCOES:
            return _reprovar(f"mais de {MAX_EXECUCOES} montagens executáveis: ambíguo demais")
        if _confere(_rodar(executor, codigo, timeout_s=TIMEOUT_ALTERNATIVA_S), esperado):
            return _reprovar("montagem alternativa válida: " + codigo.replace("\n", " / ")[:120])
        return None

    # (a) outra ordem e outra indentação das linhas inteiras
    pecas = [renderizar_linha(blocos) for _, blocos in linhas]
    for combo in _combinacoes(pecas):
        if (r := veredito(montar_programa(pecas, combo))) is not None:
            return r
    for k, (nivel, blocos) in enumerate(linhas):
        # (b) outra ordem dos blocos dentro de uma linha
        for perm in set(permutations(blocos)):
            if (r := veredito(_com_linha(linhas, k, (nivel, list(perm))))) is not None:
                return r
    # (c) uma isca no lugar de um bloco da linha. O gerador troca as iscas ruins (gerar_montagem)
    # em vez de jogar fora um exercício bom.
    ruins, exemplo = _iscas_ruins(linhas, iscas, executor, esperado)
    if ruins:
        return Resultado(False, f"{PREFIXO_ISCA}: montagem alternativa válida: {exemplo}",
                         frozenset(ruins))
    return Resultado(True)


def _iscas_ruins(linhas: list, candidatas: list[str], executor: Executor,
                 esperado: str) -> tuple[set[str], str]:
    """Iscas que, no lugar de um bloco, ainda produzem a saída esperada (montagem alternativa)."""
    ruins: set[str] = set()
    exemplo = ""
    vistos = {_chave(programa(linhas))}
    for k, (nivel, blocos) in enumerate(linhas):
        for j in range(len(blocos)):
            for isca in candidatas:
                if isca in ruins:
                    continue
                codigo = _com_linha(linhas, k, (nivel, blocos[:j] + [isca] + blocos[j + 1:]))
                chave = _chave(codigo)
                if chave is None or chave in vistos:
                    continue
                vistos.add(chave)
                if _confere(_rodar(executor, codigo, timeout_s=TIMEOUT_ALTERNATIVA_S), esperado):
                    ruins.add(isca)
                    exemplo = exemplo or codigo.replace("\n", " / ")[:120]
    return ruins, exemplo


def gerar_montagem(bruto: object, *, executor: Executor) -> tuple[object, Resultado]:
    """Candidato montar_blocos completo e validado. Se uma isca cria montagem alternativa, tenta outras
    iscas (até VARIANTES_DE_ISCA); ambiguidade da própria solução reprova de imediato."""
    candidato = montar_candidato(bruto, 0)
    resultado = validar(candidato, executor=executor)
    if resultado.aprovado or not (resultado.motivo or "").startswith(PREFIXO_ISCA):
        return candidato, resultado
    # Uma isca criou alternativa: testa TODAS as iscas da lista fixa de uma vez e sorteia só entre as seguras.
    linhas = derivar_blocos(bruto["codigo"])
    da_solucao = {b for _, blocos in linhas for b in blocos}
    ruins, _ = _iscas_ruins(linhas, [i for i in ISCAS if i not in da_solucao], executor,
                            normalizar(bruto["saida_esperada"]))
    excluir = frozenset(ruins) | resultado.iscas_ruins
    for variante in range(1, VARIANTES_DE_ISCA):
        candidato = montar_candidato(bruto, variante, excluir)
        resultado = validar(candidato, executor=executor)
        if resultado.aprovado or not (resultado.motivo or "").startswith(PREFIXO_ISCA):
            break
        excluir = excluir | resultado.iscas_ruins
    return candidato, resultado


def _com_linha(linhas: list, k: int, nova: tuple) -> str:
    return programa(linhas[:k] + [nova] + linhas[k + 1:])


def _chave(codigo: str) -> str | None:
    """Programas com a mesma árvore sintática são a mesma montagem; ilegíveis não contam."""
    try:
        return ast.dump(ast.parse(codigo))
    except (SyntaxError, ValueError, RecursionError):
        return None


def validar(candidato: object, *, executor: Executor) -> Resultado:
    if isinstance(candidato, dict) and candidato.get("tipo") == TIPO_MONTAR_BLOCOS:
        try:
            derivar_blocos(candidato.get("codigo"))
        except SolucaoInvalida as e:
            return _reprovar(f"solução: {e}")
    motivo = checar_schema(candidato)
    if motivo:
        return _reprovar(motivo)
    esperado = normalizar(candidato["saida_esperada"])
    tipo = candidato["tipo"]

    if tipo == "ordenar_linhas":
        return _validar_ordenar(candidato, executor, esperado)

    if tipo == TIPO_MONTAR_BLOCOS:
        return _validar_montar(candidato, executor, esperado)

    if tipo == "achar_bug":
        if candidato["codigo"].strip() == candidato["codigo_corrigido"].strip():
            return _reprovar("o código com defeito é idêntico à correção")
        corrigido = _rodar(executor, candidato["codigo_corrigido"])
        if not _confere(corrigido, esperado):
            return _reprovar("divergência: a versão corrigida não produz a saída afirmada")
        defeito = _rodar(executor, candidato["codigo"])
        if _confere(defeito, esperado):
            return _reprovar("o código com defeito já produz a saída esperada (não há bug)")
        return Resultado(True)

    codigo = candidato["codigo"]
    if tipo == "completar_lacuna":
        codigo = codigo.replace("___", candidato["opcoes"][candidato["gabarito"][0]])
    res = _rodar(executor, codigo)
    if res is None or not res.ok:
        return _reprovar("o código de referência não executou com sucesso")
    if normalizar(res.stdout) != esperado:
        return _reprovar("divergência entre a saída real e a afirmada pelo modelo")
    return Resultado(True)
