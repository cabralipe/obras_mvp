from __future__ import annotations

from datetime import datetime

from flask import Blueprint, jsonify, request

from ...extensions import db
from ...routes import require_role
from .models import ChecklistInspecao, ChecklistInspecaoExecucao, Medicao, ApontamentoCampo
from .schemas import (
    ApontamentoCampoSchema,
    ChecklistExecucaoSchema,
    ChecklistInspecaoSchema,
    MedicaoSchema,
)
from .services import filtrar_apontamentos


acompanhamento_execucao_bp = Blueprint("acompanhamento_execucao", __name__)

medicao_schema = MedicaoSchema()
medicoes_schema = MedicaoSchema(many=True)
ap_schema = ApontamentoCampoSchema()
aps_schema = ApontamentoCampoSchema(many=True)
chk_schema = ChecklistInspecaoSchema()
chks_schema = ChecklistInspecaoSchema(many=True)
exec_schema = ChecklistExecucaoSchema()
execs_schema = ChecklistExecucaoSchema(many=True)


@acompanhamento_execucao_bp.route("/medicoes", methods=["GET"])
def listar_medicoes():
    obra_id = request.args.get("obra_id", type=int)
    q = Medicao.query
    if obra_id:
        q = q.filter_by(obra_id=obra_id)
    objs = q.order_by(Medicao.data_medicao.desc().nullslast()).all()
    return medicoes_schema.jsonify(objs)


@acompanhamento_execucao_bp.route("/medicoes", methods=["POST"])
@require_role("admin", "engenheiro")
def criar_medicao():
    obj = medicao_schema.load(request.get_json() or {})
    db.session.add(obj)
    db.session.commit()
    return medicao_schema.jsonify(obj), 201


@acompanhamento_execucao_bp.route("/apontamentos", methods=["GET"])
def listar_apontamentos():
    obra_id = request.args.get("obra_id", type=int)
    tarefa_id = request.args.get("tarefa_id", type=int)
    data_ini = request.args.get("data_ini")
    data_fim = request.args.get("data_fim")
    di = datetime.fromisoformat(data_ini).date() if data_ini else None
    df = datetime.fromisoformat(data_fim).date() if data_fim else None
    objs = filtrar_apontamentos(obra_id=obra_id, tarefa_id=tarefa_id, data_ini=di, data_fim=df)
    return aps_schema.jsonify(objs)


@acompanhamento_execucao_bp.route("/apontamentos", methods=["POST"])
@require_role("admin", "engenheiro")
def criar_apontamento():
    obj = ap_schema.load(request.get_json() or {})
    db.session.add(obj)
    db.session.commit()
    return ap_schema.jsonify(obj), 201


@acompanhamento_execucao_bp.route("/checklists", methods=["GET"])
def listar_checklists():
    obra_id = request.args.get("obra_id", type=int)
    q = ChecklistInspecao.query
    if obra_id:
        q = q.filter_by(obra_id=obra_id)
    objs = q.order_by(ChecklistInspecao.nome.asc()).all()
    return chks_schema.jsonify(objs)


@acompanhamento_execucao_bp.route("/checklists", methods=["POST"])
@require_role("admin", "engenheiro")
def criar_checklist():
    obj = chk_schema.load(request.get_json() or {})
    db.session.add(obj)
    db.session.commit()
    return chk_schema.jsonify(obj), 201


@acompanhamento_execucao_bp.route("/checklists/<int:chk_id>/executar", methods=["POST"])
@require_role("admin", "engenheiro")
def executar_checklist(chk_id: int):
    data = request.get_json() or {}
    data["checklist_id"] = chk_id
    if "data_execucao" not in data:
        data["data_execucao"] = datetime.utcnow().isoformat()
    obj = exec_schema.load(data)
    db.session.add(obj)
    db.session.commit()
    return exec_schema.jsonify(obj), 201


@acompanhamento_execucao_bp.route("/checklists/<int:chk_id>/execucoes", methods=["GET"])
def listar_execucoes(chk_id: int):
    objs = ChecklistInspecaoExecucao.query.filter_by(checklist_id=chk_id).all()
    return execs_schema.jsonify(objs)
