"""montar_blocos não exige mudança de esquema (arquivo novo).

`tipo` é VARCHAR(32) sem CHECK, e blocos/gabarito usam as colunas JSON que já existem. Este teste prova:
`alembic upgrade head` roda limpo, `alembic check` não vê diferença entre modelos e migração, e uma linha
montar_blocos entra e volta intacta. Roda em SQLite (padrão) e em Postgres quando TEST_DATABASE_URL existe
(o CI sobe um Postgres para isso).
"""

import os
import subprocess
import sys
import uuid
from pathlib import Path

import pytest
import sqlalchemy as sa
from sqlalchemy.orm import Session

from tests.contrato import TIPO_MONTAR_BLOCOS, exercicio_exemplo

API = Path(__file__).resolve().parents[1]


@pytest.fixture
def url(tmp_path):
    if os.environ.get("TEST_DATABASE_URL"):
        return os.environ["TEST_DATABASE_URL"]
    return f"sqlite:///{(tmp_path / 'migracao.db').as_posix()}"


def alembic(url: str, *args: str) -> subprocess.CompletedProcess:
    env = {**os.environ, "TEST_DATABASE_URL": url}
    return subprocess.run([sys.executable, "-m", "alembic", *args], cwd=API, env=env, check=False,
                          capture_output=True, text=True, timeout=120)


def test_migracao_sobe_sem_diferenca_e_aceita_montar_blocos(url):
    subir = alembic(url, "upgrade", "head")
    assert subir.returncode == 0, subir.stderr[-800:]
    checar = alembic(url, "check")
    assert checar.returncode == 0, checar.stdout[-800:] + checar.stderr[-800:]

    from app.models import (
        Exercicio,  # importado aqui: o import cria tabelas no banco do app, não neste
    )

    ex = exercicio_exemplo(TIPO_MONTAR_BLOCOS)
    banco = url.replace("postgresql://", "postgresql+psycopg://", 1)
    engine = sa.create_engine(banco)
    ex_id = uuid.uuid4()
    try:
        with Session(engine) as sessao:
            sessao.add(Exercicio(id=ex_id, status="validado", **ex))
            sessao.commit()
        with Session(engine) as sessao:
            linha = sessao.get(Exercicio, ex_id)
            assert linha.tipo == TIPO_MONTAR_BLOCOS
            assert linha.gabarito == ex["gabarito"] and linha.opcoes == ex["opcoes"]
            assert linha.codigo == ex["codigo"]
    finally:
        with Session(engine) as sessao:
            sessao.query(Exercicio).filter(Exercicio.id == ex_id).delete()
            sessao.commit()
        engine.dispose()
