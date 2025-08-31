from __future__ import annotations

from collections import defaultdict
from typing import Dict, List

from ...extensions import db
from .models import Custo, ItemCusto


def resumo_previsto_real_por_mes(obra_id: int) -> List[dict]:
    # Agrupa previsto/real por mês (YYYY-MM) com base em datas de lançamento
    by_month: Dict[str, Dict[str, float]] = defaultdict(lambda: {"previsto": 0.0, "real": 0.0})

    custos = Custo.query.filter_by(obra_id=obra_id).all()
    for c in custos:
        if c.data_lancamento_prevista:
            k = c.data_lancamento_prevista.strftime("%Y-%m")
            by_month[k]["previsto"] += float(c.valor_previsto or 0)
        if c.data_lancamento_real:
            k = c.data_lancamento_real.strftime("%Y-%m")
            by_month[k]["real"] += float(c.valor_real or 0)

    series = [
        {"periodo": k, "valor_previsto": v["previsto"], "valor_real": v["real"]}
        for k, v in sorted(by_month.items())
    ]
    return series
