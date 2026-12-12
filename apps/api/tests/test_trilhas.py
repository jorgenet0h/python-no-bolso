"""GET /trilhas (REQ-052). Arquivo novo."""

from tests.contrato import TIPO_MONTAR_BLOCOS, chamar, checar_erro, semear_exercicio


def _trilhas(client, device):
    resp = chamar(client, "GET", "/trilhas", "REQ-052", device=device)
    assert resp.status_code == 200
    return resp.json()["trilhas"]


def test_req_052_sem_exercicio_a_lista_vem_vazia(client, device):
    assert _trilhas(client, device) == []


def test_req_052_conta_por_tema_e_nivel_so_de_montar_blocos(client, device):
    semear_exercicio("REQ-052", tipo=TIPO_MONTAR_BLOCOS, tema="listas", nivel="intermediario")
    semear_exercicio("REQ-052", tipo=TIPO_MONTAR_BLOCOS, tema="listas", nivel="intermediario")
    semear_exercicio("REQ-052", tipo=TIPO_MONTAR_BLOCOS, tema="strings", nivel="iniciante")
    semear_exercicio("REQ-052", tipo="prever_saida", tema="lacos", nivel="iniciante")
    assert _trilhas(client, device) == [
        {"tema": "listas", "nivel": "intermediario", "total": 2},
        {"tema": "strings", "nivel": "iniciante", "total": 1},
    ]


def test_req_052_nao_conta_arquivado(client, device):
    ex = semear_exercicio("REQ-052", tipo=TIPO_MONTAR_BLOCOS, tema="listas", nivel="iniciante")
    import uuid

    from app.db import SessionLocal
    from app.models import Exercicio

    with SessionLocal() as sessao:
        sessao.get(Exercicio, uuid.UUID(ex["id"])).status = "arquivado"
        sessao.commit()
    assert _trilhas(client, device) == []


def test_req_052_nao_vaza_solucao(client, device):
    ex = semear_exercicio("REQ-052", tipo=TIPO_MONTAR_BLOCOS)
    texto = chamar(client, "GET", "/trilhas", "REQ-052", device=device).text
    assert ex["enunciado"] not in texto and "gabarito" not in texto and "opcoes" not in texto


def test_req_052_exige_device(client):
    resp = chamar(client, "GET", "/trilhas", "REQ-052")
    checar_erro(resp, "DEVICE_INVALIDO")
