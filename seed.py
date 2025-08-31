from __future__ import annotations

import datetime as dt
import os

from flask import Flask

from app import create_app
from app.extensions import db
from app.models.common import Cliente, Fornecedor, User
from app.modules.acompanhamento_execucao.models import ApontamentoCampo, Medicao
from app.modules.cadastro_planejamento.models import Contrato, Etapa, Obra, Tarefa
from app.modules.gestao_custos.models import CentroCusto, Custo, ItemCusto


def run_seed(app: Flask) -> None:
    with app.app_context():
        # Users
        if not User.query.filter_by(email="admin@example.com").first():
            admin = User(nome="Admin", email="admin@example.com", role="admin", ativo=True)
            admin.set_password("admin123")
            db.session.add(admin)
        if not User.query.filter_by(email="eng@example.com").first():
            eng = User(nome="Engenheiro", email="eng@example.com", role="engenheiro", ativo=True)
            eng.set_password("eng123")
            db.session.add(eng)

        # Cliente / Fornecedor
        cli = Cliente(razao_social="Cliente Demo", cnpj="00.000.000/0001-00", contato="Fulano", email="cli@demo.com")
        forn = Fornecedor(razao_social="Fornecedor Demo", cnpj="11.111.111/0001-11", contato="Beltrano")
        db.session.add_all([cli, forn])
        db.session.flush()

        # Obra
        obra = Obra(
            cliente_id=cli.id,
            nome="Obra Exemplo",
            descricao="Obra de teste",
            cidade="São Paulo",
            uf="SP",
            data_inicio_prevista=dt.date.today().replace(day=1),
            data_fim_prevista=(dt.date.today().replace(day=1) + dt.timedelta(days=120)),
            orcamento_previsto=1000000,
            status="planejada",
        )
        db.session.add(obra)
        db.session.flush()

        # Contrato
        contrato = Contrato(
            obra_id=obra.id,
            numero="C-001",
            objeto="Execução de serviços",
            valor_total=800000,
            data_assinatura=dt.date.today(),
        )
        db.session.add(contrato)

        # Etapas e tarefa
        e1 = Etapa(obra_id=obra.id, nome="Fundação", peso_percentual=30)
        e2 = Etapa(obra_id=obra.id, nome="Estrutura", peso_percentual=40)
        e3 = Etapa(obra_id=obra.id, nome="Acabamento", peso_percentual=30)
        db.session.add_all([e1, e2, e3])
        db.session.flush()

        t1 = Tarefa(obra_id=obra.id, etapa_id=e1.id, nome="Escavação", percentual_planejado=10, percentual_real=5)
        db.session.add(t1)

        # Centro de custo, custo e item
        cc = CentroCusto(obra_id=obra.id, codigo="CC-001", nome="Materiais")
        db.session.add(cc)
        db.session.flush()

        custo = Custo(
            obra_id=obra.id,
            centro_custo_id=cc.id,
            tipo="material",
            descricao="Cimento",
            valor_previsto=50000,
            valor_real=10000,
            data_lancamento_prevista=dt.date.today(),
            data_lancamento_real=dt.date.today(),
        )
        db.session.add(custo)
        db.session.flush()
        item = ItemCusto(custo_id=custo.id, descricao="Saco de cimento", unidade="un", quantidade=1000, valor_unitario=50, subtotal_previsto=50000, subtotal_real=10000)
        db.session.add(item)

        # Medição e apontamento
        med = Medicao(obra_id=obra.id, compet_parcela=dt.date.today().strftime("%Y-%m"), data_medicao=dt.date.today(), percentual_fisico=5, valor_medido=50000)
        ap = ApontamentoCampo(obra_id=obra.id, tarefa_id=t1.id, user_id=None, data=dt.date.today(), horas_trabalhadas=8, observacoes="Dia produtivo")
        db.session.add_all([med, ap])

        db.session.commit()


if __name__ == "__main__":
    app = create_app()
    run_seed(app)

