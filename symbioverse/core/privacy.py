from urllib.parse import urlparse

from symbioverse.core.config import Settings


LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}


class PrivacyError(RuntimeError):
    """Raised when runtime settings violate privacy constraints."""


def _is_local_url(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"}:
        return False
    return parsed.hostname in LOCAL_HOSTS


def enforce_privacy(settings: Settings) -> None:
    """Block unsafe provider configurations when local-only mode is enabled."""
    if not settings.local_only_mode:
        return

    if settings.model_provider.lower() == "ollama" and not _is_local_url(settings.ollama_base_url):
        raise PrivacyError(
            "LOCAL_ONLY_MODE=true requires OLLAMA_BASE_URL to be localhost/127.0.0.1."
        )

    if settings.model_provider.lower() not in {"ollama"}:
        raise PrivacyError(
            "LOCAL_ONLY_MODE=true currently supports only local ollama provider."
        )
