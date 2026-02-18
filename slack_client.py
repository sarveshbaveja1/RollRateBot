import logging

import pandas as pd
from slack_sdk import WebClient
from slack_sdk.errors import SlackApiError
from tabulate import tabulate

from config import slack_cfg

logger = logging.getLogger(__name__)

SLACK_MAX_MESSAGE_LENGTH = 3900  # Leave buffer under Slack's 4000 char limit

client = WebClient(token=slack_cfg.bot_token)


def format_table(df: pd.DataFrame) -> str:
    """Convert a DataFrame to a plain-text table string for Slack."""
    table_str = tabulate(df, headers="keys", tablefmt="simple", showindex=False)
    if len(table_str) > SLACK_MAX_MESSAGE_LENGTH:
        truncated = table_str[:SLACK_MAX_MESSAGE_LENGTH]
        last_newline = truncated.rfind("\n")
        if last_newline > 0:
            truncated = truncated[:last_newline]
        truncated += f"\n\n... truncated ({len(df)} total rows)"
        return truncated
    return table_str


def send_table(channel: str, title: str, df: pd.DataFrame) -> None:
    """Send a formatted table to a Slack channel."""
    table_text = format_table(df)
    message = f"*{title}*\n```\n{table_text}\n```"

    try:
        client.chat_postMessage(channel=channel, text=message)
        logger.info("Sent table '%s' to channel %s (%d rows)", title, channel, len(df))
    except SlackApiError as e:
        logger.error("Slack API error: %s", e.response["error"])
        raise


def send_message(channel: str, text: str) -> None:
    """Send a plain text message to a Slack channel."""
    try:
        client.chat_postMessage(channel=channel, text=text)
    except SlackApiError as e:
        logger.error("Slack API error: %s", e.response["error"])
        raise
