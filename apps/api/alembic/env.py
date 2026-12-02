"""Alembic: o esquema de produção (Postgres) vem daqui. A URL é a mesma do app (DATABASE_URL)."""

import os

os.environ["SEM_CRIAR_TABELAS"] = "1"  # antes de importar app.models: o esquema vem só das migrações

from alembic import context
from app import models  # noqa: F401  (registra as tabelas)
from app.db import Base, engine

config = context.config
target_metadata = Base.metadata


def run_migrations_online() -> None:
    with engine.connect() as conexao:
        context.configure(connection=conexao, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()
