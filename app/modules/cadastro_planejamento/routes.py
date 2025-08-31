from __future__ import annotations

from flask import Blueprint, jsonify, request

from ...extensions import db
from ...models.common import Cliente
from ...routes import require_role
from .models import Contrato, Etapa, Obra, Tarefa
from .schemas import ContratoSchema, EtapaSchema, ObraSchema, TarefaSchema
from .services import validar_peso_etapas


cadastro_planejamento_bp = Blueprint("cadastro_planejamento", __name__)

obra_schema = ObraSchema()
obras_schema = ObraSchema(many=True)
etapa_schema = EtapaSchema()
etapas_schema = EtapaSchema(many=True)
tarefa_schema = TarefaSchema()
tarefas_schema = TarefaSchema(many=True)
cliente_fields = {"id", "razao_social", "cnpj", "contato", "email", "telefone"}


@cadastro_planejamento_bp.route("/obras", methods=["POST"])
@require_role("admin", "engenheiro")
def criar_obra():
    obj = obra_schema.load(request.get_json() or {})
    db.session.add(obj)
    db.session.commit()
    return obra_schema.jsonify(obj), 201


@cadastro_planejamento_bp.route("/obras", methods=["GET"])
def listar_obras():
    obras = Obra.query.order_by(Obra.created_at.desc()).all()
    return obras_schema.jsonify(obras)


@cadastro_planejamento_bp.route("/obras/<int:obra_id>", methods=["GET"])
def obter_obra(obra_id: int):
    obj = Obra.query.get_or_404(obra_id)
    return obra_schema.jsonify(obj)


@cadastro_planejamento_bp.route("/obras/<int:obra_id>", methods=["PUT"])
@require_role("admin", "engenheiro")
def editar_obra(obra_id: int):
    obj = Obra.query.get_or_404(obra_id)
    data = request.get_json() or {}
    obj = obra_schema.load(data, instance=obj, partial=True)
    db.session.commit()
    return obra_schema.jsonify(obj)


@cadastro_planejamento_bp.route("/obras/<int:obra_id>", methods=["DELETE"])
@require_role("admin")
def deletar_obra(obra_id: int):
    obj = Obra.query.get_or_404(obra_id)
    db.session.delete(obj)
    db.session.commit()
    return jsonify({"deleted": True})


@cadastro_planejamento_bp.route("/obras/<int:obra_id>/etapas", methods=["GET"])
def listar_etapas(obra_id: int):
    etapas = Etapa.query.filter_by(obra_id=obra_id).order_by(Etapa.ordem.asc()).all()
    return etapas_schema.jsonify(etapas)


@cadastro_planejamento_bp.route("/obras/<int:obra_id>/etapas", methods=["POST"])
@require_role("admin", "engenheiro")
def criar_etapa(obra_id: int):
    data = request.get_json() or {}
    data["obra_id"] = obra_id
    obj = etapa_schema.load(data)
    db.session.add(obj)
    db.session.flush()
    validar_peso_etapas(obra_id)
    db.session.commit()
    return etapa_schema.jsonify(obj), 201


@cadastro_planejamento_bp.route("/obras/<int:obra_id>/tarefas", methods=["GET"])
def listar_tarefas(obra_id: int):
    tarefas = Tarefa.query.filter_by(obra_id=obra_id).all()
    return tarefas_schema.jsonify(tarefas)


@cadastro_planejamento_bp.route("/obras/<int:obra_id>/tarefas", methods=["POST"])
@require_role("admin", "engenheiro")
def criar_tarefa(obra_id: int):
    data = request.get_json() or {}
    data["obra_id"] = obra_id
    obj = tarefa_schema.load(data)
    db.session.add(obj)
    db.session.commit()
    return tarefa_schema.jsonify(obj), 201


@cadastro_planejamento_bp.route("/clientes", methods=["GET"])
def listar_clientes():
    clientes = Cliente.query.order_by(Cliente.razao_social.asc()).all()
    return jsonify([{k: getattr(c, k) for k in cliente_fields} for c in clientes])


@cadastro_planejamento_bp.route("/clientes", methods=["POST"])
@require_role("admin", "engenheiro")
def criar_cliente():
    data = request.get_json() or {}
    c = Cliente(
        razao_social=data.get("razao_social"),
        cnpj=data.get("cnpj"),
        contato=data.get("contato"),
        email=data.get("email"),
        telefone=data.get("telefone"),
    )
    db.session.add(c)
    db.session.commit()
    return jsonify({k: getattr(c, k) for k in cliente_fields}), 201


@cadastro_planejamento_bp.route("/contratos", methods=["GET"])
def listar_contratos():
    obra_id = request.args.get("obra_id", type=int)
    q = Contrato.query
    if obra_id:
        q = q.filter_by(obra_id=obra_id)
    objs = q.order_by(Contrato.created_at.desc()).all()
    return ContratoSchema(many=True).jsonify(objs)
