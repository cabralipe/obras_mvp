from __future__ import annotations

from marshmallow import EXCLUDE
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema

from ...extensions import db
from .models import ApontamentoCampo, ChecklistInspecao, ChecklistInspecaoExecucao, Medicao


class MedicaoSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Medicao
        include_fk = True
        load_instance = True
        sqla_session = db.session
        unknown = EXCLUDE


class ApontamentoCampoSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = ApontamentoCampo
        include_fk = True
        load_instance = True
        sqla_session = db.session
        unknown = EXCLUDE


class ChecklistInspecaoSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = ChecklistInspecao
        include_fk = True
        load_instance = True
        sqla_session = db.session
        unknown = EXCLUDE


class ChecklistExecucaoSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = ChecklistInspecaoExecucao
        include_fk = True
        load_instance = True
        sqla_session = db.session
        unknown = EXCLUDE
