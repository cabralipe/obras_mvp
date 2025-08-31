from app.extensions import db
from app.models.common import Cliente, User
from app.modules.cadastro_planejamento.models import Obra


def _auth_headers(client):
    u = User(nome="Eng", email="eng@x.com", role="engenheiro", ativo=True)
    u.set_password("pass")
    db.session.add(u)
    cli = Cliente(razao_social="Cli", cnpj="12.345.678/0001-00")
    db.session.add(cli)
    db.session.commit()
    res = client.post("/auth/login", json={"email": "eng@x.com", "password": "pass"})
    token = res.json["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    obra = Obra(cliente_id=cli.id, nome="O1", orcamento_previsto=10_000, status="planejada")
    db.session.add(obra)
    db.session.commit()
    return headers, obra


def test_custo_e_item(client):
    headers, obra = _auth_headers(client)
    # create centro de custo
    res = client.post(
        "/api/gestao-custos/centros-custo",
        json={"obra_id": obra.id, "codigo": "CC1", "nome": "Custos Gerais"},
        headers=headers,
    )
    assert res.status_code == 201
    cc_id = res.json["id"]

    # create custo
    res = client.post(
        "/api/gestao-custos/custos",
        json={
            "obra_id": obra.id,
            "centro_custo_id": cc_id,
            "tipo": "material",
            "descricao": "Areia",
            "valor_previsto": 100,
            "valor_real": 0,
        },
        headers=headers,
    )
    assert res.status_code == 201
    custo_id = res.json["id"]

    # add item
    res = client.post(
        f"/api/gestao-custos/custos/{custo_id}/itens",
        json={
            "descricao": "m3 de areia",
            "unidade": "m3",
            "quantidade": 10,
            "valor_unitario": 10,
            "subtotal_previsto": 100,
            "subtotal_real": 0,
        },
        headers=headers,
    )
    assert res.status_code == 201

