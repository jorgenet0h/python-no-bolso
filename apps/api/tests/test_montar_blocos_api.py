"""API do tipo montar_blocos (REQ-004 estendido, REQ-001/002 sem regressão, REQ-049). Arquivo novo.

Resposta de POST /respostas para montar_blocos: {correta, explicacao, linhas, dica}.
`linhas` tem um booleano por linha enviada; `dica` é texto fixo sobre a primeira linha errada
(ou None se tudo certo) e não revela o texto da solução. A correção compara o TEXTO dos blocos.
"""

import subprocess

import pytest

from tests.contrato import (
    TIPO_MONTAR_BLOCOS,
    chamar,
    checar_erro,
    contar,
    semear_exercicio,
)

# opcoes: for(0) i(1) in(2) range(3)(3) :(4) print(i)(5) while(6) ==(7)
CERTA = [[0, 0, 1, 2, 3, 4], [1, 5]]

# Dois blocos de texto igual ("=" e "1" duas vezes): trocar um pelo outro é a mesma montagem.
DUPLICADOS = {
    "codigo": "x = 1\ny = 1",
    "opcoes": ["x", "=", "1", "y", "=", "1", "while", "=="],
    "gabarito": [[0, 0, 1, 2], [0, 3, 4, 5]],
    "saida_esperada": "",
}


def _responder(client, device, ex_id, resposta):
    return chamar(client, "POST", "/respostas", "REQ-049", device=device,
                  json={"exercicio_id": ex_id, "resposta": resposta})


# ------------------------------------------------------------------ GET /exercicios

def test_req_004_montar_blocos_nao_devolve_a_solucao(client, device):
    ex = semear_exercicio("REQ-004", tipo=TIPO_MONTAR_BLOCOS)
    resp = chamar(client, "GET", "/exercicios?tipo=montar_blocos", "REQ-004", device=device)
    assert resp.status_code == 200
    corpo = resp.json()
    assert corpo["id"] == ex["id"] and corpo["tipo"] == TIPO_MONTAR_BLOCOS
    assert corpo["opcoes"] == ex["opcoes"]  # os blocos vão; a solução não
    assert corpo.get("codigo") is None
    for campo in ("gabarito", "saida_esperada", "explicacao", "explicacoes_por_opcao"):
        assert campo not in corpo
    assert "print(i)\n" not in resp.text and "for i in range(3)" not in resp.text


def test_req_004_tipos_de_pratica_continuam_devolvendo_codigo(client, device):
    ex = semear_exercicio("REQ-004", tipo="prever_saida")
    corpo = chamar(client, "GET", "/exercicios", "REQ-004", device=device).json()
    assert corpo["codigo"] == ex["codigo"]


def test_req_001_sem_tipo_nunca_sorteia_montar_blocos(client, device):
    semear_exercicio("REQ-001", tipo=TIPO_MONTAR_BLOCOS)
    pratica = semear_exercicio("REQ-001", tipo="prever_saida")
    for _ in range(30):
        corpo = chamar(client, "GET", "/exercicios", "REQ-001", device=device).json()
        assert corpo["id"] == pratica["id"]


def test_req_001_so_montar_blocos_no_banco_e_sem_tipo_nao_ha_exercicio(client, device):
    semear_exercicio("REQ-001", tipo=TIPO_MONTAR_BLOCOS)
    resp = chamar(client, "GET", "/exercicios", "REQ-001", device=device)
    checar_erro(resp, "SEM_EXERCICIO")


def test_req_002_tipo_montar_blocos_aparece_quando_pedido(client, device):
    semear_exercicio("REQ-002", tipo="prever_saida")
    ex = semear_exercicio("REQ-002", tipo=TIPO_MONTAR_BLOCOS)
    for _ in range(10):
        corpo = chamar(client, "GET", "/exercicios?tipo=montar_blocos", "REQ-002",
                       device=device).json()
        assert corpo["id"] == ex["id"]


def test_req_002_tipo_desconhecido_continua_filtro_invalido(client, device):
    semear_exercicio("REQ-002", tipo=TIPO_MONTAR_BLOCOS)
    checar_erro(chamar(client, "GET", "/exercicios?tipo=inventado", "REQ-002", device=device),
                "FILTRO_INVALIDO")


# ------------------------------------------------------------------ POST /respostas (REQ-049)

def test_req_049_montagem_certa(client, device):
    ex = semear_exercicio("REQ-049", tipo=TIPO_MONTAR_BLOCOS)
    resp = _responder(client, device, ex["id"], CERTA)
    assert resp.status_code == 200
    corpo = resp.json()
    assert corpo["correta"] is True
    assert corpo["linhas"] == [True, True]
    assert corpo["dica"] is None
    assert contar("Tentativa", "REQ-049", device_id=device, correta=True) == 1


