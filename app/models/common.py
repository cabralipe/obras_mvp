from __future__ import annotations

from sqlalchemy import Boolean, Column, Enum, String
from sqlalchemy.orm import validates
from werkzeug.security import generate_password_hash

from ..extensions import db
from .base import BaseModel


class User(BaseModel):
    __tablename__ = "users"

    nome = Column(String(120), nullable=False)
    email = Column(String(255), nullable=False, unique=True, index=True)
    senha_hash = Column(String(255), nullable=False)
    role = Column(Enum("admin", "engenheiro", "gestor", "cliente", name="user_role"), nullable=False)
    ativo = Column(Boolean, nullable=False, default=True, index=True)

    def set_password(self, password: str) -> None:
        self.senha_hash = generate_password_hash(password)

    @validates("email")
    def _lower_email(self, key: str, value: str) -> str:  # noqa: ARG002
        return value.lower().strip()


class Cliente(BaseModel):
    __tablename__ = "clientes"

    razao_social = Column(String(255), nullable=False)
    cnpj = Column(String(32), nullable=False, unique=True, index=True)
    contato = Column(String(120))
    email = Column(String(255))
    telefone = Column(String(64))


class Fornecedor(BaseModel):
    __tablename__ = "fornecedores"

    razao_social = Column(String(255), nullable=False)
    cnpj = Column(String(32), nullable=False, unique=True, index=True)
    contato = Column(String(120))
    email = Column(String(255))
    telefone = Column(String(64))

