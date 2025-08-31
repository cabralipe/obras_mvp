from __future__ import annotations

from decimal import Decimal
from typing import Dict

from ...extensions import db
from .models import Etapa, Obra, Tarefa


def validar_peso_etapas(obra_id: int) -> None:
    total = (
        db.session.query(db.func.coalesce(db.func.sum(Etapa.peso_percentual), 0))
        .filter(Etapa.obra_id == obra_id)
        .scalar()
        or 0
    )
    if float(total) > 100.0:
        raise ValueError("Soma do peso das etapas não pode exceder 100")


def percentual_concluido_obra(obra_id: int) -> float:
    # Média ponderada por peso das etapas; se não houver etapas, usar média das tarefas
    etapas = Etapa.query.filter_by(obra_id=obra_id).all()
    if etapas:
        soma_pesos = sum(float(e.peso_percentual or 0) for e in etapas) or 1.0
        # Aproximação: usar percentual_real de tarefas ligadas? Para MVP, use peso como proxy e média simples
        tarefas = Tarefa.query.filter(Tarefa.obra_id == obra_id).all()
        if tarefas:
            media_real = sum(float(t.percentual_real or 0) for t in tarefas) / max(len(tarefas), 1)
        else:
            media_real = 0.0
        # ponderar media_real pelo peso relativo de cada etapa (assumindo mesma conclusão entre etapas)
        return round(media_real * (soma_pesos / 100.0), 2)
    # fallback: média das tarefas
    tarefas = Tarefa.query.filter_by(obra_id=obra_id).all()
    if not tarefas:
        return 0.0
    return round(sum(float(t.percentual_real or 0) for t in tarefas) / len(tarefas), 2)
