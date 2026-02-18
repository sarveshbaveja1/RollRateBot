import logging
from contextlib import contextmanager

import pandas as pd
import snowflake.connector

from config import snowflake_cfg

logger = logging.getLogger(__name__)


@contextmanager
def _get_connection():
    connect_kwargs = dict(
        account=snowflake_cfg.account,
        user=snowflake_cfg.user,
        warehouse=snowflake_cfg.warehouse,
        database=snowflake_cfg.database,
        schema=snowflake_cfg.schema,
        role=snowflake_cfg.role,
    )
    if snowflake_cfg.authenticator:
        connect_kwargs["authenticator"] = snowflake_cfg.authenticator
    elif snowflake_cfg.password:
        connect_kwargs["password"] = snowflake_cfg.password

    conn = snowflake.connector.connect(**connect_kwargs)
    try:
        yield conn
    finally:
        conn.close()


def run_query(sql: str, params=None) -> pd.DataFrame:
    """Execute a SQL query against Snowflake and return a DataFrame."""
    logger.info("Executing Snowflake query (%d chars)", len(sql))
    with _get_connection() as conn:
        cursor = conn.cursor()
        try:
            cursor.execute(sql, params)
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            df = pd.DataFrame(rows, columns=columns)
            logger.info("Query returned %d rows, %d columns", len(df), len(df.columns))
            return df
        finally:
            cursor.close()