@pytest.mark.parametrize("resposta,linhas", [
    ([[0, 0, 1, 2, 3, 4], [0, 5]], [True, False]),   # indentação errada na linha 2
    ([[0, 1, 0, 2, 3, 4], [1, 5]], [False, True]),   # ordem errada dos blocos na linha 1
    ([[0, 0, 1, 2, 3, 4], [1, 6]], [True, False]),   # isca no lugar de um bloco
    ([[0, 0, 1, 2, 3, 4]], [True]),                   # faltou uma linha
    ([[0, 0, 1, 2, 3, 4], [1, 5], [1, 7]], [True, True, False]),  # linha a mais
], ids=["indentacao", "ordem", "isca", "faltou-linha", "linha-a-mais"])
def test_req_049_linha_errada_recebe_dica(client, device, resposta, linhas):
    ex = semear_exercicio("REQ-049", tipo=TIPO_MONTAR_BLOCOS)
    resp = _responder(client, device, ex["id"], resposta)
    assert resp.status_code == 200
    corpo = resp.json()
    assert corpo["correta"] is False
    assert corpo["linhas"] == linhas
    assert isinstance(corpo["dica"], str) and corpo["dica"]
    assert corpo["explicacao"] == ex["explicacao"]
    assert contar("Tentativa", "REQ-049", device_id=device, correta=False) == 1


def test_req_049_dica_nao_entrega_a_solucao(client, device):
    ex = semear_exercicio("REQ-049", tipo=TIPO_MONTAR_BLOCOS)
    corpo = _responder(client, device, ex["id"], [[0, 0, 1, 2, 3, 4], [0, 5]]).json()
    for pedaco in ("print(i)", "range(3)", "for i in"):
        assert pedaco not in corpo["dica"]


def test_req_049_blocos_de_texto_igual_sao_intercambiaveis(client, device):
    ex = semear_exercicio("REQ-049", tipo=TIPO_MONTAR_BLOCOS, **DUPLICADOS)
    # usa o "=" e o "1" da outra linha: o texto montado é o mesmo
    troca = [[0, 0, 4, 5], [0, 3, 1, 2]]
    corpo = _responder(client, device, ex["id"], troca).json()
    assert corpo["correta"] is True and corpo["linhas"] == [True, True]


def test_req_049_nao_executa_o_que_o_usuario_montou(client, device, monkeypatch):
    ex = semear_exercicio("REQ-049", tipo=TIPO_MONTAR_BLOCOS)

    def proibido(*a, **kw):
        raise AssertionError("a correção de montar_blocos não pode executar código")

    monkeypatch.setattr(subprocess, "Popen", proibido)
    monkeypatch.setattr(subprocess, "run", proibido)
    assert _responder(client, device, ex["id"], CERTA).status_code == 200
    assert _responder(client, device, ex["id"], [[0, 5], [0, 6]]).status_code == 200


# ------------------------------------------------------------------ formato (REQ-008, REQ-010)

@pytest.mark.parametrize("ruim", [
    [1, 2, 3],                                  # lista plana, sem linhas
    [[0, 0, 1, 2, 3, 99], [1, 5]],              # índice de bloco fora do intervalo
    [[0, 0, 1, 2, 3, -1], [1, 5]],              # índice negativo
    [[0, 0, 1, 2, 3, 4], [1, 4]],               # bloco usado duas vezes
    [[4, 0, 1, 2, 3, 4], [1, 5]],               # indentação acima de 3
    [[-1, 0, 1, 2, 3, 4], [1, 5]],              # indentação negativa
    [[0], [1, 5]],                              # linha sem blocos
    [[], [1, 5]],                               # linha vazia
    [[0, 0, 1.5, 2, 3, 4], [1, 5]],             # não inteiro
    [[0, 0, True, 2, 3, 4], [1, 5]],            # booleano não é número
    [[0, 0, "1", 2, 3, 4], [1, 5]],             # texto
    [{"nivel": 0, "blocos": [0, 1]}, [1, 5]],   # objeto no lugar de linha
    [[0, 0, 1, 2, 3, 4], 5],                    # misturou linha e inteiro
], ids=[f"ruim{i}" for i in range(13)])
def test_req_049_formato_invalido_e_resposta_invalida(client, device, ruim):
    ex = semear_exercicio("REQ-049", tipo=TIPO_MONTAR_BLOCOS)
    checar_erro(_responder(client, device, ex["id"], ruim), "RESPOSTA_INVALIDA")
    assert contar("Tentativa", "REQ-049", device_id=device) == 0


def test_req_049_pares_de_ordenar_linhas_continuam_exigindo_exatamente_dois_itens(client, device):
    ex = semear_exercicio("REQ-008", tipo="ordenar_linhas")
    resposta = [[3, 0, 0], [1, 0], [2, 1], [0, 0]]
    checar_erro(_responder(client, device, ex["id"], resposta), "RESPOSTA_INVALIDA")


def test_req_011_resposta_dos_tipos_de_pratica_nao_ganha_campos_novos(client, device):
    ex = semear_exercicio("REQ-011", tipo="prever_saida")
    corpo = _responder(client, device, ex["id"], [1]).json()
    assert set(corpo) == {"correta", "explicacao"}
