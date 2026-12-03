"""REQ-047, REQ-048, REQ-050: gerador do tipo montar_blocos. Arquivo novo.

Os blocos NAO vem do modelo: sao derivados da solucao com `tokenize` + iscas de uma lista fixa.
A ambiguidade e provada EXECUTANDO as montagens alternativas no sandbox real (nada de duble):
casos concretos nos dois sentidos, aceitar e rejeitar.
"""

import pytest

from app import sandbox
from app.agent.loop import gerar
from app.blocos import ISCAS, derivar_blocos, montar_candidato
from app.validador import gerar_montagem, validar
from tests.contrato import ProvedorFalso, contar, listar, resposta_final


def bruto(codigo: str, saida: str, nivel: str = "intermediario", tema: str = "lacos", **extra) -> dict:
    """O que o modelo escreve: so enunciado e solucao (mais saida e explicacao). Nada de blocos."""
    return {"tipo": "montar_blocos", "nivel": nivel, "tema": tema,
            "enunciado": "Monte o código do enunciado.", "codigo": codigo,
            "saida_esperada": saida, "explicacao": "Explicação geral do exercício.", **extra}


def avaliar(codigo: str, saida: str, nivel: str = "intermediario", tema: str = "lacos"):
    # Mesmo caminho do loop: se uma isca cria montagem alternativa, tenta outras iscas.
    return gerar_montagem(bruto(codigo, saida, nivel, tema), executor=sandbox.executar)[1]


FOR_PRINT = "for i in range(3):\n    print(i)"
SE = "x = 5\nif x > 3:\n    print(x)"
INDEPENDENTES = "a = 1\nb = 2\nif a:\n    print(b)"  # trocar a e b não muda a saída


# ------------------------------------------------------------ REQ-047: blocos vêm do tokenize

def test_req_047_blocos_derivados_da_solucao_com_tokenize():
    linhas = derivar_blocos(FOR_PRINT)
    assert linhas == [(0, ["for", "i", "in", "range(3)", ":"]), (1, ["print(i)"])]


def test_req_047_chamada_simples_e_um_bloco_e_chamada_composta_se_divide():
    assert derivar_blocos("print(3 + 4)") == [(0, ["print(", "3", "+", "4", ")"])]
    assert derivar_blocos("n = len(xs)") == [(0, ["n", "=", "len(xs)"])]


def test_req_047_indentacao_vem_de_indent_e_dedent():
    linhas = derivar_blocos("for i in range(2):\n    if i == 1:\n        print(i)\nprint(9)")
    assert [nivel for nivel, _ in linhas] == [0, 1, 2, 0]


def test_req_047_iscas_sao_de_2_a_3_da_lista_fixa_e_nunca_repetem_bloco_da_solucao():
    cand = montar_candidato(bruto(SE, "5\n"))
    da_solucao = [b for _, blocos in derivar_blocos(SE) for b in blocos]
    iscas = [o for o in cand["opcoes"] if o not in da_solucao]
    assert 2 <= len(iscas) <= 3
    assert all(i in ISCAS for i in iscas)
    assert len(cand["opcoes"]) == len(da_solucao) + len(iscas)  # blocos repetidos seguem separados


def test_req_047_blocos_e_gabarito_do_modelo_sao_ignorados():
    cand = montar_candidato(bruto(FOR_PRINT, "0\n1\n2\n", opcoes=["injetado"], gabarito=[[0, 0]],
                                  explicacoes_por_opcao={"0": "x"}))
    assert "injetado" not in cand["opcoes"]
    # O gabarito remonta exatamente as linhas da solução, na ordem e com o recuo dela.
    remontado = [(l[0], [cand["opcoes"][i] for i in l[1:]]) for l in cand["gabarito"]]
    assert remontado == derivar_blocos(FOR_PRINT)


def test_req_047_opcoes_embaralhadas_de_forma_deterministica():
    a, b = montar_candidato(bruto(SE, "5\n")), montar_candidato(bruto(SE, "5\n"))
    assert a["opcoes"] == b["opcoes"] and a["gabarito"] == b["gabarito"]
    ordem_da_solucao = [bl for _, blocos in derivar_blocos(SE) for bl in blocos]
    assert a["opcoes"][:len(ordem_da_solucao)] != ordem_da_solucao


def test_req_047_solucao_que_nao_e_python_vira_rejeicao_e_nao_excecao():
    res = avaliar("for i in range(3:\n    print(i)", "0\n")
    assert not res.aprovado and res.motivo


# ------------------------------------------------------------ REQ-048: aceitar

def test_req_048_aceita_for_mais_print_com_ordem_unica():
    res = avaliar(FOR_PRINT, "0\n1\n2\n")
    assert res.aprovado, res.motivo


def test_req_048_aceita_atribuicao_seguida_de_if_porque_a_ordem_importa():
    res = avaliar(SE, "5\n")
    assert res.aprovado, res.motivo


def test_req_048_validar_direto_rejeita_if_x_mais_3_como_ambiguidade_causada_por_isca():
    # Sem o retry, a variante 0 de iscas põe `+` no lugar de `>`: `if x + 3:` imprime o mesmo que
    # `if x > 3:`. O validador tem de rejeitar isso como montagem alternativa.
    res = validar(montar_candidato(bruto(SE, "5\n"), 0), executor=sandbox.executar)
    assert not res.aprovado
    assert res.motivo.startswith("isca ambígua") and "alternativa" in res.motivo
    assert "if x + 3:" in res.motivo


