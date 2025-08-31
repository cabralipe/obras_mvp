from __future__ import annotations

from marshmallow import EXCLUDE, validates
from marshmallow_sqlalchemy import SQLAlchemyAutoSchema

from ...extensions import db
from ...utils.validators import validate_non_negative
from .models import CentroCusto, Custo, ItemCusto, ItemNotaFiscal, NotaFiscal


class CentroCustoSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = CentroCusto
        include_fk = True
        load_instance = True
        sqla_session = db.session
        unknown = EXCLUDE


class CustoSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = Custo
        include_fk = True
        load_instance = True
        sqla_session = db.session
        unknown = EXCLUDE

    @validates("valor_real")
    def _validate_real(self, value: float) -> None:
        validate_non_negative(value)


class ItemCustoSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = ItemCusto
        include_fk = True
        load_instance = True
        sqla_session = db.session
        unknown = EXCLUDE

    @validates("subtotal_real")
    def _validate(self, value: float) -> None:
        validate_non_negative(value)


class NotaFiscalSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = NotaFiscal
        include_fk = True
        load_instance = True
        sqla_session = db.session
        unknown = EXCLUDE


class ItemNotaFiscalSchema(SQLAlchemyAutoSchema):
    class Meta:
        model = ItemNotaFiscal
        include_fk = True
        load_instance = True
        sqla_session = db.session
        unknown = EXCLUDE
