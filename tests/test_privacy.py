from symbioverse.core.config import Settings
from symbioverse.core.privacy import PrivacyError, enforce_privacy


def test_local_only_allows_local_ollama() -> None:
    settings = Settings(
        LOCAL_ONLY_MODE=True,
        MODEL_PROVIDER="ollama",
        OLLAMA_BASE_URL="http://localhost:11434",
    )
    enforce_privacy(settings)


def test_local_only_blocks_remote_ollama() -> None:
    settings = Settings(
        LOCAL_ONLY_MODE=True,
        MODEL_PROVIDER="ollama",
        OLLAMA_BASE_URL="https://remote.example.com",
    )
    try:
        enforce_privacy(settings)
        assert False, "Expected PrivacyError"
    except PrivacyError:
        assert True
