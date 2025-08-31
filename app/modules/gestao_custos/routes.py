from __future__ import annotations

from flask import Blueprint, jsonify, request

from ...extensions import db
from ...routes import require_role
from .models import CentroCusto, Custo, ItemCusto, ItemNotaFiscal, NotaFiscal
from .schemas import CentroCustoSchema, CustoSchema, ItemCustoSchema, ItemNotaFiscalSchema, NotaFiscalSchema
from .services import resumo_previsto_real_por_mes


gestao_custos_bp = Blueprint("gestao_custos", __name__)

centro_schema = CentroCustoSchema()
centros_schema = CentroCustoSchema(many=True)
custo_schema = CustoSchema()
custos_schema = CustoSchema(many=True)
item_custo_schema = ItemCustoSchema()
itens_custo_schema = ItemCustoSchema(many=True)
nf_schema = NotaFiscalSchema()
nfs_schema = NotaFiscalSchema(many=True)
item_nf_schema = ItemNotaFiscalSchema()


@gestao_custos_bp.route("/centros-custo", methods=["GET"])
def listar_centros_custo():
    obra_id = request.args.get("obra_id", type=int)
    q = CentroCusto.query
    if obra_id:
        q = q.filter_by(obra_id=obra_id)
    objs = q.order_by(CentroCusto.nome.asc()).all()
    return centros_schema.jsonify(objs)


@gestao_custos_bp.route("/centros-custo", methods=["POST"])
@require_role("admin", "engenheiro")
def criar_centro_custo():
    obj = centro_schema.load(request.get_json() or {})
    db.session.add(obj)
    db.session.commit()
    return centro_schema.jsonify(obj), 201


@gestao_custos_bp.route("/custos", methods=["GET"])
def listar_custos():
    obra_id = request.args.get("obra_id", type=int)
    tipo = request.args.get("tipo")
    q = Custo.query
    if obra_id:
        q = q.filter_by(obra_id=obra_id)
    if tipo:
        q = q.filter_by(tipo=tipo)
    objs = q.order_by(Custo.created_at.desc()).all()
    return custos_schema.jsonify(objs)


@gestao_custos_bp.route("/custos", methods=["POST"])
@require_role("admin", "engenheiro")
def criar_custo():
    obj = custo_schema.load(request.get_json() or {})
    db.session.add(obj)
    db.session.commit()
    return custo_schema.jsonify(obj), 201


@gestao_custos_bp.route("/custos/<int:custo_id>", methods=["PUT"])
@require_role("admin", "engenheiro")
def atualizar_custo(custo_id: int):
    obj = Custo.query.get_or_404(custo_id)
    data = request.get_json() or {}
    obj = custo_schema.load(data, instance=obj, partial=True)
    db.session.commit()
    return custo_schema.jsonify(obj)


@gestao_custos_bp.route("/custos/<int:custo_id>/itens", methods=["GET"])
def listar_itens_custo(custo_id: int):
    itens = ItemCusto.query.filter_by(custo_id=custo_id).all()
    return itens_custo_schema.jsonify(itens)


@gestao_custos_bp.route("/custos/<int:custo_id>/itens", methods=["POST"])
@require_role("admin", "engenheiro")
def criar_item_custo(custo_id: int):
    data = request.get_json() or {}
    data["custo_id"] = custo_id
    obj = item_custo_schema.load(data)
    db.session.add(obj)
    db.session.commit()
    return item_custo_schema.jsonify(obj), 201


@gestao_custos_bp.route("/notas-fiscais", methods=["POST"])
@require_role("admin", "engenheiro")
def criar_nf():
    obj = nf_schema.load(request.get_json() or {})
    db.session.add(obj)
    db.session.commit()
    return nf_schema.jsonify(obj), 201


@gestao_custos_bp.route("/notas-fiscais", methods=["GET"])
def listar_nfs():
    obra_id = request.args.get("obra_id", type=int)
    q = NotaFiscal.query
    if obra_id:
        q = q.filter_by(obra_id=obra_id)
    objs = q.order_by(NotaFiscal.emissao.desc().nullslast()).all()
    return nfs_schema.jsonify(objs)


@gestao_custos_bp.route("/notas-fiscais/<int:nf_id>", methods=["GET"])
def obter_nf(nf_id: int):
    obj = NotaFiscal.query.get_or_404(nf_id)
    return nf_schema.jsonify(obj)


@gestao_custos_bp.route("/resumo-custos", methods=["GET"])
def resumo_custos():
    obra_id = request.args.get("obra_id", type=int)
    if not obra_id:
        return jsonify({"error": "bad_request", "message": "obra_id é obrigatório"}), 400
    series = resumo_previsto_real_por_mes(obra_id)
    return jsonify(series)
