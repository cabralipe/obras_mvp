from __future__ import annotations

from datetime import date
from typing import List, Optional

from ...extensions import db
from .models import ApontamentoCampo


def filtrar_apontamentos(
    obra_id: Optional[int] = None,
    tarefa_id: Optional[int] = None,
    data_ini: Optional[date] = None,
    data_fim: Optional[date] = None,
) -> List[ApontamentoCampo]:
    q = ApontamentoCampo.query
    if obra_id:
        q = q.filter_by(obra_id=obra_id)
    if tarefa_id:
        q = q.filter_by(tarefa_id=tarefa_id)
    if data_ini:
        q = q.filter(ApontamentoCampo.data >= data_ini)
    if data_fim:
        q = q.filter(ApontamentoCampo.data <= data_fim)
    return q.order_by(ApontamentoCampo.data.desc()).all()
