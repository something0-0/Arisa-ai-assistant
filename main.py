"""Main entry point for the AI Assistant."""

import argparse
import logging
import signal
import sys
import os
from typing import NoReturn

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("main")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def signal_handler(sig, frame) -> NoReturn:
    logger.info("Shutdown signal received.")
    sys.exit(0)


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Assistant")
    parser.add_argument(
        "--mode",
        choices=["cli", "api", "voice"],
        default="cli",
        help="Run mode"
    )
    args = parser.parse_args()

    logger.info(f"Starting AI Assistant in {args.mode} mode...")

    from core.assistant import AIAssistant
    assistant = AIAssistant()

    if args.mode == "cli":
        from cli.interface import CLI
        CLI(assistant).run()
    elif args.mode == "api":
        from api.server import start_server
        import config
        start_server(assistant, config.API_HOST, config.API_PORT)
    elif args.mode == "voice":
        from voice.voice_assistant import VoiceAssistant
        VoiceAssistant(assistant).run()


if __name__ == "__main__":
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    main()
