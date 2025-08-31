from app.extensions import db
from app.models.common import Cliente, User


def _auth_headers(client):
    u = User(nome="Adm", email="adm@x.com", role="admin", ativo=True)
    u.set_password("pass")
    db.session.add(u)
    db.session.commit()
    res = client.post("/auth/login", json={"email": "adm@x.com", "password": "pass"})
    token = res.json["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_crud_obra(client):
    headers = _auth_headers(client)
    # prepare cliente
    cli = Cliente(razao_social="Cliente T", cnpj="99.999.999/0001-99")
    db.session.add(cli)
    db.session.commit()

    # Create obra
    payload = {
        "cliente_id": cli.id,
        "nome": "Obra Teste",
        "orcamento_previsto": 1000,
        "status": "planejada",
    }
    res = client.post("/api/cadastro-planejamento/obras", json=payload, headers=headers)
    assert res.status_code == 201
    obra_id = res.json["id"]

    # Get obra
    res = client.get(f"/api/cadastro-planejamento/obras/{obra_id}")
    assert res.status_code == 200
