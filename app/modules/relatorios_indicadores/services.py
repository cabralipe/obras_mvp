from __future__ import annotations

import calendar
from collections import defaultdict
from datetime import date, timedelta
from typing import Dict, List

from ...extensions import db
from ..acompanhamento_execucao.models import Medicao
from ..cadastro_planejamento.models import Etapa, Obra, Tarefa
from ..gestao_custos.models import Custo


def _month_range(start: date, end: date) -> List[date]:
    cur = date(start.year, start.month, 1)
    out: List[date] = []
    while cur <= end:
        out.append(cur)
        y = cur.year + (cur.month // 12)
        m = 1 if cur.month == 12 else cur.month + 1
        cur = date(y, m, 1)
    return out


def curva_s_planejada(obra: Obra) -> List[dict]:
    if not (obra.data_inicio_prevista and obra.data_fim_prevista):
        return []
    meses = _month_range(obra.data_inicio_prevista, obra.data_fim_prevista)
    total_peso = sum(float(e.peso_percentual or 0) for e in obra.etapas) or 1.0
    distribuicao = []
    acumulado = 0.0
    for i, m in enumerate(meses):
        # Aproximação linear: distribuir peso igualmente ao longo dos meses
        parte = 100.0 / max(len(meses), 1)
        acumulado = min(100.0, acumulado + parte)
        distribuicao.append({"periodo": m.strftime("%Y-%m"), "planejado": round(acumulado, 2)})
    return distribuicao


def curva_s_real(obra_id: int) -> List[dict]:
    dados = defaultdict(float)
    for m in Medicao.query.filter_by(obra_id=obra_id).all():
        dados[m.compet_parcela] += float(m.percentual_fisico or 0)
    acumulado = 0.0
    series = []
    for periodo in sorted(dados.keys()):
        acumulado = min(100.0, acumulado + dados[periodo])
        series.append({"periodo": periodo, "real": round(acumulado, 2)})
    return series


def kpis_obra(obra_id: int) -> dict:
    obra = Obra.query.get_or_404(obra_id)
    # EV = % físico real acumulado × orçamento previsto
    real_series = curva_s_real(obra_id)
    ev_perc = real_series[-1]["real"] if real_series else 0.0
    ev = (ev_perc / 100.0) * float(obra.orcamento_previsto or 0)

    # AC = custo real acumulado
    ac = sum(float(c.valor_real or 0) for c in Custo.query.filter_by(obra_id=obra_id).all())

    # PV = orçamento previsto até a data (aproximação linear usando prazos previstos)
    pv = float(obra.orcamento_previsto or 0) * (ev_perc / 100.0)

    cpi = round(ev / ac, 4) if ac else None
    spi = round(ev / pv, 4) if pv else None

    return {
        "orcamento_previsto": float(obra.orcamento_previsto or 0),
        "ev": round(ev, 2),
        "ac": round(ac, 2),
        "pv": round(pv, 2),
        "cpi": cpi,
        "spi": spi,
    }


def gantt_obra(obra_id: int) -> dict:
    tarefas = Tarefa.query.filter_by(obra_id=obra_id).all()
    etapas = Etapa.query.filter_by(obra_id=obra_id).all()
    return {
        "tarefas": [
            {
                "id": t.id,
                "nome": t.nome,
                "inicio_planejado": t.data_inicio_prevista.isoformat() if t.data_inicio_prevista else None,
                "fim_planejado": t.data_fim_prevista.isoformat() if t.data_fim_prevista else None,
                "status": t.status,
                "percentual_real": float(t.percentual_real or 0),
            }
            for t in tarefas
        ],
        "etapas": [
            {
                "id": e.id,
                "nome": e.nome,
                "inicio_planejado": e.data_inicio_prevista.isoformat() if e.data_inicio_prevista else None,
                "fim_planejado": e.data_fim_prevista.isoformat() if e.data_fim_prevista else None,
                "peso_percentual": float(e.peso_percentual or 0),
            }
            for e in etapas
        ],
    }


def fluxo_caixa_mensal(obra_id: int) -> List[dict]:
    meses: Dict[str, Dict[str, float]] = defaultdict(lambda: {"previsto": 0.0, "real": 0.0})
    for c in Custo.query.filter_by(obra_id=obra_id).all():
        if c.data_lancamento_prevista:
            k = c.data_lancamento_prevista.strftime("%Y-%m")
            meses[k]["previsto"] += float(c.valor_previsto or 0)
        if c.data_lancamento_real:
            k = c.data_lancamento_real.strftime("%Y-%m")
            meses[k]["real"] += float(c.valor_real or 0)
    return [
        {"periodo": k, "previsto": v["previsto"], "real": v["real"]}
        for k, v in sorted(meses.items())
    ]
