import datetime as dt

from app.extensions import db
from app.models.common import Cliente, User
from app.modules.acompanhamento_execucao.models import Medicao
from app.modules.cadastro_planejamento.models import Obra


def _setup_obra():
    cli = Cliente(razao_social="Cli X", cnpj="23.456.789/0001-00")
    db.session.add(cli)
    db.session.commit()
    obra = Obra(
        cliente_id=cli.id,
        nome="Obra R",
        orcamento_previsto=1000,
        status="planejada",
        data_inicio_prevista=dt.date.today().replace(day=1),
        data_fim_prevista=dt.date.today().replace(day=1) + dt.timedelta(days=60),
    )
    db.session.add(obra)
    db.session.commit()
    return obra


def test_curva_s_e_kpis(client):
    obra = _setup_obra()
    # add medicao
    m = Medicao(
        obra_id=obra.id,
        compet_parcela=dt.date.today().strftime("%Y-%m"),
        data_medicao=dt.date.today(),
        percentual_fisico=10,
        valor_medido=100,
    )
    db.session.add(m)
    db.session.commit()

    r = client.get(f"/api/relatorios/curva-s?obra_id={obra.id}")
    assert r.status_code == 200
    assert isinstance(r.json, list)

    r = client.get(f"/api/relatorios/kpis?obra_id={obra.id}")
    assert r.status_code == 200
    assert "cpi" in r.json and "spi" in r.json

