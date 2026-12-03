"""Blocos do modo "Montar código" (REQ-047).

Os blocos NAO vem do modelo: a IA escreve so enunciado e solucao. Aqui a solucao vira linhas de blocos
com o modulo `tokenize` e recebe 2 a 3 iscas de uma lista fixa. Nada aqui executa codigo.

Um bloco e um pedaco curto de texto que o usuario toca: `for`, `i`, `in`, `range(3)`, `:`, `print(i)`.
Chamada ou indexacao com no maximo um argumento simples (`range(3)`, `len(xs)`, `xs[0]`) e UM bloco;
uma chamada maior abre com `nome(` e fecha com `)` em blocos separados.
"""

import ast
import hashlib
import io
import keyword
import random
import tokenize

# Iscas: lista fixa, por categoria. O modelo nunca escolhe nem escreve isca.
ISCAS_PALAVRAS = ("while", "else", "elif", "not", "and", "or", "break")
ISCAS_OPERADORES = ("==", "!=", "<", ">", "<=", ">=", "+", "-", "*", "%")
ISCAS_LITERAIS = ("0", "1", "True", "False", "None")
ISCAS = ISCAS_PALAVRAS + ISCAS_OPERADORES + ISCAS_LITERAIS

MAX_LINHAS = 6
MAX_BLOCOS_POR_LINHA = 8  # permutar os blocos de uma linha (prova de unicidade) cresce com n!
MAX_NIVEL = 3
MAX_TAMANHO_BLOCO = 200
TIPO = "montar_blocos"
CAMPOS_DO_MODELO = ("tipo", "nivel", "tema", "enunciado", "codigo", "saida_esperada", "explicacao")

Linha = tuple[int, list[str]]  # (nivel de indentacao, blocos)


class SolucaoInvalida(ValueError):
    """A solucao nao pode virar blocos. A mensagem vai para o motivo da rejeicao."""


def _trecho(fonte: list[str], ini: tuple[int, int], fim: tuple[int, int]) -> str:
    if ini[0] != fim[0]:
        raise SolucaoInvalida("texto de uma linha lógica em várias linhas físicas")
    return fonte[ini[0] - 1][ini[1]:fim[1]]


def _atomos(codigo: str) -> list[tuple[int, list[tuple[str, str]]]]:
    """Linhas logicas como (nivel, [(tipo, texto)]) com tipo NAME, NUMBER, STRING ou OP."""
    fonte = codigo.split("\n")
    fstring_ini = getattr(tokenize, "FSTRING_START", None)
    fstring_fim = getattr(tokenize, "FSTRING_END", None)
    linhas: list[tuple[int, list[tuple[str, str]]]] = []
    atual: list[tuple[str, str]] = []
    nivel = nivel_da_linha = 0
    dentro_fstring, inicio_fstring = 0, (0, 0)
    for t in tokenize.generate_tokens(io.StringIO(codigo).readline):
        if t.type == tokenize.INDENT:
            nivel += 1
        elif t.type == tokenize.DEDENT:
            nivel -= 1
        elif t.type == tokenize.NEWLINE:
            if atual:
                linhas.append((nivel_da_linha, atual))
            atual = []
        elif t.type in (tokenize.NL, tokenize.COMMENT, tokenize.ENDMARKER):
            continue
        elif fstring_ini is not None and t.type == fstring_ini:
            if not atual:
                nivel_da_linha = nivel
            if dentro_fstring == 0:
                inicio_fstring = t.start
            dentro_fstring += 1
        elif fstring_fim is not None and t.type == fstring_fim:
            dentro_fstring -= 1
            if dentro_fstring == 0:
                atual.append(("STRING", _trecho(fonte, inicio_fstring, t.end)))
        elif dentro_fstring:
            continue
        else:
            if not atual:
                nivel_da_linha = nivel
            nome = tokenize.tok_name[t.type]
            if nome not in ("NAME", "NUMBER", "STRING", "OP"):
                raise SolucaoInvalida(f"símbolo não suportado: {nome}")
            atual.append((nome, t.string))
    return linhas


def _agrupar(atomos: list[tuple[str, str]]) -> list[str]:
    """Une `nome(arg)` e `nome[arg]` simples num bloco; `nome(` abre chamada maior."""
    blocos: list[str] = []
    i, n = 0, len(atomos)
    while i < n:
        tipo, texto = atomos[i]
        eh_nome = tipo == "NAME" and not keyword.iskeyword(texto)
        if eh_nome and i + 1 < n and atomos[i + 1][1] in ("(", "["):
            abre = atomos[i + 1][1]
            fecha = ")" if abre == "(" else "]"
            if i + 2 < n and atomos[i + 2][1] == fecha:  # nome() ou nome[]
                blocos.append(texto + abre + fecha)
                i += 3
                continue
            if (i + 3 < n and atomos[i + 2][0] in ("NAME", "NUMBER", "STRING")
                    and atomos[i + 3][1] == fecha):
                blocos.append(texto + abre + atomos[i + 2][1] + fecha)
                i += 4
                continue
            blocos.append(texto + abre)
            i += 2
            continue
        blocos.append(texto)
        i += 1
    return blocos


