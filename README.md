# Sistema de Controle de Obras (MVP)

Stack: Flask + SQLAlchemy + Flask-Migrate (Alembic) + Marshmallow + PostgreSQL

Requisitos: Python 3.10+, Postgres, variável de ambiente `OBRAS_DATABASE_URL` definida.

Passos rápidos
- Criar e ativar venv, instalar requirements: `pip install -r requirements.txt`
- Definir env: copie `.env.example` para `.env` e ajuste `OBRAS_DATABASE_URL`.
- (Opcional, recomendado) Definir `OBRAS_ACCESS_CODE` para proteger todas as rotas (use header `X-Access-Code` ou query `?code=`)
- Inicializar DB e seeds: `bash scripts/init_db.sh`
- Rodar app: `flask --app run:app run` ou `python run.py`

Endpoints
- Saúde: `GET /health` -> `{"status":"ok"}`
- Index: `GET /` -> lista de endpoints; exige código se `OBRAS_ACCESS_CODE` estiver definido
- Auth: `POST /auth/login` -> `{access_token, role, user_id}`
- Blueprints: ver rotas em `app/modules/*/routes.py`.
- UI mínima por perfil:
  - Admin: `GET /ui/admin`
  - Engenheiro: `GET /ui/engenheiro`
  - Gestor: `GET /ui/gestor`
  - Cliente: `GET /ui/cliente`

Testes
- `pytest`
