import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class SnowflakeConfig:
    account: str = os.getenv("SNOWFLAKE_ACCOUNT", "")
    user: str = os.getenv("SNOWFLAKE_USER", "")
    password: str = os.getenv("SNOWFLAKE_PASSWORD", "")
    warehouse: str = os.getenv("SNOWFLAKE_WAREHOUSE", "")
    database: str = os.getenv("SNOWFLAKE_DATABASE", "")
    schema: str = os.getenv("SNOWFLAKE_SCHEMA", "")
    role: str = os.getenv("SNOWFLAKE_ROLE", "")
    authenticator: str = os.getenv("SNOWFLAKE_AUTHENTICATOR", "")


@dataclass(frozen=True)
class SlackConfig:
    bot_token: str = os.getenv("SLACK_BOT_TOKEN", "")
    channel_id: str = os.getenv("SLACK_CHANNEL_ID", "")


@dataclass(frozen=True)
class SchedulerConfig:
    cron_hour: str = os.getenv("SCHEDULE_CRON_HOUR", "9")
    cron_minute: str = os.getenv("SCHEDULE_CRON_MINUTE", "0")
    cron_day_of_week: str = os.getenv("SCHEDULE_CRON_DAY_OF_WEEK", "mon-fri")


@dataclass(frozen=True)
class BotConfig:
    default_query: str = os.getenv("DEFAULT_QUERY", "example_query")


snowflake_cfg = SnowflakeConfig()
slack_cfg = SlackConfig()
scheduler_cfg = SchedulerConfig()
bot_cfg = BotConfig()
