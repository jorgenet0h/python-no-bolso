"""Contrato do tipo montar_blocos (REQ-047, REQ-049) no schema dos evals. Arquivo novo.

Garante duas coisas: o tipo novo é aceito com blocos e gabarito em linhas, e os quatro tipos de
prática continuam sendo validados exatamente como antes (nada que existe muda).
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator

from tests.contrato import TIPO_MONTAR_BLOCOS, TIPOS, exercicio_exemplo, programa_montado

SCHEMA = Path(__file__).resolve().parents[3] / "evals" / "exercicio.schema.json"
validador = Draft202012Validator(json.loads(SCHEMA.read_text(encoding="utf-8")))


def erros(ex: dict) -> list[str]:
    return [e.message for e in validador.iter_errors(ex)]


@pytest.mark.parametrize("tipo", TIPOS)
def test_quatro_tipos_de_pratica_continuam_validos(tipo):
    assert erros(exercicio_exemplo(tipo)) == []


def test_tipos_de_pratica_continuam_limitados_a_6_opcoes():
    assert erros(exercicio_exemplo("prever_saida", opcoes=list("abcdefg"), gabarito=[0]))


def test_ordenar_linhas_continua_exigindo_pares():
    assert erros(exercicio_exemplo("ordenar_linhas", gabarito=[[3, 0], [1, 0], [2, 1], 0]))


def test_req_047_montar_blocos_e_aceito():
    assert erros(exercicio_exemplo(TIPO_MONTAR_BLOCOS)) == []


def test_req_047_montar_blocos_aceita_mais_de_6_blocos():
    ex = exercicio_exemplo(TIPO_MONTAR_BLOCOS)
    assert len(ex["opcoes"]) > 6 and erros(ex) == []


def test_req_049_gabarito_em_linhas_com_indentacao_de_0_a_3():
    assert erros(exercicio_exemplo(TIPO_MONTAR_BLOCOS, gabarito=[[0, 0], [4, 1]]))
    assert erros(exercicio_exemplo(TIPO_MONTAR_BLOCOS, gabarito=[0, 1]))  # linha precisa ser lista


def test_req_047_montar_blocos_exige_solucao_em_codigo():
    ex = exercicio_exemplo(TIPO_MONTAR_BLOCOS)
    del ex["codigo"]
    assert erros(ex)


def test_req_048_solucao_do_exemplo_gera_a_saida_afirmada_e_o_gabarito_monta_a_solucao():
    ex = exercicio_exemplo(TIPO_MONTAR_BLOCOS)
    assert programa_montado(ex) == ex["codigo"]  # os blocos, na ordem do gabarito, montam a solução
    saida = subprocess.run([sys.executable, "-I", "-c", ex["codigo"]], check=False, capture_output=True,
                           text=True, timeout=10).stdout
    assert saida == ex["saida_esperada"]
