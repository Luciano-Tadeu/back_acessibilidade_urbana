from fastapi import APIRouter, BackgroundTasks, Depends, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import dispositivo_atual_sem_criar, get_db
from app.services import usuario_service
from app.services.storage import excluir_fotos

router = APIRouter(prefix="/conta", tags=["conta"])


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
async def excluir_conta(
    background: BackgroundTasks,
    device_hash: str = Depends(dispositivo_atual_sem_criar),
    sessao: AsyncSession = Depends(get_db),
):
    """Exclui a conta anônima do aparelho e todos os dados ligados a ela.

    O aparelho é identificado pelo header `X-Device-Id`; o hash é calculado
    aqui e nunca armazenado em texto puro. A operação é idempotente: se a
    conta já não existir, a resposta continua sendo 204.
    """
    chaves = await usuario_service.excluir_usuario(sessao, device_hash)

    if chaves:
        background.add_task(excluir_fotos, chaves)

    return Response(status_code=status.HTTP_204_NO_CONTENT)
