from __future__ import annotations

from core.db.partitioning import ensure_partitioned_table_pg, is_postgresql_session
from modules.melodi_notifications.config import NotificationTables

NOTIFICATIONS_PG_DDL = """
CREATE TABLE IF NOT EXISTS {schema}.{table} (
    id VARCHAR(64) NOT NULL,
    user_id VARCHAR(128) NOT NULL,
    source_module VARCHAR(100) NOT NULL DEFAULT 'melodi_notifications',
    source_entity_type VARCHAR(64),
    source_entity_id VARCHAR(80),
    source_reference VARCHAR(120),
    source_url VARCHAR(255),
    category VARCHAR(80) NOT NULL DEFAULT 'system',
    severity VARCHAR(20) NOT NULL DEFAULT 'info',
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    action_url VARCHAR(500),
    action_label VARCHAR(120),
    icon VARCHAR(100),
    metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
    dedup_key VARCHAR(180),
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    read_at TIMESTAMPTZ,
    is_archived BOOLEAN NOT NULL DEFAULT FALSE,
    archived_at TIMESTAMPTZ,
    expires_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (id, created_at)
) PARTITION BY RANGE (created_at)
"""

NOTIFICATIONS_PG_INDEXES = [
    "CREATE INDEX IF NOT EXISTS idx_{table}_user_state ON {schema}.{table} (user_id, is_archived, is_read, created_at)",
    "CREATE INDEX IF NOT EXISTS idx_{table}_dedup ON {schema}.{table} (user_id, dedup_key)",
    "CREATE INDEX IF NOT EXISTS ix_{table}_created_at ON {schema}.{table} (created_at)",
    "CREATE INDEX IF NOT EXISTS ix_{table}_source_module ON {schema}.{table} (source_module)",
]


async def migrate(options: dict) -> bool:
    migration = options.get("migration")
    session = getattr(migration, "current_session", None)
    if not is_postgresql_session(session):
        return True
    await ensure_partitioned_table_pg(
        session,
        NotificationTables.NOTIFICATIONS,
        NOTIFICATIONS_PG_DDL,
        index_sqls=NOTIFICATIONS_PG_INDEXES,
    )
    return True
