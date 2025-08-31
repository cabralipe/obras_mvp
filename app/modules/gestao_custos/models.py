from __future__ import annotations

from sqlalchemy import CheckConstraint, Column, Date, Enum, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.orm import relationship

from ...extensions import db
from ...models.base import BaseModel


class CentroCusto(BaseModel):
    __tablename__ = "centros_custo"

    obra_id = Column(ForeignKey("obras.id", ondelete="CASCADE"), nullable=False, index=True)
    codigo = Column(String(64), nullable=False)
    nome = Column(String(255), nullable=False)

    __table_args__ = (
        Index("uq_centro_custo_codigo_obra", "obra_id", "codigo", unique=True),
    )


class Custo(BaseModel):
    __tablename__ = "custos"

    obra_id = Column(ForeignKey("obras.id", ondelete="CASCADE"), nullable=False, index=True)
    centro_custo_id = Column(ForeignKey("centros_custo.id", ondelete="SET NULL"), nullable=True, index=True)
    tipo = Column(Enum("material", "mao_obra", "servico", "equipamento", "outro", name="custo_tipo"), nullable=False)
    descricao = Column(Text, nullable=False)
    valor_previsto = Column(Numeric(14, 2), nullable=False, default=0)
    valor_real = Column(Numeric(14, 2), nullable=False, default=0)
    data_lancamento_prevista = Column(Date)
    data_lancamento_real = Column(Date)

    itens = relationship("ItemCusto", backref="custo", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint("valor_real >= 0", name="chk_custo_valor_real_nonneg"),
        Index("idx_custo_obra_tipo", "obra_id", "tipo"),
    )


class ItemCusto(BaseModel):
    __tablename__ = "itens_custo"

    custo_id = Column(ForeignKey("custos.id", ondelete="CASCADE"), nullable=False, index=True)
    descricao = Column(String(255), nullable=False)
    unidade = Column(String(32), nullable=False)
    quantidade = Column(Numeric(12, 3), nullable=False, default=0)
    valor_unitario = Column(Numeric(12, 2), nullable=False, default=0)
    subtotal_previsto = Column(Numeric(14, 2), nullable=False, default=0)
    subtotal_real = Column(Numeric(14, 2), nullable=False, default=0)

    __table_args__ = (
        CheckConstraint("subtotal_real >= 0", name="chk_itemcusto_subtotal_real_nonneg"),
    )


class NotaFiscal(BaseModel):
    __tablename__ = "notas_fiscais"

    obra_id = Column(ForeignKey("obras.id", ondelete="CASCADE"), nullable=False, index=True)
    fornecedor_id = Column(ForeignKey("fornecedores.id", ondelete="SET NULL"), nullable=True, index=True)
    numero = Column(String(64), nullable=False)
    serie = Column(String(32))
    emissao = Column(Date)
    valor_total = Column(Numeric(14, 2), nullable=False, default=0)
    xml_url = Column(Text)
    pdf_url = Column(Text)

    itens = relationship("ItemNotaFiscal", backref="nota_fiscal", cascade="all, delete-orphan")


class ItemNotaFiscal(BaseModel):
    __tablename__ = "itens_nota_fiscal"

    nota_fiscal_id = Column(ForeignKey("notas_fiscais.id", ondelete="CASCADE"), nullable=False, index=True)
    descricao = Column(String(255), nullable=False)
    ncm = Column(String(16))
    unidade = Column(String(32), nullable=False)
    quantidade = Column(Numeric(12, 3), nullable=False, default=0)
    valor_unitario = Column(Numeric(12, 2), nullable=False, default=0)
    subtotal = Column(Numeric(14, 2), nullable=False, default=0)
