from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from backend.core.config import DATABASE_URL
from backend.database.models import Base


engine = create_engine(
    DATABASE_URL,
    connect_args={
        "check_same_thread": False,
        "timeout": 30
    },
    pool_pre_ping=True
)


@event.listens_for(engine, "connect")
def configure_sqlite(connection, record):

    cursor = connection.cursor()

    try:
        cursor.execute("PRAGMA foreign_keys = ON")
        cursor.execute("PRAGMA busy_timeout = 30000")
        cursor.execute("PRAGMA journal_mode = WAL")
        cursor.execute("PRAGMA synchronous = FULL")

    finally:
        cursor.close()


Session = sessionmaker(
    bind=engine,
    expire_on_commit=False
)


def initialize():

    Base.metadata.create_all(bind=engine)