from __future__ import annotations

from sqlalchemy import Column, Date, DateTime, DECIMAL, Enum, ForeignKey, Index, Numeric, String, Text

from ...extensions import db
from ...models.base import BaseModel


class Medicao(BaseModel):
    __tablename__ = "medicoes"

    obra_id = Column(ForeignKey("obras.id", ondelete="CASCADE"), nullable=False, index=True)
    compet_parcela = Column(String(7), nullable=False)  # YYYY-MM
    data_medicao = Column(Date)
    percentual_fisico = Column(Numeric(5, 2), nullable=False, default=0)
    valor_medido = Column(Numeric(14, 2), nullable=False, default=0)

    __table_args__ = (
        Index("idx_medicao_obra_compet", "obra_id", "compet_parcela", unique=False),
    )


class ApontamentoCampo(BaseModel):
    __tablename__ = "apontamentos_campo"

    obra_id = Column(ForeignKey("obras.id", ondelete="CASCADE"), nullable=False, index=True)
    tarefa_id = Column(ForeignKey("tarefas.id", ondelete="SET NULL"), nullable=True, index=True)
    user_id = Column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    data = Column(Date, nullable=False)
    horas_trabalhadas = Column(Numeric(6, 2), nullable=False, default=0)
    observacoes = Column(Text)
    latitude = Column(DECIMAL(9, 6))
    longitude = Column(DECIMAL(9, 6))
    fotos_json = Column(Text)


class ChecklistInspecao(BaseModel):
    __tablename__ = "checklists_inspecao"

    obra_id = Column(ForeignKey("obras.id", ondelete="CASCADE"), nullable=False, index=True)
    nome = Column(String(255), nullable=False)
    descricao = Column(Text)
    requisitos_json = Column(Text, nullable=False)
    periodicidade = Column(Enum("diaria", "semanal", "por_etapa", name="checklist_periodicidade"), nullable=False)


class ChecklistInspecaoExecucao(BaseModel):
    __tablename__ = "checklists_inspecao_execucao"

    checklist_id = Column(ForeignKey("checklists_inspecao.id", ondelete="CASCADE"), nullable=False, index=True)
    obra_id = Column(ForeignKey("obras.id", ondelete="CASCADE"), nullable=False, index=True)
    data_execucao = Column(DateTime, nullable=False)
    responsavel_user_id = Column(ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    resultado = Column(Enum("aprovado", "reprovado", "pendente", name="checklist_resultado"), nullable=False)
    itens_resultado_json = Column(Text)
    observacoes = Column(Text)
