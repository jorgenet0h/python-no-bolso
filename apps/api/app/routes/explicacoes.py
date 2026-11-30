"""POST /explicacoes (REQ-045): "explicar meu erro". Só ids e índices chegam ao agente."""

import logging
from concurrent.futures import ThreadPoolExecutor
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from sqlalchemy.orm import Session

from app.agent import explicador
from app.correcao import esta_correta, ler_corpo, validar_resposta
from app.db import get_session
from app.deps import device_id
from app.errors import ExercicioNaoEncontrado
from app.models import Exercicio

log = logging.getLogger("app")
router = APIRouter()
LIMITE_S = 5  # REQ-013: estourou, volta à explicação armazenada
_pool = ThreadPoolExecutor(max_workers=4)


async def _corpo(request: Request) -> dict:
    return ler_corpo(await request.body())


@router.post("/explicacoes")
def explicar(corpo: Annotated[dict, Depends(_corpo)], _device: Annotated[str, Depends(device_id)],
             sessao: Annotated[Session, Depends(get_session)]):
    ex = sessao.get(Exercicio, corpo["exercicio_id"])
    if ex is None or ex.status != "validado":
        raise ExercicioNaoEncontrado()
    resposta = corpo["resposta"]
    validar_resposta(ex.tipo, len(ex.opcoes), resposta)
    if esta_correta(ex.gabarito, resposta):
        return {"explicacao": ex.explicacao}  # nada a corrigir: não chama o agente
    armazenada = ex.explicacao
    if ex.tipo != "ordenar_linhas":
        armazenada = (ex.explicacoes_por_opcao or {}).get(str(resposta[0])) or ex.explicacao
    sessao.close()  # não segura conexão do banco durante a chamada ao modelo
    try:
        futuro = _pool.submit(explicador.explicar_resposta, str(corpo["exercicio_id"]), resposta)
        return {"explicacao": futuro.result(timeout=LIMITE_S)}
    except Exception as e:  # noqa: BLE001 - falha, tempo ou config: volta à explicação armazenada
        log.warning("explicador falhou: %s", type(e).__name__)
        return {"explicacao": armazenada}
