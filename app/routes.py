from __future__ import annotations

import datetime as dt
import os
from functools import wraps
from typing import Any, Callable

import jwt
from flask import Blueprint, current_app, jsonify, request
from werkzeug.security import check_password_hash

from .extensions import db
from .models.common import User


auth_bp = Blueprint("auth", __name__)


def generate_token(user: User) -> str:
    payload = {
        "sub": user.id,
        "name": user.nome,
        "role": user.role,
        "exp": dt.datetime.utcnow() + dt.timedelta(hours=12),
        "iat": dt.datetime.utcnow(),
    }
    token = jwt.encode(payload, current_app.config["SECRET_KEY"], algorithm="HS256")
    # pyjwt>=2 returns str; ensure str
    return token if isinstance(token, str) else token.decode("utf-8")


@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = (data.get("password") or "").strip()
    if not email or not password:
        return jsonify({"error": "bad_request", "message": "email e password são obrigatórios"}), 400

    user = User.query.filter_by(email=email, ativo=True).first()
    if not user or not check_password_hash(user.senha_hash, password):
        return jsonify({"error": "unauthorized", "message": "Credenciais inválidas"}), 401

    token = generate_token(user)
    return jsonify({"access_token": token, "role": user.role, "user_id": user.id})


def require_role(*roles: str) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    def decorator(fn: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(fn)
        def wrapper(*args: Any, **kwargs: Any):
            auth_header = request.headers.get("Authorization", "")
            if not auth_header.startswith("Bearer "):
                return jsonify({"error": "unauthorized", "message": "Token ausente"}), 401
            token = auth_header.split(" ", 1)[1]
            try:
                payload = jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])  # type: ignore[arg-type]
            except Exception:
                return jsonify({"error": "unauthorized", "message": "Token inválido"}), 401
            role = payload.get("role")
            if roles and role not in roles:
                return jsonify({"error": "forbidden", "message": "Acesso negado"}), 403
            return fn(*args, **kwargs)

        return wrapper

    return decorator
