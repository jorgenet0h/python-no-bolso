"""esquema inicial

Revision ID: 0001
Revises:
"""
import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

Json = sa.JSON().with_variant(JSONB(), "postgresql")


def upgrade() -> None:
    op.create_table(
        "execucoes_geracao",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("tipo", sa.String(32), nullable=False),
        sa.Column("nivel", sa.String(32), nullable=False),
        sa.Column("tema", sa.String(32), nullable=False),
        sa.Column("modelo", sa.String(100)),
        sa.Column("provedor", sa.String(50)),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("motivo", sa.Text()),
        sa.Column("passos", sa.Integer(), nullable=False),
        sa.Column("duracao_ms", sa.Integer(), nullable=False),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "exercicios",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("tipo", sa.String(32), nullable=False),
        sa.Column("nivel", sa.String(32), nullable=False),
        sa.Column("tema", sa.String(32), nullable=False),
        sa.Column("enunciado", sa.Text(), nullable=False),
        sa.Column("codigo", sa.Text(), nullable=False),
        sa.Column("codigo_corrigido", sa.Text()),
        sa.Column("opcoes", Json, nullable=False),
        sa.Column("gabarito", Json, nullable=False),
        sa.Column("saida_esperada", sa.Text(), nullable=False),
        sa.Column("explicacao", sa.Text(), nullable=False),
        sa.Column("explicacoes_por_opcao", Json, nullable=False),
        sa.Column("status", sa.String(16), nullable=False),
        sa.Column("geracao_id", sa.Uuid(), sa.ForeignKey("execucoes_geracao.id")),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_exercicios_filtro", "exercicios", ["status", "tipo", "nivel", "tema"])
    op.create_table(
        "tentativas",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column("device_id", sa.Uuid(as_uuid=False), nullable=False),
        sa.Column("exercicio_id", sa.Uuid(), sa.ForeignKey("exercicios.id"), nullable=False),
        sa.Column("resposta", Json, nullable=False),
        sa.Column("correta", sa.Boolean(), nullable=False),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_tentativas_device_criado", "tentativas", ["device_id", "criado_em"])
    op.create_table(
        "passos_geracao",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("execucao_id", sa.Uuid(), sa.ForeignKey("execucoes_geracao.id"), nullable=False),
        sa.Column("n", sa.Integer(), nullable=False),
        sa.Column("tool", sa.String(50)),
        sa.Column("modelo", sa.String(100)),
        sa.Column("entrada_resumo", sa.Text()),
        sa.Column("resultado_resumo", sa.Text()),
        sa.Column("duracao_ms", sa.Integer(), nullable=False),
        sa.Column("criado_em", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("passos_geracao")
    op.drop_index("ix_tentativas_device_criado", "tentativas")
    op.drop_table("tentativas")
    op.drop_index("ix_exercicios_filtro", "exercicios")
    op.drop_table("exercicios")
    op.drop_table("execucoes_geracao")
