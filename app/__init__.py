from __future__ import annotations

import os
from typing import Any, Dict

from flask import Flask, jsonify, request, url_for, render_template
from flask_cors import CORS

from .config import get_config_from_env
from .extensions import db, ma, migrate


def register_error_handlers(app: Flask) -> None:
    def _json_error(status: int, error: str, message: str, details: Any | None = None):
        payload: Dict[str, Any] = {"error": error, "message": message}
        if details is not None:
            payload["details"] = details
        return jsonify(payload), status

    @app.errorhandler(400)
    def bad_request(e):
        return _json_error(400, "bad_request", str(e))

    @app.errorhandler(401)
    def unauthorized(e):
        return _json_error(401, "unauthorized", str(e))

    @app.errorhandler(403)
    def forbidden(e):
        return _json_error(403, "forbidden", str(e))

    @app.errorhandler(404)
    def not_found(e):
        return _json_error(404, "not_found", "Recurso não encontrado")

    @app.errorhandler(422)
    def unprocessable(e):
        return _json_error(422, "unprocessable_entity", str(e))

    @app.errorhandler(500)
    def server_error(e):
        return _json_error(500, "server_error", "Erro interno do servidor")


def create_app() -> Flask:
    app = Flask(__name__)

    # Config
    cfg = get_config_from_env()
    app.config.from_object(cfg)

    # CORS (relaxed for MVP; tighten in production)
    CORS(app)

    # Extensions
    db.init_app(app)
    ma.init_app(app)
    migrate.init_app(app, db)

    # Health route (unprotected)
    @app.route("/health")
    def health() -> tuple[dict, int]:
        return {"status": "ok"}, 200

    # Global access-code enforcement (if configured)
    @app.before_request
    def _require_access_code():  # type: ignore[unused-ignore]
        code = app.config.get("ACCESS_CODE")
        if not code:
            return None  # no enforcement
        # Always allow health and static
        if request.path == "/health" or request.endpoint == "static":
            return None
        provided = request.headers.get("X-Access-Code") or request.args.get("code")
        if provided != code:
            return (
                jsonify(
                    {
                        "error": "unauthorized",
                        "message": "Código de acesso inválido ou ausente",
                        "hint": "Envie X-Access-Code no header ou ?code=...",
                    }
                ),
                401,
            )

    # Index route (protected when ACCESS_CODE is set)
    @app.route("/")
    def index():
        endpoints = {
            "health": url_for("health", _external=False),
            "auth_login": url_for("auth.login", _external=False),
            "cadastro_planejamento": {
                "obras": "/api/cadastro-planejamento/obras",
                "etapas": "/api/cadastro-planejamento/obras/<id>/etapas",
                "tarefas": "/api/cadastro-planejamento/obras/<id>/tarefas",
                "clientes": "/api/cadastro-planejamento/clientes",
                "contratos": "/api/cadastro-planejamento/contratos?obra_id=",
            },
            "gestao_custos": {
                "centros_custo": "/api/gestao-custos/centros-custo?obra_id=",
                "custos": "/api/gestao-custos/custos?obra_id=&tipo=",
                "itens_custo": "/api/gestao-custos/custos/<id>/itens",
                "notas_fiscais": "/api/gestao-custos/notas-fiscais?obra_id=",
                "resumo_custos": "/api/gestao-custos/resumo-custos?obra_id=",
            },
            "acompanhamento_execucao": {
                "medicoes": "/api/acompanhamento/medicoes?obra_id=",
                "apontamentos": "/api/acompanhamento/apontamentos?obra_id=&tarefa_id=&data_ini=&data_fim=",
                "checklists": "/api/acompanhamento/checklists?obra_id=",
            },
            "relatorios_indicadores": {
                "curva_s": "/api/relatorios/curva-s?obra_id=",
                "gantt": "/api/relatorios/gantt?obra_id=",
                "kpis": "/api/relatorios/kpis?obra_id=",
                "fluxo_caixa": "/api/relatorios/fluxo-caixa?obra_id=&periodicidade=mensal",
            },
        }
        return jsonify(
            {
                "status": "ok",
                "message": "Index do Sistema de Controle de Obras",
                "protected": bool(app.config.get("ACCESS_CODE")),
                "endpoints": endpoints,
            }
        )

    # Minimal UI for MVP (protected when ACCESS_CODE is set)
    @app.route("/ui")
    def ui():
        return render_template("ui.html")

    # Role-specific simple pages (HTML only + minimal JS)
    @app.route("/ui/admin")
    def ui_admin():
        return render_template("ui_admin.html")

    @app.route("/ui/engenheiro")
    def ui_engenheiro():
        return render_template("ui_engenheiro.html")

    @app.route("/ui/gestor")
    def ui_gestor():
        return render_template("ui_gestor.html")

    @app.route("/ui/cliente")
    def ui_cliente():
        return render_template("ui_cliente.html")

    # Auth and core routes
    from .routes import auth_bp  # noqa: WPS433

    app.register_blueprint(auth_bp, url_prefix="/auth")

    # Blueprints (modules)
    from .modules.cadastro_planejamento.routes import cadastro_planejamento_bp  # noqa: WPS433
    from .modules.gestao_custos.routes import gestao_custos_bp  # noqa: WPS433
    from .modules.acompanhamento_execucao.routes import acompanhamento_execucao_bp  # noqa: WPS433
    from .modules.relatorios_indicadores.routes import relatorios_indicadores_bp  # noqa: WPS433

    app.register_blueprint(cadastro_planejamento_bp, url_prefix="/api/cadastro-planejamento")
    app.register_blueprint(gestao_custos_bp, url_prefix="/api/gestao-custos")
    app.register_blueprint(acompanhamento_execucao_bp, url_prefix="/api/acompanhamento")
    app.register_blueprint(relatorios_indicadores_bp, url_prefix="/api/relatorios")

    register_error_handlers(app)

    # Ensure models are imported so Flask-Migrate can see them
    with app.app_context():
        from .models import base as _base  # noqa: F401
        from .models import common as _common  # noqa: F401
        from .modules.cadastro_planejamento import models as _m1  # noqa: F401
        from .modules.gestao_custos import models as _m2  # noqa: F401
        from .modules.acompanhamento_execucao import models as _m3  # noqa: F401

    return app
