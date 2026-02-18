import logging
import sys
from pathlib import Path

from config import bot_cfg, slack_cfg
from data_transformer import transform
from slack_client import send_table
from snowflake_client import run_query

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

QUERIES_DIR = Path(__file__).parent / "queries"


def load_query(query_name: str) -> str:
    """Load a SQL query from the queries/ directory."""
    query_path = QUERIES_DIR / f"{query_name}.sql"
    if not query_path.exists():
        raise FileNotFoundError(f"Query file not found: {query_path}")
    return query_path.read_text().strip()


def run_report(query_name=None, channel=None) -> None:
    """Full pipeline: load SQL → query Snowflake → transform → send to Slack."""
    query_name = query_name or bot_cfg.default_query
    channel = channel or slack_cfg.channel_id

    logger.info("Running report: query=%s, channel=%s", query_name, channel)

    sql = load_query(query_name)
    df = run_query(sql)
    df = transform(df)
    send_table(channel=channel, title=f"Report: {query_name}", df=df)

    logger.info("Report complete: %s", query_name)


if __name__ == "__main__":
    query = sys.argv[1] if len(sys.argv) > 1 else None
    run_report(query_name=query)
