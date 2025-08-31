from __future__ import annotations

from marshmallow import EXCLUDE, Schema, fields, validates, ValidationError
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema

from ...extensions import db
from ...utils.validators import validate_percentual
from .models import Contrato, Etapa, Obra, Tarefa


class ObraSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Obra
        include_fk = True
        include_relationships = True
        load_instance = True
        sqla_session = db.session
        unknown = EXCLUDE


class ContratoSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Contrato
        include_fk = True
        load_instance = True
        sqla_session = db.session
        unknown = EXCLUDE


class EtapaSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Etapa
        include_fk = True
        load_instance = True
        sqla_session = db.session
        unknown = EXCLUDE

    @validates("peso_percentual")
    def _validate_peso(self, value: float) -> None:
        validate_percentual(value)


class TarefaSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Tarefa
        include_fk = True
        load_instance = True
        sqla_session = db.session
        unknown = EXCLUDE

    @validates("percentual_planejado")
    def _validate_pp(self, value: float) -> None:
        validate_percentual(value)

    @validates("percentual_real")
    def _validate_pr(self, value: float) -> None:
        validate_percentual(value)
