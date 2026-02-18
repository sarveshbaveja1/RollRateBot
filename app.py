import logging
import threading

from flask import Flask, jsonify, request

from bot import run_report

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

app = Flask(__name__)


@app.route("/slack/commands", methods=["POST"])
def handle_slash_command():
    """Handle incoming Slack slash commands.

    Slack requires a response within 3 seconds, so the actual report
    runs in a background thread while we immediately acknowledge.

    Usage in Slack: /report [query_name]
    Example: /report example_query
    """
    channel_id = request.form.get("channel_id")
    command_text = request.form.get("text", "").strip()
    user_name = request.form.get("user_name", "someone")

    query_name = command_text if command_text else None

    logger.info("Slash command from %s: query=%s, channel=%s", user_name, query_name, channel_id)

    thread = threading.Thread(
        target=_run_report_safe,
        args=(query_name, channel_id),
    )
    thread.start()

    return jsonify({"response_type": "ephemeral", "text": "Running report... results will appear shortly."})


def _run_report_safe(query_name, channel: str) -> None:
    """Run report with error handling for background thread."""
    try:
        run_report(query_name=query_name, channel=channel)
    except Exception:
        logger.exception("Report failed in background thread")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
