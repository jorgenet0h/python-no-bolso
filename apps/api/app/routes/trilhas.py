"""GET /trilhas (REQ-052): o que o modo "Montar código" tem de exercício, por tema e nível."""

from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.db import get_session
from app.deps import device_id
from app.enums import TIPO_MONTAR_BLOCOS
from app.models import Exercicio

router = APIRouter()


@router.get("/trilhas")
def listar_trilhas(_device: Annotated[str, Depends(device_id)],
                   sessao: Annotated[Session, Depends(get_session)]):
    # Só contagens de exercícios validados: nada de enunciado, bloco ou solução sai daqui (REQ-004).
    linhas = sessao.execute(
        select(Exercicio.tema, Exercicio.nivel, func.count())
        .where(Exercicio.status == "validado", Exercicio.tipo == TIPO_MONTAR_BLOCOS)
        .group_by(Exercicio.tema, Exercicio.nivel)
        .order_by(Exercicio.tema, Exercicio.nivel)).all()
    return {"trilhas": [{"tema": t, "nivel": n, "total": c} for t, n, c in linhas]}
