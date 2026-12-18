"""One-time upgrade for SQLite databases created before standalone booking."""
from pathlib import Path
import sqlite3
from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import inspect, Integer


def allow_direct_booking(engine):
    columns = inspect(engine).get_columns('op_registrations')
    if any(c['name'] == 'diagnosis_id' and c['nullable'] for c in columns):
        return
    if engine.dialect.name == 'sqlite' and engine.url.database != ':memory:':
        path = Path(engine.url.database)
        backup = path.with_suffix('.before-direct-booking.db')
        if not backup.exists():
            with sqlite3.connect(path) as source, sqlite3.connect(backup) as target:
                source.backup(target)
    with engine.begin() as connection:
        operations = Operations(MigrationContext.configure(connection))
        with operations.batch_alter_table('op_registrations') as table:
            table.alter_column('diagnosis_id', existing_type=Integer(), nullable=True)
