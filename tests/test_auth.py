from app.extensions import db
from app.models.common import User


def test_user_creation_and_login(client):
    # create user
    u = User(nome="Tester", email="test@example.com", role="admin", ativo=True)
    u.set_password("secret")
    db.session.add(u)
    db.session.commit()

    # login
    res = client.post("/auth/login", json={"email": "test@example.com", "password": "secret"})
    assert res.status_code == 200
    assert "access_token" in res.json