def test_req_048_isca_que_cria_alternativa_e_trocada_e_o_exercicio_e_aceito():
    # O gerador não joga fora um bom exercício por causa de uma isca ruim: tenta outras iscas.
    variante0 = montar_candidato(bruto(SE, "5\n"), 0)
    cand, res = gerar_montagem(bruto(SE, "5\n"), executor=sandbox.executar)
    assert res.aprovado, res.motivo
    assert cand["opcoes"] != variante0["opcoes"]  # as iscas mudaram
    da_solucao = [b for _, blocos in derivar_blocos(SE) for b in blocos]
    assert "+" not in [o for o in cand["opcoes"] if o not in da_solucao]  # a isca ambígua saiu


def test_req_048_aceita_uma_linha_for_com_print_no_iniciante():
    res = avaliar("for i in range(3): print(i)", "0\n1\n2\n", nivel="iniciante")
    assert res.aprovado, res.motivo


# ------------------------------------------------------------ REQ-048: rejeitar

def test_req_048_rejeita_linhas_independentes_que_podem_trocar_de_ordem():
    res = avaliar(INDEPENDENTES, "2\n")
    assert not res.aprovado
    assert "alternativa" in res.motivo


def test_req_048_rejeita_atribuicoes_independentes_antes_de_prints():
    res = avaliar("x = 3\ny = 4\nfor i in range(x):\n    print(y)", "4\n4\n4\n")
    assert not res.aprovado and "alternativa" in res.motivo


def test_req_048_rejeita_ordem_dos_operandos_que_nao_muda_o_resultado():
    res = avaliar("print(3 + 4)", "7\n", nivel="iniciante")
    assert not res.aprovado and "alternativa" in res.motivo


def test_req_048_rejeita_se_a_solucao_nao_produz_a_saida_afirmada():
    res = avaliar(FOR_PRINT, "0\n1\n2\n3\n")
    assert not res.aprovado
    assert "saída" in res.motivo


def test_req_048_rejeita_se_a_solucao_nao_executa():
    res = avaliar("for i in range(3):\n    print(nome_que_nao_existe)", "0\n")
    assert not res.aprovado


# ------------------------------------------------------------ REQ-050: o nível define o tamanho

def test_req_050_iniciante_e_uma_linha():
    assert avaliar(SE, "5\n", nivel="iniciante").aprovado is False
    assert avaliar("for i in range(3): print(i)", "0\n1\n2\n", nivel="iniciante").aprovado


def test_req_050_intermediario_tem_de_2_a_4_linhas_com_indentacao():
    assert not avaliar("for i in range(3): print(i)", "0\n1\n2\n", nivel="intermediario").aprovado
    assert avaliar(FOR_PRINT, "0\n1\n2\n", nivel="intermediario").aprovado


def test_req_050_intermediario_sem_nenhuma_indentacao_e_rejeitado():
    res = avaliar('print("a")\nprint("b")', "a\nb\n", nivel="intermediario")
    assert not res.aprovado and "indentação" in res.motivo


# ------------------------------------------------------------ pelo loop do agente

def _gerar(provedor, **kw):
    args = {"tipo": "montar_blocos", "nivel": "intermediario", "tema": "lacos", **kw}
    return gerar(args["tipo"], args["nivel"], args["tema"], provedor=provedor, max_passos=3)


def test_req_047_loop_salva_exercicio_com_blocos_derivados_e_sem_confiar_no_modelo():
    modelo_escreve = bruto(FOR_PRINT, "0\n1\n2\n", opcoes=["lixo"], gabarito=[[0, 9]])
    res = _gerar(ProvedorFalso([resposta_final(modelo_escreve)]))
    assert res.status == "aprovado", res.motivo
    (ex,) = listar("Exercicio", "REQ-047")
    assert ex.tipo == "montar_blocos" and ex.status == "validado"
    assert "lixo" not in ex.opcoes and "for" in ex.opcoes and ex.codigo == FOR_PRINT


def test_req_048_loop_rejeita_e_nao_salva_montagem_ambigua():
    res = _gerar(ProvedorFalso([resposta_final(bruto(INDEPENDENTES, "2\n"))]))
    assert res.status == "rejeitado" and "alternativa" in res.motivo
    assert contar("Exercicio", "REQ-048") == 0


def test_req_021_loop_do_montar_blocos_so_recebe_enums():
    prov = ProvedorFalso([resposta_final(bruto(FOR_PRINT, "0\n1\n2\n"))])
    _gerar(prov)
    assert "tipo=montar_blocos" in prov.texto_enviado()
    assert "range(3)" not in prov.texto_enviado()  # a solução do modelo nunca volta a ele


def test_req_047_tipo_novo_nao_entra_nos_quatro_tipos_de_pratica():
    from app.enums import TIPOS

    assert "montar_blocos" not in TIPOS


@pytest.mark.parametrize("campo", ["opcoes", "gabarito"])
def test_req_047_candidato_sem_blocos_nao_passa_pelo_validador_direto(campo):
    cand = montar_candidato(bruto(FOR_PRINT, "0\n1\n2\n"))
    del cand[campo]
    assert not validar(cand, executor=sandbox.executar).aprovado