def derivar_blocos(codigo: str) -> list[Linha]:
    """Solucao -> linhas de blocos. Levanta SolucaoInvalida se nao der para montar com toques."""
    if not isinstance(codigo, str) or not codigo.strip():
        raise SolucaoInvalida("solução vazia")
    try:
        ast.parse(codigo)
        atomos = _atomos(codigo)
    except (SyntaxError, ValueError, tokenize.TokenError) as e:
        raise SolucaoInvalida(f"a solução não é Python válido ({type(e).__name__})") from e
    if not atomos:
        raise SolucaoInvalida("solução sem linhas")
    if len(atomos) > MAX_LINHAS:
        raise SolucaoInvalida(f"mais de {MAX_LINHAS} linhas")
    linhas: list[Linha] = []
    for nivel, a in atomos:
        if nivel > MAX_NIVEL:
            raise SolucaoInvalida(f"indentação acima de {MAX_NIVEL} níveis")
        blocos = _agrupar(a)
        if len(blocos) > MAX_BLOCOS_POR_LINHA:
            raise SolucaoInvalida(f"linha com mais de {MAX_BLOCOS_POR_LINHA} blocos")
        if any(len(b) > MAX_TAMANHO_BLOCO for b in blocos):
            raise SolucaoInvalida("bloco grande demais")
        linhas.append((nivel, blocos))
    return linhas


def renderizar_linha(blocos: list[str]) -> str:
    """Junta blocos com espaco, exceto onde o Python nao pede (antes de : , ) ] } . e depois de ( [ {)."""
    saida = ""
    for b in blocos:
        if saida and not (b in (":", ",", ")", "]", "}", ".") or saida[-1] in "([{."):
            saida += " "
        saida += b
    return saida


def programa(linhas: list[Linha]) -> str:
    return "\n".join("    " * nivel + renderizar_linha(blocos) for nivel, blocos in linhas)


def _semente(codigo: str) -> int:
    return int(hashlib.sha256(codigo.encode("utf-8")).hexdigest()[:16], 16)


def escolher_iscas(presentes: list[str], rng: random.Random,
                   excluidas: frozenset[str] = frozenset()) -> list[str]:
    """2 iscas (poucos blocos) ou 3, de categorias diferentes, nunca iguais a um bloco da solução
    nem a uma isca já excluída (porque criou montagem alternativa)."""
    quantas = 2 if len(presentes) < 6 else 3
    proibidas = set(presentes) | set(excluidas)
    categorias = [[c for c in cat if c not in proibidas]
                  for cat in (ISCAS_PALAVRAS, ISCAS_OPERADORES, ISCAS_LITERAIS)]
    categorias = [c for c in categorias if c]
    rng.shuffle(categorias)
    iscas = [rng.choice(cat) for cat in categorias[:quantas]]
    sobras = [c for c in ISCAS if c not in proibidas and c not in iscas]
    while len(iscas) < quantas and sobras:
        iscas.append(sobras.pop(rng.randrange(len(sobras))))
    return iscas


def montar_candidato(bruto: object, variante: int = 0,
                     excluir: frozenset[str] = frozenset()) -> object:
    """Completa o que o modelo escreveu (enunciado, solucao, saida, explicacao) com blocos e gabarito.
    `opcoes`, `gabarito` e `explicacoes_por_opcao` vindos do modelo sao descartados.
    `variante` e `excluir` trocam as iscas quando alguma cria montagem alternativa."""
    if not isinstance(bruto, dict):
        return bruto
    cand = {k: bruto[k] for k in CAMPOS_DO_MODELO if k in bruto}
    cand["explicacoes_por_opcao"] = {}
    try:
        linhas = derivar_blocos(cand.get("codigo"))
    except SolucaoInvalida:
        cand["opcoes"], cand["gabarito"] = [], []  # o validador devolve o motivo
        return cand
    da_solucao = [b for _, blocos in linhas for b in blocos]
    semente = _semente(cand["codigo"]) + 1000 * variante
    rng = random.Random(semente)
    todos = da_solucao + escolher_iscas(da_solucao, rng, excluir)
    ordem = list(range(len(todos)))
    for tentativa in range(20):  # a ordem das opcoes nao pode entregar a solucao
        rng = random.Random(semente + tentativa)
        rng.shuffle(ordem)
        if ordem[:len(da_solucao)] != list(range(len(da_solucao))):
            break
    posicao = {original: nova for nova, original in enumerate(ordem)}
    cand["opcoes"] = [todos[k] for k in ordem]
    gabarito, corrente = [], 0
    for nivel, blocos in linhas:
        gabarito.append([nivel] + [posicao[corrente + j] for j in range(len(blocos))])
        corrente += len(blocos)
    cand["gabarito"] = gabarito
    return cand
