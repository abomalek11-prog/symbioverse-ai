from __future__ import annotations

import argparse

from symbioverse.agents.llm import LLMClient
from symbioverse.agents.symbiont_agent import SymbiontAgent
from symbioverse.core.config import get_settings
from symbioverse.core.logging import setup_logging
from symbioverse.core.privacy import PrivacyError, enforce_privacy
from symbioverse.core.schemas import SymbiontInput
from symbioverse.memory.store import MemoryStore
from symbioverse.utils.audio import AudioTranscriber


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SymbioVerse Symbiont Core CLI")
    parser.add_argument("--user-id", required=True, help="Unique user id")
    parser.add_argument("--text", help="Direct text input")
    parser.add_argument("--audio", help="Path to audio file for local transcription")
    parser.add_argument("--mood", default=None, help="Optional mood hint")
    return parser


def main() -> None:
    args = build_parser().parse_args()
    settings = get_settings()
    logger = setup_logging(settings)

    try:
        enforce_privacy(settings)
    except PrivacyError as exc:
        logger.error("Privacy configuration blocked startup: %s", str(exc))
        raise SystemExit(2) from exc

    if not args.text and not args.audio:
        raise SystemExit("Provide either --text or --audio")

    text = args.text
    source = "text"

    if args.audio:
        logger.info("Transcribing audio locally from: %s", args.audio)
        transcriber = AudioTranscriber(settings)
        text = transcriber.transcribe_file(args.audio)
        source = "voice"

    memory = MemoryStore(settings)
    llm_client = LLMClient(settings)
    symbiont = SymbiontAgent(memory=memory, llm_client=llm_client)

    response = symbiont.invoke(
        SymbiontInput(
            user_id=args.user_id,
            text=text or "",
            source=source,
            mood_hint=args.mood,
        )
    )

    print("\n=== Symbiont Reply ===")
    print(response.reply_text)
    print("\n=== Inferred Emotion ===")
    print(response.inferred_emotion)
    print("\n=== World Building Suggestion ===")
    print(response.world_building_suggestion)
    print("\n=== Reality Bleed Task ===")
    print(response.reality_bleed_task)
    if response.safety_notes:
        print("\n=== Safety Notes ===")
        for note in response.safety_notes:
            print(f"- {note}")


if __name__ == "__main__":
    main()
