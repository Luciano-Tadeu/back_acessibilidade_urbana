from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Ocorrencia, Usuario


async def excluir_usuario(sessao: AsyncSession, device_hash: str) -> list[str]:
    """Exclui o usuário e devolve as chaves das fotos dos pinos dele.

    O `ON DELETE CASCADE` do banco apaga as ocorrências e validações ligadas
    ao usuário. As fotos ficam no Supabase Storage e são removidas depois,
    em background, para não atrasar a resposta.
    """
    chaves = list(
        (
            await sessao.scalars(
                select(Ocorrencia.foto_chave).where(
                    Ocorrencia.device_hash == device_hash
                )
            )
        ).all()
    )

    await sessao.execute(delete(Usuario).where(Usuario.device_hash == device_hash))
    await sessao.commit()

    return chaves
