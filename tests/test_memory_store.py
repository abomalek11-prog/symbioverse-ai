from pathlib import Path

from symbioverse.core.config import Settings
from symbioverse.core.schemas import SymbiontResponse
from symbioverse.memory.store import InteractionRecord, MemoryStore


def test_memory_round_trip(tmp_path: Path) -> None:
    db_file = tmp_path / "test.db"
    settings = Settings(DATABASE_PATH=str(db_file), MEMORY_ENCRYPTION_KEY="secret-key")
    store = MemoryStore(settings)

    store.upsert_user_profile("u1", "مستخدم يحب التفكير الإبداعي")
    store.save_interaction(
        "u1",
        InteractionRecord(
            user_input="أنا متوتر اليوم",
            response=SymbiontResponse(
                reply_text="شايف توترك، خلينا نهديه خطوة خطوة",
                inferred_emotion="توتر",
                world_building_suggestion="بوابة هدوء",
                reality_bleed_task="تمرين تنفس 5 دقائق",
            ),
        ),
    )

    snapshot = store.load_snapshot("u1")
    assert "مستخدم" in snapshot.user_profile
    assert len(snapshot.recent_context) == 1
    assert snapshot.emotion_history[-1] == "توتر"
