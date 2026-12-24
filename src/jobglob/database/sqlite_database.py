from pathlib import Path

from sqlalchemy import URL, create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.engine.interfaces import DBAPIConnection, DBAPICursor
from sqlalchemy.pool import ConnectionPoolEntry

from jobglob.config import config
from jobglob.database.abstract_database import AbstractDatabase
from jobglob.logging import logger


class SqliteDatabase(AbstractDatabase):
    """
    AbstractDatabase implementation for Sqlite3.
    """

    def __init__(self, database_path: Path | str = ":memory:") -> None:
        self._database_path: Path | str = database_path
        super().__init__()

    def _create_engine(self) -> Engine:
        """
        Create an engine connected to the configured SQLite database.

        Returns
        -------
        Engine
            Engine connected to the SQLite file or in-memory database.
        """
        logger.debug(f"Initializing sqlite database at '{config.sqlite_db_path}'.")
        if str(self._database_path) != ":memory:":
            path: Path = Path(self._database_path)
            path.parent.mkdir(parents=True, exist_ok=True)
        engine: Engine = create_engine(
            URL.create("sqlite", database=str(self._database_path))
        )
        event.listen(engine, "connect", self._enable_foreign_keys)
        logger.debug("Sqlite engine created.")
        return engine

    @staticmethod
    def _enable_foreign_keys(
        dbapi_connection: DBAPIConnection,
        _connection_record: ConnectionPoolEntry,
    ) -> None:
        """
        Enable foreign-key enforcement on each SQLite connection.

        Parameters
        ----------
        dbapi_connection : DBAPIConnection
            Newly created SQLite DB-API connection.
        _connection_record : ConnectionPoolEntry
            SQLAlchemy connection pool entry for the connection.
        """
        cursor: DBAPICursor = dbapi_connection.cursor()
        try:
            cursor.execute("PRAGMA foreign_keys=ON")
        except Exception:
            logger.exception("Exception when executing 'PRAGMA foreign_keys=ON'.")
        finally:
            cursor.close()
