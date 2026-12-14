from collections.abc import Generator

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import get_settings

settings = get_settings()
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if settings.database_url.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    pass


def get_db() -> Generator[Session, None, None]:
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    if settings.database_url.startswith("sqlite"):
        with engine.begin() as conn:
            columns = {
                row[1] for row in conn.exec_driver_sql("PRAGMA table_info(leads)").fetchall()
            }
            if "external_id" not in columns:
                conn.exec_driver_sql(
                    "ALTER TABLE leads ADD COLUMN external_id VARCHAR(300) DEFAULT ''"
                )
                conn.exec_driver_sql(
                    "CREATE INDEX IF NOT EXISTS ix_leads_external_id ON leads (external_id)"
                )
            if "notes" not in columns:
                conn.exec_driver_sql("ALTER TABLE leads ADD COLUMN notes TEXT DEFAULT ''")
            if "variant" not in columns:
                conn.exec_driver_sql("ALTER TABLE leads ADD COLUMN variant VARCHAR(1) DEFAULT ''")
            conn.exec_driver_sql("CREATE TABLE IF NOT EXISTS visits (id VARCHAR(32) PRIMARY KEY, brand_id VARCHAR(32) NOT NULL, visitor_key VARCHAR(200) NOT NULL, variant VARCHAR(1) NOT NULL, created_at DATETIME)")
            conn.exec_driver_sql("CREATE UNIQUE INDEX IF NOT EXISTS uq_visits_brand_visitor ON visits (brand_id, visitor_key)")
