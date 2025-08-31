from __future__ import annotations

from sqlalchemy import CheckConstraint, Column, Date, Enum, ForeignKey, Integer, Numeric, String, Text, Index
from sqlalchemy.orm import relationship

from ...extensions import db
from ...models.base import BaseModel


class Obra(BaseModel):
    __tablename__ = "obras"

    cliente_id = Column(ForeignKey("clientes.id", ondelete="RESTRICT"), nullable=False, index=True)
    nome = Column(String(255), nullable=False)
    descricao = Column(Text)
    endereco = Column(String(255))
    cidade = Column(String(120))
    uf = Column(String(2))
    data_inicio_prevista = Column(Date)
    data_fim_prevista = Column(Date)
    orcamento_previsto = Column(Numeric(14, 2), nullable=False, default=0)
    status = Column(Enum("planejada", "em_andamento", "concluida", "suspensa", name="obra_status"), nullable=False, default="planejada")

    contratos = relationship("Contrato", backref="obra", cascade="all, delete-orphan")
    etapas = relationship("Etapa", backref="obra", cascade="all, delete-orphan")
    tarefas = relationship("Tarefa", backref="obra", cascade="all, delete-orphan")


Index("idx_obra_cliente", Obra.cliente_id)


class Contrato(BaseModel):
    __tablename__ = "contratos"

    obra_id = Column(ForeignKey("obras.id", ondelete="CASCADE"), nullable=False, index=True)
    numero = Column(String(64), nullable=False)
    objeto = Column(Text)
    valor_total = Column(Numeric(14, 2), nullable=False, default=0)
    data_assinatura = Column(Date)
    vigencia_inicio = Column(Date)
    vigencia_fim = Column(Date)
    aditivos_json = Column(Text)


class Etapa(BaseModel):
    __tablename__ = "etapas"

    obra_id = Column(ForeignKey("obras.id", ondelete="CASCADE"), nullable=False, index=True)
    nome = Column(String(255), nullable=False)
    descricao = Column(Text)
    peso_percentual = Column(Numeric(5, 2), nullable=False, default=0)
    data_inicio_prevista = Column(Date)
    data_fim_prevista = Column(Date)
    ordem = Column(Integer, default=0)

    __table_args__ = (
        CheckConstraint("peso_percentual >= 0 AND peso_percentual <= 100", name="chk_etapa_peso_range"),
    )


class Tarefa(BaseModel):
    __tablename__ = "tarefas"

    obra_id = Column(ForeignKey("obras.id", ondelete="CASCADE"), nullable=False, index=True)
    etapa_id = Column(ForeignKey("etapas.id", ondelete="SET NULL"), nullable=True, index=True)
    nome = Column(String(255), nullable=False)
    descricao = Column(Text)
    responsavel_user_id = Column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    duracao_prevista_dias = Column(Integer)
    data_inicio_prevista = Column(Date)
    data_fim_prevista = Column(Date)
    percentual_planejado = Column(Numeric(5, 2), nullable=False, default=0)
    percentual_real = Column(Numeric(5, 2), nullable=False, default=0)
    status = Column(
        Enum("nao_iniciada", "em_execucao", "concluida", "bloqueada", name="tarefa_status"),
        nullable=False,
        default="nao_iniciada",
    )

    __table_args__ = (
        CheckConstraint("percentual_planejado >= 0 AND percentual_planejado <= 100", name="chk_tarefa_pl_range"),
        CheckConstraint("percentual_real >= 0 AND percentual_real <= 100", name="chk_tarefa_real_range"),
    )
