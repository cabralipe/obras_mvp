from __future__ import annotations

from decimal import Decimal

from marshmallow import ValidationError


def validate_percentual(value: float | int | Decimal) -> None:
    try:
        v = float(value)
    except Exception as exc:  # pragma: no cover - defensive
        raise ValidationError("Valor inválido para percentual") from exc
    if v < 0 or v > 100:
        raise ValidationError("Percentual deve estar entre 0 e 100")


def validate_non_negative(value: float | int | Decimal) -> None:
    try:
        v = float(value)
    except Exception as exc:  # pragma: no cover - defensive
        raise ValidationError("Valor numérico inválido") from exc
    if v < 0:
        raise ValidationError("Valor não pode ser negativo")
