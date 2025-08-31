from __future__ import annotations

from flask import Blueprint, jsonify, request

from ...routes import require_role
from ..relatorios_indicadores.services import curva_s_planejada, curva_s_real, fluxo_caixa_mensal, gantt_obra, kpis_obra
from ..cadastro_planejamento.models import Obra


relatorios_indicadores_bp = Blueprint("relatorios_indicadores", __name__)


@relatorios_indicadores_bp.route("/curva-s", methods=["GET"])
def curva_s():
    obra_id = request.args.get("obra_id", type=int)
    if not obra_id:
        return jsonify({"error": "bad_request", "message": "obra_id é obrigatório"}), 400
    obra = Obra.query.get_or_404(obra_id)
    planned = {d["periodo"]: d["planejado"] for d in curva_s_planejada(obra)}
    real = {d["periodo"]: d["real"] for d in curva_s_real(obra_id)}
    periodos = sorted(set(planned.keys()) | set(real.keys()))
    series = [
        {"periodo": p, "planejado": planned.get(p, 0.0), "real": real.get(p, 0.0)} for p in periodos
    ]
    return jsonify(series)


@relatorios_indicadores_bp.route("/gantt", methods=["GET"])
def gantt():
    obra_id = request.args.get("obra_id", type=int)
    if not obra_id:
        return jsonify({"error": "bad_request", "message": "obra_id é obrigatório"}), 400
    return jsonify(gantt_obra(obra_id))


@relatorios_indicadores_bp.route("/kpis", methods=["GET"])
def kpis():
    obra_id = request.args.get("obra_id", type=int)
    if not obra_id:
        return jsonify({"error": "bad_request", "message": "obra_id é obrigatório"}), 400
    return jsonify(kpis_obra(obra_id))


@relatorios_indicadores_bp.route("/fluxo-caixa", methods=["GET"])
def fluxo_caixa():
    obra_id = request.args.get("obra_id", type=int)
    if not obra_id:
        return jsonify({"error": "bad_request", "message": "obra_id é obrigatório"}), 400
    periodicidade = request.args.get("periodicidade", "mensal")
    if periodicidade != "mensal":
        return jsonify({"error": "bad_request", "message": "Periodicidade suportada: mensal"}), 400
    return jsonify(fluxo_caixa_mensal(obra_id))
